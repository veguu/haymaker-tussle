"""MAP 3's FLOOR, CUT (artpass-8, 2026-12-01; the owner's yes to the play-test preview: "ok yeah do it for that too"): the
Frozen Harbour's floor finished to the standard of Quarry's, his benchmark (`Arena Maps.md`, "THE BENCHMARK RULING"), with
Harbour's OWN materials. Meadow's method (meadow_floor.py): EVERY MATERIAL BOUNDARY IS GEOMETRY. The floor is cut into
pieces on one plane that share their outlines, each its own mesh with one flat colour and its own fine tile:

  Floor_Snow    fresh snow: the ground image (one calm middle value, bluer hollows a step down), grain A, and over
                them the SNOW TILE (m2b, 2026-12-04, his B "deep powder": shaded bumps at real size, 512 px over 24
                studs, lit on the sun side, blue on the other; the hollows bluer and wider)
  Floor_Trod    trodden snow: a step darker and greyer, a scalloped outline (boot lobes), grain B (prints pressed in)
  Floor_Lip     the slim blue shadow inside a trodden stand's SUNWARD edge (the step down from the fresh snow)
  Floor_Packed  packed snow: the hard blue-grey cores where the wear is hardest, off the middle of their stand, tile C
  Floor_Frost   frost creeping in from the banks: a band of round fingers inside the ice's edge, in stretches
  Floor_Ice     the stream and the patches, WHERE harbour_floor.layout() HAS THEM, their 2-stud stair-steps made smooth
                curves; the patches under ICE_MIN_AREA are dropped (flecks from fighter height); its own image (pale at
                the banks to deeper in the middle) and over it the ICE TILE (m2, 2026-12-04, his C: the marbled slush
                at real size, 512 px over 24 studs, crisp swirls and small frozen bubbles, NO LINE); the one surface
                with a shine

    python harbour_floor_cut.py images [<out>]   # ground.png, ground_ice.png (1024 over 368 studs), grain_snow.png (512,
                                                 # 16 studs), grain_trod.png, packed_tile.png (256, 8 studs), ice_tile.png
                                                 # (512, 24 studs), snow_tile.png (512, 24 studs), tiles_look.jpg
    python harbour_floor_cut.py shapes [<out>]   # shapes.json + pieces.json: the cut pieces, with the counts. RUN THIS
                                                 # BEFORE harbour.py: Blender's Python has no scipy, so the build reads
                                                 # the two files from the default <out> (and refuses stale ones)
    python harbour_floor_cut.py over [<out>]     # over.jpg: straight down, flat (roads and rings only)
    python harbour_floor_cut.py studio <out> ground=<id> ground_ice=<id> grain_snow=<id> grain_trod=<id> packed_tile=<id> ice_tile=<id> snow_tile=<id>
                                                 # floor_setup.luau: colours, Materials and Textures once the meshes are in
    <out> defaults to design/maps/out/suite/harbour_floor_cut

World axes: x, z arena-local studs (Roblox); image column = +x, row = +z; Blender x = x, y = -z. North (the lighthouse)
is -z. THE WEAR IS A FIELD (eight uneven spawn pads, six scuffs at the middle distance, the fight area in the middle),
bent by a slow warp and cut where it is high; it flows round the ice with fresh snow of varying width left between.
HIS RULES IN IT: no bright flecks or dashes on a floor's main material; NO LINE on Map 3's ice (2026-11-28); nothing that
reads as a road or a ring; every map its own materials. Colours are image / part values CHOSEN ON THE FLOOR in the game's
light: never retune them in Blender or by number. `ice_cells()` is the ice on the 2-stud grid for Config/HarbourIce
(harbour_ice_luau.py). The preview's source: work/artpass-8/paint8.py (not in git).
"""
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))
import floor_tri as tri  # noqa: E402
import harbour_floor as HF  # noqa: E402
import meadow_floor as MF  # noqa: E402  (star's helpers: sstep, adiff, inside, _wrap_draw)
import paint as P  # noqa: E402  (design/maps/paint.py: numpy only)

OUT = os.path.join(os.path.dirname(HERE), "out", "suite", "harbour_floor_cut")
TAU = math.tau
RADIUS = 180.0
N, T = 1024, 368.0
SUN = math.atan2(-0.545, -0.650)  # the side the sun stands on (Lighting:GetSunDirection on the live Harbour)

C = {
    "SNOW": (196, 204, 216),
    "HOLLOW": (160, 176, 204),  # m2b B: was 176, 189, 210
    "HOLLOW_AT": 0.5,  # m2b B: was 0.56 (wider hollows)
    "DRIFT": 3.0,
    "PART": {"snow": (196, 204, 216), "trod": (166, 174, 186), "lip": (144, 156, 178), "packed": (154, 168, 191), "frost": (186, 198, 214), "ice": (100, 140, 170)},
    "G_SNOW_DARK": (158, 172, 196),
    "G_TROD_DARK": (140, 150, 168),
    "G_TROD_DEEP": (124, 136, 158),
    "G_TROD_UP": (182, 190, 202),
    "G_PACK_UP": (166, 180, 201),
    "G_PACK_DARK": (136, 152, 178),
    "ICE_MARBLE": 0.12,  # m2 C: was 0.4; the slush lives in the ice tile now
    "ICE_MIN_AREA": 180.0,
    "ICE_STEP": 1.3,
    "ICE_GAP": 1.4,
    "FROST_CUT": 0.05,
    "FROST_STREAM": 3.2,
    "FROST_PATCH": 2.2,
    "TROD_TOOTH": 2.5,
    "TROD_AMP": 0.6,
    "LIP_WIDTH": 0.32,
    "WEAR_MID": 1.3,
    "WEAR_MID_R": 72.0,
    "WEAR_PAD": 1.3,
    "WEAR_NOISE": 30.0,
    "TROD_AT": 0.52,
    "PACK_AT": 0.84,
    "PACK_INSET": 3.0,
    "TROD_MIN_AREA": 90.0,
    "PACK_MIN_AREA": 30.0,
    "WEAR_SCUFFS": [(-92, 48, 19, 10, 30), (98, -70, 18, 10, 50), (88, 44, 17, 9, -25), (-84, -70, 18, 10, 40), (24, -104, 15, 9, 10), (-20, 112, 15, 8, 80)],
    "WEAR_WARP": 18.0,
    "ICE_EDGE": (132, 168, 192),
    "ICE_DEEP": (74, 118, 158),  # m2 C: was 88, 130, 164
    "ICE_SLUSH": (150, 182, 202),
    "ICE_DEPTH": 9.0,
    "ICE_GAP_VARY": 5.0,
    "GRAIN_SHARP": 0.45,  # m2 (his C): every fine tile's blur times this (the grains were soft, not small)
    "ICE_TILE": {"studs": 24.0, "strength": 1.0, "bubbles": 60, "at": 0.47, "seed": 31},
    "SNOW_TILE": {"studs": 24.0, "seed": 51, "light": (214, 220, 230), "shade": (150, 166, 196)},  # m2b, his B
}

