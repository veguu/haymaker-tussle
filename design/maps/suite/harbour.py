"""Map 3 of the suite, "The Frozen Harbour": THE MODELS AT MAP 1's BAR (map3-2, 2026-11-28).

    blender -b --factory-startup -P harbour.py -- <out folder> [--fast] [--no-render] --sample

THE STORY (owner 2026-11-28, Arena Maps "MAP 3"): a sky fishing town frozen in for winter round a HUGE lighthouse whose
turning lamp sweeps a beam across the arena. Light B, the snowy grey afternoon. The layout is harbour_layout.py (map3-1,
labelled stand-ins); this file builds the real models. First ONE island (`--sample`: the harbour town, NW), shown
beside a Map 1 island at the same camera (compare_render.py --snowy) before the rest (LESSONS: one small sample first).

Map 1's methods (meadow.py islands() and house(), quarry.py old_isle()): a top rolling over a lip (here a snow
cornice), a band under it (frozen earth), jumbled faceted rock bands tapering to a keel, a hidden core; buildings on a
stone plinth with bands at the joins, corner boards, openings with frames, sills and lintels, a heavy roof set a touch
crooked; everything PAINTED in the bake (props_kit.bake_paint). Snow on the roofs, ridges, sills, rock ledges and the
island top; the harbour's colours (red, teal, mustard, navy) on the houses and the boats; windows lit warm.
"""
import json
import math
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
# the suite's CIRCLE of 180 and spawns almost at the edge (0.9), as Map 1 and Map 2 (quarry.py patches base.py the same way)
RADIUS = 180.0
_p = os.path.join(_d, "base.py")
_src = open(_p, encoding="utf-8").read()
for _old, _new in (("A, B = 213.0, 176.0", "A, B = %r, %r" % (RADIUS, RADIUS)), ("SPAWN_SHARE = 0.65", "SPAWN_SHARE = 0.9")):
    assert _src.count(_old) == 1, "base.py changed: update harbour.py's patch of " + _old
    _src = _src.replace(_old, _new)
exec(compile(_src, _p, "exec"))  # noqa: S102
assert A == RADIUS and B == RADIUS, "the circle did not take"
_p = os.path.join(_d, "sketch_kit.py")
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))  # noqa: S102

NAME = "Harbour"
SAMPLE = "--sample" in sys.argv
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None  # map3-4: build just these islands

# map3-4 (2026-11-28): WHERE THE LIFE SITS, recorded as the islands are built, in Blender world coordinates, WITHOUT
# drawing from any rng (so the geometry is exactly as before). harbour_life.py reads it from landmarks.json "life".
LIFE_AT = DATA.setdefault("life", {})


# sharp-3 (2026-12-02): `--next`: the owner's new distance (floes, rookery, cliff, ice-breaker moved) and six new islands
# (harbour_more.py); the places are harbour_places.py's. Without it the build is the map as it stands in the place.
NEXT = {}
if "--next" in sys.argv:
    sys.path.insert(0, _d)
    import harbour_places

    NEXT = harbour_places.NEXT
    assert NEXT, "harbour_places.NEXT is empty"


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

# THE HARBOUR'S PALETTE (base, lit, shade), sRGB in. The light is a cool grey overcast (light B), so shades lean blue.
# Building colours are harbour_look.py's C (the layout and the sheets he picked from): red, teal, mustard, navy.
PAL.update(
    {
        "snow_top": (srgb(232, 238, 246), srgb(252, 253, 255), srgb(176, 190, 214)),
        "snow_path": (srgb(200, 210, 226), srgb(222, 230, 242), srgb(150, 162, 188)),  # packed lanes, worn grey-blue
        "ice_icicle": (srgb(190, 222, 238), srgb(236, 248, 255), srgb(120, 162, 196)),
        "stone_granite": (srgb(124, 130, 146), srgb(172, 178, 192), srgb(74, 80, 102)),
        "stone_deep": (srgb(98, 104, 122), srgb(140, 146, 164), srgb(60, 64, 86)),
        "soil": (srgb(94, 88, 90), srgb(128, 122, 122), srgb(58, 54, 62)),  # frozen earth under the snow
        "stone_wall": (srgb(158, 154, 150), srgb(198, 194, 188), srgb(100, 100, 112)),
        "stone_slate": (srgb(76, 82, 98), srgb(114, 120, 136), srgb(46, 50, 66)),
        "paint_red": (srgb(190, 52, 44), srgb(226, 96, 80), srgb(118, 34, 42)),
        "paint_teal": (srgb(52, 128, 132), srgb(94, 170, 170), srgb(30, 80, 94)),
        "paint_mustard": (srgb(214, 166, 60), srgb(240, 202, 112), srgb(146, 106, 46)),
        "paint_navy": (srgb(52, 70, 110), srgb(90, 110, 152), srgb(30, 40, 72)),
        "paint_white": (srgb(236, 234, 228), srgb(252, 250, 246), srgb(168, 172, 186)),
        "glass_lit": (srgb(255, 204, 128), srgb(255, 232, 180), srgb(220, 150, 84)),
        "bark_door": (srgb(70, 56, 50), srgb(104, 84, 72), srgb(44, 36, 36)),
        "bark_plank": (srgb(138, 108, 82), srgb(174, 142, 110), srgb(88, 66, 56)),
        "bark": (srgb(96, 74, 60), srgb(130, 102, 82), srgb(58, 44, 42)),
        "leaf_pine": (srgb(46, 84, 72), srgb(74, 116, 96), srgb(26, 52, 50)),
        # map3-3: the rest of the islands
        "ice_sheet": (srgb(178, 212, 230), srgb(228, 243, 252), srgb(118, 158, 196)),  # bays and lakes frozen over
        "ice_dark": (srgb(46, 70, 98), srgb(70, 98, 128), srgb(28, 44, 66)),  # holes cut in the ice
        "paint_fish": (srgb(150, 132, 114), srgb(190, 172, 150), srgb(96, 84, 78)),  # dried cod, darker than the snow
        "bark_log": (srgb(120, 90, 68), srgb(156, 122, 94), srgb(74, 54, 46)),  # log cabins, racks
        "bark_tar": (srgb(66, 58, 56), srgb(98, 88, 84), srgb(40, 36, 38)),  # the tarred smokehouse
    }
)
WALLS = ("paint_red", "paint_mustard", "paint_teal", "paint_navy", "paint_white")


def cone(r, h, seg=7, r2=0.0):
    """A cone (or a tapered post) standing on z = 0."""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2, depth=h, matrix=T(0, 0, h / 2))
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def icicle(ib, pts, radii, sides, rng):
    """An icicle: the tube as approved; on a `--next` build a plain four-sided point of the same length and width (the tubes were
    41,000 of the map's 271,000 triangles). The tube is still rolled, so every other piece keeps its place."""
    tube(ib, pts, radii, sides=sides, rng=rng)
    if not NEXT:
        return
    ib.clear()
    r, z0, z1 = radii[0], pts[0][2], pts[-1][2]
    top = [ib.verts.new((math.cos(a) * r, math.sin(a) * r, z0)) for a in (0.4, 1.97, 3.54, 5.11)]
    tip = ib.verts.new((0.0, 0.0, z1))
    for i in range(4):
        ib.faces.new((top[(i + 1) % 4], top[i], tip))


def flatlump(r, rng, squash=0.3, jitter=0.12):
    """A snow drift or cap: a squashed faceted lump, flat underneath (its foot at -r * squash * 0.35)."""
    return lump(r, rng, squash=squash, jitter=jitter, subdiv=1, flat_bottom=0.35)


# --- the island body: Map 1's, in snow ---------------------------------------------------------------------------
ISL = {}  # name -> Isle


def H(x, z):  # noqa: F811  (sketch_kit's H reads its flat registry; ours follows each island's snow, hill and ice)
    best = min(ISL.values(), key=lambda i: ((x - i.cx) / i.rx) ** 2 + ((z - i.cz) / i.rz) ** 2)
    return best.surf(*best.local(x, z))


class Isle:
    """One snow island in its own frame: local -y faces the arena (the front), u across, v front-to-back."""

    def __init__(self, name, cx, cz, rx, rz, top, depth, rng, region, hole=None, hill=0.0):
        cx, cz = NEXT.get(name, (cx, cz))
        self.name, self.cx, self.cz, self.rx, self.rz, self.top, self.depth, self.rng, self.reg = name, cx, cz, rx, rz, top, depth, rng, region
        self.hole, self.hill = hole, hill  # hole: the share of the outline that is ICE (a frozen bay or lake) inside a snowy shore
        self.yaw = facing(cx, cz, 0.0, 0.0)
        self.M = at(cx, cz, 0.0, self.yaw)
        self.Mi = self.M.inverted()
        s = sum(map(ord, name))
        self.shape = lambda a: 1.0 + 0.06 * math.sin(3 * a + s) + 0.035 * math.sin(5 * a + s * 0.7) + 0.02 * math.sin(9 * a + s * 1.3)
        isle(name, cx, cz, rx, rz, top, flat=(cx, cz, max(rx, rz) * 2.2, top))["yaw"] = self.yaw
        ISL[name] = self
        DATA.setdefault("isles", {})[name] = {"cx": cx, "cz": cz, "rx": rx, "rz": rz, "top": top, "hole": hole, "hill": hill, "M": _j(self.M),
                                             "lip": [_j(self.pt(*self.edge_at(i / 32 * math.tau), top + 0.4)) for i in range(32)]}

    def local(self, x, z):
        p = self.Mi @ W(x, z, 0.0)
        return p.x, p.y

    def ice_h(self):
        return self.top - 0.9

    def pt(self, u, v, h):
        return self.M @ Vector((u, v, h))

    def xz(self, u, v):
        p = self.M @ Vector((u, v, 0.0))
        return p.x, -p.y

    def f(self, u, v):
        """How far out (u, v) is: 1.0 on the outline."""
        a = math.atan2(v / self.rz, u / self.rx)
        return math.hypot(u / self.rx, v / self.rz) / self.shape(a)

    def surf(self, u, v):
        """The snow top's height at (u, v): a gentle dome, top + 0.8 at the middle (old_isle's), a hill if any; on the
        ice (inside `hole`) the flat ice."""
        f = self.f(u, v)
        if self.hole and f < self.hole:
            return self.ice_h()
        return self.top + 0.8 * (1.0 - min(1.0, f)) + self.hill * math.exp(-((f / 0.5) ** 2))

    def ring(self, f, h, n, wob=0.0, seed=0):
        return [self.M @ Vector((math.cos(i / n * math.tau) * self.rx * f * self.shape(i / n * math.tau),
                                 math.sin(i / n * math.tau) * self.rz * f * self.shape(i / n * math.tau),
                                 h + wob * math.sin(i * 1.7 + seed))) for i in range(n)]

    def edge_at(self, t, f=1.0):
        """Local (u, v) on the outline at angle t, scaled by f."""
        return math.cos(t) * self.rx * f * self.shape(t), math.sin(t) * self.rz * f * self.shape(t)


def _sheet(bm, rings):
    """Quads between successive rings (inner to outer, or down a side): one consistent winding, normals outward."""
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r1[i], r1[j]))
            bm.faces.new((r0[i], r1[j], r0[j]))


def snow_isle(I, element="Island", icicles=18, drifts=22):
    """Map 1's island body in snow: the snow top (a gentle dome) rolling over a CORNICE at the lip, a band of frozen
    earth under it, three bands of faceted granite stepping in to a keel with SNOW ON THEIR LEDGES, a hidden core,
    and clusters of icicles hanging from the cornice (where Map 2 hangs ivy)."""
    rng, top, n = I.rng, I.top, 64
    bm = bmesh.new()

    def sring(f, dh=0.0, wob=0.0, seed=0, absh=None):
        out = []
        for i in range(n):
            t = i / n * math.tau
            u, v = I.edge_at(t, f)
            fs = min(f, 1.0) if not I.hole else max(min(f, 1.0), I.hole + 0.001)
            uu, vv = I.edge_at(t, fs)
            h = absh if absh is not None else I.surf(uu, vv) + dh
            out.append(bm.verts.new(I.pt(u, v, h + wob * math.sin(i * 1.7 + seed))))
        return out

    if I.hole:  # a snowy shore round the ice: from just under the ice's edge up a bank, then the dome as usual
        h0 = I.hole
        rings = [sring(h0 - 0.01, absh=I.ice_h() - 0.15), sring(h0 + 0.03, 0.25, 0.2, 1)]
        rings += [sring(f) for f in (h0 + 0.12, h0 + (0.9 - h0) * 0.6) if f < 0.9] + [sring(0.9)]
    else:
        centre = bm.verts.new(I.pt(0, 0, I.surf(0, 0)))
        rings = [sring(f) for f in (0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.9)] if I.hill else [sring(f) for f in (0.25, 0.5, 0.75, 0.9)]
        for i in range(n):
            bm.faces.new((centre, rings[0][i], rings[0][(i + 1) % n]))
    # the cornice: the snow bulges past the edge and tucks under, uneven like a drift
    for f, dh, wob, seed in ((0.97, 0.0, 0.3, 1), (1.0, -0.7, 0.6, 2), (1.024, -2.8, 0.9, 3), (1.016, -5.2, 1.0, 4), (0.992, -6.6, 0.8, 5)):
        rings.append(sring(f, dh, wob, seed))
    _sheet(bm, rings)
    place(element, "snow_top", bm, Matrix(), I.reg)
    if I.hole:  # the ice: flat, a little under the shore's lip
        ib = bmesh.new()
        c = ib.verts.new(I.pt(0, 0, I.ice_h()))
        ir = [ib.verts.new(I.pt(*I.edge_at(i / n * math.tau, I.hole + 0.015), I.ice_h())) for i in range(n)]
        for i in range(n):
            ib.faces.new((c, ir[i], ir[(i + 1) % n]))
        place(element, "ice_sheet", ib, Matrix(), I.reg)
    # the frozen earth under the cornice
    sb = bmesh.new()
    band = [[sb.verts.new(c) for c in I.ring(f, top + h, n, wob=w, seed=s)] for f, h, w, s in ((0.995, -6.0, 0.8, 5), (0.975, -10.0, 1.4, 6), (0.95, -14.0, 2.0, 7))]
    _sheet(sb, band)
    place(element, "soil", sb, Matrix(), I.reg)
    # granite in three bands stepping in, then the keel (old_isle's rock), snow lying on the outer ledges
    size = min(I.rx, I.rz)
    base_h = top - 13.0
    for frac, drop, sz, key, snowy in ((0.86, 0.05, 0.28, "stone_granite", 0.45), (0.66, 0.3, 0.34, "stone_granite", 0.5), (0.42, 0.6, 0.4, "stone_deep", 0.0)):
        per = math.pi * (I.rx + I.rz) * frac
        cnt = max(5, int(per / (size * sz * 0.85) * 0.85))
        for k in range(cnt):
            a = (k + rng.uniform(-0.3, 0.3)) / cnt * math.tau
            ok = I.shape(a) * frac
            big = rng.uniform(0.6, 1.4)
            s3 = (size * sz * big * 1.3, size * sz * big * 1.15, size * sz * big * 1.4)
            cb = chunk(s3, rng, cuts=rng.randint(8, 11), bevel=0.0)
            foot = base_h - I.depth * drop - s3[2] * 0.6 + rng.uniform(-0.1, 0.1) * I.depth
            u, v = math.cos(a) * I.rx * ok, math.sin(a) * I.rz * ok
            place(element, key, cb, I.M @ T(u, v, foot) @ Rz(rng.uniform(0, 6.28)) @ Ry(rng.uniform(-0.2, 0.2)), I.reg)
            if rng.random() < snowy:  # snow on the ledge: a cap sunk into the stone's top, pushed a little outward
                r = s3[0] * rng.uniform(0.2, 0.28)
                out = Vector((math.cos(a), math.sin(a), 0.0)) * s3[0] * 0.08
                place(element, "snow_top", flatlump(r, rng, squash=0.42, jitter=0.18), I.M @ T(u + out.x, v + out.y, foot + s3[2] * 0.74), I.reg)
    for f2, d2 in ((0.55, 0.62), (0.3, 0.92)):
        cb = chunk((I.rx * f2 * 1.6, I.rz * f2 * 1.6, I.depth * 0.55), rng, cuts=13, bevel=0.0)
        place(element, "stone_deep", cb, I.M @ T(0, 0, base_h - I.depth * d2) @ Rz(rng.uniform(0, 6.28)), I.reg)
    core = bmesh.new()
    loops = [[core.verts.new(v) for v in I.ring(fr_, hh, 24)] for fr_, hh in ((0.93, top - 5.0), (0.7, base_h - I.depth * 0.3), (0.35, base_h - I.depth * 0.8))]
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    _sheet(core, loops)
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    place(element, "stone_deep", core, Matrix(), I.reg)
    # icicles hanging from the cornice in clusters, long enough to read from the arena
    for c in range(icicles):
        t0 = (c + rng.uniform(-0.3, 0.3)) / icicles * math.tau
        for q in range(rng.randint(4, 7)):
            t = t0 + q * rng.uniform(0.010, 0.018)
            u, v = I.edge_at(t, 1.012)
            L = rng.uniform(7.0, 21.0) * (1.0 if q % 2 else 0.55)
            ib = bmesh.new()
            icicle(ib, [(0, 0, 0.6), (0, 0, -L * 0.5), (0, 0, -L)], [rng.uniform(0.9, 1.4), 0.6, 0.08], 5, rng)
            place(element, "ice_icicle", ib, I.M @ T(u, v, top - 4.6), I.reg)
    # drifts on the top toward the edge, so the snow is uneven
    for k in range(drifts):
        a = rng.uniform(0, math.tau)
        f = rng.uniform(0.72, 0.93)
        u, v = I.edge_at(a, f)
        r = rng.uniform(6.0, 14.0)
        place(element, "snow_top", flatlump(r, rng, squash=0.22), I.M @ T(u, v, I.surf(u, v) - r * 0.22 * 0.2) @ Rz(a), I.reg)


