"""Measures the pros' R6 uppercuts frame by frame, for the Bruiser uppercut's plan (2026-12-07).
  <blender python> study/masterclass/tools/uppercut_study.py [clip ids...]   (repo root)
Reads study/toolbox_anims/anims.json.gz. Per frame at 60 fps: torso height (vs frame 0), turn and forward lean, the right
fist in root space and in chest space, how deep each arm sits in each leg (the parts shrunk 5 %), how far each leg's top sits
from its hip socket (chest space), and how far each foot has moved. Space is Roblox's: x right, y up, -z forward."""
import gzip
import json
import math
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

IDS = sys.argv[1:] or ["133460444099385", "133421301201396", "9953063426"]
D = {str(d["id"]): d for d in json.load(gzip.open("study/toolbox_anims/anims.json.gz"))}
G = np.array([[x, y, z, 1] for x in np.linspace(-.475, .475, 5) for y in np.linspace(-.95, .95, 9) for z in np.linspace(-.475, .475, 5)]).T
SOCKET = {"Right Leg": np.array([0.5, -1, 0]), "Left Leg": np.array([-0.5, -1, 0])}


def depth(P, a, b):
    worst = 0.0
    for p, q in ((a, b), (b, a)):
        at = (np.linalg.inv(P[q]) @ P[p] @ G)[:3]
        worst = max(worst, float(np.min(np.stack([.5 - abs(at[0]), 1 - abs(at[1]), .5 - abs(at[2])]), axis=0).max()))
    return worst


def pt(m, p):
    return (m @ np.array([*p, 1.0]))[:3]


for cid in IDS:
    d = D[cid]
    c = R.Clip(d)
    n = int(round(c.length * 60))
    print(f"\n== {d['name']} ({cid}) {c.length:.2f} s, {n + 1} frames")
    print(" f | tor dy  turn lean | fist root (x y z)   | fist chest (x y z)  | armR-legR armL-legL | topR off  topL off | footR footL")
    P0 = c.pose(0)
    feet0 = {lg: pt(P0[lg], (0, -1, 0)) for lg in SOCKET}
    for i in range(n + 1):
        P = c.pose(i / 60)
        T = P["Torso"]
        fwd = -T[:3, 2]
        turn = math.degrees(math.atan2(-fwd[0], -fwd[2]))
        lean = math.degrees(math.asin(max(-1, min(1, -T[1, 2]))))
        fist = pt(P["Right Arm"], (0, -1, 0))
        fc = pt(np.linalg.inv(T), fist)
        tops = []
        for lg in ("Right Leg", "Left Leg"):
            top = pt(np.linalg.inv(T) @ P[lg], (0, 1, 0))
            tops.append(float(np.linalg.norm(top - SOCKET[lg])))
        feet = [float(np.linalg.norm((pt(P[lg], (0, -1, 0)) - feet0[lg])[[0, 2]])) for lg in SOCKET]
        print(f"{i:2d} | {T[1, 3] - P0['Torso'][1, 3]:5.2f} {turn:5.0f} {lean:4.0f} | {fist[0]:5.2f} {fist[1]:5.2f} {fist[2]:5.2f} | "
              f"{fc[0]:5.2f} {fc[1]:5.2f} {fc[2]:5.2f} |   {depth(P, 'Right Arm', 'Right Leg'):4.2f}      {depth(P, 'Left Arm', 'Left Leg'):4.2f}   |"
              f"  {tops[0]:4.2f}      {tops[1]:4.2f}  | {feet[0]:4.2f}  {feet[1]:4.2f}")
