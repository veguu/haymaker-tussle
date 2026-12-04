"""THE SNOWY MAP's NEW ISLANDS (sharp-3, 2026-12-02; the owner: "maybe add more islands for the other maps too considering how much
detail map 4 has compared to map 1, 2, and 3"). Run inside harbour.py (`--next`), with its kit, after every older island (so none of
those change). Each is ONE idea from the same winter by the frozen harbour, TALL enough to show over the floor's rim (from the middle
everything lower than about -27 at 690 studs is hidden), and none stands on the line to the lighthouse.

    Iceberg  the tall ship caught in an iceberg        Fair    the frost fair: the great wheel, striped tents, the rink
    Whale    the great whale's bones                   Spring  the hot spring and its bath-house
    Jump     the ski jump                              Bear    the ice carvers' bear, the scaffold still up
Where they stand: harbour_places.py NEXT. Shapes first: no textures here (harbour_tex.py lays the sheets).
"""

PAL.update(
    {
        "ice_berg": (srgb(112, 178, 218), srgb(204, 236, 250), srgb(54, 106, 162)),  # old blue ice: the berg, the carvings
        "paint_sail": (srgb(222, 210, 188), srgb(244, 236, 218), srgb(158, 144, 138)),
        "paint_bone": (srgb(226, 216, 194), srgb(248, 242, 226), srgb(160, 148, 142)),
        "ice_spring": (srgb(84, 184, 190), srgb(160, 226, 222), srgb(44, 122, 146)),  # hot pools
    }
)


def V3(*c):
    return Vector(c)


# THE PIECES THAT MOVE ON THE NEW ISLANDS (m1, 2026-12-03: the wheel turns, its cabins hang upright, the bear's hoist block swings).
# mplace() places exactly as place() does (no geometry or rng changes) and remembers each face's middle in world axes; harbour.py's
# game_swings() (`--game`) then moves those faces into a mesh of their own, Map_Harbour_Life_<Material>_<Piece>, pivoted at `m`.
MOVERS = {}


def mover(piece, kind, m, **kw):
    MOVERS[piece] = {"kind": kind, "m": _j(m), "faces": {}, **kw}


def mplace(piece, el, key, b, m, reg):
    cs = MOVERS[piece]["faces"].setdefault((el, mat_name(key), reg), [])
    for f in b.faces:
        vs = [m @ v.co for v in f.verts]
        cs.append(tuple(sum(c[i] for c in vs) / len(vs) for i in range(3)))
    place(el, key, b, m, reg)


def lantern(el, m, s, reg, rope=0.0):
    """A big lantern, its light `s` studs wide (neon in the game), a navy cap; hung on a rope if asked. In the game's haze these carry
    an island: pale bone and ice have the haze's own brightness, warm lights do not."""
    place(el, "glass_lit", bbox((s, s, s * 1.2), 0.0), m, reg)
    place(el, "paint_navy", bbox((s * 1.3, s * 1.3, s * 0.3), 0.0, (0.5, 0.5)), m @ T(0, 0, s * 1.2), reg)
    if rope:
        place(el, "bark_tar", rod(V3(0, 0, s * 1.4), V3(0, 0, s * 1.4 + rope), 0.2, 3), m, reg)
    life("lamp", p=m @ V3(0, 0, s * 0.6), reg=reg)


def spire(el, key, m, r, h, rng, reg, seg=6, lean=(0.0, 0.0), snow=0.0):
    """A jagged ice tooth: a tapered prism with knocked corners, leaning, a snow cap if asked."""
    b = bmesh.new()
    rows = []
    for q, k in ((0.0, 1.0), (0.34, 0.86), (0.66, 0.6), (0.9, 0.3)):
        rows.append([b.verts.new((math.cos(a) * r * k * w + lean[0] * q, math.sin(a) * r * k * w + lean[1] * q, h * q + rng.uniform(-0.05, 0.05) * h * (q > 0)))
                     for a, w in ((i / seg * math.tau + rng.uniform(-0.12, 0.12), rng.uniform(0.82, 1.16)) for i in range(seg))])
    tip = b.verts.new((lean[0], lean[1], h))
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            b.faces.new((r0[i], r0[j], r1[j]))
            b.faces.new((r0[i], r1[j], r1[i]))
    for i in range(seg):
        b.faces.new((rows[-1][i], rows[-1][(i + 1) % seg], tip))
    b.faces.new(list(reversed(rows[0])))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    place(el, key, b, m, reg)
    if snow:
        place(el, "snow_top", flatlump(r * snow, rng, squash=0.5), m @ T(lean[0] * 0.8, lean[1] * 0.8, h * 0.8), reg)


def mountain(m, rad, h, rng, reg, seg=13, line=0.4, el="Island"):
    """One faceted mountain with ridges and gullies, snow above a ragged line (the snow is the same body, so nothing overhangs)."""
    ph, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
    prof = ((0.0, 1.0), (0.16, 0.82), (0.34, 0.62), (0.5, 0.46), (0.66, 0.31), (0.8, 0.18), (0.92, 0.08))
    rows = []
    for q, k in prof:
        row = []
        for i in range(seg):
            a = i / seg * math.tau
            w = 1.0 + 0.2 * math.cos(3 * a + ph + q * 1.2) * (1 - q * 0.4) + 0.12 * math.cos(5 * a + ph2) + rng.uniform(-0.07, 0.07)
            row.append(Vector((math.cos(a) * rad * k * w, math.sin(a) * rad * k * w, h * (q + (rng.uniform(-0.045, 0.045) if q else 0.0)))))
        rows.append(row)
    tip = Vector((rng.uniform(-0.04, 0.04) * rad, rng.uniform(-0.04, 0.04) * rad, h))
    tris = []
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            tris += [(r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])]
    tris += [(rows[-1][i], rows[-1][(i + 1) % seg], tip) for i in range(seg)]
    for key in ("stone_granite", "snow_top"):
        b = bmesh.new()
        for q, tr in enumerate(tris):
            c = (tr[0] + tr[1] + tr[2]) / 3
            n_ = (tr[1] - tr[0]).cross(tr[2] - tr[0]).normalized()
            white = c.z / h > line + 0.11 * math.sin(math.atan2(c.y, c.x) * 4 + ph) + (0.16 if n_.z < 0.34 else -0.06)
            if white == (key == "snow_top"):
                b.faces.new([b.verts.new(v) for v in tr])
        bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=0.001)
        place(el, key, b, m, reg)


def carved(masses, tubes, faces, voxel=2.6):
    """One solid carved body: every (centre, radii) mass and every (points, radii) tube melted together, then cut to about `faces` facets."""
    b = bmesh.new()
    for c, rr in masses:
        s = bmesh.new()
        bmesh.ops.create_icosphere(s, subdivisions=3, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*rr, 1.0)))
        me = bpy.data.meshes.new("t")
        s.to_mesh(me)
        b.from_mesh(me)
        bpy.data.meshes.remove(me)
        s.free()
    for pts, rad in tubes:
        for (p0, r0), (p1, r1) in zip(zip(pts, rad), zip(pts[1:], rad[1:])):
            for k in range(7):
                q = k / 6
                s = bmesh.new()
                bmesh.ops.create_icosphere(s, subdivisions=2, radius=r0 + (r1 - r0) * q, matrix=Matrix.Translation(Vector(p0).lerp(Vector(p1), q)))
                me = bpy.data.meshes.new("t")
                s.to_mesh(me)
                b.from_mesh(me)
                bpy.data.meshes.remove(me)
                s.free()
    me = bpy.data.meshes.new("carved")
    b.to_mesh(me)
    b.free()
    o = bpy.data.objects.new("carved", me)
    bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new("r", "REMESH")
    a.mode, a.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, 3
    dg = bpy.context.evaluated_depsgraph_get()
    n = sum(len(f.vertices) - 2 for f in o.evaluated_get(dg).data.polygons)
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = min(1.0, faces / n)
    dg.update()
    out = bmesh.new()
    out.from_mesh(o.evaluated_get(dg).data)
    bmesh.ops.triangulate(out, faces=out.faces[:])
    for v in out.verts:
        v.normal_update()
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    return out


