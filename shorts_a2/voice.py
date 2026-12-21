"""Voice each line with the channel narrator (Charon, Chirp 3 HD, rate 1.15) and lay out the timeline."""
import json, sys, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.config import load_dotenv, load_config
from studio import tts
load_dotenv()
d = Path(sys.argv[1]); s = json.loads((d / "script.json").read_text(encoding="utf-8"))
voice = load_config()["voice"]
gap = tts._silence(0.18); pcm = tts._silence(0.25); t = 0.25; timeline = []
for ln in s["lines"]:
    a, real = tts.synthesize(ln["text"], voice, d / "build" / "tts_cache")
    assert real, "no real voice (key missing)"
    dur = len(a) / 2 / tts.SAMPLE_RATE
    timeline.append({**ln, "start": round(t, 3), "end": round(t + dur, 3)})
    pcm += a + gap; t += dur + 0.18
pcm += tts._silence(0.3)
with wave.open(str(d / "build" / "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(tts.SAMPLE_RATE); w.writeframes(pcm)
words = sum(len(l["text"].split()) for l in s["lines"])
total = len(pcm) / 2 / tts.SAMPLE_RATE
(d / "build" / "timeline.json").write_text(json.dumps({"total": total, "lines": timeline}, indent=1))
print(f"total {total:.1f}s, {words} words, {words / total * 60:.0f} wpm")
