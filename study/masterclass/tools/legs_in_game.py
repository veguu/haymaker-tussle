"""How much the game's live leg bend (src/client/LiveLegs -> Core/Legs.bend) changes a clip's legs, frame by frame.
  <blender python> study/masterclass/tools/legs_in_game.py <clips.json> <clip id> [out.json]   (repo root; needs lune)
Runs gold/anim/legs_run.luau bend on every frame (the game's own maths) and prints, per leg, how far the sole and the top
move and how many degrees the leg turns. With out.json it writes the clip again with the game's legs in it, so films and
checks show what the game shows."""
import copy
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

src, cid = sys.argv[1], sys.argv[2]
dst_clip = sys.argv[3] if len(sys.argv) > 3 else None
clips = json.load(open(src))
d = [c for c in clips if c["id"] == cid or c["name"] == cid][0]
c = R.Clip(d)
n = int(round(c.length * 60))


def twelve(m):
    return [float(m[0, 3]), float(m[1, 3]), float(m[2, 3])] + [float(m[i, j]) for i in range(3) for j in range(3)]


def mat(v):
    m = np.eye(4)
    m[:3, 3] = v[:3]
    m[:3, :3] = np.array(v[3:]).reshape(3, 3)
    return m


poses = [c.pose(i / 60) for i in range(n + 1)]
job = {"clip": [[twelve(P["Torso"]), twelve(P["Right Leg"]), twelve(P["Left Leg"])] for P in poses]}
tmp = os.path.join("study", "masterclass", "out", "legs_job.json")
res = os.path.join("study", "masterclass", "out", "legs_res.json")
json.dump(job, open(tmp, "w"))
subprocess.run(["lune", "run", "gold/anim/legs_run.luau", "bend", tmp, res], check=True)
bent = json.load(open(res))["clip"]
print(" f | R: sole  top  deg  yaw>yaw | L: sole  top  deg  yaw>yaw   (yaw: the leg's heading, keyed > in game)")
worst = [0, 0]


def yaw(m):
    r = m[:3, 0]
    return math.degrees(math.atan2(-r[2], r[0]))


for i, P in enumerate(poses):
    row = []
    for j, lg in enumerate(("Right Leg", "Left Leg")):
        a, b = P[lg], mat(bent[i][j])
        sole = np.linalg.norm((a @ [0, -1, 0, 1])[:3] - (b @ [0, -1, 0, 1])[:3])
        top = np.linalg.norm((a @ [0, 1, 0, 1])[:3] - (b @ [0, 1, 0, 1])[:3])
        deg = math.degrees(math.acos(max(-1, min(1, float(a[:3, 1] @ b[:3, 1])))))
        worst[j] = max(worst[j], deg)
        row.append(f"{sole:5.2f} {top:4.2f} {deg:4.0f} {yaw(a):4.0f}>{yaw(b):3.0f}")
    print(f"{i:2d} | " + " | ".join(row))
print("most turn by the game: right %.0f deg, left %.0f deg" % tuple(worst))
if dst_clip:
    # the game's legs written back as joint transforms (Transform = (Torso*C0)^-1 * leg * C1), every frame keyed
    out = copy.deepcopy(d)
    keys = []
    for i, P in enumerate(poses):
        k = {"t": i / 60, "poses": {}}
        for part in R.SIZES:
            parent, c0, c1 = R.JOINTS[part]
            m = P[part]
            if part in ("Right Leg", "Left Leg"):
                m = mat(bent[i][0 if part == "Right Leg" else 1])
            base = c0 if parent is None else P[parent] @ c0
            tf = np.linalg.inv(base) @ m @ c1
            k["poses"][part] = {"cf": twelve(tf), "style": "Linear", "dir": "In"}
        keys.append(k)
    out["keys"] = keys
    json.dump([out], open(dst_clip, "w"))
    print("wrote", dst_clip)