# layer -> (mesh, Material, Reflectance, fine tile, its studs, ground image)
PIECES = {
    "snow": ('Floor_Snow', 'Plastic', 0.0, 'grain_snow', 16, 'ground'),
    "trod": ('Floor_Trod', 'Plastic', 0.0, 'grain_trod', 8, None),
    "lip": ('Floor_Lip', 'Plastic', 0.0, None, 0, None),
    "packed": ('Floor_Packed', 'SmoothPlastic', 0.04, 'packed_tile', 8, None),
    "frost": ('Floor_Frost', 'Plastic', 0.0, 'grain_snow', 16, None),
    "ice": ('Floor_Ice', 'SmoothPlastic', 0.15, 'ice_tile', 24, 'ground_ice'),
}
ORDER = ("snow", "trod", "lip", "packed", "frost", "ice")


# --- the ice, where it is today, with smooth outlines -----------------------------------------------------------------
UP = 4  # mask pixels a 2-stud cell: 0.5 studs
PX = HF.CELL / UP
_ICE = {}


def _to_world(px, py):
    return -HF.R + (px + 0.5) * PX, HF.R - (py + 0.5) * PX  # x, z (z = -Blender y)


def _to_px(x, z):
    return (x + HF.R) / PX - 0.5, (HF.R - z) / PX - 0.5


def _contours(F, lvl=0.5):
    """Marching squares: the closed loops of F = lvl, in pixel x, y."""
    A = F > lvl
    c = A[:-1, :-1] * 1 + A[:-1, 1:] * 2 + A[1:, 1:] * 4 + A[1:, :-1] * 8
    ys, xs = np.nonzero((c > 0) & (c < 15))
    SEG = {1: ["LT"], 2: ["TR"], 3: ["LR"], 4: ["RB"], 5: ["LT", "RB"], 6: ["TB"], 7: ["LB"], 8: ["BL"], 9: ["TB"],
           10: ["TR", "BL"], 11: ["RB"], 12: ["LR"], 13: ["TR"], 14: ["LT"]}

    def eid(y, x, s):
        return {"T": ("h", y, x), "B": ("h", y + 1, x), "L": ("v", y, x), "R": ("v", y, x + 1)}[s]

    def pt(e):
        k, y, x = e
        if k == "h":
            a, b = F[y, x], F[y, x + 1]
            return (x + (lvl - a) / (b - a), float(y))
        a, b = F[y, x], F[y + 1, x]
        return (float(x), y + (lvl - a) / (b - a))

    adj = defaultdict(list)
    for y, x in zip(ys.tolist(), xs.tolist()):
        for s in SEG[int(c[y, x])]:
            e0, e1 = eid(y, x, s[0]), eid(y, x, s[1])
            adj[e0].append(e1)
            adj[e1].append(e0)
    loops, seen = [], set()
    for e in list(adj):
        if e in seen:
            continue
        loop, prev, cur = [], None, e
        while True:
            seen.add(cur)
            loop.append(pt(cur))
            nx = [n for n in adj[cur] if n != prev]
            if not nx:
                break
            prev, cur = cur, nx[0]
            if cur == e:
                break
        if len(loop) > 8:
            loops.append(np.asarray(loop))
    return loops


def _resample(poly, step):
    d = np.hypot(*(np.roll(poly, -1, 0) - poly).T)
    s = np.concatenate([[0.0], np.cumsum(d)])
    n = max(14, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=False)
    closed = np.vstack([poly, poly[:1]])
    return np.stack([np.interp(t, s, closed[:, 0]), np.interp(t, s, closed[:, 1])], 1)


def ice():
    """-> dict(loops=[(k, 2) world x, z outlines, positive area], mask, din, dout (studs to the bank, inside / outside))."""
    if _ICE:
        return _ICE
    L = HF.layout()
    m = np.kron((L["stream"] | L["plate"]).astype(np.uint8), np.ones((UP, UP), np.uint8)).astype(float)
    B = ndi.binary_fill_holes(ndi.gaussian_filter(m, 2.4) > 0.5)
    lab, n = ndi.label(B)
    area = ndi.sum(B, lab, np.arange(1, n + 1)) * PX * PX
    for k in range(n):
        if area[k] < C["ICE_MIN_AREA"]:  # a puddle that small reads as a fleck from fighter height
            B[lab == k + 1] = False
    F = ndi.gaussian_filter(B.astype(float), 1.6)
    loops = []
    for raw in _contours(F):
        raw = ndi.gaussian_filter1d(raw, 2.5, axis=0, mode="wrap")
        x, z = _to_world(raw[:, 0], raw[:, 1])
        p = _resample(np.stack([x, z], 1), C["ICE_STEP"])
        r = np.hypot(p[:, 0], p[:, 1])
        p = p * np.minimum(1.0, (RADIUS - 2.5) / r)[:, None]  # clear of the drop
        if tri.area2(p) < 0:
            p = p[::-1]
        loops.append(p)
    loops.sort(key=lambda p: -abs(tri.area2(p)))
    M = F > 0.5
    _ICE.update(loops=loops, mask=M, din=ndi.distance_transform_edt(M) * PX, dout=ndi.distance_transform_edt(~M) * PX)
    return _ICE


