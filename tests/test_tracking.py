"""Run in portrait and landscape processes."""
import unittest
from unittest.mock import patch

from test_field import scene, fixture, F, kit
import tracking


class Cinema(unittest.TestCase):
    def plan(self, title, rows):
        lines = [dict(id=str(i), text=t, scene=scene(s)) for i, (s, t) in enumerate(rows)]
        return kit.wf_fields(dict(id="test", title=title, lines=lines,
                                  framework=dict(rehooks=[dict(line="1")], reward="3",
                                                 beats=[{"from": "2", "beat": "effect"}])), cinema=True)

    def test_board(self):
        p = self.plan("Mosquito", [("studio", s) for s in
                      ("colored dots", "carbon dioxide", "green and orange", "skin")])
        self.assertEqual([b["beat"] for b in p["board"]], ["hook", "question", "reveal", "payoff"])
        self.assertEqual([b["set"] for b in p["board"]], ["tunnel", "airflow", "comparison", "samples"])
        self.assertEqual(p["board"][1]["join"], "dive")
        self.assertEqual(p["board"][-1]["join"], "cut")

    def test_frozen_and_thawed(self):
        p = self.plan("Frozen frog", [("swamp", "No pulse"), ("body", "cell"),
                                      ("night", "still"), ("swamp", "first breath of spring")])
        self.assertEqual([b["still"] for b in p["board"]], [True, True, True, False])
        self.assertEqual(p["board"][-1]["set"], "melt")
        p["hold_pose"] = ["3"]
        self.assertTrue(tracking.design(p)[3]["still"])

    def test_camera_and_join(self):
        tl, v6 = fixture([scene("swamp"), scene("body"), scene("night"), scene("studio")])
        self.assertNotIn("cinema", v6)
        p = kit.wf_fields(v6["source"], cinema=True)
        with patch.object(F, "SS", 1):
            F._init(tl, p)
            self.assertEqual([b["join"] for b in p["board"]], ["cut", "dive", "surface", "cut"])
            a, b = [tracking.camera(F, kit, 0, t, t*2) for t in (0, 1)]
            self.assertGreater(a[2]-b[2], .4)
            self.assertGreater(abs(a[0]-b[0]), 5)
            with patch.object(tracking, "scene", wraps=tracking.scene) as draw:
                F.frame(120)
                self.assertEqual({c.args[3] for c in draw.call_args_list}, {0, 1})
            for n in (1, 97, 135, 238, 350):
                self.assertEqual(len(F.frame(n)), F.OW*F.OH*3)
