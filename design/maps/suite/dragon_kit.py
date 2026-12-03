"""MAP 4's DRAGON: four designs to pick from, each alone, with its wing beat (map4-3, 2026-12-02).

    headless:  blender -b --factory-startup -P dragon_kit.py -- <out folder> [--only A,B] [--beat]
    his Blender: dragon_showroom.py (it execs this file with SHOWROOM set and builds the row far off the map)

WHERE IT WILL BE SEEN (castle_layout.py's loop): 140 to 230 studs up, 350 to 480 out, so a fighter sees the UNDERSIDE and
the outline against a pale sky, about 150 pixels from wingtip to wingtip. So each design is decided by its wing outline
and by two big values (dark back and wing, light belly); the small things (horns, plates, claws) are for the showroom,
for a fighter launched high, and for the roost.

Each has ONE idea, its own build, colour and wing shape:
  A THE KING'S DRAGON   the dragon off a royal banner: red, gold belly, four legs, scalloped bat wings, spade tail
  B THE CASTLE DRAGON   a stout old keep with wings: green, cream belly, battlement plates, short round wings, club tail
  C THE SWIFT           long and thin: violet, pale belly, narrow swept wings, antlers, a sail down the back, forked tail
  D THE BURNT ONE       a wyvern (two legs, wings for arms): charcoal, ember skin, wide torn wings, spikes

RIGID PIECES WITH PIVOTS, so the game can move each with one CFrame: body, three neck pieces, head, jaw, five tail
pieces, and per wing an INNER panel (hinged on the body) and an OUTER panel (hinged on the line from the wrist to the
last finger). Face-corner colours now; the chosen one gets its painted textures afterwards.

THE WING BEAT ("Flight Flocks and Path Animation", the owner's shared vault): downstroke 42% of a beat, upstroke 58%,
the outer wing bends up on the downstroke and folds down over the upstroke, bursts of beats and then a glide, the body
rising on the downstroke, waves down neck and tail. A loop is 192 frames (8 s), so it fits the scene's 576.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

TAU = math.tau
LOOP = 192
V = Vector


def lin(c):
    return tuple((x / 255 / 12.92 if x / 255 <= 0.04045 else ((x / 255 + 0.055) / 1.055) ** 2.4) for x in c)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------- a mesh with colours
class G:
    """Vertices, faces, a colour key a face, and (for wing skin) a colour a corner."""

    def __init__(self):
        self.v, self.f = [], []

    def add(self, pts, key, cols=None):
        i = len(self.v)
        self.v.extend(V(p) for p in pts)
        self.f.append((list(range(i, i + len(pts))), key, cols))

    def merge(self, other, m=None):
        i = len(self.v)
        self.v.extend((m @ p) if m else p.copy() for p in other.v)
        self.f.extend(([k + i for k in idx], key, cols) for idx, key, cols in other.f)

    def mirrored(self):
        g = G()
        g.v = [V((p.x, -p.y, p.z)) for p in self.v]
        g.f = [(list(reversed(idx)), key, list(reversed(cols)) if cols else None) for idx, key, cols in self.f]
        return g


def ring_loft(g, rings, keyf, caps=(True, True)):
    """Skin successive rings of points (each ordered the same way round); keyf(i, k) is the colour key of a quad."""
    n = len(rings[0])
    c0 = sum((p for p in rings[0]), V()) / n
    c1 = sum((p for p in rings[1]), V()) / n
    # outward winding: test one quad against the axis
    a, b, d = rings[0][0], rings[0][1], rings[1][0]
    flip = (b - a).cross(d - a).dot((a + b) / 2 - (c0 + c1) / 2) < 0
    for i in range(len(rings) - 1):
        for k in range(n):
            j = (k + 1) % n
            q = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
            g.add(list(reversed(q)) if flip else q, keyf(i, k))
    for end, ring, key in ((0, rings[0], keyf(0, 0)), (1, rings[-1], keyf(len(rings) - 2, 0))):
        if caps[end]:
            q = list(ring)
            if (end == 0) != flip:
                q.reverse()
            g.add(q, key)


def tube(g, pts, radii, key, n=6, flat=1.0):
    """A tapered tube through points (flat < 1 squashes it along the vertical)."""
    pts = [V(p) for p in pts]
    rings = []
    up = V((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = t.cross(up)
        s = s.normalized() if s.length > 0.05 else t.cross(V((0, 1, 0))).normalized()
        w = s.cross(t).normalized()
        rings.append([p + s * (math.cos(k / n * TAU) * radii[i]) + w * (math.sin(k / n * TAU) * radii[i] * flat) for k in range(n)])
    ring_loft(g, rings, lambda i, k: key)


def plate(g, pts, th, key):
    """A flat shape (points in order) given a thickness along y."""
    pts = [V(p) for p in pts]
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    if n.y > 0:
        pts.reverse()
    a = [p + V((0, -th / 2, 0)) for p in pts]
    b = [p + V((0, th / 2, 0)) for p in pts]
    g.add(a, key)
    g.add(list(reversed(b)), key)
    for k in range(len(pts)):
        j = (k + 1) % len(pts)
        g.add([a[j], a[k], b[k], b[j]], key)


def spike(g, base, tip, r, key, n=5):
    base, tip = V(base), V(tip)
    tube(g, [base, base.lerp(tip, 0.55), tip], [r, r * 0.56, r * 0.06], key, n)


# ------------------------------------------------------------------------------------------------------- the designs
DRAGONS = {
    "A": dict(
        name="THE KING'S DRAGON", line="off a royal banner: red and gold, four legs, scalloped bat wings",
        body=34.0, r=7.4, deep=1.08, neck=24.0, neckup=0.62, head=1.22, snout=1.0, tail=50.0, legs=4, horns="swept", back="spikes", tip="spade",
        wing=dict(S=(9.0, 0.0), E=(0.0, 17.0), W=(9.0, 33.0), F=((-3.0, 75.0), (-22.0, 69.0), (-35.0, 54.0), (-37.0, 36.0)), root=-30.0, scal=0.2, ragged=0.0, droop=5.0, bone=1.5),
        beat=32, beats=4, amp=33.0, fold=34.0, dihedral=9.0,
        pal=dict(back=(150, 28, 34), side=(196, 44, 40), belly=(255, 214, 112), fin=(238, 176, 56), horn=(240, 206, 130), bone=(168, 34, 36), top=(150, 34, 40), under=(255, 176, 72), under2=(232, 84, 50), eye=(255, 226, 90), dark=(64, 18, 30), claw=(250, 226, 164))),
    "B": dict(
        name="THE CASTLE DRAGON", line="a stout old keep with wings: green, battlement plates, short round wings",
        body=37.0, r=11.5, deep=1.04, neck=16.0, neckup=0.46, head=1.5, snout=0.78, tail=36.0, legs=4, horns="ram", back="merlons", tip="club",
        wing=dict(S=(12.0, 0.0), E=(6.0, 14.0), W=(13.0, 27.0), F=((10.0, 58.0), (-10.0, 63.0), (-29.0, 54.0), (-36.0, 34.0)), root=-28.0, scal=0.09, ragged=0.0, droop=6.0, bone=2.1),
        beat=24, beats=6, amp=38.0, fold=28.0, dihedral=11.0,
        pal=dict(back=(40, 92, 62), side=(66, 132, 78), belly=(255, 240, 192), fin=(206, 178, 132), horn=(226, 204, 160), bone=(50, 106, 68), top=(46, 100, 70), under=(250, 196, 112), under2=(198, 126, 70), eye=(255, 214, 80), dark=(26, 48, 42), claw=(244, 228, 190))),
    "C": dict(
        name="THE SWIFT", line="long and thin: violet, narrow swept wings, antlers, a sail down the back",
        body=40.0, r=5.3, deep=1.1, neck=36.0, neckup=0.5, head=1.0, snout=1.15, tail=68.0, legs=4, horns="antlers", back="sail", tip="fork",
        wing=dict(S=(10.0, 0.0), E=(9.0, 19.0), W=(21.0, 36.0), F=((-38.0, 96.0), (-26.0, 72.0), (-17.0, 53.0), (-7.0, 35.0)), root=-12.0, scal=0.12, ragged=0.0, droop=4.0, bone=1.25),
        beat=48, beats=2, amp=30.0, fold=30.0, dihedral=6.0,
        pal=dict(back=(58, 44, 126), side=(88, 70, 168), belly=(250, 240, 255), fin=(214, 150, 222), horn=(244, 232, 208), bone=(66, 50, 136), top=(70, 52, 144), under=(226, 176, 246), under2=(148, 104, 214), eye=(130, 240, 255), dark=(32, 24, 70), claw=(244, 236, 220))),
    "D": dict(
        name="THE BURNT ONE", line="a wyvern: two legs, charcoal and ember, wide torn wings, spikes",
        body=30.0, r=7.6, deep=1.12, neck=25.0, neckup=0.5, head=1.28, snout=1.05, tail=54.0, legs=2, horns="crown", back="thorns", tip="barbs",
        wing=dict(S=(9.0, 0.0), E=(-3.0, 19.0), W=(15.0, 40.0), F=((8.0, 86.0), (-17.0, 84.0), (-36.0, 66.0), (-44.0, 40.0)), root=-28.0, scal=0.24, ragged=1.0, droop=7.0, bone=1.8),
        beat=40, beats=3, amp=36.0, fold=38.0, dihedral=7.0,
        pal=dict(back=(44, 38, 50), side=(66, 56, 66), belly=(250, 116, 40), fin=(34, 28, 40), horn=(150, 132, 128), bone=(48, 40, 52), top=(54, 44, 56), under=(255, 128, 40), under2=(146, 46, 44), eye=(255, 170, 50), dark=(24, 18, 28), claw=(196, 180, 170))),
}


# ---------------------------------------------------------------------------------------------------------- the body
def centre_line(D):
    """The spine from the tail's tip to the neck's end: stations (x, z, half-width, half-height), with joint marks."""
    r, L, deep = D["r"], D["body"], D["deep"]
    st, marks = [], {}
    nt = 15  # the tail: five pieces of three steps
    for i in range(nt + 1):
        q = 1.0 - i / nt  # 1 at the tip
        x = -L / 2 - D["tail"] * q
        z = 1.2 * math.sin(q * math.pi) * r * 0.2 + 0.5 * r * q * q - 0.04 * r
        w = r * (0.07 + 0.55 * (1 - q) ** 1.35)
        st.append((x, z, w, w * 1.04))
        if i % 3 == 0:
            marks["tail%d" % (i // 3)] = len(st) - 1  # tail0 = the tip, tail5 = the body's end
    for q, w, dz in ((0.16, 0.78, 0.0), (0.34, 0.9, -0.02), (0.52, 0.95, -0.05), (0.7, 1.06, -0.04), (0.86, 1.0, 0.04)):
        st.append((-L / 2 + L * q, dz * r, r * w, r * w * deep))
    st.append((L / 2, 0.22 * r, r * 0.66, r * 0.74))
    marks["neck0"] = len(st) - 1
    nn = 9  # the neck: three pieces of three steps, rising and then levelling (an S)
    for i in range(1, nn + 1):
        q = i / nn
        x = L / 2 + D["neck"] * q * (1.0 - 0.1 * D["neckup"])
        z = 0.22 * r + D["neck"] * D["neckup"] * (ss(0.0, 0.95, q) * 0.62)
        w = r * (0.66 - 0.25 * ss(0, 1, q))
        st.append((x, z, w, w * 1.08))
        if i % 3 == 0:
            marks["neck%d" % (i // 3)] = len(st) - 1
    return st, marks


N = 12


def spine_rings(st, i0, i1, caps):
    rings = []
    for i in range(i0, i1 + 1):
        x, z, w, h = st[i]
        a, b = st[max(i - 1, 0)], st[min(i + 1, len(st) - 1)]
        t = V((b[0] - a[0], 0, b[1] - a[1])).normalized()
        u = V((-t.z, 0, t.x))
        rings.append((V((x, 0, z)), t, u, w, h))
    out = [[c + V((0, math.sin((k + 0.5) / N * TAU) * w, 0)) + u * (math.cos((k + 0.5) / N * TAU) * h) for k in range(N)] for c, t, u, w, h in rings]
    if caps[0]:  # a dome inside the neighbour, so a turned joint never opens
        c, t, u, w, h = rings[0]
        out.insert(0, [c - t * (0.5 * h) + (p - c) * 0.55 for p in out[0]])
    if caps[1]:
        c, t, u, w, h = rings[-1]
        out.append([c + t * (0.5 * h) + (p - c) * 0.55 for p in out[-1]])
    return out, rings


def spine_piece(D, st, i0, i1, caps=(True, True), belly=True):
    g = G()
    rings, fr = spine_rings(st, i0, i1, caps)

    def key(_i, k):
        c = math.cos((k + 1.0) / N * TAU)
        return "back" if c > 0.5 else ("belly" if c < -0.55 else "side")
    ring_loft(g, rings, key)
    if belly:  # overlapping belly plates
        for (c, t, u, w, h), (c2, t2, u2, w2, h2) in zip(fr, fr[1:]):
            if h < 1.2:
                continue
            a_, b_ = [], []
            for k in range(6):
                a = math.pi + (k - 2.5) / 5 * 1.75
                a_.append(c.lerp(c2, 0.04) + V((0, math.sin(a) * w * 1.0, 0)) + u * (math.cos(a) * h * 1.0))
                b_.append(c.lerp(c2, 0.96) + V((0, math.sin(a) * w2 * 1.09, 0)) + u2 * (math.cos(a) * h2 * 1.09))
            for k in range(5):
                q = [a_[k], a_[k + 1], b_[k + 1], b_[k]]
                nrm = (q[1] - q[0]).cross(q[3] - q[0])
                if nrm.dot(q[0] - c) < 0:
                    q.reverse()
                g.add(q, "belly")
            lip = [b_[k] for k in range(6)] + [c2 + (b_[k] - c2) * 0.86 for k in range(5, -1, -1)]  # the plate's front lip
            for k in range(5):
                q = [lip[k], lip[k + 1], lip[10 - k], lip[11 - k]]
                if (q[1] - q[0]).cross(q[3] - q[0]).dot(t2) < 0:
                    q.reverse()
                g.add(q, "belly")
    return g, fr


def back_row(D, g, fr, big=1.0):
    """What runs down the back, by design."""
    r, kind = D["r"], D["back"]
    for j, ((c, t, u, w, h), (c2, t2, u2, w2, h2)) in enumerate(zip(fr, fr[1:])):
        top, top2 = c + u * h * 0.94, c2 + u2 * h2 * 0.94
        L = (top2 - top).length
        if kind == "spikes":
            s = max(1.0, (0.30 * r + 0.42 * h)) * big
            mid = top.lerp(top2, 0.5)
            plate(g, [top.lerp(top2, 0.06), top.lerp(top2, 0.94), mid + u * s * 0.75 - t * s * 0.2, mid - t * (s * 0.95) + u * s * 1.15], 0.5 + h * 0.07, "fin")
        elif kind == "merlons":
            if h > 1.6:
                s = 0.16 * r + 0.3 * h
                a, b = top.lerp(top2, 0.18), top.lerp(top2, 0.78)
                for sy in ((-1, 1) if h > r * 0.5 else (0,)):
                    g2 = G()
                    plate(g2, [a - u * 0.6, b - u * 0.6, b + u * s, a + u * s], 0.5 + h * 0.16, "fin")
                    g.merge(g2, Matrix.Translation((0, sy * w * 0.42, -abs(sy) * h * 0.1)))
        elif kind == "sail":
            s1, s2 = (0.62 * r + 0.75 * h) * (1.0 if j % 2 == 0 else 0.8), (0.62 * r + 0.75 * h2) * (0.8 if j % 2 == 0 else 1.0)
            plate(g, [top - u * 0.5, top2 - u2 * 0.5, top2 + u2 * s2 - t2 * s2 * 0.5, top + u * s1 - t * s1 * 0.5], 0.5, "fin")
        else:  # thorns: two rows, uneven
            s = (0.4 * r + 0.6 * h) * (1.0 if j % 2 else 0.66) * big
            for sy in (-1, 1):
                b0 = top.lerp(top2, 0.5) + V((0, sy * w * 0.34, 0)) - u * h * 0.12
                spike(g, b0, b0 + u * s * 0.95 - t * s * 0.95 + V((0, sy * s * 0.25, 0)), 0.22 * h + 0.25, "fin", 4)


def tail_tip(D, st):
    g = G()
    x, z, _w, _h = st[0]
    k = D["r"]
    if D["tip"] == "spade":
        g2 = G()
        plate(g2, [(4.0, 0, 0), (-1.5, 0, 5.4), (-12.5, 0, 0), (-1.5, 0, -5.4)], 1.3, "fin")
        g.merge(g2, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    elif D["tip"] == "club":
        tube(g, [(x + 5, 0, z), (x + 1, 0, z), (x - 4, 0, z), (x - 8, 0, z), (x - 10, 0, z)], [1.4, 4.0, 5.2, 4.0, 1.2], "back", 8)
        for a in range(6):
            c, s = math.cos(a / 6 * TAU + 0.3), math.sin(a / 6 * TAU + 0.3)
            spike(g, (x - 4, c * 4.2, z + s * 4.2), (x - 5.5, c * 9.0, z + s * 9.0), 1.5, "horn", 5)
    elif D["tip"] == "fork":
        for s in (-1, 1):
            g2 = G()
            plate(g2, [(3.0, 0, 0), (-5.0, 0, 6.4), (-19.0, 0, 12.0), (-9.0, 0, 2.4)], 0.6, "fin")
            g.merge(g2, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(s * math.pi / 2, 4, "X"))
    else:
        for q, s in ((0.0, 1.0), (4.5, 0.9), (9.0, 0.8)):
            for sy in (-1, 1):
                spike(g, (x + q + 1, 0, z), (x + q - 6.5 * s, sy * 7.0 * s, z + 1.0), 0.9, "horn", 4)
        spike(g, (x + 2, 0, z), (x - 10, 0, z), 1.2, "horn", 5)
    return g


def legs(D):
    """Legs tucked for flight: a thigh, a shin, a foot with three claws."""
    g = G()
    r, L = D["r"], D["body"]
    sets = [((-L * 0.3, 0.72, -0.35), (-L * 0.14, 1.04, -0.95), (-L * 0.46, 0.92, -1.12), (-L * 0.66, 0.86, -0.86), 1.0)]
    if D["legs"] == 4:
        sets.append(((L * 0.26, 0.72, -0.4), (L * 0.08, 1.08, -0.92), (L * 0.25, 0.94, -1.26), (L * 0.36, 0.9, -1.2), 0.78))
    else:
        sets[0] = ((-L * 0.28, 0.72, -0.35), (-L * 0.06, 1.1, -1.05), (-L * 0.5, 0.96, -1.4), (-L * 0.76, 0.88, -1.1), 1.2)
    for hip, knee, ank, toe, s in sets:
        pts = [V((p[0], p[1] * r * 0.92, p[2] * r * 0.92)) for p in (hip, knee, ank, toe)]
        for sy in (1, -1):
            q = [V((p.x, p.y * sy, p.z)) for p in pts]
            tube(g, [q[0], q[0].lerp(q[1], 0.45), q[1]], [0.46 * r * s, 0.5 * r * s, 0.27 * r * s], "side", 7)
            tube(g, [q[1], q[1].lerp(q[2], 0.5), q[2]], [0.29 * r * s, 0.23 * r * s, 0.17 * r * s], "side", 6)
            tube(g, [q[2], q[3]], [0.2 * r * s, 0.24 * r * s], "back", 6)
            d = (q[3] - q[2]).normalized()
            for k in (-1, 0, 1):
                spike(g, q[3] - d * 0.6, q[3] + d * 0.55 * r * s + V((0, k * 0.28 * r * s, -0.18 * r * s)), 0.13 * r * s, "claw", 4)
    return g


def head(D):
    """The skull (its own frame: the neck's end at the origin, facing +x) and the jaw (its pivot at the origin too)."""
    s, n = D["head"] * 1.0, D["snout"]
    g, jw = G(), G()
    X = lambda x: (x if x < 4.5 else 4.5 + (x - 4.5) * n) * s  # noqa: E731
    rings = []
    for x, z, w, h in ((-2.6, 0.2, 2.2, 2.4), (0.0, 0.6, 3.5, 3.3), (3.0, 0.9, 3.9, 3.2), (5.2, 0.5, 3.0, 2.4), (8.6, 0.0, 2.1, 1.7), (12.4, -0.1, 2.3, 1.75), (14.2, -0.3, 1.5, 1.1)):
        rr = []
        for k in range(10):
            a = (k + 0.5) / 10 * TAU
            c = math.cos(a)
            rr.append(V((X(x), math.sin(a) * w * s, (z + (c * h if c > 0 else max(c * h, -0.55 * h))) * s)))
        rings.append(rr)
    ring_loft(g, rings, lambda i, k: "back" if math.cos((k + 1) / 10 * TAU) > 0.25 else "side")
    for sy in (-1, 1):
        # the brow, the eye under it, the nostril
        tube(g, [(X(1.4), sy * 3.2 * s, 3.4 * s), (X(4.2), sy * 3.5 * s, 3.1 * s), (X(6.6), sy * 2.2 * s, 2.0 * s)], [0.5 * s, 1.0 * s, 0.3 * s], "fin" if D["back"] != "thorns" else "dark", 5)
        g2 = G()
        tube(g2, [(0, 0, -0.9), (0, 0, 0), (0, 0, 0.9)], [0.2, 1.0, 0.2], "eye", 5)
        g.merge(g2, Matrix.Translation((X(4.4), sy * 3.15 * s, 1.7 * s)) @ Matrix.Diagonal((1.15 * s, 0.7 * s, 0.85 * s, 1.0)))
        tube(g, [(X(12.6), sy * 1.2 * s, 1.1 * s), (X(13.4), sy * 1.5 * s, 1.5 * s)], [0.7 * s, 0.34 * s], "dark", 5)
        # fangs
        for x, q in ((12.6, 1.0), (10.2, 0.7), (7.8, 0.6)):
            spike(g, (X(x), sy * 1.75 * s, -0.8 * s), (X(x) + 0.1, sy * 1.8 * s, (-0.8 - 1.7 * q) * s), 0.42 * s, "claw", 4)
        h = D["horns"]
        if h == "swept":
            tube(g, [(X(0.4), sy * 2.1 * s, 2.8 * s), (-4.0 * s, sy * 3.8 * s, 5.6 * s), (-9.0 * s, sy * 4.6 * s, 6.6 * s), (-14.0 * s, sy * 4.2 * s, 9.4 * s)], [1.3 * s, 1.05 * s, 0.75 * s, 0.1 * s], "horn", 6)
            tube(g, [(-0.6 * s, sy * 3.2 * s, 0.6 * s), (-4.6 * s, sy * 5.6 * s, 0.9 * s), (-7.6 * s, sy * 6.4 * s, 2.2 * s)], [0.9 * s, 0.6 * s, 0.08 * s], "horn", 5)
        elif h == "ram":
            pts, rad = [], []
            for k in range(8):
                a = 0.5 + k * 0.62
                rr = (3.7 - k * 0.24) * s
                pts.append(((-0.6 - math.sin(a) * 0.95) * s - math.sin(a) * rr * 0.6, sy * (2.6 + k * 0.5) * s, 2.0 * s + math.cos(a) * rr))
                rad.append((1.55 - k * 0.19) * s)
            tube(g, pts, rad, "horn", 6)
        elif h == "antlers":
            tube(g, [(X(0.4), sy * 1.7 * s, 2.8 * s), (-3.4 * s, sy * 4.2 * s, 7.4 * s), (-8.6 * s, sy * 6.8 * s, 11.4 * s), (-14.6 * s, sy * 7.2 * s, 14.4 * s)], [0.95 * s, 0.8 * s, 0.6 * s, 0.08 * s], "horn", 5)
            for a, b in (((-3.4, 4.2, 7.4), (1.2, 6.2, 12.2)), ((-8.6, 6.8, 11.4), (-5.4, 9.4, 17.0)), ((-6.0, 5.4, 9.4), (-11.6, 10.4, 10.6))):
                spike(g, (a[0] * s, sy * a[1] * s, a[2] * s), (b[0] * s, sy * b[1] * s, b[2] * s), 0.6 * s, "horn", 5)
        else:  # a crown of spikes
            for y0, z0, dx, dy, dz, q in ((1.4, 3.0, -10.5, 1.6, 7.6, 1.25), (2.8, 2.0, -11.0, 4.6, 3.6, 1.05), (3.3, 0.2, -8.0, 5.4, -0.6, 0.85)):
                spike(g, (0.0, sy * y0 * s, z0 * s), (dx * s, sy * (y0 + dy) * s, (z0 + dz) * s), q * s, "horn", 5)
    # the jaw: hinged under the eye
    rings = []
    for x, z, w, h in ((-0.4, -1.5, 2.7, 1.5), (3.0, -1.9, 2.9, 1.3), (7.0, -1.8, 1.8, 0.95), (11.6, -1.6, 1.75, 0.9), (13.2, -1.5, 1.0, 0.5)):
        rings.append([V((X(x), math.sin((k + 0.5) / 8 * TAU) * w * s, (z + min(math.cos((k + 0.5) / 8 * TAU), 0.45) * h) * s)) for k in range(8)])
    ring_loft(jw, rings, lambda i, k: "belly" if math.cos((k + 1) / 8 * TAU) < 0.2 else "dark")
    for sy in (-1, 1):
        for x, q in ((11.8, 0.9), (9.2, 0.6)):
            spike(jw, (X(x), sy * 1.45 * s, -1.3 * s), (X(x) + 0.1, sy * 1.5 * s, (-1.3 + 1.7 * q) * s), 0.38 * s, "claw", 4)
    if D["horns"] in ("ram", "crown"):
        for q in (-0.6, 0.6):
            spike(jw, (X(9.6), q * s, -2.2 * s), (X(7.6), q * 1.6 * s, -5.0 * s), 0.6 * s, "horn", 4)
    return g, jw


# ---------------------------------------------------------------------------------------------------------- the wings
def wing(D, seed):
    """The LEFT wing in its own frame (the shoulder at the origin, span along +y, forward +x): the inner panel and the
    outer panel, with the wrist (the outer's pivot) and the hinge's direction."""
    w, rng = D["wing"], random.Random(seed)
    P = lambda q, z=0.0: V((q[0], q[1], z))  # noqa: E731
    S, E, W = P(w["S"]), P(w["E"], 1.2), P(w["W"], 1.6)
    F = [P(q) for q in w["F"]]
    span = F[0].y
    inner, outer = G(), G()

    def rib(k, t):  # finger k, 0 at the wrist, 1 at its tip: bows forward a little and droops to the tip
        p = W.lerp(F[k], t)
        d = (F[k] - W).normalized()
        if k == len(F) - 1:  # the hinge line: straight, so the two panels never part
            return p + V((0, 0, -(w["droop"] * F[k].y / span + 1.6) * t))
        side = V((d.y, -d.x, 0))
        return p + side * (math.sin(math.pi * t) * 0.045 * (F[k] - W).length) + V((0, 0, -w["droop"] * t * t * (p.y / span) - 1.6 * t + 1.8 * math.sin(math.pi * t)))

    th = 0.24

    def skin(g, grid, shade):
        ni, nj = len(grid), len(grid[0])
        for i in range(ni - 1):
            for j in range(nj - 1):
                ids = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = [grid[a][b] for a, b in ids]
                cs = [shade(a / (ni - 1), b / (nj - 1)) for a, b in ids]
                if (q[2] - q[0]).cross(q[3] - q[1]).z < 0:
                    q.reverse()
                    cs.reverse()
                g.add([p + V((0, 0, th)) for p in q], "top", [("top", c) for c in cs])
                g.add([p - V((0, 0, th)) for p in reversed(q)], "under", [("under", c) for c in reversed(cs)])

    def rim_close(g, line, out):
        for a, b in zip(line, line[1:]):
            q = [a + V((0, 0, th)), b + V((0, 0, th)), b - V((0, 0, th)), a - V((0, 0, th))]
            if (q[1] - q[0]).cross(q[3] - q[0]).dot(out) < 0:
                q.reverse()
            g.add(q, "top")

    # the outer panel: a fan of skin between the fingers, its trailing edge scalloped (or torn)
    nac, nal = 6, 5
    for k in range(len(F) - 1):
        grid = []
        for a in range(nac + 1):
            aa = a / nac
            pull = w["scal"] * math.sin(math.pi * aa) ** 0.8
            if w["ragged"] and 0 < a < nac:
                pull += w["ragged"] * rng.choice((-0.04, 0.02, 0.1, 0.17))
            col = []
            for j in range(nal + 1):
                t = j / nal * (1.0 - pull)
                p = rib(k, t).lerp(rib(k + 1, t), aa)
                p = p + V((0, 0, 2.6 * math.sin(math.pi * aa) * t))  # the skin bellies up on the air
                col.append(p)
            grid.append(col)
        skin(outer, grid, lambda a, t: min(1.0, 0.25 + 0.75 * math.sin(math.pi * a) * (0.4 + 0.6 * t)))
        rim_close(outer, [c[-1] for c in grid], (F[k] + F[k + 1]) / 2 - W)
    for k in range(len(F)):
        m = 6
        b = w["bone"] * (0.82 if k else 1.0)
        tube(outer, [rib(k, t / m) for t in range(m + 1)], [b * (1.0 - 0.8 * t / m) for t in range(m + 1)], "bone", 5)
        if D["back"] in ("spikes", "thorns"):
            tp = rib(k, 1.0)
            spike(outer, tp, tp + (tp - rib(k, 0.8)).normalized() * 3.2, 0.5, "claw", 4)
    # the inner panel: from the body's line to the last finger
    ns, nc = 8, 5
    last = len(F) - 1
    grid = []
    root_f, root_b = V((w["S"][0] + 3.0, -1.5, 0)), V((w["root"], -1.5, -1.0))
    for i in range(ns + 1):
        a = i / ns
        lead = root_f.lerp(S, 0.0).lerp(W, a) + V((2.4 * math.sin(math.pi * a), 0, 0.6 * math.sin(math.pi * a)))
        pull = w["scal"] * 0.9 * math.sin(math.pi * a) ** 0.8
        if w["ragged"] and 0 < i < ns:
            pull += w["ragged"] * rng.choice((-0.03, 0.02, 0.08, 0.14))
        col = []
        for j in range(nc + 1):
            c = j / nc * (1.0 - pull * 0.9)
            # at a = 1 the panel's edge IS the last finger, so the hinge closes
            edge = rib(last, j / nc)
            line = lead.lerp(root_b.lerp(rib(last, 1.0), a), c) + V((0, 0, 2.2 * math.sin(math.pi * c) * (1 - abs(2 * a - 1) ** 3)))
            col.append(line.lerp(edge, ss(0.72, 1.0, a)))
        grid.append(col)
    skin(inner, grid, lambda a, c: min(1.0, 0.2 + 0.8 * math.sin(math.pi * min(1.0, a)) * (0.35 + 0.65 * c)))
    rim_close(inner, [c[-1] for c in grid], V((-1, 0, 0)))
    b = w["bone"]
    tube(inner, [S + V((0, -2.5, -0.5)), S.lerp(E, 0.5) + V((0, 0, 0.6)), E, E.lerp(W, 0.5) + V((0, 0, 0.5)), W], [b * 2.1, b * 1.7, b * 1.35, b * 1.35, b * 1.2], "bone", 7)
    spike(inner, W, W + V((6.4, 1.2, 1.4)), b * 0.75, "claw", 5)  # the thumb
    tube(inner, [W + V((-1.2, 0, 0)), W, W + V((1.2, 0, 0))], [b * 0.9, b * 1.5, b * 0.9], "bone", 6)
    hinge = (rib(last, 1.0) - W).normalized()
    return inner, outer, W, hinge


# --------------------------------------------------------------------------------------------------- objects and rigs
def to_object(g, name, pal, coll, pivot=V(), seed=0):
    rng = random.Random(seed)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - pivot for p in g.v], [], [f[0] for f in g.f])
    me.update()
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    zs = [p.z for p in g.v]
    lo, hi = min(zs), max(zs)
    L = {k: lin(c) for k, c in pal.items()}
    for poly, (idx, key, cols) in zip(me.polygons, g.f):
        tone = 1.0 + rng.uniform(-0.07, 0.07)
        for q, li in enumerate(poly.loop_indices):
            if cols:  # wing skin: darker along the bones, the light coming through the middle of each panel
                kind, t = cols[q]
                c = mix(L["under2"], L["under"], t) if kind == "under" else mix(tuple(x * 0.62 for x in L["top"]), L["top"], 0.35 + 0.65 * t)
                tn = 1.0 + (tone - 1.0) * 0.5
            else:
                c, tn = L[key], tone
                n = poly.normal
                if key in ("back", "side", "bone", "belly"):
                    z = (me.vertices[me.loops[li].vertex_index].co.z + pivot.z - lo) / max(1e-6, hi - lo)
                    c = mix(c, tuple(x * 0.6 + y * 0.12 for x, y in zip(c, (0.1, 0.02, 0.2))), 0.42 * max(0.0, -n.z) if key != "belly" else 0.0)
                    c = mix(c, tuple(min(1.0, x * 1.5 + 0.03) for x in c), 0.3 * max(0.0, n.z) * z)
            at.data[li].color = (*[min(1.0, x * tn) for x in c], 1.0)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    me.materials.append(dragon_mat())
    return ob