def _sample(field, pts):
    px, py = _to_px(pts[:, 0], pts[:, 1])
    return ndi.map_coordinates(field, [py, px], order=1, mode="nearest")


def _simple(p):
    """No two edges of the closed polygon cross (brute force, numpy)."""
    a, b = p, np.roll(p, -1, 0)
    n = len(p)
    for i in range(n):
        e0, e1 = a[i + 2 :], b[i + 2 :]
        if i == 0:
            e0, e1 = e0[:-1], e1[:-1]
        if len(e0) and tri._crosses(a[i], b[i], e0, e1):
            return False
    return True


def frost(p, seed, wmax):
    """The frost inside one ice outline: -> (inner outline q, widths w). q[i] == p[i] where there is no frost."""
    I = ice()
    rng = np.random.default_rng(seed)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    if _sample(I["din"], p + nrm * 1.5).mean() < _sample(I["din"], p - nrm * 1.5).mean():
        nrm = -nrm
    d = np.hypot(*(np.roll(p, -1, 0) - p).T)
    s = np.cumsum(d) / d.sum() * TAU
    per = d.sum()
    u = sum(a * np.sin(max(1, round(per / wl)) * s + rng.uniform(0, TAU)) for a, wl in ((0.6, 46.0), (0.45, 19.0), (0.3, 9.0)))
    # round fingers (two close waves beating), never a sawtooth
    fing = 0.62 + 0.38 * np.sin(max(2, round(per / 7.5)) * s + rng.uniform(0, TAU)) * np.sin(max(1, round(per / 11.0)) * s + rng.uniform(0, TAU))
    w = wmax * np.clip((u - C["FROST_CUT"]) / 0.7, 0.0, 1.0) * fing * rng.uniform(0.9, 1.0, len(p))
    for _ in range(8):
        deep = _sample(I["din"], p + nrm * w[:, None])
        bad = deep < 0.8 * w
        if not bad.any():
            break
        w[bad] *= 0.6
    w[w < 0.18] = 0.0
    for _ in range(8):
        q = p + nrm * w[:, None]
        if _simple(q):
            break
        w *= 0.7
        w[w < 0.18] = 0.0
    else:
        w[:] = 0.0
        q = p.copy()
    return q, w


# --- the wear: a field (spawn pads, the fight area in the middle), cut where it is high; it flows round the ice ---------
SPAWN_PHI = (114, 20, 64, 158, 205, 250, 298, 338)  # uneven pads on the spawn ring; fresh snow between them


def _grid_world():
    k = np.arange(HF.N * UP)
    px, py = np.meshgrid(k, k, indexing="xy")
    return _to_world(px.astype(float), py.astype(float))


def wear():
    """The wear's strength over the mask grid (0.5 studs): where rounds start and where the fights happen."""
    X0, Z0 = _grid_world()
    # the shapes are bent by a slow warp, so no stand is an oval
    X = X0 + (P.fbm2(X0 / 26.0 + 1.3, Z0 / 26.0 + 7.7, 93, 2) - 0.5) * 2.0 * C["WEAR_WARP"]
    Z = Z0 + (P.fbm2(X0 / 26.0 - 6.1, Z0 / 26.0 + 2.4, 94, 2) - 0.5) * 2.0 * C["WEAR_WARP"]
    r = np.hypot(X, Z)
    W = C["WEAR_MID"] * np.exp(-((r / C["WEAR_MID_R"]) ** 2))
    for k, phi in enumerate(SPAWN_PHI):
        a = math.radians(phi)
        cx, cz = 160 * math.cos(a), 160 * math.sin(a)
        du = -(X - cx) * math.sin(a) + (Z - cz) * math.cos(a)
        dv = (X - cx) * math.cos(a) + (Z - cz) * math.sin(a)
        size = (1.0, 0.85, 0.7, 0.95, 0.75, 1.0, 0.8, 0.9)[k]
        W = W + C["WEAR_PAD"] * np.exp(-((du / (17.0 * size)) ** 2) - ((dv / (9.5 * size)) ** 2))
    for x, z, s, s2, rot in C["WEAR_SCUFFS"]:  # the middle distance, where the first clashes happen
        a = math.radians(rot)
        du = (X - x) * math.cos(a) + (Z - z) * math.sin(a)
        dv = -(X - x) * math.sin(a) + (Z - z) * math.cos(a)
        W = W + C["WEAR_PAD"] * 0.9 * np.exp(-((du / s) ** 2) - ((dv / s2) ** 2))
    nz = P.fbm2(X / C["WEAR_NOISE"] + 5.3, Z / C["WEAR_NOISE"] - 2.2, 91, 3)
    return W * (0.5 + 1.0 * nz)


def _loops(mask, smooth_px, step):
    """A mask -> its smooth outlines [(k, 2) world], outer and hole loops alike."""
    F = ndi.gaussian_filter(mask.astype(float), smooth_px)
    out = []
    for raw in _contours(F):
        raw = ndi.gaussian_filter1d(raw, 2.0, axis=0, mode="wrap")
        x, z = _to_world(raw[:, 0], raw[:, 1])
        p = _resample(np.stack([x, z], 1), step)
        if tri.area2(p) < 0:
            p = p[::-1]
        out.append(p)
    return out


