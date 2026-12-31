"""Build one automated Short in the WF look from a checked cloud plan. Plain code, no AI.

    python shorts_wf/auto_build.py <short-dir>

Same contract as shorts_a2/build.py: <short-dir>/plan.json must pass shorts_a2/plan.py; writes script.json,
build/text.txt, build/timeline.json, build/master.wav and build/final.mp4 (1080x1920, 60 fps, about -14 LUFS).

Steps: WF plan from the cloud plan (wfkit.wf_fields) -> Charon narration with word times (wf.voice) -> D1 music bed
from real orchestral samples (music_bed.py) -> frames, sound effects, music ducked under the voice, master
(wf.render) -> the WF checks (caption collisions, one peak, Doug on screen, every hit flashes, no share bait) ->
music mix QA when the tool is present.

Environment (set by the cloud workflow; a PC run sets them itself, all four are required):
  WF_MUSIC_SFZ, WF_MUSIC_SAMPLES   SFZ instrument files and the VSCO 2 CE sample folder
  WF_DUCK_TOOL, WF_MIX_QA          music_duck.py and music_mix_qa.py from the private scoring kit
  WF_MUSIC_PY                      Python for the music steps (default: this one)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "shorts_a2"))

import plan as planlib  # noqa: E402
import wfkit  # noqa: E402

PHONE_GAP = 18   # music team, 2026-12-25: D1 at duck target 18 measures 21 dB under the voice in the phone band


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd[:4]), "...", flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    d = Path(sys.argv[1]).resolve()
    b = d / "build"
    b.mkdir(exist_ok=True)
    plan = json.loads((d / "plan.json").read_text(encoding="utf-8"))
    errs = planlib.check(plan)
    if errs:
        sys.exit("plan rejected:\n" + "\n".join(errs))
    script = {"title": plan["title"], "lines": [{"id": ln["id"], "text": ln["text"]} for ln in plan["lines"]],
              "sources": plan["facts"]}
    (d / "script.json").write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    (b / "text.txt").write_text(" ".join(ln["text"] for ln in plan["lines"]), encoding="utf-8", newline="\n")

    w = d / "wf"
    (w / "build").mkdir(parents=True, exist_ok=True)
    wplan = wfkit.wf_fields(plan, cinema=True)
    (w / "plan.json").write_text(json.dumps(wplan, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    wf = [sys.executable, str(HERE / "wf.py"), str(w)]
    if "--picture-only" in sys.argv[2:]:
        timeline = json.loads((b / "timeline.json").read_bytes())
        if [(x["id"], x["text"]) for x in timeline["lines"]] != [(x["id"], x["text"]) for x in plan["lines"]]:
            sys.exit("timeline no longer matches the checked script")
        shutil.copy(b / "timeline.json", w / "build" / "timeline.json")
        run(wf + ["check"], cwd=ROOT)
        run(wf + ["picture-only"], cwd=ROOT)
        shutil.copy(w / "build" / "final.mp4", b / "final.mp4")
        return
    run(wf + ["voice"], cwd=ROOT)

    need = [k for k in ("WF_MUSIC_SFZ", "WF_MUSIC_SAMPLES", "WF_DUCK_TOOL", "WF_MIX_QA") if not os.environ.get(k)]
    if need:
        sys.exit("set " + ", ".join(need))
    sfz, samples, duck = os.environ["WF_MUSIC_SFZ"], os.environ["WF_MUSIC_SAMPLES"], os.environ["WF_DUCK_TOOL"]
    mpy = os.environ.get("WF_MUSIC_PY", sys.executable)
    bed = w / "build" / "bed.wav"
    run([mpy, HERE / "music_bed.py", w / "build" / "timeline.json", w / "plan.json", sfz, samples, bed])
    wplan["music"] = {"bed": str(bed), "phone_gap": PHONE_GAP, "python": mpy, "duck": duck,
                      "palette": "D1 sneaky suspense (picked 2026-12-25, level 2)"}
    (w / "plan.json").write_text(json.dumps(wplan, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")

    run(wf + ["check"], cwd=ROOT)       # stops the build on a caption collision, no peak, Doug off screen or bait
    run(wf + ["render"], cwd=ROOT)
    qa = os.environ["WF_MIX_QA"]
    if Path(qa).exists():
        tl = json.loads((w / "build" / "timeline.json").read_text(encoding="utf-8"))
        cuts = ",".join(f"{ln['start']:.2f}" for ln in tl["lines"][1:])   # the bed changes section on line cuts
        r = subprocess.run([mpy, "-I", qa, "--voice", str(w / "build" / "voice_fx.wav"), "--music",
                            str(w / "build" / "music_ducked.wav"), "--mix", str(w / "build" / "master.wav"),
                            "--phone-gap", "17", "23", "--gap", "8", "40", "--cuts", cuts], capture_output=True, text=True)
        print(r.stdout[-1500:])
        if "ERROR" in r.stdout.split("SUMMARY")[-1]:
            sys.exit("music mix QA found an error")
    for f in ("final.mp4", "master.wav", "timeline.json"):
        shutil.copy(w / "build" / f, b / f)
    print("WF build done:", b / "final.mp4")


if __name__ == "__main__":
    main()
