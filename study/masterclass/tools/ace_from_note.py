"""The fifth knockout (ace) built FROM the class's own knockout note, as Valorant's are (design/kill_note_study.md,
"Seven skins' fifth kills"): the same sound struck again, mostly on the home note (kill 1's pitch).
  python tools/ace_from_note.py <note wav> <out wav> <pattern> [--five]
<pattern>: hits separated by commas, each  semitones@seconds[:gain][:bright|:dark]  e.g.  0@0:1:bright,0@0.25:0.9
Every hit but the last is choked (faded out over 40 ms) when the next one strikes, so two notes never ring over each
other; the last rings out in full. bright = a treble lift on that hit, dark = a gentle low-pass (no pitch change).
--five writes the whole sequence: kills 1 to 4 (+0 +2 +3 +5 semitones, 1.0 s each, 3 dB under the ace) then the ace.
Pitch by ffmpeg rubberband (length kept). Run from study/masterclass with Blender's python."""
import os, subprocess, sys, tempfile, wave
import numpy as np

SR = 48000
FILTERS = {"bright": ",highshelf=f=2500:g=5", "dark": ",lowpass=f=2500", "": ""}


def shifted(src, semis, extra=""):
    fd, p = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    af = f"rubberband=pitch={2 ** (semis / 12):.6f}:transients=crisp" + extra
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-ac", "2", p], check=True)
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0; w.close()
    os.remove(p)
    return a


def place(buf, a, at, gain=1.0):
    i = int(at * SR); n = min(len(a), len(buf) - i)
    buf[i:i + n] += a[:n] * gain


def cut(a, secs, fade_s):
    n = max(int(secs * SR), 1); a = a[:n].copy()
    f = min(int(fade_s * SR), len(a)); a[len(a) - f:] *= np.linspace(1, 0, f)[:, None]
    return a


src, out, pattern = sys.argv[1], sys.argv[2], sys.argv[3]
five = "--five" in sys.argv
hits = []
for h in pattern.split(","):
    parts = h.split(":")
    semis, at = (float(v) for v in parts[0].split("@"))
    gain = float(parts[1]) if len(parts) > 1 else 1.0
    tone = parts[2] if len(parts) > 2 else ""
    hits.append((semis, at, gain, tone))
start = 4.0 if five else 0.0
sounds = [shifted(src, s, FILTERS[t]) for s, _, _, t in hits]
total = start + hits[-1][1] + len(sounds[-1]) / SR
buf = np.zeros((int(total * SR) + 1, 2))
if five:
    for k, st in enumerate((0, 2, 3, 5)):
        place(buf, cut(shifted(src, st), 1.0, 0.15), k * 1.0, 0.7)
for k, (snd, (s, at, g, t)) in enumerate(zip(sounds, hits)):
    if k + 1 < len(hits):
        snd = cut(snd, hits[k + 1][1] - at + 0.04, 0.04)
    place(buf, snd, start + at, g)
buf /= max(np.abs(buf).max() / 0.89, 1.0)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((buf * 32767).astype(np.int16).tobytes()); w.close()
print("ok", out, round(len(buf) / SR, 2), "s")
