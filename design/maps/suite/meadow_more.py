"""THE GRASS MAP's SIX NEW ISLANDS (M4, 2026-12-11; the owner's "Keep all six" on `Grass map sheets/1 THE PLAN ...`), each one
idea in the map's own story (farm country in the sky on a fair day), each TALL, COLOURED or made to MOVE later, so it reads through
the pale haze from the floor 470 to 630 studs away:

    A Barn        the red barn: a big red barn, a tall silo, a weather vane, hay
    B Kites       kite hill: a bare hill, six big kites (30 to 44 studs wide) high on their strings, streamer poles
    C Sunflowers  the sunflower rise: giant sunflowers in terraces, all facing the arena, a scarecrow
    D Watermill   the watermill: a wheel on a stream that pours off the edge
    E Stones      the standing stones: a ring of tall old stones on a mound
    F Maypole     the maypole green: a tall maypole with its ribbons, bunting, tents

meadow.py runs this file inside its own namespace (`--next`, after pack()), so every helper of it is at hand: ISLE, H, W, T, vput,
add, bbox, ring_prism, annulus, tube, lump, chunk, far_tree, haystack, hedge, house, facing, grp. The islands' ground and rock are
built by islands() from their rows in ISLANDS (meadow_places.NEW_FIXED). Pieces meant to MOVE later (the kites, the ribbons, the
wheel) are their own elements, so they come out as their own meshes.
A thing's local frame: x to its right, -y toward the arena (its front), z up."""

PAL.update(  # noqa: F821
    {
        "paint_barnred": (srgb(176, 58, 48), srgb(214, 96, 76), srgb(112, 36, 44)),  # noqa: F821
        "plaster_white": (srgb(242, 238, 226), srgb(255, 252, 244), srgb(176, 172, 176)),  # noqa: F821
        "cloth_red": (srgb(214, 64, 58), srgb(240, 110, 96), srgb(140, 40, 54)),  # noqa: F821
        "cloth_sky": (srgb(84, 166, 224), srgb(132, 198, 240), srgb(52, 104, 160)),  # noqa: F821
        "cloth_violet": (srgb(150, 106, 200), srgb(188, 150, 226), srgb(96, 66, 140)),  # noqa: F821
        "crop_sunflower": (srgb(246, 196, 52), srgb(255, 224, 110), srgb(190, 130, 40)),  # noqa: F821
        "crop_seed": (srgb(98, 68, 44), srgb(140, 102, 66), srgb(58, 40, 34)),  # noqa: F821
        "stone_menhir": (srgb(132, 126, 118), srgb(182, 174, 158), srgb(80, 76, 84)),  # noqa: F821
        "water_fall": (srgb(190, 226, 236), srgb(232, 246, 250), srgb(120, 176, 200)),  # noqa: F821
    }
)


def _frame(name):
    """The island's middle on its ground and the yaw that turns local -y toward the arena."""
    isl = ISLE[name]  # noqa: F821
    return isl, isl[1], isl[2], facing(isl[1], isl[2], 0.0, 0.0)  # noqa: F821


def _at(cx, cz, yaw, lx, ly):
    """Arena (x, z) of a local spot (lx to the right, ly away from the arena) of a thing at (cx, cz) turned by yaw."""
    bx = cx + lx * math.cos(yaw) - ly * math.sin(yaw)  # noqa: F821
    by = -cz + lx * math.sin(yaw) + ly * math.cos(yaw)  # noqa: F821
    return bx, -by


def _m(x, z, yaw, lift=0.0):
    return Matrix.Translation(W(x, z, H(x, z) + lift)) @ Matrix.Rotation(yaw, 4, "Z")  # noqa: F821


def _rz(a):
    return Matrix.Rotation(a, 4, "Z")  # noqa: F821


def _rx(a):
    return Matrix.Rotation(a, 4, "X")  # noqa: F821


def _ry(a):
    return Matrix.Rotation(a, 4, "Y")  # noqa: F821


def _turned(rings, n):
    b = bmesh.new()  # noqa: F821
    ring_prism(b, rings, n)  # noqa: F821
    return b


def _band(r0, r1, h0, h1, n):
    b = bmesh.new()  # noqa: F821
    annulus(b, r0, r1, h0, h1, n)  # noqa: F821
    return b


def _strip(pts, half, side):
    """A ribbon through pts (Vectors), `half` wide each way along `side`, with a face on both sides."""
    b = bmesh.new()  # noqa: F821
    side = Vector(side).normalized() * half  # noqa: F821
    for flip in (False, True):
        rows = [(b.verts.new(Vector(p) - side), b.verts.new(Vector(p) + side)) for p in pts]  # noqa: F821
        for (l0, r0), (l1, r1) in zip(rows, rows[1:]):
            b.faces.new((l1, r1, r0, l0) if flip else (l0, r0, r1, l1))
    return b


