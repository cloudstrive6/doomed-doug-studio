"""One AI step of the A2 Shorts pipeline. Claude Code on the subscription first; on a confirmed usage limit only, the
private subscription worker (Grok, then Codex). Never a paid API key.

Every step is data only: the answer must be JSON matching the step's schema, checked again here, and nothing the AI
writes is ever run. Claude runs in an empty folder with a minimal environment, no user settings, hooks, MCP servers
or skills, and only the tools the step names (judges get none, so they cannot open any file). The run's own startup
report is checked: if any tool beyond the named ones is live, the answer is thrown away (lesson claude-cmd-drops-flags).

Outcomes: returns the JSON; raises Failed (a real failure, counts as an attempt) or Paused (a confirmed limit and no
backup answered: progress is kept and the attempt is not counted).
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "pipeline"))
import subscription  # noqa: E402  (classify(): explicit usage-limit wording only; call(): the private worker)

MODEL = os.environ.get("A2_MODEL", "claude-opus-5-6")
KEEP_ENV = ("PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP",
            "COMSPEC", "PATHEXT", "LANG", "CLAUDE_CODE_OAUTH_TOKEN")


class Failed(Exception):
    """A real failure: counts towards the step's attempt cap."""


class Paused(Exception):
    """Confirmed subscription limit and no backup answered: keep progress, do not count an attempt."""