def _normals(p):
    """Outward normals of a loop with positive area (counter-clockwise in x, z)."""
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    return np.stack([t[:, 1], -t[:, 0]], 1)


def _scallop(p, seed, tooth, amp):
    """Boot lobes: a cusp of fresh snow pokes in every `tooth` studs, round lobes between. -> (outline, its normals)."""
    rng = np.random.default_rng(seed)
    nrm = _normals(p)
    d = np.hypot(*(np.roll(p, -1, 0) - p).T)
    s = np.concatenate([[0.0], np.cumsum(d)])
    per = s[-1]
    n = max(6, int(round(per / tooth)))
    cusp = np.sort((np.arange(n) + rng.uniform(-0.25, 0.25, n)) * per / n % per)
    closed = np.vstack([p, p[:1]])
    nclosed = np.vstack([nrm, nrm[:1]])

    def at(t):
        t = t % per
        q = np.array([np.interp(t, s, closed[:, 0]), np.interp(t, s, closed[:, 1])])
        m = np.array([np.interp(t, s, nclosed[:, 0]), np.interp(t, s, nclosed[:, 1])])
        return q, m / (np.hypot(*m) + 1e-9)

    pts, nn = [], []
    for i in range(n):
        t0 = cusp[i]
        t1 = cusp[(i + 1) % n] + (per if i == n - 1 else 0.0)
        A = amp * rng.uniform(0.35, 1.0)
        q, m = at(t0)
        pts.append(q - m * A)
        nn.append(m)
        for f, bulge in ((0.3, 0.1), (0.7, 0.1)):
            q, m = at(t0 + (t1 - t0) * f)
            pts.append(q + m * A * bulge)
            nn.append(m)
    return np.asarray(pts), np.asarray(nn)


_DESIGN = {}


def design(layout="full"):
    """-> dict(trod=[dict(outer, inner, w, holes, cores)], islands=[(hole loop, [ice loops inside])], free=[ice loops in
    open snow])."""
    if layout in _DESIGN:
        return _DESIGN[layout]
    I = ice()
    X, Z = _grid_world()
    r = np.hypot(X, Z)
    W = wear()
    if layout == "stretch":  # only the wear near the spawn view, to settle the treatment
        W = W * (np.hypot(X + 60, Z - 130) < 75)
    # the snow left between a trodden stand and the ice varies in width, so it never reads as an outline round a puddle
    gap = C["ICE_GAP"] + C["ICE_GAP_VARY"] * P.fbm2(X / 15.0 + 4.6, Z / 15.0 - 7.9, 96, 2)
    room = (I["dout"] > gap) & (r < RADIUS - 4.0)
    tm = ndi.binary_fill_holes(W > C["TROD_AT"]) & room
    tm = ndi.binary_opening(tm, iterations=3)
    lab, n = ndi.label(tm)
    area = ndi.sum(tm, lab, np.arange(1, n + 1)) * PX * PX
    for k in range(n):
        if area[k] < C["TROD_MIN_AREA"]:
            tm[lab == k + 1] = False
    # a hole that holds no ice is only noise: fill it
    holes = ndi.binary_fill_holes(tm) & ~tm
    hl, hn = ndi.label(holes)
    for k in range(1, hn + 1):
        if not (I["mask"] & (hl == k)).any():
            tm[hl == k] = True
    loops = _loops(tm, 1.6, 0.7)
    tfield = ndi.gaussian_filter(tm.astype(float), 1.6) > 0.5
    deep = ndi.distance_transform_edt(tfield) * PX
    nz2 = P.fbm2(X / 12.0 + 9.1, Z / 12.0 - 4.4, 95, 2)  # the hardest wear sits off the middle of its stand
    pm = (W * (0.5 + 1.0 * nz2) > C["PACK_AT"]) & (deep > C["PACK_INSET"])
    pm = ndi.binary_opening(ndi.binary_fill_holes(pm), iterations=2)
    pm &= deep > C["PACK_INSET"]
    lab, n = ndi.label(pm)
    area = ndi.sum(pm, lab, np.arange(1, n + 1)) * PX * PX
    for k in range(n):
        if area[k] < C["PACK_MIN_AREA"]:
            pm[lab == k + 1] = False
    cores = [_scallop(c, 700 + i, 1.5, 0.3)[0] for i, c in enumerate(_loops(pm, 1.4, 0.7))]
    # outer loops and hole loops: a loop inside an odd number of others is a hole
    depth = [sum(1 for j, q in enumerate(loops) if j != i and MF.inside(q, p[:1])[0]) for i, p in enumerate(loops)]
    sun2 = np.array([math.cos(SUN), math.sin(SUN)])
    trod = []
    for i, p in enumerate(loops):
        if depth[i] % 2:
            continue
        o, nn = _scallop(p, 500 + i, C["TROD_TOOTH"], C["TROD_AMP"])
        w = C["LIP_WIDTH"] * MF.sstep(0.2, 0.75, nn @ sun2)
        w[w < 0.03] = 0.0
        trod.append({"outer": o, "inner": o - nn * w[:, None], "w": w, "holes": [], "cores": []})
    islands = []
    taken = set()
    for i, p in enumerate(loops):
        if depth[i] % 2 == 0:
            continue
        h = _resample(p, 1.3)
        parent = min((t for t in trod if MF.inside(t["outer"], h[:1])[0]), key=lambda t: abs(tri.area2(t["outer"])))
        parent["holes"].append(h)
        inside_ice = [k for k, q in enumerate(I["loops"]) if MF.inside(h, q[:1])[0]]
        taken.update(inside_ice)
        islands.append((h, [I["loops"][k] for k in inside_ice]))
    for c in cores:
        parent = [t for t in trod if MF.inside(t["inner"], c).all() and not any(MF.inside(h, c).any() for h in t["holes"])]
        if parent:
            parent[0]["cores"].append(c)
    for t in trod:  # nothing of the wear may touch the ice
        if _sample(I["dout"], t["outer"]).min() < 0.8:
            raise SystemExit("a trodden outline touches the ice")
    _DESIGN[layout] = dict(trod=trod, islands=islands, free=[q for k, q in enumerate(I["loops"]) if k not in taken])
    return _DESIGN[layout]


