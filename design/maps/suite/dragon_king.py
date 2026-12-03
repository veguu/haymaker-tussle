"""MAP 4's DRAGON, THE ONE HE PICKED (A, the king's dragon), redone at the weapons' quality (map4-3, 2026-12-02).

    headless:  blender -b --factory-startup -P dragon_king.py -- <out folder> [--views hero,side,...] [--beat] [--frame 188]
    his Blender: dragon_king_show.py (it execs this file with SHOWROOM set)

HIS WORDS: "A, model needs some improvements tho, quality wise and animation wise, the animations are fine, but i want it to
REALLY stand out, maybe make the wings bigger too, itll fly above the arena and SHOULD be noticable even if there will be
blur in the distance, also make it so everypart is animated, so their legs should also animation, and up the quality to the
style of the weapon models".

FROM THE WEAPONS (spicy's greataxe, bow, katana): smooth forms with a few hard edges; one calm hue an area with a soft cloudy
shift; ONE pale strip along an edge with a dark line inside it; a collar exactly where two parts meet; long tapers to dark
tips; a pattern in clusters that changes size with the part; the accent small and framed by dark. All colour is PAINTED into
two 1024 images (dragon_body.png, dragon_wing.png), laid out by the parts' own directions, so no bake is needed.

RIGID PIECES WITH PIVOTS, one CFrame each in the game: 45 of them. A wing is FIVE panels on four straight-axis hinges (the
elbow line and three fingers), so the beat travels out to the tip; each leg is thigh, shin, foot, toes; the head has a jaw, a
tongue, two lids and two frills. The beat's timing is the one he called fine (32 frames, four beats, then the glide).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

TAU = math.tau
LOOP = 192
BEAT, BEATS, AMP, FOLD, DIHEDRAL = 32, 4, 33.0, 36.0, 9.0
V = Vector
SIZE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "out", "suite", "castle_dragon")


def lin(c):
    return tuple((x / 255 / 12.92 if x / 255 <= 0.04045 else ((x / 255 + 0.055) / 1.055) ** 2.4) for x in c)


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# --------------------------------------------------------------------------------------------- the two painted images
# name -> (image, x0, y0, x1, y1) in pixels, y down
REG = {
    "spineF": (0, 0, 0, 256, 1024), "spineB": (0, 256, 0, 448, 1024),
    "leg": (0, 448, 0, 608, 512), "bone": (0, 608, 0, 704, 512), "horn": (0, 704, 0, 800, 512), "claw": (0, 800, 0, 864, 256),
    "gold": (0, 864, 0, 1024, 256), "fin": (0, 800, 256, 1024, 512), "head": (0, 448, 512, 768, 1024),
    "jaw": (0, 768, 512, 896, 768), "mouth": (0, 896, 512, 960, 640), "gem": (0, 960, 512, 1024, 640), "eye": (0, 896, 640, 1024, 768), "spade": (0, 768, 768, 1024, 1024),
}
for _i in range(5):
    REG["top%d" % _i] = (1, 205 * _i, 0, 205 * _i + 204, 512)
    REG["under%d" % _i] = (1, 205 * _i, 512, 205 * _i + 204, 1024)


def uv(reg, x, y):
    _a, x0, y0, x1, y1 = REG[reg]
    x, y = max(0.0, min(1.0, x)), max(0.0, min(1.0, y))
    return ((x0 + 3 + x * (x1 - x0 - 6)) / SIZE, 1.0 - (y0 + 3 + y * (y1 - y0 - 6)) / SIZE)


# ------------------------------------------------------------------------------------------------- a mesh with corners' uv
class M:
    def __init__(self):
        self.v, self.f = [], []  # f: (indices, uvs, image)

    def add(self, pts, uvs, img=0):
        i = len(self.v)
        self.v.extend(V(p) for p in pts)
        self.f.append((list(range(i, i + len(pts))), list(uvs), img))

    def merge(self, o, m=None):
        i = len(self.v)
        self.v.extend((m @ p) if m else p.copy() for p in o.v)
        flip = m is not None and m.determinant() < 0
        for idx, uvs, img in o.f:
            idx = [k + i for k in idx]
            self.f.append((idx[::-1], uvs[::-1], img) if flip else (idx, uvs, img))

    def mirrored(self):
        g = M()
        g.merge(self, Matrix.Diagonal((1, -1, 1, 1)))
        return g


def loft(m, rings, reg, X, Y, caps=(True, True), skip=None, img=None):
    """Skins closed rings (n points each). X: n + 1 across-coordinates, Y: one along-coordinate a ring (0..1 in the region)."""
    n, img = len(rings[0]), REG[reg][0] if img is None else img
    cen = [sum(r, V()) / n for r in rings]
    quads, vote = [], 0.0
    for i in range(len(rings) - 1):
        for k in range(n):
            if skip and skip(i, k):
                continue
            j = (k + 1) % n
            q = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
            nr = (q[2] - q[0]).cross(q[3] - q[1])
            if nr.length < 1e-7:
                continue
            vote += nr.dot(sum(q, V()) / 4 - (cen[i] + cen[i + 1]) / 2)
            quads.append((q, [uv(reg, X[k], Y[i]), uv(reg, X[k + 1], Y[i]), uv(reg, X[k + 1], Y[i + 1]), uv(reg, X[k], Y[i + 1])]))
    f = vote < 0
    for q, u in quads:
        m.add(q[::-1] if f else q, u[::-1] if f else u, img)
    for e, on in enumerate(caps):
        if not on:
            continue
        i = 0 if e == 0 else len(rings) - 1
        q, u = list(rings[i]), [uv(reg, X[k], Y[i]) for k in range(n)]
        nr = sum(((q[k] - cen[i]).cross(q[(k + 1) % n] - cen[i]) for k in range(n)), V())
        away = cen[i] - cen[1 if e == 0 else len(rings) - 2]
        if nr.dot(away) < 0:
            q, u = q[::-1], u[::-1]
        m.add(q, u, img)


def curve(pts, n):
    """A smooth line through points: n + 1 samples."""
    pts = [V(p) for p in pts]
    P = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(n + 1):
        s = i / n * (len(pts) - 1)
        k = min(int(s), len(pts) - 2)
        t = s - k
        a, b, c, d = P[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def tube(m, pts, rad, reg, y0=0.0, y1=1.0, n=8, ref=(0, 0, 1), sq=1.0, caps=(True, True)):
    """A tube whose first point of each ring points along ref (X = 0); sq < 1 flattens it across that."""
    pts, ref = [V(p) for p in pts], V(ref)
    if abs((pts[-1] - pts[0]).normalized().dot(ref.normalized())) > 0.75:
        ref = V((1, 0, 0)) if abs(ref.x) < 0.7 else V((0, 0, 1))
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (ref - t * ref.dot(t))
        a = a.normalized() if a.length > 0.03 else t.orthogonal().normalized()
        b = t.cross(a)
        rings.append([p + a * (math.cos(k / n * TAU) * rad[i]) + b * (math.sin(k / n * TAU) * rad[i] * sq) for k in range(n)])
    loft(m, rings, reg, [k / n for k in range(n + 1)], [y0 + (y1 - y0) * i / (len(pts) - 1) for i in range(len(pts))], caps)
    return rings


def horn(m, pts, r0, reg="horn", n=7, seg=6, ref=(0, 0, 1), power=1.15, y0=0.0):
    c = curve(pts, seg)
    tube(m, c, [max(r0 * 0.07, r0 * (1 - i / seg) ** (1 / power)) for i in range(seg + 1)], reg, y0, 1.0, n, ref)


def band(m, c, t, ra, rb, a, width, th, n=12, reg="gold"):
    """A metal collar round an axis t at c; a = the direction of radius ra, t x a that of rb."""
    c, t, a = V(c), V(t).normalized(), V(a)
    a = (a - t * a.dot(t)).normalized()
    b = t.cross(a)
    prof = ((-0.5, -0.6), (-0.5, 0.75), (-0.36, 1.0), (0.36, 1.0), (0.5, 0.75), (0.5, -0.6))
    rings = [[c + t * (w * width) + a * (math.cos(k / n * TAU) * (ra + th * h)) + b * (math.sin(k / n * TAU) * (rb + th * h)) for k in range(n)] for w, h in prof]
    loft(m, rings, reg, [k / n for k in range(n + 1)], [0.0, 0.06, 0.16, 0.84, 0.94, 1.0], (False, False))


def stud(m, p, n, r, reg="gold", y=0.1):
    """A rivet or a set stone: a low dome on a surface."""
    p, n = V(p), V(n).normalized()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    rings = [[p + n * (h * r) + (a * math.cos(k / 6 * TAU) + b * math.sin(k / 6 * TAU)) * (w * r) for k in range(6)] for h, w in ((-0.4, 1.0), (0.25, 0.95), (0.7, 0.45))]
    loft(m, rings, reg, [0.5] * 7, [y - 0.4, y, y + 0.35] if reg == "gem" else [y, y, y], (False, True))


# ---------------------------------------------------------------------------------------------------------- the spine
ST = [  # x, z, half-width, half-height, from the tail's tip to the neck's end
    (-87, 1.4, 1.0, 1.05), (-74, 1.6, 1.5, 1.6), (-60, 1.2, 2.2, 2.3), (-46, 0.6, 3.1, 3.2), (-34, 0.1, 4.3, 4.4), (-26, 0.0, 5.5, 5.4),
    (-19, 0.0, 7.0, 6.6), (-12, 0.2, 7.2, 6.8), (-4, 0.5, 6.4, 6.4), (4, 0.3, 7.5, 8.2), (11, 0.0, 8.8, 9.8), (17, 0.7, 8.4, 9.0),
    (22, 2.4, 6.7, 7.5), (27, 5.2, 5.4, 6.1), (33, 9.0, 4.7, 5.2), (39, 12.4, 4.3, 4.7), (45, 14.7, 4.1, 4.4), (52, 15.8, 4.0, 4.2)]


def sp(x):
    """The spine at x: z, half-width, half-height (a smooth curve through ST)."""
    x = max(ST[0][0], min(ST[-1][0], x))
    k = next(i for i in range(len(ST) - 1) if x <= ST[i + 1][0])

    def slope(i, c):
        a, b = ST[max(i - 1, 0)], ST[min(i + 1, len(ST) - 1)]
        return (b[c] - a[c]) / (b[0] - a[0])
    x0, x1 = ST[k][0], ST[k + 1][0]
    h, t = x1 - x0, (x - x0) / (x1 - x0)
    return tuple((2 * t ** 3 - 3 * t * t + 1) * ST[k][c] + (t ** 3 - 2 * t * t + t) * h * slope(k, c) + (3 * t * t - 2 * t ** 3) * ST[k + 1][c] + (t ** 3 - t * t) * h * slope(k + 1, c) for c in (1, 2, 3))


def fr(x):
    z, w, h = sp(x)
    e = 0.4
    t = V((2 * e, 0, sp(x + e)[0] - sp(x - e)[0])).normalized()
    return V((x, 0, z)), t, V((-t.z, 0, t.x)), w, h


PB = [51.0]  # the belly plates' edges from the neck's end to the tail: their length follows the body's depth
while PB[-1] > -84:
    PB.append(PB[-1] - max(1.9, min(4.6, 0.6 * sp(PB[-1])[2])))


def near(x):
    return min(range(len(PB)), key=lambda i: abs(PB[i] - x))


J = {k: near(x) for k, x in dict(neck4=44.5, neck3=38, neck2=31, neck1=24.5, hips=-4, tail1=-25, tail2=-36.5, tail3=-47, tail4=-57, tail5=-67, tail6=-77).items()}
J["head"] = 0
BELLY = 0.63  # of the way round from the back
SF, SB = (53.0, -8.0), (-1.0, -89.0)  # the x ranges of the two spine strips
BUMPS = ((10.0, 0.27, 7.5, 0.13, 0.17), (15.0, 0.62, 6.0, 0.14, 0.09), (-16.0, 0.46, 6.5, 0.15, 0.13))


def ring(x, lip, n, k=1.0, push=0.0):
    c, t, u, w, h = fr(x)
    out = []
    for i in range(n):
        a = i / n * TAU
        X = min(a, TAU - a) / math.pi
        s = 1.0 + lip * 0.075 * ss(BELLY - 0.05, BELLY + 0.07, X)
        for bx, bX, sx, sX, am in BUMPS:
            s += am * math.exp(-((x - bx) / sx) ** 2 - ((X - bX) / sX) ** 2)
        out.append(c + t * push + V((0, math.sin(a) * w * s * k, 0)) + u * (math.cos(a) * h * s * k))
    return out


def spine_piece(i0, i1, n, front, dome0=False, dome1=False):
    """Plates i0..i1 (i grows toward the tail). dome0: a ball end inside the neighbour toward the head; dome1: toward the tail."""
    m = M()
    xa, xb = SF if front else SB
    reg = "spineF" if front else "spineB"
    rings, Y, step = [], [], []

    def put(r, x, st=False):
        rings.append(r), Y.append((xa - x) / (xa - xb)), step.append(st)
    if dome0:
        h = sp(PB[i0])[2]
        put(ring(PB[i0], 0, n, 0.5, 0.62 * h), PB[i0])
        put(ring(PB[i0], 0, n, 0.84, 0.34 * h), PB[i0])
    for i in range(i0, i1):
        put(ring(PB[i], 0, n), PB[i])
        put(ring(PB[i + 1], 1, n), PB[i + 1], True)
    if dome1:
        h = sp(PB[i1])[2]
        put(ring(PB[i1], 0, n, 0.84, -0.34 * h), PB[i1])
        put(ring(PB[i1], 0, n, 0.5, -0.62 * h), PB[i1])
    X = [min(k, n - k) / n * 2 for k in range(n + 1)]
    last = len(rings) - (2 if dome1 else 0) - 1
    # between two plates only the belly's lip has a face
    loft(m, rings, reg, X, Y, (dome0, dome1), lambda i, k: step[i] and i < last and max(X[k], X[k + 1]) < BELLY - 0.04)
    return m


def back_fins(m, x0, x1):
    """Chunky blades down the back, leaning to the tail, thick at the foot and sharp at both edges."""
    for x, s in FINS:
        if not x1 <= x < x0:
            continue
        c, t, u, w, h = fr(x)
        foot = c + u * (h * 0.93)
        L, th = s * 0.92, s * 0.17 + 0.22
        lv = ((0.0, 0.0, 1.0, 1.0), (0.42, -0.2, 0.8, 0.72), (0.8, -0.62, 0.42, 0.36), (1.12, -1.2, 0.04, 0.04))
        rings = []
        for q, back, ln, tk in lv:
            o = foot + u * (q * s - (0.35 if q == 0 else 0.0)) + t * (back * s)
            rings.append([o + t * (L * ln / 2), o + V((0, th * tk, 0)) + t * (L * ln * 0.1), o - t * (L * ln / 2), o - V((0, th * tk, 0)) + t * (L * ln * 0.1)])
        loft(m, rings, "fin", [0.0, 0.45, 1.0, 0.45, 0.0], [0.0, 0.38, 0.72, 1.0], (False, True))


FINS = []
_x = 47.5
while _x > -78:
    _s = 2.1 + 0.52 * sp(_x)[2] + 1.3 * math.exp(-((_x - 12) / 14) ** 2)
    FINS.append((_x, _s))
    _x -= _s * 0.98


def spade(m):
    """The tail's spade: a wide blade level and a shorter one upright, each with a ridge, so it reads from below and from the side."""
    out = [(-85.5, 1.0), (-81.5, 11.0), (-91.0, 8.6), (-99.5, 4.4), (-110.0, 0.0)]
    rid = [(-85.5, 1.25), (-87.0, 1.9), (-92.5, 1.8), (-100.0, 1.1), (-110.0, 0.0)]
    z0 = sp(-86)[0]
    for k, roll in ((1.0, 0.0), (0.66, math.pi / 2)):
        g = M()
        for sy in (1, -1):
            for sz in (1, -1):
                for i in range(4):
                    pts = [(*rid[i], 0), (*rid[i + 1], 0), (*out[i + 1], 1), (*out[i], 1)]
                    q = [V((x, 0, a * sz)) if not o else V((x, a * sy * k, 0)) for x, a, o in pts]
                    u = [uv("spade", 0.02 if not o else a / 11.5, (-81 - x) / 29.5) for x, a, o in pts]
                    if (q[2] - q[0]).cross(q[3] - q[1]).z * sz < 0:
                        q, u = q[::-1], u[::-1]
                    g.add(q, u)
        m.merge(g, Matrix.Translation((0, 0, z0)) @ Matrix.Rotation(roll, 4, "X"))
    c, t, u, w, h = fr(-82.5)
    band(m, c, t, h + 0.1, w + 0.1, u, 1.5, 0.55, 8)