# ---------------------------------------------------------------------------------- NE gap: THE SHIP IN THE ICEBERG
def iceberg_isle():
    """An old three-masted ship lifted out of the sea and held in a blue iceberg: bow up, torn sails, its stern lamps still lit."""
    rng = random.Random(3601)
    I = Isle("Iceberg", 640.0, -253.0, 88.0, 78.0, 26.0, 120.0, rng, "Iceberg", hole=0.8)
    snow_isle(I, icicles=10, drifts=7)
    reg, el, y = I.reg, "Town", I.ice_h()
    # the berg: big teeth behind and at both ends, low shoulders in front that hold the hull
    for u, v, r, h, lx, ly in ((-60, 30, 27, 118, 8, -2), (-24, 37, 25, 88, -4, 4), (6, 41, 28, 70, 6, 4), (40, 32, 26, 98, -8, -2), (60, 8, 18, 58, -4, 2), (-67, -2, 14, 42, 4, 4)):
        spire(el, "ice_berg", I.M @ T(u, v, y - 2.0), r, h, rng, reg, 7, (lx, ly))
    for u, v, r, h in ((-36, -13, 17, 25), (-10, -19, 18, 20), (16, -20, 17, 23), (38, -12, 16, 31)):  # the shoulders that hold the hull, snow lying on them
        cb = chunk((r * 2.1, r * 1.7, h * 1.4), rng, cuts=9, bevel=0.0)
        crown = max(q.co.z for q in cb.verts)  # the snow sits on this block's real top
        place(el, "ice_berg", cb, I.M @ T(u, v, y - 5.0) @ Rz(rng.uniform(-0.4, 0.4)), reg)
        place(el, "snow_top", flatlump(r * 0.56, rng, squash=0.34), I.M @ T(u, v, y - 5.0 + crown - 1.6), reg)
    for k in range(9):  # slabs heaved up round it
        a = k / 9 * math.tau + rng.uniform(-0.2, 0.2)
        u, v = I.edge_at(a, rng.uniform(0.66, 0.74))
        place(el, "ice_berg", bbox((rng.uniform(7, 13), rng.uniform(5, 9), 1.8), 0.0), I.M @ T(u, v, y - 0.6) @ Rz(a + rng.uniform(-0.5, 0.5)) @ Rx(rng.uniform(0.25, 0.6)), reg)
    # the ship: broadside to the arena, bow (local +x) up to the right
    L, B, D = 112.0, 23.0, 17.0
    m = I.M @ T(-2.0, 8.0, y + 22.0) @ Rz(-0.1) @ Ry(-0.2) @ Rx(0.09)
    hull, secs = ship_hull(L, B, D, rng)
    sheer = [(sc[0].co.copy(), sc[5].co.copy()) for sc in secs]
    place(el, "bark_tar", hull, m, reg)
    for z0, z1, key, o in ((0.5, -1.5, "bark_plank", 0.5), (-3.2, -6.6, "paint_mustard", 0.4)):  # the rail, and the painted band along the gunports
        bb = bmesh.new()
        for side in (0, 1):
            pts = [pp[side] for pp in sheer]
            oy = o if side else -o
            a = [bb.verts.new(pp + V3(0, oy, z0)) for pp in pts]
            c = [bb.verts.new(pp * 1.0 + V3(0, oy * 0.9, z1)) for pp in pts]
            for i in range(len(pts) - 1):
                bb.faces.new((a[i], a[i + 1], c[i + 1], c[i]))
        bb.normal_update()
        for f in bb.faces:
            if f.calc_center_median().y * f.normal.y < 0:
                f.normal_flip()
        place(el, key, bb, m, reg)
    for k in range(8):  # gunports
        for s in (-1, 1):
            place(el, "bark_door", bbox((2.6, 0.7, 2.4), 0.0), m @ T(-34.0 + k * 8.4, s * (B / 2 + 0.35), D - 6.2), reg)
    place(el, "bark_plank", bbox((26.0, B * 0.92, 9.0), 0.3, (0.96, 0.96)), m @ T(-41.0, 0, D - 0.4), reg)  # the stern castle
    place(el, "paint_mustard", bbox((27.0, B * 0.96, 1.2), 0.0), m @ T(-41.0, 0, D + 8.4), reg)
    place(el, "snow_top", bbox((25.0, B * 0.86, 1.2), 0.5), m @ T(-41.0, 0, D + 9.5), reg)
    for s in (-1, 1):
        for k in range(3):
            place(el, "glass_lit", bbox((3.4, 0.7, 3.6), 0.0), m @ T(-49.0 + k * 7.0, s * (B * 0.46 + 0.1), D + 2.8), reg)
    for k in range(4):
        place(el, "glass_lit", bbox((0.7, 3.2, 4.0), 0.0), m @ T(-54.2, -8.0 + k * 5.3, D + 2.6), reg)
    place(el, "snow_top", bbox((52.0, B * 0.7, 1.4), 0.6), m @ T(6.0, 0, D + 0.1), reg)
    place(el, "bark", rod(V3(50, 0, D + 1.5), V3(82, 0, D + 15.0), 0.9, 6), m, reg)  # the bowsprit
    for mx, mh, w in ((-32.0, 62.0, 34.0), (-2.0, 82.0, 44.0), (30.0, 68.0, 36.0)):  # masts, yards, torn sails, shrouds
        place(el, "bark", rod(V3(mx, 0, D), V3(mx, 0, D + mh), 1.1, 6), m, reg)
        for j, (q, k) in enumerate(((0.46, 1.0), (0.74, 0.76), (0.94, 0.5))):
            zz, hw = D + mh * q, w * k / 2
            tilt = rng.uniform(-0.1, 0.1) + (0.34 if (mx > 20 and j == 0) else 0.0)
            ym = m @ T(mx, 0, zz) @ Rz(1.02) @ Rx(tilt)  # braced round, so the arena sees the sails' faces
            place(el, "bark", rod(V3(0, -hw, 0), V3(0, hw, 0), 0.5, 5), ym, reg)
            place(el, "snow_top", bbox((1.2, hw * 1.7, 0.6), 0.0), ym @ T(0, 0, 0.4), reg)
            if rng.random() < 0.9:  # what is left of the sail: a torn sheet in strips of different length
                n = 6
                sb = bmesh.new()
                drop = mh * (0.3 if j == 0 else 0.22)
                top = [sb.verts.new((0.7, -hw * 0.94 + hw * 1.88 * i / n, -0.3)) for i in range(n + 1)]
                low = [sb.verts.new((2.4 + 1.2 * math.sin(i * 1.3), -hw * 0.9 + hw * 1.8 * i / n, -drop * rng.choice((1.0, 0.9, 0.74, 0.42)))) for i in range(n + 1)]
                for i in range(n):
                    if rng.random() < 0.1:
                        continue
                    sb.faces.new((top[i], top[i + 1], low[i + 1], low[i]))
                bmesh.ops.delete(sb, geom=[q for q in sb.verts if not q.link_faces], context="VERTS")
                bmesh.ops.solidify(sb, geom=sb.faces[:], thickness=0.24)
                bmesh.ops.recalc_face_normals(sb, faces=sb.faces[:])
                bmesh.ops.triangulate(sb, faces=sb.faces[:])
                place(el, "paint_sail", sb, ym, reg)
        for s in (-1, 1):
            for dx in (-6.0, 0.0, 6.0):
                place(el, "bark_tar", rod(V3(mx + dx, s * B * 0.48, D), V3(mx, 0, D + mh * 0.72), 0.16, 3), m, reg)
        place(el, "bark_plank", disc(2.6, 1.6, 8), m @ T(mx, 0, D + mh * 0.7), reg)
        lantern(el, m @ T(mx, 0, D + mh), 3.0, reg)
    for k in range(14):  # icicles off the rail and the bowsprit
        px = rng.uniform(-48, 44)
        ib = bmesh.new()
        ll = rng.uniform(4.0, 10.0)
        icicle(ib, [(0, 0, 0.5), (0, 0, -ll)], [0.7, 0.08], 4, rng)
        place(el, "ice_icicle", ib, m @ T(px, -B / 2 - 0.6, D + 3.0 * max(0.0, px / 56.0) ** 2 + 0.2), reg)
    for s in (-1, 1):
        lantern(el, m @ T(-55.0, s * 7.5, D + 10.0), 3.4, reg)
        lantern(el, m @ T(48.0, s * 3.0, D + 5.2), 2.6, reg)
    for u, v in ((-44.0, -44.0), (-14.0, -56.0), (20.0, -54.0), (48.0, -42.0)):  # a rowing boat drawn up and a path of lanterns the townsfolk left
        place(el, "bark", rod(V3(0, 0, 0), V3(0, 0, 7.0), 0.3, 4), I.M @ T(u, v, y), reg)
        place(el, "glass_lit", bbox((2.8, 2.8, 3.2), 0.0), I.M @ T(u, v, y + 6.4), reg)
        place(el, "paint_navy", bbox((2.4, 2.4, 0.6), 0.0, (0.5, 0.5)), I.M @ T(u, v, y + 9.2), reg)
        life("lamp", p=I.pt(u, v, y + 8.1), reg=reg)
    pines_on(I, 7, rng, reg, f=(0.87, 0.94), s=(0.9, 1.3), gap=14.0, arc=(0.1 * math.pi, 0.9 * math.pi))