def shapes(layout="full"):
    """{layer: {"v": [x, z, ...], "t": [...]}}: every triangle facing up (clockwise in x, z). Nothing overlaps."""
    D = design(layout)
    I = ice()
    out = {}

    def add(layer, pts, T_):
        m = out.setdefault(layer, {"v": [], "t": []})
        base = len(m["v"]) // 2
        m["v"] += [round(float(v), 3) for p in pts for v in p]
        m["t"] += [int(base + i) for t in T_ for i in (t[0], t[2], t[1])]

    def band(layer, outer, inner, w):
        n = len(outer)
        for i in range(n):
            j = (i + 1) % n
            if w[i] > 0.01 or w[j] > 0.01:
                quad = np.asarray([outer[i], outer[j], inner[j], inner[i]])
                if w[j] <= 0.01:
                    q = quad[[0, 1, 3]]
                    add(layer, q, [(0, 1, 2)] if tri.area2(q) > 0 else [(0, 2, 1)])
                elif w[i] <= 0.01:
                    q = quad[[0, 1, 2]]
                    add(layer, q, [(0, 1, 2)] if tri.area2(q) > 0 else [(0, 2, 1)])
                else:
                    add(layer, quad, [(0, 1, 2), (0, 2, 3)] if tri.area2(quad) > 0 else [(0, 2, 1), (0, 3, 2)])

    ring = [(math.cos(k / 256 * TAU) * (RADIUS + 0.1), math.sin(k / 256 * TAU) * (RADIUS + 0.1)) for k in range(256)]
    add("snow", *tri.triangulate(ring, D["free"] + [t["outer"] for t in D["trod"]]))
    for h, ices in D["islands"]:  # the snow left round a puddle that lies inside a trodden stand
        add("snow", *tri.triangulate(h, ices))
    for k, p in enumerate(I["loops"]):
        big = k == 0  # the stream: the widest frost
        q, w = frost(p, 900 + k, C["FROST_STREAM"] if big else C["FROST_PATCH"])
        band("frost", p, q, w)
        add("ice", *tri.triangulate(q))
    for t in D["trod"]:
        band("lip", t["outer"], t["inner"], t["w"])
        add("trod", *tri.triangulate(t["inner"], t["holes"] + t["cores"]))
        for c in t["cores"]:
            add("packed", *tri.triangulate(c))
    return out


def share(S):
    tot = math.pi * RADIUS**2
    res = {}
    for k, m in S.items():
        v = np.asarray(m["v"]).reshape(-1, 2)
        t = np.asarray(m["t"]).reshape(-1, 3)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        area = 0.5 * np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum()
        res[k] = (len(t), round(100 * area / tot, 1))
    return res


# --- the images -------------------------------------------------------------------------------------------------------
def grid():
    k = (np.arange(N) + 0.5) / N * T - T / 2
    return np.meshgrid(k, k, indexing="xy")


def ground():
    """The fresh snow's image: one calm middle value, broad bluer hollows a small step down, a slow drift. No marks."""
    X, Z = grid()
    big = P.fbm2(X / 58.0 + 3.1, Z / 58.0 - 1.7, 81, 3)
    hollow = MF.sstep(C["HOLLOW_AT"], C["HOLLOW_AT"] + 0.07, big)
    drift = (P.fbm2(X / 23.0 - 4.2, Z / 23.0 + 0.6, 82, 2) - 0.5) * 2.0
    col = np.zeros(X.shape + (3,)) + np.array(C["SNOW"], float)
    col = col + (np.array(C["HOLLOW"], float) - col) * hollow[..., None]
    col = col + drift[..., None] * C["DRIFT"]
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB")


def ground_ice():
    """The ice's image: pale at the banks to deeper in the middle (his stream), slush frozen in broad soft clouds (his
    marbled slush). Soft shapes only: no line anywhere."""
    I = ice()
    X, Z = grid()
    px, py = _to_px(X, Z)
    din = ndi.map_coordinates(ndi.gaussian_filter(I["din"], 3.0), [py, px], order=1, mode="nearest")
    col = np.zeros(X.shape + (3,)) + np.array(C["ICE_EDGE"], float)
    col = col + (np.array(C["ICE_DEEP"], float) - col) * MF.sstep(0.5, C["ICE_DEPTH"], din)[..., None]
    wx = X + (P.fbm2(X / 21.0 + 3.3, Z / 21.0 - 8.1, 85, 2) - 0.5) * 22.0
    wz = Z + (P.fbm2(X / 21.0 - 5.7, Z / 21.0 + 1.9, 86, 2) - 0.5) * 22.0
    slush = MF.sstep(0.5, 0.74, P.fbm2(wx / 13.0, wz / 13.0, 87, 3))
    col = col + (np.array(C["ICE_SLUSH"], float) - col) * (slush * C["ICE_MARBLE"])[..., None]
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB")


def _oval(x, y, a, b, ang, n=14):
    c, s = math.cos(ang), math.sin(ang)
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, TAU, n, endpoint=False)]


def _tile(size, marks, blur):
    im = MF._wrap_draw(size, 4, marks)
    blur = blur * C["GRAIN_SHARP"]
    if blur:
        a = np.asarray(im).astype(float)
        a = np.stack([ndi.gaussian_filter(a[..., k], blur, mode="wrap") for k in range(4)], -1)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im


