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

    def test_trust_rules_refuse_advice_and_calm_contact(self):
        # 2026-12-25 (Bryce: "then fix this"): 5 of 11 cloud Shorts were blocked late for advice or a calm Doug
        # against an animal; the plan checker now refuses both before anything is voiced or drawn
        import copy
        import plan as planlib
        base = json.loads((Path(__file__).parent / "fixture_plan.json").read_text(encoding="utf-8"))
        pre = base["id"][:7]
        self.assertFalse([x for x in planlib.check(base, pre) if "trust rule" in x], "the fixture plan stays clean")
        for txt in ("What does help? Rubbing them off right away.", "So stay well back from the water.",
                    "Cover up with a full body stinger suit."):
            p = copy.deepcopy(base)
            p["lines"][3]["text"] = txt
            self.assertTrue(any("never gives advice" in x for x in planlib.check(p, pre)), txt)
        p = copy.deepcopy(base)
        p["lines"][3]["scene"]["card"] = {"type": "check", "value": "DON'T TOUCH"}
        self.assertTrue(any("never gives advice" in x for x in planlib.check(p, pre)), "advice on a card")
        p = copy.deepcopy(base)
        p["lines"][3]["text"] = "The eel is longer than Doug is tall."
        p["lines"][3]["scene"].update({"doug": {"pose": "stand", "x": 0.5},
                                       "actors": [{"kind": "eel", "from": [0.52, 0.55]}]})
        self.assertTrue(any("Doug is calm" in x for x in planlib.check(p, pre)), "calm Doug against an eel")
        p["lines"][3]["scene"]["doug"]["pose"] = "shock"
        self.assertFalse([x for x in planlib.check(p, pre) if "Doug is calm" in x], "a scared Doug is fine")
        here = Path(agent.__file__).parent / "prompts"
        self.assertIn("Never tell the viewer what to do", (here / "plan.md").read_text(encoding="utf-8"))
        self.assertIn("Never suggest giving viewers advice", (here / "review.md").read_text(encoding="utf-8"))

    def test_wf_doug_action_poses_and_water(self):
        # Bryce, 2026-12-29: "Yes, fix both" (Doug floated in the ocean set; stagers picked stand, worry, shock)
        import sys as _s
        import pipe
        _s.path.insert(0, str(Path(pipe.__file__).resolve().parents[2] / "shorts_wf"))
        import wfkit
        crab = {"kind": "crab"}
        L = lambda text, pose="stand", actors=True, doug=True: {"text": text, "scene": {
            **({"doug": {"pose": pose}} if doug else {}), **({"actors": [crab]} if actors else {})}}
        lines = [L("The crabs chase Doug down the beach."), L("He hides behind a rock.", "worry"),
                 L("A crab bites his toe.", "smile"), L("Thousands of crabs arrive."), L("It gets worse.", "shock"),
                 L("They cover the sand."), L("Nobody knows why.", actors=False), L("No Doug here.", doug=False),
                 L("The crabs keep coming.")]
        poses = wfkit.direct_poses(lines)
        self.assertEqual(poses[:3], ["run", "hide", "scratch"], "the line's words pick the action")
        self.assertEqual(poses[4], "shock", "shock stays: it is the timed reaction")
        self.assertIsNone(poses[7], "no scene Doug, no pose")
        have = [p for p in poses if p]
        self.assertGreaterEqual(sum(p in wfkit.ACTIONS for p in have) * 3, len(have), "a third of Doug's scenes act")
        calm = [L(f"Line {i} about crabs.") for i in range(9)]
        self.assertGreaterEqual(sum(p in wfkit.ACTIONS for p in wfkit.direct_poses(calm)), 3, "quota fills by pointing")
        # the ocean sand line follows set_ocean's polygon
        self.assertAlmostEqual(wfkit._sand_y(-50), 1650)
        self.assertTrue(1605 <= wfkit._sand_y(540) <= 1665)
        self.assertIn("ocean", wfkit.WATER_SETS)
        for text in (pipe.LOOKS["wf"][1], (Path(pipe.__file__).resolve().parents[2] / "longform_wf" / "prompts"
                                           / "stage.md").read_text(encoding="utf-8")):
            self.assertIn(" in three an action pose" if "scene in three" in text else "line in three", text)
            self.assertIn("ocean set", text)

    def test_kaltstein_framework_map(self):
        import copy as _c
        import plan as planlib
        good = json.loads((HERE / "fixture_plan.json").read_text(encoding="utf-8"))
        self.assertEqual(planlib.check(good), [])
        ids = [[x["id"] for x in good["lines"]]]
        fw = good["framework"]
        self.assertEqual(planlib.check_framework(fw, ids), [])
        self.assertIn("framework", planlib.schema()["required"])

        def bad(edit):
            f = _c.deepcopy(fw)
            edit(f)
            return planlib.check_framework(f, ids)
        self.assertTrue(planlib.check_framework(None, ids))                       # no map at all
        self.assertTrue(bad(lambda f: f.update(name="Hook Story Offer")))           # not a Kaltstein framework
        self.assertTrue(bad(lambda f: f["beats"][0].update(**{"from": "name"})))    # hook not on line one
        self.assertTrue(bad(lambda f: f["beats"].reverse()))                        # beats out of order
        self.assertTrue(bad(lambda f: f["rehooks"][0].update(line="name")))         # re-hook too early (line 2 of 10)
        self.assertTrue(bad(lambda f: f["rehooks"][0].update(line="beach")))        # re-hook too late
        self.assertTrue(bad(lambda f: f["rehooks"][0].update(question="But wait")))  # names no real question
        self.assertTrue(bad(lambda f: f.update(rehooks=[])))                         # no re-hook
        self.assertTrue(bad(lambda f: f.update(reward="eyes")))                      # reward not at the end
        self.assertTrue(bad(lambda f: f.update(name=["x"])))                         # hand-edited junk never crashes
        self.assertTrue(bad(lambda f: f["rehooks"][0].update(line=["x"])))
        self.assertEqual(bad(lambda f: f["rehooks"][0].update(line="cells")), [])  # line 6 of 10 (50%) is inside
        # every newly written plan must carry it; older saved plans without it still check
        old = _c.deepcopy(good); old.pop("framework")
        self.assertEqual(planlib.check(old), [])
        src = (HERE.parent / "pipe.py").read_text(encoding="utf-8")
        self.assertIn('"framework" not in plan', src)
        for prompt in ("plan.md",):
            txt = (HERE.parent / "prompts" / prompt).read_text(encoding="utf-8")
            for name in planlib.FRAMEWORKS:
                self.assertIn(name, txt)
            self.assertIn("never advice", txt)

    def test_wf_look_switch_fields_and_music_pack(self):
        # Bryce, 2026-12-25: "Switch the cloud Shorts to the new WF style"
        import os, sys as _s
        import pipe
        here = Path(pipe.__file__).resolve().parents[2]
        _s.path.insert(0, str(here / "shorts_wf"))
        import wfkit
        base = json.loads((Path(__file__).parent / "fixture_plan.json").read_text(encoding="utf-8"))
        wp = wfkit.wf_fields(base)
        self.assertEqual(len(wp["lines"]), len(base["lines"]))
        self.assertTrue(1 <= sum(len(x["hits"]) for x in wp["lines"]) <= 3, "one to three peaks")
        self.assertTrue(all(x["aid"] == [] for x in wp["lines"]), "no line gives first aid")
        self.assertEqual(wp["scenes_module"], "wfkit")
        old = os.environ.pop("A2_STYLE", None)
        try:
            os.environ["A2_STYLE"] = "wf"
            self.assertEqual(pipe.style(), "wf")
            os.environ["A2_STYLE"] = "anything"
            self.assertEqual(pipe.style(), "a2")
        finally:
            os.environ.pop("A2_STYLE", None)
            if old is not None:
                os.environ["A2_STYLE"] = old
        for look in ("a2", "wf"):
            lk, lay = pipe.LOOKS[look]
            t = pipe._prompt("plan", kit="K", prefix="a2-0002", look=lk, layout=lay, lessons="- x", done="- y")
            self.assertNotIn("{", t.replace("{prefix}", ""), f"unfilled placeholder in the {look} writer prompt")
        self.assertRegex(pipe.MUSIC_TAR_SHA, r"^[0-9a-f]{64}$", "the music pack is pinned")

        class St:
            def download(self, key, dest):
                Path(dest).write_bytes(b"not the pack")
                return True
        kit = Path(self.tmp.name) / "kit" / "tools"
        kit.mkdir(parents=True)
        for f in pipe.MUSIC_KIT:
            (kit.parent / f).write_text("x")
        with self.assertRaises(agent.Failed):
            pipe.wf_env(St(), Path(self.tmp.name), kit.parent)

    def test_lessons_never_push_for_advice_and_trust_lessons_stay(self):
        import pipe
        ls = [f"Trust check BLOCKED a2-{i:04d}: x" for i in range(3)] + \
             ["When a story shows a real problem, include one checked, plain tip for avoiding it, spoken to the viewer."] + \
             [f"Vary the angle in scene {i}." for i in range(40)]
        kept = pipe.keep_lessons(ls)
        self.assertEqual(sum(x.startswith("Trust check") for x in kept), 3, "trust lessons are never trimmed away")
        self.assertFalse([x for x in kept if "tip" in x])
        self.assertFalse([x for x in pipe.writer_lessons(ls) if "tip" in x])
        self.assertEqual(sum(x.startswith("Trust check") for x in pipe.writer_lessons(ls)), 3)

    def test_pictures_must_match_their_lines_in_plan_and_check(self):
        here = Path(agent.__file__).parent / "prompts"
        self.assertIn("Every line's picture shows what that line says", (here / "plan.md").read_text(encoding="utf-8"))
        self.assertIn("Fail it if a scene shows something the line does not say", (here / "factcheck.md").read_text(encoding="utf-8"))

    def test_cloud_only_tools_are_denied_by_name(self):
        seen = {}
        real = agent.subprocess.run
        def spy(cmd, **kw):
            seen["cmd"] = cmd
            raise agent.subprocess.TimeoutExpired(cmd, 1)
        agent.subprocess.run = spy
        try:
            agent.claude("hi", SCHEMA, tools=("WebSearch", "WebFetch"))
        finally:
            agent.subprocess.run = real
        cmd = seen["cmd"]
        deny = cmd[cmd.index("--disallowedTools") + 1:cmd.index("--allowedTools")]
        for name in ("Monitor", "PushNotification", "RemoteTrigger", "DesignSync", "Bash"):
            self.assertIn(name, deny)
        self.assertNotIn("WebSearch", deny)
        self.assertEqual(cmd[cmd.index("--allowedTools") + 1:], ["WebSearch", "WebFetch"])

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
        answers = iter([plan, {"verdict": "FAIL", "report": "x" * 90, "fixes": ["line 3: say about three metres"], "optional": []},
                        plan, {"verdict": "PASS", "report": "y" * 90, "fixes": [], "optional": ["nicer word"]}])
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
        fake_repo = Path(self.tmp.name) / "repo"
        (fake_repo / "config").mkdir(parents=True)
        real = pipe.REPO
        os.environ["A2_FORCE"] = ""
        try:
            pipe.REPO = fake_repo
            (fake_repo / "config/channel.yaml").write_text("shorts:\n  a2_auto: false\n", encoding="utf-8")
            pipe.cmd_reserve(SimpleNamespace(out=self.tmp.name + "/c"))
            self.assertFalse((Path(self.tmp.name) / "c/ctx.json").exists(), "a2_auto false must stop it")
            (fake_repo / "config/channel.yaml").write_text("shorts: [broken\n", encoding="utf-8")
            self.assertFalse(pipe.enabled(), "an unreadable switch stays off")
            (fake_repo / "config/channel.yaml").write_text("shorts:\n  a2_auto: true\n", encoding="utf-8")
            self.assertTrue(pipe.enabled())
        finally:
            pipe.REPO = real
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


