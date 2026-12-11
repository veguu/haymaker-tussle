import numpy as np, measure as M, cams as C
from lib import *
W, K, PR, C0 = M.frames()
def speeds(s, fr):
    out = []
    for f in fr:
        best = 0
        for part in ("Torso", "Head", "Right Arm", "Left Arm"):
            for c in C.CORNERS[part]:
                best = max(best, C.px(s["cam"], s["look"], s["fov"], P(W[f][part], c), P(W[f - 1][part], c)))
        out.append(best)
    return np.array(out)
for name, s in C.SHOTS.items():
    fr = [f for f in s["frames"] if f > 0]; v = speeds(s, fr)
    lo = [fr[i] for i in range(len(v) - 5) if v[i:i + 6].max() < 2]
    print(name[:8], "median %.2f px, share of frames over 2 px %.2f, 6-frame windows all under 2 px start at:" % (np.median(v), np.mean(v > 2)), lo[:20], len(lo))