# ----------------------------------------------------------------------------------------------------------- the legs
# hip, knee, ankle, ball, then the size; the left side (+y)
LEGS = {
    "H": ((-16.5, 5.0, -1.6), (-8.0, 9.2, -8.8), (-20.5, 8.8, -14.2), (-28.0, 8.4, -13.6), 1.0),
    "F": ((13.0, 6.2, -4.2), (4.6, 10.4, -9.6), (13.6, 9.8, -14.8), (19.6, 9.4, -14.6), 0.86),
}


def leg(kind):
    hip, knee, ank, ball = (V(p) for p in LEGS[kind][:4])
    s = LEGS[kind][4]
    out = V((0.15, 1, 0))
    T, S, F, C = M(), M(), M(), M()
    mid = hip.lerp(knee, 0.42) + V((-0.6, -0.3, 0.2)) * s
    tube(T, curve([hip.lerp(knee, -0.55) + V((-1.5, -0.6, 0.6)) * s, hip.lerp(knee, -0.06), mid, hip.lerp(knee, 0.78), knee], 8), [x * s for x in (0.7, 2.9, 4.4, 5.1, 5.0, 4.0, 3.1, 2.5, 1.7)], "leg", 0.0, 0.46, 12, out, 1.0)
    T.v = [V((p.x, p.y if p.y > hip.y else hip.y + (p.y - hip.y) * 0.6, p.z)) for p in T.v]
    d = ank - knee
    bulge = V((0, 0, 0.5)) * s
    tube(S, curve([knee - d * 0.1, knee + d * 0.14, knee + d * 0.4 + bulge, knee + d * 0.75, ank], 6), [x * s for x in (1.6, 2.5, 2.75, 2.2, 1.75, 1.6, 1.45)], "leg", 0.46, 0.8, 10, out)
    horn(S, [knee + V((0, 0, 0.8)) * s, knee - d.normalized() * 2.4 * s + V((0, 0, 1.2)) * s, knee - d.normalized() * 5.2 * s + V((0, 0, 0.6)) * s], 1.1 * s, n=6, seg=4)  # the spur
    dn = d.normalized()
    band(S, ank - dn * 2.4 * s, dn, 1.8 * s, 1.8 * s, out, 1.9 * s, 0.42 * s, 10)  # the anklet
    e = ball - ank
    tube(F, curve([ank - e * 0.14, ank, ank + e * 0.5, ball], 4), [x * s for x in (1.3, 1.75, 1.8, 1.95, 2.0)], "leg", 0.78, 0.93, 9, out, 0.8)
    en = e.normalized()
    up = V((0, 1, 0)).cross(en) * (1 if en.x > 0 else 1)
    up = up if up.z > 0 else -up
    for k, (a, ln) in enumerate(((-0.46, 0.92), (0.0, 1.08), (0.46, 0.92))):
        dr = (en * math.cos(a) + V((0, 1, 0)) * math.sin(a)).normalized()
        b0 = ball - dr * 0.6 * s + V((0, 1, 0)) * (a * 2.2 * s)
        p = [b0, b0 + dr * 2.0 * ln * s + up * 0.75 * s, b0 + dr * 4.2 * ln * s + up * 0.15 * s, b0 + dr * 5.6 * ln * s - up * 0.6 * s]
        tube(C, p, [x * s for x in (1.25, 1.2, 1.02, 0.85)], "leg", 0.88, 1.0, 7, up)
        horn(C, [p[3] - dr * 0.5 * s, p[3] + dr * 1.9 * s + up * 0.1 * s, p[3] + dr * 3.9 * s - up * 1.7 * s], 0.95 * s, "claw", 6, 4, up)
    horn(F, [ank.lerp(ball, 0.35) - up * 0.8 * s, ank.lerp(ball, 0.2) - up * 2.4 * s, ank.lerp(ball, 0.5) - up * 4.4 * s], 0.9 * s, "claw", 6, 4)  # the hind claw
    return (T, hip), (S, knee), (F, ank), (C, ball)


