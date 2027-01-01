"""Controlled handoff between subscriptions. Never publish or advance a research gate."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys


# Only explicit usage-limit wording is a subscription quota: "You've hit your ... limit", "usage limit reached"
# (also "Claude AI usage limit reached"), "weekly/session/subscription limit reached", "limit · resets ...".
# A plain `rate_limit`, an HTTP 429, "context limit reached" or a timeout is NOT quota (owner rule, 2026-12-10).
LIMIT = re.compile(r"hit your (?:[\w -]{0,35})limit\b|usage limit (?:hit|reached|exceeded)|(?:weekly|session|subscription) limit (?:reached|hit|exceeded)|limit [·•] resets", re.I)


def final_result(lines):
    last = {}
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            last = event
    return last


def classify(lines, rc):
    last = final_result(lines)
    if not last.get("is_error"):
        return 0 if last and rc == 0 else 1
    msg = str(last.get("result", "")) + " " + str(last.get("errors", ""))
    if LIMIT.search(msg):
        return 75
    return 1


def limit_hit(lines):
    """True when the stream ended on a confirmed usage limit (used by claude_run.sh)."""
    last = final_result(lines)
    text = str(last.get("result", "")) + " " + str(last.get("errors", ""))
    return bool((last.get("is_error") or not last) and LIMIT.search(text))


def read(path):
    return Path(path).read_text(encoding="utf-8")


def call(prompt, images=(), search=False, require_object=False):
    if not os.environ.get("SUBSCRIPTION_DISPATCH_TOKEN"):
        raise RuntimeError("Private subscription dispatch not configured")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from private_relay import ask
    result = ask(prompt, images=images, search=search, timeout=360, **({"require_object":True} if require_object else {}))
    if not isinstance(result, str) or not result.strip():
        raise RuntimeError("Private worker did not return usable output")
    return result.strip()


def primary(out, turns, prompt):
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise RuntimeError("Claude subscription login missing")
    env = {k: v for k, v in os.environ.items() if k not in (
        "ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY_BACKUP", "OPENAI_API_KEY", "SUBSCRIPTION_DISPATCH_TOKEN",
        "RELAY_SOURCE_TOKEN")}
    with open(out, "w", encoding="utf-8") as log:
        proc = subprocess.run(["claude", "-p", prompt, "--dangerously-skip-permissions", "--max-turns",
                               str(turns), "--output-format", "stream-json", "--verbose"],
                              env=env, stdin=subprocess.DEVNULL, stdout=log)
    return classify(read(out).splitlines(), proc.returncode)


def route(rc, stage):
    if rc != 75:
        return rc
    print("::warning::Claude subscription quota confirmed. Requesting the private subscription worker.")
    if stage == "smoke":
        if call("Reply with exactly DOUG_SUBSCRIPTION_OK") != "DOUG_SUBSCRIPTION_OK":
            raise RuntimeError("Unexpected subscription acknowledgment")
        print("Confirmed quota routing and private worker response.")
        return 0
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import doug_backup
    return doug_backup.run(stage, call)


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage=="monitor" and os.getenv("GITHUB_JOB")=="monitor":
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        import replay35
        if json.loads(read("data/monitor/agent_issues.json"))==[{"key":replay35.KEY}]:
            sys.exit(replay35.run())
    if stage == "is-limit":                       # exit 0 only on a confirmed usage limit in a stream-json file
        sys.exit(0 if limit_hit(read(sys.argv[2]).splitlines()) else 1)
    if stage == "smoke":
        rc = classify(['{"type":"result","is_error":true,"result":"Usage limit reached"}'], 1)
        if rc != 75:
            raise SystemExit("Quota classification failed")
    else:
        rc = primary(*sys.argv[2:])
    sys.exit(route(rc, stage))
