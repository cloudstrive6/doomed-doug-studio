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