# ----------------------------------------------------------------------------------------------------------- the head
HS = 1.72
EYE = (4.15, 3.2, 1.35)


def half_ring(x, z, w, ht, hb, n, sq=0.86):
    out = []
    for k in range(n):
        a = k / n * TAU
        c, s = math.cos(a), math.sin(a)
        out.append(V((x, math.copysign(abs(s) ** sq, s) * w, z + (abs(c) ** sq * ht if c > 0 else -abs(c) ** 0.7 * hb))) * HS)
    return out


def head():
    g, jw, tg, lid = M(), M(), M(), {}
    n = 16
    X = [min(k, n - k) / n * 2 for k in range(n + 1)]
    R = ((-3.6, 0.2, 1.7, 1.6, 1.7), (-2.6, 0.3, 2.35, 2.3, 2.3), (-0.8, 0.7, 3.3, 3.0, 2.8), (1.6, 1.0, 4.05, 3.3, 2.5), (3.4, 1.05, 4.1, 3.15, 2.1), (5.0, 0.8, 3.45, 2.6, 1.75),
         (7.0, 0.35, 2.55, 1.95, 1.4), (9.4, 0.15, 2.2, 1.7, 1.25), (11.6, 0.2, 2.35, 1.85, 1.3), (13.4, 0.1, 2.3, 1.75, 1.2), (14.8, -0.1, 1.75, 1.25, 0.95), (15.5, -0.25, 0.9, 0.6, 0.5))
    loft(g, [half_ring(*r, n) for r in R], "head", X, [(r[0] + 3.6) / 19.1 for r in R])
    s = HS
    for sy in (1, -1):
        q = lambda x, y, z: V((x, sy * y, z)) * s  # noqa: E731, B023
        # the brow: a heavy wedge that shades the eye
        tube(g, curve([q(-1.6, 3.5, 3.5), q(0.8, 3.9, 3.55), q(3.2, 4.0, 2.95), q(5.6, 3.2, 2.1), q(7.8, 1.75, 1.75)], 8), [x * s for x in (0.12, 0.62, 0.98, 1.12, 1.1, 0.95, 0.72, 0.46, 0.12)], "bone", 0.3, 0.9, 9, sq=0.72)
        # the cheek plate
        tube(g, curve([q(4.4, 3.4, -0.3), q(1.6, 4.1, -0.5), q(-1.4, 4.3, -0.2), q(-4.2, 4.9, 0.5)], 5), [x * s for x in (0.35, 0.95, 1.1, 0.85, 0.5, 0.08)], "horn", 0.0, 1.0, 7)
        # the eye: an almond under the brow, in a dark socket
        for reg, k, out_ in (("mouth", 1.0, 0.0), ("eye", 0.8, 0.28)):
            rr, rows = [], ((-1, 0.02), (-0.62, 0.78), (0, 1.0), (0.62, 0.78), (1, 0.02))
            e = M()
            for a, w in rows:
                rr.append([V((a * 1.8 * k, math.sin(t / 8 * TAU) * w * 0.8 * k + out_, math.cos(t / 8 * TAU) * w * 1.16 * k)) for t in range(8)])
            loft(e, rr, reg, [0.5 + 0.5 * math.cos(t / 8 * TAU) for t in range(9)], [0.02, 0.2, 0.5, 0.8, 0.98] if reg == "eye" else [0.98] * 5)
            g.merge(e, Matrix.Scale(s, 4) @ Matrix.Diagonal((1, sy, 1, 1)) @ Matrix.Translation(EYE) @ Matrix.Rotation(-0.3, 4, "Z") @ Matrix.Rotation(0.26, 4, "Y"))
        e = M()  # the lid: a cap over the eye, tucked up under the brow until it blinks
        rr = [[V((a * 1.78, math.cos(t / 5 * math.pi) * w * 1.22 + 0.1, math.sin(t / 5 * math.pi) * w * 1.24)) for t in range(6)] + [V((a * 1.6, 0, -0.05))] for a, w in ((-1, 0.04), (-0.6, 0.8), (0, 1.0), (0.6, 0.8), (1, 0.04))]
        loft(e, rr, "bone", [0.2] * 8, [0.3, 0.4, 0.5, 0.6, 0.7])
        lid[sy] = M()
        lid[sy].merge(e, Matrix.Scale(s, 4) @ Matrix.Diagonal((1, sy, 1, 1)) @ Matrix.Translation(EYE) @ Matrix.Rotation(-0.3, 4, "Z"))
        # nostril
        tube(g, curve([q(11.4, 1.35, 1.6), q(12.8, 1.75, 1.75), q(14.0, 1.6, 1.0)], 4), [x * s for x in (0.2, 0.52, 0.62, 0.46, 0.16)], "head", 0.6, 0.9, 8)
        # horns: the great pair, then a smaller pair behind the cheek, each out of a gold ring
        a, b = q(1.4, 1.5, 1.2), q(-3.2, 3.7, 5.2)
        horn(g, [a, b, q(-8.4, 4.9, 6.4), q(-13.0, 4.6, 8.8), q(-16.2, 3.6, 13.0)], 1.75 * s, n=9, seg=10, power=1.35)
        dr = (b - a).normalized()
        band(g, a.lerp(b, 0.8), dr, 1.6 * s, 1.6 * s, (0, 0, 1), 1.0 * s, 0.3 * s, 10)
        horn(g, [q(-0.8, 3.0, 1.2), q(-4.2, 5.0, 1.6), q(-7.6, 5.7, 3.4)], 1.05 * s, n=7, seg=5)
        # teeth
        for x, y, k in ((13.6, 1.75, 1.25), (11.6, 2.0, 0.8), (9.6, 1.95, 1.0), (7.6, 2.2, 0.7)):
            horn(g, [q(x, y, -0.75), q(x + 0.05, y + 0.1, -0.75 - 0.9 * k), q(x - 0.35, y, -0.75 - 1.75 * k)], 0.46 * s, "claw", 5, 2)
        for x, y, k in ((12.6, 1.55, 1.0), (10.5, 1.65, 0.75), (8.4, 1.8, 0.8)):
            horn(jw, [q(x, y, -1.5), q(x, y + 0.05, -1.5 + 0.9 * k), q(x - 0.25, y, -1.5 + 1.6 * k)], 0.42 * s, "claw", 5, 2)
        horn(jw, [q(0.8, 2.9, -2.6), q(-1.6, 3.9, -3.4), q(-4.0, 4.4, -3.6)], 0.75 * s, n=6, seg=4)
    horn(g, [V((13.0, 0, 1.6)) * s, V((13.1, 0, 3.0)) * s, V((12.2, 0, 4.4)) * s], 0.85 * s, n=6, seg=4)  # the nose horn
    for x, k in ((2.0, 1.0), (-0.6, 1.25)):  # two blades on the skull, before the neck's row
        c = V((x, 0, 3.9)) * s
        L = 2.0 * k * s
        rr = [[c + V((L / 2 * l - b, 0, h)), c + V((0.1 * L - b, 0.42 * k * s * l, h)), c + V((-L / 2 * l - b, 0, h)), c + V((0.1 * L - b, -0.42 * k * s * l, h))] for h, b, l in ((-0.5 * s, 0, 1.0), (0.9 * k * s, 0.5 * k * s, 0.72), (2.2 * k * s, 2.2 * k * s, 0.05))]
        loft(g, rr, "fin", [0.0, 0.45, 1.0, 0.45, 0.0], [0.0, 0.45, 1.0], (False, True))
    J_ = ((-1.6, -1.0, 2.0, 0.7, 1.4), (0.2, -1.4, 2.9, 0.65, 1.6), (3.0, -1.7, 3.0, 0.5, 1.35), (6.0, -1.65, 2.15, 0.45, 1.0), (9.4, -1.5, 1.75, 0.45, 0.95), (12.0, -1.45, 1.85, 0.5, 1.1), (13.6, -1.4, 1.35, 0.4, 0.85), (14.3, -1.35, 0.6, 0.2, 0.4))
    loft(jw, [half_ring(*r, 14, 0.8) for r in J_], "jaw", [min(k, 14 - k) / 7 for k in range(15)], [(r[0] + 1.6) / 15.9 for r in J_])
    horn(jw, [V((12.4, 0, -2.2)) * s, V((12.2, 0, -3.8)) * s, V((10.8, 0, -5.2)) * s], 0.75 * s, n=6, seg=4)
    tube(tg, curve([V((2.0, 0, -1.2)) * s, V((6.0, 0, -0.75)) * s, V((9.0, 0, -0.7)) * s, V((11.6, 0, -0.5)) * s], 5), [x * s for x in (0.9, 1.0, 0.95, 0.8, 0.6, 0.15)], "mouth", 0.35, 0.0, 7, (0, 1, 0), 0.4)
    return g, jw, tg, lid


