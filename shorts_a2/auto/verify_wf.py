"""Private replay of an already reviewed cut. No writes to the store or queue."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipe as P
import store as S


def require(value, message):
    if not value:
        raise ValueError(message)


def prepare(d, episode):
    n = int(os.environ["NUMBER"])
    require(n > 0, "invalid number")
    st = S.open_store()
    if episode:
        P.WORK = "ep/work/"
    state = S.get_json(st, f"{P.WORK}{n:04d}/state.json")
    require(state and state["num"] == n, "missing state")

    def read(name):
        return S.get_json(st, P.wk(state, name + ".json"))

    tech, approval = read("technical"), read("approval")
    plan, fc = read("plan"), read("factcheck")
    require(tech["renderer"]["engine"] == "wf" and approval["result"] in ("PASS", "OVERRIDE")
            and approval["sha256"] == tech["sha256"], "unapproved input")
    require(fc["verdict"] == "PASS" and not fc["fixes"] and fc["plan_sha256"] == P.sha_obj(plan),
            "unverified plan")
    (d / "build").mkdir(parents=True)
    P.wj(d / "plan.json", plan)
    P.wj(d / "build/timeline.json", read("timeline"))
    if episode:
        repair = {"lines": []}
        if tech.get("replaces"):
            repair = S.get_json(st, f"{P.WORK}{n:04d}/repair/{tech['replaces']}.json")
            require(repair["original"] == tech["replaces"] and repair["lines"], "missing pose holds")
        P.wj(d / "repair.json", repair)
    original = d / "original.mp4"
    require(st.download(P.wk(state, "final.mp4"), original) and S.sha256(original) == tech["sha256"],
            "wrong source file")
    P.kit_get(st, d / "kit")


def audio(path):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0",
                                    "-c", "copy", "-f", "hash", "-"])


def check(d, episode):
    build = P.REPO / ("longform_wf/build.py" if episode else "shorts_wf/auto_build.py")
    cmd = [sys.executable, build, d, "--picture-only"]
    with (d / "private.log").open("wb") as log:
        require(subprocess.run(cmd, cwd=P.REPO, stdout=log, stderr=log).returncode == 0, "build failed")
    proof = P.renderer_record(d, "wf")
    require(proof.get("version") == "V8" and proof["joins"] > 0, "missing direction")
    final = d / "build/final.mp4"
    stream = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_streams", "-of", "json", final]))["streams"][0]
    frames = int(P.rj(d / "build/timeline.json")["total"] * 60)
    require((stream["width"], stream["height"]) == ((1920, 1080) if episode else (1080, 1920))
            and stream["avg_frame_rate"] == "60/1" and int(stream["nb_frames"]) == frames, "picture mismatch")
    require(audio(final) == audio(d / "original.mp4"), "sound changed")
    for name, args in [("visual_qc", []), ("virality_gates", ["--format", "long" if episode else "short", "--json"])]:
        r = subprocess.run([sys.executable, "-I", d / "kit/tools" / (name + ".py"), *args, final],
                           capture_output=True, text=True)
        summary = r.stdout if name == "visual_qc" else r.stderr
        require(r.returncode == 0 and "PASS" in (summary.strip().splitlines() or [""])[-1], name + " failed")
        print(name, "PASS")
    print("V8", proof["shots"], "shots", proof["joins"], "moving joins", frames, "frames, identical audio",
          S.sha256(final))


if __name__ == "__main__":
    step, lane = sys.argv[1:]
    require(lane in ("short", "episode"), "invalid lane")
    work = Path(os.environ["RUNNER_TEMP"]) / ("picture-" + lane)
    {"prepare": prepare, "check": check}[step](work, lane == "episode")