def _plate(pts):
    """A thin plate with a face on both sides (a kite's sail, a pennant). The back face sits 0.3 studs behind the front one:
    two faces on the SAME three corners did not draw in the game (the kites' sails were missing in the play test, M4)."""
    b = bmesh.new()  # noqa: F821
    f = b.faces.new([b.verts.new(Vector(p)) for p in pts])  # noqa: F821
    f.normal_update()
    back = f.normal * -0.3
    b.faces.new([b.verts.new(Vector(p) + back) for p in reversed(pts)])  # noqa: F821
    return b


def _roof(length, width, rise, over=2.0):
    """A ridge roof along local x: two slopes and two gable ends, eaves at z = 0, a little overhang."""
    b = bmesh.new()  # noqa: F821
    hx, hy = length / 2 + over, width / 2 + over
    v = [b.verts.new(c) for c in ((-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0), (-hx, 0, rise), (hx, 0, rise))]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)):
        b.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])  # noqa: F821
    return b


# --- A: the red barn ---------------------------------------------------------------------------------------------------
def barn():
    isl, cx, cz, yaw = _frame("Barn")
    rng = random.Random(411)  # noqa: F821
    R = "Barn"
    bx, bz = _at(cx, cz, yaw, -18.0, 12.0)
    m = _m(bx, bz, yaw)
    vput("Barn", "stone_wall", bbox((70.0, 44.0, 5.0), 0.6), m @ T(0, 0, -2.0), region=R)  # noqa: F821
    vput("Barn", "paint_barnred", bbox((66.0, 40.0, 30.0), 0.5, taper=(1.0, 0.96)), m @ T(0, 0, 3.0), region=R)  # noqa: F821
    # a gambrel roof: a steep lower pair and a shallow cap
    vput("Barn", "stone_slate", _roof(66.0, 40.0, 14.0, over=3.0), m @ T(0, 0, 33.0), region=R)  # noqa: F821
    vput("Barn", "stone_slate", _roof(70.0, 24.0, 10.0, over=1.0), m @ T(0, 0, 43.0), region=R)  # noqa: F821
    vput("Barn", "paint_barnred", bbox((64.0, 22.0, 11.0), 0.3, taper=(1.0, 0.55)), m @ T(0, 0, 33.0), region=R)  # noqa: F821
    # the big doors and the loft door, cream, with their braces in red
    for dx in (-9.5, 9.5):
        vput("Barn", "plaster_white", bbox((17.0, 1.6, 22.0), 0.3), m @ T(dx, -20.6, 3.0), region=R)  # noqa: F821
        for s in (-1.0, 1.0):
            vput("Barn", "paint_barnred", bbox((1.6, 0.8, 26.0), 0.0), m @ T(dx, -21.6, 14.0) @ _ry(s * 0.66) @ T(0, 0, -13.0), region=R)  # noqa: F821
    vput("Barn", "plaster_white", bbox((12.0, 1.6, 9.0), 0.3), m @ T(0, -20.4, 33.0), region=R)  # noqa: F821
    for sx in (-33.4, 33.4):  # white corner boards
        vput("Barn", "plaster_white", bbox((2.0, 41.0, 30.0), 0.2), m @ T(sx, 0, 3.0), region=R)  # noqa: F821
    # the weather vane on the ridge
    vput("Barn", "cloth_gold", bbox((0.9, 0.9, 12.0), 0.0), m @ T(20.0, 0, 52.0), region=R)  # noqa: F821
    vput("Barn", "cloth_gold", bbox((12.0, 0.8, 2.6), 0.0, taper=(0.2, 1.0)), m @ T(20.0, 0, 62.0) @ _rz(0.5), region=R)  # noqa: F821
    # the silo: tall, pale, red bands, a slate dome
    sx, sz = _at(cx, cz, yaw, 34.0, 20.0)
    ms = _m(sx, sz, yaw)
    vput("Barn", "plaster_sand", _turned([(13.0, -3.0), (13.0, 78.0)], 14), ms, region=R)  # noqa: F821
    for hb in (14.0, 34.0, 54.0, 72.0):
        vput("Barn", "paint_barnred", _band(12.6, 13.7, hb, hb + 2.4, 14), ms, region=R)  # noqa: F821
    vput("Barn", "stone_slate", _turned([(14.2, 77.0), (12.6, 84.0), (7.5, 91.0), (1.0, 95.0)], 14), ms, region=R)  # noqa: F821
    vput("Barn", "cloth_gold", bbox((1.2, 1.2, 7.0), 0.2), ms @ T(0, 0, 94.0), region=R)  # noqa: F821
    # the yard: a hedged paddock, hay, a row of trees behind
    px, pz = _at(cx, cz, yaw, 28.0, -34.0)
    hedge([_at(px, pz, yaw, a, b) for a, b in ((-26, -16), (26, -16), (26, 16), (-26, 16))], rng, closed=True, region=R)  # noqa: F821
    for lx, ly in ((-52, -30), (-38, -40), (-60, -12), (8, -44), (56, -6)):
        x, z = _at(cx, cz, yaw, lx, ly)
        haystack(x, z, rng.uniform(1.1, 1.5), rng, R)  # noqa: F821
    for lx, ly in ((-64, 30), (-46, 46), (-10, 52), (22, 54), (56, 42), (68, 14)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(3.0, 3.8), rng, region=R)  # noqa: F821


