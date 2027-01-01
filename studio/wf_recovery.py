"""Bounded cloud recovery using only the existing monitor's permissions."""
import datetime as dt
import json
import os
import re

from .config import ROOT, load_config

RECEIPTS = ROOT / "data/monitor/wf-recovery.json"
TARGETS = (("shorts_a2", "a2-0035-", "Short 35"), ("longform_wf", "ep-0006-", "Episode 6"))


def retry(gh, workflow, now, seen):
    def latest():
        rows = json.loads(gh(["run","list","--workflow",workflow,"--branch","main","--limit","4",
                              "--json","databaseId,status,conclusion,updatedAt,event"]))
        if not rows or any(r["status"] != "completed" for r in rows):
            return None
        return rows[0]
    run = latest()
    if not run or run["conclusion"] != "failure" or run["event"] != "workflow_dispatch":
        return
    age = now - dt.datetime.fromisoformat(run["updatedAt"].replace("Z", "+00:00"))
    if not dt.timedelta(minutes=5) <= age < dt.timedelta(hours=3,minutes=45):
        return
    rid = str(int(run["databaseId"]))
    jobs = json.loads(gh(["run","view",rid,"--json","jobs"]))["jobs"]
    job = next((j for j in jobs if j["name"]=="fail" and j["conclusion"]=="success"),None)
    if not job:
        return
    log = gh(["run","view",rid,"--job",str(int(job["databaseId"])),"--log"])
    match = re.findall(r"(?m)\bWF_RESUME ([1-9][0-9]{0,7}) (write|judge|score) "+rid+r"\s*$", log)
    if len(match)!=1:
        return
    num,stage = match[0]
    if not any(j["name"]==stage and j["conclusion"]=="failure" for j in jobs):
        return
    key = f"{workflow}/{num}/{stage}"
    if key in seen or latest()!=run:
        return
    # The normal reserve job rereads the private state, switches, caps and approval gates.
    gh(["workflow","run",workflow,"--ref","main"])
    seen[key] = rid
    print("Requested one cloud recovery",key,rid)


def releases(now, seen, yt, send):
    for folder,prefix,label in TARGETS:
        paths = list((ROOT/folder/"posted").glob(prefix+"*.json"))
        if len(paths)!=1:
            continue
        row = json.loads(paths[0].read_bytes())
        vid = (row.get("youtube") or {}).get("id","")
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid) or vid in seen:
            continue
        if row.get("publish_at") and dt.datetime.fromisoformat(row["publish_at"].replace("Z","+00:00")) > now:
            continue
        items = yt().videos().list(part="status",id=vid).execute().get("items",[])
        if len(items)!=1 or items[0]["id"]!=vid:
            continue
        st = items[0]["status"]
        if st.get("uploadStatus")=="processed" and st.get("privacyStatus")=="public":
            if send(f"Doomed Doug {label} is public on YouTube. https://youtu.be/{vid}"):
                seen[vid] = now.isoformat(timespec="seconds")


def run(gh, now):
    if (os.getenv("GITHUB_REPOSITORY")!="cloudstrive6/doomed-doug-studio"
            or os.getenv("GITHUB_REF")!="refs/heads/main" or os.getenv("GITHUB_JOB")!="monitor"):
        return []
    from .youtube import yt
    from .notify import send
    seen = json.loads(RECEIPTS.read_bytes()) if RECEIPTS.is_file() else {}
    cfg = load_config()
    tasks = []
    if cfg["shorts"]["a2_auto"] is True and cfg["shorts"]["style"]=="wf":
        tasks.append(("a2shorts.yml",lambda:retry(gh,"a2shorts.yml",now,seen)))
    if cfg["production"]["wf_longform_auto"] is True:
        tasks.append(("wfepisode.yml",lambda:retry(gh,"wfepisode.yml",now,seen)))
    tasks.append(("publication",lambda:releases(now,seen,yt,send)))
    for label, task in tasks:
        try:
            task()
        except Exception as exc:
            print("::warning::Cloud recovery check incomplete",label,type(exc).__name__)
        if seen:
            RECEIPTS.write_text(json.dumps(seen,sort_keys=True,indent=1)+"\n",encoding="utf-8")
    print("Cloud recovery checks finished")
    return []
