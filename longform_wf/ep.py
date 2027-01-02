"""WF long-form What If episodes, made and booked in the cloud (Bryce, 2026-12-27: "Native 8-10 min episode").

The same stages as the cloud Shorts (shorts_a2/auto/pipe.py), one GitHub Actions job each, so AI and keys never meet.
Judge, score and fail are the Shorts' own code, pointed at the episodes' store folder, prompts and names:

  reserve   no AI. Resumes unfinished work, or starts a new episode when fewer than QUEUE episodes wait to go public
            and none was started today (UTC). Off switch: config production.wf_longform_auto.
  write     AI, web search only, no keys. The writer writes the story (chapters of spoken lines, facts with two sources,
            thumbnails); episode.check_script() checks it; a separate fact checker opens the sources; failures go back
            to the writer, capped. Then a stager (no tools) plans every chapter's pictures with the WF kit, each chapter
            checked by trusted code with the Shorts' per-line trust rules, capped.
  build     no AI. Voice key and private store. Checks the plan again, voices, draws in 16:9, masters, checks, saves.
  judge     the Shorts' judge (prediction, then a simulated viewer panel), with episode prompts.
  score     the Shorts' scorer (reviewer and trust checker with no tools, the private kit, the standing override).
  fail      the Shorts' attempt counter (2 failures at one step skip the episode; a usage limit is not counted).
  publish   no AI. YouTube keys. Uploads the oldest approved episode as private with a publish time (12:00 New York,
            one long video a day, at least 18 h ahead), sets thumbnail A, keeps B and C for the thumbnail test,
            records the ID the moment it exists, archives the final to B2. A lost ID is found by title, never
            re-uploaded blindly.
"""
from __future__ import annotations

import argparse
import hashlib
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
AUTO = REPO / "shorts_a2" / "auto"
for p in (str(HERE), str(AUTO), str(REPO / "shorts_a2"), str(REPO)):
    if p not in sys.path:
        sys.path.insert(0, p)
import pipe as P  # noqa: E402
import store as S  # noqa: E402
import continuation
import story_direction
import agent  # noqa: E402
class _Episode:
    """episode.py (the plan rules) needs Pillow; the reserve and judge jobs install no Pillow, so load it on first use."""

    def __getattr__(self, name):
        import episode
        return getattr(episode, name)


E = _Episode()

# the Shorts' stages work on episodes through these hooks
REVISION = os.getenv("EP6_REVIEW") == "1"
P.WORK = "cinema/v3/episode/" if P.CINEMA else "ep/revisions/blue-minnow-01/" if REVISION else "ep/work/"
P.LESSONS = P.WORK+"lessons.json" if REVISION or P.CINEMA else "ep/lessons.json"
P.PROMPTS = HERE / "prompts"
P.NOUN = "episode"
P.LABEL = "Doomed Doug private revision" if REVISION else "Doomed Doug WF"
P.ARCHIVE_KIND, P.ARCHIVE_FORMAT = "longform", "WF flat explainer What If episode, 16:9 (cloud)"
P.card_format = lambda tech: (f"long 16:9, {tech['duration'] / 60:.1f} min, 1920x1080 60 fps, WF flat explainer, "
                              "English narration")

QUEUE = 2               # episodes waiting to go public before a new one is started
DAILY_STARTS = 1        # new episodes per UTC day (Bryce's rule: never two long videos on one day)
SCRIPT_ROUNDS = 3       # writer answers per episode (first draft plus two fix rounds)
CHECK_ROUNDS = 2        # fact-check answers per episode
STAGE_ROUNDS = 3        # stager answers per chapter
REVIEW_HOURS = 18       # config schedule.review_window_days 0.75: uploaded at least this long before going public
PUBLISH_TIME = "12:00"  # config schedule.publish_time, New York (06:00 NZ in summer)
ZONE = "America/New_York"
FRAMES = 30             # pictures the judges see
SEED = [
    "Line one: the strange thing is already happening to Doug, with a concrete number; never a channel intro.",
    "Never put two science explanations back to back without a story beat between them (toon-what-if w01).",
    "Use a running joke once or twice, never more (toon-what-if w01).",
    "Keep claims exactly as soft as the source ('can', 'up to', 'about').",
]


def enabled() -> bool:
    if os.environ.get("A2_FORCE") == "1":
        return True
    try:
        import yaml
        cfg = yaml.safe_load((REPO / "config" / "channel.yaml").read_text(encoding="utf-8"))
        return (cfg.get("production") or {}).get("wf_longform_auto") is True
    except Exception as e:
        print("cannot read the off switch, so staying off:", str(e)[:200])
        return False


