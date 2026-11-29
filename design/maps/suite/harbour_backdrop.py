"""MAP 3's ISLAND BACKDROP for the lowest graphics quality (map3s-1, 2026-11-29): Map 2's method (quarry_backdrop.py v3,
read its docstring: why, and every rule) on the harbour's painted GAME build (harbour.py --game; run it on the build's
own harbour.blend, before harbour_game.py packs the meshes, so every mesh is still one colour key).
Below quality 4 Roblox stops drawing meshes past roughly 300 to 500 studs: every island, the town and the LIGHTHOUSE
would vanish. This makes a cheap copy of them in a few meshes whose bounds reach the arena (an anchor triangle 300
studs under its centre), set just inside the real pieces so they stay hidden wherever the real ones draw.
What differs from Map 2's:
  * the island sides lofted per island are the frozen earth, the granite bands and the keel (Soil, Granite, Deep);
    rock chunks and the pines' tiers are copied as gems; snow tops and ice sheets sink 2 studs under the real ones;
  * the LIGHTHOUSE (owner's landmark) is copied band by band as 12-sided prisms (its red and white bands, the gallery,
    the lantern, the dome), never boxes, so it reads round and striped at the lowest quality;
  * left out: the arena's floor and rim (always drawn), the swing pieces (element Life: they move), the far peaks
    (Far*: 1,200-1,540 studs out, hidden on phones, hazed away), and the island snowmen (too small to read);
  * no boom: nothing in Map 3's backdrop moves; the meshes go by quarter round the arena (N, E, S, W by each island's
    centre), Map_Harbour_Backdrop_<N|E|S|W>, each under 19,000 triangles and 2,048 studs;
  * the anchor's palette cell is light B's horizon colour (222, 226, 232).

    blender -b <painted game build>/harbour.blend -P harbour_backdrop.py -- <out folder>
        -> backdrop.glb, backdrop.json (centres, sizes, triangles), backdrop_palette.png, backdrop.blend
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

RATIO = 0.05  # decimation of the big parts
MIN_SIZE = 6.0  # studs: a part's longest side must reach this
MIN_THICK = 1.0  # studs: its second-longest side must reach this (ropes and poles are left out)
HULL_SIZE = 14.0  # a small part (a block, a beam) kept as a hull must be at least this long ...
HULL_THICK = 3.0  # ... and this thick: Map 1's backdrop is 10,564 triangles, so only what reads from 500+ studs
MID = 120  # faces: a part of 17 to MID faces (a beam with collars, a crown) is a hull (a crown: a gem), never decimated
LIFT = 1.12  # the painted average carries the bake's shade; lifted a little (linear) to read like the sunlit paint
SLAB = 2.0  # studs: a small part thinner than this (a moss cushion, a slab) keeps only its upward faces (2 triangles)
SKIP_ELEMENTS = {"Floor", "Rim", "Life", "Snowman"}
LIGHTHOUSE = "Lighthouse"  # its tower is copied band by band (tower_bands below)
ANCHOR = [Vector((0.0, 0.0, -300.0)), Vector((0.1, 0.0, -300.0)), Vector((0.0, 0.1, -300.0))]
HORIZON = (222, 226, 232)  # light B's horizon colour: the anchor's cell (it sits in the sky under the arena)


def drop_for(name, key):
    """How far a copy sinks under the real surface: island tops and water most, the moss lying on them less, so at the
    lowest quality the moss still shows above the copied top and at full quality both stay under the real top."""
    t = name.split("_")
    if t[3] in ("Top", "Sheet") or key.startswith("ice_sheet"):
        return 2.0
    return 0.0


def region_of(name):
    t = name.split("_")
    return t[-2] if t[-1].isdigit() else t[-1]


def skipped(name):
    t = name.split("_")
    return len(t) < 5 or t[2] in SKIP_ELEMENTS or region_of(name).startswith("Far")


# each island's quarter round the arena from its meshes' centre (Blender x, y; north = -Roblox z = +Blender y)
_acc = {}
for _o in bpy.data.objects:
    if _o.type == "MESH" and _o.name.startswith("Map_Harbour_") and not skipped(_o.name):
        _c = sum((_o.matrix_world @ Vector(_b) for _b in _o.bound_box), Vector()) / 8
        _a = _acc.setdefault(region_of(_o.name), [0.0, 0.0, 0])
        _a[0] += _c.x
        _a[1] += _c.y
        _a[2] += 1
QUARTER = {}
for _r, (_x, _y, _n) in _acc.items():
    _ang = math.degrees(math.atan2(_x / _n, _y / _n))  # 0 = north, 90 = east
    QUARTER[_r] = "N" if -45 <= _ang < 45 else ("E" if 45 <= _ang < 135 else ("W" if -135 <= _ang < -45 else "S"))
print("QUARTERS", QUARTER, flush=True)


def to_lin(c):
    return (c / 255.0) ** 2.2


def avg_colour(ob):
    """The painted texture averaged over the mesh's faces (area-weighted, linear light), as sRGB 0-255."""
    img = None
    for m in ob.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img = n.image
    if img is None:
        mat = ob.data.materials[0] if ob.data.materials else None
        if mat and mat.use_nodes:
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                c = bsdf.inputs["Base Color"].default_value
                return tuple(int(round((max(0.0, c[k]) ** (1 / 2.2)) * 255)) for k in range(3))
        return (128, 128, 128)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    if img.colorspace_settings.name.lower().startswith("srgb"):
        px = px ** 2.2  # pixels come back as stored (sRGB-encoded): average in linear light
    me = ob.data
    uvl = me.uv_layers.active.data
    tot, acc = 0.0, np.zeros(3)
    for p in me.polygons:
        uv = sum((uvl[li].uv for li in p.loop_indices), Vector((0, 0))) / p.loop_total
        x = min(w - 1, max(0, int(uv.x * w)))
        y = min(h - 1, max(0, int(uv.y * h)))
        acc += px[y, x] * p.area
        tot += p.area
    lin = acc / max(tot, 1e-9) * LIFT
    return tuple(int(round(min(1.0, v) ** (1 / 2.2) * 255)) for v in lin)


