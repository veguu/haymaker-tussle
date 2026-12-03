"""Arena art pass, piece 3 (HANDOFF "artpass-3", 2026-11-30): MAP 1's RIM AND UNDERSIDE, BEFORE AND AFTER (working copy).

    blender -b --factory-startup -P ap_rim.py -- <out folder> --near [--after A|B] [--shape]

Runs meadow.py up to its build line. BEFORE = the rim that is IN THE GAME: the Lip, Soil and Crag of meadow_r5's export
(what was uploaded), the Core of meadow_r6 (the pond's pit). AFTER = the brief's section 5, "follow the Meadow lip
round its full circumference and look up from recovery height":
  - THE TURF (Lip): the roll at the floor's edge is NOT touched (the same chamfer, the same line, 0.45 past the
    collider at most). Below it the hem is no longer one even wave: short stretches and hanging tongues of turf, their
    tips tucked in a little, so the sod reads as rolled over the edge. Never shorter than today's shortest (2.6), never
    longer than today's longest (5.0): every vine and lip flower of the life sits where it sat.
  - THE SOIL: a slim band between the turf's hem and the rock's top (0 to about 3 studs shows), one continuous painted
    face (dark humus under the turf, warmer below, a few pale stones), not a course of brown blocks. It runs deep only
    in the CRACKS.
  - THE ROCK, first ring: large slabs that interlock (keystones: one wider at its top, the next at its foot), each a
    few broad planes (a face, two returns, an undercut), their tops stepped. 12 CRACKS, exactly where the life's 12
    hanging roots are (life.json), so each existing root now hangs out of a soil-filled crack between two slabs and
    nothing of the life moves.
  - THE HANGING ROCK below: fewer, larger pieces of three kinds (fang, block, wedge), sized by broad lobes round the
    island so the underside has big teeth and saddles instead of an even fringe of lumps. Every vertex stays inside
    the OLD rock's own silhouette (rim_hull.json, measured from the before) and above its lowest point: no new ledge.
  - PAINT: the suite's painter (art_paint.py) + the edge light the rim already had: rock warm and pale at the top going
    cool and deep below, a damp soil stain under the band, turf with blade streaks darker toward the hem.
Kept exactly: the floor, its outline and FLOOR_OUT, the lip's roll, the collider, the Core, every mesh name
(Lip_Grass, Soil_Earth, Core_Stone, Crag_Rock_1, Crag_Rock_2, Crag_Deep).
--shape = no bake, a quick solid render (shape checks).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
_A = sys.argv[sys.argv.index("--") + 1 :]
AFTER = _A[_A.index("--after") + 1] if "--after" in _A else None
SHAPE = "--shape" in _A
AP_PATH = os.path.join(SUITE, "meadow.py")
AP_SRC = open(AP_PATH, encoding="utf-8").read().replace("\r\n", "\n")
AP_SRC = AP_SRC[: AP_SRC.rindex("\nBUILDERS = ")]
# THE RECORD OF THE COMPARISON, NOT A LIVING TOOL: it compared the rim BEFORE meadow.py took the owner's pick (B, the
# same day). meadow.py now builds that rim itself (its RIM block), so this script only runs against the generator as
# it was:  git show 6d75ea6:design/maps/suite/meadow.py > meadow.py  (in a scratch copy of the suite).
assert "RIM_ROOTS" not in AP_SRC, "ap_rim.py compared the rim before meadow.py took pick B: run it against git 6d75ea6's meadow.py"
__file__ = AP_PATH
exec(compile(AP_SRC, AP_PATH, "exec"))  # noqa: S102
__file__ = os.path.join(HERE, "ap_rim.py")

assert A == B == RADIUS, "the rim's plan is written for Map 1's circle"
Z = Vector((0.0, 0.0, 1.0))
SUITE_OUT = os.path.join(MAPS, "out", "suite")
LIFE = json.load(open(os.path.join(SUITE_OUT, "meadow_life_game", "life.json"), encoding="utf-8"))
# the life's 12 hanging roots, as arc lengths round the circle (oval(t): x = A cos t, z = B sin t)
ROOT_S = sorted((math.atan2(r["top"][2], r["top"][0]) % math.tau) * RADIUS for r in LIFE["rim"] if r.get("root"))
HULL_PATH = os.path.join(SUITE_OUT, "artpass3", "rim_hull.json")
HULL = json.load(open(HULL_PATH, encoding="utf-8")) if os.path.exists(HULL_PATH) else None


def sdist(s, c):
    """Signed distance along the rim from c to s (it wraps)."""
    return (s - c + PERIM / 2) % PERIM - PERIM / 2


def near_crack(s):
    return min(abs(sdist(s, c)) for c in ROOT_S)


def frame(s, inset=0.0):
    """At arc length s: the point on the circle moved `inset` inward (Blender, z = 0), the tangent (toward
    growing s) and the outward normal."""
    x, z, nx, nz = oval(t_at(s), inset)
    return Vector((x, -z, 0.0)), Vector((-nz, -nx, 0.0)), Vector((nx, -nz, 0.0))


def cut(bm, co, no):
    """Keeps what is behind the plane (the side its normal points away from) and closes the cut."""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=Vector(no).normalized(), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)


def solid(centre, T, O, size):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    rot = Matrix((T, O, Z)).transposed().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(centre) @ rot @ Matrix.Diagonal((*size, 1.0)), verts=bm.verts[:])
    return bm


def hull_r(z):
    """The old rock's silhouette: the furthest any of it reached at or below this height."""
    if HULL is None:
        return RADIUS + LIP_REACH
    i = int((z - HULL["z0"]) / HULL["step"])
    return HULL["r"][max(0, min(len(HULL["r"]) - 1, i))]


