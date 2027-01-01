import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ep


class PackageTest(unittest.TestCase):
    def test_immutable_inputs_separate_review(self):
        s = dict(num=5, cut_sha256="a"*64)
        candidate = dict(s, package_sha256="b"*64)
        for key in ("plan.json", "factcheck.json", "final.mp4", "timeline.json", "frames/f02.jpg"):
            self.assertEqual(ep.P.wk(s, key), ep.P.wk(candidate, key))
        for key in ("approval.json", "score/trust.json", "technical.json", "thumb_b.png",
                    "frames/thumb_a.png", "continuation/answer.json"):
            self.assertEqual(ep.P.wk(candidate, key), ep.P.wk(candidate, "") + key)
            self.assertNotEqual(ep.P.wk(s, key), ep.P.wk(candidate, key))
        with self.assertRaises(ValueError):
            ep.P.wk(dict(s, package_sha256="../x"), "thumb_a.png")

    def test_refuse_other_states(self):
        for step in ("reserved", "written", "built", "ready", "skipped", "booked"):
            with self.assertRaises(ep.agent.Failed):
                ep.verify_package(Mock(), dict(num=5, step=step, log=[]))
