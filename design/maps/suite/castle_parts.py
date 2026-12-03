"""MAP 4's SHARED PARTS (map4-4, 2026-12-02): what the four stands (castle_stands.py) and the islands (castle_isles.py) are
built from, in the tiltyard's approved look. castle.py execs this file into its own namespace, after its own shapes.

Only tools live here; every island's own idea stays in its own function. A fighter never sees most of an island (castle.py's
docstring), so fnd() is castle_isle()'s cheap sister: the same rolled turf, honey rampart on corbels, buttresses and split
crags, at about a third of the triangles (castle_isle() stays as it is: the tiltyard is approved).
"""
PAL.update(
    {
        "stone_podium": (srgb(196, 166, 122), srgb(232, 206, 160), srgb(126, 98, 86)),  # the colosseum's lowest wall, a step deeper
        "stone_seat": (srgb(226, 204, 162), srgb(250, 234, 198), srgb(158, 132, 112)),  # seats: worn pale by people
        "stone_old": (srgb(186, 170, 140), srgb(222, 208, 176), srgb(118, 104, 96)),  # the ruined stands: greyer, weathered
        "stone_statue": (srgb(202, 190, 164), srgb(238, 228, 204), srgb(124, 112, 108)),  # the first champion, the palest thing on his stand
        "stone_abbey": (srgb(220, 208, 184), srgb(246, 238, 218), srgb(150, 134, 136)),  # pale church stone
        "stone_burnt": (srgb(112, 96, 92), srgb(152, 132, 122), srgb(58, 48, 54)),  # the dragon's tower
        "stone_soot": (srgb(66, 58, 62), srgb(96, 84, 84), srgb(36, 32, 40)),
        "stone_slate": (srgb(64, 84, 134), srgb(104, 126, 174), srgb(38, 48, 88)),  # the castle's and the abbey's blue slate
        "stone_shingle": (srgb(122, 84, 66), srgb(164, 120, 92), srgb(74, 50, 48)),
        "leaf_thatch": (srgb(214, 172, 98), srgb(240, 208, 140), srgb(142, 104, 66)),
        "leaf_yew": (srgb(44, 84, 62), srgb(76, 118, 80), srgb(26, 54, 48)),
        "leaf_burntturf": (srgb(120, 112, 78), srgb(152, 142, 98), srgb(74, 66, 58)),
        "paint_plaster": (srgb(240, 228, 202), srgb(254, 246, 228), srgb(182, 164, 152)),
        "cloth_green": (srgb(64, 128, 76), srgb(114, 172, 110), srgb(34, 78, 60)),
        "cloth_ember": (srgb(255, 150, 54), srgb(255, 214, 120), srgb(220, 84, 36)),
        "cloth_egg": (srgb(190, 42, 44), srgb(232, 94, 78), srgb(110, 26, 42)),
        "bone_pale": (srgb(236, 226, 202), srgb(252, 246, 230), srgb(170, 156, 142)),
    }
)
WALL_KEYS = {"stone_podium", "stone_seat", "stone_statue", "stone_old", "stone_abbey", "stone_burnt", "paint_plaster"}
ROOF_KEYS = {"stone_slate", "stone_shingle", "leaf_thatch"}
PX.update({"Seat": 1024, "Roof": 512, "Yard": 512})
FOLD.update({
    ("FallenStand", "cloth_blue"): "cloth_green", ("FallenStand", "cloth_red"): "cloth_green", ("FallenStand", "cloth_white"): "cloth_gold",
    ("Keep", "stone_seat"): "stone_honey", ("Keep", "skin_face"): "cloth_gold", ("Abbey", "stone_seat"): "stone_abbey", ("Abbey", "skin_face"): "bark_timber",
    ("Abbey", "cloth_white"): "stone_abbey", ("Siege", "cloth_blue"): "cloth_red", ("Siege", "cloth_green"): "cloth_gold", ("Siege", "cloth_shadow"): "bark_dark",
    ("Smithy", "cloth_shadow"): "stone_soot", ("Forest", "cloth_blue"): "cloth_red", ("Forest", "cloth_green"): "leaf_oaksun", ("Forest", "bone_pale"): "paint_plaster",
    ("Forest", "cloth_shadow"): "bark_dark", ("Forest", "skin_face"): "paint_plaster", ("Bridge", "stone_seat"): "stone_honey", ("Bridge", "cloth_red"): "cloth_gold",
    ("Bridge", "cloth_blue"): "cloth_green", ("Bridge", "skin_face"): "cloth_white", ("Bridge", "stone_slate"): "stone_tile", ("Roost", "cloth_shadow"): "stone_soot",
    ("Village", "leaf_yew"): "leaf_oak", ("Village", "cloth_ember"): "cloth_gold", ("Royal", "cloth_ember"): "cloth_gold",
    **{(r, k): v for r in ("FarEast", "FarNorth", "FarWest") for k, v in (("cloth_shadow", "stone_deep"), ("cloth_gold", "stone_tile"), ("cloth_red", "stone_tile"), ("stone_slate", "stone_tile"))},
})