# ---------------------------------------------------------------------------------- SE gap: THE FROST FAIR
def stripe_tent(m, r, wall, roof, n, c0, c1, rng, reg, el="Town"):
    """A round tent: striped walls and a striped cone roof, a scalloped edge, a pole with a pennant."""
    for k in range(n):
        a0, a1 = k / n * math.tau, (k + 1) / n * math.tau
        key = c0 if k % 2 else c1
        p0, p1 = V3(math.cos(a0) * r, math.sin(a0) * r, 0), V3(math.cos(a1) * r, math.sin(a1) * r, 0)
        w = bmesh.new()
        q = [w.verts.new(p0 + V3(0, 0, -1.0)), w.verts.new(p1 + V3(0, 0, -1.0)), w.verts.new(p1 + V3(0, 0, wall)), w.verts.new(p0 + V3(0, 0, wall))]
        w.faces.new(q)
        place(el, key, w, m, reg)
        f = bmesh.new()
        e0, e1, tip = p0 * 1.1 + V3(0, 0, wall - 0.6), p1 * 1.1 + V3(0, 0, wall - 0.6), V3(0, 0, wall + roof)
        mid0, mid1 = e0.lerp(tip, 0.45) + V3(0, 0, -roof * 0.07), e1.lerp(tip, 0.45) + V3(0, 0, -roof * 0.07)
        a, b, c, d, t = (f.verts.new(x) for x in (e0, e1, mid1, mid0, tip))
        f.faces.new((a, b, c, d))
        f.faces.new((d, c, t))
        s0, s1, s2 = f.verts.new(e0 + V3(0, 0, 0)), f.verts.new(e1), f.verts.new((e0 + e1) / 2 * 1.0 + V3(0, 0, -1.8))
        f.faces.new((s0, s2, s1))
        place(el, key, f, m, reg)
    place(el, "snow_top", cone(r * 0.5, roof * 0.46, n, r2=0.4), m @ T(0, 0, wall + roof * 0.56), reg)
    place(el, "bark", rod(V3(0, 0, wall + roof - 1), V3(0, 0, wall + roof + 6.0), 0.25, 4), m, reg)
    pennant(m @ T(0, 0, wall + roof - 6.0) @ Rz(rng.uniform(0, 6)), 12.0, reg, key=c0)


WHEEL = {"r": 50.0, "axle": 60.0, "n": 12}


def fair_isle():
    """The frost fair: a great wheel hung with lanterns behind a skating rink, striped tents, booths, strings of lights."""
    rng = random.Random(3602)
    I = Isle("Fair", 663.0, 310.0, 92.0, 80.0, 44.0, 124.0, rng, "Fair")
    snow_isle(I, icicles=10, drifts=7)
    reg, el = I.reg, "Town"
    # the wheel, its face to the arena: (local x across, z up) at v = 34
    R, hub, n = WHEEL["r"], WHEEL["axle"], WHEEL["n"]
    wu, wv = 4.0, 32.0
    y = I.surf(wu, wv)
    m = I.M @ T(wu, wv, y)
    mover("Wheel", "wheel", m @ T(0, 0, hub), r=R, spokes=n)  # turns about its local y (the axle)
    mover("WheelGlow", "wheel", m @ T(0, 0, hub), r=R, spokes=n)  # its 24 rim lanterns: neon in the game, so a mesh of their own
    for s in (-1, 1):
        for q in (-1, 1):  # two A-frames on stone feet
            place(el, "paint_navy", rod(V3(q * 27.0, s * 9.0, -2), V3(0, s * 5.4, hub), 1.35, 6), m, reg)
            place(el, "stone_wall", bbox((8.0, 8.0, 6.0), 0.4), m @ T(q * 27.0, s * 9.0, -2.5), reg)
        place(el, "paint_navy", rod(V3(-14.0, s * 7.3, hub * 0.48), V3(14.0, s * 7.3, hub * 0.48), 0.8, 5), m, reg)
        wm = m @ T(0, s * 3.2, hub)
        mplace("Wheel", el, "paint_red", hoop(R, 1.9, sides=4, n=36), wm, reg)
        mplace("Wheel", el, "paint_white", hoop(R * 0.7, 0.9, sides=4, n=24), wm, reg)
        for k in range(n):
            a = (k + 0.5) / n * math.tau
            mplace("Wheel", el, "paint_white", rod(V3(math.cos(a) * 4.0, 0, math.sin(a) * 4.0), V3(math.cos(a) * R, 0, math.sin(a) * R), 0.85, 4), wm, reg)
        for k in range(n * 2):  # lanterns round the rim
            a = k / (n * 2) * math.tau
            mplace("WheelGlow", el, "glass_lit", bbox((2.8, 1.4, 2.8), 0.0), wm @ T(math.cos(a) * R, s * 1.9, math.sin(a) * R - 1.4), reg)
    place(el, "paint_mustard", rod(V3(0, -7.6, hub), V3(0, 7.6, hub), 4.4, 10), m, reg)
    place(el, "paint_red", rod(V3(0, -8.4, hub), V3(0, 8.4, hub), 2.0, 8), m, reg)
    cols = ("paint_red", "paint_mustard", "paint_teal", "paint_navy")
    for k in range(n):  # the cabins, hanging upright
        a = (k + 0.5) / n * math.tau
        c = m @ T(math.cos(a) * R, 0, hub + math.sin(a) * R) @ Matrix.Scale(1.25, 4)
        mover(f"Cabin{k}", "cabin", m @ T(math.cos(a) * R, 0, hub + math.sin(a) * R), a=a, wheel="Wheel")  # hangs upright from its rim pin
        mplace(f"Cabin{k}", el, "bark_tar", rod(V3(0, -3.4, 0), V3(0, 3.4, 0), 0.5, 4), c, reg)
        mplace(f"Cabin{k}", el, cols[k % 4], bbox((8.6, 5.2, 4.2), 0.3, (1.0, 1.0)), c @ T(0, 0, -9.4), reg)
        mplace(f"Cabin{k}", el, "glass_lit", bbox((7.6, 4.4, 3.0), 0.0), c @ T(0, 0, -5.4), reg)
        mplace(f"Cabin{k}", el, "paint_white", bbox((9.4, 6.0, 1.0), 0.0), c @ T(0, 0, -2.5), reg)
        mplace(f"Cabin{k}", el, "snow_top", bbox((9.0, 5.6, 1.1), 0.4), c @ T(0, 0, -1.6), reg)
    DATA["wheel"] = {"m": _j(m), "r": R, "axle": hub, "n": n}
    # the rink in front, its boards, the tents and booths round it
    ru, rv, rr = 2.0, -22.0, 27.0
    ry = I.surf(ru, rv)
    place(el, "ice_sheet", disc(rr, 0.8, 24), I.M @ T(ru, rv, ry - 0.3) @ Matrix.Diagonal((1.35, 1.0, 1.0, 1.0)), reg)
    for k in range(24):
        a, b = k / 24 * math.tau, (k + 1) / 24 * math.tau
        if k in (17, 18):
            continue
        p, q = V3(math.cos(a) * rr * 1.35, math.sin(a) * rr, 0), V3(math.cos(b) * rr * 1.35, math.sin(b) * rr, 0)
        c, d = (p + q) / 2, q - p
        place(el, "paint_white" if k % 2 else "paint_red", bbox((d.length + 0.2, 0.9, 3.4), 0.0), I.M @ T(ru + c.x, rv + c.y, ry - 0.4) @ Rz(math.atan2(d.y, d.x)), reg)
    life("rink", p=I.pt(ru, rv, ry + 0.5), rx=rr * 1.35, rz=rr, reg=reg)
    for u, v, r, c0, c1 in ((-60, -8, 14.0, "paint_red", "paint_white"), (-52, 32, 12.0, "paint_teal", "paint_white"), (62, -8, 13.5, "paint_mustard", "paint_navy"), (56, 32, 12.0, "paint_red", "paint_mustard")):
        stripe_tent(I.M @ T(u, v, I.surf(u, v)), r, 9.5, 13.0, 10, c0, c1, rng, reg)
    for u, v, yaw, col in ((-47, -42, -0.5, "paint_teal"), (48, -42, 0.5, "paint_red")):  # booths, open to the arena side
        b = I.M @ T(u, v, I.surf(u, v)) @ Rz(yaw)
        place(el, "bark_plank", bbox((12.0, 5.0, 4.4), 0.2), b, reg)
        place(el, "bark_plank", bbox((12.0, 0.6, 10.0), 0.0), b @ T(0, 4.4, 0), reg)
        place(el, "glass_lit", bbox((9.6, 0.4, 3.6), 0.0), b @ T(0, 4.0, 5.2), reg)
        for s in (-1, 1):
            place(el, "bark", bbox((0.8, 0.8, 10.6), 0.0), b @ T(s * 5.6, -2.4, 0), reg)
        for k in range(6):
            place(el, col if k % 2 else "paint_white", bbox((2.3, 9.4, 0.5), 0.0), b @ T(-5.75 + k * 2.3, 0.8, 10.4) @ Rx(0.14), reg)
        place(el, "snow_top", bbox((13.0, 7.6, 1.0), 0.4), b @ T(0, 1.8, 11.1) @ Rx(0.14), reg)
    posts = [(-36, -44), (-44, -8), (-30, 20), (34, 20), (48, -10), (38, -46)]
    for (u0, v0), (u1, v1) in zip(posts, posts[1:] + posts[:1]):  # poles with strings of lights
        h0, h1 = I.surf(u0, v0), I.surf(u1, v1)
        place(el, "bark", rod(V3(u0, v0, h0 - 1), V3(u0, v0, h0 + 17.0), 0.45, 5), I.M, reg)
        for k in range(1, 8):
            t = k / 8
            p = V3(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, h0 + (h1 - h0) * t + 16.6 - 4.6 * 4 * t * (1 - t) * 0.9)
            place(el, "glass_lit", bbox((1.1, 1.1, 1.4), 0.0), I.M @ T(*p), reg)
            q = V3(u0, v0, h0 + 16.6) if k == 1 else last
            place(el, "bark_tar", rod(q, p + V3(0, 0, 1.3), 0.13, 3), I.M, reg)
            if k == 7:
                place(el, "bark_tar", rod(p + V3(0, 0, 1.3), V3(u1, v1, h1 + 16.6), 0.13, 3), I.M, reg)
            last = p + V3(0, 0, 1.3)
    pines_on(I, 8, rng, reg, avoid=((wu, wv, 40), (ru, rv, 48), (-60, -8, 22), (-52, 32, 20), (62, -8, 22), (56, 32, 20)), f=(0.78, 0.93), s=(0.9, 1.3), gap=12.0, arc=(0.12 * math.pi, 0.88 * math.pi))


