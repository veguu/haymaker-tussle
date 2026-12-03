"""MAP 4's FOUR STANDS, THE COLOSSEUM'S BROKEN RING (map4-4, 2026-12-02). castle.py execs this file into its namespace.

The closest thing to a fighter after the floor, so they get the detail first. The plan is castle_layout.py's: seats from radius 239 outward in steps of
7 by 5.5, the ring broken on the castle (N), the tiltyard (E), the village (W) and the lobby (S). EACH STAND ONE IDEA:

  NE  THE ROYAL STAND   THE THRONE WAITS FOR THE CHAMPION: a red stair climbs out of the ring to a gold throne with nobody on it,
      under a great stone arch that wears the crown. (The king himself sits at the tiltyard.)
  NW  THE GREAT STAND   A FULL HOUSE UNDER SAILS: every seat taken, blue and white sailcloth on spars over the top rows, three
      dark beast gates in the wall below.
  SE  THE OLD STAND     HALF STONE, HALF TIMBER: the fallen half was put up again in planks and poles, and bunting.
  SW  THE FALLEN STAND  THE STONE CHAMPION FELL HERE: the first champion's colossus lies in the seats, his fist still up.

BUILT with their front at radius 230, then taken out to 375 by castle_push.py in the merge (ring-outs: the owner, 2026-12-02). The crowd is colour masses by block of seats, never
confetti. The royal arch sits off the stand's middle, toward the east gap, so the abbey behind has its own piece of sky.
"""
STAND_FOOT = (-44.0, -50.0, -50.0, -57.0)


def stand_open(name, seed):
    POSE.seed(77)
    REG[0] = name
    DATA.setdefault("stands", []).append(name)
    return random.Random(seed)


def stand_body(a0, a1, rows_at, rng, pod="stone_podium", seat="stone_seat", wall="stone_honey", gates=(), butt=True, nowin=None):
    """The foundation, the podium wall, the seats (`rows_at` = [(a0, a1, rows)] stretches), the crags under it all.
    Returns the radius behind the last row of the longest stretch."""
    rows = max(r for _a, _b, r in rows_at)
    r_out = 239.0 + 7.0 * rows
    seg = 12
    da = (a1 - a0) / seg
    gate_in = lambda a: any(abs(a - g) < 4.2 for g in gates)  # noqa: E731
    for k in range(seg):  # the podium: the wall that looks at the fighters, its foot toothed into the rock
        b0, b1 = a0 + k * da, a0 + (k + 1) * da
        put(pod, bare(sweep([(233.0, rng.choice(STAND_FOOT)), (233.0, 6.0), (240.0, 6.0), (240.0, -44.0)], b0, b1, 1)))
    put(wall, sweep([(231.2, 5.6), (231.2, 8.4), (231.8, 9.4), (239.4, 9.4), (239.4, 5.6)], a0, a1, seg))  # its coping
    cuts = [a0] + [x for g in sorted(gates) for x in (g - 4.4, g + 4.4)] + [a1]
    for b0, b1 in zip(cuts[::2], cuts[1::2]):  # a string course, broken at the gates
        put(wall, sweep([(231.4, -21.0), (231.7, -18.0), (233.6, -18.0), (233.6, -21.0)], b0, b1, max(1, round((b1 - b0) / 3.5))))
    if butt:
        n = max(3, int((a1 - a0) / 8.6))
        for k in range(n + 1):  # piers with a cap, running down into the crags
            a = a0 + 0.9 + (a1 - a0 - 1.8) * k / n
            if gate_in(a):
                continue
            h = rng.uniform(62.0, 74.0)
            put(pod, bbox((8.6, 9.0, h), 0.0, (0.86, 0.94)), SF(a, 234.6, 2.0 - h))
            put(wall, bbox((9.4, 6.4, 3.2), 0.0), SF(a, 233.1, 1.4))
            if k < n and not gate_in(a + (a1 - a0 - 1.8) / n / 2) and (nowin is None or abs(a + (a1 - a0 - 1.8) / n / 2 - nowin) > 5.0):  # between two piers: a barred cell window
                q = SF(a + (a1 - a0 - 1.8) / n / 2, 233.0, -13.4)
                put(wall, bbox((10.4, 2.6, 2.0), 0.0), q @ T(0, -0.2, -2.0))
                put("cloth_shadow", arch_panel(6.6, 9.0, -0.9, 0.6), q)
                for x in (-1.5, 1.5):
                    put("metal_steel", bbox((0.7, 0.6, 8.0), 0.0), q @ T(x, -1.1, 0))
    for b0, b1, r in rows_at:  # the seats
        if r < 1:
            continue
        prof = [(239.0, -14.0)]
        for k in range(r):
            prof += [(239.0 + 7 * k, 5.0 + 5.5 * k), (246.0 + 7 * k, 5.0 + 5.5 * k)]
        prof.append((239.0 + 7 * r, -14.0))
        put(seat, bare(sweep(prof, b0, b1, max(2, round((b1 - b0) / 3.5)))))
    put("stone_crag", sweep([(234.5, -56.0), (234.5, -12.0), (r_out + 11.0, -12.0), (r_out + 11.0, -44.0)], a0 + 0.04, a1 - 0.04, 6))  # the hidden bed
    for b0, b1, r in rows_at:  # where the seats are gone, the ground they stood on (so no one looks in under the turf or the benches)
        if 0 < r < rows:
            q0, q1 = b0 + (0.04 if b0 == a0 else 0.0), b1 - (0.04 if b1 == a1 else 0.0)
            put("stone_crag", sweep([(237.0 + 7 * r, -13.0), (237.0 + 7 * r, 4.2), (r_out + 1.0, 4.2), (r_out + 1.0, -13.0)], q0, q1, max(1, round((q1 - q0) / 4.0))))
    # the crags: a front row right under the wall, a back row, a keel
    for r, cnt, w, h, z1, key in ((243.0, 10, 30.0, 92.0, -30.0, "stone_crag"), (r_out - 4.0, 8, 40.0, 84.0, -14.0, "stone_crag"), ((239 + r_out) / 2, 5, 62.0, 130.0, -44.0, "stone_deep")):
        for k in range(cnt):
            a = a0 + (a1 - a0) * (k + 0.5 + rng.uniform(-0.2, 0.2)) / cnt
            big = rng.uniform(0.8, 1.22)
            a = min(max(a, a0 + 2.6), a1 - 2.6)
            put(key, crag(w * big, w * 0.94 * big, h * big, rng, 6), SF(a, r + rng.uniform(0.0, 7.0), z1 - h * big + rng.uniform(-6.0, 6.0), rng.uniform(0, 6.28)))
    return r_out


def back_wall(a0, a1, r0, h, foot=-30.0, key="stone_honey", seg=None, th=12.0):
    put(key, sweep([(r0, foot), (r0, h), (r0 + th, h), (r0 + th, foot)], a0, a1, seg or max(2, round((a1 - a0) / 4.2))))


