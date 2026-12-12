"""How the pros' R6 punches handle the legs: per clip, how far each foot moves (world, root space), how far a leg leans
sideways and forward, how far a leg's top rides up into the torso or out of it, and how far the torso sinks and rises.
  <blender python> tools/pro_legs.py        (from study/masterclass; reads out/clips.json, the same set bodystats.py uses)
Prints the spread (25th, 50th, 75th, 95th percentile) over the clips. Written 2026-12-07 for the Bruiser uppercut's legs."""
import json
import math
import sys

import numpy as np

sys.path.insert(0, "tools")
import flowprint as F  # noqa: E402

R = F.R
D = json.load(open("out/clips.json"))
rows = []
for d in D:
    if not .5 < d["keys"][-1]["t"] < 6 or len({p for k in d["keys"] for p in k["poses"]} & {"Right Leg", "Left Leg", "Right Arm", "Left Arm", "Torso"}) < 5:
        continue
    try:
        c = R.Clip(d)
        n = int(c.length * 60)
        P = [c.pose(i / 60) for i in range(n + 1)]
    except Exception:
        continue
    T = np.array([p["Torso"] for p in P])
    arm = max(np.linalg.norm(np.diff(np.array([(p[a] @ [0, -1, 0, 1])[:3] for p in P]), axis=0), axis=1).sum() for a in ("Right Arm", "Left Arm"))
    if arm / c.length <= 4:
        continue
    r = {}
    for leg in ("Right Leg", "Left Leg"):
        sole = np.array([(p[leg] @ [0, -1, 0, 1])[:3] for p in P])
        r.setdefault("foot moves", []).append(float(np.linalg.norm(sole[:, [0, 2]] - sole[0, [0, 2]], axis=1).max()))
        up = np.array([p[leg][:3, 1] for p in P])
        r.setdefault("sideways lean deg", []).append(float(np.degrees(np.arcsin(np.clip(np.abs(up[:, 0]), 0, 1))).max()))
        r.setdefault("forward lean deg", []).append(float(np.degrees(np.arcsin(np.clip(np.abs(up[:, 2]), 0, 1))).max()))
        top = np.array([(np.linalg.inv(p["Torso"]) @ p[leg] @ [0, 1, 0, 1])[:3] for p in P])
        r.setdefault("top rides up", []).append(float((top[:, 1] + 1).max()))
        r.setdefault("top off hip front/back", []).append(float(np.abs(top[:, 2]).max()))
    y = T[:, 1, 3] - T[0, 1, 3]
    rows.append({"foot moves": max(r["foot moves"]), "foot moves, less": min(r["foot moves"]),
                 "sideways lean deg": max(r["sideways lean deg"]), "forward lean deg": max(r["forward lean deg"]),
                 "top rides up": max(r["top rides up"]), "top off hip front/back": max(r["top off hip front/back"]),
                 "torso sinks": float(-y.min()), "torso rises": float(y.max())})
print(len(rows), "pro punch clips")
for k in rows[0]:
    v = np.array([x[k] for x in rows])
    print("%-24s %s" % (k, "  ".join("%5.2f" % np.percentile(v, q) for q in (25, 50, 75, 95))))
