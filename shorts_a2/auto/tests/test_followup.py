import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import agent
import followup
import private_relay


class FollowUp(unittest.TestCase):
    def setUp(self):
        self.draft={"title":"flying fish","lines":[{"id":str(i),"text":"test","scene":{"set":"beach"}} for i in range(3)]}
        self.answer={"placements":[{"id":str(i),"actor":{"kind":"fish","from":[0.35,0.5]}} for i in range(3)]}

    def test_actor_only(self):
        with patch.object(followup,"available",return_value=True), patch.object(private_relay,"ask",return_value=json.dumps(self.answer)) as ask:
            p=followup.restore_subject(self.draft)
            self.assertTrue(ask.call_args.kwargs["followup"])
            self.assertTrue(ask.call_args.kwargs["require_object"])
            for x in p["lines"]:
                self.assertEqual(x["scene"].pop("actors")[0]["kind"],"fish")
            self.assertEqual(p,self.draft)

    def test_reject_unsafe_or_unrelated_changes(self):
        with patch.object(followup,"available",return_value=True):
            for change in [{"text":"changed"},{"actor":{"from":[0.4,0.5],"kind":"shark"}},{"id":"absent"}]:
                answer=json.loads(json.dumps(self.answer))
                answer["placements"][0].update(change)
                with patch.object(private_relay,"ask",return_value=json.dumps(answer)),self.assertRaises((agent.Failed,ValueError)):
                    followup.restore_subject(self.draft)

    def test_only_correction_turns(self):
        with patch.object(followup,"available",return_value=True),patch.object(agent,"claude",return_value=("ok",{})) as first,patch.object(followup,"correction",return_value={}) as fix:
            for name in ("write1","script1","stage1_1","factcheck2","trust","score"):
                self.assertEqual(agent.run(name,"Fix this earlier draft",{})[1],"claude")
            self.assertEqual(first.call_count,6)
            for name in ("write2","script2","stage2_2"):
                self.assertEqual(agent.run(name,"Fix this earlier draft",{})[1],"codex-repair")
            self.assertEqual(fix.call_count,3)

    def test_episode_evidence(self):
        import pipe
        s={"num":6,"artwork_sha256":"package"}
        plan={"id":"test"}
        approval={"id":"test","sha256":"original"}
        files={"technical.json":{"renderer":{"version":"V9"},"sha256":"original"},
               "factcheck.json":{"verdict":"PASS","plan_sha256":pipe.sha_obj(plan)},
               "score/review.json":{"trust_issues":["test"]},
               "score/trust.json":{"answers":[{"blocker":False}]}}
        with patch.object(pipe,"WORK","ep/work/"),patch.object(pipe.S,"get_json",side_effect=lambda _,k:files[k.split("0006/")[1]]):
            pipe.verify_pilot(None,s,plan,approval)
            with self.assertRaises(agent.Failed):
                pipe.verify_pilot(None,{"num":6},plan,approval)
            with self.assertRaises(agent.Failed):
                pipe.verify_pilot(None,s,plan,dict(approval,sha256="other"))
            files["score/trust.json"]["answers"][0]["blocker"]=True
            with self.assertRaises(agent.Failed):
                pipe.verify_pilot(None,s,plan,approval)

    def test_desktop_and_untrusted_contexts_do_not_dispatch(self):
        with patch.dict(os.environ, {},clear=True):
            self.assertFalse(followup.available())