# --- B: kite hill ------------------------------------------------------------------------------------------------------
KITES = (  # local x, how far behind the hill top, height over the hill top, colour, size, turn
    (-40.0, 10.0, 156.0, "cloth_red", 2.9, 0.3),
    (8.0, 26.0, 226.0, "cloth_gold", 3.4, -0.2),
    (52.0, 4.0, 128.0, "plaster_white", 2.5, 0.5),
    (-6.0, -14.0, 98.0, "cloth_coral", 2.3, -0.4),
    (84.0, 30.0, 190.0, "cloth_violet", 3.0, 0.1),
    (-84.0, 34.0, 118.0, "cloth_gold", 2.4, -0.1),
)


KITE_PEGS = []  # each kite's peg on the hill (it sways about it), in KITES' order


def kites():
    isl, cx, cz, yaw = _frame("Kites")
    rng = random.Random(523)  # noqa: F821
    R = "Kites"
    top = H(cx, cz)  # noqa: F821
    for k, (lx, ly, up, key, s, turn) in enumerate(KITES):
        EK = "Kite%d" % (k + 1)  # its own element: the game build makes each kite one mesh
        kx, kz = _at(cx, cz, yaw, lx, ly)
        hold = Vector(W(*_at(cx, cz, yaw, lx * 0.25, ly * 0.2 - 6.0), top - 1.0 + 3.0))  # noqa: F821  (a peg near the hill top)
        mk = Matrix.Translation(W(kx, kz, top + up)) @ _rz(yaw + turn) @ _rx(-0.5)  # noqa: F821  (leaning back on the wind)
        w, h = 13.0 * s, 17.0 * s
        diamond = ((0, 0, h * 0.62), (w * 0.5, 0, 0), (0, 0, -h * 0.38), (-w * 0.5, 0, 0))
        vput(EK, key, _plate(diamond), mk, region=R)  # noqa: F821
        vput(EK, "ap_walnut", bbox((w, 0.9, 0.9), 0.0), mk @ T(0, -0.3, -0.45), region=R)  # noqa: F821  (the cross spar)
        vput(EK, "ap_walnut", bbox((0.9, 0.9, h), 0.0), mk @ T(0, -0.3, -h * 0.38), region=R)  # noqa: F821
        # the tail: bows down a sagging line
        tail = [mk @ Vector((math.sin(i * 0.9 + k) * 1.6 * s, 0, -h * 0.38 - i * 5.0 * s)) for i in range(6)]  # noqa: F821
        vput(EK, "plaster_white", _strip(tail, 0.25 * s, (1, 0, 0)), Matrix(), region=R)  # noqa: F821
        for i, p in enumerate(tail[1:]):
            vput(EK, KITES[(k + i + 1) % len(KITES)][3], _plate([(-2.2 * s, 0, 0.9 * s), (2.2 * s, 0, -0.9 * s), (2.2 * s, 0, 0.9 * s), (-2.2 * s, 0, -0.9 * s)]),  # noqa: F821
                 Matrix.Translation(p) @ _rz(yaw + turn), region=R)  # noqa: F821
        # the string, sagging from the peg to the kite
        knot = mk @ Vector((0, 0, 0))  # noqa: F821
        pts = []
        for i in range(7):
            t = i / 6
            p = hold.lerp(knot, t)
            p.z -= math.sin(t * math.pi) * up * 0.07  # noqa: F821
            pts.append(p)
        vput(EK, "plaster_white", _strip(pts, 0.22 * s, (math.cos(yaw), math.sin(yaw), 0)), Matrix(), region=R)
        KITE_PEGS.append((round(hold.x, 2), round(hold.z, 2), round(-hold.y, 2)))  # Roblox x, y, z, arena-local  # noqa: F821
    # streamer poles round the hill top, each a long pennant on the wind
    for i, key in enumerate(("cloth_gold", "cloth_red", "cloth_sky", "cloth_coral", "cloth_teal")):
        a = i / 5 * math.tau + 0.4  # noqa: F821
        x, z = cx + math.cos(a) * 30.0, cz + math.sin(a) * 26.0  # noqa: F821
        mp = _m(x, z, yaw)
        vput("Barn", "plaster_white", _turned([(0.9, -2.0), (0.6, 34.0)], 6), mp, region=R)  # noqa: F821
        fl = [(0, 0, 33.0), (0, 0, 27.0), (16.0, 0, 28.5)]
        vput("Barn", key, _plate(fl), mp @ _rz(0.25), region=R)  # noqa: F821
    # the kite flyers' hut and a few picnic rugs (flat squares of colour on the slope facing the arena)
    hx, hz = _at(cx, cz, yaw, 44.0, 22.0)
    VREGION[0] = R  # noqa: F821
    house(hx, hz, facing(hx, hz, cx, cz), 26.0, 20.0, 12.0, rng, roof="bark_thatch", walls="plaster_sand", accent="cloth_red", chimney=False, element="Village")  # noqa: F821
    VREGION[0] = ""  # noqa: F821
    for lx, ly, key in ((-26.0, -24.0, "cloth_coral"), (14.0, -30.0, "cloth_sky"), (-48.0, -8.0, "cloth_gold")):
        x, z = _at(cx, cz, yaw, lx, ly)
        vput("Barn", key, bbox((9.0, 7.0, 0.5), 0.0), _m(x, z, yaw + rng.uniform(-0.5, 0.5), 0.3), region=R)  # noqa: F821
    for lx, ly in ((-58, 20), (-40, 40), (60, -4), (30, 44)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(2.6, 3.2), rng, region=R)  # noqa: F821