# ---------------------------------------------------------------------------------- SW gap: THE WHALE'S BONES
def whale_isle():
    """The great whale's bones: a skeleton as long as the island arching out of the snow, lanterns hung under its ribs, a path through."""
    rng = random.Random(3603)
    I = Isle("Whale", -632.0, 283.0, 88.0, 76.0, 38.0, 118.0, rng, "Whale")
    snow_isle(I, icicles=10, drifts=8)
    reg, el, key = I.reg, "Town", "paint_bone"

    turn = Rz(0.62)  # its head toward the arena: from there the ribs show as bows, not as a fence
    SK = I.M @ T(11.0, 8.0, I.surf(0, 0) - 1.0) @ turn

    def spine(t):  # t 0 at the neck .. 1 at the tail's end, along local x, head to -x
        z = 54.0 - 46.0 * (t - 0.3) ** 2 - (9.0 * ((0.16 - t) / 0.16) ** 2 if t < 0.16 else 0.0) if t < 0.5 else 52.16 - 88.0 * (t - 0.5) - 20.0 * (t - 0.5) ** 2
        return V3(-26.0 + 92.0 * t, 5.0 * math.sin(t * 3.0), max(z, 4.5) + (12.0 * ((t - 0.86) / 0.14) ** 2 if t > 0.86 else 0.0))

    n = 24
    for k in range(n):
        t = k / (n - 1)
        p, q = spine(t), spine(min(1.0, t + 0.02)) if t < 1 else spine(1.0) + V3(1, 0, 1)
        d = q - p
        ang, sz = math.atan2(d.y, d.x), 7.4 * (1.0 - 0.6 * t)
        b_ = SK @ T(*p) @ Rz(ang) @ Ry(-math.atan2(d.z, math.hypot(d.x, d.y)))
        place(el, key, cone(sz * 0.64, 3.4 - t, 7, r2=sz * 0.58), b_ @ Ry(math.pi / 2) @ T(0, 0, -1.6), reg)  # the vertebra
        place(el, key, bbox((2.0, 1.4, sz * 1.5), 0.0, (0.7, 0.5)), b_ @ T(0, 0, sz * 0.3) @ Ry(0.24), reg)  # its fin
        for s in (-1, 1):
            place(el, key, bbox((1.6, sz * 0.95, 1.1), 0.0), b_ @ T(0, s * sz * 0.75, -0.4) @ Rx(-s * 0.25), reg)
        if k % 4 == 1:
            place(el, "snow_top", flatlump(sz * 0.66, rng, squash=0.5), b_ @ T(0, 0, sz * 0.5), reg)
    for k in range(9):  # the ribs: bowed out from the spine, their feet in the snow, sweeping back
        t = 0.05 + k * 0.058
        p = spine(t)
        w = 25.0 * (1.0 - 0.9 * (t - 0.24) ** 2 / 0.06 * 0.32)
        zc, zr = p.z * 0.45, p.z * 0.55
        for s in (-1, 1):
            pts, rad = [], []
            for j in range(11):
                a = math.pi / 2 - j / 10 * (math.pi / 2 + 0.98)
                pts.append((p.x + 1.0 + 9.0 * (j / 10) ** 1.5, p.y + s * w * math.cos(a), zc + zr * math.sin(a)))
                rad.append(1.3 + 0.75 * math.sin(math.pi * min(1.0, j / 10 + 0.12)))
            b_ = bmesh.new()
            tube(b_, pts, rad, sides=5)
            place(el, key, b_, SK, reg)
    # the skull: long and flat (an arched one read as an elephant), one carved body; the lower jaw two great bows lying on the snow
    s0 = spine(0.0)
    sk = SK @ T(s0.x, s0.y, 0.0)
    up = [((-5, 0, 37), (11, 17, 10)), ((-2, 0, 30), (8, 19, 8))]
    for q in range(9):  # the beak: wide and thin, tapering and dipping to its tip
        k = q / 8
        up.append(((-12 - 44 * k, 0, 38.5 - 15.0 * k ** 1.5), (7.0, 14.5 * (1 - k) ** 0.75 + 2.0, 4.8 - 2.6 * k)))
    place(el, key, carved(up, [([(-4, s * 15, 34), (-16, s * 17, 33), (-28, s * 11, 34)], [4.4, 3.0, 2.4]) for s in (-1, 1)], 560, 1.6), sk, reg)
    for s in (-1, 1):
        b_ = bmesh.new()
        tube(b_, [(2, s * 18, 27), (-8, s * 24, 13), (-24, s * 24, 6), (-42, s * 15, 5), (-57, s * 2.0, 8)], [3.2, 4.2, 3.9, 3.2, 2.0], sides=6)
        place(el, key, b_, sk, reg)
    place(el, "snow_top", flatlump(11.0, rng, squash=0.3), sk @ T(-7.0, 0, 46.0), reg)
    place(el, "snow_top", flatlump(7.5, rng, squash=0.26), sk @ T(-26.0, 0, 40.5), reg)
    tail = spine(1.0)
    for s in (-1, 1):  # the tail's flukes, lifted against the sky
        f = bmesh.new()
        pts = [(0, 0, 0), (8, 0, 5), (22, 0, 17), (25, 0, 26), (13, 0, 21), (2, 0, 12)]
        fr = [f.verts.new((x, -1.1, z_)) for x, _, z_ in pts]
        bk = [f.verts.new((x, 1.1, z_)) for x, _, z_ in pts]
        f.faces.new(fr)
        f.faces.new(list(reversed(bk)))
        for i in range(6):
            f.faces.new((fr[i], bk[i], bk[(i + 1) % 6], fr[(i + 1) % 6]))
        if s < 0:
            bmesh.ops.reverse_faces(f, faces=f.faces[:])
        bmesh.ops.triangulate(f, faces=f.faces[:])
        place(el, key, f, SK @ T(*tail) @ Rz(-0.62) @ Matrix.Diagonal((s, 1, 1, 1)), reg)
    # what the harbour made of it: a path through, lanterns under the ribs, a little red hut, a sled
    lane(I, [(22, -68), (18, -40), (10, -10), (-2, 22), (-16, 56)], 8.0, reg)
    for u, v in ((14.0, -62.0), (28.0, -50.0), (-34.0, -58.0), (-60.0, -32.0), (64.0, -8.0)):
        place(el, "bark", rod(V3(0, 0, -1), V3(0, 0, 9.0), 0.45, 4), I.M @ T(u, v, I.surf(u, v)), reg)
        lantern(el, I.M @ T(u, v, I.surf(u, v) + 9.0), 3.0, reg)
    for t, d in ((0.04, 8.0), (0.13, 13.0), (0.22, 17.0), (0.31, 16.0), (0.4, 13.0), (0.49, 9.0), (0.62, 6.0)):
        p = spine(t)
        place(el, "bark_tar", rod(V3(p.x, p.y, p.z - 2), V3(p.x, p.y, p.z - d), 0.16, 3), SK, reg)
        place(el, "glass_lit", bbox((4.6, 4.6, 5.4), 0.0), SK @ T(p.x, p.y, p.z - d - 5.4), reg)
        place(el, "paint_navy", bbox((5.6, 5.6, 1.3), 0.0, (0.5, 0.5)), SK @ T(p.x, p.y, p.z - d), reg)
        life("lamp", p=SK @ V3(p.x, p.y, p.z - d - 2.0), reg=reg)
    x, z = I.xz(50.0, -34.0)
    harbour_house(x, z, I.yaw + 0.35, 14.0, 15.0, 9.5, 0.0, rng, "paint_red", reg, storeys=1, side_windows=False)
    sled(I, 34.0, -54.0, 0.4, rng, reg)
    outcrops(I, 5, rng, reg, f=(0.74, 0.9), size=(7.0, 12.0))
    pines_on(I, 8, rng, reg, avoid=((-40, -22, 34), (0, 0, 36), (30, 26, 28), (54, 40, 24), (50, -34, 18)), f=(0.7, 0.93), s=(0.9, 1.3), gap=13.0, arc=(0.3 * math.pi, 1.02 * math.pi))


