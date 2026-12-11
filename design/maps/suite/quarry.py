"""Map 2 of the suite, "The Limestone Pit" (Sunbaked Quarry). DESIGN BLOCKOUT 2026-11-21: NOT APPROVED, NOT BUILT.

    blender -b --factory-startup -P quarry.py -- <out folder> --dry --no-render

IDEA (five words): a sky quarry, still cutting. The arena is the freshly sawn top of a giant sandstone block that
quarrymen are cutting free in open sky; their works float round it.
  - Floor (OWNER 2026-11-21, picked from a 4-option sheet: "a floor I would walk on"): BIG FLAGSTONES, irregular cut
    flags about 8 studs across with painted bevels and sand joints a little darker than the stone, as a seamless detail
    image (floor_options.py option_d, patterns/flagstones_d.png) laid on the floor tiles as a Roblox Texture, over a
    CALM colour map (calm_floor: low chroma, soft large patches; fighters stay the most saturated thing on screen).
    The first floor, superseded: Folded strata (honey, tan, rose, umber; no cream) about 18 studs wide,
    crisp-edged and bent at angles (soft waves read as dunes, straight ones as pitch stripes), chalk dust drifting
    over it; the last few studs darken to the cut edge. No joints, no lines, no rim band, no fine chisel strokes
    (they shimmered and read as sand ripples).
  - Edge: the block's sides cut in eight crisp benches, each stepping IN as it goes down, to a point (an upside-down
    stepped pyramid: nothing sticks out as a ledge). Timber scaffolds and ladders cling under the benches; two cut
    blocks hang on ropes.
  - Background (open sky; its own layout: derrick east-north-east, yard north, hamlet and pit west, blocks east
    and west as well): the stone-yard island (stone workshops with canvas roofs, stacks of cut blocks under teal
    canvas, a treadwheel crane, a guild tower), the quarrymen's hamlet (flat-roofed lime-washed houses with water
    jars on the roofs, dark cypress spires), a block with an open pit cut into its top, rope bridges, cut blocks
    drifting loose, low block rafts off the sides, two blocks east and west, three far blocks.
  - LANDMARK: the Great Derrick, a timber crane about 410 studs tall braced by sheer-legs, its boom swung out
    ACROSS the view (so its arm reads from the arena) with a house-sized block hanging from it, a treadwheel at its
    foot. Boom, ropes and load are their own meshes (the game can swing them slowly: one moved part).
  - Feel: chalk dust. Landings and knockback slides kick up pale dust (particles fired on those events only, not
    every step: 25 players on phones), and the crane's boom swings slowly (1 moved part, about 5 us a frame).
"""
import json
import os

_d = os.path.dirname(os.path.abspath(__file__))
# map2-2 (2026-11-26): the arena is the suite's CIRCLE of 180 (owner 2026-11-22) and spawns stand almost at the edge
# (0.9, owner 2026-11-26), as Map 1; base.py's oval line is swapped as it is read (meadow.py does the same)
RADIUS = 180.0
_p = os.path.join(_d, "base.py")
_src = open(_p, encoding="utf-8").read()
for _old, _new in (("A, B = 213.0, 176.0", "A, B = %r, %r" % (RADIUS, RADIUS)), ("SPAWN_SHARE = 0.65", "SPAWN_SHARE = 0.9")):
    assert _src.count(_old) == 1, "base.py changed: update quarry.py's patch of " + _old
    _src = _src.replace(_old, _new)
exec(compile(_src, _p, "exec"))
assert A == RADIUS and B == RADIUS, "the circle did not take"
_p = os.path.join(_d, "sketch_kit.py")
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))
# the art pass (artpass-5, 2026-11-30): TINTS and painted DETAILS for the meshes that ask for them (the Great Derrick's
# iron, its paler boom, the rope's polished strip). art_paint.py is the suite's own copy of the shared baker with those
# hooks (meadow.py runs it the same way); every mesh nothing names keeps the baker it had.
_p = os.path.join(_d, "art_paint.py")
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))
_plain_bake = K["bake_paint"]
K["bake_paint"] = lambda obj, px: (bake_paint_art if art_wants(obj) else _plain_bake)(obj, px)  # noqa: E731, F821

NAME = "Quarry"
PX.update({"Scaffold": 512})  # small pieces under the benches, seen only from the rim (fresh review 2026-11-21)
PAL.update(
    {
        "stone_honey": (srgb(222, 176, 116), srgb(242, 206, 152), srgb(150, 112, 84)),
        "stone_rose": (srgb(208, 146, 116), srgb(232, 182, 152), srgb(140, 92, 84)),
        "stone_tan": (srgb(232, 200, 150), srgb(248, 224, 182), srgb(160, 130, 104)),
        "stone_chalk": (srgb(242, 230, 208), srgb(255, 248, 234), srgb(172, 162, 156)),
        "stone_umber": (srgb(178, 128, 92), srgb(210, 164, 124), srgb(114, 80, 66)),
        "plaster_lime": (srgb(240, 228, 206), srgb(255, 246, 228), srgb(176, 164, 158)),
        "bark_crane": (srgb(160, 110, 68), srgb(200, 150, 100), srgb(96, 64, 48)),
        "bark_plank": (srgb(204, 160, 106), srgb(230, 194, 140), srgb(132, 96, 70)),
        "cloth_canvas": (srgb(84, 150, 148), srgb(132, 192, 186), srgb(50, 98, 104)),
        "cloth_rope": (srgb(214, 186, 132), srgb(236, 214, 170), srgb(150, 124, 90)),
        "leaf_cypress": (srgb(62, 112, 74), srgb(96, 146, 96), srgb(38, 76, 56)),
        "glow_lantern": (srgb(255, 204, 104), srgb(255, 230, 160), srgb(214, 150, 70)),
        # map2-2: the arena's blue-grey limestone cap (owner's floor pick D, 2026-11-26) and two more cloths
        "stone_blue": (srgb(146, 154, 164), srgb(184, 192, 200), srgb(92, 100, 114)),
        "cloth_red": (srgb(196, 86, 70), srgb(226, 128, 108), srgb(130, 52, 50)),
        "cloth_ochre": (srgb(214, 168, 72), srgb(236, 200, 120), srgb(150, 110, 50)),
    }
)

# --- map2-2: the floor's look in the design scene (owner's pick D, blue-grey limestone flags, 2026-11-26) ----------
# Irregular flags about 8 studs, cut on the 2-stud grid so every joint sits on a stud line, quarter-stud sand joints a
# little darker than the stone, chalk dust worn into the middle. The game's floor will be these flags as flat-colour
# meshes (colours tuned on screen in Studio, LESSONS); this painter is only the Blender look.
FLAG = {"tones": [(150, 157, 165), (142, 149, 158), (158, 164, 170), (136, 144, 154)], "joint": (118, 124, 132), "dust": (212, 216, 218)}


def _hash(a, b, s):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


def _flag_owner(ci, cj):
    """The flag a 2-stud cell belongs to: the nearest jittered, weighted seed on an 8-stud lattice."""
    gi, gj = np.floor(ci / 4.0), np.floor(cj / 4.0)
    best = np.full(np.shape(ci), 1e9)
    bid = np.zeros(np.shape(ci))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = gi + di, gj + dj
            sx = (a + 0.5 + (_hash(a, b, 1) - 0.5) * 0.7) * 4.0
            sz = (b + 0.5 + (_hash(a, b, 2) - 0.5) * 0.7) * 4.0
            d = np.hypot(ci + 0.5 - sx, cj + 0.5 - sz) / (0.85 + 0.33 * _hash(a, b, 3))
            m = d < best
            best = np.where(m, d, best)
            bid = np.where(m, a * 7919.0 + b, bid)
    return bid


def flag_floor(X, Z):
    ci, cj = np.floor(X / 2.0), np.floor(Z / 2.0)
    fx, fz = X / 2.0 - ci, Z / 2.0 - cj
    f0 = _flag_owner(ci, cj)
    J = 0.125  # a quarter stud each side of a cell edge
    joint = ((fx < J) & (_flag_owner(ci - 1, cj) != f0)) | ((fx > 1 - J) & (_flag_owner(ci + 1, cj) != f0)) | \
            ((fz < J) & (_flag_owner(ci, cj - 1) != f0)) | ((fz > 1 - J) & (_flag_owner(ci, cj + 1) != f0))
    tones = np.stack([P.rgb(*t) for t in FLAG["tones"]])
    col = tones[(np.floor(_hash(f0, 0.0, 4) * len(tones))).astype(np.int64) % len(tones)]
    col = col * (0.96 + 0.08 * _hash(f0, 0.0, 5))[..., None]
    col = col * (1.0 + 0.05 * (P.fbm2(X / 3.0, Z / 3.0, 91, 2) - 0.5) + 0.06 * (P.fbm2(X / 40.0, Z / 40.0, 92, 3) - 0.5))[..., None]
    r = np.hypot(X, Z)
    worn = np.clip(1.0 - r / 70.0, 0.0, 1.0) ** 1.5 * 0.45 + 0.18 * np.clip((P.fbm2(X / 60.0, Z / 60.0, 93, 3) - 0.55) * 3.0, 0.0, 1.0)
    col = P.mix(col, P.rgb(*FLAG["dust"]), np.clip(worn, 0.0, 0.5))
    col = np.where(joint[..., None], P.rgb(*FLAG["joint"]), col)
    return np.clip(col, 0.0, 1.0)

# --- the fighting surface: a sliced sandstone block ----------------------------------------------------------------
# mid tones (review 2026-11-21: the first floor measured 198 of 255 from a fighter's eye, Map 1's grass 132)
SAND = {"honey": (166, 125, 83), "cream": (182, 158, 121), "tan": (175, 144, 103), "rose": (164, 109, 86), "deep": (144, 103, 72), "chalk": (197, 184, 162), "umber": (129, 90, 64)}


def sandstone(X, Z):
    c = {k: P.rgb(*v) for k, v in SAND.items()}
    # no cream in the strata: thin pale bands read as lines across the floor (re-check 2026-11-21)
    pal = np.stack([c["honey"], c["tan"], c["rose"], c["honey"], c["deep"], c["tan"], c["umber"], c["honey"], c["rose"], c["deep"]])
    # strata: bands 5 to 30 studs wide, folded at angles across the block (folded rock, so neither straight pitch
    # stripes nor soft dunes), each band edge crisp
    fold = np.abs(np.mod(X / 140.0 + P.fbm2(Z / 200.0, X / 200.0, 7, 2), 2.0) - 1.0) * 70.0
    s = Z * 0.9 + X * 0.3 + fold + (P.fbm2(X / 90.0 + 2.1, Z / 90.0 - 0.6, 8, 2) - 0.5) * 40.0
    s = s + (P.fbm2(s / 40.0, X / 300.0, 9, 2) - 0.5) * 30.0
    k = np.floor(s / 18.0)  # bands about 18 studs: wide enough never to read as lines
    f = s / 18.0 - k
    i0 = (P.hash01(5, k) * len(pal)).astype(np.int64) % len(pal)
    i1 = (P.hash01(5, k + 1) * len(pal)).astype(np.int64) % len(pal)
    col = P.mix(pal[i0], pal[i1], P.smoothstep(0.93, 1.0, f))
    col = col * (0.92 + 0.12 * P.hash01(6, k))[..., None]  # each layer its own shade
    col = col * (1.0 + 0.08 * (P.fbm2(X / 30.0, Z / 30.0, 23, 3) - 0.5) + 0.04 * (P.fbm2(X / 4.0, Z / 4.0, 24, 2) - 0.5))[..., None]
    dust = P.fbm2(X / 48.0 + 4.0, Z / 48.0 - 1.0, 31, 3)
    col = P.mix(col, c["chalk"], 0.2 * P.smoothstep(0.6, 0.8, dust))
    rho = np.sqrt((X / A) ** 2 + (Z / B) ** 2)
    col = P.mix(col, c["umber"], P.smoothstep(6.0, 0.0, (1.0 - rho) * B) * 0.45)
    return np.clip(col, 0.0, 1.0)


CALM = {"stone": (184, 170, 150), "warm": (190, 170, 142), "cool": (172, 164, 152), "edge": (150, 134, 118)}


def calm_floor(X, Z):
    """The colour under the flagstones (owner's pick, 2026-11-21): calm cut-stone greys and creams with soft patches
    tens of studs across, so the 40-stud flag pattern never reads as a repeat; a little darker toward the cut edge."""
    c = {k: P.rgb(*v) for k, v in CALM.items()}
    a = P.fbm2(X / 120.0 + 1.3, Z / 120.0 - 0.7, 81, 3)
    b = P.fbm2(X / 60.0 - 2.1, Z / 60.0 + 0.4, 82, 3)
    col = P.mix(c["cool"], c["warm"], P.smoothstep(0.35, 0.7, a))
    col = P.mix(col, c["stone"], 0.5)
    col = col * (0.94 + 0.12 * b)[..., None]
    rho = np.sqrt((X / A) ** 2 + (Z / B) ** 2)
    col = P.mix(col, c["edge"], P.smoothstep(6.0, 0.0, (1.0 - rho) * B) * 0.35)
    return np.clip(col, 0.0, 1.0)


def surface():
    floor_tiles(NAME, "Floor", "Stone", "stone_honey", 0.0, calm_floor, nx=3, nz=2)
    map_data(("Floor", "Bench", "Core", "Scaffold"), CALM["stone"], "Slate",
             floor_detail={"image": "patterns/flagstones_d.png", "tile": 40.0, "transparency": 0.0})


# --- the edge: eight benches stepping in to a point, scaffolds under them -------------------------------------------
STRATA = ("stone_honey", "stone_rose", "stone_tan", "stone_chalk", "stone_honey", "stone_umber", "stone_tan", "stone_rose")


def benches():
    out, inset, h = [], 0.0, -0.04
    for k, step in enumerate((12.0, 13.0, 15.0, 17.0, 19.0, 22.0, 25.0, 0.0)):
        # map2-2: the first band is the floor's own blue-grey limestone cap over the warm strata
        out.append((inset, inset + 18.0, h - 15.0, h, "stone_blue" if k == 0 else STRATA[k]))
        inset += step
        h -= 15.0
    return out


def edge():
    rng = random.Random(23)
    bs = benches()
    for i0, i1, h0, h1, key in bs:
        course("Bench", mat_name(key), key, i0, i1, h0, h1, rng, 16.0, 30.0, gap=0.7, top_chamfer=0.8)
    last = bs[-1]
    place("Core", "stone_umber", oval_slab(8.0, last[0] + 10.0, -0.5, last[2] + 1.0, n=96))
    place("Core", "stone_umber", oval_slab(last[0] + 2.0, last[0] + 40.0, last[2] + 1.0, last[2] - 12.0, n=48))
    for k, t in enumerate((0.3, 1.25, 2.2, 3.5, 4.7, 5.6)):
        scaffold(t, rng, hang=k in (1, 4))


def scaffold(t, rng, hang=False):
    """Timber scaffolding under the benches at oval parameter t: posts hung from the first bench, two plank decks
    reaching in to the lower benches, a ladder, cross braces, a lantern; optionally a cut block on a rope."""
    x, z, nx, nz = oval(t, 0.0)
    m = at(x, z, 0.0, facing(x, z, x + nx, z + nz))  # local -y points out of the arena, +y in
    for px in (-10.0, 0.0, 10.0):
        for py in (3.0, 10.0):
            place("Scaffold", "bark_plank", bbox((1.8, 1.8, 46.0), 0.3), m @ T(px, py, -62.0))
    for h, reach in ((-31.0, 26.0), (-46.0, 41.0)):
        place("Scaffold", "bark_plank", bbox((24.0, reach - 1.0, 1.2), 0.3), m @ T(0, 1.0 + (reach - 1.0) / 2, h - 1.2))
        place("Scaffold", "bark_crane", bbox((24.0, 1.2, 1.8), 0.3), m @ T(0, 1.2, h))
    for px in (-10.0, 10.0):
        place("Scaffold", "bark_crane", rod(m @ Vector((px, 3.0, -60.0)), m @ Vector((0.0, 3.0, -33.0)), 0.6, 5))
    for rail in (-1.6, 1.6):
        place("Scaffold", "bark_crane", rod(m @ Vector((5.0 + rail, 2.0, -46.0)), m @ Vector((5.0 + rail, 5.0, -31.0)), 0.4, 4))
    for q in range(6):
        hq = -44.0 + q * 2.4
        place("Scaffold", "bark_crane", rod(m @ Vector((3.4, 2.0 + q * 0.5, hq)), m @ Vector((6.6, 2.0 + q * 0.5, hq)), 0.3, 4))
    place("Scaffold", "glow_lantern", bbox((1.6, 1.6, 2.4), 0.3), m @ T(-6.0, 2.0, -28.0))
    if hang:
        place("Scaffold", "cloth_rope", rod(m @ Vector((-4.0, 6.0, -15.0)), m @ Vector((-4.0, 6.0, -96.0)), 0.5, 5))
        place("Scaffold", "stone_tan", bbox((14.0, 12.0, 11.0), 0.6), m @ T(-4.0, 6.0, -107.0) @ Rz(rng.uniform(-0.3, 0.3)))