def parts_of(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for k in e.link_faces:
                    if k.index not in seen:
                        seen.add(k.index)
                        stack.append(k)
        out.append(isl)
    return out


def dims(points):
    lo = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    hi = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    return lo, hi, sorted((hi - lo)[:], reverse=True)


def hull_faces(points):
    b = bmesh.new()
    for p in points:
        b.verts.new(p)
    res = bmesh.ops.convex_hull(b, input=b.verts[:])
    for g in res.get("geom_interior", []) + res.get("geom_unused", []):
        if isinstance(g, bmesh.types.BMVert) and g.is_valid and not g.link_faces:
            b.verts.remove(g)
    bmesh.ops.triangulate(b, faces=b.faces[:])
    verts = [v.co.copy() for v in b.verts]
    idx = {v: i for i, v in enumerate(b.verts)}
    faces = [[idx[v] for v in f.verts] for f in b.faces]
    b.free()
    return verts, faces


def slab_rect(points, f, drop):
    """A flat rectangle at the slab's top, along its long axis (the xy points' principal direction), f of its size."""
    xy = np.array([(p.x, p.y) for p in points])
    c = xy.mean(0)
    w, v = np.linalg.eigh(np.cov((xy - c).T) + np.eye(2) * 1e-9)
    ax = v[:, np.argmax(w)]
    pe = np.array([-ax[1], ax[0]])
    u, q = (xy - c) @ ax, (xy - c) @ pe
    cu, cq = (u.max() + u.min()) / 2, (q.max() + q.min()) / 2
    hu, hq = (u.max() - u.min()) / 2 * f, (q.max() - q.min()) / 2 * f
    z = max(p.z for p in points) - drop
    corners = [c + ax * (cu + su * hu) + pe * (cq + sq * hq) for su, sq in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    verts = [Vector((x, y, z)) for x, y in corners]
    return verts, ([[0, 1, 2], [0, 2, 3]] if np.cross(ax, pe) > 0 else [[0, 2, 1], [0, 3, 2]])


def obox(points, f):
    """An oriented box along the part's own axes (PCA of its points), f of its extents."""
    P = np.array([(p.x, p.y, p.z) for p in points])
    c = P.mean(0)
    w, v = np.linalg.eigh(np.cov((P - c).T) + np.eye(3) * 1e-9)
    q = (P - c) @ v
    mid = (q.max(0) + q.min(0)) / 2
    half = (q.max(0) - q.min(0)) / 2 * f
    verts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                local = mid + half * np.array([sx, sy, sz])
                verts.append(Vector((c + v @ local).tolist()))
    hv, hf = hull_faces(verts)
    return hv, hf


def gem(points, f=0.85):
    """Map 1's crown copy: a 12-face hexagonal bipyramid inside the part's box (f of it)."""
    lo, hi, _ = dims(points)
    c, r = (lo + hi) / 2, (hi - lo) / 2 * f
    verts = [Vector((c.x + r.x * math.cos(a), c.y + r.y * math.sin(a), c.z)) for a in (k * math.pi / 3 for k in range(6))]
    verts += [Vector((c.x, c.y, c.z + r.z)), Vector((c.x, c.y, c.z - r.z))]
    faces = [[k, (k + 1) % 6, 6] for k in range(6)] + [[(k + 1) % 6, k, 7] for k in range(6)]
    return verts, faces


def shrunk(verts, f, drop):
    c = sum(verts, Vector()) / len(verts)
    return [c + (v - c) * f - Vector((0, 0, drop)) for v in verts]


COLOURS = []


def cell_index(rgb):
    rgb = tuple(int(2 * round(v / 2)) for v in rgb)
    if rgb not in COLOURS:
        COLOURS.append(rgb)
    assert len(COLOURS) <= 256, "palette full"
    return COLOURS.index(rgb)


BMS = {}


def bm_for(name):
    if name not in BMS:
        b = bmesh.new()
        b.loops.layers.uv.new("UVMap")
        b.faces.layers.int.new("cell")
        b.faces.layers.int.new("keep")
        BMS[name] = b
    return BMS[name]


def put(dst, verts, faces, cell, keep=False):
    cl = dst.faces.layers.int["cell"]
    kl = dst.faces.layers.int["keep"]
    nv = [dst.verts.new(v) for v in verts]
    n = 0
    for f in faces:
        try:
            nf = dst.faces.new([nv[i] for i in f])
        except ValueError:
            continue
        nf[cl] = cell
        nf[kl] = 1 if keep else 0
        n += 1
    return n


def welded(ob):
    b = bmesh.new()
    b.from_mesh(ob.data)
    b.transform(ob.matrix_world)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=0.02)
    return b


stats = {"objects": 0, "hull": 0, "slab": 0, "mid": 0, "gem": 0, "decimated": 0, "dropped": 0, "loft": 0, "islands": 0, "tower": 0}
# THE LIGHTHOUSE's axis (harbour.py lighthouse_isle: DATA["lamp"], arena-local Roblox x, z -> Blender x, -z)
_lamp = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), "landmarks.json"), encoding="utf-8"))["lamp"]
AXIS = Vector((_lamp["x"], -_lamp["z"], 0.0))
TOWER_R = 40.0  # studs: the gallery's outer edge is ~29 from the axis; the plinth (34) stays a hull


