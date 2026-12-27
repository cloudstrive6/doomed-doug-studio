"""Three thumbnails (A, B, C) for a WF long-form episode, drawn in code in the episode's own look (no AI images).

Each is the writer's choice from the kit: a set, Doug's face (shock or worry), the creature and its colours, and one to
three words. Layout from the channel's thumbnail lessons: Doug's big face on the left third, the creature large on the
right, the words big at the top right, nothing in the bottom-right corner (YouTube's time stamp sits there).

    py longform_wf/thumb.py <plan.json> <out_dir>      -> thumb_a.png, thumb_b.png, thumb_c.png (1280x720)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ["WF_ASPECT"] = "16:9"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shorts_wf"))
sys.path.insert(0, str(ROOT / "shorts_a2"))

from PIL import Image, ImageDraw  # noqa: E402

import wf  # noqa: E402
import wfkit  # noqa: E402


def draw(t: dict) -> Image.Image:
    W, H, SS = wf.W, wf.H, wf.SS
    img = Image.new("RGB", (wf.OW * SS, wf.OH * SS), wf.WHITE)
    d = ImageDraw.Draw(img)
    wf.Cam.z, wf.Cam.cx, wf.Cam.cy = 1.22, W / 2, 1000.0
    wf.CHIPS.clear()
    wfkit.SETS[t["set"]](img, d, 0.0)
    c1, c2 = wfkit.hexcol(t["color"]), wfkit.hexcol(t["color2"], (40, 40, 40))
    wfkit.CREATURES[t["creature"]](d, W * 0.70, 1160, 4.2, 0.4, c1, c2, True)
    wf.person(d, W * 0.25, 1830, 1.9, face=t["face"], look=0.7)
    wf.chip(d, W * 0.66, 560, t["text"].upper(), 170, fg=wf.WHITE, bg=wf.RED)
    return img.resize((1280, 720), Image.LANCZOS)


def main():
    plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for k, t in zip("abc", plan["thumbnails"]):
        f = out / f"thumb_{k}.png"
        draw(t).save(f, optimize=True)
        assert f.stat().st_size < 2_000_000, "YouTube thumbnails must be under 2 MB"
        print("thumbnail", f)


if __name__ == "__main__":
    main()
