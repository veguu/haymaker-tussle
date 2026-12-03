"""Map 4 of the suite, THE MEDIEVAL MAP ("castles, and a colosseum as the arena"): THE MODELS AT THE THREE MAPS' BAR
(map4-3, 2026-12-02; the second design of that day, made again from the design up on the owner's word).

    blender -b --factory-startup -P castle.py -- <out folder> [--fast] [--dry] [--no-render] --sample

THE STORY (Arena Maps "MAP 4 IS MEDIEVAL"): tournament day at the king's castle in the sky. Light A, a clear bright day.
The layout is castle_layout.py (stand-ins, his word: "Layout is good"); this file builds the real models. First ONE
island (`--sample`: THE TILTYARD, east, in the gap between two stands at a fighter's eye level), shown beside one island
of each of the three maps at the same camera (compare_render.py) and from a fighter's eye (castle_views.py).

map4-4: THE REST OF THE MAP. This file holds the shared shapes and the approved tiltyard; it execs castle_parts.py (more shared
parts and the paints), castle_stands.py (the colosseum's four stands) and castle_isles.py (the other islands, the far ring).
`--only Name,Name` builds some (names: ALL_ISLES at the end); castle_bake.py paints everything; castle_check.py looks at a build.

THE ISLAND IN FIVE WORDS: RED KNIGHT AGAINST BLUE KNIGHT. The left half is the red camp, the right half the blue camp,
the king's gallery between them, and the two knights meet at the tilt right in front of the king. That one idea decides
every colour: red on the left, blue on the right, gold only for the king and for trim, white canvas and honey stone as
the calm two thirds.

WHAT A FIGHTER SEES OF IT (castle_views.py, measured on the first design): the island is 645 studs out with its top at
the camera's own height, so it is an ELEVATION about 550 pixels wide on a 1080p screen, under haze that takes about half its
colour (judged from the game's pictures of the three maps, not measured). A person is 8 pixels; nothing lying on the ground shows. So:
  - THE SILHOUETTE comes first: one peak (the king's canopy and its standard), stepping down through the camps' tents to
    dark oaks, a roofed turret on one corner and a low battlemented bastion on the other (never a mirror image);
  - THE WALL FACE under the lawn is the biggest surface that faces the arena, so the colour hangs THERE too: three long
    banners down the rampart;
  - values before hues: light canvas against dark oaks, and the gallery's inside is a pale cloth, never a dark hole;
  - every layer stands higher than the one before it (front lawn, the lists on a terrace, the gallery, the bank).

THE ISLAND BODY IS MAP 4's OWN (Map 1 turf over soil and boulders, Map 2 courses of cut blocks with ivy, Map 3 a snow
cornice with icicles): the islands are the old castle's FOUNDATIONS. Turf rolls over the lip onto a rampart of honey
stone carried on corbels, with buttresses running down into tall crags, toothed where the wall meets the rock and fallen
in places. What is behind the island and never seen from the arena gets a plain wall (the layout's rule).

Map 1's methods: everything PAINTED in the bake (art_paint.py's painter), chunky shapes, bands at the joins, nothing
hair-thin that matters, every piece held by something.
"""
import math
import os
import random
import sys

_d = os.path.dirname(os.path.abspath(__file__))
# the suite's CIRCLE of 180 and spawns almost at the edge (0.9), patched into base.py exactly as Maps 1 to 3 do
RADIUS = 180.0
_p = os.path.join(_d, "base.py")
_src = open(_p, encoding="utf-8").read()
for _old, _new in (("A, B = 213.0, 176.0", "A, B = %r, %r" % (RADIUS, RADIUS)), ("SPAWN_SHARE = 0.65", "SPAWN_SHARE = 0.9")):
    assert _src.count(_old) == 1, "base.py changed: update castle.py's patch of " + _old
    _src = _src.replace(_old, _new)
exec(compile(_src, _p, "exec"))  # noqa: S102
assert A == RADIUS and B == RADIUS, "the circle did not take"
for _f in ("sketch_kit.py", "art_paint.py"):
    _p = os.path.join(_d, _f)
    exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))  # noqa: S102

NAME = "Castle"
SAMPLE = "--sample" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
PX.update({"Wall": 1024})  # the rampart carries painted joints; every other mesh keeps the suite's sizes

# WHERE THE LIFE WILL SIT (as harbour.py): Blender world frames, recorded without drawing from any rng
LIFE_AT = DATA.setdefault("life", {})


def _j(v):
    if isinstance(v, Matrix):
        return [[round(c, 4) for c in r] for r in v]
    if isinstance(v, Vector):
        return [round(c, 3) for c in v]
    if isinstance(v, (list, tuple)):
        return [_j(x) for x in v]
    return v


def life(kind, **kw):
    LIFE_AT.setdefault(kind, []).append({k: _j(v) for k, v in kw.items()})


# THE CASTLE'S PALETTE (base, lit, shade), sRGB in. A clear warm sun: shades lean violet-brown, never grey.
PAL.update(
    {
        "leaf_turf": (srgb(106, 148, 74), srgb(152, 186, 98), srgb(66, 102, 62)),  # an old lawn
        "stone_honey": (srgb(214, 188, 142), srgb(246, 226, 184), srgb(144, 116, 100)),  # the castle's and colosseum's stone
        "stone_crag": (srgb(148, 128, 112), srgb(192, 170, 148), srgb(90, 74, 78)),
        "stone_deep": (srgb(108, 92, 90), srgb(144, 126, 120), srgb(62, 52, 62)),
        "stone_tile": (srgb(186, 90, 62), srgb(222, 132, 96), srgb(112, 50, 50)),  # terracotta, a step calmer than the cloth's red
        "bark_timber": (srgb(150, 106, 68), srgb(192, 146, 100), srgb(90, 60, 48)),
        "bark_dark": (srgb(88, 62, 50), srgb(126, 92, 72), srgb(50, 36, 36)),
        "leaf_oak": (srgb(62, 104, 58), srgb(100, 140, 76), srgb(36, 68, 48)),
        "leaf_oaksun": (srgb(98, 138, 64), srgb(142, 174, 90), srgb(58, 92, 52)),
        "leaf_ivy": (srgb(64, 98, 58), srgb(98, 132, 76), srgb(38, 62, 46)),
        "sand_lists": (srgb(224, 198, 148), srgb(244, 224, 180), srgb(168, 138, 106)),
        "cloth_red": (srgb(196, 44, 42), srgb(232, 94, 78), srgb(124, 24, 42)),
        "cloth_blue": (srgb(44, 84, 168), srgb(92, 134, 210), srgb(28, 46, 106)),
        "cloth_gold": (srgb(238, 186, 62), srgb(252, 220, 124), srgb(176, 120, 44)),
        "cloth_white": (srgb(244, 238, 224), srgb(255, 252, 244), srgb(180, 170, 180)),
        "cloth_shadow": (srgb(60, 46, 50), srgb(86, 68, 68), srgb(38, 28, 34)),  # openings: inside a tent, under a canopy
        "metal_steel": (srgb(164, 172, 186), srgb(220, 226, 236), srgb(94, 100, 120)),
        "skin_face": (srgb(226, 174, 134), srgb(246, 204, 168), srgb(164, 114, 94)),
        "hide_bay": (srgb(126, 76, 50), srgb(168, 112, 76), srgb(72, 42, 36)),
    }
)
REG = [""]  # the island being built: every piece of it goes into that island's meshes
WALL_KEYS, ROOF_KEYS = set(), set()  # castle_parts.py names the other islands' stones and roofs


# THE MOVING PIECES (map4-5, 2026-12-02; the owner: "can make the stuff on the castles animate, like the flag, and everything else
# aswell"). While a piece is put inside `with moving(kind, frame, ...)`, put() remembers where its vertices are; a --dry build then
# finds the same faces in the finished meshes (movers_out() at the end, by place) and writes movers.json: castle_life.py cuts those faces out of
# the PAINTED meshes and animates them. No geometry changes, no rng is drawn, nothing is baked again.
MOVERS, MOV = [], []


class moving:
    def __init__(self, kind, m=Matrix(), **kw):
        self.r = dict(kind=kind, region=REG[0], m=[[round(v, 5) for v in row] for row in m], parts=[], **kw)

    def __enter__(self):
        MOV.append(self.r)
        return self.r

    def __exit__(self, *a):
        MOV.pop()
        if self.r["parts"]:
            MOVERS.append(self.r)


def _mark(el, key, pts):
    MOV[-1]["parts"].append(("Map_%s_%s_%s_%s" % (NAME, el, mat_name(key), REG[0]), pts))


FOLD = {}  # (island, colour) -> the colour it is drawn in there instead (castle_parts.py: no mesh for a handful of triangles)


def element_of(key):
    """Which of an island's mesh families a colour goes to."""
    return ("Cloth" if key.startswith("cloth") else "Roof" if key in ROOF_KEYS or (key == "stone_tile" and REG[0] != "Tiltyard") else
            "Seat" if key == "stone_seat" else "Wall" if key in WALL_KEYS or key in ("stone_honey", "stone_tile") else
            "Trees" if key.startswith("leaf_oak") else "Island" if key.startswith(("leaf", "stone")) else "Yard")


def put(key, b, m=Matrix()):
    """ONE MESH A COLOUR AN ISLAND: the element comes from the colour (cloth, rampart, island body, trees, the rest),
    so a tent, a banner and a knight's caparison of one red are one mesh. Fewer meshes = fewer draw calls on a phone."""
    key = FOLD.get((REG[0], key), key)
    el = element_of(key)
    if MOV:
        _mark(el, key, [tuple(m @ v.co) for v in b.verts])
    place(el, key, b, m, REG[0])