def keep_in(bm, O):
    """Pulls a rock in until every vertex is inside the old silhouette (and no further out than the soil's face):
    each step moves it along the worst vertex's own radius; a rock too broad for its place is narrowed."""
    def worst():
        return max(((math.hypot(v.co.x, v.co.y) - min(hull_r(v.co.z), RADIUS + LIP_REACH), v) for v in bm.verts), key=lambda t: t[0])

    if HULL is not None:
        low = min(v.co.z for v in bm.verts)
        if low < HULL["zmin"]:
            bmesh.ops.translate(bm, vec=Z * (HULL["zmin"] - low + 0.02), verts=bm.verts[:])
    for step in range(40):
        over, v = worst()
        if over <= 0.0:
            return
        if step % 8 == 7:  # still out after several pulls: narrow it about its own middle
            mid = sum((u.co for u in bm.verts), Vector()) / len(bm.verts)
            bmesh.ops.scale(bm, vec=(0.9, 0.9, 1.0), space=Matrix.Translation(-mid), verts=bm.verts[:])
            continue
        out = Vector((v.co.x, v.co.y, 0.0)).normalized()
        bmesh.ops.translate(bm, vec=-out * (over + 0.03), verts=bm.verts[:])
    raise RuntimeError("a rock would not fit inside the old silhouette")


def finish(bm, drop=()):
    """Merges near-flat faces into broad planes; `drop` = directions whose faces are never seen (deleted)."""
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts[:], edges=bm.edges[:])
    if drop:
        gone = [f for f in bm.faces if any(f.normal.dot(d) > 0.96 for d in drop)]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return bm


# --- THE PLAN OF THE FIRST RING: cracks at the roots, slabs between them ----------------------------------------------
def rim_plan():
    rng = random.Random(311)
    slabs = []
    sign = 1
    for i, c in enumerate(ROOT_S):
        nxt = ROOT_S[(i + 1) % len(ROOT_S)] + (PERIM if i == len(ROOT_S) - 1 else 0.0)
        span = nxt - c
        n = max(2, round(span / rng.uniform(27.0, 33.0)))
        marks = [c] + [c + span * (k + rng.uniform(-0.16, 0.16)) / n for k in range(1, n)] + [nxt]
        joints = []
        for k, m in enumerate(marks):
            if k in (0, n):  # a crack: a V, its sides leaning apart toward the top
                joints.append(dict(s=m, crack=True, hw=rng.uniform(1.5, 2.0), deep=rng.uniform(12.0, 18.0), lean=rng.uniform(-0.1, 0.1)))
            else:
                sign = -sign
                joints.append(dict(s=m, crack=False, k=sign * math.tan(math.radians(rng.uniform(7.0, 16.0))), tw=rng.uniform(-0.14, 0.14)))
        if i > 0:
            joints[0] = slabs[-1]["j1"]  # the crack the last span ended at
        for k in range(n):
            slabs.append(dict(j0=joints[k], j1=joints[k + 1], top=-rng.uniform(4.5, 5.7), inset=rng.choice((0.0, 0.0, 0.5, 1.1, 1.8))))
    slabs[-1]["j1"] = slabs[0]["j0"]
    return slabs


SLABS = rim_plan() if AFTER else []


