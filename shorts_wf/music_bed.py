"""Story-specific Tideframe scores on the approved acoustic VSCO 2 CE palette."""
from __future__ import annotations

import hashlib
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
    bus, send = np.zeros((n, 2),dtype=np.float32), np.zeros((n, 2),dtype=np.float32)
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
    wet = np.stack([signal.oaconvolve(send[:, c], ir[:, c].astype(np.float32))[:n] for c in range(2)], 1)
    wet = signal.sosfilt(signal.butter(2, 220, "high", fs=SR, output="sos"), wet, axis=0)
    bed = bus + wet * 0.9
    bed *= 10 ** ((master_lufs - lufs(bed)) / 20)
    pk = np.max(np.abs(bed))
    if pk > 0.89:
        bed *= 0.89 / pk
    return bed


# ----------------------------------------------------------------- cue score
def spot(tl, plan, cfg):
    """Spot a film against the same words and actions used by the picture worker."""
    length = float(tl["total"])
    if len(cfg["lines"]) != len(tl["lines"]) or len(plan["lines"]) != len(tl["lines"]):
        raise ValueError("score must cover every spoken line")
    cues = []
    for i, (row, director, edit) in enumerate(zip(tl["lines"], cfg["lines"], plan["lines"])):
        if row["id"] != director["id"] or edit["id"] != row["id"] or director["text"] != row["text"]:
            raise ValueError("score and picture are not the same script")
        word = row["words"][director["action"]]
        if word != director["words"][director["action"]] and word["w"] != director["words"][director["action"]]["w"]:
            raise ValueError("picture cue is not a spoken word")
        action = round(float(director["words"][director["action"]]["s"]) * 60) / 60
        if not 0 <= action < length:
            raise ValueError("score cue outside film")
        loc = director["scene"]["set"]
        kinds = {a["kind"] for a in director["subjects"]}
        event = director["event"]
        text = row["text"].lower()
        danger = bool(re.search(r"\b(lunge|chase|teeth|danger|pounce|predator|hunt|snap|bite|attack|strike|caught|swallow)\w*", text))
        discovery = bool(re.search(r"\b(found|measured|experiment|research|real|record|discover|revea|both|actually|scientist)\w*", text))
        if i == len(tl["lines"]) - 1:
            feel = "release"
        elif event == "hold" or director.get("hold"):
            feel = "suspend"
        elif event == "duck" or (danger and not discovery):
            feel = "pursuit"
        elif discovery or event == "impact":
            feel = "reveal"
        elif "bird" in kinds or loc == "sky":
            feel = "flight" if loc != "night" else "nocturne"
        elif kinds.intersection({"fish", "shark", "jelly", "octopus"}) or loc in ("ocean", "swamp"):
            feel = "current"
        elif event == "move":
            feel = "stride"
        else:
            feel = "question"
        chapter = edit.get("chapter", str(row["id"]).split("_")[0] if "_" in str(row["id"]) else 0)
        cues.append(dict(line=row["id"], chapter=chapter, set=loc, start=float(row["start"]),
                         end=float(row["end"]), event=event, action=round(action, 4), feel=feel,
                         emphasis=[round(f / 60, 4) for f in director.get("peak", [])]))
    return cues


