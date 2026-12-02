"""Finds the repeat period of a looping animation clip from raw grey frames.

For every lag k, the mean absolute difference between frame t and frame t+k; the loop's period is the first
clear minimum after the motion has had time to change. Also prints how much motion there is per frame
(mean difference between neighbours) as a share of the largest, to show where it pauses.

  python cycle.py <raw file> <width> <height> <fps>
"""
import sys

import numpy as np

path, w, h, fps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
data = np.fromfile(path, dtype=np.uint8)
n = data.size // (w * h)
frames = data[: n * w * h].reshape(n, h * w).astype(np.float32)
frames -= frames.mean(axis=1, keepdims=True)  # ignore overall brightness changes
max_lag = min(n // 2, int(fps * 4))
diffs = []
for k in range(1, max_lag):
    diffs.append(np.abs(frames[k:] - frames[:-k]).mean())
diffs = np.array(diffs)
first = int(fps * 0.25)  # ignore lags under a quarter second
best = first + int(np.argmin(diffs[first:]))
lag = best + 1
print(f"frames {n} at {fps} fps; best repeat at lag {lag} frames = {lag / fps:.2f} s "
      f"(difference {diffs[best]:.2f} vs median {np.median(diffs):.2f})")
# local minima, to show half-cycles (one step of a walk is half its cycle)
mins = [i + 1 for i in range(first, len(diffs) - 1) if diffs[i] < diffs[i - 1] and diffs[i] < diffs[i + 1]]
print("local minima at", ", ".join(f"{m / fps:.2f}s ({diffs[m - 1]:.1f})" for m in mins[:8]))
step = np.abs(frames[1:] - frames[:-1]).mean(axis=1)
peak = step.max() or 1
groups = max(1, int(fps / 10))
print("motion per tenth of a second (share of peak):",
      " ".join(f"{step[i:i + groups].mean() / peak:.2f}" for i in range(0, min(len(step), int(fps * 4)), groups)))
