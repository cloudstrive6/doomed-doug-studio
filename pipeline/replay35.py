"""One private follow-up rehearsal on a pinned historical draft. No production writes."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

KEY = "wf-followup-replay-35"
PROOF = Path("data/monitor/wf-codex-proof.json")


def run():
    if os.getenv("GITHUB_JOB")!="monitor" or PROOF.exists():
        raise RuntimeError("rehearsal already consumed")
    sys.path[:0]=[str(Path("shorts_a2/auto").resolve()),str(Path("shorts_a2").resolve())]
    import followup,plan,story_direction
    if not followup.available():
        raise RuntimeError("not the trusted monitor")
    def api(path):
        return subprocess.check_output(["gh","api","repos/cloudstrive6/doomed-doug-studio/actions/"+path],timeout=60)
    artifacts=json.loads(api("runs/53096016755/artifacts"))["artifacts"]
    item=next(x for x in artifacts if x["name"]=="written" and not x["expired"])
    with zipfile.ZipFile(io.BytesIO(api(f"artifacts/{int(item['id'])}/zip"))) as z:
        if z.getinfo("plan.json").file_size>300_000:
            raise ValueError("unexpected size")
        draft=json.loads(z.read("plan.json"))
    def digest(obj):
        return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if digest(draft)!="38969c794c1256d333bbe48e6d8eb02585cc1d6075059f5e8201645c3ca99fd4" or not story_direction.check(draft):
        raise RuntimeError("unexpected baseline")
    repaired=followup.restore_subject(draft)
    errors=plan.check(repaired,"a2-0035") + story_direction.check(repaired)
    if errors:
        print("Replay rejected by production validator",str(errors[0])[:140])
        return 1
    count=sum(bool(x["scene"].get("actors")) for x in repaired["lines"])
    for row in repaired["lines"]:
        row["scene"].pop("actors",None)
    if digest(repaired)!=digest(draft):
        raise RuntimeError("unrelated mutation")
    PROOF.write_text(json.dumps(dict(run=os.environ["GITHUB_RUN_ID"],checked=True,
                                     placed=count,lines=len(draft["lines"])))+"\n",encoding="utf8")
    print("Codex rehearsal passed production plan checks, placed subjects on",count,"shots. No render or upload.")
    return 0
