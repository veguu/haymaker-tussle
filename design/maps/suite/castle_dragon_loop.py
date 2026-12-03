"""THE KING'S DRAGON'S LOOP over the painted Map 4 (map4-4, 2026-12-02): the path itself, and a check of what its wings would touch.

    blender -b <a MERGED castle.blend (castle_bake.py merge)>.blend -P castle_dragon_loop.py -- --check

PATH (path(u), u = 0..1 of a lap, Blender axes: x east, y north, z up): anticlockwise seen from above, 24 s a lap (three of its own
8 s loops), banked 9 degrees into the turn, nose along the climb. SINCE THE STANDS STAND 375 OUT (castle_push.py) it flies INSIDE
the colosseum, over the open sky between the fighting floor and the seats, so a fighter sees it across the floor in the game's own
tipped-down camera (its top is 21.5 degrees up) on the whole lap and not only on one side. The numbers are LOOP, below.

THE CHECK uses the dragon's REAL swept shape (ENV: for every 5 studs out from its spine the lowest and highest point of any frame of
its 8 s loop, measured from dragon_king.py's pose()) with 12 studs of air round it, banked along the path, against every mesh; and
it says how low any part of it comes over the fighting floor (radius 180): the rule is 75 studs or more (an uppercut lifts a
fighter about 57).
"""
import math
import sys

from mathutils import Matrix, Vector

LOOP = dict(cx=0.0, cy=20.0, rx=280.0, ry=280.0, z=155.0, dz=6.0, high=128.0, dip=0.0, dip_at=270.0, dip_w=30.0, lap=24.0, bank=9.0)
# the dragon's swept shape: (studs out from the spine, lowest, highest) over its whole loop; its nose is 79 ahead, its tail 109 behind
ENV = ((0, -23, 45), (5, -25, 44), (10, -25, 43), (15, -23, 27), (20, -1, 31), (25, -2, 38), (30, -3, 43), (35, -5, 50), (40, -6, 50), (45, -11, 54), (50, -13, 58), (55, -13, 61),
       (60, -16, 64), (65, -16, 67), (70, -20, 70), (75, -27, 71), (80, -29, 75), (85, -30, 76), (90, -34, 77), (95, -37, 79), (100, -44, 79), (105, -47, 75), (110, -51, 68),
       (115, -49, 63), (120, -42, 47), (125, -2, 20), (130, 3, 15))
AIR = 12.0


def path(u, L=LOOP):
    a = u * math.tau + math.radians(L["high"])
    d = (math.degrees(a) - L["dip_at"] + 180.0) % 360.0 - 180.0
    return Vector((L["cx"] + L["rx"] * math.cos(a), L["cy"] + L["ry"] * math.sin(a),
                   L["z"] + L["dz"] * math.cos(u * math.tau) - L["dip"] * math.exp(-((d / L["dip_w"]) ** 2))))


def frame(u, L=LOOP):
    """Where the dragon is and how it stands: x forward along the path, y to its left (the arena's side), banked into the turn."""
    p = path(u, L)
    t = (path(u + 0.004, L) - path(u - 0.004, L)).normalized()
    yaw, climb = math.atan2(t.y, t.x), math.asin(t.z)
    return Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-climb, 4, "Y") @ Matrix.Rotation(-math.radians(L["bank"]), 4, "X")


def points():
    """Every vertex of the map near the ring, thinned to one a 6-stud cell, with its mesh's name."""
    import bpy
    import numpy as np

    P, N = [], []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.name.startswith("Map_Castle_"):
            continue
        a = np.empty(len(o.data.vertices) * 3, np.float64)
        o.data.vertices.foreach_get("co", a)
        m = np.array(o.matrix_world)
        a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        k = (a[:, 2] > 10) & (a[:, 2] < 500) & (np.hypot(a[:, 0], a[:, 1]) < 760)
        P.append(a[k]), N.extend([o.name[11:]] * int(k.sum()))
    P, N = np.concatenate(P), np.array(N)
    _, ix = np.unique(np.round(P / 6).astype(int), axis=0, return_index=True)
    return P[ix], N[ix]


def touches(L, P, N, n=240):
    """The meshes inside the dragon's swept shape and its air, anywhere on the lap."""
    import numpy as np

    sx, lo, hi = (np.array(c, float) for c in zip(*ENV))
    bad = np.zeros(len(P), bool)
    for u in np.arange(n) / n:
        m = np.array(frame(u, L))
        d = P - m[:3, 3]
        near = np.where(np.abs(d[:, 0]) + np.abs(d[:, 1]) < 240)[0]
        d = d[near] @ m[:3, :3]
        sd = np.abs(d[:, 1])
        bad[near[(np.abs(d[:, 0]) < 16) & (sd < 130 + AIR) & (d[:, 2] > np.interp(sd, sx, lo) - AIR) & (d[:, 2] < np.interp(sd, sx, hi) + AIR)]] = True
    return sorted(set(str(q) for q in N[bad]))


def over_floor(L, n=96, r=180.0):
    """The lowest any part of it comes over the fighting floor, and how near its middle a wingtip gets."""
    low, near = 1e9, 1e9
    for u in (k / n for k in range(n)):
        m = frame(u, L)
        for s, lo, _hi in ENV:
            for x in (-40.0, 0.0, 30.0):
                p = m @ Vector((x, s, lo))
                q = math.hypot(p.x, p.y)
                near = min(near, q)
                if q < r:
                    low = min(low, p.z)
    return low, near


def seen(L, n=72):
    """From 120 studs across the floor, looking at it: degrees up (mean, most) and the share of the lap under 20 degrees."""
    e = []
    for u in (k / n for k in range(n)):
        p = path(u, L)
        e.append(math.degrees(math.atan2(p.z - 9.5, math.hypot(p.x, p.y) + 120)))
    return sum(e) / n, max(e), sum(v < 20.0 for v in e) / n


def check(L=LOOP):
    P, N = points()
    z = [path(k / 96, L).z for k in range(96)]
    lf, nr = over_floor(L)
    s = seen(L)
    print("DRAGON LOOP: %.0f to %.0f up; meshes touched: %s; lowest over the floor %.0f, nearest the middle %.0f; seen %.1f degrees up (most %.1f), %.0f%% of the lap under 20"
          % (min(z), max(z), touches(L, P, N) or "none", lf, nr, s[0], s[1], s[2] * 100), flush=True)


if "--check" in sys.argv:
    check()
