import sys
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def test_native_art_keeps_normal_film_key(self):
        hashes = {"thumb_a.png": "first", "thumb_b.png": "second", "thumb_c.png": "third"}
        state = {"num": 6, "artwork_sha256": ep.continuation.digest(["film", hashes])}
        approval = {"sha256":"film", "thumbnail_sha256": hashes}
        self.assertEqual(ep.P.wk(state,"approval.json"), ep.P.WORK+"0006/approval.json")
        with patch.object(ep.S, "sha256", return_value="first"):
            ep.check_thumbnail(state,approval,"file")
            with self.assertRaises(ep.agent.Failed):
                ep.check_thumbnail(state,dict(approval,thumbnail_sha256=dict(hashes, **{"thumb_b.png":"new"})),"file")

    def test_booking_binds_film_and_artwork(self):
        hashes = {"thumb_a.png": "first", "thumb_b.png": "second", "thumb_c.png": "third"}
        state = {"package_sha256": ep.continuation.digest(["film", hashes])}
        approval = {"sha256": "film", "thumbnail_sha256": hashes}
        with patch.object(ep.S, "sha256", return_value="first"):
            ep.check_thumbnail(state, approval, "file")
            with self.assertRaises(ep.agent.Failed):
                ep.check_thumbnail(state, dict(approval, sha256="other"), "file")
            with self.assertRaises(ep.agent.Failed):
                ep.check_thumbnail(state, dict(approval, thumbnail_sha256={}), "file")
        with patch.object(ep.S, "sha256", return_value="second"):
            with self.assertRaises(ep.agent.Failed):
                ep.check_thumbnail(state, approval, "file")
