"""MAP 1's FLOOR (artpass-7, 2026-12-01; the owner: "Ok its good" to the preview, then "Yes, build it" to the one with
the dirt paths): the saved Meadow's grassy identity finished to the standard of Quarry's floor, his benchmark
(`Arena Maps.md`, "THE BENCHMARK RULING"). This file is the floor's whole design: where the wear is, the pieces the
floor is CUT into, the ground image, the three fine tiles. meadow.py builds its floor meshes from `shapes()`.

    python meadow_floor.py images [<out>]   # ground.png (1024 over 368 studs), grain_turf.png (512, 16 studs),
                                            # grain_tramp.png (256, 8), earth_tile.png (256, 8), tiles_look.jpg
    python meadow_floor.py shapes [<out>]   # shapes.json: the cut pieces (what meadow.py builds), with the counts
    python meadow_floor.py over [<out>]     # over.jpg: straight down, the flat design (roads and rings only)
    python meadow_floor.py studio <out> ground=<id> grain_turf=<id> grain_tramp=<id> earth_tile=<id>
                                            # floor_setup.luau: colours, Materials and Textures once the meshes are in
    python meadow_floor.py lush             # meadow_floor_lush.json (beside this file): the fuller stands' outlines,
                                            # cut once with scipy; shapes() reads it (Blender has no scipy)
    <out> defaults to design/maps/out/suite/meadow_floor

M4 (2026-12-11; the owner picked "A" on `Grass map sheets/7`): THE FULLER STANDS ARE CUT TOO. Their edge was the one
boundary still painted in the ground image (2.8 px a stud: soft at the boots). Now the turf is cut once more and the
stands are their own flat piece, Floor_Lush (the cooler green, the turf's own grain): the same shapes the image
painted, crisp. The ground image no longer holds them. The stands never touch a trampled patch, the pond or the
floor's edge (a strip of turf stays between), so no outline meets another part-way (no T-junction).

World axes everywhere: x, z arena-local studs (Roblox), image column = +x, row = +z (ground_map_image.py's rule);
Blender x = x, y = -z.
THE IDEA: EVERY MATERIAL BOUNDARY IS GEOMETRY. The floor is cut into pieces on one plane that share their outlines,
each its own mesh with one flat colour and its own fine tile, so no painted edge has to carry a boundary at 2.8 px a
stud (the soft halo of the rejected repaint) and nothing has two outlines (the old dirt cells under a painted edge):
  Floor_Grass      turf: the ground image (a middle green, fuller cooler stands nobody treads, the pond's bank), grain A
  Floor_Tramp      trampled grass: a flat warmer, greyer green, grain B, a tufted outline where turf blades poke in
  Floor_Dirt       earth: the dirt paths and the worn-through pads; firm on the side people come from, tongues of
                   turf and a few specks on the quiet side; an earth tile
  Floor_Lip        the slim dark lip inside the earth's firm side (the turf's step)
  Floor_PondShore, Floor_PondBed   the pond's bowl as RADIAL sheets from the bank's own smooth rim: rings of constant
                   height, so the waterline is a smooth oval (the pale sawtooth was the waterline crossing the old
                   1-stud cell sheet); the bowl, the waterline and the wading rule are Core/Pond's, untouched
HIS RULES IN IT: no bright flecks or dashes painted on turf, ever (the one thing he could not stand in the rejected
floor); dirt paths are welcome, each worn in stretches with turf between; studs 0.2 clear on everything; mostly
grass in every ordinary view. Colours are image / part values CHOSEN ON THE FLOOR in the game's light (the game
shows 86, 128, 69 as about 120, 182, 108): never retune them in Blender or by number.
"""
import json
import math
import os
import sys

import numpy as np
try:  # Blender's Python has no PIL: the shapes need none, the images do
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out", "suite", "meadow_floor")
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import paint as P  # noqa: E402  (design/maps/paint.py: numpy only)

N, T, RADIUS = 1024, 368.0, 180.0
TAU = math.tau

# image / part colours (chosen ON THE FLOOR in the game's light, with the fighter standing on them)
C = dict(
    M=(86, 128, 69),  # the middle green (a notch deeper than the pale lime it replaces)
    COOL=(68, 118, 64),  # the fuller stands nobody treads: cooler, a small step darker
    TRAMP=(101, 126, 67),  # trampled grass: warmer, greyer (Floor_Tramp's colour)
    EARTH=(106, 86, 62),  # muted warm earth (Floor_Dirt's colour, and the drier bank)
    LIP=(86, 66, 46),  # the dark lip inside the earth's firm side (Floor_Lip's colour)
    WARM=(100, 134, 66),  # a painted thinned-grass zone round each patch: OFF (WARM_ZONE), a fourth green muddled the three
    DAMP=(104, 86, 64),  # damp earth on the bank
    WET=(78, 70, 54),  # the dark line at the water
)
BED = (126, 112, 88)  # Floor_PondBed's colour, as it was
# how the pieces are set up in Studio: piece -> (mesh, colour key or rgb, Material, its fine tile, studs a tile)
PIECES = {
    "turf": ("Floor_Grass", "M", "Plastic", "grain_turf", 16),
    "tramp": ("Floor_Tramp", "TRAMP", "Plastic", "grain_tramp", 8),
    "earth": ("Floor_Dirt", "EARTH", "SmoothPlastic", "earth_tile", 8),
    "lip": ("Floor_Lip", "LIP", "SmoothPlastic", None, 0),
    "shore": ("Floor_PondShore", "M", "Plastic", None, 0),
    "bed": ("Floor_PondBed", BED, "SmoothPlastic", None, 0),
    "lush": ("Floor_Lush", "COOL", "Plastic", "grain_turf", 16),  # M4: the fuller stands, cut (only with LUSH_FILE)
}


GRAIN = dict(light=(120, 160, 88), light2=(106, 148, 80), dark=(52, 92, 48), pale=(128, 150, 92), gap=(70, 98, 54))