def rock_top(s):
    """The first ring's top under arc length s (the lower of two slabs at a joint, so the soil covers both)."""
    best = -4.5
    for sl in SLABS:
        a = sl["j0"]["s"]
        w, u = (sl["j1"]["s"] - a) % PERIM, (s - a) % PERIM
        if u <= w + 1.2 or u >= PERIM - 1.2:
            best = min(best, sl["top"])
    return best


def lobe(s):
    """Broad variation round the island (0 to 1): where the hanging rock is big and low, where it is slight."""
    t = s / PERIM * math.tau
    return max(0.0, min(1.0, 0.5 + 0.34 * math.sin(3 * t + 0.7) + 0.22 * math.sin(5 * t + 2.9) + 0.1 * math.sin(11 * t + 1.3)))


# --- THE TURF AND THE SOIL --------------------------------------------------------------------------------------------
UV_ROWS = 16


def _strip(rows_at, stations):
    """A band round the rim: rows_at(i) -> [(inset, height), ...] at stations[i]; quads between neighbours, facing out."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    loops, profs = [], []
    for i, s in enumerate(stations):
        t = t_at(s)
        profs.append(rows_at(i))
        loops.append([bm.verts.new(W(*oval(t, w)[:2], h)) for w, h in profs[-1]])
    n = len(loops)
    # ITS OWN TEXTURE LAYOUT: the band is 1,131 studs long and a few tall, and the baker's automatic unwrap gave it
    # about a pixel a stud (paint on it came out as blurred blocks). Cut into UV_ROWS lengths laid one over another:
    # about 14 px a stud along and 9 across, in the same 1024 px image.
    steps = [max(0.5, math.dist(p, q)) for p, q in zip(profs[0], profs[0][1:])]
    vs = [sum(steps[:r]) / sum(steps) for r in range(len(steps) + 1)]
    per = -(-n // UV_ROWS)
    for i in range(n):
        j = (i + 1) % n
        row = i // per
        i0, i1 = row * per, min(n, row * per + per)
        s0 = stations[i0]
        s1 = stations[i1 % n] + (PERIM if i1 == n else 0.0)
        sj = stations[j] + (PERIM if j == 0 else 0.0)
        u0, u1 = 0.004 + 0.992 * (stations[i] - s0) / (s1 - s0), 0.004 + 0.992 * (sj - s0) / (s1 - s0)
        vb, vh = (row + 0.06) / UV_ROWS, 0.88 / UV_ROWS
        for r in range(len(loops[i]) - 1):
            f = bm.faces.new((loops[i][r], loops[j][r], loops[j][r + 1], loops[i][r + 1]))
            for lp, (u, v) in zip(f.loops, ((u0, vs[r]), (u1, vs[r]), (u1, vs[r + 1]), (u0, vs[r + 1]))):
                lp[uvl].uv = (u, vb + vh * v)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    # the hanging face must look outward: flip the whole band if the first one does not
    f = bm.faces[1] if len(bm.faces) > 1 else bm.faces[0]
    mid = f.calc_center_median()
    if f.normal.dot(Vector((mid.x, mid.y, 0.0))) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm


def rim_lip_soil():
    rng = random.Random(19)
    # the hem: (arc length, how far it hangs below the floor, how far its tip tucks in)
    knots = []
    s = 0.0
    while s < PERIM - 3.0:
        room = PERIM - s
        if rng.random() < 0.45 and near_crack(s) > 9.0 and near_crack(s + 8.0) > 5.0 and room > 18.0:
            # a tongue of turf: a rounded drape, fuller on one side
            wd, dep = rng.uniform(6.0, 11.0), rng.uniform(3.9, 4.95)
            shape = [(0.0, 0.0), (0.16, 0.55), (0.36, 0.9), (0.55, 1.0), (0.76, 0.78), (0.92, 0.3)]
            if rng.random() < 0.5:
                shape = shape[:1] + [(1.0 - u, v) for u, v in reversed(shape[1:])]  # the same drape, fuller on its other side
            for u, v in shape:
                knots.append((s + wd * u, 2.7 + (dep - 2.7) * v, 0.26 * v))
            s += wd
        else:
            knots.append((s, 2.62 + 0.4 * (0.5 + 0.5 * math.sin(s / 6.3 + 0.8)) + rng.uniform(0.0, 0.1), rng.uniform(0.0, 0.1)))
            s += rng.uniform(4.0, 7.0)
    assert all(b[0] - a[0] > 0.3 for a, b in zip(knots, knots[1:])), "the hem's points must run one way round the rim"
    DATA["rim"] = {"hem": [round(min(k[1] for k in knots), 3), round(max(k[1] for k in knots), 3)], "cracks": [round(c, 2) for c in ROOT_S]}

    def lip_rows(i):
        _s, dep, tuck = knots[i]
        # the first three rows ARE today's roll: 0.3 under the floor, the floor's edge, the 0.35 chamfer
        return [(0.19, -0.02), (-FLOOR_OUT, -0.02), (-0.45, -0.37), (-0.45, -2.3), (-0.45 + tuck, -dep), (0.2, -dep + 0.1)]

    add("Lip", "Grass", "leaf_lip", _strip(lip_rows, [k[0] for k in knots]))

    # the soil: a face just behind the lip's, its foot on the rock's top; deep only in the cracks
    marks = set()
    s = 0.0
    while s < PERIM:
        marks.add(round(s, 2))
        s += 2.6
    for sl in SLABS:
        for j in (sl["j0"],):
            if j["crack"]:
                marks.update(round((j["s"] + d) % PERIM, 2) for d in (-2.6, -1.5, -0.6, 0.0, 0.6, 1.5, 2.6))
            else:
                marks.update(round((j["s"] + d) % PERIM, 2) for d in (-1.2, 1.2))
    marks = sorted(marks)
    marks = [m for i, m in enumerate(marks) if i == 0 or m - marks[i - 1] > 0.5]
    jit = [(rng.uniform(0.02, 0.18), rng.uniform(-0.06, 0.18)) for _ in marks]

    def soil_rows(i):
        s_ = marks[i]
        d = near_crack(s_)
        foot = rock_top(s_) - 0.6
        face, mid = jit[i]
        if d < 2.7:  # the crack: soil runs down between the slabs, its face a little forward so the root sits in it
            k = 1.0 - d / 2.7
            foot = min(foot, -6.9 - 3.6 * k * k * (3 - 2 * k))
            face, mid = 0.0, -0.05
        return [(face, -0.6), (mid, -3.1), (face + 0.04, foot), (6.0, foot)]

    add("Soil", "Earth", "stone_soil", _strip(soil_rows, marks))


# --- THE ROCK ---------------------------------------------------------------------------------------------------------
def slab(rng, sl):
    j0, j1 = sl["j0"], sl["j1"]
    s0 = j0["s"]
    w = sdist(j1["s"], s0) % PERIM
    sc = s0 + w / 2
    big = lobe(sc)
    h, d = rng.uniform(30.0, 40.0) + 14.0 * big, rng.uniform(15.0, 21.0)
    P0, T, O = frame(sc, sl["inset"])
    P0 = P0 + Z * sl["top"]
    bm = solid(P0 - O * (d / 2) - Z * (h / 2), T, O, (w + 40.0, d + 24.0, h + 30.0))
    cut(bm, P0, Z)
    cut(bm, P0 - O * d, -O)
    lean, yaw = math.radians(rng.uniform(4.0, 11.0)), math.radians(rng.uniform(-5.0, 5.0))
    cut(bm, P0, (O * math.cos(yaw) + T * math.sin(yaw)) * math.cos(lean) - Z * math.sin(lean))  # the face: recedes going down
    for side in (-1, 1):  # the two returns that carry the face back to its joints
        f, c, l2 = rng.uniform(0.16, 0.32), math.radians(rng.uniform(12.0, 24.0)), math.radians(rng.uniform(2.0, 14.0))
        cut(bm, P0 + T * (side * w * f), (O * math.cos(c) + T * (side * math.sin(c))) * math.cos(l2) - Z * math.sin(l2))
    q = math.radians(rng.uniform(26.0, 44.0))  # the undercut: one broad plane across the lower half
    cut(bm, P0 - Z * (h * rng.uniform(0.38, 0.6)), O * math.cos(q) - Z * math.sin(q) + T * rng.uniform(-0.25, 0.25))
    for j, side in ((j0, -1), (j1, 1)):
        Pj = frame(j["s"])[0] + Z * sl["top"]
        if j["crack"]:
            k = math.tan(j["lean"]) - side * j["hw"] / j["deep"]  # each side leans toward the crack's middle going down
            cut(bm, Pj + T * (-side * j["hw"]), T * side - Z * (side * k) + O * (side * 0.06))
        else:
            cut(bm, Pj + T * (side * 0.35), T * side - Z * (side * j["k"]) + O * (side * j["tw"]))
    if rng.random() < 0.6:  # one more broad plane off an upper corner, so no two slabs share an outline
        side = rng.choice((-1, 1))
        cut(bm, P0 + T * (side * w * rng.uniform(0.2, 0.4)) - Z * (h * rng.uniform(0.12, 0.3)),
            (O * 0.75 + T * (side * 0.5)) * math.cos(0.5) + Z * math.sin(0.5) * -1.0)
    cut(bm, P0 - Z * h - O * (d * 0.3), -Z + T * rng.uniform(-0.3, 0.3) + O * rng.uniform(0.2, 0.55))
    keep_in(bm, O)
    return finish(bm, drop=(Z, -O))


def shard(rng, C0, T, O, w, d, h, kind):
    """A hanging rock: its top at C0, about w along the rim and d across, h tall; every side leans in going down."""
    bm = solid(C0 - Z * (h / 2), T, O, (w * 1.7, d * 1.7, h * 1.3 + 8.0))
    cut(bm, C0, Z + T * rng.uniform(-0.12, 0.12) + O * rng.uniform(-0.12, 0.12))
    n = rng.choice((5, 5, 6, 7))
    phi0 = rng.uniform(0.0, math.tau)
    lo, hi = {"fang": (8.0, 17.0), "block": (5.0, 13.0), "wedge": (6.0, 15.0)}[kind]
    for i in range(n):
        phi = phi0 + (i + rng.uniform(-0.25, 0.25)) / n * math.tau
        dv = T * math.cos(phi) + O * math.sin(phi)
        rad = rng.uniform(0.82, 1.0) / math.hypot(math.cos(phi) / (w / 2), math.sin(phi) / (d / 2))
        tau = math.radians(rng.uniform(lo, hi) * (1.3 if kind == "wedge" and abs(math.sin(phi)) > 0.7 else 1.0))
        cut(bm, C0 + dv * rad, dv * math.cos(tau) - Z * math.sin(tau))
    slant = {"fang": 0.7, "block": 0.3, "wedge": 0.5}[kind]
    cut(bm, C0 - Z * (h * rng.uniform(0.78, 0.95)), -Z + T * rng.uniform(-slant, slant) + O * rng.uniform(-0.1, slant))
    for _ in range(rng.randint(2, 4)):  # broad facets across its corners, high and low: no two rocks one outline
        phi = rng.uniform(0.0, math.tau)
        dv = T * math.cos(phi) + O * math.sin(phi)
        rad = 1.0 / math.hypot(math.cos(phi) / (w / 2), math.sin(phi) / (d / 2))
        dip = rng.uniform(-0.35, 0.95)
        cut(bm, C0 + dv * (rad * rng.uniform(0.5, 0.8)) - Z * (h * rng.uniform(0.2, 0.75)), dv - Z * dip)
    keep_in(bm, O)
    return finish(bm)


def rim_rocks():
    rng = random.Random(53)
    for sl in SLABS:
        add("Crag", "Rock", "stone_rock", slab(rng, sl))
    # the first ring keeps a mesh (and so a whole texture) to itself: it is the rock a fighter sees at arm's length
    BAGS[("Crag", "Rock", "stone_rock", "Map", "")].append([bmesh.new(), 0])
    if AFTER == "B":  # option B: below the slabs, the boulders that are there today (crag_old_lower)
        return
    for inset, top, (w, d, h), key, count in (
        (15.0, -20.0, (48.0, 40.0, 70.0), "stone_rock", 26),
        (33.0, -44.0, (58.0, 46.0, 84.0), "stone_rock", 18),
        (57.0, -78.0, (70.0, 56.0, 80.0), "stone_deep", 12),
    ):
        for k in range(count):
            s = (k + rng.uniform(-0.3, 0.3)) / count * PERIM
            big = lobe(s)
            kind = "fang" if big > 0.6 and rng.random() < 0.6 else rng.choice(("block", "block", "wedge", "wedge", "fang"))
            scale = rng.uniform(0.85, 1.15)
            ww, dd, hh = w * scale, d * scale, h * (0.5 + 0.8 * big) * rng.uniform(0.85, 1.15)
            if kind == "fang":
                ww, dd, hh = ww * 0.82, dd * 0.85, hh * 1.2
            elif kind == "wedge":
                ww, dd = ww * 1.2, dd * 0.88
            P0, T, O = frame(s, inset + rng.uniform(-3.0, 6.0))
            yaw = Matrix.Rotation(rng.uniform(-0.5, 0.5), 3, "Z")
            add("Crag", key.split("_")[1].capitalize(), key, shard(rng, P0 + Z * (top + rng.uniform(-5.0, 5.0)), yaw @ T, yaw @ O, ww, dd, hh, kind))
            if rng.random() < 0.4:  # a lesser stone wedged beside it: three sizes of rock, not one
                P1, T1, O1 = frame(s + ww * rng.uniform(0.35, 0.6), inset + rng.uniform(-2.0, 8.0))
                add("Crag", key.split("_")[1].capitalize(), key,
                    shard(rng, P1 + Z * (top - hh * rng.uniform(0.15, 0.5)), T1, O1, ww * rng.uniform(0.42, 0.58), dd * rng.uniform(0.42, 0.58), hh * rng.uniform(0.35, 0.5), "block"))
    # the keel: the same five places as before, as one big fang with four lesser ones round it
    for x, z, top, (w, d, h), key, kind in (
        (0, 0, -84, (92, 82, 80), "stone_rock", "block"),
        (-48, 22, -82, (66, 60, 58), "stone_rock", "wedge"),
        (52, -20, -80, (64, 58, 56), "stone_deep", "fang"),
        (0, 0, -142, (56, 50, 72), "stone_deep", "fang"),
        (-20, -10, -138, (54, 50, 48), "stone_deep", "wedge"),
    ):
        O = Vector((x, -z, 0.0)).normalized() if (x or z) else Vector((0.0, 1.0, 0.0))
        T = Vector((-O.y, O.x, 0.0))
        add("Crag", key.split("_")[1].capitalize(), key, shard(rng, Vector(W(x, z, top)), T, O, w, d, h, kind))


def _fn_tail(name, marker):
    a = AP_SRC.index(f"\ndef {name}():")
    fn = AP_SRC[a : AP_SRC.index("\n\n\n", a)]
    return fn[fn.index(marker) :]


# the hidden Core is the generator's own, word for word (the fill under the floor with the pond's pit; the fill under the rock)
exec("def edge_v2():\n    rim_lip_soil()\n" + _fn_tail("edge", "    # hidden fill so no joint shows sky"), globals())  # noqa: S102
def _crag_lower_source():
    """crag() as it is, its first ring's rocks drawn (so every later rock is the one it was) but not kept."""
    a = AP_SRC.index("\ndef crag():")
    fn = AP_SRC[a : AP_SRC.index("\n\n\n", a)]
    line = '        add("Crag", key.split("_")[1].capitalize(), key, c, m)\n'
    assert fn.count(line) == 1, "meadow.py crag() changed"
    return fn.replace(line, "        if top is not None:\n            c.free()\n            return\n" + line).replace("def crag():", "def crag_old_lower():")


