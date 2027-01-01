"""Offline dual-aspect smoke check for Tideframe performance packs. Never writes a production record."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shorts_a2" / "auto"))
import pipe
import tideframe


def exercise(pack, aspect):
    import wfkit
    tideframe.verify(pack)
    env = dict(os.environ, WF_TIDEFRAME=str(pack), WF_ASPECT=aspect, WF_RENDER_WORKERS="2")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        b = root / "wf/build"
        b.mkdir(parents=True)
        lines = []
        timeline = []
        for i,pose in enumerate(["shock","point"]):
            line = dict(id=f"t{i}", text="Watch carefully.", scene={
                "set":"swamp","doug":{"x":.48,"pose":pose},"actors":[]})
            lines.append(line)
            timeline.append(dict(id=line["id"],text=line["text"],start=i+.05,end=i+.96,
                words=[dict(w="Watch",s=i+.05,e=i+.46),dict(w="carefully.",s=i+.5,e=i+.96)]))
        spec = wfkit.wf_fields(dict(id="smoke",title="What if?",lines=lines), cinema=9)
        pipe.wj(root/"wf/plan.json",spec)
        pipe.wj(b/"timeline.json",dict(total=2,lines=timeline))
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","anullsrc=r=48000:cl=stereo",
                        "-t","2","-c:a","aac",str(root/"original.mp4")],check=True)
        subprocess.run([sys.executable,"-I",str(HERE/"wf.py"),str(root/"wf"),"picture-only"],
                       check=True,env=env)
        proof = pipe.renderer_record(root,"wf")["tideframe"]
        size = (1920,1080) if aspect=="16:9" else (1080,1920)
        if (proof["width"],proof["height"]) != size or proof["used"]!=120:
            raise ValueError("Tideframe coverage incomplete")
        print(aspect,json.dumps(proof))


if __name__=="__main__":
    dest = Path(sys.argv[2]).resolve()
    if sys.argv[1]=="prepare":
        tideframe.provision(pipe.S.open_store(),dest)
    elif sys.argv[1]=="verify":
        for aspect in ["9:16","16:9"]:
            exercise(dest/"tideframe.zip",aspect)
    else:
        sys.exit("Use prepare or verify")
