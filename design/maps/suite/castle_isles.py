"""MAP 4's OTHER ISLANDS (map4-4, 2026-12-02): everything castle_layout.py places but the tiltyard and the stands. castle.py
execs this file into its namespace, after castle_parts.py and castle_stands.py. EACH ISLAND ONE JOB AND ONE IDEA:

  N    Keep      THE GREAT CASTLE        EVERY TOWER CLIMBS TO ONE: walls, gate towers, hall and keep step up to the great tower
  NW   Roost     THE DRAGON'S ROOST      HER NEST ON A BURNT TOWER: three great eggs over the broken wall, stolen gold under it
  NE   Abbey     THE ABBEY               ONE GREAT ROSE WINDOW: pale stone, the glass the only strong colour, open bells over it
  W    Village   THE MARKET VILLAGE      THE MAYPOLE IN THE MARKET: ribbons and dancers on the green, crooked houses climbing round it
  SE   Siege     THE SIEGE YARD          THE TREBUCHET BECAME A SWING: the war is over, garlands on its arm, children on its sling
  SW   Smithy    THE SMITHY, ARMOURY     THE HALL ROOFED WITH SHIELDS: under the forge's great chimney, an anvil as big as a cart
  NNW  Forest    THE ROYAL FOREST        THE KING'S OAK: one oak as tall as a tower, the hunting lodge built into it
  NNE  Bridge    THE KING'S BRIDGE       ONE SPAN OVER NOTHING: two crags, one great arch between them, the toll tower on its back
       Far       THE FAR RING            wooded hills, watchtowers, one far castle; nothing behind the tiltyard's canopy; the south open

The tiltyard's things stay its own: no tents, no red against blue, no two-tailed banners on poles, no king. What is behind a
stand and under its top line (the layout's rule) gets no detail. Places are castle_layout.py's, but for the abbey: moved round
8 degrees to the north so the royal stand's crown and the abbey's front each have their own sky, and the smithy: moved round 7 degrees
to the west so its chimney does not stand on the fallen stand's fist.
"""


def isle_at(name, x, y, rx, rz, top, depth, seed, bank=None, worn=None, earth=None):
    POSE.seed(77)
    rng = random.Random(seed)
    I = Isle(name, x, -y, rx, rz, top, depth, rng, bank=bank)
    if worn is not None:
        I.worn = worn
    if earth is not None:
        I.earth = earth
    return I, rng


def folk(I, spots, rng, s=1.7, cols=("cloth_red", "cloth_blue", "cloth_gold", "cloth_white", "bark_timber", "cloth_green")):
    """Townsfolk standing about: (u, v, yaw or None, colour or None, arms up)."""
    C_ = Crowd(rng, "folk")
    for u, v, yaw, col, up in spots:
        C_.one(I.on(u, v, rng.uniform(0, 6.28) if yaw is None else yaw), col or rng.choice(cols), rng.choice(("bark_dark", "cloth_white", "cloth_gold", "bark_dark")), s * rng.uniform(0.9, 1.1), up=up, stand=True)
    C_.done()


def window(m, w, h, pane="cloth_shadow", frame="stone_honey", pointed=True, sill=True):
    put(pane, arch_panel(w, h, -0.5, 0.4, pointed=pointed, seg=5), m)
    if sill:
        put(frame, bbox((w + 2.4, 1.8, 1.4), 0.0), m @ T(0, -0.2, -1.4))