def score(tl, plan, cfg):
    """One original theme per story. The same intervals return in new voicings and rhythms."""
    cues = spot(tl, plan, cfg)
    length = float(tl["total"])
    story = "\n".join(x["text"] for x in tl["lines"])
    identity = hashlib.sha256(story.encode("utf-8")).hexdigest()
    rng = random.Random(int(identity[:16], 16))
    sea = sum(c["feel"] == "current" for c in cues) > len(cues) * .12
    root = rng.choice([46, 48, 50, 51, 53])
    scale = [0, 2, 3, 5, 7, 9, 10] if sea else [0, 2, 4, 5, 7, 9, 11]
    bpm = rng.choice([76, 80, 84, 88] if sea else [86, 90, 94, 98, 102])
    motif = [0, rng.choice([2, 4, 5]), rng.choice([1, 3]), rng.choice([-1, 0, 4])]
    # Voice the same harmonic family in different orders. Chapter cues vary
    # orchestration and direction while the pulse flows across the edit.
    progression = rng.choice([[0, 3, 5, 1, 4, 2, 3, 4], [0, 5, 3, 1, 2, 6, 4, 3],
                              [0, 4, 1, 5, 3, 6, 2, 4]])
    palette = [
        ("violas_sus", -.09, 115, .38, -2),
        ("cellos_pizz", .28, 57, .28, -4),
        ("violins_pizz", -.29, 135, .35, -5),
        ("violins_trem", -.26, 145, .46, -8),
        ("cellos_spic", .23, 58, .27, -5),
        ("basses_spic", .16, 37, .23, -6),
        ("violins_spic", -.30, 150, .31, -6),
        ("glock", .13, 320, .49, -12),
    ]
    parts = {name: Part(name, name, pan=pan, hpf=hp, wet=wet, level_lu=gain,
                        sustain=name.endswith(("_sus", "_trem"))) for name, pan, hp, wet, gain in palette}
    def pitch(degree):
        octave, d = divmod(degree, 7)
        return root + scale[d] + octave * 12

    def play(name, t, d, degree, vel):
        if t < 0 or t >= length - .055 or d < .045:
            return
        midi = pitch(degree)
        lo, hi = {"glock": (75, 94), "basses_spic": (25, 43), "cellos_pizz": (37, 60),
                  "cellos_spic": (36, 59), "violas_sus": (48, 70)}.get(name, (60, 83))
        while midi < lo:
            midi += 12
        while midi > hi:
            midi -= 12
        parts[name].note(t, min(d, length-t), midi, vel)

    beat = 60 / bpm
    chapters = list(dict.fromkeys(c["chapter"] for c in cues))
    phrase = 0
    cooldown = -1
    for i, c in enumerate(cues):
        a = c["action"]
        start = 0 if i == 0 else c["start"]
        end = cues[i+1]["start"] if i+1 < len(cues) else length
        chapter = chapters.index(c["chapter"])
        head = not i or c["chapter"] != cues[i-1]["chapter"]
        change = bool(i and c["set"] != cues[i-1]["set"])
        feel = c["feel"]
        # Shift harmony at chapter entries, changes of location and answers.
        if i and (head or change or i % 2 or feel in ("reveal", "pursuit")):
            phrase += 1
        h = progression[(phrase + chapter) % len(progression)]
        if feel == "release":
            h = 0
        if feel == "suspend":
            h = 4
        c["harmony"] = [pitch(h), pitch(h+2), pitch(h+4)]
        # Gentle sustained inner voices carry across a cut. A frozen scene
        # thins to one held interval; a real strike has room to ring.
        pad = 45 if feel in ("suspend", "nocturne") else 57
        width = 3 if feel == "suspend" else 4
        end_pad = end if feel != "suspend" else min(end, max(start + .7, a + .29))
        for degree in (h, h + width):
            play("violas_sus", start, end_pad - start + .08, degree, pad)
        if feel in ("flight", "nocturne", "release") or head:
            play("violas_sus", start + .05, end_pad - start, h+2, pad-8)
        if feel == "suspend":
            play("cellos_pizz", max(start, a-.04), .2, h-7, 52)
            continue
        # Beat subdivisions stay on one global clock. A long-short 6/8
        # figure flows underwater; flight has a broad rising pickup.
        grid = beat / (3 if sea else 2)
        bar = 6 if sea else 8
        voice = motif if chapter % 3 != 1 else [0, -motif[1], -motif[2], motif[3]]
        for k in range(math.ceil(start/grid), math.ceil(end/grid)):
            t = k * grid
            slot = k % bar
            if abs(a - t) < .14 and feel in ("pursuit", "reveal"):
                continue
            if feel in ("pursuit", "stride"):
                if slot in (0, 3, bar-1):
                    play("cellos_spic", t, .19, h - 7 + (4 if slot == 3 else 0), 77 if slot == 0 else 58)
                elif slot % 2 == 0:
                    play("violins_spic", t, .14, h + voice[(k//2) % 4] + 7, 56)
            elif feel == "current":
                if slot in (0, 4):
                    play("cellos_pizz", t, .25, h - 7 + (4 if slot else 0), 65 if not slot else 51)
                elif slot in (2, 3) and (chapter + k//bar) % 3 != 1:
                    play("violins_pizz", t, .18, h + voice[(slot + k//bar) % 4] + 7, 49)
            elif feel in ("flight", "question", "reveal"):
                if slot == 0:
                    play("cellos_pizz", t, .23, h-7, 59)
                if slot in (1, 4, bar-1) and feel != "reveal":
                    play("violins_pizz", t, .22, h + 7 + voice[(k//bar+slot) % 4], 51)
        # A question gets a hanging fragment; its answer completes the figure.
        if feel in ("pursuit", "reveal") and a > cooldown:
            attack = max(0, a - min(1.45, 1.8 * beat))
            for degree in (h+4, h+7):
                play("violins_trem", attack, a-attack, degree, 57 if feel=="reveal" else 72)
            play("basses_spic", a, .3, h-14, 73)
            play("cellos_spic", a, .24, h-7, 74)
            if feel == "reveal":
                play("glock", a+.055, .5, h+9, 53)
            cooldown = a + 3.1
        elif feel in ("nocturne", "release"):
            for j, degree in enumerate((4, 2, 0) if feel == "release" else (2, 4)):
                t = start + (end-start) * (.12 + j*.24)
                play("glock" if j == 0 else "violins_pizz", t, .45, h+7+degree, 51-j*4)
        elif change or head or c["emphasis"]:
            for j, degree in enumerate(voice[:3]):
                play("violins_pizz", a + j * beat * .42, .22, h+degree+7, 61-5*j)
    for p in parts.values():
        p.notes.sort()
    active = [p for p in parts.values() if p.notes]
    report = dict(version="Tideframe orchestral score v2", duration=length, sample_rate=SR,
                  identity=identity, motif=motif, tonic=root, bpm=bpm, cues=cues,
                  notes=sum(len(p.notes) for p in active),
                  instruments={p.name:len(p.notes) for p in active})
    return active, length, report


def level_score(bed):
    """Ride close-miked attacks and deep gaps with a linked stereo gain.

    Follow 20 ms blocks with a soft lookahead, keeping the longer phrase
    contour. Limit make-up gain so the gaps between cues stay quiet.
    """
    from scipy.ndimage import gaussian_filter1d
    hop = SR // 50
    n = len(bed)
    blocks = n // hop
    if blocks < 20:
        raise ValueError("score too short for loudness ride")
    # Keep the K-weighting state across chunks without a second full-length stem.
    sos = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285,
                     1., -1.69065929318241, .73248077421585],
                    [1., -2., 1., 1., -1.99004745483398, .99007225036621]])
    def weighted_energy():
        state = np.zeros((2, 2, 2))
        energy = np.empty(blocks)
        for j in range(0, blocks, 500):
            end = min(blocks, j+500)
            y, state = signal.sosfilt(sos, bed[j*hop:end*hop], axis=0, zi=state)
            energy[j:end] = np.square(y).reshape(end-j, hop, 2).sum(axis=2).mean(axis=1)
        return energy
    energy = weighted_energy()
    # A suspended cue can end several seconds before the next entrance.
    # Let a diffuse tail from the actual ensemble fill that space instead
    # of amplifying quantization noise or abruptly cutting back to forte.
    rms_db = 10*np.log10(gaussian_filter1d(energy, 2.1) + 1e-12)
    center_db = np.median(rms_db)
    dips = np.clip((center_db - rms_db - 7.) / 14., 0., 1.)
    extended = bool(np.any(dips[20:-20] > .95))
    if extended:
        room = np.random.default_rng(74)
        t = np.arange(5*SR)/SR
        envelope = np.minimum(1.,t/.08)*np.exp(-t*.58)
        room_gain = .41*gaussian_filter1d(dips, 3)
        for channel in range(2):
            ir = signal.sosfilt(signal.butter(2,3500,fs=SR,output="sos"),
                                room.standard_normal(len(t))*envelope)
            ir /= np.linalg.norm(ir)
            tail = signal.oaconvolve(bed[:,channel].astype(np.float32), ir.astype(np.float32))[:n]
            for start in range(0,n,SR*10):
                stop=min(n,start+SR*10)
                bed[start:stop,channel] += tail[start:stop]*np.interp(
                    (np.arange(start,stop)+.5)/hop-.5, np.arange(blocks),room_gain)
        energy = weighted_energy()
    loudness = 10*np.log10(gaussian_filter1d(energy, 2.1) + 1e-12)
    center = np.median(loudness)
    contour = gaussian_filter1d(np.clip(loudness-center, -6., 6.), 25)
    if extended:
        ride = np.clip(.94*(center-loudness) + .12*contour, -15., 24.)
    else:
        ride = np.clip(.84*(center-loudness) + .28*contour, -14., 16.)
    ride = gaussian_filter1d(ride, .9)
    # Preserve natural fade-in and release. Keep the native stereo image.
    times = (np.arange(blocks)+.5)*hop
    ramp = np.clip(np.minimum(times, n-times)/(.36*SR), 0., 1.)
    gain = 10**(ride*ramp/20.)
    for j in range(0, n, SR*10):
        stop = min(n, j+SR*10)
        bed[j:stop] *= np.interp(np.arange(j,stop), times, gain)[:, None]
    bed *= min(10**((-20.-lufs(bed))/20.), .89/max(.0001,float(np.max(np.abs(bed)))))
    return bed


def main():
    timeline = Path(sys.argv[1])
    tl = json.loads(timeline.read_text(encoding="utf-8"))
    plan = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    cfg = json.loads(timeline.with_name("config.json").read_text(encoding="utf-8"))
    sfz, samples, out = Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
    parts, length, sheet = score(tl, plan, cfg)
    # One instrument at a time keeps the long-form render within the worker budget.
    def stems():
        for i, part in enumerate(parts):
            inst = Instrument(sfz / f"{part.sfz}.sfz", samples)
            yield part, render_part(part, inst, length, seed=i+int(sheet["identity"][:8],16))
    bed = level_score(mix(stems(), length))
    tail = min(len(bed), int(.45*SR))
    bed[-tail:] *= np.linspace(1,0,tail)[:,None]
    if not np.isfinite(bed).all() or np.max(np.abs(bed)) < .01:
        raise ValueError("invalid orchestral render")
    sf.write(out, bed, SR, subtype="PCM_24")
    with out.open("rb") as f:
        sheet["bed_sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    sheet["lufs"] = round(lufs(bed),2)
    out.with_name("score.json").write_text(json.dumps(sheet,indent=1),encoding="utf-8")
    print(f"Original score: {len(sheet['cues'])} cues, {sheet['notes']} notes, {sheet['lufs']} LUFS")


if __name__ == "__main__":
    main()