def arcade(a0, a1, r, z0, h, bays, ow, oh, d=8.0, key="stone_honey", keystone=True):
    """A run of OPEN arches (the sky shows through), each with its imposts and a keystone."""
    da = (a1 - a0) / bays
    w = 2 * (r + d) * math.tan(math.radians(da) / 2) + 0.2
    for k in range(bays):
        m = SF(a0 + da * (k + 0.5), r, z0)
        put(key, arch_wall(w, h, ow, oh, d), m)
        for sx in (-1, 1):
            put(key, bbox(((w - ow) / 2 + 1.6, d + 1.8, 2.0), 0.0), m @ T(sx * (ow / 2 + (w - ow) / 4), d / 2, oh - ow / 2 - 1.4))
        if keystone:
            put(key, bbox((3.2, d + 1.8, 5.2), 0.0, (1.3, 1.0)), m @ T(0, d / 2, oh - 1.0))


def cornice(a0, a1, r, z, d=8.0, key="stone_honey"):
    put(key, sweep([(r - 1.0, z), (r - 2.6, z + 2.2), (r - 2.6, z + 4.4), (r + d + 2.6, z + 4.4), (r + d + 2.6, z + 2.2), (r + d + 1.0, z)], a0, a1, max(2, round((a1 - a0) / 4.2))))


def merlons_arc(a0, a1, r, z, cnt, key="stone_honey", size=(8.0, 4.4, 6.4)):
    for k in range(cnt):
        put(key, bbox(size, 0.0), SF(a0 + (a1 - a0) * (k + 0.5) / cnt, r, z))


def aisle(a, rows, first=1, key="stone_honey"):
    """A stair up through the seats: half steps, so the blocks of seats read as blocks."""
    for k in range(first, rows):
        put(key, bbox((5.6, 3.6, 2.75), 0.0), SF(a, 239.0 + 7 * k - 1.75, 5.0 + 5.5 * (k - 1)))


def vomit(a, k, key="stone_honey"):
    """A door through the seats: a stone hood with a dark arch, over row k."""
    m = SF(a, 239.0 + 7 * k, 5.0 + 5.5 * (k - 1))
    put(key, bbox((15.0, 17.0, 15.0), 0.0), m @ T(0, 7.0, 0))
    put(key, bbox((17.0, 18.4, 2.2), 0.0), m @ T(0, 7.0, 14.4))
    put("cloth_shadow", arch_panel(8.4, 11.6, -1.9, -1.2), m)


def end_rail(a, rows, sgn, key="stone_honey"):
    """The stepped wall that closes a stretch of seats at its cut end."""
    for k in range(rows):
        r = 242.5 + 7 * k
        put(key, bbox((4.4, 7.6, 10.5), 0.0), SF(a - sgn * math.degrees(2.2 / r), r, 0.5 + 5.5 * k))


def end_face(a, low, rows, cloth=None, key="stone_honey"):
    """What hangs on a stand's cut end, the big slab a fighter sees through the gaps: a string course along it, a tall door with
    a stone hood and a step, two slits under the steps, a boss in the stand's colours. `low`: the end at the lower bearing."""
    th = math.radians(a) + (0.0 if low else math.pi)
    sx = 1 if low else -1

    def E_(r, z):
        q = math.radians(a)
        return T(math.cos(q) * r, math.sin(q) * r, z) @ Rz(th)

    r1 = 239.0 + 7.0 * rows
    for z in (-19.0, 1.0):
        put(key, bbox((r1 - 226.0, 2.4, 2.8), 0.0), E_((r1 + 238.0) / 2, z))
    if rows < 4:
        return
    d = E_(239.0 + 7.0 * rows * 0.66, -16.0)
    put(key, arch_wall(21.0, 32.0, 12.0, 26.0, 2.6), d @ T(0, -2.2, 0))
    put("cloth_shadow", arch_panel(12.6, 26.4, -0.9, 0.3), d)
    put("bark_timber", bbox((5.4, 0.8, 19.0), 0.0), d @ T(-3.4, -1.3, 0))  # one leaf of the door is shut
    put(key, bbox((23.0, 4.6, 2.6), 0.0), d @ T(0, -1.6, 31.0))
    for k in (0.36, 0.88):
        put("cloth_shadow", arch_panel(3.4, 11.0, -0.7, 0.3, seg=4), E_(239.0 + 7.0 * rows * k, -13.0 if k < 0.5 else 22.0))
    if cloth:
        put("cloth_gold", shield_disc(5.6), E_(239.0 + 7.0 * rows * 0.66, 21.4 if rows > 9 else 19.6) @ T(0, -0.4, 0))
        put(cloth, shield_disc(4.3), E_(239.0 + 7.0 * rows * 0.66, 21.4 if rows > 9 else 19.6) @ T(0, -1.2, 0))


def gate(a, rng, w=20.0, top=3.0, h=34.0, eyes=False):
    """A beast gate in the podium: a dark arch in a frame of big stones, an iron portcullis half up."""
    m = SF(a, 233.0, top - h)
    put("stone_honey", arch_wall(w + 11.0, h + 4.0, w, h - 2.0, 6.0), m @ T(0, -3.0, 0))
    put("cloth_shadow", arch_panel(w + 1.0, h - 1.4, -1.4, 0.4), m)
    put("stone_honey", bbox((w + 13.0, 7.4, 3.4), 0.0), m @ T(0, 0.6, -3.2))
    z = h * 0.46
    with moving("gate", m @ T(0, 0, z), eyes=int(eyes)):
        for k in range(5):
            x = (k - 2) * w / 5.2
            L = h - 3.0 - z - abs(x) * 0.42
            put("metal_steel", bbox((1.3, 1.2, L), 0.0), m @ T(x, -2.2, z))
            put("metal_steel", cone(0.9, 2.8, 4), m @ T(x, -2.2, z) @ Rx(math.pi))
        for zb in (z + 3.0, z + 9.0):
            put("metal_steel", bbox((w * 0.94, 1.0, 1.3), 0.0), m @ T(0, -2.2, zb))
    if eyes:
        with moving("eyes", m @ T(0, -1.8, 9.2)):
            for x in (-2.3, 2.3):
                put("cloth_ember", bbox((2.0, 0.5, 1.1), 0.0), m @ T(x, -1.8, 8.6) @ Ry(0.3 if x < 0 else -0.3))
        life("beast_eyes", m=m, z=8.6)
    life("beast_gate", m=m, w=w, h=h)


def outside(a0, a1, r, h, n, key="stone_honey", rows=((-25.0, 24.0), (7.0, 29.0))):
    """The wall's outer face, dressed only where the LOBBY (south) sees it: rows of blind arches between bands. r: its radius."""
    for z in (2.6, h - 2.6):
        put(key, sweep([(r - 1.0, z), (r + 1.9, z), (r + 1.9, z + 2.8), (r - 1.0, z + 2.8)], a0, a1, max(2, round((a1 - a0) / 4.2))))
    for k in range(n):
        for z, hh in rows:
            put("cloth_shadow", arch_panel(11.0, hh, -0.8, 0.8, seg=6), SF(a0 + (a1 - a0) * (k + 0.5) / n, r, z, math.pi))
    for k in range(n + 1):
        put(key, bbox((4.6, 3.4, h + 26.0), 0.0), SF(a0 + 0.5 + (a1 - a0 - 1.0) * k / n, r + 0.6, -27.0))


