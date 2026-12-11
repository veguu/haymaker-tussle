"""How the pros' R6 uppercuts move the punching arm, frame by frame (2026-12-11, for the Bruiser uppercut, attempt 21).
  <blender python> study/masterclass/tools/uppercut_arm.py [clip ids...]   (repo root)
Same clips as uppercut_study.py. Per frame at 60 fps, in the chest's space (x right, y up, -z forward): where the punching
arm's TOP sits (its shoulder end) and how far that is from where frame 0 had it, which way the arm points (fist to top,
a unit vector), how many degrees it turned since the last frame, and the fist. Picks the arm whose fist rises most."""
import gzip
import json
import math
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

IDS = sys.argv[1:] or ["133460444099385", "133421301201396", "9953063426"]
D = {str(d["id"]): d for d in json.load(gzip.open("study/toolbox_anims/anims.json.gz"))}


def pt(m, p):
    return (m @ np.array([*p, 1.0]))[:3]


for cid in IDS:
    d = D.get(cid)
    if d is None:
        print(cid, "not found")
        continue
    c = R.Clip(d)
    n = int(c.length * 60)
    P = [c.pose(i / 60) for i in range(n + 1)]
    rise = {s: max(pt(p[s], (0, -1, 0))[1] for p in P) - pt(P[0][s], (0, -1, 0))[1] for s in ("Right Arm", "Left Arm")}
    arm = max(rise, key=rise.get)
    print(f"\n{cid} {d.get('name', '')}  {n} frames  arm {arm}")
    print("  f | top in chest          slid | points (fist->top)    turn | fist in chest")
    prev, top0 = None, None
    for i, p in enumerate(P):
        M = np.linalg.inv(p["Torso"]) @ p[arm]
        top, fist, y = pt(M, (0, 1, 0)), pt(M, (0, -1, 0)), M[:3, 1]
        top0 = top if top0 is None else top0
        turn = "" if prev is None else f"{math.degrees(math.acos(max(-1, min(1, float(y @ prev))))):4.0f}"
        prev = y
        print(f" {i:2d} | {top[0]:5.2f} {top[1]:5.2f} {top[2]:5.2f}  {np.linalg.norm(top - top0):4.2f} | "
              f"{y[0]:5.2f} {y[1]:5.2f} {y[2]:5.2f}  {turn:>4} | {fist[0]:5.2f} {fist[1]:5.2f} {fist[2]:5.2f}")
