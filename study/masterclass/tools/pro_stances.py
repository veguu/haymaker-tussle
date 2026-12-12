"""How the pros' R6 idles and stances stand: per clip, for each leg, how far the foot sits in front of or behind the top of
the leg (the knee rule, along the way the leg faces), how far the leg leans forward/back and sideways, where the leg's top
sits against the torso (forward/back, up/down), and how far apart the feet are; plus the torso's turn and lean.
  <blender python> tools/pro_stances.py [our.json:id ...]     (from study/masterclass; reads out/clips.json)
Written 2026-12-07 to rebuild the Tempest stance's legs (its left foot stood 0.32 in front of its knee)."""
import json
import sys

import numpy as np

sys.path.insert(0, "tools")
import flowprint as F  # noqa: E402

R = F.R


def legs(P):
    """Mean numbers over the clip's frames for each leg (P: list of root-space poses)."""
    out = {}
    for leg in ("Right Leg", "Left Leg"):
        rows = []
        for p in P:
            m, t = p[leg], p["Torso"]
            top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
            way = -m[:3, 2].copy(); way[1] = 0; way /= max(np.linalg.norm(way), 1e-6)
            ahead = float(np.dot(sole - top, way))
            up = m[:3, 1]
            fwd_t = -t[:3, 2].copy(); fwd_t[1] = 0; fwd_t /= max(np.linalg.norm(fwd_t), 1e-6)
            side_t = np.cross([0, 1, 0], fwd_t)
            lean_f = float(np.degrees(np.arcsin(np.clip(np.dot(up, fwd_t), -1, 1))))  # + = top leans forward of the foot
            lean_s = float(np.degrees(np.arcsin(np.clip(np.dot(up, side_t), -1, 1))))
            tl = (np.linalg.inv(t) @ m @ [0, 1, 0, 1])[:3]  # leg top in the torso part (x right, y up, -z front)
            yaw = float(np.degrees(np.arctan2(np.dot(way, side_t), np.dot(way, fwd_t))))  # toes against the chest's facing
            rows.append((ahead, lean_f, lean_s, tl[0], tl[1], -tl[2], yaw, sole[0], sole[2], sole[1] + 3))
        out[leg] = np.array(rows).mean(axis=0)
    return out


def torso(P):
    t = P[0]["Torso"]
    f = -t[:3, 2]
    return float(np.degrees(np.arctan2(-f[0], -f[2]))), float(np.degrees(np.arcsin(np.clip(-f[1], -1, 1)))), float(t[1, 3])


def show(name, P):
    L = legs(P)
    yaw, lean, h = torso(P)
    a, b = L["Left Leg"], L["Right Leg"]
    spread = np.hypot(a[7] - b[7], a[8] - b[8])
    print("%-28s chest turn %4.0f lean %4.0f height %5.2f | feet apart %.2f" % (name[:28], yaw, lean, h, spread))
    for leg, v in L.items():
        print("   %-9s ahead %5.2f  lean fwd %5.1f side %5.1f  top in torso x %5.2f y %5.2f front %5.2f  toes vs chest %5.0f  sole x %5.2f z %5.2f up %5.2f"
              % (leg, *v))


D = json.load(open("out/clips.json"))
SEEN = set()
for d in D:
    nm = "%s/%s" % (d.get("owner") or "", d.get("name") or d.get("id") or "")
    if not d.get("loop") or "sprint" in nm.lower() or "walk" in nm.lower() or "run" in nm.lower():
        continue
    try:
        c = R.Clip(d)
        P = [c.pose(i / 60) for i in range(int(c.length * 60) + 1)]
    except Exception:
        continue
    if P[0]["Torso"][1, 1] < 0.6 or min((p[l] @ [0, -1, 0, 1])[1] for p in P for l in ("Left Leg", "Right Leg")) > -2.7:
        continue
    key = tuple(np.round(P[0]["Left Leg"][:3, 3], 2))
    if key in SEEN:
        continue
    SEEN.add(key)
    show(nm, P)
for arg in sys.argv[1:]:
    path, cid = arg.rsplit(":", 1)
    d = next(x for x in json.load(open(path)) if x["id"] == cid)
    c = R.Clip(d)
    show("OURS " + cid, [c.pose(i / 60) for i in range(int(c.length * 60) + 1)])