if AFTER == "B":  # A = the whole hang rebuilt; B = only the rim's own ring, today's boulders below it
    exec(_crag_lower_source(), globals())  # noqa: S102
    exec("def crag_v2():\n    rim_rocks()\n    crag_old_lower()\n", globals())  # noqa: S102
else:
    exec("def crag_v2():\n    rim_rocks()\n" + _fn_tail("crag", "    core = bmesh.new()\n    n = 64"), globals())  # noqa: S102


# --- THE PAINT (art_paint.py's DETAILS; the rim's own edge light still runs after it) ---------------------------------
def _band_base(c, seed):
    """A band's colour from its base alone: the shared painter's tone per facet would paint every triangle of the
    band its own shade (seen as dark triangles once the band's texture was sharp)."""
    x, y, z = c["x"], c["y"], c["z"]
    col = c["base"] * (1.0 + 0.14 * (P.fbm3(x * 0.11, y * 0.11, z * 0.3, seed, 2) - 0.5))[..., None]
    return P.mix(col, c["dark"], 0.5 * np.clip(-c["N"][..., 2], 0.0, 1.0))  # its underside


def _lip_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    down = np.clip((-z - 0.4) / 4.4, 0.0, 1.0)
    blades = P.fbm3(x * 2.4, y * 2.4, z * 0.14, 7, 2)  # stretched down the face: blades of grass
    col = P.mix(_band_base(c, 5), c["light"], 0.55 * (1.0 - down) ** 2)  # the sunlit roll
    col = P.mix(col, c["dark"], 0.42 * down * (0.5 + 0.9 * P.smoothstep(0.44, 0.6, blades)))  # darker toward the hem
    return P.mix(col, c["light"], 0.3 * P.smoothstep(0.58, 0.72, blades) * (1.0 - 0.6 * down))


