"""THE QUARRY's NEW ISLANDS (M3, 2026-12-09; the owner, on the medieval map: "maybe add more islands for the other maps too considering
how much detail map 4 has compared to map 1, 2, and 3"). Run inside quarry.py (`--next`), with its kit, after every older island
(so none of those change) and before the derrick. Each is ONE idea in the old quarry's story (a sky quarry worked out long ago,
nature taking it back, no workers, no smoke), and each is TALL, DARK, COLOURED or LIT, because the golden haze has the colour of
pale stone and swallows anything pale and low (the snowy map's lesson, sharp-3). None stands on the line to the derrick.

    A Giant     the giant's head: a colossal face left half cut in its block, facing the arena, the back still raw stone
    B Aqueduct  the aqueduct that fed the cistern: two tiers of broken arches, its water pouring into a pool ON the island
                (nothing falls into thin air: his ruling 2026-11-26)
    C Kilns     the lime kilns: three tall brick bottle kilns gone cold, one fallen, the loading ramp and a cart
    D Tree      the great tree that split the rock: a huge dark oak, the cut blocks tipped round it, roots draped over the rock
    E Geode     the crystal geode: a cut that broke into a cave of crystal, glowing teal and violet out of the broken shell
    F Pillar    the birds' pillar: a tall lone stack the quarrymen cut round and left, ivy, ledges, a dead tree and a nest on top
Where they stand: quarry_places.py NEW_FIXED (cx, cz, rx, rz, yaw). Shapes only here; the paint is laid later (sharp sheets).
SECOND PASS (same day, my own review of the first: arches lying flat, a thin tree on stilts, a pillar of boxes, a plain head):
masonry arches with real openings (arch_wall), a flared oak with a broad crown and roots draped down the rock, a natural rock stack
with the quarrymen's flat cuts, the head carved further.
Heights (the play test, 2026-12-09): each top lifted so it clears the near ring's skyline from the floor (patch_lift.py).
"""

PAL.update(
    {
        "brick_kiln": (srgb(152, 84, 62), srgb(188, 118, 90), srgb(96, 52, 44)),  # the kilns: dark red brick reads in the haze
        "glow_crystal": (srgb(88, 226, 214), srgb(170, 255, 245), srgb(40, 150, 160)),
        "glow_amethyst": (srgb(176, 112, 236), srgb(214, 170, 255), srgb(110, 60, 170)),
        "leaf_canopy": (srgb(58, 104, 56), srgb(92, 142, 80), srgb(34, 70, 42)),  # the great tree: darker than the olive birches (not leaf_oak: a mesh is named by the key's last word, and bark_oak is "Oak")
        "bark_oak": (srgb(104, 78, 58), srgb(140, 110, 84), srgb(64, 46, 38)),
        # carved from one stone (the head, the pillar): the strata's own colours, painted with no courses (quarry_sheets stone_carved)
        "stone_carved": (srgb(222, 176, 116), srgb(242, 206, 152), srgb(150, 112, 84)),
        "stone_carvedrose": (srgb(208, 146, 116), srgb(232, 182, 152), srgb(140, 92, 84)),
    }
)


def _body(name, top, depth, seed, courses=2, **kw):  # two courses (M3: the triangle cap)
    cx, cz, rx, rz, yaw = NEW_FIXED[name]
    M = old_isle(name, cx, cz, rx, rz, top, yaw, depth, random.Random(seed), courses=courses, **kw)
    return M, cx, cz, rx, rz


def _ivy(el, m, w, h, reg):
    """A curtain of ivy hanging against a face (local -y is the face's outside), `h` down from its top at the matrix's height + h:
    strips of different lengths side by side, a little in and out, so its foot is ragged (one flat board read as a sign)."""
    rng = random.Random(int(abs(m.translation.x * 7 + m.translation.y * 13)) % 100000)
    n = max(3, int(w / 2.6))
    for i in range(n):
        sw = w / n * rng.uniform(1.0, 1.4)
        sh = h * rng.uniform(0.45, 1.0)
        place(el, "leaf_ivy", bbox((sw, 0.9, sh), 0.0, (1.0, 1.0)), m @ T(-w / 2 + (i + 0.5) * w / n, -rng.uniform(0.0, 0.5), h - sh), reg)