# --- islands: cut blocks floating in the sky, stepped underneath like the arena -------------------------------------
def block_isle(name, cx, cz, w, d, top, yaw=0.0, benches=4, step=10.0, bench_h=12.0):
    """A floating cut block: a chalk-topped body, then benches stepping in under it to a small bottom block."""
    isle(name, cx, cz, w / 2, d / 2, top, flat=(cx, cz, max(w, d), top))["yaw"] = yaw
    m = at(cx, cz, 0.0, yaw)
    place("Island", "stone_tan", bbox((w, d, 2.6), 0.4), m @ T(0, 0, top - 2.6), region=name)
    place("Island", "stone_honey", bbox((w - 0.8, d - 0.8, 12.0), 0.5), m @ T(0, 0, top - 14.6), region=name)
    h = top - 14.6
    for k in range(1, benches + 1):
        bw, bd = w - 2 * step * k, d - 2 * step * k
        if bw < 16 or bd < 16:
            break
        place("Island", STRATA[k % len(STRATA)], bbox((bw, bd, bench_h), 0.6), m @ T(0, 0, h - bench_h), region=name)
        h -= bench_h
    return m


def pit_isle(name, cx, cz, w, d, top, yaw, rng):
    """A block with an open quarry pit cut into its top: frames stepping down to a pit floor, benches under it."""
    isle(name, cx, cz, w / 2, d / 2, top, flat=(cx, cz, max(w, d), top))
    m = at(cx, cz, 0.0, yaw)
    s, hs = 14.0, 10.0
    for k in range(3):
        ow, od, iw, idp = w - 2 * s * k, d - 2 * s * k, w - 2 * s * (k + 1), d - 2 * s * (k + 1)
        h0 = top - hs * k
        key = ("stone_tan", "stone_honey", "stone_rose")[k]
        for sx, sy, cxo, cyo in ((ow, (od - idp) / 2, 0, (od + idp) / 4), (ow, (od - idp) / 2, 0, -(od + idp) / 4), ((ow - iw) / 2, idp, (ow + iw) / 4, 0), ((ow - iw) / 2, idp, -(ow + iw) / 4, 0)):
            place("Island", key, bbox((sx, sy, hs + 2), 0.5), m @ T(cxo, cyo, h0 - hs - 2), region=name)
    place("Island", "stone_chalk", bbox((w - 6 * s, d - 6 * s, 4), 0.5), m @ T(0, 0, top - 3 * hs - 4), region=name)
    place("Island", "stone_honey", bbox((w, d, 22), 0.5), m @ T(0, 0, top - 3 * hs - 26), region=name)
    h = top - 3 * hs - 26
    for k in range(1, 5):
        bw, bd = w - 24 * k, d - 24 * k
        if bw < 16 or bd < 16:
            break
        place("Island", STRATA[(k + 2) % len(STRATA)], bbox((bw, bd, 12), 0.5), m @ T(0, 0, h - 12), region=name)
        h -= 12
    for px in (-w / 2 + 10, -w / 2 + 30):
        place("Island", "bark_crane", bbox((2.0, 2.0, 30.0), 0.3), m @ T(px, -d / 2 + 10, top), region=name)
    place("Island", "bark_crane", bbox((24.0, 2.4, 2.4), 0.3), m @ T(-w / 2 + 20, -d / 2 + 10, top + 30), region=name)
    place("Island", "cloth_rope", rod(m @ Vector((-w / 2 + 20, -d / 2 + 10, top + 30)), m @ Vector((-w / 2 + 26, -d / 2 + 26, top - 18)), 0.4, 4), region=name)


def shed(x, z, yaw, w, d, h, roof_key, region):
    """A mason's workshop of the quarry's own stone: thick walls in strata bands, one big square doorway with a
    timber lintel, a heavy canvas roof on a ridge beam, a block on a sledge at the door. (Not open timber posts:
    those read as the lobby's market canopies, review 2026-11-21.)"""
    m = at(x, z, H(x, z), yaw)
    place("Yard", "stone_honey", bbox((w, d, h * 0.5), 0.8), m @ T(0, 0, -1.0), region)
    place("Yard", "stone_tan", bbox((w, d, h * 0.5 + 1.0), 0.8, (0.97, 0.97)), m @ T(0, 0, h * 0.5 - 1.0), region)
    place("Yard", "stone_umber", bbox((w * 0.4, 1.4, h * 0.75), 0.3), m @ T(0, -d / 2 - 0.2, 0.0), region)
    place("Yard", "bark_crane", bbox((w * 0.4 + 5.0, 3.0, 3.0), 0.4), m @ T(0, -d / 2 - 0.6, h * 0.75), region)
    g = bmesh.new()
    L, D, rise = w / 2 + 3.0, d / 2 + 3.0, d * 0.35
    a = [g.verts.new((-L, -D, 0)), g.verts.new((L, -D, 0)), g.verts.new((L, 0, rise)), g.verts.new((-L, 0, rise))]
    b2 = [g.verts.new((-L, D, 0)), g.verts.new((L, D, 0))]
    g.faces.new((a[0], a[1], a[2], a[3]))
    g.faces.new((a[3], a[2], b2[1], b2[0]))
    g.faces.new((a[0], a[3], b2[0]))
    g.faces.new((a[1], b2[1], a[2]))
    g.faces.new((a[0], b2[0], b2[1], a[1]))
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    place("Yard", roof_key, g, m @ T(0, 0, h), region)
    place("Yard", "bark_plank", bbox((10.0, 8.0, 2.0), 0.3), m @ T(w * 0.3, -d / 2 - 8.0, 0.0), region)
    place("Yard", "stone_rose", bbox((8.0, 6.0, 6.0), 0.5), m @ T(w * 0.3, -d / 2 - 8.0, 2.0), region)


def house(x, z, yaw, w, d, h, rng, region, door="cloth_canvas"):
    """A quarryman's house: thick lime-washed walls a little tapered, a heavy flat roof with a parapet, a squat
    chimney and big clay water jars on the roof (no pergola: too like the lobby's canopies), a teal door and
    shutters, a stone outside stair."""
    m = at(x, z, H(x, z), yaw)
    place("Hamlet", "stone_tan", bbox((w + 2.0, d + 2.0, 4.0), 0.5), m @ T(0, 0, -3.0), region)
    place("Hamlet", "plaster_lime", bbox((w, d, h), 0.9, (0.95, 0.95)), m @ T(0, 0, 1.0), region)
    place("Hamlet", "stone_honey", bbox((w * 0.95 + 1.6, d * 0.95 + 1.6, 3.2), 0.6), m @ T(0, 0, h + 1.0), region)
    place("Hamlet", "stone_tan", bbox((4.0, 4.0, 8.0), 0.5, (0.8, 0.8)), m @ T(w * 0.28, d * 0.2, h + 3.0), region)
    for q in range(2):
        place("Hamlet", "stone_rose", ring_prism([(1.6, 0.0), (2.8, 2.4), (2.4, 4.6), (1.4, 5.4)], 8), m @ T(-w * 0.25 + q * 6.0, -d * 0.15, h + 3.6), region)
    place("Hamlet", door, bbox((5.0, 1.2, 8.0), 0.3), m @ T(rng.uniform(-w * 0.2, w * 0.2), -d / 2 - 0.4, 1.0), region)
    for fx in (-0.3, 0.3):
        place("Hamlet", "bark_crane", bbox((4.0, 1.0, 4.0), 0.3), m @ T(fx * w, -d / 2 - 0.3, h * 0.55), region)
    for q in range(5):  # an outside stair up one side
        place("Hamlet", "stone_tan", bbox((5.0, 4.0, 2.0 + q * h / 5), 0.3), m @ T(w / 2 + 3.0, -d / 2 + 4.0 + q * 4.0, 0.0), region)


def guild_tower(x, z, yaw, region):
    """The masons' guild tower: a square stone tower in strata bands, a timber lookout with a canvas roof."""
    m = at(x, z, H(x, z), yaw)
    h = 0.0
    for k, (s, hh) in enumerate(((30.0, 18.0), (27.0, 18.0), (24.0, 18.0), (21.0, 18.0))):
        place("Hamlet", STRATA[k], bbox((s, s, hh), 0.7), m @ T(0, 0, h), region)
        h += hh
    place("Hamlet", "bark_plank", bbox((28.0, 28.0, 2.0), 0.4), m @ T(0, 0, h), region)
    for sx in (-1, 1):
        for sy in (-1, 1):
            place("Hamlet", "bark_crane", bbox((2.0, 2.0, 12.0), 0.3), m @ T(sx * 12, sy * 12, h + 2.0), region)
    roof = ring_prism([(21.0, 0.0), (21.0, 2.0), (2.0, 14.0)], 4)
    place("Hamlet", "cloth_canvas", roof, m @ T(0, 0, h + 14.0) @ Rz(math.pi / 4), region)
    place("Hamlet", "glow_lantern", bbox((3.0, 3.0, 4.0), 0.3), m @ T(0, 0, h + 4.0), region)


def stack(x, z, yaw, rng, region, n=None, covered=False):
    """A stack of cut blocks, two or three high; sometimes under a teal canvas."""
    m = at(x, z, H(x, z), yaw)
    s = rng.uniform(10.0, 13.0)
    cols, rows = rng.choice(((2, 2), (3, 2), (2, 1), (3, 1)))
    layers = n or rng.randint(2, 3)
    for L in range(layers):
        for i in range(cols - (1 if L == layers - 1 and cols > 1 else 0)):
            for j in range(rows):
                key = rng.choice(("stone_honey", "stone_tan", "stone_rose", "stone_chalk"))
                place("Yard", key, bbox((s - 0.4, s - 0.4, s * 0.8), 0.5), m @ T((i - (cols - 1) / 2) * s + L * s / 2 * (cols > 1), (j - (rows - 1) / 2) * s, L * s * 0.8), region)
    if covered:
        place("Yard", "cloth_canvas", bbox((cols * s + 2.0, rows * s + 2.0, 1.2), 0.4), m @ T(0, 0, layers * s * 0.8), region)


def cypress(x, z, s, rng, region):
    """A dark cypress spire (the quarry's trees: tall and narrow, a clear silhouette against the sky)."""
    y = H(x, z)
    b = ring_prism([(0.9 * s, -1.0), (1.0 * s, 2.0), (3.0 * s, 4.0), (3.4 * s, 10.0 * s), (2.8 * s, 16.0 * s), (1.6 * s, 21.0 * s), (0.2 * s, 25.0 * s)], 7)
    place("Trees", "leaf_cypress", b, at(x, z, y, rng.uniform(0, 6.28)) @ Ry(rng.uniform(-0.05, 0.05)), region=region)


def small_crane(x, z, yaw, region):
    m = at(x, z, H(x, z), yaw)
    place("Yard", "bark_crane", bbox((5.0, 5.0, 56.0), 0.4, (0.8, 0.8)), m @ T(0, 0, 0), region)
    place("Yard", "bark_crane", rod(m @ Vector((0, 0, 52.0)), m @ Vector((0, -42.0, 40.0)), 1.6, 6), region=region)
    place("Yard", "cloth_rope", rod(m @ Vector((0, -41.0, 40.0)), m @ Vector((0, -41.0, 9.0)), 0.5, 4), region=region)
    place("Yard", "stone_tan", bbox((10.0, 10.0, 8.0), 0.4), m @ T(0, -41.0, 1.0), region)
    place("Yard", "bark_plank", hoop(12.0, 1.1, sides=5, n=20), m @ T(9.0, 0, 13.0) @ Rz(math.pi / 2), region)


def derrick(x, z, boom_x, boom_z, old=False):
    """THE landmark: a timber derrick about 410 studs tall (1.3 x the first try, sheer-legs for bulk), its boom swung
    out toward (boom_x, boom_z), a house-sized block hanging from it, a treadwheel at its foot, back-stays to stone
    anchors, lanterns on the boom. The boom, its ropes and the load are 'DerrickBoom' meshes so the game can swing
    them round the mast.
    THE ART PASS (artpass-1 and -5, 2026-11-30; he approved it in Blender, "Yes, all four"): a stepped stone footing
    and a timber shoe the mast stands in; two knee braces at the foot; dark iron cheek plates and a pale pin where the
    boom's heel pivots; a sheave in iron cheeks at the mast head and at the boom's tip, the ropes leaving them at a
    tangent (the head sheave is the BOOM's: it swivels with it, so the topping rope stays in its groove through the
    swing); the hoist rope led down the BACK of the mast, through a foot block to a drum on the treadwheel's axle,
    with its windings; a paler boom (the moving part) banded in iron against the darker mast; a pale strip where rope
    has polished wood. The boom's pivot, length, droop, load, the ropes' ends, the treadwheel, sheer-legs, anchors and
    every mesh name are as they were. Iron and polish are TINTS inside existing meshes (art_paint.py): no new mesh."""
    y = H(x, z)
    yaw = facing(x, z, boom_x, boom_z)
    m = at(x, z, y, yaw) @ Matrix.Scale(1.3, 4)
    r = "Derrick"
    place("Derrick", "stone_chalk", bbox((60.0, 60.0, 8.0), 0.6), m @ T(0, 0, -2.0), r)
    place("Derrick", "stone_chalk", bbox((40.0, 40.0, 4.0), 0.6), m @ T(0, 0, 6.0), r)  # NEW: a second course, stepped in
    place("Derrick", "bark_plank", bbox((34.0, 34.0, 9.0), 0.7), m @ T(0, 0, 10.0), r)  # NEW: the shoe the mast stands in
    place("Derrick", "bark_crane", bbox((28.0, 28.0, 290.0), 0.8, (0.5, 0.5)), m @ T(0, 0, 2.0), r)
    for sx in (-1, 1):
        place("Derrick", "bark_crane", rod(m @ Vector((sx * 62.0, 26.0, 0.0)), m @ Vector((sx * 6.0, 4.0, 210.0)), 7.0, 6), region=r)
        place("Derrick", "stone_rose", bbox((22.0, 22.0, 12.0), 0.6), m @ T(sx * 62.0, 26.0, -4.0), r)
        for hb in (60.0, 130.0):
            f = hb / 210.0
            place("Derrick", "bark_plank", rod(m @ Vector((sx * (62.0 - 56.0 * f), 26.0 - 22.0 * f, hb)), m @ Vector((0.0, 0.0, hb)), 3.0, 5), region=r)
        # NEW: a knee brace each side, from the footing up into the mast (clear of the boom's 25-degree swing)
        kb, mt = beam((sx * 17.0, 1.0, 9.5), (sx * 9.5, 1.0, 50.0), 7.0, 7.0, 0.5)
        place("Derrick", "bark_plank", kb, m @ mt, r)
    for hc, sc in ((60.0, 1.0), (150.0, 0.8), (240.0, 0.62)):
        place("Derrick", "bark_plank", bbox((24.0 * sc, 24.0 * sc, 5.0), 0.4), m @ T(0, 0, hc), r)
    head = Vector((0.0, 0.0, 292.0))
    place("Derrick", "bark_crane", bbox((15.0, 15.0, 9.0), 0.6), m @ T(0, 0, 288.0), r)
    place("Derrick", "cloth_canvas", bbox((3.0, 30.0, 18.0), 0.3), m @ T(0, 0, 296.0), r)  # a pennant on the mast head
    # NEW: the head sheave in two iron cheeks on the FRONT of the mast head. It is the boom's (it swivels with the
    # boom), so the topping rope stays in its groove through the whole swing.
    SH = Vector((0.0, -12.0, 286.0))
    place("DerrickBoom", "bark_crane", turned([(6.4, -1.3), (5.2, -0.5), (5.2, 0.5), (6.4, 1.3)], 10), m @ T(*SH) @ Ry(math.pi / 2), r)
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((1.6, 12.5, 15.0), 0.3), m @ T(sx * 3.2, -13.0, 278.5), r)
    tint("DerrickBoom_Crane", m, (-4.2, -19.6, 278.0), (4.2, -5.0, 294.0), "ap_iron")
    el = math.radians(20.0 if old else 34.0)
    L = 270.0
    foot = Vector((0.0, -13.0, 18.0))
    tip = foot + Vector((0.0, -L * math.cos(el), L * math.sin(el)))
    bf = m @ T(*foot) @ Rx(math.pi / 2 - el)  # the boom's own frame: z along it
    place("DerrickBoom", "bark_crane", bbox((20.0, 20.0, L), 0.6, (0.5, 0.5)), bf, r)  # a touch more taper toward the load
    tint("DerrickBoom_Crane", bf, (-10.4, -10.4, 8.0), (10.4, 10.4, L + 1.0), "bark_plank")  # the boom reads paler than the mast
    for zb in (34.0, 120.0, 206.0):  # iron bands (paint only)
        tint("DerrickBoom_Crane", bf, (-10.4, -10.4, zb), (10.4, 10.4, zb + 4.0), "ap_iron")
    # NEW: the heel's iron cheek plates and the pin through them
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((2.2, 21.0, 32.0), 0.4), bf @ T(sx * 11.3, 0.0, 0.0), r)
    place("DerrickBoom", "bark_crane", turned([(3.0, -14.6), (3.0, 14.6)], 8), bf @ T(0, 0, 16.0) @ Ry(math.pi / 2), r)
    tint("DerrickBoom_Crane", bf, (-12.6, -12.8, -0.5), (12.6, 12.8, 32.5), "ap_iron")
    tint("DerrickBoom_Crane", bf, (-15.0, -3.4, 12.6), (15.0, 3.4, 19.4), "ap_polish")  # the pin's worn ends
    place("Derrick", "bark_plank", bbox((26.0, 12.0, 10.0), 0.6), m @ T(0, -13.0, 10.0), r)  # the bolster, now seated on the stone
    # the topping rope: from the head sheave's forward groove to the boom's tip
    place("DerrickBoom", "cloth_rope", rod(m @ (SH + Vector((0.0, -3.5, 5.0))), m @ tip, 1.4, 6), region=r)
    for sx in (-1, 1):
        anchor = Vector((sx * 70.0, 100.0, 4.0))
        if not (old and sx > 0):
            place("Derrick", "cloth_rope", rod(m @ head, m @ anchor, 1.4, 6), region=r)
        place("Derrick", "stone_rose", bbox((18.0, 18.0, 14.0), 0.6), m @ T(*(anchor - Vector((0, 0, 8.0)))), r)
    hook = tip + Vector((0.0, 0.0, -70.0))
    # NEW: the tip sheave in iron cheeks, set back by its radius so the hoist rope drops from its groove at a tangent
    TS = tip + Vector((0.0, 5.4, -1.0))
    place("DerrickBoom", "bark_crane", turned([(5.4, -1.2), (4.3, -0.4), (4.3, 0.4), (5.4, 1.2)], 10), m @ T(*TS) @ Ry(math.pi / 2), r)
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((1.5, 13.0, 14.0), 0.3), m @ T(TS.x + sx * 2.9, TS.y, TS.z - 7.0), r)
    tint("DerrickBoom_Crane", m @ T(*TS), (-4.0, -6.8, -7.2), (4.0, 6.8, 7.2), "ap_iron")
    place("DerrickBoom", "cloth_rope", rod(m @ tip, m @ hook, 1.6, 6), region=r)
    load_top = hook.z - 10.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            place("DerrickBoom", "cloth_rope", rod(m @ hook, m @ Vector((hook.x + sx * 36.0, hook.y + sy * 25.0, load_top)), 1.2, 5), region=r)
    place("DerrickBoom", "stone_honey", bbox((78.0, 56.0, 52.0), 0.8), m @ T(hook.x, hook.y, load_top - 52.0), r)
    place("DerrickBoom", "stone_rose", bbox((78.6, 56.6, 11.0), 0.5), m @ T(hook.x, hook.y, load_top - 34.0), r)
    for q in range(4):
        p = foot + (tip - foot) * (0.25 + q * 0.2)
        place("DerrickBoom", "glow_lantern", bbox((3.4, 3.4, 4.6), 0.4), m @ T(p.x, p.y, p.z - 12.0), r)
        place("DerrickBoom", "cloth_rope", rod(m @ p, m @ Vector((p.x, p.y, p.z - 7.4)), 0.3, 4), region=r)
    # the treadwheel (derrick()'s), now on an AXLE that carries a rope DRUM; the hoist rope comes down the back of the
    # mast from the head sheave, through a block at the mast's foot, onto the drum
    WX, WY, WZ = 48.0, -30.0, 40.0
    place("Derrick", "bark_plank", hoop(38.0, 3.6, sides=6, n=28), m @ T(WX, WY, WZ) @ Rz(math.pi / 2), r)
    for k in range(6):
        a = k / 6 * math.pi
        place("Derrick", "bark_crane", rod(m @ Vector((WX, WY + math.cos(a) * 38, WZ + math.sin(a) * 38)), m @ Vector((WX, WY - math.cos(a) * 38, WZ - math.sin(a) * 38)), 1.2, 4), region=r)
    for sy in (-1, 1):
        place("Derrick", "bark_crane", bbox((6.0, 6.0, 42.0), 0.3), m @ T(WX, WY + sy * 8.0, 0.0), r)
    place("Derrick", "bark_crane", turned([(2.6, -16.0), (2.6, 8.0)], 8), m @ T(WX, WY, WZ) @ Ry(math.pi / 2), r)  # the axle
    place("Derrick", "bark_plank", turned([(8.6, -14.0), (7.0, -12.8), (7.0, -4.2), (8.6, -3.0)], 10), m @ T(WX, WY, WZ) @ Ry(math.pi / 2), r)  # the drum
    for dx in (-11.6, -9.4, -7.2, -5.0):  # the windings
        place("Derrick", "cloth_rope", hoop(7.7, 1.3, sides=4, n=10), m @ T(WX + dx, WY, WZ) @ Rz(math.pi / 2), r)
    FB = Vector((17.5, 16.0, 24.0))  # the foot block at the mast's back corner, on the shoe
    place("Derrick", "bark_crane", bbox((8.0, 6.0, 10.0), 0.5), m @ T(FB.x - 1.0, FB.y, FB.z - 5.0), r)
    tint("Derrick_Crane", m, (12.2, 12.6, 18.6), (20.8, 19.4, 29.4), "ap_iron")
    place("Derrick", "cloth_rope", rod(m @ Vector((0.0, 9.5, 296.5)), m @ (FB + Vector((0.0, 0.0, 4.0))), 1.3, 5), region=r)
    place("Derrick", "cloth_rope", rod(m @ (FB + Vector((0.0, 0.0, 1.0))), m @ Vector((WX - 8.0, WY + 7.4, WZ + 1.0)), 1.3, 5), region=r)
    tint("Derrick_Crane", m, (-2.6, 6.9, 286.0), (2.6, 8.2, 297.6), "ap_polish")  # where the rope has polished the mast head
    place("Derrick", "bark_plank", bbox((24.0, 20.0, 16.0), 0.4), m @ T(-44.0, 34.0, 0.0), r)
    place("Derrick", "cloth_canvas", bbox((30.0, 26.0, 2.4), 0.6), m @ T(-44.0, 34.0, 16.0) @ Rx(0.15), r)
    if old:
        for k in range(7):
            hk = 6.0 + k * 15.0
            if hk < 10.0:
                continue  # the lowest ivy box would sit inside the new footing
            wk = 28.0 * (1.0 - 0.5 * hk / 290.0) + 1.6
            place("Derrick", "leaf_ivy", bbox((wk, wk, 6.0 + 4.0 * (k % 3)), 0.4), m @ T(0, 0, hk), r)
        for sx in (-1, 1):
            place("Derrick", "leaf_ivy", rod(m @ Vector((sx * 62.0, 26.0, 0.0)), m @ Vector((sx * 40.0, 18.0, 80.0)), 8.0, 6), region=r)
        place("Derrick", "bark_plank", lump(9.0, random.Random(5), squash=0.45, jitter=0.25, subdiv=1), m @ T(0, 0, 300.0), r)
    mast = m @ Vector((0.0, 0.0, 0.0))
    DATA["derrick"] = {"meshes": "Map_Quarry_DerrickBoom_*", "pivot": [round((m @ foot).x, 2), round((m @ foot).z, 2), round(-(m @ foot).y, 2)],
                       "mast": [round(mast.x, 2), round(mast.z, 2), round(-mast.y, 2)]}


