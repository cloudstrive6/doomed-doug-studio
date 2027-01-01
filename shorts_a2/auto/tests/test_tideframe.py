import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from shorts_wf import tideframe as tf


class PerformanceTests(unittest.TestCase):
    def test_direction_and_settle(self):
        for k, pose in enumerate(tf.POSES):
            for n in range(360):
                a=tf.index(pose,n/60,1)
                self.assertEqual(tf.index(pose,n/60,-1),a+840)
                self.assertEqual(a//120,k)
                if n < 120:
                    self.assertEqual(a%120,n)
                else:
                    self.assertGreaterEqual(a%120,78)

    def test_corrupt_pack_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'bad'
            f.write_bytes(b'bad')
            with self.assertRaises(ValueError):
                tf.verify(f)

    def test_receipt_pins_content(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'video'
            f.write_bytes(b'test')
            proof=dict(rig=tf.SHA,used=5,frames=120,width=1920,height=1080,fps=60,sha256=tf.digest(f))
            self.assertEqual(tf.validate(proof,f),proof)
            for delta in (dict(used=0),dict(fps=30),dict(width=640),dict(used=121),dict(rig="bad")):
                with self.assertRaises(ValueError):
                    tf.validate({**proof,**delta},f)
            f.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                tf.validate(proof,f)