# ---------------------------------------------------------------------------------- NW gap: THE HOT SPRING
def spring_isle():
    """The hot spring: steaming pools stepping down a rock, a big red bath-house on posts over the top pool, lanterns, low rails."""
    rng = random.Random(3604)
    I = Isle("Spring", -679.0, -234.0, 82.0, 74.0, 62.0, 120.0, rng, "Spring")
    snow_isle(I, icicles=10, drifts=7)
    reg, el = I.reg, "Town"
    # three pools, each on its own ring of rock: the top one at the back
    pools = ((4.0, 10.0, 20.0, 26.0, 17.0), (-16.0, -22.0, 11.5, 22.0, 15.0), (18.0, -42.0, 4.5, 24.0, 13.0))  # u, v, height, half across, half deep
    for k, (u, v, h, ru, rv) in enumerate(pools):
        y = I.surf(u, v)
        pm = I.M @ T(u, v, y)
        for j in range(15 - k):  # the ring of stones
            a = j / (15 - k) * math.tau + rng.uniform(-0.08, 0.08)
            s = rng.uniform(0.85, 1.15)
            cb = chunk((12.0 * s, 10.0 * s, h + 13.0 + rng.uniform(0, 3.0)), rng, cuts=7, bevel=0.0)
            top = max(cb.verts, key=lambda q: q.co.z).co.copy()
            st = pm @ T(math.cos(a) * (ru + 4.0), math.sin(a) * (rv + 4.0), -7.5) @ Rz(a)
            place("Island", "stone_granite", cb, st, reg)
            if rng.random() < 0.55:
                place(el, "snow_top", flatlump(rng.uniform(2.6, 4.0), rng, squash=0.4), st @ T(top.x * 0.6, top.y * 0.6, top.z - 1.2), reg)
        place("Island", "stone_granite", cone(1.0, h + 2.0, 16, r2=0.98), pm @ T(0, 0, -4.0) @ Matrix.Diagonal((ru + 1.0, rv + 1.0, 1, 1)), reg)
        place(el, "ice_spring", disc(1.0, 1.2, 20), pm @ T(0, 0, h - 2.6) @ Matrix.Diagonal((ru + 1.5, rv + 1.5, 1, 1)), reg)
        life("steam", p=pm @ V3(0, 0, h - 1.0), rx=ru, rz=rv, reg=reg)
    for (u0, v0, h0, _a, r0), (u1, v1, h1, _b, r1) in zip(pools, pools[1:]):  # the water running from pool to pool
        d = V3(u1 - u0, v1 - v0, 0).normalized()
        a = V3(u0, v0, 0) + d * (r0 + 1.0)
        b = V3(u0, v0, 0) + d * (r0 + 8.5)
        w = bmesh.new()
        nx = V3(-d.y, d.x, 0) * 4.2
        ya, yb = I.surf(u0, v0) + h0 - 0.8, I.surf(u1, v1) + h1 - 1.6
        rows = [(a, ya), (a.lerp(b, 0.55), ya - 0.8), (a.lerp(b, 0.8), (ya + yb) / 2), (b, yb)]
        vv = [[w.verts.new((c.x + nx.x * q * (1 + 0.16 * i), c.y + nx.y * q * (1 + 0.16 * i), z_)) for q in (-1, 0, 1)] for i, (c, z_) in enumerate(rows)]
        for r0_, r1_ in zip(vv, vv[1:]):
            for i in range(2):
                w.faces.new((r0_[i], r0_[i + 1], r1_[i + 1], r1_[i]))
        bmesh.ops.solidify(w, geom=w.faces[:], thickness=1.6)
        bmesh.ops.recalc_face_normals(w, faces=w.faces[:])
        bmesh.ops.triangulate(w, faces=w.faces[:])
        place(el, "ice_spring", w, I.M, reg)
    for u, v, h in ((-34.0, 2.0, 22.0), (40.0, 4.0, 22.0), (-42.0, -30.0, 13.0), (6.0, -8.0, 13.0), (-8.0, -56.0, 6.0), (46.0, -48.0, 6.0), (26.0, -60.0, 6.0)):
        place(el, "bark", rod(V3(0, 0, -2), V3(0, 0, h + 7.0), 0.5, 4), I.M @ T(u, v, I.surf(u, v)), reg)
        lantern(el, I.M @ T(u, v, I.surf(u, v) + h + 7.0), 3.2, reg)
    # the bath-house behind the top pool: a red hall on a stone foot, a porch on posts, a steep roof and a lantern tower that lets the steam out
    hu, hv = 4.0, 44.0
    y = I.surf(hu, hv)
    m = I.M @ T(hu, hv, y)
    w, d, h = 58.0, 20.0, 15.0
    place(el, "stone_wall", bbox((w + 3, d + 3, 26.0), 0.5, (0.98, 0.98)), m @ T(0, 0, -6.0), reg)
    f = m @ T(0, 0, 20.0)
    place(el, "paint_red", bbox((w, d, h), 0.0), f, reg)
    place(el, "paint_white", bbox((w + 1.2, d + 1.2, 1.2), 0.3), f @ T(0, 0, h - 0.9), reg)
    for s in (-1, 1):
        for q in (-1, 1):
            place(el, "paint_white", bbox((1.4, 1.4, h), 0.0), f @ T(s * w / 2, q * d / 2, 0), reg)
    for k in range(6):
        if k in (2, 3):
            continue
        _window(el, f, -w / 2 + 5.5 + k * 9.4, 4.6, d / 2, 4.2, 5.4, reg)
    place(el, "paint_navy", bbox((9.0, 0.8, 9.0), 0.0), f @ T(0, -d / 2 - 0.2, 0.3), reg)
    place(el, "paint_white", bbox((11.0, 1.3, 1.2), 0.0), f @ T(0, -d / 2 - 0.35, 9.3), reg)
    place(el, "bark_plank", bbox((w + 6.0, 12.0, 1.0), 0.0), f @ T(0, -d / 2 - 6.0, -0.9), reg)  # the porch
    for k in range(8):
        px = -w / 2 - 1.0 + k * (w + 2.0) / 7
        place(el, "bark", bbox((1.2, 1.2, 31.0), 0.0), f @ T(px, -d / 2 - 11.0, -20.0), reg)
        if k < 7:
            place(el, "bark", bbox(((w + 2.0) / 7, 0.5, 0.7), 0.0), f @ T(px + (w + 2.0) / 14, -d / 2 - 11.0, 3.4), reg)
        if k % 2:
            place(el, "glass_lit", bbox((1.9, 1.9, 2.6), 0.0), f @ T(px, -d / 2 - 12.4, 6.6), reg)
    place(el, "stone_slate", bbox((w + 6.0, 15.5, 1.0), 0.2), f @ T(0, -d / 2 - 5.6, 13.0) @ Rx(0.3), reg)
    place(el, "snow_top", bbox((w + 5.0, 14.4, 1.8), 0.6), f @ T(0, -d / 2 - 5.2, 14.0) @ Rx(0.3), reg)
    WALLS_KEY[0] = "paint_red"
    _roof(el, f @ Rz(math.pi / 2), d, w, h, d * 0.62, rng, reg, over_l=2.4, over_d=2.0)
    lt = f @ T(0, 0, h + d * 0.62 - 3.4)  # the lantern tower
    place(el, "paint_white", bbox((13.0, 9.0, 9.0), 0.2), lt, reg)
    for s in (-1, 1):
        for q in (-1, 0, 1):
            place(el, "bark_door", bbox((2.6, 0.5, 4.6), 0.0), lt @ T(q * 3.8, s * 4.6, 3.0), reg)
    _roof(el, lt @ Rz(math.pi / 2), 9.0, 13.0, 9.0, 6.4, rng, reg, over_l=1.8, over_d=1.6, icicles=False)
    life("steam", p=lt @ V3(0, 0, 16.0), rx=3.0, rz=2.0, reg=reg)
    for u, v, k in ((-40.0, -40.0, 0), (44.0, -20.0, 1), (-44.0, 4.0, 1)):
        x, z = I.xz(u, v)
        lamp_post(x, z, rng, reg)
    outcrops(I, 6, rng, reg, f=(0.72, 0.9), size=(8.0, 15.0))
    pines_on(I, 10, rng, reg, avoid=((4, 10, 34), (-16, -22, 30), (18, -42, 32), (hu, hv, 36), (-40, -40, 8), (44, -20, 8)), f=(0.6, 0.93), s=(0.9, 1.4), gap=12.0, arc=(-0.02 * math.pi, 1.02 * math.pi))