def _soil_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    humus = P.smoothstep(-5.4, -3.0, z)
    col = P.mix(_band_base(c, 9), c["dark"], 0.55 * humus)  # dark and cool under the turf, warm below
    wob = 0.5 * (P.fbm3(x * 0.16, y * 0.16, 0.0, 12, 2) - 0.5)
    seam = np.exp(-(((z + 4.75 - wob) / 0.16) ** 2))  # one pale line of subsoil, wandering a little
    col = P.mix(col, c["light"], 0.4 * seam)
    return P.mix(col, c["light"], 0.2 * (1.0 - humus) * P.fbm3(x * 0.2, y * 0.2, z * 0.5, 12, 2))


def _rock_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    deep = 1.0 - P.smoothstep(-120.0, -18.0, z)
    col = P.mix(c["col"], P.fill(z.shape, PAL["stone_deep"][2]), 0.42 * deep)  # cooler and deeper the lower it hangs
    stain = P.smoothstep(-12.5, -4.5, z) * (0.35 + 0.65 * P.fbm3(x * 0.3, y * 0.3, z * 0.05, 44, 2))
    return P.mix(col, P.fill(z.shape, PAL["stone_soil"][0]), 0.5 * stain)  # damp soil washed down from the band


def _deep_paint(c):
    low = 1.0 - P.smoothstep(-210.0, -90.0, c["z"])
    return P.mix(c["col"], c["dark"], 0.3 * low)


