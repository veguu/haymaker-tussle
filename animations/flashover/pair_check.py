"""Both Flashover clips together at the game's positions (Core/UltimateFlashover.luau, anchor space: the target at the
origin facing +Z, the attacker at (0, 0, GAP) facing -Z): any part of one body inside the other, and the hand on the chest.
The target's root path is the timeline's keys with a plain ease, close to the game's (not its exact easing): frames 0-125.
  python pair_check.py"""
import json
import os
import numpy as np
from lib import R, GR, HALF, PARTS, P

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 3.015


def worlds(path):
    clip = json.load(open(os.path.join(HERE, "out", path)))[0]
    out = []
    for k in clip["keys"]:
        w = {}
        for part in PARTS:
            cf = k["poses"][part]["cf"]
            T = np.eye(4); T[:3, 3] = cf[:3]; T[:3, :3] = np.array(cf[3:12]).reshape(3, 3)
            parent, c0, c1 = R.JOINTS[part]
            base = w[parent] if parent else np.eye(4)
            w[part] = base @ c0 @ T @ np.linalg.inv(c1)
        out.append(w)
    return out


def target_z(f):
    if f <= 47: return 0.0
    if f <= 52: u = (f - 47) / 5; return -0.12 * (1 - (1 - u) ** 2)
    if f <= 119: return -0.12
    if f <= 122: u = (f - 119) / 3; return -0.12 + (-2.6 + 0.12) * (1 - (1 - u) ** 2)
    return -2.6 - (f - 122) / 15


A = worlds("infult_v4_bake.json")
T = worlds("infulthit_bake.json")
MA = np.eye(4); MA[2, 3] = GAP
ROT = np.diag([-1.0, 1, -1, 1])
worst = {}
for f in range(0, 126):
    MT = np.eye(4); MT[2, 3] = target_z(f); MT = MT @ ROT
    for a in PARTS:
        wa = MA @ A[f][a]
        for b in PARTS:
            wb = MT @ T[f][b]
            for (m1, g1, m2, hb) in ((wa, GR[a], wb, HALF[b]), (wb, GR[b], wa, HALF[a])):
                q = np.linalg.inv(m2) @ m1 @ g1
                d = float(np.min([hb[i] - np.abs(q[i]) for i in range(3)], axis=0).max())
                key = "attacker %s | target %s" % (a, b)
                if d > worst.get(key, (-9, 0))[0]: worst[key] = (d, f)
bad = {k: v for k, v in worst.items() if v[0] > 0.0}
print("touching or inside (depth > 0, studs, worst frame):", bad if bad else "none")
for k, v in sorted(worst.items(), key=lambda kv: -kv[1][0])[:4]: print("  closest:", k, "%.3f at %d" % v)
for f in (47, 52, 80, 119):
    MT = np.eye(4); MT[2, 3] = target_z(f); MT = MT @ ROT
    tip = P(MA @ A[f]["Right Arm"], (0, -1, 0)); face = P(MT @ T[f]["Torso"], (0, 0, -0.5))
    print("frame %d: hand tip z %.3f, chest face z %.3f, gap %.3f, tip height %.2f, chest centre height %.2f" % (
        f, tip[2], face[2], tip[2] - face[2], tip[1], P(MT @ T[f]["Torso"], (0, 0, 0))[1]))