# --- map2-4 (2026-11-26): MODELS AT MAP 1's BAR (owner: "doesn't really have the same quality as map 1, make sure each
# model is up to bar with map 1s models"). Map 1's own methods (meadow.py islands(): a turf top rolling over a lip,
# jumbled faceted rock tapering to a keel, a hidden core; house(): plinth, bands at every join, openings with sills
# and lintels, crooked heavy parts; everything painted in the bake) and the reference study (chunky, exaggerated,
# detail in clusters, edges caught by the light), in the old quarry's own look. First ONE island as a sample
# (`--sample`), shown beside a Map 1 island, before the rest is rebuilt (LESSONS: show one small sample first).
import sys

SAMPLE = any(a == "--sample" for a in sys.argv)
PAL.update(
    {
        "stone_rock": (srgb(206, 172, 128), srgb(240, 208, 160), srgb(132, 100, 96)),  # the quarry's honey limestone
        "stone_deep": (srgb(170, 128, 104), srgb(208, 166, 132), srgb(104, 80, 92)),  # rose-umber rock lower down
        "stone_cut": (srgb(222, 204, 170), srgb(246, 230, 198), srgb(150, 136, 124)),  # the old dressed courses
        "stone_wall": (srgb(206, 190, 162), srgb(232, 216, 190), srgb(138, 124, 118)),
        "stone_slate": (srgb(118, 126, 138), srgb(158, 166, 176), srgb(76, 82, 96)),
        "plaster": (srgb(234, 224, 202), srgb(252, 244, 226), srgb(168, 158, 154)),
        "leaf_land": (srgb(112, 150, 78), srgb(150, 186, 102), srgb(72, 108, 64)),  # mossy turf, duller than Map 1's
        "soil": (srgb(122, 96, 74), srgb(158, 128, 98), srgb(80, 60, 50)),
        "bark_birch": (srgb(226, 220, 206), srgb(248, 244, 232), srgb(148, 142, 136)),
        "bark_timber": (srgb(128, 98, 74), srgb(166, 132, 100), srgb(80, 60, 52)),
        "paint_faded": (srgb(112, 152, 150), srgb(146, 184, 178), srgb(76, 106, 108)),
        "bark_door": (srgb(70, 56, 50), srgb(104, 84, 72), srgb(44, 36, 36)),  # dark openings
        # map2-5 (owner: "less green, more moss"): moss in muted olive and gold, never leaf green; the tops bare stone
        "leaf_mossolive": (srgb(126, 132, 76), srgb(158, 162, 98), srgb(84, 90, 58)),
        "leaf_mossgold": (srgb(152, 146, 80), srgb(184, 176, 108), srgb(104, 98, 60)),
        "leaf_mossdark": (srgb(92, 100, 64), srgb(122, 130, 84), srgb(60, 68, 48)),
        "leaf_olive": (srgb(118, 128, 78), srgb(150, 158, 98), srgb(78, 88, 58)),
        "stone_top": (srgb(198, 188, 168), srgb(224, 214, 194), srgb(134, 126, 118)),
    }
)


def squircle(a, p=4.0):
    c, s = abs(math.cos(a)), abs(math.sin(a))
    return 1.0 / ((c**p + s**p) ** (1.0 / p))


def q_outline(name, a):
    """A worn cut block's outline: a rounded square with a gentle wobble of its own."""
    s = sum(map(ord, name))
    return squircle(a) * (1.0 + 0.035 * math.sin(3 * a + s) + 0.02 * math.sin(7 * a + s * 0.7))


def _ring(M, name, rx, rz, f, h, n, wob=0.0, seed=0):
    return [M @ Vector((math.cos(i / n * math.tau) * rx * f * q_outline(name, i / n * math.tau),
                        math.sin(i / n * math.tau) * rz * f * q_outline(name, i / n * math.tau),
                        h + wob * math.sin(i * 1.7 + seed))) for i in range(n)]


def _outline_walk(M, name, rx, rz, f, n=400):
    """Points round the outline at fraction f with the running length, for laying blocks along it."""
    pts = [M @ Vector((math.cos(i / n * math.tau) * rx * f * q_outline(name, i / n * math.tau),
                       math.sin(i / n * math.tau) * rz * f * q_outline(name, i / n * math.tau), 0.0)) for i in range(n + 1)]
    run_ = [0.0]
    for a, b in zip(pts, pts[1:]):
        run_.append(run_[-1] + (b - a).length)
    return pts, run_