# --- buildings: Map 1's house(), a Nordic harbour house with its gable to the front ------------------------------
def _window(el, frame, a, z0, hd, ww, wh, reg, sill_snow=True):
    """A window on the wall whose outward side is local -y at y = -hd: a white frame, a lit pane with a cross bar,
    a sill (snow on it) and a lintel."""
    place(el, "paint_white", bbox((ww + 1.1, 0.6, wh + 1.1), 0.0), frame @ T(a, -hd - 0.1, z0 - 0.55), reg)
    place(el, "glass_lit", bbox((ww, 0.6, wh), 0.0), frame @ T(a, -hd - 0.3, z0), reg)
    life("window", p=frame @ Vector((a, -hd - 0.62, z0 + wh / 2)), n=(frame.to_3x3() @ Vector((0, -1, 0))).normalized(), w=ww, h=wh, reg=reg)
    place(el, "paint_white", bbox((0.45, 0.5, wh), 0.0), frame @ T(a, -hd - 0.55, z0), reg)
    place(el, "paint_white", bbox((ww, 0.5, 0.45), 0.0), frame @ T(a, -hd - 0.55, z0 + wh * 0.55), reg)
    place(el, "paint_white", bbox((ww + 2.0, 1.6, 0.6), 0.0), frame @ T(a, -hd - 0.6, z0 - 1.15), reg)
    place(el, "paint_white", bbox((ww + 2.0, 1.1, 0.8), 0.0), frame @ T(a, -hd - 0.45, z0 + wh + 0.55), reg)
    if sill_snow:
        place(el, "snow_top", bbox((ww + 1.6, 1.3, 0.5), 0.0), frame @ T(a, -hd - 0.65, z0 - 0.55), reg)


def _roof(el, m, w, d, top, rise, rng, reg, over_l=2.0, over_d=1.8, th=1.6, icicles=True):
    """A gable roof with its ridge along local y: the gable volume, two slate slabs, two thick SNOW slabs that stop
    short of the eave (the dark slate edge shows), a snow roll on the ridge, a few icicles off the side eaves."""
    skew = Rz(rng.uniform(-0.025, 0.025))
    g = bmesh.new()
    L, D = w / 2 - 0.1, d / 2 - 0.1
    a = [g.verts.new((-L, -D, top)), g.verts.new((L, -D, top)), g.verts.new((0, -D, top + rise))]
    c = [g.verts.new((-L, D, top)), g.verts.new((L, D, top)), g.verts.new((0, D, top + rise))]
    g.faces.new((a[0], a[1], a[2]))
    g.faces.new((c[2], c[1], c[0]))
    g.faces.new((a[0], c[0], c[1], a[1]))
    g.faces.new((a[1], c[1], c[2], a[2]))
    g.faces.new((a[2], c[2], c[0], a[0]))
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    pitch = math.atan2(rise, w / 2)
    run_ = math.hypot(w / 2 + over_l, rise + over_l * rise / (w / 2))
    life("roof", m=m @ skew, w=w, d=d, top=top, rise=rise, over_l=over_l, over_d=over_d, reg=reg)
    for side in (-1, 1):
        r = T(side * (run_ / 2) * math.cos(pitch), 0, top + rise - (run_ / 2) * math.sin(pitch) + 0.2) @ Ry(side * pitch)
        place(el, "stone_slate", bbox((run_, d + 2 * over_d, th), 0.3), m @ skew @ r @ T(0, 0, -th / 2), reg)
        place(el, "snow_top", bbox((run_ - 1.4, d + 2 * over_d - 0.8, 1.9), 0.6), m @ skew @ r @ T(-side * 0.7, 0, th / 2 - 0.15), reg)
        if icicles:
            ex = side * (w / 2 + over_l - 0.4)
            ez = top - over_l * math.tan(pitch) - 0.2
            for k in range(rng.randint(3, 6)):
                y = rng.uniform(-d / 2, d / 2)
                ib = bmesh.new()
                ll = rng.uniform(1.6, 4.2)
                icicle(ib, [(0, 0, 0.3), (0, 0, -ll)], [0.45, 0.06], 4, rng)
                place(el, "ice_icicle", ib, m @ skew @ T(ex, y, ez), reg)
    ridge = bmesh.new()
    tube(ridge, [(0, -(d / 2 + over_d), top + rise + th * 0.7), (0, d / 2 + over_d, top + rise + th * 0.7)], [th * 1.0, th * 1.0], sides=6)
    place(el, "snow_top", ridge, m @ skew, reg)
    place(el, WALLS_KEY[0], g, m, reg)


WALLS_KEY = ["paint_white"]  # the gable volume's colour for the next _roof call (the house's walls)


def harbour_house(x, z, yaw, w, d, h1, h2, rng, walls, reg, el="Town", accent="paint_navy", chimney=True, side_windows=True, storeys=2):
    """A tall narrow harbour house, gable to the front (local -y): a stone plinth, clapboard walls in a harbour colour
    on two storeys (the upper one jettied out a little), white corner boards and bands at every join, a steep slate
    roof under thick snow, a chimney with a snow cap, a door with a lintel and a step, lit windows with frames, sills
    and lintels, a small window in the gable, drifts against the walls."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place(el, "stone_wall", bbox((w + 1.8, d + 1.8, 9.0), 0.4), m @ T(0, 0, -7.5), reg)
    place(el, walls, bbox((w, d, h1), 0.0), m @ T(0, 0, 1.5), reg)
    j = 0.35 if storeys > 1 else 0.0  # the jetty
    floors = [1.5 + h1 + 0.9 + k * (h2 + 0.9) for k in range(storeys - 1)]  # each upper floor's foot
    for z0 in floors:  # a band at the join, then the floor's walls
        place(el, "paint_white", bbox((w + 2 * j + 0.8, d + 2 * j + 0.8, 1.2), 0.3), m @ T(0, 0, z0 - 1.2), reg)
        place(el, walls, bbox((w + 2 * j, d + 2 * j, h2), 0.0), m @ T(0, 0, z0), reg)
    top = floors[-1] + h2 if floors else 1.5 + h1
    place(el, "paint_white", bbox((w + 2 * j + 1.0, d + 2 * j + 1.0, 1.0), 0.3), m @ T(0, 0, top - 0.7), reg)
    for sx in (-1, 1):
        for sy in (-1, 1):
            place(el, "paint_white", bbox((1.3, 1.3, h1 - 0.4), 0.0), m @ T(sx * (w / 2 + 0.05), sy * (d / 2 + 0.05), 1.5), reg)
            for z0 in floors:
                place(el, "paint_white", bbox((1.3, 1.3, h2), 0.0), m @ T(sx * (w / 2 + j + 0.05), sy * (d / 2 + j + 0.05), z0), reg)
    rise = w * rng.uniform(0.55, 0.68)
    WALLS_KEY[0] = walls
    _roof(el, m, w + 2 * j, d + 2 * j, top, rise, rng, reg)
    if chimney:
        cx, cy = (w / 2) * 0.45 * rng.choice((-1, 1)), d * rng.uniform(0.0, 0.25)
        ch = rise * (1 - abs(cx) / (w / 2)) + 5.0
        lean = Ry(rng.uniform(-0.05, 0.05))
        place(el, "stone_wall", bbox((3.4, 3.4, ch), 0.3, (0.88, 0.88)), m @ T(cx, cy, top - 1.0) @ lean, reg)
        place(el, "stone_wall", bbox((4.2, 4.2, 0.9), 0.2), m @ T(cx, cy, top - 1.0) @ lean @ T(0, 0, ch), reg)
        place(el, "snow_top", flatlump(2.4, rng, squash=0.45), m @ T(cx, cy, top - 1.0) @ lean @ T(0, 0, ch + 1.1), reg)
        life("chimney", p=m @ T(cx, cy, top - 1.0) @ lean @ Vector((0, 0, ch + 1.6)), reg=reg)
    # the front: door, step, windows on both floors, a small window in the gable
    du = rng.choice((-1, 1)) * w * 0.22
    life("door", p=m @ Vector((du, -d / 2 - 4.0, 0.0)), n=(m.to_3x3() @ Vector((0, -1, 0))).normalized(), reg=reg)
    place(el, accent, bbox((4.4, 0.8, 7.6), 0.0), m @ T(du, -d / 2 - 0.2, 1.5), reg)
    place(el, "paint_white", bbox((6.2, 1.2, 1.0), 0.0), m @ T(du, -d / 2 - 0.35, 9.3), reg)
    place(el, "stone_wall", bbox((6.4, 2.8, 1.2), 0.0), m @ T(du, -d / 2 - 1.2, 0.4), reg)
    place(el, "snow_top", flatlump(2.6, rng, squash=0.35), m @ T(du + rng.choice((-1, 1)) * 4.6, -d / 2 - 1.4, 1.0), reg)
    _window(el, m, -du * 1.15, 5.0, d / 2, 3.6, 4.0, reg)
    for z0 in floors:
        for a in (-w * 0.24, w * 0.24):
            _window(el, m, a, z0 + 2.6, d / 2 + j, 3.4, 4.4, reg)
    gw = 2.6 if floors else 3.4  # a one-storey cottage lives in its roof: a bigger gable window
    _window(el, m, 0.0, top + rise * 0.3, d / 2 + j - 0.1, gw, gw + 0.6, reg, sill_snow=not floors)
    if side_windows:
        for s in (-1, 1):
            fr = m @ Rz(s * math.pi / 2)
            for a in (-d * 0.22, d * 0.22):
                _window(el, fr, a, 5.0, w / 2, 3.2, 4.0, reg)
                for z0 in floors:
                    _window(el, fr, a, z0 + 2.6, w / 2 + j, 3.2, 4.0, reg)
    for k in range(2):  # drifts against the walls
        s = rng.choice((-1, 1))
        r = rng.uniform(3.4, 5.4)
        place(el, "snow_top", flatlump(r, rng, squash=0.42), m @ T(s * (w / 2 + 0.8), rng.uniform(-d / 2, d / 2), 0.6) @ Rz(rng.uniform(0, 3)), reg)


def chapel(x, z, yaw, rng, reg, el="Town"):
    """The town's chapel at the back, its tower to the front so the spire is the tallest thing in town: a white
    nave on a plinth with tall lit windows, a slate roof under snow, a white tower with bands, a dark belfry, a navy
    spire and a mustard ball on top."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    w, d, h = 26.0, 44.0, 20.0
    place(el, "stone_wall", bbox((w + 2.0, d + 2.0, 9.0), 0.4), m @ T(0, 0, -7.0), reg)
    place(el, "paint_white", bbox((w, d, h), 0.0), m @ T(0, 0, 2.0), reg)
    place(el, "paint_white", bbox((w + 1.2, d + 1.2, 1.1), 0.3), m @ T(0, 0, 2.0 + h - 0.8), reg)
    for sx in (-1, 1):
        for sy in (-1, 1):
            place(el, "stone_wall", bbox((1.8, 1.8, h), 0.0), m @ T(sx * (w / 2 + 0.1), sy * (d / 2 + 0.1), 2.0), reg)
    WALLS_KEY[0] = "paint_white"
    _roof(el, m, w, d, 2.0 + h, w * 0.62, rng, reg, over_l=2.2, over_d=1.2)
    for s in (-1, 1):
        fr = m @ Rz(s * math.pi / 2)
        for a in (-d * 0.3, 0.0, d * 0.3):
            _window(el, fr, a, 7.0, w / 2, 3.6, 9.0, reg)
    # the tower, standing out of the front
    tw, th_ = 13.0, 52.0
    ty = -d / 2 - tw / 2 + 1.0
    place(el, "stone_wall", bbox((tw + 2.0, tw + 2.0, 9.0), 0.4), m @ T(0, ty, -7.0), reg)
    place(el, "paint_white", bbox((tw, tw, th_), 0.0, (0.96, 0.96)), m @ T(0, ty, 2.0), reg)
    for zb in (21.0, th_ + 0.5):
        place(el, "paint_navy", bbox((tw + 1.4, tw + 1.4, 1.3), 0.3), m @ T(0, ty, zb), reg)
    place(el, "snow_top", bbox((tw + 1.0, tw + 1.0, 0.8), 0.4), m @ T(0, ty, th_ + 1.8), reg)
    for s in range(4):  # the belfry openings, dark louvres
        fr = m @ T(0, ty, 0) @ Rz(s * math.pi / 2)
        place(el, "bark_door", bbox((4.4, 0.8, 7.0), 0.0), fr @ T(0, -tw * 0.48 - 0.3, th_ - 11.0), reg)
        place(el, "paint_white", bbox((6.2, 1.4, 0.8), 0.0), fr @ T(0, -tw * 0.48 - 0.4, th_ - 11.8), reg)
    _window(el, m @ T(0, ty, 0), 0.0, 24.0, tw * 0.48, 3.0, 7.0, reg)
    place(el, "paint_navy", bbox((5.6, 0.8, 9.0), 0.0), m @ T(0, ty - tw / 2 - 0.2, 2.0), reg)  # the door
    place(el, "paint_white", bbox((7.4, 1.2, 1.0), 0.0), m @ T(0, ty - tw / 2 - 0.3, 11.0), reg)
    place(el, "stone_wall", bbox((8.0, 3.0, 1.2), 0.0), m @ T(0, ty - tw / 2 - 1.4, 0.4), reg)
    spire = cone(tw * 0.68, 36.0, seg=4)
    place(el, "paint_navy", spire, m @ T(0, ty, th_ + 1.8) @ Rz(math.pi / 4), reg)
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=1, radius=1.3)
    place(el, "paint_mustard", ball, m @ T(0, ty, th_ + 1.8 + 36.4), reg)
    place(el, "paint_navy", rod(Vector((0, 0, 0)), Vector((0, 0, 4.0)), 0.25, 4), m @ T(0, ty, th_ + 1.8 + 37.4), reg)


# --- small things: pines, the quay, boats, lamps, crates ---------------------------------------------------------
def snow_pine(x, z, s, rng, reg, y=None, el="Trees"):
    """A snowy pine: a short trunk under four stacked tiers, each tier's upper half white (a snow cone over it)."""
    y = H(x, z) if y is None else y
    m = Matrix.Translation(W(x, z, y)) @ Rz(rng.uniform(0, 6.28))
    b = bmesh.new()
    tube(b, [(0, 0, -1.0), (0, 0, 7.0 * s)], [1.3 * s, 1.0 * s], sides=5, rng=rng)
    place(el, "bark", b, m, reg)
    zb = 4.5 * s
    for k in range(4):
        r, h = (11.0 - k * 2.3) * s * rng.uniform(0.92, 1.08), 10.5 * s
        tilt = Rx(rng.uniform(-0.04, 0.04)) @ Ry(rng.uniform(-0.04, 0.04))
        place(el, "leaf_pine", cone(r, h, 7), m @ T(0, 0, zb) @ tilt, reg)
        place(el, "snow_top", cone(r * 0.57, h * 0.53, 7), m @ T(0, 0, zb + h * 0.47) @ tilt, reg)
        zb += h * 0.58
    life("pine", p=m @ Vector((0, 0, zb - h * 0.58 + h)), s=s, reg=reg)


def lamp_post(x, z, rng, reg, el="Town"):
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y))
    place(el, "paint_navy", rod(Vector((0, 0, -0.5)), Vector((0, 0, 11.0)), 0.4, 5), m, reg)
    place(el, "paint_navy", bbox((2.6, 2.6, 0.5), 0.0), m @ T(0, 0, 10.6), reg)
    place(el, "glass_lit", bbox((1.9, 1.9, 2.4), 0.0), m @ T(0, 0, 11.1), reg)
    life("lamp", p=m @ Vector((0, 0, 12.3)), reg=reg)
    place(el, "paint_navy", bbox((2.8, 2.8, 0.6), 0.0, (0.5, 0.5)), m @ T(0, 0, 13.5), reg)
    place(el, "snow_top", flatlump(1.3, rng, squash=0.4), m @ T(0, 0, 14.2), reg)


def crates(x, z, yaw, rng, reg, el="Town"):
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    for k in range(rng.randint(2, 4)):
        px, py = (k % 2) * 5.6 - 2.8, (k // 2) * 5.6
        place(el, "bark_plank", bbox((5.0, 5.0, 5.0), 0.3), m @ T(px, py, 0) @ Rz(rng.uniform(-0.15, 0.15)), reg)
        place(el, "snow_top", bbox((5.0, 5.0, 0.7), 0.3), m @ T(px, py, 5.0), reg)
    if rng.random() < 0.6:
        place(el, "bark_plank", bbox((5.0, 5.0, 5.0), 0.3), m @ T(0, 0.3, 5.7) @ Rz(0.3), reg)
        place(el, "snow_top", bbox((5.0, 5.0, 0.8), 0.3), m @ T(0, 0.3, 10.7) @ Rz(0.3), reg)


def upturned_boat(x, z, yaw, rng, reg, colour, el="Town"):
    """A rowing boat hauled up for winter, keel up on two trestles, snow along its keel, a white band at the
    gunwale."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    for tx in (-4.5, 4.5):
        for s in (-1, 1):
            place(el, "bark", rod(Vector((tx, s * 2.0, -0.5)), Vector((tx, s * 0.6, 3.4)), 0.35, 4), m, reg)
        place(el, "bark", bbox((1.0, 5.2, 0.8), 0.0), m @ T(tx, 0, 3.0), reg)
    hull = lump(1.0, rng, squash=1.0, jitter=0.0, subdiv=2, flat_bottom=0.0)
    for v in hull.verts:
        ox = v.co.x
        v.co.z = max(0.0, v.co.z) * 3.8
        v.co.x = ox * 8.5
        v.co.y *= 3.3 * (1.0 - 0.55 * ox * ox)  # narrower toward bow and stern
    place(el, colour, hull, m @ T(0, 0, 3.6), reg)
    place(el, "paint_white", bbox((17.0, 5.6, 0.5), 0.0, (1.0, 1.0)), m @ T(0, 0, 3.4), reg)
    place(el, "snow_top", flatlump(1.0, rng, squash=0.5, jitter=0.08), m @ T(0, 0, 7.2) @ Matrix.Diagonal((6.5, 2.1, 1.0, 1.0)), reg)


def quay(I, t0, t1, rng, reg, el="Town"):
    """The town's quay along the arena-facing edge: planks laid across the edge on a snow-cleared deck, a timber
    beam closing the edge over the cornice, bollards with snow caps, snow drifted on the land side."""
    n_planks = int((t1 - t0) * I.rz * 1.05 / 2.7)
    for k in range(n_planks):
        t = t0 + (k + 0.5) / n_planks * (t1 - t0)
        ui, vi = I.edge_at(t, 0.86)
        uo, vo = I.edge_at(t, 1.0)
        c = Vector(((ui + uo) / 2, (vi + vo) / 2))
        r = Vector((uo - ui, vo - vi))
        ang = math.atan2(r.y, r.x) - math.pi / 2
        place(el, "bark_plank", bbox((2.45, r.length + 0.4, 0.7), 0.0), I.M @ T(c.x, c.y, I.top + 0.25) @ Rz(ang + rng.uniform(-0.02, 0.02)), reg)
    # the edge beam, in pieces along the outline
    nb = int((t1 - t0) * I.rz * 1.05 / 12.0)
    for k in range(nb):
        ta, tb = t0 + k / nb * (t1 - t0), t0 + (k + 1) / nb * (t1 - t0)
        a, b = Vector(I.edge_at(ta, 1.002)), Vector(I.edge_at(tb, 1.002))
        c = (a + b) / 2
        ang = math.atan2((b - a).y, (b - a).x)
        place(el, "bark_plank", bbox(((b - a).length + 0.3, 1.4, 3.1), 0.2), I.M @ T(c.x, c.y, I.top - 2.15) @ Rz(ang), reg)
    for k in range(int((t1 - t0) * I.rz * 1.05 / 26.0)):  # bollards
        t = t0 + (k + 0.5) / int((t1 - t0) * I.rz * 1.05 / 26.0) * (t1 - t0)
        u, v = I.edge_at(t, 0.975)
        place(el, "paint_navy", cone(1.3, 3.2, 7, r2=1.0), I.M @ T(u, v, I.top + 0.8), reg)
        place(el, "snow_top", flatlump(1.25, rng, squash=0.45), I.M @ T(u, v, I.top + 4.2), reg)
    for k in range(int((t1 - t0) * 6)):  # snow drifted along the land side of the deck
        t = rng.uniform(t0, t1)
        u, v = I.edge_at(t, rng.uniform(0.85, 0.87))
        r = rng.uniform(2.2, 3.6)
        place(el, "snow_top", flatlump(r, rng, squash=0.3), I.M @ T(u, v, I.top + 0.6) @ Rz(t), reg)


def lane(I, points, width, reg, el="Town", key="snow_path", lift=0.14):
    """A packed-snow lane over the island's top: a ribbon of quads along `points` (local u, v), a hair above the snow."""
    pts = []
    for a, b in zip(points, points[1:]):
        seg = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 6.0))
        for s in range(seg):
            pts.append((a[0] + (b[0] - a[0]) * s / seg, a[1] + (b[1] - a[1]) * s / seg))
    pts.append(points[-1])
    life("lane", pts=[I.pt(u, v, I.surf(u, v) + lift) for u, v in pts], w=width, reg=reg)
    bm = bmesh.new()
    rows = []
    for i, (u, v) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        row = []
        for s in (-1, 1):
            pu, pv = u + nx * s * width / 2, v + ny * s * width / 2
            row.append(bm.verts.new(I.pt(pu, pv, I.surf(pu, pv) + lift)))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
    _orient_up(bm)
    place(el, key, bm, Matrix(), reg)


