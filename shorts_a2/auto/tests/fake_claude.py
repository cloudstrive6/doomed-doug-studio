"""Stand-in for Claude Code in tests: prints a stream-json run. Usage: fake_claude.py <mode> [claude args...]
Modes: ok, quota, ratelimit, error, extratool, mcp, noinit."""
import json
import sys

mode = sys.argv[1]
args = sys.argv[2:]
sys.stdin.read()
tools = args[args.index("--tools") + 1].split(",") if "--tools" in args else []
tools = [t for t in tools if t]
init = {"type": "system", "subtype": "init", "tools": tools + ["StructuredOutput"], "mcp_servers": []}
if mode == "extratool":
    init["tools"].append("Bash")
if mode == "mcp":
    init["mcp_servers"] = [{"name": "x", "status": "connected"}]
if mode != "noinit":
    print(json.dumps(init))
if mode in ("ok", "extratool", "mcp", "noinit"):
    print(json.dumps({"type": "result", "is_error": False, "result": "", "structured_output": {"answer": "yes"}}))
    sys.exit(0)
if mode == "quota":
    print(json.dumps({"type": "result", "is_error": True, "result": "Claude AI usage limit reached|1766400000"}))
    sys.exit(1)
if mode == "ratelimit":
    print(json.dumps({"type": "result", "is_error": True, "result": "API Error: 429 rate_limit_error"}))
    sys.exit(1)
print(json.dumps({"type": "result", "is_error": True, "result": "something unrelated broke"}))
sys.exit(1)
