"""V9 editorial rules shared by cloud writers, desktop continuation and review."""
import re


BLOCKING = """
Storyboard the literal action of every clause before staging. Check it with captions and sound off. For a prediction, clearly enter a thought or imagined scene, play the predicted action through to its result, then return to reality on matching action. Never show only a bystander or a label while describing another subject doing something. Preserve identities, counts, positions and changed states from one line to the next. If the available actions cannot show a clause, rewrite the unlocked line to a supported visual or flag the missing shot. Keep predictions and examples distinct from observed facts.
For every scene copy one unique whitespace-delimited word of this line into cue, including original case and punctuation. Pick the decisive verb or the revealed detail. Set beat to duck, impact, move, hold or observe. A named animal is not a verb. Never animate a denied or hypothetical strike as contact. Use observe for comparisons. Put the changing subject first, specify its path and hold supporting actors still. Set zoom from 1 for geography to 1.8 for detail and focus on the clue. Carry direction, pose, eyeline and endpoints across lines. Change location on matching motion or a shared landmark. Time approach before the cue, contact or reveal on it, then let the response read. Keep the deciding object unobscured.
"""
LOOP = """
Required story structure within the existing framework and output fields. Compare two versions privately, a visible clue inviting a prediction or a verified outcome leaving its cause open. Choose the clearer one. Give Doug a concrete stake, let the viewer make a fair guess, show evidence that confirms or changes it, then pay off the promise in a visible consequence. Each new question must arise from that consequence. Close the last one. For a Short use one complete loop. For an episode resolve a local question in each chapter while advancing the opening mystery. Never delay warnings, invent stakes or state planning terms aloud.
"""
def direction(role):
    if role in ("script", "plan"):
        extra = ("""
Supply advances in chronological order, each with the exact starting line id in line and a short concrete change in change. Start on the first line. Mark a genuine change every 20 to 40 seconds, including across chapter boundaries. Aim for 85 to 100 spoken words between starts (roughly nine or ten breaths). Allow 55 to 120 words, with a shorter final payoff allowed. A reliable structure is nine chapters of about 190 words with two changes each, one at the start and another halfway through. Do not announce the changes. The line itself must perform the turn. No extra recap at chapter boundaries. Finish the previous question with a new action. Keep Doug human as an observer. Show any animal's effect on that animal. Each of the three thumbnail concepts must match the actual subject and action in the opening. No transformed narrator or implied experiment on people.
""" if role == "script" else """
Resolve the opening with a visible change by second 20 to 30, or earlier for a shorter story. Set up, show the decisive detail, then land its consequence. Leave out the second explanation and generic loop request. Stage the cause, detail and reaction at different distances. Change the view as each clue arrives. Keep a moving group in view, then isolate the consequential action. No invented footage labels or experimental claims. Draw the named subject as an actor in the hook, mechanism and payoff. Labels and cards cannot replace the subject.
""")
        return """
V9 evidence first. Open both links for each independent claim before writing the hook. For each URL locate the passage supporting the exact species, age, behavior, place and qualifiers you use. A general habitat account or a paper on another population may not support a specific predation claim. Prefer a direct, readable species account over a hard to inspect PDF when both cover the same fact. If you cannot verify both sources, narrow the claim to their intersection or remove that detail everywhere. Use a subject that can be shown with this kit. On revision re-open replacement sources and recheck every changed field, including the unchanged half of each source pair.

V9 story direction. Compare a visible outcome first with a clue first and use the clearer truthful promise. Enter on an action. Keep it moving through the title. Each sentence changes a decision, obstacle, observation or consequence. Replace repeated questions and summaries with a distinct action or evidence. Say a mechanism once. A replay must expose a new clue. Retain previous factual corrections. Respect the evidence, especially who experienced the effect. Keep source claims distinct from the imaginary scene.
""" + extra + LOOP + (BLOCKING if role == "plan" else "")
    if role == "factcheck":
        return """
In this single pass inspect both URLs of every pair, including the final claim. Report every mismatch together. Identify the claim and failing link and preserve the good link. Where possible give a directly verified replacement URL or a narrower supported wording. Never pass an unsupported statement. Only when every remaining issue can be resolved by replacing source URLs alone, format each fixes entry exactly as REPLACE_SOURCE 0 1 https://example.org/page with the actual zero-based facts index, zero-based URL index and the verified replacement URL. Explain it in report. Otherwise give ordinary fixes. Never suggest a link you have not opened.
"""
    if role == "stage":
        return """
""" + BLOCKING + """
V9 coverage. Anchor the new obstacle in a wide shot. Follow the approach, isolate the object as it changes, then show the reaction from the opposite end of the same sight line. Stage contact before recoil. Carry one landmark through the move. Vary depth, scale and blocking. Do not invent a lab control, species, footage label or data. Use the closest accurate kit subject. Keep motionless subjects still. A comparison needs the same scale.
"""
    if role in ("panel", "review"):
        return """
Check spoken verbs against visible actions including predictions, landings, captures and sleep. Report mismatches by line and distinguish missing visual evidence from proven errors. Reconstruct the stake, likely prediction, evidence and answer from the supplied material. Flag missing payoffs and unrelated resets. Cite line ids or times for mismatched actions, premature reactions, obstructed clues or broken motion across joins. Distinguish what stills prove from timing that needs playback. Never infer smooth motion from a storyboard.
Inspect the opening against each thumbnail, distinguish actual evidence from dramatization, and identify repeated information. Cite the times of any 40 second stretch without a new obstacle, observation, choice or consequence. A camera move alone is not progress.
"""
    return ""