def flagpole(a, r, z, h, key, size=1.8):
    put("bark_dark", bbox((3.4, 3.4, 3.0), 0.0), SF(a, r, z))
    pennon(T(*SF(a, r, z).translation), h, key, size=size)


# --- NE: THE THRONE WAITS FOR THE CHAMPION -----------------------------------------------------------------------------------
def royal_stand():
    rng = stand_open("RoyalStand", 4201)
    a0, a1, ROWS, AL = 20.0, 62.0, 12, 33.5  # AL: the royal arch, toward the east gap
    GAP = 6.9  # half of what the royal stair takes out of the seats
    r_out = stand_body(a0, a1, [(a0, AL - GAP, ROWS), (AL - GAP, AL + GAP, 0), (AL + GAP, a1, ROWS)], rng, nowin=AL)
    back_wall(a0, a1, r_out, 65.5)
    # the long gallery over the seats: open arches, a cornice, a low parapet with gold pennons
    for b0, b1, n in ((a0, AL - GAP, 2), (AL + GAP, a1, 6)):
        arcade(b0, b1, r_out + 1.0, 65.5, 30.0, n, 15.0, 24.0)
        cornice(b0, b1, r_out + 1.0, 95.5)
        merlons_arc(b0, b1, r_out + 3.0, 99.5, n * 2)
    for k, a in enumerate((43.5, 50.8, 58.0)):
        flagpole(a, r_out + 8.0, 99.0, 25.0, ("cloth_gold", "cloth_red", "cloth_gold")[k])
    for a, s in ((a0, 1), (a1, -1), (AL - GAP, -1), (AL + GAP, 1)):
        end_rail(a + s * 0.02, ROWS, -s)
    for a in (45.4, 54.0):
        aisle(a, ROWS)
    end_face(a0, True, ROWS, "cloth_red")
    end_face(a1, False, ROWS, "cloth_red")
    vomit(49.7, 7)
    vomit(58.2, 7)
    vomit(23.2, 7)
    for a in (a0 + 2.2, a1 - 2.2):  # a slate-capped stair tower at each end
        ftower(SF(a, r_out + 5.0, 0), 11.0, 106.0, "stone_slate", 40.0, flag="cloth_red", foot=40.0, n=10, slits=(0.0, 1.2, -1.2), bands=(64.0,), fs=1.5)

    # THE ROYAL STAIR AND THE ARCH. Frame: x across, y outward from radius 233, z from the floor.
    m = SF(AL, 233.0, 0.0)
    put("stone_podium", bbox((58.0, 100.0, 46.0), 0.0), m @ T(0, 54.0, -40.0))  # what it all stands on
    for k in range(9):  # the stair: broad stone steps, a red carpet down their middle
        z = 9.4 + k * 3.1
        put("stone_seat", bbox((40.0, 48.0 - k * 4.4, 3.3), 0.0), m @ T(0, 6.0 + k * 4.4 + (48.0 - k * 4.4) / 2, z - 3.3))
        put("cloth_red", bbox((17.0, 5.6, 3.7), 0.0), m @ T(0, 6.0 + k * 4.4 + 1.9, z - 3.2))
        for sx in (-1, 1):
            put("cloth_gold", bbox((1.7, 5.8, 4.0), 0.0), m @ T(sx * 9.2, 6.0 + k * 4.4 + 1.8, z - 3.2))
    zd = 9.4 + 8 * 3.1
    with moving("hang", m @ T(0, -2.1, 9.6), drop=28.6, w=17.0, free=0):
        put("cloth_red", prism([(-8.5, -19.0), (0, -14.0), (8.5, -19.0), (8.5, 9.6), (-8.5, 9.6)], -2.6, -1.6), m)  # the carpet's end, hung over the wall
        put("cloth_gold", prism([(-8.5, -19.0), (0, -14.0), (8.5, -19.0), (8.5, -16.6), (0, -11.6), (-8.5, -16.6)], -3.0, -1.5), m)
        put("cloth_gold", charge("sun", 12.0, 12.0, -3.2, -2.4), m @ T(0, 0, -7.0))
    for sx in (-1, 1):  # the stair's side walls, with a gold-helmed guard and a fire bowl on each
        for k in range(3):
            put("stone_honey", bbox((7.6, 15.0, 10.0), 0.0), m @ T(sx * 24.0, 8.0 + k * 13.4, 8.0 + k * 8.6))
        put("stone_honey", bbox((9.0, 9.0, 6.0), 0.0), m @ T(sx * 24.0, 4.0, 14.0))
        put("metal_steel", ring_prism([(1.6, 0.0), (1.2, 1.4), (4.4, 5.4)], 8), m @ T(sx * 24.0, 4.0, 19.4))
        with moving("flame", m @ T(sx * 24.0, 4.0, 24.2)):
            put("cloth_ember", ring_prism([(3.6, 0.0), (3.0, 3.4), (0.4, 9.0)], 6), m @ T(sx * 24.0, 4.0, 24.2))
        life("fire", m=m @ T(sx * 24.0, 4.0, 24.6), s=1.6)
        g = m @ T(sx * 24.0, 22.0, 26.4)
        person(g, "cloth_red", hat="cloth_gold", s=2.1, up=False)
        put("bark_dark", rod(Vector((sx * 3.0, -1.0, 0.0)), Vector((sx * 3.0, -1.0, 17.0)), 0.5, 5), g)
        put("metal_steel", prism([(-2.6, 13.0), (0, 12.2), (2.2, 13.8), (0.8, 16.4), (0, 21.0), (-0.8, 16.4)], -0.4, 0.4), g @ T(sx * 3.0, -1.0, 0))
    put("stone_seat", bbox((58.0, 46.0, zd + 8.0), 0.0), m @ T(0, 62.0, -8.0))  # the dais
    t = m @ T(0, 50.0, zd)
    for k, (w, d) in enumerate(((34.0, 24.0), (25.0, 17.0))):
        put("stone_honey", bbox((w, d, 2.6), 0.0), t @ T(0, 2.0, k * 2.5))
    t = t @ T(0, 2.0, 5.0)  # THE THRONE, empty: twice a man's size, a high back with a sunburst
    put("cloth_gold", bbox((14.0, 10.0, 7.4), 0.0), t)
    put("cloth_red", bbox((10.4, 8.6, 2.0), 0.0), t @ T(0, -1.2, 7.0))
    for sx in (-1, 1):
        put("cloth_gold", bbox((2.8, 10.6, 12.4), 0.0), t @ T(sx * 7.0, 0, 0))
        put("cloth_gold", gem(2.3), t @ T(sx * 7.0, -4.4, 12.0))
        put("cloth_gold", bbox((2.6, 2.6, 27.0), 0.0), t @ T(sx * 6.4, 4.6, 0))
        put("cloth_gold", gem(1.9), t @ T(sx * 6.4, 4.6, 26.6))
    put("cloth_red", bbox((10.6, 1.6, 19.0), 0.0), t @ T(0, 4.6, 7.0))
    put("cloth_gold", prism([(-7.0, 24.0), (7.0, 24.0), (5.0, 29.0), (0, 33.0), (-5.0, 29.0)], 3.4, 5.8), t)
    put("cloth_red", charge("sun", 8.0, 8.0, 2.9, 3.6), t @ T(0, 0, 23.0))
    life("throne", m=t)
    # the arch: two great piers, the arch itself, a cornice, and the crown on top
    ya, PW = 56.0, 13.0
    put("cloth_red", arch_panel(46.0, 46.0, ya + 20.0, ya + 21.4, seg=9), m @ T(0, 0, zd - 1.0))  # the cloth of estate behind the throne
    for x in (-13.5, 0.0, 13.5):
        put("cloth_gold", charge("tower", 8.0, 9.0, ya + 19.0, ya + 20.4), m @ T(x, 0, zd + (26.0 if x else 33.0)))
    put("stone_honey", arch_wall(46.0 + 2 * PW, 92.0 - zd + 1.0, 44.0, 49.0, 21.0, seg=10), m @ T(0, ya, zd - 1.0))
    for sx in (-1, 1):
        x = sx * (22.0 + PW / 2)
        put("stone_honey", bbox((PW + 4.0, 25.0, 7.0), 0.0, (0.86, 0.92)), m @ T(x, ya + 10.5, zd - 1.0))  # the pier's foot
        put("stone_honey", bbox((PW + 3.4, 24.0, 3.0), 0.0), m @ T(x, ya + 10.5, zd + 24.0))  # its impost
        put("stone_honey", bbox((7.0, 5.0, 43.0), 0.0, (0.9, 0.9)), m @ T(x, ya - 1.0, 49.0))  # a half pillar on its face
        put("cloth_gold", shield_disc(5.6), m @ T(x, ya - 4.4, 41.0 + 44.0))
    put("stone_honey", bbox((78.0, 27.0, 3.6), 0.0), m @ T(0, ya + 10.5, 91.6))
    put("stone_honey", bbox((83.0, 30.0, 3.4), 0.0), m @ T(0, ya + 10.5, 95.0))
    put("stone_honey", bbox((52.0, 22.0, 7.0), 0.0, (0.86, 0.86)), m @ T(0, ya + 10.5, 98.2))
    for sx in (-1, 1):
        put("stone_honey", bbox((8.0, 8.0, 7.0), 0.0), m @ T(sx * 35.0, ya + 4.0, 98.2))
        put("cloth_gold", gem(3.6), m @ T(sx * 35.0, ya + 4.0, 105.0))
    crown(m @ T(0, ya + 10.5, 105.0), 17.0)
    # swags along the podium: red cloth looped between gold bosses (this stand's own, the tiltyard hangs long banners)
    for b0, b1, n in ((a0 + 1.0, AL - 7.6, 2), (AL + 7.6, a1 - 1.0, 5)):
        w = math.radians((b1 - b0) / n) * 231.0
        for k in range(n):
            s = SF(b0 + (b1 - b0) * (k + 0.5) / n, 229.9, 5.0)
            x = w / 2 - 1.0
            put("cloth_red", prism([(-x, 0), (-x * 0.62, -5.6), (0, -8.2), (x * 0.62, -5.6), (x, 0), (x * 0.56, -1.8), (0, -3.0), (-x * 0.56, -1.8)], -0.6, 0.8), s)
            put("cloth_gold", prism([(-x * 0.62, -5.4), (0, -8.0), (x * 0.62, -5.4), (x * 0.62, -6.8), (0, -9.6), (-x * 0.62, -6.8)], -0.9, 0.8), s)
        for k in range(n + 1):
            put("cloth_gold", shield_disc(3.4), SF(b0 + (b1 - b0) * k / n, 229.8, 5.2))
    C_ = Crowd(rng)
    sk = lambda a, k: any(abs(a - x) < 1.0 for x in (45.4, 54.0)) or (k in (7, 8, 9) and any(abs(a - x) < 2.2 for x in (49.7, 58.2, 23.2)))  # noqa: E731
    seats_crowd(C_, AL + GAP + 1.0, a1 - 1.4, ROWS, (("cloth_gold", "cloth_red", "cloth_white"), ("cloth_red", "cloth_red", "cloth_gold"), ("cloth_white", "cloth_red", "cloth_gold")), 0.84, rng, sk, s=1.5, arms=0.24)
    seats_crowd(C_, a0 + 1.4, AL - GAP - 1.0, ROWS, (("cloth_red", "cloth_gold", "cloth_white"),), 0.84, rng, sk, s=1.5)
    C_.done()
    life("crowd", a0=a0, a1=a1, rows=ROWS, reg=REG[0])


