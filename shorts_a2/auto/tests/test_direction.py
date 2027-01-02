import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent
import story_direction as story


class Direction(unittest.TestCase):
    def test_loop_and_coverage_reach_live_roles(self):
        for role in ('plan','script'):
            self.assertIn('pay off the promise',story.direction(role))
        for role in ('plan','stage'):
            self.assertIn('into cue',story.direction(role))
        for role in ('panel','review'):
            self.assertIn('missing payoffs',story.direction(role))

    def test_source_brief_reaches_both_writers(self):
        for role in ("plan", "script"):
            self.assertIn("Open both links", story.direction(role))
        self.assertIn("every pair", story.direction("factcheck"))

    def test_source_only_repair_never_changes_story(self):
        p = {"facts":[{"claim":"unchanged","urls":["https://a.example/x","https://b.example/y"]}]}
        fix = "REPLACE_SOURCE 0 1 https://c.example/z"
        q = story.source_repair(p,dict(verdict="FAIL",fixes=[fix]))
        self.assertEqual(q["facts"][0]["urls"],["https://a.example/x","https://c.example/z"])
        self.assertEqual(p["facts"][0]["urls"][1],"https://b.example/y")
        self.assertEqual(p["facts"][0]["claim"],q["facts"][0]["claim"])
        for bad in [fix+" extra",fix.replace("0 1","2 1"),fix.replace("https","http"),"rewrite the line"]:
            self.assertIsNone(story.source_repair(p,dict(verdict="FAIL",fixes=[bad])))
        self.assertIsNone(story.source_repair(p,dict(verdict="FAIL",fixes=[fix,"fix title"])))
        self.assertIsNone(story.source_repair(p,dict(verdict="PASS",fixes=[fix])))

    def test_missing_actor_and_non_json(self):
        p = {"title":"Flying Fish","lines":[dict(id="a",text="Look at that fish",scene={})]}
        self.assertTrue(story.check(p))
        p["lines"][0]["scene"]["actors"]=[{"kind":"fish"}]
        self.assertFalse(story.check(p))
        sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"pipeline"))
        import private_relay
        self.assertTrue(private_relay.object_reply('{"key":true}'))
        self.assertFalse(private_relay.object_reply("I cannot see this image"))
        self.assertFalse(private_relay.object_reply("{}{}"))

    def test_changes(self):
        lines = [{"id":str(i),"text":f"Each new observation changes the question in scene number {i}"} for i in range(27)]
        p = {"chapters":[{"lines":lines}],"advances":[{"line":str(i),"change":f"New evidence {i}"} for i in (0,9,18)]}
        self.assertFalse(story.check(p, True))
        p["advances"].pop(1)
        self.assertTrue(story.check(p, True))
        self.assertFalse(story.check({"lines":lines}))
        self.assertTrue(story.check({"lines":lines+lines[:1]}))

    def test_cloud_judge_needs_no_pillow(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d/"frames").mkdir()
            shots = [{"file":str(i)+".jpg"} for i in range(4)]
            files = [d/"frames"/s["file"] for s in shots]
            for i,p in enumerate(files):
                Image.new("RGB",(320,180),(40*i,55,18)).save(p)
            agent.prepare_panel(d,shots)
            with patch.dict(sys.modules, {"PIL":None,"PIL.Image":None}):
                imgs, note = agent.fit_pictures("review",files,d)
                self.assertEqual(len(imgs),1)
                self.assertLessEqual(agent.relay_size(note,imgs),agent.RELAY_LIMIT)
                with self.assertRaises(RuntimeError):
                    agent.fit_pictures("review",files[::-1],d)
                with patch.object(agent, "RELAY_LIMIT", 1), self.assertRaises(RuntimeError):
                    agent.fit_pictures("review",files,d)