# ------------------------------------------------------------------ reserve (no AI)
def label_request(st, s):
    # Single operator-authorized correction of a specific rejected picture.
    key = s.get("cut_sha256") or ""
    if (s.get("step") != "skipped" or s.get("num") != 5
            or hashlib.sha256(key.encode()).hexdigest() != "1bfe1278d9bd1c9488d7781f035d7f464337888834d88256e7dcf4dd26c12149"
            or os.getenv("A2_FORCE") != "1" or os.getenv("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or P.rj(Path(os.environ["GITHUB_EVENT_PATH"])).get("inputs", {}).get("book") != "false"):
        return None
    def read(name):
        return S.get_json(st, P.wk(s, name), None)
    if read("label-request.json") != {"original": key, "kind": "labels"}:
        return None
    prior = read("technical.json")
    blockers = {x["id"] for x in read("score/trust.json")["answers"] if x["blocker"]}
    if (prior["sha256"] != key or prior["renderer"]["version"] != "V8"
            or not {"CONTROL TRIAL", "FIELD FOOTAGE"} <= set(prior["on_screen"])
            or blockers != {"V13", "V18", "V23", "V25"} or not read("score/review.json")
            or st.get(P.wk(s, "approval.json")) is not None
            or st.get(P.wk(s, "label-attempt.json")) is not None):
        raise agent.Failed("label correction is spent or ineligible")
    previous = S.get_json(st, f"{P.WORK}{s['num']:04d}/repair/{prior['replaces']}.json")
    if previous["original"] != prior["replaces"]:
        raise agent.Failed("missing prior picture instructions")
    return {"original": key, "lines": previous["lines"]}


def check_thumbnail(s, appr, thumb):
    """Bind the booked thumbnail and its alternates to the same reviewed MP4."""
    expected = s.get("package_sha256") or s.get("artwork_sha256")
    if expected:
        hashes = appr.get("thumbnail_sha256", {})
        if (continuation.digest([appr["sha256"], hashes]) != expected
                or S.sha256(thumb) != hashes.get("thumb_a.png")):
            raise agent.Failed("thumbnail differs from approved package")


def reserve_revision(st, out):
    """One separate private revision, never reset or publish the rejected item."""
    key = "ep/work/0006/"
    original = "16bc63213b0bc9872a59304c03787335944ebb446e98cbf2eac1911b143f09a0"
    if (not REVISION or P.WORK != "ep/revisions/blue-minnow-01/"
            or os.getenv("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or os.getenv("A2_FORCE") == "1" or os.getenv("GITHUB_RUN_ATTEMPT") != "1"):
        raise agent.Failed("Invalid revision request")
    checkpoint=S.get_json(st,P.WORK+"0006/state.json")
    if not (checkpoint and checkpoint.get("run")=="53240133076" and checkpoint.get("original")==original
            and checkpoint.get("step")=="reserved" and checkpoint.get("attempts")=={"write":1}
            and not checkpoint.get("resume") and not checkpoint.get("id")
            and not any(st.get(P.WORK+"0006/"+k) is not None for k in
                        ("technical.json","plan.json","approval.json","score/review.json"))):
        P.out_var(stage="none")
        return 0
    before = S.get_json(st,key+"state.json")
    prior = S.get_json(st,key+"technical.json")
    trust = S.get_json(st,key+"score/trust.json")
    if (before.get("id") != "ep-0006-blue-minnow" or before.get("step") != "skipped"
            or prior.get("sha256") != original or st.get(key+"approval.json") is not None
            or {r["id"] for r in trust["answers"] if r["blocker"]} != {"V18","V20","V25"}):
        raise agent.Failed("Original rejection changed")
    s = dict(checkpoint,resume=os.environ["GITHUB_RUN_ID"])
    lessons=P.writer_lessons(S.get_json(st,"ep/lessons.json",None) or SEED)
    S.put_json(st,P.WORK+"lessons.json",lessons)
    P.wj(Path(out)/"ctx.json",dict(num=6,prefix=s["prefix"],stage="write",done=[],lessons=lessons))
    P.save_state(st,s)
    P.out_var(stage="write",num=6)
    return 0


def cmd_reserve(a):
    if not enabled():
        P.out_var(stage="none")
        print("WF long-form automation is off (config/channel.yaml production.wf_longform_auto)")
        return 0
    st = S.open_store()
    if P.CINEMA:
        return P.cinema_reserve(st,a.out,True)
    if REVISION:
        return reserve_revision(st,a.out)
    all_ = P.items(st)
    open_ = [s for s in all_ if s["step"] in P.NEXT]
    waiting = [s for s in all_ if s["step"] in ("ready", "booking") or
               (s["step"] == "booked" and s.get("publish_at", "") > P.now().isoformat())]
    correction = next((x for x in all_ if label_request(st, x)), None)
    if correction:
        s, stage, why = correction, "build", "one authorized label correction"
    elif open_:
        s = open_[0]
        stage = P.NEXT[s["step"]]
        why = f"resuming {s.get('id') or s['prefix']} at {stage}"
    elif len(waiting) >= QUEUE:
        P.out_var(stage="none")
        print(f"{len(waiting)} episodes already wait to go public; nothing to make")
        return 0
    elif sum(1 for s in all_ if s["created"][:10] == P.today()) >= DAILY_STARTS:
        P.out_var(stage="none")
        print("today's episode has been started already")
        return 0
    else:
        cnt = S.get_json(st, "ep/state/counter.json", {"next": 1})
        n = cnt["next"]
        cnt["next"] = n + 1
        S.put_json(st, "ep/state/counter.json", cnt)
        s = {"num": n, "prefix": f"ep-{n:04d}", "id": None, "step": "reserved", "attempts": {},
             "created": P.now().isoformat(), "log": []}
        P.save_state(st, s)
        stage, why = "write", f"new episode {s['prefix']}"
    done = [{"id": x.get("id"), "title": x.get("title")} for x in all_ if x.get("title")]
    lessons = S.get_json(st, P.LESSONS, None) or SEED
    P.wj(Path(a.out) / "ctx.json", {"num": s["num"], "prefix": s["prefix"], "stage": stage, "done": done,
                                    "lessons": P.writer_lessons(lessons)})
    stage = continuation.resume(st, P.wk(s, ""), s, Path(a.out) / "ctx.json", stage)
    P.out_var(stage=stage, num=s["num"])
    print(why)
    return 0


# ------------------------------------------------------------------ write (AI, web only, no keys)
def _stage_lines(ch):
    return "\n".join(f'{ln["id"]}: {ln["text"]}' for ln in ch["lines"])


def checked_script(path):
    import io,zipfile
    data=Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!="fafd847427c6fe5cf384c71c2490aa13c6a295abfb0973e3df5803e4e85afbf9":
        raise agent.Failed("Unexpected checkpoint archive")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        script=json.loads(z.read("script.json"))
        fc=json.loads(z.read("factcheck.json"))
    if (fc["verdict"]!="PASS" or fc["fixes"] or fc["script_sha256"]!=P.sha_obj(script)
            or script["id"]!="ep-0006-blue-minnow" or E.check_script(script,"ep-0006")
            or story_direction.check(script,True)):
        raise agent.Failed("Invalid script checkpoint")
    return script,fc


def cmd_write(a):
    ctx = P.rj(Path(a.ctx) / "ctx.json")
    out = Path(a.out)
    logs = out / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    base = P._prompt("script", kit=E.kit_text(), prefix=ctx["prefix"],
                     lessons="\n".join("- " + x for x in ctx["lessons"]),
                     done="\n".join(f"- {d['title']}" for d in ctx["done"]) or "- none yet")
    if REVISION:
        base += """
Correct the blue minnow episode. Keep id ep-0006-blue-minnow and Doug as the human observer who can pause an imaginary chase. Start with one green bass facing seven silver minnows and one blue minnow. Invite a prediction about which fish is caught. Show why the answer changes when the group grows. Recheck Landeau and Terborgh on the confusion effect at https://scholars.duke.edu/publication/801906 and independent supporting sources. In groups of eight, odd coloring affected bass success catching both ordinary and unusual minnows. At fifteen the study did not detect that increase. Never assert safety or zero risk. Separate imaginary action from research. All three thumbnails show the blue fish. No claims about location or outcomes the animation cannot show. Each chapter pays off one observable question before changing the comparison. Keep the narration concise without repeating the explanation.
"""
    providers, note, script = [], "", None
    writes = checks = 0
    proposal = None
    try:
        done_script = out / "script.json"
        if REVISION:
            script,fc=checked_script("checked-script.zip")
            P.wj(done_script,script)
            P.wj(out/"factcheck.json",fc)
            providers.extend(fc["providers"])
        if done_script.exists():      # a re-run of this job keeps a checked script
            script = P.rj(done_script)
        while script is None or not done_script.exists():
            if writes >= SCRIPT_ROUNDS:
                raise agent.Failed(f"no checked script after {writes} drafts and {checks} fact checks; last: {note[:400]}")
            if proposal is not None:
                # A source-only correction consumes a round and never counts as approval.
                script, proposal = proposal, None
                writes += 1
                print("Applying source-only corrections for independent recheck")
            else:
                prompt = base + (f"\n\n## Fix this earlier draft\n\n{note}\n\nEarlier draft:\n{json.dumps(script)}" if note else "")
                writes += 1
                script, prov = agent.run(f"script{writes}", prompt, story_direction.script_schema(E.script_schema()), tools=("WebSearch", "WebFetch"),
                                         search=True, turns=140, timeout=3600, logdir=logs)
                providers.append(prov)
            P.clean_page_links(script)
            errs = E.check_script(script, ctx["prefix"]) or story_direction.check(script, True)
            if REVISION and (script.get("id") != "ep-0006-blue-minnow" or
                             any(t.get("creature") != "fish" for t in script.get("thumbnails",[]))):
                errs.append("Preserve ep-0006-blue-minnow and fish thumbnails.")
            if isinstance(script, dict) and "framework" not in script:
                errs.append("framework: missing; name the Kaltstein framework and map its beats, re-hooks and reward")
            if errs:
                note = note + "\nKeep every prior factual correction. The plan checker refused it:\n" + "\n".join("- " + e for e in errs[:40])
                continue
            if checks >= CHECK_ROUNDS:
                raise agent.Failed(f"the fact checker failed {checks} drafts; last: {note[:400]}")
            checks += 1
            fc, prov = agent.run(f"factcheck{checks}", P._prompt("factcheck") + "\n\nThe episode:\n" +
                                 json.dumps(script, ensure_ascii=False), P.FACT_SCHEMA, tools=("WebSearch", "WebFetch"),
                                 search=True, turns=140, timeout=3600, logdir=logs)
            providers.append(prov)
            if fc["verdict"] == "PASS" and not fc["fixes"]:
                P.wj(done_script, script)
                P.wj(out / "factcheck.json", {**fc, "script_sha256": P.sha_obj(script), "providers": providers})
                break
            proposal = story_direction.source_repair(script, fc)
            note = ("The fact checker failed it. Make every required fix, and carry the same true wording into EVERY "
                    "field that states that claim. Change nothing else.\nRequired:\n" +
                    "\n".join("- " + x for x in fc["fixes"]) +
                    ("\nOptional (use if they help):\n" + "\n".join("- " + x for x in fc["optional"]) if fc["optional"] else "") +
                    "\n\nReport:\n" + fc["report"][:3000])
        # staging: one stager answer per chapter, checked by trusted code
        chapters = []
        n = len(script["chapters"])
        budget = E.big_budget(n)
        for c, ch in enumerate(script["chapters"]):
            where = ("It opens the episode: line one is in the story world with Doug and the creature on screen."
                     if c == 0 else "The chapter before ended with: " + script["chapters"][c - 1]["lines"][-1]["text"])
            prompt = P._prompt("stage", title=script["title"], num=str(c + 1), total=str(n), chapter=ch["title"],
                               where=where, kit=E.kit_text(), lines=_stage_lines(ch), big=str(budget[c]))
            if REVISION:
                prompt += """
Omit all optional overlay fields entirely (label, label_color, big, card and actor labels). Never use null or empty placeholders. Use one exact unique whitespace token in cue, keeping its punctuation. Keep Doug on the left at x .2. For the opening comparison, put a large green fish first (size 1.45), seven separate silver fish (count 7, size .32, color #C0C8D0), and one blue fish (size .32, color #2274EE). Keep counts and colors consistent with each line. Use realistic fish blocking and match movement across locations. Show the bass capture result with the same framing at both sizes. Never use a safety or risk label. Vary framing through zoom and focus. Leave at least one word before the cue on each location change.
"""
            staged, fix = None, ""
            for r in range(1 if REVISION and c==0 else 0,STAGE_ROUNDS):
                ask = prompt + (f"\n\n## Fix your earlier answer\n\n{fix}\n\nEarlier answer:\n{json.dumps(staged)}" if fix else "")
                name=f"stage{c + 1}_{r + 1}"
                try:
                    staged, prov = agent.run(name, ask, E.stage_schema(len(ch["lines"])), turns=6,
                                             timeout=1500, logdir=logs)
                except agent.Failed as exc:
                    if not str(exc).startswith(name+".lines["):
                        raise
                    prompt += "\nPrevious answer failed schema validation. Regenerate this chapter only. "+str(exc)[:200]
                    fix=""
                    continue
                providers.append(prov)
                errs = E.check_staged_chapter(ch, staged, f"chapters[{c}].lines", c == 0)
                if not errs:
                    break
                fix = "The plan checker refused it:\n" + "\n".join("- " + e for e in errs[:40])
            else:
                raise agent.Failed(f"chapter {c + 1} could not be staged in {STAGE_ROUNDS} answers: {fix[:400]}")
            cut = E.trim_big(staged["lines"], budget[c])
            if cut:
                print(f"chapter {c + 1}: {cut} shout word(s) over its share of {budget[c]} dropped")
            chapters.append({"title": ch["title"], "lines": staged["lines"]})
        plan = {**script, "chapters": chapters}
        errs = E.check(plan, ctx["prefix"])
        if errs:
            raise agent.Failed("the staged episode failed the final check: " + "; ".join(errs[:5]))
        fc = P.rj(out / "factcheck.json")
        P.wj(out / "plan.json", plan)
        P.wj(out / "factcheck.json", {**fc, "plan_sha256": P.sha_obj(plan), "providers": providers})
        P.wj(out / "status.json", {"stage": "write", "result": "ok"})
        print("written:", plan["id"], plan["title"])
        return 0
    except agent.Paused as e:
        P.wj(out / "status.json", {"stage": "write", "result": "paused", "reason": str(e)[:500]})
        print("::warning::", e)
        return 75
    except agent.Failed as e:
        P.wj(out / "status.json", {"stage": "write", "result": "failed", "reason": str(e)[:500]})
        print("::error::", e)
        return 1


# ------------------------------------------------------------------ build (no AI)
def _frames(final: Path, tl: dict, dest: Path, thumb: Path, hold=()) -> list[dict]:
    """What the judges see: thumbnail A, the first seconds, then frames spread through the episode."""
    dest.mkdir(parents=True, exist_ok=True)
    shots = [{"t": 0.0, "what": "thumbnail A (what viewers see before they click)", "thumb": True},
             {"t": 0.4, "what": "opening frame"}, {"t": 3.0, "what": "3 seconds in"}]
    total = tl["total"]
    step = total / (FRAMES - len(shots) + 1)
    for k in range(1, FRAMES - len(shots) + 1):
        t = k * step
        ln = next((x for x in tl["lines"] if x["start"] <= t < x["end"] + 0.2), None)
        shots.append({"t": round(t, 1), "what": f"line '{ln['id']}'" if ln else "between lines"})
    if hold:
        # Keep opening, mid-episode and pre-thaw checks inside the image budget.
        for i, key in zip((3, len(shots)//2, len(shots)-2), (hold[1:2] or hold[:1]) + [hold[len(hold)//2], hold[-1]]):
            line = next(x for x in tl["lines"] if x["id"] == key)
            shots[i] = {"t": round((line["start"] + line["end"]) / 2, 2), "what": f"line '{key}'"}
        shots.sort(key=lambda shot: shot["t"])
    for i, s in enumerate(shots):
        f = dest / f"f{i:02d}.jpg"
        if s.pop("thumb", False):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(thumb), "-vf", "scale=960:540", "-q:v", "4",
                            str(f)], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(s["t"]), "-i", str(final), "-frames:v", "1",
                            "-vf", "scale=960:540", "-q:v", "4", str(f)], check=True)
        s["file"] = f.name
    return shots


def cmd_build(a):
    st = S.open_store()
    ctx = P.rj(Path(a.ctx) / "ctx.json")
    s = S.get_json(st, f"{P.WORK}{ctx['num']:04d}/state.json")
    look = Path(a.out)
    look.mkdir(parents=True, exist_ok=True)
    try:
        if s.get("package_sha256") and s["step"] != "built":
            raise agent.Failed("packaged episode cannot be rendered")
        if s["step"] == "reserved":
            plan, fc = continuation.draft(st, P.wk(s, ""), s, ctx, a.written)
            if fc.get("verdict") != "PASS" or fc.get("fixes") or fc.get("plan_sha256") != P.sha_obj(plan):
                raise agent.Failed("the fact check does not cover this exact plan")
            errs = E.check(plan, s["prefix"]) or story_direction.check(plan, True)
            if errs:
                raise agent.Failed("plan refused by the trusted checker: " + "; ".join(errs[:5]))
            S.put_json(st, P.wk(s, "plan.json"), plan)
            S.put_json(st, P.wk(s, "factcheck.json"), fc)
            s.update(step="written", id=plan["id"], title=plan["title"])
            s["log"].append(f"{P.now().isoformat()} written ({'/'.join(fc.get('providers', []))})")
            P.save_state(st, s)
        correction = label_request(st, s)
        if s["step"] == "skipped" and not correction:
            raise agent.Failed("no authorization to rebuild skipped episode")
        repair = correction
        if correction:
            prior = S.get_json(st, P.wk(s, "technical.json"))
        if s["step"] == "built" and not s.get("package_sha256") and continuation.eligible(s):
            prior = S.get_json(st, P.wk(s, "technical.json"))
            repair = S.get_json(st, P.wk(s, "repair/" + prior["sha256"] + ".json"))
        if P.CINEMA and ctx.get("stage")=="judge":
            if (s["step"]!="built" or repair or s.get("panel_resume")!=os.environ["GITHUB_RUN_ID"]
                    or S.get_json(st,P.wk(s,"technical.json"))["sha256"]!=ctx["master"]):
                raise agent.Failed("review resume cannot render or change master")
        import production3d
        if os.getenv('TIDEFRAME_VOICE')=='1':
            if repair:
                raise agent.Failed('A picture repair needs an approved native performance')
            if s['step']=='written' and True:
                plan=S.get_json(st,P.wk(s,'plan.json'))
                fc=S.get_json(st,P.wk(s,'factcheck.json'))
                if fc['verdict']!='PASS' or fc['fixes'] or fc['plan_sha256']!=P.sha_obj(plan):
                    raise agent.Failed('timeline input changed')
                return production3d.prepare_voice(st,plan,E.flat(plan),True)
            P.out_var(picture='no')
            return 0
        if s["step"] == "written" or repair:
            plan = S.get_json(st, P.wk(s, "plan.json"))
            with tempfile.TemporaryDirectory(prefix="ep-build-") as tmp:
                d = Path(tmp) / plan["id"]
                d.mkdir()
                P.wj(d / "plan.json", plan)
                kit = P.kit_get(st, Path(tmp) / "kit")
                cmd = [sys.executable, str(HERE / "build.py"), str(d)]
                env = os.environ.copy()
                if repair:
                    fc = S.get_json(st, P.wk(s, "factcheck.json"))
                    if (repair.get("original") != prior["sha256"] or (not correction and prior.get("replaces"))
                            or fc.get("verdict") != "PASS" or fc.get("fixes")
                            or fc.get("plan_sha256") != P.sha_obj(plan) or E.check(plan, s["prefix"])
                            or not repair.get("lines")
                            or set(repair["lines"]) - {x["id"] for x in E.flat(plan)["lines"]}
                            or any(st.get(P.wk(s, name)) for name in (("approval.json",) if correction else
                                   ("approval.json", "score/review.json", "score/trust.json")))):
                        raise agent.Failed("picture revision must target an unapproved, checked first cut")
                    if not st.download(P.wk(s, "final.mp4"), d / "original.mp4") or S.sha256(d / "original.mp4") != prior["sha256"]:
                        raise agent.Failed("original file changed")
                    P.wj(d / "repair.json", repair)
                    (d / "build").mkdir()
                    for name in ("thumb_a.png", "thumb_b.png", "thumb_c.png", "timeline.json"):
                        if not st.download(P.wk(s, name), d / "build" / name):
                            raise agent.Failed("missing input for picture revision")
                    if correction:
                        S.put_json(st, P.wk(s, "label-attempt.json"), {"run": os.environ["GITHUB_RUN_ID"]})
                    cmd.append("--picture-only")
                else:
                    production3d.collect(st,d,plan,True)
                    env.update(P.wf_env(st, Path(tmp), kit))
                r = subprocess.run(cmd, cwd=REPO, env=env)
                if r.returncode:
                    raise agent.Failed("the episode build failed (see the build log)")
                b = d / "build"
                final = b / "final.mp4"
                qc = subprocess.run([sys.executable, "-I", str(kit / "tools/visual_qc.py"), str(final)],
                                    capture_output=True, text=True)
                gates = subprocess.run([sys.executable, "-I", str(kit / "tools/virality_gates.py"), "--format", "long",
                                        "--json", str(final)], capture_output=True, text=True)
                qc_line = (qc.stdout.strip().splitlines() or [""])[-1]
                gate_line = (gates.stderr.strip().splitlines() or [""])[-1]
                print("visual_qc:", qc_line)
                print("virality_gates:", gate_line)
                if qc.returncode or "PASS" not in qc_line:
                    raise agent.Failed("visual check failed: " + qc_line[:300])
                if gates.returncode or "PASS" not in gate_line:
                    raise agent.Failed("virality gates failed: " + gate_line[:300])
                (b / "gates.json").write_text(gates.stdout, encoding="utf-8")
                tl = P.rj(b / "timeline.json")
                checks = repair["lines"] if repair else []
                if correction:
                    def audio_hash(file):
                        return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(file),
                                                        "-map", "0:a:0", "-c", "copy", "-f", "hash", "-"])
                    words = set(P.rj(d / "wf" / "build" / "visible.json"))
                    if (not {"COMPARISON", "ANIMATION"} <= words or {"CONTROL TRIAL", "FIELD FOOTAGE"} & words
                            or P.renderer_record(d, "wf")["version"] != "V8"
                            or audio_hash(final) != audio_hash(d / "original.mp4")
                            or tl != S.get_json(st, P.wk(s, "timeline.json"))):
                        raise agent.Failed("label, timing or audio mismatch")
                    checks = checks[:2] + ["c5_11", "c9_01"]
                shots = _frames(final, tl, b / "frames", b / "thumb_a.png", checks)
                art = {}
                if (d / "wf/build/native.json").exists() or P.rj(d / "wf" / "plan.json").get("cinema") == 9:
                    from shutil import copyfile
                    thumbnails = []
                    for ch in "abc":
                        name = f"thumb_{ch}.png"
                        art[name] = S.sha256(b / name)
                        copyfile(b / name, b / "frames" / name)
                        thumbnails.append({"file": name, "t": 0., "what": "thumbnail " + ch.upper()
                                           + (" (default)" if ch=="a" else " (alternate)")})
                    shots = thumbnails + shots[1:]
                if repair:
                    # Publish the new pointer only after every upload. The prior cut stays addressable.
                    for name in ("chapters.json", "master.wav"):
                        if not st.download(P.wk(s, name), b / name):
                            raise agent.Failed("missing original asset")
                    s = {**s, "cut_sha256": S.sha256(final)}
                    if s["cut_sha256"] == prior["sha256"]:
                        raise agent.Failed("picture revision made no change")
                    if correction and any(st.get(P.wk(s, name)) is not None for name in
                                          ("technical.json", "approval.json", "score/review.json", "score/trust.json")):
                        raise agent.Failed("expected a fresh revision")
                    S.put_json(st, P.wk(s, "plan.json"), plan)
                    S.put_json(st, P.wk(s, "factcheck.json"), fc)
                for f in ("final.mp4", "gates.json", "timeline.json", "master.wav", "chapters.json",
                          "thumb_a.png", "thumb_b.png", "thumb_c.png"):
                    st.upload(b / f, P.wk(s, f))
                for sh in shots:
                    st.upload(b / "frames" / sh["file"], P.wk(s, "frames/" + sh["file"]))
                lufs = subprocess.run(["ffmpeg", "-i", str(final), "-af", "ebur128=peak=true", "-f", "null", "-"],
                                      capture_output=True, text=True).stderr
                flat = E.flat(plan)
                tech = {"renderer": P.renderer_record(d, "wf"),
                        "visual_qc": qc_line, "gates": gate_line, "duration": tl["total"], "shots": shots,
                        "sha256": S.sha256(final), "lufs": re.findall(r" I:\s+(-?[\d.]+) LUFS", lufs)[-1:],
                        "on_screen": [x for ln in flat["lines"] for x in
                                      ([ln["scene"].get("label")] + [ln["scene"].get("big")] +
                                       [str((ln["scene"].get("card") or {}).get("value") or "")]) if x] +
                        [t["text"] for t in plan["thumbnails"]]}
                if art:
                    tech["thumbnail_sha256"] = art
                    s["artwork_sha256"] = continuation.digest([tech["sha256"], art])
                if tech["renderer"].get("version") in ("V7", "V8", "V9", "Native60"):
                    tech["on_screen"] = P.rj(d / "wf" / "build" / "visible.json") + [t["text"] for t in plan["thumbnails"]]
                if repair:
                    tech["replaces"] = prior["sha256"]
                    if not st.download(P.wk(s, "final.mp4"), d / "verify.mp4") or S.sha256(d / "verify.mp4") != tech["sha256"]:
                        raise agent.Failed("picture revision readback failed")
                S.put_json(st, P.wk(s, "technical.json"), tech)
            s["step"] = "built"
            s["look"] = "wf"
            s["log"].append(f"{P.now().isoformat()} built ({tech['duration'] / 60:.1f} min)")
            P.save_state(st, s)
        plan = S.get_json(st, P.wk(s, "plan.json"))
        tech = S.get_json(st, P.wk(s, "technical.json"))
        tl = json.loads(st.get(P.wk(s, "timeline.json")).decode())
        for sh in tech["shots"]:
            frame = look / "frames" / sh["file"]
            if not st.download(P.wk(s, "frames/" + sh["file"]), frame):
                raise agent.Failed("missing review frame")
            if (s.get("package_sha256") or s.get("artwork_sha256")) and sh["file"].startswith("thumb_"):
                if S.sha256(frame) != tech["thumbnail_sha256"][sh["file"]]:
                    raise agent.Failed("review image changed")
        P.wj(look / "seen.json", {"title": plan["title"], "length_seconds": round(tl["total"], 1),
                                  "transcript": [{"start": round(x["start"], 1), "end": round(x["end"], 1),
                                                  "text": x["text"]} for x in tl["lines"]],
                                  "on_screen_words": tech["on_screen"], "frames": tech["shots"]})
        agent.prepare_panel(look, tech["shots"])
        cached = continuation.reviews(st, P.wk(s, ""), s, tech)
        if cached:
            # Only the same viewer data already produced by judge can cross the job boundary.
            P.wj(look / "viewer-cache.json", {k: v for k, v in cached.items()
                                                      if v.get("stage") in ("predict", "panel")})
        P.wj(look / "status.json", {"stage": "build", "result": "ok"})
        return 0
    except agent.Failed as e:
        P.wj(look / "status.json", {"stage": "build", "result": "failed", "reason": str(e)[:500]})
        print("::error::", e)
        return 1


# ------------------------------------------------------------------ publish: book it on YouTube (no AI)
def _fmt(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def texts(plan, chapters):
    tags = [t for t in plan["hashtags"] if re.fullmatch(r"#[A-Za-z0-9]{2,30}", t) and t != "#shorts"][:P.TAG_LIMIT]
    seen, src = set(), []
    for f in plan["facts"]:
        for u in (x.split("#")[0] for x in f["urls"]):
            if u not in seen:
                seen.add(u)
                src.append(u)
    ch = "\n".join(f"{_fmt(c['t'])} {c['title']}" for c in chapters) if len(chapters) >= 3 else ""
    desc = (plan["description"] + ("\n\nChapters\n" + ch if ch else "") + "\n\nSources:\n" +
            "\n".join("- " + u for u in src[:20]) + "\n\n" + " ".join(tags))
    assert not re.search(r"AI (narration|voice)", desc, re.I), "no AI-narration note in post text"
    assert len(re.findall(r"(?<!\w)#\w+", re.sub(r"https?://\S+", "", desc))) <= P.TAG_LIMIT, "too many hashtags"
    return desc[:4900]


class Poster:
    """The real YouTube calls. Tests swap this for a fake."""

    def booked_days(self) -> set:
        """New York dates that already have a long video going public (scheduled uploads on the channel)."""
        from zoneinfo import ZoneInfo
        from studio.youtube import yt
        api = yt()
        ch = api.channels().list(part="contentDetails", mine=True).execute()["items"][0]
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        ids = [it["snippet"]["resourceId"]["videoId"] for it in
               api.playlistItems().list(part="snippet", playlistId=up, maxResults=50).execute().get("items", [])]
        out = set()
        if ids:
            for v in api.videos().list(part="status,contentDetails", id=",".join(ids)).execute().get("items", []):
                pa = v["status"].get("publishAt")
                m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"].get("duration", ""))
                secs = sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
                if pa and secs > 180:
                    out.add(dt.datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ZoneInfo(ZONE)).date())
        return out

    def upload(self, file, plan, desc, publish_at, thumb):
        from googleapiclient.http import MediaFileUpload
        from studio.config import load_config
        from studio.youtube import yt, add_to_playlist
        api = yt()
        body = {"snippet": {"title": plan["title"][:100], "description": desc,
                            "tags": ["doomed doug", "what if", "animation", "science", "animals"] +
                                    [t.lstrip("#") for t in plan["hashtags"]][:8] + plan.get("keywords", [])[:6],
                            "categoryId": load_config()["channel"]["category_id"], "defaultLanguage": "en",
                            "defaultAudioLanguage": "en"},
                "status": {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False,
                           "embeddable": True, "license": "youtube", "containsSyntheticMedia": False},
                "paidProductPlacementDetails": {"hasPaidProductPlacement": False}}
        req = api.videos().insert(part="snippet,status,paidProductPlacementDetails", body=body,
                                  media_body=MediaFileUpload(str(file), chunksize=16 * 1024 * 1024, resumable=True))
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        vid = resp["id"]
        warn = []
        try:
            api.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
        except Exception as e:
            warn.append(f"thumbnail not set ({str(e)[:150]})")
        try:
            add_to_playlist(api, vid, "animals")
        except Exception as e:
            warn.append(f"playlist skipped ({str(e)[:150]})")
        got = api.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        if not got.get("publishAt"):
            warn.append("YouTube did not keep the publish time; schedule it in Studio")
        return {"id": vid, "url": f"https://youtu.be/{vid}", "warnings": warn}

    def find(self, title, since=""):
        found = P.POSTERS.find_youtube(title, since)
        if found:
            found["url"] = f"https://youtu.be/{found['id']}"
        return found


POSTER = Poster()


def publish_slot(booked: set, at=None) -> dt.datetime:
    """The first 12:00 New York at least REVIEW_HOURS away on a day with no other long video."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(ZONE)
    earliest = (at or P.now()).astimezone(tz) + dt.timedelta(hours=REVIEW_HOURS)
    hh, mm = map(int, PUBLISH_TIME.split(":"))
    d = earliest.date()
    for _ in range(120):
        cand = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=tz)
        if cand >= earliest and d not in booked:
            return cand
        d += dt.timedelta(days=1)
    raise RuntimeError("no free day in the next 120")


def cmd_publish(a):
    if not enabled():
        print("WF long-form automation is off (config/channel.yaml production.wf_longform_auto)")
        return 0
    st = S.open_store()
    todo = [s for s in P.items(st) if s["step"] in ("ready", "booking")]
    if not todo:
        print("no approved episode to book")
        return 0
    s = todo[0]
    plan = S.get_json(st, P.wk(s, "plan.json"))
    appr = S.get_json(st, P.wk(s, "approval.json"))
    posted = S.get_json(st, P.wk(s, "posted.json"), {}) or {}
    with tempfile.TemporaryDirectory(prefix="ep-post-") as tmp:
        file, thumb = Path(tmp) / f"{plan['id']}.mp4", Path(tmp) / "thumb_a.png"
        if not appr or not st.download(P.wk(s, "final.mp4"), file) or S.sha256(file) != appr["sha256"]:
            s["step"] = "skipped"
            s["log"].append(f"{P.now().isoformat()} refused to book: the file does not match its approval")
            P.save_state(st, s)
            P.notify(f"Doomed Doug WF episode {plan['id']} NOT booked: the stored file does not match the approved one.")
            return 0
        if not st.download(P.wk(s, "thumb_a.png"), thumb):
            raise agent.Failed("thumbnail missing")
        P.verify_pilot(st, s, plan, appr)
        check_thumbnail(s, appr, thumb)
        if s.get("artwork_sha256"):
            for name in ("thumb_b.png","thumb_c.png"):
                picture = st.get(P.wk(s,name))
                if not picture or hashlib.sha256(picture).hexdigest() != appr["thumbnail_sha256"].get(name):
                    raise agent.Failed("alternate thumbnail differs from approval")
        chapters = S.get_json(st, P.wk(s, "chapters.json"), []) or []
        desc = texts(plan, chapters)
        if not posted.get("youtube") and posted.get("youtube_started"):
            since = (dt.datetime.fromisoformat(posted["youtube_started"]) - dt.timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
            found = POSTER.find(plan["title"], since)
            if found:
                posted["youtube"] = found
            elif P.now() - dt.datetime.fromisoformat(posted["youtube_started"]) < dt.timedelta(hours=2):
                print("an upload started less than 2 h ago and isn't visible yet; waiting, no second upload")
                return 0
            else:
                posted.pop("youtube_started", None)
        if not posted.get("youtube"):
            mine = {dt.date.fromisoformat(x["publish_day"]) for x in P.items(st) if x.get("publish_day")}
            when = publish_slot(POSTER.booked_days() | mine)
            publish_at = when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            s.update(step="booking", publish_day=when.date().isoformat(), publish_at=publish_at)
            P.save_state(st, s)
            posted.update(youtube_started=P.now().isoformat(), publish_at=publish_at,
                          youtube_tries=posted.get("youtube_tries", 0) + 1)
            S.put_json(st, P.wk(s, "posted.json"), posted)
            try:
                posted["youtube"] = POSTER.upload(file, plan, desc, publish_at, thumb)
                posted.pop("youtube_started", None)
            except Exception as e:
                posted.pop("youtube_started", None)
                posted["youtube_error"] = str(e)[:300]
                s["step"] = "skipped" if posted["youtube_tries"] >= P.ATTEMPTS else "ready"
                s.pop("publish_day", None)
                S.put_json(st, P.wk(s, "posted.json"), posted)
                P.save_state(st, s)
                P.notify(f"Doomed Doug WF episode {plan['id']}: YouTube upload failed ({str(e)[:200]}). " +
                         ("Skipped." if s["step"] == "skipped" else "One more try at the next run."))
                return 0
            S.put_json(st, P.wk(s, "posted.json"), posted)
        P.archive_final(st, s, plan, posted, file)
        side = posted.get("b2")
        S.put_json(st, P.wk(s, "posted.json"), posted)
    s["step"] = "booked"
    s["title"] = plan["title"]
    s["log"].append(f"{P.now().isoformat()} booked on YouTube for {s.get('publish_at')}")
    P.save_state(st, s)
    rec = {"id": plan["id"], "title": plan["title"], "publish_at": s.get("publish_at"), "youtube": posted["youtube"]}
    P.wj(HERE / "posted" / f"{plan['id']}.json", rec)   # public record (IDs only), committed by the workflow
    from zoneinfo import ZoneInfo
    nz = dt.datetime.fromisoformat(s["publish_at"].replace("Z", "+00:00")).astimezone(ZoneInfo("Pacific/Auckland"))
    warn = posted["youtube"].get("warnings") or []
    P.notify(f"Doomed Doug WF episode booked: {plan['title']} goes public {nz:%a %d %b %H:%M} NZ. "
             f"{posted['youtube']['url']} | Thumbnails B and C are in the store for a Test & Compare in Studio."
             + (" WARNINGS: " + "; ".join(warn) if warn else "") + ("" if side else " (B2 archive will retry.)"))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reserve"); r.add_argument("--out", required=True)
    w = sub.add_parser("write"); w.add_argument("--ctx", required=True); w.add_argument("--out", required=True)
    b = sub.add_parser("build"); b.add_argument("--ctx", required=True); b.add_argument("--written", default="written")
    b.add_argument("--out", required=True)
    j = sub.add_parser("judge"); j.add_argument("--look", required=True); j.add_argument("--out", required=True)
    sc = sub.add_parser("score"); sc.add_argument("--ctx", required=True); sc.add_argument("--look", required=True)
    sc.add_argument("--judged", required=True); sc.add_argument("--out", required=True)
    f = sub.add_parser("fail"); f.add_argument("--ctx", required=True); f.add_argument("--statuses", required=True)
    f.add_argument("--stage", default="")
    sub.add_parser("publish")
    a = ap.parse_args()
    if (P.CINEMA or REVISION) and (a.cmd == "publish" or os.getenv("GITHUB_RUN_ATTEMPT") != "1"):
        raise agent.Failed("Private correction cannot publish or rerun")
    fn = {"reserve": cmd_reserve, "write": cmd_write, "build": cmd_build, "judge": P.cmd_judge, "score": P.cmd_score,
          "fail": P.cmd_fail, "publish": cmd_publish}[a.cmd]
    sys.exit(fn(a))


if __name__ == "__main__":
    main()
