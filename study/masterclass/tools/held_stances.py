"""Find HELD fighting stances in the pros' clips: stretches of 8+ frames where nothing moves (every part under 1 stud/s), the
torso upright, both feet on the floor and apart front to back. Prints each held pose's numbers (one pose, not an average over a
moving clip: the mistake pro_stances.py made, 2026-12-07) and writes them to out/held_stances.json for renders.
  <blender python> tools/held_stances.py          (from study/masterclass; reads out/clips.json)"""
import json
import sys

import numpy as np

sys.path.insert(0, "tools")
import flowprint as F  # noqa: E402

R = F.R
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")


def pose_numbers(p):
    t = p["Torso"]
    f = -t[:3, 2]; f[1] = 0; f /= np.linalg.norm(f)
    side = np.cross([0, 1, 0], f)
    out = {"height": float(t[1, 3]), "chest_turn": float(np.degrees(np.arctan2(-f[0], -f[2])))}
    for leg in ("Left Leg", "Right Leg"):
        m = p[leg]
        top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
        way = -m[:3, 2].copy(); way[1] = 0; way /= max(np.linalg.norm(way), 1e-6)
        rootfwd = np.array([0, 0, -1.0])
        out[leg] = dict(
            ahead=round(float(np.dot(sole - top, way)), 2),
            toes_vs_root=round(float(np.degrees(np.arctan2(np.cross(rootfwd, way)[1], np.dot(rootfwd, way)))), 0),
            lean_fwd=round(float(np.degrees(np.arcsin(np.clip(np.dot(m[:3, 1], way), -1, 1)))), 1),
            lean_side=round(float(np.degrees(np.arcsin(np.clip(np.dot(m[:3, 1], np.cross([0, 1, 0], way)), -1, 1)))), 1),
            sole=[round(float(sole[0]), 2), round(float(sole[2]), 2)],
            top_in_torso=[round(float(v), 2) for v in (np.linalg.inv(t) @ m @ [0, 1, 0, 1])[:3]],
        )
    a, b = out["Left Leg"]["sole"], out["Right Leg"]["sole"]
    out["feet_apart"] = round(float(np.hypot(a[0] - b[0], a[1] - b[1])), 2)
    out["front_back"] = round(abs(a[1] - b[1]), 2)
    return out


D = json.load(open("out/clips.json"))
found, seen = [], set()
for d in D:
    try:
        c = R.Clip(d)
        P = [c.pose(i / 60) for i in range(int(c.length * 60) + 1)]
    except Exception:
        continue
    if len(P) < 10:
        continue
    corners = lambda m: np.array([(m @ [x, y, z, 1])[:3] for x in (-.5, .5) for y in (-1, 1) for z in (-.5, .5)])
    sp = np.array([max(np.linalg.norm(corners(P[i][q]) - corners(P[i - 1][q]), axis=1).max() for q in PARTS) * 60 for i in range(1, len(P))])
    run = 0
    for i, s in enumerate(sp, start=1):
        run = run + 1 if s < 1.0 else 0
        if run == 8:
            p = P[i]
            if p["Torso"][1, 1] < 0.8:
                continue
            lows = [min((p[l] @ [x, -1, z, 1])[1] for x in (-.5, .5) for z in (-.5, .5)) for l in ("Left Leg", "Right Leg")]
            if max(lows) > -2.85:
                continue
            n = pose_numbers(p)
            if n["front_back"] < 0.6:
                continue
            key = (d.get("owner"), round(n["height"], 2), n["feet_apart"])
            if key in seen:
                continue
            seen.add(key)
            name = "%s/%s @%.2fs" % (d.get("owner"), d.get("name"), i / 60)
            found.append(dict(name=name, id=d["id"], t=i / 60, **n))
            print(name, json.dumps(n))
json.dump(found, open("out/held_stances.json", "w"), indent=1)
print(len(found), "held fighting stances")
