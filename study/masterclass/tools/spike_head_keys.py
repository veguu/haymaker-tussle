"""Cube Spike: the fighter's head follows the little cube as it hangs, falls and lies in the hand (the owner: "the player isnt even watching the cube as it falls
he just stares blankly"). Poses for Eclipse's Neck track, not an animation: python tools/spike_head_keys.py -> a flat list  frame, turn vector  per key."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx_spike as F, spike_retime_keys as K
a, b, land = F.actors(); M, back = F.cube(a)
out = []
for f in [236, 244, 252, 262, 272, 280, 286, 292, 298, 304, 309, 314, 318, 322, 332, 345, 368, 405]:
    w = a[f]; cube = np.array(back[f - F.BURST - 2][0]) - F.FOOT; T = w["Torso"]; neck = (T @ [0, 1, 0, 1])[:3]; d = cube - neck; d /= np.linalg.norm(d); fwd = -T[:3, 2]
    ang = np.degrees(np.arccos(np.clip(d @ fwd, -1, 1)))
    if ang > 72: k = 72 / ang; d = fwd * (1 - k) + d * k; d /= np.linalg.norm(d)
    x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, d); H = np.eye(4); H[:3, 0], H[:3, 1], H[:3, 2] = x, y, -d; H[:3, 3] = neck + y * .5
    j = K.joint("Head", {"Torso": T, "Head": H}); out += [f, *[round(float(q), 4) for q in K.rotvec(j)]]
    print("%3d cube is %5.1f above the head, %3.0f degrees off the chest" % (f, cube[1] - neck[1], ang))
print("NECK={%s}" % ",".join("%g" % v for v in out)); print("sum %.4f" % sum(out))
