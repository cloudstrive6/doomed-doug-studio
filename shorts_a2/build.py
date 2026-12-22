"""Build one A2 Modern Pop Short from a checked plan: voice, draw, mix, master. Plain code, no AI.

    py shorts_a2/build.py <short-dir> [--preview SECONDS...] [--skip-voice]

<short-dir>/plan.json must pass shorts_a2/plan.py. Writes <short-dir>/build/final.mp4 (1080x1920, 60 fps,
about -14 LUFS, true peak under -1 dBTP) plus script.json and text.txt for the checks.
Each step is skipped when its output is already newer than its input, so a rerun resumes.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from PIL import Image  # noqa: E402

import a2pop as P  # noqa: E402
import kit  # noqa: E402
import plan as planlib  # noqa: E402

W, H, FPS, SS = P.W, P.H, P.FPS, P.SS
TL = None
PLAN = None


def _scene_img(i, t, dx=0.0):
    lines = TL["lines"]
    s0 = 0.0 if i == 0 else lines[i]["start"] - 0.1
    s1 = lines[i + 1]["start"] - 0.1 if i + 1 < len(lines) else TL["total"]
    img = Image.new("RGB", (W * SS, H * SS), P.WHITE)
    P.Cam.z, P.Cam.cx, P.Cam.cy, P.Cam.dx = 1.0, W / 2, H / 2, dx
    kit.draw_scene(img, PLAN["lines"][i]["scene"], max(0.0, t - s0), s1 - s0)
    return img


def frame(n):
    t = n / FPS
    lines = TL["lines"]
    i = 0
    for j, ln in enumerate(lines):
        if t >= ln["start"] - 0.1:
            i = j
    since = t - (lines[i]["start"] - 0.1)
    if i > 0 and since < 0.2:  # whip: old slides left, new slides in from the right
        k = P.ease(since / 0.2)
        img = _scene_img(i, t, dx=W * (1 - k))
        old = _scene_img(i - 1, t, dx=-W * k)
        img.paste(old.crop((0, 0, int(W * (1 - k) * SS), H * SS)), (0, 0))
    else:
        img = _scene_img(i, t)
    cur = next((ln for ln in lines if ln["start"] <= t <= ln["end"] + 0.15), None)
    if cur:
        P.caption(img, cur["text"], t, cur["start"], cur["end"])
    return img.resize((W, H), Image.LANCZOS).tobytes()


def _init(tl, plan):
    global TL, PLAN
    TL, PLAN = tl, plan
    words = set()
    for ln in plan["lines"]:
        for a in ln["scene"].get("actors", []):
            words.add(a["kind"])
    for tag in plan["hashtags"]:
        words.add(tag.lstrip("#").lower())
    words |= {w.lower() for w in plan.get("keywords", []) if isinstance(w, str) and w.isalpha()}
    P.KEYWORDS = words - {"shorts", "whatif", "science"}


def newer(out: Path, *ins: Path) -> bool:
    return out.exists() and all(out.stat().st_mtime >= i.stat().st_mtime for i in ins if i.exists())


def run(cmd):
    subprocess.run(cmd, check=True)


def loudness(f):
    o = subprocess.run(["ffmpeg", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r" I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def main():
    d = Path(sys.argv[1]).resolve()
    b = d / "build"
    b.mkdir(exist_ok=True)
    plan_p = d / "plan.json"
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    errs = planlib.check(plan)
    if errs:
        sys.exit("plan rejected:\n" + "\n".join(errs))

    script_p = d / "script.json"
    script = {"title": plan["title"], "lines": [{"id": ln["id"], "text": ln["text"]} for ln in plan["lines"]],
              "sources": plan["facts"]}
    script_p.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    (b / "text.txt").write_text(" ".join(ln["text"] for ln in plan["lines"]), encoding="utf-8", newline="\n")

    tl_p = b / "timeline.json"
    if "--skip-voice" not in sys.argv and not newer(tl_p, script_p):
        run([sys.executable, str(HERE / "voice.py"), str(d)])
    tl = json.loads(tl_p.read_text())
    if [x["text"] for x in tl["lines"]] != [x["text"] for x in plan["lines"]]:
        sys.exit("timeline does not match the plan lines; rerun without --skip-voice")
    _init(tl, plan)

    if "--preview" in sys.argv:
        for s in sys.argv[sys.argv.index("--preview") + 1:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(b / f"prev_{s}.png")
        return

    vid = b / "video_noaudio.mp4"
    if not newer(vid, tl_p, plan_p, HERE / "kit.py", HERE / "a2pop.py"):
        n = int(tl["total"] * FPS)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf",
                               "18", "-pix_fmt", "yuv420p", str(vid) + ".part.mp4"], stdin=subprocess.PIPE)
        with Pool(initializer=_init, initargs=(tl, plan)) as p:
            for k, fb in enumerate(p.imap(frame, range(n), chunksize=8)):
                ff.stdin.write(fb)
                if k % 600 == 0:
                    print(f"frame {k}/{n}", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg encode failed")
        Path(str(vid) + ".part.mp4").replace(vid)

    # sound: narration + a soft whoosh on every scene change, then compress, gain to -14 LUFS, limit
    whoosh = b / "whoosh.wav"
    if not whoosh.exists():
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anoisesrc=d=0.35:c=pink:a=0.5", "-af",
             "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.12,afade=t=out:st=0.15:d=0.2,volume=0.35",
             "-ar", "48000", str(whoosh)])
    starts = [ln["start"] - 0.12 for ln in tl["lines"][1:]]
    inp = ["-i", str(b / "narration.wav")] + sum([["-i", str(whoosh)] for _ in starts], [])
    fc = ";".join(f"[{i + 1}:a]adelay={int(s * 1000)}|{int(s * 1000)}[w{i}]" for i, s in enumerate(starts))
    mix = "".join(f"[w{i}]" for i in range(len(starts)))
    fc += (f";[0:a]aresample=48000[n];{mix}amix=inputs={len(starts)}:normalize=0,volume=0.5[ws];"
           f"[n][ws]amix=inputs=2:normalize=0:duration=first[a]")
    run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", fc, "-map", "[a]", str(b / "mix.wav")])
    g = 15.0
    for _ in range(5):
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(b / "mix.wav"), "-af",
             f"acompressor=threshold=-24dB:ratio=3:attack=5:release=80,volume={g}dB,"
             "alimiter=limit=0.82:level=false:attack=2:release=40", "-ar", "48000", str(b / "master.wav")])
        I, _pk = loudness(b / "master.wav")
        if abs(I + 14) < 0.4:
            break
        g += -14 - I
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(b / "master.wav"), "-map", "0:v", "-map",
         "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         str(b / "final.mp4")])
    I, pk = loudness(b / "final.mp4")
    print(f"final {b / 'final.mp4'}  {tl['total']:.1f}s  {I} LUFS  peak {pk} dBFS")


if __name__ == "__main__":
    main()
