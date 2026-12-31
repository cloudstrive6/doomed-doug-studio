from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipe


class Metadata(unittest.TestCase):
    def test_precheck(self):
        plan = dict(lines=[dict(id="L01", text="WHY?")], keywords=["shark", "shark skin"],
                    framework=dict(beats=[{"from": "L01"}], rehooks=[dict(line="L01")], reward="L01"))
        pipe.normalize_short_metadata(plan)
        self.assertEqual(plan["keywords"], ["shark", "skin"])
        self.assertEqual(plan["lines"], [dict(id="l01", text="WHY?")])
        self.assertEqual(plan["framework"], dict(beats=[{"from":"l01"}], rehooks=[dict(line="l01")], reward="l01"))

    def test_never_merge_ids(self):
        plan = dict(lines=[dict(id="A"), dict(id="a")])
        pipe.normalize_short_metadata(plan)
        self.assertEqual(plan["lines"][0]["id"], "A")