def rot_y(b):
    """A prism drawn in xz turned to lie in yz (its front toward +x becomes toward -y's side): for gables seen side on."""
    bmesh.ops.transform(b, matrix=Rz(math.pi / 2), verts=b.verts[:])
    return b


# --- arches, walls, towers ------------------------------------------------------------------------------------------
def arch_pts(ow, oh, seg=7, pointed=False):
    """An arch's curve from its left springing to its right one, (x, z) with z = 0 at the sill."""
    r = ow / 2
    if pointed:
        h = min(oh * 0.55, r * 1.5)
        return [(-r, oh - h), (-r * 0.8, oh - h * 0.52), (-r * 0.42, oh - h * 0.18), (0, oh), (r * 0.42, oh - h * 0.18), (r * 0.8, oh - h * 0.52), (r, oh - h)]
    return [(-math.cos(k / seg * math.pi) * r, oh - r + math.sin(k / seg * math.pi) * r) for k in range(seg + 1)]


def arch_panel(ow, oh, y0, y1, pointed=False, seg=6):
    """A solid arch shape (a dark opening, a door, a window's glass)."""
    return prism([(-ow / 2, 0.0)] + arch_pts(ow, oh, seg, pointed) + [(ow / 2, 0.0)], y0, y1)


def arch_wall(w, h, ow, oh, d, pointed=False, seg=7):
    """A bay of wall w x h with an OPEN arch through it (the sky shows): standing on z = 0, from y = 0 back to d."""
    return prism([(-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0), (ow / 2, 0)] + list(reversed(arch_pts(ow, oh, seg, pointed))) + [(-ow / 2, 0)], 0.0, d)


def merl_ring(m, r, z, cnt, key="stone_honey", size=(5.4, 3.2, 5.0)):
    for k in range(cnt):
        put(key, bbox(size, 0.0), m @ Rz((k + 0.5) / cnt * math.tau) @ T(0, -r, z))


def ftower(m, r, h, roof=None, rh=40.0, key="stone_honey", foot=6.0, flag=None, n=12, slits=(0.0,), bands=(), merl=8, gold=True, fs=1.5):
    """A round tower from the frame's ground: a battered foot, string courses, a corbelled head; a cone of `roof` with a gold
    ball, or merlons. `slits` = the ways (radians from the front) a column of dark slits looks."""
    put(key, ring_prism([(r * 1.16, -foot), (r * 1.1, 0.0), (r, h * 0.12), (r * 0.96, h - 6.0), (r * 1.16, h - 1.0), (r * 1.16, h + 4.0)], n), m)
    for zb in bands:
        put(key, ring_prism([(r * 1.08, zb), (r * 1.08, zb + 2.4)], n), m)
    for a in slits:
        for q in (0.4, 0.68) if h > 60 else (0.6,):
            put("cloth_shadow", arch_panel(r * 0.26, r * 0.74, -r * 1.02, -r * 0.9), m @ Rz(a) @ T(0, 0, h * q))
    top = h + 4.0
    if roof:
        rf = r * 1.36
        put(roof, ring_prism([(rf * 0.95, top - 0.6), (rf, top + 0.6), (rf * 0.5, top + rh * 0.48), (0.6, top + rh)], n), m)
        if gold:
            put("cloth_gold", gem(max(1.5, r * 0.15)), m @ T(0, 0, top + rh - 1.2))
        if flag:
            pennon(m @ T(0, 0, top + rh + 1.0), 8.0 * fs + 3.0, flag, size=fs)
    elif merl:
        merl_ring(m, r * 1.06, top - 0.4, merl, key, (r * 0.48, 3.0, 5.2))
        if flag:
            pennon(m @ T(0, 0, top - 1.0), 24.0, flag, size=fs)


