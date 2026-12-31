"""Bound, data-only continuation for a paused cloud reservation.

The external reviewer can return data. Only the trusted build and score stages
can change work state or approve output. No remote request executes locally.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def eligible(state):
    if not state.get("log"):
        return False
    stage = {"reserved": "write", "built": "(?:judge|score)"}.get(state["step"])
    return bool(stage and re.search(
        rf" paused at {stage}: [^:]+: Claude limit reached and the private worker "
        r"(?:gave no usable answer|is not set up)", state["log"][-1]))


def checkpoint(state, context):
    return digest([state["num"], state["prefix"], state["created"], context])


def load(store, key, state, context):
    if not eligible(state):
        return None
    addr = checkpoint(state, context)
    raw = store.get(key + "continuation/" + addr + ".json")
    if not raw or len(raw) > 2_000_000:
        return None
    data = json.loads(raw)
    if data.get("checkpoint") != addr:
        return None
    return data


def resume(store, key, state, ctx_path, stage):
    if stage != "write" or not eligible(state):
        return stage
    context = json.loads(Path(ctx_path).read_bytes())
    data = load(store, key, state, context)
    if not data or not data.get("plan") or not data.get("factcheck"):
        return stage
    print("Resuming a checked draft at build. Revalidating the plan and fact check.")
    return "build"


def draft(store, key, state, context, written):
    data = load(store, key, state, context) if not (Path(written) / "plan.json").exists() else None
    if data:
        return data["plan"], data["factcheck"]
    return tuple(json.loads((Path(written) / name).read_bytes())
                 for name in ("plan.json", "factcheck.json"))


def identity(name, prompt, schema, images):
    return digest([name, prompt, schema,
                   [hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in images]])


def reviews(store, key, state, technical):
    data = load(store, key, state, technical["sha256"]) if eligible(state) else None
    return data.get("reviews", {}) if data else {}


def reviewer(cache, original, validate):
    def run(name, prompt, schema, images=(), **kwargs):
        if cache and name in ("predict", "panel", "review", "trust"):
            record = cache.get(identity(name, prompt, schema, images))
            if record and record.get("provider") in ("claude", "grok", "codex"):
                return validate(record["answer"], schema, name), record["provider"]
        return original(name, prompt, schema, images=images, **kwargs)
    return run