if AFTER:
    DETAILS.append(("_Lip_", _lip_paint))
    DETAILS.append((f"Map_{NAME}_Soil_", _soil_paint))
    DETAILS.append(("_Crag_Rock", _rock_paint))
    DETAILS.append(("_Crag_Deep", _deep_paint))
    KEEP_UV.extend(("_Lip_", f"Map_{NAME}_Soil_"))  # the two bands bring their own layout (_strip)
    _plain_bake = _shared_bake
    _shared_bake = lambda obj, px: (bake_paint_art if art_wants(obj) else _plain_bake)(obj, px)  # noqa: E731


# --- the review scene -------------------------------------------------------------------------------------------------
RIM_PARTS = ("_Lip_", f"Map_{NAME}_Soil_", "_Crag_", "_Core_")


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def import_before():
    col = preview_collection()
    out = []
    for build, parts in (("meadow_r5", ("_Lip_", f"Map_{NAME}_Soil_", "_Crag_")), ("meadow_r6", ("_Core_",))):
        for o in _import_glb(os.path.join(SUITE_OUT, build, "export", "meadow_1.glb"), col):
            if o.type == "MESH" and any(k in o.name for k in parts):
                out.append(o)
            else:
                bpy.data.objects.remove(o, do_unlink=True)
    return out


