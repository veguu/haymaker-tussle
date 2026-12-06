"""How loud is each beat of a mix against the others?  python beats.py <wav> name=fromframe:toframe ...
For each stretch: its highest level over 5 ms, over 0.1 s and over 0.4 s (dB under the highest of the whole file), and its K-weighted loudness over its loudest 0.4 s (ladder.loud_hit)."""
import subprocess, sys, os
import numpy as np
sys.path.insert(0, "tools")
import ladder
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def top(y, secs):
    k = int(secs * 48000); m = (y ** 2).mean(1); c = np.cumsum(np.concatenate([[0], m])); return 10 * np.log10(((c[k:] - c[:-k]) / k).max() + 1e-12)
rows = []
for a in sys.argv[2:]:
    n, r = a.split("="); f, t = (int(v) for v in r.split(":")); y = x[f * 800: t * 800]
    rows.append((n, top(y, .005), top(y, .1), top(y, .4), ladder.loud_hit(y)))
ref = rows[0]
for n, a, b, c, d in rows:
    print("%-10s 5 ms %+5.1f   0.1 s %+5.1f   0.4 s %+5.1f   loudness %+5.1f   (all against %s)" % (n, a - ref[1], b - ref[2], c - ref[3], d - ref[4], ref[0]))