def wall_run(m, p0, p1, h, key="stone_honey", th=8.0, z0=-4.0, step=12.0, merl=True, band=True):
    """A battlemented wall between two points of the frame, from z0 up to h."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    q = m @ T((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0) @ Rz(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    put(key, bbox((L, th, h - z0), 0.0), q @ T(0, 0, z0))
    if band:
        put(key, bbox((L, th + 2.4, 2.6), 0.0), q @ T(0, 0, h - 5.0))
    if merl:
        cnt = max(2, int(L / step))
        for k in range(cnt):
            put(key, bbox((step * 0.52, 3.4, 5.4), 0.0), q @ T((k + 0.5) * L / cnt - L / 2, -th / 2 + 1.9, h - 0.4))


def roof(m, w, d, rise, key, over=2.4, th=1.8):
    """A gabled roof, its ridge along the frame's y (the gable toward -y), its eaves at z = 0: w across, d along."""
    e = w / 2 + over
    dz = rise * over / (w / 2)
    put(key, prism([(-e, -dz), (0, rise), (e, -dz), (e, -dz + th), (0, rise + th * 1.5), (-e, -dz + th)], -d / 2 - over, d / 2 + over), m)


def gable(m, w, d, rise, key):
    """The wall under a gabled roof's slopes (a solid wedge, its ridge along y)."""
    put(key, prism([(-w / 2, -0.4), (w / 2, -0.4), (0, rise - 0.4)], -d / 2, d / 2), m)


# --- the colosseum's arc ----------------------------------------------------------------------------------------------
def SF(a, r, z=0.0, yaw=0.0):
    """A frame on the colosseum at angle a (degrees, east = 0, north = 90), radius r: local -y looks at the arena's middle,
    local x to the right as a fighter sees it."""
    q = math.radians(a)
    return T(math.cos(q) * r, math.sin(q) * r, z) @ Rz(q - math.pi / 2 + yaw)


