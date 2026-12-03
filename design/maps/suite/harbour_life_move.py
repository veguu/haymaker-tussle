"""THE SNOWY MAP's LIFE MOVES WITH ITS ISLANDS, BY DATA (sharp-3, 2026-12-03). The approved keys are not touched: each moved island has ONE
rigid step (its old frame to its new one), and it goes in front of every root that stands on it.

    python harbour_life_move.py        # writes out/suite/harbour_life_moved/life.json and out/suite/harbour_particles_moved/particles.json,
                                       # and proves the step on the places harbour.py recorded in both builds (pines, lamps, ledges ...)
Then, AT THE GAME BUILD ONLY (they write src, which must be synced together with the new map):
    python harbour_life_luau.py ../out/suite/harbour_life_moved ; python harbour_particles_luau.py ../out/suite/harbour_particles_moved
"""
import json
import math
import os

import numpy as np

import harbour_places as H

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.join(HERE, "..", "out", "suite")


def frame(x, z):
    """harbour.py's Isle.M in arena-local Roblox axes: the island's spot, turned so its front faces the middle."""
    yaw = math.atan2(-x, -z)
    c, s = math.cos(yaw), math.sin(yaw)
    M = np.eye(4)
    M[:3, :3] = ((c, 0, s), (0, 1, 0), (-s, 0, c))
    M[:3, 3] = (x, 0, z)
    return M


STEP = {k: frame(*H.NEXT[k]) @ np.linalg.inv(frame(*H.TODAY[k][:2])) for k in H.MOVE}
OLD = {k: H.outline(k, *H.TODAY[k]) for k in H.MOVE}


def on(x, z, slack=6.0):
    for k, P in OLD.items():
        inside = False
        for i in range(len(P)):
            (x0, z0), (x1, z1) = P[i - 1], P[i]
            if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
                inside = not inside
        if inside or min(H.seg((x, z), P[i - 1], P[i]) for i in range(len(P))) < slack:
            return k
    return None


def pt(k, p):
    q = STEP[k] @ np.array([*p, 1.0])
    return [round(float(v), 3) for v in q[:3]]


def cf(k, a):
    """Roblox CFrame numbers: x, y, z, then the rotation's rows."""
    M = np.eye(4)
    M[:3, 3] = a[:3]
    M[:3, :3] = np.array(a[3:]).reshape(3, 3)
    M = STEP[k] @ M
    return [round(float(v), 5) for v in (*M[:3, 3], *M[:3, :3].reshape(-1))]


def main():
    d = json.load(open(os.path.join(SUITE, "harbour_life_game", "life.json"), encoding="utf-8"))
    rig = {n: on(r["c"][0], r["c"][2]) for n, r in d["rigs"].items()}
    count = {}
    for n in d["nodes"]:
        k = rig.get(n["rig"])
        if not k:
            continue
        count[k] = count.get(k, 0) + 1
        if not n.get("parent"):
            n["pre"] = cf(k, n["pre"])
        if n.get("rest"):
            n["rest"] = cf(k, n["rest"])
        if n.get("w0"):
            n["w0"] = cf(k, n["w0"])
    for n, k in rig.items():
        if k:
            d["rigs"][n]["c"] = pt(k, d["rigs"][n]["c"])
    out = os.path.join(SUITE, "harbour_life_moved")
    os.makedirs(out, exist_ok=True)
    json.dump(d, open(os.path.join(out, "life.json"), "w", encoding="utf-8", newline="\n"))
    q = json.load(open(os.path.join(SUITE, "harbour_particles", "particles.json"), encoding="utf-8"))
    for s in q["smoke"]:
        k = on(s["at"][0], s["at"][2], 2.0)
        if k:
            s["at"] = pt(k, s["at"])
            count[k + " smoke"] = count.get(k + " smoke", 0) + 1
    for c in q["cornice"]:
        if c["isle"] in H.MOVE:
            for f in ("p0", "pm", "p1"):
                c[f] = pt(c["isle"], c[f])
            count[c["isle"] + " cornice"] = count.get(c["isle"] + " cornice", 0) + 1
    for f in q["fall"]:
        f["points"] = [pt("Cliff", p) for p in f["points"]]
        count["Cliff fall"] = count.get("Cliff fall", 0) + 1
    out = os.path.join(SUITE, "harbour_particles_moved")
    os.makedirs(out, exist_ok=True)
    json.dump(q, open(os.path.join(out, "particles.json"), "w", encoding="utf-8", newline="\n"))
    print("MOVED", count)
    # the proof: what harbour.py recorded on a moved island in today's build, stepped, is where the new build recorded it
    a = json.load(open(os.path.join(SUITE, "harbour_g1", "landmarks.json"), encoding="utf-8"))["life"]
    b = json.load(open(os.path.join(SUITE, "harbour_n3", "landmarks.json"), encoding="utf-8"))["life"]
    worst, n = 0.0, 0
    place = lambda e: e.get("p") or ([r[3] for r in e["m"][:3]] if "m" in e else None)  # noqa: E731
    for kind in a:
        for k in H.MOVE:
            A = [place(e) for e in a[kind] if e.get("reg") == k and place(e)]
            B = [place(e) for e in b[kind] if e.get("reg") == k and place(e)]
            assert len(A) == len(B), (kind, k, len(A), len(B))
            for p, r in zip(A, B):  # Blender axes -> Roblox
                s = pt(k, (p[0], p[2], -p[1]))
                worst = max(worst, math.dist(s, (r[0], r[2], -r[1])))
                n += 1
    print("PROOF", n, "recorded places, worst", round(worst, 3), "studs")


if __name__ == "__main__":
    main()