def shield_disc(r, n=10):
    """A round boss (a shield, a rosette) facing -y, its middle at the frame's origin."""
    b = ring_prism([(r, 0.0), (r * 0.78, r * 0.2), (r * 0.22, r * 0.42)], n)
    bmesh.ops.transform(b, matrix=Rx(math.pi / 2), verts=b.verts[:])
    return b


def crown(m, r):
    """THE CROWN the royal arch wears: a red velvet cap in a gold band, eight points with balls, two crossing hoops, the orb."""
    n = 16
    put("cloth_gold", ring_prism([(r * 1.04, 0.0), (r * 1.1, 1.6), (r * 0.98, 3.0), (r * 1.06, 7.4), (r * 1.16, 8.8), (r * 1.1, 10.4)], n), m)
    put("cloth_red", ring_prism([(r * 0.96, 8.0), (r * 1.0, 14.0), (r * 0.78, 21.0), (r * 0.3, 25.0)], n), m)
    for k in range(8):
        q = m @ Rz(k / 8 * math.tau)
        if k % 2 == 0:
            put("cloth_gold", prism([(-4.6, 9.4), (4.6, 9.4), (2.6, 14.0), (5.4, 17.4), (0, 24.0), (-5.4, 17.4), (-2.6, 14.0)], -r * 1.22, -r * 1.08), q)
        else:
            put("cloth_gold", prism([(-3.2, 9.4), (3.2, 9.4), (0, 17.4)], -r * 1.2, -r * 1.08), q)
            put("cloth_gold", gem(1.9), q @ T(0, -r * 1.14, 16.4))
        put("cloth_blue" if k % 2 else "cloth_white", gem(1.7), q @ T(0, -r * 1.06, 3.2))
    for a in (0.4, 0.4 + math.pi / 2):
        pts = [(math.cos(t) * r * 1.02, 9.0 + math.sin(t) * 22.0) for t in (k / 8 * math.pi for k in range(9))]
        put("cloth_gold", prism(pts + [(x * 0.86, 9.0 + (z - 9.0) * 0.86) for x, z in reversed(pts)], -1.7, 1.7), m @ Rz(a))
    put("cloth_gold", gem(4.2), m @ T(0, 0, 29.6))
    put("cloth_gold", charge("cross", 7.0, 8.0, -0.9, 0.9), m @ T(0, 0, 37.2))
    life("crown", m=m, r=r)