def arch_wall(span, r, spring, top, depth, n=10):
    """One bay of an arcade: a wall `span` wide (along x, centred), `top` high, `depth` thick (along y, centred), with a round-headed
    opening of radius r springing at `spring` from the floor. Its foot at z = 0."""
    prof = [(-span / 2, 0.0), (-r, 0.0), (-r, spring)]
    prof += [(-math.cos(i / n * math.pi) * r, spring + math.sin(i / n * math.pi) * r) for i in range(1, n)]
    prof += [(r, spring), (r, 0.0), (span / 2, 0.0), (span / 2, top), (-span / 2, top)]
    b = bmesh.new()
    front = [b.verts.new((x, -depth / 2, z)) for x, z in prof]
    back = [b.verts.new((x, depth / 2, z)) for x, z in prof]
    b.faces.new(front)
    b.faces.new(list(reversed(back)))
    k = len(prof)
    for i in range(k):
        j = (i + 1) % k
        b.faces.new((front[j], front[i], back[i], back[j]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def giant():
    """A: THE GIANT'S HEAD."""
    M, cx, cz, rx, rz = _body("Giant", 150.0, 150.0, 4101, curtains=(3, 4))
    reg, rng = grp("Giant"), random.Random(4102)
    x, z = to_xz(M, 0.0, -rz * 0.1)
    y = H(x, z)
    m = at(x, z, y, facing(x, z, 0.0, 0.0))  # local -y toward the arena
    el = "Giant"
    place(el, "stone_rock", chunk((78.0, 64.0, 22.0), rng, cuts=12), m @ T(0, 10.0, -2.0), reg)  # the raw block it sits in
    for k in range(3):  # the quarrymen's stepped cut on one side, never finished
        place(el, "stone_cut", bbox((14.0, 40.0 - k * 9, 10.0), 0.6), m @ T(34.0 + k * 6, 6.0, k * 10.0), reg)
    place(el, "stone_carved", bbox((62.0, 38.0, 30.0), 1.4, (0.9, 0.86)), m @ T(0, 2.0, 14.0), reg)  # shoulders
    place(el, "stone_rock", chunk((22.0, 26.0, 18.0), rng, cuts=9), m @ T(27.0, 2.0, 30.0), reg)  # the right shoulder broken off
    place(el, "stone_carved", bbox((24.0, 22.0, 12.0), 0.8), m @ T(0, 0.0, 40.0), reg)  # neck
    place(el, "stone_carved", bbox((42.0, 40.0, 50.0), 1.6, (0.88, 0.9)), m @ T(0, -2.0, 48.0), reg)  # the head
    for sx in (-1, 1):  # the cheeks cut back in planes, so the face is not one box
        place(el, "stone_carved", bbox((12.0, 8.0, 20.0), 0.8, (0.7, 0.6)), m @ T(sx * 14.0, -21.0, 50.0) @ Rz(sx * 0.25), reg)
    place(el, "stone_rock", chunk((46.0, 26.0, 58.0), rng, cuts=11), m @ T(0, 20.0, 42.0), reg)  # its back still raw block
    for k in range(4):  # drill lines on the raw back: where the next cut was to go
        place(el, "bark_door", bbox((40.0, 0.6, 0.8), 0.0), m @ T(0, 33.5, 52.0 + k * 9.0), reg)
    place(el, "stone_carved", bbox((44.0, 11.0, 7.0), 0.8, (1.0, 0.8)), m @ T(0, -21.0, 79.0), reg)  # brow, jutting over the eyes
    for sx in (-1, 1):
        place(el, "bark_door", bbox((11.0, 3.0, 6.5), 0.4, (0.9, 0.9)), m @ T(sx * 10.0, -21.6, 71.0), reg)  # deep sockets
        place(el, "stone_carved", bbox((7.0, 1.6, 3.0), 0.3), m @ T(sx * 10.0, -23.4, 71.5), reg)  # the eyeballs' roughed bulge
        place(el, "stone_carved", bbox((6.0, 12.0, 17.0), 0.6, (0.8, 1.0)), m @ T(sx * 22.0, 0.0, 58.0), reg)  # ears
    place(el, "stone_carved", bbox((10.0, 13.0, 19.0), 0.8, (0.55, 0.8)), m @ T(0, -24.5, 57.0), reg)  # nose
    place(el, "stone_carvedrose", bbox((18.0, 5.0, 4.5), 0.6), m @ T(0, -23.0, 50.5), reg)  # lips, the rose seam of the stone
    place(el, "bark_door", bbox((16.0, 1.2, 0.8), 0.0), m @ T(0, -25.6, 52.5), reg)  # the mouth line
    place(el, "stone_carved", bbox((24.0, 10.0, 9.0), 0.8, (0.8, 0.9)), m @ T(0, -20.0, 41.0), reg)  # chin
    crack = bmesh.new()
    tube(crack, [(-4.0, -25.4, 92.0), (-6.0, -25.6, 80.0), (-2.0, -25.6, 66.0), (-5.0, -25.4, 48.0)], [0.9, 0.7, 0.7, 0.5], sides=4, rng=rng)
    place(el, "bark_door", crack, m, reg)  # a crack down the face, moss in it
    for hh in (84.0, 62.0):
        place(el, "leaf_mossolive", lump(2.6, rng, squash=0.5, jitter=0.25, subdiv=1), m @ T(-5.0, -25.0, hh), reg)
    place(el, "stone_rock", chunk((44.0, 38.0, 12.0), rng, cuts=9), m @ T(0, 2.0, 96.0), reg)  # the crown, rough
    moss_cap(el, x, z, y + 106.0, 9.0, rng, reg)
    hx, hz = to_xz(m, -6.0, 4.0)
    birch(hx, hz, rng, reg, s=1.3, y=y + 104.0)  # a birch rooted in its head
    for sx, hh in ((-1, 30.0), (1, 22.0)):  # ivy down the shoulders
        m2 = m @ T(sx * 30.0, -17.0, 42.0 - hh) @ Rz(sx * 0.2)
        _ivy(el, m2, 12.0, hh, reg)
    for k in range(4):  # the scaffold the carvers left on its left side
        place(el, "bark_crane", rod(m @ Vector((-40.0 + (k % 2) * 8, -14.0 + (k // 2) * 18, 0.0)), m @ Vector((-38.0 + (k % 2) * 8, -14.0 + (k // 2) * 18, 70.0)), 1.1, 5), region=reg)
    for hh in (24.0, 48.0):
        place(el, "bark_plank", bbox((14.0, 24.0, 1.2), 0.2), m @ T(-36.0, -5.0, hh), reg)
    for (u, v) in ((-60.0, 40.0), (55.0, -40.0), (-20.0, 55.0)):
        tx, tz = to_xz(M, u, v)
        tumble(tx, tz, rng, reg)
    for (u, v, dead) in ((70.0, 20.0, False), (-70.0, -30.0, True)):
        tx, tz = to_xz(M, u, v)
        birch(tx, tz, rng, reg, s=1.2, dead=dead)


def aqueduct():
    """B: THE AQUEDUCT."""
    M, cx, cz, rx, rz = _body("Aqueduct", 140.0, 140.0, 4201, courses=2)
    reg, rng = grp("Aqueduct"), random.Random(4202)
    el = "Aqueduct"
    y = H(*to_xz(M, 0.0, 0.0))
    span, n = 22.0, 7
    u0 = -span * (n - 1) / 2
    ax = at(*to_xz(M, 0.0, 6.0), y, ISLES["Aqueduct"]["yaw"])  # along local x, across the island
    # tier 1: n - 1 bays, the last one broken (half its wall and its top gone)
    for k in range(n - 1):
        u = u0 + k * span + span / 2
        broken = k == n - 2
        place(el, "stone_honey", arch_wall(span, 7.0, 17.0, 34.0 if not broken else 26.0, 10.0), ax @ T(u, 0, -2.0), reg)
        place(el, "stone_cut", bbox((span, 11.0, 2.4), 0.3), ax @ T(u, 0, 13.0), reg) if not broken else None  # the impost band
    for k in range(n):  # pier footings
        place(el, "stone_cut", bbox((9.0, 12.0, 4.0), 0.5), ax @ T(u0 + k * span, 0, -2.0), reg)
    place(el, "stone_honey", chunk((10.0, 11.0, 9.0), rng, cuts=8), ax @ T(u0 + (n - 1) * span - 2.0, 0, 23.0), reg)  # the break
    # tier 2: the first n - 3 bays, a cornice and the channel on top
    for k in range(n - 3):
        u = u0 + k * span + span / 2
        place(el, "stone_rose", arch_wall(span, 6.0, 8.0, 20.0, 8.0), ax @ T(u, 0, 32.0), reg)
    clen = span * (n - 3)
    cu = u0 + clen / 2
    place(el, "stone_cut", bbox((clen + 2.0, 12.0, 2.2), 0.3), ax @ T(cu, 0, 52.0), reg)  # cornice
    for side in (-1, 1):
        place(el, "stone_cut", bbox((clen, 2.0, 4.5), 0.4), ax @ T(cu, side * 4.0, 54.0), reg)
    place(el, "water_stream", bbox((clen, 6.0, 0.6), 0.0), ax @ T(cu, 0, 56.0), reg)
    end = u0 + clen
    place(el, "stone_rock", chunk((9.0, 11.0, 8.0), rng, cuts=8), ax @ T(end + 2.0, 0, 50.0), reg)  # the broken end of the channel
    # the water pours from the break into a basin on the island (it lands: his ruling)
    place(el, "water_fall", bbox((4.0, 1.2, 56.0), 0.0, (1.3, 1.0)), ax @ T(end + 1.5, -7.0, 0.6), reg)
    place(el, "stone_cut", ring_prism([(13.0, 0.0), (13.0, 3.5), (11.5, 3.5)], 14), ax @ T(end + 1.5, -7.0, -0.5), reg)
    place(el, "water_lake", ring_prism([(11.5, 0.0), (11.5, 0.4)], 14), ax @ T(end + 1.5, -7.0, 2.4), reg)
    for k in range(6):  # the fallen arch's stones
        tx, tz = to_xz(ax, end + rng.uniform(12, 34), rng.uniform(-14, 14))
        place(el, "stone_honey", chunk((rng.uniform(6, 10), rng.uniform(5, 8), rng.uniform(4, 6)), rng, cuts=7), Matrix.Translation(W(tx, tz, H(tx, tz) - 0.5)) @ Rz(rng.uniform(0, 3)), reg)
    for k in range(3):  # ivy on three piers, moss along the cornice
        _ivy(el, ax @ T(u0 + (1 + 2 * k) * span, -5.6, 4.0), 6.0, 26.0, reg)
    for k in range(4):
        mx_, mz_ = to_xz(ax, u0 + rng.uniform(0, clen), rng.uniform(-4, 4))
        moss_cap(el, mx_, mz_, y + 58.0, 3.0, rng, reg)
    for (u, v, dead) in ((-80.0, 35.0, False), (60.0, -38.0, False), (-50.0, -40.0, True), (85.0, 30.0, False)):
        tx, tz = to_xz(M, u, v)
        birch(tx, tz, rng, reg, s=1.15, dead=dead)


def kilns():
    """C: THE LIME KILNS."""
    M, cx, cz, rx, rz = _body("Kilns", 170.0, 150.0, 4301, curtains=(3, 4))
    reg, rng = grp("Kilns"), random.Random(4302)
    el = "Kilns"
    for k, u in enumerate((-46.0, 0.0, 46.0)):
        x, z = to_xz(M, u, 8.0)
        y = H(x, z)
        m = at(x, z, y, facing(x, z, 0.0, 0.0))
        fallen = k == 2
        hgt = 1.0 if not fallen else 0.45
        prof = [(15.0, 0.0), (16.0, 16.0), (14.5, 28.0), (9.0, 46.0), (5.5, 60.0), (6.2, 64.0)]
        prof = [(r, hh * hgt) for r, hh in prof if hh * hgt <= 64.0 * hgt]
        place(el, "brick_kiln", ring_prism(prof if not fallen else prof[:3], 14), m, reg)
        place(el, "bark_door", ring_prism([(16.3, 10.0), (16.3, 11.4)], 14, close_bottom=False, close_top=False), m, reg)  # an iron hoop (dark)
        place(el, "bark_door", bbox((8.0, 3.0, 9.0), 0.0, (0.6, 1.0)), m @ T(0, -15.0, 0.0), reg)  # the draw arch, dark
        place(el, "stone_cut", bbox((12.0, 3.0, 2.0), 0.3), m @ T(0, -15.5, 9.0), reg)  # its lintel
        if fallen:  # the top fell in: brick rubble round it, a birch growing out of the stump
            for q in range(6):
                a = rng.uniform(0, math.tau)
                place(el, "brick_kiln", chunk((rng.uniform(6, 10), rng.uniform(5, 8), rng.uniform(4, 6)), rng, cuts=7), m @ T(math.cos(a) * 18, math.sin(a) * 18, 0.0), reg)
            birch(x, z, rng, reg, s=1.2, y=y + 28.0 * hgt + 1.0)
        else:
            moss_cap(el, x, z, y + 64.0, 4.0, rng, reg)
    # the loading ramp up to the kiln tops and an old cart on it
    x, z = to_xz(M, 0.0, 44.0)
    y = H(x, z)
    m = at(x, z, y, facing(x, z, 0.0, 0.0))
    place(el, "stone_cut", bbox((20.0, 52.0, 6.0), 0.6), m @ T(0, -6.0, 0.0) @ Rx(-0.55), reg)
    cm = m @ T(14.0, 8.0, 0.0) @ Rz(0.4)
    place(el, "bark_plank", bbox((7.0, 10.0, 5.0), 0.3, (1.15, 1.15)), cm @ T(0, 0, 2.6), reg)
    for sy in (-3.0, 3.0):
        place(el, "bark_crane", hoop(2.6, 0.5, sides=4, n=10), cm @ T(0, sy, 2.6), reg)  # the kit's hoop stands in XZ: the axle runs along y
    for (u, v) in ((-70.0, -30.0), (70.0, -25.0)):
        tx, tz = to_xz(M, u, v)
        place(el, "stone_chalk", lump(6.0, rng, squash=0.5, jitter=0.25, subdiv=1), Matrix.Translation(W(tx, tz, H(tx, tz) - 0.5)), reg)  # spilt lime
    for (u, v, dead) in ((-75.0, 35.0, False), (78.0, 40.0, True)):
        tx, tz = to_xz(M, u, v)
        birch(tx, tz, rng, reg, s=1.2, dead=dead)


def tree():
    """D: THE GREAT TREE."""
    M, cx, cz, rx, rz = _body("Tree", 130.0, 150.0, 4401, curtains=(4, 5))
    reg, rng = grp("Tree"), random.Random(4402)
    el = "GreatTree"
    x, z = to_xz(M, 4.0, 6.0)
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y))
    b = bmesh.new()
    tube(b, [(0, 0, -6.0), (0.5, 0.3, 6.0), (1.5, 0.8, 30.0), (3.0, 2.0, 58.0), (2.0, 3.0, 80.0)], [20.0, 15.0, 11.5, 9.0, 6.5], sides=9, rng=rng)
    ends = []
    for k in range(8):  # big limbs reaching out and up, the crown on them
        a = k / 8 * math.tau + rng.uniform(-0.25, 0.25)
        h0 = rng.uniform(46.0, 74.0)
        reach = rng.uniform(34.0, 48.0)
        p0 = Vector((2.0 * h0 / 80, 2.5 * h0 / 80, h0))
        p1 = p0 + Vector((math.cos(a) * reach * 0.55, math.sin(a) * reach * 0.55, rng.uniform(8, 14)))
        p2 = p0 + Vector((math.cos(a) * reach, math.sin(a) * reach, rng.uniform(16, 28)))
        tube(b, [tuple(p0), tuple(p1), tuple(p2)], [5.0, 3.4, 1.6], sides=7, rng=rng)
        ends.append(p2)
        ends.append((p1 + p2) / 2)
    for k in range(9):  # roots spreading over the cut stone, the flare running into them
        a = k / 9 * math.tau + rng.uniform(-0.2, 0.2)
        r1 = rng.uniform(26, 40)
        tube(b, [(math.cos(a) * 9, math.sin(a) * 9, 5.0), (math.cos(a) * r1 * 0.5, math.sin(a) * r1 * 0.5, 1.5), (math.cos(a) * r1, math.sin(a) * r1, -1.0)], [6.0, 3.6, 1.2], sides=6, rng=rng)
    place(el, "bark_oak", b, m, reg)
    for e in ends + [Vector((2.0, 3.0, 96.0)), Vector((-10.0, 6.0, 90.0)), Vector((12.0, -6.0, 92.0))]:
        c = lump(rng.uniform(20.0, 27.0), rng, squash=0.66, jitter=0.16, subdiv=1, flat_bottom=0.45)
        bmesh.ops.triangulate(c, faces=c.faces[:])
        place(el, "leaf_canopy", c, m @ Matrix.Translation(Vector(e) + Vector((rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(4, 12)))) @ Rz(rng.uniform(0, 6.28)), reg)
    for k in range(6):  # the cut blocks tipped up round the trunk where its roots split them
        a = k / 6 * math.tau + 0.4
        bm_ = m @ T(math.cos(a) * 32, math.sin(a) * 32, -2.0) @ Rz(a) @ Rx(rng.uniform(0.2, 0.45))
        place(el, "stone_cut", bbox((18.0, 13.0, 9.0), 0.7), bm_, reg)
    # roots draped down over the island's rim: out a little, then down the courses and the rock, hugging them inward, in clusters
    i = ISLES["Tree"]
    for c in range(5):
        a0 = rng.uniform(0, math.tau)
        for k in range(rng.randint(2, 4)):
            a = a0 + rng.uniform(-0.12, 0.12)
            L = rng.uniform(55.0, 105.0)
            pts, rads = [], []
            for t, f, out in ((0.0, 0.95, 0.0), (0.12, 1.03, 3.0), (0.35, 0.96, 2.0), (0.6, 0.86, 1.5), (0.85, 0.74, 1.0), (1.0, 0.66, 0.5)):
                u, v = math.cos(a) * i["rx"] * f * q_outline("Tree", a), math.sin(a) * i["rz"] * f * q_outline("Tree", a)
                p = M @ Vector((u, v, i["top"] - 1.0 - t * L))
                d = (p - M @ Vector((0, 0, p.z))).normalized()
                pts.append(tuple(p + d * out))
                rads.append(3.2 * (1.0 - t) + 0.5)
            rb = bmesh.new()
            tube(rb, pts, rads, sides=5, rng=rng)
            place(el, "bark_oak", rb, Matrix(), reg)
    for (u, v) in ((-60.0, 40.0), (55.0, -45.0)):
        tx, tz = to_xz(M, u, v)
        birch(tx, tz, rng, reg, s=1.0, dead=True)


def geode():
    """E: THE CRYSTAL GEODE."""
    M, cx, cz, rx, rz = _body("Geode", 150.0, 150.0, 4501, curtains=(3, 4))
    reg, rng = grp("Geode"), random.Random(4502)
    el = "Geode"
    x, z = to_xz(M, 0.0, 0.0)
    y = H(x, z)
    m = at(x, z, y, facing(x, z, 0.0, 0.0))  # local -y toward the arena: the shell is broken open on that side
    for k in range(8):  # the broken shell: rock shards in a ring, open toward the arena
        a = -math.pi / 2 + 0.75 + k / 7 * (math.tau - 1.5)
        hh = rng.uniform(26.0, 46.0)
        sm = m @ T(math.cos(a) * 30.0, math.sin(a) * 30.0, -2.0) @ Rz(a) @ Ry(rng.uniform(-0.15, 0.25))
        place(el, "stone_rock", chunk((rng.uniform(18, 26), rng.uniform(12, 16), hh), rng, cuts=8), sm, reg)
    for k in range(26):  # the crystals, out of the floor of the cave and the shell's inside
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.0, 22.0)
        r = rng.uniform(2.0, 4.8) * (1.4 if d < 8 else 1.0)
        h = r * rng.uniform(4.0, 7.5)
        key = "glow_crystal" if rng.random() < 0.6 else "glow_amethyst"
        tilt_a, tilt = math.atan2(math.sin(a), math.cos(a)), min(0.9, d / 22.0 * 0.8 + rng.uniform(0.0, 0.2))
        cm = m @ T(math.cos(a) * d, math.sin(a) * d, -1.0) @ Rz(tilt_a) @ Ry(tilt)
        place(el, key, ring_prism([(r, 0.0), (r, h), (0.15, h + r * 1.7)], 6), cm, reg)
    for (u, v) in ((-60.0, 30.0), (62.0, 22.0), (-30.0, -50.0), (40.0, -48.0)):  # a few crystals breaking out of the island's top
        tx, tz = to_xz(M, u, v)
        cm = Matrix.Translation(W(tx, tz, H(tx, tz) - 1.0)) @ Rz(rng.uniform(0, 3)) @ Ry(rng.uniform(0.2, 0.6))
        place(el, "glow_crystal", ring_prism([(2.6, 0.0), (2.6, 12.0), (0.15, 16.5)], 6), cm, reg)
    for (u, v) in ((-70.0, -10.0), (72.0, -15.0)):
        tx, tz = to_xz(M, u, v)
        tumble(tx, tz, rng, reg)
    tx, tz = to_xz(M, 30.0, 45.0)
    birch(tx, tz, rng, reg, s=1.1, dead=True)


def pillar():
    """F: THE BIRDS' PILLAR: a natural stack of weathered rock the quarrymen cut round and left, two of its sides their flat cuts."""
    M, cx, cz, rx, rz = _body("Pillar", 110.0, 140.0, 4601, courses=2)
    reg, rng = grp("Pillar"), random.Random(4602)
    el = "Pillar"
    x, z = to_xz(M, 0.0, 4.0)
    y = H(x, z)
    m = at(x, z, y, facing(x, z, 0.0, 0.0))
    # the lower two-thirds: ONE tall block the quarrymen squared off on every side, banded by the stone's own strata, drill lines
    # where the next lift was to come off; the upper third: the natural rock their cut never reached, weathered, an overhang
    W0, D0, HB = 42.0, 38.0, 96.0
    place(el, "stone_carved", bbox((W0, D0, HB), 1.4, (0.95, 0.95)), m, reg)
    for k, (h0, hb, key) in enumerate(((14.0, 6.0, "stone_carvedrose"), (38.0, 4.0, "stone_carved"), (58.0, 7.0, "stone_carvedrose"), (80.0, 5.0, "stone_carvedrose"))):
        sc_ = 1.0 - 0.05 * h0 / HB
        place(el, key, bbox((W0 * sc_ + 0.8, D0 * sc_ + 0.8, hb), 0.3), m @ T(0, 0, h0), reg)  # a stratum, a hair proud of the face
    for q in range(6):
        hq = 8.0 + q * 15.0
        sc_ = 1.0 - 0.05 * hq / HB
        place(el, "bark_door", bbox((W0 * sc_ * 0.8, 0.6, 0.7), 0.0), m @ T(0, -D0 * sc_ / 2 - 0.2, hq), reg)  # drill lines, front
        place(el, "bark_door", bbox((0.6, D0 * sc_ * 0.8, 0.7), 0.0), m @ T(W0 * sc_ / 2 + 0.2, 0, hq + 6.0), reg)  # and on one side
    hh, w, d, k = HB - 2.0, W0 * 0.95, D0 * 0.95, 0
    keys = ("stone_rock", "stone_carved", "stone_rock")
    while hh < 150.0:
        ch = rng.uniform(16.0, 22.0)
        wide = 1.16 if k == 1 else 1.0  # an overhang
        place(el, keys[k % len(keys)], chunk((w * wide, d * wide, ch * 1.15), rng, cuts=12, keep=(0.72, 0.94), base_cut=0.06), m @ T(rng.uniform(-2, 2), rng.uniform(-2, 2), hh - ch * 0.05) @ Rz(rng.uniform(-0.25, 0.25)), reg)
        lx = rng.choice((-1, 1)) * w * 0.38  # a ledge, moss on it
        place(el, "stone_cut", bbox((12.0, 9.0, 2.6), 0.5), m @ T(lx, -d * 0.4, hh + ch * 0.75), reg)
        moss_cap(el, *to_xz(m, lx, -d * 0.4), y + hh + ch * 0.75 + 2.6, 2.8, rng, reg)
        hh += ch
        w, d, k = w * 0.86, d * 0.86, k + 1
    for sx, hh0, hl in ((-1, 34.0, 56.0), (1, 60.0, 34.0)):  # ivy down the block's front
        _ivy(el, m @ T(sx * 11.0, -D0 * 0.49 - 0.6, hh0), 11.0, hl, reg)
    birch(x, z, rng, reg, s=1.3, y=y + hh - 2.0, dead=True)  # a dead tree on top
    nest = lump(6.0, rng, squash=0.45, jitter=0.3, subdiv=1)
    place(el, "bark_crane", nest, Matrix.Translation(W(x, z, y + hh - 1.0)), reg)
    for (u, v) in ((-45.0, 25.0), (40.0, -30.0)):
        tx, tz = to_xz(M, u, v)
        tumble(tx, tz, rng, reg)


def more_islands():
    for f in (giant, aqueduct, kilns, tree, geode, pillar):
        f()