def _orient_up(bm):
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.normal_update()


# --- NW: THE HARBOUR TOWN (the sample) ----------------------------------------------------------------------------
TOWN = dict(cx=-470.0, cz=-430.0, rx=180.0, rz=138.0, top=80.0, depth=150.0)  # harbour_layout.py's spot


def harbour_town():
    """The harbour town: a waterfront row of tall gabled houses in the harbour's colours facing the arena across the
    quay, a second row behind on the lane, the chapel's spire at the back as the town's tallest point, snowy pines
    round the back and sides, lamps along the lane, boats hauled up and crates on the quay."""
    rng = random.Random(3101)
    reg = "Town"
    I = Isle("Town", TOWN["cx"], TOWN["cz"], TOWN["rx"], TOWN["rz"], TOWN["top"], TOWN["depth"], rng, reg)
    snow_isle(I)
    front = -math.pi / 2  # local -v is the arena side
    quay(I, front - 0.62, front + 0.62, rng, reg)
    # the waterfront row, gables to the arena, shoulder to shoulder in the harbour's colours
    row1 = (("paint_red", 2), ("paint_mustard", 3), ("paint_teal", 2), ("paint_white", 1), ("paint_navy", 3), ("paint_red", 2), ("paint_mustard", 2))
    u = -98.0
    for k, (col, st) in enumerate(row1):
        w = rng.uniform(19.0, 23.0) + (3.0 if st == 1 else 0.0)
        u += w / 2
        d = rng.uniform(25.0, 30.0)
        v = -66.0 + rng.uniform(-5.0, 5.0) + 0.0004 * u * u
        x, z = I.xz(u, v)
        harbour_house(x, z, I.yaw + rng.uniform(-0.06, 0.06), w, d, rng.uniform(12.5, 14.5), rng.uniform(10.0, 12.0), rng, col, reg,
                      accent=("paint_navy" if col != "paint_navy" else "paint_white"), chimney=k % 3 != 1, side_windows=k in (0, 6), storeys=st)
        u += w / 2 + rng.uniform(3.0, 6.5)
    # the second row, on the far side of the lane, looser and turned a little
    for k, (u, v, col) in enumerate(((-118, 8, "paint_teal"), (-70, 2, "paint_red"), (16, 14, "paint_mustard"), (64, 4, "paint_navy"), (112, 12, "paint_red"))):
        x, z = I.xz(u + rng.uniform(-4, 4), v)
        w = rng.uniform(18.0, 22.0)
        harbour_house(x, z, I.yaw + rng.uniform(-0.18, 0.18), w, rng.uniform(22.0, 27.0), rng.uniform(12.0, 14.0), rng.uniform(9.5, 12.0), rng, col, reg,
                      accent=("paint_white" if col == "paint_navy" else "paint_navy"), side_windows=False)
    # the chapel at the back, its spire the town's landmark
    x, z = I.xz(-28.0, 62.0)
    chapel(x, z, I.yaw + 0.06, rng, reg)
    # lanes: the long lane between the rows, and one up to the chapel's door
    lane(I, [(-150, -30), (-80, -33), (0, -30), (80, -34), (150, -28)], 11.0, reg)
    lane(I, [(-28, -30), (-30, 0), (-28, 26)], 8.0, reg)
    lane(I, [I.edge_at(front - 0.6 + k * 0.15, 0.79) for k in range(9)], 12.0, reg)  # the waterfront street
    for k, uu in enumerate((-128, -24, 84)):
        x, z = I.xz(uu, -38.0 + (k % 2) * 16.0)
        lamp_post(x, z, rng, reg)
    for k in range(5):  # along the waterfront, between the street and the quay
        u, v = I.edge_at(front - 0.5 + k * 0.25, 0.845)
        x, z = I.xz(u, v)
        lamp_post(x, z, rng, reg)
    # the quay: two boats hauled up, crates, barrels
    for (uu, col, yawd) in ((-62, "paint_teal", 0.12), (54, "paint_red", -0.1)):
        tt = front + uu / I.rz * 0.55
        u, v = I.edge_at(tt, 0.905)
        x, z = I.xz(u, v)
        upturned_boat(x, z, I.yaw + yawd - (tt - front), rng, reg, col)
    for uu in (-104, -10, 96):
        tt = front + uu / I.rz * 0.55
        u, v = I.edge_at(tt, 0.9)
        x, z = I.xz(u, v)
        crates(x, z, I.yaw + rng.uniform(-0.4, 0.4), rng, reg)
    # snowy pines round the back and the sides
    taken = []
    for k in range(26):
        for _ in range(30):
            a = rng.uniform(-0.15 * math.pi, 1.15 * math.pi) if k < 20 else rng.choice((rng.uniform(-0.55, -0.25), rng.uniform(math.pi + 0.25, math.pi + 0.55))) * 1.0
            f = rng.uniform(0.62, 0.9)
            u, v = I.edge_at(a, f)
            if abs(u - (-28)) < 30 and abs(v - 50) < 42:  # the chapel
                continue
            if any(math.hypot(u - p, v - q) < 17 for p, q in taken):
                continue
            if v < 22 and abs(u) < 135:  # the rows and the lane
                continue
            taken.append((u, v))
            x, z = I.xz(u, v)
            snow_pine(x, z, rng.uniform(1.0, 1.55), rng, reg, y=I.surf(u, v) - 0.3)
            break
    DATA["sample"] = {"island": "Town", "x": TOWN["cx"], "z": TOWN["cz"], "top": TOWN["top"]}




# --- map3-3 (2026-11-28): EVERY ISLAND IN THE APPROVED LOOK, PACKED, EACH ITS OWN JOB ----------------------------
# Owner: "Approved, do every island" (the town) and, on the layout, "are you gonna add more to the islands??? if not
# please do so" (my reading: every island packed with its own job's detail like the town; the layout's spots kept).
# Spots and jobs are harbour_layout.py's (Blender x, y there -> arena-local x, z = -y here).
PAL.update(
    {
        "paint_brick": (srgb(156, 76, 60), srgb(192, 112, 92), srgb(98, 46, 44)),
        "paint_ochre": (srgb(190, 140, 82), srgb(224, 178, 118), srgb(126, 88, 58)),
    }
)


def disc(r, h, seg=12):
    return cone(r, h, seg, r2=r)


def fence(I, pts, reg, el="Town", key="paint_white", step=4.0, hgt=3.6):
    """A low picket fence along local (u, v) points: posts every `step`, two rails."""
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        n = max(1, int(L / step))
        for k in range(n + 1):
            u, v = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            place(el, key, bbox((0.6, 0.6, hgt), 0.0), I.M @ T(u, v, I.surf(u, v) - 0.6), reg)
        for zr in (1.2, hgt - 0.9):
            u, v = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            place(el, key, bbox((L, 0.4, 0.5), 0.0), I.M @ T(u, v, I.surf(u, v) - 0.6 + zr) @ Rz(ang), reg)


def outcrops(I, n, rng, reg, f=(0.55, 0.88), size=(7.0, 14.0), el="Island"):
    """Granite boulders breaking through the snow on top, each with snow on its crown."""
    for k in range(n):
        a = rng.uniform(0, math.tau)
        u, v = I.edge_at(a, rng.uniform(*f))
        s = rng.uniform(*size)
        y = I.surf(u, v) - s * 0.35
        cb = chunk((s, s * 0.8, s * 0.9), rng, cuts=9, bevel=0.0)
        crown = max(vv.co.z for vv in cb.verts)  # seat the snow on this stone's real top (map3-3: a cap floated)
        place(el, "stone_granite", cb, I.M @ T(u, v, y) @ Rz(rng.uniform(0, 6.28)), reg)
        place(el, "snow_top", flatlump(s * 0.3, rng, squash=0.4), I.M @ T(u, v, y + crown - 0.6), reg)


def pines_on(I, n, rng, reg, avoid=(), f=(0.35, 0.9), s=(1.0, 1.6), gap=15.0, arc=None):
    """Snowy pines scattered over the island's snow (never on the ice), clear of `avoid` circles (u, v, r)."""
    taken, put = [], 0
    for _ in range(n * 25):
        if put >= n:
            break
        a = rng.uniform(*arc) if arc else rng.uniform(0, math.tau)
        u, v = I.edge_at(a, rng.uniform(*f))
        if I.hole and I.f(u, v) < I.hole + 0.06:
            continue
        if any(math.hypot(u - p, v - q) < r for p, q, r in avoid) or any(math.hypot(u - p, v - q) < gap for p, q in taken):
            continue
        taken.append((u, v))
        x, z = I.xz(u, v)
        snow_pine(x, z, rng.uniform(*s), rng, reg, y=I.surf(u, v) - 0.3)
        put += 1


def barrel(I, u, v, rng, reg, el="Town", y=None):
    y = I.surf(u, v) if y is None else y
    m = I.M @ T(u, v, y - 0.2)
    place(el, "bark_plank", cone(2.0, 4.8, 8, r2=2.0), m, reg)
    for zb in (1.0, 3.4):
        place(el, "paint_navy", cone(2.12, 0.45, 8, r2=2.12), m @ T(0, 0, zb), reg)
    place(el, "snow_top", flatlump(1.7, rng, squash=0.35), m @ T(0, 0, 4.9), reg)


def sled(I, u, v, yaw, rng, reg, el="Town", load=True):
    m = I.M @ T(u, v, I.surf(u, v)) @ Rz(yaw)
    for s in (-1, 1):
        place(el, "bark", rod(Vector((-4.0, s * 1.8, 0.3)), Vector((4.2, s * 1.8, 0.3)), 0.25, 4), m, reg)
        place(el, "bark", rod(Vector((4.2, s * 1.8, 0.3)), Vector((5.2, s * 1.8, 1.4)), 0.25, 4), m, reg)
        for px in (-2.8, 2.6):
            place(el, "bark", rod(Vector((px, s * 1.8, 0.3)), Vector((px, s * 1.6, 1.5)), 0.22, 4), m, reg)
    place(el, "bark_plank", bbox((8.4, 4.2, 0.4), 0.0), m @ T(0, 0, 1.4), reg)
    if load:
        place(el, "bark_plank", bbox((3.4, 3.0, 2.4), 0.2), m @ T(-1.4, 0, 1.8), reg)
        place(el, "snow_top", bbox((3.4, 3.0, 0.5), 0.2), m @ T(-1.4, 0, 4.2), reg)


def pennant(m, h, reg, el="Town", key="paint_red"):
    """A little flag on a pole top (tip-ups, the flagpole): a flat triangle."""
    k = 2.2 if h > 10 else 1.0
    b = bmesh.new()
    tri = [(0, h), (0, h - 1.6 * k), (2.6 * k, h - 0.8 * k)]
    fr = [b.verts.new((x, -0.06, z)) for x, z in tri]
    bk = [b.verts.new((x, 0.06, z)) for x, z in tri]
    b.faces.new(fr)
    b.faces.new(list(reversed(bk)))
    for i in range(3):
        j = (i + 1) % 3
        b.faces.new((fr[i], bk[i], bk[j], fr[j]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    place(el, key, b, m, reg)
    life("pennant", m=m, h=h, k=k, key=key, reg=reg)


# ---------------------------------------------------------------------------------- N: THE LIGHTHOUSE ROCK (landmark)
LAMP_Y = 418.0  # the lamp's height (harbour_layout.py's beam rig turns about (0, 640, 418) in Blender)


def lighthouse_isle():
    """The landmark: a huge banded lighthouse on a granite rock, its lantern lit, the keeper's red cottage behind a
    white fence, a store shed, a flagpole, boulders and pines."""
    rng = random.Random(3301)
    I = Isle("Lighthouse", 0.0, -640.0, 112.0, 102.0, 46.0, 150.0, rng, "Lighthouse")
    snow_isle(I, icicles=14, drifts=14)
    reg, el = I.reg, "Town"
    base = I.surf(0, 0)
    x, z = I.xz(0, 0)
    m = Matrix.Translation(W(x, z, base)) @ Rz(I.yaw)
    # the octagonal stone plinth with the door to the front
    place(el, "stone_wall", cone(34.0, 18.0, 8, r2=31.0), m @ T(0, 0, -6.0) @ Rz(math.pi / 8), reg)
    place(el, "snow_top", cone(31.6, 1.2, 8, r2=29.5), m @ T(0, 0, 11.6) @ Rz(math.pi / 8), reg)
    ap = lambda zz: 0.924 * (34.0 - 3.0 * (zz + 6.0) / 18.0)  # noqa: E731  (the plinth's front face, apothem)
    place(el, "paint_navy", bbox((6.4, 1.0, 10.0), 0.0), m @ T(0, -ap(5.0) - 0.25, 0.4), reg)
    place(el, "paint_white", bbox((8.6, 1.4, 1.2), 0.0), m @ T(0, -ap(10.5) - 0.35, 10.4), reg)
    for k, (dz, dy) in enumerate(((-0.4, 1.7), (-1.2, 3.6))):
        place(el, "stone_wall", bbox((10.0 + k * 2, 2.2, 1.0), 0.0), m @ T(0, -ap(0) - dy, dz), reg)
    # the tower: twelve red and white bands tapering up, lit windows spiralling round it
    z0, lan0 = 12.0, LAMP_Y - base - 11.0
    gal = lan0 - 3.0
    rb, rt = 27.0, 18.5
    rr = lambda zz: rb + (rt - rb) * (zz - z0) / (gal - z0)  # noqa: E731
    nb = 12
    for k in range(nb):
        za, zb = z0 + (gal - z0) * k / nb, z0 + (gal - z0) * (k + 1) / nb
        place(el, "paint_red" if k % 2 else "paint_white", cone(rr(za), zb - za, 16, r2=rr(zb)), m @ T(0, 0, za), reg)
    for k in range(9):
        zz = z0 + 26.0 + k * (gal - z0 - 56.0) / 8
        _window(el, m @ Rz(k * 2.4), 0.0, zz, rr(zz + 2.0) - 0.4, 2.6, 4.2, reg, sill_snow=k % 2 == 0)
    # the gallery on corbels, a railing, snow on its deck
    R = rr(gal) + 8.5
    place(el, "paint_navy", cone(rr(gal) + 0.4, 6.0, 16, r2=R), m @ T(0, 0, gal - 8.6), reg)
    place(el, "paint_navy", disc(R, 2.6, 16), m @ T(0, 0, gal - 2.6), reg)
    place(el, "snow_top", cone(R - 0.3, 0.7, 16, r2=R - 1.2), m @ T(0, 0, gal), reg)
    life("owl_perch", p=m @ Vector((0, -(R - 0.6), gal + 5.4)), what="gallery rail, facing the arena", reg=reg)
    for k in range(24):
        a = k / 24 * math.tau
        place(el, "paint_navy", rod(Vector((math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 0.0)), Vector((math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 5.0)), 0.3, 4), m @ T(0, 0, gal), reg)
    place(el, "paint_navy", hoop(R - 0.6, 0.35, sides=4, n=24), m @ T(0, 0, gal + 5.0) @ Rx(math.pi / 2), reg)
    # the lantern room: lit glass between navy mullions, a red dome, a mustard ball and a vane
    lr, lh = 12.5, 22.0
    place(el, "paint_navy", cone(rr(gal) - 1.0, 3.0, 12, r2=lr + 0.6), m @ T(0, 0, gal), reg)
    place(el, "glass_lit", disc(lr, lh, 12), m @ T(0, 0, lan0), reg)
    for k in range(12):
        a = (k + 0.5) / 12 * math.tau
        place(el, "paint_navy", rod(Vector((math.cos(a) * (lr + 0.2), math.sin(a) * (lr + 0.2), 0.0)), Vector((math.cos(a) * (lr + 0.2), math.sin(a) * (lr + 0.2), lh)), 0.45, 4), m @ T(0, 0, lan0), reg)
    place(el, "paint_navy", disc(lr + 1.3, 1.6, 12), m @ T(0, 0, lan0 + lh), reg)
    place(el, "paint_red", cone(lr + 1.0, 13.0, 12, r2=3.0), m @ T(0, 0, lan0 + lh + 1.6), reg)
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=1, radius=2.2)
    place(el, "paint_mustard", ball, m @ T(0, 0, lan0 + lh + 16.0), reg)
    place(el, "paint_navy", rod(Vector((0, 0, 0)), Vector((0, 0, 8.0)), 0.35, 4), m @ T(0, 0, lan0 + lh + 17.5), reg)
    place(el, "paint_navy", bbox((5.0, 0.3, 1.6), 0.0), m @ T(1.8, 0, lan0 + lh + 22.5), reg)
    DATA["lamp"] = {"x": x, "z": z, "y": LAMP_Y}
    # the keeper's cottage and its fence, a store shed, a flagpole
    cx, cz = I.xz(60.0, 18.0)
    harbour_house(cx, cz, I.yaw - 0.35, 18.0, 22.0, 12.0, 0.0, rng, "paint_red", reg, accent="paint_navy", storeys=1, side_windows=True)
    fence(I, [(40, -8), (82, -14), (88, 30), (66, 46)], reg)
    sx, sz = I.xz(-58.0, 34.0)
    harbour_house(sx, sz, I.yaw + 0.5, 13.0, 15.0, 9.0, 0.0, rng, "paint_navy", reg, accent="paint_white", storeys=1, chimney=False, side_windows=False)
    fu, fv = -40.0, -52.0
    place(el, "paint_white", rod(Vector((0, 0, -1)), Vector((0, 0, 34.0)), 0.5, 5), I.M @ T(fu, fv, I.surf(fu, fv)), reg)
    pennant(I.M @ T(fu, fv, I.surf(fu, fv)), 33.5, reg)
    lane(I, [(0, -ap(0) - 4), (-4, -60), (6, -88)], 7.0, reg)
    outcrops(I, 9, rng, reg, f=(0.6, 0.9), size=(8.0, 16.0))
    pines_on(I, 8, rng, reg, avoid=((0, 0, 44), (60, 18, 24), (-58, 34, 16), (fu, fv, 8), (0, -70, 14)), f=(0.5, 0.88))
    for k in range(3):
        barrel(I, -48.0 + k * 4.4, 46.0 + (k % 2) * 3.0, rng, reg)


# ---------------------------------------------------------------------------------- NE: THE FROZEN BAY (the fleet iced in)
def fishing_boat(x, z, y, yaw, rng, reg, colour, el="Town", L=26.0, B=8.8, k=1.3):
    """A fishing boat frozen in the bay: a round-bottomed hull in a harbour colour (sunk to its waterline in the ice),
    a white wheelhouse with lit windows and a snowy roof, a mast and boom, floats on the cabin side, snow on deck,
    broken ice heaped at its sides."""
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw) @ Ry(rng.uniform(-0.05, 0.05)) @ Rx(rng.uniform(-0.05, 0.05)) @ Matrix.Scale(k, 4)
    hull = bmesh.new()
    bmesh.ops.create_icosphere(hull, subdivisions=2, radius=1.0)
    for v in hull.verts:
        ox = v.co.x
        v.co.z = v.co.z * (0.06 if v.co.z > 0 else 1.0) * 5.4
        v.co.x = ox * L / 2
        v.co.y *= B / 2 * (1.0 - 0.5 * max(0.0, ox) ** 2)
    place(el, colour, hull, m @ T(0, 0, 2.6), reg)
    place(el, "paint_white", bbox((7.0, 5.6, 5.4), 0.3), m @ T(-L * 0.17, 0, 2.7), reg)
    place(el, "glass_lit", bbox((0.5, 4.4, 1.7), 0.0), m @ T(-L * 0.17 + 3.55, 0, 5.6), reg)
    for s in (-1, 1):
        place(el, "glass_lit", bbox((3.6, 0.5, 1.5), 0.0), m @ T(-L * 0.17, s * 2.9, 5.6), reg)
    place(el, "snow_top", bbox((7.8, 6.4, 1.0), 0.5), m @ T(-L * 0.17, 0, 8.0), reg)
    place(el, "bark", rod(Vector((L * 0.16, 0, 2.6)), Vector((L * 0.16, 0, 21.0)), 0.45, 5), m, reg)
    life("boat", m=m, L=L, B=B, mast=m @ Vector((L * 0.16, 0, 21.6)), reg=reg)
    place(el, "bark", rod(Vector((L * 0.16, 0, 7.0)), Vector((L * 0.42, 0, 4.8)), 0.3, 4), m, reg)
    place(el, "bark", rod(Vector((L * 0.16, -2.6, 16.0)), Vector((L * 0.16, 2.6, 16.0)), 0.25, 4), m, reg)
    for s in (-1, 1):
        f_ = bmesh.new()
        bmesh.ops.create_icosphere(f_, subdivisions=1, radius=0.8)
        place(el, "paint_mustard", f_, m @ T(-L * 0.17 + s * 1.8, -3.1, 4.4), reg)
    for k in range(2):
        place(el, "snow_top", flatlump(rng.uniform(2.0, 3.0), rng, squash=0.35), m @ T(L * (0.06 + k * 0.2), rng.uniform(-1, 1), 2.9), reg)
    for k in range(6):  # broken ice heaped along the sides
        s = rng.choice((-1, 1))
        px = rng.uniform(-L * 0.35, L * 0.35)
        place(el, "ice_sheet", bbox((rng.uniform(3, 6), rng.uniform(2.5, 4.5), 0.9), 0.0),
              m @ T(px, s * (B / 2 + 1.2), 0.1) @ Rz(rng.uniform(-0.4, 0.4)) @ Rx(s * rng.uniform(0.2, 0.45)), reg)


