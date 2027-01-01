import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"shorts_a2"/"auto"))
from studio import wf_recovery as R
import pipe


class Recovery(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2027,1,1,8,tzinfo=dt.timezone.utc)
        self.row=dict(status="completed",databaseId=44,conclusion="failure",event="workflow_dispatch",
                      updatedAt="2027-01-01T07:45:00Z")
        self.marker="fail Step 2027-01-01T07:45:00Z WF_RESUME 35 judge 44\n"
        self.calls=[]
        self.seen={}

    def gh(self,args):
        if args[:2]==["run","list"]:
            return json.dumps([self.row])
        if "--log" in args:
            return self.marker
        if "jobs" in args:
            return json.dumps({"jobs":[dict(name="fail",databaseId=9,conclusion="success"),
                                       dict(name="judge",conclusion="failure")]})
        self.calls.append(args)

    def test_one_resume(self):
        for _ in range(2):
            R.retry(self.gh,"a2shorts.yml",self.now,self.seen)
        self.assertEqual(self.calls,[["workflow","run","a2shorts.yml","--ref","main"]])

    def test_no_wrong_runs(self):
        for bad in ["", "WF_RESUME 35 judge 45", "WF_RESUME 35 build 44","WF_RESUME 35 write 44"]:
            self.marker=bad
            R.retry(self.gh,"a2shorts.yml",self.now,self.seen)
        self.marker="WF_RESUME 35 judge 44"
        for field,value in [("status","in_progress"),("conclusion","success"),("updatedAt","2026-12-30T01:00:00Z")]:
            with patch.dict(self.row,{field:value}):
                R.retry(self.gh,"a2shorts.yml",self.now,self.seen)
        self.assertFalse(self.calls)

    def test_blockers_and_attempts(self):
        with patch.dict(os.environ,GITHUB_JOB="fail",GITHUB_RUN_ID="44",A2_FORCE=""):
            for step,stage,count in [("skipped","score",0),("built","judge",2),("written","build",1),
                                     ("ready","score",1),("built","publish",1)]:
                s=dict(step=step,attempts={stage:count})
                pipe.recovery_marker(s,stage)
                self.assertNotIn("cloud_recovery",s)
            s=dict(step="built")
            pipe.recovery_marker(s,"judge")
            os.environ["GITHUB_RUN_ID"]="45"
            pipe.recovery_marker(s,"judge")
            self.assertEqual(s["cloud_recovery"],{"judge":"44"})

    def test_release_requires_youtube_public_and_processed(self):
        with tempfile.TemporaryDirectory() as root,patch.object(R,"ROOT",Path(root)):
            d=Path(root)/"shorts_a2/posted"
            d.mkdir(parents=True)
            vid="1234567890A"
            (d/"a2-0035-test.json").write_text(json.dumps({"youtube":{"id":vid}}))
            yt=Mock()
            send=Mock(return_value=True)
            for privacy,status in [("private","processed"),("public","uploaded"),("public","processed"),("public","processed")]:
                yt().videos().list().execute.return_value={"items":[dict(id=vid,status=dict(privacyStatus=privacy,uploadStatus=status))]}
                R.releases(self.now,self.seen,yt,send)
                if privacy=="private" or status=="uploaded":
                    send.assert_not_called()
            send.assert_called_once()
