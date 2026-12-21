"""Publish one A2 Modern Pop Short now: YouTube (public), Instagram Reel, Facebook Reel, TikTok.

Saves every platform ID to <dir>/published.json the moment it exists and skips platforms already done
(no automatic retry of a publishing POST). Once YouTube has it, a uniquely named copy goes to the private B2
bucket doomed-doug-finals (never blocks a post). Usage: py shorts_a2/publish_now.py shorts_a2/s01-botfly [platforms]
(platforms: youtube instagram facebook tiktok b2; none means all; `b2` alone retries a failed archive).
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

B2_HELPER = Path("D:/AI-Video/archive")  # shared PC helper; bucket and key per channel in its .env (never in this repo)


def archive_b2():
    """Keep a copy of the published render in the channel's private B2 bucket (Bryce, 2026-11-24, every channel).
    Runs once the Short is live on YouTube; never blocks or fails publishing; a rerun never uploads twice (the
    helper skips a file whose SHA-1 is already archived). The bucket key is the file name, so a uniquely named
    copy is archived, never build/final.mp4 (lesson 2026-12-21)."""
    if "b2" in pub or "youtube" not in pub:
        return
    try:
        sys.path.insert(0, str(B2_HELPER))
        from b2_archive import archive
        named = video.parent / f"a2-{d.name}.mp4"
        if not named.exists() or named.stat().st_size != video.stat().st_size:
            named.write_bytes(video.read_bytes())
        extras = [d / "script.json", pub_path]
        r = archive(named, channel="doomed-doug", kind="shorts",
                    meta={"title": title, "youtube": pub["youtube"]["id"], "format": "A2 Modern Pop Short"},
                    extras=extras)
        pub["b2"] = {"bucket": r["bucket"], "key": r["key"], "sha1": r["sha1"], "bytes": r["bytes"]}
        pub.pop("b2_error", None)
        print("b2", pub["b2"], "(already archived)" if r.get("skipped") else "")
    except Exception as e:  # archiving never holds a post; rerun with the 'b2' argument to retry
        pub["b2_error"] = str(e)[:300]
        print("b2 archive failed (post not affected):", pub["b2_error"])
    save()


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

archive_b2()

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

archive_b2()
print(json.dumps(pub, indent=2))
