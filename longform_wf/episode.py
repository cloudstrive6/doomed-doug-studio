"""Validate a WF long-form episode plan (written by agents) before anything is voiced or drawn.

Bryce, 2026-12-27: "Native 8-10 min episode" in the WF look. An episode is a What If story in chapters; every line is
drawn with the same scene kit and checked by the same per-line rules as a cloud Short (shorts_a2/plan.py: kit names,
number ranges, no advice, Doug never calm against an animal), plus the episode rules below. The plan is untrusted
data: only names from the kit and numbers inside fixed ranges pass. Usage: py longform_wf/episode.py <plan.json>

Two stages write it:
  script   the writer's story (title, chapters of spoken lines, facts with two sources, thumbnails), checked by
           check_script() and then by a separate fact checker
  staging  one scene per line, chapter by chapter, with the spoken text unchanged (check_staged_chapter())
The finished plan.json is the script with every chapter's lines staged; check() checks all of it again.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shorts_a2"))
import plan as P  # noqa: E402
from kit import CREATURES, SETS  # noqa: E402

SLUG = re.compile(r"ep-\d{4}-[a-z0-9]+(?:-[a-z0-9]+){0,6}")
WORDS = (1550, 2000)        # 8 to 10 minutes at the Shorts' Charon pace (3.25 words a second, measured 2026-12-27)
LINES = (120, 210)
CHAPTERS = (6, 10)
CH_LINES = (8, 36)
FACTS = (10, 40)
BIG_MAX = 12                # shout words in the whole episode (Shorts allow 2 in 45 s; an episode is not a wall of them)
FACES = ("shock", "worry")


def _facts(facts, e):
    if not (isinstance(facts, list) and FACTS[0] <= len(facts) <= FACTS[1]):
        e.append(f"facts: {FACTS[0]} to {FACTS[1]} facts")
        return
    for i, f in enumerate(facts):
        if not P.fact_ok(f):
            e.append(f"facts[{i}]: a claim and two https sources on two different sites")


def _spoken(text, where, e):
    if not P._txt(text, 160):
        e.append(f"{where}.text: 1 to 160 plain characters (no dashes)")
        return 0
    m = P.ADVICE.search(text)
    if m:
        e.append(f"{where}: '{m.group(0)}' tells the viewer what to do (advice, a tip, safety step or treatment). "
                 "State a fact instead, or cut it: this channel never gives advice (trust rule 2026-12-25)")
    return len(text.split())


def _thumbs(th, e):
    if not (isinstance(th, list) and len(th) == 3):
        e.append("thumbnails: exactly 3 (A, B and C for YouTube's thumbnail test)")
        return
    for i, t in enumerate(th):
        w = f"thumbnails[{i}]"
        if not isinstance(t, dict):
            e.append(f"{w}: not an object")
            continue
        extra = set(t) - {"text", "creature", "color", "color2", "set", "face"}
        if extra:
            e.append(f"{w}: unknown keys {sorted(extra)}")
        txt = t.get("text")
        if not (P._txt(txt, 18) and len(str(txt).split()) <= 3):
            e.append(f"{w}.text: 1 to 3 words, up to 18 plain characters")
        elif P.ADVICE.search(txt):
            e.append(f"{w}.text: no advice on a thumbnail")
        if t.get("creature") not in CREATURES:
            e.append(f"{w}.creature: one of {sorted(CREATURES)}")
        if t.get("set") not in SETS:
            e.append(f"{w}.set: one of {sorted(SETS)}")
        if t.get("face") not in FACES:
            e.append(f"{w}.face: one of {list(FACES)}")
        for k in ("color", "color2"):
            if not (isinstance(t.get(k), str) and P.HEX.fullmatch(t[k])):
                e.append(f"{w}.{k}: #rrggbb")


def check_script(p: dict, prefix: str | None = None) -> list[str]:
    """The writer's story, before staging: chapters of spoken lines (no scenes yet)."""
    e = []
    if not isinstance(p, dict):
        return ["plan is not an object"]
    if not (isinstance(p.get("id"), str) and SLUG.fullmatch(p["id"])):
        e.append("id must look like ep-0001-topic-words")
    elif prefix and not p["id"].startswith(prefix + "-"):
        e.append(f"id must start with {prefix}-")
    extra = set(p) - {"id", "title", "description", "hashtags", "keywords", "facts", "thumbnails", "chapters", "framework", "advances"}
    if extra:
        e.append(f"unknown keys {sorted(extra)}")
    t = p.get("title")
    if not (isinstance(t, str) and t.startswith("What If") and P._txt(t, 70) and "#" not in t):
        e.append("title: starts with 'What If', up to 70 plain characters, no hashtags")
    d = p.get("description")
    if not (isinstance(d, str) and 200 <= len(d) <= 1500 and not re.search(r"[\u2013\u2014<>]", d) and not re.search(r"#\w", d)):
        e.append("description: 200 to 1500 characters, no dashes, markup or hashtags")
    tags = p.get("hashtags")
    if not (isinstance(tags, list) and 3 <= len(tags) <= 5 and
            all(isinstance(x, str) and re.fullmatch(r"#[A-Za-z0-9]{2,30}", x) for x in tags) and "#shorts" not in tags):
        e.append("hashtags: 3 to 5 tags, no #shorts (Bryce's 5-hashtag rule)")
    kw = p.get("keywords")
    if not (isinstance(kw, list) and len(kw) <= 12 and all(isinstance(k, str) and re.fullmatch(r"[A-Za-z]{2,20}", k) for k in kw)):
        e.append("keywords: up to 12 single words")
    _facts(p.get("facts"), e)
    _thumbs(p.get("thumbnails"), e)
    chs = p.get("chapters")
    if not (isinstance(chs, list) and CHAPTERS[0] <= len(chs) <= CHAPTERS[1]):
        return e + [f"chapters: {CHAPTERS[0]} to {CHAPTERS[1]} chapters"]
    words = n = 0
    ids = set()
    for c, ch in enumerate(chs):
        w = f"chapters[{c}]"
        if not isinstance(ch, dict) or set(ch) - {"title", "lines"}:
            e.append(f"{w}: an object with title and lines")
            continue
        if not P._txt(ch.get("title"), 40):
            e.append(f"{w}.title: up to 40 plain characters")
        lines = ch.get("lines")
        if not (isinstance(lines, list) and CH_LINES[0] <= len(lines) <= CH_LINES[1]):
            e.append(f"{w}.lines: {CH_LINES[0]} to {CH_LINES[1]} lines")
            continue
        for i, ln in enumerate(lines):
            lw = f"{w}.lines[{i}]"
            if not isinstance(ln, dict) or not {"id", "text"} <= set(ln):
                e.append(f"{lw}: id and text")
                continue
            if not (isinstance(ln["id"], str) and re.fullmatch(r"[a-z0-9_]{1,20}", ln["id"])) or ln["id"] in ids:
                e.append(f"{lw}.id: unique in the episode, a-z 0-9 _")
            ids.add(ln.get("id"))
            words += _spoken(ln.get("text"), lw, e)
            n += 1
    if not LINES[0] <= n <= LINES[1]:
        e.append(f"{n} lines; an episode has {LINES[0]} to {LINES[1]}")
    if not WORDS[0] <= words <= WORDS[1]:
        e.append(f"narration has {words} words; aim for 1650 to 1900 (8 to 10 minutes)")
    if "framework" in p:   # required of every new script (ep.py write); older episodes have none
        e += P.check_framework(p["framework"], [[x.get("id") for x in ch.get("lines", []) if isinstance(x, dict)]
                                                for ch in chs if isinstance(ch, dict)])
    return e