VAULT = Path(os.environ.get("A2_VAULT", "Z:/Bryce-Brain"))


@unittest.skipUnless((VAULT / "tools/virality_score.py").is_file(), "needs the vault's private scoring kit")
class RealKitScore(Env):
    """cmd_score against the REAL scoring kit: the gates report names another job's path (review C1), kit output
    stays out of public text (review H1), and a rerun after the ledger was saved adds no second row."""

    def setUp(self):
        super().setUp()
        t = Path(self.tmp.name)
        pipe.cmd_kit_push(SimpleNamespace(vault=str(VAULT), words="Build it, 3 Shorts a day (test words)",
                                          seed_ledger=True))
        os.environ["A2_KIT_SHA"] = [k for k in self.st.list("kit/")][0].split("/")[-1][:-4]
        plan = json.loads(BOX.read_text(encoding="utf-8"))
        plan["id"] = "a2-0002-box-jellyfish"
        final = t / "final.mp4"
        final.write_bytes(b"\x00" * 4096)
        s = {"num": 2, "prefix": "a2-0002", "id": plan["id"], "step": "built", "attempts": {},
             "created": pipe.now().isoformat(), "log": []}
        pipe.save_state(self.st, s)
        S.put_json(self.st, "work/0002/plan.json", plan)
        self.st.upload(final, "work/0002/final.mp4")
        S.put_json(self.st, "work/0002/technical.json", {"sha256": S.sha256(final), "duration": 42.0})
        S.put_json(self.st, "work/0002/gates.json", {"file": "/home/runner/work/build/final.mp4",  # the build job's path
                                                     "sha256": S.sha256(final), "errors": [], "warnings": []})
        (t / "ctx").mkdir()
        (t / "ctx/ctx.json").write_text(json.dumps({"num": 2, "prefix": "a2-0002"}))
        (t / "look/frames").mkdir(parents=True)
        (t / "look/frames/f00.jpg").write_bytes(b"jpg")
        (t / "look/seen.json").write_text(json.dumps({
            "title": plan["title"], "length_seconds": 42.0, "on_screen_words": ["UP TO 3 M"],
            "transcript": [{"start": 0.0, "end": 2.0, "text": "A box jellyfish."}],
            "frames": [{"t": 0.4, "what": "opening frame", "file": "f00.jpg"}]}))
        (t / "judged").mkdir()
        (t / "judged/prediction.json").write_text(json.dumps(
            {"band": "median", "p": {"under": .3, "median": .4, "over": .2, "breakout": .1}, "bet": "about usual"}))
        (t / "judged/panel.json").write_text(json.dumps({"viewers": [
            {"profile": "p", "watching": "w", "feeling": "f", "share": "s", "comment": "c", "confused_or_misread": "nothing"}]}))
        self._run = agent.run

        def fake_run(name, prompt, schema, **k):
            assert "w1" not in prompt and "pass_score" not in prompt, "weights or marks reached an AI"
            areas = schema["properties"]["scores"]["required"]
            return {"scores": {a: 3 for a in areas}, "notes": {a: "fine" for a in areas}, "trust_issues": [],
                    "lessons": [{"change": "open on the creature"}]}, "claude"
        agent.run = fake_run

    def tearDown(self):
        agent.run = self._run
        os.environ.pop("A2_KIT_SHA", None)
        super().tearDown()

    def score(self):
        t = Path(self.tmp.name)
        out = t / "scored"
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = pipe.cmd_score(SimpleNamespace(ctx=str(t / "ctx"), look=str(t / "look"), judged=str(t / "judged"),
                                                out=str(out)))
        return rc, buf.getvalue() + (out / "status.json").read_text()

    def test_scores_with_real_kit_and_keeps_marks_private(self):
        before = len(self.st.get("ledger.jsonl").decode().splitlines())
        rc, public = self.score()
        self.assertEqual(rc, 0, public)
        s = S.get_json(self.st, "work/0002/state.json")
        self.assertEqual(s["step"], "ready")
        self.assertEqual(len(self.st.get("ledger.jsonl").decode().splitlines()), before + 1)  # one row: FAIL, then marked OVERRIDE in place
        appr = S.get_json(self.st, "work/0002/approval.json")
        self.assertEqual(appr["result"], "OVERRIDE")
        for secret in ("pass 80", "floor", "w1", "brain systems"):
            self.assertNotIn(secret, public)
        # a rerun after the ledger was saved must not record the Short again
        s["step"] = "built"
        pipe.save_state(self.st, s)
        rc, _ = self.score()
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.st.get("ledger.jsonl").decode().splitlines()), before + 1)