def bay_isle():
    """A frozen bay: a snowy shore round a sheet of ice, five fishing boats locked in it, a jetty out into the ice,
    mooring posts, a boathouse and two fishermen's cottages on the shore, nets drying, pines behind."""
    rng = random.Random(3302)
    I = Isle("Bay", 440.0, -470.0, 182.0, 152.0, -24.0, 150.0, rng, "Bay", hole=0.6)  # lowered from 12 (map3-3): fighters see the ice
    snow_isle(I, icicles=16, drifts=16)
    reg, el = I.reg, "Town"
    for (u, v, yaw, col) in ((-52, -26, 0.6, "paint_teal"), (30, -46, -0.9, "paint_red"), (8, 40, 2.4, "paint_mustard"), (72, 6, 1.6, "paint_navy"), (-58, 34, -2.6, "paint_red"),
                             (-10, -6, 0.2, "paint_white"), (60, 52, -2.0, "paint_teal")):
        x, z = I.xz(u, v)
        fishing_boat(x, z, I.ice_h(), I.yaw + yaw, rng, reg, col)
    # the jetty: planks on posts from the front shore out over the ice
    for k in range(16):
        v = -104.0 + k * 2.8
        place(el, "bark_plank", bbox((7.0, 2.4, 0.7), 0.0), I.M @ T(-14.0 + rng.uniform(-0.2, 0.2), v, I.top + 1.0) @ Rz(rng.uniform(-0.03, 0.03)), reg)
    for k in range(5):
        for s in (-1, 1):
            v = -102.0 + k * 10.5
            place(el, "bark", rod(Vector((-14.0 + s * 3.6, v, I.ice_h() - 0.5)), Vector((-14.0 + s * 3.6, v, I.top + 3.4)), 0.55, 5), I.M, reg)
            place(el, "snow_top", flatlump(0.75, rng, squash=0.5), I.M @ T(-14.0 + s * 3.6, v, I.top + 3.6), reg)
    for k in range(6):  # mooring posts in the ice
        u, v = I.edge_at(rng.uniform(0, math.tau), rng.uniform(0.35, 0.55))
        place(el, "bark", rod(Vector((u, v, I.ice_h() - 0.5)), Vector((u + rng.uniform(-0.6, 0.6), v, I.ice_h() + rng.uniform(4.0, 7.0))), 0.6, 5), I.M, reg)
    # cracks: pale lines over the ice
    for k in range(5):
        a = rng.uniform(0, math.tau)
        pts, (u, v) = [], I.edge_at(a, rng.uniform(0.05, 0.3))
        for s in range(6):
            pts.append((u, v))
            a += rng.uniform(-0.6, 0.6)
            u, v = u + math.cos(a) * 9.0, v + math.sin(a) * 9.0
            if I.f(u, v) > I.hole - 0.02:
                break
        if len(pts) > 1:
            lane(I, pts, 0.8, reg, key="ice_icicle", lift=0.06)
    # the shore: a boathouse, two cottages, a net rack, barrels, pines
    x, z = I.xz(132.0, 34.0)
    harbour_house(x, z, I.yaw - math.pi / 2 + 0.1, 22.0, 26.0, 12.0, 0.0, rng, "paint_brick", reg, accent="paint_white", storeys=1, chimney=False, side_windows=False)
    for (u, v, col, st) in ((-64.0, 112.0, "paint_mustard", 2), (34.0, 118.0, "paint_teal", 2), (-128.0, 56.0, "paint_white", 1)):
        x, z = I.xz(u, v)
        harbour_house(x, z, I.yaw + math.pi + rng.uniform(-0.2, 0.2) if v > 80 else I.yaw + math.pi / 2, 18.0, 22.0, 12.0, 10.0, rng, col, reg, storeys=st, side_windows=False)
    for k in range(3):  # a net rack: posts and a bar, a net hanging as a sagging sheet
        u0 = -40.0 + k * 14.0
        for du in (0.0, 12.0):
            place(el, "bark", rod(Vector((u0 + du, -122.0, I.surf(u0, -122) - 0.5)), Vector((u0 + du, -122.0, I.surf(u0, -122) + 9.0)), 0.4, 4), I.M, reg)
        place(el, "bark", rod(Vector((u0, -122.0, I.surf(u0, -122) + 8.6)), Vector((u0 + 12.0, -122.0, I.surf(u0, -122) + 8.6)), 0.3, 4), I.M, reg)
        place(el, "paint_navy", bbox((11.0, 0.3, 5.0), 0.0), I.M @ T(u0 + 6.0, -122.0, I.surf(u0, -122) + 3.4), reg)
        place(el, "snow_top", bbox((12.0, 0.9, 0.5), 0.0), I.M @ T(u0 + 6.0, -122.0, I.surf(u0, -122) + 8.9), reg)
    for k in range(4):
        barrel(I, 108.0 + (k % 2) * 4.4, 2.0 + (k // 2) * 4.4, rng, reg)
    sled(I, -100.0, -70.0, 0.4, rng, reg)
    pines_on(I, 16, rng, reg, avoid=((132, 34, 24), (-64, 112, 18), (34, 118, 18), (-128, 56, 16), (-14, -110, 14), (-26, -122, 26)), f=(0.7, 0.92))


# ---------------------------------------------------------------------------------- E: THE QUAY WAREHOUSES
def warehouse(x, z, yaw, w, d, h, walls, rng, reg, el="Town", side_doors=False):
    """A tall snowed-in warehouse, gable to the quay: a plinth, plank walls in a harbour colour, white corner boards
    and a band at each floor, stacked loading doors up the gable, a hoist beam at the top with a rope and a crate
    hanging from it, rows of small lit windows down the sides, a slate roof under snow."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place(el, "stone_wall", bbox((w + 2.0, d + 2.0, 9.0), 0.4), m @ T(0, 0, -7.5), reg)
    place(el, walls, bbox((w, d, h), 0.0), m @ T(0, 0, 1.5), reg)
    for zb in (1.5 + h * 0.5 - 0.6, 1.5 + h - 0.9):
        place(el, "paint_white", bbox((w + 1.0, d + 1.0, 1.2), 0.3), m @ T(0, 0, zb), reg)
    for sx in (-1, 1):
        for sy in (-1, 1):
            place(el, "paint_white", bbox((1.4, 1.4, h - 0.6), 0.0), m @ T(sx * (w / 2 + 0.05), sy * (d / 2 + 0.05), 1.5), reg)
    rise = w * 0.5
    WALLS_KEY[0] = walls
    _roof(el, m, w, d, 1.5 + h, rise, rng, reg, over_l=1.8, over_d=1.4)
    fy = -d / 2
    for (zb, dw, dh) in ((1.5, 8.0, 10.0), (1.5 + h * 0.5 + 1.2, 6.4, 8.0), (1.5 + h + rise * 0.18, 4.6, 5.6)):
        place(el, "paint_white", bbox((dw + 1.4, 0.7, dh + 0.7), 0.0), m @ T(0, fy - 0.15, zb - 0.1), reg)
        place(el, "bark_door", bbox((dw, 0.8, dh), 0.0), m @ T(0, fy - 0.35, zb), reg)
        place(el, "snow_top", bbox((dw + 1.6, 1.4, 0.5), 0.0), m @ T(0, fy - 0.6, zb + dh + 0.35), reg)
    hb = 1.5 + h + rise * 0.72
    place(el, "bark_log", rod(Vector((0, fy + 2.0, hb)), Vector((0, fy - 7.0, hb)), 0.75, 6), m, reg)
    place(el, "snow_top", bbox((1.6, 8.6, 0.5), 0.0), m @ T(0, fy - 2.6, hb + 0.6), reg)
    drop = rng.uniform(7.0, 12.0)
    place(el, "bark", rod(Vector((0, fy - 6.4, hb - 0.5)), Vector((0, fy - 6.4, hb - drop)), 0.18, 4), m, reg)
    place(el, "bark_plank", bbox((4.0, 4.0, 3.4), 0.2), m @ T(0, fy - 6.4, hb - drop - 3.4) @ Rz(rng.uniform(-0.3, 0.3)), reg)
    place(el, "snow_top", bbox((4.0, 4.0, 0.5), 0.2), m @ T(0, fy - 6.4, hb - drop), reg)
    life("hoist", top=m @ Vector((0, fy - 6.4, hb - 0.5)), drop=drop, crate=[4.0, 4.0, 3.4], snow=True, yaw=m.to_euler().z, reg=reg)
    for s in (-1, 1):
        fr = m @ Rz(s * math.pi / 2)
        if side_doors and s < 0:  # the long side to the quay: a row of loading doors on both floors, a hoist over each
            for a in (-d * 0.3, 0.0, d * 0.3):
                for (zb, dw, dh) in ((1.5, 7.0, 9.5), (1.5 + h * 0.5 + 1.2, 5.6, 7.6)):
                    place(el, "paint_white", bbox((dw + 1.4, 0.7, dh + 0.7), 0.0), fr @ T(a, -w / 2 - 0.15, zb - 0.1), reg)
                    place(el, "bark_door", bbox((dw, 0.8, dh), 0.0), fr @ T(a, -w / 2 - 0.35, zb), reg)
                    place(el, "snow_top", bbox((dw + 1.6, 1.4, 0.5), 0.0), fr @ T(a, -w / 2 - 0.6, zb + dh + 0.35), reg)
                place(el, "bark_log", rod(Vector((a, -w / 2 + 1.0, h - 1.0)), Vector((a, -w / 2 - 5.0, h - 1.0)), 0.6, 6), fr, reg)
                place(el, "bark", rod(Vector((a, -w / 2 - 4.6, h - 1.4)), Vector((a, -w / 2 - 4.6, h - 9.0)), 0.15, 4), fr, reg)
                place(el, "bark_plank", bbox((3.6, 3.6, 3.0), 0.2), fr @ T(a, -w / 2 - 4.6, h - 12.0), reg)
                life("hoist", top=fr @ Vector((a, -w / 2 - 4.6, h - 1.4)), drop=9.0, crate=[3.6, 3.6, 3.0], snow=False, yaw=fr.to_euler().z, reg=reg)
            continue
        for zz in (5.5, 1.5 + h * 0.5 + 3.0):
            for a in (-d * 0.32, -d * 0.1, d * 0.12, d * 0.34):
                _window(el, fr, a, zz, w / 2, 2.6, 3.0, reg, sill_snow=zz > 6)


def quay_isle():
    """The quay warehouses: three tall warehouses gable-on to the arena on a planked quay, a jib crane at the edge with
    a crate on its rope, stacks of crates and barrels, a sled, lamps, the harbour office behind, a few pines."""
    rng = random.Random(3303)
    I = Isle("Quay", 610.0, 40.0, 162.0, 132.0, 50.0, 150.0, rng, "Quay")
    snow_isle(I, icicles=16, drifts=14)
    reg, el = I.reg, "Town"
    front = -math.pi / 2
    quay(I, front - 0.75, front + 0.75, rng, reg)
    for k, (u, v, col) in enumerate(((-68.0, -26.0, "paint_brick"), (0.0, -40.0, "paint_ochre"), (68.0, -26.0, "paint_navy"))):
        x, z = I.xz(u, v)
        if k == 1:  # the long one, its side to the quay
            warehouse(x, z, I.yaw + math.pi / 2, 30.0, 62.0, 30.0, col, rng, reg, side_doors=True)
        else:
            warehouse(x, z, I.yaw + rng.uniform(-0.04, 0.04), 34.0, 58.0, 32.0, col, rng, reg)
    lane(I, [I.edge_at(front - 0.7 + k * 0.175, 0.8) for k in range(9)], 13.0, reg)
    # the jib crane at the edge
    cu, cv = I.edge_at(front + 0.42, 0.9)
    y = I.surf(cu, cv)
    place(el, "stone_wall", bbox((6.0, 6.0, 3.0), 0.3), I.M @ T(cu, cv, y - 1.0), reg)
    place(el, "bark_log", rod(Vector((cu, cv, y + 2.0)), Vector((cu, cv, y + 24.0)), 0.9, 6), I.M, reg)
    tip = Vector((cu - 4.0, cv - 18.0, y + 30.0))
    place(el, "bark_log", rod(Vector((cu, cv, y + 6.0)), tip, 0.6, 5), I.M, reg)
    place(el, "bark", rod(Vector((cu, cv, y + 24.0)), tip, 0.2, 4), I.M, reg)
    place(el, "bark", rod(tip, tip - Vector((0, 0, 14.0)), 0.15, 4), I.M, reg)
    place(el, "bark_plank", bbox((4.6, 4.6, 3.6), 0.2), I.M @ T(tip.x, tip.y, tip.z - 17.6) @ Rz(0.3), reg)
    life("hoist", top=I.M @ tip, drop=14.0, crate=[4.6, 4.6, 3.6], snow=False, yaw=(I.M @ Rz(0.3)).to_euler().z, crane=True, reg=reg)
    place(el, "snow_top", flatlump(1.6, rng, squash=0.5), I.M @ T(cu, cv, y + 24.4), reg)
    for (u, v) in ((-86.0, -86.0), (-20.0, -96.0), (36.0, -92.0), (92.0, -80.0)):
        x, z = I.xz(u, v)
        crates(x, z, I.yaw + rng.uniform(-0.5, 0.5), rng, reg)
    for k in range(6):
        barrel(I, -54.0 + (k % 3) * 4.4, -82.0 + (k // 3) * 4.4, rng, reg)
    sled(I, 64.0, -100.0, 0.3, rng, reg)
    for k in range(4):
        u, v = I.edge_at(front - 0.6 + k * 0.4, 0.86)
        x, z = I.xz(u, v)
        lamp_post(x, z, rng, reg)
    x, z = I.xz(-30.0, 66.0)
    harbour_house(x, z, I.yaw + 0.12, 20.0, 24.0, 13.0, 11.0, rng, "paint_teal", reg, storeys=2, side_windows=False)
    pines_on(I, 10, rng, reg, avoid=((-68, -26, 40), (0, -40, 40), (68, -26, 40), (-30, 66, 20)), f=(0.55, 0.9), arc=(0.0, math.pi))


# ---------------------------------------------------------------------------------- SE: THE ICE-FISHING CAMP
def wedge(w, d, h):
    """A wedge on z = 0: full width at the bottom, rising to height h along its -x side (a lean-to's gable fill)."""
    b = bmesh.new()
    a = [b.verts.new(c) for c in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (-w / 2, -d / 2, h))]
    c = [b.verts.new(c) for c in ((-w / 2, d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, h))]
    b.faces.new((a[0], a[1], a[2]))
    b.faces.new((c[2], c[1], c[0]))
    b.faces.new((a[0], c[0], c[1], a[1]))
    b.faces.new((a[1], c[1], c[2], a[2]))
    b.faces.new((a[2], c[2], c[0], a[0]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def fishing_hut(I, u, v, yaw, col, rng, reg, el="Town"):
    """A little ice-fishing hut on runners: plank walls in a harbour colour, white corners, a lean-to roof under snow,
    a door, a lit window, a stovepipe; its hole in the ice beside it with a stool, a rod and a line, fish on the ice."""
    y = I.ice_h()
    m = I.M @ T(u, v, y) @ Rz(yaw) @ Matrix.Scale(1.45, 4)
    for s in (-1, 1):
        place(el, "bark", bbox((9.0, 0.6, 0.6), 0.0), m @ T(0, s * 3.4, 0.0), reg)
    place(el, col, bbox((7.6, 8.4, 6.6), 0.0), m @ T(0, 0, 0.6), reg)  # walls to 7.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            place(el, "paint_white", bbox((0.8, 0.8, 6.4 + (0.9 if sx < 0 else 0.0)), 0.0), m @ T(sx * 3.85, sy * 4.25, 0.6), reg)
    place(el, col, wedge(7.6, 8.4, 7.6 * math.tan(0.16)), m @ T(0, 0, 7.2), reg)
    place(el, "stone_slate", bbox((9.6, 10.2, 0.7), 0.2), m @ T(0, 0, 7.8) @ Ry(0.16), reg)
    place(el, "snow_top", bbox((9.0, 9.6, 1.1), 0.5), m @ T(-0.2, 0, 8.35) @ Ry(0.16), reg)
    place(el, "paint_white" if col != "paint_white" else "paint_navy", bbox((2.8, 0.6, 5.0), 0.0), m @ T(0.6, -4.45, 0.7), reg)
    _window(el, m @ Rz(math.pi / 2), 0.0, 3.8, 3.8, 1.8, 1.8, reg, sill_snow=True)
    place(el, "paint_navy", rod(Vector((2.0, 2.0, 7.5)), Vector((2.0, 2.0, 12.5)), 0.4, 5), m, reg)
    place(el, "paint_navy", bbox((1.4, 1.4, 0.4), 0.0), m @ T(2.0, 2.0, 12.5), reg)
    hx, hy = -1.5, -8.0
    life("hut", m=m, pipe=m @ Vector((2.0, 2.0, 12.9)), hole=m @ Vector((hx, hy, 0.02)), stool=m @ Vector((hx - 2.4, hy + 1.4, 1.4)), reg=reg)
    place(el, "ice_dark", disc(1.7, 0.15, 10), m @ T(hx, hy, 0.02), reg)
    place(el, "snow_top", flatlump(1.0, rng, squash=0.4), m @ T(hx + 2.4, hy + 0.8, 0.2), reg)
    place(el, "bark_plank", bbox((1.4, 1.4, 1.4), 0.0), m @ T(hx - 2.4, hy + 1.4, 0.0), reg)
    place(el, "bark", rod(Vector((hx - 2.0, hy + 1.2, 1.6)), Vector((hx + 0.6, hy - 1.0, 4.6)), 0.12, 4), m, reg)
    place(el, "bark", rod(Vector((hx + 0.6, hy - 1.0, 4.6)), Vector((hx + 0.6, hy - 1.0, 0.1)), 0.04, 3), m, reg)
    for k in range(rng.randint(1, 3)):
        fb = bmesh.new()
        tube(fb, [(-1.1, 0, 0.3), (0.0, 0, 0.35), (1.1, 0, 0.3)], [0.15, 0.4, 0.1], sides=5)
        place(el, "paint_fish", fb, m @ T(hx + 3.0 + k * 1.1, hy - 1.6 + k * 0.6, 0.0) @ Rz(rng.uniform(0, 3)), reg)


def camp_isle():
    """The ice-fishing camp: a frozen lake filling the island with six little huts in the harbour's colours scattered
    on it, holes with tip-up flags, sleds, a tent and a campfire on the shore, pines round the shore."""
    rng = random.Random(3304)
    I = Isle("Camp", 420.0, 420.0, 138.0, 120.0, -36.0, 130.0, rng, "Camp", hole=0.76)  # lowered from 0 (map3-3): the huts read from the arena
    snow_isle(I, icicles=14, drifts=12)
    reg, el = I.reg, "Town"
    for (u, v, col) in ((-64, -28, "paint_red"), (-20, -56, "paint_navy"), (34, -40, "paint_mustard"), (72, 8, "paint_teal"), (-56, 28, "paint_mustard"), (10, 34, "paint_red"),
                        (-14, -10, "paint_teal"), (44, 2, "paint_white")):
        fishing_hut(I, u, v, rng.uniform(-0.5, 0.5) + (math.pi if v > 0 else 0.0), col, rng, reg)
    for k in range(7):  # tip-ups: a hole and a little red flag on a stick
        u, v = I.edge_at(rng.uniform(0, math.tau), rng.uniform(0.15, 0.62))
        place(el, "ice_dark", disc(1.2, 0.15, 8), I.M @ T(u, v, I.ice_h() + 0.02), reg)
        life("tipup", hole=I.M @ Vector((u, v, I.ice_h())), stick=I.M @ Vector((u + 1.4, v, I.ice_h())), reg=reg)
        place(el, "bark", rod(Vector((0, 0, 0)), Vector((0, 0, 4.4)), 0.1, 3), I.M @ T(u + 1.4, v, I.ice_h()), reg)
        pennant(I.M @ T(u + 1.4, v, I.ice_h()) @ Rz(rng.uniform(0, 6)), 4.4, reg)
    sled(I, 4.0, -8.0, 1.1, rng, reg)
    sled(I, -86.0, -4.0, -0.4, rng, reg, load=False)
    # the shore: a canvas tent, a campfire ring with logs, a log bench, pines
    tu, tv = I.edge_at(math.pi * 0.62, 0.86)
    m = I.M @ T(tu, tv, I.surf(tu, tv)) @ Rz(0.4)
    for s in (-1, 1):
        place(el, "paint_teal", bbox((10.0, 6.4, 0.5), 0.0), m @ T(0, s * 2.26, 2.26) @ Rx(-s * 0.785) @ T(0, 0, -0.25), reg)
    place(el, "snow_top", bbox((10.0, 1.4, 0.8), 0.3), m @ T(0, 0, 4.4), reg)
    fu, fv = I.edge_at(math.pi * 0.52, 0.84)
    for k in range(8):
        a = k / 8 * math.tau
        place(el, "stone_granite", chunk((1.4, 1.2, 1.1), rng, cuts=7, bevel=0.0), I.M @ T(fu + math.cos(a) * 2.6, fv + math.sin(a) * 2.6, I.surf(fu, fv) - 0.3), reg)
    for k in range(3):
        a = k * 1.05
        place(el, "bark", rod(Vector((fu - math.cos(a) * 1.8, fv - math.sin(a) * 1.8, I.surf(fu, fv) + 0.2)), Vector((fu + math.cos(a) * 1.8, fv + math.sin(a) * 1.8, I.surf(fu, fv) + 1.0)), 0.35, 5), I.M, reg)
    DATA["campfire"] = dict(zip(("x", "z"), I.xz(fu, fv))) | {"y": I.surf(fu, fv)}
    bu, bv = I.edge_at(math.pi * 0.47, 0.86)
    place(el, "bark_log", rod(Vector((bu - 3.0, bv, I.surf(bu, bv) + 0.6)), Vector((bu + 3.0, bv + 1.0, I.surf(bu, bv) + 0.6)), 0.7, 6), I.M, reg)
    pines_on(I, 12, rng, reg, avoid=((tu, tv, 9), (fu, fv, 8), (bu, bv, 5)), f=(0.84, 0.93), s=(0.9, 1.4), gap=12.0, arc=(0.12 * math.pi, 0.88 * math.pi))


# ---------------------------------------------------------------------------------- SW: FISH RACKS AND THE SMOKEHOUSE
def fish_rack(I, u, v, yaw, length, rng, reg, el="Town"):
    """A drying rack: A-frames of poles under a top bar and a low bar, cod hung in pairs from both, snow on the bars."""
    y = I.surf(u, v)
    m = I.M @ T(u, v, y) @ Rz(yaw)
    hb = 18.0
    life("rack", m=m, length=length, hb=hb, reg=reg)
    for px in (-length / 2, 0.0, length / 2):
        for s in (-1, 1):
            place(el, "bark_log", rod(Vector((px, s * 5.2, -0.8)), Vector((px, 0.0, hb + 1.0)), 0.5, 5), m, reg)
    for zb in (hb, hb - 7.0):
        for s in ((0.0,) if zb == hb else (-1.55, 1.55)):
            place(el, "bark_log", rod(Vector((-length / 2 - 1.0, s, zb)), Vector((length / 2 + 1.0, s, zb)), 0.35, 5), m, reg)
            place(el, "snow_top", bbox((length + 1.6, 1.0, 0.45), 0.0), m @ T(0, s, zb + 0.3), reg)
            n = int(length / 1.5)
            for k in range(n):
                if rng.random() < 0.3:
                    continue
                px = -length / 2 + (k + 0.5) * length / n
                for side in (-0.45, 0.45):
                    fl = rng.uniform(4.0, 5.6)
                    fb = bmesh.new()
                    tube(fb, [(0, 0, 0.0), (0, 0, -fl * 0.5), (0, 0, -fl)], [0.14, 0.6, 0.4], sides=3)
                    place(el, "paint_fish", fb, m @ T(px, s + side, zb - 0.3) @ Rz(rng.uniform(0, 3)), reg)
                    life("cod", p=m @ Vector((px, s + side, zb - 0.3)), fl=fl, reg=reg)


def racks_isle():
    """Fish racks and the smokehouse: rows of tall drying racks hung with cod across the island, the tarred
    smokehouse with its vent and fish in the doorway, a fisher's house, barrels and a sled, pines behind."""
    rng = random.Random(3305)
    I = Isle("Racks", -430.0, 400.0, 136.0, 114.0, 20.0, 130.0, rng, "Racks")
    snow_isle(I, icicles=15, drifts=14)
    reg, el = I.reg, "Town"
    for k, (u, v) in enumerate(((-62.0, -58.0), (-8.0, -66.0), (48.0, -56.0), (-40.0, -18.0), (20.0, -24.0))):
        fish_rack(I, u, v, rng.uniform(-0.12, 0.12), 32.0 if k < 3 else 28.0, rng, reg)
    # the smokehouse
    x, z = I.xz(66.0, 24.0)
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(I.yaw - 0.4)
    place(el, "stone_wall", bbox((22.0, 28.0, 8.0), 0.4), m @ T(0, 0, -6.5), reg)
    place(el, "bark_tar", bbox((20.0, 26.0, 12.0), 0.0), m @ T(0, 0, 1.5), reg)
    for sx in (-1, 1):
        for sy in (-1, 1):
            place(el, "bark_log", bbox((1.6, 1.6, 12.0), 0.0), m @ T(sx * 10.05, sy * 13.05, 1.5), reg)
    WALLS_KEY[0] = "bark_tar"
    _roof(el, m, 20.0, 26.0, 13.5, 10.0, rng, reg, over_l=2.2, over_d=1.6)
    place(el, "bark_tar", bbox((5.0, 8.0, 4.0), 0.0), m @ T(0, 2.0, 22.5), reg)
    place(el, "snow_top", bbox((6.4, 9.4, 0.9), 0.4), m @ T(0, 2.0, 26.5), reg)
    place(el, "bark_door", bbox((7.0, 0.8, 9.0), 0.0), m @ T(0, -13.2, 1.5), reg)
    place(el, "bark_log", bbox((9.0, 1.4, 1.2), 0.0), m @ T(0, -13.4, 10.5), reg)
    for k in range(4):
        fb = bmesh.new()
        tube(fb, [(0, 0, 0.0), (0, 0, -1.8), (0, 0, -3.6)], [0.12, 0.42, 0.3], sides=4)
        place(el, "paint_fish", fb, m @ T(-2.4 + k * 1.6, -13.9, 10.2), reg)
    DATA["smokehouse"] = {"x": x, "z": z, "y": y + 26.5}
    x, z = I.xz(-70.0, 46.0)
    harbour_house(x, z, I.yaw + 0.25, 19.0, 23.0, 12.5, 10.5, rng, "paint_mustard", reg, storeys=2, side_windows=False)
    for k in range(5):
        barrel(I, 36.0 + (k % 3) * 4.4, -2.0 + (k // 3) * 4.4, rng, reg)
    sled(I, -6.0, 4.0, 0.9, rng, reg)
    lane(I, [(-90, -90), (-30, -40), (40, -38), (66, 8)], 8.0, reg)
    pines_on(I, 14, rng, reg, avoid=((66, 24, 26), (-70, 46, 20), (0, -40, 70)), f=(0.6, 0.9), arc=(0.1, math.pi - 0.1))


# ---------------------------------------------------------------------------------- W: THE PINE HILL
def pine_isle():
    """The pine hill: a snowy hill thick with pines, big ones high up, a hunter's log cabin in a clearing on the arena
    side with a woodpile and a sled, granite breaking through the snow."""
    rng = random.Random(3306)
    I = Isle("Pines", -640.0, 20.0, 148.0, 130.0, 110.0, 160.0, rng, "Pines", hill=40.0)
    snow_isle(I, icicles=15, drifts=12)
    reg, el = I.reg, "Town"
    cu, cv = 20.0, -66.0
    x, z = I.xz(cu, cv)
    y = I.surf(cu, cv)
    m = Matrix.Translation(W(x, z, y)) @ Rz(I.yaw + 0.15)
    w, d, h = 18.0, 14.0, 9.0
    place(el, "stone_wall", bbox((w + 1.6, d + 1.6, 8.0), 0.4), m @ T(0, 0, -6.5), reg)
    for k in range(6):  # walls of logs, their ends crossing at the corners
        zz = 1.5 + k * 1.5 + 0.75
        for s in (-1, 1):
            place(el, "bark_log", rod(Vector((-w / 2 - 1.2, s * d / 2, zz)), Vector((w / 2 + 1.2, s * d / 2, zz)), 0.78, 6), m, reg)
            place(el, "bark_log", rod(Vector((s * w / 2, -d / 2 - 1.2, zz + 0.75)), Vector((s * w / 2, d / 2 + 1.2, zz + 0.75)), 0.78, 6), m, reg)
    place(el, "bark_log", bbox((w - 0.4, d - 0.4, h + 0.6), 0.0), m @ T(0, 0, 1.5), reg)
    WALLS_KEY[0] = "bark_log"
    _roof(el, m @ Rz(math.pi / 2), d, w, 1.5 + h + 1.0, d * 0.55, rng, reg, over_l=2.0, over_d=1.6)
    place(el, "stone_wall", bbox((3.6, 3.6, 18.0), 0.3, (0.85, 0.85)), m @ T(w / 2 + 1.6, 2.0, -0.5), reg)
    place(el, "snow_top", flatlump(2.2, rng, squash=0.45), m @ T(w / 2 + 1.6, 2.0, 18.0), reg)
    life("chimney", p=m @ Vector((w / 2 + 1.6, 2.0, 18.6)), cabin=True, reg=reg)
    life("cabin", m=m, w=w, d=d, reg=reg)
    place(el, "bark_door", bbox((3.6, 0.8, 6.4), 0.0), m @ T(-3.0, -d / 2 - 0.9, 1.5), reg)
    _window(el, m, 4.2, 4.6, d / 2 + 0.8, 3.0, 3.0, reg)
    for k in range(4):  # the woodpile: logs along y, stacked in a pyramid against the end wall
        for j in range(4 - k):
            px = -w / 2 - 7.0 + j * 1.5 + k * 0.75
            place(el, "bark", rod(Vector((px, -4.0, 0.7 + k * 1.3)), Vector((px, 4.0, 0.7 + k * 1.3)), 0.65, 6), m, reg)
    place(el, "snow_top", bbox((2.6, 8.4, 0.7), 0.3), m @ T(-w / 2 - 4.75, 0, 4.9), reg)
    sled(I, cu - 22.0, cv - 8.0, 0.6, rng, reg, load=False)
    outcrops(I, 7, rng, reg, f=(0.3, 0.85), size=(9.0, 18.0))
    pines_on(I, 52, rng, reg, avoid=((cu, cv, 24),), f=(0.05, 0.93), s=(1.0, 2.1), gap=14.0)


# ---------------------------------------------------------------------------------- NNW: THE CLIFF AND ITS FROZEN WATERFALL
def cliff_isle():
    """A tall granite cliff at the back of a high island; a waterfall frozen solid down its face (a curtain of ice
    bulges widening as it falls, long icicles at its sides) landing in a frozen pool on the island's own top (so the
    fall lands, as Map 1 and 2's do), snow on every ledge, pines on and round the cliff."""
    rng = random.Random(3307)
    I = Isle("Cliff", -270.0, -830.0, 106.0, 98.0, 120.0, 170.0, rng, "Cliff")
    snow_isle(I, icicles=14, drifts=10)
    reg, el = I.reg, "Island"
    cu, cv = 0.0, 50.0
    y = I.surf(cu, cv)
    tiers = ((92.0, 62.0, 62.0), (74.0, 52.0, 54.0), (56.0, 42.0, 46.0))
    zc, fronts = y - 6.0, []
    for k, (sx, sy, sz) in enumerate(tiers):
        place(el, "stone_granite", chunk((sx, sy, sz), rng, cuts=12, bevel=0.0), I.M @ T(cu, cv + k * 4.0, zc) @ Rz(rng.uniform(-0.15, 0.15)), reg)
        fronts.append((zc, cv + k * 4.0 - sy * 0.5))
        zc += sz * 0.82
        life("ledge", p=I.M @ Vector((cu, cv + k * 4.0 - sy * 0.36, zc + 0.6)), w=sx * 0.6, n=(I.M.to_3x3() @ Vector((0, -1, 0))).normalized(), reg=reg)
        place(el, "snow_top", flatlump(sx * 0.36, rng, squash=0.25), I.M @ T(cu, cv + k * 4.0, zc + 0.4), reg)
    lip = (cu, fronts[-1][1] + 3.0, zc)
    for k in range(5):
        x, z = I.xz(cu + rng.uniform(-18, 18), cv + 14 + rng.uniform(-6, 8))
        snow_pine(x, z, rng.uniform(0.9, 1.3), rng, reg, y=zc + 0.5)

    def face_v(zz):  # where the cliff's front is at height zz (from the tiers' fronts), a little inside it
        pts = sorted(fronts + [(zc, fronts[-1][1])])
        for (z0, v0), (z1, v1) in zip(pts, pts[1:]):
            if z0 <= zz <= z1:
                return v0 + (v1 - v0) * (zz - z0) / max(1e-6, z1 - z0) + 4.0
        return pts[0][1] + 4.0 if zz < pts[0][0] else pts[-1][1] + 4.0

    # the frozen fall: one faceted curtain of ice down the face, bulging out and widening as it falls, ridged
    pu, pv = 0.0, -14.0
    top_z, bot_z = lip[2] - 0.5, y + 0.5
    n, m_ = 12, 7
    fb = bmesh.new()
    front_rows, back_rows = [], []
    for k in range(n + 1):
        t = k / n
        zz = top_z + (bot_z - top_z) * t
        wv = face_v(zz)
        wdt = 9.0 + 20.0 * t ** 1.3
        thick = 3.0 + 5.0 * t + rng.uniform(-0.6, 0.6)
        fr_, bk_ = [], []
        for j in range(m_):
            q = j / (m_ - 1) * 2.0 - 1.0
            uu = q * wdt / 2 + rng.uniform(-0.6, 0.6)
            out = thick * (1.0 - q * q * 0.75) * (1.0 + (0.25 if j % 2 else -0.1))
            fr_.append(fb.verts.new(I.pt(uu, wv - out, zz + rng.uniform(-0.8, 0.8) * (0 < k < n))))
            bk_.append(fb.verts.new(I.pt(uu * 0.92, wv + 1.5, zz)))
        front_rows.append(fr_)
        back_rows.append(bk_)
    for k in range(n):
        for j in range(m_ - 1):
            fb.faces.new((front_rows[k][j], front_rows[k + 1][j], front_rows[k + 1][j + 1], front_rows[k][j + 1]))
            fb.faces.new((back_rows[k][j + 1], back_rows[k + 1][j + 1], back_rows[k + 1][j], back_rows[k][j]))
        for j, jb in ((0, 0), (m_ - 1, m_ - 1)):
            fb.faces.new((front_rows[k][j], back_rows[k][jb], back_rows[k + 1][jb], front_rows[k + 1][j]))
    fb.faces.new(front_rows[0] + list(reversed(back_rows[0])))
    fb.faces.new(list(reversed(front_rows[-1])) + back_rows[-1])
    bmesh.ops.recalc_face_normals(fb, faces=fb.faces[:])
    bmesh.ops.triangulate(fb, faces=fb.faces[:])
    place(el, "ice_icicle", fb, Matrix(), reg)
    for s_ in (-1, 1):  # long icicles off the lip either side of the fall
        for k in range(6):
            ib = bmesh.new()
            L = rng.uniform(12.0, 36.0)
            icicle(ib, [(0, 0, 0.8), (0, 0, -L * 0.5), (0, 0, -L)], [rng.uniform(1.4, 2.2), 1.0, 0.12], 5, rng)
            place(el, "ice_icicle", ib, I.M @ T(s_ * (8.0 + k * 2.2), face_v(lip[2] - 2.0) - 1.5, lip[2] + 0.4), reg)  # map3-3: kept under the lip (the outer ones hung in air)
    place(el, "ice_sheet", disc(26.0, 0.6, 20), I.M @ T(pu, pv, y - 0.25), reg)
    fv0 = face_v(y + 2.0)
    for k in range(9):  # the frozen splash at its foot
        a = rng.uniform(0, math.tau)
        place(el, "ice_icicle", lump(rng.uniform(2.4, 4.4), rng, squash=0.7, jitter=0.15, subdiv=1), I.M @ T(math.cos(a) * 9.0, fv0 - 9.0 + math.sin(a) * 4.0, y + 0.6), reg)
    for k in range(12):  # a snow bank round the pool
        a = k / 12 * math.tau + rng.uniform(-0.1, 0.1)
        place(el, "snow_top", flatlump(rng.uniform(3.0, 5.0), rng, squash=0.3), I.M @ T(pu + math.cos(a) * 27.0, pv + math.sin(a) * 27.0, y + 0.2), reg)
    DATA["frozen_fall"] = {"top": list(I.xz(lip[0], lip[1])) + [top_z], "pool": list(I.xz(pu, pv)) + [y]}
    pines_on(I, 12, rng, reg, avoid=((cu, cv, 50), (pu, pv, 34), (0.0, -60.0, 30)), f=(0.6, 0.92), s=(1.0, 1.5), arc=(-0.15 * math.pi, 1.15 * math.pi))


# ---------------------------------------------------------------------------------- NNE: THE OLD ICE-BREAKER
def ship_hull(L, B, D, rng):
    """A ship's hull along x: a full midbody, a fine raked bow, a round stern, a sheer rising to the bow; open on top."""
    b = bmesh.new()
    secs = []
    n = 16
    for i in range(n + 1):
        t = -1.0 + 2.0 * i / n
        if t > 0.3:
            w = B / 2 * math.sqrt(max(0.0, 1.0 - ((t - 0.3) / 0.7) ** 2)) + 0.25
        elif t < -0.82:
            w = B / 2 * math.sqrt(max(0.0, 1.0 - ((t + 0.82) / 0.18) ** 2)) * 0.9 + 0.6
        else:
            w = B / 2
        x = t * L / 2
        zd = D + 3.0 * max(0.0, t) ** 2
        keel = 0.15 * D * max(0.0, t - 0.6) / 0.4  # the bow rakes up
        prof = [(-w, zd), (-w * 0.96, D * 0.35), (-w * 0.55, keel + 0.2), (w * 0.55, keel + 0.2), (w * 0.96, D * 0.35), (w, zd)]
        secs.append([b.verts.new((x, y_, z_)) for y_, z_ in prof])
    for s0, s1 in zip(secs, secs[1:]):
        for j in range(5):
            b.faces.new((s0[j], s0[j + 1], s1[j + 1], s1[j]))
    b.faces.new(secs[0])
    b.faces.new(list(reversed(secs[-1])))
    deck = [s[0] for s in secs] + [s[-1] for s in reversed(secs)]
    b.faces.new(deck)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b, secs


def breaker_isle():
    """The old ice-breaker frozen in: a big red-hulled ship locked broadside in an iced-over island, listing a little,
    a navy band along its sheer, a white superstructure and bridge with lit windows, a mustard funnel, masts, lifeboats,
    snow on every deck; broken ice heaped up its sides; a stores hut and pines on the shore."""
    rng = random.Random(3308)
    I = Isle("Breaker", 290.0, -870.0, 150.0, 128.0, 28.0, 150.0, rng, "Breaker", hole=0.72)
    snow_isle(I, icicles=15, drifts=12)
    reg, el = I.reg, "Town"
    L, B, D = 120.0, 26.0, 17.0
    m = I.M @ T(4.0, 6.0, I.ice_h() - D * 0.42) @ Rz(0.18) @ Rx(0.07) @ Ry(-0.025)
    hull, secs = ship_hull(L, B, D, rng)
    sheer = [(sc[0].co.copy(), sc[5].co.copy()) for sc in secs]
    place(el, "paint_red", hull, m, reg)
    bb = bmesh.new()  # the navy band along the sheer: a strip just outside the hull's top 3.8 studs
    for side in (0, 1):
        pts = [pp[side] for pp in sheer]
        o = 0.28 if side else -0.28
        top = [bb.verts.new(pp + Vector((0, o, 0.3))) for pp in pts]
        lo = [bb.verts.new(pp + Vector((0, o, -3.8))) for pp in pts]
        for i in range(len(pts) - 1):
            bb.faces.new((top[i], top[i + 1], lo[i + 1], lo[i]))
    bb.normal_update()
    for f in bb.faces:
        if f.calc_center_median().y * f.normal.y < 0:
            f.normal_flip()
    place(el, "paint_navy", bb, m, reg)
    # the superstructure, bridge, funnel, masts, lifeboats
    place(el, "paint_white", bbox((34.0, B * 0.78, 9.0), 0.4), m @ T(-10.0, 0, D - 0.2), reg)
    place(el, "paint_white", bbox((18.0, B * 0.7, 7.5), 0.4), m @ T(-4.0, 0, D + 8.8), reg)
    place(el, "paint_white", bbox((3.0, B * 1.05, 1.2), 0.2), m @ T(1.5, 0, D + 15.4), reg)
    place(el, "glass_lit", bbox((0.5, B * 0.6, 2.2), 0.0), m @ T(5.1, 0, D + 12.0), reg)
    for s in (-1, 1):
        place(el, "glass_lit", bbox((12.0, 0.5, 1.8), 0.0), m @ T(-4.0, s * B * 0.35, D + 12.2), reg)
        for k in range(5):
            _window(el, m if s < 0 else m @ Rz(math.pi), (-24.0 + k * 6.0) * (1 if s < 0 else -1), D + 3.4, B * 0.39, 2.0, 2.0, reg, sill_snow=False)
    place(el, "snow_top", bbox((18.6, B * 0.74, 0.9), 0.5), m @ T(-4.0, 0, D + 16.2), reg)
    place(el, "snow_top", bbox((15.0, B * 0.74, 0.8), 0.5), m @ T(-20.0, 0, D + 8.7), reg)
    place(el, "paint_mustard", cone(4.8, 15.0, 10, r2=4.2), m @ T(-21.0, 0, D + 8.6) @ Ry(-0.12), reg)
    place(el, "paint_navy", cone(4.3, 2.6, 10, r2=4.2), m @ T(-21.0, 0, D + 8.6) @ Ry(-0.12) @ T(0, 0, 12.6), reg)
    for (mx, mh) in ((34.0, 28.0), (-34.0, 22.0)):
        place(el, "paint_navy", rod(Vector((mx, 0, D)), Vector((mx, 0, D + mh)), 0.6, 5), m, reg)
        place(el, "paint_navy", rod(Vector((mx, -5.0, D + mh * 0.8)), Vector((mx, 5.0, D + mh * 0.8)), 0.35, 4), m, reg)
        place(el, "paint_navy", rod(Vector((mx, 0, D + mh)), Vector((mx + (-1 if mx > 0 else 1) * 26.0, 0, D + 16.0)), 0.12, 3), m, reg)
    for s in (-1, 1):
        boat = bmesh.new()
        bmesh.ops.create_icosphere(boat, subdivisions=2, radius=1.0)
        for v in boat.verts:
            v.co.z = v.co.z * (0.15 if v.co.z > 0 else 1.0) * 1.8
            v.co.x *= 5.0
            v.co.y *= 1.7
        place(el, "paint_mustard", boat, m @ T(-12.0, s * (B * 0.39 + 1.6), D + 6.4), reg)
        place(el, "snow_top", flatlump(1.0, rng, squash=0.4), m @ T(-12.0, s * (B * 0.39 + 1.6), D + 6.8) @ Matrix.Diagonal((4.0, 1.3, 1.0, 1.0)), reg)
    for k in range(9):  # snow along the decks
        px = rng.uniform(-L * 0.45, L * 0.42)
        if -30.0 < px < 8.0:
            continue
        place(el, "snow_top", flatlump(rng.uniform(3.0, 5.0), rng, squash=0.3), m @ T(px, rng.uniform(-B * 0.3, B * 0.3), D + 3.0 * max(0.0, px / (L / 2)) ** 2 + 0.2), reg)
    for k in range(18):  # pressure ridges: broken ice heaped up the hull
        s = rng.choice((-1, 1))
        px = rng.uniform(-L * 0.45, L * 0.45)
        u, v = 4.0 + px * math.cos(0.18), 6.0 + px * math.sin(0.18)
        nx, ny = -math.sin(0.18) * s, math.cos(0.18) * s
        place(el, "ice_sheet", bbox((rng.uniform(5, 10), rng.uniform(4, 7), 1.2), 0.0),
              I.M @ T(u + nx * (B / 2 + 2.0), v + ny * (B / 2 + 2.0), I.ice_h() - 0.5) @ Rz(0.18 + rng.uniform(-0.5, 0.5)) @ Rx(s * rng.uniform(0.3, 0.7)), reg)
    x, z = I.xz(-110.0, 60.0)
    harbour_house(x, z, I.yaw + 1.9, 16.0, 18.0, 10.0, 0.0, rng, "paint_brick", reg, storeys=1, chimney=True, side_windows=False)
    pines_on(I, 12, rng, reg, avoid=((-110, 60, 18),), f=(0.8, 0.93), arc=(0.2, math.pi - 0.2))


# ---------------------------------------------------------------------------------- the four floes near the arena
# map3-6 (owner 2026-11-29: "put the little islands next to the main arena a little further ... players shouldn't be able to
# land on them, they're there purely to be visual background islands"): moved out so each one's near edge is ~382 studs from
# the centre (they were 315-340; the ring-out line is 240), 40+ studs clear of every other island; was
# (-330,-150), (330,-160), (-300,230), (310,230).
FLOES = (("FloeNW", -407.0, -138.0, 14.0, "buoy"), ("FloeNE", 394.0, -172.0, 4.0, "flag"), ("FloeSW", -403.0, 149.0, -6.0, "crates"), ("FloeSE", 389.0, 183.0, 8.0, "cairn"))


def floes():
    """Four small ice floes in the gaps near the arena, each with its own thing: a red buoy frozen in, a fishing flag
    over a hole, a few lost crates, a cairn of stones with a lantern."""
    for k, (name, fx, fz, top, what) in enumerate(FLOES):
        rng = random.Random(3310 + k)
        I = Isle(name, fx, fz, 44.0, 38.0, top, 60.0, rng, name, hole=0.78)
        snow_isle(I, icicles=8, drifts=5)
        reg, el, y = I.reg, "Town", I.ice_h()
        if what == "buoy":
            m = I.M @ T(4.0, 2.0, y - 1.5) @ Ry(0.25)
            place(el, "paint_red", cone(3.2, 5.0, 10, r2=2.0), m, reg)
            place(el, "paint_white", cone(2.0, 2.4, 10, r2=1.4), m @ T(0, 0, 5.0), reg)
            place(el, "paint_red", cone(1.4, 1.6, 10, r2=0.6), m @ T(0, 0, 7.4), reg)
            place(el, "paint_navy", rod(Vector((0, 0, 9.0)), Vector((0, 0, 12.0)), 0.2, 4), m, reg)
            place(el, "glass_lit", bbox((0.9, 0.9, 1.0), 0.0), m @ T(0, 0, 12.0), reg)
            place(el, "snow_top", flatlump(1.6, rng, squash=0.35), m @ T(0.3, 0, 6.9), reg)
        elif what == "flag":
            place(el, "ice_dark", disc(1.8, 0.15, 10), I.M @ T(-3.0, 0.0, y + 0.02), reg)
            place(el, "bark", rod(Vector((0, 0, 0)), Vector((0, 0, 12.0)), 0.25, 4), I.M @ T(0.0, 1.0, y), reg)
            pennant(I.M @ T(0.0, 1.0, y), 12.0, reg, key="paint_mustard")
            place(el, "bark_plank", bbox((1.4, 1.4, 1.4), 0.0), I.M @ T(-5.6, 1.6, y), reg)
        elif what == "crates":
            for j in range(3):
                place(el, "bark_plank", bbox((4.6, 4.6, 4.6), 0.3), I.M @ T(-3.0 + j * 4.0, (j % 2) * 3.0, y - 1.2 + (j == 1) * 0.0) @ Rz(rng.uniform(-0.6, 0.6)) @ Rx(rng.uniform(-0.15, 0.15)), reg)
                place(el, "snow_top", bbox((4.6, 4.6, 0.6), 0.3), I.M @ T(-3.0 + j * 4.0, (j % 2) * 3.0, y + 3.4) @ Rz(rng.uniform(-0.6, 0.6)), reg)
            barrel(I, 6.0, -5.0, rng, reg, y=y - 0.8)
        else:
            for j in range(4):
                s = 4.2 - j * 0.9
                place(el, "stone_granite", chunk((s, s * 0.9, s * 0.8), rng, cuts=8, bevel=0.0), I.M @ T(0, 0, y + sum(4.2 - q * 0.9 for q in range(j)) * 0.72) @ Rz(rng.uniform(0, 6)), reg)
            place(el, "paint_navy", bbox((1.6, 1.6, 0.4), 0.0), I.M @ T(0, 0, y + 7.5), reg)
            place(el, "glass_lit", bbox((1.2, 1.2, 1.6), 0.0), I.M @ T(0, 0, y + 7.9), reg)
            place(el, "paint_navy", bbox((1.8, 1.8, 0.4), 0.0, (0.5, 0.5)), I.M @ T(0, 0, y + 9.5), reg)
        for j in range(3):
            a = rng.uniform(0, math.tau)
            u, v = I.edge_at(a, rng.uniform(0.5, 0.7))
            place(el, "snow_top", flatlump(rng.uniform(2.5, 4.0), rng, squash=0.3), I.M @ T(u, v, y + 0.3), reg)


# ---------------------------------------------------------------------------------- far: a ring of snowy peaks
def peak(I, rng, h, r):
    """A snowy mountain on a far island: a jagged granite cone, its top 45% white."""
    if NEXT:  # real ridges (harbour_more.py), the same spot, height and width; rolled on its own so the pines keep their places
        mountain(I.M @ T(0.0, 20.0, I.surf(0, 20) - 6.0), r * 1.12, h, random.Random(int(h * 7 + abs(I.cx))), I.reg, line=0.46)
    b = cone(r, h, 7)
    for v in b.verts:
        if 0.05 < v.co.z < h - 0.5:
            v.co.x += rng.uniform(-0.12, 0.12) * r * (1 - v.co.z / h)
            v.co.y += rng.uniform(-0.12, 0.12) * r * (1 - v.co.z / h)
    m0, m1 = I.M @ T(rng.uniform(-10, 10), 20.0, I.surf(0, 20) - 6.0) @ Rz(rng.uniform(0, 6)), I.M @ T(0, 20.0, I.surf(0, 20) - 6.0 + h * 0.55) @ Rz(rng.uniform(0, 6))
    if not NEXT:
        place("Island", "stone_granite", b, m0, I.reg)
        place("Island", "snow_top", cone(r * 0.47, h * 0.46, 7), m1, I.reg)


def far_peaks():
    """The far ring of snowy peaks (the south left open for the lobby): cheaper islands, each a mountain and pines."""
    for k in range(12):
        a = k * math.tau / 12 + 0.2
        q = 1200.0 + (k % 3) * 170.0
        bx, by = math.cos(a) * q, math.sin(a) * q
        if by < -700:
            continue
        rng = random.Random(3400 + k)
        r = 130.0 + (k % 3) * 35.0
        I = Isle("Far%d" % k, bx, -by, r, r * 0.84, 40.0 + (k % 4) * 40.0, 120.0, rng, "Far%d" % (k // 2))
        snow_isle(I, icicles=7, drifts=6)
        peak(I, rng, 160.0 + (k % 3) * 60.0, 70.0)
        pines_on(I, 6, rng, I.reg, avoid=((0, 20, 74),), f=(0.55, 0.9), s=(1.5, 2.0), gap=20.0)


# ---------------------------------------------------------------------------------- W (inner): THE PENGUIN ROOKERY
# map3-4 (owner 2026-11-28: "you should add like penguins on an island or create another island for them"): an island
# of their own (my pick, told him: it reads as its own place) in the west gap between the floes, near the arena so they
# can be seen; low (top -10), so the pine hill behind stays in view, and off the north line to the lighthouse. Bare rock,
# snow and ice (no pines, no people): an open-water hole they dive into, broken ice round it, a drift mound they slide
# down, granite boulders on the shore. The penguins themselves are life (harbour_life.py). Built LAST, so every other
# island's geometry is exactly as before.
# map3-6: moved further out (near edge 288 -> ~374 from the centre); the west gap had no room that far out, so it turned
# to the NNW gap between the town and the lighthouse rock (low, under the sight line to the lighthouse). Was (-352, 36).
ROOKERY = dict(cx=-136.0, cz=-424.0, rx=66.0, rz=56.0, top=-10.0, depth=90.0)


def rookery_isle():
    rng = random.Random(3501)
    R = ROOKERY
    I = Isle("Rookery", R["cx"], R["cz"], R["rx"], R["rz"], R["top"], R["depth"], rng, "Rookery", hole=0.52)
    snow_isle(I, icicles=10, drifts=8)
    reg, el, y = I.reg, "Town", I.ice_h()
    hu, hv = 6.0, -4.0  # the open water, a little toward the arena
    place(el, "ice_dark", disc(6.5, 0.15, 14), I.M @ T(hu, hv, y + 0.02), reg)
    for k in range(10):  # broken ice heaped round it
        a = k / 10 * math.tau + rng.uniform(-0.2, 0.2)
        r = rng.uniform(7.4, 9.2)
        place(el, "ice_sheet", bbox((rng.uniform(2.4, 3.8), rng.uniform(1.6, 2.6), 0.6), 0.2),
              I.M @ T(hu + math.cos(a) * r, hv + math.sin(a) * r, y - 0.2) @ Rz(a + rng.uniform(-0.4, 0.4)) @ Rx(rng.uniform(-0.25, 0.25)), reg)
    mu, mv = -22.0, 30.0  # the drift mound on the back shore: their slide down onto the ice
    place(el, "snow_top", flatlump(15.0, rng, squash=0.4), I.M @ T(mu, mv, I.surf(mu, mv) - 1.0) @ Rz(rng.uniform(0, 6)), reg)
    outcrops(I, 7, rng, reg, f=(0.6, 0.92), size=(6.0, 12.0))
    for k in range(4):
        u, v = I.edge_at(rng.uniform(0, math.tau), rng.uniform(0.62, 0.85))
        place(el, "snow_top", flatlump(rng.uniform(3.0, 5.0), rng, squash=0.35), I.M @ T(u, v, I.surf(u, v) - 0.2), reg)
    life("rookery", hole=I.M @ Vector((hu, hv, y)), hole_r=6.5, mound=I.M @ Vector((mu, mv, I.surf(mu, mv) - 1.0 + 15.0 * 0.4 * 0.9)), mound_r=15.0, reg=reg)


# ---------------------------------------------------------------------------------- THE ARENA (map3-5, 2026-11-28)
# His floor (Arena Maps: MAP 3's FLOOR, PICKED; harbour_look.py kind "1"): packed snow, worn grey-blue in the middle and
# on the spawn ring, the winding clear-ice stream toward the lighthouse, E's ice patches kept off it (smooth, NO lines:
# Arena Maps, NO LINES IN MAP 3's ICE). As Map 2's (map2-6, map2-11): FLAT-COLOUR meshes cut on the 2-stud grid
# (harbour_floor.py, shared with the ground painter harbour_ground.py), PAINTED (no bake); the painted ground map and the
# grain go under the studs (harbour_ground.py).
FLOOR_STUDS = {"image": "design/maps/suite/patterns/stud_overlay.png", "tile": 4, "transparency": 0.2}
ARENA_CLEAR = -1.5  # nothing of the edge's rock or snow rises above this under the arena (map3-5: rocks poked through)


def flat_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = tuple((c / 255.0) ** 2.2 for c in rgb) + (1.0,)
    p.inputs["Roughness"].default_value = 0.9
    return m


# THE CUT FLOOR (artpass-8, 2026-12-01; his yes to the play-test preview): the floor's pieces come from
# harbour_floor_cut.py (its docstring has the why): fresh snow, trodden snow, its shadow lip, packed snow, frost and ice,
# all on one plane with shared outlines; the snow runs to the rim, so the cell floor's Edge ring is not built.
# `--floor=cells` builds the floor as it was until then (five meshes on the 2-stud grid).
FLOOR_CUT = "--floor=cells" not in sys.argv
FLOOR_OUT = 0.1  # the cut floor reaches this far past the circle, as Map 1's


def arena_floor_cut():
    """The fighting surface as harbour_floor_cut.py cuts it: six flat meshes that never overlap. No texture and no UVs:
    each takes its flat colour, Material and Textures in Studio (floor_setup.luau)."""
    if _d not in sys.path:
        sys.path.insert(0, _d)
    import hashlib

    import harbour_floor as HF

    # the pieces are cut by `python harbour_floor_cut.py shapes` (numpy + scipy: not in Blender's Python) and read here
    src = os.path.join(_d, "..", "out", "suite", "harbour_floor_cut")
    assert os.path.exists(os.path.join(src, "pieces.json")), "run `python harbour_floor_cut.py shapes` first"
    S = json.load(open(os.path.join(src, "shapes.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(src, "pieces.json"), encoding="utf-8"))
    sha = hashlib.sha1(open(os.path.join(_d, "harbour_floor_cut.py"), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    assert meta["source_sha1"] == sha, "harbour_floor_cut.py changed since its shapes were cut: run `python harbour_floor_cut.py shapes`"
    names, area = [], {}
    for layer in meta["order"]:
        d = S[layer]
        part = meta["pieces"][layer]["mesh"].split("_", 1)[1]
        bm = bmesh.new()
        vs = [bm.verts.new((d["v"][2 * k], -d["v"][2 * k + 1], 0.0)) for k in range(len(d["v"]) // 2)]
        flat = 0
        for k in range(0, len(d["t"]), 3):
            a, b, c = (vs[i].co for i in d["t"][k : k + 3])
            # the cut leaves a few triangles of no area (three points in a line after rounding to 0.001): they draw
            # nothing and are left out; a real triangle that looked down would stop the build
            if (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) < 1e-6:
                flat += 1
                continue
            bm.faces.new((vs[d["t"][k]], vs[d["t"][k + 1]], vs[d["t"][k + 2]]))
        bm.normal_update()
        assert all(f.normal.z > 0.5 for f in bm.faces), ("a face of the cut floor does not look up", layer)
        assert flat <= len(d["t"]) // 3 // 50, ("too many flat triangles in the cut floor", layer, flat)
        area[layer] = sum(f.calc_area() for f in bm.faces)
        rgb = tuple(meta["pieces"][layer]["colour"])
        obj = make(f"Map_{NAME}_Floor", part, "snow_top", bm, "Map")
        obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_{part}_Flat", rgb))
        PAINTED.append(obj)
        names.append((obj.name, rgb))
        print(f"FLOOR {obj.name}: {len(obj.data.polygons)} triangles" + (f" ({flat} of no area left out)" if flat else ""), flush=True)
    n = 256
    disc = 0.5 * n * (HF.R + FLOOR_OUT) ** 2 * math.sin(math.tau / n)
    assert abs(sum(area.values()) - disc) < 1.0, ("the cut floor does not add up", area, disc)
    print("FLOOR cut: " + ", ".join(f"{k} {v / disc:.1%}" for k, v in area.items()), flush=True)
    map_data(("Floor", "Rim"), HF.SNOW_RGB, "Snow")
    DATA["floor_studs"] = dict(FLOOR_STUDS, colours={nm: list(rgb) for nm, rgb in names})


def arena_floor():
    if FLOOR_CUT:
        return arena_floor_cut()
    sys.path.insert(0, _d)
    import harbour_floor as HF
    L_ = HF.layout()

    def cells_mesh(mask):
        bm = bmesh.new()
        for j, i in zip(*np.nonzero(mask)):
            x0, y0 = HF.cell_box(j, i)
            bm.faces.new([bm.verts.new((x0 + dx, y0 + dy, 0.0)) for dx, dy in ((0, 0), (HF.CELL, 0), (HF.CELL, HF.CELL), (0, HF.CELL))])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        _orient_up(bm)
        return bm

    names = []

    def add(part, mask, rgb):
        obj = make(f"Map_{NAME}_Floor", part, "snow_top", cells_mesh(mask), "Map")
        obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_{part}_Flat", rgb))
        PAINTED.append(obj)
        names.append((obj.name, rgb))
    add("Snow", L_["snow"], HF.SNOW_RGB)
    add("Trod", L_["trod"], HF.TROD_RGB)
    add("Stream", L_["stream"], HF.STREAM_RGB)
    # E's ice patches: ONE smooth piece each, one flat colour, NO plate tones and NO crack lines (owner 2026-11-28, map3-5:
    # "i HATE the lines through these little ice puddles, they're TOO similar to ... map 2"; Arena Maps: NO LINES IN MAP 3's
    # ICE). Their pattern is paint (harbour_ground.py): HIS PICK, marbled slush (map3-5), with a rim, mottle and fish.
    add("Patch", L_["plate"], HF.PATCH_RGB)
    # the edge: the circle with every cell's outline cut out of it (Map 1's and Map 2's method)
    hm = cells_mesh(L_["inside"])
    outline = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in hm.edges if len(e.link_faces) == 1]
    hm.free()
    gm = bmesh.new()
    n = 256
    ringv = [gm.verts.new((math.cos(k / n * math.tau) * HF.R, math.sin(k / n * math.tau) * HF.R, 0.0)) for k in range(n)]
    for k in range(n):
        gm.edges.new((ringv[k], ringv[(k + 1) % n]))
    seen = {}

    def vert(co):
        kk = (round(co.x, 3), round(co.y, 3))
        if kk not in seen:
            seen[kk] = gm.verts.new((co.x, co.y, 0.0))
        return seen[kk]
    for a, b in outline:
        gm.edges.new((vert(a), vert(b)))
    bmesh.ops.triangle_fill(gm, use_beauty=True, use_dissolve=False, edges=gm.edges[:], normal=(0.0, 0.0, 1.0))
    _orient_up(gm)
    obj = make(f"Map_{NAME}_Floor", "Edge", "snow_top", gm, "Map")
    obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_Edge_Flat", HF.EDGE_RGB))
    PAINTED.append(obj)
    names.append((obj.name, HF.EDGE_RGB))
    print("FLOOR", {k: int(L_[k].sum()) for k in ("inside", "snow", "trod", "stream", "plate")}, flush=True)
    map_data(("Floor", "Rim"), HF.SNOW_RGB, "Snow")
    DATA["floor_studs"] = dict(FLOOR_STUDS, colours={nm: list(rgb) for nm, rgb in names})


def arena_edge():
    """Under the floor's edge, in the islands' body (map3-2, Map 1's at Map 3's bar): the snow rolling over the lip as
    a CORNICE that never rises above the floor (it starts a hair under it, flush with the circle), a band of frozen earth,
    three bands of faceted granite stepping in to a keel with snow on some ledges, a hidden core, and icicle clusters
    hanging all round. Decoration only: the game's collider is the floor."""
    rng = random.Random(3601)
    el, reg, n, top, depth = "Rim", "Arena", 160, 0.0, 230.0
    assert ARENA_CLEAR < 0
    Rr = 180.0

    def ring(bm_, f, h, wob=0.0, seed=0):
        return [bm_.verts.new((math.cos(k / n * math.tau) * Rr * f, math.sin(k / n * math.tau) * Rr * f, h + wob * math.sin(k * 1.7 + seed))) for k in range(n)]
    bm = bmesh.new()
    rings = [ring(bm, f, dh, wob, sd) for f, dh, wob, sd in ((1.0, -0.06, 0.0, 0), (1.006, -0.8, 0.15, 1), (1.018, -2.6, 0.7, 2), (1.013, -4.8, 0.9, 3), (0.994, -6.4, 0.8, 4))]
    _sheet(bm, rings)
    place(el, "snow_top", bm, Matrix(), reg)
    sb = bmesh.new()
    band = [ring(sb, f, top + h, w, s) for f, h, w, s in ((0.995, -6.0, 0.8, 5), (0.975, -10.0, 1.4, 6), (0.95, -14.0, 2.0, 7))]
    _sheet(sb, band)
    place(el, "soil", sb, Matrix(), reg)
    size = Rr
    base_h = top - 13.0
    for frac, drop, sz, key, snowy in ((0.86, 0.05, 0.28, "stone_granite", 0.45), (0.66, 0.3, 0.34, "stone_granite", 0.5), (0.42, 0.6, 0.4, "stone_deep", 0.0)):
        per = math.pi * 2 * Rr * frac
        cnt = max(5, int(per / (size * sz * 0.85) * 0.85))
        for k in range(cnt):
            a = (k + rng.uniform(-0.3, 0.3)) / cnt * math.tau
            big = rng.uniform(0.6, 1.4)
            s3 = (size * sz * big * 1.3, size * sz * big * 1.15, size * sz * big * 1.4)
            cb = chunk(s3, rng, cuts=rng.randint(8, 11), bevel=0.0)
            foot = base_h - depth * drop - s3[2] * 0.6 + rng.uniform(-0.1, 0.1) * depth
            u, v = math.cos(a) * Rr * frac, math.sin(a) * Rr * frac
            rot = Rz(rng.uniform(0, 6.28)) @ Ry(rng.uniform(-0.2, 0.2))
            # owner 2026-11-28 ("there are some rocks on top of the arena, like white and grey ones"): the biggest chunks
            # reached 9.6 studs ABOVE the floor (and their snow caps 7.9). Under the arena every piece stays 1.5 under it.
            top_z = max((rot @ vv.co).z for vv in cb.verts)
            foot = min(foot, ARENA_CLEAR - top_z)
            place(el, key, cb, T(u, v, foot) @ rot, reg)
            if rng.random() < snowy:
                r = s3[0] * rng.uniform(0.2, 0.28)
                out = Vector((math.cos(a), math.sin(a), 0.0)) * s3[0] * 0.08
                cap = flatlump(r, rng, squash=0.42, jitter=0.18)
                zc = min(foot + s3[2] * 0.74, ARENA_CLEAR - max(vv.co.z for vv in cap.verts))
                place(el, "snow_top", cap, T(u + out.x, v + out.y, zc), reg)
    for f2, d2 in ((0.55, 0.62), (0.3, 0.92)):
        cb = chunk((Rr * f2 * 1.6, Rr * f2 * 1.6, depth * 0.55), rng, cuts=13, bevel=0.0)
        place(el, "stone_deep", cb, T(0, 0, base_h - depth * d2) @ Rz(rng.uniform(0, 6.28)), reg)
    core = bmesh.new()
    loops = [ring(core, fr_, hh) for fr_, hh in ((0.93, top - 5.0), (0.7, base_h - depth * 0.3), (0.35, base_h - depth * 0.8))]
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    _sheet(core, loops)
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    place(el, "stone_deep", core, Matrix(), reg)
    for c in range(28):  # icicle clusters all round under the cornice
        t0 = (c + rng.uniform(-0.3, 0.3)) / 28 * math.tau
        for q in range(rng.randint(4, 7)):
            t = t0 + q * rng.uniform(0.008, 0.014)
            Lc = rng.uniform(7.0, 21.0) * (1.0 if q % 2 else 0.55)
            ib = bmesh.new()
            tube(ib, [(0, 0, 0.6), (0, 0, -Lc * 0.5), (0, 0, -Lc)], [rng.uniform(0.9, 1.4), 0.6, 0.08], sides=5, rng=rng)
            place(el, "ice_icicle", ib, T(math.cos(t) * Rr * 1.008, math.sin(t) * Rr * 1.008, top - 4.4), reg)


def arena():
    arena_floor()
    arena_edge()


# ---------------------------------------------------------------------------------- SNOWMEN (map3-6, 2026-11-28)
# Owner: "wait cna we add snowman on some of the islands". Five, each its own, on the arena side of five islands, clear of
# everything the islands and the life put there (the life anchors), in their OWN element and one region ("Snowmen"), so
# the approved islands' meshes are untouched; built LAST (`--only Snowmen` builds just them from harbour_r4_dry's frames).
PAL.update({"paint_carrot": (srgb(232, 122, 44), srgb(250, 164, 84), srgb(160, 70, 34))})
SNOWMEN = (("Town", "top", "paint_red"), ("Lighthouse", "bucket", "paint_teal"), ("Camp", "beanie", "paint_mustard"),
           ("Racks", "pot", "paint_navy"), ("Bay", "beanie", "paint_red"))
SNOW_R4 = os.path.join(_d, "..", "out", "suite", "harbour_r4_dry", "landmarks.json")


class _Frame:
    """An island's frame from its recorded data (harbour.py's Isle maths, nothing built or registered)."""

    def __init__(self, name, d):
        self.name, self.M = name, Matrix(d["M"])
        self.rx, self.rz, self.top, self.hole, self.hill = d["rx"], d["rz"], d["top"], d["hole"], d["hill"] or 0.0
        s = sum(map(ord, name))
        self.shape = lambda a: 1.0 + 0.06 * math.sin(3 * a + s) + 0.035 * math.sin(5 * a + s * 0.7) + 0.02 * math.sin(9 * a + s * 1.3)

    def f(self, u, v):
        return math.hypot(u / self.rx, v / self.rz) / self.shape(math.atan2(v / self.rz, u / self.rx))

    def surf(self, u, v):
        f = self.f(u, v)
        if self.hole and f < self.hole:
            return self.top - 0.9
        return self.top + 0.8 * (1.0 - min(1.0, f)) + self.hill * math.exp(-((f / 0.5) ** 2))

    def pt(self, u, v, h):
        return self.M @ Vector((u, v, h))


def snowman(p, yaw, s, hat, scarf, rng, reg, el="Snowman"):
    """A snowman facing local -y: three faceted snowballs on a drift, coal eyes and buttons, a carrot nose, stick arms
    with twigs, a scarf with a hanging end, and a hat (top hat, bucket, knit beanie with a bobble, or an old pot)."""
    m = Matrix.Translation(p) @ Rz(yaw) @ Matrix.Scale(s, 4)
    place(el, "snow_top", flatlump(3.6, rng, squash=0.3), m @ T(0, 0, -0.3) @ Rz(rng.uniform(0, 6.28)), reg)
    for r, z in ((2.7, 2.1), (2.0, 5.5), (1.4, 8.0)):
        place(el, "snow_top", lump(r, rng, squash=0.94, jitter=0.05, subdiv=2, flat_bottom=0.1), m @ T(0, 0, z) @ Rz(rng.uniform(0, 6.28)), reg)
    for sx in (-0.48, 0.48):  # coal eyes
        place(el, "bark_tar", bbox((0.36, 0.3, 0.36), 0.08), m @ T(sx, -1.22, 8.2), reg)
    place(el, "paint_carrot", cone(0.32, 1.8, 6), m @ T(0, -1.2, 7.95) @ Rx(math.pi / 2 - 0.12), reg)  # the carrot
    for z in (4.9, 5.6, 6.3):  # coal buttons
        y = -math.sqrt(max(0.1, 2.0 ** 2 - (z - 5.5) ** 2)) + 0.05
        place(el, "bark_tar", bbox((0.42, 0.34, 0.42), 0.08), m @ T(0, y, z - 0.21), reg)
    for sd in (-1, 1):  # stick arms with twigs
        a0, a1 = Vector((sd * 1.7, 0.0, 6.0)), Vector((sd * 4.3, -0.3, 7.7 + rng.uniform(-0.6, 0.6)))
        place(el, "bark", rod(a0, a1, 0.15, 5), m, reg)
        mid = a0.lerp(a1, 0.75)
        place(el, "bark", rod(mid, mid + Vector((sd * 0.5, -0.2, 1.0)), 0.09, 4), m, reg)
        place(el, "bark", rod(a1, a1 + Vector((sd * 0.7, 0.1, 0.3)), 0.08, 4), m, reg)
    place(el, scarf, hoop(1.5, 0.34, sides=6, n=20), m @ T(0, 0, 7.05) @ Rx(math.pi / 2), reg)  # the scarf, its end hanging
    place(el, scarf, bbox((0.75, 0.3, 2.3), 0.08), m @ T(0.8, -1.55, 4.75) @ Ry(0.12) @ Rx(-0.12), reg)
    if hat == "top":
        place(el, "bark_tar", disc(1.55, 0.22, 12), m @ T(0, 0, 9.15), reg)
        place(el, "bark_tar", cone(0.95, 2.1, 10, r2=0.98), m @ T(0, 0, 9.3), reg)
        place(el, "paint_red", cone(1.0, 0.38, 10, r2=1.0), m @ T(0, 0, 9.4), reg)
    elif hat == "bucket":
        place(el, "paint_navy", cone(1.25, 1.6, 10, r2=1.0), m @ T(0, 0, 9.0) @ Ry(0.16), reg)
        place(el, "paint_white", hoop(1.1, 0.07, sides=4, n=12, arc=math.pi), m @ T(0, 0, 10.1) @ Ry(0.16), reg)
    elif hat == "beanie":
        place(el, scarf, cone(1.38, 1.3, 10, r2=0.55), m @ T(0, 0, 8.95), reg)
        place(el, "paint_white", cone(1.46, 0.45, 10, r2=1.46), m @ T(0, 0, 8.85), reg)
        place(el, "paint_white", lump(0.5, rng, squash=0.95, jitter=0.05, subdiv=1, flat_bottom=0.0), m @ T(0, 0, 10.45), reg)
    elif hat == "pot":
        place(el, "stone_slate", cone(1.25, 1.1, 10, r2=1.15), m @ T(0, 0, 9.0) @ Ry(-0.12), reg)
        place(el, "stone_slate", rod(Vector((1.1, 0, 9.5)), Vector((2.5, 0, 9.3)), 0.14, 4), m @ Ry(-0.12), reg)


def snowmen():
    rng = random.Random(3901)
    full = bool(LIFE_AT.get("pine"))  # a whole-map build has recorded everything; `--only Snowmen` reads harbour_r4_dry's
    src = DATA if full else json.load(open(SNOW_R4, encoding="utf-8"))
    LA, IS = (LIFE_AT if full else src["life"]), src["isles"]
    obs = []  # (x, y, radius) in Blender: everything a snowman must keep clear of
    for p in LA.get("pine", []):
        obs.append((p["p"][0], p["p"][1], 11.0 * p["s"] * 0.95 + 1.0))
    for r in LA.get("roof", []):
        t = Matrix(r["m"]).translation
        obs.append((t.x, t.y, math.hypot(r["w"] + 2 * r["over_l"], r["d"] + 2 * r["over_d"]) / 2 + 3.0))
    for h in LA.get("hut", []):
        for k, rad in (("m", 8.5), ("hole", 4.0), ("stool", 3.0)):
            q = Matrix(h["m"]).translation if k == "m" else Vector(h[k])
            obs.append((q.x, q.y, rad))
    for r in LA.get("rack", []):
        t = Matrix(r["m"]).translation
        obs.append((t.x, t.y, r["length"] / 2 + 5.0))
    for ln in LA.get("lane", []):
        obs += [(p[0], p[1], ln["w"] / 2 + 2.5) for p in ln["pts"]]
    obs += [(p["p"][0], p["p"][1], 3.0) for p in LA.get("lamp", [])]
    obs += [(p["p"][0], p["p"][1], 5.0) for p in LA.get("door", [])]
    obs += [(Matrix(c["m"]).translation.x, Matrix(c["m"]).translation.y, math.hypot(c["w"], c["d"]) / 2 + 12.0) for c in LA.get("cabin", [])]
    obs += [(Matrix(b["m"]).translation.x, Matrix(b["m"]).translation.y, 20.0) for b in LA.get("boat", [])]
    obs += [(h["top"][0], h["top"][1], 5.0) for h in LA.get("hoist", [])]
    obs += [(t["hole"][0], t["hole"][1], 3.5) for t in LA.get("tipup", [])]
    obs += [(Matrix(p["m"]).translation.x, Matrix(p["m"]).translation.y, 3.0) for p in LA.get("pennant", [])]
    for key, rad in (("smokehouse", 16.0), ("campfire", 10.0), ("lamp", 40.0)):
        d = src.get(key)
        if d:
            obs.append((d["x"], -d["z"], rad))
    sh, racks = src.get("smokehouse"), LA.get("rack", [])
    if sh and racks:  # the fox's path from the smokehouse to the rack nearest the arena (harbour_life.py Q)
        a = Vector((sh["x"], -sh["z"], 0.0))
        b = min((Matrix(r["m"]).translation for r in racks), key=lambda t: t.length)
        obs += [(a.lerp(b, q / 10).x, a.lerp(b, q / 10).y, 6.0) for q in range(11)]
    O = np.array(obs)
    placed = []
    for name, hat, scarf in SNOWMEN:
        I = _Frame(name, IS[name])
        fmin = (I.hole + 0.08) if I.hole else 0.3
        best = None
        for _ in range(4000):
            ang = rng.uniform(math.pi * 1.12, math.pi * 1.88)  # the arena side (local -y)
            f = rng.uniform(fmin, 0.84)
            u, v = math.cos(ang) * I.rx * f * I.shape(ang), math.sin(ang) * I.rz * f * I.shape(ang)
            if not (fmin <= I.f(u, v) <= 0.86):
                continue
            p = I.pt(u, v, 0.0)
            gap = np.hypot(O[:, 0] - p.x, O[:, 1] - p.y) - O[:, 2]
            if gap.min() < 3.2 or any((p - q).length < 30 for q in placed):
                continue
            score = p.length + rng.uniform(0, 6)
            if best is None or score < best[0]:
                best = (score, u, v, float(gap.min()))
        if best is None:
            print("SNOWMAN no clear spot on", name, flush=True)
            continue
        _, u, v, gap = best
        p = I.pt(u, v, I.surf(u, v))
        d = Vector((-p.x, -p.y, 0.0)).normalized()
        yaw = math.atan2(d.x, -d.y) + rng.uniform(-0.3, 0.3)
        snowman(p, yaw, 0.9, hat, scarf, rng, "Snowmen")
        placed.append(Vector((p.x, p.y, 0.0)))
        life("snowman", p=p, yaw=yaw, isle=name, hat=hat, reg="Snowmen")
        print(f"SNOWMAN {name} at {p.x:.0f},{p.y:.0f},{p.z:.1f} clear by {gap:.1f}", flush=True)


import random  # noqa: E402

# --- map3s-1 (2026-11-29): THE GAME BUILD (`--game`) -----------------------------------------------------------------
# The swinging pieces of life I and G (harbour_life.py: 7 hoisted crates, 16 cod pairs on the rack nearest the arena,
# the fluttering flags, the 2 tip-ups that spring) were MOVED OUT of the baked meshes in his Blender (split_out). For
# the game they are made their OWN meshes at build time, before the paint: the same faces, chosen by the same anchors
# (LIFE_AT) and the same tests as harbour_life.py, moved into bags of element "Life", region = the piece
# (Map_Harbour_Life_<Material>_<Piece>), so each is baked on its own; harbour_game.py then packs each piece's keys into
# one mesh. Their pivots go into DATA["swings"] (Blender world frames) for the game's MapMotion (piece 3). No rng is drawn.
GAME = "--game" in sys.argv
KEYNAME = {"paint_red": "Red", "paint_mustard": "Mustard", "paint_navy": "Navy", "paint_white": "White", "paint_teal": "Teal"}


def _move_faces(element, material, region, pred, piece):
    """Moves the faces whose centres pass `pred` out of every bag (element, material, *, *, region) into the bag
    ("Life", material, key, family, piece). Returns the number of faces moved."""
    moved = 0
    for (el, mat, key, fam, reg), bags in list(BAGS.items()):
        if (el, mat, reg) != (element, material, region):
            continue
        for bag in bags:
            bm = bag[0]
            sel = [f for f in bm.faces if pred(f.calc_center_median())]
            if not sel:
                continue
            dst = BAGS.setdefault(("Life", mat, key, fam, piece), [[bmesh.new(), 0]])[0]
            vmap = {}
            for f in sel:
                vs = []
                for v in f.verts:
                    if v not in vmap:
                        vmap[v] = dst[0].verts.new(v.co)
                    vs.append(vmap[v])
                try:
                    dst[0].faces.new(vs)
                except ValueError:
                    continue
            dst[1] += len(sel)
            bag[1] -= len(sel)
            bmesh.ops.delete(bm, geom=sel, context="FACES")
            moved += len(sel)
    return moved


def _pennant_pred(pen):
    mi = Matrix(pen["m"]).inverted()
    h, k = pen["h"], pen["k"]

    def pred(c):
        q = mi @ c
        return -0.1 < q.x < 2.6 * k + 0.1 and abs(q.y) < 0.2 and h - 1.6 * k - 0.1 < q.z < h + 0.1
    return pred


def game_swings():
    """harbour_life.py piece G's two tip-ups and piece I's hoists, cod and flags, as their own meshes (see above)."""
    LA = LIFE_AT
    V = Vector
    swings = DATA.setdefault("swings", [])

    def keep(piece, kind, pivot, n, **kw):
        assert n > 0, f"swing piece {piece}: no faces found"
        swings.append({"piece": piece, "mesh": f"Map_{NAME}_Life_{piece}", "kind": kind, "m": _j(pivot), "faces": n, **kw})
    # G: the two tip-ups nearest the arena (stick + flag, pivoted at the pennant's frame on the ice)
    tips = sorted(LA["tipup"], key=lambda t: V(t["stick"]).length)[:2]
    pens = [p for p in LA["pennant"] if p["reg"] == "Camp"]
    springing = []
    for k, t in enumerate(tips):
        st = V(t["stick"])
        pen = min(pens, key=lambda p: (Matrix(p["m"]).translation - st).length)
        springing.append(st)
        n = _move_faces("Town", "Bark", "Camp", lambda c, st=st: math.hypot(c.x - st.x, c.y - st.y) < 0.35 and st.z - 0.2 < c.z < st.z + 4.6, f"Tipup{k}")
        n += _move_faces("Town", KEYNAME[pen["key"]], "Camp", _pennant_pred(pen), f"Tipup{k}")
        keep(f"Tipup{k}", "tipup", Matrix(pen["m"]), n)
    # I: hoisted crates on their ropes (the warehouses' hoists and the jib crane)
    for k, h in enumerate(LA["hoist"]):
        top = V(h["top"])
        cw, cd, ch = h["crate"]
        r = math.hypot(cw, cd) / 2 + 0.4
        lo = top.z - h["drop"] - ch - 0.6
        n = 0
        for mat in ("Bark", "Plank", "Top"):
            n += _move_faces("Town", mat, h["reg"], lambda c, top=top, r=r, lo=lo: math.hypot(c.x - top.x, c.y - top.y) < r and lo < c.z < top.z + 0.05, f"Hoist{k}")
        keep(f"Hoist{k}", "hoist", Matrix.Translation(top) @ Matrix.Rotation(h["yaw"], 4, "Z"), n, crane=bool(h.get("crane")))
    # I: up to 16 cod pairs on the rack nearest the arena, at least 3 studs apart, each pivoted on the bar
    rack = min(LA["rack"], key=lambda r_: Matrix(r_["m"]).translation.length)
    rm = Matrix(rack["m"])
    rmi = rm.inverted()
    near = [c for c in LA["cod"] if abs((rmi @ V(c["p"])).x) < rack["length"] / 2 + 1 and abs((rmi @ V(c["p"])).y) < 3]
    near.sort(key=lambda c: V(c["p"]).length)
    chosen = []
    for c in near:
        p = V(c["p"])
        if all((p - V(q["p"])).length > 3.0 for q in chosen):
            chosen.append(c)
        if len(chosen) >= 16:
            break
    rot = rm.to_3x3().normalized().to_4x4()
    for k, c in enumerate(chosen):
        p, fl = V(c["p"]), c["fl"]
        n = _move_faces("Town", "Fish", "Racks", lambda q, p=p, fl=fl: math.hypot(q.x - p.x, q.y - p.y) < 1.3 and p.z - fl - 0.3 < q.z < p.z + 0.25, f"Cod{k}")
        keep(f"Cod{k}", "cod", Matrix.Translation(p) @ rot, n)
    # I: the flags (every pennant but the two springing tip-ups'), pivoted at the pole
    nf = 0
    for pen in LA["pennant"]:
        pm = Matrix(pen["m"])
        if pen["reg"] == "Camp" and any((pm.translation - s).length < 0.3 for s in springing):
            continue
        n = _move_faces("Town", KEYNAME[pen["key"]], pen["reg"], _pennant_pred(pen), f"Flag{nf}")
        keep(f"Flag{nf}", "flag", pm @ Matrix.Translation((0, 0, pen["h"] - 0.8 * pen["k"])), n, tall=pen["h"] > 10)
        nf += 1
    # m1 (2026-12-03): the new islands' moving pieces (harbour_more.py's mplace: the wheel, its 12 cabins, the bear's hoist block), found by
    # each placed face's middle, so nothing is guessed from where things stand
    from mathutils.kdtree import KDTree

    for piece, rec in globals().get("MOVERS", {}).items():
        n = 0
        for (el, mat, reg), cs in rec["faces"].items():
            kd = KDTree(len(cs))
            for i, c in enumerate(cs):
                kd.insert(c, i)
            kd.balance()
            n += _move_faces(el, mat, reg, lambda c, kd=kd: kd.find(c)[2] < 0.005, piece)
        want = sum(len(cs) for cs in rec["faces"].values())
        assert n == want, f"mover {piece}: {n} faces found of {want}"
        keep(piece, rec["kind"], Matrix(rec["m"]), n, **{k: v for k, v in rec.items() if k not in ("kind", "m", "faces")})
    print("SWINGS", len(swings), [(s["piece"], s["faces"]) for s in swings], flush=True)


paint_floor = lambda *a, **k: None  # noqa: E731  (the floor is flat-colour meshes: arena_floor)
DATA["jobs"] = {
    "Town": "the harbour town (NW)", "Lighthouse": "the lighthouse rock (N, landmark)", "Bay": "the frozen bay, the fleet iced in (NE)",
    "Quay": "the quay warehouses (E)", "Camp": "the ice-fishing camp (SE)", "Racks": "fish racks and the smokehouse (SW)",
    "Pines": "the pine hill (W)", "Cliff": "the cliff and its frozen waterfall (NNW)", "Breaker": "the old ice-breaker (NNE)",
    "Floes": "four ice floes near the arena", "Far": "a ring of snowy peaks (south open for the lobby)",
    "Rookery": "the penguin rookery (W, near the arena; map3-4, his idea)",
}
ALL_ISLES = {"Town": harbour_town, "Lighthouse": lighthouse_isle, "Bay": bay_isle, "Quay": quay_isle, "Camp": camp_isle, "Racks": racks_isle,
             "Pines": pine_isle, "Cliff": cliff_isle, "Breaker": breaker_isle, "Floes": floes, "Far": far_peaks, "Rookery": rookery_isle,
             "Arena": arena, "Snowmen": snowmen}
if NEXT:  # the new islands stand after every older one and before the snowmen
    _p = os.path.join(_d, "harbour_more.py")
    exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))  # noqa: S102
    _last = {k: ALL_ISLES.pop(k) for k in ("Arena", "Snowmen")}
    ALL_ISLES.update(MORE)  # noqa: F821
    ALL_ISLES.update(_last)
BUILDERS = [harbour_town] if SAMPLE else ([ALL_ISLES[n] for n in ONLY] if ONLY else list(ALL_ISLES.values()))
if GAME:  # map3s-1: the swinging pieces become their own meshes after everything is built, before flush and the paint
    assert not ONLY and not SAMPLE, "--game builds the whole map"
    BUILDERS.append(game_swings)
sketch_run(NAME, BUILDERS, lambda X, Z: None, landmark=())
