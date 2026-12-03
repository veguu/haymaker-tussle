"""Arena art pass, piece 1 (HANDOFF "artpass-1", 2026-11-30): THE THREE ARENA SNOWMEN, BEFORE AND AFTER (working copy).

    blender -b --factory-startup -P ap_snowmen.py -- <out folder>

BEFORE = snowman_kit.py build(), untouched (designs A, B, C with the showroom's seeds 11, 12, 13). AFTER = build_v2()
below: the same three designs (his hats, scarves and colours), the same size and ball positions, and the SAME PIECES BY
NAME with their pivots at the root (base, mid, head, carrot, hat, armL, armR, scarf, mound; the face a child of the
head, the buttons of the mid ball), so snowman_game.py and the smash in life_of() take it as it is. Once he approves,
piece 2 moves build_v2 into snowman_kit.py as build().

WHAT CHANGES, AND THE WEAPON FEATURE BEHIND EACH (the axe, the bow and the katana in ReplicatedStorage.HT_KitModels):
  - PACKED SNOW: each ball carries broad hand-patted flats (the axe blade's few broad values, not an even sphere), and
    the snow squeezed out at each join is ONE lumpy collar instead of eleven separate blobs (the axe's collar where
    the haft meets the head).
  - THE SCARF WRAPS: a ring in the neck, a second layer overlapping it at the front, a KNOT, and two tails of
    different length hanging from the knot, flat like cloth, each with a fringe (the katana's wrap ends in a knot and
    a band).
  - THE HATS SIT: the top hat is tipped back and to one side, its brim rolled, its red band bounded by two thin gold
    lines (the bow's grip between gold bands), snow lying on its crown; the beanie slouches back, its cuff ribbed, its
    pompom bigger; the sou'wester has a seam over the crown, a rolled brim edge and a navy chin strap.
  - THE ARMS HAVE JOINTS: a snow socket where each arm enters the body, a knot at the elbow, a broken twig stub;
    B's mittens get a white cuff.
  - THE CARROT IS RIDGED: one tapered root with real grooves (darker in the groove), a slight droop, a leafy top.
  - THE FACE: the same face; eyes a touch bigger with a bigger glint, the smile's coals graded.
Writes snowmen_before.png / snowmen_after.png (the three together) and <design>_before.png / _after.png (close), and
snowmen_stats.json (triangles per design and per piece).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
_p = os.path.join(SUITE, "snowman_kit.py")
_s = open(_p, encoding="utf-8").read()
exec(compile(_s[: _s.index("\nCAMS = ")], _p, "exec"))  # noqa: S102  (the kit up to its runner, as snowman_game.py does)


def pats(verts, centre, r, rng, n=8, depth=(0.03, 0.065), zmin=-0.35):
    """Hand-patted flats: shallow planes shaved off a ball, so packed snow reads as broad planes."""
    c = Vector(centre)
    for _ in range(n):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(zmin, 1.0))).normalized()
        lim = r * (1.0 - rng.uniform(*depth))
        for v in verts:
            t = (v.co - c).dot(d)
            if t > lim:
                v.co -= d * (t - lim)


def ring_tube(bm, R, z, r, n=12, sides=5, mi=0, rng=None, lump=0.0, zk=1.0, arc=None, centre=(0.0, 0.0)):
    """A ring (or an arc (a0, a1), capped) of round section; `lump` varies its thickness (a squeezed-out collar)."""
    a0, a1 = arc or (0.0, TAU)
    closed = arc is None
    rings = []
    cnt = n if closed else n + 1
    for k in range(cnt):
        a = a0 + (a1 - a0) * k / n
        rr = r * (1.0 + (rng.uniform(-lump, lump) if rng else 0.0))
        rad, up = Vector((math.cos(a), math.sin(a), 0.0)), Vector((0, 0, 1))
        c = Vector((centre[0], centre[1], z)) + rad * R
        rings.append([bm.verts.new(c + (rad * math.cos(t) + up * math.sin(t) * zk) * rr) for t in (j / sides * TAU for j in range(sides))])
    for k in range(n if closed else n):
        r0, r1 = rings[k], rings[(k + 1) % cnt]
        for j in range(sides):
            bm.faces.new((r0[j], r0[(j + 1) % sides], r1[(j + 1) % sides], r1[j])).material_index = mi(k) if callable(mi) else mi
    if not closed:
        bm.faces.new(list(reversed(rings[0]))).material_index = mi(0) if callable(mi) else mi
        bm.faces.new(rings[-1]).material_index = mi(n - 1) if callable(mi) else mi


def band(bm, r1, r2, z0, h, seg=20, mi=0, rib=0.0):
    """An open band round a hat (no caps); rib > 0 zigzags its radius (a knitted cuff)."""
    lo = [bm.verts.new((math.cos(k / seg * TAU) * (r1 + rib * (k % 2)), math.sin(k / seg * TAU) * (r1 + rib * (k % 2)), z0)) for k in range(seg)]
    hi = [bm.verts.new((math.cos(k / seg * TAU) * (r2 + rib * (k % 2)), math.sin(k / seg * TAU) * (r2 + rib * (k % 2)), z0 + h)) for k in range(seg)]
    for k in range(seg):
        bm.faces.new((lo[k], lo[(k + 1) % seg], hi[(k + 1) % seg], hi[k])).material_index = mi


def ribbon(bm, pts, widths, th, mi):
    """A flat strip of cloth through pts (it hangs: its width lies across the way it faces, -y)."""
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((1, 0, 0)) - d * d.x  # across the snowman's front, kept square to the strip (it never flips)
        side = side.normalized() if side.length > 1e-4 else Vector((0, 1, 0))
        nrm = side.cross(d).normalized()
        w = widths[i] / 2
        rings.append([bm.verts.new(p - side * w - nrm * th / 2), bm.verts.new(p + side * w - nrm * th / 2), bm.verts.new(p + side * w + nrm * th / 2), bm.verts.new(p - side * w + nrm * th / 2)])
    for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for j in range(4):
            bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j])).material_index = mi(i) if callable(mi) else mi
    bm.faces.new(list(reversed(rings[0]))).material_index = mi(0) if callable(mi) else mi
    bm.faces.new(rings[-1]).material_index = mi(len(rings) - 2) if callable(mi) else mi


def fix(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def build_v2(design, name, col, seed=1):
    """build() improved (see the file's header). Same parts, names, pivots and children."""
    rng = random.Random(seed)
    D = DESIGNS[design]
    snow, coal = snow_mat(), mat("Coal", (34, 34, 40), rough=0.3)
    shine = mat("Shine", (255, 255, 255), emit=1.5)
    bark = mat("Bark", (100, 72, 50), rough=0.85)
    barkd = mat("BarkDark", (70, 50, 38), rough=0.9)
    P = {}
    for nm, r, z in BALLS:
        bm = bmesh.new()
        vs = ico(bm, r * H, sub=3, jitter=0.02, seed=seed * 7 + len(P), squash=0.95, flat=(-r * 0.78 * H if nm == "base" else None))
        pats(vs, (0, 0, 0), r * H * 0.97, random.Random(seed * 13 + len(P)), n=9 if nm == "base" else 7)
        if nm != "base":  # the snow squeezed out at the join: ONE lumpy collar
            ring_tube(bm, r * H * 0.69, -r * H * 0.72, r * H * 0.2, n=11, sides=5, rng=random.Random(seed * 31 + len(P)), lump=0.3, zk=0.7)
        P[nm] = (make(f"{name}_{nm}", fix(bm), [snow], col), Vector((0, 0, z * H)))
    hr, mr = BALLS[2][1] * H, BALLS[1][1] * H
    # the face (children of the head): the same face, eyes and glints a touch bigger, the smile's coals graded
    bm = bmesh.new()
    for sx in (-1, 1):
        d = Vector((sx * 0.34, -0.88, 0.26)).normalized() * hr
        ico(bm, 0.135 * H, d, sub=1, jitter=0.1, seed=seed + sx, mi=0)
        ico(bm, 0.05 * H, d + Vector((-0.045 * sx, -0.1, 0.055)) * H, sub=1, mi=1)
        br = Vector((sx * 0.36, -0.82, 0.52)).normalized() * hr * 1.01
        tube(bm, [br + Vector((-sx * 0.12, 0, -0.03 * sx)) * H, br + Vector((sx * 0.12, 0, 0.04)) * H], [0.04 * H, 0.032 * H], sides=4, mi=0)
        ck = Vector((sx * 0.62, -0.72, -0.08)).normalized() * hr * 0.985
        ico(bm, 0.16 * H, ck, sub=2, squash=0.45, mi=2)
    for k in range(6):
        a = math.radians(-38 + k * 15.2)
        ico(bm, (0.075 if k in (0, 5) else 0.06 if k in (1, 4) else 0.052) * H, Vector((math.sin(a) * 0.5, -0.86, -0.34 - 0.13 * math.cos(a * 1.6))).normalized() * hr, sub=1, jitter=0.15, seed=seed + 40 + k, mi=0)
    face = make(f"{name}_Face", bm, [coal, shine, mat("Cheek", (242, 164, 168), rough=0.8)], col)
    face.parent = P["head"][0]
    bm = bmesh.new()
    for dz in (-0.42, 0.05, 0.5):
        ico(bm, 0.13 * H, Vector((0, -math.sqrt(max(0.1, 1.0 - dz * dz)), dz)) * mr, sub=1, jitter=0.14, seed=seed + 60 + int(dz * 10))
    make(f"{name}_Buttons", bm, [coal], col).parent = P["mid"][0]
    # the carrot: one tapered root with real grooves, a slight droop, a leafy top; its middle at its origin, tip -y
    bm = bmesh.new()
    L_, segs, sides = 1.05 * H, 16, 7
    rings = []
    for i in range(segs + 1):
        t = i / segs
        rad = (0.16 * H * (1 - t) ** 0.85 + 0.012) * (0.84 if i % 2 else 1.0)
        yy, zz = L_ / 2 - L_ * t, -0.07 * H * t * t
        rings.append([bm.verts.new((math.cos(k / sides * TAU) * rad, yy, zz + math.sin(k / sides * TAU) * rad)) for k in range(sides)])
    for i in range(segs):
        for k in range(sides):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k])).material_index = 1 if (i // 2) % 3 == 2 else 0
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    for a in (-0.7, 0.0, 0.7):
        tube(bm, [(0, L_ / 2 - 0.02, 0), (math.sin(a) * 0.1 * H, L_ / 2 + 0.13 * H, 0.05 * H + abs(a) * 0.03)], [0.05 * H, 0.02 * H], sides=4, mi=2)
    carrot = make(f"{name}_Carrot", fix(bm), [mat("Carrot", (238, 122, 36), rough=0.6), mat("CarrotRidge", (212, 98, 30), rough=0.6), mat("Leaf", (70, 140, 60))], col)
    P["carrot"] = (carrot, P["head"][1] + Vector((0, -hr - 0.42 * H, -0.02 * H)))
    # the hat
    bm = bmesh.new()
    hat = D["hat"]
    tilt = Matrix()
    if hat == "top":
        cyl(bm, 0.98 * H, 1.0 * H, 0.06 * H, 0, 20, 0)
        ring_tube(bm, 0.99 * H, 0.05 * H, 0.05 * H, n=20, sides=4, mi=0)  # the brim's rolled edge
        cyl(bm, 0.6 * H, 0.67 * H, 0.95 * H, 0.05 * H, 20, 0)  # the crown flares toward its top
        band(bm, 0.622 * H, 0.634 * H, 0.1 * H, 0.16 * H, 20, 1)
        for zb in (0.085, 0.262):  # the red band between two thin gold lines
            band(bm, (0.628 + zb * 0.075) * H, (0.63 + zb * 0.075) * H, zb * H, 0.03 * H, 20, 4)
        for k, a in enumerate((0.35, 0.8)):
            tube(bm, [(math.cos(a) * 0.65 * H, -math.sin(a) * 0.65 * H, 0.2 * H), (math.cos(a + 0.35) * 0.67 * H, -math.sin(a + 0.35) * 0.67 * H, 0.32 * H)], [0.1 * H, 0.02 * H], sides=4, mi=2)
        for k in range(3):
            ico(bm, 0.065 * H, (math.cos(0.6 + k * 0.12) * 0.68 * H, -math.sin(0.6 + k * 0.12) * 0.68 * H, (0.22 + 0.05 * k) * H), sub=1, mi=3)
        ico(bm, 0.56 * H, (0.04 * H, 0.06 * H, 1.0 * H), sub=2, jitter=0.1, seed=seed + 70, squash=0.2, mi=5, flat=0.0)  # snow lying on the crown
        ico(bm, 0.3 * H, (-0.2 * H, 0.82 * H, 0.06 * H), sub=1, jitter=0.15, seed=seed + 71, squash=0.3, mi=5, flat=0.0)  # and on the brim behind
        hm = [mat("HatBlack", (30, 30, 36), rough=0.35), mat("HatBand", (196, 44, 44)), mat("Holly", (40, 120, 60)), mat("Berry", (210, 30, 40), rough=0.3),
              mat("HatGold", (232, 186, 72), rough=0.4), snow]
        hz = 0.68 * hr
        tilt = Matrix.Rotation(0.11, 4, "X") @ Matrix.Rotation(0.1, 4, "Y")  # tipped back and to one side
    elif hat == "beanie":
        res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.86 * H)
        for v in res["verts"]:
            if v.co.z < 0:
                v.co.z *= 0.2
            v.co.z *= 0.95
            v.co.y += 0.26 * max(0.0, v.co.z / H) ** 1.5 * H  # it slouches back
        for f in bm.faces:
            f.material_index = 0 if int((f.calc_center_median().z / H) * 6) % 2 == 0 else 1
        band(bm, 0.9 * H, 0.9 * H, -0.14 * H, 0.3 * H, 20, 1, rib=0.045 * H)  # a ribbed cuff
        band(bm, 0.9 * H, 0.86 * H, 0.16 * H, 0.03 * H, 20, 1, rib=0.045 * H)
        ico(bm, 0.34 * H, (0, 0.24 * H, 0.9 * H), sub=2, jitter=0.2, seed=seed + 80, mi=1)
        hm = [mat("Beanie", (52, 90, 160)), mat("Wool", (246, 246, 246), rough=0.95)]
        hz = 0.52 * hr
    else:  # the fisher's sou'wester: the crown with a seam, the wide brim with a rolled edge, a navy chin strap
        res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.78 * H)
        for v in res["verts"]:
            v.co.z = max(v.co.z, 0.0) * 0.85
        n = 24
        rim = lambda k: ((1.12 + 0.28 * max(0.0, math.sin(k / n * TAU))) * H, (-0.12 - 0.22 * max(0.0, math.sin(k / n * TAU))) * H)  # noqa: E731
        inner = [bm.verts.new((math.cos(k / n * TAU) * 0.74 * H, math.sin(k / n * TAU) * 0.74 * H, 0.02 * H)) for k in range(n)]
        outer = [bm.verts.new((math.cos(k / n * TAU) * rim(k)[0], math.sin(k / n * TAU) * rim(k)[0], rim(k)[1])) for k in range(n)]
        for k in range(n):
            bm.faces.new((inner[k], outer[k], outer[(k + 1) % n], inner[(k + 1) % n]))
        for k in range(0, n, 2):  # the rolled edge, a darker oilskin
            p0 = (math.cos(k / n * TAU) * rim(k)[0], math.sin(k / n * TAU) * rim(k)[0], rim(k)[1])
            k2 = (k + 2) % n
            p1 = (math.cos(k2 / n * TAU) * rim(k2)[0], math.sin(k2 / n * TAU) * rim(k2)[0], rim(k2)[1])
            tube(bm, [p0, p1], [0.05 * H, 0.05 * H], sides=4, mi=1)
        seam = [(0, math.cos(t) * 0.79 * H, math.sin(t) * 0.79 * 0.85 * H) for t in (math.radians(8 + 164 * i / 6) for i in range(7))]
        tube(bm, seam, [0.035 * H] * 7, sides=4, mi=1)
        for sx in (-1, 1):  # the chin strap, down each cheek into the scarf
            tube(bm, [(sx * 0.73 * H, -0.12 * H, 0.0), (sx * 0.86 * H, -0.2 * H, -0.42 * H), (sx * 0.78 * H, -0.3 * H, -0.8 * H)], [0.045 * H] * 3, sides=4, mi=2)
        hm = [mat("Souwester", (242, 198, 44), rough=0.45), mat("SouwesterDark", (204, 156, 30), rough=0.5), mat("Strap", (44, 62, 104), rough=0.8)]
        hz = 0.6 * hr
    bmesh.ops.transform(bm, matrix=tilt, verts=bm.verts[:])
    P["hat"] = (make(f"{name}_Hat", fix(bm), hm, col), P["head"][1] + Vector((0, 0, hz)))
    # the scarf: a ring in the neck, a second layer over it at the front, a knot, two tails with fringes
    bm = bmesh.new()
    stripe = lambda k: (k // 2) % 2  # noqa: E731
    ring_tube(bm, 0.74 * H, 0.0, 0.2 * H, n=22, sides=6, mi=stripe)
    ring_tube(bm, 0.8 * H, 0.13 * H, 0.16 * H, n=7, sides=5, mi=lambda k: (k + 1) % 2, arc=(math.radians(-150), math.radians(-52)))
    K0 = Vector((0.44, -0.72, -0.04)) * H
    ico(bm, 0.25 * H, K0, sub=1, jitter=0.12, seed=seed + 85, mi=0)
    t1 = [K0 + Vector((0.02, -0.06, -0.1)) * H, Vector((0.56, -1.05, -0.6)) * H, Vector((0.62, -1.15, -1.12)) * H, Vector((0.6, -1.14, -1.5)) * H]
    t2 = [K0 + Vector((0.12, -0.02, -0.1)) * H, Vector((0.84, -0.84, -0.5)) * H, Vector((0.92, -0.86, -0.9)) * H]  # the short one, to the side: clear of the buttons
    ribbon(bm, t1, [0.3 * H, 0.32 * H, 0.34 * H, 0.38 * H], 0.1 * H, lambda i: i % 2)
    ribbon(bm, t2, [0.28 * H, 0.3 * H, 0.34 * H], 0.1 * H, lambda i: (i + 1) % 2)
    for end, w in ((t1[-1], 0.38), (t2[-1], 0.34)):
        for k in range(4):
            x = (k - 1.5) * w / 4
            tube(bm, [end + Vector((x, 0, 0.02)) * H, end + Vector((x * 1.15, -0.02, -0.26)) * H], [0.035 * H, 0.025 * H], sides=3, mi=1)
    P["scarf"] = (make(f"{name}_Scarf", fix(bm), [mat(f"Scarf{design}a", D["scarf"][0], rough=0.95), mat(f"Scarf{design}b", D["scarf"][1], rough=0.95)], col), Vector((0, 0, 4.0 * H)))
    # the arms: a snow socket at the body, a knot at the elbow, a broken stub, twig fingers (B: mittens with a white cuff)
    for sd, nm in ((-1, "armL"), (1, "armR")):
        bm = bmesh.new()
        s0, s1 = Vector((0, 0, 0)), Vector((sd * 1.45, -0.15, 0.75 + rng.uniform(-0.15, 0.25))) * H
        mid = s0.lerp(s1, 0.5) + Vector((0, 0, 0.12 * H))
        tube(bm, [s0, mid, s1], [0.085 * H, 0.065 * H, 0.042 * H], sides=6, mi=0)
        ico(bm, 0.085 * H, mid, sub=1, jitter=0.12, seed=seed + 95 + sd, mi=1)  # the elbow's knot
        tube(bm, [mid, mid + Vector((sd * 0.25, -0.05, 0.4)) * H], [0.04 * H, 0.02 * H], sides=4, mi=0)
        q = s0.lerp(mid, 0.55)
        tube(bm, [q, q + Vector((sd * 0.06, 0.02, -0.16)) * H], [0.04 * H, 0.03 * H], sides=4, mi=1)  # a broken stub
        ico(bm, 0.21 * H, s0 + Vector((sd * 0.02, 0, 0)) * H, sub=1, jitter=0.14, seed=seed + 97 + sd, squash=0.85, mi=2)  # the socket
        if D["mitts"]:
            ico(bm, 0.2 * H, s1 + Vector((sd * 0.12, 0, 0.02)) * H, sub=2, squash=0.8, mi=3)
            ico(bm, 0.09 * H, s1 + Vector((sd * 0.05, -0.12, 0.17)) * H, sub=1, mi=3)
            ico(bm, 0.15 * H, s1 - Vector((sd * 0.07, 0, 0.03)) * H, sub=1, squash=0.9, mi=4)  # the cuff
        else:
            for a in (-0.5, 0.1, 0.6):
                tube(bm, [s1, s1 + Vector((sd * math.cos(a) * 0.32, -0.05, math.sin(a) * 0.32 + 0.1)) * H], [0.03 * H, 0.012 * H], sides=4, mi=0)
        mm = [bark, barkd, snow] + ([mat("Mitten", D["mitts"], rough=0.95), mat("Wool", (246, 246, 246), rough=0.95)] if D["mitts"] else [])
        P[nm] = (make(f"{name}_{nm}", fix(bm), mm, col), P["mid"][1] + Vector((sd * mr * 0.86, 0, 0.32 * H)))
    # the mound at the foot: a drift, a few kicked clumps, a few twigs
    bm = bmesh.new()
    ico(bm, 2.1 * H, (0, 0, 0), sub=3, jitter=0.06, seed=seed + 90, squash=0.16, flat=0.0)
    for k in range(4):
        a = rng.uniform(0, TAU)
        ico(bm, rng.uniform(0.2, 0.32) * H, (math.cos(a) * 1.75 * H, math.sin(a) * 1.75 * H, 0.06 * H), sub=1, jitter=0.2, seed=seed + 92 + k, squash=0.7, flat=0.0)
    for k in range(3):
        a = rng.uniform(0, TAU)
        p0 = Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.12)) * H
        tube(bm, [p0, p0 + Vector((math.cos(a + 1.4) * 0.5, math.sin(a + 1.4) * 0.5, 0.02)) * H], [0.03 * H, 0.015 * H], sides=4, mi=1)
    P["mound"] = (make(f"{name}_Mound", bm, [snow, bark], col), Vector((0, 0, 0)))
    return P