# --- NW: A FULL HOUSE UNDER SAILS ----------------------------------------------------------------------------------------------
def great_stand():
    rng = stand_open("GreatStand", 4202)
    a0, a1, ROWS = 118.0, 160.0, 12
    GATES = (126.4, 139.0, 151.6)
    r_out = stand_body(a0, a1, [(a0, a1, ROWS)], rng, gates=GATES)
    back_wall(a0, a1, r_out, 65.5)
    arcade(a0, a1, r_out + 1.0, 65.5, 26.0, 9, 15.0, 21.0)
    cornice(a0, a1, r_out + 1.0, 91.5)
    for a, s in ((a0, 1), (a1, -1)):
        end_rail(a, ROWS, -s)
    AIS = (124.6, 132.6, 145.4, 153.4)
    for a in AIS:
        aisle(a, ROWS)
    end_face(a0, True, ROWS, "cloth_blue")
    end_face(a1, False, ROWS, "cloth_blue")
    VOM = (128.6, 139.0, 149.4)
    for a in VOM:
        vomit(a, 6)
    for i, a in enumerate(GATES):
        gate(a, rng, eyes=i == 1)
    # the sails: spars out from the wall's head over the top rows, a sail of blue or white between every two, a gold hem. They rise
    # a little toward the ring: from the middle of the floor a fighter sees their striped undersides, and the nest still over them
    n = 10
    da = (a1 - a0) / n
    for k in range(n + 1):
        a = a0 + k * da + (0.5 if k == 0 else -0.5 if k == n else 0.0)
        m = SF(a, r_out + 5.0, 95.0)
        put("bark_dark", bbox((2.8, 2.8, 33.0), 0.0, (0.7, 0.7)), m @ T(0, 2.0, -4.0))
        put("cloth_gold", gem(1.7), m @ T(0, 2.0, 28.6))
        b_, bm_ = beam((0, 3.0, 4.6), (0, -50.0, 10.6), 1.7, 1.9)
        put("bark_timber", b_, m @ bm_)
        put("cloth_white", rod(Vector((0, 2.0, 27.0)), Vector((0, -47.0, 11.0)), 0.36, 4), m)  # the stay that holds the spar up
    for k in range(n):
        b0, b1 = a0 + k * da + 0.06, a0 + (k + 1) * da - 0.06
        P_ = lambda a, q, sag, up=0.0: SF(a, r_out + 6.0 - 53.0 * q, 0).translation + Vector((0, 0, 100.9 + 6.0 * q - sag + up))  # noqa: E731
        bm = bmesh.new()
        grid = []
        for up in (0.0, -0.7):
            grid.append([[bm.verts.new(P_(b0 + (b1 - b0) * i / 2, q, (3.2 if i == 1 else 0.0) * (0.5 + 0.5 * q) + 1.6 * math.sin(q * math.pi), up)) for i in range(3)] for q in (0.0, 0.34, 0.68, 1.0)])
        for g, fl in ((grid[0], False), (grid[1], True)):
            for r0, r1 in zip(g, g[1:]):
                for i in range(2):
                    f = (r0[i], r0[i + 1], r1[i + 1], r1[i])
                    bm.faces.new(tuple(reversed(f)) if fl else f)
        tp, bt = grid
        edge = [(tp[0][i], bt[0][i]) for i in range(3)] + [(tp[j][2], bt[j][2]) for j in (1, 2, 3)] + [(tp[3][i], bt[3][i]) for i in (1, 0)] + [(tp[j][0], bt[j][0]) for j in (2, 1)]
        for (u0, d0), (u1, d1) in zip(edge, edge[1:] + edge[:1]):
            bm.faces.new((u0, d0, d1, u1))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        mid = (b0 + b1) / 2
        w = math.radians(b1 - b0) * (r_out - 47.0)
        hm = SF(mid, r_out - 47.2, 106.3)
        sail_ = moving("sail", SF(mid, r_out + 6.0, 100.9), k=k)
        sail_.__enter__()
        put("cloth_blue" if k % 2 == 0 else "cloth_white", bm)
        put("cloth_gold", prism([(-w / 2, 0.6), (-w / 4, -2.6), (0, -6.0), (w / 4, -2.6), (w / 2, 0.6), (0, -1.6)], -0.4, 0.4), hm)
        sail_.__exit__()
    life("sails", a0=a0, a1=a1, n=n, reg=REG[0])
    # roundels along the podium: the guilds' signs (blue and white, gold rims), three between every two gates
    for k in range(16):
        a = a0 + 1.6 + (a1 - a0 - 3.2) * k / 15
        if any(abs(a - g) < 5.0 for g in GATES):
            continue
        put("cloth_gold", shield_disc(4.6), SF(a, 231.6, -6.0))
        put("cloth_blue" if k % 2 else "cloth_white", shield_disc(3.6), SF(a, 230.9, -6.0))
    C_ = Crowd(rng)
    sk = lambda a, k: any(abs(a - x) < 0.95 for x in AIS) or (k in (6, 7, 8) and any(abs(a - x) < 2.0 for x in VOM))  # noqa: E731
    seats_crowd(C_, a0 + 1.4, a1 - 1.4, ROWS, (("cloth_blue", "cloth_white", "cloth_gold"), ("cloth_white", "cloth_blue", "bark_timber"), ("cloth_gold", "cloth_white", "cloth_red"),
                                              ("cloth_red", "cloth_white", "cloth_gold"), ("cloth_blue", "cloth_white", "cloth_gold")), 0.93, rng, sk, s=1.5, arms=0.3, flags=0.07)
    C_.done()
    life("crowd", a0=a0, a1=a1, rows=ROWS, reg=REG[0])