def check_staged_chapter(script_ch: dict, staged: dict, where: str, first: bool) -> list[str]:
    """One staged chapter: the same lines in the same order with the same words, each with a valid scene."""
    e = []
    lines = staged.get("lines") if isinstance(staged, dict) else None
    want = script_ch["lines"]
    if not (isinstance(lines, list) and len(lines) == len(want)):
        return [f"{where}: stage exactly the {len(want)} lines given, in order"]
    for i, (a, b) in enumerate(zip(want, lines)):
        if not isinstance(b, dict) or b.get("id") != a["id"] or b.get("text") != a["text"]:
            e.append(f"{where}[{i}]: keep id {a['id']!r} and its text exactly as written")
    P.check_lines(lines, e, where=where)
    bigs = sum(1 for x in lines if isinstance(x, dict) and isinstance(x.get("scene"), dict) and x["scene"].get("big"))
    if bigs > 3:
        e.append(f"{where}: {bigs} shout words in one chapter; 3 at most")
    for i in range(1, len(lines)):
        sa = lines[i - 1].get("scene") if isinstance(lines[i - 1], dict) else None
        sb = lines[i].get("scene") if isinstance(lines[i], dict) else None
        if isinstance(sa, dict) and isinstance(sb, dict) and sa.get("card") and sb.get("card"):
            e.append(f"{where}[{i}]: two cards in a row; put a story picture between science cards "
                     "(toon-what-if lesson 2026-11-27)")
    if first and lines and isinstance(lines[0], dict):
        sc = lines[0].get("scene") or {}
        if isinstance(sc, dict) and (sc.get("set") == "studio" or not sc.get("actors") or not sc.get("doug")):
            e.append(f"{where}[0]: open in the story world with Doug and the creature on screen from frame one")
    return e


