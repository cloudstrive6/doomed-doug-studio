"""Publish one A2 Modern Pop Short now: YouTube (public), Instagram Reel, Facebook Reel, TikTok.

Saves every platform ID to <dir>/published.json the moment it exists and skips platforms already done
(no automatic retry of a publishing POST). Usage: py shorts_a2/publish_now.py shorts_a2/s01-botfly
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import truststore  # antivirus HTTPS interception on this PC
    truststore.inject_into_ssl()
except ImportError:
    pass
from studio.config import load_dotenv, load_config  # noqa: E402

load_dotenv()
d = Path(sys.argv[1]).resolve()
s = json.loads((d / "script.json").read_text(encoding="utf-8"))
video = d / "build" / "final.mp4"
pub_path = d / "published.json"
pub = json.loads(pub_path.read_text()) if pub_path.exists() else {}
only = sys.argv[2:]


def save():
    pub_path.write_text(json.dumps(pub, indent=2))


TAGS5 = "#shorts #botfly #parasites #science #whatif"
assert len(re.findall(r"#\w+", TAGS5)) <= 5
title = s["title"]
src = "\n".join("- " + x.split(" (")[0] for x in s["sources"])
desc = (f"A mosquito bites Doug. It was carrying botfly eggs. Five to ten weeks later, the bump moves.\n\n"
        f"Sources:\n{src}\n\nNarration is an AI voice (text-to-speech); the animation is drawn in code.\n\n{TAGS5}")
caption = (f"A mosquito bit Doug. It was carrying botfly eggs. 5 to 10 weeks later, the bump moved. "
           f"(Sources: CDC, University of Florida. AI narration.)\n\n{TAGS5}")
assert len(re.findall(r"#\w+", caption)) <= 5

if "youtube" not in pub and (not only or "youtube" in only):
    from googleapiclient.http import MediaFileUpload
    from studio.youtube import yt
    cfg = load_config()
    api = yt()
    body = {"snippet": {"title": title[:100], "description": desc,
                        "tags": ["doomed doug", "botfly", "human botfly", "parasites", "mosquito", "science",
                                 "what if", "animation", "nature horror"],
                        "categoryId": cfg["channel"]["category_id"], "defaultLanguage": "en",
                        "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "embeddable": True,
                       "license": "youtube", "containsSyntheticMedia": False},
            "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}
    r = api.videos().insert(part="snippet,status,paidProductPlacementDetails", body=body,
                            media_body=MediaFileUpload(str(video), chunksize=16 * 1024 * 1024,
                                                       resumable=True)).execute()
    pub["youtube"] = {"id": r["id"], "url": f"https://youtube.com/shorts/{r['id']}"}
    save()
    print("youtube", pub["youtube"])
    try:
        from studio.youtube import add_to_playlist
        add_to_playlist(api, r["id"], "Doomed Doug Shorts")
    except Exception as e:  # playlist is nice to have
        print("playlist skipped:", str(e)[:200])

if "instagram" not in pub and (not only or "instagram" in only):
    from studio import meta
    import subprocess
    name = "a2-s01-botfly.mp4"
    pubf = video.parent / name
    pubf.write_bytes(video.read_bytes())
    subprocess.run(["gh", "release", "upload", meta.PUBLIC_TAG, "--repo", meta.REPO, "--clobber", str(pubf)],
                   check=True)
    url = f"https://github.com/{meta.REPO}/releases/download/{meta.PUBLIC_TAG}/{name}"
    pub["public_url"] = url
    save()
    pub["instagram"] = meta.instagram_reel(url, caption)
    save()
    print("instagram", pub["instagram"])

if "facebook" not in pub and (not only or "facebook" in only):
    from studio import meta
    pub["facebook"] = meta.facebook_reel(video, caption)
    save()
    print("facebook", pub["facebook"])

if "tiktok" not in pub and (not only or "tiktok" in only):
    from studio import tiktok
    pub["tiktok"] = tiktok.post_video(video, caption)
    save()
    print("tiktok", pub["tiktok"])

print(json.dumps(pub, indent=2))