# --- SE: HALF STONE, HALF TIMBER ------------------------------------------------------------------------------------------------
def old_stand():
    rng = stand_open("OldStand", 4203)
    a0, a1 = -62.0, -22.0
    CUT = -41.0  # stone from a0 to here, timber from here to a1
    r_out = stand_body(a0, a1, [(a0, CUT - 3.0, 8), (CUT - 3.0, CUT, 6), (CUT, CUT + 3.5, 3), (CUT + 3.5, a1, 1)], rng, gates=(-52.0,))
    W_ = "stone_honey"
    back_wall(a0, CUT, r_out, 43.5)
    back_wall(CUT, a1, r_out, 2.0)
    outside(a0, CUT, r_out + 12.0, 43.5, 5)
    arcade(a0, a0 + 13.5, r_out + 1.0, 43.5, 30.0, 3, 15.0, 23.0)
    cornice(a0, a0 + 13.5, r_out + 1.0, 73.5)
    merlons_arc(a0, a0 + 13.5, r_out + 3.0, 77.5, 5)
    for a, h in ((a0 + 14.6, 30.0), (a0 + 18.6, 17.0)):  # what still stands of the next two bays: piers broken off ragged
        put(W_, bbox((8.0, 8.6, h), 0.0), SF(a, r_out + 5.4, 43.0))
        put(W_, bbox((5.0, 6.6, 6.0), 0.0, (0.7, 0.8)), SF(a - 0.2, r_out + 5.6, 43.0 + h - 1.0))
    put(W_, bbox((15.0, 7.4, 4.8), 0.0, (0.9, 0.9)), SF(a0 + 17.0, r_out + 5.0, 43.2) @ Ry(0.1))
    for k in range(9):  # the torn edge of the seats: blocks still hanging on
        r = 243.0 + 7 * (k % 8)
        put("stone_seat", bbox((rng.uniform(7, 11), 6.6, 5.2), 0.0, (0.92, 0.94)), SF(CUT - 2.8 + rng.uniform(-0.4, 1.6), r, -1.0 + 5.5 * (k % 8) * (0.9 if k < 6 else 0.7)) @ Rz(rng.uniform(-0.25, 0.25)))
    end_rail(a0, 8, -1)
    end_face(a0, True, 8, "cloth_blue")
    end_face(a1, False, 1)
    for a in (-55.5, -48.6):
        aisle(a, 8)
    vomit(-52.0, 4)
    gate(-52.0, rng, w=17.0)
    # THE TIMBER HALF: trestles, plank benches, a rail, a canvas-roofed top step, ladders, bunting
    t0, t1 = CUT + 1.6, a1 - 0.6
    NT, TR = 5, 8
    for j in range(NT + 1):  # trestles: a raking bearer on three legs, crossed braces
        a = t0 + (t1 - t0) * j / NT
        m = SF(a, 239.0, 0.0)
        b_, bm_ = beam((0, 1.0, 6.0), (0, 58.0, 46.0), 2.2, 2.6)
        put("bark_timber", b_, m @ bm_)
        for y, h in ((8.0, 10.4), (32.0, 27.0), (57.0, 58.0 if j % 5 else 66.0)):
            put("bark_timber", bbox((2.6, 2.6, h + 8.0), 0.0), m @ T(0, y, -8.0))
        for p, q in (((0, 8.0, 0.0), (0, 32.0, 26.0)), ((0, 32.0, 1.0), (0, 57.0, 42.0)), ((0, 57.0, 1.0), (0, 34.0, 25.0))):
            b_, bm_ = beam(p, q, 1.5, 1.7)
            put("bark_timber", b_, m @ bm_)
    for j in range(NT):  # planks, bay by bay, each board its own length and tone (two timbers)
        b0, b1 = t0 + (t1 - t0) * j / NT, t0 + (t1 - t0) * (j + 1) / NT
        for k in range(TR):
            r = 243.0 + 7.0 * k
            w = 2 * r * math.tan(math.radians(b1 - b0) / 2) + rng.uniform(0.4, 3.0)
            m = SF((b0 + b1) / 2, r, 5.4 + 4.9 * k)
            put("bark_timber", bbox((w, 5.2, 1.3), 0.0), m @ Ry(rng.uniform(-0.012, 0.012)))
            put("bark_dark", bbox((w - 2.0, 1.0, 3.6), 0.0), m @ T(0, 2.9, 1.0))  # the next bench's riser board
        m = SF((b0 + b1) / 2, 299.0, 0.0)
        w = 2 * 299.0 * math.tan(math.radians(b1 - b0) / 2)
        for z in (50.0, 55.0):
            put("bark_dark", bbox((w + 1.0, 1.1, 1.4), 0.0), m @ T(0, 0, z))
        put("cloth_red" if j % 2 else "cloth_gold", bbox((w * 0.78, 0.7, 6.4), 0.0), m @ T(0, -1.0, 48.6))  # blankets over the top rail
        for sx in (-1, 1):  # crossed braces on the back legs, seen under the benches
            b_, bm_ = beam((-sx * w / 2, 0, 2.0), (sx * w / 2, 0, 40.0), 1.2, 1.4)
            put("bark_timber", b_, m @ bm_)
    for a, z1 in ((t0 + 2.0, 27.0), (t1 - 1.6, 44.0)):  # ladders leaning on the benches' ends
        m = SF(a, 238.0 if z1 < 30 else 262.0, 5.0)
        for sx in (-2.2, 2.2):
            b_, bm_ = beam((sx, 0, 0), (sx, 13.0, z1 - 4.0), 0.9, 0.9)
            put("bark_dark", b_, m @ bm_)
        for q in range(1, 7):
            put("bark_dark", bbox((5.0, 0.8, 0.8), 0.0), m @ T(0, 13.0 * q / 7, (z1 - 4.0) * q / 7))
    # bunting: from the stone half's broken pier to the timber half's tall posts, little flags in five colours
    pts = [SF(a0 + 14.6, r_out + 5.0, 78.0).translation] + [SF(t0 + (t1 - t0) * j / NT, 296.0, 64.0).translation for j in (0, 5)]
    flag = 0
    for p, q in zip(pts, pts[1:]):
        L = (q - p).length
        n = int(L / 8.5)
        sag = lambda f, L=L: -0.11 * L * 4 * f * (1 - f)  # noqa: E731
        prev = p
        for k in range(1, n + 1):
            f = k / n
            cur = p.lerp(q, f) + Vector((0, 0, sag(f)))
            put("bark_dark", rod(prev, cur, 0.34, 3))
            d = (cur - prev)
            c = (cur + prev) / 2
            with moving("bunt", T(*c) @ Rz(math.atan2(d.y, d.x)), k=flag):
                put(("cloth_red", "cloth_white", "cloth_blue", "cloth_gold")[flag % 4], prism([(-2.7, 0.2), (0, -6.4), (2.7, 0.2)], -0.25, 0.25), T(*c) @ Rz(math.atan2(d.y, d.x)))
            flag += 1
            prev = cur
    life("bunting", pts=pts, reg=REG[0])
    put("bark_dark", bbox((2.2, 2.2, 10.0), 0.0), SF(a0 + 14.6, r_out + 5.0, 72.0))
    for a, kx in ((a0 + 2.5, "cloth_blue"), (a0 + 10.5, "cloth_gold")):
        flagpole(a, r_out + 8.0, 77.5, 24.0, kx)
    # blocks waiting to be set again, on the bare ledge before the timber
    for k in range(7):
        s = rng.uniform(5.0, 8.0)
        put("stone_seat", bbox((s * 1.3, s, s * 0.8), 0.0, (0.95, 0.95)), SF(rng.uniform(CUT + 4.0, a1 - 2.0), 242.4, 5.0, rng.uniform(-0.5, 0.5)))
    C_ = Crowd(rng)
    sk = lambda a, k: any(abs(a - x) < 1.1 for x in (-55.5, -48.6)) or (k in (4, 5, 6) and abs(a + 52.0) < 2.2)  # noqa: E731
    seats_crowd(C_, a0 + 1.4, CUT - 3.4, 8, (("cloth_blue", "cloth_white", "cloth_gold"), ("cloth_gold", "bark_timber", "cloth_white")), 0.82, rng, sk, s=1.5)
    for k in range(TR):  # on the planks: denser, the young and the loud
        r = 243.0 + 7.0 * k
        cnt = int(math.radians(t1 - t0) * r / 5.4)
        for j in range(cnt):
            if rng.random() > 0.8:
                continue
            c = rng.choice(("cloth_red", "cloth_red", "cloth_gold", "cloth_white", "bark_timber"))
            C_.one(SF(t0 + (t1 - t0) * (j + 0.5 + rng.uniform(-0.2, 0.2)) / cnt, r - 0.2, 6.6 + 4.9 * k, rng.uniform(-0.3, 0.3)), c, rng.choice(("cloth_white", "bark_dark", "cloth_gold")),
                   1.5 * rng.uniform(0.9, 1.08), up=rng.random() < 0.4, flag="cloth_red" if rng.random() < 0.08 else None)
    C_.done()
    life("crowd", a0=a0, a1=a1, rows=8, reg=REG[0])