def check(p: dict, prefix: str | None = None) -> list[str]:
    """The finished plan: the script rules plus every staged line."""
    bare = {**p, "chapters": [{"title": c.get("title"), "lines": [{"id": x.get("id"), "text": x.get("text")}
                                                                  for x in c.get("lines", []) if isinstance(x, dict)]}
                              for c in p.get("chapters", []) if isinstance(c, dict)]} if isinstance(p, dict) else p
    e = check_script(bare, prefix)
    if e:
        return e
    bigs = 0
    for c, ch in enumerate(p["chapters"]):
        e += check_staged_chapter(bare["chapters"][c], ch, f"chapters[{c}].lines", c == 0)
        bigs += sum(1 for x in ch["lines"] if (x.get("scene") or {}).get("big"))
    if bigs > BIG_MAX:
        e.append(f"{bigs} shout words in the episode; {BIG_MAX} at most")
    return e


def trim_big(lines: list, keep: int) -> int:
    """Drop shout words past the first `keep` in a chapter (a shout adds emphasis, never a claim). Returns how many went."""
    n = 0
    for x in lines:
        sc = x.get("scene") if isinstance(x, dict) else None
        if isinstance(sc, dict) and sc.get("big"):
            n += 1
            if n > keep:
                sc.pop("big")
    return max(0, n - keep)


def big_budget(n_chapters: int) -> list[int]:
    """The episode's BIG_MAX shout words shared out over its chapters, the earlier chapters first."""
    base, extra = divmod(BIG_MAX, n_chapters)
    return [base + (1 if c < extra else 0) for c in range(n_chapters)]


def flat(p: dict) -> dict:
    """The episode as one long list of lines (what the renderer and the WF kit read), with chapter starts marked."""
    lines = []
    for c, ch in enumerate(p["chapters"]):
        for i, ln in enumerate(ch["lines"]):
            lines.append({**ln, "chapter": c, **({"chapter_title": ch["title"]} if i == 0 else {})})
    return {"id": p["id"], "title": p["title"], "keywords": p.get("keywords", []), "lines": lines, "framework": p.get("framework", {}), "advances": p.get("advances", [])}


# ------------------------------------------------------------------ JSON schemas for the agents' structured answers
def _s(n=None, x=None):
    return {"type": "string", **({"minLength": n} if n else {}), **({"maxLength": x} if x else {})}


def script_schema() -> dict:
    line = {"type": "object", "additionalProperties": False, "required": ["id", "text"],
            "properties": {"id": _s(1, 20), "text": _s(1, 160)}}
    thumb = {"type": "object", "additionalProperties": False, "required": ["text", "creature", "color", "color2", "set", "face"],
             "properties": {"text": _s(1, 18), "creature": {"type": "string", "enum": sorted(CREATURES)},
                            "color": _s(7, 7), "color2": _s(7, 7), "set": {"type": "string", "enum": sorted(SETS)},
                            "face": {"type": "string", "enum": list(FACES)}}}
    return {"type": "object", "additionalProperties": False,
            "required": ["id", "title", "description", "hashtags", "keywords", "facts", "thumbnails", "framework", "chapters"],
            "properties": {
                "framework": P.framework_schema(),
                "id": _s(8, 60), "title": _s(10, 70), "description": _s(200, 1500),
                "hashtags": {"type": "array", "items": _s(3, 31), "minItems": 3, "maxItems": 5},
                "keywords": {"type": "array", "items": _s(2, 20), "maxItems": 12},
                "facts": {"type": "array", "minItems": FACTS[0], "maxItems": FACTS[1], "items": {
                    "type": "object", "additionalProperties": False, "required": ["claim", "urls"], "properties": {
                        "claim": _s(12, 400), "urls": {"type": "array", "items": _s(10, 500), "minItems": 2, "maxItems": 2}}}},
                "thumbnails": {"type": "array", "items": thumb, "minItems": 3, "maxItems": 3},
                "chapters": {"type": "array", "minItems": CHAPTERS[0], "maxItems": CHAPTERS[1], "items": {
                    "type": "object", "additionalProperties": False, "required": ["title", "lines"], "properties": {
                        "title": _s(1, 40),
                        "lines": {"type": "array", "items": line, "minItems": CH_LINES[0], "maxItems": CH_LINES[1]}}}}}}


def stage_schema(n: int) -> dict:
    scene = P.schema()["properties"]["lines"]["items"]["properties"]["scene"]
    line = {"type": "object", "additionalProperties": False, "required": ["id", "text", "scene"],
            "properties": {"id": _s(1, 20), "text": _s(1, 160), "scene": scene}}
    return {"type": "object", "additionalProperties": False, "required": ["lines"],
            "properties": {"lines": {"type": "array", "items": line, "minItems": n, "maxItems": n}}}


def kit_text() -> str:
    return P.kit_text().replace("(max 2 per Short)", "(at most 3 per chapter, 12 in the episode, only on real peaks)")


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    errs = check(plan)
    for x in errs:
        print("PLAN:", x)
    print("SUMMARY:", "PASS" if not errs else f"FAIL {len(errs)} problem(s)")
    sys.exit(1 if errs else 0)
