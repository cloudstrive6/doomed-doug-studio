import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent
import story_direction as story


class Direction(unittest.TestCase):
    def test_source_brief_reaches_both_writers(self):
        for role in ("plan", "script"):
            self.assertIn("Open both links", story.direction(role))
        self.assertIn("every pair", story.direction("factcheck"))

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