def tower_part(lo, hi):
    """A piece centred on the lighthouse's axis, round it (a band, the gallery, the lantern, the dome)."""
    c = (lo + hi) / 2
    return math.hypot(c.x - AXIS.x, c.y - AXIS.y) < 3.0 and max(hi.x - lo.x, hi.y - lo.y) < 2 * TOWER_R


def frustum(points, n=12, f=0.97):
    """A closed n-sided frustum about the lighthouse's axis through the piece's bottom and top rings (f of their radius)."""
    zs = [p.z for p in points]
    z0, z1 = min(zs), max(zs)
    h = max(z1 - z0, 1e-6)
    rad = lambda p: math.hypot(p.x - AXIS.x, p.y - AXIS.y)  # noqa: E731
    r0 = max([rad(p) for p in points if p.z < z0 + 0.15 * h] or [0.0]) * f
    r1 = max([rad(p) for p in points if p.z > z1 - 0.15 * h] or [0.0]) * f
    verts = []
    for z, r in ((z0, r0), (z1, r1)):
        verts += [Vector((AXIS.x + r * math.cos(k * math.tau / n), AXIS.y + r * math.sin(k * math.tau / n), z)) for k in range(n)]
    verts += [Vector((AXIS.x, AXIS.y, z0)), Vector((AXIS.x, AXIS.y, z1))]
    faces = []
    for k in range(n):
        a, b_ = k, (k + 1) % n
        faces += [[a, b_, n + b_], [a, n + b_, n + a], [b_, a, 2 * n], [n + a, n + b_, 2 * n + 1]]
    return verts, faces
