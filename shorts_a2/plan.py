"""Validate an A2 Short plan (written by an agent) before anything is voiced or drawn.

The plan is untrusted data. Only names from kit.py and numbers inside fixed ranges pass; everything else is refused
with a list of reasons, so the planner can fix it. Usage: py shorts_a2/plan.py <plan.json>  (exit 1 on any problem)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import CREATURES, LABEL_COLORS, POSES, SETS  # noqa: E402

MOTIONS = {"still", "fly", "crawl", "swim", "drop", "grow", "wiggle", "orbit", "pounce"}
CARDS = {"calendar", "counter", "meter", "check", "cross"}
HEX = re.compile(r"#[0-9a-fA-F]{6}")
TEXT_OK = re.compile(r"[A-Za-z0-9 .,!?'%:;()&+/\-\"$]+")  # no em or en dashes, no markup
# Trust rules (2026-12-25, Bryce: "then fix this" after 5 of the last 11 cloud Shorts were blocked by the trust check).
# The channel states facts; it never tells the viewer what to do. Four blocks were advice lines or safety scenes
# (stinger suit, "stay well back", "rubbing them off", LOOK DON'T TOUCH) and one was Doug calmly touching an eel.
ADVICE = re.compile(
    r"\b(you should|you must|you need to|what (does|can|should|will) (help|work|you do)|what to do|how to (treat|stop|avoid)|"
    r"stay (well |far )?(back|away|clear|out)|keep (well |far )?(back|away|clear)|keep (your|a) distance|cover up|wear (a|an|long|thick|gloves|shoes)|"
    r"rub(bing)? (it|them)|brush (it|them)|rinse|wash (it|them|the)|soak|vinegar|ice pack|first aid|treat(ment|ing)?|"
    r"apply|cream|if you (get|are|'re|ever) (stung|bitten|bit|grabbed|attacked)|call (an?|the|for|triple|emergency)|ambulance|"
    r"see a doctor|go to (a |the )?(doctor|hospital)|don'?t touch|never touch|do not touch|look,? (but )?don'?t|safe to|"
    r"it'?s safe|is safe|stay safe|protect yourself|avoid (it|them|being))\b", re.I)
CONTACT = re.compile(
    r"\b(bit|bite|bites|biting|sting|stings|stung|grab|grabs|grabbed|land|lands|landed|touch|touches|wrap|wraps|zap|zaps|"
    r"shock|shocks|attack|attacks|hit|hits|chomp|chomps|clamp|clamps|cling|clings|crawl|crawls|stuck|latch|latches|"
    r"swallow|swallows|snatch|snatches|steal|steals|pinch|pinches|nip|nips|lick|licks|smack|smacks|climb|climbs|ride|rides|"
    r"hitch|hitches|burrow|burrows|lay|lays|inside|on (his|doug)|onto)\b", re.I)
CALM = {"stand", "smile", "point", "scratch", "sleep", "walk"}
SLUG = re.compile(r"a2-\d{4}-[a-z0-9]+(?:-[a-z0-9]+){0,6}")

# Kaltstein script frameworks (Bryce, 2026-12-29: "Yes, add it", after the What If writers were found naming none).
# Source: Bryce-Brain skills/global/virality-team/references/story-and-script-frameworks.md. The courses' last beat is a
# fix or tip; on this channel it is always a true fact, never advice (the trust rules win). Beats in this order.
FRAMEWORKS = {
    "Euphoria, Silent Crash, Forbidden Truth": ("euphoria", "crash", "truth"),
    "Myth, Bust, Science": ("myth", "bust", "science"),
    "Pattern Interrupt, Problem, Curiosity Bridge, Value": ("interrupt", "problem", "bridge", "value"),
}
REHOOK_WINDOW = (0.3, 0.7)   # the Short's mid re-hook sits between 30% and 70% of its lines


def _num(v, lo, hi):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi


def _pt(v):
    return isinstance(v, list) and len(v) == 2 and _num(v[0], -0.2, 1.2) and _num(v[1], -0.2, 1.2)


def _txt(v, n):
    return isinstance(v, str) and 0 < len(v) <= n and TEXT_OK.fullmatch(v) is not None


def fact_ok(f) -> bool:
    """A claim of 12+ characters with two https sources on two different sites (no fragments)."""
    urls = f.get("urls") if isinstance(f, dict) else None
    if not (isinstance(f, dict) and isinstance(f.get("claim"), str) and len(f["claim"]) >= 12 and
            isinstance(urls, list) and len(urls) == 2):
        return False
    parts = [urlsplit(u) for u in urls if isinstance(u, str)]
    return len(parts) == 2 and all(u.scheme == "https" and u.hostname and "." in u.hostname and
                                   not u.fragment and "#" not in u.geturl() for u in parts) \
        and len({u.hostname.removeprefix("www.") for u in parts}) == 2


def check_lines(lines: list, e: list, ids: set | None = None, where: str = "lines") -> int:
    """Every per-line rule (text, kit names, ranges, advice, calm Doug against an animal), shared by Shorts and
    long-form episodes. Appends problems to e and returns the number of spoken words."""
    words = 0
    ids = set() if ids is None else ids
    for i, ln in enumerate(lines):
        w = f"{where}[{i}]"
        if not isinstance(ln, dict):
            e.append(f"{w}: not an object")
            continue
        if not (isinstance(ln.get("id"), str) and re.fullmatch(r"[a-z0-9_]{1,20}", ln["id"])) or ln["id"] in ids:
            e.append(f"{w}.id: unique, a-z 0-9 _")
        ids.add(ln.get("id"))
        if not _txt(ln.get("text"), 160):
            e.append(f"{w}.text: 1 to 160 plain characters (no dashes)")
        else:
            words += len(ln["text"].split())
        sc = ln.get("scene")
        if not isinstance(sc, dict):
            e.append(f"{w}.scene missing")
            continue
        if sc.get("set") not in SETS:
            e.append(f"{w}.scene.set: one of {sorted(SETS)}")
        if "cue" in sc or "beat" in sc:
            if str(ln.get("text","")).split().count(sc.get("cue")) != 1:
                e.append(f"{w}.scene.cue: copy one unique spoken token exactly, including punctuation")
            if sc.get("beat") not in ("duck","impact","move","hold","observe"):
                e.append(f"{w}.scene.beat: duck, impact, move, hold or observe")
        if "zoom" in sc and not _num(sc["zoom"], 1.0, 1.8):
            e.append(f"{w}.scene.zoom: 1.0 to 1.8")
        if "focus" in sc and not _pt(sc["focus"]):
            e.append(f"{w}.scene.focus: [x, y] fractions")
        if "shake" in sc and not isinstance(sc["shake"], bool):
            e.append(f"{w}.scene.shake: true or false")
        dg = sc.get("doug")
        if dg is not None:
            if not isinstance(dg, dict) or dg.get("pose") not in POSES:
                e.append(f"{w}.scene.doug.pose: one of {sorted(POSES)}")
            else:
                for k, lo, hi in (("x", 0.05, 0.95), ("to_x", 0.0, 1.0), ("y", 0.3, 0.95), ("scale", 0.5, 1.8)):
                    if k in dg and not _num(dg[k], lo, hi):
                        e.append(f"{w}.scene.doug.{k}: {lo} to {hi}")
        acts = sc.get("actors", [])
        if not (isinstance(acts, list) and len(acts) <= 4):
            e.append(f"{w}.scene.actors: up to 4")
            acts = []
        for j, a in enumerate(acts):
            aw = f"{w}.scene.actors[{j}]"
            if not isinstance(a, dict) or a.get("kind") not in CREATURES:
                e.append(f"{aw}.kind: one of {sorted(CREATURES)}")
                continue
            if not _pt(a.get("from")) or ("to" in a and not _pt(a["to"])):
                e.append(f"{aw}.from/to: [x, y] fractions")
            if a.get("motion", "still") not in MOTIONS:
                e.append(f"{aw}.motion: one of {sorted(MOTIONS)}")
            if "size" in a and not _num(a["size"], 0.2, 3.5):
                e.append(f"{aw}.size: 0.2 to 3.5")
            if "count" in a and not (isinstance(a["count"], int) and 1 <= a["count"] <= 12):
                e.append(f"{aw}.count: 1 to 12")
            for k in ("color", "color2"):
                if k in a and not (isinstance(a[k], str) and HEX.fullmatch(a[k])):
                    e.append(f"{aw}.{k}: #rrggbb")
            if "label" in a and not _txt(a["label"], 16):
                e.append(f"{aw}.label: up to 16 plain characters")
            if "layer" in a and a["layer"] not in ("back", "front"):
                e.append(f"{aw}.layer: back or front")
        shown = [ln.get("text") or "", str(sc.get("label", "")), str(sc.get("big", "")),
                 str((sc.get("card") or {}).get("value", "") if isinstance(sc.get("card"), dict) else "")]
        shown += [str(a.get("label", "")) for a in acts if isinstance(a, dict)]
        for txt in shown:
            m = ADVICE.search(txt)
            if m:
                e.append(f"{w}: '{m.group(0)}' tells the viewer what to do (advice, a tip, safety step or treatment). "
                         "State a fact instead, or cut it: this channel never gives advice (trust rule 2026-12-25)")
                break
        if isinstance(dg, dict) and dg.get("pose") in POSES:
            dx, dy = dg.get("x", 0.5), dg.get("y", 0.69)
            for j, a in enumerate(acts):
                if not isinstance(a, dict) or a.get("kind") in ("person", "blob") or not _pt(a.get("from")):
                    continue
                pts = [a["from"]] + ([a["to"]] if _pt(a.get("to")) else [])
                near = any(abs(px - dx) < 0.16 and dy - 0.30 < py < dy + 0.03 for px, py in pts)
                if near and dg["pose"] in CALM:
                    why = ("the line says it touches him, so he must look scared" if CONTACT.search(ln.get("text") or "")
                           else "keep it at least 0.16 of the width away from him, or have him react")
                    e.append(f"{w}.scene.doug.pose: Doug is calm ('{dg['pose']}') with the {a['kind']} against him, which "
                             f"reads as safe to touch and a child could copy it; {why} (worry, shock, run or hide) "
                             "(trust rule 2026-12-25)")
                    break
        if "label" in sc and not _txt(sc["label"], 18):
            e.append(f"{w}.scene.label: up to 18 plain characters")
        if "label_color" in sc and sc["label_color"] not in LABEL_COLORS:
            e.append(f"{w}.scene.label_color: one of {sorted(LABEL_COLORS)}")
        if "big" in sc and not _txt(sc["big"], 10):
            e.append(f"{w}.scene.big: up to 10 plain characters")
        c = sc.get("card")
        if c is not None and not (isinstance(c, dict) and c.get("type") in CARDS and
                                  (c.get("value") is None or _txt(str(c["value"]), 14))):
            e.append(f"{w}.scene.card: type one of {sorted(CARDS)}, value up to 14 characters")
        extra = set(sc) - {"set", "cue", "beat", "zoom", "focus", "shake", "doug", "actors", "label", "label_color", "big", "card"}
        if extra:
            e.append(f"{w}.scene: unknown keys {sorted(extra)}")
    return words


def check(p: dict, prefix: str | None = None) -> list[str]:
    e = []
    if not isinstance(p, dict):
        return ["plan is not an object"]
    if not (isinstance(p.get("id"), str) and SLUG.fullmatch(p["id"])):
        e.append("id must look like a2-0002-topic-words")
    elif prefix and not p["id"].startswith(prefix + "-"):
        e.append(f"id must start with {prefix}-")
    if "keywords" in p and not (isinstance(p["keywords"], list) and len(p["keywords"]) <= 8 and
                                all(isinstance(k, str) and re.fullmatch(r"[A-Za-z]{2,20}", k) for k in p["keywords"])):
        e.append("keywords: up to 8 single words")
    extra_top = set(p) - {"id", "title", "description", "caption", "hashtags", "keywords", "facts", "lines", "framework"}
    if extra_top:
        e.append(f"unknown keys {sorted(extra_top)}")
    t = p.get("title")
    if not (isinstance(t, str) and len(t) <= 95 and t.endswith(" #shorts") and _txt(t[:-8], 87)):
        e.append("title: up to 95 plain characters, ending with #shorts")
    for k, n in (("description", 600), ("caption", 400)):
        if not (isinstance(p.get(k), str) and 20 <= len(p[k]) <= n and not re.search(r"[\u2013\u2014<>]", p[k])):
            e.append(f"{k}: 20 to {n} characters, no dashes or markup")
    tags = p.get("hashtags")
    if not (isinstance(tags, list) and 1 <= len(tags) <= 5 and all(isinstance(t, str) and re.fullmatch(r"#[A-Za-z0-9]{2,30}", t)
                                                                    for t in tags) and "#shorts" in tags):
        e.append("hashtags: 1 to 5 tags including #shorts (Bryce's 5-hashtag rule)")
    for k in ("description", "caption"):
        if isinstance(p.get(k), str) and re.search(r"#\w", p[k]):
            e.append(f"{k}: no hashtags inside (they are added from the hashtags list)")
    facts = p.get("facts")
    if not (isinstance(facts, list) and 4 <= len(facts) <= 20):
        e.append("facts: 4 to 20 facts")
    else:
        for i, f in enumerate(facts):
            if not fact_ok(f):
                e.append(f"facts[{i}]: a claim and two https sources on two different sites")
    lines = p.get("lines")
    if not (isinstance(lines, list) and 8 <= len(lines) <= 14):
        return e + ["lines: 8 to 14 lines"]
    words = check_lines(lines, e)
    if "framework" in p:   # required of every new written plan (pipe.cmd_write); older plans have none
        e += check_framework(p["framework"], [[x.get("id") for x in lines if isinstance(x, dict)]])
    if not 95 <= words <= 165:
        e.append(f"narration has {words} words; aim for 110 to 150 (35 to 50 s)")
    first = lines[0].get("scene", {}) if isinstance(lines[0], dict) else {}
    if isinstance(first, dict) and first.get("set") == "studio" and not first.get("actors"):
        e.append("lines[0]: open in the story world with the creature on screen (lesson 2026-12-21: no empty studio opener)")
    return e


def _q(v) -> bool:
    return isinstance(v, str) and 10 <= len(v) <= 160 and v.rstrip().endswith("?") and bool(TEXT_OK.fullmatch(v))


def check_framework(fw, chapters: list[list[str]]) -> list[str]:
    """The writer's Kaltstein map over its line ids. chapters: line ids per chapter (a Short is one chapter).
    Beat one starts on line one (the hook); beats run in the framework's order; a Short has one mid re-hook between
    30% and 70%, an episode one re-hook inside every chapter but the last, never on a chapter's first line; each
    re-hook names the new question it opens; the reward sits in the last two lines."""
    W = "framework"
    if not isinstance(fw, dict):
        return [f"{W}: missing; name the Kaltstein framework and map its beats, re-hook(s) and reward to line ids"]
    e = []
    flat = [i for ch in chapters for i in ch]
    pos = {x: n for n, x in enumerate(flat) if isinstance(x, str)}
    at = lambda v: pos.get(v, -1) if isinstance(v, str) else -1   # plan.json on disk may be hand-edited
    name = fw.get("name")
    if not isinstance(name, str) or name not in FRAMEWORKS:
        return [f"{W}.name: one of {sorted(FRAMEWORKS)}"]
    beats = fw.get("beats")
    want = FRAMEWORKS[name]
    if not (isinstance(beats, list) and [b.get("beat") if isinstance(b, dict) else None for b in beats] == list(want)):
        e.append(f"{W}.beats: exactly {list(want)} in that order, each with the line id it starts on")
    else:
        starts = [at(b.get("from")) for b in beats]
        if starts[0] != 0:
            e.append(f"{W}.beats: the first beat ({want[0]}) is the hook and starts on line one")
        if -1 in starts or starts != sorted(set(starts)):
            e.append(f"{W}.beats: each beat starts on a real line id, later than the beat before")
    rh = fw.get("rehooks")
    if not isinstance(rh, list) or not all(isinstance(r, dict) for r in rh):
        e.append(f"{W}.rehooks: a list of {{line, question}}")
        rh = []
    if len(chapters) == 1:
        n = len(flat)
        lo, hi = REHOOK_WINDOW
        if len(rh) != 1:
            e.append(f"{W}.rehooks: exactly one mid re-hook in a Short")
        elif not (n and lo <= at(rh[0].get("line")) / n <= hi):
            e.append(f"{W}.rehooks: the re-hook line sits between {int(lo * 100)}% and {int(hi * 100)}% of the lines")
    else:
        if len(rh) != len(chapters) - 1:
            e.append(f"{W}.rehooks: one re-hook in every chapter but the last ({len(chapters) - 1})")
        else:
            for c, r in enumerate(rh):
                ch = chapters[c]
                if not isinstance(r.get("line"), str) or r.get("line") not in ch[1:]:
                    e.append(f"{W}.rehooks[{c}]: a line of chapter {c + 1}, not its first line")
    for k, r in enumerate(rh):
        if not _q(r.get("question")):
            e.append(f"{W}.rehooks[{k}].question: the real new question it opens, 10 to 160 plain characters ending in ?")
    if not isinstance(fw.get("reward"), str) or fw.get("reward") not in flat[-2:]:
        e.append(f"{W}.reward: the line id of the payoff, one of the last two lines")
    extra = set(fw) - {"name", "beats", "rehooks", "reward"}
    if extra:
        e.append(f"{W}: unknown keys {sorted(extra)}")
    return e


def framework_schema() -> dict:
    S_ = {"type": "string", "minLength": 1, "maxLength": 160}
    return {"type": "object", "additionalProperties": False, "required": ["name", "beats", "rehooks", "reward"],
            "properties": {
                "name": {"type": "string", "enum": sorted(FRAMEWORKS)},
                "beats": {"type": "array", "minItems": 3, "maxItems": 4, "items": {
                    "type": "object", "additionalProperties": False, "required": ["beat", "from"],
                    "properties": {"beat": {"type": "string", "enum": sorted({b for v in FRAMEWORKS.values() for b in v})},
                                   "from": S_}}},
                "rehooks": {"type": "array", "minItems": 1, "maxItems": 10, "items": {
                    "type": "object", "additionalProperties": False, "required": ["line", "question"],
                    "properties": {"line": S_, "question": S_}}},
                "reward": S_}}


def schema() -> dict:
    """JSON schema for the writer's structured answer, built from the kit's own name lists so they never drift."""
    S_ = lambda n=None, x=None: {"type": "string", **({"minLength": n} if n else {}), **({"maxLength": x} if x else {})}
    N = lambda lo, hi: {"type": "number", "minimum": lo, "maximum": hi}
    pt = {"type": "array", "items": N(-0.2, 1.2), "minItems": 2, "maxItems": 2}
    actor = {"type": "object", "additionalProperties": False, "required": ["kind", "from"], "properties": {
        "kind": {"type": "string", "enum": sorted(CREATURES)}, "from": pt, "to": pt,
        "motion": {"type": "string", "enum": sorted(MOTIONS)}, "size": N(0.2, 3.5), "count": {"type": "integer", "minimum": 1, "maximum": 12},
        "color": S_(7, 7), "color2": S_(7, 7), "label": S_(1, 16), "layer": {"type": "string", "enum": ["back", "front"]}}}
    scene = {"type": "object", "additionalProperties": False, "required": ["set","cue","beat"], "properties": {
        "cue": S_(1,160), "beat": {"type":"string","enum":["duck","impact","move","hold","observe"]},
        "set": {"type": "string", "enum": sorted(SETS)}, "zoom": N(1.0, 1.8), "focus": pt, "shake": {"type": "boolean"},
        "doug": {"type": "object", "additionalProperties": False, "required": ["pose"], "properties": {
            "pose": {"type": "string", "enum": sorted(POSES)}, "x": N(0.05, 0.95), "to_x": N(0.0, 1.0), "y": N(0.3, 0.95),
            "scale": N(0.5, 1.8)}},
        "actors": {"type": "array", "items": actor, "maxItems": 4}, "label": S_(1, 18),
        "label_color": {"type": "string", "enum": sorted(LABEL_COLORS)}, "big": S_(1, 10),
        "card": {"type": "object", "additionalProperties": False, "required": ["type"], "properties": {
            "type": {"type": "string", "enum": sorted(CARDS)}, "value": S_(1, 14)}}}}
    return {"type": "object", "additionalProperties": False,
            "required": ["id", "title", "description", "caption", "hashtags", "keywords", "facts", "framework", "lines"],
            "properties": {
                "framework": framework_schema(),
                "id": S_(8, 60), "title": S_(10, 95), "description": S_(20, 600), "caption": S_(20, 400),
                "hashtags": {"type": "array", "items": S_(3, 31), "minItems": 1, "maxItems": 5},
                "keywords": {"type": "array", "items": S_(2, 20), "maxItems": 8},
                "facts": {"type": "array", "minItems": 4, "maxItems": 20, "items": {
                    "type": "object", "additionalProperties": False, "required": ["claim", "urls"], "properties": {
                        "claim": S_(12, 400), "urls": {"type": "array", "items": S_(10, 500), "minItems": 2, "maxItems": 2}}}},
                "lines": {"type": "array", "minItems": 8, "maxItems": 14, "items": {
                    "type": "object", "additionalProperties": False, "required": ["id", "text", "scene"], "properties": {
                        "id": S_(1, 20), "text": S_(1, 160), "scene": scene}}}}}


def kit_text() -> str:
    """The kit's vocabulary for the writer's brief."""
    return "\n".join([
        "- set (the background): " + ", ".join(sorted(SETS)),
        "- doug.pose: " + ", ".join(sorted(POSES)) + " (walk and run move Doug from x to to_x)",
        "- actors[].kind: " + ", ".join(sorted(CREATURES)) +
        " (beast is a generic four-legged animal coloured to suit; blob is a microbe or cell; person is another stick person;"
        " snake has a forked tongue, so use it only for real snakes; eel is any eel, electric eels included)",
        "- actors[].motion: " + ", ".join(sorted(MOTIONS)) + " (fly, crawl, swim, drop and pounce move from 'from' to 'to'; "
        "orbit circles near 'from'; grow scales up; wiggle shakes)",
        "- scene.card.type: " + ", ".join(sorted(CARDS)) + " (calendar shows value; counter counts up to the number in value; "
        "meter fills to a percent value like 80%; check and cross show a big tick or cross with value under it)",
        "- scene.label: 1 to 3 words in a chip at the top; label_color: " + ", ".join(sorted(LABEL_COLORS)),
        "- scene.big: one shouty word (max 2 per Short); scene.shake: camera shake; scene.zoom 1.0 to 1.8 slow push-in toward focus [x, y]",
    ])


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    errs = check(plan)
    for x in errs:
        print("PLAN:", x)
    print("SUMMARY:", "PASS" if not errs else f"FAIL {len(errs)} problem(s)")
    sys.exit(1 if errs else 0)
