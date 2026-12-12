"""Draws a posefit2 result from its fitted camera, each part a flat colour, beside the reference crop.
  python fitview2.py fit.json out.png-raw (writes 768x540 RGB)"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.path[0])
import posefit2 as F  # noqa: E402

x = json.load(open(sys.argv[1]))
v, c = F.unpack(x)
wd = F.world(v)
cam = F.camera(c, wd["Torso"][:3, 3] - np.array([0, 0.5, 0]))
COL = {"Torso": (70, 70, 80), "Head": (200, 180, 150), "Left Arm": (190, 70, 60), "Right Arm": (60, 150, 200),
       "Left Leg": (40, 40, 50), "Right Leg": (120, 120, 130)}
faces = []
for p, m in wd.items():
    cr = F.corners(m, F.R.SIZES[p])
    for i, q in enumerate([(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]):
        pts = cr[list(q)]
        faces.append((np.linalg.norm(pts.mean(0) - cam[0]), F.project(pts, c, cam), np.array(COL[p]) * (0.65 + 0.175 * (i // 2))))
yy, xx = np.mgrid[0:F.H, 0:F.W].astype(float)
out = np.full((F.H, F.W, 3), 235.0)
for _, poly, col in sorted(faces, key=lambda f: -f[0]):
    m = np.ones((F.H, F.W), bool)
    sgn = np.sign((poly[1][0] - poly[0][0]) * (poly[2][1] - poly[0][1]) - (poly[1][1] - poly[0][1]) * (poly[2][0] - poly[0][0])) or 1
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        m &= sgn * ((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) >= 0
    out[m] = col
for p, end, xy in F.POINTS:  # the reference points as small yellow squares on the reference
    F.img[int(xy[1]) - 3:int(xy[1]) + 4, int(xy[0]) - 3:int(xy[0]) + 4] = (255, 230, 0)
open(sys.argv[2], "wb").write(np.concatenate([F.img, out], 1).clip(0, 255).astype(np.uint8).tobytes())
