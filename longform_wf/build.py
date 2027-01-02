"""Native Tideframe master assembly. Existing WF helpers supply sound and metadata only."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WF = ROOT / "shorts_wf"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(WF))
sys.path.insert(0, str(ROOT / "shorts_a2"))

import episode  # noqa: E402
import wfkit  # noqa: E402

PHONE_GAP = 18     # music team, 2026-12-25 (D1 under the voice); the same level as the WF Shorts
MAX_HITS = 18      # about one peak every 30 s in a 9-minute episode


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd[:4]), "...", flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    d = Path(sys.argv[1]).resolve()
    test = "--test" in sys.argv[2:]
    b = d / "build"
    b.mkdir(exist_ok=True)
    plan = json.loads((d / "plan.json").read_text(encoding="utf-8"))
    if not test:
        errs = episode.check(plan)
        if errs:
            sys.exit("episode plan rejected:\n" + "\n".join(errs[:30]))
    flat = episode.flat(plan)
    script = {"title": plan["title"], "lines": [{"id": ln["id"], "text": ln["text"]} for ln in flat["lines"]],
              "sources": plan["facts"]}
    (d / "script.json").write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    (b / "text.txt").write_text(" ".join(ln["text"] for ln in flat["lines"]), encoding="utf-8", newline="\n")

    w = d / "wf"
    (w / "build").mkdir(parents=True, exist_ok=True)
    wplan = wfkit.wf_fields(flat, max_hits=MAX_HITS, cinema=False)
    wplan["source"] = flat
    (w / "plan.json").write_text(json.dumps(wplan, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    if '--picture-only' in sys.argv or os.environ.get('TIDEFRAME_MASTER')!='1':
        sys.exit('Native Tideframe segments required. Legacy picture animation is disabled.')
    sys.path.insert(0,str(ROOT/'shorts_a2/auto'))
    import production3d
    if not (w/'build/config.json').exists():
        sys.exit('No native stage receipt')
    need = [k for k in ("WF_MUSIC_SFZ", "WF_MUSIC_SAMPLES", "WF_DUCK_TOOL", "WF_MIX_QA") if not os.environ.get(k)]
    if need:
        sys.exit("set " + ", ".join(need))
    mpy = os.environ.get("WF_MUSIC_PY", sys.executable)
    bed = w / "build" / "bed.wav"
    run([mpy, WF / "music_bed.py", w / "build" / "timeline.json", w / "plan.json", os.environ["WF_MUSIC_SFZ"],
         os.environ["WF_MUSIC_SAMPLES"], bed])
    wplan["music"] = {"bed": str(bed), "phone_gap": PHONE_GAP, "python": mpy, "duck": os.environ["WF_DUCK_TOOL"],
                      "palette": "Tideframe orchestral score v2"}
    (w / "plan.json").write_text(json.dumps(wplan, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")

    production3d.finish(w,wplan)
    tl = json.loads((w / "build" / "timeline.json").read_text(encoding="utf-8"))
    qa = os.environ["WF_MIX_QA"]
    if Path(qa).exists():
        cuts = ",".join(f"{ln['start']:.2f}" for ln in tl["lines"][1:])
        r = subprocess.run([mpy, "-I", qa, "--voice", str(w / "build" / "voice_fx.wav"), "--music",
                            str(w / "build" / "music_ducked.wav"), "--mix", str(w / "build" / "master.wav"),
                            "--phone-gap", "17", "23", "--gap", "8", "40", "--cuts", cuts], capture_output=True, text=True)
        print(r.stdout[-1500:])
        summary = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        if r.returncode or not summary.startswith(("SUMMARY PASS ", "SUMMARY WARN ")):
            sys.exit("music mix QA failed or returned no verdict")
        proof = w / "build" / "native.json"
        data = json.loads(proof.read_text(encoding="utf-8"))
        data["mix_qa"] = summary
        proof.write_text(json.dumps(data), encoding="utf-8")
    else:
        sys.exit("missing music mix QA")
    # YouTube chapters: the first at 0:00, then each chapter's first line
    chapters, i = [], 0
    for ln, fl in zip(tl["lines"], flat["lines"]):
        if "chapter_title" in fl:
            chapters.append({"t": 0.0 if not chapters else round(ln["start"], 1), "title": fl["chapter_title"]})
        i += 1
    (b / "chapters.json").write_text(json.dumps(chapters, indent=1), encoding="utf-8", newline="\n")
    for f in ("final.mp4", "master.wav", "timeline.json"):
        shutil.copy(w / "build" / f, b / f)
    run([sys.executable, HERE / "thumb.py", d / "plan.json", b], cwd=ROOT)
    print(f"episode build done: {b / 'final.mp4'} ({tl['total'] / 60:.1f} min, {len(chapters)} chapters)")


if __name__ == "__main__":
    main()
