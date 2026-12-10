"""Offline routing, resume, source and gate tests. No real model or media commands."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import subscription as sub
import doug_backup as backup


class Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)

    def test_only_quota(self):
        for result, error, rc, expected in (
            ("hit your weekly limit", True, 1, 75), ("Usage limit reached", True, 0, 75),
            ("quota unknown", True, 1, 1), ("Invalid login", True, 1, 1),
            ("rate_limit", True, 1, 1), ("hit your usage limit", False, 0, 0),
            ("complete", False, 75, 1)):
            line = json.dumps(dict(type="result", result=result, is_error=error))
            self.assertEqual(sub.classify(["invalid", line], rc), expected)
        self.assertEqual(sub.classify([], 75), 1)
        self.assertEqual(sub.classify([], 0), 1)

    def test_no_routing_without_limit(self):
        with patch.object(sub, "call") as call:
            self.assertEqual(sub.route(0, "smoke"), 0)
            self.assertEqual(sub.route(1, "smoke"), 1)
            call.assert_not_called()
            call.return_value = "DOUG_SUBSCRIPTION_OK"
            self.assertEqual(sub.route(75, "smoke"), 0)
            call.assert_called_once()

    def test_private_dispatch(self):
        worker = Mock()
        worker.ask.return_value = " DOUG_SUBSCRIPTION_OK "
        with patch.dict(os.environ, SUBSCRIPTION_DISPATCH_TOKEN="offline-test", clear=True), patch.dict(
                sys.modules, private_relay=worker):
            self.assertEqual(sub.route(75, "smoke"), 0)
            worker.ask.assert_called_once_with("Reply with exactly DOUG_SUBSCRIPTION_OK", images=(),
                                               search=False, timeout=360)
            images = [Path("example.jpg")]
            sub.call("review", images)
            worker.ask.assert_called_with("review", images=images, search=False, timeout=360)
            sub.call("facts", search=True)
            worker.ask.assert_called_with("facts", images=(), search=True, timeout=360)

    def test_private_dispatch_closed(self):
        worker = Mock()
        worker.ask.side_effect = ["", RuntimeError("worker failure")]
        with patch.dict(os.environ, SUBSCRIPTION_DISPATCH_TOKEN="offline-test", clear=True), patch.dict(
                sys.modules, private_relay=worker):
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    sub.call("smoke")

    def test_no_dispatch_token(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(RuntimeError):
            sub.call("not used")

    def test_invalid_slug(self):
        with self.assertRaises(RuntimeError):
            backup.folder("../../outside")

    def test_reservation(self):
        backup.save(backup.IDEAS, "| 1 | 7 | What If an Orca Appeared? | ocean | backlog |")
        w, topic = backup.choose()
        self.assertEqual(w.name, "what-if-7")
        self.assertEqual(backup.choose(), (w, topic))
        self.assertFalse(Path(".current_whatif").exists())
        Path("whatif/second-project").mkdir()
        with self.assertRaises(RuntimeError):
            backup.choose()

    def test_bad_sources(self):
        bad = [{"claim": f"Example statement {i}", "urls": ["https://example.org/a", "https://www.example.org/b"]}
               for i in range(20)]
        with self.assertRaises(RuntimeError):
            backup.sources(bad)

    def test_incomplete_review(self):
        with self.assertRaises(RuntimeError):
            backup.score_gate({"hook": 5}, "hook pacing")
        with self.assertRaises(RuntimeError):
            backup.score_gate({"hook": 6}, "hook")
        backup.score_gate({"hook": 4.5}, "hook")

    def test_blocked_response(self):
        with self.assertRaises(RuntimeError):
            backup.ask(Mock(return_value='{"blocked":true}'), "Review", {})

    def test_research_and_screener(self):
        w = Path("whatif/test-project")
        w.mkdir(parents=True)
        backup.save(Path("channel/whatif_bible.md"), "Test")
        backup.save(Path("channel/whatif_title_blocklist.txt"), "Test")
        backup.save(backup.PILOT / "script.md", "Test")
        backup.save(Path("pipeline/prompts/produce_whatif.md"), "## 1. Script\nTest\n## 2.")
        script = "NARRATOR: So, what if " + "word " * 1810 + "\n" + "CARD: one | two | SOURCE: paper\n" * 20
        facts = [{"claim": f"Example statement {i}", "urls": ["https://example.org/a", "https://example.net/b"]}
                 for i in range(20)]
        call = Mock(side_effect=[json.dumps({"script": script, "facts": facts}),
                                 json.dumps({"verdict": "PASS", "report": "example " * 18, "fixes": []})])
        backup.screen(call, w, "test")
        self.assertEqual([c.kwargs["search"] for c in call.call_args_list], [True, True])
        self.assertTrue((w / "script_review.md").read_text().startswith("PASS"))
        self.assertFalse(Path(".current_whatif").exists())

    def test_no_handoff_after_failure(self):
        backup.save(backup.IDEAS, "| 1 | 7 | What If an Orca Appeared? | ocean | backlog |")
        with patch.object(backup, "screen"), patch.object(backup, "stage"), patch.object(
                backup, "prep", side_effect=RuntimeError("preflight")), self.assertRaises(RuntimeError):
            backup.run("create", Mock())
        self.assertFalse(Path(".current_whatif").exists())

    def test_advisory_monitor(self):
        backup.save(Path("data/monitor/agent_issues.json"), [{"kind": "delay", "secret": "private data"}])
        call = Mock(return_value=json.dumps({"report": "Safe example findings. " * 5}))
        self.assertEqual(backup.run("monitor", call), 0)
        self.assertNotIn("private data", call.call_args.args[0])
        self.assertFalse(call.call_args.kwargs["search"])


if __name__ == "__main__":
    unittest.main()