def script_schema(schema):
    schema["required"].append("advances")
    schema["properties"]["advances"] = {"type":"array","minItems":14,"maxItems":32,
        "items":{"type":"object","additionalProperties":False,"required":["line","change"],
        "properties":{"line":{"type":"string","maxLength":20},
                      "change":{"type":"string","minLength":10,"maxLength":170}}}}
    return schema


def check(p, long=False):
    lines = [x for c in p["chapters"] for x in c["lines"]] if long else p["lines"]
    errs, seen, offsets, total = [], {}, {}, 0
    for x in lines:
        words = re.findall(r"[a-z0-9']+", x["text"].lower())
        offsets[x["id"]] = total
        total += len(words)
        if len(words) >= 5:
            phrase = tuple(words)
            if phrase in seen:
                errs.append(f"{x['id']} repeats {seen[phrase]}. Replace it with a new consequence.")
            seen[phrase] = x["id"]
    if not long:
        if (re.search(r"\b(fish|shark|crab|bird|frog|snake|spider|ant|mosquito|eel|jellyfish)s?\b",p.get("title",""),re.I)
                and not any((ln.get("scene") or {}).get("actors") for ln in lines)):
            errs.append("Missing animal actor. Draw the actual subject with the kit at the hook, action and payoff. Cards alone cannot represent it.")
        return errs
    turns = p.get("advances") or []
    if not turns or turns[0].get("line") != lines[0]["id"]:
        return errs + ["Start advances at the first spoken line."]
    if len(set(t["change"].lower().strip() for t in turns)) != len(turns):
        errs.append("Every advance needs a different change.")
    keys = [t["line"] for t in turns]
    if any(k not in offsets for k in keys):
        return errs + ["Use only existing line ids in advances."]
    for i,k in enumerate(keys):
        gap = (offsets[keys[i+1]] if i+1 < len(keys) else total) - offsets[k]
        if gap > 120 or (gap < 55 and i+1 < len(keys)):
            errs.append(f"{k}: {gap} words to next change. Place a real turn every 85 to 100 words.")
    return errs

def source_repair(draft, report):
    """Apply only unanimous, unambiguous URL-only fixes. Caller must independently recheck."""
    from copy import deepcopy
    from urllib.parse import urlsplit
    if report.get("verdict") != "FAIL" or not report.get("fixes"):
        return None
    result = deepcopy(draft)
    touched = set()
    for fix in report["fixes"]:
        match = re.fullmatch(r"REPLACE_SOURCE ([0-9]+) ([01]) (https://[^\s]+)", fix.strip())
        if not match:
            return None
        i,j = int(match[1]),int(match[2])
        if i >= len(result["facts"]) or i in touched:
            return None
        pair = result["facts"][i]["urls"]
        url = match[3]
        try:
            parts = urlsplit(url)
            if (not parts.hostname or "." not in parts.hostname or parts.username or parts.password
                    or parts.port or url in pair or parts.hostname == urlsplit(pair[1-j]).hostname):
                return None
        except ValueError:
            return None
        pair[j] = url
        touched.add(i)
    return result