def sstep(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def adiff(a, b):
    return np.angle(np.exp(1j * (np.asarray(a, float) - b)))


# --- shapes: every one is a star about its centre (a radius for every angle), so the same function gives the mesh's
# outline, the fan that fills it and the picture drawn for the checks -------------------------------------------------
def star(cx, cz, a, b, rot, seed, wob=0.12, tooth=0.9, amp=0.8, firm=None, firm_width=1.3, firm_amp=0.1, tongues=(), fine=True):
    """-> (theta, radius) arrays of the outline's vertices, in order. tooth: studs between the cusps where turf
    blades poke in; amp: how deep (studs); firm: the angle of the travelled side (the outline is nearly smooth
    within firm_width radians of it); tongues: (angle, half width in radians, depth as a share of the radius)."""
    rng = np.random.default_rng(seed)
    harm = [(k, rng.uniform(0.35, 1.0) * wob / math.sqrt(k), rng.uniform(0, TAU)) for k in (2, 3, 4, 5, 7)]

    def r0(th):
        t = np.asarray(th, float) - rot
        base = a * b / np.hypot(b * np.cos(t), a * np.sin(t))
        w = 1.0 + sum(A * np.sin(k * t + ph) for k, A, ph in harm)
        g = 1.0
        for ang, hw, depth in tongues:
            g = g * (1.0 - depth * np.exp(-((adiff(th, ang) / hw) ** 2)))
        return base * w * g

    ths = np.linspace(0, TAU, 1440, endpoint=False)
    rr = r0(ths)
    px, pz = rr * np.cos(ths), rr * np.sin(ths)
    seg = np.hypot(np.diff(np.append(px, px[0])), np.diff(np.append(pz, pz[0])))
    s = np.concatenate([[0.0], np.cumsum(seg)])
    per = s[-1]
    n = max(7, int(round(per / tooth)))
    cusp_s = np.sort((np.arange(n) + rng.uniform(-0.28, 0.28, n)) * per / n % per)
    cusp_th = np.interp(cusp_s, s, np.append(ths, TAU))
    th_out, r_out = [], []
    for i in range(n):
        t0 = cusp_th[i]
        t1 = cusp_th[(i + 1) % n] + (TAU if i == n - 1 else 0.0)
        A = amp * rng.uniform(0.3, 1.0)
        if firm is not None:
            k = float(sstep(firm_width * 0.55, firm_width, abs(float(adiff((t0 + t1) / 2, firm)))))
            A *= firm_amp + (1 - firm_amp) * k
        th_out.append(t0)
        r_out.append(float(r0(t0)) - A)
        for f, bulge in (((0.2, -0.3), (0.5, 0.0), (0.8, -0.3)) if fine else ((0.28, -0.12), (0.72, -0.12))):
            th = t0 + (t1 - t0) * f
            th_out.append(th)
            r_out.append(float(r0(th)) + bulge * A * 0.6)
    return np.asarray(th_out), np.maximum(np.asarray(r_out), 0.15)


LIP_WIDTH = 0.3
TRAMP_GROW = 1.12
POCKET_GROW = 1.25  # the fuller stands: a fifth of the floor, so every ordinary view holds one
WARM_ZONE = 0.0  # the painted thinned-grass zone round each patch: off (a fourth green muddled the three)


def fan(cx, cz, th, r):
    return [round(float(cx), 3), round(float(cz), 3)] + [round(float(v), 3) for xy in zip(cx + r * np.cos(th), cz + r * np.sin(th)) for v in xy]


def lip_quads(cx, cz, th, r, firm, width, reach=1.5):
    """The dark lip: a band just inside the outline on the travelled side, tapering to nothing either way."""
    w = width * sstep(reach, reach * 0.35, np.abs(adiff(th, firm)))
    quads = []
    n = len(th)
    for i in range(n):
        j = (i + 1) % n
        if w[i] < 0.02 and w[j] < 0.02:
            continue
        o0 = (cx + r[i] * math.cos(th[i]), cz + r[i] * math.sin(th[i]))
        o1 = (cx + r[j] * math.cos(th[j]), cz + r[j] * math.sin(th[j]))
        i0 = (cx + (r[i] - w[i]) * math.cos(th[i]), cz + (r[i] - w[i]) * math.sin(th[i]))
        i1 = (cx + (r[j] - w[j]) * math.cos(th[j]), cz + (r[j] - w[j]) * math.sin(th[j]))
        quads.append([round(v, 3) for p in (o0, o1, i1, i0) for v in p])
    return quads


def outline(cx, cz, th, r):
    return np.stack([cx + r * np.cos(th), cz + r * np.sin(th)], axis=1)


def inside(poly, pts):
    """Are the points inside the polygon? (even-odd, vectorised over the polygon's edges)"""
    x0, z0 = poly[:, 0], poly[:, 1]
    x1, z1 = np.roll(x0, -1), np.roll(z0, -1)
    out = []
    for px, pz in pts:
        c = ((z0 > pz) != (z1 > pz)) & (px < (x1 - x0) * (pz - z0) / (z1 - z0 + 1e-30) + x0)
        out.append(bool(c.sum() % 2))
    return np.asarray(out)


def worn(x, z, a, b, rot_deg, seed, core=None, tongues=3, wob=0.5):
    """One trampled patch, with or without an earth core. core = (dx, dz, long, short, turn in degrees, firm angle in
    degrees): the firm angle points at the side people come from. -> dict(tramp outline, cores [(outer outline,
    inner outline)], specks [outline])."""
    rot = math.radians(rot_deg)
    rng = np.random.default_rng(seed * 7 + 3)
    if core:  # a patch that holds earth keeps a calmer outline, so the earth has room
        wob = min(wob, 0.3)
    tg = [(rng.uniform(0, TAU), rng.uniform(0.16, 0.34), rng.uniform(0.3, 0.55) * (0.6 if core else 1.0)) for _ in range(tongues)]
    tramp = outline(x, z, *star(x, z, a * TRAMP_GROW, b * TRAMP_GROW, rot, seed, wob=wob, tooth=1.7, amp=1.0, tongues=tg, fine=False))
    out = {"tramp": tramp, "cores": [], "specks": []}
    if core:
        dx, dz, lo, sh, turn, firm_deg = core
        firm = math.radians(firm_deg)
        quiet = firm + math.pi
        tg = [(quiet + rng.uniform(-0.75, 0.75), rng.uniform(0.13, 0.22), rng.uniform(0.38, 0.6)) for _ in range(3)]
        # the earth stays well inside its patch: pulled toward the middle, then tried at other spots, then smaller
        tries = [(dx * pull, dz * pull, 1.0) for pull in (1.0, 0.6, 0.3, 0.0)]
        tries += [(float(rng.uniform(-a, a)) * 0.6, float(rng.uniform(-b, b)) * 0.6, k) for k in (1.0, 0.85, 0.7) for _ in range(30)]
        for ox, oz, k in tries:
            cx, cz = x + ox, z + oz
            big = lo * k > 5.0  # a path or a big patch of earth: coarser teeth (the same read, half the triangles)
            th, r = star(cx, cz, lo * k, sh * k, math.radians(turn), seed + 50, wob=0.2, tooth=1.15 if big else 0.6, amp=0.5 if big else 0.42, firm=firm, firm_amp=0.12, tongues=tg, fine=not big)
            if inside(tramp, outline(cx, cz, th, r * 1.12 + 0.7)).all():
                lo, sh = lo * k, sh * k
                break
        else:
            raise SystemExit(f"the earth at {x}, {z} does not fit its patch")
        w = LIP_WIDTH * sstep(1.5, 0.5, np.abs(adiff(th, firm)))  # the dark lip: inside the travelled side only
        out["cores"].append((outline(cx, cz, th, r), outline(cx, cz, th, r - w), w))
        for _ in range(int(rng.integers(5, 9))):  # where the earth thins out: a few specks past the quiet side
            ang = quiet + rng.uniform(-1.15, 1.15)
            t = ang - math.radians(turn)
            base = lo * sh / math.hypot(sh * math.cos(t), lo * math.sin(t))
            d = base * rng.uniform(1.15, 1.6)
            size = rng.uniform(0.28, 0.75)
            sx, sz = cx + d * math.cos(ang), cz + d * math.sin(ang)
            sp = outline(sx, sz, *star(sx, sz, size * rng.uniform(1.0, 1.7), size, rng.uniform(0, TAU), int(rng.integers(1 << 30)), wob=0.2, tooth=0.45, amp=0.12))
            grown = (sp - (sx, sz)) * 1.6 + (sx, sz)  # keep a margin to the patch's edge, the core and the others
            def gap(o):
                return float(np.min(np.hypot(o[:, None, 0] - sp[None, :, 0], o[:, None, 1] - sp[None, :, 1])))

            clear = gap(tramp) > 0.7 and gap(out["cores"][0][0]) > 0.5 and all(gap(o) > 0.45 for o in out["specks"])
            if clear and inside(tramp, grown).all() and not inside(out["cores"][0][0], grown).any() and all(not inside(o, grown).any() and not inside(grown, o).any() for o in out["specks"]):
                out["specks"].append(sp)
    return out


def _ring(phi, r, a, b, seed, core=None, turn=0.0):
    """A pad on the spawn ring (phi in degrees round the arena): long along the ring; its earth, if any, is firm on
    the side that faces the middle (where everyone runs to)."""
    x, z = r * math.cos(math.radians(phi)), r * math.sin(math.radians(phi))
    if core:
        core = (core[0], core[1], core[2], core[3], phi + 90 + core[4], phi + 180)
    return dict(x=round(x, 1), z=round(z, 1), a=a, b=b, rot_deg=phi + 90 + turn, seed=seed, core=core)


def _spot(x, z, a, b, rot, seed, core=None, wob=0.5):
    return dict(x=x, z=z, a=a, b=b, rot_deg=rot, seed=seed, core=core, wob=wob)


def _path(x, z, turn, long, short, seed, firm_side=1):
    """A DIRT PATH in the cut style: a long stretch of earth (firm with its dark lip on one long side, tongues of turf
    and specks on the other) inside a calmer trampled margin. turn: the path's direction in degrees."""
    return dict(x=x, z=z, a=long * 1.22 + 2.0, b=short * 1.5 + 2.2, rot_deg=turn, seed=seed, wob=0.22, tongues=2,
                core=(0.0, 0.0, long, short, turn, turn + 90 * firm_side))


# THE WHOLE FLOOR. Wear only where use explains it, turf between every two patches, nothing long enough to be a road:
#   the spawn ring (rounds start anywhere on it: seven uneven pads, four worn through to earth),
#   the middle distance where the first clashes happen (five scuffs, two with earth),
#   the pond's three approaches (two with earth), and three small breaks at the rim.
FULL = dict(
    worn=[
        # the spawn ring: uneven pads, most of them worn through to earth
        _ring(22, 158, 13.0, 8.5, 21, core=(1.0, -0.5, 6.5, 3.2, 12)),
        _ring(66, 160, 10.0, 7.0, 22),
        dict(x=-70.0, z=130.0, a=13.5, b=8.5, rot_deg=24, seed=11, core=(2.0, -0.8, 8.0, 3.6, 18, -62)),
        _ring(168, 157, 12.5, 8.0, 24, core=(-0.5, 1.0, 7.0, 3.2, -15)),
        _ring(214, 160, 14.0, 8.5, 25, core=(0.5, 0.5, 6.0, 3.0, 8), turn=8),
        _ring(258, 156, 12.0, 8.0, 26, core=(1.0, 0.5, 6.0, 3.4, 20)),
        _ring(306, 159, 12.0, 7.0, 27, turn=-10),
        # the middle distance, where the first clashes happen
        _spot(-62.0, 62.0, 13.0, 8.0, 30, 31, core=(-1.0, 0.5, 7.0, 3.0, 40, -45)),
        _spot(70.0, 78.0, 9.0, 6.0, -20, 32),
        _spot(88.0, -30.0, 14.0, 8.5, 70, 33, core=(0.5, 1.0, 8.0, 3.5, 60, 160)),
        _spot(-20.0, -88.0, 12.0, 7.5, 10, 34, core=(0.0, 0.0, 6.0, 3.0, 10, 100)),
        # THE DIRT PATHS (his word 2026-12-01): the three ways down to the pond, each ending short of the bank's bare ground
        # every way is worn in two stretches with turf left between them (one traffic line, never one long road)
        _path(-56.0, -5.0, 6, 18.0, 5.2, 41, firm_side=-1),
        _path(-106.0, -18.0, 22, 12.0, 4.0, 44, firm_side=-1),
        _path(13.0, 49.0, 86, 16.0, 5.0, 42),
        _path(17.0, 95.0, 80, 10.0, 3.6, 45),
        _path(40.0, -36.0, -42, 11.0, 4.2, 43),
        _path(72.0, -66.0, -45, 9.0, 3.4, 46),
        # small breaks at the rim
        _spot(139.0, -101.0, 7.5, 4.2, 54, 51, core=(0.5, 0.3, 2.3, 1.3, 50, 144)),
        _spot(-161.0, -58.0, 7.0, 4.0, -70, 52, core=(-0.3, 0.4, 2.1, 1.2, -60, 20)),
        _spot(30.0, 172.0, 4.5, 2.8, 170, 53),
    ],
    pockets=[
        (-104.0, 104.0, 30.0, 20.0, 40, 5),
        (104.0, 104.0, 24.0, 17.0, -45, 6),
        (-122.0, -46.0, 22.0, 16.0, 70, 7),
        (40.0, -112.0, 26.0, 16.0, -10, 8),
        (140.0, -40.0, 18.0, 24.0, 0, 9),
        (-24.0, 26.0, 12.0, 8.0, 20, 10),
        (58.0, 24.0, 22.0, 13.0, 25, 11),
        (-60.0, -118.0, 20.0, 14.0, -30, 12),
        (-72.0, -52.0, 20.0, 13.0, 30, 13),
        (10.0, -64.0, 18.0, 11.0, -15, 14),
        (-5.0, 100.0, 24.0, 14.0, 10, 15),
        (115.0, 25.0, 16.0, 12.0, 60, 16),
    ],
)
LAYOUTS = {"full": FULL}


_DESIGN = {}


def design(layout="full"):
    """Every worn patch of the layout, pulled toward the middle until it lies inside the floor (2 studs clear of the
    drop); two patches touching, or one touching the pond, stops the run: move it in the layout."""
    if layout in _DESIGN:
        return _DESIGN[layout]
    out = []
    for w in LAYOUTS[layout]["worn"]:
        w = dict(w)
        for _ in range(40):
            d = worn(**w)
            far = float(np.hypot(d["tramp"][:, 0], d["tramp"][:, 1]).max())
            if far <= RADIUS - 2.0:
                break
            r = math.hypot(w["x"], w["z"])
            k = (r - (far - (RADIUS - 2.0)) - 0.2) / r
            w["x"], w["z"] = w["x"] * k, w["z"] * k
        else:
            raise SystemExit(f"the patch at {w['x']}, {w['z']} does not fit the floor")
        out.append(d)
    rim = pond_ring(1.0)
    for i, d in enumerate(out):
        c = d["tramp"].mean(0)
        grown = (d["tramp"] - c) * 1.08 + c
        if inside(rim, grown).any() or inside(grown, rim).any():
            raise SystemExit(f"patch {i} touches the pond")
        for j in range(i):
            if inside(out[j]["tramp"], grown).any() or inside(grown, out[j]["tramp"]).any():
                raise SystemExit(f"patches {j} and {i} touch")
    _DESIGN[layout] = out
    return out


# --- the fuller stands, cut (M4) ---------------------------------------------------------------------------------------
LUSH_FILE = os.path.join(HERE, "meadow_floor_lush.json")
LUSH = dict(
    step=0.25,  # studs a cell of the cutting grid
    ext=184.0,
    tuft=2.6,  # the painted edge's small noise, as ground() had it
    gap_tramp=1.6,  # studs of turf kept between a stand and a trampled patch
    gap_pond=5.0,  # studs outside the pond's rim (the bank's own richer turf stays the image's)
    gap_rim=2.0,  # studs of turf kept at the floor's edge
    min_area=6.0,  # square studs: smaller islands and holes go
    smooth=1.6,  # cells: the cut field's blur (rounds the grid's steps)
    tol=0.11,  # studs: the outline's simplification
)
_LUSH = {}


def lush_cut():
    """The stands' outlines, from the field ground() painted them with (the edge at 0), on a fine grid: marching
    squares, simplified. Needs scipy and PIL. -> dict(loops, depth, parent): depth even = a stand's outline, odd = a
    hole of turf inside a stand; parent = the loop that holds it directly."""
    import floor_tri as tri
    from scipy import ndimage

    step, ext = LUSH["step"], LUSH["ext"]
    xs = np.arange(-ext, ext + step / 2, step)
    X, Z = np.meshgrid(xs, xs, indexing="xy")
    n = len(xs)
    tuft = P.fbm2(X / 1.5 + 3.3, Z / 1.5 - 8.1, 41, 2) - 0.5
    mid = P.fbm2(X / 7.0 - 1.9, Z / 7.0 + 4.4, 31, 2) - 0.5
    f = np.full(X.shape, -1e9)
    for cx, cz, a, b, turn, seed in FULL["pockets"]:
        a, b = a * POCKET_GROW, b * POCKET_GROW
        t = math.radians(turn)
        u = (X - cx) * math.cos(t) + (Z - cz) * math.sin(t)
        v = -(X - cx) * math.sin(t) + (Z - cz) * math.cos(t)
        wob = 1.0 + 1.0 * (P.fbm2(X / 20.0 + seed, Z / 20.0 - seed, 60 + seed, 2) - 0.5)
        f = np.maximum(f, (1.0 - np.hypot(u / a, v / b) / wob) * min(a, b) + tuft * LUSH["tuft"] + mid * 4.0)
    D = design("full")
    im = Image.new("L", (n, n), 0)
    dr = ImageDraw.Draw(im)
    for d in D:
        dr.polygon([((x + ext) / step, (z + ext) / step) for x, z in d["tramp"]], fill=255)
    d_tramp = ndimage.distance_transform_edt(~(np.asarray(im) > 0)) * step
    _, rho = pond_th_rho(X, Z)
    G = np.minimum(np.minimum(f, d_tramp - LUSH["gap_tramp"]), np.minimum((rho - 1.0) * 21.0 - LUSH["gap_pond"], RADIUS - LUSH["gap_rim"] - np.hypot(X, Z)))
    mask = G > 0
    for flip in (False, True):  # small islands, then small holes, go
        lab, k = ndimage.label(mask ^ flip)
        size = ndimage.sum(np.ones_like(lab), lab, np.arange(1, k + 1)) * step * step
        mask = mask ^ np.isin(lab, np.nonzero(size < LUSH["min_area"])[0] + 1)
    sd = ndimage.gaussian_filter(ndimage.distance_transform_edt(mask) - ndimage.distance_transform_edt(~mask), LUSH["smooth"])
    loops = [np.round(_simplify(lp, LUSH["tol"]), 3) for lp in _contours(sd, xs, step)]
    loops = [lp for lp in loops if len(lp) >= 3 and abs(tri.area2(lp)) / 2 >= LUSH["min_area"] * 0.5]
    depth = [sum(bool(inside(o, [lp[0]])[0]) for j, o in enumerate(loops) if j != i) for i, lp in enumerate(loops)]
    parent = []
    for i, lp in enumerate(loops):
        best = None
        for j, o in enumerate(loops):
            if j != i and depth[j] == depth[i] - 1 and inside(o, [lp[0]])[0]:
                best = j
        parent.append(best)
    return dict(params=LUSH, loops=[[float(v) for p in lp for v in p] for lp in loops], depth=depth, parent=parent)


def _contours(G, xs, step):
    """Closed loops of G's zero level (marching squares, linear along the cell edges). -> list of (n, 2) arrays."""
    pos = G > 0
    cells = np.argwhere((pos[:-1, :-1] != pos[1:, :-1]) | (pos[:-1, :-1] != pos[:-1, 1:]) | (pos[:-1, :-1] != pos[1:, 1:]))
    pts = {}

    def cross(key):
        if key not in pts:
            kind, r, c = key
            if kind == "h":  # the edge from (r, c) to (r, c + 1)
                a, b = G[r, c], G[r, c + 1]
                pts[key] = (xs[c] + a / (a - b) * step, xs[r])
            else:  # the edge from (r, c) to (r + 1, c)
                a, b = G[r, c], G[r + 1, c]
                pts[key] = (xs[c], xs[r] + a / (a - b) * step)
        return key

    link = {}

    def seg(k0, k1):
        link.setdefault(k0, []).append(k1)
        link.setdefault(k1, []).append(k0)

    for r, c in cells:
        r, c = int(r), int(c)
        tl, tr, br, bl = pos[r, c], pos[r, c + 1], pos[r + 1, c + 1], pos[r + 1, c]
        top, right, bottom, left = ("h", r, c), ("v", r, c + 1), ("h", r + 1, c), ("v", r, c)
        cut = []
        if tl != tr:
            cut.append(cross(top))
        if tr != br:
            cut.append(cross(right))
        if br != bl:
            cut.append(cross(bottom))
        if bl != tl:
            cut.append(cross(left))
        if len(cut) == 2:
            seg(cut[0], cut[1])
        elif len(cut) == 4:  # a saddle: the middle's sign says which corners join
            if ((G[r, c] + G[r, c + 1] + G[r + 1, c + 1] + G[r + 1, c]) / 4 > 0) == tl:
                seg(top, right)
                seg(bottom, left)
            else:
                seg(top, left)
                seg(bottom, right)
    loops = []
    seen = set()
    for start in link:
        if start in seen:
            continue
        loop = [start]
        seen.add(start)
        prev, cur = None, start
        while True:
            assert len(link[cur]) == 2, "an open contour (the field touches the grid's edge)"
            nb = [k for k in link[cur] if k != prev]
            nxt = nb[0] if nb else link[cur][0]
            if nxt == start:
                break
            loop.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        loops.append(np.asarray([pts[k] for k in loop], float))
    return loops


def _simplify(loop, tol):
    """Douglas-Peucker on a closed loop (split at the point farthest from its first)."""
    def dp(p):
        if len(p) < 3:
            return p
        a, b = p[0], p[-1]
        d = b - a
        off = np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / (float(np.hypot(*d)) or 1e-12)
        k = int(off.argmax())
        if off[k] <= tol:
            return np.asarray([a, b])
        return np.concatenate([dp(p[: k + 1])[:-1], dp(p[k:])])

    i = int(((loop - loop[0]) ** 2).sum(1).argmax())
    return np.concatenate([dp(loop[: i + 1])[:-1], dp(np.concatenate([loop[i:], loop[:1]]))[:-1]])


def lush_loops():
    """-> (loops as (n, 2) arrays, depth, parent) from LUSH_FILE, or None when the stands are not cut (no file)."""
    if "v" not in _LUSH:
        _LUSH["v"] = None
        if os.path.exists(LUSH_FILE):
            d = json.load(open(LUSH_FILE, encoding="utf-8"))
            _LUSH["v"] = ([np.asarray(lp, float).reshape(-1, 2) for lp in d["loops"]], d["depth"], d["parent"])
    return _LUSH["v"]


def shapes(layout="full"):
    """The floor cut into its pieces: {layer: {"v": [x, z, ...], "t": [i, j, k, ...]}}, every triangle facing up
    (clockwise in x, z: Roblox's +Y normal). Nothing overlaps: the pieces share their outlines."""
    import floor_tri as tri

    D = design(layout)
    out = {}
    lush = lush_loops() if layout == "full" else None

    def add(layer, pts, T, y=None):
        m = out.setdefault(layer, {"v": [], "t": []})
        base = len(m["v"]) // 2
        m["v"] += [round(float(v), 3) for p in pts for v in p]
        m["t"] += [int(base + i) for t in T for i in (t[0], t[2], t[1])]
        if y is not None:
            m.setdefault("y", []).extend(round(float(v), 3) for v in y)

    def rings(layer, rhos, cap):
        """A radial sheet of the bowl: one ring of POND_N points for every rho, its height the bowl's own."""
        pts, ys, T = [], [], []
        for rho in rhos:
            pts += list(pond_ring(rho))
            ys += [-float(pond_depth(rho))] * POND_N
        for k in range(len(rhos) - 1):
            for i in range(POND_N):
                j = (i + 1) % POND_N
                o0, o1, i0, i1 = k * POND_N + i, k * POND_N + j, (k + 1) * POND_N + i, (k + 1) * POND_N + j
                quad = np.asarray([pts[o0], pts[o1], pts[i1], pts[i0]])
                T += [(o0, o1, i1), (o0, i1, i0)] if tri.area2(quad) > 0 else [(o0, i1, o1), (o0, i0, i1)]
        if cap:
            c = len(pts)
            pts.append((0.0, 0.0))
            ys.append(-PONDP["depth"])
            last = (len(rhos) - 1) * POND_N
            for i in range(POND_N):
                j = (i + 1) % POND_N
                t3 = np.asarray([pts[last + i], pts[last + j], pts[c]])
                T.append((last + i, last + j, c) if tri.area2(t3) > 0 else (last + i, c, last + j))
        add(layer, pts, T, ys)

    ring = [(math.cos(k / 256 * TAU) * (RADIUS + 0.1), math.sin(k / 256 * TAU) * (RADIUS + 0.1)) for k in range(256)]
    # the pond's hole is the bank's own smooth rim; the bank and the bed are radial sheets
    rw = pond_water_rho()
    add("turf", *tri.triangulate(ring, [pond_ring(1.0)] + [d["tramp"] for d in D] + ([lp for lp, dp in zip(lush[0], lush[1]) if dp == 0] if lush else [])))
    if lush:  # M4: the fuller stands (and any turf left inside one)
        loops, depth, parent = lush
        for i, lp in enumerate(loops):
            add("lush" if depth[i] % 2 == 0 else "turf", *tri.triangulate(lp, [loops[j] for j in range(len(loops)) if parent[j] == i]))
    rings("shore", [1.0, 0.975, 0.95, 0.925, 0.9, rw], False)
    rings("bed", [rw, 0.84, 0.79, 0.74, PONDP["inner"]], True)
    for d in D:
        add("tramp", *tri.triangulate(d["tramp"], [c[0] for c in d["cores"]] + d["specks"]))
        for outer, inner, w in d["cores"]:
            add("earth", *tri.triangulate(inner))
            n = len(outer)
            for i in range(n):
                j = (i + 1) % n
                if w[i] > 0.01 or w[j] > 0.01:
                    quad = np.asarray([outer[i], outer[j], inner[j], inner[i]])
                    if w[j] <= 0.01:
                        add("lip", quad[[0, 1, 3]], [(0, 1, 2)] if tri.area2(quad[[0, 1, 3]]) > 0 else [(0, 2, 1)])
                    elif w[i] <= 0.01:
                        add("lip", quad[[0, 1, 2]], [(0, 1, 2)] if tri.area2(quad[[0, 1, 2]]) > 0 else [(0, 2, 1)])
                    else:
                        ccw = tri.area2(quad) > 0
                        add("lip", quad, [(0, 1, 2), (0, 2, 3)] if ccw else [(0, 2, 1), (0, 3, 2)])
        for sp in d["specks"]:
            add("earth", *tri.triangulate(sp))
    return out


# --- the pond (meadow.py POND, Core/Pond: the same bowl and waterline) ------------------------------------------------
PONDP = dict(semiX=24.0, semiY=18.0, wobble=((3, 0.08, 0.6), (5, 0.05, 2.1)), depth=1.6, inner=0.68, water=0.55)
POND_N = 96  # points round the bank


def pond_wob(th):
    return 1.0 + sum(a * np.sin(k * np.asarray(th, float) + ph) for k, a, ph in PONDP["wobble"])


def pond_th_rho(x, z):
    """Blender's angle round the pond and the oval radius (1 on the bank's rim) at world x, z."""
    u, v = np.asarray(x, float) / PONDP["semiX"], -np.asarray(z, float) / PONDP["semiY"]
    th = np.arctan2(v, u)
    return th, np.hypot(u, v) / pond_wob(th)


def pond_depth(rho):
    return PONDP["depth"] * sstep(1.0, PONDP["inner"], rho)


def pond_water_rho():
    lo, hi = PONDP["inner"], 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if float(pond_depth(mid)) > PONDP["water"]:
            lo = mid
        else:
            hi = mid
    return lo


def pond_ring(rho, n=POND_N):
    th = np.arange(n) / n * TAU
    w = pond_wob(th)
    return np.stack([np.cos(th) * PONDP["semiX"] * rho * w, -np.sin(th) * PONDP["semiY"] * rho * w], axis=1)


# the bank, by Blender's angle round the pond in degrees (0 = +x, 90 = -z): from, to, kind, how far past the rim the
# bare ground reaches (studs). Between them the turf runs down to the water.
BANK = [
    (158, 204, "dry", 2.2),  # the west approach (the trampled patch at -43, -2): drier soil, damp at the waterline
    (262, 300, "damp", 1.1),  # toward the patch north of the pond
    (26, 52, "damp", 0.9),
    (108, 122, "damp", 0.5),
]


def bank_fields(X, Z):
    """-> (bare 0..1, dry 0..1, wet 0..1, lush 0..1) over the image: the bare ground on the bank, how much of it is the
    drier soil, the dark wet line at the water, and the richer turf that runs down the bank elsewhere."""
    th, rho = pond_th_rho(X, Z)
    deg = np.degrees(th) % 360
    studs = (rho - 1.0) * 21.0  # roughly studs outside the rim
    tuft = P.fbm2(X / 1.3 + 9.1, Z / 1.3 - 4.2, 77, 2) - 0.5
    mid = P.fbm2(X / 5.0 + 2.2, Z / 5.0 + 6.1, 78, 2) - 0.5
    bare = np.zeros(X.shape)
    dry = np.zeros(X.shape)
    for a0, a1, kind, reach in BANK:
        c, half = (a0 + a1) / 2, (a1 - a0) / 2
        d = np.abs((deg - c + 180) % 360 - 180)
        along = sstep(half, half * 0.45, d + mid * 16.0)  # 1 in the middle of the stretch, ragged ends
        m = sstep(0.25, -0.25, studs - reach * along + tuft * 1.6 + (1 - along) * 1.5) * (along > 0.02)
        bare = np.maximum(bare, m)
        if kind == "dry":
            dry = np.maximum(dry, m * sstep(-1.6, 0.2, studs + tuft * 1.2))
    rw = pond_water_rho()
    wet = sstep(rw + 0.035, rw - 0.01, rho + tuft * 0.02)
    lush = sstep(4.5, 0.0, studs + mid * 3.0) * (rho > 0.8)
    return bare, dry, wet, lush


def grid():
    k = (np.arange(N) + 0.5) / N * T - T / 2
    return np.meshgrid(k, k, indexing="xy")  # X along the column, Z along the row


def ground(layout="full"):
    """The turf's image: the middle green, the cooler pockets (a broken edge a couple of studs deep), a slow drift."""
    L = LAYOUTS[layout]
    X, Z = grid()
    tuft = P.fbm2(X / 1.5 + 3.3, Z / 1.5 - 8.1, 41, 2) - 0.5
    mid = P.fbm2(X / 7.0 - 1.9, Z / 7.0 + 4.4, 31, 2) - 0.5
    big = P.fbm2(X / 64.0 + 5.2, Z / 64.0 - 2.7, 17, 2) - 0.5
    col = np.zeros(X.shape + (3,), np.float64) + C["M"]

    def blob(cx, cz, a, b, turn, seed, rough):
        t = math.radians(turn)
        u = (X - cx) * math.cos(t) + (Z - cz) * math.sin(t)
        v = -(X - cx) * math.sin(t) + (Z - cz) * math.cos(t)
        wob = 1.0 + rough * (P.fbm2(X / 20.0 + seed, Z / 20.0 - seed, 60 + seed, 2) - 0.5)
        return (1.0 - np.hypot(u / a, v / b) / wob) * min(a, b)  # studs inside the edge

    # where the grass thins round the wear: a warmer, more subdued green, a broken edge
    for w in L["worn"]:
        k = 2.0 + 0.5 * ((w["seed"] * 37) % 10) / 10.0
        d = blob(w["x"] + (w["seed"] % 5 - 2) * 1.5, w["z"] + (w["seed"] % 3 - 1) * 2.0, w["a"] * k, w["b"] * k * 1.15, w["rot_deg"], w["seed"], 0.9)
        m = sstep(-0.4, 0.4, d + tuft * 2.4 + mid * 4.0) * WARM_ZONE
        col = col * (1 - m[..., None]) + np.asarray(C["WARM"], float) * m[..., None]
    # sheltered turf nobody treads: cooler and fuller
    # (M4: once the stands are cut as their own piece, Floor_Lush, the image no longer holds them)
    for cx, cz, a, b, turn, seed in [] if (layout == "full" and lush_loops()) else L["pockets"]:
        d = blob(cx, cz, a * POCKET_GROW, b * POCKET_GROW, turn, seed, 1.0)
        m = sstep(-0.4, 0.4, d + tuft * 2.6 + mid * 4.0)
        col = col * (1 - m[..., None]) + np.asarray(C["COOL"], float) * m[..., None]
    col = col * (1.0 + 0.04 * big[..., None] * 2.0)
    if True:  # the pond's bank
        bare, dry, wet, lush = bank_fields(X, Z)
        col = col * (1 - 0.55 * lush[..., None]) + np.asarray(C["COOL"], float) * 0.55 * lush[..., None]
        soil = np.asarray(C["DAMP"], float) * (1 - dry[..., None]) + np.asarray(C["EARTH"], float) * dry[..., None]
        soil = soil * (1 - wet[..., None]) + np.asarray(C["WET"], float) * wet[..., None]
        col = col * (1 - bare[..., None]) + soil * bare[..., None]
        # under the waterline the turf goes dark too (it is seen through the water's lip)
        turf_wet = wet * (1 - bare)
        col = col * (1 - 0.45 * turf_wet[..., None]) + np.asarray(C["WET"], float) * 0.45 * turf_wet[..., None]
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


# --- the fine tiles (seamless: every mark is drawn at the nine wrapped places) ------------------------------------------
def _wrap_draw(size, ss, marks):
    """marks: (polygon points in tile pixels, rgba). Drawn 4x and brought down, so the edges are soft."""
    big = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    for pts, rgba in marks:
        layer = Image.new("RGBA", big.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for ox in (-size, 0, size):
            if max(xs) + ox < 0 or min(xs) + ox > size:
                continue
            for oy in (-size, 0, size):
                if max(ys) + oy < 0 or min(ys) + oy > size:
                    continue
                d.polygon([((x + ox) * ss, (y + oy) * ss) for x, y in pts], fill=rgba)
        big = Image.alpha_composite(big, layer)
    return big.resize((size, size), Image.LANCZOS)


def _blade(x, y, ang, length, width):
    c, s = math.cos(ang), math.sin(ang)
    nx, ny = -s * width / 2, c * width / 2
    return [(x + nx, y + ny), (x + c * length * 0.55 + nx * 0.7, y + s * length * 0.55 + ny * 0.7), (x + c * length, y + s * length), (x + c * length * 0.55 - nx * 0.7, y + s * length * 0.55 - ny * 0.7), (x - nx, y - ny)]


def grain_turf(size=512, studs=16.0, seed=7):
    """Grain A: growth in small patches with calm ground between (his "restrained, broken grain that follows small
    patches of growth"): inside a patch, tufts of three to five short tapered blades a shade lighter than the turf
    over a darker root; between patches only a thin scatter of dark gaps. Tone on tone: no yellow, no pale dash.
    32 px a stud: sharp at the boots, an even tint by thirty studs (the mips)."""
    rng = np.random.default_rng(seed)
    ppu = size / studs
    light, light2, dark = GRAIN["light"], GRAIN["light2"], GRAIN["dark"]
    patches = [(rng.uniform(0, studs), rng.uniform(0, studs), rng.uniform(1.3, 2.9), rng.uniform(0.55, 1.0), rng.uniform(0, math.pi)) for _ in range(13)]

    def density(x, y):
        best = 0.0
        for px, py, r, sq, t in patches:
            dx = (x - px + studs / 2) % studs - studs / 2
            dy = (y - py + studs / 2) % studs - studs / 2
            u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
            best = max(best, 1.0 - math.hypot(u / r, v / (r * sq)))
        return max(0.0, min(1.0, best * 2.2))

    marks = []
    for _ in range(int(studs * studs * 3.4)):
        x, y = rng.uniform(0, studs, 2)
        d = density(x, y)
        if rng.random() > 0.05 + 0.95 * d:
            continue
        tx, ty = x * ppu, y * ppu
        th = rng.uniform(0, TAU)
        if d < 0.15 and rng.random() < 0.6:  # between the patches: a dark gap, no blades
            marks.append((_blade(tx, ty, th, rng.uniform(0.14, 0.3) * ppu, 0.08 * ppu), dark + (int(rng.uniform(45, 85)),)))
            continue
        blades = int(rng.integers(3, 6))
        ln = rng.uniform(0.24, 0.46) * ppu
        marks.append((_blade(tx - math.cos(th) * 0.06 * ppu, ty - math.sin(th) * 0.06 * ppu, th, ln * 0.62, 0.36 * ppu), dark + (int(rng.uniform(115, 175)),)))
        for k in range(blades):
            a = th + (k - (blades - 1) / 2) * rng.uniform(0.3, 0.46)
            marks.append((_blade(tx, ty, a, ln * rng.uniform(0.7, 1.0), 0.09 * ppu), (light if rng.random() < 0.4 else light2) + (int(rng.uniform(125, 195)),)))
    return _wrap_draw(size, 4, marks)


def grain_tramp(size=256, studs=8.0, seed=19):
    """Grain B: grass pressed flat: fewer, broader, lower strokes lying one way in drifts, and thin dark gaps."""
    rng = np.random.default_rng(seed)
    ppu = size / studs
    pale, dark = GRAIN["pale"], GRAIN["gap"]
    marks = []
    for _ in range(int(studs * studs * 0.9)):
        cx, cy = rng.uniform(0, size, 2)
        lay = 0.5 + 1.1 * math.sin(cx / size * TAU) * math.cos(cy / size * TAU) + rng.normal(0, 0.25)
        for _ in range(int(rng.integers(2, 5))):
            x, y = cx + rng.normal(0, 0.3 * ppu), cy + rng.normal(0, 0.3 * ppu)
            a = lay + rng.normal(0, 0.22)
            if rng.random() < 0.55:
                marks.append((_blade(x, y, a, rng.uniform(0.35, 0.7) * ppu, 0.11 * ppu), pale + (int(rng.uniform(45, 85)),)))
            else:
                marks.append((_blade(x, y, a, rng.uniform(0.25, 0.5) * ppu, 0.06 * ppu), dark + (int(rng.uniform(55, 100)),)))
    return _wrap_draw(size, 4, marks)


def earth_tile(size=256, studs=8.0, seed=23):
    """Compacted earth: broad smooth planes a shade apart, a few flat pebbles, a couple of hairline cracks."""
    rng = np.random.default_rng(seed)
    ppu = size / studs
    k = np.arange(size)
    X, Y = np.meshgrid(k, k, indexing="xy")
    acc = np.zeros((size, size, 4), np.float64)  # premultiplied
    for _ in range(6):  # the planes: soft-edged lighter and darker plates, wrapped
        cx, cy = rng.uniform(0, size, 2)
        a, b = rng.uniform(1.6, 3.0) * ppu, rng.uniform(1.0, 1.9) * ppu
        t = rng.uniform(0, math.pi)
        dx = (X - cx + size / 2) % size - size / 2
        dy = (Y - cy + size / 2) % size - size / 2
        u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        m = sstep(1.0, 0.55, np.hypot(u / a, v / b)) * rng.uniform(0.06, 0.13)
        rgb = np.asarray((236, 214, 180) if rng.random() < 0.5 else (56, 42, 32), float)
        acc[..., :3] = acc[..., :3] * (1 - m[..., None]) + rgb * m[..., None]
        acc[..., 3] = acc[..., 3] * (1 - m) + m
    plates = np.zeros((size, size, 4), np.uint8)
    al = np.clip(acc[..., 3], 1e-6, 1)
    plates[..., :3] = np.clip(acc[..., :3] / al[..., None], 0, 255).astype(np.uint8)
    plates[..., 3] = np.round(np.clip(acc[..., 3], 0, 1) * 255).astype(np.uint8)
    marks = []
    for _ in range(7):  # pebbles: a pale top over a dark underside
        x, y = rng.uniform(0, size, 2)
        r = rng.uniform(0.07, 0.16) * ppu
        a = rng.uniform(0, TAU)
        el = [(x + math.cos(q) * r * 1.3 * math.cos(a) - math.sin(q) * r * math.sin(a), y + math.cos(q) * r * 1.3 * math.sin(a) + math.sin(q) * r * math.cos(a)) for q in np.linspace(0, TAU, 12, endpoint=False)]
        marks.append(([(px + 0.05 * ppu, py + 0.06 * ppu) for px, py in el], (40, 30, 24, 120)))
        marks.append((el, (190, 176, 150, 190)))
    for _ in range(3):  # cracks
        x, y = rng.uniform(0, size, 2)
        a = rng.uniform(0, TAU)
        for _ in range(int(rng.integers(2, 5))):
            ln = rng.uniform(0.3, 0.7) * ppu
            marks.append((_blade(x, y, a, ln, 0.045 * ppu), (50, 38, 28, 110)))
            x, y, a = x + math.cos(a) * ln, y + math.sin(a) * ln, a + rng.normal(0, 0.6)
    return Image.alpha_composite(Image.fromarray(plates, "RGBA"), _wrap_draw(size, 4, marks))


# --- checks drawn from the flat design (composition only: the game's light decides the colours) ----------------------
def flat_map(layout, img, px=2944):
    """Straight down, 8 px a stud: the ground image with the shapes drawn over it in their part colours."""
    top = Image.fromarray(img, "RGB").resize((px, px), Image.BILINEAR)
    d = ImageDraw.Draw(top)

    def poly(pts, colour):
        d.polygon([((x + T / 2) / T * px, (z + T / 2) / T * px) for x, z in pts], fill=colour)

    for w in design(layout):
        poly(w["tramp"], C["TRAMP"])
        for outer, inner, _ in w["cores"]:
            poly(outer, C["LIP"])
            poly(inner, C["EARTH"])
        for sp in w["specks"]:
            poly(sp, C["EARTH"])
    return top


def write_studio(out, ids):
    """floor_setup.luau: AFTER studio_art's swap has put the six meshes into ServerStorage.HT_Maps.Meadow, this gives
    each its colour, Material and Textures (run in EDIT). ids: ground, grain_turf, grain_tramp, earth_tile (asset ids).
    The grain on turf AND on trampled grass is named HT_GrassGrain, so MapEnvironments' phoneHide drops both on a phone
    exactly as before; the earth's tile (256 px) stays."""
    rows = []
    for key, (mesh, colour, material, tile, studs) in PIECES.items():
        if key == "lush" and not lush_loops():
            continue
        rgb = C[colour] if isinstance(colour, str) else colour
        rows.append('\t{ part = "%s", colour = { %d, %d, %d }, material = "%s", tile = %s, tileSize = %d, ground = %s },' % (
            mesh, *rgb, material, ('"%s"' % tile) if tile else "nil", studs, "true" if key in ("turf", "shore") else "false"))
    lua = """-- GENERATED by design/maps/suite/meadow_floor.py (studio): the cut floor's colours, Materials and Textures on
-- ServerStorage.HT_Maps.Meadow, after studio_art_meadow_art_floor.luau put the meshes in. Run in EDIT.
local IDS = { ground = %(ground)s, grain_turf = %(grain_turf)s, grain_tramp = %(grain_tramp)s, earth_tile = %(earth_tile)s }
local PIECES = {
%(rows)s
}
local TILE_NAME = { grain_turf = "HT_GrassGrain", grain_tramp = "HT_GrassGrain", earth_tile = "HT_EarthTile" }
assert(not game:GetService("RunService"):IsRunning(), "playing")
for k, v in IDS do assert(v ~= 0, "no id for " .. k) end
local model = game:GetService("ServerStorage").HT_Maps.Meadow
local CENTER = model:GetPivot().Position
local function part(n)
	return assert(model:FindFirstChild("Map_Meadow_" .. n, true), n)
end
local grass = part("Floor_Grass")
local studs0, ground0 = assert(grass:FindFirstChild("HT_FloorStuds"), "studs"), assert(grass:FindFirstChild("HT_GroundMap"), "ground map")
-- a Texture's tile anchored on the arena's centre (ground_map_image.py's rule)
local function anchor(tx, p, tile, a)
	local d = p.Position - CENTER
	tx.StudsPerTileU, tx.StudsPerTileV = tile, tile
	tx.OffsetStudsU = (d:Dot(-p.CFrame.RightVector) - a) %% tile
	tx.OffsetStudsV = (d:Dot(p.CFrame.LookVector) - a) %% tile
end
local function texture(p, name, like, z)
	local tx = p:FindFirstChild(name)
	if not tx then
		tx = like:Clone()
		tx.Name = name
		tx.Parent = p
	end
	tx.Face = Enum.NormalId.Top
	tx.ZIndex = z
	return tx
end
local report = {}
for _, e in PIECES do
	local p = part(e.part)
	p.Color = Color3.fromRGB(e.colour[1], e.colour[2], e.colour[3])
	p.Material = Enum.Material[e.material]
	p.TextureID = ""
	local s = texture(p, "HT_FloorStuds", studs0, studs0.ZIndex)
	s.Texture, s.Color3, s.Transparency = studs0.Texture, studs0.Color3, 0.2
	anchor(s, p, 4, 0)
	local g = p:FindFirstChild("HT_GroundMap")
	if e.ground then
		g = texture(p, "HT_GroundMap", ground0, ground0.ZIndex)
		g.Texture, g.Transparency, g.Color3 = "rbxassetid://" .. IDS.ground, 0, Color3.new(1, 1, 1)
		anchor(g, p, 368, 184)
	elseif g then
		g:Destroy()
	end
	for _, name in { "HT_GrassGrain", "HT_EarthTile" } do
		local old = p:FindFirstChild(name)
		if old and not (e.tile and TILE_NAME[e.tile] == name) then old:Destroy() end
	end
	if e.tile then
		local t = texture(p, TILE_NAME[e.tile], studs0, 2)
		t.Texture, t.Transparency, t.Color3 = "rbxassetid://" .. IDS[e.tile], 0, Color3.new(1, 1, 1)
		anchor(t, p, e.tileSize, 0)
	end
	local names = {}
	for _, ch in p:GetChildren() do if ch:IsA("Texture") then table.insert(names, ch.Name) end end
	table.sort(names)
	report[e.part] = e.material .. " " .. p.Color:ToHex() .. " [" .. table.concat(names, ", ") .. "]"
end
return game:GetService("HttpService"):JSONEncode(report)
""" % dict(rows="\n".join(rows), **{k: int(ids.get(k, 0)) for k in ("ground", "grain_turf", "grain_tramp", "earth_tile")})
    path = os.path.join(out, "floor_setup.luau")
    open(path, "w", encoding="utf-8", newline="\n").write(lua)
    print("WROTE", path)


def main():
    cmd = sys.argv[1]
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else OUT
    os.makedirs(out, exist_ok=True)
    if cmd == "images":
        Image.fromarray(ground(), "RGB").save(os.path.join(out, "ground.png"), optimize=True)
        grain_turf().save(os.path.join(out, "grain_turf.png"), optimize=True)
        grain_tramp().save(os.path.join(out, "grain_tramp.png"), optimize=True)
        earth_tile().save(os.path.join(out, "earth_tile.png"), optimize=True)
        row = []  # a look at the tiles over their ground colour
        for name, key in (("grain_turf", "M"), ("grain_tramp", "TRAMP"), ("earth_tile", "EARTH")):
            t = Image.open(os.path.join(out, name + ".png"))
            reps = 1 if t.width == 512 else 2
            bg = Image.new("RGBA", (512, 512), C[key] + (255,))
            for i in range(reps):
                for j in range(reps):
                    bg.alpha_composite(t, (i * t.width, j * t.height))
            row.append(bg.convert("RGB"))
        sheet = Image.new("RGB", (512 * 3 + 20, 512), (20, 20, 24))
        for i, im in enumerate(row):
            sheet.paste(im, (i * 522, 0))
        sheet.save(os.path.join(out, "tiles_look.jpg"), quality=92)
        for name in ("ground", "grain_turf", "grain_tramp", "earth_tile"):
            p = os.path.join(out, name + ".png")
            print(name + ".png", Image.open(p).size, os.path.getsize(p), "bytes")
    elif cmd == "shapes":
        s = shapes()
        json.dump(s, open(os.path.join(out, "shapes.json"), "w"), separators=(",", ":"))
        D = design()
        print("pieces:", ", ".join(f"{PIECES[k][0]} {len(v['t']) // 3}" for k, v in s.items()), "| triangles", sum(len(v["t"]) // 3 for v in s.values()))
        print("worn patches", len(D), "with earth", sum(1 for d in D if d["cores"]), "specks", sum(len(d["specks"]) for d in D), "fuller stands", len(FULL["pockets"]))
    elif cmd == "lush":
        d = lush_cut()
        json.dump(d, open(LUSH_FILE, "w", encoding="utf-8", newline="\n"), separators=(",", ":"))
        print("meadow_floor_lush.json:", len(d["loops"]), "outlines,", sum(len(lp) // 2 for lp in d["loops"]), "points, depths", sorted(set(d["depth"])))
    elif cmd == "over":
        flat_map("full", ground()).resize((1472, 1472), Image.LANCZOS).save(os.path.join(out, "over.jpg"), quality=90)
        print("over.jpg written")
    elif cmd == "studio":  # python meadow_floor.py studio <out> ground=<id> grain_turf=<id> grain_tramp=<id> earth_tile=<id>
        write_studio(out, dict(a.split("=", 1) for a in sys.argv[3:]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