def grain_snow(size=512, studs=16.0, seed=5):
    """Grain A, fresh snow: small soft dimples in loose drifts, tone on tone, darker only; calm ground between."""
    rng = np.random.default_rng(seed)
    px = size / studs
    marks = []
    for _ in range(26):
        cx, cy = rng.uniform(0, size, 2)
        for _ in range(int(rng.integers(5, 12))):
            x, y = cx + rng.normal(0, 1.5 * px), cy + rng.normal(0, 1.0 * px)
            r = rng.uniform(0.14, 0.34) * px
            marks.append((_oval(x, y, r * rng.uniform(1.0, 1.6), r, rng.uniform(0, TAU)), (*C["G_SNOW_DARK"], int(rng.uniform(40, 95)))))
    for _ in range(9):  # a few broad shallow dips
        x, y = rng.uniform(0, size, 2)
        marks.append((_oval(x, y, rng.uniform(1.2, 2.2) * px, rng.uniform(0.7, 1.2) * px, rng.uniform(0, TAU), 20), (*C["G_SNOW_DARK"], 22)))
    return _tile(size, marks, 1.1)


def grain_trod(size=256, studs=8.0, seed=6):
    """Grain B, trodden snow: boot prints pressed in, lying in two or three drifts of direction; darker inside each."""
    rng = np.random.default_rng(seed)
    px = size / studs
    marks = []
    for _ in range(3):
        base = rng.uniform(0, TAU)
        for _ in range(17):
            x, y = rng.uniform(0, size, 2)
            ang = base + rng.normal(0, 0.5)
            L_, W_ = rng.uniform(0.62, 0.8) * px, rng.uniform(0.26, 0.33) * px
            marks.append((_oval(x, y, L_ / 2, W_ / 2, ang, 16), (*C["G_TROD_DARK"], int(rng.uniform(70, 125)))))
            hx, hy = x - math.cos(ang) * L_ * 0.2, y - math.sin(ang) * L_ * 0.2
            marks.append((_oval(hx, hy, L_ * 0.22, W_ * 0.36, ang, 12), (*C["G_TROD_DEEP"], int(rng.uniform(60, 100)))))
    for _ in range(40):  # churned crumbs: a shade up, never bright
        x, y = rng.uniform(0, size, 2)
        r = rng.uniform(0.06, 0.13) * px
        marks.append((_oval(x, y, r * rng.uniform(1, 1.5), r, rng.uniform(0, TAU), 8), (*C["G_TROD_UP"], int(rng.uniform(50, 90)))))
    return _tile(size, marks, 0.7)


def packed_tile(size=256, studs=8.0, seed=7):
    """Tile C, packed snow: broad smooth planes a shade apart and a few shallow scrapes lying one way."""
    rng = np.random.default_rng(seed)
    px = size / studs
    marks = []
    for _ in range(8):
        x, y = rng.uniform(0, size, 2)
        col = C["G_PACK_UP"] if rng.random() < 0.5 else C["G_PACK_DARK"]
        marks.append((_oval(x, y, rng.uniform(1.4, 2.6) * px, rng.uniform(0.8, 1.4) * px, rng.uniform(0, TAU), 18), (*col, int(rng.uniform(40, 70)))))
    base = rng.uniform(0, TAU)
    for _ in range(11):
        x, y = rng.uniform(0, size, 2)
        marks.append((_oval(x, y, rng.uniform(0.6, 1.5) * px, rng.uniform(0.035, 0.06) * px, base + rng.normal(0, 0.12), 10), (*C["G_PACK_DARK"], int(rng.uniform(70, 120)))))
    return _tile(size, marks, 0.8)


def _pnoise(size, scale_px, seed):
    """Periodic smooth noise 0..1 (wraps at the tile's edge)."""
    rng = np.random.default_rng(seed)
    a = ndi.gaussian_filter(rng.standard_normal((size, size)), scale_px, mode="wrap")
    a = (a - a.mean()) / (a.std() + 1e-9)
    return np.clip(0.5 + a * 0.18, 0, 1)


def _pfbm(size, scale_px, seed, oct=3):
    v, amp, tot = 0.0, 1.0, 0.0
    for k in range(oct):
        v = v + _pnoise(size, scale_px / (2 ** k), seed + k) * amp
        tot += amp
        amp *= 0.5
    return v / tot


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ice_tile(size=512):
    """The ICE TILE (m2, his C): his marbled slush at real size over ground_ice. Swirls of white slush frozen in the ice,
    BLOBS with a crisp edge (a threshold on the value, never on |v - 0.5|, so nothing thin forms: NO LINE), bluer pockets
    between, small frozen air bubbles. RGBA, drawn over HT_GroundMap (ZIndex 2)."""
    k = C["ICE_TILE"]
    px, seed, at, strength = size / k["studs"], k["seed"], k["at"], k["strength"]
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    swirl = _pfbm(size, 1.5 * px, seed + 3)
    for j, (sc, amp) in enumerate(((4.0, 9.0), (1.8, 4.0))):  # two warps: the stretched, folded look of marble
        wx = (_pfbm(size, sc * px, seed + 11 + 2 * j) - 0.5) * amp * px
        wy = (_pfbm(size, sc * px, seed + 12 + 2 * j) - 0.5) * amp * px
        swirl = ndi.map_coordinates(swirl, [(yy + wy) % size, (xx + wx) % size], order=1, mode="grid-wrap")
    slush = _ss(at, at + 0.05, swirl)
    inner = _ss(at + 0.03, at + 0.17, swirl)
    deep = _ss(0.40, 0.30, swirl) * 0.5
    rgba = np.zeros((size, size, 4))
    rgba[..., :3] = np.array(C["ICE_SLUSH"], float) + np.array([22, 16, 12]) * inner[..., None]
    a = slush * (0.55 + 0.45 * inner) * strength
    dk = np.array((70, 110, 150), float)
    rgba[..., :3] = rgba[..., :3] * (a[..., None] > 0.02) + dk * (a[..., None] <= 0.02)
    a = np.maximum(a, deep * strength * 0.6)
    rng = np.random.default_rng(seed + 9)
    for _ in range(k["bubbles"]):
        cx, cy = rng.uniform(0, size, 2)
        r = rng.uniform(0.06, 0.16) * px
        d = np.hypot(((xx - cx + size / 2) % size) - size / 2, ((yy - cy + size / 2) % size) - size / 2)
        m = _ss(r, r * 0.6, d)
        rgba[..., :3] = rgba[..., :3] * (1 - m[..., None]) + np.array((196, 216, 230)) * m[..., None]
        a = np.maximum(a, m * 0.7)
    rgba[..., 3] = np.clip(a, 0, 1) * 255
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")


