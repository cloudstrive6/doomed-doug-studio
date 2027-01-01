import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ep


class LabelGuard(unittest.TestCase):
    def test_one_use(self):
        key = "a" * 64
        state = dict(step="skipped", num=5, cut_sha256=key)
        st = Mock()
        rows = {}
        st.get.side_effect = lambda k: json.dumps(rows[k]).encode() if k in rows else None
        def put(name, value):
            rows[ep.P.wk(state, name)] = value
        put("technical.json", dict(sha256=key, renderer=dict(version="V8"), replaces="first",
                                   on_screen=["CONTROL TRIAL", "FIELD FOOTAGE"]))
        put("score/trust.json", dict(answers=[dict(id=i, blocker=True) for i in ("V13", "V18", "V23", "V25")]))
        put("score/review.json", dict(done=True))
        rows[ep.P.WORK+"0005/repair/first.json"] = dict(original="first", lines=["hold"])
        with patch.dict(os.environ, A2_FORCE="1", GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_EVENT_PATH="event"), \
                patch.object(ep.P, "rj") as event, patch.object(ep.hashlib, "sha256") as digest:
            digest.return_value.hexdigest.return_value = "1bfe1278d9bd1c9488d7781f035d7f464337888834d88256e7dcf4dd26c12149"
            event.return_value = {"inputs": {"book": "false"}}
            self.assertIsNone(ep.label_request(st, state))
            put("label-request.json", dict(original=key, kind="labels"))
            self.assertEqual(ep.label_request(st, state)["lines"], ["hold"])
            event.return_value["inputs"]["book"] = "true"
            self.assertIsNone(ep.label_request(st, state))
            event.return_value["inputs"]["book"] = "false"
            for name in ("approval.json", "label-attempt.json"):
                put(name, {})
                with self.assertRaises(ep.agent.Failed):
                    ep.label_request(st, state)
                rows.pop(ep.P.wk(state, name))