# --- shapes ---------------------------------------------------------------------------------------------------------
def cone(r, h, seg=7, r2=0.0):
    """A cone (or a tapered post) standing on z = 0."""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2, depth=h, matrix=T(0, 0, h / 2))
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def prism(poly, y0, y1):
    """A flat shape drawn in the xz plane, from y0 (the front) back to y1: cloth with a thickness, shown from both sides."""
    b = bmesh.new()
    f = [b.verts.new((x, y0, z)) for x, z in poly]
    k = [b.verts.new((x, y1, z)) for x, z in poly]
    n = len(poly)
    b.faces.new(f)
    b.faces.new(list(reversed(k)))
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((f[i], k[i], k[j], f[j]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def ribbon(profile, x0, x1, th=0.8):
    """A strip of cloth `th` thick running along a (y, z) profile, from x0 to x1 (an awning's stripe)."""
    poly = list(profile) + [(y, z - th) for y, z in reversed(profile)]
    b = prism(poly, -x1, -x0)
    bmesh.ops.transform(b, matrix=Rz(math.pi / 2), verts=b.verts[:])
    return b


def sheet(bm, rings):
    """Triangles between successive closed rings (inner to outer, or down a side): one winding, normals outward."""
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r1[i], r1[j]))
            bm.faces.new((r0[i], r1[j], r0[j]))


def gem(r):
    """A finial: a little faceted ball (24 triangles)."""
    return ring_prism([(r * 0.2, 0.0), (r, r), (r * 0.2, r * 2)], 6)


# --- the island body: the old castle's foundations ----------------------------------------------------------------
ISL = {}  # name -> Isle


def H(x, z):  # noqa: F811  (sketch_kit's H reads its flat registry; ours follows each island's own ground)
    best = min(ISL.values(), key=lambda i: ((x - i.cx) / i.rx) ** 2 + ((z - i.cz) / i.rz) ** 2)
    return best.surf(*best.local(x, z))


class Isle:
    """One island in its own frame: local -y faces the arena (the front), u across (+u is the RIGHT as a fighter sees
    it), v front-to-back. `bank(u, v)` is the extra height of its ground (it fades out before the edge)."""

    def __init__(self, name, cx, cz, rx, rz, top, depth, rng, bank=None):
        self.name, self.cx, self.cz, self.rx, self.rz, self.top, self.depth, self.rng = name, cx, cz, rx, rz, top, depth, rng
        self.bank = bank
        self.yaw = facing(cx, cz, 0.0, 0.0)
        self.M = at(cx, cz, 0.0, self.yaw)
        self.Mi = self.M.inverted()
        s = sum(map(ord, name))
        self.shape = lambda a: 1.0 + 0.045 * math.sin(3 * a + s) + 0.03 * math.sin(5 * a + s * 0.7) + 0.015 * math.sin(9 * a + s * 1.3)
        isle(name, cx, cz, rx, rz, top, flat=(cx, cz, max(rx, rz) * 2.2, top))["yaw"] = self.yaw
        ISL[name] = self
        REG[0] = name
        DATA.setdefault("isles", {})[name] = {"cx": cx, "cz": cz, "rx": rx, "rz": rz, "top": top, "M": _j(self.M),
                                             "lip": [_j(self.pt(*self.edge_at(i / 32 * math.tau), top + 0.4)) for i in range(32)]}

    def local(self, x, z):
        p = self.Mi @ W(x, z, 0.0)
        return p.x, p.y

    def pt(self, u, v, h):
        return self.M @ Vector((u, v, h))

    def f(self, u, v):
        a = math.atan2(v / self.rz, u / self.rx)
        return math.hypot(u / self.rx, v / self.rz) / self.shape(a)

    def surf(self, u, v):
        f = min(1.0, self.f(u, v))
        h = self.top + 0.8 * (1.0 - f)
        if self.bank:
            h += self.bank(u, v) * sstep(0.99, 0.86, f)
        return h

    def edge_at(self, t, f=1.0):
        return math.cos(t) * self.rx * f * self.shape(t), math.sin(t) * self.rz * f * self.shape(t)

    def on(self, u, v, yaw=0.0, lift=0.0):
        """A frame standing on the ground at (u, v), its front (-y) toward the arena when yaw = 0."""
        return self.M @ T(u, v, self.surf(u, v) + lift) @ Rz(yaw)

    def rim(self, t):
        """A frame on the outline at angle t, at height 0: local x along the rim, local -y pointing OUT."""
        p = Vector((*self.edge_at(t), 0.0))
        q = Vector((*self.edge_at(t + 0.004), 0.0)) - Vector((*self.edge_at(t - 0.004), 0.0))
        return self.M @ T(p.x, p.y, 0.0) @ Rz(math.atan2(q.y, q.x))

    def stations(self, step):
        """Rim frames every `step` studs (near enough) round the outline: [(frame, t)]."""
        nn = 720
        pts = [Vector((*self.edge_at(i / nn * math.tau), 0.0)) for i in range(nn + 1)]
        run_ = [0.0]
        for a, b in zip(pts, pts[1:]):
            run_.append(run_[-1] + (b - a).length)
        cnt = max(3, round(run_[-1] / step))
        out, idx = [], 0
        for k in range(cnt):
            s = k * run_[-1] / cnt
            while run_[idx + 1] < s:
                idx += 1
            t = (idx + (s - run_[idx]) / max(1e-6, run_[idx + 1] - run_[idx])) / nn * math.tau
            out.append((self.rim(t), t))
        return out


FRONT = -math.pi / 2  # the arena's side of every island, as an outline angle; FRONT + a is `a` round to the right


def arc(t, a):
    """How far angle t is from angle a (radians, 0 to pi)."""
    return abs((t - a + math.pi) % math.tau - math.pi)