def snow_tile(size=512):
    """The SNOW TILE (m2b, his B "deep powder"): whole bumps of fresh powder at real size, each lit on its sun side and
    blue on the other: the slope itself, no outline anywhere, no bright fleck (the lit side is a few steps over the snow).
    RGBA over Floor_Snow's picture and grain."""
    k = C["SNOW_TILE"]
    px, seed = size / k["studs"], k["seed"]
    h = _pnoise(size, 1.3 * px, seed) * 0.75 + _pnoise(size, 0.6 * px, seed + 1) * 0.25
    gy, gx = np.gradient(h)
    sl = gx * -0.65 + gy * -0.55
    sl = np.clip(sl / (np.percentile(np.abs(sl), 97) + 1e-9), -1, 1)
    up, dn = np.maximum(sl, 0), np.maximum(-sl, 0)
    light, shade = np.array(k["light"], float), np.array(k["shade"], float)
    out = np.zeros((size, size, 4))
    w = up + dn + 1e-9
    out[..., :3] = (light * up[..., None] + shade * dn[..., None]) / w[..., None]
    out[..., 3] = np.clip(up * 0.35 + dn * 0.6, 0, 1) * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def ice_cells():
    """The ice on harbour_floor's 2-stud grid, [j, i] as its arrays (for Config/HarbourIce): a cell is ice when most of
    it lies inside the smooth outlines."""
    m = ice()["mask"].astype(float)
    return m.reshape(HF.N, UP, HF.N, UP).mean(axis=(1, 3)) > 0.5


def over(S, px=3):
    size = int(2 * (RADIUS + 4) * px)
    im = Image.new("RGB", (size, size), (60, 64, 72))
    d = ImageDraw.Draw(im)
    for layer in ("snow", "frost", "ice", "trod", "lip", "packed"):
        m = S.get(layer)
        if not m:
            continue
        v = (np.asarray(m["v"]).reshape(-1, 2) + RADIUS + 4) * px
        col = tuple(C["PART"][layer])
        for a, b, c in np.asarray(m["t"]).reshape(-1, 3):
            d.polygon([tuple(v[a]), tuple(v[b]), tuple(v[c])], fill=col)
    return im


IMAGES = {"ground": ground, "ground_ice": ground_ice, "grain_snow": grain_snow, "grain_trod": grain_trod, "packed_tile": packed_tile, "ice_tile": ice_tile, "snow_tile": snow_tile}