def write_hull(objs):
    step, z0 = 2.0, -230.0
    r = [0.0] * int(-z0 / step + 2)
    zmin = 0.0
    for o in objs:
        if "_Crag_" not in o.name:
            continue
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            i = int((p.z - z0) / step)
            r[i] = max(r[i], math.hypot(p.x, p.y))
            zmin = min(zmin, p.z)
    for i in range(1, len(r)):  # at or below: the silhouette never narrows going up
        r[i] = max(r[i], r[i - 1])
    os.makedirs(os.path.dirname(HULL_PATH), exist_ok=True)
    json.dump({"z0": z0, "step": step, "r": [round(x, 3) for x in r], "zmin": round(zmin, 3)}, open(HULL_PATH, "w", encoding="utf-8"))
    print("HULL", "zmin", round(zmin, 2), [(round(z0 + i * step), round(r[i], 1)) for i in range(0, len(r), 10)], flush=True)


def add_rim_life():
    """The game's own rim life (roots, vines) from its export, where life.json puts it: for the pictures only."""
    col = preview_collection()
    new = _import_glb(os.path.join(SUITE_OUT, "meadow_life_game", "meadow_life.glb"), col)
    bpy.context.view_layer.update()
    by = {o.name.split(".")[0]: o for o in new if o.type == "MESH"}
    for i, e in enumerate(LIFE["rim"]):
        src = by.get(e["template"])
        if src is None:
            continue
        pv = LIFE["templates"][e["template"]]["pivot"]
        o = bpy.data.objects.new(f"PreviewRim_{i:02d}", src.data)
        col.objects.link(o)
        o.matrix_world = Matrix.Translation(W(e["top"][0], e["top"][2], e["top"][1])) @ Matrix.Rotation(e.get("yaw", 0.0), 4, "Z") @ Matrix.Translation(-W(pv[0], pv[2], pv[1])) @ src.matrix_world
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)


