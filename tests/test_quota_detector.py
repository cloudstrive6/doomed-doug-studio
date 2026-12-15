"""Only an explicit usage limit is subscription quota, and the retired workflows cannot run AI on a schedule.
Offline: the Claude CLI is faked and `python -m studio notify` is blocked. Run: python tests/test_quota_detector.py"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import subscription as sub  # noqa: E402


def stream(result, err=True):
    return [json.dumps({"type": "result", "is_error": err, "result": result})]


class Detector(unittest.TestCase):
    def test_explicit_usage_limit_wording_is_quota(self):
        for msg in ["You've hit your session limit", "You've hit your weekly limit · resets Dec 18",
                    "Claude AI usage limit reached|1765800000", "usage limit reached", "Usage limit hit",
                    "subscription limit reached", "limit · resets 3pm"]:
            self.assertTrue(sub.limit_hit(stream(msg)), msg)
            self.assertEqual(sub.classify(stream(msg), 1), 75, msg)

    def test_ordinary_errors_are_not_quota(self):
        for msg in ["rate_limit", "API Error: 429 rate_limit_error", "Rate limited, retry in 20s", "limit reached",
                    "context limit reached", "output size limit exceeded", "max turns reached", "Invalid login",
                    "request timed out", "overloaded_error"]:
            self.assertFalse(sub.limit_hit(stream(msg)), msg)
            self.assertEqual(sub.classify(stream(msg), 1), 1, msg)

    def test_a_clean_result_or_no_result_is_not_quota(self):
        self.assertFalse(sub.limit_hit(stream("hit your limit", err=False)))
        self.assertFalse(sub.limit_hit([]))
        self.assertFalse(sub.limit_hit(["not json"]))


@unittest.skipUnless(shutil.which("bash"), "bash not available")
class RunScript(unittest.TestCase):
    def run_script(self, result):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        calls, notes = tmp / "claude.log", tmp / "notify.log"
        claude = bin_dir / "claude"
        claude.write_text("#!/usr/bin/env bash\necho x >> \"$FAKE_LOG\"\ncat <<'EOF'\n"
                          + json.dumps({"type": "result", "is_error": True, "result": result}) + "\nEOF\nexit 1\n")
        py = bin_dir / "python"      # `python -m studio notify` would reach Telegram: log it instead
        py.write_text("#!/usr/bin/env bash\nif [ \"$1\" = \"-m\" ] && [ \"$2\" = \"studio\" ]; then echo \"$*\" >> \"$NOTE_LOG\"; exit 0; fi\n"
                      f"exec \"{Path(sys.executable).as_posix()}\" \"$@\"\n")
        for f in (claude, py):
            f.chmod(f.stat().st_mode | stat.S_IEXEC)
        env = {k: v for k, v in os.environ.items() if k not in ("SUBSCRIPTION_DISPATCH_TOKEN", "ANTHROPIC_API_KEY",
                                                                  "ANTHROPIC_API_KEY_BACKUP")}
        env.update(PATH=str(bin_dir) + os.pathsep + env["PATH"], CLAUDE_CODE_OAUTH_TOKEN="fake",
                   FAKE_LOG=str(calls), NOTE_LOG=str(notes))
        r = subprocess.run(["bash", str(ROOT / "pipeline" / "claude_run.sh"), str(tmp / "o.jsonl"), "3", "p"],
                           cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
        return r, calls.read_text().count("x") if calls.exists() else 0, notes.read_text() if notes.exists() else ""

    def test_plain_rate_limit_is_returned_as_an_ordinary_failure(self):
        r, calls, notes = self.run_script("API Error: 429 rate_limit_error")
        self.assertEqual((r.returncode, calls, notes), (1, 1, ""))        # claude's own exit code, no quota path
        self.assertNotIn("usage limit hit", r.stdout.lower())

    def test_confirmed_limit_takes_the_quota_path_and_never_uses_a_paid_key(self):
        r, calls, notes = self.run_script("You've hit your weekly limit")
        self.assertEqual((r.returncode, calls), (1, 1))
        self.assertIn("Claude subscription usage limit hit", r.stdout)
        self.assertIn("notify", notes)


class RetiredPaths(unittest.TestCase):
    """produce, compile and remake_shorts are retired (2026-12-01): manual dispatch only, never scheduled, and tick.yml
    never starts them."""
    def triggers(self, name):
        text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
        block = re.search(r"^on:\s*\n((?:[ \t]+.*\n|\s*\n)+)", text, re.M).group(1)
        return set(re.findall(r"^  ([a-z_]+):", block, re.M))

    def test_no_schedule_or_automatic_trigger(self):
        for name in ("produce.yml", "compile.yml", "remake_shorts.yml"):
            self.assertEqual(self.triggers(name), {"workflow_dispatch"}, name)

    def test_tick_never_dispatches_them(self):
        code = "\n".join(line for line in (ROOT / ".github/workflows/tick.yml").read_text(encoding="utf-8").splitlines()
                         if not line.lstrip().startswith("#"))
        for name in ("produce.yml", "compile.yml", "remake_shorts.yml"):
            self.assertNotIn(name, code)

    def test_no_other_workflow_dispatches_them(self):
        for f in (ROOT / ".github" / "workflows").glob("*.yml"):
            if f.name in ("produce.yml", "compile.yml", "remake_shorts.yml"):
                continue
            for line in f.read_text(encoding="utf-8").splitlines():
                if not line.lstrip().startswith("#"):
                    self.assertNotRegex(line, r"workflow run (produce|compile|remake_shorts)\.yml", f.name)


if __name__ == "__main__":
    unittest.main()