def frill():
    """The left ear frill: four spines and the skin between them, its pivot at the origin, spreading back and out."""
    g = M()
    ribs = []
    for k, (ang, ln) in enumerate(((0.85, 8.6), (0.42, 10.6), (-0.02, 10.2), (-0.5, 7.4))):
        d = V((-math.cos(ang) * 0.86, 0.5, math.sin(ang))).normalized()
        ribs.append([V((0, 0, 0)) + d * (ln * t / 4) + V((0, 0.5 * (t / 4) ** 2 * 3, 0)) for t in range(5)])
        tube(g, ribs[-1], [0.62, 0.55, 0.45, 0.34, 0.1], "bone", 0.2, 0.9, 5)
    for a, b in zip(ribs, ribs[1:]):
        for i in range(4):
            for j in range(2):
                def pt(ii, jj):
                    t = ii / 4 * (1 - (0.24 if jj == 1 else 0.06))
                    f = t * 4
                    k = min(int(f), 3)
                    return a[k].lerp(a[k + 1], f - k).lerp(b[k].lerp(b[k + 1], f - k), jj / 2)  # noqa: B023
                q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]
                u = [uv("fin", 0.5 + 0.5 * abs(jj - 1) if True else 0, ii / 4) for ii, jj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                nr = (q[2] - q[0]).cross(q[3] - q[1]).normalized() * 0.12
                g.add([p + nr for p in q], u)
                g.add([p - nr for p in reversed(q)], u[::-1])
    return g


# ---------------------------------------------------------------------------------------------------------- the wings
W_ = dict(E=V((-1, 25, 1.5)), W=V((15, 51, 2.8)), T0=V((-44, 27, 0.0)), Lm=V((20.0, 24.6, 1.5)), rf=V((19, -2, -0.6)), rb=V((-25, -3.4, -2.6)),
          F=(V((-4, 119, -7.5)), V((-37, 110, -6.0)), V((-60, 85, -3.6)), V((-62, 55, -1.6))), bow=(0.07, 0.05, 0.035, 0.012), scal=0.19)
NA, NT = 8, 6


def rib(k, t):
    a, b = W_["W"], W_["F"][k]
    d = b - a
    side = V((d.y, -d.x, 0)).normalized()
    return a.lerp(b, t) + side * (math.sin(math.pi * t) * W_["bow"][k] * d.length) + V((0, 0, (2.4 if k < 3 else 0.6) * math.sin(math.pi * t)))


def bez(a, b, c, t):
    return a * (1 - t) ** 2 + b * (2 * t * (1 - t)) + c * t * t


def panel_grid(i):
    """Panel i's skin: NA + 1 columns of NT + 1 points, the last of each on the trailing edge. 0 body..elbow line, 1 elbow line..
    last finger, 2..4 between the fingers going out to the tip."""
    out = []
    for q in range(NA + 1):
        a = q / NA
        pull = W_["scal"] * (0.62 if i == 0 else 1.0) * math.sin(math.pi * a) ** 0.75
        col = []
        for j in range(NT + 1):
            c = j / NT * (1 - pull)
            if i == 0:
                p = bez(W_["rf"], V((21.5, 12, 0.5)), W_["Lm"], a).lerp(W_["rb"].lerp(W_["T0"], a), c) + V((0, 0, 2.0 * math.sin(math.pi * a) * math.sin(math.pi * c)))
            elif i == 1:
                p = bez(W_["Lm"], V((20.5, 38, 2.4)), W_["W"], a).lerp(W_["T0"].lerp(W_["F"][3], a), c)
                p = p.lerp(rib(3, c), ss(0.45, 1.0, a)) + V((0, 0, 2.8 * math.sin(math.pi * a) * math.sin(math.pi * min(1, c * 0.8 + 0.1))))
            else:
                k = 5 - i
                p = rib(k, c).lerp(rib(k - 1, c), a) + V((0, 0, 3.4 * math.sin(math.pi * a) * c))
            col.append(p)
        out.append(col)
    return out


def knuckled(r0, r1, n, at=(0.0, 0.5)):
    return [(r0 + (r1 - r0) * (i / n)) * (1 + sum(0.42 * math.exp(-(((i / n) - a) / 0.07) ** 2) for a in at)) for i in range(n + 1)]


def wing():
    """The LEFT wing in its own frame (the shoulder at the origin, span +y, forward +x): five panels with pivots and axes."""
    P = [M() for _ in range(5)]
    th = 0.22
    for i in range(5):
        G_ = panel_grid(i)
        for q in range(NA):
            for j in range(NT):
                ids = ((q, j), (q + 1, j), (q + 1, j + 1), (q, j + 1))
                p = [G_[a][b] for a, b in ids]
                if (p[2] - p[0]).cross(p[3] - p[1]).length < 1e-6:
                    continue
                co = [(a / NA, b / NT) for a, b in ids]
                if (p[2] - p[0]).cross(p[3] - p[1]).z < 0:
                    p, co = p[::-1], co[::-1]
                P[i].add([x + V((0, 0, th)) for x in p], [uv("top%d" % i, *c) for c in co], 1)
                P[i].add([x - V((0, 0, th)) for x in reversed(p)], [uv("under%d" % i, *c) for c in reversed(co)], 1)
        tube(P[i], [c[-1] for c in G_], [0.85] * (NA + 1), "bone", 0.3, 0.7, 5, (1, 0, 0))  # the rolled hem, dark: against a pale sky it holds the scallops
    E, W, T0 = W_["E"], W_["W"], W_["T0"]
    up = (0, 0, 1)
    b = 2.05
    tube(P[0], curve([V((11, -5, -2.2)), V((9.0, 2, 0.3)), E.lerp(V((9, 2, 0.3)), 0.5) + V((1.0, 0, 1.0)), E], 7), [b * x for x in (2.5, 2.5, 2.3, 1.95, 1.65, 1.45, 1.45, 1.55)], "bone", 0, 0.5, 9, up)
    tube(P[1], curve([E, E.lerp(W, 0.3) + V((-0.8, 0.2, 0.7)), E.lerp(W, 0.7) + V((-0.4, 0, 0.5)), W], 7), [b * x for x in (1.5, 1.5, 1.45, 1.3, 1.15, 1.1, 1.15, 1.35)], "bone", 0.4, 0.9, 9, up)
    tube(P[0], [E.lerp(T0, t / 6) for t in range(7)], knuckled(1.35, 0.5, 6, (0.0,)), "bone", 0.3, 1.0, 6, up)  # the batten on the elbow line
    tube(P[0], [E.lerp(W_["Lm"], t / 4) for t in range(5)], [1.1, 0.85, 0.7, 0.6, 0.5], "bone", 0.3, 0.8, 6, up)  # and forward of the elbow: the hinge is covered all along
    horn(P[0], [E + V((-0.5, 0, 1.4)), E + V((-3.2, -0.6, 4.4)), E + V((-7.6, -1.2, 6.2))], 1.5, n=6, seg=4)
    for k, own in ((3, 1), (2, 2), (1, 3), (0, 4)):
        n = 10
        r0 = b * (1.02 if k == 0 else 0.8)
        tube(P[own], [rib(k, t / n) for t in range(n + 1)], knuckled(r0, r0 * 0.34, n), "bone", 0.15, 1.0, 7 if k == 0 else 6, up)
        tp, d = rib(k, 1.0), (rib(k, 1.0) - rib(k, 0.9)).normalized()
        horn(P[own], [tp - d * 1.2, tp + d * 2.6, tp + d * 5.8 + V((-1.2, 0, -0.8))], 0.95, n=6, seg=4)
    tp, d = T0, (T0 - E).normalized()
    horn(P[0], [tp - d, tp + d * 2.2, tp + d * 4.6], 0.85, n=6, seg=3)
    # the wrist: a knuckle, the thumb's great claw and a gold cuff with three rivets
    f = (W - E).normalized()
    tube(P[1], curve([W - f * 3.2, W - f * 1.4, W + f * 0.6, W + f * 2.4], 4), [2.3, 3.1, 3.3, 2.9, 1.6], "bone", 0.3, 0.7, 9, up)
    horn(P[1], [W + V((1.4, 0.6, 0.8)), W + V((7.4, 1.4, 3.0)), W + V((12.6, 5.0, 2.0)), W + V((14.4, 10.0, -2.2))], 2.0, n=8, seg=7, power=1.3)
    c = W - f * 5.6
    band(P[1], c, f, 2.75, 2.75, up, 3.4, 0.7, 12)
    a0 = (V(up) - f * f.z).normalized()
    b0 = f.cross(a0)
    for k in range(4):
        r = a0 * math.cos(k / 4 * TAU) + b0 * math.sin(k / 4 * TAU)
        stud(P[1], c + r * 3.4, r, 0.95, "gem" if k == 0 else "gold", 0.6 if k == 0 else 0.1)
    hinge = [None, (T0 - W_["Lm"]).normalized(), (rib(3, 1) - W).normalized(), (rib(2, 1) - W).normalized(), (rib(1, 1) - W).normalized()]
    return list(zip(P, (V(), E, W, W, W), hinge))


# ------------------------------------------------------------------------------------------------------ the paint itself
def _np(c):
    return np.array(c, np.float64) / 255.0


WINE, CRIM, RED, EMBER = _np((70, 12, 38)), _np((146, 20, 38)), _np((206, 38, 34)), _np((246, 104, 40))
GOLD, PALE, BRONZE, INK = _np((250, 186, 58)), _np((255, 240, 180)), _np((150, 72, 22)), _np((36, 8, 26))
IVORY, BELL, BELL2 = _np((252, 232, 188)), _np((255, 216, 128)), _np((216, 118, 50))


def nss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mx(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def ramp(x, stops):
    out = np.zeros((*x.shape, 3)) + stops[0][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        out = np.where((x >= p0)[..., None], mx(c0, c1, np.clip((x - p0) / (p1 - p0), 0, 1)), out)
    return out


def cloud(h, w, cy, cx, seed):
    """Soft painted mottling, -1..1."""
    tot = np.zeros((h, w))
    for o in range(3):
        r = np.random.RandomState(seed + o).uniform(-1, 1, (cy * 2 ** o + 2, cx * 2 ** o + 2))
        y, x = np.linspace(0, cy * 2 ** o, h), np.linspace(0, cx * 2 ** o, w)
        iy, ix = y.astype(int), x.astype(int)
        fy, fx = (y - iy)[:, None], (x - ix)[None]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        tot += ((r[iy][:, ix] * (1 - fx) + r[iy][:, ix + 1] * fx) * (1 - fy) + (r[iy + 1][:, ix] * (1 - fx) + r[iy + 1][:, ix + 1] * fx) * fy) * 0.6 ** o
    return np.clip(tot, -1, 1)


def scales(px, py, seed=3):
    """Overlapping scales pointing along +py (unit cells). Returns (e, tone, root): e 0 at the middle to 1 at the outline."""
    best_e, tone, root = np.ones_like(px), np.zeros_like(px), np.zeros_like(px)
    done = np.zeros_like(px, bool)
    r0 = np.floor(py)
    for dj in (-1, 0):  # the row nearer the head lies on top
        j = r0 + dj
        off = np.where(np.mod(j, 2) == 0, 0.0, 0.5)
        i = np.round(px - off)
        ex, ey = np.abs(px - off - i) / 0.52, (py - j) / 1.62
        e = (ex ** 2.4 + np.clip(ey, 0, 9) ** 2.4) ** (1 / 2.4)
        hit = (~done) & (e < 1) & (ey >= 0)
        best_e = np.where(hit, e, best_e)
        tone = np.where(hit, np.mod(np.sin((i * 12.9898 + j * 78.233 + seed)) * 43758.5453, 1.0) * 2 - 1, tone)
        root = np.where(hit, ey, root)
        done |= hit
    return best_e, tone, root


def put_scales(c, px, py, mask, seed=3, k=1.0):
    e, tone, root = scales(px, py, seed)
    c = c * (1 + (0.09 * tone * mask)[..., None])
    c = mx(c, np.minimum(1, c * 1.32 + 0.05), mask * k * nss(0.45, 0.82, e) * nss(0.97, 0.9, e) * 0.75 * nss(0.25, 0.7, root))
    c = mx(c, c * 0.46 + WINE * 0.12, mask * k * nss(0.88, 0.98, e) * 0.85)
    return mx(c, c * 0.72, mask * k * nss(0.5, 0.15, root) * 0.35)


def grid(reg):
    _a, x0, y0, x1, y1 = REG[reg]
    w, h = x1 - x0, y1 - y0
    return np.meshgrid((np.arange(w) - 3 + 0.5) / (w - 6), (np.arange(h) - 3 + 0.5) / (h - 6))


def p_spine(reg):
    X, Y = grid(reg)
    X = np.clip(X, 0, 1)
    xa, xb = SF if reg == "spineF" else SB
    x = xa + (xb - xa) * Y[:, 0]
    hh = np.array([sp(v)[2] for v in x])
    q = np.cumsum(np.abs(xb - xa) / len(x) / hh)
    Q = np.repeat(q[:, None], X.shape[1], 1)
    cl = cloud(*X.shape, 14, 3, 11)
    c = ramp(X + 0.03 * cl, [(0.0, WINE), (0.1, WINE * 0.5 + CRIM * 0.5), (0.26, CRIM * 0.4 + RED * 0.6), (0.46, RED), (0.6, RED * 0.45 + EMBER * 0.55)])
    c = mx(c, _np((112, 18, 62)), 0.28 * np.clip(cl, 0, 1))  # the cloudy shift to plum, as on the axe's blade
    m = np.clip(nss(0.6, 0.3, X) * (0.72 + 0.5 * cloud(*X.shape, 9, 2, 5)) + 0.25, 0, 1) * nss(0.0, 0.05, X)
    c = put_scales(c, X * 8.5, Q / 0.36, m)
    c = mx(c, c * 1.18 + 0.02, nss(0.1, 0.2, X) * nss(0.36, 0.24, X) * 0.5)  # the light along the shoulder of the back
    # the belly: one plate a lip, pale at the lip, ember in the groove, a dark line where it meets the flank
    edges = np.array(PB)
    i = np.clip(np.searchsorted(-edges, -x, side="right") - 1, 0, len(edges) - 2)
    t = np.clip((edges[i] - x) / (edges[i] - edges[i + 1]), 0, 1)
    T = np.repeat(t[:, None], X.shape[1], 1)
    b = ramp(T, [(0.0, BELL2 * 0.72), (0.14, BELL2), (0.5, BELL), (0.84, BELL * 0.5 + PALE * 0.5), (0.92, PALE), (0.97, BELL), (1.0, BELL2 * 0.7)])
    b = mx(b, BELL2, 0.42 * nss(0.8, BELLY, X))
    c = mx(c, b, nss(BELLY - 0.012, BELLY + 0.006, X))
    c = mx(c, INK * 0.4 + CRIM * 0.6, nss(BELLY - 0.04, BELLY - 0.015, X) * nss(BELLY + 0.008, BELLY - 0.004, X) * 0.9)
    return c


def p_leg(reg):
    X, Y = grid(reg)
    cl = cloud(*X.shape, 6, 3, 21)
    side = 0.5 + 0.5 * np.cos(X * TAU)  # 1 outside, 0 inside
    c = mx(RED * 0.5 + CRIM * 0.5, RED, np.clip(side + 0.2 * cl, 0, 1))
    c = mx(c, _np((112, 18, 62)), 0.3 * np.clip(cl, 0, 1))
    c = mx(c, EMBER, 0.34 * nss(0.35, 0.0, side))
    c = mx(c, RED, 0.8 * nss(0.24, 0.06, Y))
    c = put_scales(c, X * 11, Y * 21, np.clip(nss(0.3, 0.1, np.abs(Y - 0.27)) + 0.3, 0, 1) * nss(0.1, 0.5, side) * nss(0.03, 0.2, Y) * 0.85)
    c = mx(c, CRIM * 0.6 + WINE * 0.4, nss(0.55, 0.9, Y))  # darker to the foot
    f = np.mod(Y * 30, 1)
    s = nss(0.5, 0.58, Y) * nss(0.16, 0.08, np.abs(X - 0.5)) * 0.8  # scutes down one side of the shin and the toes
    c = mx(c, mx(BELL2, BELL, nss(0.1, 0.75, f)) * (1 - 0.5 * nss(0.9, 1.0, f))[..., None], s)
    return c


def p_bone(reg):
    X, Y = grid(reg)
    up = np.cos(X * TAU)
    c = mx(WINE * 0.92, CRIM * 0.82 + WINE * 0.2, nss(-0.2, 0.9, up))
    c = mx(c, _np((214, 70, 54)), nss(0.86, 0.97, up) * 0.75)  # the pale strip along the top of every bone
    c = mx(c, INK, nss(-0.4, -0.95, up) * 0.4)
    return c * (1 + 0.08 * cloud(*X.shape, 10, 2, 31))[..., None]


def p_horn(reg):
    X, Y = grid(reg)
    Y = np.clip(Y, 0, 1)
    c = ramp(Y, [(0.0, _np((196, 120, 60))), (0.1, _np((238, 196, 128))), (0.32, IVORY), (0.56, _np((214, 150, 92))), (0.74, _np((112, 48, 44))), (0.9, INK), (1.0, INK)])
    r = np.mod(Y * 11, 1)
    c = c * (1 - 0.3 * nss(0.55, 0.9, r) * nss(1.0, 0.93, r) * nss(0.75, 0.4, Y) * nss(0.0, 0.5, 0.5 + 0.5 * np.cos((X - 0.1) * TAU)))[..., None]
    c = mx(c, np.minimum(1, c * 1.15 + 0.03), nss(0.0, 0.2, r) * nss(0.5, 0.2, r) * 0.5 * nss(0.75, 0.4, Y))
    return c * (0.93 + 0.1 * np.cos(X * TAU))[..., None]


def p_claw(reg):
    X, Y = grid(reg)
    return ramp(np.clip(Y, 0, 1), [(0.0, _np((150, 80, 50))), (0.16, _np((236, 190, 124))), (0.5, IVORY), (1.0, _np((255, 250, 232)))]) * (0.94 + 0.08 * np.cos(X * TAU))[..., None]


def p_gold(reg):
    X, Y = grid(reg)
    c = mx(_np((232, 148, 40)), GOLD, 0.5 + 0.5 * cloud(*X.shape, 4, 5, 41))
    d = np.abs(Y - 0.5)
    c = mx(c, PALE, nss(0.34, 0.39, d))
    c = mx(c, BRONZE * 0.75, nss(0.265, 0.29, d) * nss(0.345, 0.325, d))
    return mx(c, PALE, 0.4 * nss(0.16, 0.02, d))


def p_fin(reg):
    X, Y = grid(reg)
    X, Y = np.clip(X, 0, 1), np.clip(Y, 0, 1)
    c = ramp(Y + 0.06 * cloud(*X.shape, 4, 4, 51), [(0.0, CRIM), (0.16, _np((196, 60, 34))), (0.42, _np((238, 138, 44))), (0.72, GOLD), (1.0, _np((255, 220, 120)))])
    e = np.minimum(X, 1 - X)
    c = mx(c, BRONZE, nss(0.17, 0.2, e) * nss(0.27, 0.23, e) * 0.55 * nss(0.1, 0.3, Y))
    return mx(c, PALE, nss(0.16, 0.1, e) * 0.9 * nss(0.05, 0.3, Y))


def p_head(reg):
    X, Y = grid(reg)
    X, Y = np.clip(X, 0, 1), np.clip(Y, 0, 1)
    cl = cloud(*X.shape, 6, 4, 61)
    c = ramp(X + 0.03 * cl, [(0.0, WINE), (0.14, WINE * 0.4 + CRIM * 0.6), (0.34, CRIM * 0.3 + RED * 0.7), (0.52, RED), (0.64, RED * 0.6 + EMBER * 0.4)])
    c = mx(c, _np((112, 18, 62)), 0.26 * np.clip(cl, 0, 1))
    c = put_scales(c, X * 9, (1 - Y) * 15, np.clip(nss(0.62, 0.2, Y) + 0.22, 0, 1) * nss(0.66, 0.5, X), 8)
    c = mx(c, c * 0.5 + INK * 0.2, np.exp(-((Y - 0.41) / 0.07) ** 2 - ((X - 0.4) / 0.1) ** 2) * 0.9)  # the socket's shade
    c = mx(c, _np((250, 150, 74)), nss(0.64, 0.67, X) * nss(0.735, 0.715, X) * nss(0.28, 0.4, Y))  # the pale lip
    c = mx(c, INK, nss(0.62, 0.635, X) * nss(0.655, 0.645, X) * nss(0.3, 0.42, Y) * 0.8)
    return mx(c, _np((92, 14, 30)), nss(0.73, 0.75, X) * nss(0.2, 0.34, Y))  # the roof of the mouth


def p_jaw(reg):
    X, Y = grid(reg)
    X, Y = np.clip(X, 0, 1), np.clip(Y, 0, 1)
    f = np.mod(Y * 9, 1)
    c = mx(BELL2, BELL, nss(0.0, 0.7, f)) * (1 - 0.35 * nss(0.88, 1.0, f))[..., None]
    c = mx(c, RED, nss(0.72, 0.6, X))
    c = mx(c, INK * 0.5 + CRIM * 0.5, nss(0.62, 0.65, X) * nss(0.73, 0.7, X) * 0.7)
    c = mx(c, _np((250, 150, 74)), nss(0.46, 0.43, X))
    return mx(c, _np((104, 16, 30)), nss(0.36, 0.34, X))


def p_mouth(reg):
    X, Y = grid(reg)
    return ramp(np.clip(Y, 0, 1), [(0.0, _np((255, 120, 70))), (0.4, _np((226, 62, 60))), (0.7, _np((110, 18, 34))), (0.86, INK), (1.0, INK)])


def p_gem(reg):
    X, Y = grid(reg)
    return ramp(np.clip(Y, 0, 1), [(0.0, _np((20, 92, 110))), (0.45, _np((36, 186, 190))), (0.8, _np((120, 246, 226))), (1.0, _np((235, 255, 250)))])


def p_eye(reg):
    X, Y = grid(reg)
    d = np.hypot((Y - 0.52) * 1.0, (X - 0.5) * 0.8)
    c = ramp(d, [(0.0, _np((255, 250, 160))), (0.18, _np((255, 214, 40))), (0.34, _np((255, 140, 20))), (0.46, _np((150, 40, 20))), (0.52, INK)])
    return mx(c, INK, nss(0.075, 0.05, np.abs(Y - 0.52) + 0.1 * np.abs(X - 0.5)) * nss(0.48, 0.42, np.abs(X - 0.5)))


def p_spade(reg):
    X, Y = grid(reg)
    px, py = X * 11.5, -81 - Y * 29.5
    out = [(1.0, -85.5), (11.0, -81.5), (8.6, -91.0), (4.4, -99.5), (0.0, -110.0)]
    d = np.full(X.shape, 99.0)
    for (ax, ay), (bx, by) in zip(out, out[1:]):
        t = np.clip(((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)))
    c = mx(CRIM, RED, nss(0, 8, px + 2 * cloud(*X.shape, 4, 4, 71)))
    c = mx(c, WINE, nss(1.4, 0.3, px) * 0.8)
    c = mx(c, INK, nss(2.25, 2.0, d) * 0.85)
    c = mx(c, GOLD, nss(1.75, 1.6, d))
    return mx(c, PALE, nss(0.8, 0.5, d))


def p_skin(reg):
    """Wing skin, X across the panel, Y from the wrist to the trailing edge: dark along the bones, light in the middle, a few
    veins, then ONE gold border with a dark line inside it."""
    i, under = int(reg[-1]), reg.startswith("under")
    X, Y = grid(reg)
    X, Y = np.clip(X, 0, 1), np.clip(Y, 0, 1)
    G_ = panel_grid(i)
    ln = np.array([sum((b - a).length for a, b in zip(c, c[1:])) for c in G_])
    L = np.interp(X, np.linspace(0, 1, NA + 1), ln)
    wd = np.interp(Y, np.linspace(0, 1, NT + 1), [sum((G_[q + 1][j] - G_[q][j]).length for q in range(NA)) for j in range(NT + 1)])
    d_edge = (1 - Y) * L
    d_bone = np.minimum(X, 1 - X) * wd if i else np.where(X > 0.5, (1 - X) * wd, 30)
    cl = cloud(*X.shape, 7, 4, 81 + i)
    k = nss(0.5, 12.5, d_bone + 2.2 * cl) * nss(0.0, 0.5, Y + 0.08 * cl)
    if under:
        c = ramp(k, [(0.0, _np((110, 10, 32))), (0.35, _np((178, 20, 28))), (0.72, _np((222, 48, 22))), (1.0, _np((250, 96, 24)))])
    else:
        c = ramp(k, [(0.0, _np((74, 12, 36))), (0.4, _np((132, 20, 38))), (1.0, _np((192, 36, 38)))])
        c = mx(c, _np((106, 18, 64)), 0.3 * np.clip(cl, 0, 1))
    rng = np.random.RandomState(5 + i)
    for v in range(4):  # veins run from the wrist outward, each with a fork
        a0 = (v + 0.6) / 4.2
        amp, ph = rng.uniform(0.015, 0.035), rng.uniform(0, 6)
        for fork in (0.0, rng.choice((-0.16, 0.16))):
            path = a0 + amp * np.sin(Y * 7 + ph) + fork * nss(0.42, 1.1, Y)
            w = (0.34 - 0.14 * Y) / np.maximum(wd, 4)
            g = nss(2.4, 0.7, np.abs(X - path) / w) * nss(0.12, 0.3, Y) * nss(0.97, 0.75, Y) * (0.0 if fork and v % 2 else 1.0)
            c = mx(c, c * 0.62 if not under else c * 0.7 + CRIM * 0.1, g * 0.6)
    b = 5.0
    c = mx(c, INK * 0.5 + CRIM * 0.4, nss(b + 2.0, b + 1.3, d_edge) * 0.92)
    g = mx(_np((240, 150, 40)), GOLD, nss(b, 1.0, d_edge + 0.8 * cl))
    c = mx(c, g, nss(b + 0.25, b - 0.1, d_edge))
    c = mx(c, PALE, nss(2.3, 1.8, d_edge) * nss(0.7, 1.1, d_edge) * 0.8)
    return mx(c, INK * 0.4 + CRIM * 0.6, nss(1.9, 0.9, d_bone) * 0.55)


def paint(out=TEX):
    os.makedirs(out, exist_ok=True)
    im = [np.zeros((SIZE, SIZE, 3)) + CRIM, np.zeros((SIZE, SIZE, 3)) + CRIM]
    for reg, (a, x0, y0, x1, y1) in REG.items():
        fn = {"spineF": p_spine, "spineB": p_spine, "leg": p_leg, "bone": p_bone, "horn": p_horn, "claw": p_claw, "gold": p_gold, "fin": p_fin, "head": p_head,
              "jaw": p_jaw, "mouth": p_mouth, "gem": p_gem, "eye": p_eye, "spade": p_spade}.get(reg, p_skin)
        im[a][y0:y1, x0:x1] = np.clip(fn(reg), 0, 1)
    res = []
    for nm, arr in zip(("dragon_body", "dragon_wing"), im):
        path = os.path.abspath(os.path.join(out, nm + ".png"))
        old = bpy.data.images.get(nm)
        if old:
            bpy.data.images.remove(old)
        img = bpy.data.images.new(nm, SIZE, SIZE, alpha=False)
        px = np.ones((SIZE, SIZE, 4), np.float32)
        px[..., :3] = arr[::-1]
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw, img.file_format = path, "PNG"
        img.save()
        res.append(path)
    return res


def materials():
    out = []
    for nm in ("dragon_body", "dragon_wing"):
        m = bpy.data.materials.get("Map4_" + nm) or bpy.data.materials.new("Map4_" + nm)
        m.use_nodes = True
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        t = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
        path = os.path.abspath(os.path.join(TEX, nm + ".png"))
        im = bpy.data.images.get(nm)
        if im is None:
            im = bpy.data.images.load(path)
            im.name = nm
        t.image = im
        if not bs.inputs["Base Color"].links:
            nt.links.new(t.outputs[0], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.8
        m.use_backface_culling = True
        out.append(m)
    return out


# ------------------------------------------------------------------------------------------------------------ the rig
def to_object(m, name, coll, pivot):
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - pivot for p in m.v], [], [f[0] for f in m.f])
    lay = me.uv_layers.new(name="UVMap")
    for poly, (_i, uvs, img) in zip(me.polygons, m.f):
        poly.material_index = img
        for li, c in zip(poly.loop_indices, uvs):
            lay.data[li].uv = c
    for mt in materials():
        me.materials.append(mt)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.001)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9.0) < math.radians(42)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build(coll, loc=(0, 0, 0), yaw=0.0, name="KingDragon"):
    """The dragon facing +x from its root empty: (root, pieces). Every piece hangs from its parent by its own pivot."""
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 4
    coll.objects.link(root)
    root.location, root.rotation_euler = loc, (0, 0, yaw)
    P, pv = {}, {}

    def piece(nm, m, pivot, parent=None, axis=None):
        ob = to_object(m, "%s_%s" % (name, nm), coll, pivot)
        ob.parent = P[parent] if parent else root
        ob.location = pivot - (pv[parent] if parent else V())
        ob["rest"] = list(ob.location)
        if axis is not None:
            ob["hinge"] = list(axis)
        P[nm], pv[nm] = ob, V(pivot)

    def jp(k):
        c, *_ = fr(PB[J[k]])
        return c
    body = spine_piece(J["neck1"], J["hips"], 18, True)
    back_fins(body, PB[J["neck1"]], PB[J["hips"]])
    piece("Body", body, V())
    hips = spine_piece(J["hips"], J["tail1"], 18, False, dome0=True)
    back_fins(hips, PB[J["hips"]], PB[J["tail1"]])
    piece("Hips", hips, jp("hips"), "Body")
    names = ["neck1", "neck2", "neck3", "neck4", "head"]
    for q in range(4):
        a, b = names[q], names[q + 1]
        m = spine_piece(J[b], J[a], 16, True, dome1=True)
        back_fins(m, PB[J[b]] + (9 if b == "head" else 0), PB[J[a]])
        if q == 0:
            coronet(m)
        piece("Neck%d" % (q + 1), m, jp(a), "Body" if q == 0 else "Neck%d" % q)
    g, jw, tg, lid = head()
    e = jp("head")
    mt = Matrix.Translation(e + V((1.2, 0, -0.2))) @ Matrix.Rotation(0.14, 4, "Y")
    for nm, m, pp, par in (("Head", g, V(), "Neck4"), ("Jaw", jw, V((0.6, 0, -0.9)) * HS, "Head"), ("Tongue", tg, V((2.0, 0, -1.2)) * HS, "Jaw"), ("LidL", lid[1], V(EYE) * HS, "Head"), ("LidR", lid[-1], V((EYE[0], -EYE[1], EYE[2])) * HS, "Head")):
        o = M()
        o.merge(m, mt)
        piece(nm, o, e if nm == "Head" else mt @ pp, par)
    f = frill()
    for s, nm in ((1, "L"), (-1, "R")):
        o = M()
        pp = mt @ (V((-1.4, 3.5 * s, 0.1)) * HS)
        o.merge(f if s > 0 else f.mirrored(), Matrix.Translation(pp))
        piece("Frill" + nm, o, pp, "Head")
    tl = ["tail%d" % k for k in range(1, 7)]
    for q, a in enumerate(tl):
        i1 = J[tl[q + 1]] if q < 5 else len(PB) - 1
        m = spine_piece(J[a], i1, 14 if q < 2 else 10, False, dome0=True, dome1=q == 5)
        back_fins(m, PB[J[a]], PB[i1])
        if q == 5:
            spade(m)
        piece("Tail%d" % (q + 1), m, jp(a), "Hips" if q == 0 else "Tail%d" % q)
    for kind, par in (("F", "Body"), ("H", "Hips")):
        for s, nm in ((1, "L"), (-1, "R")):
            last = par
            for part, (m, pp) in zip(("Thigh", "Shin", "Foot", "Toes"), leg(kind)):
                piece(part + kind + nm, m if s > 0 else m.mirrored(), V((pp.x, pp.y * s, pp.z)), last)
                last = part + kind + nm
    c, _t, u, w, h = fr(10.0)
    sh = V((0, w * 0.66, c.z + h * 0.62))
    for s, nm in ((1, "L"), (-1, "R")):
        last = "Body"
        for i, (m, pp, ax) in enumerate(wing()):
            o = M()
            at = V((0, sh.y * s, sh.z))
            o.merge(m if s > 0 else m.mirrored(), Matrix.Translation(at))
            piece("Wing%d%s" % (i + 1, nm), o, at + V((pp.x, pp.y * s, pp.z)), last, V((ax.x, ax.y * s, ax.z)) if ax else None)
            last = "Wing%d%s" % (i + 1, nm)
    root["tris"] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in P.values())
    return root, P