BANDS = []  # the islands' side pieces, lofted per island
# v2: the loft follows the island's core and cut courses only; its boulders (Rock) are copied one by one as gems, so the
# loft no longer spans the gaps between them (BD_LOFT_KINDS to try others)
LOFT_KINDS = tuple(os.environ.get("BD_LOFT_KINDS", "Soil,Granite,Deep").split(","))
LOFT_N = int(os.environ.get("BD_LOFT_N", "20"))  # points round each loft ring
LOFT_IN = float(os.environ.get("BD_LOFT_IN", "0.75"))  # v2: 0.9 bulged out of the cores  # the loft's rings at this share of the outline (inside the courses and rocks)
PER = {}
for ob in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    t = ob.name.split("_")
    if not ob.name.startswith("Map_Harbour_") or skipped(ob.name):
        continue
    element, region = t[2], region_of(ob.name)
    boom = False
    quarter = QUARTER.get(region)
    assert quarter, f"{ob.name}: no quarter for region {region}"
    key = ob.get("kit_key", "")
    cell = cell_index(avg_colour(ob))
    drop = drop_for(ob.name, key)
    dst = bm_for(quarter)
    stats["objects"] += 1
    before = len(dst.faces)
    b = welded(ob)
    if element == "Island" and t[3] in LOFT_KINDS:  # the island's sides: lofted per island after this loop
        for isl in parts_of(b):
            P = np.array(list({tuple(v.co) for f in isl for v in f.verts}))
            BANDS.append({"region": region, "quarter": quarter, "kind": t[3], "cell": cell, "P": P,
                          "lo": P.min(0), "hi": P.max(0)})
        b.free()
        PER[ob.name] = 0
        continue
    big = bmesh.new()  # the big parts, decimated together
    for isl in parts_of(b):
        pts = list({v.co.copy().freeze() for f in isl for v in f.verts})
        lo, hi, d = dims(pts)
        if d[0] < MIN_SIZE or d[1] < MIN_THICK:
            stats["dropped"] += 1
            continue
        if region == LIGHTHOUSE and element == "Town" and tower_part(lo, hi):
            if d[2] < 1.5:  # the rail's hoop, the deck's snow: too thin to copy as a solid
                stats["dropped"] += 1
                continue
            stats["tower"] += put(dst, *frustum(pts), cell, keep=True)  # held up by its stack (see the floating test)
            continue
        if len(isl) <= 16 or boom:
            if not boom and (d[0] < HULL_SIZE or d[1] < HULL_THICK):
                stats["dropped"] += 1
                continue
            if not boom and d[2] < SLAB:  # a thin slab (a moss cushion): one flat rectangle fitted to its top, 85%
                stats["slab"] += put(dst, *slab_rect(pts, 0.85, drop), cell)
                continue
            verts, faces = hull_faces(pts)
            stats["hull"] += put(dst, shrunk(verts, 0.9, drop), faces, cell)
        elif len(isl) <= MID:
            if d[0] < HULL_SIZE or d[1] < HULL_THICK:
                stats["dropped"] += 1
                continue
            if t[3] in ("Granite", "Deep", "Rock") or key.startswith("leaf"):
                verts, faces = gem(pts)  # rounded: a rock lump, a crown
                stats["gem"] += put(dst, shrunk(verts, 1.0, drop), faces, cell)
            else:
                verts, faces = obox(pts, 0.88)  # a beam, a wall run, a block with trim
                stats["mid"] += put(dst, shrunk(verts, 1.0, drop), faces, cell)
        else:
            vm = {}
            for f in isl:
                for v in f.verts:
                    if v not in vm:
                        vm[v] = big.verts.new(v.co)
                try:
                    big.faces.new([vm[v] for v in f.verts])
                except ValueError:
                    pass
    b.free()
    if big.faces:
        me = bpy.data.meshes.new("tmp")
        big.to_mesh(me)
        big.free()
        tmp = bpy.data.objects.new("tmp", me)
        scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("dec", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = RATIO
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        ev = tmp.evaluated_get(dg)
        em = bpy.data.meshes.new_from_object(ev)
        d2 = bmesh.new()
        d2.from_mesh(em)
        bmesh.ops.triangulate(d2, faces=d2.faces[:])
        for isl in parts_of(d2):
            vs = list({v for f in isl for v in f.verts})
            if len(isl) < 4:
                continue
            lo, hi, d = dims([v.co for v in vs])
            if d[0] < MIN_SIZE or d[1] < MIN_THICK:
                continue
            idx = {v: i for i, v in enumerate(vs)}
            stats["decimated"] += put(dst, shrunk([v.co.copy() for v in vs], 0.96, drop), [[idx[v] for v in f.verts] for f in isl], cell)
        d2.free()
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(em)
        bpy.data.meshes.remove(me)
    else:
        big.free()
    PER[ob.name] = len(dst.faces) - before
# --- each island's sides (cut courses, rock bands, keel) as ONE loft through its outlines ------------------------------
def union_find(items, slack=3.0):
    parent = list(range(len(items)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a["region"] == b["region"] and np.all(a["lo"] - slack <= b["hi"]) and np.all(b["lo"] - slack <= a["hi"]):
                parent[root(i)] = root(j)
    groups = {}
    for i in range(len(items)):
        groups.setdefault(root(i), []).append(items[i])
    return list(groups.values())


def hull2d(xy):
    pts = sorted(set(map(tuple, np.round(xy, 3))))
    if len(pts) < 3:
        return np.array(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p_ in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p_) <= 0:
            lower.pop()
        lower.append(p_)
    for p_ in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p_) <= 0:
            upper.pop()
        upper.append(p_)
    return np.array(lower[:-1] + upper[:-1])


def ray_radius(poly, c, ang):
    """How far from c the polygon's edge is along the angle (c inside)."""
    d = np.array([math.cos(ang), math.sin(ang)])
    best = 0.0
    for k in range(len(poly)):
        a, b = poly[k] - c, poly[(k + 1) % len(poly)] - c
        e = b - a
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-9:
            continue
        tt = (a[0] * e[1] - a[1] * e[0]) / den
        u = (a[0] * d[1] - a[1] * d[0]) / den
        if tt > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = max(best, tt)
    return best


for group in union_find(BANDS):
    P = np.vstack([g["P"] for g in group])
    kinds = np.concatenate([np.full(len(g["P"]), i) for i, g in enumerate(group)])
    zmin, zmax = P[:, 2].min(), P[:, 2].max()
    hgt = zmax - zmin
    if hgt < 4 or len(P) < 8:
        continue
    top = P[P[:, 2] > zmax - 0.15 * hgt]
    c = top[:, :2].mean(0)
    levels = [zmax - hgt * f for f in (0.03, 0.22, 0.45, 0.68, 0.86)]
    rings = []
    for z in levels:
        sl = P[np.abs(P[:, 2] - z) < hgt * 0.13]
        if len(sl) < 3:
            continue
        poly = hull2d(sl[:, :2])
        if len(poly) < 3:
            continue
        cc = c if all(ray_radius(poly, c, a) > 0 for a in (0, 1.6, 3.2, 4.7)) else sl[:, :2].mean(0)
        ring = [Vector((cc[0] + LOFT_IN * ray_radius(poly, cc, a) * math.cos(a), cc[1] + LOFT_IN * ray_radius(poly, cc, a) * math.sin(a), z))
                for a in (k * math.tau / LOFT_N for k in range(LOFT_N))]
        band = np.abs(P[:, 2] - z) < hgt * 0.13
        cnt = np.bincount(kinds[band], minlength=len(group))
        rings.append((ring, group[int(np.argmax(cnt))]["cell"]))
    if len(rings) < 2:
        continue
    keel = P[P[:, 2] < zmin + 0.06 * hgt]
    tip = Vector((keel[:, 0].mean(), keel[:, 1].mean(), zmin + 0.06 * hgt))
    dst = bm_for(group[0]["quarter"])
    verts, faces, cells = [], [], []
    for ring, cell in rings:
        verts += ring
    for r in range(len(rings) - 1):
        for k in range(LOFT_N):
            a, b_ = r * LOFT_N + k, r * LOFT_N + (k + 1) % LOFT_N
            faces += [[a, a + LOFT_N, b_], [b_, a + LOFT_N, b_ + LOFT_N]]
            cells += [rings[r + 1][1]] * 2
    verts.append(tip)
    last = (len(rings) - 1) * LOFT_N
    for k in range(LOFT_N):
        faces.append([last + k, len(verts) - 1, last + (k + 1) % LOFT_N])
        cells.append(rings[-1][1])
    nv = [dst.verts.new(v) for v in verts]
    cl = dst.faces.layers.int["cell"]
    for f, cell in zip(faces, cells):
        try:
            nf = dst.faces.new([nv[i] for i in f])
            nf[cl] = cell
            stats["loft"] += 1
        except ValueError:
            pass
    stats["islands"] += 1
print("TOP", sorted(PER.items(), key=lambda kv: -kv[1])[:18], flush=True)
print("BACKDROP", stats, "colours", len(COLOURS), flush=True)

# --- v2 (map2s-2, 2026-11-28): every copy INSIDE the real pieces, and nothing floating --------------------------------
# Seen in the game at full quality: the lofted sides and the decimated pieces bulged out between the real islands'
# boulders and showed as pale smooth bodies over the paint; and at quality 1 an arch's lintel floated (its posts are too
# thin to copy). So: every vertex outside the real surface, or closer than INSET inside it, is pulled to INSET inside
# (nearest point of the real meshes, against that face's normal); long edges are split first so the faces can follow the
# boulders; then every small loose piece that touches no other piece of the backdrop within REST studs (it would float
# at the lowest quality, like a lintel whose posts are too thin to copy) is dropped (the boom's are kept: it hangs). Checked by rendering the backdrop magenta over the paint from game cameras
# (work/map2s-2/backdrop_check.py): magenta pixels = backdrop showing.
from mathutils.bvhtree import BVHTree  # noqa: E402

INSET = float(os.environ.get("BD_INSET", "0.8"))  # studs inside the real surface
SPLIT = float(os.environ.get("BD_SPLIT", "0"))  # studs: edges longer than this are split before the pull (0: none)
REST = float(os.environ.get("BD_REST", "8.0"))  # studs: pieces this close count as touching (v3: 3 left the rock lumps
# round a shrunken core unheld)
SHRINK = float(os.environ.get("BD_SHRINK", "0.85"))  # a seen part is pulled to this share of its distance from its middle ...
SHRINK_ROUNDS = int(os.environ.get("BD_SHRINK_ROUNDS", "10"))  # ... at most this many times (Map 3: 10, map3s-1:
# 4 left holes in the town and pine islands' bodies at quality 1; 10 closed the town's, 888 faces cut instead of 1,024)
SMALL = 60.0  # studs: pieces with a longest side under this are checked for floating
ANCHOR_FACES = 60  # a piece with this many faces is an island body (a loft has 100+; a gem, hull or box 20 or fewer)
rv, rp = [], []
for ob in bpy.data.objects:
    if ob.type != "MESH" or not ob.name.startswith("Map_Harbour_") or "_Backdrop_" in ob.name:
        continue
    if skipped(ob.name):
        continue
    base = len(rv)
    mw = ob.matrix_world
    rv += [mw @ v.co for v in ob.data.vertices]
    rp += [[base + i for i in p.vertices] for p in ob.data.polygons]
REAL = BVHTree.FromPolygons(rv, rp, all_triangles=False)


def rb(x, y, z):
    """Roblox arena-local (x, height, z) -> Blender."""
    return Vector((x, -z, y))


# where players (and the owner's review camera) look from: fighters' eyes and chase cameras over the circle (radius 180),
# the lobby side, and four high review spots
SEEN_FROM = [rb(0, 8, 0), rb(0, 40, 0)]
for r_ in (90, 170):
    for k_ in range(8):
        a_ = k_ * math.tau / 8
        SEEN_FROM += [rb(r_ * math.cos(a_), 8, r_ * math.sin(a_)), rb(r_ * math.cos(a_), 40, r_ * math.sin(a_))]
SEEN_FROM += [rb(-100, 20, 300), rb(0, 20, 300), rb(100, 20, 300)]
SEEN_FROM += [rb(-300, 150, 290), rb(300, 150, 290), rb(-300, 150, -290), rb(300, 150, -290)]
v2 = {"split_edges": 0, "pulled": 0, "floating_dropped": 0, "faces_before": sum(len(b.faces) for b in BMS.values())}
for name, b in BMS.items():
    for _ in range(3 if SPLIT > 0 else 0):
        long_edges = [e for e in b.edges if e.calc_length() > SPLIT]
        if not long_edges:
            break
        v2["split_edges"] += len(long_edges)
        bmesh.ops.subdivide_edges(b, edges=long_edges, cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    for v in b.verts:
        loc, nrm, _, _ = REAL.find_nearest(v.co)
        if loc is not None and (v.co - loc).dot(nrm) > -INSET:
            v.co = loc - nrm * INSET
            v2["pulled"] += 1
    # what a camera can still see past the real pieces goes: where the real island is hollow (a ring of courses round an
    # open middle) or thinner than the copy (tree trunks), no copy can hide, so the copy keeps the real one's gap
    eyes = SEEN_FROM
    def seen_faces():
        out = []
        for f in b.faces:
            pts = [f.calc_center_median()] + [v.co for v in f.verts]
            if any(REAL.ray_cast(p + (e - p).normalized() * 0.05, (e - p).normalized(), (e - p).length - 0.1)[0] is None
                   for p in pts for e in eyes):
                out.append(f)
        return out

    # first pull what shows in toward its own piece's middle (horizontally: an island keeps its height), up to SHRINK_ROUNDS
    # times, so the copy keeps its body at the lowest quality; only what still shows after that is removed
    b.faces.ensure_lookup_table()
    b.faces.index_update()
    mid_of = {}
    for isl in parts_of(b):
        vs = {v for f in isl for v in f.verts}
        c = sum((v.co for v in vs), Vector()) / len(vs)
        for v in vs:
            mid_of[v] = c
    for _ in range(SHRINK_ROUNDS):
        seen = seen_faces()
        if not seen:
            break
        for v in {v for f in seen for v in f.verts}:
            c = mid_of.get(v, v.co)
            v.co = Vector((c.x + (v.co.x - c.x) * SHRINK, c.y + (v.co.y - c.y) * SHRINK, v.co.z))
            v2["shrunk"] = v2.get("shrunk", 0) + 1
    seen = seen_faces()
    v2["seen_removed"] = v2.get("seen_removed", 0) + len(seen)
    bmesh.ops.delete(b, geom=seen, context="FACES")
    b.faces.ensure_lookup_table()
    b.faces.index_update()
    tree = BVHTree.FromBMesh(b)
    comps = parts_of(b)
    comp_of = {}
    for ci, isl in enumerate(comps):
        for f in isl:
            comp_of[f.index] = ci
    # v3 (map2s-2, seen in the game at quality 1): touching is not being held up. An arch's top blocks touched each
    # other, so each passed, and the whole top floated. Now a piece stays only if a chain of touching pieces links it
    # to an ANCHOR: an island body (a piece SMALL studs or longer, or of ANCHOR_FACES faces or more: a loft).
    dirs = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    links = {ci: set() for ci in range(len(comps))}
    anchors = set()
    kl = b.faces.layers.int["keep"]
    for ci, isl in enumerate(comps):
        vs = list({v for f in isl for v in f.verts})
        lo, hi, d = dims([v.co for v in vs])
        # map3s-1: the lighthouse's rings are anchors too: each is a small piece touching only its neighbours, so the
        # chain test dropped the whole tower (seen in the quality-1 mock); they stand on the real plinth's copy
        if d[0] >= SMALL or len(isl) >= ANCHOR_FACES or any(f[kl] for f in isl):
            anchors.add(ci)
            continue
        for v in vs:
            for dv in dirs + [v.normal.normalized()] if v.normal.length > 0 else dirs:
                hit = tree.ray_cast(v.co + dv * 0.05, dv, REST)
                if hit[0] is not None:
                    cj = comp_of.get(hit[2], ci)
                    if cj != ci:
                        links[ci].add(cj)
                        links[cj].add(ci)
    held, todo = set(anchors), list(anchors)
    while todo:
        for cj in links[todo.pop()]:
            if cj not in held:
                held.add(cj)
                todo.append(cj)
    kill = []
    for ci, isl in enumerate(comps):
        if ci not in held:
            kill += isl
            v2["floating_dropped"] += 1
    bmesh.ops.delete(b, geom=list(set(kill)), context="FACES")
v2["faces_after"] = sum(len(b.faces) for b in BMS.values())
print("BACKDROP v2", v2, flush=True)

# --- the palette: 16 x 16 cells of 8 px ------------------------------------------------------------------------------
anchor_cell = cell_index(HORIZON)
size = 128


def cell_uv(i):
    cx, row_from_top = i % 16, i // 16
    return ((cx + 0.5) / 16, (15 - row_from_top + 0.5) / 16)


img = bpy.data.images.new("harbour_backdrop_palette", size, size, alpha=False)
px = np.zeros((size, size, 4), dtype=np.float32)
px[..., 3] = 1.0
for i, rgb in enumerate(COLOURS):
    cx, row_b = i % 16, 15 - i // 16
    px[row_b * 8:(row_b + 1) * 8, cx * 8:(cx + 1) * 8, :3] = np.array(rgb) / 255.0
img.pixels.foreach_set(px.ravel())
img.filepath_raw = os.path.join(OUT, "backdrop_palette.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.new("Backdrop_Palette")
mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95

# --- objects: split any over 19,000 triangles; each gets an anchor triangle under the arena -------------------------
objs = []
for name, b in sorted(BMS.items()):
    faces = list(b.faces)
    parts = max(1, math.ceil(len(faces) / 19000))
    faces.sort(key=lambda f: math.atan2(f.calc_center_median().y, f.calc_center_median().x))
    cl = b.faces.layers.int["cell"]
    for k in range(parts):
        sub = faces[k * len(faces) // parts:(k + 1) * len(faces) // parts]
        nb = bmesh.new()
        uv = nb.loops.layers.uv.new("UVMap")
        vmap = {}
        for f in sub:
            for v in f.verts:
                if v not in vmap:
                    vmap[v] = nb.verts.new(v.co)
            try:
                nf = nb.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            for lp in nf.loops:
                lp[uv].uv = cell_uv(f[cl])
        af = nb.faces.new([nb.verts.new(p) for p in ANCHOR])
        for lp in af.loops:
            lp[uv].uv = cell_uv(anchor_cell)
        oname = f"Map_Harbour_Backdrop_{name}" + (f"_{k + 1}" if parts > 1 else "")
        me = bpy.data.meshes.new(oname)
        nb.to_mesh(me)
        nb.free()
        ob = bpy.data.objects.new(oname, me)
        scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        objs.append(ob)
    b.free()

data = {"meshes": {}, "colours": COLOURS, "ratio": RATIO}
for ob in objs:
    co = [v.co for v in ob.data.vertices]
    lo, hi, d = dims(co)
    mid = (lo + hi) / 2
    assert d[0] < 2040, f"{ob.name} spans {d[0]:.0f} studs: over Roblox's 2048"
    data["meshes"][ob.name] = {"x": round(mid.x, 3), "y": round(mid.z, 3), "z": round(-mid.y, 3), "tris": len(ob.data.polygons),
                               "sx": round(hi.x - lo.x, 1), "sy": round(hi.z - lo.z, 1), "sz": round(hi.y - lo.y, 1)}
for o in scene.objects:
    o.select_set(o in objs)
glb = os.path.join(OUT, "backdrop.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
                          export_image_format="AUTO", export_skins=False, export_animations=False)
json.dump(data, open(os.path.join(OUT, "backdrop.json"), "w", encoding="utf-8", newline="\n"), indent=1)
for o in [o for o in bpy.data.objects if o not in objs]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "backdrop.blend"))
print("BACKDROP", glb, round(os.path.getsize(glb) / 1e6, 2), "MB", {k: (v["tris"], v["sx"], v["sy"], v["sz"]) for k, v in data["meshes"].items()},
      "total", sum(v["tris"] for v in data["meshes"].values()), flush=True)