# --- C: the sunflower rise -----------------------------------------------------------------------------------------------
def sunflower(x, z, yaw, s, rng, region):
    """One giant sunflower: a leaning stem, two leaves, a head turned to the arena and tipped a little up."""
    m = _m(x, z, yaw + rng.uniform(-0.25, 0.25), -1.0)
    h = 30.0 * s
    lean = rng.uniform(-0.08, 0.08)
    b = bmesh.new()  # noqa: F821
    tube(b, [(0, 0, 0), (lean * h, -0.5 * s, h * 0.55), (lean * h * 0.4, -2.0 * s, h)], [1.5 * s, 1.2 * s, 1.0 * s], sides=5, rng=rng)  # noqa: F821
    vput("Sunflowers", "leaf_treedeep", b, m, region=region)  # noqa: F821
    for side, hh in ((-1.0, 0.34), (1.0, 0.52)):
        leaf = [(0, 0, 0), (side * 7.0 * s, -1.0 * s, 2.5 * s), (side * 11.0 * s, 0, 0.5 * s), (side * 6.0 * s, 1.5 * s, -1.5 * s)]
        vput("Sunflowers", "leaf_tree", _plate(leaf), m @ T(lean * h * hh, 0, h * hh), region=region)  # noqa: F821
    mh = m @ T(lean * h * 0.4, -2.0 * s, h) @ _rx(math.pi / 2 - 0.3)  # noqa: F821  (the head's own z now points at the arena, a little up)
    vput("Sunflowers", "crop_sunflower", _turned([(10.5 * s, -0.6 * s), (11.5 * s, 0.4 * s), (9.0 * s, 1.0 * s)], 12), mh, region=region)  # noqa: F821
    vput("Sunflowers", "crop_seed", _turned([(5.6 * s, 0.6 * s), (5.0 * s, 2.2 * s), (2.5 * s, 2.9 * s)], 10), mh, region=region)  # noqa: F821
    vput("Sunflowers", "leaf_treedeep", _turned([(6.5 * s, -2.0 * s), (9.5 * s, -0.6 * s)], 8), mh, region=region)  # noqa: F821