# ---------------------------------------------------------------------------------- beyond the bay: THE SKI JUMP
def jump_isle():
    """The ski jump: a snowy mountain, a tall timber in-run on trestles, the red judges' tower, a snow landing hill, flags down both sides."""
    rng = random.Random(3605)
    I = Isle("Jump", 590.0, -703.0, 112.0, 100.0, 66.0, 140.0, rng, "Jump")
    snow_isle(I, icicles=9, drifts=7)
    reg, el = I.reg, "Town"
    g = I.surf(0, 20)
    # the mountains behind
    for u, v, r_, h in ((-30.0, 42.0, 62.0, 168.0), (36.0, 50.0, 50.0, 122.0), (-76.0, 30.0, 28.0, 66.0)):
        mountain(I.M @ T(u, v, g - 8.0) @ Rz(rng.uniform(0, 6)), r_, h, rng, reg)
    # the in-run: from the start house (right, high) to the table (middle), across the view
    v0 = -14.0
    run = [(78.0, 150.0), (58.0, 112.0), (38.0, 80.0), (20.0, 60.0), (6.0, 53.0), (-4.0, 52.0)]  # (u, height)
    W2 = 8.5
    for (u0, h0), (u1, h1) in zip(run, run[1:]):
        b = bmesh.new()
        for dz0, dz1, yy in ((0.0, -3.2, W2),):
            top = [b.verts.new((u, v0 + s * yy, g + h + dz0)) for (u, h) in ((u0, h0), (u1, h1)) for s in (-1, 1)]
            low = [b.verts.new((u, v0 + s * yy, g + h + dz1)) for (u, h) in ((u0, h0), (u1, h1)) for s in (-1, 1)]
            for q in ((top[0], top[1], top[3], top[2]), (low[0], low[2], low[3], low[1]), (top[0], top[2], low[2], low[0]), (top[1], low[1], low[3], top[3]), (top[0], low[0], low[1], top[1]), (top[2], top[3], low[3], low[2])):
                b.faces.new(q)
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        bmesh.ops.triangulate(b, faces=b.faces[:])
        place(el, "bark_plank", b, I.M, reg)
        s_ = bmesh.new()  # the snow track
        q = [s_.verts.new((u, v0 + s * (W2 - 1.6), g + h + 0.5)) for (u, h) in ((u0, h0), (u1, h1)) for s in (-1, 1)]
        s_.faces.new((q[0], q[1], q[3], q[2]))
        _orient_up(s_)
        place(el, "snow_top", s_, I.M, reg)
        for s in (-1, 1):
            b = bmesh.new()  # a solid red side with a white cap: one strong line against the sky
            q = [[b.verts.new((u, v0 + s * (W2 + o), g + h + z_)) for u, h in ((u0, h0), (u1, h1))] for o, z_ in ((0.1, -3.4), (0.1, 4.6), (0.9, 4.6), (0.9, -3.4))]
            for i in range(4):
                a_, c_ = q[i], q[(i + 1) % 4]
                b.faces.new((a_[0], a_[1], c_[1], c_[0]))
            b.faces.new([w[0] for w in q])
            b.faces.new([w[1] for w in reversed(q)])
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            bmesh.ops.triangulate(b, faces=b.faces[:])
            place(el, "paint_red", b, I.M, reg)
            place(el, "paint_white", rod(V3(u0, v0 + s * (W2 + 0.5), g + h0 + 5.0), V3(u1, v0 + s * (W2 + 0.5), g + h1 + 5.0), 0.8, 4), I.M, reg)
    for u, h in ((78.0, 150.0), (58.0, 112.0), (38.0, 80.0), (20.0, 60.0), (0.0, 52.0)):  # the trestles
        for s in (-1, 1):
            foot = v0 + s * (W2 + h * 0.07)
            place(el, "bark_log", rod(V3(u, foot, I.surf(u, foot) - 3), V3(u, v0 + s * (W2 - 0.6), g + h - 2.0), 1.8, 5), I.M, reg)
        n = max(1, int(h / 26))
        for k in range(n):
            z0, z1 = g + (h - 4) * k / n, g + (h - 4) * (k + 1) / n
            w0, w1 = W2 + h * 0.07 * (1 - k / n), W2 + h * 0.07 * (1 - (k + 1) / n)
            place(el, "bark_log", rod(V3(u, v0 - w0, z0), V3(u, v0 + w1, z1), 0.6, 4), I.M, reg)
            place(el, "bark_log", rod(V3(u, v0 + w0, z0), V3(u, v0 - w1, z1), 0.6, 4), I.M, reg)
    hs = list(zip(((78.0, 150.0), (58.0, 112.0), (38.0, 80.0), (20.0, 60.0)), ((58.0, 112.0), (38.0, 80.0), (20.0, 60.0), (0.0, 52.0))))
    for (u0, h0), (u1, h1) in hs:  # the long braces seen from the arena
        for s in (-1, 1):
            place(el, "bark_log", rod(V3(u0, v0 + s * (W2 + h0 * 0.04), g + h0 * 0.42), V3(u1, v0 + s * W2, g + h1 - 4.0), 1.0, 4), I.M, reg)
            place(el, "bark_log", rod(V3(u0, v0 + s * (W2 + h0 * 0.05), g + h0 * 0.36), V3(u1, v0 + s * (W2 + h1 * 0.06), g + 4.0), 1.0, 4), I.M, reg)
    for (u0, h0), (u1, h1) in zip(run, run[1:]):
        for k in range(3):
            u, h = u0 + (u1 - u0) * k / 3, h0 + (h1 - h0) * k / 3
            place(el, "glass_lit", bbox((2.6, 1.0, 2.6), 0.0), I.M @ T(u, v0 - W2 - 1.4, g + h), reg)
    st = I.M @ T(84.0, v0, g + 148.0)  # the start house
    place(el, "paint_navy", bbox((16.0, 16.0, 13.0), 0.0), st @ T(0, 0, 1.5), reg)
    place(el, "bark_plank", bbox((19.0, 19.0, 1.6), 0.2), st, reg)
    place(el, "glass_lit", bbox((10.0, 16.6, 4.4), 0.0), st @ T(0, 0, 7.0), reg)
    place(el, "bark_door", bbox((1.0, 7.0, 9.0), 0.0), st @ T(-7.8, 0, 1.6), reg)
    WALLS_KEY[0] = "paint_navy"
    _roof(el, st, 16.0, 16.0, 14.5, 8.0, rng, reg, over_l=1.8, over_d=1.6)
    place(el, "bark_log", rod(V3(90.0, v0 - 8.0, I.surf(90, v0) - 3), V3(90.0, v0 - 7.0, g + 149.0), 1.3, 5), I.M, reg)
    place(el, "bark_log", rod(V3(90.0, v0 + 8.0, I.surf(90, v0) - 3), V3(90.0, v0 + 7.0, g + 149.0), 1.3, 5), I.M, reg)
    place(el, "paint_white", rod(V3(84.0, v0, g + 168.0), V3(84.0, v0, g + 186.0), 0.4, 4), I.M, reg)
    pennant(I.M @ T(84.0, v0, g + 166.0), 20.0, reg)
    # the landing hill: a snow bank from under the table down to the left, lines of flags
    lb = bmesh.new()
    prof = [(-6.0, 44.0), (-20.0, 38.0), (-40.0, 22.0), (-62.0, 8.0), (-84.0, 1.5)]
    rows = []
    for u, h in prof:
        rows.append([lb.verts.new((u, v0 + y_, I.surf(u, v0 + y_) + z_ - 1.0)) for y_, z_ in ((-19 - h * 0.18, -3.0), (-12.0, h), (0.0, h + 0.5), (12.0, h), (19 + h * 0.18, -3.0))])
    back = [lb.verts.new((6.0, v0 + y_, I.surf(6.0, v0 + y_) - 4.0)) for y_ in (-22.0, -12.0, 0.0, 12.0, 22.0)]
    for r0, r1 in zip([back] + rows, rows):
        for i in range(4):
            lb.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    _orient_up(lb)
    place("Island", "snow_top", lb, I.M, reg)
    for k, (u, h) in enumerate(((-20.0, 38.0), (-32.0, 28.5), (-44.0, 19.5), (-56.0, 12.0), (-68.0, 6.4))):
        for s in (-1, 1):
            pm = I.M @ T(u, v0 + s * 10.6, I.surf(u, v0) + h - 1.4)
            place(el, "paint_white", rod(V3(0, 0, 0), V3(0, 0, 10.0), 0.3, 4), pm, reg)
            pennant(pm, 10.4, reg, key=("paint_red", "paint_mustard", "paint_teal")[k % 3])
    # the judges' tower beside the landing
    tu, tv = -34.0, v0 - 40.0
    jm = I.M @ T(tu, tv, I.surf(tu, tv))
    for k in range(4):
        z0 = 1.0 + k * 11.0
        place(el, "paint_red", bbox((13.0, 13.0, 9.6), 0.0), jm @ T(0, 0, z0), reg)
        place(el, "paint_white", bbox((15.0, 15.0, 1.3), 0.2), jm @ T(0, 0, z0 + 9.6), reg)
        for a in range(4):
            place(el, "glass_lit", bbox((7.0, 0.6, 3.0), 0.0), jm @ Rz(a * math.pi / 2) @ T(0, -6.6, z0 + 4.0), reg)
    place(el, "stone_wall", bbox((15.0, 15.0, 8.0), 0.3), jm @ T(0, 0, -6.6), reg)
    place(el, "paint_navy", cone(11.0, 10.0, 4), jm @ T(0, 0, 45.4) @ Rz(math.pi / 4), reg)
    place(el, "snow_top", cone(8.0, 7.2, 4), jm @ T(0, 0, 48.8) @ Rz(math.pi / 4), reg)
    for u, v, key in ((10.0, -62.0, "paint_mustard"), (44.0, -60.0, "paint_teal")):
        x, z = I.xz(u, v)
        harbour_house(x, z, I.yaw + rng.uniform(-0.2, 0.2), 15.0, 16.0, 10.0, 0.0, rng, key, reg, storeys=1, side_windows=False)
    pines_on(I, 12, rng, reg, avoid=((10, -62, 18), (44, -60, 18), (tu, tv, 18), (-40, v0, 44), (20, v0, 26), (60, v0, 26), (84, v0, 20)), f=(0.55, 0.93), s=(1.0, 1.6), gap=14.0)