def write_studio(out, ids):
    """floor_setup.luau: AFTER studio_art's swap has put the six meshes into ServerStorage.HT_Maps.Harbour, this gives
    each its colour, Material, Reflectance and Textures, and takes out the three old cell meshes the cut floor replaces
    (Floor_Stream, Floor_Patch, Floor_Edge: they stay in the backup). Run in EDIT. Both snow grains keep the name
    HT_SnowGrain (what the phone rule drops today); the packed snow's tile is HT_PackedTile."""
    rows = []
    for key in ORDER:
        mesh, material, refl, tile, size, ground_ = PIECES[key]
        rows.append('\t{ part = "%s", colour = { %d, %d, %d }, material = "%s", reflectance = %g, tile = %s, tileSize = %d, ground = %s },' % (
            mesh, *C["PART"][key], material, refl, ('"%s"' % tile) if tile else "nil", size, ('"%s"' % ground_) if ground_ else "nil"))
    lua = """-- GENERATED by design/maps/suite/harbour_floor_cut.py (studio): the cut floor's colours, Materials and Textures on
-- ServerStorage.HT_Maps.Harbour, after studio_art_harbour_art_floor.luau put the meshes in. Run in EDIT.
local IDS = { ground = %(ground)s, ground_ice = %(ground_ice)s, grain_snow = %(grain_snow)s, grain_trod = %(grain_trod)s, packed_tile = %(packed_tile)s, ice_tile = %(ice_tile)s, snow_tile = %(snow_tile)s }
local PIECES = {
%(rows)s
}
local TILE_NAME = { grain_snow = "HT_SnowGrain", grain_trod = "HT_SnowGrain", packed_tile = "HT_PackedTile", ice_tile = "HT_IceTile" }
local GONE = { "Floor_Stream", "Floor_Patch", "Floor_Edge" }
assert(not game:GetService("RunService"):IsRunning(), "playing")
for k, v in IDS do assert(v ~= 0, "no id for " .. k) end
local model = game:GetService("ServerStorage").HT_Maps.Harbour
local CENTER = model:GetPivot().Position
local function find(n)
	return model:FindFirstChild("Map_Harbour_" .. n, true)
end
local function part(n)
	return (assert(find(n), n))
end
local snow = part("Floor_Snow")
local studs0 = assert(snow:FindFirstChild("HT_FloorStuds"), "studs")
-- a Texture's tile anchored on the arena's centre (harbour_ground.py's rule)
local function anchor(tx, p, tile, a)
	local d = p.Position - CENTER
	tx.StudsPerTileU, tx.StudsPerTileV = tile, tile
	tx.OffsetStudsU = (d:Dot(-p.CFrame.RightVector) - a) %% tile
	tx.OffsetStudsV = (d:Dot(p.CFrame.LookVector) - a) %% tile
end
local function texture(p, name, z)
	local tx = p:FindFirstChild(name)
	if not tx then
		tx = studs0:Clone()
		tx.Name = name
		tx.Parent = p
	end
	tx.Face = Enum.NormalId.Top
	tx.ZIndex = z
	return tx
end
for _, e in PIECES do part(e.part) end -- every piece is there before anything changes
local report = {}
for _, e in PIECES do
	local p = part(e.part)
	p.Color = Color3.fromRGB(e.colour[1], e.colour[2], e.colour[3])
	p.Material = Enum.Material[e.material]
	p.Reflectance = e.reflectance
	p.TextureID = ""
	local s = texture(p, "HT_FloorStuds", 3)
	s.Texture, s.Color3, s.Transparency = studs0.Texture, studs0.Color3, 0.2
	anchor(s, p, 4, 0)
	local g = p:FindFirstChild("HT_GroundMap")
	if e.ground then
		g = texture(p, "HT_GroundMap", 1)
		g.Texture, g.Transparency, g.Color3 = "rbxassetid://" .. IDS[e.ground], 0, Color3.new(1, 1, 1)
		anchor(g, p, 368, 184)
	elseif g then
		g:Destroy()
	end
	local extra = if e.part == "Floor_Snow" then "HT_SnowTile" else nil
	for _, name in { "HT_SnowGrain", "HT_PackedTile", "HT_IceTile", "HT_SnowTile" } do
		local old = p:FindFirstChild(name)
		if old and not (e.tile and TILE_NAME[e.tile] == name) and name ~= extra then old:Destroy() end
	end
	if e.tile then
		local t = texture(p, TILE_NAME[e.tile], 2)
		t.Texture, t.Transparency, t.Color3 = "rbxassetid://" .. IDS[e.tile], 0, Color3.new(1, 1, 1)
		anchor(t, p, e.tileSize, 0)
	end
	if extra then -- the fresh snow's own tile (his B), over the picture and the grain
		local t = texture(p, extra, 2)
		t.Texture, t.Transparency, t.Color3 = "rbxassetid://" .. IDS.snow_tile, 0, Color3.new(1, 1, 1)
		anchor(t, p, 24, 0)
	end
	local names = {}
	for _, ch in p:GetChildren() do if ch:IsA("Texture") then table.insert(names, ch.Name) end end
	table.sort(names)
	report[e.part] = e.material .. " " .. p.Color:ToHex() .. " [" .. table.concat(names, ", ") .. "]"
end
local gone = {}
for _, n in GONE do
	local old = find(n)
	if old then
		old:Destroy()
		table.insert(gone, n)
	end
end
report.removed = table.concat(gone, ", ")
return game:GetService("HttpService"):JSONEncode(report)
""" % dict(rows="\n".join(rows), **{k: int(ids.get(k, 0)) for k in IMAGES})
    path = os.path.join(out, "floor_setup.luau")
    open(path, "w", encoding="utf-8", newline="\n").write(lua)
    print("WROTE", path)


def main():
    cmd = sys.argv[1]
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else OUT
    os.makedirs(out, exist_ok=True)
    if cmd == "images":
        for name, fn in IMAGES.items():
            fn().save(os.path.join(out, name + ".png"), optimize=True)
        row = []  # a look at the tiles over their ground colour
        for name, key in (("grain_snow", "snow"), ("grain_trod", "trod"), ("packed_tile", "packed")):
            t = Image.open(os.path.join(out, name + ".png"))
            reps = 512 // t.width
            bg = Image.new("RGBA", (512, 512), tuple(C["PART"][key]) + (255,))
            for i in range(reps):
                for j in range(reps):
                    bg.alpha_composite(t, (i * t.width, j * t.height))
            row.append(bg.convert("RGB"))
        sheet = Image.new("RGB", (512 * 3 + 20, 512), (20, 20, 24))
        for i, im in enumerate(row):
            sheet.paste(im, (i * 522, 0))
        sheet.save(os.path.join(out, "tiles_look.jpg"), quality=92)
        for name in IMAGES:
            p = os.path.join(out, name + ".png")
            print(name + ".png", Image.open(p).size, os.path.getsize(p), "bytes")
    elif cmd == "shapes":
        s = shapes()
        json.dump(s, open(os.path.join(out, "shapes.json"), "w"), separators=(",", ":"))
        # what harbour.py needs beside the shapes (Blender's Python has no scipy, so it reads these two files); the
        # design file's hash lets the build refuse shapes that are older than the design
        import hashlib

        sha = hashlib.sha1(open(os.path.abspath(__file__), "rb").read().replace(b"\r\n", b"\n")).hexdigest()
        pieces = {"order": list(ORDER), "source_sha1": sha, "pieces": {k: {"mesh": PIECES[k][0], "colour": list(C["PART"][k])} for k in ORDER}}
        json.dump(pieces, open(os.path.join(out, "pieces.json"), "w"), indent=1)
        D = design()
        sh = share(s)
        print("pieces:", ", ".join(f"{PIECES[k][0]} {sh[k][0]} ({sh[k][1]}%)" for k in ORDER), "| triangles", sum(v[0] for v in sh.values()))
        print("ice pieces", len(ice()["loops"]), "| trodden stands", len(D["trod"]), "| packed cores", sum(len(t["cores"]) for t in D["trod"]), "| ice cells", int(ice_cells().sum()))
    elif cmd == "over":
        over(shapes()).save(os.path.join(out, "over.jpg"), quality=90)
        print("over.jpg written")
    elif cmd == "studio":
        write_studio(out, dict(a.split("=", 1) for a in sys.argv[3:]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
