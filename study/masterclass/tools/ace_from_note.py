"""The fifth knockout (ace) built FROM the class's own knockout note, as Reaver's is (design/kill_note_study.md,
"Reaver's whole sequence"): three hits of the same note about 0.6 s apart, the first the brightest and loudest, the
last back on the home note (kill 1's pitch) and darkest, ringing out in full.
  python tools/ace_from_note.py <note wav> <out wav> <shift1,shift2,shift3 semitones> [--five]
--five writes the whole sequence: kills 1 to 4 (+0 +2 +3 +5, 1.0 s each) then the ace.
Pitch by ffmpeg rubberband (length kept); the last hit gets a gentle low-pass (darker, like Reaver's third hit).
Run from study/masterclass with Blender's python."""
import os, subprocess, sys, tempfile, wave
import numpy as np

SR = 48000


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


def fade(a, secs, fade_s=0.15):
    n = int(secs * SR); a = a[:n].copy()
    f = int(fade_s * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a


src, out, shifts = sys.argv[1], sys.argv[2], [float(s) for s in sys.argv[3].split(",")]
five = "--five" in sys.argv
GAP, GAINS = 0.6, (1.0, 0.8, 0.85)
hits = [shifted(src, shifts[0]), shifted(src, shifts[1]), shifted(src, shifts[2], ",lowpass=f=2500")]
ace_len = 2 * GAP + len(hits[2]) / SR
start = 4.0 if five else 0.0
buf = np.zeros((int((start + ace_len) * SR) + 1, 2))
if five:
    for k, st in enumerate((0, 2, 3, 5)):
        place(buf, fade(shifted(src, st), 1.0), k * 1.0, 0.7)  # kills 1 to 4 sit about 3 dB under the ace
for k, (h, g) in enumerate(zip(hits, GAINS)):
    place(buf, h, start + k * GAP, g)
buf /= max(np.abs(buf).max() / 0.89, 1.0)
w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((buf * 32767).astype(np.int16).tobytes()); w.close()
print("ok", out, round(len(buf) / SR, 2), "s")