def tris_of(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    world = bpy.data.worlds.new("AP")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = lin((176, 190, 212))
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    sc.world = world
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 2.3
    sun.data.angle = math.radians(6)
    sun.rotation_euler = Vector((-0.5, -0.75, 0.9)).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.taa_render_samples = 48
    except AttributeError:
        pass
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    stats = {}
    for tag, fn in (("before", build), ("after", build_v2)):
        col = coll("AP_Snowmen")
        stage("AP_Stage", Vector((0, 0, 0)), 26.0, col)
        for k, d in enumerate("ABC"):
            P = fn(d, f"SM_{d}", col, seed=11 + k)
            place_standing(P, Vector(((k - 1) * 7.5, 0, 0)), 0.0)
            pieces = {nm: tris_of(o) + sum(tris_of(c) for c in o.children) for nm, (o, _loc) in P.items()}
            stats[f"{d}_{tag}"] = {"total": sum(pieces.values()), "pieces": pieces}
        cams = [("snowmen", camera("AP_Group", (0, -27, 5.0), (0, 0, 3.0), 38, col), (1800, 900))]
        for k, d in enumerate("ABC"):
            cams.append((d, camera(f"AP_{d}", ((k - 1) * 7.5 + 2.2, -11.0, 4.8), ((k - 1) * 7.5, 0, 3.55), 66, col), (800, 1000)))
        for nm, cam, res in cams:
            sc.camera = cam
            sc.render.resolution_x, sc.render.resolution_y = res
            sc.render.filepath = os.path.join(OUT, f"{nm}_{tag}.png")
            bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"snowmen_{tag}.blend"))
    json.dump(stats, open(os.path.join(OUT, "snowmen_stats.json"), "w", encoding="utf-8"), indent=1)
    print("AP SNOWMEN DONE", {k: v["total"] for k, v in stats.items()}, flush=True)


main()