def sunflowers():
    isl, cx, cz, yaw = _frame("Sunflowers")
    rng = random.Random(617)  # noqa: F821
    R = "Sunflowers"
    # terraces: rows across the slope that faces the arena, taller toward the back so every head shows
    for row, (ly, s) in enumerate(((-46.0, 0.8), (-30.0, 0.95), (-14.0, 1.1), (4.0, 1.25), (22.0, 1.4))):
        n = 7 - abs(row - 2)
        for i in range(n):
            lx = (i - (n - 1) / 2) * (19.0 + row) + rng.uniform(-3.0, 3.0)
            if abs(lx) < 9.0 and row == 1:
                continue  # the scarecrow's place
            x, z = _at(cx, cz, yaw, lx, ly + rng.uniform(-2.5, 2.5))
            sunflower(x, z, yaw, s * rng.uniform(0.9, 1.1), rng, R)
    # the scarecrow: a cross of poles, a coral shirt, a hay head, a hat
    x, z = _at(cx, cz, yaw, 0.0, -32.0)
    m = _m(x, z, yaw)
    vput("Barn", "ap_walnut", bbox((1.4, 1.4, 22.0), 0.2), m, region=R)  # noqa: F821
    vput("Barn", "ap_walnut", bbox((20.0, 1.2, 1.2), 0.2), m @ T(0, 0, 14.5), region=R)  # noqa: F821
    vput("Barn", "cloth_coral", bbox((9.0, 4.0, 9.0), 0.6, taper=(0.8, 0.9)), m @ T(0, 0, 8.0), region=R)  # noqa: F821
    vput("Barn", "cloth_coral", bbox((19.0, 2.6, 3.0), 0.4), m @ T(0, 0, 13.4), region=R)  # noqa: F821
    vput("Barn", "crop_hay", bbox((5.0, 5.0, 5.0), 1.0), m @ T(0, 0, 17.0), region=R)  # noqa: F821
    vput("Barn", "ap_walnut", _turned([(5.4, 21.6), (5.4, 22.2), (3.0, 22.4), (2.4, 26.0)], 8), m, region=R)  # noqa: F821
    # a tool shed and a rain barrel at the back, hay at the sides
    hx, hz = _at(cx, cz, yaw, -40.0, 40.0)
    VREGION[0] = R  # noqa: F821
    house(hx, hz, facing(hx, hz, 0.0, 0.0), 28.0, 20.0, 12.0, rng, roof="bark_moss", walls="bark_timber", accent="cloth_gold", chimney=False, element="Village")  # noqa: F821
    VREGION[0] = ""  # noqa: F821
    for lx, ly in ((58, 20), (-62, 6), (40, 46)):
        x, z = _at(cx, cz, yaw, lx, ly)
        haystack(x, z, rng.uniform(1.0, 1.3), rng, R)  # noqa: F821
    for lx, ly in ((64, 40), (10, 54), (-12, 50), (-66, 34)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(2.8, 3.4), rng, region=R)  # noqa: F821


# --- D: the watermill ----------------------------------------------------------------------------------------------------
WATERMILL = {}  # what the map's code needs later: the wheel's hub and axle, the fall's lip (arena-local, Roblox axes)


