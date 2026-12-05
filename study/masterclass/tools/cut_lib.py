"""Cut Studio recordings of Roblox library sounds into files, from the times the playing script reported.
  python tools/cut_lib.py <folder in out/sfx> <schedule.txt>   ->  out/sfx/<folder>/<name>.wav (48 kHz stereo)
schedule.txt: a line 'REC <recording.mp4>' starts a batch; then one line per sound, as the Studio script printed it: '<name> <seconds after the marker> <length>'.
Each recording starts with a marker sound; a sound is cut from where the script says, then tightened to its own first and last audible sample.
How they are recorded: design/sound_candidates.json. Run from study/masterclass with Blender's python."""
import os, subprocess, sys, wave
import numpy as np

SR = 48000
folder, rec, x, on = sys.argv[1], None, None, 0.0
os.makedirs("out/sfx/" + folder, exist_ok=True)
lines = [l.split() for l in open(sys.argv[2], encoding="utf-8") if l.split()]
for n, p in enumerate(lines):
    if p[0] == "REC":
        rec = " ".join(p[1:])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", rec, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
        e = np.abs(x).max(1); rough = int((e > 0.05 * e.max()).argmax()) / SR
        # The marker starts softly, so its first loud sample is late (the first cut began every sound late and caught the next one's start).
        # Fit the whole schedule instead: the shift that puts the most sound just AFTER each start time and the least just BEFORE it.
        times = []
        for q in lines[n + 1 :]:
            if q[0] == "REC": break
            times.append(float(q[1]))
        c = np.cumsum(np.concatenate([[0], (x ** 2).sum(1)])); E = lambda a, b: c[min(len(c) - 1, max(0, int(b * SR)))] - c[min(len(c) - 1, max(0, int(a * SR)))]
        best = max(np.arange(-0.3, 0.02, 0.005), key=lambda d: sum(np.sqrt(E(rough + t + d, rough + t + d + 0.08)) - np.sqrt(E(rough + t + d - 0.16, rough + t + d - 0.01)) for t in times))
        on = rough + best
        print("%s: %.1f s, marker heard at %.2f s, schedule fits %+.0f ms from there" % (os.path.basename(rec), len(x) / SR, rough, best * 1000)); continue
    name, t, length = p[0], float(p[1]), float(p[2])
    a = int((on + t - 0.03) * SR); y = x[a : a + int((length + 0.2) * SR)].copy(); pk = np.abs(y).max()
    if pk < 0.003: print("  SILENT", name); continue
    loud = np.abs(y).max(1); first = int((loud > 0.03 * pk).argmax()); live = np.nonzero(loud > 0.004 * pk)[0]
    y = y[max(0, first - 240) : live[-1] + 1]; k = min(len(y), 960); y[-k:] *= np.linspace(1, 0, k)[:, None]; y = y / pk * 0.9
    w = wave.open("out/sfx/%s/%s.wav" % (folder, name), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
    print("  %-24s %.2f s (script said %.2f)  starts %d ms into its slot" % (name, len(y) / SR, length, first / 48))
