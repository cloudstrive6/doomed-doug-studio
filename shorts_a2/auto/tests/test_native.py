import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
import native
import production3d as prod

def story():
    row=dict(id="a",text="Doug ducks.",scene={"set":"beach","doug":{"pose":"hide"},
             "actors":[{"kind":"bird","from":[.22,.41],"count":8,"label":"Flock"}],
             "label":"Look","big":"DUCKS","card":{"type":"counter","value":"8"}})
    line=dict(id="a",text=row["text"],start=.1,end=1.,
              words=[dict(w="Doug",s=.1,e=.4),dict(w="ducks.",s=.5,e=.94)],align="whisper")
    return dict(total=1.2,lines=[line]),dict(id="test",title="Ducks",lines=[row])

class Production(unittest.TestCase):
    def test_timing_and_staging(self):
        for wide in (False,True):
            timeline,plan=story()
            cfg=prod.schedule(timeline,plan,wide)
            self.assertEqual(native.performance(cfg).name,"directed.mjs")
            self.assertEqual(cfg["width"],1920 if wide else 1080)
            row=cfg["lines"][0]
            self.assertEqual((row["action"],row["event"],row["peak"]),(1,"duck",[30]))
            self.assertEqual(row["labels"],["Look","DUCKS","8","Flock"])
            self.assertEqual(len(row["subjects"]),8)
    def test_distinct_actors_keep_color_and_layer(self):
        timeline,plan=story()
        actors=plan['lines'][0]['scene']['actors']
        actors[:]=[dict(kind='fish',color='#c0c8d0',count=7,layer='back',**{'from':[.4,.34]}),
                   dict(kind='fish',color='#2e7ab8',color2='#000000',layer='front',**{'from':[.55,.38]})]
        subjects=prod.schedule(timeline,plan,True)['lines'][0]['subjects']
        self.assertEqual([v['color'] for v in subjects],['#c0c8d0']*7+['#2e7ab8'])
        self.assertEqual(subjects[-1]['color2'],'#000000')
        self.assertEqual([v['layer'] for v in subjects],['back']*7+['front'])
    def test_risk_caption_stops_before_voice(self):
        _,plan=story()
        plan['lines'][0]['scene']['card']['value']='No added risk!'
        with self.assertRaisesRegex(ValueError,'measured outcome'):
            prod.prepare_voice(None,plan,plan,True)
        plan['lines'][0]['scene']['card']['value']='Capture rate'
        prod.check_overlay_claims(plan)
    def test_changed_script(self):
        timeline,plan=story()
        timeline["lines"][0]["text"]="Other."
        with self.assertRaises(ValueError):
            prod.schedule(timeline,plan,True)
    def test_bad_cue(self):
        timeline,plan=story()
        timeline["lines"][0]["words"][1]["e"]=0
        with self.assertRaises(ValueError):
            prod.schedule(timeline,plan,False)
    def test_private_pack_required(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            path=Path(d)/"native.zip"
            path.write_bytes(b"wrong pack")
            with self.assertRaises(ValueError):
                native.render(Path(d),{},path,Path(d)/'part.mp4')
    def test_stage_does_not_take_an_arbitrary_script(self):
        self.assertEqual(native.performance({"story":"../../foo"}),HERE/"performance.mjs")
        with self.assertRaises(ValueError):
            native.direct(story()[0],True)
    def test_changed_receipt_stops_delivery(self):
        with patch.dict("os.environ",GITHUB_SHA="new"),patch.object(prod,'load',return_value={'commit':'old'}):
            with self.assertRaises(ValueError):
                prod.check(None)