def watermill():
    isl, cx, cz, yaw = _frame("Watermill")
    rng = random.Random(709)  # noqa: F821
    R = "Watermill"
    rx, rz = isl[3], isl[4]
    # the mill house near the arena-side edge, its wheel on its right, the race running past it and off the edge
    mx, mz = _at(cx, cz, yaw, -14.0, -18.0)
    m = _m(mx, mz, yaw)
    vput("Barn", "stone_wall", bbox((40.0, 30.0, 20.0), 0.6, taper=(0.94, 0.94)), m @ T(0, 0, -3.0), region=R)  # noqa: F821
    vput("Barn", "plaster_sand", bbox((40.0, 30.0, 14.0), 0.4), m @ T(0, 0, 17.0), region=R)  # noqa: F821
    for sx in (-19.6, -6.5, 6.5, 19.6):  # walnut posts on the plaster storey
        vput("Barn", "ap_walnut", bbox((1.8, 31.0, 14.0), 0.2), m @ T(sx, 0, 17.0), region=R)  # noqa: F821
    vput("Barn", "ap_walnut", bbox((42.0, 32.0, 1.8), 0.2), m @ T(0, 0, 16.2), region=R)  # noqa: F821
    vput("Barn", "bark_thatch", _roof(40.0, 30.0, 18.0, over=4.0), m @ T(0, 0, 31.0), region=R)  # noqa: F821
    vput("Barn", "bark_door", bbox((8.0, 1.2, 13.0), 0.3), m @ T(-8.0, -15.4, 0.0), region=R)  # noqa: F821
    vput("Barn", "stone_wall", bbox((6.0, 6.0, 16.0), 0.5, taper=(0.8, 0.8)), m @ T(-12.0, 6.0, 40.0), region=R)  # noqa: F821  (the chimney)
    # the wheel: a wide timber rim, eight spokes, paddles; its axle runs along the house's x
    hub_l = (27.0, -4.0, 13.0)
    mw = m @ T(*hub_l) @ _ry(math.pi / 2)  # noqa: F821  (the wheel's own z now runs along the house's x)
    vput("Wheel", "ap_walnut", _band(20.0, 23.0, -3.6, 3.6, 16), mw, region=R)  # noqa: F821
    vput("Wheel", "ap_walnut", _turned([(3.0, -5.0), (3.0, 5.0)], 8), mw, region=R)  # noqa: F821
    for i in range(8):
        a = i / 8 * math.tau  # noqa: F821
        vput("Wheel", "ap_walnut", bbox((1.6, 1.6, 20.5), 0.0), mw @ _rz(a) @ _rx(math.pi / 2) @ T(0, 0, 1.5), region=R)  # noqa: F821
    for i in range(16):
        a = (i + 0.5) / 16 * math.tau  # noqa: F821
        vput("Wheel", "bark_timber", bbox((7.2, 0.7, 5.0), 0.0), mw @ _rz(a) @ T(0, 23.4, -0.0) @ _rx(math.pi / 2) @ T(0, 0, -2.5), region=R)  # noqa: F821
    vput("Barn", "stone_wall", bbox((5.0, 9.0, 14.0), 0.4), m @ T(33.0, -4.0, -2.0), region=R)  # noqa: F821  (the wheel's outer pier)
    # the mill pond behind, the race past the wheel, the lip at the edge
    pond_l = (22.0, 34.0)
    px, pz = _at(mx, mz, yaw, *pond_l)
    vput("Water", "water_fall", _turned([(17.0, -0.6), (17.0, 0.5)], 14), _m(px, pz, yaw, 0.2), region=R)  # noqa: F821
    vput("Barn", "stone_wall", _band(16.6, 19.4, -2.0, 1.4, 14), _m(px, pz, yaw, 0.2), region=R)  # noqa: F821
    race = []
    for t in range(9):
        ly = 34.0 - 16.0 - t / 8 * 74.0  # from the pond's near bank down to the edge
        x, z = _at(mx, mz, yaw, 27.0, ly)
        race.append(W(x, z, H(x, z) + 0.6))  # noqa: F821
    side = (math.cos(yaw), math.sin(yaw), 0)  # noqa: F821
    vput("Water", "water_fall", _strip(race, 3.6, side), Matrix(), region=R)  # noqa: F821
    for off in (-4.6, 4.6):  # the race's stone banks
        bank = [Vector(p) + Vector(side) * off + Vector((0, 0, 0.5)) for p in race]  # noqa: F821
        vput("Barn", "stone_wall", _strip(bank, 1.0, side), Matrix(), region=R)  # noqa: F821
    # the fall: off the edge toward the arena, fading as it drops (a still ribbon here; the map's own waterfall later)
    lip = Vector(race[-1])  # noqa: F821
    out = Vector((math.sin(yaw), -math.cos(yaw), 0))  # noqa: F821  (local -y: toward the arena)
    fall = [lip + out * (2.0 + 5.0 * (i / 9) ** 0.5) + Vector((0, 0, -(i / 9) ** 1.6 * 130.0)) for i in range(10)]  # noqa: F821
    vput("Fall", "water_fall", _strip(fall, 4.2, side), Matrix(), region=R)  # noqa: F821
    WATERMILL.update(hub=tuple(round(c, 2) for c in (m @ Vector(hub_l))), lip=tuple(round(c, 2) for c in lip), yaw=round(yaw, 4))  # noqa: F821
    # willows by the pond, a footbridge's rails over the race, sacks of flour by the door
    for lx, ly in ((-44, 30), (-8, 50), (50, 44), (-56, -4), (58, 8)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(3.0, 3.8), rng, key="leaf_tree", region=R)  # noqa: F821
    bxz = _at(mx, mz, yaw, 27.0, -22.0)
    vput("Barn", "bark_timber", bbox((16.0, 6.0, 1.0), 0.2), _m(bxz[0], bxz[1], yaw, 1.6), region=R)  # noqa: F821
    for s in (-2.8, 2.8):
        vput("Barn", "ap_walnut", bbox((16.0, 0.7, 0.7), 0.0), _m(bxz[0], bxz[1], yaw, 5.0) @ T(0, s, 0), region=R)  # noqa: F821
    for lx in (-20.0, -15.0, -17.5):
        x, z = _at(mx, mz, yaw, lx, -20.0 - (lx % 2))
        vput("Barn", "plaster_white", bbox((4.0, 3.0, 3.0), 1.0), _m(x, z, yaw + lx), region=R)  # noqa: F821


