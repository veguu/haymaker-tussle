"""Plan v3 step 3: measure the BLENDER BAKE (out/infult_v4_bake.json), not the study's interpolation.

python measure_bake.py   (run from animations/flashover; Blender's bundled python)
1. compares every frame of the bake with the study's frames (part centres, the fist tip), worst per part and where;
2. runs the study's own measuring (measure.main, with --repo checks) on the baked frames.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import measure as MZ  # noqa: E402
from lib import R, PARTS, hand  # noqa: E402


def world_of(key):
    w = {}
    for part, (parent, c0, c1) in R.JOINTS.items():
        cf = key["poses"][part]["cf"]
        T = np.eye(4)
        T[:3, 3] = cf[:3]
        T[:3, :3] = np.array(cf[3:]).reshape(3, 3)
        base = w[parent] if parent else np.eye(4)
        w[part] = base @ c0 @ T @ np.linalg.inv(c1)
    return w


bake = json.load(open(os.path.join(HERE, "out", "infult_v4_bake.json")))[0]
WB = [world_of(k) for k in bake["keys"]]
WS, K, PR, C0 = MZ.frames()

print("== bake against the study (visible frames 37-254 and 0-18)")
vis = [f for f in range(len(WB)) if f <= 18 or f >= 37]
for p in PARTS:
    d = [float(np.linalg.norm(WB[f][p][:3, 3] - WS[f][p][:3, 3])) for f in vis]
    ang = []
    for f in vis:
        r = WB[f][p][:3, :3].T @ WS[f][p][:3, :3]
        ang.append(float(np.degrees(np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1)))))
    i, j = int(np.argmax(d)), int(np.argmax(ang))
    print("   %-10s centre worst %.3f at %d (median %.3f) | turn worst %.2f deg at %d (median %.2f)"
          % (p, d[i], vis[i], float(np.median(d)), ang[j], vis[j], float(np.median(ang))))
dh = [float(np.linalg.norm(hand(WB[f]) - hand(WS[f]))) for f in vis]
i = int(np.argmax(dh))
print("   fist tip   worst %.3f at %d (median %.3f)" % (dh[i], vis[i], float(np.median(dh))))
press = [hand(WB[f]) for f in range(52, 120)]
c = np.mean(press, axis=0)
print("   press 52-119: fist within %.4f of one point (study: 0.007)" % max(float(np.linalg.norm(p - c)) for p in press))

print("\n== the study's measuring, on the bake")
MZ.frames = lambda: (WB, K, PR, C0)
try:
    MZ.main(True)
except ValueError as e:
    print("measure stopped:", e)
