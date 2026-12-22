"""Tests for the A2 Shorts cloud pipeline: provider hand-overs, attempt caps, resume, and duplicate-safe posting.

Run: py -m unittest discover -s shorts_a2/auto/tests -v   (from the studio folder; no network, no keys, no AI)
"""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent))
os.environ["A2_NO_NOTIFY"] = "1"
os.environ["A2_FORCE"] = "1"

import agent  # noqa: E402
import pipe  # noqa: E402
import store as S  # noqa: E402

SCHEMA = {"type": "object", "required": ["answer"], "properties": {"answer": {"type": "string", "enum": ["yes"]}}}
BOX = HERE / "fixture_plan.json"


def fake(mode):
    os.environ["A2_CLAUDE_CMD"] = json.dumps([sys.executable, str(HERE / "fake_claude.py"), mode])


class Env(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["A2_STORE"] = "dir:" + self.tmp.name
        os.environ["A2_LOCAL_LOGIN"] = "1"
        os.environ.pop("SUBSCRIPTION_DISPATCH_TOKEN", None)
        self.st = S.open_store()
        self._backup = agent.backup

    def tearDown(self):
        agent.backup = self._backup
        os.environ.pop("A2_CLAUDE_CMD", None)
        self.tmp.cleanup()


class Providers(Env):
    """Normal success, confirmed quota, unrelated error, all providers unavailable, each hand-over."""

    def test_success_uses_claude(self):
        fake("ok")
        obj, prov = agent.run("t", "hi", SCHEMA)
        self.assertEqual((obj, prov), ({"answer": "yes"}, "claude"))

    def test_quota_hands_to_private_worker(self):
        fake("quota")
        os.environ["SUBSCRIPTION_DISPATCH_TOKEN"] = "x"
        agent.backup = lambda *a, **k: {"answer": "yes"}
        self.assertEqual(agent.run("t", "hi", SCHEMA)[1], "backup")

    def test_rate_limit_is_not_quota(self):
        fake("ratelimit")
        os.environ["SUBSCRIPTION_DISPATCH_TOKEN"] = "x"
        called = []
        agent.backup = lambda *a, **k: called.append(1)
        with self.assertRaises(agent.Failed):
            agent.run("t", "hi", SCHEMA)
        self.assertEqual(called, [])

    def test_unrelated_error_fails_without_backup(self):
        fake("error")
        os.environ["SUBSCRIPTION_DISPATCH_TOKEN"] = "x"
        called = []
        agent.backup = lambda *a, **k: called.append(1)
        with self.assertRaises(agent.Failed):
            agent.run("t", "hi", SCHEMA)
        self.assertEqual(called, [])

    def test_quota_without_worker_pauses(self):
        fake("quota")
        with self.assertRaises(agent.Paused):
            agent.run("t", "hi", SCHEMA)

    def test_all_providers_unavailable_pauses(self):
        fake("quota")
        os.environ["SUBSCRIPTION_DISPATCH_TOKEN"] = "x"

        def down(*a, **k):
            raise RuntimeError("Private worker did not return usable output")
        agent.backup = down
        with self.assertRaises(agent.Paused):
            agent.run("t", "hi", SCHEMA)

    def test_backup_answer_that_does_not_fit_is_counted(self):
        fake("quota")
        os.environ["SUBSCRIPTION_DISPATCH_TOKEN"] = "x"
        agent.backup = lambda *a, **k: {"answer": "no"}
        with self.assertRaises(agent.Failed):
            agent.run("t", "hi", SCHEMA)

    def test_pictures_fit_the_private_worker(self):
        from PIL import Image
        imgs = []
        for i in range(12):
            p = Path(self.tmp.name) / f"f{i}.jpg"
            Image.effect_noise((540, 960), 80).convert("RGB").save(p, quality=90)
            imgs.append(p)
        self.assertGreater(agent.relay_size("x", imgs), agent.RELAY_LIMIT)
        out, text = agent.fit_pictures("a prompt " * 2000, imgs, self.tmp.name)
        self.assertLessEqual(agent.relay_size(text, out), agent.RELAY_LIMIT)

    def test_tool_lock(self):
        for mode in ("extratool", "mcp", "noinit"):
            fake(mode)
            with self.assertRaises(agent.Failed, msg=mode):
                agent.run("t", "hi", SCHEMA)

    def test_claude_answer_that_does_not_fit_is_a_failure_not_quota(self):
        fake("ok")
        with self.assertRaises(agent.Failed):
            agent.run("t", "hi", {"type": "object", "required": ["other"]})


class Steps(Env):
    def ctx(self, out):
        pipe.cmd_reserve(SimpleNamespace(out=out))
        return json.loads((Path(out) / "ctx.json").read_text())

    def test_reserve_resume_and_caps(self):
        c = self.ctx(self.tmp.name + "/c1")
        self.assertEqual((c["prefix"], c["stage"]), ("a2-0002", "write"))
        self.assertEqual(self.ctx(self.tmp.name + "/c2")["num"], 2, "unfinished work is resumed, not doubled")
        s = S.get_json(self.st, "work/0002/state.json")
        s["step"] = "built"
        pipe.save_state(self.st, s)
        self.assertEqual(self.ctx(self.tmp.name + "/c3")["stage"], "judge")
        s["step"] = "ready"
        pipe.save_state(self.st, s)
        for n in (3, 4):
            S.put_json(self.st, f"work/{n:04d}/state.json", {"num": n, "prefix": f"a2-{n:04d}", "step": "ready",
                                                             "attempts": {}, "created": "2026-01-01", "log": []})
        pipe.cmd_reserve(SimpleNamespace(out=self.tmp.name + "/c4"))
        self.assertFalse((Path(self.tmp.name) / "c4/ctx.json").exists(), "3 approved waiting: make nothing")

    def test_daily_cap(self):
        for n in range(2, 2 + pipe.DAILY_STARTS):
            S.put_json(self.st, f"work/{n:04d}/state.json", {"num": n, "prefix": f"a2-{n:04d}", "step": "skipped",
                                                             "attempts": {}, "created": pipe.now().isoformat(), "log": []})
        pipe.cmd_reserve(SimpleNamespace(out=self.tmp.name + "/c"))
        self.assertFalse((Path(self.tmp.name) / "c/ctx.json").exists())

    def test_attempt_cap_and_quota_not_counted(self):
        out = self.tmp.name + "/c"
        self.ctx(out)
        st_dir = Path(self.tmp.name) / "st"
        pipe.wj(st_dir / "w/status.json", {"stage": "write", "result": "paused", "reason": "limit"})
        pipe.cmd_fail(SimpleNamespace(ctx=out, statuses=str(st_dir), stage=""))
        s = S.get_json(self.st, "work/0002/state.json")
        self.assertEqual((s["step"], s["attempts"]), ("reserved", {}), "a usage limit is not an attempt")
        pipe.wj(st_dir / "w/status.json", {"stage": "write", "result": "failed", "reason": "bad"})
        pipe.cmd_fail(SimpleNamespace(ctx=out, statuses=str(st_dir), stage=""))
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["step"], "reserved")
        pipe.cmd_fail(SimpleNamespace(ctx=out, statuses=str(st_dir), stage=""))
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["step"], "skipped")

    def test_crash_with_no_status_counts(self):
        out = self.tmp.name + "/c"
        self.ctx(out)
        pipe.cmd_fail(SimpleNamespace(ctx=out, statuses=self.tmp.name + "/none", stage="build"))
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["attempts"], {"build": 1})

    @unittest.skipUnless(BOX.exists(), "needs the box jellyfish test plan")
    def test_write_fix_rounds(self):
        out = self.tmp.name + "/c"
        c = self.ctx(out)
        plan = json.loads(BOX.read_text(encoding="utf-8"))
        plan["id"] = c["prefix"] + "-box-jellyfish"
        answers = iter([plan, {"verdict": "FAIL", "report": "x" * 90, "fixes": ["line 3: say about three metres"]},
                        plan, {"verdict": "PASS", "report": "y" * 90, "fixes": []}])
        real = agent.run
        agent.run = lambda name, *a, **k: (next(answers), "claude")
        try:
            rc = pipe.cmd_write(SimpleNamespace(ctx=out, out=self.tmp.name + "/w"))
        finally:
            agent.run = real
        self.assertEqual(rc, 0)
        fc = json.loads((Path(self.tmp.name) / "w/factcheck.json").read_text())
        self.assertEqual(fc["plan_sha256"], pipe.sha_obj(plan))

    def test_write_pause_keeps_progress(self):
        out = self.tmp.name + "/c"
        self.ctx(out)
        real = agent.run

        def lim(*a, **k):
            raise agent.Paused("limit")
        agent.run = lim
        try:
            rc = pipe.cmd_write(SimpleNamespace(ctx=out, out=self.tmp.name + "/w"))
        finally:
            agent.run = real
        self.assertEqual(rc, 75)
        self.assertEqual(json.loads((Path(self.tmp.name) / "w/status.json").read_text())["result"], "paused")

    def test_off_switch(self):
        os.environ["A2_FORCE"] = ""
        try:
            pipe.cmd_reserve(SimpleNamespace(out=self.tmp.name + "/c"))
            self.assertFalse((Path(self.tmp.name) / "c/ctx.json").exists(), "a2_auto is false in the config")
        finally:
            os.environ["A2_FORCE"] = "1"

    def test_score_only(self):
        self.assertTrue(pipe.score_only({"result": "FAIL", "errors": ["Virality Score 68.0 below pass 80",
                                                                      "below floor 3: comment"]}))
        self.assertFalse(pipe.score_only({"result": "FAIL", "errors": ["trust gate failed"]}))
        self.assertFalse(pipe.score_only({"result": "FAIL", "errors": []}))

    def test_kit_must_match_pin(self):
        self.st.put("kit/" + "0" * 64 + ".tar", b"not the kit")
        os.environ["A2_KIT_SHA"] = "0" * 64
        with self.assertRaises(agent.Failed):
            pipe.kit_get(self.st, Path(self.tmp.name) / "kit")