# ------------------------------------------------------------------ a small JSON-schema check (the subset we use)
def check(obj, schema, where="answer"):
    t = schema.get("type")
    if "enum" in schema and obj not in schema["enum"]:
        raise Failed(f"{where}: {obj!r} is not one of the allowed values")
    if t == "object":
        if not isinstance(obj, dict):
            raise Failed(f"{where}: not an object")
        for k in schema.get("required", []):
            if k not in obj:
                raise Failed(f"{where}: missing {k}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = set(obj) - set(props)
            if extra:
                raise Failed(f"{where}: unexpected {sorted(extra)}")
        for k, v in obj.items():
            if k in props:
                check(v, props[k], f"{where}.{k}")
    elif t == "array":
        if not isinstance(obj, list):
            raise Failed(f"{where}: not a list")
        if len(obj) < schema.get("minItems", 0) or len(obj) > schema.get("maxItems", 10 ** 9):
            raise Failed(f"{where}: {len(obj)} items is out of range")
        for i, v in enumerate(obj):
            check(v, schema.get("items", {}), f"{where}[{i}]")
    elif t == "string":
        if not isinstance(obj, str) or len(obj) < schema.get("minLength", 0) or len(obj) > schema.get("maxLength", 10 ** 9):
            raise Failed(f"{where}: not a string of the right length")
    elif t in ("number", "integer"):
        if isinstance(obj, bool) or not isinstance(obj, (int, float)) or (t == "integer" and not isinstance(obj, int)):
            raise Failed(f"{where}: not a number")
        if obj < schema.get("minimum", -1e18) or obj > schema.get("maximum", 1e18):
            raise Failed(f"{where}: {obj} is out of range")
    elif t == "boolean" and not isinstance(obj, bool):
        raise Failed(f"{where}: not true or false")
    return obj


# ------------------------------------------------------------------ Claude Code
def _claude_cmd():
    """The command that starts Claude Code. A2_CLAUDE_CMD (a JSON list) swaps in a stand-in for tests."""
    if os.environ.get("A2_CLAUDE_CMD"):
        return json.loads(os.environ["A2_CLAUDE_CMD"])
    b = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if not b:
        raise Failed("Claude Code is not installed")
    return [b]


# Built-in tools the cloud login switches on even with --tools set (seen 2026-12-23 on the first cloud run; the local
# login does not show them). Denied by name; the tool lock below still throws away any answer if another one appears.
DENY = ("Monitor", "PushNotification", "RemoteTrigger", "DesignSync", "Bash", "PowerShell", "Write", "Edit",
        "NotebookEdit", "Agent", "Task", "CronCreate", "ScheduleWakeup")


def claude(prompt, schema, images=(), tools=(), turns=12, timeout=1800, log=None):
    """Returns ("ok", obj) | ("quota", None) | ("error", reason)."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") and not os.environ.get("A2_LOCAL_LOGIN"):
        return "error", "Claude subscription login missing"
    content = [{"type": "text", "text": prompt}]
    for p in images:
        data = Path(p).read_bytes()
        media = "image/png" if str(p).lower().endswith(".png") else "image/jpeg"
        content.append({"type": "image", "source": {"type": "base64", "media_type": media,
                                                    "data": base64.b64encode(data).decode("ascii")}})
    msg = json.dumps({"type": "user", "message": {"role": "user", "content": content}})
    cmd = [*_claude_cmd(), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--model", MODEL, "--tools", ",".join(tools), "--json-schema", json.dumps(schema), "--max-turns",
           str(turns), "--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands"]
    deny = [x for x in DENY if x not in tools]
    if deny:
        cmd += ["--disallowedTools", *deny]
    if tools:
        cmd += ["--allowedTools", *tools]
    env = {k: v for k, v in os.environ.items() if k in KEEP_ENV}
    with tempfile.TemporaryDirectory(prefix="a2-agent-") as cwd:
        try:
            p = subprocess.run(cmd, input=msg + "\n", capture_output=True, text=True, encoding="utf-8",
                               errors="replace", cwd=cwd, env=env, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "error", f"timed out after {timeout} s"
    if log:
        Path(log).write_text(p.stdout, encoding="utf-8")
    lines = p.stdout.splitlines()
    events = []
    for ln in lines:
        try:
            events.append(json.loads(ln))
        except ValueError:
            pass
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), None)
    if init is not None:
        live = set(init.get("tools") or []) - {"StructuredOutput"}
        if not live <= set(tools):
            return "error", f"tool lock failed: {sorted(live - set(tools))} were live"
        if init.get("mcp_servers"):
            return "error", "tool lock failed: MCP servers were live"
    rc = subscription.classify(lines, p.returncode)
    if rc == 75:
        return "quota", None
    if rc != 0:
        res = subscription.final_result(lines)
        return "error", str(res.get("result") or res.get("errors") or p.stderr[-300:] or "no result")[:300]
    if init is None:
        return "error", "no startup report, so the tool lock could not be checked"
    res = subscription.final_result(lines)
    obj = res.get("structured_output")
    if obj is None:
        try:
            obj = json.loads(res.get("result", ""))
        except ValueError:
            return "error", "no structured answer"
    return "ok", obj


RELAY_LIMIT = 56_000   # private_relay sends a request inline only under 60 000 base64 characters; AI jobs have no
                       # write token for its larger-attachment route, so pictures are shrunk to fit


def relay_size(text, images):
    import zlib
    body = json.dumps({"prompt": text, "images": [base64.b64encode(Path(p).read_bytes()).decode() for p in images],
                       "search": True}, ensure_ascii=False).encode()
    return len(base64.b64encode(b"x" * 28 + zlib.compress(body)))


def _sheet_key(images):
    import hashlib
    return hashlib.sha256(b"".join(hashlib.sha256(Path(p).read_bytes()).digest() for p in images)).hexdigest()


def make_sheets(images, dest):
    from PIL import Image
    dest.mkdir(exist_ok=True, parents=True)
    ims = []
    for p in images:
        with Image.open(p) as source:
            ims.append(source.convert("RGB"))
    cols = min(4, len(ims))
    rows = (len(ims) + cols - 1) // cols
    for w, q in ((200, 55), (160, 45), (120, 40), (96, 35)):
        h = int(w * ims[0].height / ims[0].width)
        sheet = Image.new("RGB", (cols * w, rows * h), "white")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
        sheet.save(dest / f"{w}.jpg", quality=q)
    (dest / "manifest.json").write_text(json.dumps({
        "frames": _sheet_key(images), "sheets": _sheet_key([dest / f"{w}.jpg" for w in (200,160,120,96)])
    }), encoding="utf-8")


def prepare_panel(look, shots):
    if shots:
        make_sheets([look / "frames" / x["file"] for x in shots], look / "panel-sheets")


def fit_pictures(text, images, workdir):
    """Build carries hash-bound contact sheets to the isolated, Pillow-free judge."""
    if not images:
        return [], text
    dest = Path(images[0]).parent.parent / "panel-sheets"
    if not (dest / "manifest.json").is_file():
        dest = Path(workdir) / "sheets"
        make_sheets(images, dest)
    paths = [dest / f"{w}.jpg" for w in (200,160,120,96)]
    if json.loads((dest / "manifest.json").read_bytes()) != {
            "frames": _sheet_key(images), "sheets": _sheet_key(paths)}:
        raise RuntimeError("contact sheet does not match the review inputs")
    cols = min(4, len(images))
    note = text + f"\n\n(The pictures come as ONE contact sheet: image k is in reading order, left to right, {cols} per row.)"
    for out in paths:
        if relay_size(note, [out]) <= RELAY_LIMIT:
            return [out], note
    raise RuntimeError("visual evidence cannot fit the inline relay, keep the full frames for desktop review")


def backup(prompt, schema, images=(), search=False):
    """The private worker (Grok, then Codex). Data only."""
    text = (prompt + "\n\nReturn only one JSON object, no markdown fences, that matches this JSON schema exactly:\n"
            + json.dumps(schema))
    with tempfile.TemporaryDirectory(prefix="a2-relay-") as tmp:
        imgs, text = fit_pictures(text, list(images), tmp)
        out = subscription.call(text, images=tuple(str(p) for p in imgs), search=search, require_object=True)
    out = out.strip()
    if out.startswith("```"):
        out = out.strip("`").split("\n", 1)[-1]
    return json.loads(out)


def run(name, prompt, schema, images=(), tools=(), search=False, turns=12, timeout=1800, logdir=None):
    """Returns (obj, provider). Raises Failed or Paused."""
    # Only the second, already budgeted correction turn can use the dedicated repair worker.
    import re
    if re.fullmatch(r"(?:write2|script2|stage[1-9][0-9]*_2)",name) and not images:
        import followup
        if followup.available() and ("Fix this earlier draft" in prompt or "Fix your earlier answer" in prompt):
            try:
                return followup.correction(name,prompt,schema,search), "codex-repair"
            except Exception as exc:
                print("::warning::Private follow-up unavailable",type(exc).__name__)
                raise Failed("No usable correction. Original rejection stands.") from None
    log = Path(logdir) / f"{name}.jsonl" if logdir else None
    status, val = claude(prompt, schema, images, tools, turns, timeout, log)
    if status == "ok":
        return check(val, schema, name), "claude"
    if status == "error":
        raise Failed(f"{name}: {val}")
    print(f"::warning::{name}: Claude subscription limit confirmed; asking the private worker (Grok, then Codex).")
    if not os.environ.get("SUBSCRIPTION_DISPATCH_TOKEN"):
        raise Paused(f"{name}: Claude limit reached and the private worker is not set up here")
    try:
        obj = backup(prompt, schema, images, search)
    except Exception as e:  # every backup provider unavailable or unusable: pause, keep progress
        raise Paused(f"{name}: Claude limit reached and the private worker gave no usable answer ({str(e)[:160]})")
    return check(obj, schema, name), "backup"   # an answer that does not fit is a real failure, counted