def moss_patches(M, name, rx, rz, top, rng, reg, n=84, hole=None):
    """Moss in patches on an island's bare stone top (owner: "less green, more moss"): flat wobbly cushions in
    muted olive, gold and dark, mostly toward the edges where the stone is broken and damp."""
    for k in range(n):
        a = rng.uniform(0, math.tau)
        f = min(0.95, 1.0 - rng.random() ** 1.1 * 0.95)  # map2-5b: more moss, into the middle too
        if hole:  # round a pit: only on the rim
            f = rng.uniform(hole + 0.06, 0.95)
        cu, cv = math.cos(a) * rx * f * q_outline(name, a), math.sin(a) * rz * f * q_outline(name, a)
        r = rng.uniform(8.0, 24.0)
        g = bmesh.new()
        m_ = 12
        ring = []
        for i in range(m_):
            t = i / m_ * math.tau
            rr = r * (1 + 0.28 * math.sin(3 * t + k) + 0.15 * math.sin(5 * t + 2 * k)) * rng.uniform(0.9, 1.1)
            u, v = cu + math.cos(t) * rr, cv + math.sin(t) * rr * 0.8
            lim = q_outline(name, math.atan2(v / rz, u / rx)) * 0.99
            ff = math.hypot(u / rx, v / rz)
            if ff > lim:
                u, v, ff = u * lim / ff, v * lim / ff, lim
            ring.append(g.verts.new(M @ Vector((u, v, top + 0.8 * (1 - min(1.0, ff)) + 0.7))))
        c = g.verts.new(M @ Vector((cu, cv, top + 0.8 * (1 - f) + 0.9)))
        for i in range(m_):
            g.faces.new((c, ring[i], ring[(i + 1) % m_]))
        place("Island", rng.choice(("leaf_mossolive", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark")), g, Matrix(), reg)


def birch(x, z, rng, region, s=1.0, y=None, dead=False):
    """A wild birch grown out of the cut stone: a leaning white trunk with two branches, crowns of faceted canopy
    at the top and the branch ends (Map 1's trees have trunks and branches; ours are birch, pale bark)."""
    y = H(x, z) if y is None else y
    M = Matrix.Translation(W(x, z, y)) @ Rz(rng.uniform(0, 6.28))
    lx, ly = rng.uniform(-2.0, 2.0) * s, rng.uniform(-2.0, 2.0) * s
    b = bmesh.new()
    trunk = [(0, 0, -1.0), (lx * 0.3, ly * 0.3, 9 * s), (lx * 0.8, ly * 0.8, 18 * s), (lx * 1.2, ly * 1.2, 26 * s)]
    tube(b, trunk, [1.4 * s, 1.05 * s, 0.8 * s, 0.5 * s], sides=6, rng=rng)
    ends = [Vector(trunk[-1])]
    for k in range(2):
        a = rng.uniform(0, 6.28)
        hgt = rng.uniform(11, 17) * s
        p0 = Vector((lx * hgt / 26, ly * hgt / 26, hgt))
        p1 = p0 + Vector((math.cos(a) * 7 * s, math.sin(a) * 7 * s, 6 * s))
        tube(b, [tuple(p0), tuple((p0 + p1) / 2 + Vector((0, 0, 1.0 * s))), tuple(p1)], [0.6 * s, 0.45 * s, 0.3 * s], sides=4, rng=rng)
        ends.append(p1)
    place("Trees", "bark_birch", b, M, region)
    if dead:  # a dead birch: bare trunk and branches only (map2-5: less green)
        return
    key = rng.choice(("leaf_olive", "leaf_olive", "leaf_mossolive"))
    for e in ends:
        c = lump(rng.uniform(6.0, 8.0) * s, rng, squash=0.78, jitter=0.14, subdiv=1, flat_bottom=0.4)
        bmesh.ops.triangulate(c, faces=c.faces[:])
        place("Trees", key, c, M @ Matrix.Translation(e + Vector((rng.uniform(-2, 2) * s, rng.uniform(-2, 2) * s, rng.uniform(1, 3) * s))) @ Rz(rng.uniform(0, 6.28)), region)


def _wall_run(m, x0, x1, yy, t, hmax, rng, openings, region, key="plaster", intact=False):
    """One ruined wall along local x at y = yy: broken into stepped pieces, with doors and windows cut out
    (door: (centre, "door"), window: (centre, "win")), sills and lintels at the openings."""
    cuts = sorted([(c - (2.6 if kind == "door" else 2.0), c + (2.6 if kind == "door" else 2.0), kind) for c, kind in openings])
    xs = [x0]
    for a, b, _k in cuts:
        xs += [a, b]
    xs.append(x1)
    segs = [(xs[i], xs[i + 1]) for i in range(0, len(xs), 2)]
    end_h = {}  # the wall's height at each end of a stretch (map2-13: a lintel needs both sides to reach it)
    for a, b in segs:  # solid stretches, each broken into two or three stepped heights
        n = 1 if b - a < 5 else 2
        for q in range(n):
            pa, pb = a + (b - a) * q / n, a + (b - a) * (q + 1) / n
            hh = hmax if intact else hmax * rng.uniform(0.45, 1.0)
            if q == 0:
                end_h[round(a, 3)] = hh
            if q == n - 1:
                end_h[round(b, 3)] = hh
            place("Hamlet", key, bbox((pb - pa + 0.05, t, hh), 0.45 if hh > 8 else 0.0), m @ T((pa + pb) / 2, yy, 0.0), region)
            if rng.random() < 0.5:  # moss along the broken top
                mw = (pb - pa) * rng.uniform(0.45, 0.9)
                place("Hamlet", rng.choice(("leaf_mossolive", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark")), bbox((mw, t + 0.7, 0.7), 0.0), m @ T((pa + pb) / 2 + rng.uniform(-0.2, 0.2) * (pb - pa - mw), yy, hh - 0.15), region)
    for a, b, kind in cuts:
        cx_ = (a + b) / 2
        if kind == "win":
            place("Hamlet", key, bbox((b - a, t, 4.5), 0.0), m @ T(cx_, yy, 0.0), region)
            place("Hamlet", "stone_wall", bbox((b - a + 1.6, t + 0.8, 0.8), 0.0), m @ T(cx_, yy, 4.4), region)  # sill
            top_ = 9.0
        else:
            top_ = 9.6
        held = min(end_h.get(round(a, 3), 0.0), end_h.get(round(b, 3), 0.0))  # the lower of the two walls beside it
        if held >= top_ + 1.2 and hmax * rng.uniform(0.6, 1.0) > top_ + 1.5:  # a lintel resting on both, the wall above
            place("Hamlet", "bark_timber", bbox((b - a + 2.0, t + 0.4, 1.2), 0.0), m @ T(cx_, yy, top_), region)
            above = min(rng.uniform(2.0, hmax - top_ - 1.2), held - top_ - 1.2)
            if above >= 1.0:  # never higher than the walls that hold it (map2-13 float scan: one stood on nothing)
                place("Hamlet", key, bbox((b - a, t, above), 0.0), m @ T(cx_, yy, top_ + 1.2), region)
        elif rng.random() < 0.5:  # the lintel fallen, lying slanted in the gap
            place("Hamlet", "bark_timber", bbox((b - a + 2.0, 1.4, 1.2), 0.0), m @ T(cx_, yy - 1.2, 0.6) @ Ry(0.35), region)


def ruin_house(x, z, yaw, rng, region):
    """A quarryman's house, roofless, at Map 1's house bar: a stone plinth; lime-washed walls broken to stepped
    heights with their doorway and windows (sills, lintels, one shutter hanging); stone quoins at the corners (bands
    at the joins); one gable end still standing; rafters fallen in; slates and rubble on the floor; ivy down a wall;
    sometimes a birch grown up inside."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    w, d = rng.uniform(28.0, 36.0), rng.uniform(21.0, 25.0)
    hmax, t = rng.uniform(16.0, 21.0), 1.8
    roofed = rng.random() < 0.55  # half keep both gables, the ridge beam and a slipped run of slates
    place("Hamlet", "stone_wall", bbox((w + 2.2, d + 2.2, 8.0), 0.6), m @ T(0, 0, -6.6), region)
    door = rng.uniform(-0.2, 0.2) * w
    front_wins = [(c, "win") for c in (-0.32 * w, 0.32 * w) if abs(c - door) > 6.5]
    _wall_run(m, -w / 2, w / 2, -d / 2 + t / 2, t, hmax, rng, [(door, "door")] + front_wins, region)
    _wall_run(m, -w / 2, w / 2, d / 2 - t / 2, t, hmax * 0.8, rng, [(rng.uniform(-0.2, 0.2) * w, "win")], region)
    side = Matrix.Rotation(math.pi / 2, 4, "Z")
    for sx in (-1, 1):
        ms = m @ T(sx * (w / 2 - t / 2), 0, 0) @ side
        _wall_run(ms, -d / 2 + t, d / 2 - t, 0.0, t, hmax if (sx < 0 or roofed) else hmax * 0.7, rng, [(0.0, "win")] if sx > 0 else [], region, intact=sx < 0 or roofed)
    # the gable end still standing on the left wall: a thick triangle over it, a small window under the ridge
    g = bmesh.new()
    rise = d * 0.55
    v = [g.verts.new(p) for p in ((-t / 2, -d / 2, 0), (-t / 2, d / 2, 0), (-t / 2, 0, rise), (t / 2, -d / 2, 0), (t / 2, d / 2, 0), (t / 2, 0, rise))]
    for fc in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        g.faces.new([v[i] for i in fc])
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    for gx in ((-1, 1) if roofed else (-1,)):
        place("Hamlet", "plaster", g.copy(), m @ T(gx * (w / 2 - t / 2), 0, hmax - 0.2), region)
        place("Hamlet", "bark_door", bbox((t + 0.4, 2.6, 2.8), 0.0), m @ T(gx * (w / 2 - t / 2), 0, hmax + rise * 0.35), region)
    if roofed:  # the ridge beam still spans the gables; on one side a run of slates has slipped and sags
        place("Hamlet", "bark_timber", rod(m @ Vector((-w / 2, 0, hmax + rise - 0.6)), m @ Vector((w / 2, 0, hmax + rise - 1.4)), 0.9, 5), region=region)
        pitch = math.atan2(rise, d / 2)
        run_ = math.hypot(d / 2 + 2.4, rise + 2.4 * rise / (d / 2))
        side = rng.choice((-1, 1))
        L = w * rng.uniform(0.5, 0.7)
        xo = rng.uniform(-0.15, 0.15) * w
        r = Matrix.Translation((xo, side * (run_ / 2) * math.cos(pitch), hmax + rise - (run_ / 2) * math.sin(pitch) - 0.4)) @ Matrix.Rotation(-side * pitch, 4, "X") @ Matrix.Rotation(rng.uniform(-0.06, 0.06), 4, "Y") @ Matrix.Translation((0, 0, -0.8))
        place("Hamlet", "stone_slate", bbox((L, run_, 1.6), 0.4), m @ r, region)
    # quoins: stone blocks up every corner, alternating long and short
    for sx in (-1, 1):
        for sy in (-1, 1):
            hq = hmax * (0.9 if sx < 0 else 0.65)
            zq = 0.0
            k = 0
            while zq < hq * 0.85:
                L = 3.6 if k % 2 == 0 else 2.6
                place("Hamlet", "stone_wall", bbox((L, L, 3.0), 0.0), m @ T(sx * (w / 2 - L / 2 + 0.4), sy * (d / 2 - L / 2 + 0.4), zq), region)
                zq += 3.1
                k += 1
    # a shutter hanging by one hinge beside a front window
    if front_wins:
        c = front_wins[0][0]
        place("Hamlet", "paint_faded", bbox((1.6, 0.6, 4.2), 0.0), m @ T(c - 3.2, -d / 2 - 0.4, 3.2) @ Ry(0.5), region)
    # rafters fallen in from the back wall, slates and rubble on the floor
    for k in range(rng.randint(2, 3)):
        xk = rng.uniform(-w / 3, w / 3)
        place("Hamlet", "bark_timber", rod(m @ Vector((xk, d / 2 - 2.0, hmax * 0.7)), m @ Vector((xk + rng.uniform(-3, 3), -d / 4, 0.8)), 0.8, 5), region=region)
    for k in range(rng.randint(3, 5)):
        place("Hamlet", "stone_slate", bbox((rng.uniform(4, 7), rng.uniform(3, 5), 0.7), 0.0), m @ T(rng.uniform(-w / 3, w / 3), rng.uniform(-d / 3, d / 3), 0.3) @ Rx(rng.uniform(-0.3, 0.3)) @ Rz(rng.uniform(0, 3)), region)
    for k in range(rng.randint(2, 3)):
        s3 = (rng.uniform(3, 6), rng.uniform(3, 5), rng.uniform(2, 4))
        pos = m @ T(w / 2 - 5 + rng.uniform(-3, 2), d / 2 - 5 + rng.uniform(-3, 2), 0.0) @ Rz(rng.uniform(0, 6.28))
        place("Hamlet", "stone_wall", chunk(s3, rng, cuts=7, bevel=0.0), pos, region)
        place("Hamlet", rng.choice(("leaf_mossolive", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark")), lump(s3[0] * 0.4, rng, squash=0.35, jitter=0.2, subdiv=1), pos @ T(0, 0, s3[2] * 0.8), region)
    # ivy down one wall: a cluster of flattened masses
    wx = rng.uniform(-w / 3, w / 3)
    for q in range(4):
        lb = lump(rng.uniform(2.6, 3.8), rng, squash=0.9, jitter=0.2, subdiv=1, flat_bottom=0.1)
        place("Hamlet", rng.choice(("leaf_mossdark", "leaf_mossolive")), lb, m @ T(wx + rng.uniform(-3, 3), d / 2 + 0.6, hmax * 0.8 - q * 3.2) @ Matrix.Scale(0.45, 4, Vector((0, 1, 0))), region)
    if rng.random() < 0.3:
        birch(x, z, rng, region, s=rng.uniform(0.7, 0.9), y=y, dead=rng.random() < 0.5)


def broken_keep(x, z, yaw, rng, region):
    """The masons' guild tower, its top fallen: courses in the quarry's strata with quoins at every corner (bands at
    the joins), a window slit per storey toward the arena, a jagged broken crown, a floor beam jutting out, ivy and
    rubble at its foot. The village's one tall shape."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    s, h = 26.0, 0.0
    for k, hh in enumerate((17.0, 16.0, 15.0)):
        key = ("stone_rock", "stone_cut", "stone_rock")[k]
        place("Hamlet", key, bbox((s - k * 1.5, s - k * 1.5, hh), 0.6), m @ T(0, 0, h), region)
        place("Hamlet", "stone_wall", bbox((s - k * 1.5 + 1.2, s - k * 1.5 + 1.2, 1.4), 0.4), m @ T(0, 0, h + hh - 0.7), region)  # string course
        place("Hamlet", "bark_door", bbox((2.4, 1.0, 6.0), 0.2), m @ T(0, -(s - k * 1.5) / 2 - 0.2, h + 5.0), region)  # slit
        h += hh
    sw = s - 4.5
    for (px, py, hh) in ((-1, -1, 13.0), (1, -1, 6.0), (-1, 1, 9.0), (1, 1, 3.0), (0, -1, 4.0)):
        place("Hamlet", "stone_cut", bbox((sw * 0.42, sw * 0.42, hh), 0.5), m @ T(px * sw * 0.29, py * sw * 0.29, h), region)
    place("Hamlet", "bark_timber", bbox((30.0, 2.2, 2.2), 0.3), m @ T(6.0, 4.0, 30.0) @ Rz(0.3), region)
    for k in range(6):
        lb = lump(rng.uniform(3.0, 4.4), rng, squash=0.9, jitter=0.2, subdiv=1, flat_bottom=0.1)
        place("Hamlet", rng.choice(("leaf_mossdark", "leaf_mossolive", "leaf_ivy")), lb, m @ T(s / 2 + 0.4, rng.uniform(-6, 6), 40.0 - k * 6.0) @ Matrix.Scale(0.45, 4, Vector((1, 0, 0))), region)
    for k in range(6):
        s3 = (rng.uniform(4, 8), rng.uniform(4, 7), rng.uniform(3, 5))
        place("Hamlet", "stone_cut", chunk(s3, rng, cuts=9, bevel=0.0), m @ T(rng.uniform(-14, 14), -s / 2 - rng.uniform(3, 8), 0.0) @ Rz(rng.uniform(0, 6.28)), region)


def field_wall(points, rng, region):
    """A dry-stone wall, half fallen, along a line of points (the village's old garden walls)."""
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        n = int(L / 4.2)
        for k in range(n):
            if rng.random() < 0.15:
                continue
            p = a + (b - a) * (k + 0.5) / n
            hgt = rng.uniform(2.0, 4.2)
            mm = Matrix.Translation(W(p.x, p.y, H(p.x, p.y) - 0.3)) @ Rz(math.atan2(-(b.y - a.y), b.x - a.x) + rng.uniform(-0.25, 0.25)) @ Rx(rng.uniform(-0.12, 0.12))
            place("Hamlet", "stone_wall", bbox((4.0, 2.8, hgt), 0.0), mm, region)
            if rng.random() < 0.35:
                place("Hamlet", rng.choice(("leaf_mossolive", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark")), bbox((rng.uniform(2.4, 4.4), 3.2, 0.6), 0.0), mm @ T(0, 0, hgt - 0.1), region)


def ruined_village(name):
    """THE RUINED VILLAGE (one job): houses facing a lane that curves across the island, the broken keep at its
    head, birches grown up between them, old garden walls along the edge."""
    i = ISLES[name]
    reg = grp(name)
    rng = random.Random(911)
    M = at(i["cx"], i["cz"], 0.0, i["yaw"])

    def to_xz(u, v):
        p = M @ Vector((u, v, 0.0))
        return p.x, -p.y

    lane = lambda u: 14.0 * math.sin(u / 45.0)
    taken = []
    for side in (-1, 1):
        u = -i["rx"] * 0.62 + (0 if side < 0 else 17.0)
        while u < i["rx"] * 0.62:
            v = lane(u) + side * 22.0
            x, z = to_xz(u, v)
            front = to_xz(u, lane(u))
            ruin_house(x, z, facing(x, z, *front) + rng.uniform(-0.12, 0.12), rng, reg)
            taken.append((x, z, 18.0))
            u += rng.uniform(32.0, 40.0)
    kx, kz = to_xz(i["rx"] * 0.72, lane(i["rx"] * 0.72))
    broken_keep(kx, kz, facing(kx, kz, 0.0, 0.0), rng, reg)
    taken.append((kx, kz, 24.0))
    trees = 0
    toward = Vector((-i["cx"], -i["cz"])).normalized()  # from the island to the arena
    for k in range(200):
        if trees >= 7:
            break
        u, v = rng.uniform(-i["rx"] * 0.85, i["rx"] * 0.85), rng.uniform(-i["rz"] * 0.85, i["rz"] * 0.85)
        if abs(v - lane(u)) < 7.0:
            continue
        x, z = to_xz(u, v)
        if Vector((x - i["cx"], z - i["cz"])).dot(toward) > -0.1 * i["rz"] and rng.random() < 0.85:
            continue
        if any(math.hypot(x - a, z - b) < r + 6.0 for a, b, r in taken):
            continue
        birch(x, z, rng, reg, s=rng.uniform(1.2, 1.6), dead=rng.random() < 0.4)
        taken.append((x, z, 14.0))
        trees += 1
    for side in (-1, 1):
        pts = [to_xz(u, side * i["rz"] * 0.86 + rng.uniform(-3, 3)) for u in [i["rx"] * (q / 6 - 0.5) * 1.5 for q in range(7)]]
        field_wall([(p[0], p[1]) for p in pts], rng, reg)



# --- map2-6 (2026-11-26): EVERY ISLAND IN THE APPROVED LOOK, EACH ITS OWN; THEN THE ARENA ---------------------------
# The owner approved the more-moss sample ("more moss (this pass) is good, u can make every island now, make sure each
# one isn't just a copy and has its own uniqueness to them. then make the actual arena"). Every island goes through
# old_isle (the approved body) and gets its OWN job and set pieces, so no two read alike; neighbouring islands share
# meshes by sector (Map 1's GROUP: fewer draw calls, every group under 2,048 studs).
PAL.update(
    {
        "leaf_wild": (srgb(88, 140, 72), srgb(132, 180, 98), srgb(52, 96, 58)),
        "leaf_birch": (srgb(150, 184, 84), srgb(192, 214, 120), srgb(98, 134, 62)),
        "leaf_ivy": (srgb(56, 98, 60), srgb(88, 132, 80), srgb(36, 66, 46)),
        "water_lake": (srgb(64, 186, 190), srgb(120, 220, 220), srgb(36, 120, 140)),
        "water_fall": (srgb(170, 228, 232), srgb(220, 246, 248), srgb(120, 186, 200)),
        "water_mist": (srgb(232, 244, 246), srgb(250, 252, 252), srgb(196, 214, 222)),
        "water_stream": (srgb(120, 200, 214), srgb(176, 230, 236), srgb(80, 150, 170)),
    }
)
GROUP = {"Lake": "N", "Derrick": "N", "Hamlet": "N", "Pit": "N", "RaftNE": "N", "CatchLake": "N", "CatchPit": "N",
         "CatchQuarryE": "E", "CatchQuarryW": "W", "CatchCistern": "S",
         "BlocksE": "E", "QuarryE": "E", "Winch": "E", "Masons": "E", "RaftE": "E",
         "BlocksW": "W", "QuarryW": "W", "Camp": "W", "RaftW": "W", "Timber": "S", "Cistern": "S"}


def grp(name):
    return GROUP.get(name, name)


# M3 (2026-12-09) QUARRY_NEXT: `--next` = the owner's distance (big near pieces about 470 studs out at their nearest, the next about
# 580, nothing under 375) and six new islands (quarry_more.py). Every island moves by one step of its centre (quarry_places.py STEP:
# old_isle() takes it, and everything on an island is placed from its matrix); the derrick and the loose blocks, placed in fixed
# numbers, take their own steps. Without `--next` the build is the map as it stands in the place.
NEXT = "--next" in sys.argv
STEP, NEW_FIXED = {}, {}
# M3: the triangles the new islands cost are paid for under the islands: 0.7 of the rock chunks, each about 1.35 times the size (each
# chunk costs the same triangles whatever its size), so the cover is the same and the faceting a little chunkier (the medieval map's)
ROCK_K = 0.7
if NEXT:
    if _d not in sys.path:
        sys.path.insert(0, _d)
    import quarry_places

    STEP, NEW_FIXED = quarry_places.STEP, quarry_places.NEW_FIXED
    assert STEP and NEW_FIXED, "quarry_places.STEP / NEW_FIXED are empty"
    GROUP.update({"Giant": "S", "Aqueduct": "S", "Kilns": "W", "Tree": "N", "Geode": "N", "Pillar": "E"})


def _orient(bm, up=None, toward=None):
    """Turn every face of an open surface the right way: up (normal z > 0) or toward a vertical axis point."""
    bm.normal_update()
    for f in bm.faces:
        if up is not None and f.normal.z < 0:
            f.normal_flip()
        if toward is not None:
            c = f.calc_center_median()
            if (Vector((toward.x - c.x, toward.y - c.y, 0.0))).dot(f.normal) < 0:
                f.normal_flip()
    bm.normal_update()


def moss_cap(element, x, z, y, size, rng, region):
    place(element, rng.choice(("leaf_mossolive", "leaf_mossgold")), lump(size, rng, squash=0.35, jitter=0.2, subdiv=1), Matrix.Translation(W(x, z, y)), region)


def old_isle(name, cx, cz, rx, rz, top, yaw, depth, rng, courses=3, region=None, element="Island", hole=None,
             circle=False, top_surface=True, start_h=None, curtains=(5, 7), rock=0.85, f0=0.985,
             keys=("stone_cut", "stone_rock", "stone_cut", "stone_rock"), top_key="stone_top", moss=True, soil=False):
    """The approved island body (map2-4/5): a weathered stone top with moss patches (optionally an annulus round a
    pit, `hole` = the pit's share of the outline), COURSES of dressed blocks along the outline stepping in, moss and
    ivy curtains, the natural rock below in faceted chunks to a keel, a hidden core. `circle` = the arena (a true
    circle, no island registered). Returns the island's matrix."""
    reg = region if region is not None else grp(name)
    if NEXT and name in STEP:
        cx, cz = cx + STEP[name][0], cz + STEP[name][1]
    if not circle:
        isle(name, cx, cz, rx, rz, top, flat=(cx, cz, max(rx, rz) * 2.2, top))["yaw"] = yaw
    if soil:
        start_h = top - 9.0 if start_h is None else start_h
    M = at(cx, cz, 0.0, yaw)
    shape = (lambda a: 1.0) if circle else (lambda a: q_outline(name, a))
    n = 128 if circle else 56

    def ring(f, h, nn=n, wob=0.0, seed=0):
        return [M @ Vector((math.cos(i / nn * math.tau) * rx * f * shape(i / nn * math.tau), math.sin(i / nn * math.tau) * rz * f * shape(i / nn * math.tau), h + wob * math.sin(i * 1.7 + seed))) for i in range(nn)]

    if top_surface:
        bm = bmesh.new()
        fr = (0.25, 0.5, 0.75, 0.92, 1.0) if not hole else tuple(hole + (1.0 - hole) * t for t in (0.0, 0.4, 0.75, 1.0))
        rings = [[bm.verts.new(c) for c in ring(f, top + 0.8 * (1 - f), wob=0.0 if (hole and k == 0) else 0.5, seed=k)] for k, f in enumerate(fr)]
        if not hole:
            centre = bm.verts.new(M @ Vector((0, 0, top + 0.8)))
            for i in range(n):
                bm.faces.new((centre, rings[0][i], rings[0][(i + 1) % n]))
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((r0[i], r1[i], r1[j]))
                bm.faces.new((r0[i], r1[j], r0[j]))
        lip = [bm.verts.new(c) for c in ring(1.012, top - 2.6, wob=1.2, seed=3)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[-1][i], lip[i], lip[j], rings[-1][j]))
        _orient(bm, up=True)
        place(element, top_key, bm, Matrix(), reg)
        if moss:
            moss_patches(M, name, rx, rz, top, rng, reg, hole=hole)
        if soil:  # Map 1's islands: a band of soil under the turf's lip
            sb = bmesh.new()
            up_ = [sb.verts.new(c) for c in ring(1.012, top - 2.6, wob=1.2, seed=3)]
            lo_ = [sb.verts.new(c) for c in ring(0.985, top - 9.0, wob=2.0, seed=5)]
            for i in range(n):
                j = (i + 1) % n
                sb.faces.new((up_[i], lo_[i], lo_[j], up_[j]))
            bmesh.ops.recalc_face_normals(sb, faces=sb.faces[:])
            place(element, "soil", sb, Matrix(), reg)
    # the courses
    h = top - 1.8 if start_h is None else start_h
    f = f0
    c0 = M.translation
    for k in range(courses):
        ch = rng.uniform(11.0, 14.0)
        depth_b = 9.0
        fc = f - depth_b / (2 * min(rx, rz))
        nn = 400
        pts = [M @ Vector((math.cos(i / nn * math.tau) * rx * fc * shape(i / nn * math.tau), math.sin(i / nn * math.tau) * rz * fc * shape(i / nn * math.tau), 0.0)) for i in range(nn + 1)]
        run_ = [0.0]
        for a, b in zip(pts, pts[1:]):
            run_.append(run_[-1] + (b - a).length)
        total, s, idx = run_[-1], rng.uniform(0, 6.0), 0
        while s < total - 4.0:
            L = min(rng.uniform(16.0, 26.0), total - s)
            while idx < len(run_) - 2 and run_[idx + 1] < s + L / 2:
                idx += 1
            p = pts[idx]
            tng = (pts[idx + 1] - pts[idx]).normalized()
            if not (rng.random() < 0.05 and k > 0):
                slip = rng.random() < (0.04 if circle else 0.1)
                out = Vector((tng.y, -tng.x, 0.0))
                off = out * (rng.uniform(0.8, 2.2) if slip else rng.uniform(-0.3, 0.3) * (0.3 if circle else 1.0))
                sink = rng.uniform(1.0, 3.5) if slip else rng.uniform(0.0, 0.5)
                mm = Matrix.Translation(Vector((p.x, p.y, h - ch - sink)) + off) @ Rz(math.atan2(tng.y, tng.x)) @ Rx(rng.uniform(-0.03, 0.03) + (0.06 if slip else 0.0))
                place(element, keys[k % len(keys)], bbox((L - 0.9, depth_b, ch), 0.7 if k == 0 else 0.0), mm, reg)
            s += L
        h -= ch
        f -= rng.uniform(0.05, 0.08)
    # moss and ivy curtains in clusters down the courses
    nn = 360
    edge = [M @ Vector((math.cos(i / nn * math.tau) * rx * shape(i / nn * math.tau), math.sin(i / nn * math.tau) * rz * shape(i / nn * math.tau), 0.0)) for i in range(nn)]
    for c in range(rng.randint(*curtains)):
        i0 = rng.randrange(nn)
        curtain = rng.choice(("leaf_ivy", "leaf_mossolive", "leaf_mossdark", "leaf_mossolive"))
        for q in range(rng.randint(2, 4)):
            p = edge[(i0 + q * 3) % nn]
            out = Vector((p.x - c0.x, p.y - c0.y, 0.0)).normalized()
            hang = rng.uniform(14.0, 34.0)
            ytop = (top if start_h is None else start_h) - 3.0
            lb = lump(rng.uniform(4.6, 6.4), rng, squash=1.0, jitter=0.22, subdiv=1, flat_bottom=0.0)
            place(element, curtain, lb, Matrix.Translation(Vector((p.x, p.y, ytop - hang * 0.45)) + out * 0.8) @ Matrix.Scale(hang / 11.0, 4, Vector((0, 0, 1))) @ Matrix.Scale(0.55, 4, out), reg)
    # the natural rock under the courses
    size = min(rx, rz)
    base_h = h
    for frac, drop, sz, rkey in ((0.86, 0.05, 0.28, "stone_rock"), (0.66, 0.3, 0.34, "stone_rock"), (0.42, 0.6, 0.4, "stone_deep")):
        per = math.pi * (rx + rz) * frac
        cnt = max(5, int(per / (size * sz * 0.85) * rock * (ROCK_K if NEXT else 1.0)))
        for k in range(cnt):
            a = (k + rng.uniform(-0.3, 0.3)) / cnt * math.tau
            ok = shape(a) * frac
            big = rng.uniform(0.6, 1.4) * ((1.0 / ROCK_K) ** 0.85 if NEXT else 1.0)  # ROCK_K: fewer chunks, each bigger, the same cover
            s3 = (size * sz * big * 1.3, size * sz * big * 1.15, size * sz * big * 1.4)
            cb = chunk(s3, rng, cuts=rng.randint(8, 11), bevel=0.0)
            foot = base_h - depth * drop - s3[2] * 0.6 + rng.uniform(-0.1, 0.1) * depth
            place(element, rkey, cb, M @ T(math.cos(a) * rx * ok, math.sin(a) * rz * ok, foot) @ Rz(rng.uniform(0, 6.28)) @ Ry(rng.uniform(-0.2, 0.2)), reg)
    for f2, d2 in ((0.55, 0.62), (0.3, 0.92)):
        cb = chunk((rx * f2 * 1.6, rz * f2 * 1.6, depth * 0.55), rng, cuts=13, bevel=0.0)
        place(element, "stone_deep", cb, M @ T(0, 0, base_h - depth * d2) @ Rz(rng.uniform(0, 6.28)), reg)
    core = bmesh.new()
    loops = [[core.verts.new(v) for v in ring(fr_, hh, nn=24)] for fr_, hh in ((0.9, (top if start_h is None else start_h) - 3.0), (0.7, base_h - depth * 0.3), (0.35, base_h - depth * 0.8))]
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    for l0, l1 in zip(loops, loops[1:]):
        for i in range(24):
            j = (i + 1) % 24
            core.faces.new((l0[i], l1[i], l1[j], l0[j]))
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    place(element, "stone_deep", core, Matrix(), reg)
    return M


def to_xz(M, u, v):
    p = M @ Vector((u, v, 0.0))
    return p.x, -p.y


def arena_dir(M, name):
    """The island-local angle (in its own squircle frame) that faces the arena's centre."""
    loc = M.inverted() @ Vector((0.0, 0.0, 0.0))
    i = ISLES[name]
    return math.atan2(loc.y / i["rz"], loc.x / i["rx"])


def fall_data(kind, lip, out, length, width, stream=None, island=None):
    """One waterfall for the moving water (Blender preview quarry_falls.py; the game's Beams and mist): its lip
    (Blender point), outward direction, drop length, width, and the stream over the rim (two Blender points) if any."""
    o = Vector((out.x, out.y, 0.0)).normalized()
    DATA.setdefault("falls", []).append({"kind": kind, "island": island, "top": to_arena(lip), "out": [round(o.x, 4), round(-o.y, 4)],
                                         "length": round(float(length), 1), "width": round(float(width), 1),
                                         "stream": [to_arena(stream[0]), to_arena(stream[1])] if stream else None})


def falls(name, M, rx, rz, top, angles, rng, reg, inner=None):
    """Waterfalls off the rim at local angles: a stream across the rim (a mesh), then the drop, which is NOT a mesh:
    DATA["falls"] (lip, outward direction, length, width, the stream) for the moving water the Blender preview
    (quarry_falls.py) and the game draw (owner 2026-11-26: "make waterfall better, make it have actual animations")."""
    c0 = M.translation
    for a in angles:
        q = q_outline(name, a)
        outer = M @ Vector((math.cos(a) * rx * q, math.sin(a) * rz * q, top + 0.4))
        out = Vector((outer.x - c0.x, outer.y - c0.y, 0.0)).normalized()
        if inner is not None:
            start = M @ Vector((math.cos(a) * rx * q * inner, math.sin(a) * rz * q * inner, top + 0.4))
            L = (outer - start).length
            place("Water", "water_stream", bbox((7.0, L + 2.0, 0.5), 0.0), Matrix.Translation((start + outer) / 2 - Vector((0, 0, 0.2))) @ Rz(math.atan2(out.y, out.x) - math.pi / 2) @ T(0, -(L + 2.0) / 2, 0), reg)
        length, width = 150.0 + rng.uniform(-20, 30), rng.uniform(9.0, 12.0)
        lump(width * 0.9, rng, squash=0.7, jitter=0.2, subdiv=1).free()  # keeps the island's random draws as before
        fall_data("edge", outer, out, length, width, [start, outer] if inner is not None else None, island=name)


def pit_lake(name, cx, cz, rx, rz, top, yaw, depth, rng, hole=0.6, steps=3, nfalls=2, courses=2,
             walls_key="stone_cut", ledge_key="leaf_mossolive", water_key="water_lake", **kw):
    """A flooded quarry pit: the island's top an annulus round a stepped pit, the steps under turquoise water that
    stands to just under the rim and overflows toward the arena as waterfalls."""
    M = old_isle(name, cx, cz, rx, rz, top, yaw, depth, rng, courses=courses, hole=hole, **kw)
    reg = grp(name)
    nn = 48
    sh = lambda a: q_outline(name, a)
    ring = lambda f, hh: [M @ Vector((math.cos(i / nn * math.tau) * rx * f * sh(i / nn * math.tau), math.sin(i / nn * math.tau) * rz * f * sh(i / nn * math.tau), hh)) for i in range(nn)]
    fs = [hole - k * 0.09 for k in range(steps + 1)]
    hs = [top + 0.8 * (1 - hole) - k * 9.0 for k in range(steps + 1)]
    walls, ledges = bmesh.new(), bmesh.new()
    for k in range(steps):
        up = [walls.verts.new(p) for p in ring(fs[k], hs[k])]
        lo = [walls.verts.new(p) for p in ring(fs[k], hs[k + 1])]
        for i in range(nn):
            j = (i + 1) % nn
            walls.faces.new((up[i], up[j], lo[j], lo[i]))
        o = [ledges.verts.new(p) for p in ring(fs[k], hs[k + 1])]
        inn = [ledges.verts.new(p) for p in ring(fs[k + 1], hs[k + 1])]
        for i in range(nn):
            j = (i + 1) % nn
            ledges.faces.new((o[i], o[j], inn[j], inn[i]))
    bottom = [ledges.verts.new(p) for p in ring(fs[-1], hs[-1])]
    ledges.faces.new(bottom)
    _orient(walls, toward=M.translation)
    _orient(ledges, up=True)
    place("Island", walls_key, walls, Matrix(), reg)
    place("Island", ledge_key, ledges, Matrix(), reg)
    water = bmesh.new()
    water.faces.new([water.verts.new(p) for p in ring(hole + 0.004, hs[0] - 2.2)])
    _orient(water, up=True)
    place("Water", water_key, water, Matrix(), reg)
    a0 = arena_dir(M, name)
    spread = 0.32 if nfalls > 1 else 0.0
    falls(name, M, rx, rz, top, [a0 + spread * (k - (nfalls - 1) / 2) for k in range(nfalls)], rng, reg, inner=hole)
    return M


def boat(x, z, y, yaw, rng, region):
    """An abandoned rowing boat half full of water: a tapered hull, thwarts, an oar adrift."""
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw) @ Ry(rng.uniform(-0.08, 0.08))
    place("Water", "bark_timber", bbox((18.0, 7.0, 3.4), 0.6, (1.15, 1.2)), m @ T(0, 0, -1.2), region)
    place("Water", "water_lake", bbox((15.0, 4.6, 0.4), 0.0), m @ T(0, 0, 1.0), region)
    for tx in (-4.0, 3.0):
        place("Water", "bark_plank", bbox((1.2, 6.4, 0.6), 0.0), m @ T(tx, 0, 1.9), region)
    place("Water", "bark_plank", rod(m @ Vector((10.0, 5.0, 0.6)), m @ Vector((20.0, 9.0, 0.4)), 0.4, 4), region=region)


def stump_crane(x, z, y, yaw, region):
    """A sunken crane's jib sticking out of the lake, a pulley wheel on its head."""
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place("Water", "bark_crane", rod(m @ Vector((0, 0, -10.0)), m @ Vector((0, 22.0, 34.0)), 1.6, 6), region=region)
    place("Water", "bark_plank", hoop(3.4, 0.7, sides=5, n=14), m @ T(0, 22.0, 34.0) @ Rz(math.pi / 2), region)
    place("Water", "cloth_rope", rod(m @ Vector((0, 22.0, 31.0)), m @ Vector((0, 23.0, 2.0)), 0.3, 4), region=region)


def tumble(x, z, rng, region, y=None, n=None):
    """A stack of cut blocks fallen over, moss on top."""
    y = H(x, z) if y is None else y
    for k in range(n or rng.randint(3, 5)):
        s = rng.uniform(9.0, 13.0)
        mm = Matrix.Translation(W(x + rng.uniform(-9, 9), z + rng.uniform(-9, 9), y + rng.uniform(-1.0, 2.0))) @ Rz(rng.uniform(0, 6.28)) @ Rx(rng.uniform(-0.3, 0.3)) @ Ry(rng.uniform(-0.3, 0.3))
        place("Yard", rng.choice(("stone_rock", "stone_cut", "stone_wall")), bbox((s, s * 0.9, s * 0.75), 0.5), mm, region)
        if rng.random() < 0.5:
            place("Yard", rng.choice(("leaf_mossolive", "leaf_mossgold")), lump(s * 0.35, rng, squash=0.35, jitter=0.2, subdiv=1), mm @ T(0, 0, s * 0.75), region)


def domino_row(x, z, yaw, n, rng, region):
    """A row of cut blocks left standing on end that toppled into each other like dominoes."""
    m = at(x, z, H(x, z), yaw)
    for k in range(n):
        lean = min(1.2, 0.18 * (n - k)) if k < n - 1 else 0.0
        mm = m @ T(k * 9.0, 0, 0) @ Ry(lean)
        place("Yard", rng.choice(("stone_cut", "stone_rock")), bbox((4.0, 10.0, 16.0), 0.5), mm, region)
        if rng.random() < 0.45:
            place("Yard", "leaf_mossolive", bbox((3.0, 8.0, 0.6), 0.0), mm @ T(0, 0, 16.0), region)


def fallen_crane(x, z, yaw, rng, region):
    """A small yard crane fallen on its side: mast and jib lying across the stone, its wheel flat beside."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place("Yard", "bark_crane", rod(m @ Vector((0, 0, 2.5)), m @ Vector((56.0, 4.0, 2.5)), 2.4, 6), region=region)
    place("Yard", "bark_crane", rod(m @ Vector((50.0, 4.0, 2.5)), m @ Vector((62.0, -36.0, 1.8)), 1.5, 6), region=region)
    place("Yard", "bark_plank", hoop(12.0, 1.1, sides=5, n=20), m @ T(20.0, -18.0, 0.6) @ Rx(math.pi / 2), region)
    place("Yard", "cloth_rope", rod(m @ Vector((62.0, -36.0, 1.8)), m @ Vector((70.0, -42.0, 0.6)), 0.4, 4), region=region)


def tier(name, M, rx, rz, f, h0, h1, rng, reg):
    """One step of the steps garden: a raised squircle of dressed blocks with its own stone top and moss."""
    sh = lambda a: q_outline(name, a)
    nn = 260
    pts = [M @ Vector((math.cos(i / nn * math.tau) * rx * f * sh(i / nn * math.tau), math.sin(i / nn * math.tau) * rz * f * sh(i / nn * math.tau), 0.0)) for i in range(nn + 1)]
    run_ = [0.0]
    for a, b in zip(pts, pts[1:]):
        run_.append(run_[-1] + (b - a).length)
    s, idx = rng.uniform(0, 5), 0
    while s < run_[-1] - 4:
        L = min(rng.uniform(12.0, 20.0), run_[-1] - s)
        while idx < len(run_) - 2 and run_[idx + 1] < s + L / 2:
            idx += 1
        p, tng = pts[idx], (pts[idx + 1] - pts[idx]).normalized()
        place("Island", rng.choice(("stone_cut", "stone_rock")), bbox((L - 0.8, 8.0, h1 - h0 + 0.4), 0.6), Matrix.Translation(Vector((p.x, p.y, h0 - 0.4))) @ Rz(math.atan2(tng.y, tng.x)), reg)
        s += L
    g = bmesh.new()
    rim = [g.verts.new(M @ Vector((math.cos(i / 40 * math.tau) * rx * (f - 4.0 / min(rx, rz)) * sh(i / 40 * math.tau), math.sin(i / 40 * math.tau) * rz * (f - 4.0 / min(rx, rz)) * sh(i / 40 * math.tau), h1))) for i in range(40)]
    g.faces.new(rim)
    _orient(g, up=True)
    place("Island", "stone_top", g, Matrix(), reg)
    for k in range(int(10 * f)):
        a = rng.uniform(0, math.tau)
        ff = rng.uniform(0.2, 0.9) * f
        x, z = to_xz(M, math.cos(a) * rx * ff * sh(a), math.sin(a) * rz * ff * sh(a))
        place("Island", rng.choice(("leaf_mossolive", "leaf_mossgold", "leaf_mossolive")), bbox((rng.uniform(8, 18), rng.uniform(6, 14), 0.6), 0.0), Matrix.Translation(W(x, z, h1 - 0.1)) @ Rz(rng.uniform(0, 3)), reg)


def cistern_drum(x, z, rng, region):
    """The old cistern: a great roofless drum of dressed stone in two bands, buttresses round it, water inside to the
    brim, a stair climbing its side, and a crack in the drum where water spills down (the island's falls take it on)."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y))
    R, h1, h2 = 28.0, 16.0, 30.0
    g = bmesh.new()
    nn = 28

    def rr(r, hh):
        return [g.verts.new((math.cos(i / nn * math.tau) * r, math.sin(i / nn * math.tau) * r, hh)) for i in range(nn)]
    for (ra, rb, za, zb) in ((R, R, 0.0, h2), (R - 4.0, R - 4.0, h2, 2.0)):
        a, b = rr(ra, za), rr(rb, zb)
        for i in range(nn):
            j = (i + 1) % nn
            g.faces.new((a[i], a[j], b[j], b[i]))
    a, b = rr(R, h2), rr(R - 4.0, h2)
    for i in range(nn):
        j = (i + 1) % nn
        g.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    place("Cistern", "stone_cut", g, m, region)
    place("Cistern", "stone_rock", ring_prism([(R + 1.2, h1 - 1.0), (R + 1.2, h1 + 1.0)], nn), m, region)  # a string course
    for k in range(8):  # buttresses
        a = k / 8 * math.tau + 0.2
        place("Cistern", "stone_wall", bbox((6.0, 7.0, h2 * rng.uniform(0.55, 0.85)), 0.5, (0.6, 0.8)), m @ Rz(a) @ T(R + 2.5, 0, 0), region)
    wt = bmesh.new()
    wt.faces.new([wt.verts.new((math.cos(i / nn * math.tau) * (R - 4.2), math.sin(i / nn * math.tau) * (R - 4.2), h2 - 1.2)) for i in range(nn)])
    _orient(wt, up=True)
    place("Water", "water_lake", wt, m, region)
    for k in range(16):  # the stair round its side
        a = 0.9 + k * 0.16
        place("Cistern", "stone_wall", bbox((7.0, 4.0, 1.8), 0.0), m @ Rz(a) @ T(R + 3.6, 0, k * 1.85) @ Rz(math.pi / 2), region)
    crack = m @ Vector((math.cos(-0.6) * R, math.sin(-0.6) * R, h2 - 2.0))
    fall_data("crack", crack, Vector((math.cos(-0.6), math.sin(-0.6), 0.0)), h2 - 1.0, 5.0)
    for k in range(5):
        lb = lump(rng.uniform(3.5, 5.0), rng, squash=0.9, jitter=0.2, subdiv=1, flat_bottom=0.1)
        place("Cistern", rng.choice(("leaf_mossdark", "leaf_mossolive")), lb, m @ Rz(rng.uniform(0, 6.28)) @ T(R + 0.6, 0, h2 - 3.0 - k * 4.0) @ Matrix.Scale(0.45, 4, Vector((1, 0, 0))), region)


def column(x, z, h, rng, region, broken=False, cap_tree=False, fixed=False):
    """A column of drums the quarrymen cut and never shipped: drums of alternating stone, a square capital,
    moss on top; broken ones end in a jagged drum."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(rng.uniform(0, 1.0))
    place("Pillars", "stone_cut", bbox((14.0, 14.0, 3.0), 0.5), m, region)
    zz, k = 3.0, 0
    while zz < h - 4.0:
        dh = 8.0 if fixed else rng.uniform(7.0, 10.0)
        place("Pillars", ("stone_rock", "stone_cut")[k % 2], ring_prism([(5.4, 0.0), (5.4, dh)], 10), m @ T(0, 0, zz) @ Rz(rng.uniform(0, 1)), region)
        zz += dh
        k += 1
    if broken:
        place("Pillars", "stone_rock", chunk((10.0, 9.0, 5.0), rng, cuts=9, bevel=0.0), m @ T(0, 0, zz), region)
        zz += 3.0
    else:
        place("Pillars", "stone_cut", bbox((13.0, 13.0, 3.4), 0.5, (1.1, 1.1)), m @ T(0, 0, zz), region)
        zz += 3.4
    place("Pillars", rng.choice(("leaf_mossolive", "leaf_mossgold")), lump(5.0, rng, squash=0.35, jitter=0.2, subdiv=1), m @ T(0, 0, zz), region)
    if cap_tree:
        birch(x, z, rng, region, s=1.0, y=y + zz)
    return y + zz


def treadwheel(x, z, yaw, rng, region):
    """The broken winch: a giant treadwheel fallen against its A-frame, the jib down, rope spools, a dropped block."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    for sx in (-1, 1):
        place("Winch", "bark_crane", rod(m @ Vector((sx * 30.0, -12.0, 0.0)), m @ Vector((sx * 6.0, 0.0, 58.0)), 2.6, 6), region=region)
        place("Winch", "bark_crane", rod(m @ Vector((sx * 30.0, 12.0, 0.0)), m @ Vector((sx * 6.0, 0.0, 58.0)), 2.6, 6), region=region)
    place("Winch", "bark_crane", bbox((16.0, 4.0, 4.0), 0.4), m @ T(0, 0, 56.0), region)
    wm = m @ T(8.0, -18.0, 26.0) @ Rz(0.15) @ Ry(0.35)
    place("Winch", "bark_plank", hoop(28.0, 2.6, sides=6, n=30), wm, region)
    place("Winch", "bark_plank", hoop(28.0, 2.6, sides=6, n=30), wm @ T(0, 9.0, 0), region)
    for k in range(8):
        a = k / 8 * math.pi
        place("Winch", "bark_crane", rod(wm @ Vector((math.cos(a) * 27, 4.5, math.sin(a) * 27)), wm @ Vector((-math.cos(a) * 27, 4.5, -math.sin(a) * 27)), 1.1, 4), region=region)
    place("Winch", "bark_crane", rod(m @ Vector((-10.0, 30.0, 1.5)), m @ Vector((-86.0, 64.0, 1.0)), 2.2, 6), region=region)  # the jib, down
    for k in range(3):
        place("Winch", "cloth_rope", ring_prism([(4.0, 0.0), (4.0, 6.0)], 10), m @ T(26.0 + k * 9.0, 22.0, 0.0) @ Ry(math.pi / 2 if k == 1 else 0.0), region)
    place("Winch", "stone_cut", bbox((20.0, 16.0, 14.0), 0.7), m @ T(-40.0, 36.0, -2.0) @ Rz(0.4) @ Rx(0.12), region)
    place("Winch", "leaf_mossolive", lump(7.0, rng, squash=0.35, jitter=0.2, subdiv=1), m @ T(-40.0, 36.0, 12.0), region)


def stone_head(x, z, yaw, rng, region):
    """An unfinished giant carving the masons left lying on its side: a blocky head, brow, nose and chin roughed out,
    the back still raw block. One of a kind on this map."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw) @ Rx(math.pi / 2 - 0.15)
    place("Masons", "stone_cut", bbox((26.0, 22.0, 30.0), 1.2, (0.86, 0.9)), m @ T(0, -12.0, 0), region)
    place("Masons", "stone_rock", bbox((24.0, 6.0, 30.0), 0.6), m @ T(0, 10.0, -2.0), region)  # the raw back
    place("Masons", "stone_cut", bbox((24.0, 5.0, 4.0), 0.6), m @ T(0, -24.0, 18.0), region)  # brow
    place("Masons", "stone_cut", bbox((6.0, 7.0, 10.0), 0.6, (0.7, 0.8)), m @ T(0, -26.0, 8.0), region)  # nose
    place("Masons", "stone_cut", bbox((14.0, 5.0, 5.0), 0.6), m @ T(0, -24.0, 0.0), region)  # chin
    for sx in (-1, 1):
        place("Masons", "bark_door", bbox((5.0, 1.0, 2.4), 0.0), m @ T(sx * 6.0, -26.4, 14.0), region)  # eye hollows
    place("Masons", "leaf_mossolive", lump(9.0, rng, squash=0.4, jitter=0.2, subdiv=1), m @ T(0, 4.0, 30.0), region)


def workshop(x, z, yaw, rng, region):
    """A long masons' workshop, roofless: thick stone walls with openings (Map 1's house bar, in stone), a bench
    inside with half-cut blocks, moss along the wall tops."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    w, d, hmax, t = rng.uniform(46.0, 58.0), rng.uniform(24.0, 28.0), rng.uniform(14.0, 18.0), 2.6
    place("Masons", "stone_wall", bbox((w + 2.4, d + 2.4, 7.0), 0.6), m @ T(0, 0, -5.6), region)
    _wall_run(m, -w / 2, w / 2, -d / 2 + t / 2, t, hmax, rng, [(-w * 0.25, "door"), (w * 0.12, "win"), (w * 0.34, "win")], region, key="stone_wall")
    _wall_run(m, -w / 2, w / 2, d / 2 - t / 2, t, hmax * 0.85, rng, [(-w * 0.1, "win"), (w * 0.25, "win")], region, key="stone_wall")
    side = Matrix.Rotation(math.pi / 2, 4, "Z")
    for sx in (-1, 1):
        _wall_run(m @ T(sx * (w / 2 - t / 2), 0, 0) @ side, -d / 2 + t, d / 2 - t, 0.0, t, hmax * rng.uniform(0.6, 1.0), rng, [], region, key="stone_wall")
    for k in range(3):
        bx = -w / 3 + k * w / 3
        place("Masons", "bark_timber", bbox((10.0, 5.0, 5.0), 0.3), m @ T(bx, 4.0, 0.0), region)
        place("Masons", rng.choice(("stone_cut", "stone_rock")), chunk((8.0, 5.0, 5.0), rng, cuts=8, bevel=0.0), m @ T(bx, 4.0, 5.0), region)


def scaffold_wreck(x, z, yaw, rng, region):
    """A timber scaffold tower collapsed in a tangle: posts leaning every way, a deck slid down, planks spilled."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    for k in range(7):
        a = rng.uniform(0, math.tau)
        p0 = Vector((math.cos(a) * rng.uniform(2, 8), math.sin(a) * rng.uniform(2, 8), 0.0))
        p1 = p0 + Vector((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(18, 34)))
        place("Timber", "bark_crane", rod(m @ p0, m @ p1, 1.1, 5), region=region)
    place("Timber", "bark_plank", bbox((20.0, 12.0, 1.2), 0.0), m @ T(4.0, 2.0, 14.0) @ Ry(0.5) @ Rz(0.3), region)
    for k in range(6):
        place("Timber", "bark_plank", bbox((14.0, 2.4, 0.8), 0.0), m @ T(rng.uniform(-14, 14), rng.uniform(-14, 14), 0.5 + k * 0.4) @ Rz(rng.uniform(0, 3.1)), region)


def logs(x, z, yaw, rng, region):
    m = at(x, z, H(x, z), yaw)
    for layer in range(3):
        for k in range(4 - layer):
            y0 = (k - (3 - layer) / 2) * 3.0
            place("Timber", "bark_crane" if (k + layer) % 2 else "bark_timber", rod(m @ Vector((-12.0, y0, 1.5 + layer * 2.7)), m @ Vector((12.0, y0 + rng.uniform(-1, 1), 1.5 + layer * 2.7)), 1.45, 6), region=region)
    place("Timber", rng.choice(("leaf_mossolive", "leaf_mossgold")), bbox((18.0, 8.0, 0.8), 0.0), m @ T(0, 0, 8.6), region)


def lookout(x, z, yaw, rng, region):
    """The overseer's lookout: a tall timber tower on a stone foot, one leg gone so it leans, a half-fallen platform,
    a rag of a flag; the high island's one tall shape."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place("Ledge", "stone_cut", bbox((26.0, 26.0, 8.0), 0.7), m, region)
    lean = Ry(0.12)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
        place("Ledge", "bark_crane", rod(m @ Vector((sx * 10.0, sy * 10.0, 8.0)), m @ lean @ Vector((sx * 6.0, sy * 6.0, 78.0)), 1.6, 6), region=region)
    place("Ledge", "bark_crane", rod(m @ Vector((10.0, 10.0, 8.0)), m @ Vector((14.0, 4.0, 40.0)), 1.6, 6), region=region)  # the broken leg
    for hh in (30.0, 55.0):
        for a, b in (((-6, -6), (6, -6)), ((-6, -6), (-6, 6))):
            place("Ledge", "bark_plank", rod(m @ lean @ Vector((a[0], a[1], hh)), m @ lean @ Vector((b[0], b[1], hh)), 0.7, 4), region=region)
    place("Ledge", "bark_plank", bbox((18.0, 18.0, 1.4), 0.0), m @ lean @ T(0, 0, 78.0) @ Ry(0.25), region)
    place("Ledge", "cloth_canvas", bbox((0.4, 10.0, 6.0), 0.0), m @ lean @ T(-6.0, -6.0, 88.0), region)
    place("Ledge", "bark_crane", rod(m @ lean @ Vector((-6.0, -6.0, 78.0)), m @ lean @ Vector((-6.0, -6.0, 96.0)), 0.6, 4), region=region)


def cairn(x, z, rng, region):
    y = H(x, z)
    zz = 0.0
    for k in range(6):
        s = 12.0 - k * 1.6
        place("Yard", rng.choice(("stone_cut", "stone_rock", "stone_wall")), chunk((s, s * 0.9, s * 0.55), rng, cuts=8, bevel=0.0), Matrix.Translation(W(x, z, y + zz)) @ Rz(rng.uniform(0, 6.28)), region)
        zz += s * 0.5
    moss_cap("Yard", x, z, y + zz, 3.0, rng, region)


def stone_hand(x, z, yaw, rng, region):
    """A giant carved hand broken off a statue, palm up, fingers roughed out (the masons' leftovers)."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Rz(yaw)
    place("Yard", "stone_cut", bbox((16.0, 14.0, 6.0), 0.8), m, region)
    for k in range(4):
        place("Yard", "stone_cut", bbox((3.4, 11.0, 3.6), 0.5), m @ T(-5.4 + k * 3.6, 11.0, 1.0) @ Rx(0.25 + 0.1 * k), region)
    place("Yard", "stone_cut", bbox((4.0, 9.0, 4.0), 0.5), m @ T(9.0, 2.0, 1.0) @ Rz(-0.8), region)
    moss_cap("Yard", x, z, y + 6.0, 4.0, rng, region)


def chain_tree(x, z, rng, region):
    """A dead tree with an old chain hanging from a stout branch (the branch is its own, so the chain always hangs
    from wood: it floated beside the tree before, map2-13)."""
    birch(x, z, rng, region, s=1.6, dead=True)
    y = H(x, z)
    place("Yard", "bark_birch", rod(W(x, z, y + 22.0), W(x + 7.5, z, y + 25.5), 0.9, 5), region=region)
    for k in range(8):
        place("Yard", "bark_door", hoop(1.0, 0.25, sides=4, n=8), Matrix.Translation(W(x + 7.0, z, y + 24.2 - k * 1.8)) @ Rz(k * math.pi / 2), region)
    place("Yard", "bark_door", bbox((1.4, 0.5, 2.2), 0.0), Matrix.Translation(W(x + 7.0, z, y + 24.2 - 8 * 1.8 - 1.0)), region)  # the hook


# --- map2-9 (2026-11-26): CATCH ISLANDS (owner: "i don't like how the waterfall is just disappearing in thin air, for
# both maps, make an island capturing the waterfall"). Under every island whose falls pour off an edge, a lower
# island holds a flooded basin the falls plunge into: sized to take all of that island's falls as they fan out, set
# out from the lip so it clears the island's rock, its water `drop` studs under the lip. Each fall then records
# "catch" (the pool's height) and the moving water runs all the way down into it (quarry_falls.py: splash, mist,
# ripples), so nothing ends in thin air.
FALL_ARC = lambda w: 7.0 + w * 0.5 + 0.6  # where an edge fall meets its pool, out from the lip (quarry_falls.py)


def catch_for(name, drop, seed, rz=70.0, hole=0.6, **kw):
    fs = [f for f in DATA.get("falls", []) if f.get("island") == name and f["kind"] == "edge"]
    if not fs:
        return None
    lips = [Vector((f["top"][0], -f["top"][2], f["top"][1])) for f in fs]
    outs = [Vector((f["out"][0], -f["out"][1], 0.0)).normalized() for f in fs]
    impacts = [lp + o * FALL_ARC(f["width"]) for lp, o, f in zip(lips, outs, fs)]
    o_m = sum(outs, Vector()).normalized()
    side = Vector((-o_m.y, o_m.x, 0.0))
    mid = sum(impacts, Vector()) / len(impacts)
    spread = max(abs((q - mid).dot(side)) for q in impacts)
    fan = max(f["width"] for f in fs) * 1.6 * 2.4 / 2  # half the widest fall's width where it lands
    rx = max(rz, (spread + fan + 6.0) / hole)
    pool = min(lp.z for lp in lips) - drop
    top = pool - 0.8 * (1 - hole) + 2.2
    centre = mid + o_m * min(22.0, rz * hole * 0.5)
    yaw = math.atan2(side.y, side.x)
    cname = f"Catch{name}"
    courses = kw.pop("courses", 2)
    M = pit_lake(cname, centre.x, -centre.y, rx, rz, top, yaw, max(70.0, rz * 1.3), random.Random(seed), hole=hole, steps=2, nfalls=0, courses=courses, **kw)
    for f in fs:
        f["catch"] = round(pool, 2)
    return M




def island_set():
    """Every island, each with its own job and set pieces."""
    R = lambda s: random.Random(s)
    # N: THE FLOODED PIT, the hero lake: a boat adrift, a sunken crane, dead birches on the rim
    M = pit_lake("Lake", -150.0, -1250.0, 230.0, 150.0, 120.0, 0.05, 190.0, R(101), hole=0.62, steps=3, nfalls=3, courses=3)
    rng = R(102)
    wy = 120.0 + 0.8 * (1 - 0.62) - 2.2
    bx, bz = to_xz(M, 40.0, 30.0)
    boat(bx, bz, wy, 0.7, rng, "N")
    sx_, sz_ = to_xz(M, -70.0, -20.0)
    stump_crane(sx_, sz_, wy, -0.4, "N")
    for k in range(9):
        a = rng.uniform(0, math.tau)
        x, z = to_xz(M, math.cos(a) * 230 * 0.81 * q_outline("Lake", a), math.sin(a) * 150 * 0.81 * q_outline("Lake", a))
        if abs(((a - arena_dir(M, "Lake") + math.pi) % math.tau) - math.pi) < 0.6:
            continue
        birch(x, z, rng, "N", s=rng.uniform(1.0, 1.5), dead=rng.random() < 0.5)
    # NE: THE OLD DERRICK (landmark) on its own block: tumbled stacks, rope coils, a fallen second boom
    M = old_isle("Derrick", 560.0, -760.0, 165.0, 150.0, 50.0, -0.12, 160.0, R(201), courses=3)  # holds its anchors (map2-13)
    rng = R(202)
    for (u, v) in ((-80, 50), (70, 70), (-60, -70)):
        x, z = to_xz(M, u, v)
        tumble(x, z, rng, "N")
    x, z = to_xz(M, 40, -60)
    place("Yard", "bark_crane", rod(W(x, z, 52.5), W(x - 70, z + 30, 51.8), 2.6, 6), region="N")
    for (u, v) in ((90, -20), (95, -5)):
        x, z = to_xz(M, u, v)
        place("Yard", "cloth_rope", ring_prism([(5.0, 0.0), (5.0, 2.4), (2.0, 2.4)], 12), Matrix.Translation(W(x, z, 50.0)), "N")
    x, z = to_xz(M, -95, -10)
    birch(x, z, rng, "N", s=1.3, dead=True)
    # NW: THE RUINED VILLAGE (the approved sample)
    old_isle("Hamlet", -760.0, -1050.0, 190.0, 140.0, 80.0, -0.25, 170.0, R(77), courses=3)
    ruined_village("Hamlet")
    # NW low: THE SMALL PIT LAKE: a still pool (no fall: owner 2026-11-26 "NOT ALL MODELS should have waterfalls",
    # then "Yes, cut those two"), a broken ladder down its wall
    M = pit_lake("Pit", -420.0, -700.0, 105.0, 80.0, 0.0, 0.25, 110.0, R(301), hole=0.55, steps=2, nfalls=0, courses=2)
    rng = R(302)
    lx, lz = to_xz(M, 105 * 0.5, 0.0)
    for sx in (-1.5, 1.5):
        place("Yard", "bark_crane", rod(W(lx, lz + sx, 2.0), W(lx - 6, lz + sx, -16.0), 0.5, 4), region="N")
    for k in range(5):
        place("Yard", "bark_plank", rod(W(lx - k * 1.2, lz - 1.5, 0.5 - k * 3.3), W(lx - k * 1.2, lz + 1.5, 0.5 - k * 3.3), 0.3, 4), region="N")
    # W: THE TUMBLED YARD: domino rows of toppled blocks, a fallen yard crane
    M = old_isle("BlocksW", -620.0, -500.0, 95.0, 70.0, 30.0, -0.2, 110.0, R(401), courses=2)
    rng = R(402)
    for k, v in enumerate((-30.0, 0.0, 30.0)):
        x, z = to_xz(M, -50.0 + k * 6, v)
        domino_row(x, z, facing(x, z, 0.0, 0.0) + math.pi / 2 + 0.1 * k, 6 - k, rng, "W")
    x, z = to_xz(M, 30.0, 10.0)
    fallen_crane(x, z, 1.1, rng, "W")
    x, z = to_xz(M, 55.0, -35.0)
    tumble(x, z, rng, "W")
    # W far: THE STEPS GARDEN: three raised steps, moss on each, olive and dead trees climbing them (its fall and
    # trickles cut, owner 2026-11-26: "Yes, cut those two")
    M = old_isle("QuarryW", -1200.0, -560.0, 125.0, 95.0, 90.0, -0.5, 140.0, R(501), courses=2)
    rng = R(502)
    hgt = 90.0
    for k, f in enumerate((0.74, 0.5, 0.28)):
        tier("QuarryW", M, 125.0, 95.0, f, hgt, hgt + 12.0, rng, "W")
        for q in range(2 + (k == 0)):
            a = rng.uniform(0, math.tau)
            ff = f * rng.uniform(0.3, 0.75)
            x, z = to_xz(M, math.cos(a) * 125 * ff, math.sin(a) * 95 * ff)
            birch(x, z, rng, "W", s=rng.uniform(1.0, 1.3), y=hgt + 12.0, dead=rng.random() < 0.35)
        hgt += 12.0
    # WSW: THE BIRCH WOOD: a wood grown over the block, living olive and dead birches, fallen logs, a mason's stone
    M = old_isle("Camp", -980.0, 260.0, 125.0, 90.0, 50.0, -0.8, 130.0, R(601), courses=2)
    rng = R(602)
    taken = []
    for k in range(200):
        if len(taken) >= 18:
            break
        u, v = rng.uniform(-110, 110), rng.uniform(-78, 78)
        if math.hypot(u, v) < 22:
            continue
        x, z = to_xz(M, u, v)
        if any(math.hypot(x - a, z - b) < 13 for a, b in taken):
            continue
        birch(x, z, rng, "W", s=rng.uniform(1.1, 1.6), dead=rng.random() < 0.4)
        taken.append((x, z))
    for k in range(3):
        x, z = to_xz(M, rng.uniform(-80, 80), rng.uniform(-50, 50))
        place("Trees", "bark_birch", rod(W(x, z, 51.4), W(x + rng.uniform(-24, 24), z + rng.uniform(-24, 24), 51.2), 1.6, 6), region="W")
    x, z = to_xz(M, 0.0, 0.0)
    place("Yard", "stone_cut", bbox((7.0, 4.0, 22.0), 0.6, (0.85, 0.85)), at(x, z, 50.0, 0.4), "W")
    place("Yard", "bark_door", bbox((3.0, 0.5, 3.0), 0.0), at(x, z, 50.0, 0.4) @ T(0, -2.2, 14.0), "W")
    moss_cap("Yard", x, z, 72.0, 3.0, rng, "W")
    # SW: THE OLD CISTERN: the great drum, its overflow running off toward the arena, two roofless houses
    M = old_isle("Cistern", -660.0, 700.0, 100.0, 80.0, 140.0, -0.3, 150.0, R(701), courses=3)
    rng = R(702)
    x, z = to_xz(M, 10.0, 10.0)
    cistern_drum(x, z, rng, "S")
    falls("Cistern", M, 100.0, 80.0, 140.0, [arena_dir(M, "Cistern")], rng, "S", inner=0.3)
    for (u, v) in ((-60, -40), (55, 45)):
        x, z = to_xz(M, u, v)
        ruin_house(x, z, facing(x, z, 0.0, 0.0), rng, "S")
    # E: THE PILLARS: a colonnade of cut columns, two trilithons, fallen drums, one with a tree on its head
    M = old_isle("BlocksE", 760.0, -160.0, 90.0, 65.0, 15.0, 0.3, 100.0, R(801), courses=2)
    rng = R(802)
    tops = []
    for k in range(5):
        pair_h = rng.uniform(40.0, 52.0)
        for side in (-1, 1):
            u = -64.0 + k * 32.0
            x, z = to_xz(M, u, side * 22.0)
            tri = k in (0, 2)  # the two trilithons: twin columns of one height under a lintel
            hh = pair_h if tri else rng.uniform(34.0, 62.0)
            broken = (not tri) and rng.random() < 0.45
            tops.append((x, z, column(x, z, hh, rng, "E", broken=broken, cap_tree=(k == 3 and side == 1), fixed=tri), broken))
    for a, b in ((tops[0], tops[1]), (tops[4], tops[5])):
        if not (a[3] or b[3]):
            yy = min(a[2], b[2])
            place("Pillars", "stone_cut", bbox((14.0, 50.0, 7.0), 0.6), Matrix.Translation(W((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, yy)) @ Rz(math.atan2(-(b[1] - a[1]), b[0] - a[0]) - math.pi / 2), "E")
    for k in range(4):
        x, z = to_xz(M, rng.uniform(-70, 70), rng.uniform(-45, 45))
        place("Pillars", "stone_rock", ring_prism([(5.4, 0.0), (5.4, 8.0)], 10), Matrix.Translation(W(x, z, 15.0 + 5.4)) @ Rx(math.pi / 2) @ Rz(rng.uniform(0, 3)), "E")
    # E: THE CLIFF LAKE: a lake held against a tall cut cliff, a fall from a crack in the cliff into the lake
    M = pit_lake("QuarryE", 1180.0, -560.0, 115.0, 85.0, 100.0, 0.6, 140.0, R(901), hole=0.5, steps=2, nfalls=2, courses=2)
    rng = R(902)
    a0 = arena_dir(M, "QuarryE") + math.pi
    cx_, cz_ = to_xz(M, math.cos(a0) * 115 * 0.78, math.sin(a0) * 85 * 0.78)
    cyaw = facing(cx_, cz_, 0.0, 0.0)
    cm = at(cx_, cz_, 100.0, cyaw)
    for k, key in enumerate(("stone_cut", "stone_rock", "stone_cut", "stone_rock")):
        place("Island", key, bbox((120.0 - k * 6, 22.0, 13.0), 0.7), cm @ T(0, 0, k * 13.0), "E")
    place("Island", "stone_top", bbox((96.0, 18.0, 1.0), 0.0), cm @ T(0, 0, 52.0), "E")
    for k in range(3):
        t = -30.0 + k * 30.0 + rng.uniform(-6, 6)
        birch(cx_ + t * math.cos(cyaw), cz_ - t * math.sin(cyaw), rng, "E", s=1.1, y=153.0, dead=k == 1)
    crack = cm @ Vector((8.0, -11.5, 46.0))
    fall_data("crack", crack, (cm.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized(), 47.0, 7.0)
    # E far: THE BROKEN WINCH
    M = old_isle("Winch", 1300.0, 60.0, 120.0, 85.0, 150.0, 0.1, 140.0, R(1001), courses=2)
    rng = R(1002)
    x, z = to_xz(M, 0.0, 0.0)
    treadwheel(x, z, facing(x, z, 0.0, 0.0), rng, "E")
    for (u, v) in ((80, 40), (-85, -30)):
        x, z = to_xz(M, u, v)
        tumble(x, z, rng, "E")
    # ESE: THE ROOFLESS WORKSHOPS and the unfinished stone head
    M = old_isle("Masons", 950.0, 330.0, 130.0, 95.0, 60.0, 0.9, 140.0, R(1101), courses=3)
    rng = R(1102)
    for (u, v, turn) in ((-60, 40, 0.0), (10, 50, 0.1), (70, 20, -0.2)):
        x, z = to_xz(M, u, v)
        workshop(x, z, facing(x, z, 0.0, 0.0) + turn, rng, "E")
    x, z = to_xz(M, -20.0, -35.0)
    stone_head(x, z, facing(x, z, 0.0, 0.0) + 0.6, rng, "E")
    x, z = to_xz(M, 80.0, -50.0)
    birch(x, z, rng, "E", s=1.3, dead=True)
    # SE: THE OLD TIMBER YARD: rotting log piles, a collapsed scaffold tower, spilled planks
    M = old_isle("Timber", 650.0, 700.0, 105.0, 80.0, 130.0, 0.4, 130.0, R(1201), courses=2)
    rng = R(1202)
    for (u, v) in ((-50, -30), (-10, 40), (45, -45), (60, 25)):
        x, z = to_xz(M, u, v)
        logs(x, z, facing(x, z, 0.0, 0.0) + rng.uniform(-0.4, 0.4), rng, "S")
    x, z = to_xz(M, 10.0, -5.0)
    scaffold_wreck(x, z, 0.3, rng, "S")
    x, z = to_xz(M, -70.0, 30.0)
    birch(x, z, rng, "S", s=1.2, dead=False)
    # NE far, high: THE LOOKOUT
    M = old_isle("Ledge", 900.0, -1400.0, 120.0, 80.0, 170.0, 0.4, 150.0, R(1301), courses=2, rock=0.8)
    rng = R(1302)
    x, z = to_xz(M, 0.0, 0.0)
    lookout(x, z, facing(x, z, 0.0, 0.0), rng, "Ledge")
    for (u, v) in ((-70, 30), (60, -40)):
        x, z = to_xz(M, u, v)
        birch(x, z, rng, "Ledge", s=1.2, dead=True)
    # the three rafts near the arena, each its own: a chained dead tree, a cairn, a carved hand and a cart
    M = old_isle("RaftNE", 380.0, -380.0, 45.0, 35.0, 25.0, 0.5, 60.0, R(1401), courses=1, curtains=(2, 3))
    x, z = to_xz(M, 0.0, 0.0)
    chain_tree(x, z, R(1402), "N")
    M = old_isle("RaftW", -470.0, -120.0, 50.0, 40.0, 10.0, -0.3, 60.0, R(1501), courses=1, curtains=(2, 3))
    x, z = to_xz(M, 0.0, 0.0)
    cairn(x, z, R(1502), "W")
    M = old_isle("RaftE", 470.0, 180.0, 45.0, 35.0, 35.0, 0.2, 60.0, R(1601), courses=1, curtains=(2, 3))
    x, z = to_xz(M, -10.0, 0.0)
    stone_hand(x, z, facing(x, z, 0.0, 0.0), R(1602), "E")
    # far islands, cheaper (phones drop them): a lone spire, a wall fragment, twin blocks
    M = old_isle("FarNE", 1650.0, -1650.0, 80.0, 70.0, 150.0, 0.2, 320.0, R(1701), courses=2, rock=0.6, curtains=(2, 3))
    for k in range(4):
        x, z = to_xz(M, random.Random(k).uniform(-50, 50), random.Random(k + 9).uniform(-40, 40))
        birch(x, z, R(1710 + k), "FarNE", s=1.4, dead=k % 2 == 0)
    M = old_isle("FarNW", -1700.0, -1750.0, 140.0, 95.0, 190.0, -0.3, 160.0, R(1801), courses=2, rock=0.6, curtains=(2, 3))
    x, z = to_xz(M, 0.0, 0.0)
    place("Hamlet", "plaster", bbox((60.0, 4.0, 34.0), 0.6), at(x, z, 190.0, facing(x, z, 0.0, 0.0)), "FarNW")
    place("Hamlet", "bark_door", bbox((8.0, 4.6, 12.0), 0.0), at(x, z, 190.0, facing(x, z, 0.0, 0.0)) @ T(-12.0, 0, 12.0), "FarNW")
    for k, (u, v) in enumerate(((-150.0, -40.0), (150.0, 40.0))):
        M = old_isle(f"FarN{k}", -250.0 + u, -2650.0 + v, 110.0, 80.0, 230.0 - k * 30, 0.1, 180.0, R(1901 + k), courses=2, rock=0.6, curtains=(2, 3), region="FarN")
        x, z = to_xz(M, 0.0, 0.0)
        tumble(x, z, R(1950 + k), "FarN", y=230.0 - k * 30)
    rope_bridge("Bridges", "bark_plank", "cloth_rope", W(-310.0, -2680.0, 230.0), W(-190.0, -2620.0, 200.0), 28.0, "FarN")
    # the catch islands under the falls (map2-9): the falls land in their basins, nothing ends in thin air
    for src, drop, seed in (("Lake", 125.0, 3101), ("QuarryE", 120.0, 3103), ("Cistern", 125.0, 3105)):
        M = catch_for(src, drop, seed)
        if M is not None:
            rng = R(seed + 50)
            for k in range(3):  # a few dead or olive birches and boulders on each basin's rim, so it is a place too
                a = rng.uniform(0, math.tau)
                i = ISLES[f"Catch{src}"]
                if abs(((a - arena_dir(M, f"Catch{src}") + math.pi) % math.tau) - math.pi) < 0.9:
                    continue
                x, z = to_xz(M, math.cos(a) * i["rx"] * 0.8 * q_outline(f"Catch{src}", a), math.sin(a) * i["rz"] * 0.8 * q_outline(f"Catch{src}", a))
                birch(x, z, rng, grp(f"Catch{src}"), s=rng.uniform(0.9, 1.2), dead=rng.random() < 0.5)
    # loose blocks drifting, mossy
    rng = R(2001)
    for x, z, h, s in ((90, -650, 110, 30), (-60, -880, 170, 24), (330, -560, 140, 22), (-420, -1000, 150, 34), (300, -1300, 210, 26), (-1000, -880, 120, 28), (1000, -900, 110, 30), (-260, -560, 80, 20), (760, -1080, 220, 22), (-560, -1500, 190, 30), (820, 520, 170, 26), (-820, 520, 160, 24)):
        nm = f"Loose{x}"
        if NEXT and nm in STEP:
            x, z = x + STEP[nm][0], z + STEP[nm][1]
        isle(nm, x, z, s / 2, s / 2, h)
        yaw_, tilt_ = rng.uniform(0, 6.28), rng.uniform(-0.15, 0.15)  # (the same draws in the same order as before)
        mm = at(x, z, h, yaw_) @ Rx(tilt_)
        g = "N" if (z < -500 and abs(x) < 700) else ("E" if x > 0 else "W")
        key = rng.choice(("stone_rock", "stone_cut", "stone_deep"))
        place("Loose", key, bbox((s * 1.3, s, s * 0.8), 0.8), mm, g)
        DATA.setdefault("loose", []).append({"x": x, "z": z, "h": h, "s": s, "yaw": round(yaw_, 4), "tilt": round(tilt_, 4), "key": key})
        place("Loose", "leaf_mossolive", bbox((s * 0.9, s * 0.7, 0.8), 0.3), mm @ T(0, 0, s * 0.8 - 0.2), g)
    if NEXT:  # the six new islands (quarry_more.py), after every older one, before the landmark
        _p = os.path.join(_d, "quarry_more.py")
        exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), globals())
        more_islands()
    # the landmark last (it reads H on its island)
    ddx, ddz = STEP.get("Derrick", (0.0, 0.0)) if NEXT else (0.0, 0.0)
    bx, bz = 160.0 - 560.0, -640.0 + 760.0  # the boom's aim from the mast
    if NEXT:  # BOOM_TURN: the whole derrick turned clockwise about its mast (quarry_places.BOOM: its swing kept past 375 and off the lake)
        r = math.radians(quarry_places.BOOM["turn"])
        bx, bz = bx * math.cos(r) - bz * math.sin(r), bx * math.sin(r) + bz * math.cos(r)
    derrick(560.0 + ddx, -760.0 + ddz, 560.0 + ddx + bx, -760.0 + ddz + bz, old=True)


# --- the arena (owner: "then make the actual arena") ----------------------------------------------------------
# The floor: his D flags in blue-grey limestone, irregular about 9 studs, cut on the 2-stud grid (every joint on a stud
# line), as FLAT-COLOUR meshes like Map 1's floor (no texture, colours retuned in Studio), one mesh per stone tone,
# thin mossy joint strips between flags, a worn edge ring out to the circle; the stud Texture over all of it in Studio.
CELL = 2.0
FLAG_L = 4.5  # cells between flag seeds: about 9 studs
FLAG_TONES = [(150, 157, 165), (142, 149, 158), (158, 164, 170), (136, 144, 154)]
JOINT_RGB = (124, 129, 116)  # sand and moss in the joints: close to the stone (darker read as a maze of lines)
# the joint strips' height over the flags: 0.05 z-fought with the flags past ~100 studs in the game (the lines vanished
# far away and came back as the camera moved; map2s-2, 2026-11-28); 0.2 holds (the game places it there too:
# out/suite/quarry_ground/studio_ground.luau)
JL = 0.2
EDGE_RGB = (126, 128, 116)  # the worn ring at the very edge
FLOOR_STUDS = {"image": "design/maps/suite/patterns/stud_overlay.png", "tile": 4, "transparency": 0.2}


def _flag_owner_l(ci, cj, L):
    gi, gj = np.floor(ci / L), np.floor(cj / L)
    best = np.full(np.shape(ci), 1e9)
    bid = np.zeros(np.shape(ci))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = gi + di, gj + dj
            sx = (a + 0.5 + (_hash(a, b, 1) - 0.5) * 0.7) * L
            sz = (b + 0.5 + (_hash(a, b, 2) - 0.5) * 0.7) * L
            d = np.hypot(ci + 0.5 - sx, cj + 0.5 - sz) / (0.85 + 0.33 * _hash(a, b, 3))
            m = d < best
            best = np.where(m, d, best)
            bid = np.where(m, a * 7919.0 + b, bid)
    return bid


def arena_floor():
    sys.path.insert(0, _d)
    import quarry_floor as QF  # the flags and the sand, shared with the ground painter (quarry_ground.py)
    L_ = QF.layout()
    idx, CI, CJ, inside, flag, tone, sand = (L_[k] for k in ("idx", "CI", "CJ", "inside", "flag", "tone", "sand"))
    stone = inside & ~sand

    def cells_mesh(mask):
        bm = bmesh.new()
        for i, j in zip(*np.nonzero(mask)):
            x0, y0 = float(CI[i, j] * CELL), float(CJ[i, j] * CELL)
            bm.faces.new([bm.verts.new((x0 + dx, y0 + dy, 0.0)) for dx, dy in ((0, 0), (CELL, 0), (CELL, CELL), (0, CELL))])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        _orient(bm, up=True)
        return bm

    names = []
    for t, rgb in enumerate(FLAG_TONES):
        bm = cells_mesh(stone & (tone == t))
        obj = make(f"Map_{NAME}_Floor", f"Stone{'ABCD'[t]}", "stone_blue", bm, "Map")
        obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_Stone{'ABCD'[t]}_Flat", rgb))
        PAINTED.append(obj)
        names.append((obj.name, rgb))
    # the sand (owner 2026-11-26: "add some like sand on the arena"): its cells cut from the flags, like Map 1's dirt
    bm = cells_mesh(sand)
    obj = make(f"Map_{NAME}_Floor", "Sand", "stone_blue", bm, "Map")
    obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_Sand_Flat", QF.SAND_RGB))
    PAINTED.append(obj)
    names.append((obj.name, QF.SAND_RGB))
    # joints: strips half a stud wide along every cell edge where two flags meet, merged along each grid line
    jb = bmesh.new()
    W2 = 0.2
    for axis in (0, 1):
        a = flag if axis == 0 else flag.T
        ins = stone if axis == 0 else stone.T  # no joints into the sand
        diff = (a[:-1, :] != a[1:, :]) & ins[:-1, :] & ins[1:, :]
        for i in range(diff.shape[0]):
            row = diff[i]
            j = 0
            while j < len(row):
                if not row[j]:
                    j += 1
                    continue
                j0 = j
                while j < len(row) and row[j]:
                    j += 1
                line = float((idx[i] + 1) * CELL)
                s0, s1 = float(idx[j0] * CELL), float(idx[j - 1] * CELL + CELL)
                if axis == 0:
                    q = [(line - W2, s0, JL), (line + W2, s0, JL), (line + W2, s1, JL), (line - W2, s1, JL)]
                else:
                    q = [(s0, line - W2, JL), (s1, line - W2, JL), (s1, line + W2, JL), (s0, line + W2, JL)]
                jb.faces.new([jb.verts.new(p) for p in q])
    bmesh.ops.triangulate(jb, faces=jb.faces[:])
    _orient(jb, up=True)
    obj = make(f"Map_{NAME}_Floor", "Joint", "stone_blue", jb, "Map")
    obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_Joint_Flat", JOINT_RGB))
    PAINTED.append(obj)
    names.append((obj.name, JOINT_RGB))
    # the edge: the circle with all the flag cells' outline cut out of it (Map 1's floor method: same corner points)
    hm = cells_mesh(inside)
    outline = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in hm.edges if len(e.link_faces) == 1]
    hm.free()
    gm = bmesh.new()
    n = 256
    ringv = [gm.verts.new((math.cos(i / n * math.tau) * RADIUS, math.sin(i / n * math.tau) * RADIUS, 0.0)) for i in range(n)]
    for i in range(n):
        gm.edges.new((ringv[i], ringv[(i + 1) % n]))
    seen = {}

    def vert(co):
        k = (round(co.x, 3), round(co.y, 3))
        if k not in seen:
            seen[k] = gm.verts.new((co.x, co.y, 0.0))
        return seen[k]
    for a, b in outline:
        gm.edges.new((vert(a), vert(b)))
    bmesh.ops.triangle_fill(gm, use_beauty=True, use_dissolve=False, edges=gm.edges[:], normal=(0.0, 0.0, 1.0))
    _orient(gm, up=True)
    obj = make(f"Map_{NAME}_Floor", "Edge", "stone_blue", gm, "Map")
    obj.data.materials.append(flat_mat(f"Map_{NAME}_Floor_Edge_Flat", EDGE_RGB))
    PAINTED.append(obj)
    names.append((obj.name, EDGE_RGB))
    print(f"FLOOR {int(inside.sum())} cells, {len(np.unique(flag[inside]))} flags, sand {int(sand.sum())} cells ({sand.sum() / inside.sum():.1%})", flush=True)
    map_data(("Floor", "Rim"), JOINT_RGB, "Slate")
    DATA["floor_studs"] = dict(FLOOR_STUDS, colours={nm: list(rgb) for nm, rgb in names})


def flat_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = tuple((c / 255.0) ** 2.2 for c in rgb) + (1.0,)
    p.inputs["Roughness"].default_value = 0.9
    return m


def arena_edge():
    """Under the floor's edge, at Map 1's bar in the old quarry's look: the floor's blue-grey cap course flush with the
    edge, two more old courses stepping in, moss and ivy curtains hanging under the rim, the natural rock in faceted
    chunks tapering to a keel, a hidden core."""
    old_isle("Arena", 0.0, 0.0, RADIUS, RADIUS, 0.0, 0.0, 230.0, random.Random(2101), courses=3, region="", element="Rim",
             circle=True, top_surface=False, start_h=-0.05, curtains=(12, 16), f0=1.0,
             keys=("stone_blue", "stone_cut", "stone_rock"))


# --- map2-9: MAP 1's CATCH ISLAND (Blender preview only; the game build goes through meadow.py on his yes) ----------
MEADOW_CATCH = "--meadow-catch" in sys.argv
MEADOW_FALLS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "suite", "meadow_falls", "landmarks.json"))


def meadow_catch():
    """Under Map 1's windmill-island waterfall: a small island in MAP 1's look (turf top rolling over a lip, a soil
    band, Map 1's jumbled rock to a keel; no cut courses, no moss), holding a lily pond the fall plunges into: dark
    turquoise water, lily pads (some in bloom), tall reeds and pebbles at its edge, two of Map 1's trees."""
    f = json.load(open(MEADOW_FALLS, encoding="utf-8"))["falls"][0]
    f["island"] = "Mill"
    DATA["falls"] = [f]
    M = catch_for("Mill", 120.0, 4101, rz=52.0, hole=0.58, courses=0, top_key="leaf_land", moss=False, soil=True,
                  curtains=(0, 0), walls_key="soil", ledge_key="leaf_land", water_key="water_pond")
    i = ISLES["CatchMill"]
    rng = random.Random(4102)
    wy = DATA["falls"][0]["catch"]
    for k in range(9):  # lily pads on the water, three in bloom
        a, r = rng.uniform(0, math.tau), rng.uniform(0.25, 0.75)
        x, z = to_xz(M, math.cos(a) * i["rx"] * 0.58 * r, math.sin(a) * i["rz"] * 0.58 * r)
        pad = ring_prism([(rng.uniform(2.2, 3.2), 0.0), (rng.uniform(2.2, 3.2), 0.35)], 9)
        place("Pond", "leaf_pad", pad, Matrix.Translation(W(x, z, wy + 0.05)) @ Rz(rng.uniform(0, 6.28)), "CatchMill")
        if k % 3 == 0:
            place("Pond", "cloth_bloom", lump(1.1, rng, squash=0.8, jitter=0.2, subdiv=1), Matrix.Translation(W(x, z, wy + 0.9)), "CatchMill")
    for k in range(5):  # tall reeds at the water's edge, away from the fall
        a = rng.uniform(0, math.tau)
        if abs(((a - arena_dir(M, "CatchMill") + math.pi) % math.tau) - math.pi) < 1.3:
            continue
        x, z = to_xz(M, math.cos(a) * i["rx"] * 0.6 * q_outline("CatchMill", a), math.sin(a) * i["rz"] * 0.6 * q_outline("CatchMill", a))
        for q in range(5):
            hh = rng.uniform(3.0, 6.0)
            mm = Matrix.Translation(W(x + rng.uniform(-2, 2), z + rng.uniform(-2, 2), wy - 0.5)) @ Ry(rng.uniform(-0.12, 0.12))
            place("Pond", "leaf_reed", bbox((0.45, 0.45, hh), 0.0), mm, "CatchMill")
            place("Pond", "bark_cattail", bbox((0.7, 0.7, 1.2), 0.0), mm @ T(0, 0, hh * 0.8), "CatchMill")
    for k in range(10):  # pebbles round the shore
        a = rng.uniform(0, math.tau)
        x, z = to_xz(M, math.cos(a) * i["rx"] * 0.6 * q_outline("CatchMill", a), math.sin(a) * i["rz"] * 0.6 * q_outline("CatchMill", a))
        place("Pond", "stone_pebble", bbox((rng.uniform(0.8, 1.6), rng.uniform(0.8, 1.4), 0.6), 0.0), Matrix.Translation(W(x, z, H(x, z) - 0.2)) @ Rz(rng.uniform(0, 3)), "CatchMill")
    for (u, v) in ((-0.78, 0.3), (0.75, 0.45)):  # two of Map 1's trees on the rim
        x, z = to_xz(M, u * i["rx"], v * i["rz"])
        y = H(x, z)
        b = bmesh.new()
        tube(b, [(0, 0, -1.0), (0.8, 0, 9.0), (1.2, 0.5, 17.0)], [1.6, 1.25, 0.9], sides=6, rng=rng)
        place("Trees", "bark_timber", b, Matrix.Translation(W(x, z, y)), "CatchMill")
        c = lump(9.0, rng, squash=0.78, jitter=0.14, subdiv=1, flat_bottom=0.4)
        bmesh.ops.triangulate(c, faces=c.faces[:])
        place("Trees", "leaf_tree", c, Matrix.Translation(W(x + 1.0, z, y + 19.0)) @ Rz(rng.uniform(0, 6.28)), "CatchMill")


if MEADOW_CATCH:
    NAME = "Meadow"
    PAL.update(  # Map 1's own colours (meadow.py)
        {
            "leaf_land": (srgb(104, 164, 82), srgb(146, 198, 104), srgb(64, 118, 70)),
            "soil": (srgb(132, 100, 74), srgb(168, 134, 100), srgb(86, 62, 52)),
            "stone_rock": (srgb(196, 176, 146), srgb(242, 216, 168), srgb(118, 108, 140)),
            "stone_deep": (srgb(150, 152, 168), srgb(204, 198, 196), srgb(84, 86, 130)),
            "leaf_tree": (srgb(84, 150, 82), srgb(126, 188, 106), srgb(50, 104, 64)),
            "bark_timber": (srgb(128, 96, 70), srgb(164, 128, 96), srgb(84, 60, 48)),
            "water_pond": (srgb(40, 150, 160), srgb(90, 196, 200), srgb(24, 96, 116)),
            "leaf_pad": (srgb(76, 150, 78), srgb(118, 186, 100), srgb(48, 104, 60)),
            "leaf_reed": (srgb(98, 150, 72), srgb(140, 186, 96), srgb(62, 104, 56)),
            "cloth_bloom": (srgb(246, 170, 196), srgb(255, 214, 228), srgb(190, 112, 146)),
            "bark_cattail": (srgb(120, 80, 52), srgb(154, 108, 74), srgb(78, 52, 40)),
            "stone_pebble": (srgb(176, 172, 166), srgb(212, 208, 200), srgb(120, 118, 120)),
        }
    )


def derrick_only():
    """`--art=derrick`: the Great Derrick on its island, by the same calls island_set() makes (the island is built so
    the derrick reads its height and takes its shade in the bake; only the derrick is painted)."""
    old_isle("Derrick", 560.0, -760.0, 165.0, 150.0, 50.0, -0.12, 160.0, random.Random(201), courses=3)
    derrick(560.0, -760.0, 160.0, -640.0, old=True)


ART = next((a for a in sys.argv if a.startswith("--art")), None)
paint_floor = lambda *a, **k: None  # the floor is flat-colour meshes now (the design scene's painter would read tile names)
if MEADOW_CATCH:
    sketch_run(NAME, [meadow_catch], flag_floor, landmark=())
elif ART:  # ONLY what the art pass changed, for a patch upload (art_patch_export.py): --art=derrick (artpass-5)
    BUILDERS, ART_ONLY = {"--art=derrick": ([derrick_only], ("_Derrick_", "_DerrickBoom_"))}[ART]
    _art_bake = K["bake_paint"]
    K["bake_paint"] = lambda obj, px: _art_bake(obj, px) if any(k in obj.name for k in ART_ONLY) else print("NOT PAINTED (not this piece's)", obj.name, flush=True)  # noqa: E731
    sketch_run(NAME, BUILDERS, flag_floor, landmark=("Derrick", "DerrickBoom"))
else:
    sketch_run(NAME, [arena_floor, arena_edge, island_set], flag_floor, landmark=("Derrick", "DerrickBoom"))
