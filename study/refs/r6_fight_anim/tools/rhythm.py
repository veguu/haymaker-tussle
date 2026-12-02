"""The hold-and-snap rhythm of a clip, from raw grey frames of one character on a still background.

Motion per frame = mean absolute difference between neighbouring frames (after removing brightness changes).
Frames are classed by the clip's own peak: SNAP (above 45% of the 95th-percentile motion), HOLD (below 12%),
MOVE (between). Prints the runs in order, then summary numbers:
  - how the time splits between hold, move and snap
  - how long holds and snaps last
  - attack: frames from the end of a hold to the snap's peak; release: peak to the next hold
  - burst sharpness: peak motion divided by the mean of the two frames either side

  python rhythm.py <raw> <width> <height> <fps> [label]
"""
import sys

import numpy as np

path, w, h, fps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
label = sys.argv[5] if len(sys.argv) > 5 else path
data = np.fromfile(path, dtype=np.uint8)
n = data.size // (w * h)
f = data[: n * w * h].reshape(n, h * w).astype(np.float32)
f -= f.mean(axis=1, keepdims=True)
m = np.abs(f[1:] - f[:-1]).mean(axis=1)
m = np.convolve(m, [0.25, 0.5, 0.25], mode="same")  # one-frame jitter (video compression) smoothed
ref = np.percentile(m, 95) or 1.0
cls = np.where(m > 0.45 * ref, "S", np.where(m < 0.12 * ref, "H", "M"))
runs = []
start = 0
for i in range(1, len(cls) + 1):
    if i == len(cls) or cls[i] != cls[start]:
        runs.append((cls[start], start, i - start))
        start = i
ms = 1000.0 / fps
print(f"== {label}: {n} frames at {fps:g} fps")
print("runs:", " ".join(f"{k}{int(round(length * ms))}" for k, _, length in runs))
for kind, name in (("H", "hold"), ("M", "move"), ("S", "snap")):
    lens = [length for k, _, length in runs if k == kind]
    share = sum(lens) / len(cls)
    if lens:
        print(f"  {name}: {share:.0%} of the time, {len(lens)} runs, median {np.median(lens) * ms:.0f} ms, "
              f"longest {max(lens) * ms:.0f} ms")
attacks, releases, sharp = [], [], []
for k, s, length in runs:
    if k != "S":
        continue
    peak = s + int(np.argmax(m[s:s + length]))
    before = peak
    while before > 0 and cls[before - 1] != "H":
        before -= 1
    after = peak
    while after < len(cls) - 1 and cls[after + 1] != "H":
        after += 1
    attacks.append(peak - before)
    releases.append(after - peak)
    around = [m[j] for j in (peak - 2, peak + 2) if 0 <= j < len(m)]
    if around:
        sharp.append(m[peak] / max(np.mean(around), 1e-6))
if attacks:
    print(f"  attack (hold end to peak): median {np.median(attacks) * ms:.0f} ms; "
          f"release (peak to next hold): median {np.median(releases) * ms:.0f} ms; "
          f"release/attack {np.median(releases) / max(np.median(attacks), 0.5):.1f}; "
          f"peak sharpness {np.median(sharp):.1f}")
