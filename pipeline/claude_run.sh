#!/usr/bin/env bash
# Run one headless Claude Code step on the Max subscription (CLAUDE_CODE_OAUTH_TOKEN).
# On a confirmed usage limit, never use a paid Anthropic API key. Prefer the private
# subscription worker (Grok then Codex) via SUBSCRIPTION_DISPATCH_TOKEN.
# Free-form shell Claude steps cannot resume on the data-only worker; those retired
# workflows must stop cleanly. Active What If / growth / monitor paths use
# pipeline/subscription.py with structured doug_backup stages instead.
#   pipeline/claude_run.sh <out.jsonl> <max_turns> <prompt>
set -uo pipefail
out=$1; turns=$2; prompt=$3

run() {
  claude -p "$prompt" --dangerously-skip-permissions --max-turns "$turns" \
    --output-format stream-json --verbose < /dev/null > "$out"
}

limit_hit() {  # the final stream-json "result" line says the run ended on a usage limit
  python - "$out" <<'EOF'
import json, re, sys
last = {}
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    try:
        d = json.loads(line)
    except ValueError:
        continue
    if d.get("type") == "result":
        last = d
text = str(last.get("result", "")) + " " + str(last.get("errors", ""))
hit = re.search(r"hit your .{0,30}limit|usage limit|limit reached|limit · resets|rate_limit", text, re.I)
sys.exit(0 if (last.get("is_error") or not last) and hit else 1)
EOF
}

if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
  ( unset ANTHROPIC_API_KEY ANTHROPIC_API_KEY_BACKUP; run ); rc=$?
  limit_hit || exit $rc
  echo "Claude subscription usage limit hit."
  cp "$out" "${out%.jsonl}.subscription.jsonl"
fi

if [ -n "${ANTHROPIC_API_KEY_BACKUP:-}${ANTHROPIC_API_KEY:-}" ]; then
  echo "::warning::Paid Anthropic API backup is disabled. Use SUBSCRIPTION_DISPATCH_TOKEN (Grok then Codex)."
fi

if [ -z "${SUBSCRIPTION_DISPATCH_TOKEN:-}" ]; then
  python -m studio notify "⛔ Claude usage limit hit and private subscription dispatch is not set; step skipped. ${RUN_URL:-}" || true
  exit 1
fi

python -m studio notify "Claude limit confirmed. Free-form Claude shell steps cannot continue on the private Grok/Codex worker; use a structured subscription.py stage (What If path) or stop. ${RUN_URL:-}" || true
echo "::error::Claude limit on a free-form shell step. Wire a structured subscription.py backup, or run the live What If workflow."
exit 1