# --- SW: THE STONE CHAMPION FELL HERE -----------------------------------------------------------------------------------------
def fist(m, s=1.0):
    """The colossus's raised right fist, palm side to the arena: a bracered forearm rising out of the rubble, a cuff, the hand
    with four curled fingers and the thumb across them. Big plain blocks with softened edges: it must read as a fist at
    400 studs. Origin at the wrist's foot, z up."""
    K_ = "stone_statue"
    put(K_, ring_prism([(13.0 * s, -30.0 * s), (12.4 * s, -6.0 * s), (10.6 * s, 14.0 * s)], 10, sy=0.84), m)  # the forearm
    put("stone_old", ring_prism([(13.6 * s, -14.0 * s), (14.6 * s, -11.0 * s), (12.6 * s, 4.0 * s), (12.8 * s, 6.4 * s)], 10, sy=0.86), m)  # the bracer
    for z in (-9.0, 1.0):
        put("cloth_gold", ring_prism([(14.6 * s + (z < 0) * 0.2, z * s), (14.4 * s, (z + 2.6) * s)], 10, sy=0.87), m)  # what is left of its gilding
    h = m @ T(0, 0, 13.0 * s)
    put(K_, bbox((27.0 * s, 20.0 * s, 25.0 * s), 3.4 * s, (1.08, 1.04)), h)  # the palm and the back of the hand
    for k in range(4):
        x = (k - 1.5) * 7.1 * s
        top = (25.6, 27.4, 26.6, 24.0)[k] * s
        put(K_, bbox((6.7 * s, 17.0 * s, 8.6 * s), 2.0 * s), h @ T(x, -3.6 * s, top - 6.4 * s))  # the first joint, over the knuckle
        put(K_, bbox((6.5 * s, 8.4 * s, 12.6 * s), 2.0 * s), h @ T(x, -11.4 * s, top - 15.0 * s))  # the second, folded down
        put(K_, bbox((6.1 * s, 5.4 * s, 6.0 * s), 1.6 * s), h @ T(x, -9.6 * s, top - 19.6 * s))  # the tip, tucked in
        put(K_, bbox((4.6 * s, 4.4 * s, 17.0 * s), 1.2 * s, (1.2, 1.0)), h @ T(x * 0.86, 9.6 * s, 2.0 * s))  # the back: a tendon ...
        put(K_, bbox((6.4 * s, 7.6 * s, 6.6 * s), 1.8 * s), h @ T(x, 7.6 * s, top - 7.4 * s))  # ... up to its knuckle
    b_, bm_ = beam((15.0 * s, -5.0 * s, 4.0 * s), (12.6 * s, -13.4 * s, 12.0 * s), 8.4 * s, 8.6 * s, 2.2 * s)  # the thumb: out of the hand ...
    put(K_, b_, h @ bm_)
    b_, bm_ = beam((14.6 * s, -14.6 * s, 10.0 * s), (-4.6 * s, -16.4 * s, 8.6 * s), 7.4 * s, 7.8 * s, 2.0 * s)  # ... and across the fingers
    put(K_, b_, h @ bm_)


def stone_head(m, s=1.0):
    """The colossus's head, a great helm of stone with a laurel, its neck broken off: the face to -y, the crown up."""
    K_ = "stone_statue"
    put(K_, ring_prism([(8.4 * s, -9.0 * s), (8.0 * s, 0.0), (13.4 * s, 2.0 * s), (14.6 * s, 10.0 * s), (14.0 * s, 20.0 * s), (10.4 * s, 28.0 * s), (4.0 * s, 31.4 * s)], 10, sy=1.1), m)
    put(K_, bbox((4.6 * s, 6.0 * s, 13.0 * s), 1.4 * s, (0.6, 0.5)), m @ T(0, -16.0 * s, 8.0 * s))  # the nose
    put(K_, bbox((23.0 * s, 5.0 * s, 4.4 * s), 1.4 * s), m @ T(0, -14.4 * s, 19.0 * s))  # the brow
    for sx in (-1, 1):
        put("cloth_shadow", bbox((6.4 * s, 1.6 * s, 2.8 * s), 0.0), m @ T(sx * 6.2 * s, -15.0 * s, 15.4 * s))  # the eyes
        put(K_, bbox((4.0 * s, 8.0 * s, 8.0 * s), 1.4 * s), m @ T(sx * 14.6 * s, 0, 10.0 * s))  # the ears
    put("cloth_shadow", bbox((10.0 * s, 1.4 * s, 1.6 * s), 0.0), m @ T(0, -15.2 * s, 4.6 * s))  # the mouth
    for k in range(12):  # the laurel: what is left of its gold
        a = k / 12 * math.tau
        if k in (4, 9):
            continue
        put("cloth_gold", prism([(-2.0 * s, 0), (2.0 * s, 0), (0.6 * s, 6.4 * s)], -1.0 * s, 1.0 * s), m @ Rz(a) @ T(0, -14.6 * s * (1.0 + 0.1 * abs(math.cos(a))), 21.0 * s) @ Rx(0.2) @ Ry(0.4))