# --- E: the standing stones --------------------------------------------------------------------------------------------
def stones():
    isl, cx, cz, yaw = _frame("Stones")
    rng = random.Random(811)  # noqa: F821
    R = "Stones"
    n = 9
    tops = []
    for i in range(n):
        a = i / n * math.tau + 0.2  # noqa: F821
        x, z = cx + math.cos(a) * 42.0, cz + math.sin(a) * 38.0  # noqa: F821
        h = rng.uniform(62.0, 88.0)
        w = rng.uniform(14.0, 18.0)
        c = chunk((w, w * 0.62, h), rng, cuts=rng.randint(9, 12), bevel=0.0)  # noqa: F821
        tilt = rng.uniform(-0.07, 0.07)
        mm = _m(x, z, math.atan2(cx - x, cz - z) + rng.uniform(-0.2, 0.2), h * 0.42) @ _rx(tilt)  # noqa: F821
        vput("Stones", "stone_menhir", c, mm, region=R)  # noqa: F821
        tops.append((x, z, h))
    for i in (1, 5):  # two lintels: a stone laid across a pair
        (x0, z0, h0), (x1, z1, h1) = tops[i], tops[i + 1]
        mx, mz, hh = (x0 + x1) / 2, (z0 + z1) / 2, min(h0, h1) * 0.9
        ln = math.hypot(x1 - x0, z1 - z0) + 9.0  # noqa: F821
        c = chunk((ln, 13.0, 11.0), rng, cuts=9, bevel=0.0)  # noqa: F821
        vput("Stones", "stone_menhir", c, Matrix.Translation(W(mx, mz, H(mx, mz) + hh)) @ _rz(math.atan2(-(z1 - z0), x1 - x0)), region=R)  # noqa: F821
    # the altar stone in the middle, a fallen stone, an old thorn tree leaning in the wind
    vput("Stones", "stone_menhir", chunk((24.0, 13.0, 7.0), rng, cuts=9, bevel=0.0), _m(cx, cz, yaw, 3.0), region=R)  # noqa: F821
    fx, fz = _at(cx, cz, yaw, 18.0, -54.0)
    vput("Stones", "stone_menhir", chunk((40.0, 13.0, 10.0), rng, cuts=10, bevel=0.0), _m(fx, fz, yaw + 0.7, 3.0), region=R)  # noqa: F821
    tx, tz = _at(cx, cz, yaw, -56.0, 14.0)
    far_tree(tx, tz, 3.6, rng, key="leaf_treegold", region=R)  # noqa: F821
    for lx, ly in ((56, 22), (-10, 56)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(2.2, 2.8), rng, key="leaf_treedeep", region=R)  # noqa: F821


# --- F: the maypole green ------------------------------------------------------------------------------------------------
RIBBONS = ("cloth_red", "cloth_gold", "cloth_sky", "plaster_white", "cloth_coral", "cloth_teal", "cloth_violet", "cloth_gold",
           "cloth_red", "plaster_white", "cloth_sky", "cloth_coral")
MAYPOLE = {}  # the pole's foot and height (arena-local), for the ribbons' turning later


