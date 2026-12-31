"""V8 staging and renderer metadata regressions."""
import unittest
from unittest.mock import patch
from test_field import F, kit, fixture, scene
import staging
import tracking


class StagingTests(unittest.TestCase):
    def test_v8_embeds_action(self):
        tl,old = fixture([scene("swamp"),scene("swamp"),scene("studio"),scene("body")])
        p=kit.wf_fields(old["source"],cinema=8)
        self.assertEqual(p["cinema"],8)
        self.assertEqual(p["board"][1]["action"],"exchange")
        with patch.object(F,"SS",1):
            F._init(tl,p)
            for n in (1,65,124,178,251,376):
                self.assertEqual(len(F.frame(n)),F.OW*F.OH*3)

    def test_reject_unrelated_script(self):
        _,old=fixture([scene("swamp")])
        old["source"].update(title="Electric Eel")
        old["source"]["lines"][0].update(text="A yellow fish. Your tail. Conductor.",chapter=0,id="c1_01")
        p=kit.wf_fields(old["source"],cinema=8)
        self.assertNotEqual(p["board"][0]["action"],"chase")

    def test_near_field(self):
        tl,old=fixture([scene("swamp"),scene("swamp")])
        p=kit.wf_fields(old["source"],cinema=8)
        with patch.object(F,"SS",1):
            F._init(tl,p)
            p["board"][1]["join"]="occlude"
            with patch.object(tracking,"scene",wraps=tracking.scene) as draw:
                F.frame(120)
                self.assertEqual(draw.call_count,1)

    def test_tank_timing(self):
        from PIL import Image, ImageDraw
        img=Image.new("RGB",(F.OW,F.OH))
        with patch.object(F,"SS",1), patch.object(staging,"eel") as eel, patch.object(staging,"bust"):
            tracking.neutral(F)
            def at(j,u):
                b=dict(set="tank",sequence=8,position=j,still=True,framing="pair")
                staging.chase(F,ImageDraw.Draw(img),img,b,1,u,0)
                return eel.call_args.args[2:4]
            self.assertEqual(at(9,.9)[1],820)
            self.assertLess(at(10,.3)[1],at(10,.9)[1])
            self.assertEqual(at(10,1),at(11,0))

    def test_replay_holds_and_cam_paths(self):
        from PIL import Image, ImageDraw
        with patch.object(F,"SS",1), patch.object(staging,"swimmer", wraps=staging.swimmer) as fish:
            tracking.neutral(F)
            img=Image.new("RGB",(F.OW,F.OH))
            for loc,c,j in [("signal",4,10),("passage",4,16),("replay",5,9),
                            ("split",5,12),("drift",5,17),("tracking",6,8),("tracking",7,6)]:
                for u in (.01,.64,.99):
                    staging.replay(F,ImageDraw.Draw(img),img,dict(set=loc,sequence=c,position=j),2,u)
                    self.assertEqual(fish.call_args.args[6],-61)

    def test_illustrations_cannot_claim_film_or_controlled_trial(self):
        self.assertEqual(tracking.illustration_label("FIELD FOOTAGE"), "Animation")
        self.assertEqual(tracking.illustration_label("Control-trial"), "Comparison")
        self.assertEqual(tracking.illustration_label("Field study"), "Field study")
        self.assertEqual(tracking.illustration_label("3-4 ms"), "3-4 ms")
        self.assertEqual(tracking.illustration_label(2), 2)