def dragon_mat():
    m = bpy.data.materials.get("Map4_dragon_colours")
    if m:
        return m
    m = bpy.data.materials.new("Map4_dragon_colours")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    nt.links.new(a.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    m.use_backface_culling = True
    return m


def build(k, coll, loc=(0, 0, 0), yaw=0.0):
    """One dragon facing +x from its root empty. Returns (root, pieces): pieces are parented pivots."""
    D = DRAGONS[k]
    seed = ord(k)
    st, mk = centre_line(D)
    root = bpy.data.objects.new("Dragon_%s" % k, None)
    coll.objects.link(root)
    root.location, root.rotation_euler = loc, (0, 0, yaw)
    P = {}

    def piece(name, g, pivot, parent, pp=V()):
        ob = to_object(g, "Dragon_%s_%s" % (k, name), D["pal"], coll, pivot, seed + len(P))
        ob.parent = parent
        ob.location = pivot - pp
        ob["rest"] = list(ob.location)
        P[name] = ob
        return ob

    def jp(i):
        return V((st[i][0], 0, st[i][1]))
    g, fr = spine_piece(D, st, mk["tail5"], mk["neck0"])
    back_row(D, g, fr)
    g.merge(legs(D))
    body = piece("Body", g, V(), root)
    par, pp = body, V()
    for q in range(3):
        g, fr = spine_piece(D, st, mk["neck%d" % q], mk["neck%d" % (q + 1)])
        back_row(D, g, fr, 0.95)
        par = piece("Neck%d" % (q + 1), g, jp(mk["neck%d" % q]), par, pp)
        pp = jp(mk["neck%d" % q])
    hg, jw = head(D)
    e = jp(mk["neck3"])
    tilt = Matrix.Rotation(0.12, 4, "Y")
    h2, j2 = G(), G()
    h2.merge(hg, Matrix.Translation(e) @ tilt)
    j2.merge(jw, Matrix.Translation(e) @ tilt)
    hd = piece("Head", h2, e, par, pp)
    piece("Jaw", j2, e, hd, e)
    par, pp = body, V()
    for q in range(5):  # tail 1 at the body to tail 5 at the tip
        i1, i0 = mk["tail%d" % (5 - q)], mk["tail%d" % (4 - q)]
        g, fr = spine_piece(D, st, i0, i1, belly=q < 3)
        back_row(D, g, fr)
        if q == 4:
            g.merge(tail_tip(D, st))
        par = piece("Tail%d" % (q + 1), g, jp(i1), par, pp)
        pp = jp(i1)
    inner, outer, W, hinge = wing(D, seed)
    i5 = mk["neck0"] - 2
    sh = V((0.0, st[i5][2] * 0.78, st[i5][1] + st[i5][3] * 0.5))
    for s, nm in ((1, "L"), (-1, "R")):
        gi, go = (inner, outer) if s > 0 else (inner.mirrored(), outer.mirrored())
        pv = V((0, sh.y * s, sh.z))
        g = G()
        g.merge(gi, Matrix.Translation(pv))
        wi = piece("WingIn" + nm, g, pv, body)
        w0 = pv + V((W.x, W.y * s, W.z))
        g = G()
        g.merge(go, Matrix.Translation(pv))
        wo = piece("WingOut" + nm, g, w0, wi, pv)
        wo["hinge"] = [hinge.x, hinge.y * s, hinge.z]
    root["tris"] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in P.values())
    return root, P