def crag(w, d, h, rng, n=7):
    """One tall crag: an uneven many-sided column, broken off at a slant on top, widest below its middle, running to a
    wedge at its foot. Flat upright faces, so a row of them reads as one split cliff and not as hanging boulders."""
    b = bmesh.new()
    a0 = [(k + rng.uniform(-0.3, 0.3)) / n * math.tau for k in range(n)]
    wob = [rng.uniform(0.82, 1.14) for _ in range(n)]
    sx, sy = rng.uniform(-0.28, 0.28), rng.uniform(-0.28, 0.28)  # the slant of the broken top
    dx, dy = rng.uniform(-0.12, 0.12) * w, rng.uniform(-0.12, 0.12) * d  # where the foot runs to
    rings = []
    for q, f in ((0.0, 0.16), (0.24, 0.66), (0.5, 1.0), (0.8, 0.94), (1.0, 0.7)):
        ring = []
        for k in range(n):
            c, t = math.cos(a0[k]), math.sin(a0[k])
            g = f * wob[k] * rng.uniform(0.95, 1.05)
            z = q * h + (c * sx + t * sy) * w * (0.9 if q == 1.0 else 0.35 if q == 0.8 else 0.0) + (rng.uniform(-0.04, 0.04) * h if 0 < q < 1 else 0)
            ring.append(b.verts.new((c * g * w / 2 + dx * (1 - q), t * g * d / 2 + dy * (1 - q), z)))
        rings.append(ring)
    b.faces.new(list(reversed(rings[0])))
    b.faces.new(rings[-1])
    for lo, hi in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            b.faces.new((lo[k], lo[j], hi[j]))
            b.faces.new((lo[k], hi[j], hi[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def castle_isle(I, breaks=(), drapes=(), battlements=()):
    """Turf rolling over a lip; a rampart of honey stone under it, its top course carried out on corbels, its foot
    toothed into tall crags; buttresses; `breaks` = [(angle, half-width)] where the wall has fallen and ivy grows;
    `drapes` = [(angle, house)] long banners hung down the wall's face; `battlements` = [(angle, half-width)] where a
    parapet with merlons still stands on the lip. Behind the island (never seen from the arena) the wall is plain."""
    rng, top, n = I.rng, I.top, 72
    fallen = lambda t: min([arc(t, a) / w for a, w in breaks] or [9.0])  # noqa: E731  (under 1 = inside a break)
    seen = lambda t: arc(t, FRONT) < 1.95  # noqa: E731
    bm = bmesh.new()

    def sring(f, dh=0.0, wob=0.0, seed=0):
        out = []
        for i in range(n):
            t = i / n * math.tau
            h = I.surf(*I.edge_at(t, min(f, 1.0))) + dh
            out.append(bm.verts.new(I.pt(*I.edge_at(t, f), h + wob * math.sin(i * 1.7 + seed))))
        return out

    centre = bm.verts.new(I.pt(0, 0, I.surf(0, 0)))
    rings = [sring(f) for f in (0.12, 0.24, 0.36, 0.46, 0.54, 0.62, 0.72, 0.82, 0.91, 0.965)]
    for i in range(n):
        bm.faces.new((centre, rings[0][i], rings[0][(i + 1) % n]))
    for f, dh, wob, seed in ((1.0, -0.5, 0.2, 2), (1.02, -2.0, 0.5, 3), (1.018, -4.0, 0.9, 4), (1.0, -5.2, 0.6, 5)):
        rings.append(sring(f, dh, wob, seed))
    sheet(bm, rings)
    put("leaf_turf", bm)

    step = 15.5
    for m, t in I.stations(step):
        k = fallen(t)
        if k < 1.0:
            continue
        foot = top - (rng.choice((42.0, 47.0, 47.0, 53.0, 60.0)) if seen(t) else 34.0)
        if k < 1.5:  # the wall steps down toward a break
            foot = top - 24.0 - rng.uniform(0.0, 7.0)
        put("stone_honey", bbox((step + 0.9, 10.0, 5.2), 0.0), m @ T(0, 2.6, top - 9.8))  # the top course, oversailing
        put("stone_honey", bbox((step + 0.7, 11.0, top - 8.0 - foot), 0.0), m @ T(0, 11.2, foot))  # the wall
        if seen(t):  # a corbel under every joint of the top course
            put("stone_honey", bbox((7.4, 8.4, 5.4), 0.0), m @ T(0, 3.0, top - 15.2))
            put("stone_honey", bbox((5.2, 6.0, 5.0), 0.0), m @ T(0, 4.0, top - 20.2))
        if min([arc(t, a) / w for a, w in battlements] or [9.0]) < 1.0:  # the parapet that still stands
            put("stone_honey", bbox((step + 0.7, 3.6, 9.6), 0.0), m @ T(0, 2.2, top - 5.0))
            put("stone_honey", bbox((step * 0.5, 4.0, 5.2), 0.0), m @ T(0, 2.2, top + 4.6))
    for m, t in I.stations(62.0):  # buttresses: battered piers with a weathering, running down into the rock
        if fallen(t) < 1.3 or not seen(t) or any(arc(t, a) < 0.07 for a, _h in drapes):
            continue
        hgt = rng.uniform(56.0, 70.0)
        put("stone_honey", bbox((12.0, 18.0, hgt), 0.0, (0.84, 0.72)), m @ T(0, 7.0, top - 14.0 - hgt))
        put("stone_honey", bbox((13.0, 13.0, 3.0), 0.0), m @ T(0, 5.4, top - 34.0))
    for t, (field, dev, kind) in drapes:  # THE COLOUR ON THE WALL: a long two-tailed banner hung from the top course
        m = I.rim(t)
        w, drop, zt = 16.0, 38.0, top - 4.2
        with moving("hang", m @ T(0, -2.9, zt), drop=drop, w=w, free=0):
            put(field, prism([(-w / 2, zt - drop), (0, zt - drop + 7.0), (w / 2, zt - drop), (w / 2, zt), (-w / 2, zt)], -3.4, -2.3), m)
            put(dev, charge(kind, w * 0.8, drop * 0.4, -3.9, -3.3), m @ T(0, 0, zt - drop * 0.6))
            put(dev, bbox((w, 1.0, 2.0), 0.0), m @ T(0, -3.2, zt - 4.6))
        put("cloth_gold", bbox((w + 3.0, 1.8, 1.6), 0.0), m @ T(0, -3.0, zt - 0.5))
        life("drape", m=m, w=w, drop=drop, top=zt)
    for a, w in breaks:  # where it fell: blocks still lying in the bank, ivy over the wound
        for q in range(7):
            u, v = I.edge_at(a + rng.uniform(-w, w), 0.985)
            put("stone_honey", bbox((rng.uniform(6, 10), rng.uniform(5, 7), rng.uniform(4, 6.5)), 0.0, (0.92, 0.9)),
                I.M @ T(u, v, top - rng.uniform(10.0, 24.0)) @ Rz(rng.uniform(0, 6.28)) @ Rx(rng.uniform(-0.3, 0.3)))
        for t0 in (a - w * 0.9, a, a + w * 0.9):
            for q in range(rng.randint(2, 3)):
                u, v = I.edge_at(t0 + q * 0.035, 1.022)
                for j in range(rng.randint(2, 4)):  # each mass a little smaller and lower: it hangs and tapers
                    lb = lump((5.6 - j * 1.0) * rng.uniform(0.9, 1.1), rng, squash=1.0, jitter=0.24, subdiv=1, flat_bottom=0.6)
                    put("leaf_ivy", lb, I.M @ T(u + rng.uniform(-1.2, 1.2), v, top - 5.0 - j * 4.8 + rng.uniform(-1.6, 1.0))
                        @ Rz(math.atan2(v, u) + rng.uniform(-0.2, 0.2)) @ Matrix.Diagonal((0.42, 1.0, 0.95, 1.0)))

    # the crags: TALL faceted stones in three bands stepping in to a keel (the cliff a castle stands on)
    size = min(I.rx, I.rz)
    base_h = top - 22.0
    for frac, head, sz, tall, lap, key in ((0.9, 34.0, 0.175, 2.7, 0.68, "stone_crag"), (0.74, 56.0, 0.215, 2.6, 0.76, "stone_crag"), (0.5, 92.0, 0.27, 2.4, 0.88, "stone_deep")):
        cnt = max(5, int(math.pi * (I.rx + I.rz) * frac / (size * sz * 1.25 * lap)))
        for k in range(cnt):
            a = (k + rng.uniform(-0.25, 0.25)) / cnt * math.tau
            ok = I.shape(a) * frac * rng.uniform(0.97, 1.03)
            big = rng.uniform(0.72, 1.28)
            hgt = size * sz * big * tall * 1.15
            f0 = top - head * I.depth / 150.0 - hgt - rng.uniform(0.0, 20.0)
            if head < 40.0 and any(arc(a, t) < 0.16 for t, _h in drapes):  # leave the rampart's banners in the clear
                f0 -= 22.0
            elif head < 40.0 and any(arc(a, b) < w * 1.1 for b, w in breaks):  # where the wall fell, the rock itself stands in the gap
                f0 += 25.0
            put(key, crag(size * sz * big * 1.35, size * sz * big * 1.2, hgt, rng), I.M @ T(math.cos(a) * I.rx * ok, math.sin(a) * I.rz * ok, f0) @ Rz(a) @ Ry(rng.uniform(0.0, 0.1)) @ Rz(rng.uniform(0, 6.28)))
    for f2, d2 in ((0.5, 0.72), (0.26, 1.05)):
        cb = chunk((I.rx * f2 * 1.5, I.rz * f2 * 1.5, I.depth * 0.7), rng, cuts=13, bevel=0.0)
        put("stone_deep", cb, I.M @ T(0, 0, base_h - I.depth * d2) @ Rz(rng.uniform(0, 6.28)))
    core = bmesh.new()  # hidden fill, so no gap between the stones shows sky through the island
    loops = []
    for fr_, hh in ((0.955, top - 4.4), (0.9, base_h - 8.0), (0.66, base_h - I.depth * 0.34), (0.32, base_h - I.depth * 0.8)):
        loops.append([core.verts.new(I.pt(*I.edge_at(i / 24 * math.tau, fr_), hh)) for i in range(24)])
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    sheet(core, loops)
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    put("stone_crag", core)


def turret(I, t, flag, r=10.5, up=31.0):
    """A round turret hanging off the rim: a corbelled foot, a body with slits, a tiled cone, a gold finial, a pennon."""
    u, v = I.edge_at(t, 1.0)
    m = I.M @ T(u, v, I.top)
    n = 12
    put("stone_honey", ring_prism([(1.6, -58.0), (r * 0.42, -47.0), (r * 0.5, -39.0), (r * 0.74, -31.0), (r * 0.8, -25.0), (r, -20.0), (r, up)], n), m)
    put("stone_honey", ring_prism([(r * 1.06, up - 1.0), (r * 1.2, up + 2.0), (r * 1.2, up + 5.0)], n), m)
    for zb in (-19.0, 7.0):  # string courses
        put("stone_honey", ring_prism([(r * 1.07, zb), (r * 1.07, zb + 2.2)], n), m)
    rf = r * 1.42
    put("stone_tile", ring_prism([(rf * 0.96, up + 4.6), (rf, up + 5.6), (rf * 0.5, up + 25.0), (0.7, up + 48.0)], n), m)
    put("cloth_gold", gem(2.0), m @ T(0, 0, up + 46.4))
    out = math.atan2(v, u)
    for a in (out, out - 1.0, out + 1.0):  # slits: a dark opening
        put("cloth_shadow", bbox((2.6, 1.4, 9.0), 0.0), m @ Rz(a + math.pi / 2) @ T(0, -r * 0.975, 14.0))
    pennon(m @ T(0, 0, up + 49.0), 15.0, flag, size=1.7)


def bastion(I, t, house, r=16.5, up=11.0):
    """A low round bastion off the rim, battlemented, the king's standard on a tall mast in its middle."""
    u, v = I.edge_at(t, 1.0)
    m = I.M @ T(u, v, I.top)
    n = 14
    put("stone_honey", ring_prism([(2.0, -64.0), (r * 0.5, -51.0), (r * 0.62, -41.0), (r * 0.86, -31.0), (r, -22.0), (r, up)], n), m)
    put("stone_honey", ring_prism([(r * 1.05, up - 1.0), (r * 1.15, up + 1.6), (r * 1.15, up + 4.4)], n), m)
    put("stone_honey", ring_prism([(r * 1.05, -21.0), (r * 1.05, -18.6)], n), m)
    for k in range(8):
        put("stone_honey", bbox((6.2, 3.4, 5.4), 0.0), m @ Rz((k + 0.5) / 8 * math.tau) @ T(0, -r * 1.02, up + 4.2))
    field, dev, kind = house
    h = 54.0
    put("bark_dark", cone(1.5, h, 8, r2=0.9), m @ T(0, 0, up))
    put("cloth_gold", gem(2.3), m @ T(0, 0, up + h - 0.6))
    fl = m @ T(0, 0, up + h - 20.0)
    with moving("standard", fl, L=28.0, z0=0.0, z1=18.0):
        put(field, prism([(0, 0), (28, 2.4), (28, 16.4), (0, 18.0)], -0.3, 0.3), fl)
        put(dev, charge(kind, 13.0, 11.0, -0.6, 0.6), fl @ T(12.0, 0, 3.4))
    life("standard", m=fl, reg=REG[0])


# --- cloth: pennons, hung banners, shields, tents -------------------------------------------------------------------
def pennon(m, h, key, size=1.0):
    """A pole `h` tall from the frame's origin with a swallowtail pennon at its top, flying along +x (one wind)."""
    put("bark_dark", cone(0.5 * size, h, 6, r2=0.4 * size), m)
    k = 6.4 * size
    with moving("flag", m, L=1.12 * k, z0=h - 0.62 * k, z1=h):
        put(key, prism([(0, h - 0.62 * k), (1.05 * k, h - 0.52 * k), (0.72 * k, h - 0.3 * k), (1.12 * k, h - 0.06 * k), (0, h)], -0.22, 0.22), m)
    life("pennon", m=m, h=h, k=k, key=key, reg=REG[0])


# heraldry: plain old charges, drawn as flat shapes in a box (-1..1 across, 0..1 up); nothing copied from a real coat
CHARGE = {
    "chevron": [(-1, 0.18), (0, 0.6), (1, 0.18), (1, 0.46), (0, 0.88), (-1, 0.46)],
    "cross": [(-0.26, 0.04), (0.26, 0.04), (0.26, 0.42), (0.95, 0.42), (0.95, 0.7), (0.26, 0.7), (0.26, 1.0), (-0.26, 1.0), (-0.26, 0.7), (-0.95, 0.7), (-0.95, 0.42), (-0.26, 0.42)],
    "bend": [(-1, 0.78), (-1, 0.48), (0.62, 0.02), (1, 0.02), (1, 0.24), (-0.6, 1.0), (-1, 1.0)],
    "sun": [(math.cos(k / 16 * math.tau) * (0.78 if k % 2 == 0 else 0.5), 0.55 + math.sin(k / 16 * math.tau) * (0.4 if k % 2 == 0 else 0.26)) for k in range(16)],
    "tower": [(-0.5, 0.1), (0.5, 0.1), (0.5, 0.62), (0.68, 0.62), (0.68, 0.92), (0.36, 0.92), (0.36, 0.78), (0.15, 0.78), (0.15, 0.92), (-0.15, 0.92), (-0.15, 0.78), (-0.36, 0.78), (-0.36, 0.92), (-0.68, 0.92), (-0.68, 0.62), (-0.5, 0.62)],
}
# (field, charge's colour, charge): the red camp's two houses, the blue camp's two, the king's
RED, RED2 = ("cloth_red", "cloth_gold", "chevron"), ("cloth_white", "cloth_red", "bend")
BLUE, BLUE2 = ("cloth_blue", "cloth_white", "cross"), ("cloth_white", "cloth_blue", "sun")
KING = ("cloth_gold", "cloth_red", "tower")


def charge(name, w, h, y0, y1):
    return prism([(x * w / 2, z * h) for x, z in CHARGE[name]], y0, y1)


def hung_banner(m, h, house, w=13.0, drop=32.0):
    """A tall pole with a crossbar and a long two-tailed banner hanging from it, its charge toward the arena."""
    field, dev, kind = house
    put("bark_dark", cone(1.05, h, 8, r2=0.75), m)
    put("cloth_gold", gem(1.7), m @ T(0, 0, h - 0.5))
    put("bark_dark", bbox((w + 3.0, 1.1, 1.1), 0.0), m @ T(0, -1.2, h - 4.0))
    zt = h - 4.2
    with moving("hang", m @ T(0, -1.4, zt), drop=drop, w=w, free=1):
        put(field, prism([(-w / 2, zt - drop), (0, zt - drop * 0.8), (w / 2, zt - drop), (w / 2, zt), (-w / 2, zt)], -1.75, -1.15), m)
        put(dev, charge(kind, w * 0.8, drop * 0.42, -2.1, -1.7), m @ T(0, 0, zt - drop * 0.62))
        put(dev, bbox((w, 0.5, 1.8), 0.0), m @ T(0, -1.8, zt - 3.4))
    life("banner", m=m, h=h, w=w, drop=drop, reg=REG[0])


def shield(m, house, s=1.0):
    """A heater shield hanging with its face to -y, its top at the frame's origin."""
    field, dev, kind = house
    out = [(0, -9.6), (2.6, -7.4), (3.9, -4.4), (4.0, 0), (-4.0, 0), (-3.9, -4.4), (-2.6, -7.4)]
    put(field, prism([(x * s, z * s) for x, z in out], -0.8 * s, 0.1), m)
    put(dev, charge(kind, 5.6 * s, 5.4 * s, -1.1 * s, -0.75 * s), m @ T(0, 0, -6.4 * s))


def tent(m, r, hw, hr, col, n=12, half=0.0, stripes=False, flag=None):
    """A pavilion of WHITE canvas with ONE colour: the roof's panels alternate `col` and white and sweep up to a peak;
    the wall is white under a band of `col` (or striped all the way down); a scalloped gold valance; a pointed doorway
    toward -y, dark inside; guy ropes to pegs; a gold finial and a pennon. `half` > 0 stretches it along x into a
    marquee with two peaks and a ridge."""
    plan = [(math.cos((k + 0.5) / n * math.tau), math.sin((k + 0.5) / n * math.tau)) for k in range(n)]
    plan = [(c, s, math.copysign(half, c) if half else 0.0) for c, s in plan]
    if half:  # the straight sides: more panels between the two half rounds
        ks = max(2, round(2 * half / (math.tau * r / n)))
        new = []
        for k, (c, s, q) in enumerate(plan):
            new.append((c, s, q))
            c2, s2, q2 = plan[(k + 1) % n]
            if q2 != q:
                new += [(c + (c2 - c) * j / ks, s + (s2 - s) * j / ks, q + (q2 - q) * j / ks) for j in range(1, ks)]
        plan = new
    cnt = len(plan)

    def P_(k, rr, z):
        c, s, q = plan[k % cnt]
        return Vector((q + c * rr, s * rr, z))

    mid = lambda k: (P_(k, r, 0) + P_(k + 1, r, 0)) / 2  # noqa: E731
    front = min(range(cnt), key=lambda k: mid(k).y + abs(mid(k).x) * 0.05)
    roof = ((r * 1.14, hw - 1.5), (r * 0.62, hw + hr * 0.3), (r * 0.26, hw + hr * 0.68), (0.6, hw + hr))
    zb = hw * 0.68  # where the wall's band begins
    quads = {col: [], "cloth_white": [], "cloth_shadow": []}
    for k in range(cnt):
        key = col if k % 2 == 0 else "cloth_white"
        for (r0, z0), (r1, z1) in zip(roof, roof[1:]):
            quads[key].append((P_(k, r0, z0), P_(k + 1, r0, z0), P_(k + 1, r1, z1), P_(k, r1, z1)))
        if k == front:  # the doorway: dark, set back, under a pointed arch of canvas
            a, b = P_(k, r * 0.93, 0), P_(k + 1, r * 0.93, 0)
            quads["cloth_shadow"].append((a + Vector((0, 0, -1)), b + Vector((0, 0, -1)), b + Vector((0, 0, hw)), a + Vector((0, 0, hw))))
            a, b = P_(k, r, 0), P_(k + 1, r, 0)
            top = a.lerp(b, 0.5) + Vector((0, 0, hw * 0.96))
            for p, o in ((a, b), (b, a)):
                tri = (p + Vector((0, 0, -1)), p.lerp(o, 0.16) + Vector((0, 0, -1)), p.lerp(o, 0.2) + Vector((0, 0, hw * 0.5)), top, p + Vector((0, 0, hw * 0.96)))
                quads["cloth_white"].append(tri if p is a else tuple(reversed(tri)))
            continue
        wkey = key if stripes else "cloth_white"
        quads[wkey].append((P_(k, r, -1.0), P_(k + 1, r, -1.0), P_(k + 1, r * 0.975, zb), P_(k, r * 0.975, zb)))
        quads[key if stripes else col].append((P_(k, r * 0.975, zb), P_(k + 1, r * 0.975, zb), P_(k + 1, r * 0.96, hw), P_(k, r * 0.96, hw)))
    for key, faces in quads.items():
        if not faces:
            continue
        bm = bmesh.new()
        for f in faces:
            bm.faces.new([bm.verts.new(p) for p in f])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
        put(key, bm, m)
    under = bmesh.new()  # the roof's underside, so nothing shows through from below
    under.faces.new(list(reversed([under.verts.new(P_(k, r * 1.13, hw - 1.4)) for k in range(cnt)])))
    put("cloth_shadow", under, m)
    tr = bmesh.new()  # the valance: one gold tongue a panel, two-sided
    for k in range(cnt):
        p0, p1 = P_(k, r * 1.15, hw - 0.9), P_(k + 1, r * 1.15, hw - 0.9)
        dn = Vector((0, 0, -0.14 * r - 1.2))
        pts = [p0, p0 + dn * 0.55, p0.lerp(p1, 0.5) + dn, p1 + dn * 0.55, p1]
        tr.faces.new([tr.verts.new(p) for p in pts])
        tr.faces.new([tr.verts.new(p * 0.985 + Vector((plan[k][2] * 0.015, 0, p.z * 0.015))) for p in reversed(pts)])
    put("cloth_gold", tr, m)
    for k in range(0, cnt, max(1, cnt // 5)):  # guy ropes to their pegs
        if abs(k - front) < 2:
            continue
        a, b = P_(k, r * 1.13, hw - 1.3), P_(k, r * 1.6, -0.4)
        put("cloth_white", rod(a, b, 0.3, 4), m)
        put("bark_dark", bbox((0.9, 0.9, 2.6), 0.0), m @ T(b.x, b.y, -1.2))
    for q in ((-half, half) if half else (0.0,)):
        put("cloth_gold", gem(1.9), m @ T(q, 0, hw + hr - 0.4))
        pennon(m @ T(q, 0, hw + hr + 2.6), 11.0 + r * 0.25, flag or col, size=0.9 + r * 0.025)
    if half:
        put("cloth_gold", rod(Vector((-half, 0, hw + hr)), Vector((half, 0, hw + hr)), 0.7, 5), m)
    life("tent", m=m, r=r, h=hw + hr, reg=REG[0])


def canopy(m, hx, hy, rise, a, b, per=3):
    """A square pavilion roof (the king's): panels alternating `a` and `b` sweeping up to a point, a tongue valance."""
    cs = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
    pts = [(p0[0] + (p1[0] - p0[0]) * j / per, p0[1] + (p1[1] - p0[1]) * j / per) for p0, p1 in zip(cs, cs[1:] + cs[:1]) for j in range(per)]
    cnt = len(pts)
    prof = ((1.0, 0.0), (0.56, 0.3), (0.24, 0.68), (0.03, 1.0))
    for key, par in ((a, 0), (b, 1)):
        bm = bmesh.new()
        for k in range(par, cnt, 2):
            (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % cnt]
            for (s0, z0), (s1, z1) in zip(prof, prof[1:]):
                bm.faces.new([bm.verts.new(p) for p in ((x0 * s0, y0 * s0, z0 * rise), (x1 * s0, y1 * s0, z0 * rise), (x1 * s1, y1 * s1, z1 * rise), (x0 * s1, y0 * s1, z1 * rise))])
            p0, p1 = Vector((x0, y0, 0.2)), Vector((x1, y1, 0.2))  # this panel's tongue, in the OTHER colour's place
            pp = [p0, p0 + Vector((0, 0, -3.0)), p0.lerp(p1, 0.5) + Vector((0, 0, -6.4)), p1 + Vector((0, 0, -3.0)), p1]
            bm.faces.new([bm.verts.new(p) for p in pp])
            bm.faces.new([bm.verts.new(Vector((p.x * 0.985, p.y * 0.985, p.z))) for p in reversed(pp)])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
        put(key, bm, m)
    under = bmesh.new()
    under.faces.new([under.verts.new((x, y, -0.2)) for x, y in reversed(pts)])
    put("cloth_shadow", under, m)


# --- people and horses: chunky, read by colour and pose ------------------------------------------------------------
POSE = random.Random(77)


def person(m, tunic, hat=None, s=1.5, seat=False, up=None):
    if not MOV:
        with moving("person", m, s=s, seat=int(seat)):
            return _person(m, tunic, hat, s, seat, up)
    return _person(m, tunic, hat, s, seat, up)


def _person(m, tunic, hat=None, s=1.5, seat=False, up=None):
    """Someone about a fighter's size times `s`: legs, a belted tunic, two arms, a head, a cap. Seated people are only
    a tunic and arms; `up` raises the arms (a share of the crowd cheers, so the gallery is alive even when it is still)."""
    z = -1.0 if seat else 0.0
    if seat:
        put(tunic, cone(1.25 * s, 3.5 * s, 6, r2=0.66 * s), m @ T(0, 0, z))
    else:
        for x in (-0.42, 0.42):
            put("bark_dark", bbox((0.55 * s, 0.6 * s, 1.5 * s), 0.0, (1.1, 1.1)), m @ T(x * s, 0, 0))
        put(tunic, cone(1.2 * s, 2.5 * s, 6, r2=0.66 * s), m @ T(0, 0, 1.0 * s))
    if up is None:
        up = POSE.random() < (0.34 if seat else 0.12)
    for sx in (-1, 1):
        a = (2.5 if up else 0.42) + POSE.uniform(-0.2, 0.2)
        put(tunic, bbox((0.5 * s, 0.55 * s, 1.75 * s), 0.0, (0.8, 0.8)), m @ T(sx * 0.72 * s, -0.1 * s, z + 3.1 * s) @ Ry(sx * (math.pi - a)) @ T(0, 0, 0))
    put("skin_face", bbox((1.02 * s, 1.0 * s, 1.1 * s), 0.0, (0.86, 0.86)), m @ T(0, -0.05 * s, z + 3.4 * s))
    put(hat or "bark_dark", bbox((1.26 * s, 1.24 * s, 0.55 * s), 0.0, (0.72, 0.72)), m @ T(0, 0.06 * s, z + 4.28 * s))


def skirt(xs, s, bottom=2.1):
    """One half of a caparison along the horse's body: (x, half-width share) stations, hanging to a dagged hem, closed
    all round (Roblox draws one side of a face only)."""
    b = bmesh.new()
    rings = []
    for i, (x, w) in enumerate(xs):
        hem = bottom + (0.0 if i % 2 else 0.55)
        half = ((0.0, 6.0), (1.1, 5.75), (1.55, 4.9), (1.75, 3.6), (1.95, hem))
        pts = [(x, y * w, z) for y, z in half] + [(x, -y * w, z) for y, z in reversed(half[1:])]
        rings.append([b.verts.new((px * s, py * s, pz * s)) for px, py, pz in pts])
    n = len(rings[0])
    b.faces.new(rings[0])
    b.faces.new(list(reversed(rings[-1])))
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            b.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def horse(m, hide, s=1.7, cloth=None, cloth2=None, gallop=False, dev=None):
    """A horse facing +x: a deep round barrel, an arched neck, a long head, jointed legs, a mane and a tail. In `cloth`
    it wears a caparison (its hind half in `cloth2`, `dev` = (colour, charge) on both flanks). `gallop`: hind legs
    driving off the ground, forelegs reaching, the neck stretched, the tail streaming."""
    V3 = lambda x, y, z: (x * s, y * s, z * s)  # noqa: E731

    def tb(key, pts, radii, sides=6):
        b = bmesh.new()
        tube(b, [V3(*q) for q in pts], [c * s for c in radii], sides=sides)
        put(key, b, m)
    tb(hide, [(-3.5, 0, 4.7), (-3.1, 0, 4.7), (-1.9, 0, 4.5), (0.0, 0, 4.35), (1.7, 0, 4.5), (2.7, 0, 4.8), (3.05, 0, 4.9)], [0.5, 1.2, 1.4, 1.25, 1.42, 1.1, 0.5], 8)
    nk = 1.0 if gallop else 0.62
    c, q = math.sin(nk), math.cos(nk)
    tb(hide, [(1.9, 0, 4.7), (2.1 + 1.9 * c, 0, 4.9 + 1.9 * q), (2.1 + 3.7 * c, 0, 4.9 + 3.7 * q)], [1.25, 0.85, 0.6])
    hx, hz = 2.1 + 3.7 * c, 4.9 + 3.7 * q
    tb(hide, [(hx - 0.45, 0, hz + 0.25), (hx + 0.5, 0, hz - 0.1), (hx + 1.7, 0, hz - 0.95), (hx + 2.5, 0, hz - 1.45)], [0.42, 0.72, 0.5, 0.4])
    for sy in (-1, 1):
        put(hide, bbox((0.45 * s, 0.4 * s, 1.0 * s), 0.0, (0.3, 0.3)), m @ T((hx - 0.1) * s, sy * 0.4 * s, (hz + 0.5) * s))
    tb("bark_dark", [(1.5, 0, 6.1), (1.7 + 1.9 * c, 0, 5.75 + 1.9 * q), (hx - 0.2, 0, hz + 0.75)], [0.28, 0.5, 0.3], 5)  # the mane
    if gallop:
        legs = (((2.0, 0.75, 4.0), (3.9, 0.75, 3.3), (5.4, 0.75, 2.2)), ((1.9, -0.75, 4.0), (3.5, -0.75, 2.6), (3.0, -0.75, 1.2)),
                ((-2.4, 0.75, 4.2), (-3.0, 0.75, 2.2), (-4.7, 0.75, 0.3)), ((-2.5, -0.75, 4.2), (-3.4, -0.75, 2.3), (-5.3, -0.75, 0.25)))
        tb("bark_dark", [(-3.3, 0, 5.3), (-4.6, 0, 5.9), (-6.3, 0, 5.5), (-7.6, 0, 5.7)], [0.35, 0.6, 0.55, 0.12], 5)
    else:
        legs = tuple(((x, y, 4.0), (x + (0.15 if x > 0 else -0.35), y, 2.1), (x, y, 0.25)) for x, y in ((2.1, 0.75), (2.0, -0.75), (-2.4, 0.75), (-2.5, -0.75)))
        tb("bark_dark", [(-3.3, 0, 5.3), (-4.1, 0, 4.4), (-4.2, 0, 2.4), (-4.0, 0, 1.5)], [0.3, 0.5, 0.5, 0.15], 5)
    for a, k, f in legs:
        tb(hide, [a, k, f], [0.72, 0.42, 0.32], 5)
        put("bark_dark", bbox((0.95 * s, 0.85 * s, 0.6 * s), 0.0, (0.8, 0.8)), m @ T(f[0] * s, f[1] * s, (f[2] - 0.3) * s))
    if cloth:
        put(cloth, skirt(((-0.4, 1.0), (0.6, 1.03), (1.6, 1.03), (2.5, 0.95), (3.2, 0.6)), s), m)
        put(cloth2 or cloth, skirt(((-3.9, 0.6), (-3.2, 0.95), (-2.2, 1.03), (-1.3, 1.03), (-0.4, 1.0)), s), m)
        tb(cloth, [(1.7, 0, 4.9), (2.05 + 1.9 * c, 0, 4.95 + 1.9 * q), (2.1 + 3.3 * c, 0, 4.95 + 3.3 * q)], [1.45, 1.05, 0.8])
        if dev:
            for sy in (-1, 1):
                put(dev[0], charge(dev[1], 2.1 * s, 2.2 * s, -0.12 * s, 0.1 * s), m @ T(1.3 * s, sy * 1.86 * s, 2.75 * s) @ (Matrix() if sy < 0 else Rz(math.pi)))
        put("bark_dark", bbox((2.0 * s, 1.7 * s, 0.7 * s), 0.0, (0.8, 0.8)), m @ T(-0.3 * s, 0, 5.8 * s))  # the saddle
    return m


def knight(I, u, v, side, house, s=3.0):
    """A jouster at the gallop (the island's two heroes, three times a fighter's size so they read from the arena):
    caparisoned horse, steel, a tall plume, his shield toward his rival, his lance couched across the horse's neck."""
    field, dev, _k = house
    m = I.on(u, v, 0.0 if side > 0 else math.pi)  # side > 0: rides toward +u (to the right)
    g = horse(m, "hide_bay" if side > 0 else "cloth_white", s, field, dev, gallop=True, dev=(dev, _k))
    up = g @ T(-0.3 * s, 0, 5.7 * s) @ Ry(0.22)  # leaning into the charge
    put(field, bbox((1.5 * s, 2.0 * s, 2.6 * s), 0.0, (0.86, 1.1)), up)
    hd = up @ T(0, 0, 2.6 * s)
    put("metal_steel", bbox((1.5 * s, 1.4 * s, 1.7 * s), 0.14 * s, (0.8, 0.8)), hd)
    put("cloth_shadow", bbox((0.3 * s, 1.0 * s, 0.25 * s), 0.0), hd @ T(0.7 * s, 0, 0.9 * s))
    put(dev, bbox((0.8 * s, 0.6 * s, 2.3 * s), 0.0, (2.3, 1.0)), hd @ T(-0.2 * s, 0, 1.6 * s) @ Ry(-0.55))  # the plume
    for sy in (-1, 1):
        put("metal_steel", bbox((0.95 * s, 0.7 * s, 2.8 * s), 0.0), up @ T(0.5 * s, sy * 1.7 * s, -2.7 * s) @ Ry(-0.3))
    p0, p1 = Vector((-1.8 * s, -1.25 * s, 1.1 * s)), Vector((9.6 * s, 1.5 * s, 1.5 * s))  # the lance: under the right arm
    b = bmesh.new()
    tube(b, [p0, p0.lerp(p1, 0.16), p0.lerp(p1, 0.18), p0.lerp(p1, 0.62), p1], [0.26 * s, 0.32 * s, 0.25 * s, 0.2 * s, 0.1 * s], sides=6)
    put("cloth_white", b, up)
    b = bmesh.new()
    tube(b, [p0.lerp(p1, 0.2), p0.lerp(p1, 0.24)], [0.62 * s, 0.24 * s], sides=7)
    put(dev, b, up)
    b = bmesh.new()
    tube(b, [p0.lerp(p1, 0.3), p0.lerp(p1, 0.56)], [0.27 * s, 0.235 * s], sides=6)
    put(field, b, up)
    b_, bm_ = beam((0.1 * s, -1.2 * s, 2.0 * s), tuple(p0.lerp(p1, 0.16)), 0.8 * s, 0.8 * s)
    put("metal_steel", b_, up @ bm_)
    shield(up @ T(0.7 * s, 1.25 * s, 2.5 * s) @ Rz(math.pi), house, 0.32 * s)
    life("knight", m=m, side=side, s=s, reg=REG[0])


# --- trees and yard pieces -----------------------------------------------------------------------------------------
def oak(m, s, rng, masses=3):
    """A broad old oak: a flared, kinked trunk, three boughs, faceted crowns, the sunlit ones on top."""
    t = bmesh.new()
    k = rng.uniform(-1, 1)
    tube(t, [(0, 0, -1.5), (0.3 * k * s, 0, 1.6 * s), (0.9 * k * s, 0.3 * s, 8.0 * s), (0.4 * k * s, 0, 15.0 * s)], [3.3 * s, 2.2 * s, 1.75 * s, 1.5 * s], sides=7, rng=rng)
    for a in (0.5 + k, 2.6 + k, 4.6 + k):
        c, q = math.cos(a), math.sin(a)
        tube(t, [(0.5 * k * s, 0, 10.5 * s), (c * 4.4 * s, q * 4.4 * s, 14.5 * s), (c * 8.6 * s, q * 8.6 * s, 18.5 * s)], [1.2 * s, 0.95 * s, 0.6 * s], sides=5, rng=rng)
    put("bark_dark", t, m)
    for j in range(masses):
        a = j / masses * math.tau + k
        put("leaf_oak", canopy_mass((8.8 if masses > 3 else 10.4) * s * rng.uniform(0.9, 1.12), rng, squash=0.68, cuts=7),
            m @ T(math.cos(a) * 7.6 * s, math.sin(a) * 7.0 * s, (19.5 + rng.uniform(-1.6, 1.6)) * s) @ Rz(rng.uniform(0, 6.28)))
    put("leaf_oaksun", canopy_mass(10.4 * s, rng, squash=0.72, cuts=7), m @ T(0.5 * s, 0, 26.0 * s) @ Rz(rng.uniform(0, 6.28)))
    life("oak", m=m, s=s, reg=REG[0])


def rail(I, pts, step=9.0, h=5.6):
    """A fence: stout posts and two rails along local points."""
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        n = max(1, round(L / step))
        for k in range(n + 1):
            u, v = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            put("bark_timber", bbox((1.3, 1.3, h + 1.2), 0.0, (0.86, 0.86)), I.M @ T(u, v, I.surf(u, v) - 0.8) @ Rz(ang))
        u, v = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for zr in (2.2, h - 0.9):
            put("bark_timber", bbox((L, 0.7, 0.95), 0.0), I.M @ T(u, v, I.surf(u, v) - 0.8 + zr) @ Rz(ang))


def barrel(m):
    put("bark_timber", ring_prism([(1.9, 0.0), (2.4, 2.6), (1.9, 5.2)], 9), m)
    for z in (0.8, 3.9):
        put("bark_dark", ring_prism([(2.26, z), (2.26, z + 0.5)], 9), m)


def quintain(I, u, v):
    """The practice post: a turning arm with a shield on one end and a sandbag on the other."""
    m = I.on(u, v)
    put("bark_timber", bbox((2.0, 2.0, 17.0), 0.0, (0.8, 0.8)), m @ T(0, 0, -1.0))
    for a in range(4):
        b_, bm_ = beam((math.cos(a * math.pi / 2) * 4.6, math.sin(a * math.pi / 2) * 4.6, -0.3), (0, 0, 5.4), 0.9, 0.9)
        put("bark_timber", b_, m @ bm_)
    with moving("quintain", m):
        put("bark_timber", bbox((19.0, 1.3, 1.3), 0.0), m @ T(0, 0, 15.6))
        shield(m @ T(-7.6, -0.7, 16.6), RED2, 1.0)
        put("bark_dark", rod(Vector((8.4, 0, 15.6)), Vector((8.4, 0, 11.6)), 0.35, 4), m)
        put("sand_lists", lump(2.3, random.Random(3), squash=1.25, jitter=0.08, subdiv=1, flat_bottom=0.6), m @ T(8.4, 0, 9.6))
    life("quintain", m=m, z=15.6, reg=REG[0])


def lance_rack(I, u, v, yaw, cols):
    m = I.on(u, v, yaw)
    for x in (-9, 9):
        put("bark_timber", bbox((1.3, 1.3, 12.0), 0.0), m @ T(x, 0, -0.8))
    for z in (3.0, 10.0):
        put("bark_timber", bbox((20.0, 1.0, 1.0), 0.0), m @ T(0, 0, z))
    for k in range(6):
        b = bmesh.new()
        tube(b, [(0, 0, 0), (0, 0, 26.0)], [0.66, 0.3], sides=5)
        lm = m @ T(-7.5 + k * 3.0, -1.6, -0.4) @ Rx(-0.1)
        put(cols[k % len(cols)], b, lm)
        put("cloth_gold", cone(1.15, 1.5, 7, r2=0.5), lm @ T(0, 0, 4.2))


def gallery(I, u0, v0, rng, w=114.0):
    """THE KING'S GALLERY, the island's peak: a stone foot; three tiers of benches full of people before a PALE cloth
    backdrop (so its inside is never a dark hole); a draped parapet hung with the two camps' shields; a striped awning
    rising to the back, RED and white over the red camp's side, BLUE and white over the blue camp's; and over the middle
    bay the king's own canopy in gold and red, its mast and long standard the highest thing on the island."""
    m = I.on(u0, v0)
    bx = w / 6  # half the middle bay
    zf, zb, yf, yb = 42.0, 54.0, -1.0, 37.0
    put("stone_honey", bbox((w + 6.0, 44.0, 8.0), 0.0), m @ T(0, 18.0, -3.0))
    for t in range(3):
        put("bark_timber", bbox((w, 10.0, 4.0 + t * 6.5), 0.0), m @ T(0, 5.0 + t * 10.0, 5.0))
    put("bark_dark", bbox((w + 1.0, 1.6, zb - 5.0), 0.0), m @ T(0, yb, 5.0))  # the back wall
    put("cloth_white", bbox((w - 2.0, 0.9, zb - 26.0), 0.0), m @ T(0, yb - 1.2, 23.0))  # the backdrop: pale behind the crowd
    put("cloth_gold", bbox((w - 2.0, 1.2, 2.4), 0.0), m @ T(0, yb - 1.3, 23.0))
    put("cloth_red", bbox((2 * bx - 8.0, 1.2, zb - 27.0), 0.0), m @ T(0, yb - 1.6, 23.6))  # the cloth of estate behind the king
    put("cloth_gold", charge("tower", 17.0, 17.0, -0.5, 0.2), m @ T(0, yb - 2.3, 29.0))
    # the parapet: white cloth, a gold rail, the camps' shields
    put("cloth_white", bbox((w + 2.0, 1.6, 7.4), 0.0), m @ T(0, -1.2, 5.0))
    put("cloth_gold", bbox((w + 2.8, 2.2, 1.2), 0.0), m @ T(0, -1.2, 12.4))
    for k in range(8):
        shield(m @ T((k - 3.5) * w / 8, -2.0, 12.0), ((RED, RED2, RED, RED2, BLUE2, BLUE, BLUE2, BLUE)[k]), 0.95)
    for x in (-w / 2, -bx, bx, w / 2):  # the front posts and the beam they carry
        put("bark_dark", bbox((2.4, 2.4, zf - 5.0), 0.0), m @ T(x, yf + 1.6, 5.0))
    put("bark_dark", bbox((w + 3.0, 1.9, 1.9), 0.0), m @ T(0, yf + 1.6, zf - 1.9))
    for s, col in ((-1, "cloth_red"), (1, "cloth_blue")):  # the awning: red over the red camp's side, blue over the blue's
        x0, ns = (-w / 2 - 3.0, 6) if s < 0 else (bx, 6)
        sw = (w / 2 + 3.0 - bx) / ns
        for j in range(ns):
            xa = x0 + j * sw
            prof = [(yf - 2.0, zf), (yf + 11.0, zf + 3.0), (yf + 25.0, zf + 7.5), (yb + 1.5, zb)]
            put(col if (j + (s > 0)) % 2 == 0 else "cloth_white", ribbon(prof, xa, xa + sw), m)
            put("cloth_gold", prism([(-sw / 2, -2.4), (0, -5.2), (sw / 2, -2.4), (sw / 2, 0.4), (-sw / 2, 0.4)], yf - 2.7, yf - 2.0), m @ T(xa + sw / 2, 0, zf))
    # the king's canopy over the middle bay, on its own four posts
    for sx in (-1, 1):
        put("bark_dark", bbox((2.4, 2.4, zf - 4.0), 0.0), m @ T(sx * bx, 33.0, 5.0))
    cm = m @ T(0, yf + 17.5, zf + 1.0)
    canopy(cm, bx + 3.5, 19.5, 38.0, "cloth_gold", "cloth_red")
    put("cloth_gold", gem(2.6), cm @ T(0, 0, 36.4))
    mast = cm @ T(0, 0, 39.0)
    put("bark_dark", cone(1.0, 24.0, 6, r2=0.6), mast)
    with moving("standard", mast, L=32.0, z0=13.0, z1=23.4):
        put("cloth_red", prism([(0, 13.0), (30.0, 14.6), (22.0, 18.0), (32.0, 21.4), (0, 23.4)], -0.3, 0.3), mast)  # the long standard
        put("cloth_gold", prism([(0, 16.6), (15.0, 17.2), (15.0, 19.2), (0, 19.8)], -0.5, 0.5), mast)
    life("standard", m=mast, reg=REG[0])
    for sx, col in ((-1, "cloth_red"), (1, "cloth_blue")):
        pennon(m @ T(sx * (w / 2 + 1.0), yb, zb - 0.6), 16.0, col, size=1.3)
    # the king and the queen in the middle bay, then the crowd: reds toward the red camp, blues toward the blue
    person(m @ T(-3.6, 4.6, 9.0) @ Rz(0.1), "cloth_red", hat="cloth_gold", s=2.6, seat=True)
    person(m @ T(4.2, 4.6, 9.0) @ Rz(-0.1), "cloth_blue", hat="cloth_gold", s=2.4, seat=True)
    for t in range(3):
        cnt = 16 - t
        for k in range(cnt):
            x = (k - (cnt - 1) / 2) * (w - 10) / cnt + rng.uniform(-1.2, 1.2)
            if (t == 0 and abs(x) < 10.0) or rng.random() < 0.06:
                continue
            side = ("cloth_red", "cloth_red", "cloth_white", "cloth_gold", "bark_timber") if x < 0 else ("cloth_blue", "cloth_blue", "cloth_white", "cloth_gold", "bark_timber")
            c = rng.choice(side)
            person(m @ T(x, 4.4 + t * 10.0, 9.0 + t * 6.5) @ Rz(rng.uniform(-0.5, 0.5)), c, hat=rng.choice([q for q in side if q != c]), s=1.95, seat=True)
    for s in (-1, 1):  # the steps up at each end
        for q in range(4):
            put("bark_timber", bbox((6.0, 9.0, 2.2 + q * 2.6), 0.0), m @ T(s * (w / 2 + 15.0 - q * 4.0), 8.0, -1.0))
    life("gallery", m=m, w=w, reg=REG[0])


# --- E: THE TILTYARD (the sample) ------------------------------------------------------------------------------------
TILT = dict(cx=645.0, cz=-10.0, rx=176.0, rz=150.0, top=14.0, depth=150.0)  # castle_layout.py's spot
LIST_V, LIST_HW, LIST_HL = -46.0, 20.0, 112.0  # the lists: their middle, half-width (v) and half-length (u)


def tiltyard():
    """RED KNIGHT AGAINST BLUE KNIGHT. The lists on a terrace with the tilt down them and the two knights at the
    gallop, about to meet before the king; the king's gallery behind; the red camp on the left (the great red
    pavilion, two smaller tents, the Tree of Shields on the front lawn, the roofed turret) and the blue camp on the
    right (the blue marquee, two tents, the paddock, the bastion with the king's standard); dark oaks round the back."""
    rng = random.Random(4102)
    POSE.seed(77)
    I = Isle("Tiltyard", TILT["cx"], TILT["cz"], TILT["rx"], TILT["rz"], TILT["top"], TILT["depth"], rng,
             bank=lambda u, v: 8.0 * sstep(-90.0, -74.0, v) + 15.0 * sstep(46.0, 84.0, v))
    castle_isle(I, breaks=((FRONT + 0.26, 0.13), (2.3, 0.3)), drapes=((FRONT - 0.46, RED), (FRONT - 0.05, KING), (FRONT + 0.56, BLUE)),
                battlements=((FRONT - 0.96, 0.36), (FRONT + 0.96, 0.36)))
    turret(I, FRONT - 0.96, "cloth_red")
    bastion(I, FRONT + 0.96, KING)

    # the lists: a bed of sand a little over the lawn, the rail round it
    b = bmesh.new()
    hi, lo = [], []
    for k in range(40):
        t = k / 40 * math.tau
        c, q = math.cos(t), math.sin(t)
        u = math.copysign(abs(c) ** 0.28, c) * (LIST_HL + 4)
        v = LIST_V + math.copysign(abs(q) ** 0.28, q) * (LIST_HW + 1.5)
        hi.append(b.verts.new(I.pt(u, v, I.surf(u, v) + 0.5)))
        lo.append(b.verts.new(I.pt(u + c * 1.5, v + q * 1.5, I.surf(u, v) - 0.6)))
    b.faces.new(hi)
    sheet(b, [hi, lo])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    put("sand_lists", b)
    e = LIST_HL + 6
    rail(I, [(-e, LIST_V - LIST_HW - 3), (e, LIST_V - LIST_HW - 3)])
    rail(I, [(e, LIST_V - LIST_HW - 3), (e, LIST_V + LIST_HW + 3), (66, LIST_V + LIST_HW + 3)])
    rail(I, [(-e, LIST_V - LIST_HW - 3), (-e, LIST_V + LIST_HW + 3), (-66, LIST_V + LIST_HW + 3)])
    # the tilt: white cloth over boards under a gold coping; its posts red on the red camp's half, blue on the blue's
    nt, pw = 13, 12.0
    for k in range(nt + 1):
        u = (k - nt / 2) * pw
        put("cloth_red" if u < -1 else "cloth_blue" if u > 1 else "cloth_gold", bbox((2.6, 2.8, 6.8), 0.0), I.on(u, LIST_V) @ T(0, 0, -0.6))
    put("cloth_white", bbox((nt * pw, 1.8, 5.2), 0.0), I.on(0, LIST_V) @ T(0, 0, 0.0))
    put("cloth_gold", bbox((nt * pw + 3.0, 3.0, 1.4), 0.0), I.on(0, LIST_V) @ T(0, 0, 5.2))
    for u, v, sd, hs in ((-31.0, LIST_V - 9.5, 1, RED), (31.0, LIST_V + 9.5, -1, BLUE)):
        with moving("knight", I.on(u, v, 0.0), side=sd, u=u):
            knight(I, u, v, sd, hs)

    gallery(I, 0.0, -6.0, rng)
    for s, col, hat in ((-1, "cloth_red", "cloth_gold"), (1, "cloth_blue", "cloth_white")):  # a herald for each camp, trumpet out
        m = I.on(s * 70.0, -19.0)
        with moving("herald", m, side=s):
            person(m, col, hat=hat, s=2.2)
            put("cloth_gold", rod(Vector((0, -1.2, 8.8)), Vector((-s * 10.5, -2.4, 12.4)), 0.55, 5), m)
            put(col, prism([(-s * 3.4 - 2.8, 4.4), (-s * 3.4 + 2.8, 4.4), (-s * 3.4 + 2.8, 9.8), (-s * 3.4 - 2.8, 9.8)], -2.2, -1.7), m)
        life("herald", m=m, side=s, reg=REG[0])
    for u, v, h, house, drop in ((-76, -12, 64, RED, 34.0), (76, -12, 64, BLUE, 34.0), (-124, -70, 50, RED2, 28.0), (124, -70, 50, BLUE2, 28.0)):
        hung_banner(I.on(u, v), h, house, drop=drop)

    # THE RED CAMP (left) and THE BLUE CAMP (right)
    tent(I.on(-80, 92, 0.05), 23.0, 18.0, 42.0, "cloth_red", n=14)
    tent(I.on(-98, 10, 0.12), 14.0, 12.0, 27.0, "cloth_red", stripes=True, flag="cloth_gold")
    tent(I.on(-134, 26, 0.2), 17.0, 14.0, 34.0, "cloth_red", flag="cloth_white")
    tent(I.on(84, 90, -0.05), 16.5, 15.0, 30.0, "cloth_blue", half=17.0, n=12)
    tent(I.on(141, -22, -0.3), 13.5, 11.5, 25.0, "cloth_blue", stripes=True, flag="cloth_gold")
    tent(I.on(134, 30, -0.2), 16.0, 13.0, 30.0, "cloth_blue", flag="cloth_white")
    for u, v, house in ((-124, -44, RED), (-114, -10, RED2), (124, -42, BLUE), (116, 8, BLUE2)):  # a shield on a stand by each door
        m = I.on(u, v)
        put("bark_timber", bbox((1.2, 1.2, 12.0), 0.0), m @ T(0, 0, -0.8))
        shield(m @ T(0, -0.6, 11.6), house, 1.0)

    # THE TREE OF SHIELDS on the front lawn before the red camp: an old oak, every challenger's shield on a post round it
    tm = I.on(-113.0, -96.0)
    oak(tm, 1.5, rng, masses=4)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.52
        z = (12.5, 17.5)[k % 2]
        q = tm @ T(math.cos(a) * 11.5, math.sin(a) * 11.5, 0.0) @ Rz((a + math.pi / 2) * 0.5)
        put("bark_timber", bbox((1.2, 1.2, z + 2.4), 0.0), q @ T(0, 0, -1.4))
        shield(q @ T(0, -0.6, z + 0.4), (RED, KING, RED2, BLUE, BLUE2)[k], 1.15)
    quintain(I, -32.0, -113.0)
    lance_rack(I, -62.0, -100.0, 0.15, ("cloth_red", "cloth_white"))
    lance_rack(I, 118.0, -92.0, -0.5, ("cloth_blue", "cloth_white"))

    # the front lawn before the blue camp: the paddock with two horses; in the middle the prize table and the gold cup
    pad = ((44, -102), (84, -98), (86, -122), (44, -126))
    for k in range(4):
        rail(I, [pad[k], pad[(k + 1) % 4]], step=8.0, h=5.0)
    horse(I.on(58, -113, 0.2), "hide_bay", 1.9)
    horse(I.on(72, -109, 2.8), "cloth_white", 1.9, "cloth_blue", "cloth_white")
    put("cloth_gold", lump(4.6, rng, squash=0.8, jitter=0.12, subdiv=1, flat_bottom=0.2), I.on(80, -104) @ T(0, 0, 0.4))  # hay
    put("bark_timber", bbox((9.0, 3.4, 2.8), 0.0), I.on(52, -105) @ T(0, 0, -0.2))  # the trough
    m = I.on(6.0, -122.0)
    put("cloth_white", bbox((13.0, 5.4, 4.8), 0.0, (0.95, 0.9)), m @ T(0, 0, -0.2))
    put("cloth_red", bbox((4.0, 5.6, 4.9), 0.0, (0.95, 0.9)), m @ T(0, 0, -0.2))
    put("cloth_gold", ring_prism([(1.5, 4.6), (0.6, 5.4), (0.6, 6.8), (1.9, 8.2), (2.1, 10.4)], 8), m)
    life("cup", m=m, reg=REG[0])
    for u, v in ((-82, -108), (-77, -111), (26, -118), (22, -121), (100, -96)):
        barrel(I.on(u, v, 0.0, -0.2))

    # the townsfolk: knots at the rail (their backs to the arena: they watch the lists), reds left and blues right
    for u0, cnt in ((-64.0, 4), (-8.0, 5), (40.0, 5), (92.0, 3)):
        for k in range(cnt):
            u = u0 + (k - cnt / 2) * 5.4 + rng.uniform(-1.4, 1.4)
            v = LIST_V - LIST_HW - 8.0 - rng.uniform(0.0, 8.0)
            side = ("cloth_red", "cloth_white", "bark_timber", "cloth_gold") if u < 0 else ("cloth_blue", "cloth_white", "bark_timber", "cloth_gold")
            c = rng.choice(side)
            person(I.on(u, v, math.pi + rng.uniform(-0.5, 0.5)), c, hat=rng.choice([q for q in side if q != c]), s=1.7 * rng.uniform(0.85, 1.05))
    for u, v, c in ((-52, -116, "cloth_red"), (-6, -118, "cloth_gold"), (16, -124, "cloth_blue"), (36, -112, "cloth_white"), (-92, -82, "cloth_red"), (112, -64, "cloth_blue")):
        person(I.on(u, v, rng.uniform(0, 6.28)), c, hat="bark_dark", s=1.7)

    # dark oaks round the back and the sides: what the pale tents stand out against
    for t, f, s in ((0.1, 0.9, 1.5), (0.42, 0.88, 2.0), (0.75, 0.9, 1.7), (1.08, 0.84, 2.3), (1.42, 0.92, 1.9), (1.75, 0.93, 2.2),
                    (2.08, 0.86, 2.0), (2.4, 0.9, 1.7), (2.72, 0.88, 2.1), (3.04, 0.9, 1.5)):
        u, v = I.edge_at(t, f)
        oak(I.on(u, v, 0.0, -0.3), s, rng)
    for k in range(8):  # a few stones sunk in the lawn at the rim
        u, v = I.edge_at(FRONT + rng.uniform(-0.5, 0.5), rng.uniform(0.9, 0.95))
        s = rng.uniform(4.0, 8.0)
        put("stone_crag", chunk((s, s * 0.8, s * 0.8), rng, cuts=9, bevel=0.0), I.M @ T(u, v, I.surf(u, v) - s * 0.3) @ Rz(rng.uniform(0, 6.28)))
    DATA["sample"] = {"island": "Tiltyard", "x": TILT["cx"], "z": TILT["cz"], "top": TILT["top"]}


# --- the paint inside the faces (art_paint.py's DETAILS: functions of position) ---------------------------------------
def _along(c):
    """A coordinate along a wall whatever way it faces (world y on faces looking along x, and the other way round)."""
    return np.where(np.abs(c["N"][..., 0]) > np.abs(c["N"][..., 1]), c["y"], c["x"])


def _wall_paint(c):
    """Dressed stone: courses 7 high, blocks about 15 long (wide joints: the texture has about 2 pixels a stud) staggered by course, each its own tone, one in five a redder
    bed, soft dark joints, a lit upper edge, and the weather running down from the top course."""
    col, z, s = c["col"], c["z"], _along(c)
    ch, bl = 7.2, 15.0
    row = np.floor(z / ch).astype(np.int64)
    off = P.hash01(11, row, 3) * bl
    blk = np.floor((s + off) / bl).astype(np.int64)
    col = col * (1 + 0.16 * (P.hash01(29, row, blk) - 0.5))[..., None]
    col = P.mix(col, P.fill(z.shape, srgb(208, 162, 122)), (P.hash01(43, row, blk) > 0.8) * 0.3)
    fz, fs = np.mod(z, ch), np.mod(s + off, bl)
    d = np.minimum(np.minimum(fz, ch - fz), np.minimum(fs, bl - fs))
    side = 1.0 - P.smoothstep(0.6, 0.85, np.abs(c["N"][..., 2]))
    col = P.mix(col, c["dark"], 0.62 * (1.0 - P.smoothstep(0.3, 1.05, d)) * side)
    col = P.mix(col, c["light"], 0.3 * P.smoothstep(ch - 2.4, ch - 1.5, fz) * (1 - P.smoothstep(ch - 1.3, ch - 0.95, fz)) * side)
    streak = P.smoothstep(0.52, 0.8, P.fbm3(s * 0.22, z * 0.02, s * 0.0, 7, 2))
    return P.mix(col, c["dark"], 0.22 * streak * side)


def _cloth_paint(c):
    """Folds: soft upright bands of shade and light, so canvas and banners hang instead of standing like boards."""
    n = P.fbm3(c["x"] * 0.42, c["y"] * 0.42, c["z"] * 0.03, 5, 2) - 0.5
    col = P.mix(c["col"], c["dark"], 0.5 * np.clip(-n * 3.2, 0, 1))
    return P.mix(col, c["light"], 0.32 * np.clip(n * 3.0, 0, 1))


def _timber_paint(c):
    n = P.fbm3(c["x"] * 0.5, c["y"] * 0.5, c["z"] * 0.5, 9, 2) - 0.5
    g = np.sin((_along(c) * 1.7 + c["z"] * 0.12 + n * 5.0) * 2.1)
    return P.mix(c["col"], c["dark"], 0.18 * np.clip(g, 0, 1))


def _tile_paint(c):
    row = np.floor(c["z"] / 2.6).astype(np.int64)
    ang = np.floor(_along(c) / 2.4 + 0.5 * np.mod(row, 2)).astype(np.int64)
    col = c["col"] * (1 + 0.2 * (P.hash01(3, row, ang) - 0.5))[..., None]
    return P.mix(col, c["dark"], 0.5 * (1 - P.smoothstep(0.1, 0.65, np.mod(c["z"], 2.6))))


def _turf_paint(c):
    """The lawn: mottled, worn to earth where people and horses go (round the lists), a shade deeper on its rolled lip."""
    I = ISL["Tiltyard"]
    u, v, _z = art_local(I.Mi, c["x"], c["y"], c["z"])
    n = P.fbm3(c["x"] * 0.05, c["y"] * 0.05, c["z"] * 0.05, 21, 3) - 0.5
    col = P.mix(c["col"], c["light"], np.clip(n * 1.8, 0, 0.5))
    du, dv = np.abs(u) - (LIST_HL + 4), np.abs(v - LIST_V) - (LIST_HW + 2)
    worn = P.smoothstep(22.0, 4.0, np.hypot(np.maximum(du, 0), np.maximum(dv, 0)) + n * 34.0) * 0.8
    flat = P.smoothstep(0.7, 0.9, c["N"][..., 2])
    col = P.mix(col, P.fill(u.shape, srgb(178, 148, 102)), worn * flat)
    return P.mix(col, c["dark"], 0.45 * (1 - flat))


def _sand_paint(c):
    I = ISL["Tiltyard"]
    _u, v, _z = art_local(I.Mi, c["x"], c["y"], c["z"])
    n = P.fbm3(c["x"] * 0.3, c["y"] * 0.3, c["z"] * 0.3, 31, 2) - 0.5
    track = P.smoothstep(6.5, 2.5, np.abs(np.abs(v - LIST_V) - 9.5) + n * 4.0)  # the two lanes the horses have cut up
    return P.mix(c["col"], c["dark"], 0.34 * track + 0.2 * np.clip(n * 2, 0, 1))


def _crag_paint(c):
    """The rock's beds: slanted bands of darker stone, a dry pale wash between them."""
    n = P.fbm3(c["x"] * 0.03, c["y"] * 0.03, c["z"] * 0.03, 41, 2) - 0.5
    b = np.sin((c["z"] + c["x"] * 0.18 + n * 26.0) * 0.36)
    col = P.mix(c["col"], c["dark"], 0.26 * P.smoothstep(0.35, 0.9, b))
    return P.mix(col, c["light"], 0.2 * P.smoothstep(0.5, 0.95, -b))


DETAILS += [("_Wall_Honey_Tiltyard", _wall_paint), ("_Wall_Tile_Tiltyard", _tile_paint), ("_Cloth_", _cloth_paint), ("_Yard_Timber", _timber_paint), ("_Yard_Dark", _timber_paint),
            ("_Island_Turf_Tiltyard", _turf_paint), ("_Yard_Lists", _sand_paint), ("_Island_Crag", _crag_paint), ("_Island_Deep", _crag_paint)]
for _f in ("castle_parts.py", "castle_stands.py", "castle_isles.py", "castle_arena.py"):  # map4-4: every other island and the four stands; map4s-1: the arena's body
    _p = os.path.join(_d, _f)
    if os.path.exists(_p):
        exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))  # noqa: S102

_lobby_bake = K["bake_paint"]
K["bake_paint"] = lambda obj, px: (bake_paint_art if art_wants(obj) else _lobby_bake)(obj, px)

paint_floor = floor_swatch = lambda *a, **k: None  # noqa: E731  (the floor is cut meshes: castle_floor.py)
DATA["jobs"] = {"Tiltyard": "the tiltyard (E): red knight against blue knight before the king's gallery; a camp each side"}
ALL_ISLES = {**globals().get("STAND_JOBS", {}), "Tiltyard": tiltyard, **globals().get("ISLE_JOBS", {})}
BUILDERS = [tiltyard] if SAMPLE else [ALL_ISLES[n] for n in (ONLY or ALL_ISLES)]
sketch_run(NAME, BUILDERS, lambda X, Z: None, landmark=())


def movers_out():
    """Finds every recorded piece's faces in the finished meshes (same order in the painted ones: the build is deterministic) and
    writes movers.json: [{kind, region, m, ..., faces: {mesh: [face middles]}}]. (By place, not by number: bevels list their faces in
    another order now and then, found 2026-12-02.)"""
    from mathutils.kdtree import KDTree

    trees, out, lost = {}, [], 0
    for r in MOVERS:
        faces = {}
        for base, pts in r.pop("parts"):
            want = set()
            names = [o.name for o in bpy.data.objects if o.name == base or (o.name.startswith(base + "_") and o.name[len(base) + 1:].isdigit())]
            for nm in names:
                if nm not in trees:
                    me = bpy.data.objects[nm].data
                    kd = KDTree(len(me.vertices))
                    for v in me.vertices:
                        kd.insert(v.co, v.index)
                    kd.balance()
                    fv = {}
                    for p in me.polygons:
                        for i in p.vertices:
                            fv.setdefault(i, []).append(p.index)
                    trees[nm] = (kd, fv, me)
                kd, fv, me = trees[nm]
                ids = {i for q in pts for (_c, i, d) in (kd.find(q),) if d < 0.02}
                cand = {f for i in ids for f in fv.get(i, ())}
                want = {f for f in cand if all(i in ids for i in me.polygons[f].vertices)}
                if want:
                    faces.setdefault(nm, set()).update(want)
            lost += not names
        r["faces"] = {k: [[round(q, 3) for q in trees[k][2].polygons[f].center] for f in sorted(v)] for k, v in faces.items()}
        if r["faces"]:
            out.append(r)
    json.dump(out, open(os.path.join(OUT, "movers.json"), "w", encoding="utf-8"))
    from collections import Counter

    print("MOVERS", len(out), dict(Counter(r["kind"] for r in out)), "pieces with no mesh", lost, flush=True)


if DRY:
    movers_out()
