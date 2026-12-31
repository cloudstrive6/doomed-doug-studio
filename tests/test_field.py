"""Offline WF regression checks. Run in separate processes for portrait and WF_ASPECT=16:9."""

import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shorts_wf"))
import field
import wf as F
import wfkit as kit


def scene(name, pose="point", motion="still", crosses=False):
    x = 0.39
    delta = 205 / F.W
    actor = dict(
        kind="mosquito",
        motion=motion,
        size=0.5,
        to=[x - delta if crosses else x + delta, 0.63],
    )
    actor["from"] = [x + delta, 0.63]
    return {"set": name, "actors": [actor], "doug": {"x": x, "pose": pose}}


def fixture(scenes):
    lines = [
        dict(id=str(i), text="Look closer.", scene=sc) for i, sc in enumerate(scenes)
    ]
    plan = kit.wf_fields(dict(id="demo", title="Field", lines=lines))
    tl = dict(
        total=len(lines) * 2,
        lines=[
            {
                "start": 0.05 + 2 * i,
                "end": 1.95 + 2 * i,
                "words": [
                    {"s": 0.05 + 2 * i, "e": 0.25 + 2 * i, "w": "Look"},
                    {"s": 0.32 + 2 * i, "e": 0.64 + 2 * i, "w": "closer."},
                ],
            }
            for i in range(len(lines))
        ],
    )
    F._init(tl, plan)
    return tl, plan


class FieldTests(unittest.TestCase):
    def test_no_pulse_holds_doug_across_hits_and_cutaways(self):
        opening = dict(scene("swamp", pose="shock"), label="No pulse")
        tl, plan = fixture([opening, scene("body"), scene("swamp", pose="walk")])
        plan["hold_pose"] = ["1"]
        F._init(tl, plan)
        with patch.object(kit, "draw_doug", wraps=kit.draw_doug) as draw:
            for frame in (9, 41, 90, 133, 175):
                F.frame(frame)
                args = draw.call_args.args
                self.assertEqual(args[1]["pose"], "sleep")
                self.assertEqual(args[2], 0)
                self.assertIsNone(args[4])
            F.frame(255)
            self.assertNotEqual(draw.call_args.args[1]["pose"], "sleep")

    def setUp(self):
        self.old = F.SS
        F.SS = 1
        F.COLLIDE.clear()

    def tearDown(self):
        F.SS = self.old

    def test_lens(self):
        for motion, cross, expected in [
            ("still", False, True),
            ("crawl", True, False),
            ("orbit", False, False),
        ]:
            fixture([scene("studio", motion=motion, crosses=cross)])
            with patch.object(field, "inspect", wraps=field.inspect) as reach:
                F.frame(60)
                self.assertEqual(reach.call_args.args[-1], expected)

    def test_dive_and_swim(self):
        tl, plan = fixture([scene("beach", "walk"), scene("ocean")])
        self.assertEqual(plan["direction"], "field")
        with patch.object(field, "dive", wraps=field.dive) as dive:
            F.frame(110)
            dive.assert_called_once()
        with patch.object(field, "inspect", wraps=field.inspect) as reach:
            F.frame(148)
            reach.assert_not_called()
        self.assertFalse(F.COLLIDE)
        with tempfile.TemporaryDirectory() as folder:
            field.atmosphere(
                Path(folder), tl, plan, kit.direct_poses(plan["source"]["lines"])
            )
            with wave.open(str(Path(folder) / "field.wav")) as cue:
                self.assertEqual(cue.getnframes(), 48000 * 4)
                self.assertTrue(any(cue.readframes(20000)))

    def test_both_elbow_poles(self):
        for side in [-1, 1]:
            for goal in [(0, 0), (48, 63), (8000, 40)]:
                elbow, hand = field.reach((0, 0), goal, 85, side)
                self.assertAlmostEqual(math.hypot(*elbow), 85)
                self.assertAlmostEqual(math.dist(elbow, hand), 85)

    def test_all_sets(self):
        scenes = [scene(name) for name in kit.SETS]
        fixture(scenes)
        for i in range(len(scenes)):
            self.assertEqual(len(F.frame(i * 120 + 40)), F.OW * F.OH * 3)


if __name__ == "__main__":
    unittest.main()