def maypole():
    isl, cx, cz, yaw = _frame("Maypole")
    rng = random.Random(907)  # noqa: F821
    R = "Maypole"
    px, pz = _at(cx, cz, yaw, 0.0, -6.0)
    m = _m(px, pz, yaw)
    HP = 118.0
    vput("Barn", "plaster_white", _turned([(2.6, -3.0), (2.2, 40.0), (1.6, HP)], 8), m, region=R)  # noqa: F821
    for i in range(9):  # the pole's painted bands, red and sky in turn
        vput("Barn", "cloth_red" if i % 2 == 0 else "cloth_sky", _band(1.5, 2.75 - i * 0.1, 8.0 + i * 12.0, 12.5 + i * 12.0, 8), m, region=R)  # noqa: F821
    vput("Barn", "cloth_gold", _band(1.0, 9.0, HP - 2.0, HP - 0.6, 12), m, region=R)  # noqa: F821  (the crown wheel)
    vput("Barn", "leaf_tree", _band(7.4, 10.2, HP - 3.4, HP + 0.6, 12), m, region=R)  # noqa: F821  (its garland)
    vput("Barn", "cloth_gold", _turned([(2.4, HP), (3.2, HP + 3.0), (0.6, HP + 9.0)], 8), m, region=R)  # noqa: F821
    # the ribbons: from the crown out to a ring of dancers' posts, each sagging, each its own colour
    for i, key in enumerate(RIBBONS):
        a = i / len(RIBBONS) * math.tau  # noqa: F821
        top = Vector((math.cos(a) * 8.6, math.sin(a) * 8.6, HP - 2.0))  # noqa: F821
        foot = Vector((math.cos(a + 0.5) * 44.0, math.sin(a + 0.5) * 44.0, 11.0))  # noqa: F821
        pts = []
        for k in range(8):
            t = k / 7
            p = top.lerp(foot, t)
            p.z -= math.sin(t * math.pi) * 15.0  # noqa: F821
            pts.append(p)
        tang = Vector((-math.sin(a + 0.25), math.cos(a + 0.25), 0))  # noqa: F821
        vput("Ribbons", key, _strip(pts, 1.5, tang), m, region=R)  # noqa: F821
        vput("Ribbons", "cloth_gold", bbox((2.4, 2.4, 3.4), 0.5, taper=(0.4, 0.4)), m @ T(foot.x, foot.y, foot.z - 2.4), region=R)  # noqa: F821  (its tassel)
    # bunting: lines of pennants between six tall poles round the green
    posts = []
    for i in range(6):
        a = i / 6 * math.tau + 0.3  # noqa: F821
        x, z = cx + math.cos(a) * 60.0, cz + math.sin(a) * 51.0  # noqa: F821
        vput("Barn", "plaster_white", _turned([(0.9, -2.0), (0.6, 30.0)], 6), _m(x, z, yaw), region=R)  # noqa: F821
        posts.append(Vector(W(x, z, H(x, z) + 29.0)))  # noqa: F821
    for i in range(6):
        p0, p1 = posts[i], posts[(i + 1) % 6]
        along = (p1 - p0).normalized()
        for k in range(1, 12):
            t = k / 12
            p = p0.lerp(p1, t)
            p.z -= math.sin(t * math.pi) * 6.0  # noqa: F821
            tri = [p - along * 2.4, p + along * 2.4, p + Vector((0, 0, -6.5))]  # noqa: F821
            vput("Barn", RIBBONS[(i * 3 + k) % len(RIBBONS)], _plate(tri), Matrix(), region=R)  # noqa: F821
    # three striped tents and the cider stall
    for i, (lx, ly, key) in enumerate(((-46.0, 26.0, "cloth_red"), (-22.0, 44.0, "cloth_sky"), (44.0, 30.0, "cloth_gold"))):
        x, z = _at(cx, cz, yaw, lx, ly)
        mt = _m(x, z, yaw + i)
        vput("Barn", "plaster_white", _turned([(11.0, -1.0), (11.0, 9.0)], 10), mt, region=R)  # noqa: F821
        vput("Barn", key, _turned([(12.6, 8.6), (12.0, 10.0), (1.2, 24.0)], 10), mt, region=R)  # noqa: F821
        vput("Barn", "cloth_gold", bbox((0.8, 0.8, 5.0), 0.0), mt @ T(0, 0, 23.5), region=R)  # noqa: F821
    hx, hz = _at(cx, cz, yaw, 30.0, 48.0)
    VREGION[0] = R  # noqa: F821
    house(hx, hz, facing(hx, hz, cx, cz), 30.0, 20.0, 12.0, rng, roof="stone_slate", walls="plaster", accent="cloth_coral", chimney=True, element="Village")  # noqa: F821
    VREGION[0] = ""  # noqa: F821
    for lx, ly in ((-66, 4), (66, 4), (-4, 58), (60, -30), (-58, -28)):
        x, z = _at(cx, cz, yaw, lx, ly)
        far_tree(x, z, rng.uniform(2.6, 3.2), rng, region=R)  # noqa: F821
    MAYPOLE.update(foot=(round(px, 2), round(H(px, pz), 2), round(pz, 2)), height=HP)  # noqa: F821


def more_islands():
    for build in (barn, kites, sunflowers, watermill, stones, maypole):
        build()
    for (element, key, region), bm in VILLAGE.items():  # noqa: F821  (pack()'s own flush, for what was put since)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if not element.startswith(("Kite", "Ribbons", "Water", "Fall")) else None  # noqa: F821
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)  # noqa: F821
    VILLAGE.clear()  # noqa: F821
    print("MORE", "watermill", WATERMILL, "maypole", MAYPOLE, "kite pegs", KITE_PEGS, flush=True)
    json.dump({"watermill": WATERMILL, "maypole": MAYPOLE, "kite_pegs": KITE_PEGS}, open(os.path.join(OUT, "more.json"), "w", newline="\n"), indent=1)  # noqa: F821