def fallen_stand():
    rng = stand_open("FallenStand", 4204)
    a0, a1 = 202.0, 242.0
    r_out = stand_body(a0, a1, [(a0, 212.0, 8), (212.0, 216.0, 5), (216.0, 221.0, 3), (221.0, 229.0, 2), (229.0, a1, 1)], rng, pod="stone_podium")
    W_ = "stone_old"
    back_wall(a0, 213.0, r_out, 43.5, key=W_)
    back_wall(213.0, 224.0, r_out, 12.0, key=W_)
    outside(a0, 213.0, r_out + 12.0, 43.5, 3, key=W_)
    back_wall(224.0, a1, r_out, 3.0, key=W_)
    arcade(a0, a0 + 9.0, r_out + 1.0, 43.5, 30.0, 2, 15.0, 23.0, key=W_)
    cornice(a0, a0 + 9.0, r_out + 1.0, 73.5, key=W_)
    for k in (0, 1, 3):
        put(W_, bbox((8.0, 4.4, 6.4), 0.0), SF(a0 + 1.0 + k * 2.0, r_out + 3.0, 77.5))
    for a, h in ((a0 + 10.2, 26.0), (a0 + 14.4, 11.0)):
        put(W_, bbox((8.0, 8.6, h), 0.0), SF(a, r_out + 5.4, 43.0 if a < 213 else 11.0))
        put(W_, bbox((5.2, 6.6, 6.0), 0.0, (0.6, 0.7)), SF(a + 0.2, r_out + 5.6, (43.0 if a < 213 else 11.0) + h - 1.0))
    end_rail(a0, 8, -1, key=W_)
    end_face(a0, True, 8, None, key=W_)
    end_face(a1, False, 1, key=W_)
    aisle(206.8, 8, key=W_)
    # grass has the broken half: a turf slope over what is left of the seats, the wall's blocks lying in it
    tb = bmesh.new()
    rings = []
    for k in range(13):
        a = 214.0 + (a1 - 0.6 - 214.0) * k / 12
        f = sstep(214.0, 222.0, a)
        hill = 10.0 * math.exp(-((a - 232.5) / 5.0) ** 2) + 5.0 * math.exp(-((a - 221.0) / 4.0) ** 2)
        rings.append([tb.verts.new(SF(a, r, z).translation) for r, z in ((240.0, 4.0), (240.6, 6.6 + 0.4 * math.sin(k * 2.1)), (254.0, 9.0 + hill * 0.5 + 1.4 * math.sin(k * 1.3)), (271.0, 12.0 + hill + (1 - f) * 10.0),
                                                                             (289.0, 12.0 + hill * 0.8 + (1 - f) * 16.0), (303.0, 10.0 + (1 - f) * 18.0), (306.0, 2.0))])
    tb.faces.new(rings[0])
    tb.faces.new(list(reversed(rings[-1])))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(7):
            j = (i + 1) % 7
            tb.faces.new((r0[i], r1[i], r1[j], r0[j]))
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
    put("leaf_turf", tb)
    # THE STONE CHAMPION: the fist up, the head lying against the seats looking at the ring, a shoulder, the broken sword
    fist(SF(233.5, 270.0, 34.0, 0.16) @ Ry(0.07), 1.42)
    stone_head(SF(220.6, 259.0, 19.0, -0.5) @ Ry(-0.62) @ Rx(0.16), 1.12)
    put("stone_statue", ring_prism([(20.0, 0.0), (19.0, 7.0), (12.0, 13.0), (3.0, 16.0)], 10, sy=0.8), SF(227.0, 284.0, 11.0))  # the shoulder, half under the grass
    b_, bm_ = beam((0, 0, 0), (20.0, 4.0, 5.0), 9.0, 9.0, 2.0)
    put("stone_statue", b_, SF(228.0, 282.0, 16.0) @ bm_)
    sw = SF(239.0, 262.0, 4.0, 0.3) @ Ry(0.16)  # his sword, stuck in the ground, broken off
    put("stone_statue", prism([(-4.4, 0), (4.4, 0), (4.0, 34.0), (1.6, 39.0), (-0.6, 33.0), (-3.6, 43.0)], -1.5, 1.5), sw)
    put("cloth_gold", bbox((2.2, 3.6, 30.0), 0.0, (0.8, 1.0)), sw)
    for k in range(20):  # blocks and drums from the wall, lying in the grass, every one seated in it
        a = rng.uniform(214.0, 240.6)
        r = rng.uniform(244.0, 298.0)
        if abs(a - 233.5) < 4.4 and 252 < r < 290 or abs(a - 220.6) < 4.8 and r < 276:
            continue
        s = rng.uniform(6.0, 11.0)
        z = 4.0 + 6.0 * sstep(240.0, 268.0, r)
        if k % 4 == 0:
            b = ring_prism([(s * 0.55, 0), (s * 0.55, s * 1.3)], 9)
            bmesh.ops.transform(b, matrix=Rx(math.pi / 2 - 0.1), verts=b.verts[:])
            put(W_, b, SF(a, r, z + s * 0.6, rng.uniform(0, 3.1)))
        else:
            put(W_, bbox((s * 1.4, s, s * 1.1), 0.0, (0.94, 0.94)), SF(a, r, z, rng.uniform(0, 3.1)) @ Rx(rng.uniform(-0.2, 0.2)))
    for a, r, z, s in ((225.0, 296.0, 10.0, 1.25), (240.0, 292.0, 9.0, 0.95), (213.6, 290.0, 22.0, 0.8)):  # oaks have seeded in the seats
        oak(SF(a, r, z), s, rng)
    a = a0 + 1.2  # ivy over the podium's lip: one ragged curtain with gaps, long trails at the fallen end
    while a < a1 - 0.8:
        if not (213.2 < a < 214.6 or 220.0 < a < 222.4 or 229.6 < a < 230.8):
            for j in range(rng.choice((1, 1, 2, 2, 3)) + (a > 222.0)):
                put("leaf_ivy", lump((5.4 - j * 0.7) * rng.uniform(0.9, 1.15), rng, squash=1.0, jitter=0.24, subdiv=1, flat_bottom=0.6),
                    SF(a + rng.uniform(-0.3, 0.3), 231.6, 5.6 - j * 4.4) @ Matrix.Diagonal((1.0, 0.42, 0.95, 1.0)))
        a += rng.uniform(1.5, 2.3)
    for a, z in ((a0 + 10.0, 66.0), (a0 + 10.4, 58.0), (a0 + 11.0, 47.0), (a0 + 5.0, 74.0), (a0 + 12.6, 42.0), (a0 + 14.2, 24.0)):
        put("leaf_ivy", lump(rng.uniform(5.0, 7.4), rng, squash=1.0, jitter=0.24, subdiv=1, flat_bottom=0.6), SF(a, r_out + 1.4, z) @ Matrix.Diagonal((1.0, 0.6, 0.95, 1.0)))
    for p, r_, z_ in ((SF(233.5, 258.0, 22.0), 5.6, 0), (SF(235.2, 262.0, 25.0), 5.0, 0), (SF(232.0, 258.6, 17.0), 6.2, 0)):  # and up the champion's arm
        put("leaf_ivy", lump(r_, rng, squash=1.1, jitter=0.24, subdiv=1, flat_bottom=0.6), p)
    C_ = Crowd(rng)  # the few who come here: the old fans on the last good seats, children at the great head
    seats_crowd(C_, a0 + 1.4, 211.6, 8, (("cloth_green", "cloth_white", "bark_timber"), ("bark_timber", "cloth_green", "cloth_gold")), 0.5, rng, lambda a, k: abs(a - 206.8) < 1.1, arms=0.12, s=1.5)
    for a, r, z, c in ((216.2, 246.0, 8.4, "cloth_red"), (225.4, 247.0, 8.0, "cloth_gold"), (226.6, 248.0, 8.0, "cloth_green"), (229.0, 249.0, 9.4, "cloth_white"), (237.4, 248.0, 8.2, "cloth_blue")):
        C_.one(SF(a, r, z, rng.uniform(-0.6, 0.6)), c, "bark_dark", 1.3, stand=True, up=rng.random() < 0.4)
    C_.done()
    life("crowd", a0=a0, a1=212.0, rows=8, reg=REG[0])


for _n, _ms in (("RoyalStand", 0.0), ("GreatStand", 0.0), ("OldStand", 0.35), ("FallenStand", 0.8)):
    paints_for(_n, stand=True, moss=_ms)
STAND_JOBS = {"RoyalStand": royal_stand, "GreatStand": great_stand, "OldStand": old_stand, "FallenStand": fallen_stand}