# ---------------------------------------------------------------------------------- beyond the camp: THE ICE CARVERS' BEAR
def bear_isle():
    """The ice carvers' yard: a standing bear a hundred studs high cut from blue ice, the scaffold still up one side, blocks waiting."""
    rng = random.Random(3606)
    I = Isle("Bear", 447.0, 663.0, 94.0, 84.0, 46.0, 126.0, rng, "Bear")
    snow_isle(I, icicles=10, drifts=7)
    reg, el, key = I.reg, "Town", "ice_berg"
    bu, bv = -6.0, 14.0
    y = I.surf(bu, bv)
    m = I.M @ T(bu, bv, y + 7.0) @ Rz(0.18)
    place(el, key, bbox((62.0, 50.0, 10.0), 0.8, (0.94, 0.94)), I.M @ T(bu, bv, y - 2.0) @ Rz(0.18), reg)  # the block it stands on

    masses = [((0, 4, 24), (25, 21, 22)), ((0, 2, 44), (25, 21, 26)), ((0, 3, 66), (22.5, 17, 19)), ((0, 0, 82), (14.5, 13.5, 13)), ((0, -5, 97), (15, 13.5, 12.5)), ((0, -18, 92.5), (7.6, 9.5, 6.4))]
    for s in (-1, 1):
        masses += [((s * 11.5, 1, 108.5), (5.2, 3.6, 5.4)), ((s * 14.5, -4, 13), (11.5, 14, 15)), ((s * 15.5, -16, 4.5), (9.5, 12, 6.0))]
    masses += [((-35, -9, 107), (9.8, 7.6, 9.8)), ((15, -23, 55), (8.6, 8.2, 8.6))]
    arms = [([(-17, 1, 74), (-31, -3, 83), (-35, -8, 103)], [10.5, 9.6, 8.6]), ([(17, 1, 74), (29, -8, 63), (17, -21, 55)], [10.5, 9.6, 8.4])]  # one paw up in greeting, one to its chest
    place(el, key, carved(masses, arms, 1500, 2.2), m, reg)
    place(el, "bark_tar", lump(2.7, rng, squash=0.8, jitter=0.04, subdiv=1, flat_bottom=0.0), m @ T(0, -27.0, 94.5), reg)
    for s in (-1, 1):
        place(el, "bark_tar", lump(1.9, rng, squash=1.0, jitter=0.04, subdiv=1, flat_bottom=0.0), m @ T(s * 6.2, -17.0, 100.0), reg)
    b = bmesh.new()  # the fish it holds
    tube(b, [(-12, 0, -7), (-5, 0, -2), (4, 0, 2), (12, 0, 4), (17, 0, 5)], [0.8, 4.0, 4.6, 2.4, 0.8], sides=7)
    place(el, "ice_icicle", b, m @ T(8.0, -32.0, 54.0), reg)
    place(el, "ice_icicle", bbox((1.4, 2.0, 8.0), 0.0), m @ T(25.0, -32.0, 55.5) @ Ry(0.35), reg)
    place(el, "snow_top", flatlump(8.5, rng, squash=0.34), m @ T(0, -3, 109.0), reg)
    for s in (-1, 1):
        place(el, "snow_top", flatlump(8.0, rng, squash=0.3), m @ T(s * 15.0, 1, 83.0), reg)
    # the scaffold: round its right side, six floors, ladders
    fl = [0.0, 17.0, 34.0, 51.0, 68.0, 85.0]
    posts = [(30.0, -26.0), (46.0, -26.0), (46.0, 0.0), (46.0, 24.0), (30.0, 24.0), (14.0, -26.0)]
    for px, py in posts:
        place(el, "bark_log", rod(V3(px, py, -10), V3(px, py, 100.0 if px > 20 else 70.0), 0.85, 5), m, reg)
    for h in fl[1:]:
        place(el, "bark_plank", bbox((15.0, 50.0, 0.9), 0.0), m @ T(38.5, -1.0, h), reg)
        if h < 70:
            place(el, "bark_plank", bbox((32.0, 8.0, 0.9), 0.0), m @ T(30.0, -27.0, h), reg)
        place(el, "bark_log", rod(V3(46.4, -26, h + 5), V3(46.4, 24, h + 5), 0.4, 4), m, reg)
        place(el, "snow_top", bbox((5.0, 46.0, 0.8), 0.3), m @ T(43.0, -1.0, h + 0.9), reg)
    for k, h in enumerate(fl[1:]):
        lantern(el, m @ T(47.0 if k % 2 else 31.0, -29.0, h + 2.0), 3.4, reg)
    for u, v in ((-38.0, -34.0), (26.0, -36.0), (-64.0, 8.0)):  # fire baskets
        fm_ = I.M @ T(u, v, I.surf(u, v))
        for k in range(3):
            a = k * math.tau / 3
            place(el, "bark_tar", rod(V3(math.cos(a) * 2.4, math.sin(a) * 2.4, -1), V3(math.cos(a) * 1.2, math.sin(a) * 1.2, 6.5), 0.3, 4), fm_, reg)
        place(el, "bark_tar", cone(2.0, 2.4, 7, r2=3.0), fm_ @ T(0, 0, 6.0), reg)
        place(el, "glass_lit", lump(3.0, rng, squash=1.1, jitter=0.2, subdiv=1, flat_bottom=0.2), fm_ @ T(0, 0, 8.6), reg)
    for k, h in enumerate(fl[:-1]):
        a, b = (-22.0, 18.0) if k % 2 else (18.0, -22.0)
        place(el, "bark_log", rod(V3(46.4, a, h), V3(46.4, b, h + 17.0), 0.45, 4), m, reg)  # the brace
        for s in (-1, 1):  # the ladder, on the side to the arena
            place(el, "bark", rod(V3(38.0 + s * 1.4, -31.4, h), V3(38.0 + s * 1.4, -29.6, h + 17.0), 0.3, 4), m, reg)
        for r_ in range(5):
            place(el, "bark", rod(V3(36.6, -31.4 + 0.36 * r_, h + 1.8 + r_ * 3.4), V3(39.4, -31.4 + 0.36 * r_, h + 1.8 + r_ * 3.4), 0.22, 3), m, reg)
    place(el, "bark_log", rod(V3(38, -1, 85), V3(38, -1, 116), 1.0, 5), m, reg)  # the hoist on top, a block on its rope
    place(el, "bark_log", rod(V3(38, -1, 113), V3(62, -14, 118), 0.8, 5), m, reg)
    mover("BearBlock", "block", m @ T(61, -13.5, 117.6))  # the rope and its ice block swing from the jib's end
    mplace("BearBlock", el, "bark_tar", rod(V3(61, -13.5, 117.6), V3(61, -13.5, 74.0), 0.18, 3), m, reg)
    mplace("BearBlock", el, key, bbox((9.0, 9.0, 8.0), 0.4), m @ T(61, -13.5, 66.0), reg)
    DATA["bear_hoist"] = {"top": _j(m @ V3(61, -13.5, 117.6)), "drop": 43.6}
    # the yard: blocks waiting, a small fish and a penguin already done, the carvers' tent, a sled
    for u, v, n in ((-58, -18, 3), (-46, -44, 2), (40, -56, 3), (62, -22, 2)):
        for k in range(n):
            place(el, key, bbox((10.0, 8.0, 7.0), 0.4), I.M @ T(u + (k % 2) * 11.0, v + (k // 2) * 3.0, I.surf(u, v) + (7.0 if k == 2 else 0.0) - 0.5) @ Rz(rng.uniform(-0.2, 0.2)), reg)
    fm = I.M @ T(-22.0, -52.0, I.surf(-22, -52))
    place(el, key, bbox((11.0, 8.0, 4.0), 0.3), fm, reg)
    b = bmesh.new()
    tube(b, [(-7, 0, 9), (-1, 0, 14), (5, 0, 12), (8, 0, 8)], [0.6, 3.6, 3.2, 0.8], sides=7)
    place(el, key, b, fm, reg)
    place(el, key, bbox((1.0, 6.0, 7.0), 0.0), fm @ T(-8.0, 0, 5.0) @ Ry(-0.5), reg)
    pm = I.M @ T(10.0, -54.0, I.surf(10, -54) - 1.6)
    place(el, key, bbox((8.0, 8.0, 3.0), 0.3), pm, reg)
    place(el, key, lump(1.0, rng, squash=1.0, jitter=0.03, subdiv=2, flat_bottom=0.0), pm @ T(0, 0, 5.0) @ Matrix.Diagonal((4.2, 4.0, 7.4, 1)), reg)
    place(el, key, lump(3.0, rng, squash=1.0, jitter=0.03, subdiv=2, flat_bottom=0.0), pm @ T(0, 0, 12.4), reg)
    place(el, key, cone(1.0, 3.4, 5), pm @ T(0, -2.6, 12.4) @ Rx(math.pi / 2), reg)
    for u, v, col in ((-50.0, 34.0, "paint_teal"), (58.0, 22.0, "paint_red")):
        tm = I.M @ T(u, v, I.surf(u, v)) @ Rz(rng.uniform(-0.4, 0.4))
        for s in (-1, 1):
            place(el, col, bbox((18.0, 13.0, 0.7), 0.0), tm @ T(0, s * 4.6, 4.6) @ Rx(-s * 0.785) @ T(0, 0, -0.35), reg)
        place(el, "snow_top", bbox((18.4, 3.0, 1.2), 0.4), tm @ T(0, 0, 8.9), reg)
    sled(I, 26.0, -66.0, 0.2, rng, reg)
    pines_on(I, 10, rng, reg, avoid=((bu, bv, 54), (-50, 34, 16), (58, 22, 16), (-58, -18, 18), (62, -22, 18)), f=(0.68, 0.93), s=(0.9, 1.5), gap=13.0, arc=(0.05 * math.pi, 0.95 * math.pi))


MORE = {"Iceberg": iceberg_isle, "Fair": fair_isle, "Whale": whale_isle, "Spring": spring_isle, "Jump": jump_isle, "Bear": bear_isle}