def coronet(m):
    """The royal beast's collar: a coronet round the foot of the neck, its points leaning to the head, a stone in each."""
    c, t, u, w, h = fr(27.6)
    n = 16
    band(m, c, t, h * 1.05, w * 1.05, u, 2.6, 0.75, n)
    b = t.cross(u)
    for k in range(8):
        a = (k + 0.5) / 8 * TAU
        r = u * math.cos(a) * h + b * math.sin(a) * w
        rn = r.normalized()
        tg = t.cross(rn)
        o = c + r * 1.08 + rn * 0.35
        big = 1.0 if k % 2 else 0.8
        rr = []
        for q, wd, th, lean in ((0.6, 1.55, 0.4, 0.0), (1.7, 1.1, 0.42, 0.2), (3.0, 1.75, 0.5, 0.7), (4.4, 1.15, 0.42, 1.35), (6.2, 0.1, 0.08, 2.3)):
            p = o + t * q * big + rn * lean * big
            rr.append([p + tg * wd * big, p + rn * th, p - tg * wd * big, p - rn * th])
        loft(m, rr, "gold", [0.1, 0.5, 0.9, 0.5, 0.1], [0.5, 0.5, 0.5, 0.5, 0.5], img=0)
        if k % 2:
            stud(m, c + r * 1.05 + rn * 0.72, rn, 1.05, "gem", 0.6)