def stroke(p):
    p %= 1.0
    return math.cos(math.pi * p / 0.42) if p < 0.42 else -math.cos(math.pi * (p - 0.42) / 0.58)


def pose(k, P, f):
    """Every piece's rotation at frame f of the loop (a pure function: the game can run the same one)."""
    D = DRAGONS[k]
    n = D["beat"] * D["beats"]
    f = f % LOOP
    w = ss(0, 16, f) * (1.0 - ss(n - 6, n + 18, f))  # flapping, then the glide
    ph = (f / D["beat"]) % 1.0
    s = stroke(ph)
    down, up = ph < 0.42, ph >= 0.42
    bump = math.sin(math.pi * (ph / 0.42 if down else (ph - 0.42) / 0.58))
    tw = 2 * TAU * f / LOOP
    flap = math.radians(D["dihedral"] + w * (D["amp"] * s + 3.0) + (1 - w) * 1.2 * math.sin(tw * 2))
    out = math.radians(-5.0 + w * (13.0 * bump if down else -D["fold"] * bump * bump) + (1 - w) * 1.4 * math.sin(tw * 2 - 0.9))
    twist = math.radians(w * (9.0 * bump if down else -5.0 * bump))
    R = {"Body": Euler((0, math.radians(-2.0 * w * s), 0)).to_quaternion()}
    for sg, nm in ((1, "L"), (-1, "R")):
        R["WingIn" + nm] = Quaternion((1, 0, 0), flap * sg) @ Quaternion((0, 1, 0), twist)
        R["WingOut" + nm] = Quaternion(V(P["WingOut" + nm]["hinge"]).normalized(), -out * sg)
    for q in range(3):
        R["Neck%d" % (q + 1)] = Euler((0, math.radians(2.0 * w * stroke(ph - 0.1 - 0.06 * q) + 1.4 * math.sin(tw - 0.6 * q)), math.radians(2.4 * math.sin(tw * 0.5 - 0.5 * q)))).to_quaternion()
    R["Head"] = Euler((0, math.radians(-4.0 * w * stroke(ph - 0.3) - 1.5 * math.sin(tw - 1.8)), math.radians(4.0 * math.sin(tw * 0.5 - 1.6)))).to_quaternion()
    R["Jaw"] = Euler((0, math.radians(1.5 + 7.0 * (0.5 + 0.5 * math.sin(tw * 0.5))), 0)).to_quaternion()
    for q in range(5):
        R["Tail%d" % (q + 1)] = Euler((0, math.radians(1.8 * w * math.sin(TAU * ph - 1.4 - 0.65 * q) + 1.0 * math.sin(tw - 0.7 * q)), math.radians((1.6 + 0.8 * q) * math.sin(tw - 0.62 * q)))).to_quaternion()
    z = 1.5 * w * -stroke(ph - 0.06)
    return R, z