def main():
    C.reset()
    C.sky_and_sun(225, 38)
    os.makedirs(TEX, exist_ok=True)
    surface()
    if AFTER:
        edge_v2()  # noqa: F821
        crag_v2()  # noqa: F821
    pond()
    floor_flowers()
    flush(NAME)
    for part, rgb in (("Grass", GRASS), ("Dirt", DIRT), ("PondShore", POND_SAND), ("PondBed", POND_WET)):
        obj = bpy.data.objects[f"Map_{NAME}_Floor_{part}"]
        obj.data.materials.clear()
        obj.data.materials.append(_stud_material(obj.name + "_Studs", rgb))
    tag = "after" + AFTER if AFTER else "before"
    if AFTER:
        rim = [o for _, _, o in REGISTRY if any(k in o.name for k in RIM_PARTS)]
    else:
        rim = import_before()
        bpy.context.view_layer.update()
        write_hull(rim)
    stats = {o.name: tris(o) for o in sorted(rim, key=lambda o: o.name)}
    stats["total"] = sum(stats.values())
    if AFTER and HULL:
        worst, low, high = -1e9, 0.0, -1e9
        for o in rim:
            if "_Crag_" in o.name:
                for v in o.data.vertices:
                    p = o.matrix_world @ v.co
                    worst = max(worst, math.hypot(p.x, p.y) - hull_r(p.z))
                    low, high = min(low, p.z), max(high, p.z)
        stats["hull"] = {"furthest past the old silhouette": round(worst, 3), "lowest": round(low, 2), "old lowest": HULL["zmin"], "highest": round(high, 2)}
        assert worst <= 0.01 and low >= HULL["zmin"] - 0.01 and high <= -4.0, stats["hull"]
    json.dump(stats, open(os.path.join(OUT, f"rim_{tag}_stats.json"), "w", encoding="utf-8"), indent=1)
    print("RIM", tag, stats, flush=True)

    import addon_utils

    addon_utils.enable("cycles", default_set=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    if AFTER:
        if SHAPE:
            for _, key, o in REGISTRY:
                if o in rim and not o.data.materials:
                    o.data.materials.append(C.flat_material(f"{o.name}_Flat", tuple(float(c) for c in PAL[key][0]), 0.95))
        else:
            scene.render.bake.target = "IMAGE_TEXTURES"
            if scene.world:
                scene.world.light_settings.distance = 3.0
            for o in rim:
                bake_paint_lit_edges(o, 1024)
                print("PAINTED", o.name, flush=True)
    add_rim_life()
    R = RADIUS
    # the crack on the sunlit south-west (the root at 144.5 degrees): a fighter at the edge over it
    CP, CT, CO = frame(math.radians(144.5) * R)
    fp = CP - CO * 2.6 - CT * 7.0
    _fighter(fp.x, fp.y, (52, 96, 214), math.atan2(CO.y, CO.x) + 1.2)
    _fighter(-(R - 2.4), 9.0, (238, 96, 92), 1.9)  # at the west edge, over the recovery camera
    _fighter(R - 22.0, 36.0, (34, 34, 44), 0.6)
    scene.cycles.samples = 16 if SHAPE else 40
    try:
        scene.cycles.use_denoising = True
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x, scene.render.resolution_y = (960, 540) if SHAPE else (1280, 720)
    views = {
        # launched off the west end, below the rim, looking back up at the lip (the suite's Recovery camera)
        "recovery": (W(-(R + 34), -16, -16), W(-(R - 8), 0, 1), 22),
        # hanging just off the east edge, looking along the rim at a rooted crack
        "close": (CP + CO * 13.0 - CT * 26.0 - Z * 3.0, CP - CO * 1.0 + CT * 9.0 - Z * 7.5, 24),
        # a fighter standing 10 studs in from the edge, looking along it: the lip's line
        "along": ((R - 10.0, -34.0, 5.5), (R - 9.0, 60.0, 0.0), 24),
        # from the lobby's viewing balcony (base.py's Lobby camera)
        "lobby": (W(-20, LOBBY_EDGE_Z + 8, LOBBY_FLOOR_Y + 6), W(0, -60, -14), 22),
        # the tour's 24 under_the_arena (the game's 70 degrees)
        "under": (W(0, 330, -70), W(0, 0, -45), None),
        # from an island's distance, level with the hang: the whole silhouette
        "side": ((-390.0, -300.0, -30.0), (0.0, 0.0, -85.0), 30),
    }
    for name, (eye, look, lens) in views.items():
        cam = C.camera(name, tuple(eye), tuple(look), lens or 28)
        if lens is None:
            cam.data.sensor_fit = "VERTICAL"
            cam.data.angle_y = math.radians(70.0)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, f"rim_{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"rim_{tag}.blend"))
    print("AP RIM DONE", tag, flush=True)


main()