# --------------------------------------------------------------------------------------------------------- the motion
def stroke(p):
    p %= 1.0
    return math.cos(math.pi * p / 0.42) if p < 0.42 else -math.cos(math.pi * (p - 0.42) / 0.58)


def bump(p):
    p %= 1.0
    return (True, math.sin(math.pi * p / 0.42)) if p < 0.42 else (False, math.sin(math.pi * (p - 0.42) / 0.58))


def E_(x=0.0, y=0.0, z=0.0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_quaternion()


def pose(P, f):
    """Every piece's rotation at frame f of the loop, and the body's rise: a pure function the game can run as it is."""
    n = BEAT * BEATS
    f = f % LOOP
    w = ss(0, 16, f) * (1.0 - ss(n - 6, n + 18, f))  # four beats, then the glide
    ph = (f / BEAT) % 1.0
    s, tw = stroke(ph), TAU * f / LOOP
    roar = ss(140, 150, f) * (1 - ss(168, 182, f))  # once a loop, on the glide
    shake = math.sin(f * 0.9) * roar
    R = {"Body": E_(1.6 * math.sin(tw - 0.4), -2.6 * w * s - 2.0 * roar, 0)}
    R["Hips"] = E_(1.0 * math.sin(tw), 4.2 * w * stroke(ph - 0.1) + 1.5 * math.sin(2 * tw), 2.2 * math.sin(tw - 0.5))
    flap = DIHEDRAL + w * (AMP * s + 3.0) + (1 - w) * 1.6 * math.sin(tw * 2)
    down, b0 = bump(ph)
    twist = w * (9.0 * b0 if down else -6.0 * b0)
    sweep = w * (4.0 * b0 if down else -3.0 * b0)
    for sg, nm in ((1, "L"), (-1, "R")):
        R["Wing1" + nm] = Quaternion((1, 0, 0), math.radians(flap * sg)) @ Quaternion((0, 1, 0), math.radians(twist)) @ Quaternion((0, 0, 1), math.radians(-sweep * sg))
        for i, (share, lag) in enumerate(((0.3, 0.0), (0.36, 0.035), (0.26, 0.075), (0.22, 0.115))):
            d, b = bump(ph - lag)
            o = -5.0 * share + w * (13.0 * share * b if d else -FOLD * share * b * b) + (1 - w) * 2.2 * share * 3 * math.sin(tw * 3 - 0.8 * i)
            ax = V(P["Wing%d%s" % (i + 2, nm)]["hinge"]).normalized()
            R["Wing%d%s" % (i + 2, nm)] = Quaternion(ax, math.radians(-o * sg))
    for q in range(4):
        R["Neck%d" % (q + 1)] = E_(0, 2.4 * w * stroke(ph - 0.1 - 0.06 * q) + 1.6 * math.sin(tw - 0.6 * q) - 4.5 * roar * (1 if q < 2 else -1.2), 2.8 * math.sin(tw - 0.5 * q))
    R["Head"] = E_(5 * math.sin(tw - 1.1) + 1.6 * shake, -6.5 * w * stroke(ph - 0.3) - 1.8 * math.sin(tw - 1.8) - 4 * roar, 6.0 * math.sin(tw - 1.8) + 1.2 * shake)
    R["Jaw"] = E_(0, 3.0 + 3.0 * (0.5 + 0.5 * math.sin(2 * tw)) + 25.0 * roar, 0)
    R["Tongue"] = E_(0, -3.0 - 9.0 * roar + 5 * math.sin(6 * tw) * (0.35 + roar), 7 * math.sin(4 * tw) * roar)
    blink = max(math.exp(-((f - c) / 2.6) ** 2) for c in (38, 104, 118))
    for sg, nm in ((1, "L"), (-1, "R")):  # the line along the eye, as head() turns it
        R["Lid" + nm] = Quaternion((math.cos(0.3), -math.sin(0.3) * sg, 0), math.radians(sg * (20 + 14 * roar - 112 * blink)))
    for sg, nm in ((1, "L"), (-1, "R")):
        R["Frill" + nm] = E_(0, 5 * math.sin(3 * tw + sg), -sg * (9 * w * stroke(ph - 0.35) - 24 * roar + 5 * math.sin(5 * tw + 1.3 * sg) + 5))
    for q in range(6):
        R["Tail%d" % (q + 1)] = E_((3 + 5 * q * 0.5) * math.sin(tw - 0.5 * q) if q > 2 else 0, 2.6 * w * math.sin(TAU * ph - 1.4 - 0.65 * q) + 1.6 * math.sin(tw - 0.7 * q), (3.4 + 1.7 * q) * math.sin(2 * tw - 0.72 * q))
    R["Tail6"] = R["Tail6"] @ E_(16 * math.sin(3 * tw - 1.0), 0, 0)
    for kind, kp in (("F", 0.0), ("H", 1.9)):
        for sg, nm in ((1, "L"), (-1, "R")):  # the legs: a slow run on the air, a pair out of step, pulled by every beat
            r = TAU * f / 64 + kp + (0 if sg > 0 else math.pi)
            k = 1.0 if kind == "H" else 0.85
            lag = stroke(ph - 0.14)
            R["Thigh" + kind + nm] = E_(sg * (3 + 3 * math.sin(r + 0.6)), k * (17 * math.sin(r) + 6 * w * lag) - 8 * roar, 0)
            R["Shin" + kind + nm] = E_(0, (-1 if kind == "F" else 1) * -k * (4 + 22 * math.sin(r - 0.95) + 6 * w * stroke(ph - 0.22)), 0)
            R["Foot" + kind + nm] = E_(0, (-1 if kind == "F" else 1) * k * (24 * math.sin(r - 1.7) + 6 * w * stroke(ph - 0.3)), 0)
            R["Toes" + kind + nm] = E_(0, (1 if kind == "F" else -1) * (12 + 20 * math.sin(r - 2.5) - 26 * roar), 0)
    return R, 2.3 * w * -stroke(ph - 0.06) + 0.8 * math.sin(tw)


def animate(root, P, frames=LOOP, step=2):
    for o in P.values():
        o.rotation_mode = "QUATERNION"
    rest, last = V(P["Body"]["rest"]), {}
    for f in range(0, frames + 1, step):
        R, z = pose(P, f)
        for nm, q in R.items():
            if nm in last and last[nm].dot(q) < 0:
                q = -q
            last[nm] = q
            P[nm].rotation_quaternion = q
            P[nm].keyframe_insert("rotation_quaternion", frame=f + 1)
        P["Body"].location = rest + V((0, 0, z))
        P["Body"].keyframe_insert("location", index=2, frame=f + 1)
    for o in P.values():
        act, curves = o.animation_data.action, []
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


def set_pose(P, f):
    R, z = pose(P, f)
    for nm, q in R.items():
        P[nm].rotation_mode = "QUATERNION"
        P[nm].rotation_quaternion = q
    P["Body"].location = V(P["Body"]["rest"]) + V((0, 0, z))


# ----------------------------------------------------------------------------------------------------------- headless
VIEWS = {  # camera, target, field of view, width, height, frame
    "hero": ((230, 175, -70), (-2, 8, 10), 50, 1600, 900, 188), "under": ((90, 60, -300), (-8, 0, 0), 48, 1400, 1000, 188), "side": ((-10, -330, -60), (-14, 0, 4), 42, 1600, 800, 45),
    "above": ((-190, 150, 170), (-6, 0, 0), 48, 1600, 900, 188), "head": ((118, 50, 14), (58, 0, 17), 30, 1400, 900, 160), "eye": ((30, 46, 10), (6, 3, 3), 20, 1400, 900, 188), "blink": ((30, 46, 10), (6, 3, 3), 20, 1400, 900, 104), "front": ((190, 0, -20), (30, 0, 8), 60, 1600, 800, 188), "chest": ((70, 62, -34), (18, 4, 0), 42, 1400, 900, 60),
    "legs": ((-4, -96, -46), (-2, 0, -6), 40, 1400, 900, 20), "tail": ((-120, 80, 20), (-76, 0, 2), 34, 1400, 800, 70), "wing": ((60, 90, 120), (0, 62, 10), 48, 1400, 1000, 188)}


def headless():
    args = sys.argv[sys.argv.index("--") + 1:]
    out = args[0]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    kit = {"__name__": "dragon_kit", "__file__": os.path.join(HERE, "dragon_kit.py"), "SHOWROOM": True}
    exec(compile(open(kit["__file__"], encoding="utf-8").read(), kit["__file__"], "exec"), kit)  # noqa: S102
    kit["_sky"](sc)
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.image_settings.color_mode = "RGB"
    paint(TEX)
    root, P = build(sc.collection)
    big = max(P.items(), key=lambda kv: sum(len(p.vertices) - 2 for p in kv[1].data.polygons))
    print("PIECES", len(P), "TRIANGLES", root["tris"], "BIGGEST", big[0], sum(len(p.vertices) - 2 for p in big[1].data.polygons), flush=True)
    print("BY PIECE", {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in P.items() if not k.endswith("R")}, flush=True)
    set_pose(P, 188)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in P.values() for v in o.data.vertices]
    print("SIZE length %.0f span %.0f height %.0f" % tuple(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)), flush=True)
    want = args[args.index("--views") + 1].split(",") if "--views" in args else list(VIEWS)
    for nm in [x for x in want if x in VIEWS]:
        loc, tgt, fov, w, h, f = VIEWS[nm]
        set_pose(P, int(args[args.index("--frame") + 1]) if "--frame" in args else f)
        if nm in ("eye", "blink"):
            bpy.context.view_layer.update()
            loc, tgt = (P["Head"].matrix_world @ V(q) for q in (loc, tgt))
        sc.camera = kit["_cam"](sc, loc, tgt, fov)
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.filepath = os.path.join(out, "king_%s.png" % nm)
        bpy.ops.render.render(write_still=True)
    if "--beat" in args:
        sc.camera = kit["_cam"](sc, (210, 120, -60), (-4, 0, 4), 52)
        sc.render.resolution_x, sc.render.resolution_y = 700, 420
        for q in range(8):
            set_pose(P, BEAT * (1 + q / 8))
            sc.render.filepath = os.path.join(out, "king_beat%d.png" % q)
            bpy.ops.render.render(write_still=True)
    if "--far" in args:
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        oc = bpy.data.collections.new("OldA")
        sc.collection.children.link(oc)
        oroot, OP = kit["build"]("A", oc)
        loc = (0, -400, -165)  # castle_layout.py's loop from the arena's middle: about 430 studs, side on, from below
        px = round(2 * math.tan(math.radians(17)) * 540 / math.tan(math.radians(35)))  # a 1080p screen's own pixels at 70 degrees
        for nm, f, dz in (("top", 33, 0), ("mid", 39, 0), ("low", 46, 0), ("rise", 55, 0), ("glide", 180, 0)):
            for who in ("new", "old"):
                (set_pose(P, f) if who == "new" else kit["set_pose"]("A", OP, f))
                root.rotation_euler = oroot.rotation_euler = (math.radians(10.0), 0, 0)
                for o in P.values():
                    o.hide_render = who != "new"
                for o in OP.values():
                    o.hide_render = who == "new"
                sc.camera = kit["_cam"](sc, loc, (0, 0, 0), 34)
                sc.render.resolution_x = sc.render.resolution_y = px
                sc.render.filepath = os.path.join(out, "far_%s_%s.png" % (who, nm))
                bpy.ops.render.render(write_still=True)
    print("DONE", out, flush=True)


if "--" in sys.argv and not globals().get("SHOWROOM") and bpy.app.background:
    headless()
