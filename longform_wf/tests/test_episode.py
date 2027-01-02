"""Tests for the WF long-form episodes (longform_wf). Run on their own (importing ep.py points the Shorts' stage code at
the episodes' store folder):  py -m unittest discover -s longform_wf/tests
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
LF = HERE.parent
sys.path.insert(0, str(LF))
os.environ["A2_NO_NOTIFY"] = "1"

import episode as E  # noqa: E402

URLS = ["https://www.nhm.ac.uk/a", "https://www.si.edu/b"]


def script(n_ch=7, per=22):
    chs = []
    k = 0
    for c in range(n_ch):
        lines = []
        for i in range(per):
            k += 1
            lines.append({"id": f"c{c}_{i:02d}", "text": f"Doug watches frog number {k} hop past the old log today."})
        chs.append({"title": f"Day {c + 1}", "lines": lines})
    return {"id": "ep-0001-hairy-frog", "title": "What If a HAIRY Frog Moved In With Doug?",
            "description": "Doug finds a hairy frog in his garden and learns what makes it so strange. " * 4,
            "hashtags": ["#whatif", "#frogs", "#science"], "keywords": ["frog", "claws"],
            "facts": [{"claim": f"Hairy frogs have hidden claws, fact {i}", "urls": URLS} for i in range(10)],
            "thumbnails": [{"text": "HIDDEN CLAWS", "creature": "frog", "color": "#6b4a2b", "color2": "#2b1a0b",
                            "set": "jungle", "face": "shock"}] * 3,
            "framework": {"name": "Euphoria, Silent Crash, Forbidden Truth",
                          "beats": [{"beat": "euphoria", "from": "c0_00"}, {"beat": "crash", "from": f"c{n_ch // 3}_00"},
                                    {"beat": "truth", "from": f"c{n_ch - 2}_00"}],
                          "rehooks": [{"line": f"c{c}_{per // 2:02d}", "question": f"What does the frog do on day {c + 2}?"}
                                      for c in range(n_ch - 1)],
                          "reward": f"c{n_ch - 1}_{per - 2:02d}"},
            "chapters": chs}


def scene(i):
    sc = {"set": "jungle", "doug": {"pose": "worry", "x": 0.25},
          "actors": [{"kind": "frog", "from": [0.75, 0.62], "color": "#6b4a2b"}]}
    if i % 3 == 1:
        sc["card"] = {"type": "check", "value": "TRUE"}
    return sc


def staged(sc_):
    return {**sc_, "chapters": [{"title": c["title"], "lines": [{**ln, "scene": scene(i)} for i, ln in enumerate(c["lines"])]}
                                for c in sc_["chapters"]]}


class EpisodePlan(unittest.TestCase):
    def test_good_script_and_staging_pass(self):
        s = script()
        self.assertEqual(E.check_script(s, "ep-0001"), [])
        self.assertEqual(E.check(staged(s), "ep-0001"), [])

    def test_kaltstein_framework_map(self):
        s = script()
        self.assertIn("framework", E.script_schema()["required"])
        for edit in (lambda f: f["rehooks"].pop(),                                  # a chapter with no re-hook
                     lambda f: f["rehooks"][2].update(line="c2_00"),                # re-hook on a chapter's first line
                     lambda f: f["rehooks"][1].update(line="c3_05"),                # re-hook in the wrong chapter
                     lambda f: f["beats"][0].update(**{"from": "c0_03"}),           # hook not on line one
                     lambda f: f.update(reward="c3_05"),                            # reward not at the end
                     lambda f: f.update(name="Three Act")):
            bad = copy.deepcopy(s)
            edit(bad["framework"])
            self.assertTrue(any(x.startswith("framework") for x in E.check_script(bad)), bad["framework"])
        old = copy.deepcopy(s); old.pop("framework")
        self.assertEqual(E.check_script(old), [])                                   # older episodes still check
        self.assertIn('"framework" not in script', (LF / "ep.py").read_text(encoding="utf-8"))
        txt = (LF / "prompts" / "script.md").read_text(encoding="utf-8")
        for name in E.P.FRAMEWORKS:
            self.assertIn(name, txt)

    def test_length_and_shape_limits(self):
        self.assertTrue(any("words" in x for x in E.check_script(script(n_ch=6, per=14))))
        self.assertTrue(any("chapters" in x for x in E.check_script(script(n_ch=4, per=40))))
        bad = script()
        bad["title"] = "Hairy frog moves in"
        self.assertTrue(any(x.startswith("title") for x in E.check_script(bad)))
        bad = script()
        bad["hashtags"] = ["#a1", "#b2", "#c3", "#d4", "#e5", "#f6"]
        self.assertTrue(any(x.startswith("hashtags") for x in E.check_script(bad)))
        bad = script()
        bad["hashtags"] = ["#shorts", "#frogs", "#science"]
        self.assertTrue(any(x.startswith("hashtags") for x in E.check_script(bad)))

    def test_advice_is_refused_in_lines_and_thumbnails(self):
        bad = script()
        bad["chapters"][2]["lines"][3]["text"] = "If you get scratched, rinse it with clean water right away."
        self.assertTrue(any("tells the viewer what to do" in x for x in E.check_script(bad)))
        bad = script()
        bad["thumbnails"] = copy.deepcopy(bad["thumbnails"])
        bad["thumbnails"][1]["text"] = "DONT TOUCH"
        self.assertTrue(any("thumbnails[1]" in x for x in E.check_script(bad)))

    def test_one_source_is_not_enough(self):
        bad = script()
        bad["facts"][0] = {"claim": "Hairy frogs break their own bones", "urls": [URLS[0], URLS[0] + "x"]}
        self.assertTrue(any(x.startswith("facts[0]") for x in E.check_script(bad)))

    def test_stager_cannot_change_words_and_keeps_trust_rules(self):
        s = script()
        p = staged(s)
        p["chapters"][1]["lines"][4]["text"] = "Doug pets the frog."
        self.assertTrue(any("keep id" in x for x in E.check_staged_chapter(s["chapters"][1], p["chapters"][1], "c1", False)))
        p = staged(s)
        p["chapters"][2]["lines"][5]["scene"] = {"set": "jungle", "doug": {"pose": "smile", "x": 0.5},
                                                 "actors": [{"kind": "frog", "from": [0.52, 0.6]}]}
        self.assertTrue(any("Doug is calm" in x for x in E.check(p)))

    def test_no_two_cards_in_a_row_and_opening_rule(self):
        s = script()
        p = staged(s)
        p["chapters"][3]["lines"][6]["scene"]["card"] = {"type": "counter", "value": "12"}
        p["chapters"][3]["lines"][7]["scene"]["card"] = {"type": "counter", "value": "13"}
        self.assertTrue(any("two cards in a row" in x for x in E.check(p)))
        p = staged(s)
        p["chapters"][0]["lines"][0]["scene"] = {"set": "studio", "doug": {"pose": "worry"}}
        self.assertTrue(any("open in the story world" in x for x in E.check(p)))

    def test_shout_words_are_shared_and_trimmed(self):
        self.assertEqual(E.big_budget(7), [2, 2, 2, 2, 2, 1, 1])
        self.assertEqual(sum(E.big_budget(9)), E.BIG_MAX)
        p = staged(script())
        for ch in p["chapters"]:
            for ln in ch["lines"][:3]:
                ln["scene"]["big"] = "WOW"
        self.assertTrue(any("shout words in the episode" in x for x in E.check(p)))
        for c, ch in enumerate(p["chapters"]):
            E.trim_big(ch["lines"], E.big_budget(7)[c])
        self.assertEqual(E.check(p), [])

    def test_flat_marks_chapters(self):
        f = E.flat(staged(script()))
        self.assertEqual(len(f["lines"]), 7 * 22)
        self.assertEqual(sum(1 for x in f["lines"] if "chapter_title" in x), 7)
        self.assertEqual(f["lines"][22]["chapter"], 1)


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ["A2_STORE"] = "dir:" + cls.tmp.name
        os.environ["A2_FORCE"] = "1"
        import ep
        cls.ep = ep

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("A2_STORE", None)
        os.environ.pop("A2_FORCE", None)
        cls.tmp.cleanup()

    def test_private_revision_isolated_once(self):
        from unittest.mock import patch
        ep=self.ep
        with tempfile.TemporaryDirectory() as root, patch.object(ep,"REVISION",True), patch.object(
                ep.P,"WORK","ep/revisions/blue-minnow-01/"), patch.dict(os.environ,
                GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_RUN_ID="123",GITHUB_RUN_ATTEMPT="1",A2_FORCE="0"):
            st=ep.S.DirStore(root)
            src="ep/work/0006/"
            ep.S.put_json(st,src+"state.json",dict(id="ep-0006-blue-minnow",step="skipped"))
            ep.S.put_json(st,src+"technical.json",dict(sha256="16bc63213b0bc9872a59304c03787335944ebb446e98cbf2eac1911b143f09a0"))
            ep.S.put_json(st,src+"score/trust.json",dict(answers=[dict(id=i,blocker=True) for i in ["V18","V20","V25"]]))
            before=st.get(src+"state.json")
            out=Path(root)/"ctx"
            with patch.dict(os.environ,GITHUB_RUN_ATTEMPT="2"),self.assertRaises(ep.agent.Failed):
                ep.reserve_revision(st,out)
            ep.reserve_revision(st,out)
            self.assertFalse((out/"ctx.json").exists())
            ep.S.put_json(st,ep.P.WORK+"0006/state.json",dict(num=6,prefix="ep-0006",run="53240133076",step="reserved",
                 original=ep.S.get_json(st,src+"technical.json")["sha256"],attempts=dict(write=1)))
            ep.reserve_revision(st,out)
            self.assertEqual(ep.P.rj(out/"ctx.json")["num"],6)
            ep.reserve_revision(st,Path(root)/"duplicate")
            self.assertFalse((Path(root)/"duplicate/ctx.json").exists())
            self.assertEqual(st.get(src+"state.json"),before)
            self.assertEqual(ep.S.get_json(st,ep.P.WORK+"0006/state.json")["resume"],"123")

    def test_hooks_point_shorts_code_at_the_episode_folder(self):
        P = self.ep.P
        self.assertEqual(P.WORK, "ep/work/")
        self.assertEqual(P.wk({"num": 3}, "plan.json"), "ep/work/0003/plan.json")
        self.assertTrue((P.PROMPTS / "panel.md").exists() and (P.PROMPTS / "review.md").exists())
        self.assertIn("long 16:9", P.card_format({"duration": 545.0}))
        self.assertEqual(P.ARCHIVE_KIND, "longform")

    def test_reserve_one_a_day_and_queue(self):
        ep, P = self.ep, self.ep.P
        st = P.S.open_store()
        with tempfile.TemporaryDirectory() as o:
            self.assertEqual(ep.cmd_reserve(SimpleNamespace(out=o)), 0)
            ctx = json.loads((Path(o) / "ctx.json").read_text(encoding="utf-8"))
            self.assertEqual((ctx["prefix"], ctx["stage"]), ("ep-0001", "write"))
        s = P.items(st)[0]
        s["step"] = "skipped"
        P.save_state(st, s)
        with tempfile.TemporaryDirectory() as o:   # one start per UTC day, even after a skip
            ep.cmd_reserve(SimpleNamespace(out=o))
            self.assertFalse((Path(o) / "ctx.json").exists())
        s["created"] = "2026-01-01T00:00:00+00:00"
        P.save_state(st, s)
        future = (P.now() + dt.timedelta(days=2)).isoformat()
        for n in (7, 8):
            P.save_state(st, {"num": n, "prefix": f"ep-{n:04d}", "step": "booked", "publish_at": future, "attempts": {},
                              "created": "2026-01-01T00:00:00+00:00", "log": []})
        with tempfile.TemporaryDirectory() as o:   # two already wait to go public
            ep.cmd_reserve(SimpleNamespace(out=o))
            self.assertFalse((Path(o) / "ctx.json").exists())

    def test_publish_slot_skips_booked_days_and_keeps_review_window(self):
        ep = self.ep
        at = dt.datetime(2026, 12, 27, 20, 0, tzinfo=dt.timezone.utc)   # 15:00 New York
        first = ep.publish_slot(set(), at)
        self.assertEqual((first.date().isoformat(), first.hour), ("2026-12-28", 12))   # 18 h later is 09:00 New York on the 28th
        nxt = ep.publish_slot({first.date()}, at)
        self.assertEqual(nxt.date().isoformat(), "2026-12-29")
        late = dt.datetime(2026, 12, 27, 23, 30, tzinfo=dt.timezone.utc)   # 18:30 New York: 18 h later is past noon
        self.assertEqual(ep.publish_slot(set(), late).date().isoformat(), "2026-12-29")

    def test_description_has_chapters_sources_and_at_most_five_tags(self):
        p = staged(script())
        d = self.ep.texts(p, [{"t": 0.0, "title": "Day 1"}, {"t": 64.2, "title": "Day 2"}, {"t": 130, "title": "Day 3"}])
        self.assertIn("0:00 Day 1\n1:04 Day 2\n2:10 Day 3", d)
        self.assertIn("Sources:", d)
        self.assertNotIn("AI narration", d)
        p["hashtags"] = ["#a1", "#b2", "#c3", "#d4", "#e5", "#f6"]
        self.assertLessEqual(self.ep.texts(p, []).count(" #") + 1, 5)


if __name__ == "__main__":
    unittest.main()