class FakePosters:
    def __init__(self, found=None):
        self.calls = []
        self.found = found

    def youtube(self, file, plan, desc):
        self.calls.append("youtube")
        return {"id": "YT1", "url": "https://youtube.com/shorts/YT1"}

    def find_youtube(self, title, since=""):
        self.calls.append("find")
        return self.found

    def instagram(self, file, name, cap):
        self.calls.append("instagram")
        return {"id": "IG1"}

    def facebook(self, file, cap):
        self.calls.append("facebook")
        raise RuntimeError("facebook down")

    def tiktok(self, file, cap):
        self.calls.append("tiktok")
        return {"id": "TT1"}


@unittest.skipUnless(BOX.exists(), "needs the box jellyfish test plan")
class Posting(Env):
    def setUp(self):
        super().setUp()
        plan = json.loads(BOX.read_text(encoding="utf-8"))
        plan["id"] = "a2-0002-box-jellyfish"
        self.plan = plan
        f = Path(self.tmp.name) / "final.mp4"
        f.write_bytes(b"fake video bytes")
        s = {"num": 2, "prefix": "a2-0002", "id": plan["id"], "step": "ready", "attempts": {},
             "created": pipe.now().isoformat(), "log": []}
        pipe.save_state(self.st, s)
        S.put_json(self.st, "work/0002/plan.json", plan)
        self.st.upload(f, "work/0002/final.mp4")
        S.put_json(self.st, "work/0002/approval.json", {"id": plan["id"], "sha256": S.sha256(f)})
        self._posters, self._slot, self._a2 = pipe.POSTERS, pipe.slot_now, pipe.A2
        pipe.A2 = Path(self.tmp.name)
        pipe.slot_now = lambda at=None: "2026-12-23 09:00 NY"

    def tearDown(self):
        pipe.POSTERS, pipe.slot_now, pipe.A2 = self._posters, self._slot, self._a2
        super().tearDown()

    def run_publish(self, posters):
        pipe.POSTERS = posters
        pipe.cmd_publish(SimpleNamespace(force=False))
        return S.get_json(self.st, "work/0002/posted.json")

    def test_posts_once_per_slot(self):
        p = FakePosters()
        posted = self.run_publish(p)
        self.assertEqual(posted["youtube"]["id"], "YT1")
        self.assertEqual(p.calls, ["youtube", "instagram", "facebook", "tiktok"])
        self.assertIn("facebook_error", posted)
        self.assertTrue(posted["b2"]["key"].startswith("shorts/"))
        p2 = FakePosters()
        self.run_publish(p2)
        self.assertEqual(p2.calls, ["facebook"], "same slot: only the failed cross-post is retried")

    def test_lost_youtube_id_is_found_not_reuploaded(self):
        s = S.get_json(self.st, "work/0002/state.json")
        s["step"] = "posting"
        pipe.save_state(self.st, s)
        old = (pipe.now() - dt.timedelta(hours=3)).isoformat()
        S.put_json(self.st, "work/0002/posted.json", {"slot": "x", "youtube_started": old})
        p = FakePosters(found={"id": "YT0", "url": "u", "found_by_title": True})
        posted = self.run_publish(p)
        self.assertNotIn("youtube", p.calls)
        self.assertEqual(posted["youtube"]["id"], "YT0")

    def test_recent_lost_upload_waits(self):
        s = S.get_json(self.st, "work/0002/state.json")
        s["step"] = "posting"
        pipe.save_state(self.st, s)
        S.put_json(self.st, "work/0002/posted.json", {"slot": "x", "youtube_started": pipe.now().isoformat()})
        p = FakePosters(found=None)
        self.run_publish(p)
        self.assertEqual(p.calls, ["find"], "no second upload while the first may still be processing")

    def test_crossposts_never_doubled_after_crash(self):
        s = S.get_json(self.st, "work/0002/state.json")
        s["step"] = "posting"
        pipe.save_state(self.st, s)
        S.put_json(self.st, "work/0002/posted.json", {"slot": "x", "youtube": {"id": "YT1", "url": "u"},
                                                      "instagram_started": pipe.now().isoformat()})
        p = FakePosters()
        posted = self.run_publish(p)
        self.assertNotIn("instagram", p.calls)
        self.assertIn("instagram_error", posted)

    def test_changed_file_is_refused(self):
        self.st.put("work/0002/final.mp4", b"something else")
        p = FakePosters()
        self.run_publish(p)
        self.assertEqual(p.calls, [])
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["step"], "skipped")

    def test_youtube_failure_is_capped_and_releases_the_queue(self):
        class Broken(FakePosters):
            def youtube(self, *a):
                self.calls.append("youtube")
                raise RuntimeError("quota exceeded")
        p = Broken()
        self.run_publish(p)
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["step"], "ready", "one more try next slot")
        pipe.slot_now = lambda at=None: "2026-12-23 14:00 NY"
        p2 = Broken()
        self.run_publish(p2)
        self.assertEqual(p2.calls, ["youtube"])
        self.assertEqual(S.get_json(self.st, "work/0002/state.json")["step"], "skipped")

    def test_url_fragments_never_count_as_hashtags(self):
        plan = json.loads(json.dumps(self.plan))
        plan["facts"][0]["urls"][0] += "#section-2"
        desc, cap = pipe.texts(plan)
        self.assertNotIn("#section", desc)

    def test_hashtags_at_most_five(self):
        plan = dict(self.plan, hashtags=["#a1", "#b2", "#c3", "#d4", "#e5", "#f6"])
        desc, cap = pipe.texts(plan)
        self.assertLessEqual(cap.count("#"), 5)
        self.assertIn("#shorts", cap)


if __name__ == "__main__":
    unittest.main()