# --- N: EVERY TOWER CLIMBS TO ONE ------------------------------------------------------------------------------------------------
def great_castle():
    """Seen at 770 studs through the north gap, about a pixel a stud, from a little below: a SILHOUETTE and big value steps.
    The curtain wall in the sun, dark gate, warm tiled cones low, blue slate high, one long red standard at the very top."""
    I, rng = isle_at("Keep", 0.0, 770.0, 235.0, 205.0, 40.0, 190.0, 4301, bank=lambda u, v: 34.0 * sstep(0.62, 0.4, math.hypot(u / 235.0, (v - 22.0) / 205.0)))
    fnd(I, rings=(0.2, 0.4, 0.5, 0.62, 0.84, 0.96), n=52, breaks=((FRONT + 0.98, 0.13),), butt=66.0, sz=0.2, walled=1.7)
    m = I.M @ T(0, 0, I.top)
    W_ = "stone_honey"
    # the curtain: a broad front with a step back at each side; its towers, each its own height and head
    pts = [(-204, 40), (-192, -72), (-118, -142), (-38, -162), (38, -162), (118, -142), (192, -72), (204, 40)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        if i != 3:
            wall_run(m, p, q, (48.0, 54.0, 58.0, 0, 58.0, 54.0, 48.0)[i], th=11.0, z0=-8.0, step=13.0)
    for (u, v), r, h, rf, rh, fl in (((-118, -142), 17.0, 84.0, "stone_tile", 40.0, None), ((118, -142), 18.0, 78.0, None, 0, "cloth_gold"), ((-192, -72), 20.0, 112.0, "stone_tile", 48.0, "cloth_red"),
                                     ((192, -72), 19.0, 98.0, "stone_slate", 46.0, None), ((-204, 40), 17.0, 92.0, "stone_slate", 42.0, None), ((204, 40), 17.0, 86.0, "stone_tile", 40.0, "cloth_gold")):
        ftower(m @ T(u, v, 0), r, h, rf, rh, flag=fl, n=12, slits=(0.0, 0.9 if u < 0 else -0.9), bands=(h * 0.55,), foot=10.0, fs=2.2)
    # the gatehouse: two fat towers, the dark gate between them, the king's arms over it
    for sx in (-1, 1):
        ftower(m @ T(sx * 37.0, -166.0, 0), 20.0, 100.0 + 8.0 * (sx < 0), "stone_tile", 46.0, flag="cloth_red" if sx < 0 else "cloth_gold", n=14, slits=(0.0, -sx * 0.6), bands=(34.0, 76.0), foot=12.0, fs=2.4)
        with moving("hang", m @ T(sx * 37.0, -166.0 - 21.4, 72.0), drop=48.0, w=15.0, free=0):
            put("cloth_red" if sx < 0 else "cloth_gold", prism([(-7.5, 24.0), (7.5, 24.0), (7.5, 72.0), (-7.5, 72.0)], -22.0, -20.8), m @ T(sx * 37.0, -166.0, 0))
            put("cloth_gold" if sx < 0 else "cloth_red", charge("tower", 12.0, 16.0, -22.6, -21.9), m @ T(sx * 37.0, -166.0, 46.0))
            put("cloth_gold" if sx < 0 else "cloth_red", bbox((15.0, 1.6, 3.0), 0.0), m @ T(sx * 37.0, -166.0 - 21.6, 26.0))
    g = m @ T(0, -164.0, 0)
    put(W_, arch_wall(44.0, 82.0, 26.0, 42.0, 26.0, seg=8), g)
    put("cloth_shadow", arch_panel(27.0, 42.0, 14.0, 15.0, seg=8), g)
    with moving("gate", g @ T(0, 2.0, 18.0), castle=1):
        for k in range(5):
            put("metal_steel", bbox((1.7, 1.6, 22.0 - abs(k - 2) * 1.6), 0.0), g @ T((k - 2) * 5.0, 2.0, 18.0))
        for z in (21.0, 29.0):
            put("metal_steel", bbox((25.0, 1.4, 1.7), 0.0), g @ T(0, 2.0, z))
    put(W_, bbox((46.0, 30.0, 4.0), 0.0), g @ T(0, 12.0, 81.0))
    for k in range(4):
        put(W_, bbox((6.0, 4.0, 6.4), 0.0), g @ T((k - 1.5) * 11.0, -1.0, 84.6))
        put(W_, bbox((4.2, 4.4, 5.6), 0.0, (1.0, 1.6)), g @ T((k - 1.5) * 11.0, -1.0, 75.6))
    put("cloth_red", bbox((20.0, 1.4, 20.0), 0.0), g @ T(0, -0.6, 49.0))
    put("cloth_gold", charge("tower", 16.0, 17.0, -2.4, -1.2), g @ T(0, 0, 50.0))
    # the old causeway toward the colosseum, broken off in the air: a deck carried on a half arch out of the rock
    L0, L1 = -178.0, -284.0
    c = [(L0, -4.0), (L1, -4.0), (L1 + 3.0, -12.0), (L1 + 14.0, -17.0)] + [(L1 + 14.0 + (L0 + 2.0 - L1 - 14.0) * k / 6, -17.0 - 62.0 * (k / 6) ** 2.2) for k in range(1, 7)]
    b = prism([(-y, z) for y, z in c], -14.0, 14.0)
    put(W_, b, m @ Rz(math.pi / 2) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Rz(math.pi))
    put("stone_seat", bbox((29.0, L0 - L1 - 8.0, 3.2), 0.0), m @ T(0, (L0 + L1) / 2 + 4.0, -5.0))
    for sx in (-1, 1):
        for k in range(8):
            if (sx, k) in ((1, 7), (-1, 5)):
                continue
            put(W_, bbox((3.6, 9.4, 8.0), 0.0), m @ T(sx * 13.4, L0 - 8.0 - k * 12.0, -3.0))
    # inside: the hall, the keep, the towers; each behind and above the last, all leading up to the great tower
    up = m @ T(0, 0, 30.0)
    h = up @ T(-74.0, -44.0, 0)
    put(W_, bbox((86.0, 44.0, 58.0), 0.0), h @ T(0, 0, -6.0))
    for k in range(5):
        window(h @ T((k - 2) * 16.0, -22.2, 22.0), 7.4, 23.0, pane="cloth_ember" if k in (1, 2) else "cloth_shadow")
        put(W_, bbox((4.0, 5.0, 50.0), 0.0, (1.0, 0.4)), h @ T((k - 2.5) * 16.0, -23.0, -4.0))
    put(W_, bbox((4.0, 5.0, 50.0), 0.0, (1.0, 0.4)), h @ T(2.5 * 16.0, -23.0, -4.0))
    gable(h @ T(0, 0, 52.0) @ Rz(math.pi / 2), 44.0, 86.0, 34.0, W_)
    roof(h @ T(0, 0, 52.0) @ Rz(math.pi / 2), 44.0, 86.0, 34.0, "stone_slate", over=3.0, th=2.4)
    k_ = up @ T(44.0, 4.0, 0)
    put(W_, bbox((92.0, 78.0, 136.0), 0.0, (0.97, 0.97)), k_ @ T(0, 0, -8.0))
    put(W_, bbox((97.0, 83.0, 5.0), 0.0), k_ @ T(0, 0, 124.0))
    put(W_, bbox((94.0, 80.0, 2.6), 0.0), k_ @ T(0, 0, 66.0))
    for i in range(7):
        put(W_, bbox((7.6, 5.0, 8.0), 0.0), k_ @ T((i - 3) * 14.0, -39.0, 128.6))
    for i in range(4):
        for sx in (-1, 1):
            put(W_, bbox((5.0, 7.6, 8.0), 0.0), k_ @ T(sx * 46.0, (i - 1.5) * 18.0 - 4.0, 128.6))
    for x, z in ((-28, 84), (0, 84), (28, 84), (-28, 34), (28, 34)):
        window(k_ @ T(x, -38.6, z), 8.0, 20.0, pane="cloth_ember" if (x, z) == (0, 84) else "cloth_shadow")
    with moving("hang", k_ @ T(0, -39.9, 74.0), drop=46.0, w=18.0, free=0):
        put("cloth_red", prism([(-9, 28), (9, 28), (9, 74), (-9, 74)], -40.4, -39.4), k_)
        put("cloth_gold", charge("sun", 15.0, 15.0, -41.0, -40.2), k_ @ T(0, 0, 44.0))
    for sx, hh in ((-1, 150.0), (1, 168.0)):
        ftower(k_ @ T(sx * 47.0, -38.0, 0), 13.0, hh, "stone_slate", 44.0, flag=None, n=10, slits=(0.0,), bands=(hh * 0.5,), fs=2.2)
    ftower(k_ @ T(47.0, 38.0, 0), 13.0, 158.0, "stone_slate", 42.0, flag="cloth_gold", n=10, slits=(), fs=2.2)
    ftower(up @ T(-112.0, 22.0, 0), 18.0, 124.0, "stone_tile", 50.0, flag="cloth_gold", n=12, slits=(0.0,), bands=(70.0,), fs=2.4)
    ftower(up @ T(-66.0, 40.0, 0), 19.0, 176.0, "stone_slate", 60.0, flag="cloth_red", n=12, slits=(0.0, 0.7), bands=(100.0, 140.0), fs=2.4)
    t = up @ T(-14.0, 34.0, 0)  # THE GREAT TOWER
    ftower(t, 30.0, 262.0, None, n=16, merl=12, slits=(0.0, -0.8, 0.8), bands=(120.0, 190.0))
    put(W_, ring_prism([(23.0, 262.0), (23.0, 290.0), (25.0, 292.0)], 14), t)
    put("stone_slate", ring_prism([(29.0, 291.0), (30.0, 293.0), (14.0, 332.0), (0.8, 376.0)], 14), t)
    put("cloth_gold", gem(4.2), t @ T(0, 0, 373.0))
    for a in (0.0, 1.05, -1.05):
        window(t @ Rz(a) @ T(0, -22.8, 268.0), 6.6, 17.0, pane="cloth_ember", sill=False)
    for a, hh in ((-0.9, 214.0), (0.95, 238.0)):  # two hanging turrets high on its sides
        q = t @ Rz(a) @ T(0, -30.0, 0)
        put(W_, ring_prism([(1.0, hh - 34.0), (8.0, hh - 14.0), (8.6, hh - 12.0), (8.6, hh + 16.0), (10.0, hh + 19.0)], 10), q)
        put("stone_tile" if a < 0 else "stone_slate", ring_prism([(11.2, hh + 18.4), (11.8, hh + 19.4), (0.5, hh + 48.0)], 10), q)
        put("cloth_gold", gem(1.9), q @ T(0, 0, hh + 46.6))
    s = t @ T(0, 0, 378.0)
    put("bark_dark", cone(1.7, 40.0, 6, r2=1.0), s)
    with moving("standard", s, L=60.0, z0=12.0, z1=34.0):
        put("cloth_red", prism([(0, 12.0), (30.0, 15.0), (58.0, 12.0), (46.0, 20.0), (60.0, 27.0), (30.0, 31.0), (0, 34.0)], -0.6, 0.6), s)
        put("cloth_gold", prism([(0, 20.0), (32.0, 21.4), (32.0, 25.0), (0, 26.4)], -1.0, 1.0), s)
    life("standard", m=s, reg=REG[0])
    for u, v, q in ((-150, -90, 2.0), (-162, -28, 2.2), (150, -86, 1.9), (160, -20, 2.3), (118, 100, 2.6), (-120, 104, 2.8)):  # the ward's oaks show over the wall
        oak(I.on(u, v, 0.0, -0.3), q, rng)
    C_ = Crowd(rng, "watch")  # the watch on the wall: each walks his stretch (dx, dy: along it)
    for u, v, z, dx, dy in ((-76, -147, 57.4, 80, -20), (70, -149, 57.4, 80, 20), (-157, -103, 53.4, 74, -70), (155, -105, 53.4, 74, 70)):
        C_.one(m @ T(u, v, z), "cloth_red", "metal_steel", 2.2, stand=True, dx=dx, dy=dy)
    C_.done()


# --- NW: HER NEST ON A BURNT TOWER -----------------------------------------------------------------------------------------------
def roost():
    """Only what is over the great stand's sails is seen from the floor: the tower's head, the nest, the eggs. The broken wall
    stands at the BACK, so the arena looks into the nest. The crag and the bones below are for whoever is launched."""
    NZ = 112.0  # the nest over the island's top
    I, rng = isle_at("Roost", -299.0, 375.0, 90.0, 86.0, 80.0, 150.0, 4302, worn=lambda u, v, n: P.smoothstep(60.0, 20.0, np.hypot(u, v) + n * 60.0), earth=srgb(76, 64, 66))
    fnd(I, wall="stone_burnt", turf="leaf_burntturf", breaks=((FRONT, 0.5), (2.0, 0.6)), butt=0, sz=0.3, n=32, ivy=False, rings=(0.5, 0.84, 0.96))
    m = I.M @ T(0, 0, I.top)
    for u, v, w, d, h in ((0, 10, 96, 80, 62), (-34, -24, 46, 44, 44), (38, -14, 44, 46, 52), (14, -40, 34, 30, 26), (-20, 40, 50, 40, 56)):  # the crag the tower stands on
        put("stone_crag", crag(w, d, h + 34.0, rng, 7), m @ T(u, v, -34.0) @ Rz(rng.uniform(0, 6.28)))
    t = m @ T(0, 8.0, 0)
    n = 14
    put("stone_burnt", ring_prism([(37.0, 24.0), (33.0, 44.0), (30.0, 66.0), (29.0, NZ - 8.0), (32.0, NZ - 3.0), (32.0, NZ)], n), t)
    put("stone_soot", ring_prism([(29.7, NZ - 36.0), (29.6, NZ - 31.0), (29.9, NZ - 8.5)], n, close_bottom=False, close_top=False), t)  # the scorch
    for k in range(9):  # tongues of scorch running down the wall
        a = (k + rng.uniform(-0.2, 0.2)) / 9 * math.tau
        L = rng.uniform(10.0, 26.0)
        put("stone_soot", prism([(-4.6, 0), (4.6, 0), (2.0, -L * 0.6), (0, -L)], -0.7, 0.9), t @ Rz(a) @ T(0, -29.9, NZ - 35.0))
    for k in range(3):  # three claw marks raked across the front
        put("cloth_shadow", prism([(-1.3, 0), (1.3, 1.0), (3.8, 21.0), (2.0, 22.0)], -0.7, 0.5), t @ T(-9.0 + k * 6.6, -30.4, NZ - 64.0) @ Ry(0.12))
    window(t @ Rz(0.62) @ T(0, -30.4, 72.0), 7.0, 15.0, frame="stone_burnt")
    for k, hh in enumerate((10.0, 17.0, 24.0, 20.0, 13.0)):  # the broken crown: teeth of the old wall, at the back
        a = math.pi + (k - 2) * 0.42
        put("stone_burnt", bbox((12.6, 6.0, hh), 0.0, (0.86, 0.9)), t @ Rz(a) @ T(0, -29.0, NZ - 1.0))
        put("stone_soot", bbox((8.4, 6.6, 3.0), 0.0, (0.5, 0.7)), t @ Rz(a) @ T(0.6, -29.0, NZ - 1.6 + hh))
    # the nest: a woven bowl of whole tree trunks, some sticking far out
    put("bark_dark", ring_prism([(24.0, -2.0), (36.0, 6.0), (38.0, 11.0), (30.0, 12.0), (24.0, 7.0)], 14, close_top=True), t @ T(0, 0, NZ))
    for k in range(30):
        a = k / 30 * math.tau + rng.uniform(-0.1, 0.1)
        L = rng.uniform(26.0, 40.0)
        q = t @ T(0, 0, NZ + rng.uniform(1.5, 11.5)) @ Rz(a) @ T(0, -35.0 + rng.uniform(-1.5, 1.5), 0) @ Rz(rng.uniform(-0.3, 0.3)) @ Ry(rng.uniform(-0.14, 0.14))
        put("bark_timber" if k % 3 else "bark_dark", rod(Vector((-L / 2, 0, 0)), Vector((L / 2, 0, 0)), rng.uniform(1.3, 2.1), 5), q)
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        put("bark_timber", rod(Vector((0, -28.0, 3.0)), Vector((rng.uniform(-6, 6), -52.0, rng.uniform(8.0, 17.0))), 1.4, 5), t @ T(0, 0, NZ) @ Rz(a))
    # the eggs: crimson and gold like their mother, speckled (the speckles are paint: _egg_paint), taller than a man five times over
    for x, y, r, lean in ((-12.5, -11.0, 11.6, -0.2), (12.0, -12.0, 10.8, 0.22), (0.0, 9.0, 12.4, 0.04)):
        with moving("egg", t @ T(x, y, NZ + 4.0), r=r):
            put("cloth_egg", ring_prism([(r * 0.6, 0.0), (r * 0.94, r * 0.5), (r, r), (r * 0.93, r * 1.5), (r * 0.72, r * 1.96), (r * 0.42, r * 2.26), (r * 0.12, r * 2.4)], 12), t @ T(x, y, NZ + 4.0) @ Ry(lean))
    life("nest", m=t @ T(0, 0, NZ))
    with moving("hang", t @ Rz(-0.42) @ T(0, -37.5, NZ + 4.0), drop=30.0, w=16.0, free=1):
        put("cloth_red", prism([(-8, 0), (8, 0), (7, -22), (3, -17), (0, -30), (-4, -19), (-8, -25)], -0.6, 0.6), t @ Rz(-0.42) @ T(0, -37.5, NZ + 4.0))  # a stolen banner, torn
        put("cloth_gold", charge("tower", 10.0, 11.0, -1.2, 1.0), t @ Rz(-0.42) @ T(0, -37.5, NZ - 13.0))
    # her hoard on the crag's shoulder, old bones, burnt trees
    g = m @ T(32.0, -38.0, 30.0)
    put("cloth_gold", lump(15.0, rng, squash=0.5, jitter=0.12, subdiv=1, flat_bottom=0.3), g)
    for k in range(6):
        put("cloth_gold", shield_disc(rng.uniform(3.0, 4.6), 8), g @ T(rng.uniform(-13, 13), rng.uniform(-13, -6), rng.uniform(2.0, 6.0)) @ Rz(rng.uniform(-0.8, 0.8)) @ Rx(rng.uniform(-0.9, -0.2)))
    b = m @ T(-40.0, -44.0, 12.0) @ Rz(0.5)
    put("bone_pale", rod(Vector((-19, 0, 10)), Vector((19, 0, 6)), 1.9, 5), b)
    for k in range(5):
        x = -14 + k * 7.0
        for s in (-1, 1):
            q = bmesh.new()
            tube(q, [(x, 0, 9.4 - k), (x, s * 9, 9.0 - k), (x, s * 12, 0.0), (x, s * 8.5, -8.0)], [1.2, 1.3, 1.0, 0.5], sides=4)
            put("bone_pale", q, b)
    put("bone_pale", bbox((12.0, 8.0, 7.0), 1.2, (0.7, 0.8)), b @ T(27.0, 0, 0.0))
    for k in range(6):
        a = FRONT + (k - 2.5) * 0.85
        u, v = I.edge_at(a, 0.84)
        q = I.on(u, v, rng.uniform(0, 6.28))
        tb = bmesh.new()
        tube(tb, [(0, 0, -2), (1, 0, 14), (3, 1, 30), (2, 3, 42)], [2.8, 2.2, 1.4, 0.3], sides=5)
        tube(tb, [(1.4, 0, 17), (8, 2, 25), (11, 2, 33)], [1.2, 0.8, 0.2], sides=4)
        tube(tb, [(2.0, 0, 23), (-4, -3, 30)], [1.0, 0.2], sides=4)
        put("stone_soot", tb, q)


# --- NE: ONE GREAT ROSE WINDOW ------------------------------------------------------------------------------------------------------
def abbey():
    """A monastery on a high rock over the royal stand. Pale stone and dark yews; the rose window is the only strong colour and
    faces the arena; a tall spire with open bells on one side, a tower that was never finished on the other."""
    I, rng = isle_at("Abbey", 411.0, 490.0, 128.0, 120.0, 205.0, 160.0, 4303, worn=lambda u, v, n: P.smoothstep(16.0, 6.0, np.abs(u - 8.0) + n * 10.0) * P.smoothstep(-20.0, -50.0, v))
    fnd(I, breaks=((FRONT - 0.42, 0.62), (FRONT + 0.86, 0.3), (2.2, 0.4)), butt=0, sz=0.27, n=40, foot=(44.0, 52.0, 60.0), crag_lift=12.0)
    A_, SL = "stone_abbey", "stone_slate"
    m = I.M @ T(8.0, -16.0, I.top) @ Rz(-0.2)
    W1, NH, NR, NL = 50.0, 56.0, 32.0, 104.0  # the nave: its width, wall, roof's rise and length
    put(A_, bbox((W1, NL, NH + 4.0), 0.0), m @ T(0, NL / 2, -4.0))
    gable(m @ T(0, NL / 2, NH), W1, NL, NR, A_)
    roof(m @ T(0, NL / 2 + 1.6, NH), W1, NL - 4.0, NR, SL, over=2.6, th=2.2)
    put(A_, prism([(-W1 / 2 - 3, NH - 4.0), (0, NH + NR + 5.0), (W1 / 2 + 3, NH - 4.0), (W1 / 2 + 3, NH + 2.0), (0, NH + NR + 12.0), (-W1 / 2 - 3, NH + 2.0)], -3.2, 2.4), m)  # the front gable's coping
    put("cloth_gold", charge("cross", 9.0, 12.0, -0.9, 0.9), m @ T(0, -0.4, NH + NR + 10.6))
    put(A_, bbox((W1 + 2.0, 4.0, 3.0), 0.0), m @ T(0, -1.0, 27.0))
    # THE ROSE: a stone ring, twelve petals of glass, a gold eye
    r = m @ T(0, -1.6, 51.0)
    R_ = 18.5
    put(A_, rose_ring(R_ * 1.16, R_ * 0.96, 12, -2.2, 1.0), r)
    put("cloth_shadow", disc_y(R_, 16, -0.2, 0.4), r)
    for k in range(12):
        a = (k + 0.5) / 12 * math.tau
        a0_, a1_ = a - 0.2, a + 0.2
        p = [(math.cos(q) * rr, math.sin(q) * rr) for q, rr in ((a0_, R_ * 0.42), (a0_ - 0.02, R_ * 0.8), (a, R_ * 0.95), (a1_ + 0.02, R_ * 0.8), (a1_, R_ * 0.42))]
        put(("cloth_blue", "cloth_red")[k % 2], prism(p, -0.9, 0.0), r)
        put("cloth_gold" if k % 2 else "cloth_ember", disc_y(R_ * 0.1, 6, -0.8, 0.0), r @ T(math.cos(a + math.pi / 12) * R_ * 0.86, 0, math.sin(a + math.pi / 12) * R_ * 0.86))
    put(A_, rose_ring(R_ * 0.42, R_ * 0.32, 12, -1.6, 0.6), r)
    put("cloth_ember", disc_y(R_ * 0.32, 8, -1.0, 0.0), r)
    life("rose", m=r, r=R_)
    # the door: three receding pointed arches, a red door with gold straps
    for k, (w, h, y) in enumerate(((24.0, 27.0, -4.2), (19.6, 23.6, -2.8))):
        put(A_, arch_wall(w + 5.0 - k, h + 4.0 - k, w - 4.0, h - 2.0, 3.0, pointed=True), m @ T(0, y, -1.0))
    put("cloth_red", arch_panel(15.4, 20.6, -1.4, 0.2, pointed=True), m)
    put("cloth_gold", bbox((14.4, 0.8, 1.3), 0.0), m @ T(0, -1.5, 5.0))
    put("cloth_gold", bbox((13.4, 0.8, 1.3), 0.0), m @ T(0, -1.5, 11.0))
    put("bark_dark", bbox((0.7, 0.8, 18.0), 0.0), m @ T(0, -1.6, 0))
    put("stone_seat", bbox((34.0, 12.0, 3.0), 0.0, (0.86, 0.7)), m @ T(0, -8.0, -1.6))
    # the bell tower and its spire (left), the unfinished tower (right)
    b = m @ T(-(W1 / 2 + 11.0), 9.0, 0)
    put(A_, bbox((27.0, 27.0, 92.0), 0.0, (0.95, 0.95)), b @ T(0, 0, -5.0))
    for z in (28.0, 62.0, 86.0):
        put(A_, bbox((29.0, 29.0, 2.8), 0.0), b @ T(0, 0, z))
    window(b @ T(0, -13.9, 36.0), 6.0, 20.0, frame=A_)
    window(b @ T(0, -14.0, 8.0), 5.0, 13.0, frame=A_)
    for k in range(4):  # the belfry: an open arch each way, the great bell in it
        put(A_, arch_wall(25.6, 32.0, 14.0, 26.0, 4.2, pointed=True), b @ T(0, 0, 88.0) @ Rz(k * math.pi / 2) @ T(0, -12.8, 0))
        put(A_, bbox((4.4, 4.4, 15.0), 0.0, (0.1, 0.1)), b @ Rz(k * math.pi / 2) @ T(-11.6, -11.6, 122.0))
    put(A_, bbox((29.0, 29.0, 3.4), 0.0), b @ T(0, 0, 119.6))
    put("bark_dark", bbox((24.0, 2.6, 2.6), 0.0), b @ T(0, 0, 112.0))
    with moving("bell", b @ T(0, 0, 112.6)):
        put("cloth_gold", ring_prism([(6.6, 0.0), (5.4, 2.4), (4.0, 6.4), (3.4, 10.4), (1.4, 12.4)], 10), b @ T(0, 0, 99.8))
        put("cloth_gold", gem(1.5), b @ T(0, 0, 97.6))
    life("bell", m=b @ T(0, 0, 112.0))
    put(SL, ring_prism([(17.0, 122.0), (17.4, 123.4), (9.4, 158.0), (0.8, 212.0)], 8), b @ Rz(math.pi / 8 * 0))
    put("cloth_gold", gem(2.5), b @ T(0, 0, 209.4))
    put("cloth_gold", charge("cross", 9.0, 13.0, -0.9, 0.9), b @ T(0, 0, 213.6))
    c = m @ T(W1 / 2 + 10.0, 9.0, 0)
    put(A_, bbox((25.0, 25.0, 72.0), 0.0, (0.96, 0.96)), c @ T(0, 0, -5.0))
    for z in (28.0, 60.0):
        put(A_, bbox((27.0, 27.0, 2.8), 0.0), c @ T(0, 0, z))
    window(c @ T(0, -12.9, 34.0), 6.0, 19.0, frame=A_)
    for x, y, h in ((-9, -9, 13.0), (9, -9, 6.0), (9, 9, 10.0), (-9, 9, 4.0), (0, -10, 4.0)):
        put(A_, bbox((6.4, 6.4, h), 0.0), c @ T(x, y, 66.4))
    put("bark_timber", bbox((1.6, 1.6, 26.0), 0.0), c @ T(0, 2.0, 66.0))  # the masons' hoist on it, still there
    b_, bm_ = beam((0, 2.0, 88.0), (17.0, -6.0, 93.0), 1.4, 1.5)
    put("bark_timber", b_, c @ bm_)
    with moving("hoist", c @ T(16.4, -5.8, 92.6)):
        put("cloth_white", rod(Vector((16.4, -5.8, 92.6)), Vector((16.4, -5.8, 76.0)), 0.4, 4), c)
        put(A_, bbox((6.0, 5.0, 4.4), 0.0), c @ T(16.4, -5.8, 71.8))
    # the aisle and its flying buttresses on the sunny side; the transept behind
    for sx in (-1, 1):
        put(A_, bbox((13.0, NL - 26.0, 26.0), 0.0), m @ T(sx * (W1 / 2 + 6.0), NL / 2 + 13.0, -2.0))
        put(SL, prism([(0, 13.0), (14.0, 0), (14.0, 2.2), (0, 15.4)] if sx > 0 else [(0, 13.0), (-14.0, 0), (-14.0, 2.2), (0, 15.4)], 26.0, NL), m @ T(sx * W1 / 2, 0, 23.0))
        for k in range(3):
            y = 38.0 + k * 22.0
            put(A_, bbox((6.0, 5.0, 48.0), 0.0, (0.8, 0.9)), m @ T(sx * (W1 / 2 + 22.0), y, -3.0))
            put(A_, cone(3.4, 9.0, 4), m @ T(sx * (W1 / 2 + 22.0), y, 44.6) @ Rz(math.pi / 4))
            b_, bm_ = beam((sx * (W1 / 2 + 21.0), y, 36.0), (sx * (W1 / 2 - 1.0), y, 52.0), 3.0, 4.0)
            put(A_, b_, m @ bm_)
    tr = m @ T(0, 74.0, 0)
    put(A_, bbox((100.0, 34.0, NH - 4.0), 0.0), tr)
    roof(tr @ T(0, 0, NH - 5.0) @ Rz(math.pi / 2), 34.0, 100.0, 26.0, SL)
    gable(tr @ T(0, 0, NH - 5.0) @ Rz(math.pi / 2), 34.0, 100.0, 26.0, A_)
    # the cloister to the right, the graves to the left, yews, a dry wall with a gate
    q = I.M @ T(78.0, 4.0, I.top) @ Rz(-0.2)
    for k in range(4):
        put(A_, arch_wall(13.0, 16.0, 8.4, 12.4, 3.0), q @ T((k - 1.5) * 13.0, -20.0, -1.0))
    put(SL, prism([(-20.0, 14.6), (-4.0, 22.0), (-4.0, 24.0), (-23.0, 15.4)], -27.0, 27.0), q @ Rz(-math.pi / 2) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Diagonal((-1, 1, 1, 1)) @ Rz(math.pi))
    put(A_, bbox((52.0, 13.0, 17.0), 0.0), q @ T(0, -10.6, -1.0))
    for k in range(9):
        u, v = -78.0 + (k % 3) * 13.0 + (k // 3) * 3.0, -48.0 - (k // 3) * 12.0
        put("stone_honey", bbox((4.6, 1.8, 7.6), 0.0, (0.8, 1.0)) if k % 2 else charge("cross", 6.0, 10.0, -0.9, 0.9), I.on(u, v, rng.uniform(-0.3, 0.3)) @ T(0, 0, -0.6))
    for t, f, h in ((-2.5, 0.82, 34.0), (-2.2, 0.88, 28.0), (-1.95, 0.88, 36.0), (-1.1, 0.88, 30.0), (-0.85, 0.86, 38.0), (-0.5, 0.86, 32.0), (0.0, 0.84, 36.0), (-2.9, 0.84, 38.0), (0.6, 0.84, 42.0), (2.6, 0.84, 42.0)):
        u, v = I.edge_at(t, f)
        yew(I.on(u, v), h, rng)
    folk(I, [(4, -62, 0.1, "bark_timber", False), (10, -66, -0.2, "bark_timber", False), (16, -70, 0.1, "bark_timber", False), (-58, -52, 2.0, "bark_timber", False)], rng, 2.0)


def disc_y(r, n, y0, y1):
    return prism([(math.cos(k / n * math.tau) * r, math.sin(k / n * math.tau) * r) for k in range(n)], y0, y1)


def rose_ring(r1, r0, n, y0, y1):
    """A stone ring standing upright, facing -y."""
    b = annulus(r0, r1, -y1, -y0, n)
    bmesh.ops.transform(b, matrix=Rx(math.pi / 2), verts=b.verts[:])
    return b


# --- W: THE MAYPOLE IN THE MARKET ------------------------------------------------------------------------------------------------------
def jetty(m, w, d, st, rf, rng, shut="cloth_green", rise=None, side=False, lean=0.0, chim=True, h0=11.0, h1=10.5):
    """A crooked old town house: a stone ground floor, plastered storeys each hanging out over the one below, dark timbers, a
    steep roof (its gable to the arena, or its long side when `side`)."""
    m = m @ Ry(lean)
    put("stone_honey", bbox((w, d, h0 + 3.0), 0.0), m @ T(0, 0, -3.0))
    put("cloth_shadow", arch_panel(4.6, 8.0, -0.5, 0.2, seg=4), m @ T(-w * 0.22, -d / 2, 0))
    put("bark_dark", bbox((5.0, 0.8, 4.6), 0.0), m @ T(w * 0.2, -d / 2 - 0.2, 3.4))
    z = h0
    for k in range(st):
        ww, dd = w + 3.0 * (k + 1), d + 3.0 * (k + 1)
        put("paint_plaster", bbox((ww, dd, h1), 0.0), m @ T(0, 0, z))
        put("bark_dark", bbox((ww + 1.2, dd + 1.2, 1.7), 0.0), m @ T(0, 0, z - 0.6))
        y = -dd / 2 - 0.3
        for x in (-0.5, -0.17, 0.17, 0.5):
            put("bark_dark", bbox((1.5, 1.2, h1), 0.0), m @ T(x * (ww - 1.0), y + 0.3, z))
        for sx in (-1, 1):
            b_, bm_ = beam((sx * ww * 0.47, y, z + 1.0), (sx * ww * 0.2, y, z + h1 - 0.6), 1.2, 0.8)
            put("bark_dark", b_, m @ bm_)
            put("bark_dark", bbox((1.2, 1.5, h1), 0.0), m @ T(sx * (ww / 2), 0, z))
        put("cloth_shadow", bbox((4.4, 0.9, 5.2), 0.0), m @ T(0, y + 0.2, z + 2.6))
        for sx in (-1, 1):
            put(shut, bbox((1.9, 0.8, 5.8), 0.0), m @ T(sx * 3.3, y - 0.1, z + 2.3))
        z += h1
    ww, dd = w + 3.0 * st, d + 3.0 * st
    rise = rise or (ww if not side else dd) * 0.78
    q = m @ T(0, 0, z) @ (Rz(math.pi / 2) if side else Matrix())
    a, b = (dd, ww) if side else (ww, dd)
    gable(q, a, b, rise, "paint_plaster")
    roof(q, a, b, rise, rf, over=2.6, th=2.6 if rf == "leaf_thatch" else 1.8)
    if not side:
        y = -dd / 2 - 0.3
        put("bark_dark", bbox((1.5, 1.0, rise - 1.6), 0.0), m @ T(0, y, z))
        put("bark_dark", bbox((ww * 0.5, 1.0, 1.4), 0.0), m @ T(0, y, z + rise * 0.48))
        put("cloth_shadow", bbox((3.4, 0.9, 4.0), 0.0), m @ T(-2.8, y, z + rise * 0.14))
    if chim:
        c = m @ T(ww * 0.26, dd * 0.12, z)
        put("stone_honey", bbox((5.0, 5.0, rise + 5.0), 0.0), c)
        put("stone_honey", bbox((6.2, 6.2, 1.8), 0.0), c @ T(0, 0, rise + 3.6))
        life("smoke", m=c @ T(0, 0, rise + 5.4), reg=REG[0])


def stall(m, col, rng):
    """A market stall: a counter with heaps of wares, four posts, a striped awning."""
    put("bark_timber", bbox((13.0, 6.0, 4.0), 0.0), m @ T(0, 0, -0.4))
    for sx in (-1, 1):
        put("bark_dark", bbox((0.9, 0.9, 13.0), 0.0), m @ T(sx * 6.6, 4.0, -0.6))
        put("bark_dark", bbox((0.9, 0.9, 10.4), 0.0), m @ T(sx * 6.6, -4.6, -0.6))
    for j in range(4):
        put(col if j % 2 == 0 else "cloth_white", ribbon([(-6.4, 8.6), (-4.8, 10.2), (4.8, 12.8)], -7.6 + j * 3.8, -3.8 + j * 3.8, 0.7), m)
    for x, c in ((-4.0, "cloth_red"), (0.2, "cloth_gold"), (4.2, "cloth_green")):
        put(c, cone(1.9, 2.2, 6, r2=0.8), m @ T(x, -0.6, 3.5))


def village():
    """The low, wide job in the west gap, at eye level: an elevation 340 studs wide. The market green with its maypole in the
    middle; crooked houses climb the hill round it; the guild hall's bell turret beside, never over, the pole."""
    I, rng = isle_at("Village", -655.0, -10.0, 170.0, 150.0, 34.0, 150.0, 4304, bank=lambda u, v: 12.0 * sstep(-64.0, -30.0, v) + 20.0 * sstep(10.0, 66.0, v) + 10.0 * math.exp(-((u / 30.0) ** 2 + ((v + 34.0) / 26.0) ** 2)),
                     worn=lambda u, v, n: np.maximum(P.smoothstep(58.0, 44.0, np.abs(np.hypot(u, (v + 34.0) * 1.2) - 58.0) * 2.4 + n * 40.0), P.smoothstep(13.0, 4.0, np.abs(u - 62.0 - v * 0.1) + n * 14.0) * P.smoothstep(-40, -60, v)))
    fnd(I, rings=(0.12, 0.24, 0.36, 0.5, 0.64, 0.78, 0.9, 0.97), n=48, breaks=((FRONT - 0.5, 0.13),), battlements=((FRONT + 0.9, 0.26),), butt=64.0, sz=0.22)
    for t0, t1, dz in ((FRONT - 0.24, FRONT + 0.06, 12.0), (FRONT + 0.2, FRONT + 0.52, 15.0)):  # washing lines under the rampart's head (the tiltyard hangs banners there)
        p0, p1 = (I.rim(t) @ Vector((0, -4.2, I.top - dz)) for t in (t0, t1))
        L = (p1 - p0).length
        cnt = int(L / 8.0)
        yaw = math.atan2(p1.y - p0.y, p1.x - p0.x)
        prev = p0
        for t in (t0, t1):
            put("bark_dark", bbox((1.6, 9.0, 1.6), 0.0), I.rim(t) @ T(0, -0.6, I.top - dz - 0.8))
        for k in range(1, cnt + 1):
            cur = p0.lerp(p1, k / cnt) + Vector((0, 0, -0.16 * L * (k / cnt) * (1 - k / cnt)))
            bow = I.rim(t0 + (t1 - t0) * k / cnt) @ Vector((0, -4.2, 0))  # follow the wall's curve
            cur.x, cur.y = (bow.x, bow.y) if k < cnt else (cur.x, cur.y)
            put("bark_dark", rod(prev, cur, 0.4, 3))
            q = T(*((prev + cur) / 2)) @ Rz(math.atan2(cur.y - prev.y, cur.x - prev.x))
            c = ("cloth_white", "cloth_red", "cloth_white", "cloth_blue", "cloth_gold", "cloth_white", "cloth_green")[(k * 3 + int(dz)) % 7]
            with moving("wash", q, k=k):
                if k % 3 == 0:  # a shirt
                    put(c, prism([(-2.0, -9.0), (2.0, -9.0), (1.8, -3.4), (4.4, -5.2), (4.6, -2.6), (1.6, 0.4), (-1.6, 0.4), (-4.6, -2.6), (-4.4, -5.2), (-1.8, -3.4)], -0.35, 0.35), q)
                else:
                    put(c, prism([(-3.0, -8.0 - (k % 2) * 2.4), (3.0, -8.0 - (k % 2) * 2.4), (3.0, 0.4), (-3.0, 0.4)], -0.35, 0.35), q)
            prev = cur
        life("washing", p0=p0, p1=p1, reg=REG[0])
    # THE MAYPOLE: a striped pole, a crown of flowers, ten ribbons down to ten dancers
    p = I.on(0, -34)
    H_ = 88.0
    for k in range(8):
        put("cloth_red" if k % 2 else "cloth_white", ring_prism([(1.9 - k * 0.1, k * H_ / 8 - (0.8 if k == 0 else 0)), (1.8 - k * 0.1, (k + 1) * H_ / 8)], 7), p)
    with moving("garland", p @ T(0, 0, H_ - 12.0)):
        put("leaf_yew", ring_prism([(7.0, 0.0), (9.4, 1.6), (9.4, 4.0), (7.0, 5.4)], 12, close_bottom=True), p @ T(0, 0, H_ - 12.0))
        for k in range(8):
            put(("cloth_red", "cloth_gold", "cloth_white", "cloth_blue")[k % 4], gem(1.7), p @ T(0, 0, H_ - 11.4) @ Rz(k / 8 * math.tau) @ T(0, -9.4, 0))
    put("cloth_gold", gem(3.0), p @ T(0, 0, H_ - 0.6))
    pennon(p @ T(0, 0, H_ + 4.0), 12.0, "cloth_green", size=1.9)
    C_ = Crowd(rng, "dancer")
    for k in range(10):
        a = k / 10 * math.tau + 0.16
        col = ("cloth_red", "cloth_gold", "cloth_blue", "cloth_green", "cloth_white")[k % 5]
        u, v = math.cos(a) * 31.0, -34.0 + math.sin(a) * 25.0
        f = I.Mi @ I.on(u, v).translation
        e0, e1 = Vector((math.cos(a) * 8.6, math.sin(a) * 8.0, H_ - 12.0)), p.inverted() @ (I.M @ Vector((f.x, f.y, f.z + 8.6)))
        mid = e0.lerp(e1, 0.5) + Vector((0, 0, -4.0))
        with moving("ribbon", p, k=k, e0=list(e0), e1=list(e1)):
            for q0, q1 in ((e0, mid), (mid, e1)):
                b_, bm_ = beam(q0, q1, 1.9, 0.5)
                put(col, b_, p @ bm_)
        C_.one(I.on(u, v, a + math.pi / 2), col, "cloth_white" if col != "cloth_white" else "bark_dark", 1.9, up=True, stand=True, k=k)
    C_.done()
    life("maypole", m=p, h=H_, reg=REG[0])
    # the houses: big ones frame the green at both sides, the back row climbs; no two alike
    T_, S_, H2 = "stone_tile", "stone_shingle", "leaf_thatch"
    for u, v, w, d, st, rf, yaw, side, lean, sh in ((-134, -40, 25, 24, 2, T_, 0.34, False, 0.02, "cloth_green"), (-104, -12, 22, 22, 3, S_, 0.24, False, -0.03, "cloth_red"), (-136, 26, 28, 22, 1, H2, 0.3, True, 0.0, "cloth_blue"),
                                                    (-72, 24, 25, 22, 2, T_, 0.1, False, 0.03, "cloth_blue"), (-34, 44, 30, 22, 1, H2, 0.04, True, 0.0, "cloth_green"), (36, 46, 23, 22, 2, S_, -0.06, False, -0.02, "cloth_green"),
                                                    (72, 26, 24, 22, 3, T_, -0.14, False, 0.025, "cloth_red"), (112, -2, 32, 24, 1, H2, -0.3, True, 0.0, "cloth_red"), (140, -36, 23, 22, 2, T_, -0.36, False, -0.03, "cloth_blue"),
                                                    (136, 30, 26, 24, 2, S_, -0.2, False, 0.0, "cloth_green"), (-96, 74, 26, 22, 2, T_, 0.2, True, 0.0, "cloth_red"), (92, 76, 28, 22, 2, T_, -0.1, False, 0.0, "cloth_blue")):
        jetty(I.on(u, v, yaw), w, d, st, rf, rng, shut=sh, side=side, lean=lean, chim=st != 1 or side)
    g = I.on(0, 88)  # the guild hall: a wide gable on posts, a bell turret with a copper-green cap, off the middle
    put("stone_honey", bbox((58.0, 30.0, 20.0), 0.0), g @ T(0, 0, -3.0))
    for k in range(4):
        put("cloth_shadow", arch_panel(9.4, 13.0, -15.6, -14.6, seg=5), g @ T((k - 1.5) * 14.0, 0, 0))
    put("paint_plaster", bbox((62.0, 34.0, 18.0), 0.0), g @ T(0, 0, 17.0))
    put("bark_dark", bbox((63.4, 35.4, 1.8), 0.0), g @ T(0, 0, 16.2))
    for k in range(8):
        put("bark_dark", bbox((1.5, 1.2, 18.0), 0.0), g @ T((k - 3.5) * 8.6, -17.2, 17.0))
        if k < 7:
            put("cloth_ember" if k in (2, 4) else "cloth_shadow", bbox((4.0, 0.8, 7.0), 0.0), g @ T((k - 3.0) * 8.6, -17.1, 22.6))
    gable(g @ T(0, 0, 35.0) @ Rz(math.pi / 2), 34.0, 62.0, 25.0, "paint_plaster")
    roof(g @ T(0, 0, 35.0) @ Rz(math.pi / 2), 34.0, 62.0, 25.0, S_, over=3.0)
    b = g @ T(-19.0, 0, 48.0)
    put("paint_plaster", bbox((12.0, 12.0, 20.0), 0.0), b)
    put("cloth_white", disc_y(4.4, 10, -6.9, -5.8), b @ T(0, 0, 14.2))
    with moving("clock", b @ T(0, -7.1, 14.2), hand=1):
        put("bark_dark", bbox((0.9, 0.5, 4.0), 0.0), b @ T(0, -7.1, 14.0))
    with moving("clock", b @ T(0, -7.1, 14.2), hand=12):
        put("bark_dark", bbox((2.8, 0.5, 0.9), 0.0), b @ T(1.2, -7.1, 13.8))
    put("cloth_green", ring_prism([(9.4, 19.4), (9.8, 20.4), (4.0, 29.0), (0.5, 42.0)], 8), b)
    put("cloth_gold", gem(1.7), b @ T(0, 0, 40.8))
    life("clock", m=b)
    for k, (u, v, yaw, c) in enumerate(((-70, -84, 0.3, "cloth_green"), (-44, -98, 0.16, "cloth_gold"), (-14, -106, 0.0, "cloth_green"), (34, -104, -0.1, "cloth_red"), (86, -82, -0.35, "cloth_gold"), (-98, -62, 0.5, "cloth_red"), (106, -58, -0.5, "cloth_green"))):
        stall(I.on(u, v, yaw), c, rng)
    w = I.on(58, -62)  # the well
    put("stone_honey", ring_prism([(6.4, -1.0), (6.4, 5.0), (5.0, 5.0), (5.0, 3.0)], 9), w)
    for sx in (-1, 1):
        put("bark_dark", bbox((1.2, 1.2, 14.0), 0.0), w @ T(sx * 5.6, 0, 0))
    roof(w @ T(0, 0, 12.6) @ Rz(math.pi / 2), 9.0, 13.0, 5.4, T_, over=1.4, th=1.2)
    for u, v in ((-30, -92), (-26, -95), (64, -90), (68, -86), (-84, -74)):
        barrel(I.on(u, v, 0.0, -0.2))
    oaks_round(I, ((0.1, 0.9, 1.6), (0.5, 0.9, 1.9), (0.95, 0.92, 2.0), (1.4, 0.94, 1.8), (1.9, 0.92, 2.1), (2.4, 0.9, 1.8), (3.0, 0.92, 1.6)), rng)
    folk(I, [(rng.uniform(-104, 104), rng.uniform(-96, -70), None, None, rng.random() < 0.2) for _ in range(26)], rng, 1.8)


# --- SE: THE TREBUCHET BECAME A SWING -------------------------------------------------------------------------------------------------
def siege():
    """Over the old stand: one black shape on the sky that everyone knows, and then the joke: garlands on its arm, flags on its
    legs, two children on the seat that hangs from its sling."""
    I, rng = isle_at("Siege", 432.0, -432.0, 122.0, 112.0, 125.0, 150.0, 4305, worn=lambda u, v, n: P.smoothstep(64.0, 34.0, np.hypot(u + 6.0, v) + n * 50.0))
    fnd(I, breaks=((FRONT + 0.1, 0.7), (2.3, 0.4)), butt=0, sz=0.27, n=40, crag_lift=12.0)
    m = I.on(-8, 4, 0.14)
    TB, DK = "bark_timber", "bark_dark"
    AX = 108.0
    for y in (-17.0, 17.0):
        put(DK, bbox((112.0, 7.0, 7.0), 0.0), m @ T(0, y, -1.0))
        for sx in (-1, 1):
            b_, bm_ = beam((sx * 44.0, y, 3.0), (sx * 3.0, y * 0.9, AX + 4.0), 7.4, 6.6)
            put(TB, b_, m @ bm_)
            b_, bm_ = beam((sx * 44.0, y, 26.0), (sx * 1.0, y, 6.0), 4.0, 4.0)
            put(DK, b_, m @ bm_)
        put(TB, bbox((62.0, 5.0, 5.4), 0.0), m @ T(0, y * 0.96, 40.0))
        put(DK, bbox((14.0, 8.4, 15.0), 0.0), m @ T(0, y * 0.9, AX - 6.0))
        put("metal_steel", bbox((15.0, 9.0, 2.6), 0.0), m @ T(0, y * 0.9, AX - 1.0))
    for x in (-52.0, 0.0, 52.0):
        put(DK, bbox((7.0, 44.0, 6.0), 0.0), m @ T(x, 0, -2.0))
    b = rod(Vector((0, -24, AX + 2)), Vector((0, 24, AX + 2)), 4.0, 8)
    put("metal_steel", b, m)
    an = 0.92
    d = Vector((math.cos(an), 0, math.sin(an)))
    pv = Vector((0, 0, AX + 2))
    tip, butt_ = pv + d * 124.0, pv - d * 34.0
    for q0, q1, w in ((butt_, pv + d * 46.0, 11.0), (pv + d * 44.0, pv + d * 90.0, 8.4), (pv + d * 88.0, tip, 6.0)):  # the arm steps down to its tip
        b_, bm_ = beam(q0, q1, w, w)
        put(TB, b_, m @ bm_)
    for f in (-26.0, 12.0, 45.0, 89.0):  # iron bands at every join
        b_, bm_ = beam(pv + d * f, pv + d * (f + 3.4), 12.4 if f < 45 else 9.8, 12.4 if f < 45 else 9.8)
        put("metal_steel", b_, m @ bm_)
    bx = butt_ + Vector((0, 0, -8.0))  # the counterweight: a great iron-bound box of stones, now a planter
    for y in (-9.0, 9.0):
        put("metal_steel", bbox((3.0, 2.4, 22.0), 0.0), m @ T(bx.x, y, bx.z - 12.0))
    put(DK, bbox((32.0, 28.0, 28.0), 0.0, (1.12, 1.12)), m @ T(bx.x, 0, bx.z - 38.0))
    for z in (-34.0, -18.0):
        put("metal_steel", bbox((35.0 + (z + 34) * 0.12, 31.0 + (z + 34) * 0.12, 3.0), 0.0), m @ T(bx.x, 0, bx.z + z))
    for x, y, r in ((-9, -6, 8.0), (8, 4, 8.6), (2, -8, 7.0), (-6, 8, 7.4)):
        put("leaf_oaksun", lump(r, rng, squash=0.8, jitter=0.16, subdiv=1), m @ T(bx.x + x, y, bx.z - 8.0))
    for k in range(6):
        put(("cloth_red", "cloth_gold", "cloth_white")[k % 3], gem(2.1), m @ T(bx.x + math.cos(k * 1.05) * 13.0, math.sin(k * 1.05) * 12.0 - 2.0, bx.z - 7.0))
    for k in range(13):  # the garland wound up the arm
        p = pv + d * (6.0 + k * 9.2)
        w = 7.4 if k < 5 else 5.8 if k < 9 else 4.4
        s = -1 if k % 2 else 1
        put("leaf_yew", lump(w * 0.62, rng, squash=0.9, jitter=0.2, subdiv=1), m @ T(p.x - d.z * s * w * 0.4, -w * 0.5, p.z + d.x * s * w * 0.4))
        put(("cloth_red", "cloth_white", "cloth_gold")[k % 3], gem(1.7), m @ T(p.x - d.z * s * w * 0.4, -w * 0.5 - 3.4, p.z + d.x * s * w * 0.4 - 1.4))
    sw = 0.16  # THE SWING, caught a little way out
    L = tip.z - 40.0
    e = tip + Vector((math.sin(sw) * L, 0, -math.cos(sw) * L))
    s = m @ T(*e) @ Ry(-sw)
    with moving("swing", m @ T(*tip), sw=sw):
        for x in (-8.0, 8.0):
            put("cloth_white", rod(tip + Vector((x * 0.2, 0, 0)), e + Vector((x, 0, 0)), 0.8, 4), m)
        put(TB, bbox((18.0, 7.0, 2.0), 0.0), s @ T(0, 0, -1.6))
    C_ = Crowd(rng, "folk")
    for x, c in ((-4.4, "cloth_red"), (4.4, "cloth_gold")):
        C_.one(s @ T(x, 0, 0.2), c, "bark_dark", 2.6, up=True, swing=1)
    life("swing", m=m, tip=tip, length=L, reg=REG[0])
    pennon(m @ T(*tip), 16.0, "cloth_gold", size=2.4)
    # shot laid in a pyramid, mantlets turned into a sheep pen, the engineers' thatched sheds, a palisade on the rim
    g = I.on(-78, -56)
    for z, row in ((4.6, ((-11, 0), (0, 0), (11, 0), (-5.5, 9.5), (5.5, 9.5), (0, 19))), (13.4, ((-5.5, 3.4), (5.5, 3.4), (0, 12.6))), (22.0, ((0, 6.4),))):
        for x, y in row:
            put("stone_crag", lump(5.8, rng, squash=1.0, jitter=0.05, subdiv=2, flat_bottom=1.0), g @ T(x, y, z))
    for k in range(5):
        q = I.on(52.0 + k * 10.6, -76.0 + k * 6.4, -0.54)
        put(TB, bbox((10.4, 1.8, 13.0), 0.0), q @ T(0, 0, -0.6) @ Rx(0.2))
        put(DK, bbox((11.0, 2.2, 1.4), 0.0), q @ T(0, 0.5, 8.4) @ Rx(0.2))
    for u, v in ((66, -50), (76, -42), (58, -42), (84, -56)):  # sheep
        q = I.on(u, v, rng.uniform(0, 6.28))
        with moving("sheep", q):
            put("cloth_white", lump(4.2, rng, squash=0.8, jitter=0.1, subdiv=1, flat_bottom=0.7), q @ T(0, 0, 2.2))
            put("bark_dark", bbox((2.2, 2.6, 2.6), 0.0), q @ T(0, -4.6, 2.6))
    for u, v, w, yaw in ((-66, 34, 34, 0.5), (72, 22, 30, -0.5), (-92, -8, 26, 0.7)):
        q = I.on(u, v, yaw)
        put(TB, bbox((w, 20.0, 17.0), 0.0), q @ T(0, 0, -2.0))
        put("cloth_shadow", bbox((w * 0.4, 1.0, 11.0), 0.0), q @ T(0, -10.0, -0.4))
        roof(q @ T(0, 0, 14.6) @ Rz(math.pi / 2), 20.0, w, 13.0, "leaf_thatch", over=3.0, th=2.8)
        gable(q @ T(0, 0, 14.6) @ Rz(math.pi / 2), 20.0, w, 13.0, TB)
    for k in range(34):  # the palisade, gaps where a fighter can see through to the yard
        a = FRONT + (k - 16.5) * 0.085
        if k in (9, 10, 11, 12, 13, 14, 20, 21, 22):
            continue
        u, v = I.edge_at(a, 0.95)
        put(TB if k % 3 else DK, ring_prism([(2.3, -1.0), (2.2, 15.0 + rng.uniform(-1.6, 1.6)), (0.3, 20.0)], 6), I.on(u, v, rng.uniform(0, 1)))
    oaks_round(I, ((0.9, 0.9, 1.6), (1.4, 0.9, 1.8), (2.0, 0.9, 2.1), (2.6, 0.88, 1.8)), rng)
    for u, v, c, up in ((40, -40, "cloth_blue", True), (32, -48, "cloth_white", True), (20, -44, "cloth_green", False), (-40, -50, "cloth_gold", False)):
        C_.one(I.on(u, v, rng.uniform(1.4, 2.4)), c, "bark_dark", 1.9, up=up, stand=True)
    C_.done()


# --- SW: THE HALL ROOFED WITH SHIELDS ----------------------------------------------------------------------------------------------------
def smithy():
    """Over the fallen stand: the great chimney (its smoke is life's job), the glowing mouth of the forge under it, and the
    armoury hall, its whole roof laid with the shields of every house that ever fought here."""
    I, rng = isle_at("Smithy", -487.0, -367.0, 118.0, 106.0, 140.0, 150.0, 4306, worn=lambda u, v, n: P.smoothstep(70.0, 30.0, np.hypot(u + 20.0, v + 24.0) + n * 60.0), earth=srgb(120, 100, 90))
    fnd(I, breaks=((FRONT + 0.2, 0.75), (2.0, 0.5)), butt=0, sz=0.27, n=40, crag_lift=12.0)
    W_ = "stone_honey"
    f = I.on(-52, 2, 0.16)
    n = 12
    # THE FORGE: a fat cone of stone running up into the chimney, iron hoops, a soot-black lip
    put(W_, ring_prism([(35.0, -4.0), (34.0, 8.0), (29.0, 26.0), (19.0, 46.0), (14.0, 66.0), (11.6, 116.0), (13.6, 120.0), (13.6, 126.0)], n), f)
    put("stone_soot", ring_prism([(13.9, 121.0), (13.9, 127.0), (9.0, 128.0)], n), f)
    for r, z in ((29.6, 25.0), (18.8, 47.0), (13.5, 78.0), (12.6, 100.0)):
        put("metal_steel", ring_prism([(r + 0.5, z), (r + 0.3, z + 2.8)], n), f)
    put(W_, arch_wall(40.0, 33.0, 25.0, 25.0, 10.0, seg=8), f @ T(0, -38.0, -1.0))  # its mouth
    put("cloth_ember", arch_panel(26.0, 25.0, -31.6, -30.6, seg=8), f @ T(0, 0, -1.0))
    put("stone_soot", bbox((24.0, 7.0, 5.0), 0.0, (0.9, 0.8)), f @ T(0, -34.0, -1.0))
    put("cloth_ember", lump(7.0, rng, squash=0.5, jitter=0.2, subdiv=1), f @ T(0, -34.0, 4.0))
    put(W_, bbox((42.0, 13.0, 3.4), 0.0), f @ T(0, -33.4, 31.6))
    life("forge", m=f @ T(0, -34.0, 6.0))
    life("smoke", m=f @ T(0, 0, 128.0), r=9.0, reg=REG[0])
    put("bark_timber", bbox((13.0, 20.0, 8.0), 1.6, (0.8, 0.7)), f @ T(-31.0, -20.0, 4.0))  # the bellows
    put("bark_dark", bbox((3.0, 24.0, 3.0), 0.0), f @ T(-31.0, -20.0, 13.0) @ Rx(0.16))
    # THE ARMOURY: a long timber hall, its shield roof turned to the arena
    h = I.on(48, 12, -0.16)
    w, d, hh, rise = 104.0, 44.0, 22.0, 36.0
    put("bark_timber", bbox((w, d, hh + 4.0), 0.0), h @ T(0, 0, -4.0))
    put(W_, bbox((w + 2.0, d + 2.0, 8.0), 0.0), h @ T(0, 0, -4.0))
    for k in range(9):
        put("bark_dark", bbox((2.4, 2.0, hh), 0.0), h @ T((k - 4) * 12.8, -d / 2 - 0.6, 0))
    put("cloth_shadow", arch_panel(13.0, 17.0, -d / 2 - 1.2, -d / 2, seg=6), h)
    gable(h @ T(0, 0, hh) @ Rz(math.pi / 2), d, w, rise, "bark_timber")
    roof(h @ T(0, 0, hh) @ Rz(math.pi / 2), d, w, rise, "stone_shingle", over=4.0, th=2.4)
    th = math.atan2(rise, d / 2)
    cols = ("cloth_red", "cloth_blue", "cloth_gold", "cloth_white", "cloth_green")
    for row in range(4):
        cnt = 11 - row % 2
        for k in range(cnt):
            q = (row + 0.55) / 4
            x = (k - (cnt - 1) / 2) * 9.6
            c = cols[(k * 2 + row * 3 + (k * row) % 2) % 5]
            s = h @ T(x, -d / 2 * (1 - q) - 2.0, hh + rise * q + 3.4) @ Rx(-(math.pi / 2 - th))
            put(c, shield_disc(5.3, 9), s)
            put("cloth_gold" if c != "cloth_gold" else "cloth_red", shield_disc(2.0, 6), s @ T(0, -1.4, 0))
    put("bark_dark", bbox((w + 10.0, 3.4, 3.4), 0.0), h @ T(0, 0, hh + rise + 1.0))
    for sx in (-1, 1):  # crossed gable horns, as on a mead hall
        for s in (-1, 1):
            b_, bm_ = beam((sx * (w / 2 + 4.0), s * 9.0, hh + rise - 14.0), (sx * (w / 2 + 4.0), -s * 8.0, hh + rise + 13.0), 2.4, 2.4)
            put("bark_dark", b_, h @ bm_)
    # the yard: the great anvil and its hammer, the grindstone, coal, racks, a horse being shod
    a = I.on(4, -72, 0.1)
    put("bark_dark", ring_prism([(11.0, -1.5), (10.0, 9.0)], 10), a)
    put("metal_steel", ring_prism([(10.6, 6.0), (10.5, 8.0)], 10), a)
    put("metal_steel", bbox((17.0, 9.0, 4.0), 0.0, (0.7, 0.7)), a @ T(0, 0, 9.0))
    put("metal_steel", bbox((10.0, 6.6, 5.0), 0.0), a @ T(0, 0, 12.6))
    put("metal_steel", bbox((25.0, 10.0, 7.0), 0.9), a @ T(1.5, 0, 17.4))
    b = ring_prism([(4.6, 0.0), (3.6, 7.0), (0.6, 14.0)], 8)
    bmesh.ops.transform(b, matrix=Ry(-math.pi / 2), verts=b.verts[:])
    put("metal_steel", b, a @ T(-10.4, 0, 21.0))
    hm = a @ T(5.0, 0, 24.6) @ Ry(-0.5)
    put("metal_steel", bbox((9.0, 9.0, 14.0), 1.2), hm @ Ry(math.pi / 2) @ T(-4.0, 0, -7.0))
    put("bark_timber", rod(Vector((0, 0, 6.0)), Vector((0, 0, 34.0)), 1.5, 6), hm)
    life("anvil", m=a)
    g = I.on(-98, -30, 0.5)
    for sx in (-5.0, 5.0):
        put("bark_timber", bbox((2.4, 16.0, 16.0), 0.0, (1.0, 0.4)), g @ T(sx, 0, -1.0))
    b = ring_prism([(14.0, -3.2), (14.4, -2.6), (14.4, 2.6), (14.0, 3.2)], 14)
    bmesh.ops.transform(b, matrix=Ry(math.pi / 2), verts=b.verts[:])
    with moving("wheel", g @ T(0, 0, 15.4)):
        put("stone_crag", b, g @ T(0, 0, 15.4))
    put("bark_dark", rod(Vector((-9, 0, 15.4)), Vector((9, 0, 15.4)), 1.3, 6), g)
    life("grindstone", m=g @ T(0, 0, 15.4))
    for u, v, r in ((-88, -62, 10.0), (-76, -66, 8.0), (-82, -54, 8.6)):
        put("stone_soot", lump(r, rng, squash=0.7, jitter=0.2, subdiv=1), I.on(u, v) @ T(0, 0, 2.0))
    for u in (26, 48, 70):  # armour on stands before the hall
        q = I.on(u, -42, -0.16)
        put("bark_dark", bbox((1.4, 1.4, 12.0), 0.0), q @ T(0, 0, -0.6))
        put("metal_steel", bbox((7.0, 5.0, 8.0), 1.0, (1.3, 1.1)), q @ T(0, 0, 8.0))
        put("metal_steel", ring_prism([(2.6, 0.0), (3.2, 2.0), (2.6, 5.0), (0.8, 6.8)], 8), q @ T(0, 0, 15.4))
        put(("cloth_red", "cloth_gold", "cloth_blue")[(u // 22) % 3], bbox((1.4, 5.0, 4.6), 0.0, (0.6, 0.5)), q @ T(0, 1.0, 20.8))
    for k in range(6):  # swords in a rack
        q = I.on(80 + k * 4.2, -62 + k * 1.6, -0.4)
        put("metal_steel", prism([(-1.0, 3.0), (1.0, 3.0), (0.9, 17.0), (0, 19.6), (-0.9, 17.0)], -0.4, 0.4), q)
        put("cloth_gold", bbox((4.4, 1.0, 1.0), 0.0), q @ T(0, 0, 2.6))
        put("bark_dark", bbox((0.9, 0.9, 3.6), 0.0), q @ T(0, 0, -0.6))
    horse(I.on(34, -76, 0.3), "hide_bay", 1.9)
    for u, v in ((-30, -72), (-36, -68), (98, -34)):
        barrel(I.on(u, v, 0.0, -0.2))
    oaks_round(I, ((0.2, 0.9, 1.5), (0.8, 0.9, 1.9), (1.5, 0.9, 2.0), (2.1, 0.9, 1.9), (2.7, 0.9, 1.6)), rng)
    folk(I, [(8, -78, 1.4, "bark_timber", True), (-34, -42, 0.2, "bark_timber", False), (42, -82, 1.0, "cloth_white", False), (-88, -40, 2.0, "cloth_blue", False), (60, -54, 0.0, "cloth_red", False)], rng, 2.0)


# --- NNW: THE KING'S OAK --------------------------------------------------------------------------------------------------------------------
def far_oak(m, s, rng, k=None):
    """An oak for what stands a thousand studs away: a trunk and two or three plain faceted masses."""
    t = bmesh.new()
    tube(t, [(0, 0, -2 * s), (0.6 * s, 0, 8 * s), (0, 0, 16 * s)], [2.8 * s, 1.9 * s, 1.5 * s], sides=5)
    put("bark_dark", t, m)
    q = rng.uniform(0, 6.28)
    put("leaf_oak", lump(12.4 * s, rng, squash=0.74, jitter=0.14, subdiv=2 if s > 2.4 else 1, flat_bottom=0.45), m @ T(math.cos(q) * 4 * s, math.sin(q) * 4 * s, 20.0 * s) @ Rz(q))
    put("leaf_oaksun", lump(9.6 * s, rng, squash=0.78, jitter=0.14, subdiv=1, flat_bottom=0.45), m @ T(-math.cos(q) * 4 * s, -math.sin(q) * 3 * s, 26.4 * s) @ Rz(q * 2))


def forest():
    """1,060 studs out, left of the castle: 0.7 of a pixel a stud. One giant oak over the rest, lit windows of the lodge in its
    fork; the glade and the butts in front of it."""
    I, rng = isle_at("Forest", -372.0, 990.0, 136.0, 122.0, 150.0, 150.0, 4307, bank=lambda u, v: 16.0 * sstep(1.0, 0.1, math.hypot(u / 136.0, v / 122.0)), worn=lambda u, v, n: P.smoothstep(34.0, 14.0, np.hypot(u - 24.0, (v + 78.0) * 1.4) + n * 24.0))
    fnd(I, breaks=((FRONT - 0.3, 0.4), (2.0, 0.6)), butt=70.0, sz=0.28, n=32, step=26.0, rings=(0.3, 0.6, 0.84, 0.96), walled=1.6)
    m = I.on(-14, 8)
    t = bmesh.new()
    tube(t, [(0, 0, -4), (0, 0, 6), (2, 0, 34), (0, 2, 60), (0, 0, 78)], [26, 17, 13, 12, 9], sides=9, rng=rng)
    for a in (0.2, 1.5, 2.8, 4.0, 5.2):
        c, s = math.cos(a), math.sin(a)
        tube(t, [(0, 0, 52), (c * 24, s * 24, 70), (c * 46, s * 46, 88)], [7.0, 5.0, 3.0], sides=6, rng=rng)
    for a in (0.5, 2.2, 3.9, 5.4):
        tube(t, [(0, 0, 8), (math.cos(a) * 24, math.sin(a) * 24, 1.5), (math.cos(a) * 36, math.sin(a) * 36, -2.0)], [7.0, 4.6, 1.6], sides=5, rng=rng)
    put("bark_dark", t, m)
    for k, (a, rr, z, r) in enumerate(((0.2, 42, 94, 34), (1.5, 40, 98, 32), (2.8, 44, 92, 36), (4.0, 40, 96, 32), (5.2, 42, 100, 34))):
        put("leaf_oak", canopy_mass(r, rng, squash=0.7, cuts=7), m @ T(math.cos(a) * rr, math.sin(a) * rr, z) @ Rz(a))
    put("leaf_oaksun", canopy_mass(40.0, rng, squash=0.72, cuts=8), m @ T(0, 0, 124.0))
    put("leaf_oaksun", canopy_mass(24.0, rng, squash=0.72, cuts=6), m @ T(-30.0, -24.0, 116.0))
    life("oak", m=m, s=4.4, reg=REG[0])
    h = m @ T(6.0, -22.0, 34.0)  # the lodge in the tree: on a deck, braced to the trunk, lit
    put("bark_timber", bbox((50.0, 34.0, 3.0), 0.0), h @ T(0, 4.0, -3.0))
    for sx in (-1, 1):
        b_, bm_ = beam((sx * 8.0, 14.0, -26.0), (sx * 20.0, -9.0, -2.0), 3.0, 3.0)
        put("bark_dark", b_, h @ bm_)
        put("bark_dark", bbox((1.4, 30.0, 1.4), 0.0), h @ T(sx * 24.0, 4.0, 5.0))
    put("bark_dark", bbox((49.0, 1.4, 1.4), 0.0), h @ T(0, -12.0, 5.0))
    put("paint_plaster", bbox((34.0, 22.0, 18.0), 0.0), h @ T(0, 4.0, 0))
    for x in (-16.6, -6.0, 6.0, 16.6):
        put("bark_dark", bbox((1.8, 1.2, 18.0), 0.0), h @ T(x, -7.2, 0))
    for x in (-11.0, 11.0):
        put("cloth_ember", bbox((5.0, 1.0, 7.0), 0.0), h @ T(x, -7.2, 6.0))
    put("cloth_shadow", bbox((6.0, 1.0, 11.0), 0.0), h @ T(0, -7.3, 0))
    roof(h @ T(0, 4.0, 17.6), 34.0, 22.0, 18.0, "leaf_thatch", over=4.0, th=3.0)
    gable(h @ T(0, 4.0, 17.6), 34.0, 22.0, 18.0, "paint_plaster")
    for s in (-1, 1):
        b_, bm_ = beam((0, -8.4, 29.0), (s * 9.0, -8.8, 37.0), 1.4, 1.4)
        put("bone_pale", b_, h @ bm_)  # antlers over the door
    for k in range(9):  # the stair round the trunk
        a = FRONT - 0.5 - k * 0.3
        put("bark_timber", bbox((11.0, 5.0, 1.6), 0.0), m @ T(math.cos(a) * 18.0, math.sin(a) * 18.0, 2.0 + (8 - k) * 3.6) @ Rz(a))
    for u, c in ((8, "cloth_red"), (28, "cloth_blue"), (48, "cloth_red")):  # the butts
        q = I.on(u, -88)
        put("leaf_thatch", disc_y(8.4, 10, -2.4, 1.6), q @ T(0, 0, 9.0))
        put(c, disc_y(4.8, 8, -3.0, -2.3), q @ T(0, 0, 9.0))
        put("cloth_gold", disc_y(2.0, 6, -3.5, -2.8), q @ T(0, 0, 9.0))
        for s in (-1, 1):
            b_, bm_ = beam((s * 7.0, 4.0, -0.6), (s * 1.0, 0.4, 16.0), 1.3, 1.3)
            put("bark_dark", b_, q @ bm_)
    for k in range(17):
        a = FRONT + 0.75 + k * (math.tau - 1.5) / 16
        f = (0.86, 0.66, 0.8)[k % 3]
        u, v = I.edge_at(a, f)
        far_oak(I.on(u, v, 0.0, -0.4), rng.uniform(1.7, 2.6), rng)
    folk(I, [(14, -62, 3.1, "cloth_green", False), (32, -64, 3.1, "cloth_green", False), (48, -60, 3.1, "cloth_red", True)], rng, 2.4)


# --- NNE: ONE SPAN OVER NOTHING ----------------------------------------------------------------------------------------------------------------
def bridge():
    """Two crags and the sky under one great arch; the toll tower stands on the bridge's back."""
    xa, ya, xb, yb, top = 300.0, 1010.0, 500.0, 930.0, 130.0
    I2, rng = isle_at("BridgeEast", xb, yb, 72.0, 70.0, top, 130.0, 4309)
    REG[0] = "Bridge"
    fnd(I2, rings=(0.5, 0.9), n=26, step=24.0, butt=0, sz=0.34, walled=1.7)
    I, rng = isle_at("Bridge", xa, ya, 80.0, 76.0, top, 140.0, 4308)
    fnd(I, rings=(0.5, 0.9), n=26, step=24.0, butt=0, sz=0.34, walled=1.7, breaks=((FRONT - 0.5, 0.3),))
    W_ = "stone_honey"
    m = T((xa + xb) / 2, (ya + yb) / 2, top) @ Rz(math.atan2(yb - ya, xb - xa))  # x along the bridge, -y toward the arena
    L = math.hypot(xb - xa, yb - ya)
    put(W_, arch_wall(104.0, 64.0, 84.0, 46.0, 24.0, seg=12), m @ T(6.0, -12.0, -40.0))  # THE SPAN
    b = arch_wall(104.0, 60.0, 88.0, 45.4, 26.4, seg=12)
    ring_ = [(-math.cos(k / 14 * math.pi) * r, math.sin(k / 14 * math.pi) * r) for r, ks in ((46.0, range(15)), (41.6, range(14, -1, -1))) for k in ks]
    b.free()
    put("stone_podium", prism(ring_, -13.6, 13.6), m @ T(6.0, 0, -36.0))  # its ring of darker stones
    for x, w, ow in ((-78.0, 64.0, 34.0), (84.0, 52.0, 28.0)):
        put(W_, arch_wall(w, 30.0, ow, 22.0, 24.0, seg=7), m @ T(x, -12.0, -6.0))
    put("stone_seat", bbox((L + 36.0, 27.0, 3.0), 0.0), m @ T(0, 0, 23.0))
    for k in range(17):
        x = (k - 8) * 14.4
        if abs(x - 6.0) < 15:
            continue
        put(W_, bbox((8.0, 3.0, 6.4), 0.0), m @ T(x, -12.2, 25.6))
    put(W_, bbox((L + 30.0, 2.6, 4.0), 0.0), m @ T(0, 12.4, 25.6))
    t = m @ T(6.0, 0, 25.0)  # the toll tower
    put(W_, rot_y(arch_wall(30.0, 54.0, 15.0, 24.0, 26.0)), t @ T(13.0, 0, 0))
    put(W_, bbox((30.0, 34.0, 4.0), 0.0), t @ T(0, 0, 52.0))
    for x, y in ((-12, -15), (0, -15), (12, -15)):
        put(W_, bbox((6.4, 3.6, 5.6), 0.0), t @ T(x, y, 55.4))
    put("stone_tile", ring_prism([(19.0, 56.0), (9.0, 74.0), (0.6, 96.0)], 4), t)
    put("cloth_gold", gem(2.4), t @ T(0, 0, 94.0))
    pennon(t @ T(0, 0, 97.0), 16.0, "cloth_green", size=2.6)
    window(t @ T(0, -15.2, 32.0), 6.4, 14.0)
    with moving("hang", t @ T(0, -15.9, 30.0), drop=22.0, w=12.0, free=0):
        put("cloth_green", prism([(-6, 8), (6, 8), (6, 30), (-6, 30)], -16.4, -15.4), t)
        put("cloth_white", charge("cross", 9.0, 10.0, -17.0, -16.2), t @ T(0, 0, 14.0))
    ftower(I.on(-38, -8), 17.0, 78.0, "stone_slate", 44.0, flag="cloth_white", n=12, slits=(0.0,), bands=(40.0,), fs=2.4)
    ftower(I2.on(30, -14), 15.0, 60.0, "stone_tile", 38.0, flag=None, n=12, slits=(0.0,), bands=(32.0,))
    for J, sp in ((I, ((0.3, 0.8, 2.0), (1.6, 0.8, 2.3), (2.6, 0.8, 2.0), (-2.5, 0.84, 1.5))), (I2, ((0.6, 0.8, 1.9), (1.8, 0.8, 2.1), (-0.5, 0.84, 1.6)))):
        for a, f, s in sp:
            u, v = J.edge_at(a, f)
            far_oak(J.on(u, v, 0.0, -0.4), s, rng)
    C_ = Crowd(rng, "watch")
    for x, c in ((-60.0, "cloth_red"), (-34.0, "cloth_gold"), (60.0, "cloth_blue")):
        C_.one(m @ T(x, -6.0, 26.0), c, "bark_dark", 2.2, stand=True, dx=1, dy=0)
    C_.done()


# --- THE FAR RING ----------------------------------------------------------------------------------------------------------------------------------
def far_body(x, y, top, r, rng, n=18):
    """A far island: a turf lid, one band of old wall, a few big crags and a keel. Returns its frame (front to the arena)."""
    m = T(x, y, top) @ Rz(math.atan2(y, x) - math.pi / 2)
    wob = [1 + 0.08 * math.sin(3 * k / n * math.tau + x) + 0.05 * math.sin(5 * k / n * math.tau + y) for k in range(n)]
    ring = lambda b, f, z: [b.verts.new(m @ Vector((math.cos(k / n * math.tau) * r * f * wob[k], math.sin(k / n * math.tau) * r * f * wob[k], z))) for k in range(n)]  # noqa: E731
    b = bmesh.new()
    c = b.verts.new(m @ Vector((0, 0, 3.0)))
    rs = [ring(b, 0.6, 2.4), ring(b, 1.0, 0.0), ring(b, 1.03, -5.0), ring(b, 0.98, -9.0)]
    for k in range(n):
        b.faces.new((c, rs[0][k], rs[0][(k + 1) % n]))
    sheet(b, rs)
    put("leaf_turf", b)
    b = bmesh.new()
    rs = [ring(b, 0.985, -6.0), ring(b, 0.95, -44.0), ring(b, 0.6, -70.0)]
    b.faces.new(list(reversed(rs[-1])))
    sheet(b, rs)
    put("stone_honey", b)
    for k in range(9):
        a = k / 9 * math.tau + rng.uniform(-0.2, 0.2)
        w = r * rng.uniform(0.42, 0.62)
        h = r * rng.uniform(0.8, 1.3)
        put("stone_crag", crag(w, w * 0.9, h, rng, 6), m @ T(math.cos(a) * r * 0.74, math.sin(a) * r * 0.74, -30.0 - h + rng.uniform(-8, 8)) @ Rz(rng.uniform(0, 6.28)))
    put("stone_deep", crag(r * 1.3, r * 1.2, r * 1.7, rng, 7), m @ T(0, 0, -50.0 - r * 1.5))
    return m


def far_ring():
    """Bearings (0 east, 90 north) chosen from the floor: nothing behind the tiltyard's canopy (bearing -1) or the maypole (181);
    the south (-118 to -62) stays open for the lobby."""
    rng = random.Random(4310)
    for reg, spots in (("FarEast", ((21.5, 1640.0, 60.0, 120.0, "castle"), (-25.0, 1420.0, 70.0, 96.0, "watch"), (-38.0, 1560.0, 210.0, 120.0, "hill"))),
                       ("FarNorth", ((60.0, 1600.0, 250.0, 120.0, "hill"), (121.0, 1560.0, 150.0, 96.0, "watch"))),
                       ("FarWest", ((166.5, 1480.0, 60.0, 130.0, "hill"), (197.5, 1400.0, 84.0, 92.0, "watch"), (146.0, 1560.0, 220.0, 110.0, "hill"), (214.0, 1600.0, 200.0, 120.0, "hill")))):
        REG[0] = reg
        for az, q, top, r, kind in spots:
            x, y = math.cos(math.radians(az)) * q, math.sin(math.radians(az)) * q
            m = far_body(x, y, top, r, rng)
            if kind == "castle":
                for u, v, rr, h, rf in ((0, 10, 22, 168, "stone_slate"), (-44, 0, 15, 104, "stone_slate"), (46, 4, 16, 120, "stone_tile"), (-76, -20, 13, 70, "stone_tile"), (80, -14, 13, 74, "stone_tile")):
                    ftower(m @ T(u, v, 0), rr, h, rf, rr * 2.7, n=9, slits=(0.0,))
                put("stone_honey", bbox((90.0, 50.0, 84.0), 0.0), m @ T(0, 10, -4))
                wall_run(m, (-76, -20), (80, -14), 40.0, step=17.0, band=False)
            elif kind == "watch":
                ftower(m @ T(0, 0, 0), 20.0, 128.0, "stone_tile" if az > 0 else "stone_slate", 46.0, n=10, slits=(0.0,), bands=(76.0,), flag="cloth_red", fs=3.0)
                far_oak(m @ T(48, 10, 0), 2.2, rng)
                far_oak(m @ T(-50, 20, 0), 2.6, rng)
                life("beacon", m=m @ T(0, 0, 130.0))
            else:
                put("leaf_turf", ring_prism([(r * 0.86, -2.0), (r * 0.6, 18.0), (r * 0.3, 33.0), (4.0, 38.0)], 11), m)
                for k in range(8):
                    a = k / 8 * math.tau + rng.uniform(-0.2, 0.2)
                    f = rng.uniform(0.3, 0.66)
                    far_oak(m @ T(math.cos(a) * r * f, math.sin(a) * r * f, 38.0 * (1 - f) ** 0.8 - 4.0), rng.uniform(2.0, 3.1), rng)


def _egg_paint(c):
    """Speckled shells: gold on the two crimson eggs, crimson on the golden one (it lies to the right); darker at the foot."""
    I = ISL["Roost"]
    u, _v, _z = art_local(I.Mi, c["x"], c["y"], c["z"])
    gold = (u > 2.5)[..., None]
    a, b = P.fill(u.shape, srgb(190, 42, 44)), P.fill(u.shape, srgb(240, 188, 66))
    base, spot = np.where(gold, b, a), np.where(gold, a, b)
    n = P.fbm3(c["x"] * 0.34, c["y"] * 0.34, c["z"] * 0.34, 51, 2)
    col = P.mix(base, spot, P.smoothstep(0.56, 0.6, n))
    return P.mix(col, P.fill(u.shape, srgb(96, 34, 46)), 0.4 * P.smoothstep(0.1, -0.9, c["N"][..., 2]))


DETAILS.append(("_Cloth_Egg_", _egg_paint))
for _n in ("Keep", "Roost", "Abbey", "Village", "Siege", "Smithy", "Forest", "Bridge"):
    paints_for(_n)
for _n in ("FarEast", "FarNorth", "FarWest"):
    DETAILS += [("_Wall_Honey_" + _n, blocks_paint(_wall_coords, ch=9.0, bl=20.0)), ("_Roof_Slate_" + _n, slate_paint), ("_Roof_Tile_" + _n, slate_paint)]
ISLE_JOBS = {"Keep": great_castle, "Roost": roost, "Abbey": abbey, "Village": village, "Siege": siege, "Smithy": smithy, "Forest": forest, "Bridge": bridge, "Far": far_ring}
