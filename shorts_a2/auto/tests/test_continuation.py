import sys
import json
import unittest
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import continuation as c


class Resume(unittest.TestCase):
    def setUp(self):
        self.s = dict(num=3, prefix="a2-0003", created="2026-12-31", step="reserved",
                      log=["time paused at write: write1: Claude limit reached and the private worker gave no usable answer"])
        self.ctx = dict(stage="write", lessons=["one"])
        cp = c.checkpoint(self.s, self.ctx)
        self.data = {"checkpoint": cp, "plan": {"id": 3}, "factcheck": {"verdict": "PASS"}}
        self.store = {"continuation/" + cp + ".json": json.dumps(self.data).encode()}

    def test_resume_twice(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "ctx.json"
            f.write_text(json.dumps(self.ctx))
            for _ in range(2):
                self.assertEqual(c.resume(self.store, "", self.s, f, "write"), "build")
                self.assertEqual(c.draft(self.store, "", self.s, self.ctx, d)[0]["id"], 3)
            self.assertEqual(c.resume(self.store, "", self.s, f, "judge"), "judge")

    def test_no_unrelated_or_stale_resume(self):
        for change in [dict(log=[]), dict(log=["timeout"]), dict(step="ready"), dict(created="later"),
                       dict(prefix="ep-0003"), dict(num=4)]:
            self.assertIsNone(c.load(self.store, "", {**self.s, **change}, self.ctx))
        self.assertIsNone(c.load(self.store, "", self.s, dict(self.ctx, lessons=[])))
        self.assertIsNone(c.load(dict.fromkeys(self.store, b'{}'), "", self.s, self.ctx))

    def test_review_match(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "frame.jpg"
            p.write_bytes(b"frame")
            args = ("panel", "prompt", {}, [p])
            cache = {c.identity(*args): dict(answer=7, provider="codex")}
            run = c.reviewer(cache, lambda *a, **kw: "fresh", lambda x, *_: x + 1)
            self.assertEqual(run(*args), (8, "codex"))
            self.assertEqual(run("panel", "other", {}, [p]), "fresh")
            p.write_bytes(b"changed")
            self.assertEqual(run(*args), "fresh")

    def test_renderer_record(self):
        import pipe
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wf" / "plan.json"
            path.parent.mkdir()
            path.write_text('{"direction":"field","scenes_module":"wfkit"}')
            self.assertEqual(pipe.renderer_record(tmp, "wf")["version"], "V6")
            self.assertNotIn("version", pipe.renderer_record(tmp, "a2"))
            path.write_text('{"direction":"classic","scenes_module":"wfkit"}')
            self.assertNotIn("version", pipe.renderer_record(tmp, "wf"))

    def test_clean_only_page_links_before_review(self):
        import pipe
        doc = "https://example.org/paper.pdf"
        urls = [doc + "#page=6", doc + "#foo", doc + "#x#page=2", None]
        draft = {"facts": [{"urls": list(urls)}]}
        pipe.clean_page_links(draft)
        self.assertEqual(draft["facts"][0]["urls"], [doc] + urls[1:])