def animate(k, root, P, frames=LOOP, step=2):
    """Bakes the loop as keys every `step` frames, repeating for ever (a cycles modifier)."""
    for o in P.values():
        o.rotation_mode = "QUATERNION"
    rest = V(P["Body"]["rest"])
    last = {}
    for f in range(0, frames + 1, step):
        R, z = pose(k, P, f)
        for nm, q in R.items():
            if nm in last and last[nm].dot(q) < 0:
                q = -q
            last[nm] = q
            P[nm].rotation_quaternion = q
            P[nm].keyframe_insert("rotation_quaternion", frame=f + 1)
        P["Body"].location = rest + V((0, 0, z))
        P["Body"].keyframe_insert("location", index=2, frame=f + 1)
    for o in P.values():
        act = o.animation_data.action
        curves = []
        try:
            curves = list(act.fcurves)
        except AttributeError:  # Blender 5: layered actions
            for lay in act.layers:
                for strip in lay.strips:
                    for bag in strip.channelbags:
                        curves += list(bag.fcurves)
        for fc in curves:
            if not any(m.type == "CYCLES" for m in fc.modifiers):
                fc.modifiers.new("CYCLES")


def set_pose(k, P, f):
    for o in P.values():
        o.rotation_mode = "QUATERNION"
    R, z = pose(k, P, f)
    for nm, q in R.items():
        P[nm].rotation_quaternion = q
    P["Body"].location = V(P["Body"]["rest"]) + V((0, 0, z))