def sweep(prof, a0, a1, seg):
    """A closed (r, z) outline swept round the arena's middle from a0 to a1 (degrees), closed at both ends."""
    b = bmesh.new()
    rings = []
    for k in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * k / seg)
        rings.append([b.verts.new((math.cos(a) * r, math.sin(a) * r, z)) for r, z in prof])
    n = len(prof)
    b.faces.new(rings[0])
    b.faces.new(list(reversed(rings[-1])))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            b.faces.new((r0[i], r1[i], r1[j], r0[j]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def bare(b, keep_ends=True):
    """Takes away a sweep's faces nobody can see (undersides, the side that looks away from the arena), so its texture goes to
    the ones a fighter sees from 52 studs off. Each face's own place decides which way is 'away'."""
    gone = []
    for f in b.faces:
        c = f.calc_center_median()
        q = math.hypot(c.x, c.y)
        out = (f.normal.x * c.x + f.normal.y * c.y) / q
        if f.normal.z < -0.5 or out > 0.7:
            gone.append(f)
    bmesh.ops.delete(b, geom=gone, context="FACES")
    return b


# --- the crowd: made for the stands, about 30 triangles each ----------------------------------------------------------
class Crowd:
    """People gathered by colour into a few meshes. One is a tapered body, a head and a cap (no undersides: they sit on
    stone), raised arms on some, a little flag on a few."""

    def __init__(self, rng, role="crowd"):
        self.b, self.rng, self.n, self.role, self.who = {}, rng, 0, role, []

    def box(self, key, m, x, y, z, sx, sy, h, t=1.0):
        bm = self.b.setdefault(key, bmesh.new())
        lo = [bm.verts.new(m @ Vector((x + p * sx / 2, y + q * sy / 2, z))) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [bm.verts.new(m @ Vector((x + p * sx / 2 * t, y + q * sy / 2 * t, z + h))) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(hi)
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))

    def one(self, m, col, hat, s=1.35, up=False, flag=None, stand=False, **kw):
        h = 4.3 if stand else 3.0
        before = {k: len(bm.verts) for k, bm in self.b.items()}
        self.box(col, m, 0, 0, -0.3, 2.3 * s, 1.7 * s, (h + 0.2) * s, 0.62)
        self.box("skin_face", m, 0, -0.05 * s, (h - 0.15) * s, 1.05 * s, 1.0 * s, 1.05 * s, 0.9)
        self.box(hat, m, 0, 0.1 * s, (h + 0.72) * s, 1.25 * s, 1.2 * s, 0.6 * s, 0.7)
        if up:
            for sx in (-1, 1):
                self.box(col, m @ T(sx * 0.95 * s, 0, (h - 0.9) * s) @ Ry(sx * 0.35), 0, 0, 0, 0.55 * s, 0.55 * s, 2.5 * s, 0.8)
        if flag:
            self.box("bark_dark", m, 1.5 * s, -0.4 * s, (h - 1.2) * s, 0.28 * s, 0.28 * s, 5.4 * s)
            self.box(flag, m, 2.6 * s, -0.4 * s, (h + 2.4) * s, 2.1 * s, 0.24 * s, 1.7 * s)
        self.n += 1
        mine = {}
        for k, bm in self.b.items():
            bm.verts.ensure_lookup_table()
            q = [tuple(bm.verts[i].co) for i in range(before.get(k, 0), len(bm.verts))]
            if q:
                mine[k] = q
        self.who.append((m, mine, dict(s=s, **kw)))

    def done(self):
        for m, mine, kw in self.who:  # who is who, for castle_life.py: each person's own vertices
            with moving(self.role, m, **kw) as r:
                for k, q in mine.items():
                    key = FOLD.get((REG[0], k), k)
                    r["parts"].append(("Map_%s_%s_%s_%s" % (NAME, element_of(key), mat_name(key), REG[0]), q))
        for k, bm in self.b.items():
            put(k, bm)
        self.b, self.who = {}, []


def seats_crowd(C_, a0, a1, rows, sections, fill, rng, skip=lambda a, k: False, r0=239.0, z0=5.0, s=1.35, arms=0.2, flags=0.05, first=1):
    """People on rows `rows` between a0 and a1. `sections` = [(colours)] from the LEFT as the arena sees them: each block of
    seats leans to its own colours, so the crowd reads as a few colour masses from across the floor, never as confetti."""
    for k in range(first, rows):
        r = r0 + 7.0 * k + 3.6
        cnt = int(math.radians(a1 - a0) * r / (3.9 * s))
        for j in range(cnt):
            a = a1 - (a1 - a0) * (j + 0.5 + rng.uniform(-0.16, 0.16)) / cnt  # left to right = from the high angle down
            if rng.random() > fill or skip(a, k):
                continue
            sec = sections[min(len(sections) - 1, int((a1 - a) / (a1 - a0) * len(sections)))]
            c = sec[0] if rng.random() < 0.62 else rng.choice(sec[1:])
            hat = rng.choice([q for q in ("cloth_white", "cloth_gold", "cloth_red", "bark_dark", "bark_dark") if q != c])
            C_.one(SF(a, r + rng.uniform(-0.6, 0.4), z0 + 5.5 * k, rng.uniform(-0.3, 0.3)), c, hat, s * rng.uniform(0.92, 1.08),
                   up=rng.random() < arms, flag=sec[0] if rng.random() < flags else None)


# --- an island's body, the cheap sister of castle_isle() -----------------------------------------------------------------
def fnd(I, rings=(0.3, 0.6, 0.84, 0.96), n=44, step=21.0, foot=(38.0, 46.0, 54.0), wall="stone_honey", turf="leaf_turf", breaks=(), drapes=(),
        battlements=(), butt=72.0, crag_keys=("stone_crag", "stone_deep"), sz=0.25, walled=2.1, ivy=True, crag_lift=0.0):
    """Turf over a lip, the honey rampart on its corbels, buttresses, two bands of split crags and a keel. `walled` = how far
    round from the front the rampart is dressed (behind that it is one plain band)."""
    rng, top = I.rng, I.top
    fallen = lambda t: min([arc(t, a) / w for a, w in breaks] or [9.0])  # noqa: E731
    bm = bmesh.new()

    def ring(f, dh=0.0, wob=0.0, seed=0):
        return [bm.verts.new(I.pt(*I.edge_at(i / n * math.tau, f), I.surf(*I.edge_at(i / n * math.tau, min(f, 1.0))) + dh + wob * math.sin(i * 1.7 + seed))) for i in range(n)]

    c = bm.verts.new(I.pt(0, 0, I.surf(0, 0)))
    rr = [ring(f) for f in rings] + [ring(1.0, -0.5, 0.2, 2), ring(1.022, -2.6, 0.7, 3), ring(1.0, -5.2, 0.6, 5)]
    for i in range(n):
        bm.faces.new((c, rr[0][i], rr[0][(i + 1) % n]))
    sheet(bm, rr)
    put(turf, bm)
    for m, t in I.stations(step):
        k = fallen(t)
        seen = arc(t, FRONT) < walled
        if k < 1.0:
            continue
        ft = top - (rng.choice(foot) if seen else 32.0)
        if k < 1.5:
            ft = top - 22.0 - rng.uniform(0.0, 7.0)
        put(wall, bbox((step + 1.2, 11.0, top - 8.0 - ft), 0.0), m @ T(0, 11.2, ft))
        if seen:
            put(wall, bbox((step + 1.0, 10.0, 5.2), 0.0), m @ T(0, 2.6, top - 9.8))
            for x in (-step / 4, step / 4):
                put(wall, bbox((6.4, 7.4, 6.4), 0.0, (1.0, 1.25)), m @ T(x, 3.8, top - 16.2))
        if min([arc(t, a) / w for a, w in battlements] or [9.0]) < 1.0:
            put(wall, bbox((step + 0.7, 3.6, 9.6), 0.0), m @ T(0, 2.2, top - 5.0))
            for x in (-step / 4, step / 4):
                put(wall, bbox((step * 0.28, 4.0, 5.2), 0.0), m @ T(x, 2.2, top + 4.6))
    if butt:
        for m, t in I.stations(butt):
            if fallen(t) < 1.3 or arc(t, FRONT) > walled or any(arc(t, a) < 0.09 for a, _h in drapes):
                continue
            hgt = rng.uniform(54.0, 70.0)
            put(wall, bbox((12.0, 18.0, hgt), 0.0, (0.84, 0.72)), m @ T(0, 7.0, top - 14.0 - hgt))
            put(wall, bbox((13.0, 13.0, 3.0), 0.0), m @ T(0, 5.4, top - 34.0))
    for t, (field, dev, kind) in drapes:
        m = I.rim(t)
        w, drop, zt = 16.0, 38.0, top - 4.2
        with moving("hang", m @ T(0, -2.9, zt), drop=drop, w=w, free=0):
            put(field, prism([(-w / 2, zt - drop), (w / 2, zt - drop), (w / 2, zt), (-w / 2, zt)], -3.4, -2.3), m)
            put(dev, charge(kind, w * 0.8, drop * 0.4, -3.9, -3.3), m @ T(0, 0, zt - drop * 0.6))
            put(dev, bbox((w, 1.0, 2.0), 0.0), m @ T(0, -3.2, zt - drop + 1.6))
        put("cloth_gold", bbox((w + 3.0, 1.8, 1.6), 0.0), m @ T(0, -3.0, zt - 0.5))
        life("drape", m=m, w=w, drop=drop, top=zt)
    if ivy:
        for a, w in breaks:
            if arc(a, FRONT) > walled:
                continue
            for t0 in (a - w * 0.8, a, a + w * 0.8):
                u, v = I.edge_at(t0, 1.022)
                for j in range(rng.randint(2, 3)):
                    put("leaf_ivy", lump((6.4 - j * 1.1) * rng.uniform(0.9, 1.1), rng, squash=1.0, jitter=0.24, subdiv=1, flat_bottom=0.6),
                        I.M @ T(u + rng.uniform(-1.4, 1.4), v, top - 5.0 - j * 5.2) @ Rz(math.atan2(v, u)) @ Matrix.Diagonal((0.42, 1.0, 0.95, 1.0)))
    size = min(I.rx, I.rz)
    for frac, head, k_sz, tall, lap, key in ((0.88, 32.0, sz, 2.2, 0.74, crag_keys[0]), (0.62, 66.0, sz * 1.22, 2.2, 0.86, crag_keys[1])):
        cnt = max(5, int(math.pi * (I.rx + I.rz) * frac / (size * k_sz * 1.25 * lap)))
        for k in range(cnt):
            a = (k + rng.uniform(-0.25, 0.25)) / cnt * math.tau
            ok = I.shape(a) * frac * rng.uniform(0.97, 1.03)
            big = rng.uniform(0.76, 1.26)
            hgt = size * k_sz * big * tall * 1.15
            f0 = top - head * I.depth / 150.0 - hgt - rng.uniform(0.0, 16.0) + (22.0 + crag_lift if head < 40 and any(arc(a, b) < w * 1.1 for b, w in breaks) else 0.0)
            put(key, crag(size * k_sz * big * 1.35, size * k_sz * big * 1.2, hgt, rng, 6), I.M @ T(math.cos(a) * I.rx * ok, math.sin(a) * I.rz * ok, f0) @ Rz(a) @ Ry(rng.uniform(0.0, 0.1)) @ Rz(rng.uniform(0, 6.28)))
    put(crag_keys[1], chunk((I.rx * 0.75, I.rz * 0.75, I.depth * 0.8), rng, cuts=11, bevel=0.0), I.M @ T(0, 0, top - 22.0 - I.depth * 0.82) @ Rz(rng.uniform(0, 6.28)))
    core = bmesh.new()
    loops = [[core.verts.new(I.pt(*I.edge_at(i / 20 * math.tau, f), h)) for i in range(20)] for f, h in ((0.955, top - 4.4), (0.92, top - 36.0), (0.8, top - 66.0), (0.34, top - 22.0 - I.depth * 0.72))]  # wide enough that the hanging stones sit IN it: no sky between
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    sheet(core, loops)
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    put(crag_keys[0], core)


def oaks_round(I, spots, rng, lift=-0.3, masses=3):
    for t, f, s in spots:
        u, v = I.edge_at(t, f)
        oak(I.on(u, v, 0.0, lift), s, rng, masses)


def yew(m, h, rng):
    """A dark clipped yew: three stacked cones with a crooked tip."""
    put("bark_dark", cone(h * 0.05, h * 0.2, 5, r2=h * 0.04), m @ T(0, 0, -1.0))
    put("leaf_yew", ring_prism([(h * 0.1, h * 0.1), (h * 0.2, h * 0.16), (h * 0.21, h * 0.34), (h * 0.14, h * 0.68), (0.3, h)], 7), m @ Rz(rng.uniform(0, 1)))


# --- their paint ---------------------------------------------------------------------------------------------------------
def _wall_coords(c):
    """A coordinate along a wall whatever way it faces: the horizontal tangent of its own flat face (nothing smears at 45
    degrees, where _along() would change axis)."""
    nx, ny = c["N"][..., 0], c["N"][..., 1]
    q = np.maximum(np.hypot(nx, ny), 1e-6)
    return (-c["x"] * ny + c["y"] * nx) / q


def _arc_coords(c):
    """On the colosseum: along the curve for faces that look in or out, along the radius for the stands' cut ends."""
    r = np.hypot(c["x"], c["y"])
    rad = np.abs(c["N"][..., 0] * c["x"] + c["N"][..., 1] * c["y"]) / np.maximum(r, 1e-6)
    return np.where(rad > 0.6 * np.hypot(c["N"][..., 0], c["N"][..., 1]), np.arctan2(c["y"], c["x"]) * 270.0, r)


def blocks_paint(coords, ch=7.2, bl=15.0, red=0.3, streaks=0.22, moss=0.0, jw=1.0, zoff=0.0, jk=0.62):
    """castle.py's dressed stone (_wall_paint), over any coordinate along the wall."""
    def fn(c):
        col, z, s = c["col"], c["z"] - zoff, coords(c)
        row = np.floor(z / ch).astype(np.int64)
        off = P.hash01(11, row, 3) * bl
        blk = np.floor((s + off) / bl).astype(np.int64)
        col = col * (1 + 0.16 * (P.hash01(29, row, blk) - 0.5))[..., None]
        col = P.mix(col, P.fill(z.shape, srgb(208, 162, 122)), (P.hash01(43, row, blk) > 0.8) * red)
        fz, fs = np.mod(z, ch), np.mod(s + off, bl)
        d = np.minimum(np.minimum(fz, ch - fz), np.minimum(fs, bl - fs))
        side = 1.0 - P.smoothstep(0.6, 0.85, np.abs(c["N"][..., 2]))
        col = P.mix(col, c["dark"], jk * (1.0 - P.smoothstep(0.3 * jw, 1.05 * jw, d)) * side)
        col = P.mix(col, c["light"], 0.3 * P.smoothstep(ch - 2.4, ch - 1.5, fz) * (1 - P.smoothstep(ch - 1.3, ch - 0.95, fz)) * side)
        streak = P.smoothstep(0.52, 0.8, P.fbm3(s * 0.22, z * 0.02, s * 0.0, 7, 2))
        col = P.mix(col, c["dark"], streaks * streak * side)
        if moss:
            g = P.smoothstep(0.5, 0.66, P.fbm3(c["x"] * 0.06, c["y"] * 0.06, c["z"] * 0.09, 17, 3))
            col = P.mix(col, P.fill(z.shape, srgb(118, 134, 84)), moss * g * (0.45 + 0.55 * (1 - side)))
        return col
    return fn


def seat_paint(moss=0.0):
    """The seats: long slabs jointed every 12 studs or so, a lit nose on every step, a darker riser, scuffed treads."""
    def fn(c):
        col = c["col"]
        r, a = np.hypot(c["x"], c["y"]), np.arctan2(c["y"], c["x"])
        row = np.floor((r - 239.0) / 7.0).astype(np.int64)
        s = a * 280.0 + P.hash01(5, row, 2) * 13.0
        blk = np.floor(s / 13.0).astype(np.int64)
        col = col * (1 + 0.12 * (P.hash01(31, row, blk) - 0.5))[..., None]
        fs = np.mod(s, 13.0)
        col = P.mix(col, c["dark"], 0.5 * (1 - P.smoothstep(0.2, 0.8, np.minimum(fs, 13.0 - fs))))
        flat = P.smoothstep(0.6, 0.85, c["N"][..., 2])
        fr = np.mod(r - 239.0, 7.0)
        col = P.mix(col, c["light"], 0.6 * flat * (1 - P.smoothstep(0.5, 1.3, fr)))
        col = P.mix(col, c["dark"], 0.22 * flat * P.smoothstep(5.4, 6.8, fr))
        col = P.mix(col, c["dark"], 0.34 * (1 - flat))
        n = P.fbm3(c["x"] * 0.08, c["y"] * 0.08, c["z"] * 0.08, 13, 2) - 0.5
        col = P.mix(col, c["dark"], 0.22 * np.clip(n * 3, 0, 1) * flat)
        if moss:
            g = P.smoothstep(0.46, 0.62, P.fbm3(c["x"] * 0.045, c["y"] * 0.045, c["z"] * 0.045, 19, 3))
            col = P.mix(col, P.fill(r.shape, srgb(120, 146, 80)), moss * g)
        return col
    return fn


def slate_paint(c, ch=3.4, w=3.6, k=0.5):
    row = np.floor(c["z"] / ch).astype(np.int64)
    s = _wall_coords(c) / w + 0.5 * np.mod(row, 2)
    col = c["col"] * (1 + 0.24 * (P.hash01(3, row, np.floor(s).astype(np.int64)) - 0.5))[..., None]
    col = P.mix(col, c["dark"], k * (1 - P.smoothstep(0.1, 0.75, np.mod(c["z"], ch))))
    return P.mix(col, c["dark"], 0.3 * (1 - P.smoothstep(0.02, 0.13, np.abs(np.mod(s, 1.0) - 0.5) * -1 + 0.5)))


def thatch_paint(c):
    s = _wall_coords(c)
    n = P.fbm3(c["x"] * 0.2, c["y"] * 0.2, c["z"] * 0.2, 23, 2) - 0.5
    col = P.mix(c["col"], c["dark"], 0.3 * np.clip(np.sin(s * 2.6 + n * 8.0), 0, 1))
    return P.mix(col, c["dark"], 0.45 * (1 - P.smoothstep(0.2, 1.3, np.mod(c["z"] + n * 1.4, 7.5))))


def turf_paint_of(name):
    """The lawn of island `name`: mottled, worn to earth where its own worn(u, v) says people go, deeper on its rolled lip."""
    def fn(c):
        I = ISL[name]
        u, v, _z = art_local(I.Mi, c["x"], c["y"], c["z"])
        n = P.fbm3(c["x"] * 0.05, c["y"] * 0.05, c["z"] * 0.05, 21, 3) - 0.5
        col = P.mix(c["col"], c["light"], np.clip(n * 1.8, 0, 0.5))
        flat = P.smoothstep(0.7, 0.9, c["N"][..., 2])
        worn = getattr(I, "worn", None)
        if worn is not None:
            col = P.mix(col, P.fill(u.shape, getattr(I, "earth", srgb(178, 148, 102))), np.clip(worn(u, v, n), 0, 1) * 0.8 * flat)
        return P.mix(col, c["dark"], 0.45 * (1 - flat))
    return fn


def plaster_paint(c):
    n = P.fbm3(c["x"] * 0.12, c["y"] * 0.12, c["z"] * 0.12, 27, 3) - 0.5
    col = P.mix(c["col"], P.fill(n.shape, srgb(222, 196, 150)), np.clip(n * 2.2, 0, 0.5))
    return P.mix(col, c["dark"], 0.2 * np.clip(-n * 2.4, 0, 1))


def paints_for(name, stand=False, moss=0.0, streaks=0.22):
    """This region's painted details: call once a region."""
    co = _arc_coords if stand else _wall_coords
    D = [("_Wall_Honey_" + name, blocks_paint(co, moss=moss, streaks=streaks)), ("_Wall_Podium_" + name, blocks_paint(co, ch=8.0, bl=17.0, streaks=0.3, moss=moss, jw=0.62, jk=0.55)), ("_Wall_Statue_" + name, blocks_paint(_wall_coords, ch=17.0, bl=31.0, red=0.0, streaks=0.4, moss=0.42, jw=0.7, jk=0.42)),
         ("_Wall_Old_" + name, blocks_paint(co, red=0.16, streaks=0.34, moss=max(moss, 0.5))), ("_Wall_Abbey_" + name, blocks_paint(co, red=0.12, streaks=0.16)),
         ("_Wall_Burnt_" + name, blocks_paint(co, red=0.1, streaks=0.5)), ("_Wall_Plaster_" + name, plaster_paint), ("_Seat_Seat_" + name, seat_paint(moss)),
         ("_Roof_Slate_" + name, slate_paint), ("_Roof_Tile_" + name, slate_paint), ("_Roof_Shingle_" + name, slate_paint), ("_Roof_Thatch_" + name, thatch_paint)]
    if not stand:
        D += [("_Island_Turf_" + name, turf_paint_of(name)), ("_Island_Burntturf_" + name, turf_paint_of(name))]
    DETAILS.extend(D)
