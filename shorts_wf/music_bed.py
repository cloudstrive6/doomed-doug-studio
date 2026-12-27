"""D1 "sneaky suspense" music bed for an automated WF Short, made from real orchestral samples (no synths).

The music team's D1 palette (picked for Doomed Doug on 2026-12-25: "X at level 2"): pizzicato cellos walking in
D minor, violin pizzicato off-beats as it builds, tremolo violins rising into the peak, a full-string stab on the
hit and a beat of silence after it, then relief in F major for the last lines with a glockenspiel button at the end.
Everything is timed from the reel's own timeline (word times) and its hit words.

The samples are VSCO 2 Community Edition (CC0, Versilian Studios), played by the small SFZ sampler below, so the
cloud needs no audio plugin or binary: only numpy, scipy and soundfile.

    python music_bed.py <timeline.json> <wf_plan.json> <sfz_dir> <samples_dir> <out.wav>

The bed comes out at about -20 LUFS; music_duck.py then sets its level under the voice (phone-band gap).
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000


# ----------------------------------------------------------------- SFZ sampler
def parse_sfz(path: Path) -> list[dict]:
    """Regions with their inherited opcodes (control/global/group/region; curves are skipped)."""
    text = re.sub(r"//[^\n]*", "", path.read_text(encoding="utf-8", errors="replace"))
    regions, glob, group, cur, where = [], {}, {}, None, None
    for tok in re.finditer(r"<(\w+)>|(\w+)=(.*?)(?=\s+\w+=|\s*<|\s*$)", text, re.M):
        if tok.group(1):
            where = tok.group(1)
            if cur is not None:
                regions.append(cur)
                cur = None
            if where == "group":
                group = {}
            elif where == "region":
                cur = {**glob, **group}
            elif where == "global":
                glob = {}
            continue
        k, v = tok.group(2), tok.group(3).strip()
        if where == "region" and cur is not None:
            cur[k] = v
        elif where == "group":
            group[k] = v
        elif where in ("global", "control"):
            glob[k] = v
    if cur is not None:
        regions.append(cur)
    return [r for r in regions if "sample" in r]


def _ramp(x, lo, hi, rising):
    if hi <= lo:
        return 1.0 if (x >= lo if rising else x <= hi) else 0.0
    u = (x - lo) / (hi - lo)
    u = min(1.0, max(0.0, u))
    return u if rising else 1.0 - u


class Instrument:
    def __init__(self, sfz: Path, samples: Path):
        self.regions = parse_sfz(sfz)
        self.samples = samples
        self.cache = {}
        self.rr = {}

    def _wave(self, name):
        if name not in self.cache:
            x, sr = sf.read(self.samples / name.replace("\\", "/"), always_2d=True, dtype="float32")
            x = x.mean(axis=1)
            if sr != SR:
                x = signal.resample_poly(x, SR, sr).astype(np.float32)
            self.cache[name] = x
        return self.cache[name]

    def pick(self, key, vel, cc1):
        out = []
        for r in self.regions:
            if not int(r.get("lokey", 0)) <= key <= int(r.get("hikey", 127)):
                continue
            if not int(r.get("lovel", 1)) <= vel <= int(r.get("hivel", 127)):
                continue
            w = 1.0
            if "xfin_lovel" in r:
                w *= _ramp(vel, int(r["xfin_lovel"]), int(r["xfin_hivel"]), True)
            if "xfout_lovel" in r:
                w *= _ramp(vel, int(r["xfout_lovel"]), int(r["xfout_hivel"]), False)
            if "xfin_locc1" in r:
                w *= _ramp(cc1, int(r["xfin_locc1"]), int(r["xfin_hicc1"]), True)
            if "xfout_locc1" in r:
                w *= _ramp(cc1, int(r["xfout_locc1"]), int(r["xfout_hicc1"]), False)
            if w > 0.001:
                out.append((r, math.sqrt(w)))   # equal-power crossfade
        # round robin: keep one region per (layer) group of seq_position
        seqs = [r for r, _ in out if "seq_length" in r]
        if seqs:
            n = int(seqs[0]["seq_length"])
            k = self.rr.get(key, 0)
            self.rr[key] = k + 1
            pos = k % n + 1
            out = [(r, w) for r, w in out if "seq_length" not in r or int(r.get("seq_position", 1)) == pos]
        return out

    def note(self, key, vel, dur, cc1=100, sustain=True):
        """Mono audio of one note: pitch-shifted sample(s), held for dur (sustain) or left to ring, then released."""
        parts = []
        for r, w in self.pick(key, vel, cc1):
            x = self._wave(r["sample"])
            ratio = 2 ** ((key - int(r.get("pitch_keycenter", key))) / 12)
            n_out = int(len(x) / ratio)
            if n_out < 16:
                continue
            y = np.interp(np.arange(n_out) * ratio, np.arange(len(x)), x).astype(np.float32)
            vt = float(r.get("amp_veltrack", 100)) / 100
            g = (1 - vt) + vt * (vel / 127) ** 2
            rel = float(r.get("ampeg_release", 0.3))
            hold = int(dur * SR) if sustain else min(len(y), int(4.0 * SR))
            end = min(len(y), hold + int(rel * SR))
            y = y[:end].copy()
            if end > hold:
                y[hold:] *= np.linspace(1, 0, end - hold, dtype=np.float32)
            parts.append(y * g * w)
        if not parts:
            return np.zeros(1, dtype=np.float32)
        L = max(len(p) for p in parts)
        out = np.zeros(L, dtype=np.float32)
        for p in parts:
            out[:len(p)] += p
        return out


# ----------------------------------------------------------------- parts, hall, mix
class Part:
    def __init__(self, name, sfz, pan=0.0, hpf=70.0, predelay_ms=50, wet=0.35, level_lu=0.0, sustain=True):
        self.name, self.sfz, self.pan, self.hpf = name, sfz, pan, hpf
        self.predelay_ms, self.wet, self.level_lu, self.sustain = predelay_ms, wet, level_lu, sustain
        self.notes = []      # (start_s, dur_s, key, vel)
        self.env = None      # optional [(t, gain)] dynamics curve (the tremolo swell)

    def note(self, t, dur, key, vel):
        self.notes.append((t, dur, int(key), int(max(1, min(127, vel)))))


def render_part(p: Part, inst: Instrument, length: float, seed: int) -> np.ndarray:
    rnd = random.Random(seed)
    n = int(length * SR)
    out = np.zeros(n + SR * 5, dtype=np.float32)
    for t, dur, key, vel in p.notes:
        t += rnd.uniform(-0.006, 0.006) if not p.sustain else rnd.uniform(-0.01, 0.0)   # human timing
        vel = vel + (rnd.randint(-4, 4) if not p.sustain else 0)
        y = inst.note(key, max(1, min(127, vel)), dur, cc1=90 if p.sustain else 100, sustain=p.sustain)
        i = max(0, int(t * SR))
        out[i:i + len(y)] += y[:len(out) - i]
    out = out[:n]
    if p.env:
        ts, gs = zip(*sorted(p.env))
        out *= np.interp(np.arange(n) / SR, ts, gs).astype(np.float32)
    return out


def lufs(x: np.ndarray) -> float:
    """Integrated loudness (ITU-R BS.1770, gated), stereo or mono."""
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    b1, a1 = signal.iirfilter(2, 1500, btype="highpass", ftype="butter", fs=SR)  # close to the K pre-filter shelf
    sh = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                        [1.0, -1.69065929318241, 0.73248077421585], x, axis=0)
    k = signal.lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], sh, axis=0)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    pw = np.array([(k[i:i + blk] ** 2).mean(axis=0).sum() for i in range(0, max(1, len(k) - blk), hop)])
    pw = pw[pw > 0]
    if not len(pw):
        return -70.0
    l = -0.691 + 10 * np.log10(pw)
    pw = pw[l > -70]
    rel = -0.691 + 10 * np.log10(pw.mean()) - 10
    pw = pw[-0.691 + 10 * np.log10(pw) > rel]
    return float(-0.691 + 10 * np.log10(pw.mean())) if len(pw) else -70.0


def hall_ir(seconds=2.4, rt60=2.2, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * (10 ** (-3 * t / rt60))[:, None]
    dark = signal.sosfilt(signal.butter(2, 3500, "low", fs=SR, output="sos"), ir, axis=0)
    w = np.clip(t / 0.8, 0, 1)[:, None]
    ir = ir * (1 - w) + dark * w
    ir[: int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))[:, None]
    return ir / np.sqrt((ir ** 2).sum(axis=0, keepdims=True))


def mix(parts_audio, length, master_lufs=-20.0):
    n = int(length * SR)
    bus, send = np.zeros((n, 2)), np.zeros((n, 2))
    for p, mono in parts_audio:
        cur = lufs(mono)
        if cur > -69:
            mono = mono * 10 ** ((-30.0 + p.level_lu - cur) / 20)
        if p.hpf:
            mono = signal.sosfilt(signal.butter(2, p.hpf, "high", fs=SR, output="sos"), mono)
        a = (p.pan + 1) * math.pi / 4
        y = np.stack([mono * math.cos(a), mono * math.sin(a)], 1) * math.sqrt(2)
        bus += y
        d = int(p.predelay_ms * SR / 1000)
        send[d:] += y[: n - d] * p.wet
    ir = hall_ir()
    wet = np.stack([signal.fftconvolve(send[:, c], ir[:, c])[:n] for c in range(2)], 1)
    wet = signal.sosfilt(signal.butter(2, 220, "high", fs=SR, output="sos"), wet, axis=0)
    bed = bus + wet * 0.9
    bed *= 10 ** ((master_lufs - lufs(bed)) / 20)
    pk = np.max(np.abs(bed))
    if pk > 0.89:
        bed *= 0.89 / pk
    return bed


# ----------------------------------------------------------------- the D1 composer
def compose(tl: dict, plan: dict) -> tuple[list[Part], float]:
    lines = tl["lines"]
    length = float(tl["total"])
    hits = [ln["words"][min(w, len(ln["words"]) - 1)]["s"] for ln, pl in zip(lines, plan["lines"])
            for w in pl.get("hits", [])]
    peaks = hits[:2]
    first_word = lambda ln: ln["words"][0]["s"] if ln.get("words") else ln["start"]
    t_sci = lines[1]["start"] if len(lines) > 1 else 3.0
    n = len(lines)
    t_relief = first_word(lines[max(1, n - 2)])            # the last two lines turn to the relative major
    t_close = first_word(lines[-1])
    gap0 = lines[-2]["end"] if n > 1 else t_close           # breath before the close: the music rests
    words = [w for ln in lines for w in ln.get("words", [])]
    gaps = [(a["e"], b["s"]) for a, b in zip(words, words[1:]) if 0.25 < b["s"] - a["e"] < 2.2]

    def section(t):
        if t < t_sci:
            return "hook"
        if peaks and t < peaks[0]:
            return "build"
        if len(peaks) > 1 and t < peaks[1]:
            return "build2"
        if t < t_relief:
            return "after"
        return "close"

    def silent(t):
        return any(0 <= t - h < 0.55 for h in hits) or gap0 - 0.1 <= t < t_close

    def in_short_pause(t):
        return any(e - 0.05 <= t < s + 0.05 for e, s in gaps)

    root, bpm = 50, 100
    s = lambda beat: beat * 60.0 / bpm
    low = Part("cellos_pizz", "cellos_pizz", pan=0.35, hpf=55, predelay_ms=50, wet=0.32, level_lu=-2, sustain=False)
    hi = Part("violins_pizz", "violins_pizz", pan=-0.35, hpf=160, predelay_ms=55, wet=0.38, level_lu=-6, sustain=False)
    rise = Part("violins_trem", "violins_trem", pan=-0.3, hpf=180, predelay_ms=60, wet=0.45, level_lu=-3)
    pad = Part("violas_sus", "violas_sus", pan=0.15, hpf=120, predelay_ms=55, wet=0.5, level_lu=-9)
    stab = [Part("basses_spic", "basses_spic", pan=0.4, hpf=40, predelay_ms=50, wet=0.3, level_lu=-1, sustain=False),
            Part("cellos_spic", "cellos_spic", pan=0.3, hpf=55, predelay_ms=50, wet=0.3, level_lu=-3, sustain=False),
            Part("violins_spic", "violins_spic", pan=-0.35, hpf=160, predelay_ms=55, wet=0.35, level_lu=-4, sustain=False)]
    button = Part("glock", "glock", pan=0.2, hpf=200, predelay_ms=40, wet=0.35, level_lu=-10, sustain=False)

    minor_walk = [0, 0, 7, 0, 3, 0, 7, 6]
    major_root = root + 3
    major_walk = [0, 7, 4, 7, 5, 9, 7, 4]
    beat, k = 0.0, 0
    while s(beat) < length - 0.3:
        t = s(beat)
        sec = section(t)
        if not silent(t) and not (sec == "close" and in_short_pause(t)):
            on = beat % 1 == 0
            if sec == "hook":
                if on:
                    low.note(t, 0.3, root - 12 + minor_walk[k % 8], 54)
            elif sec in ("build", "build2", "after"):
                v = 60 + (10 if on else 0) + (6 if sec == "build2" else 0)
                low.note(t, 0.27, root - 12 + minor_walk[k % 8], v)
                if sec == "build2" and not on:
                    hi.note(t, 0.21, root + 12 + [0, 3, 7, 3][k % 4], 52)
            else:
                v = 56 + (8 if on else 0)
                low.note(t, 0.24, major_root - 12 + major_walk[k % 8], v)
                if not on:
                    hi.note(t, 0.18, major_root + 12 + [4, 7, 12, 7][k % 4], 46)
        beat += 0.5
        k += 1
    rise.env = [(0.0, 0.0)]
    for h in peaks:      # tremolo swell from 1.8 s before each peak, cut dead on the hit
        t0 = max(0.0, h - 1.8)
        for p_ in (root + 7, root + 12, root + 15):
            rise.note(t0, h - t0, p_, 90)
        rise.env += [(t0, 0.0), (t0 + 0.01, 0.1), (t0 + (h - t0) * 0.6, 0.45), (h - 0.05, 1.0), (h, 0.0)]
    for h in hits[:2]:
        for p_ in stab:
            p_.note(h, 0.3, {"basses_spic": root - 24, "cellos_spic": root - 12, "violins_spic": root + 12}[p_.name], 112)
    t0 = t_relief
    while t0 < gap0 - 0.5:   # soft held pad so the turn to major reads as relief
        L = min(4 * 60.0 / bpm, gap0 - t0)
        for p_ in (major_root - 12, major_root - 5, major_root + 4):
            pad.note(t0, L, p_, 70)
        t0 += L
    if len(hits) > 2:
        button.note(hits[2], 1.5, major_root + 24, 72)
    button.note(length - 0.9, 1.0, major_root + 31, 60)
    low.note(length - 0.9, 0.3, major_root - 12, 66)
    return [p for p in [low, hi, rise, pad, button] + stab if p.notes], length


def compose_episode(tl: dict, plan: dict) -> tuple[list[Part], float]:
    """A long-form episode (lines carry "chapter"): one D1 arc per chapter, so each chapter builds to its own peaks
    and lands on its own button, instead of one 45-second arc stretched over ten minutes."""
    lines, pl = tl["lines"], plan["lines"]
    merged: dict[str, Part] = {}
    order = []
    for c in sorted({x.get("chapter", 0) for x in pl}):
        idx = [i for i, x in enumerate(pl) if x.get("chapter", 0) == c]
        t0 = 0.0 if idx[0] == 0 else lines[idx[0]]["start"] - 0.05
        t1 = lines[idx[-1] + 1]["start"] - 0.05 if idx[-1] + 1 < len(lines) else float(tl["total"])

        def shift(ln):
            return {**ln, "start": ln["start"] - t0, "end": ln["end"] - t0,
                    "words": [{**w, "s": w["s"] - t0, "e": w["e"] - t0} for w in ln.get("words", [])]}
        parts, _ = compose({"total": t1 - t0, "lines": [shift(lines[i]) for i in idx]}, {"lines": [pl[i] for i in idx]})
        for p_ in parts:
            if p_.name not in merged:
                merged[p_.name] = Part(p_.name, p_.sfz, p_.pan, p_.hpf, p_.predelay_ms, p_.wet, p_.level_lu, p_.sustain)
                order.append(p_.name)
            m = merged[p_.name]
            m.notes += [(t + t0, d, k, v) for t, d, k, v in p_.notes]
            if p_.env:
                m.env = (m.env or []) + [(t + t0, g) for t, g in p_.env]
    return [merged[n] for n in order], float(tl["total"])


def main():
    tl = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    plan = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    sfz, samples, out = Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
    episode = any("chapter" in x for x in plan["lines"])
    parts, length = (compose_episode if episode else compose)(tl, plan)
    insts = {}
    audio = []
    for i, p in enumerate(parts):
        if p.sfz not in insts:
            insts[p.sfz] = Instrument(sfz / f"{p.sfz}.sfz", samples)
        audio.append((p, render_part(p, insts[p.sfz], length, seed=i + 1)))
    bed = mix(audio, length)
    sf.write(out, bed, SR, subtype="PCM_24")
    print(f"music bed {out} {length:.1f}s, {sum(len(p.notes) for p in parts)} notes, {lufs(bed):.1f} LUFS")


if __name__ == "__main__":
    main()