# --------------------------------------------------------------------------------------------------------- headless
def _sky(sc):
    """Light A: the tournament day (castle_look.py's blue easing to the pale horizon) and its warm sun."""
    w = bpy.data.worlds.new("DragonSky")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*lin((206, 210, 220)), 1.0)
    bg.inputs[1].default_value = 0.95
    sd = bpy.data.lights.new("DragonSun", "SUN")
    sd.color, sd.energy, sd.angle = (1.0, 0.95, 0.86), 3.6, math.radians(1.5)
    so = bpy.data.objects.new("DragonSun", sd)
    so.rotation_euler = (math.radians(90 - 46), 0.0, math.radians(-30))
    sc.collection.objects.link(so)
    sc.view_settings.view_transform = "Standard"
    return w


def _cam(sc, loc, tgt, fov, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.angle, cd.clip_end = math.radians(fov), 20000
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def headless():
    args = sys.argv[sys.argv.index("--") + 1:]
    out = args[0]
    os.makedirs(out, exist_ok=True)
    only = args[args.index("--only") + 1].split(",") if "--only" in args else list(DRAGONS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    _sky(sc)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    views = {"hero": ((206, 150, -92), (-4, 0, 14), 45), "up": ((-8, 0, -380), None, 44), "eyeup": ((0, -400, -165), (0, 0, 0), 24), "eyedown": ((0, -400, -165), (0, 0, 0), 24)}
    for k in only:
        coll = bpy.data.collections.new("D_" + k)
        sc.collection.children.link(coll)
        root, P = build(k, coll)
        print("DRAGON", k, DRAGONS[k]["name"], "PIECES", len(P), "TRIANGLES", root["tris"], flush=True)
        xs, ys, zs = [], [], []
        set_pose(k, P, 188)
        bpy.context.view_layer.update()
        for o in P.values():
            for v in o.data.vertices:
                c = o.matrix_world @ v.co
                xs.append(c.x), ys.append(c.y), zs.append(c.z)
        print("SIZE", k, "length %.0f span %.0f height %.0f" % (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)), flush=True)
        for nm, (loc, tgt, fov) in views.items():
            b = DRAGONS[k]["beat"]
            set_pose(k, P, {"hero": 188, "up": 188, "eyeup": b, "eyedown": b * 1.42}[nm])
            root.rotation_euler = (math.radians(8.0) if nm.startswith("eye") else 0.0, 0, 0)  # banked into the loop (the arena is on -y)
            sc.camera = _cam(sc, loc, tgt or (0, 0, 0), fov)
            if tgt is None:  # straight up from below, the head at the top of the picture
                sc.camera.matrix_world = Matrix.Translation(loc) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
            # the eye views at a 1080p screen's own pixels: field of view 70 upright gives 771 pixels a unit of tangent
            px = round(2 * math.tan(math.radians(fov / 2)) * 540 / math.tan(math.radians(35))) if nm.startswith("eye") else 1600
            sc.render.resolution_x, sc.render.resolution_y = px, px if nm != "hero" else px * 9 // 16
            sc.render.filepath = os.path.join(out, "%s_%s.png" % (k, nm))
            bpy.ops.render.render(write_still=True)
        root.rotation_euler = (0, 0, 0)
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        if "--beat" in args:  # eight moments of one beat from a fighter's low side view (for checking the motion)
            sc.camera = _cam(sc, (150, 60, -50), (0, 0, 2), 52)
            sc.render.resolution_percentage = 35
            for q in range(8):
                set_pose(k, P, DRAGONS[k]["beat"] * (1 + q / 8))
                sc.render.filepath = os.path.join(out, "%s_beat%d.png" % (k, q))
                bpy.ops.render.render(write_still=True)
            sc.render.resolution_percentage = 100
        coll.hide_render = True
    print("DONE", out, flush=True)


if "--" in sys.argv and not globals().get("SHOWROOM") and bpy.app.background:
    headless()
