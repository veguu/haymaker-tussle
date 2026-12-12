"""Map 1 of the suite, "Grassy Plains" (Gnomon's revamp; owner brief 2026-11-20). The BENCHMARK the other five follow.

    blender -b --factory-startup -P meadow.py -- <out folder> [--dry] [--fast] [--no-render] [--near | --art | --art=mill | --art=rim | --art=houses | --art=floor] [--floor=cells]

Owner, 2026-11-20: "it should look like grass plains", "props in the background, like houses, so it looks like a
small village". My reading: grass everywhere, not a stone stadium.
  - Fighting surface: the shared oval (base.py: 426 x 352, top at 0), plain natural grass to the very edge, painted in
    numpy (warm and cool swaths, grass masses lit toward the sun, a fine mottle). Clean: no lines, nothing standing.
    NOTHING from the lobby goes on an arena (owner, 2026-11-20: every map is its own).
  - Edge: the turf rolls over the edge as a ragged grass lip, then a band of soil, then a jumble of warm rock tapering
    to a keel (the island floats, like the lobby; nothing sticks out past the edge to look like a ledge).
  - Around it: OPEN SKY (owner, 2026-11-20: "it should feel like we're fighting in the sky"; no land below, ever).
    The background is a few floating islands in the NORTH (away from the lobby), each with a rocky underside like
    the arena's: the village island, the windmill's island, a farm island with striped fields in hedgerows, two tree
    islets off the arena's sides, and three fainter islands far out.
  - The village: a hamlet on its island 1,150 studs out, high enough to show over the far rim from the middle of
    the arena and from the lobby: thatched cottages round a green, a slate-roofed barn, a windmill on a
    knoll (its sails a separate mesh, so the game can turn them). Built here, not taken from the lobby.
  - The POND (owner 2026-11-26): the old Gnomon pond in the middle of the circle, lily pond look with tall reeds
    (POND below); `--no-pond` builds without it.
"""
import os
import sys

# THE NEW FLOOR STYLE (owner 2026-11-22, approved from design/style/out/floor/floor_sheet.png; trail in
# `Style Study - Racket Strikeout.md`): the FLOOR ONLY changes; the lip, soil, rock and every island stay as they are.
#   - the arena is a CIRCLE, not the suite's oval ("more circle than oval so fix that"). RADIUS 180 is HIS size
#     (2026-11-22): the mock's 194 (the old oval's area) put the ring-out line, radius + 60, past the lobby's front.
#     It must equal MapEnvironments.Maps.meadow.arena (semiX = semiZ). `--radius=<studs>` builds another size.
#   - ONE flat green, studded at Raise a Fairy's scale (one raised square per stud; the studs are a Texture laid in
#     Studio, never geometry), DIRT where fighters wear the ground, cut on the stud grid, and small STUD FLOWERS at
#     real proportions ("slightly below the roblox character's ankle": nothing over 0.42 studs).
#   - gone with the old style: the flagstone Texture, the grass blades, the floor's painted colour map.
#   --near builds and exports ONLY the arena's own pieces (floor, dirt, flowers, lip, soil, rock) and renders them
#   among the islands of an earlier full build (`--islands=<folder name under out/suite>`, default meadow_r3), which
#   are already uploaded and unchanged; near_merge.py then writes the data studio_map.py assembles from.
RADIUS = float(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--radius=")), 180.0))
NEAR_ONLY = "--near" in sys.argv
ISLANDS_FROM = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--islands=")), "meadow_r3")

# base.py's shared oval (A, B) is the other suite maps' (their session owns that file): Map 1 swaps in its circle as
# the file is read, so everything built from the oval (the lip, the soil, the rock, the collider, the cameras) follows.
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "base.py")
_src = open(_p, encoding="utf-8").read().replace("\r\n", "\n")
_oval = "A, B = 213.0, 176.0"
assert _src.count(_oval) == 1, "base.py's oval line changed: update meadow.py's circle patch"
exec(compile(_src.replace(_oval, "A, B = %r, %r" % (RADIUS, RADIUS)), _p, "exec"))
assert A == RADIUS and B == RADIUS, "the circle did not take"

NAME = "Meadow"

PAL.update(
    {
        "turf": (srgb(92, 154, 76), srgb(128, 182, 92), srgb(62, 122, 66)),
        "leaf_lip": (srgb(78, 136, 66), srgb(116, 170, 86), srgb(48, 94, 56)),
        "soil": (srgb(132, 100, 74), srgb(168, 134, 100), srgb(86, 62, 52)),
        # the arena's own soil band: the stone treatment (bevel light, a tone per block) and a hue shift, warm
        # orange-tan where lit, plum in the shade (suite-1c review: the soil read as one flat brown strip)
        "stone_soil": (srgb(138, 102, 74), srgb(196, 150, 100), srgb(92, 62, 74)),
        "soil_path": (srgb(182, 152, 108), srgb(210, 182, 136), srgb(124, 100, 78)),
        # hue shift (suite-1c review): lit faces warmer (toward gold), shade cooler (toward lavender), so the rock
        # is painted, not just darkened
        "stone_rock": (srgb(196, 176, 146), srgb(242, 216, 168), srgb(118, 108, 140)),
        "stone_deep": (srgb(150, 152, 168), srgb(204, 198, 196), srgb(84, 86, 130)),
        "stone_wall": (srgb(212, 192, 158), srgb(234, 218, 188), srgb(146, 128, 120)),
        "stone_slate": (srgb(116, 132, 156), srgb(160, 176, 198), srgb(76, 86, 108)),
        "leaf_land": (srgb(104, 164, 82), srgb(146, 198, 104), srgb(64, 118, 70)),
        "plaster": (srgb(242, 230, 204), srgb(255, 248, 228), srgb(178, 166, 162)),
        "bark_thatch": (srgb(214, 172, 92), srgb(240, 206, 130), srgb(150, 108, 64)),
        "bark_door": (srgb(104, 76, 60), srgb(140, 106, 82), srgb(64, 46, 42)),
    }
)
PX.update({"Land": 256, "FieldWall": 512, "Path": 256, "Flowers": 256})

FLOOR_OUT = 0.1  # the floor reaches this far past the circle, onto the lip (edge())
SUN_X, SUN_Z = -0.707, 0.707  # toward the sun on the ground (heading 225: the lobby's left shoulder)
GRASS = (100, 180, 86)  # sRGB: the ONE flat green (owner 2026-11-22: "obviously just one flat")
DIRT = (172, 130, 92)  # "maybe add some dirt tho where it makes sense"
CELL = 2.0  # dirt is cut on a 2-stud grid, so its edges run between the raised squares
STUD_SOURCE = os.path.abspath(os.path.join(PROJECT, "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))
# the stud layer: studio_map.py lays this overlay (stud_overlay.py makes it from the owner's own stud texture) as a
# Texture on every floor mesh, 4 squares an image, ONE SQUARE PER STUD; its asset id goes in the build's
# upload_ids.json "floor_studs"
FLOOR_STUDS = {"image": "design/maps/suite/patterns/stud_overlay.png", "tile": 4, "transparency": 0.2}
# the colours the floor meshes get IN THE GAME: tuned in a play test (2026-11-22) from the mock's own camera until the
# screen read as the approved picture (measured on screenshots: grass 98,177,100 against the mock's 99,176,102; dirt
# 167,129,106 against 164,130,108). The game's light and grade push colours up: with the mock's own numbers (GRASS,
# DIRT) the floor came out lime (105,211,93) and the studs' lit bevels too strong (so the Texture is 20% clear).
# Retune in Studio (part Color, Texture.Transparency): no upload needed.
GRASS_GAME = (96, 148, 89)
DIRT_GAME = (141, 114, 92)

# --- THE POND (owner 2026-11-26: "u could actually add the pond in the new map 1"; he picked C "Lily pond" from
# out/suite/pond_options/pond_sheet.png, then "make the plants next to the pond look tall"). The old Gnomon pond's shape
# EXACTLY, in the middle of the circle where the floor is worn: Core/Pond's formula, and MapEnvironments
# Maps.meadow.pond holds the same numbers in Roblox axes (z = -Blender y; tests/Pond.spec.luau checks them). An
# irregular oval 24 x 18, a smooth bowl 1.6 deep, the water 0.55 under the floor: at most about a stud of water. The
# hole in the floor is cut on the dirt's 2-stud grid (a cell is basin when its centre is inside the rim); a sand shore
# and the bed are floor meshes (flat colours, studded in Studio), then the water, block lily pads and pebbles, and TALL
# reeds (3 to 6 studs) at the water's edge. Only the bowl's own collider collides (collision.json floor "tris").
# `--no-pond` builds Map 1 as it was.
POND_ON = "--no-pond" not in sys.argv
POND = dict(x=0.0, y=0.0, semiX=24.0, semiY=18.0, wobble=[(3, 0.08, 0.6), (5, 0.05, 2.1)], depth=1.6, inner=0.68, water=0.55)
POND_SAND = (226, 200, 146)  # the shore, as on the approved sheet
POND_WET = (150, 132, 96)  # the bed under the water
POND_WATER = (64, 166, 186)
POND_WATER_DEEP, POND_WATER_LIP = (38, 122, 152), (126, 204, 208)  # artpass-2, his A: the darker centre, the pale shallow lip
POND_BANDS = (0.56, 0.885)  # where they change, as shares of the water's own oval radius (smooth lines, not on the grid)
POND_WATER_CLEAR = 0.2  # the water's Transparency in the game (0.8 opaque on the sheet)
# the game's colours: first guesses from the floor's own retune (the game's light lifts colours), measured and
# retuned in a play test like the floor (part Color and Transparency: no upload)
POND_SAND_GAME = (190, 170, 128)
POND_WET_GAME = (126, 112, 88)
POND_WATER_GAME = (56, 140, 160)
POND_WATER_DEEP_GAME, POND_WATER_LIP_GAME = (33, 103, 131), (110, 172, 179)  # the same step down as the water's own


def _pond_ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def pond_rho(x, y):
    """Core/Pond.rho in Blender's x, y (floats or numpy arrays): 1 on the bank's rim."""
    u = (np.asarray(x, float) - POND["x"]) / POND["semiX"]
    v = (np.asarray(y, float) - POND["y"]) / POND["semiY"]
    th = np.arctan2(v, u)
    wob = 1.0 + sum(a * np.sin(k * th + ph) for k, a, ph in POND["wobble"])
    return np.hypot(u, v) / wob


def pond_bed(x, y):
    """How far under the floor the pond's bed is here (Core/Pond.bedDepth)."""
    return POND["depth"] * _pond_ss(1.0, POND["inner"], pond_rho(x, y))


def pond_outline(r, n):
    """n points round the pond at oval radius r (1 = the rim), Blender x, y."""
    pts = []
    for k in range(n):
        th = k / n * math.tau
        wob = 1.0 + sum(a * math.sin(kk * th + ph) for kk, a, ph in POND["wobble"])
        pts.append((POND["x"] + math.cos(th) * POND["semiX"] * r * wob, POND["y"] + math.sin(th) * POND["semiY"] * r * wob))
    return pts


def pond_water_rho():
    """The oval radius where the bed meets the water's surface."""
    lo, hi = POND["inner"], 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if float(POND["depth"] * _pond_ss(1.0, POND["inner"], mid)) > POND["water"]:
            lo = mid
        else:
            hi = mid
    return lo


# --- the fighting surface ----------------------------------------------------------------------------------------
def _dirt_mask():
    """Where the ground is worn to dirt, one cell per CELL studs (Blender x, y): the middle (the brawl) and the
    spawn ring (where every round starts), in soft patches. The approved mock's own field (floor_mock.py)."""
    n = int(RADIUS // CELL) + 1
    ii, jj = np.meshgrid(np.arange(-n, n), np.arange(-n, n), indexing="ij")
    X, Y = ii * CELL + CELL / 2, jj * CELL + CELL / 2
    rad = np.hypot(X, Y)
    v = P.fbm2(X / 34.0 + 7.3, Y / 34.0 - 2.1, 5, 3) + 0.12 * (P.fbm2(X / 9.0 + 1.3, Y / 9.0 + 4.2, 9, 2) - 0.5)
    mid = 52.0 * RADIUS / 194.0
    thr = np.full(X.shape, 0.69)
    thr = np.where(rad < mid, 0.50 + 0.10 * (rad / mid), thr)  # the middle is worn most
    ring = np.abs(rad - RADIUS * SPAWN_SHARE)
    thr = np.where(ring < 14.0, np.minimum(thr, 0.585 + 0.03 * ring / 14.0), thr)  # where rounds start
    dirt = (v > thr) & (rad < RADIUS - 12.0)
    # no two patches meeting only at a corner (one clean outline round every patch): fill such corners in
    for _ in range(64):
        a, b, c, d = dirt[:-1, :-1], dirt[1:, :-1], dirt[:-1, 1:], dirt[1:, 1:]
        pinch = (a & d & ~b & ~c) | (b & c & ~a & ~d)
        if not pinch.any():
            break
        for sl in ((slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None)), (slice(1, None), slice(1, None))):
            dirt[sl] |= pinch
    else:
        raise SystemExit("the dirt mask still has patches meeting at a corner after 64 passes")
    return n, dirt, X, Y, rad


DIRT_N, DIRT_MASK, DIRT_X, DIRT_Y, DIRT_RAD = _dirt_mask()
# the pond's cells, and the dirt the floor shows round it. DIRT_MASK itself stays as it was: the flowers' draws read it,
# so the approved layout is the same everywhere but at the pond
POND_MASK = (pond_rho(DIRT_X, DIRT_Y) < 1.0) if POND_ON else np.zeros_like(DIRT_MASK)
FLOOR_DIRT = DIRT_MASK & ~POND_MASK
for _ in range(64):  # no two holes in the green meeting only at a corner: a pinched corner's empty cells become dirt
    _hole = FLOOR_DIRT | POND_MASK
    _a, _b, _c, _d = _hole[:-1, :-1], _hole[1:, :-1], _hole[:-1, 1:], _hole[1:, 1:]
    _pinch = (_a & _d & ~_b & ~_c) | (_b & _c & ~_a & ~_d)
    if not _pinch.any():
        break
    for _sl in ((slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None)), (slice(1, None), slice(1, None))):
        FLOOR_DIRT[_sl] |= _pinch
    FLOOR_DIRT &= ~POND_MASK
else:
    raise SystemExit("the floor round the pond still has holes meeting at a corner after 64 passes")


def on_floor_dirt(x, y):
    """Is this point (Blender x, y) on a dirt cell of the floor as built (with the pond)?"""
    i, j = int(math.floor(x / CELL)) + DIRT_N, int(math.floor(y / CELL)) + DIRT_N
    return 0 <= i < 2 * DIRT_N and 0 <= j < 2 * DIRT_N and bool(FLOOR_DIRT[i, j])


def on_dirt(x, y):
    """Is this point (Blender x, y) on a dirt cell?"""
    i, j = int(math.floor(x / CELL)) + DIRT_N, int(math.floor(y / CELL)) + DIRT_N
    return 0 <= i < 2 * DIRT_N and 0 <= j < 2 * DIRT_N and bool(DIRT_MASK[i, j])


def flat_material(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = tuple((c / 255.0) ** 2.2 for c in rgb) + (1.0,)
    p.inputs["Roughness"].default_value = 0.9
    return m


def _area_up(bm):
    return sum(f.calc_area() for f in bm.faces if f.normal.z > 0.5), sum(f.calc_area() for f in bm.faces if f.normal.z <= 0.5)


# THE CUT FLOOR (artpass-7, 2026-12-01; his "Yes, build it"): the floor's pieces come from meadow_floor.py (its
# docstring has the why): turf, trampled grass, earth, the earth's dark lip, and the pond's bank and bed as radial
# sheets, all on one plane with shared outlines. `--floor=cells` builds the floor as it was until then (the dirt on its
# 2-stud cells, the pond's cell sheets); the flowers still read the old dirt cells either way, so their layout stands.
FLOOR_CUT = "--floor=cells" not in sys.argv
_FLOOR = {}


def floor_piece(layer):
    """One piece of the cut floor as a bmesh (Blender x = x, y = -z), every face up."""
    if not _FLOOR:
        if os.path.dirname(_p) not in sys.path:  # this folder (Blender runs the file, it does not import from here)
            sys.path.insert(0, os.path.dirname(_p))
        import meadow_floor

        _FLOOR["mod"] = meadow_floor
        _FLOOR["shapes"] = meadow_floor.shapes()
    d = _FLOOR["shapes"][layer]
    ys = d.get("y")
    bm = bmesh.new()
    vs = [bm.verts.new((d["v"][2 * k], -d["v"][2 * k + 1], ys[k] if ys else 0.0)) for k in range(len(d["v"]) // 2)]
    flat = 0
    for k in range(0, len(d["t"]), 3):
        a, b, c = (vs[i].co for i in d["t"][k : k + 3])
        # the cut leaves a few triangles of no area (three points in a line after rounding to 0.001): they draw
        # nothing and are left out; a real triangle that looked down would stop the build
        if (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) < 1e-6:
            flat += 1
            continue
        bm.faces.new((vs[d["t"][k]], vs[d["t"][k + 1]], vs[d["t"][k + 2]]))
    bm.normal_update()
    assert all(f.normal.z > 0.5 for f in bm.faces), ("a face of the cut floor does not look up", layer)
    assert flat <= len(d["t"]) // 3 // 50, ("too many flat triangles in the cut floor", layer, flat)
    if flat:
        print(f"FLOOR piece {layer}: {flat} triangles of no area left out", flush=True)
    return bm


def surface_cut():
    """The fighting surface as meadow_floor.py cuts it: four flat meshes on one plane that never overlap. No texture
    and no UVs: each takes its flat colour and its Textures in Studio (the ground image, its fine tile, the studs)."""
    floor_piece("turf")
    MF = _FLOOR["mod"]
    area = {}
    # M4 (2026-12-11): the fuller stands are their own flat piece (Floor_Lush) once meadow_floor_lush.json exists
    layers = ("turf", "tramp", "earth", "lip") + (("lush",) if "lush" in _FLOOR["shapes"] else ())
    for layer in layers:
        part, key = MF.PIECES[layer][0].split("_", 1)[1], MF.PIECES[layer][1]
        bm = floor_piece(layer)
        up, down = _area_up(bm)
        assert down < 1e-6, (layer, down)
        area[layer] = up
        obj = make(f"Map_{NAME}_Floor", part, "turf", bm, "Map")
        obj.data.materials.append(flat_material(f"Map_{NAME}_Floor_{part}_Flat", MF.C[key]))
        PAINTED.append(obj)  # no baked paint: a flat colour
        print(f"FLOOR {obj.name}: {len(obj.data.polygons)} triangles", flush=True)
    n = 256
    disc = 0.5 * n * (RADIUS + FLOOR_OUT) ** 2 * math.sin(math.tau / n)
    rim = MF.pond_ring(1.0)
    pond_area = 0.5 * abs(float(np.sum(rim[:, 0] * np.roll(rim[:, 1], -1) - np.roll(rim[:, 0], -1) * rim[:, 1])))
    assert abs(sum(area.values()) + pond_area - disc) < 1.0, ("the cut floor does not add up", area, pond_area, disc)
    print(f"FLOOR radius {RADIUS}, cut: trampled {area['tramp'] / disc:.1%}, earth {(area['earth'] + area['lip']) / disc:.1%} of the floor", flush=True)
    DATA["floor"] = {"colour": list(GRASS_GAME), "material": "Grass"}  # the collider's (what footsteps and dust read)
    DATA["floor_studs"] = dict(FLOOR_STUDS, colours={f"Map_{NAME}_{MF.PIECES[k][0]}": list(MF.C[MF.PIECES[k][1]]) for k in layers})


def surface():
    if FLOOR_CUT:
        return surface_cut()
    """The floor as TWO flat meshes that share one plane and never overlap (so nothing can flicker): the dirt patches,
    and the green everywhere else out to the lip. No texture and no UVs: each is one flat colour set in Studio (so the
    owner can retune a colour without an upload), with the stud Texture over it."""
    # the dirt: its cells merged into as few flat faces as its outline allows
    def cells_mesh(mask):
        bm = bmesh.new()
        for i, j in zip(*np.nonzero(mask)):
            x0, y0 = float((i - DIRT_N) * CELL), float((j - DIRT_N) * CELL)
            bm.faces.new([bm.verts.new((x0 + dx, y0 + dy, 0.0)) for dx, dy in ((0, 0), (CELL, 0), (CELL, CELL), (0, CELL))])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
        bm.normal_update()
        return bm

    dm = cells_mesh(FLOOR_DIRT)
    # the green's holes: the dirt and the pond's basin together (the pond's own meshes fill its cells: pond())
    hm = cells_mesh(FLOOR_DIRT | POND_MASK)
    outline = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in hm.edges if len(e.link_faces) == 1]
    hm.free()
    bmesh.ops.triangulate(dm, faces=dm.faces[:])
    dm.normal_update()
    dirt_area, dirt_down = _area_up(dm)
    cells = int(FLOOR_DIRT.sum())
    pond_area = float(POND_MASK.sum()) * CELL * CELL
    assert dirt_down < 1e-6 and abs(dirt_area - cells * CELL * CELL) < 0.5, ("dirt mesh", dirt_area, dirt_down, cells)
    # the green: the whole circle, FLOOR_OUT past the edge (out to the lip's roll), with the dirt's outline cut out
    # of it: the very same corner points, so the two meshes meet without a crack
    gm = bmesh.new()
    n = 256
    r = RADIUS + FLOOR_OUT
    ring = [gm.verts.new((math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r, 0.0)) for i in range(n)]
    for i in range(n):
        gm.edges.new((ring[i], ring[(i + 1) % n]))
    at = {}

    def vert(co):
        k = (round(co.x, 3), round(co.y, 3))
        if k not in at:
            at[k] = gm.verts.new((co.x, co.y, 0.0))
        return at[k]

    for a, b in outline:
        gm.edges.new((vert(a), vert(b)))
    bmesh.ops.triangle_fill(gm, use_beauty=True, use_dissolve=False, edges=gm.edges[:], normal=(0.0, 0.0, 1.0))
    gm.normal_update()
    for f in gm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    gm.normal_update()
    grass_area, grass_down = _area_up(gm)
    disc = 0.5 * n * r * r * math.sin(math.tau / n)
    assert grass_down < 1e-6 and abs(grass_area + dirt_area + pond_area - disc) < 1.0, ("floor does not add up", grass_area, dirt_area, pond_area, disc)
    for part, bm, rgb in (("Grass", gm, GRASS), ("Dirt", dm, DIRT)):
        obj = make(f"Map_{NAME}_Floor", part, "turf", bm, "Map")
        obj.data.materials.append(flat_material(f"Map_{NAME}_Floor_{part}_Flat", rgb))
        PAINTED.append(obj)  # no baked paint: a flat colour
        print(f"FLOOR {obj.name}: {len(obj.data.polygons)} triangles", flush=True)
    print(f"FLOOR radius {RADIUS}: dirt {cells} cells, {dirt_area / disc:.1%} of the floor; pond {int(POND_MASK.sum())} cells "
          f"(dirt as drawn {int(DIRT_MASK.sum())})", flush=True)
    DATA["floor"] = {"colour": list(GRASS_GAME), "material": "Grass"}  # the collider's (what footsteps and dust read)
    DATA["floor_studs"] = dict(FLOOR_STUDS, colours={f"Map_{NAME}_Floor_Grass": list(GRASS_GAME), f"Map_{NAME}_Floor_Dirt": list(DIRT_GAME)})


# --- THE RIM (artpass-3, 2026-11-30; the owner's pick B from `Arena art pass - piece 3 sheets/`) ------------------------
# His brief: "let the turf roll over the edge into a slim soil layer, a few rooted cracks and large interlocking rock
# planes. Put roots where living soil could hold them." Built here, used by edge() and crag():
#   - THE TURF (Lip): the roll at the floor's edge is the one it was (the same chamfer, the same line, 0.45 past the
#     collider at most); below it the hem hangs in rounded tongues with short stretches between, never shorter than the
#     old lip's shortest (2.6) nor longer than its longest (5.0), so the life's vines and lip flowers sit where they sat.
#   - THE SOIL: one slim painted band between the turf's hem and the rock's top, deep only in the cracks.
#   - THE ROCK's first ring: large slabs that interlock (keystones: one wider at its top, the next at its foot), each a
#     few broad planes, their tops stepped. 12 CRACKS, exactly where the life's 12 hanging roots are (RIM_ROOTS), so
#     each root hangs out of a soil-filled crack and nothing of the life moves.
#   - BELOW the first ring: the boulders as they were (his pick: B, over A the whole hang rebuilt), see crag().
# No slab reaches past the old rock's own silhouette (RIM_HULL) or past the soil's face: no new ledge.
RIM_ROOTS = [(180.082, -6.515), (153.532, -94.34), (76.396, -163.204), (-16.648, -179.429), (-99.962, -149.932), (-160.696, -81.54),
             (-180.198, -0.905), (-146.79, 104.522), (-87.963, 157.272), (9.194, 179.965), (91.054, 155.503),
             (158.643, 85.466)]  # arena-local (x, z) of the life's roots (meadow_life.py's HANGS, as exported: life.json "rim")
# the old rock's silhouette before artpass-3 (meadow_r5, what was in the game): the furthest any of it reached at or
# below a height, in 2-stud steps from -90 up (measured by artpass/ap_rim.py's BEFORE, rim_hull.json)
RIM_HULL = (-90.0, 2.0, [164.795, 164.795, 165.743, 165.743, 169.422, 169.831, 169.831, 169.831, 169.831, 169.831, 169.831, 169.986,
                         170.038, 170.038, 175.446, 175.446, 175.446, 175.446, 176.468, 176.468, 176.806, 176.806, 176.806, 177.653,
                         177.653, 180.201, 180.201, 180.201, 180.201, 180.201, 180.201, 180.293, 180.293, 180.293, 180.293, 180.293,
                         180.293, 180.293, 180.293, 180.293, 180.293, 180.293, 180.293, 180.293, 180.293, 180.293, 180.293])
RIM_REACH = 0.1  # no rock further past the circle than the soil's face (crag()'s LIP_REACH, FLOOR_OUT)
RIM_UP = Vector((0.0, 0.0, 1.0))
RIM_UV_ROWS = 16
assert A == B, "the rim's plan is written for Map 1's circle"
RIM_S = sorted((math.atan2(z, x) % math.tau) * RADIUS for x, z in RIM_ROOTS)  # the cracks, as arc lengths (oval(t))


def rim_dist(s, c):
    """Signed distance along the rim from c to s (it wraps)."""
    return (s - c + PERIM / 2) % PERIM - PERIM / 2


def rim_crack(s):
    return min(abs(rim_dist(s, c)) for c in RIM_S)


def rim_frame(s, inset=0.0):
    """At arc length s: the point on the circle moved `inset` inward (Blender, z = 0), the tangent (toward growing
    s) and the outward normal."""
    x, z, nx, nz = oval(t_at(s), inset)
    return Vector((x, -z, 0.0)), Vector((-nz, -nx, 0.0)), Vector((nx, -nz, 0.0))


def rim_cut(bm, co, no):
    """Keeps what is behind the plane (the side its normal points away from) and closes the cut."""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=Vector(no).normalized(), clear_outer=True)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)


def rim_hull_r(z):
    z0, step, r = RIM_HULL
    return r[max(0, min(len(r) - 1, int((z - z0) / step)))]


def rim_keep_in(bm):
    """Pulls a rock in until every vertex is inside the old silhouette (and no further out than the soil's face):
    each step moves it along the worst vertex's own radius; a rock too broad for its place is narrowed."""
    for step in range(40):
        over, v = max(((math.hypot(u.co.x, u.co.y) - min(rim_hull_r(u.co.z), RADIUS + RIM_REACH), u) for u in bm.verts), key=lambda t: t[0])
        if over <= 0.0:
            return
        if step % 8 == 7:
            mid = sum((u.co for u in bm.verts), Vector()) / len(bm.verts)
            bmesh.ops.scale(bm, vec=(0.9, 0.9, 1.0), space=Matrix.Translation(-mid), verts=bm.verts[:])
            continue
        bmesh.ops.translate(bm, vec=-Vector((v.co.x, v.co.y, 0.0)).normalized() * (over + 0.03), verts=bm.verts[:])
    raise RuntimeError("a rim slab would not fit inside the old silhouette")


def rim_plan():
    """The first ring: a crack at every root, two to four slabs between cracks, their joints leaning one way then
    the other (so each slab is a keystone)."""
    rng = random.Random(311)
    slabs = []
    sign = 1
    for i, c in enumerate(RIM_S):
        nxt = RIM_S[(i + 1) % len(RIM_S)] + (PERIM if i == len(RIM_S) - 1 else 0.0)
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


RIM_SLABS = rim_plan()


def rim_rock_top(s):
    """The first ring's top under arc length s (the lower of two slabs at a joint, so the soil covers both)."""
    best = -4.5
    for sl in RIM_SLABS:
        a = sl["j0"]["s"]
        w, u = (sl["j1"]["s"] - a) % PERIM, (s - a) % PERIM
        if u <= w + 1.2 or u >= PERIM - 1.2:
            best = min(best, sl["top"])
    return best


def rim_lobe(s):
    """Broad variation round the island (0 to 1): where the slabs hang lower, where they are slight."""
    t = s / PERIM * math.tau
    return max(0.0, min(1.0, 0.5 + 0.34 * math.sin(3 * t + 0.7) + 0.22 * math.sin(5 * t + 2.9) + 0.1 * math.sin(11 * t + 1.3)))


def rim_strip(rows_at, stations):
    """A band round the rim: rows_at(i) -> [(inset, height), ...] at stations[i]; quads between neighbours, facing out."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    loops, profs = [], []
    for i, s in enumerate(stations):
        t = t_at(s)
        profs.append(rows_at(i))
        loops.append([bm.verts.new(W(*oval(t, w)[:2], h)) for w, h in profs[-1]])
    n = len(loops)
    # ITS OWN TEXTURE LAYOUT (art_paint.py KEEP_UV): the band is 1,131 studs long and a few tall, and the baker's
    # automatic unwrap gave it about a pixel a stud (paint on it came out as blurred blocks: SYMPTOMS). Cut into
    # RIM_UV_ROWS lengths laid one over another: about 14 px a stud along and 9 across, in the same 1024 px image.
    steps = [max(0.5, math.dist(p, q)) for p, q in zip(profs[0], profs[0][1:])]
    vs = [sum(steps[:r]) / sum(steps) for r in range(len(steps) + 1)]
    per = -(-n // RIM_UV_ROWS)
    for i in range(n):
        j = (i + 1) % n
        row = i // per
        i0, i1 = row * per, min(n, row * per + per)
        s0 = stations[i0]
        s1 = stations[i1 % n] + (PERIM if i1 == n else 0.0)
        sj = stations[j] + (PERIM if j == 0 else 0.0)
        u0, u1 = 0.004 + 0.992 * (stations[i] - s0) / (s1 - s0), 0.004 + 0.992 * (sj - s0) / (s1 - s0)
        vb, vh = (row + 0.06) / RIM_UV_ROWS, 0.88 / RIM_UV_ROWS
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
        if rng.random() < 0.45 and rim_crack(s) > 9.0 and rim_crack(s + 8.0) > 5.0 and room > 18.0:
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
    # a point out of order folds the band over itself (seen as dark triangles in the bake, artpass-3)
    assert all(b[0] - a[0] > 0.3 for a, b in zip(knots, knots[1:])), "the hem's points must run one way round the rim"
    assert all(2.6 <= k[1] <= 5.0 for k in knots), "the hem left the old lip's range: the life's vines would not be seated"

    def lip_rows(i):
        _s, dep, tuck = knots[i]
        # THE DARK LINE (suite-1c review): the first three rows ARE the roll as it was. The floor reaches FLOOR_OUT
        # past the circle and the roll starts exactly at the floor's edge, 0.02 under it (no flat strip, no groove);
        # its top runs on only 0.3 under the floor, and bake_paint_lit_edges repaints that hidden strip light so
        # nothing dark can bleed out. 0.45 past the collider's edge at most, so a fighter never seems to stand on
        # grass and fall.
        return [(0.19, -0.02), (-FLOOR_OUT, -0.02), (-0.45, -0.37), (-0.45, -2.3), (-0.45 + tuck, -dep), (0.2, -dep + 0.1)]

    add("Lip", "Grass", "leaf_lip", rim_strip(lip_rows, [k[0] for k in knots]))

    # the soil: a face just behind the lip's, its foot on the rock's top; deep only in the cracks
    marks = set()
    s = 0.0
    while s < PERIM:
        marks.add(round(s, 2))
        s += 2.6
    for sl in RIM_SLABS:
        j = sl["j0"]
        if j["crack"]:
            marks.update(round((j["s"] + d) % PERIM, 2) for d in (-2.6, -1.5, -0.6, 0.0, 0.6, 1.5, 2.6))
        else:
            marks.update(round((j["s"] + d) % PERIM, 2) for d in (-1.2, 1.2))
    marks = sorted(marks)
    marks = [m for i, m in enumerate(marks) if i == 0 or m - marks[i - 1] > 0.5]
    jit = [(rng.uniform(0.02, 0.18), rng.uniform(-0.06, 0.18)) for _ in marks]

    def soil_rows(i):
        s_ = marks[i]
        d = rim_crack(s_)
        foot = rim_rock_top(s_) - 0.6
        face, mid = jit[i]
        if d < 2.7:  # the crack: soil runs down between the slabs, its face a little forward so the root sits in it
            k = 1.0 - d / 2.7
            foot = min(foot, -6.9 - 3.6 * k * k * (3 - 2 * k))
            face, mid = 0.0, -0.05
        return [(face, -0.6), (mid, -3.1), (face + 0.04, foot), (6.0, foot)]

    add("Soil", "Earth", "stone_soil", rim_strip(soil_rows, marks))


def rim_slab(rng, sl):
    """One slab of the first ring, cut from a block by broad planes: its face (receding going down), two returns back
    to its joints, an undercut, its two joints (a crack's side or a keystone's), sometimes one more off a corner."""
    j0, j1 = sl["j0"], sl["j1"]
    s0 = j0["s"]
    w = rim_dist(j1["s"], s0) % PERIM
    sc = s0 + w / 2
    h, d = rng.uniform(30.0, 40.0) + 14.0 * rim_lobe(sc), rng.uniform(15.0, 21.0)
    P0, T, O = rim_frame(sc, sl["inset"])
    P0 = P0 + RIM_UP * sl["top"]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    rot = Matrix((T, O, RIM_UP)).transposed().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(P0 - O * (d / 2) - RIM_UP * (h / 2)) @ rot @ Matrix.Diagonal((w + 40.0, d + 24.0, h + 30.0, 1.0)), verts=bm.verts[:])
    rim_cut(bm, P0, RIM_UP)
    rim_cut(bm, P0 - O * d, -O)
    lean, yaw = math.radians(rng.uniform(4.0, 11.0)), math.radians(rng.uniform(-5.0, 5.0))
    rim_cut(bm, P0, (O * math.cos(yaw) + T * math.sin(yaw)) * math.cos(lean) - RIM_UP * math.sin(lean))
    for side in (-1, 1):
        f, c, l2 = rng.uniform(0.16, 0.32), math.radians(rng.uniform(12.0, 24.0)), math.radians(rng.uniform(2.0, 14.0))
        rim_cut(bm, P0 + T * (side * w * f), (O * math.cos(c) + T * (side * math.sin(c))) * math.cos(l2) - RIM_UP * math.sin(l2))
    q = math.radians(rng.uniform(26.0, 44.0))
    rim_cut(bm, P0 - RIM_UP * (h * rng.uniform(0.38, 0.6)), O * math.cos(q) - RIM_UP * math.sin(q) + T * rng.uniform(-0.25, 0.25))
    for j, side in ((j0, -1), (j1, 1)):
        Pj = rim_frame(j["s"])[0] + RIM_UP * sl["top"]
        if j["crack"]:
            k = math.tan(j["lean"]) - side * j["hw"] / j["deep"]  # each side leans toward the crack's middle going down
            rim_cut(bm, Pj + T * (-side * j["hw"]), T * side - RIM_UP * (side * k) + O * (side * 0.06))
        else:
            rim_cut(bm, Pj + T * (side * 0.35), T * side - RIM_UP * (side * j["k"]) + O * (side * j["tw"]))
    if rng.random() < 0.6:  # one more broad plane off an upper corner, so no two slabs share an outline
        side = rng.choice((-1, 1))
        rim_cut(bm, P0 + T * (side * w * rng.uniform(0.2, 0.4)) - RIM_UP * (h * rng.uniform(0.12, 0.3)),
                (O * 0.75 + T * (side * 0.5)) * math.cos(0.5) + RIM_UP * math.sin(0.5) * -1.0)
    rim_cut(bm, P0 - RIM_UP * h - O * (d * 0.3), -RIM_UP + T * rng.uniform(-0.3, 0.3) + O * rng.uniform(0.2, 0.55))
    rim_keep_in(bm)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts[:], edges=bm.edges[:])
    # its top (under the soil) and its back (inside the island) are never seen: not built
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(RIM_UP) > 0.96 or f.normal.dot(-O) > 0.96], context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return bm


# --- the edge and the island under it -----------------------------------------------------------------------------
def edge():
    # the turf and the soil (artpass-3: rim_lip_soil above; until then two course()s of blocks, git 6d75ea6)
    rim_lip_soil()
    # hidden fill so no joint shows sky
    core = bmesh.new()
    n = 96
    top = [core.verts.new(W(*oval(i / n * math.tau, 2.0)[:2], -0.3)) for i in range(n)]
    bot = [core.verts.new(W(*oval(i / n * math.tau, 26.0)[:2], -36.0)) for i in range(n)]
    if POND_ON:
        # the core's top is 0.3 under the floor: under the pond it would fill the basin (found on the pond sheet,
        # 2026-11-26), so it has a pit there, rim at the pond's bank, floor below the bed; it stays a closed mesh
        ring = pond_outline(1.0, 48)
        hi = [core.verts.new((x, y, -0.3)) for x, y in ring]
        lo = [core.verts.new((x, y, -POND["depth"] - 0.4)) for x, y in ring]
        rim = [core.edges.new((top[i], top[(i + 1) % n])) for i in range(n)]
        rim += [core.edges.new((hi[k], hi[(k + 1) % len(hi)])) for k in range(len(hi))]
        bmesh.ops.triangle_fill(core, use_beauty=True, use_dissolve=False, edges=rim, normal=(0.0, 0.0, 1.0))
        for k in range(len(hi)):
            m = (k + 1) % len(hi)
            core.faces.new((hi[k], hi[m], lo[m], lo[k]))
        core.faces.new(lo)
    else:
        core.faces.new(top)
    core.faces.new(list(reversed(bot)))
    for i in range(n):
        j = (i + 1) % n
        core.faces.new((top[i], bot[i], bot[j], top[j]))
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    add("Core", "Stone", "stone_rock", core)


# --- painted edge light (suite-1c review: the arena's rock and soil edges had none). Real bevels tripled the crag's
# triangles (21k -> 62k) and the shared baker barely lit them, so the light is PAINTED instead: after the shared
# bake, every pixel within EDGE_W studs of a convex crease is mixed toward the key's lit colour. No triangles added.
# Meadow only: this wraps the baker in this Blender process, never the shared file.
EDGE_LIT = ("_Crag_", "Map_Meadow_Soil_", "_Lip_")  # the arena's own edge, seen up close; the far islands keep the plain bake
EDGE_W = 1.2  # studs over which the light fades from a crease
EDGE_K = 0.5  # how far toward the lit colour a crease goes
_shared_bake = K["bake_paint"]


def bake_paint_lit_edges(obj, px):
    from mathutils.kdtree import KDTree

    _shared_bake(obj, px)
    if not any(s in obj.name for s in EDGE_LIT):
        return
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    pts = []
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle_signed(0.0) < math.radians(25):  # convex creases only
            continue
        a, b = e.verts[0].co, e.verts[1].co
        n = max(1, int((b - a).length / 0.3))
        pts.extend(a.lerp(b, i / n) for i in range(n + 1))
    bm.free()
    if not pts:
        return
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    img = bpy.data.images.new("bake_edge_position", px, px, float_buffer=True)
    S._bake_into(obj, img, "EMIT", "Position")
    pos = ((S._pixels(img)[..., :3].astype(np.float64) - 0.5) * 4000.0).reshape(-1, 3)
    bpy.data.images.remove(img)
    d = np.full(len(pos), 1e9)
    for i in np.nonzero(np.abs(pos).max(axis=1) < 1900.0)[0]:  # empty pixels decode to -2000
        d[i] = kd.find(pos[i])[2]
    lit = np.clip(1.0 - d / EDGE_W, 0.0, 1.0) ** 1.5 * EDGE_K
    if "_Lip_" in obj.name:  # the lip's top hidden under the floor: lit colour, so no occlusion bleeds out
        rho = np.sqrt((pos[:, 0] / (A + FLOOR_OUT)) ** 2 + (pos[:, 1] / (B + FLOOR_OUT)) ** 2)
        lit = np.where((rho < 1.0) & (pos[:, 2] > -0.1), 1.0, lit)
    tex = next(nd.image for nd in obj.data.materials[0].node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image)
    buf = np.empty(px * px * 4, dtype=np.float32)
    tex.pixels.foreach_get(buf)
    buf = buf.reshape(-1, 4)
    light = P.linear_to_srgb(np.asarray(PAL[obj["kit_key"]][1], dtype=np.float64))  # the PNG holds sRGB
    buf[:, :3] = buf[:, :3] * (1.0 - lit[:, None]) + light[None, :] * lit[:, None]
    tex.pixels.foreach_set(buf.ravel())
    tex.save()
    print(f"EDGE LIGHT {obj.name}: {len(pts)} crease points, {int((lit > 0.05).sum())} px lit", flush=True)


K["bake_paint"] = bake_paint_lit_edges

# --- the art pass (artpass-2, 2026-11-30): TINTS and painted DETAILS, for the meshes that ask for them (the mill's
# cloth, its timber boss, the plaster under the eave). art_paint.py is the suite's own copy of the shared baker with
# those two hooks; the lobby's baker is untouched, and every mesh nothing names keeps the baker above.
_art_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art_paint.py")
exec(compile(open(_art_file, encoding="utf-8").read(), _art_file, "exec"))
# a mesh a tint or a detail names is painted by bake_paint_art, every other by the baker it had; the rim's edge light
# (bake_paint_lit_edges) then runs on either (artpass-3: the rim has details AND keeps its edge light; the mill's and
# the pond's meshes are not in EDGE_LIT, so they come out as they did)
_plain_bake = _shared_bake
_shared_bake = lambda obj, px: (bake_paint_art if art_wants(obj) else _plain_bake)(obj, px)  # noqa: E731, F821
K["bake_paint"] = bake_paint_lit_edges


# --- the rim's paint (artpass-3; his pick B): what stays inside a face ------------------------------------------------
def _rim_band_base(c, seed):
    """A band's colour from its base alone: the shared painter's tone per facet would give every triangle of the band
    its own shade."""
    x, y, z = c["x"], c["y"], c["z"]
    col = c["base"] * (1.0 + 0.14 * (P.fbm3(x * 0.11, y * 0.11, z * 0.3, seed, 2) - 0.5))[..., None]
    return P.mix(col, c["dark"], 0.5 * np.clip(-c["N"][..., 2], 0.0, 1.0))  # its underside


def _rim_lip_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    down = np.clip((-z - 0.4) / 4.4, 0.0, 1.0)
    blades = P.fbm3(x * 2.4, y * 2.4, z * 0.14, 7, 2)  # stretched down the face: blades of grass
    col = P.mix(_rim_band_base(c, 5), c["light"], 0.55 * (1.0 - down) ** 2)  # the sunlit roll
    col = P.mix(col, c["dark"], 0.42 * down * (0.5 + 0.9 * P.smoothstep(0.44, 0.6, blades)))  # darker toward the hem
    return P.mix(col, c["light"], 0.3 * P.smoothstep(0.58, 0.72, blades) * (1.0 - 0.6 * down))


def _rim_soil_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    humus = P.smoothstep(-5.4, -3.0, z)
    col = P.mix(_rim_band_base(c, 9), c["dark"], 0.55 * humus)  # dark and cool under the turf, warm below
    wob = 0.5 * (P.fbm3(x * 0.16, y * 0.16, 0.0, 12, 2) - 0.5)
    seam = np.exp(-(((z + 4.75 - wob) / 0.16) ** 2))  # one pale line of subsoil, wandering a little
    col = P.mix(col, c["light"], 0.4 * seam)
    return P.mix(col, c["light"], 0.2 * (1.0 - humus) * P.fbm3(x * 0.2, y * 0.2, z * 0.5, 12, 2))


def _rim_rock_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    deep = 1.0 - P.smoothstep(-120.0, -18.0, z)
    col = P.mix(c["col"], P.fill(z.shape, PAL["stone_deep"][2]), 0.42 * deep)  # cooler and deeper the lower it hangs
    stain = P.smoothstep(-12.5, -4.5, z) * (0.35 + 0.65 * P.fbm3(x * 0.3, y * 0.3, z * 0.05, 44, 2))
    return P.mix(col, P.fill(z.shape, PAL["stone_soil"][0]), 0.5 * stain)  # damp soil washed down from the band


def _rim_deep_paint(c):
    low = 1.0 - P.smoothstep(-210.0, -90.0, c["z"])
    return P.mix(c["col"], c["dark"], 0.3 * low)


DETAILS.append(("_Lip_", _rim_lip_paint))  # noqa: F821
DETAILS.append((f"Map_{NAME}_Soil_", _rim_soil_paint))  # noqa: F821
DETAILS.append(("_Crag_Rock", _rim_rock_paint))  # noqa: F821
DETAILS.append(("_Crag_Deep", _rim_deep_paint))  # noqa: F821
KEEP_UV.extend(("_Lip_", f"Map_{NAME}_Soil_"))  # noqa: F821  the two bands bring their own layout (rim_strip)

LIP_REACH = FLOOR_OUT  # how far past the oval a rock may reach: no further out than the soil's face


def crag():
    # THE FIRST RING (artpass-3, his pick B): the interlocking slabs, in a mesh (and so a whole texture) of their own:
    # Crag_Rock_1 is the rock a fighter sees at arm's length; every rock below goes to Crag_Rock_2 and Crag_Deep
    slab_rng = random.Random(53)
    for sl in RIM_SLABS:
        add("Crag", "Rock", "stone_rock", rim_slab(slab_rng, sl))
    BAGS[("Crag", "Rock", "stone_rock", "Map", "")].append([bmesh.new(), 0])
    rng = random.Random(53)

    def rock(key, x, z, foot, size, top=None, lean=0.0, cuts=None, clamp_t=None):
        c = chunk(size, rng, cuts=cuts or rng.randint(11, 16), bevel=0.0)
        if top is not None:
            flat_top(c, top - foot)
        m = Matrix.Translation(W(x, z, foot)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z") @ Matrix.Rotation(lean, 4, "Y")
        if clamp_t is not None:
            # never past the lip (suite-1c review: first-ring rocks bulged out on the west): pull the rock in
            # along the oval's normal until its outermost point is at most LIP_REACH past the edge
            ox, oz, nx, nz = oval(clamp_t, 0.0)
            reach = max(((m @ v.co).x - ox) * nx + (-(m @ v.co).y - oz) * nz for v in c.verts)
            if reach > LIP_REACH:
                m = Matrix.Translation(W(-nx * (reach - LIP_REACH), -nz * (reach - LIP_REACH), 0.0)) @ m
        if top is not None:  # the old first ring (the flat-topped one): drawn, so every rock below is the one it was, not kept
            c.free()
            return
        add("Crag", key.split("_")[1].capitalize(), key, c, m)

    # jumbled, overlapping bands: sizes from half to one and a half, spacing under a rock's width, each rock's height
    # and lean its own, some tall slabs among them
    for inset, top, size, key, spacing, flat in (
        (6.0, -6.5, (26, 22, 26), "stone_rock", 13.0, True),
        (22.0, -30.0, (36, 32, 40), "stone_rock", 17.0, False),
        (42.0, -60.0, (44, 40, 48), "stone_rock", 21.0, False),
        (66.0, -94.0, (50, 46, 56), "stone_deep", 26.0, False),
    ):
        n = int(PERIM * (1 - inset / 200.0) / spacing)
        for k in range(n):
            t = t_at((k + rng.uniform(-0.4, 0.4)) / n * PERIM)
            x, z, _, _ = oval(t, inset + rng.uniform(-3, 7))
            big = rng.uniform(0.5, 1.5) if rng.random() < 0.8 else rng.uniform(0.35, 0.5)
            sz = [s * big * rng.uniform(0.8, 1.2) for s in size]
            if not flat and rng.random() < 0.18:  # a tall slab
                sz = [sz[0] * 0.6, sz[1] * 0.75, sz[2] * 1.7]
            drop = rng.uniform(-0.25, 0.25) * size[2]
            rock(key, x, z, top - sz[2] * (0.75 if flat else 0.55) + (0 if flat else drop), tuple(sz),
                 top=top if flat else None, lean=0.0 if flat else rng.uniform(-0.22, 0.22),
                 clamp_t=t)  # every ring: nothing past the lip, so no rock reads as a ledge
    for x, z, foot, size, key in (
        (0, 0, -160, (96, 84, 84), "stone_rock"),
        (-48, 22, -140, (72, 66, 62), "stone_rock"),
        (52, -20, -136, (70, 62, 60), "stone_deep"),
        (0, 0, -214, (54, 48, 74), "stone_deep"),
        (-20, -10, -186, (60, 56, 50), "stone_deep"),
    ):
        rock(key, x, z, foot, size, cuts=14)
    core = bmesh.new()
    n = 64
    rings = [(24.0, -34.0), (60.0, -70.0), (110.0, -120.0), (150.0, -150.0)]
    loops = [[core.verts.new(W(*oval(i / n * math.tau, inset)[:2], h)) for i in range(n)] for inset, h in rings]
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            core.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    add("Core", "Stone", "stone_rock", core)


# --- THE POND's pieces (POND at the top; the look is pond_options.py's C, the same draws, so the same layout) ---------
# the lily pads', pebbles' and reeds' palette: one image (one draw a mesh), a 64 px cell per colour; the first two rows
# print one stud in the cell's middle (on a squarish block face, as the flowers do), the last two are plain (long faces:
# a stud stretched up a 5-stud stalk would read as a smear)
POND_DECO = [(86, 172, 80), (124, 198, 98), (255, 150, 190), (255, 206, 60),  # pad, pad lit, bloom, yolk
             (70, 150, 74), (96, 172, 84), (58, 128, 66), (122, 84, 60),  # reeds (three greens), cattail
             (150, 156, 176), (184, 188, 200), (128, 134, 156),  # pebbles
             (255, 244, 214)]  # a cream bloom (artpass-2): cell 11 and its plain twin 27, the image stays 512 x 256
POND_WADE = (5.0, 3.0)  # the review's wading fighter (the pads keep clear of it, as on the sheet)
POND_RIM = []  # the bank's rim for the collider, arena-local Roblox (x, height, z)
POND_TRIS = []  # the bowl's collider triangles, the same axes


def _pond_palette(path):
    f = _stud_factor(32)
    img = np.zeros((256, 512, 3))
    for k, rgb in enumerate(POND_DECO):
        for cell, studded in ((k, True), (16 + k, False)):
            cx, cy = cell % 8, cell // 8
            c = np.broadcast_to(P.rgb(*rgb), (64, 64, 3)).copy()
            if studded:
                c[16:48, 16:48] = c[16:48, 16:48] * f[..., None]
            img[cy * 64 : cy * 64 + 64, cx * 64 : cx * 64 + 64] = c
    P.save_png(path, np.clip(img, 0, 1))


def pond():
    if not POND_ON:
        return
    basin = {(int(i) - DIRT_N, int(j) - DIRT_N) for i, j in zip(*np.nonzero(POND_MASK))}
    wet = {c for c in basin if float(pond_bed(c[0] * CELL + CELL / 2, c[1] * CELL + CELL / 2)) > POND["water"]}
    shore = basin - wet
    rho_w = pond_water_rho()

    def cells_at(x, y):
        """The cells whose closed square holds the point."""
        xs = {math.floor(x / CELL)} | ({round(x / CELL) - 1} if abs(x / CELL - round(x / CELL)) < 1e-6 else set())
        ys = {math.floor(y / CELL)} | ({round(y / CELL) - 1} if abs(y / CELL - round(y / CELL)) < 1e-6 else set())
        return [(int(i), int(j)) for i in xs for j in ys]

    def z(x, y):
        """The bed's height (Core/Pond's bowl), exactly 0 on the basin's outline so it meets the floor."""
        if any(c not in basin for c in cells_at(x, y)):
            return 0.0
        return -float(pond_bed(x, y))

    def sheet(cells):
        """The cells as one surface on a 1-stud grid, the bowl's height at each corner."""
        bm = bmesh.new()
        vs = {}

        def v(x, y):
            k = (round(x, 3), round(y, 3))
            if k not in vs:
                vs[k] = bm.verts.new((x, y, z(x, y)))
            return vs[k]

        for i, j in cells:
            for a in range(2):
                for b in range(2):
                    x0, y0 = i * CELL + a, j * CELL + b
                    bm.faces.new([v(x0, y0), v(x0 + 1, y0), v(x0 + 1, y0 + 1), v(x0, y0 + 1)])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        return bm

    made = {}
    for part, cells, rgb in (("PondShore", shore, POND_SAND), ("PondBed", wet, POND_WET)):
        # the cut floor (artpass-7): the bank and the bed are RADIAL sheets from the bank's own smooth rim (rings of
        # constant height: the waterline is a smooth oval; it crossed the cell sheet in a pale sawtooth)
        obj = make(f"Map_{NAME}_Floor", part, "turf", floor_piece("shore" if part == "PondShore" else "bed") if FLOOR_CUT else sheet(cells), "Map")
        obj.data.materials.append(flat_material(f"Map_{NAME}_Floor_{part}_Flat", rgb))
        PAINTED.append(obj)
        made[part] = len(obj.data.polygons)
    # the water: a flat surface at the waterline along a smooth shore, thick to below the bed (never paper-thin).
    # artpass-2 (his A, 2026-11-30, "smooth bands"): THREE flat colours on one plane that never overlap: a darker
    # centre, the water, a pale shallow lip along the shore. The outline, the waterline and the depth are as before;
    # the lip's piece carries the wall and the underside. Flat colours: he can retune them in Studio, no upload.
    n_out, n_in = 160, 80
    outer = pond_outline(rho_w * 1.01, n_out)
    lip_in = pond_outline(rho_w * POND_BANDS[1], n_in)
    deep_out = pond_outline(rho_w * POND_BANDS[0], n_in)
    zt, zb = -POND["water"], -POND["depth"] - 0.1

    def water_piece(part, rgb, bm):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        assert all(f.normal.z > 0.99 for f in bm.faces if abs(f.calc_center_median().z - zt) < 1e-4), part  # tops face up
        obj = make(f"Map_{NAME}_Pond", part, "stone_slate", bm, "Map")
        obj.data.materials.append(flat_material(f"Map_{NAME}_Pond_{part}_Flat", rgb))
        PAINTED.append(obj)
        made[part] = len(obj.data.polygons)

    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, zt)) for x, y in deep_out])
    water_piece("WaterDeep", POND_WATER_DEEP, bm)
    bm = bmesh.new()
    d = [bm.verts.new((x, y, zt)) for x, y in deep_out]
    lp = [bm.verts.new((x, y, zt)) for x, y in lip_in]
    for k in range(n_in):
        m = (k + 1) % n_in
        bm.faces.new((d[k], lp[k], lp[m], d[m]))
    water_piece("Water", POND_WATER, bm)
    bm = bmesh.new()
    lp = [bm.verts.new((x, y, zt)) for x, y in lip_in]
    top = [bm.verts.new((x, y, zt)) for x, y in outer]
    bot = [bm.verts.new((x, y, zb)) for x, y in outer]
    for k in range(n_in):  # one inner edge to two outer ones
        m = (k + 1) % n_in
        o0, o1, o2 = top[2 * k], top[2 * k + 1], top[(2 * k + 2) % n_out]
        bm.faces.new((lp[k], o0, o1))
        bm.faces.new((lp[k], o1, lp[m]))
        bm.faces.new((lp[m], o1, o2))
    bm.faces.new(list(reversed(bot)))
    for k in range(n_out):
        m = (k + 1) % n_out
        bm.faces.new((top[k], bot[k], bot[m], top[m]))
    water_piece("WaterLip", POND_WATER_LIP, bm)
    # the lily pads, blooms and pebbles (no shadows), the tall reeds (shadows): pond_options.py look C, the same draws
    bags = {}
    for name in ("Deco", "Reeds"):
        b = bmesh.new()
        bags[name] = (b, b.loops.layers.uv.new("UVMap"))

    def block(name, rgb, x, y, z0, sx, sy, sz):
        b, uvl = bags[name]
        k = POND_DECO.index(rgb)
        vs = [b.verts.new((x + dx * sx, y + dy * sy, z0 + dz * sz)) for dz in (0, 1) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for f, w, h in (((0, 1, 5, 4), sx, sz), ((1, 2, 6, 5), sy, sz), ((2, 3, 7, 6), sx, sz), ((3, 0, 4, 7), sy, sz), ((4, 5, 6, 7), sx, sy)):
            cell = k if max(w, h) <= 2.0 * min(w, h) else 16 + k
            u0, v0 = (cell % 8 * 64 + 16) / 512.0, (cell // 8 * 64 + 16) / 256.0
            face = b.faces.new([vs[q] for q in f])
            for lp, uv in zip(face.loops, ((u0, v0), (u0 + 0.0625, v0), (u0 + 0.0625, v0 + 0.125), (u0, v0 + 0.125))):
                lp[uvl].uv = uv

    rng = random.Random(1126)  # the sheet's seed
    w = POND["water"]
    u = 0.3
    # THE LILY PADS (artpass-2, 2026-11-30, shown on the pond edge sheet): four CLUSTERS at the margins beside the reed
    # clumps, open water between them; each leaf round with a V notch, a few turned off the grid; a bloom (rose or
    # cream) on each cluster's big leaf. Only the faces that can be seen are built. The old 11 scattered pads' random
    # draws are still made and thrown away, so the reeds and pebbles after them stand exactly where they were approved.
    _old = []  # the old pads' draws, thrown away, so the reeds and pebbles after them fall exactly where they did
    while len(_old) < 11:
        x, y = rng.uniform(-22, 22), rng.uniform(-16, 16)
        if float(pond_rho(x, y)) < rho_w * 0.86 and math.dist((x, y), POND_WADE) > 4.5 and all(math.dist((x, y), p) > 3.2 for p in _old):
            _old.append((x, y))
    for _k in _old:
        rng.randrange(4)

    def rblock(name, rgb, cx, cy, lx, ly, cr, sr, z0, s, sz, sides=(True, True, True, True)):
        b, uvl = bags[name]
        k = POND_DECO.index(rgb)
        vs = []
        for dz in (0, 1):
            for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                px_, py_ = lx + dx * s, ly + dy * s
                vs.append(b.verts.new((cx + px_ * cr - py_ * sr, cy + px_ * sr + py_ * cr, z0 + dz * sz)))
        faces = [((0, 1, 5, 4), s, sz), ((1, 2, 6, 5), s, sz), ((2, 3, 7, 6), s, sz), ((3, 0, 4, 7), s, sz)]
        for f, wd, h in [fc for fc, on in zip(faces, sides) if on] + [((4, 5, 6, 7), s, s)]:
            cell = k if max(wd, h) <= 2.0 * min(wd, h) else 16 + k
            u0, v0 = (cell % 8 * 64 + 16) / 512.0, (cell // 8 * 64 + 16) / 256.0
            face = b.faces.new([vs[q] for q in f])
            for lp, uv in zip(face.loops, ((u0, v0), (u0 + 0.0625, v0), (u0 + 0.0625, v0 + 0.125), (u0, v0 + 0.125))):
                lp[uvl].uv = uv

    def pad(cx, cy, R, leaf, notch, rot=0.0):
        """A round leaf of blocks with a V notch; only the faces that can be seen are built."""
        cx, cy = round(cx / u) * u, round(cy / u) * u
        cr, sr = math.cos(rot), math.sin(rot)
        n = int(R) + 1
        cells = set()
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                d = math.hypot(a, b)
                if d > R + 0.01:
                    continue
                if d > 0.9 and abs((math.atan2(b, a) - notch + math.pi) % math.tau - math.pi) < 0.42:
                    continue
                cells.add((a, b))
        for a, b in cells:
            rblock("Deco", leaf, cx, cy, a * u, b * u, cr, sr, -w - 0.04, u, 0.1,
                   sides=((a, b - 1) not in cells, (a + 1, b) not in cells, (a, b + 1) not in cells, (a - 1, b) not in cells))
        pads.append((cx, cy))
        return cx, cy

    def bloom(cx, cy, petal):
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            rblock("Deco", petal, cx, cy, a * u * 0.8, b * u * 0.8, 1.0, 0.0, -w + 0.06, u * 0.8, 0.2 if (a, b) != (0, 0) else 0.3)
        rblock("Deco", POND_DECO[3], cx, cy, 0.0, 0.0, 1.0, 0.0, -w + 0.36, 0.16, 0.14)

    def spot(th, rr):
        wob = 1.0 + sum(a * math.sin(kk * th + ph) for kk, a, ph in POND["wobble"])
        return math.cos(th) * POND["semiX"] * rr * wob, math.sin(th) * POND["semiY"] * rr * wob

    pads = []
    # (angle round the pond, bloom, how many leaves round the big one): beside the reed clumps, clear of the wader
    for ci, (th, petal, extra) in enumerate(((3.22, POND_DECO[2], 4), (5.12, POND_DECO[11], 4), (2.02, POND_DECO[11], 4), (0.5, POND_DECO[2], 2))):
        ax, ay = spot(th, rho_w * 0.7)
        ax, ay = pad(ax, ay, 3.6, POND_DECO[1], th + 2.3)
        bloom(ax + 0.3, ay + 0.3, petal)
        rad, tan = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
        # offsets in studs: (toward the bank, along the bank), then the leaf's size in blocks and its turn
        for q, (dr, dt, R, rot) in enumerate(((0.35, 2.0, 2.5, 0.0), (-0.45, -2.05, 2.5, 0.45 if ci in (0, 2) else 0.0), (-1.75, 0.55, 1.6, 0.0), (0.9, 3.45, 1.6, 0.0))[:extra]):
            x, y = ax + rad[0] * dr + tan[0] * dt, ay + rad[1] * dr + tan[1] * dt
            if float(pond_rho(x, y)) < rho_w * 0.9 and math.dist((x, y), POND_WADE) > 4.5:
                pad(x, y, R, POND_DECO[0] if q % 2 == 0 else POND_DECO[1], th + 2.3 + 1.3 * (q + 1), rot)
    # TALL reeds in clumps at the waterline (owner: "make the plants next to the pond look tall"): chest height to a
    # little over a fighter's head, stalks of three blocks stepping a little sideways (a bend on the grid), cattail
    # heads, long flat leaves
    reeds = 0
    for ang in (3.6, 5.5, 1.1, 2.45):
        for _ in range(14):
            r = rho_w * rng.uniform(0.93, 1.07)
            th = ang + rng.uniform(-0.16, 0.16)
            wob = 1.0 + sum(a * math.sin(kk * th + ph) for kk, a, ph in POND["wobble"])
            x, y = math.cos(th) * POND["semiX"] * r * wob, math.sin(th) * POND["semiY"] * r * wob
            x, y = round(x / 0.14) * 0.14, round(y / 0.14) * 0.14
            h = rng.uniform(3.0, 6.0)
            base = z(x, y) - 0.1
            green = rng.choice((POND_DECO[4], POND_DECO[5], POND_DECO[6]))
            reeds += 1
            if rng.random() < 0.35:  # a long flat leaf, leaning out in two steps
                lx, ly = rng.choice(((0.14, 0), (-0.14, 0), (0, 0.14), (0, -0.14)))
                block("Reeds", green, x, y, base, 0.42 if lx == 0 else 0.1, 0.1 if lx == 0 else 0.42, (h * 0.55) - base)
                block("Reeds", green, x + lx, y + ly, h * 0.55, 0.42 if lx == 0 else 0.1, 0.1 if lx == 0 else 0.42, h * 0.3)
                continue
            dx, dy = rng.choice(((0.07, 0), (-0.07, 0), (0, 0.07), (0, -0.07)))
            seg = (h - base) / 3
            for s in range(3):
                block("Reeds", green, x + dx * s, y + dy * s, base + seg * s, 0.2, 0.2, seg)
            if rng.random() < 0.6:
                block("Reeds", POND_DECO[7], x + dx * 2 - 0.06, y + dy * 2 - 0.06, h - 0.9, 0.32, 0.32, 0.75)
                block("Reeds", green, x + dx * 2 + 0.03, y + dy * 2 + 0.03, h - 0.15, 0.14, 0.14, 0.45)
    for ang0, ang1 in ((0.2, 0.9), (2.2, 2.9), (4.2, 4.8)):  # block pebbles in three arcs on the shore, wide gaps
        for _ in range(7):
            th = rng.uniform(ang0, ang1)
            r = rng.uniform(0.92, 1.02)
            wob = 1.0 + sum(a * math.sin(kk * th + ph) for kk, a, ph in POND["wobble"])
            x, y = math.cos(th) * POND["semiX"] * r * wob, math.sin(th) * POND["semiY"] * r * wob
            s = rng.choice((0.42, 0.56, 0.7))
            grey = rng.choice((POND_DECO[8], POND_DECO[9], POND_DECO[10]))
            z0 = z(x, y) - s * 0.4
            block("Deco", grey, x, y, z0, s, s * rng.choice((1, 1.4)), s * 0.8)
    mat = None
    if not DRY:
        path = os.path.join(TEX, f"Map_{NAME}_Pond_Color.png")
        _pond_palette(path)
        mat = S.image_material(f"Map_{NAME}_Pond_Painted", {"colour": path}, roughness=0.9)
    for name, (b, _uvl) in bags.items():
        bmesh.ops.triangulate(b, faces=b.faces[:])
        tallest = max(v.co.z for v in b.verts)
        obj = make(f"Map_{NAME}_Pond", name, "leaf_lip", b, "Map")
        if mat is not None:
            obj.data.materials.append(mat)
        PAINTED.append(obj)
        made[name] = len(obj.data.polygons)
        print(f"POND {obj.name}: tallest {tallest:.2f}", flush=True)
    # the collider: the bowl as rings of the formula's level lines (each ring is level: the bed's depth depends only
    # on rho), 24 points round, and a flat middle; the floor round it is built in floor_collision (below)
    rob = lambda x, y, hgt: (round(x, 3), round(hgt, 3), round(-y, 3))  # noqa: E731
    levels = [1.0, 0.92, 0.84, 0.76, POND["inner"]]
    rings = [[rob(x, y, -float(pond_bed(x, y)) if lv < 1.0 else 0.0) for x, y in pond_outline(lv, 24)] for lv in levels]
    POND_RIM[:] = rings[0]
    POND_TRIS.clear()
    for k in range(len(rings) - 1):
        a_, b_ = rings[k], rings[k + 1]
        for i in range(24):
            j = (i + 1) % 24
            POND_TRIS.append((a_[i], a_[j], b_[j]))
            POND_TRIS.append((a_[i], b_[j], b_[i]))
    mid = rob(POND["x"], POND["y"], -POND["depth"])
    for i in range(24):
        POND_TRIS.append((mid, rings[-1][i], rings[-1][(i + 1) % 24]))
    DATA["floor_studs"]["colours"][f"Map_{NAME}_Floor_PondShore"] = list(POND_SAND_GAME)
    DATA["floor_studs"]["colours"][f"Map_{NAME}_Floor_PondBed"] = list(POND_WET_GAME)
    DATA["pond"] = {
        "shape": {"x": POND["x"], "z": 0.0 - POND["y"], "semiX": POND["semiX"], "semiZ": POND["semiY"], "wobble": POND["wobble"],
                  "depth": POND["depth"], "inner": POND["inner"], "water": POND["water"]},
        "water": {"mesh": f"Map_{NAME}_Pond_Water", "colour": list(POND_WATER_GAME), "transparency": POND_WATER_CLEAR,
                  "bands": {f"Map_{NAME}_Pond_WaterDeep": list(POND_WATER_DEEP_GAME), f"Map_{NAME}_Pond_WaterLip": list(POND_WATER_LIP_GAME)}},
        "decor": {f"Map_{NAME}_Pond_Deco": {"shadow": False}, f"Map_{NAME}_Pond_Reeds": {"shadow": True}},
        "cells": len(basin), "water_cells": len(wet), "pads": len(pads), "reeds": reeds,
    }
    print(f"POND {len(basin)} cells ({len(wet)} wet, {len(shore)} shore), water rho {rho_w:.3f}, triangles {made}, "
          f"collider {len(POND_TRIS)} bowl triangles", flush=True)


def _ring_tris(outer, inner):
    """Triangles filling the ring between two closed outlines round the same middle (both star-shaped about it),
    walked together by angle. Points are (x, height, z)."""
    def ang(p):
        return math.atan2(p[2], p[0]) % math.tau

    o, i = sorted(outer, key=ang), sorted(inner, key=ang)
    no, ni = len(o), len(i)
    out, a, b = [], 0, 0
    while a < no or b < ni:
        na = ang(o[(a + 1) % no]) + (math.tau if a + 1 >= no else 0.0)
        nb = ang(i[(b + 1) % ni]) + (math.tau if b + 1 >= ni else 0.0)
        if b >= ni or (a < no and na <= nb):
            out.append((o[a % no], o[(a + 1) % no], i[b % ni]))
            a += 1
        else:
            out.append((o[a % no], i[(b + 1) % ni], i[b % ni]))
            b += 1
    return out


_base_floor_collision = floor_collision


def floor_collision(top=0.0, thick=4.0, n=128):
    """base.floor_collision (the circle's polygon, kept), plus with the pond the floor as TRIANGLES: the ring of floor
    round the pond and the pond's bowl (arena-local Roblox x, height, z). studio_map.py builds "tris" when present."""
    _base_floor_collision(top, thick, n)
    if POND_TRIS:
        outer = [(p[0], top, p[1]) for p in COLLISION["floor"]["poly"]]
        tris = _ring_tris(outer, POND_RIM) + POND_TRIS
        COLLISION["floor"]["tris"] = [[list(v) for v in t] for t in tris]
        print("COLLIDER", len(tris), "triangles (floor ring", len(tris) - len(POND_TRIS), "+ bowl", len(POND_TRIS), ")", flush=True)


# --- the backdrop: floating islands in open sky (owner, 2026-11-20: "it should feel like we're fighting in the sky";
# NOTHING under or round the arena, only background details), each with a rocky underside like the arena's -------
# name, centre x, z, semi-axes rx, rz, top (edge height), hill (rise in the middle), key, crag depth
# FIX ROUND 2026-11-22 (owner: "islands kinda packed with stuff"; fresh review: tops bare, islands on the horizon line,
# E/S/W empty): every island LIFTED into the sky (tops 40-210 studs over the floor line, so their rocky undersides
# show from a fighter's eye; GroveE stays low for depth), four NEW islands fill the empty bearings (Orchard east,
# Hamlet west, Pasture and Dovecote on the lobby's flanks, clear of its view of the arena), and every top is packed
# (pack()). Names starting "Far" are dropped on phones (MapEnvironments phoneHide "_FarN"...).
ISLANDS = [
    ("Village", -120.0, -1150.0, 300.0, 230.0, 92.0, 26.0, "leaf_land", 190.0),
    ("Mill", -400.0, -850.0, 120.0, 105.0, 70.0, 30.0, "leaf_land", 130.0),
    ("Farm", 560.0, -1020.0, 250.0, 175.0, 60.0, 12.0, "leaf_land", 150.0),
    ("GroveE", 660.0, -300.0, 95.0, 75.0, -40.0, 10.0, "leaf_land", 85.0),
    ("GroveW", -690.0, -360.0, 105.0, 85.0, 20.0, 10.0, "leaf_land", 90.0),
    ("Orchard", 1000.0, 20.0, 210.0, 150.0, 70.0, 14.0, "leaf_land", 140.0),
    ("Hamlet", -1050.0, -40.0, 230.0, 160.0, 110.0, 18.0, "leaf_land", 150.0),
    ("Pasture", 830.0, 520.0, 170.0, 130.0, 40.0, 10.0, "leaf_land", 110.0),
    ("Dovecote", -860.0, 560.0, 160.0, 130.0, 150.0, 16.0, "leaf_land", 120.0),
    ("FarNE", 1350.0, -1950.0, 170.0, 120.0, 150.0, 22.0, "leaf_far", 120.0),
    ("FarNW", -1450.0, -2050.0, 190.0, 130.0, 180.0, 26.0, "leaf_far", 130.0),
    ("FarN", 260.0, -2500.0, 230.0, 150.0, 210.0, 30.0, "leaf_far", 150.0),
]
# M4 (2026-12-11) MEADOW_NEXT: `--next` = the owner's distance (big near pieces about 470 studs out at their nearest, the next
# about 580, nothing under 375) and six new islands (meadow_more.py; his "Keep all six"). Every island moves by one step of its
# centre (meadow_places.py STEP) and everything on an island is placed from its centre, so it all moves with it. Without `--next`
# the build is the map as it stands in the place.
NEXT = "--next" in sys.argv
NEW_ISLES = {}
if NEXT:
    _d = os.path.dirname(os.path.abspath(__file__))
    if _d not in sys.path:
        sys.path.insert(0, _d)
    import meadow_places

    assert meadow_places.STEP and meadow_places.NEW_FIXED, "meadow_places.STEP / NEW_FIXED are empty"
    ISLANDS = [(i[0], i[1] + meadow_places.STEP[i[0]][0], i[2] + meadow_places.STEP[i[0]][1]) + tuple(i[3:]) for i in ISLANDS]
    # the new islands: a low rise in the middle (each builder shapes its own ground on top), rock as deep as the island is wide
    HILL = {"Kites": 34.0, "Sunflowers": 26.0, "Maypole": 8.0, "Barn": 8.0, "Watermill": 14.0, "Stones": 22.0}
    for _n, (_cx, _cz, _rx, _rz, _top) in meadow_places.NEW_FIXED.items():
        ISLANDS.append((_n, _cx, _cz, _rx, _rz, _top, HILL[_n], "leaf_land", round(min(_rx, _rz) * 1.25, 1)))
        NEW_ISLES[_n] = ISLANDS[-1]
ISLE = {i[0]: i for i in ISLANDS}
VC = (ISLE["Village"][1], ISLE["Village"][2])  # the village green: the middle of the village island (-120, -1150 before M4)
# MESH GROUPS: neighbouring islands share their meshes (the fix round's packing took Map 1 from 120 to 272 meshes, each
# a draw call). Every group spans under 2,048 studs (the mesh limit); the far islands keep their own names (phones
# drop "_FarN..."). Used by islands(), vput(), far_tree(), haystack() and hedge().
GROUP = {"Village": "N", "Mill": "N", "Farm": "N", "GroveE": "E", "Orchard": "E", "Pasture": "E", "GroveW": "W",
         "Hamlet": "W", "Dovecote": "W", "": "N",  # "": the village's first ring and the windmill (sails: *_N)
         "FarNE": "FarNEN", "FarN": "FarNEN"}  # still "_FarN...", so phones drop them
if NEXT:  # M4: the new islands join their side's group (each group still spans under 2,048 studs)
    GROUP.update({"Kites": "W", "Stones": "W", "Watermill": "W", "Sunflowers": "E", "Barn": "E", "Maypole": "N"})


def grp(region):
    return GROUP.get(region, region)


V_Y = 110.0  # its flat shelf, 18 over the island's edge (as before the lift), so the island's rock shows under it
MILL = (ISLE["Mill"][1], ISLE["Mill"][2])
WINDMILL_SCALE = 1.7  # the mill as designed (about 240 studs to the sail tips) times this
PX.update({"Island": 512, "Crops": 256, "Hedges": 512, "Trees": 512, "Path": 256})
PAL.update(
    {
        "leaf_far": (srgb(122, 170, 142), srgb(162, 200, 172), srgb(86, 126, 114)),
        "leaf_hedge": (srgb(66, 122, 68), srgb(100, 158, 88), srgb(40, 84, 54)),
        "leaf_tree": (srgb(84, 150, 82), srgb(126, 188, 106), srgb(50, 104, 64)),
        "leaf_treedeep": (srgb(64, 124, 76), srgb(102, 164, 98), srgb(38, 86, 58)),
        "leaf_treegold": (srgb(222, 178, 72), srgb(246, 212, 122), srgb(162, 120, 52)),
        "crop_wheat": (srgb(228, 192, 100), srgb(246, 216, 136), srgb(172, 132, 74)),
        "crop_green": (srgb(150, 192, 92), srgb(186, 216, 122), srgb(100, 142, 72)),
        "crop_furrow": (srgb(152, 114, 82), srgb(186, 148, 110), srgb(102, 74, 60)),
        "crop_sage": (srgb(176, 196, 134), srgb(206, 220, 164), srgb(122, 142, 98)),
        "crop_hay": (srgb(222, 186, 104), srgb(244, 212, 140), srgb(160, 124, 72)),
        "plaster_sand": (srgb(236, 214, 178), srgb(252, 234, 204), srgb(172, 152, 138)),
        "plaster_sage": (srgb(214, 226, 200), srgb(236, 244, 224), srgb(150, 162, 148)),
        "bark_moss": (srgb(152, 162, 84), srgb(186, 196, 116), srgb(102, 112, 60)),
        "paint_sage": (srgb(110, 156, 128), srgb(146, 190, 160), srgb(72, 108, 92)),
    }
)


def sstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def outline(isl, a):
    """The island's edge radius factor at angle a (a gentle wobble, its own per island)."""
    s = sum(map(ord, isl[0]))
    return 1.0 + 0.07 * math.sin(3 * a + s) + 0.04 * math.sin(5 * a + s * 0.7)


def island_h(isl, x, z):
    name, cx, cz, rx, rz, top, hill, _key, _depth = isl
    u, v = (x - cx) / rx, (z - cz) / rz
    h = top + hill * math.exp(-((u / 0.6) ** 2 + (v / 0.6) ** 2)) + 1.5 * math.sin(x / 23.0 + z / 31.0)
    if name == "Village":  # the green and the houses stand on a flat shelf
        d = math.hypot(x - VC[0], (z - VC[1]) * 1.2)
        h += (V_Y - h) * sstep(220.0, 150.0, d)
    return h


def H(x, z):
    """The ground's height at (x, z) on whichever island holds that point (the nearest, measured in its own size)."""
    best = min(ISLANDS, key=lambda i: ((x - i[1]) / i[3]) ** 2 + ((z - i[2]) / i[4]) ** 2)
    return island_h(best, x, z)


def region_of(x, z):
    return f"{int((x + 3000) // 1000)}{int((z + 4000) // 1000)}"


def islands():
    for isl in ISLANDS:
        name, cx, cz, rx, rz, top, hill, key, depth = isl
        rng = random.Random(sum(map(ord, name)))
        reg = grp(name)
        # the top: a fan of rings out to the wobbly edge, following the island's ground
        bm = bmesh.new()
        n = 40
        fr = (0.0, 0.22, 0.45, 0.66, 0.84, 1.0)
        centre = bm.verts.new(W(cx, cz, island_h(isl, cx, cz)))
        rings = []
        for f in fr[1:]:
            ring = []
            for i in range(n):
                a = i / n * math.tau
                k = f * outline(isl, a)
                x, z = cx + math.cos(a) * rx * k, cz + math.sin(a) * rz * k
                ring.append(bm.verts.new(W(x, z, island_h(isl, x, z))))
            rings.append(ring)
        for i in range(n):
            bm.faces.new((centre, rings[0][i], rings[0][(i + 1) % n]))
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((r0[i], r1[i], r1[j]))
                bm.faces.new((r0[i], r1[j], r0[j]))
        # its rim: the turf rolls over (a lip), then soil, set back under it
        lip = [bm.verts.new(W(cx + math.cos(i / n * math.tau) * rx * outline(isl, i / n * math.tau) * 1.005, cz + math.sin(i / n * math.tau) * rz * outline(isl, i / n * math.tau) * 1.005, island_h(isl, cx + math.cos(i / n * math.tau) * rx, cz + math.sin(i / n * math.tau) * rz) - 3.0 - 1.5 * math.sin(i * 1.7))) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[-1][i], lip[i], lip[j], rings[-1][j]))
        lip_co = [v.co.copy() for v in lip]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add("Island", "Grass", key, bm, region=reg)
        soil = bmesh.new()
        lo = [soil.verts.new(W(cx + math.cos(i / n * math.tau) * rx * outline(isl, i / n * math.tau) * 0.985, cz + math.sin(i / n * math.tau) * rz * outline(isl, i / n * math.tau) * 0.985, top - 9.0 - 2.0 * math.sin(i * 2.3))) for i in range(n)]
        up = [soil.verts.new(c) for c in lip_co]
        for i in range(n):
            j = (i + 1) % n
            soil.faces.new((up[i], lo[i], lo[j], up[j]))
        bmesh.ops.recalc_face_normals(soil, faces=soil.faces[:])
        add("Island", "Soil", "soil", soil, region=reg)
        # the underside: jumbled bands of rock tapering to a keel, sized to the island
        size = min(rx, rz)
        for frac, drop, sz, rkey in ((0.93, 6.0, 0.16, "stone_rock"), (0.72, 0.3, 0.22, "stone_rock"), (0.46, 0.6, 0.28, "stone_deep")):
            if name in NEW_ISLES or (NEXT and name.startswith("Far")):  # M4: a new island's rocks, and the three far islands', a third bigger, so fewer of them (the triangle budget)
                sz *= 1.32
            per = math.pi * (rx + rz) * frac
            cnt = max(6, int(per / (size * sz * 0.85)))
            for k in range(cnt):
                a = (k + rng.uniform(-0.3, 0.3)) / cnt * math.tau
                ok = outline(isl, a) * frac
                x, z = cx + math.cos(a) * rx * ok, cz + math.sin(a) * rz * ok
                big = rng.uniform(0.6, 1.4)
                s3 = (size * sz * big * 1.3, size * sz * big * 1.15, size * sz * big * 1.4)
                cuts = rng.randint(11, 15)
                c = chunk(s3, rng, cuts=cuts - 6 if name in NEW_ISLES else cuts, bevel=0.0)  # M4: the new islands' rock lighter
                if drop > 1:  # the top band sits flat under the soil
                    foot = top - drop - s3[2] * 0.8
                    flat_top(c, s3[2] * 0.8)
                else:
                    foot = top - depth * drop - s3[2] * 0.5 + rng.uniform(-0.1, 0.1) * depth
                add("Island", rkey.split("_")[1].capitalize(), rkey, c, Matrix.Translation(W(x, z, foot)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(rng.uniform(-0.2, 0.2), 4, "Y"), region=reg)
        for f, d2 in ((0.55, 0.62), (0.3, 0.9)):  # the keel
            s3 = (rx * f, rz * f, depth * 0.55)
            c = chunk(s3, rng, cuts=13, bevel=0.0)
            add("Island", "Deep", "stone_deep", c, Matrix.Translation(W(cx, cz, top - depth * d2)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), region=reg)
        core = bmesh.new()  # hidden fill, so no gap between the rocks shows sky through the island
        loops = []
        for f, h in ((0.9, top - 4.0), (0.62, top - depth * 0.45), (0.3, top - depth * 0.8)):
            loops.append([core.verts.new(W(cx + math.cos(i / 24 * math.tau) * rx * f, cz + math.sin(i / 24 * math.tau) * rz * f, h)) for i in range(24)])
        core.faces.new(loops[0])
        core.faces.new(list(reversed(loops[-1])))
        for l0, l1 in zip(loops, loops[1:]):
            for i in range(24):
                j = (i + 1) % 24
                core.faces.new((l0[i], l1[i], l1[j], l0[j]))
        bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
        add("Island", "Rock", "stone_rock", core, region=reg)


# --- building blocks (the reference study: chunky, exaggerated, edges caught by the light, bands at the joins) -----
def bbox(size, bevel=0.35, taper=(1.0, 1.0)):
    """A box from z = 0 up, sized (sx, sy, sz), its top scaled by `taper`, every edge bevelled (the baker lights
    bevels, so each block shows a painted edge light)."""
    sx, sy, sz = size
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    for v in b.verts:
        top = v.co.z > 0
        fx, fy = taper if top else (1.0, 1.0)
        v.co = Vector((v.co.x * sx * fx, v.co.y * sy * fy, (v.co.z + 0.5) * sz))
    if bevel > 0:
        bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bevel, 0.3 * min(sx, sy, sz)), segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def ring_prism(bm, rings, n, close_bottom=True, close_top=True):
    """A turned shape: rings = [(radius, height)] bottom to top, n sides."""
    # vertices half a step round, so a face (not a corner) points along -y, the front
    loops = [[bm.verts.new((math.cos((i + 0.5) / n * math.tau) * r, math.sin((i + 0.5) / n * math.tau) * r, h)) for i in range(n)] for r, h in rings]
    if close_bottom:
        bm.faces.new(list(reversed(loops[0])))
    if close_top:
        bm.faces.new(loops[-1])
    for lo, hi in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def annulus(bm, r0, r1, h0, h1, n):
    """A flat ring (a deck or a band round a turned shape)."""
    ang = [(i + 0.5) / n * math.tau for i in range(n)]
    lo0 = [bm.verts.new((math.cos(a) * r0, math.sin(a) * r0, h0)) for a in ang]
    lo1 = [bm.verts.new((math.cos(a) * r1, math.sin(a) * r1, h0)) for a in ang]
    hi0 = [bm.verts.new((math.cos(a) * r0, math.sin(a) * r0, h1)) for a in ang]
    hi1 = [bm.verts.new((math.cos(a) * r1, math.sin(a) * r1, h1)) for a in ang]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((hi0[i], hi1[i], hi1[j], hi0[j]))
        bm.faces.new((lo0[j], lo1[j], lo1[i], lo0[i]))
        bm.faces.new((lo1[i], lo1[j], hi1[j], hi1[i]))
        bm.faces.new((lo0[j], lo0[i], hi0[i], hi0[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


VILLAGE = {}  # (element, key) -> bmesh: the whole village is a handful of meshes


def vput(element, key, b, matrix, region=""):
    append(VILLAGE.setdefault((element, key, grp(region)), bmesh.new()), b, matrix)


VREGION = [""]  # the region the next house's pieces go to (farmsteads are far apart)


def facing(x, z, tx, tz):
    """The yaw that turns local -y (a building's front) toward (tx, tz), arena-local."""
    return math.atan2(tx - x, tz - z)


def T(*co):
    return Matrix.Translation(co)


# --- THE HOUSES (artpass-4, 2026-11-30; the owner's pick A from `Arena art pass - piece 4 sheets/`): the same house in
# the same place and envelope (footprint, wall height, ridge, overhangs, chimney; the generator's dice rolled in the
# same order, so every placement stays), built so its roof's load can be read: each slope ONE profiled slab with its
# eave cut plumb, walnut timbers where the load goes, the back wall unbroken, ONE accent a house. What a house's own
# dice decide (its accent, its window's side, a newer patch on its roof) comes from its place, never from the shared
# dice. The paint follows HOUSES and PATCHES (_house_detail below).
PAL.update(
    {
        "ap_walnut": (srgb(98, 70, 54), srgb(150, 112, 82), srgb(52, 38, 38)),
        "ap_newthatch": (srgb(238, 208, 132), srgb(252, 232, 166), srgb(178, 140, 82)),
        "ap_newslate": (srgb(152, 168, 190), srgb(192, 204, 220), srgb(100, 110, 134)),
        "ap_newmoss": (srgb(190, 194, 104), srgb(216, 220, 138), srgb(126, 132, 70)),
    }
)
PATCH_KEY = {"bark_thatch": "ap_newthatch", "stone_slate": "ap_newslate", "bark_moss": "ap_newmoss"}
HOUSE_ELEMENTS = ("Village", "Farm", "FarHouse")
HOUSES = []  # every house built: its inverse frame and sizes
PATCHES = []  # (a roof slope's inverse frame, lo, hi, the roof's key): a newer patch of thatch or slate


def _roof_numbers(w, d, wall_h, roof, storeys):
    top = 1.5 + wall_h
    if storeys == 2:
        top = top + 0.8 + wall_h * 0.8
    thatch = roof.startswith("bark")
    th = 3.0 if thatch else 1.8
    over_d, over_l = (3.2, 2.4) if thatch else (2.4, 1.8)
    rise = d * (0.78 if thatch else 0.62)
    run_ = math.hypot(d / 2 + over_d, rise + over_d * rise / (d / 2))
    pitch = math.atan2(rise, d / 2)
    return top, thatch, th, over_d, over_l, rise, run_, pitch


def _slab_frame(top, rise, run_, pitch, side):
    """A roof slope's frame: x along the ridge, y = side * (distance down the slope - run / 2), z out of the roof,
    0 on the slab's middle plane."""
    return Matrix.Translation((0, side * (run_ / 2) * math.cos(pitch), top + rise - (run_ / 2) * math.sin(pitch) + 0.2)) @ Matrix.Rotation(-side * pitch, 4, "X")


def _house_plan(x, z, w, d, wall_h, roof, storeys, door_side):
    """What a house's own dice decide (seeded by its place)."""
    own = random.Random(int(round(x * 7.0)) * 100003 + int(round(z * 7.0)))
    run_ = _roof_numbers(w, d, wall_h, roof, storeys)[6]
    p = dict(shutters_accent=own.random() < 0.5, win=(-door_side * 0.3) if door_side else own.choice((-0.3, 0.3)), patch=None)
    if own.random() < 0.45:
        pw, ps = own.uniform(7.0, 11.0), own.uniform(6.0, 9.0)
        p["patch"] = (own.choice((-1, 1)), own.uniform(-w * 0.32, w * 0.32 - pw), pw, own.uniform(0.18, 0.42) * run_, ps)
    return p


def roof_slab(length, run_, th, thatch, pitch, side):
    """One slope: a profile (distance down the slope, height off the slab's middle plane) drawn along the ridge. The
    eave is cut plumb from the old slab's lower corner up, so the roof is no deeper and reaches no further than it did."""
    sp, cp = math.sin(pitch), math.cos(pitch)
    hv = 3.4 if thatch else 2.2  # the plumb face's height
    s1, t1 = run_ - hv * sp, -th / 2 + hv * cp
    if thatch:
        t1 = min(t1, th / 2 - 0.9)
        prof = [(0.0, -th / 2), (run_, -th / 2), (s1, t1), (s1 - 0.55, t1 + 0.6), (s1 - 1.7, th / 2 + 0.12), (run_ * 0.5, th / 2 + 0.3), (0.0, th * 0.42)]
    else:
        t1 = min(t1, th / 2 - 0.3)
        prof = [(0.0, -th / 2), (run_, -th / 2), (s1, t1), (s1 - 0.4, th / 2), (0.0, th / 2)]
    b = bmesh.new()
    loops = [[b.verts.new((xx, side * (s - run_ / 2), t)) for s, t in prof] for xx in (-length / 2, length / 2)]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((loops[0][i], loops[0][j], loops[1][j], loops[1][i]))
    b.faces.new(loops[0])
    b.faces.new(list(reversed(loops[1])))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def house(x, z, yaw, w, d, wall_h, rng, roof="bark_thatch", walls="plaster", accent="cloth_teal", storeys=1,
          chimney=True, element="Village", door_side=0.0):
    """A storybook house facing local -y. Squat tapered walls on a deep stone plinth, stout walnut corner posts and
    a wall plate, a heavy overhanging roof (thatch thick with a rounded shoulder, slate thinner) set a little crooked
    with its eave cut plumb, a truss on each gable, a leaning chimney with a cap, a door in a timber frame over a
    stone doorstep and ONE shuttered window; the wall away from the door is left unbroken."""
    R = VREGION[0]
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(yaw, 4, "Z")
    skew = Matrix.Rotation(rng.uniform(-0.03, 0.03), 4, "Z")
    top, thatch, th, over_d, over_l, rise, run_, pitch = _roof_numbers(w, d, wall_h, roof, storeys)
    plan = _house_plan(x, z, w, d, wall_h, roof, storeys, door_side)
    HOUSES.append(dict(inv=m.inverted(), w=w, d=d, top=top, rise=rise, th=th, pitch=pitch, wall_h=wall_h, storeys=storeys, walls=walls,
                       lip=top + rise + 0.2 - run_ * math.sin(pitch) - (th / 2) * math.cos(pitch), door_x=door_side * w * 0.25,
                       oak_door=accent != "bark_door" and plan["shutters_accent"]))
    if plan["patch"]:
        side, px0, pw, s0, ps = plan["patch"]
        ya, yb = side * (s0 - run_ / 2), side * (s0 + ps - run_ / 2)
        PATCHES.append(((m @ skew @ _slab_frame(top, rise, run_, pitch, side)).inverted(), (px0, min(ya, yb), th / 2 - 1.0), (px0 + pw, max(ya, yb), th / 2 + 1.2), roof))

    def put_(key, b, mat=Matrix()):
        vput(element, key, b, m @ mat, region=R)

    def timber(p0, p1, sw, sh, mat=Matrix(), key="bark_timber"):
        b, bm_ = beam(p0, p1, sw, sh)
        put_(key, b, mat @ bm_)

    # the plinth, the walls, the jetty
    put_("stone_wall", bbox((w + 1.8, d + 1.8, 9.5), 0.5), T(0, 0, -8.0))
    put_(walls, bbox((w, d, wall_h), 0.5, (0.97, 0.97)), T(0, 0, 1.5))
    if storeys == 2:  # a jettied upper floor, overhanging on every side
        up = wall_h * 0.8
        put_("bark_timber", bbox((w + 2.2, d + 2.2, 1.2), 0.3), T(0, 0, 1.5 + wall_h - 0.4))
        put_(walls, bbox((w + 1.8, d + 1.8, up), 0.5, (0.98, 0.98)), T(0, 0, 1.5 + wall_h + 0.8))
    # the frame: stout corner posts on the plinth, the wall plate on them
    for sx in (-1, 1):
        for sy in (-1, 1):
            put_("bark_timber", bbox((2.0, 2.0, top - 1.6), 0.3), T(sx * (w / 2 - 0.1), sy * (d / 2 - 0.1), 1.5))
    put_("bark_timber", bbox((w + 0.9, d + 0.9, 1.3), 0.3), T(0, 0, top - 1.0))
    # the gable volume under the roof
    g = bmesh.new()
    L, D = w / 2 - 0.2, d / 2 - 0.2
    a = [g.verts.new((-L, -D, top)), g.verts.new((-L, D, top)), g.verts.new((-L, 0, top + rise))]
    c = [g.verts.new((L, -D, top)), g.verts.new((L, D, top)), g.verts.new((L, 0, top + rise))]
    g.faces.new((a[0], a[1], a[2]))
    g.faces.new((c[2], c[1], c[0]))
    g.faces.new((a[0], c[0], c[1], a[1]))
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    put_(walls, g)
    # the roof: two profiled slopes and the ridge roll, the whole roof turned a touch off square
    for side in (-1, 1):
        put_(roof, roof_slab(w + 2 * over_l, run_, th, thatch, pitch, side), skew @ _slab_frame(top, rise, run_, pitch, side))
    ridge = bmesh.new()
    tube(ridge, [(-(w / 2 + over_l), 0, top + rise + th * 0.55), ((w / 2 + over_l), 0, top + rise + th * 0.55)], [th * 0.75, th * 0.75], sides=6)
    put_(roof, ridge, skew)
    # each gable: a king post and two struts off the tie beam, knee braces off the posts, the purlin ends and the
    # barge boards under the verge
    tanp = math.tan(pitch)

    def under(yy, drop):  # the roof's underside over y, `drop` further down
        return top + rise + 0.2 - abs(yy) * tanp - (th / 2 + drop) / math.cos(pitch)

    for sx in (-1, 1):
        xg = sx * (w / 2 + 0.2)
        timber((xg, 0, top + 0.2), (xg, 0, top + rise - 1.4), 1.4, 1.0)
        for sy in (-1, 1):
            timber((xg, sy * D * 0.62, top + 0.2), (xg, sy * 0.4, top + rise * 0.6), 1.1, 0.9)
            timber((xg, sy * (d / 2 - 0.6), top - 4.4), (xg, sy * (d / 2 - 4.6), top - 0.6), 1.1, 0.9)
        xv = sx * (w / 2 + over_l - 0.7)
        ye = d / 2 + over_d - 1.0
        for sy in (-1, 1):
            timber((xv, 0, under(0, 0.5)), (xv, sy * ye, under(ye, 0.5)), 1.2, 1.2, skew)
        x0, x1 = sx * (w / 2 - 0.4), sx * (w / 2 + over_l - 0.25)
        timber((x0, 0, under(0, 0.6) - 0.2), (x1, 0, under(0, 0.6) - 0.2), 1.5, 1.5, skew)
        for sy in (-1, 1):
            timber((x0, sy * (d / 2 + 0.1), top - 0.35), (x1 - 0.3, sy * (d / 2 + 0.1), top - 0.35), 1.2, 1.2)
    if chimney:
        cx = w / 2 - 4.0
        lean = Matrix.Rotation(rng.uniform(-0.07, 0.07), 4, "Y")
        ch_h = rise + 6.0
        put_("stone_wall", bbox((3.8, 3.8, ch_h), 0.4, (0.82, 0.82)), T(cx, d * 0.18, top - 1.0) @ lean)
        put_("stone_wall", bbox((4.4, 4.4, 1.0), 0.3), T(cx, d * 0.18, top - 1.0) @ lean @ T(0, 0, ch_h))
    # the door in a timber frame over a stone doorstep; one window; the back wall unbroken. ONE accent a house: its
    # door or its shutters (so every accent mesh that was in a region is still there), the other walnut
    dx = door_side * w * 0.25
    plain = accent == "bark_door"
    door_key = accent if (plain or not plan["shutters_accent"]) else "bark_door"
    shut_key = accent if (plain or plan["shutters_accent"]) else "bark_door"
    put_(door_key, bbox((4.4, 1.0, 7.4), 0.3), T(dx, -d / 2 - 0.25, 1.5))
    for s in (-1, 1):
        timber((dx + s * 2.75, -d / 2 - 0.45, 1.5), (dx + s * 2.75, -d / 2 - 0.45, 9.2), 1.0, 1.3)
    timber((dx - 3.6, -d / 2 - 0.5, 9.7), (dx + 3.6, -d / 2 - 0.5, 9.7), 1.3, 1.5)
    put_("stone_wall", bbox((7.0, 2.6, 2.4), 0.3), T(dx, -d / 2 - 2.1, -0.9))
    rows = [(5.0, -d / 2 - 0.2, [plan["win"]])]
    if storeys == 2:
        rows.append((top - wall_h * 0.8 + 2.0, -d / 2 - 1.1, [-0.28, 0.28]))
    for z0, front, xs in rows:
        for fx in xs:
            wx = fx * w
            put_("bark_door", bbox((3.4, 0.8, 3.6), 0.0), T(wx, front, z0))
            put_("stone_wall", bbox((4.4, 1.3, 0.7), 0.0), T(wx, front - 0.2, z0 - 0.6))
            for s in (-1, 1):
                put_(shut_key, bbox((1.6, 0.7, 3.9), 0.0), T(wx + s * 2.7, front - 0.1, z0 - 0.15))


def chapel(x, z, yaw, rng):
    """The village's second landmark: a long slate-roofed nave and a square tower with a slate spire and a gold
    finial, at the green's far side, so its spire stands over the roofs."""
    house(x, z, yaw, 52, 26, 18, rng, roof="stone_slate", walls="plaster_sand", accent="paint_sage", chimney=False)
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(yaw, 4, "Z") @ T(-26 - 9, 0, 0)
    vput("Village", "stone_wall", bbox((20, 20, 66), 0.6, (0.88, 0.88)), m @ T(0, 0, -6))
    vput("Village", "bark_timber", bbox((19.5, 19.5, 1.6), 0.3), m @ T(0, 0, 44))
    for s in range(4):  # belfry openings
        a = s * math.pi / 2
        vput("Village", "bark_door", bbox((5.0, 1.2, 8.0), 0.3), m @ Matrix.Rotation(a, 4, "Z") @ T(0, -8.9, 48))
    spire = bmesh.new()
    base = [spire.verts.new((sx * 10.0, sy * 10.0, 60.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    apex = spire.verts.new((0, 0, 98.0))
    spire.faces.new(list(reversed(base)))
    for i in range(4):
        spire.faces.new((base[i], base[(i + 1) % 4], apex))
    bmesh.ops.recalc_face_normals(spire, faces=spire.faces[:])
    vput("Village", "stone_slate", spire, m)
    vput("Village", "cloth_gold", bbox((1.6, 1.6, 7.0), 0.3), m @ T(0, 0, 97))


def well(x, z):
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y))
    b = bmesh.new()
    annulus(b, 3.2, 5.2, -1.0, 4.0, 10)
    vput("Village", "stone_wall", b, m)
    for s in (-1, 1):
        vput("Village", "bark_timber", bbox((1.2, 1.2, 10.0), 0.25), m @ T(s * 4.2, 0, 3.0))
    r = bmesh.new()
    ring_prism(r, [(6.5, 12.5), (0.6, 17.0)], 4)
    vput("Village", "bark_thatch", r, m @ Matrix.Rotation(math.pi / 4, 4, "Z"))


def windmill(x, z, face_x, face_z):
    """THE landmark (owner, 2026-11-20: "a lot bigger"): about 200 studs to the top of the sails. A stone foot, a
    tapered plaster tower with a slight belly, timber bands at the joins, a gallery with a railing, a thatched
    dome with a gold finial, and four lattice sails, two of them half reefed. The sails are their own meshes
    (WindmillSails) round the hub, so the game can turn them; the hub is recorded in landmarks.json.

    THE ART PASS (artpass-1 and -2, 2026-11-30; he approved it in Blender, "Yes, all four"): the sails are CLOTH held
    between ribs (a billow per bay, a firm warm hem on the leading edge, a furled roll where a sail is reefed); the
    hub is a JOINT (a stout axle through dark cheeks and a lintel, an ochre collar, a stepped stone corbel carrying it
    down into the wall, a dark boss with a gold cap where the four stocks cross); brackets under the gallery; a thick
    thatch eave with a dark soffit. Sail count, span, reef, axis, hub and every mesh name are as before. No new mesh:
    the dark and ochre pieces use keys the mill already has, or TINTS (art_paint.py)."""
    y = H(x, z)
    yaw = facing(x, z, face_x, face_z)
    # suite-1c review: still "tree-high" from the lobby, so the whole mill is built at WINDMILL_SCALE (about 400
    # studs to the sail tips); the hub in landmarks.json is scaled with it
    m = Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(WINDMILL_SCALE, 4)
    n = 12
    HT = 108.0

    def r_at(h):
        return 22.0 - 9.0 * (h / HT) + 1.6 * math.sin(math.pi * h / HT)

    b = bmesh.new()
    ring_prism(b, [(25.0, -10.0), (25.0, 12.0), (23.8, 14.0)], n)
    vput("Windmill", "stone_wall", b, m)
    t = bmesh.new()
    ring_prism(t, [(r_at(h), h) for h in (14.0, 30.0, 46.0, 62.0, 78.0, 94.0, HT)], n)
    vput("Windmill", "plaster", t, m)
    for hb in (14.0, 70.0, HT - 2.0):
        bb = bmesh.new()
        annulus(bb, r_at(hb) - 0.5, r_at(hb) + 1.2, hb, hb + 2.4, n)
        vput("Windmill", "bark_timber", bb, m)
    gh = 40.0
    deck = bmesh.new()
    annulus(deck, r_at(gh) - 0.5, r_at(gh) + 7.5, gh - 1.4, gh + 0.8, n)
    vput("Windmill", "bark_timber", deck, m)
    rail = bmesh.new()
    annulus(rail, r_at(gh) + 6.6, r_at(gh) + 7.6, gh + 4.6, gh + 5.6, n)
    vput("Windmill", "bark_timber", rail, m)
    for k in range(n):
        a = (k + 0.5) / n * math.tau
        rr = r_at(gh) + 7.0
        vput("Windmill", "bark_timber", bbox((0.9, 0.9, 5.0), 0.2), m @ T(math.cos(a) * rr, math.sin(a) * rr, gh + 0.6))
        # NEW: a bracket under the deck at every post, so the gallery is carried, not stuck on
        c, s = math.cos(a), math.sin(a)
        bm_, mt = beam((c * (r_at(gh - 9.0) - 0.3), s * (r_at(gh - 9.0) - 0.3), gh - 9.0), (c * (r_at(gh) + 6.4), s * (r_at(gh) + 6.4), gh - 1.5), 1.2, 1.2)
        vput("Windmill", "bark_door", bm_, m @ mt)
    vput("Windmill", "bark_door", bbox((7.0, 2.0, 12.0), 0.4), m @ T(0, -24.6, 0))
    vput("Windmill", "cloth_teal", bbox((5.6, 1.4, 10.0), 0.3), m @ T(0, -25.0, 1.0))
    for h in (24.0, 56.0, 84.0):
        for a in (0.0, -0.9, 0.9):
            rr = r_at(h) - 0.2
            vput("Windmill", "bark_door", bbox((4.2, 1.6, 6.0), 0.3), m @ Matrix.Rotation(a, 4, "Z") @ T(0, -rr, h))
    # the cap: the thatch now has a THICK eave (3 studs of edge to read from the arena) over a dark soffit
    cap = bmesh.new()
    rt = r_at(HT)
    ring_prism(cap, [(rt + 3.0, HT - 1.0), (rt + 5.6, HT + 0.6), (rt + 5.2, HT + 4.2), (rt + 3.2, HT + 14.0), (rt * 0.55, HT + 23.0), (1.2, HT + 28.0)], n)
    vput("Windmill", "bark_thatch", cap, m)
    sof = bmesh.new()
    annulus(sof, rt + 0.4, rt + 4.8, HT - 2.2, HT - 0.9, n)
    vput("Windmill", "bark_door", sof, m)
    vput("Windmill", "cloth_gold", bbox((2.0, 2.0, 8.0), 0.3), m @ T(0, 0, HT + 27.0))
    # THE HUB JOINT. The axle (a stout turned shaft, mid timber) leaves the cap between two dark cheeks under a dark
    # lintel; an ochre collar fastens it; a stepped stone corbel carries the load down into the pale wall.
    hub = (0.0, -34.0, HT + 6.0)
    vput("Windmill", "bark_timber", turned([(3.7, 6.0), (3.7, 33.0)], 8, axis_y=True), m @ T(0, 0, HT + 6.0))
    for sx in (-1, 1):
        vput("Windmill", "bark_door", bbox((3.6, 12.5, 12.5), 0.5), m @ T(sx * 6.0, -20.5, HT - 0.6))
    vput("Windmill", "bark_door", bbox((17.2, 13.5, 3.0), 0.5), m @ T(0, -20.5, HT + 11.6))
    vput("Windmill", "cloth_gold", turned([(5.6, 27.6), (5.6, 30.0)], 8, axis_y=True), m @ T(0, 0, HT + 6.0))
    for wd, dp, zz, yy in ((15.6, 11.0, HT - 4.2, -19.6), (12.0, 7.6, HT - 8.0, -17.4), (8.4, 4.6, HT - 11.8, -15.6)):
        vput("Windmill", "stone_wall", bbox((wd, dp, 3.8), 0.4), m @ T(0, yy, zz))
    # the boss where the four stocks cross (it turns with the sails): timber key, tinted dark, a gold cap on its nose
    vput("WindmillSails", "bark_timber", turned([(6.4, 31.6), (6.9, 33.0), (6.9, 38.6), (5.4, 40.0)], 8, axis_y=True), m @ T(0, 0, hub[2]))
    vput("WindmillSails", "bark_timber", turned([(2.6, 40.0), (2.0, 42.2)], 8, axis_y=True), m @ T(0, 0, hub[2]))
    tint("WindmillSails_Timber", m @ T(*hub), (-7.2, -6.2, -7.2), (7.2, 2.6, 7.2), "bark_door")
    tint("WindmillSails_Timber", m @ T(*hub), (-2.8, -8.6, -2.8), (2.8, -5.9, 2.8), "cloth_gold")
    reef = (1.0, 0.6, 1.0, 0.5)
    BAY, Z0, Z1, BILLOW, TH = 10.6, 4.6, 17.6, 1.0, 0.5  # a SHALLOW belly: at 2.3 the ribs shaded the cloth and it read grey from the floor
    for k in range(4):
        a = math.radians(30 + 90 * k)
        r = Matrix.Translation((hub[0], hub[1] - 2.0, hub[2])) @ Matrix.Rotation(-a, 4, "Y")
        vput("WindmillSails", "bark_timber", bbox((90.0, 4.4, 4.4), 0.6), m @ r @ T(45.0 + 2.0, 0, -2.2))
        for off in (4.5, 18.0):
            vput("WindmillSails", "bark_timber", bbox((70.0, 2.4, 2.4), 0.4), m @ r @ T(55.0, 0, off - 1.2))
        for q in range(7):
            vput("WindmillSails", "bark_timber", bbox((2.2, 2.2, 17.0), 0.35), m @ r @ T(21.0 + q * 10.6, 0, 1.0))
        span = 66.0 * reef[k]
        # the cloth: a sheet behind the ribs, pulled flat AT each rib and bellying between them and across its width
        c = bmesh.new()
        xs = [21.0 + i * BAY / 2 for i in range(int(span / (BAY / 2)) + 1)]
        if xs[-1] < 21.0 + span - 0.5:
            xs.append(21.0 + span)
        vs = (0.0, 0.3, 0.7, 1.0)
        grid = {}
        for i, xx in enumerate(xs):
            for j, v in enumerate(vs):
                bay = abs(math.sin(math.pi * (xx - 21.0) / BAY))
                yy = 0.8 + BILLOW * math.sin(math.pi * v) ** 0.8 * (0.35 + 0.65 * bay)
                zz = Z0 + (Z1 - Z0) * v
                grid[i, j, 0] = c.verts.new((xx, yy - TH / 2, zz))
                grid[i, j, 1] = c.verts.new((xx, yy + TH / 2, zz))
        for i in range(len(xs) - 1):
            for j in range(len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i + 1, j, 0], grid[i + 1, j + 1, 0], grid[i, j + 1, 0]))
                c.faces.new((grid[i, j + 1, 1], grid[i + 1, j + 1, 1], grid[i + 1, j, 1], grid[i, j, 1]))
            for j in (0, len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i, j, 1], grid[i + 1, j, 1], grid[i + 1, j, 0]))
        for i in (0, len(xs) - 1):
            for j in range(len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i, j + 1, 0], grid[i, j + 1, 1], grid[i, j, 1]))
        bmesh.ops.recalc_face_normals(c, faces=c.faces[:])
        vput("WindmillSails", "cloth_cream", c, m @ r)
        # the hem: a firm rolled edge along the leading side, warmer than the cloth
        vput("WindmillSails", "cloth_cream", bbox((span + 0.8, 1.5, 1.5), 0.3), m @ r @ T(21.0 + span / 2, 1.4, Z1 - 2.4))
        tint("WindmillSails_Cream", m @ r, (20.0, 0.4, Z1 - 2.6), (22.0 + span, 2.6, Z1 - 0.7), "ap_hem")
        if reef[k] < 1.0:  # a reefed sail: its spare cloth furled in a roll at the reef point, tied twice
            roll, mt = beam((21.0 + span + 1.6, 1.4, Z0 - 0.2), (21.0 + span + 1.6, 1.4, Z1 + 0.2), 3.2, 3.2, 0.9)
            vput("WindmillSails", "cloth_cream", roll, m @ r @ mt)
            for zt in (Z0 + 3.2, Z1 - 3.2):
                tint("WindmillSails_Cream", m @ r, (21.0 + span - 0.4, -0.6, zt - 0.5), (21.0 + span + 3.8, 3.6, zt + 0.5), "bark_door")
        MILL_SAILS.append(((m @ r).inverted(), span))
    inv = m.inverted()
    DETAILS.append(("Windmill_Plaster", lambda c, inv=inv, HT=HT: _eave_shadow(c, inv, HT)))
    DETAILS.append(("WindmillSails_Cream", _cloth_paint))
    hub_world = m @ Vector(hub)
    DATA["windmill"] = {
        "hub": [round(hub_world.x, 2), round(hub_world.z, 2), round(-hub_world.y, 2)],
        "axis": [round(math.sin(yaw), 4), 0.0, round(math.cos(yaw), 4)],
        "meshes": "Map_Meadow_WindmillSails_*",
    }


MILL_SAILS = []  # (a sail's inverse frame, its cloth's span): what the cloth's painted seams and folds follow


def _eave_shadow(c, inv, HT):
    """The wall darkens and warms under the cap, so a cream sail passing in front of the tower still reads."""
    _lx, _ly, lz = art_local(inv, c["x"], c["y"], c["z"])
    t = P.smoothstep(HT - 26.0, HT - 2.0, lz) * 0.36
    return P.mix(c["col"], np.array(srgb(198, 166, 126)), t)


def _cloth_paint(c):
    """Inside each cloth panel: a faint seam where it is lashed to each rib, and a warm shadow where it folds back
    toward the hub end and the trailing edge."""
    col = c["col"]
    warm = np.array(srgb(232, 204, 158))
    for inv, span in MILL_SAILS:
        lx, ly, lz = art_local(inv, c["x"], c["y"], c["z"])
        on = (lx > 20.5) & (lx < 21.5 + span) & (lz > 4.0) & (lz < 14.9) & (ly > 0.0) & (ly < 5.0)
        bay = np.abs(np.sin(np.pi * (lx - 21.0) / 10.6))
        seam = (1.0 - P.smoothstep(0.0, 0.16, bay)) * 0.15
        fold = (1.0 - P.smoothstep(21.0, 30.0, lx)) * 0.26 + (1.0 - P.smoothstep(4.6, 7.4, lz)) * 0.16
        col = np.where(on[..., None], P.mix(P.mix(col, warm, np.clip(fold, 0, 0.4)), c["dark"] * np.array([1.1, 1.0, 0.9]), seam), col)
    return col


# --- island details: lines laid on the ground, hedgerows, cheap far trees -----------------------------------
def resample(points, step):
    out = []
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        n = max(1, int(math.hypot(bx - ax, bz - az) / step))
        for i in range(n):
            t = i / n
            out.append((ax + (bx - ax) * t, az + (bz - az) * t))
    out.append(points[-1])
    return out


def ribbon(element, material, key, points, width, lift, region="", step=10.0, piece=0):
    """A strip of the given width laid on the land along a polyline, `lift` above it; with `piece`, cut into
    meshes of that many points (a long stream must stay under 2,048 studs a mesh)."""
    pts = resample(points, step)
    if piece and len(pts) > piece:
        for k in range(0, len(pts) - 1, piece):
            ribbon(element, material, key, pts[k : k + piece + 1], width, lift, region=f"{region}{k // piece}", step=step * 100)
        return
    bm = bmesh.new()
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz) or 1.0
        px, pz = -dz / ln * width / 2, dx / ln * width / 2
        left.append(bm.verts.new(W(x + px, z + pz, H(x + px, z + pz) + lift)))
        right.append(bm.verts.new(W(x - px, z - pz, H(x - px, z - pz) + lift)))
    for i in range(len(pts) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    for f in bm.faces:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    add(element, material, key, bm, region=region)


def hedge(points, rng, closed=False, region=None):
    """A hedgerow: a rounded green bank following the land, its height wandering."""
    pts = resample(points + ([points[0]] if closed else []), 9.0)
    hs = [rng.uniform(3.8, 5.6) for _ in pts]
    for i in range(len(pts) - 1):
        (ax, az), (bx, bz) = pts[i], pts[i + 1]
        dx, dz = bx - ax, bz - az
        ln = math.hypot(dx, dz) or 1.0
        px, pz = -dz / ln, dx / ln
        bm = bmesh.new()
        ends = []
        for (x, z), h in (((ax, az), hs[i]), ((bx, bz), hs[i + 1])):
            y = H(x, z)
            ends.append([bm.verts.new(W(x + px * o, z + pz * o, y + v)) for o, v in ((-2.4, -0.8), (-2.4, h * 0.6), (-1.2, h), (1.2, h), (2.4, h * 0.6), (2.4, -0.8))])
        a, b = ends
        for k in range(5):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.normal_update()
        add("Hedges", "Leaf", "leaf_hedge", bm, region=grp(region or region_of(ax, az)))


def far_tree(x, z, s, rng, key=None, region=None):
    """A cheap faceted tree for the far land (about 120 triangles), merged into region meshes."""
    y = H(x, z)
    reg = grp(region or region_of(x, z))
    b = bmesh.new()
    tube(b, [(0, 0, -1.0), (0.4 * s, 0, 5.0 * s), (0.6 * s, 0.3 * s, 9.0 * s)], [1.0 * s, 0.8 * s, 0.6 * s], sides=5, rng=rng)
    add("Trees", "Bark", "bark", b, Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), region=reg)
    key = key or rng.choice(["leaf_tree", "leaf_tree", "leaf_treedeep", "leaf_treedeep", "leaf_treegold"] if rng.random() < 0.12 else ["leaf_tree", "leaf_treedeep"])
    c = lump(5.5 * s, rng, squash=0.78, jitter=0.14, subdiv=1, flat_bottom=0.4)
    bmesh.ops.triangulate(c, faces=c.faces[:])
    add("Trees", key.split("_")[1].capitalize(), key, c, Matrix.Translation(W(x, z, y + 11.0 * s)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), region=reg)



def village():
    rng = random.Random(131)
    cx, cz = VC
    well(cx + 6, cz + 10)
    chapel(cx + 10, cz - 165, facing(cx + 10, cz - 165, cx, cz), rng)
    spots = []
    kinds = [
        ("bark_thatch", "plaster", "cloth_teal", 1),
        ("stone_slate", "plaster_sand", "cloth_coral", 2),
        ("bark_moss", "plaster_sage", "cloth_gold", 1),
        ("bark_thatch", "plaster_sand", "paint_sage", 1),
        ("stone_slate", "plaster", "cloth_gold", 2),
        ("bark_thatch", "plaster_sage", "cloth_coral", 1),
    ]
    for k in range(12):
        a = k / 12 * math.tau + rng.uniform(-0.12, 0.12)
        if abs(math.sin(a) + 1) < 0.25:  # leave the chapel's side open
            continue
        r = rng.uniform(115, 165)
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r * 0.8
        spots.append((x, z))
        roof, walls, accent, storeys = kinds[k % len(kinds)]
        w = rng.uniform(34, 44) if storeys == 1 else rng.uniform(28, 34)
        house(x, z, facing(x, z, cx, cz), w, rng.uniform(22, 27), rng.uniform(13, 15), rng, roof=roof, walls=walls,
              accent=accent, storeys=storeys, chimney=rng.random() < 0.85, door_side=rng.choice((-1.0, 0.0, 1.0)))
    bx, bz = cx + 225, cz - 60  # the barn: big, timber walls, a slate roof, a wide door
    house(bx, bz, facing(bx, bz, cx, cz), 64, 36, 21, rng, roof="stone_slate", walls="bark_timber", accent="bark_door", chimney=False)
    # a path from the green to the island's front edge, toward the arena
    ribbon("Path", "Soil", "soil_path", [(cx + 30, cz + 40), (cx + 45, cz + 120), (cx + 20, cz + 190), (cx + 30, cz + 222)], 8.0, 0.5)
    for _k in range(18):  # trees and flowers round the green (kit)
        a = rng.uniform(0, math.tau)
        r = rng.uniform(50, 250)
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r * 0.78
        if ((x - cx) / 285) ** 2 + ((z - cz) / 215) ** 2 > 1:
            continue
        if any(math.hypot(x - sx, z - sz) < 40 for sx, sz in spots + [(bx, bz), (cx + 10, cz - 165), (cx, cz)]):
            continue
        put(rng.choice(["Tree_A", "Tree_C", "Tree_D", "Tree_E"]), x, z, H(x, z), rng.uniform(0, 6.28), rng.uniform(2.6, 3.2))
    for _k in range(16):
        a, r = rng.uniform(0, math.tau), rng.uniform(30, 240)
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r * 0.78
        if ((x - cx) / 285) ** 2 + ((z - cz) / 215) ** 2 > 1 or any(math.hypot(x - sx, z - sz) < 26 for sx, sz in spots):
            continue
        asset = rng.choice(["Flowers_Tulip", "Flowers_Daisy_Big", "Flowers_Coral", "Flowers_Bell", "Flowers_Daisy_Small"])
        for _q in range(rng.randint(2, 4)):
            fx, fz = x + rng.uniform(-6, 6), z + rng.uniform(-6, 6)
            put(asset, fx, fz, H(fx, fz), rng.uniform(0, 6.28), rng.uniform(3.0, 4.0))
    # the windmill on its own island
    windmill(MILL[0], MILL[1], 0.0, 0.0)
    village_flush()


def village_flush():
    for (element, key, region), bm in VILLAGE.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)
    VILLAGE.clear()


def mill_only():
    """`--art`: the windmill alone, exactly as village() builds it (the same call, the same meshes and names)."""
    windmill(MILL[0], MILL[1], 0.0, 0.0)
    village_flush()


# --- THE FARM'S FIELDS (artpass-4; his pick A): the wheat stands in raised rows, cut back from the west in a stepped
# front (a pale cut face on each row, stubble behind it); the six bales are rounded, three lying in a row as the baler
# left them and three stacked. The flat rows are laid on the island's OWN top (island_top_bvh: the mesh, not the
# height formula), because the formula's ground came through the wheat field's west corner in the game.
WHEAT_CUT = {0: -58.0, 2: -46.0, 4: -34.0, 6: -22.0, 8: -10.0}  # where each wheat row is cut back to (along the row, from the west)
WHEAT_H = 3.2
BALE_SPOTS = [(-66.0, 24.6, 0), (-50.0, 24.6, 0), (-36.0, 24.6, 0), (-60.0, 31.4, 1), (-60.0, 38.2, 1), (-60.0, 34.8, 2)]  # along, across, 0 lying / 1 stacked / 2 on top
WHEAT_FIELD = {}  # the wheat field's frame, for its paint
BALES = []  # each bale's inverse frame (its axis along local z)


def island_top_bvh(isl):
    """An island's top exactly as islands() lays it (the same fan of rings), to set flat things on the mesh itself."""
    from mathutils.bvhtree import BVHTree

    _name, cx, cz, rx, rz = isl[:5]
    n = 40
    fr = (0.22, 0.45, 0.66, 0.84, 1.0)
    vs = [W(cx, cz, island_h(isl, cx, cz))]
    for f in fr:
        for i in range(n):
            a = i / n * math.tau
            k = f * outline(isl, a)
            x, z = cx + math.cos(a) * rx * k, cz + math.sin(a) * rz * k
            vs.append(W(x, z, island_h(isl, x, z)))
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for r in range(len(fr) - 1):
        r0, r1 = 1 + r * n, 1 + (r + 1) * n
        for i in range(n):
            j = (i + 1) % n
            fs.append((r0 + i, r1 + i, r1 + j))
            fs.append((r0 + i, r1 + j, r0 + j))
    return BVHTree.FromPolygons(vs, fs)


def farm():
    """The farm island: two fields of striped crops in hedgerows (the wheat half harvested, its bales in a row and a
    stack), a farmhouse and a barn. The dice are rolled exactly as before the art pass (the old bales' three draws
    too), so the hedges, the corner trees and the houses come out where they were."""
    rng = random.Random(211)
    _n, cx, cz, rx, rz = ISLE["Farm"][:5]
    ground = island_top_bvh(ISLE["Farm"])
    for (fx, fz, fw, fd, yaw, ka, kb) in (
        (cx - 85, cz + 15, 150, 100, 0.12, "crop_wheat", "crop_furrow"),
        (cx + 95, cz - 45, 140, 90, -0.2, "crop_green", "crop_sage"),
    ):
        ux, uz = math.cos(yaw), math.sin(yaw)
        vx, vz = -uz, ux
        sw = 10.0
        wheat = ka == "crop_wheat"

        def at(u, v, h=0.6):
            px, pz = fx + u * ux + v * vx, fz + u * uz + v * vz
            y = H(px, pz)
            hit = ground.ray_cast(W(px, pz, 900.0), Vector((0.0, 0.0, -1.0)))[0]
            if hit is not None:
                y = max(y, hit.z)
            return W(px, pz, y + h)

        if wheat:
            WHEAT_FIELD.update(fx=fx, fz=fz, ux=ux, uz=uz, vx=vx, vz=vz, fw=fw, fd=fd, sw=sw)
        for k in range(int(fd / sw)):
            v0, v1 = -fd / 2 + k * sw, -fd / 2 + (k + 1) * sw - 0.8
            key = ka if k % 2 == 0 else kb
            bm = bmesh.new()
            ucut = WHEAT_CUT[k] if key == "crop_wheat" else fw / 2
            n_flat = max(2, int((ucut + fw / 2) / 7.5))
            us = [-fw / 2 + q * (ucut + fw / 2) / n_flat for q in range(n_flat + 1)]
            row0, row1 = [bm.verts.new(at(u, v0)) for u in us], [bm.verts.new(at(u, v1)) for u in us]
            for q in range(n_flat):
                bm.faces.new((row0[q], row0[q + 1], row1[q + 1], row1[q]))
            for f in bm.faces:
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
            if ucut < fw / 2:  # the standing wheat: a raised row with a rounded shoulder, its west end the cut face
                n_up = max(2, int((fw / 2 - ucut) / 15))
                us = [ucut + q * (fw / 2 - ucut) / n_up for q in range(n_up + 1)]
                sec = [(0.0, -0.3), (0.3, WHEAT_H * 0.72), (1.3, WHEAT_H), (v1 - v0 - 1.3, WHEAT_H), (v1 - v0 - 0.3, WHEAT_H * 0.72), (v1 - v0, -0.3)]
                up = bmesh.new()
                rings = [[up.verts.new(at(u, v0 + dv, 0.6 + dh)) for dv, dh in sec] for u in us]
                for q in range(n_up):
                    for i in range(len(sec) - 1):
                        up.faces.new((rings[q][i], rings[q][i + 1], rings[q + 1][i + 1], rings[q + 1][i]))
                up.faces.new(rings[0])
                up.faces.new(list(reversed(rings[-1])))
                bmesh.ops.recalc_face_normals(up, faces=up.faces[:])
                append(bm, up)
            add("Crops", key.split("_")[1].capitalize(), key, bm, region=grp("Farm"))
        corners = [(fx + su * (fw / 2 + 4) * ux + sv * (fd / 2 + 4) * vx, fz + su * (fw / 2 + 4) * uz + sv * (fd / 2 + 4) * vz) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hedge(corners, rng, closed=True, region=grp("Farm"))
        for x, z in corners:
            if rng.random() < 0.75:
                put(rng.choice(["Tree_A", "Tree_C", "Tree_E"]), x, z, H(x, z), rng.uniform(0, 6.28), rng.uniform(2.4, 3.0))
        if wheat:
            for _b in range(6):
                rng.uniform(-fw * 0.4, fw * 0.4), rng.uniform(-fd * 0.4, fd * 0.4), rng.uniform(0, 6.28)  # the old bales' dice
                u, v, kind = BALE_SPOTS[_b]
                b = turned([(2.75, -2.5), (3.4, -1.85), (3.4, 1.85), (2.75, 2.5)], 12)
                p = at(u, v, 0.6 + 3.1 + (5.3 if kind == 2 else 0.0))
                mb = Matrix.Translation(p) @ Matrix.Rotation(-yaw + (0.0 if kind else math.pi / 2) + (0.12 if _b % 2 else -0.08), 4, "Z") @ Matrix.Diagonal((1.0, 1.0, 0.92, 1.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
                BALES.append(mb.inverted())
                add("Crops", "Bales", "crop_hay", b, mb, region=grp("Farm"))
    hx, hz = cx + 20, cz + 110
    VREGION[0] = "Farm"
    house(hx, hz, facing(hx, hz, 0.0, 0.0), 36, 24, 14, rng, roof="bark_thatch", walls="plaster", accent="cloth_teal", element="Farm")
    house(hx + 85, hz - 25, facing(hx + 85, hz - 25, 0.0, 0.0) + 0.4, 54, 32, 19, rng, roof="stone_slate", walls="bark_timber", accent="bark_door", chimney=False, element="Farm")
    VREGION[0] = ""
    for (element, key, region), bm in VILLAGE.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)
    VILLAGE.clear()


# --- the houses' and the field's paint (artpass-4; art_paint.py's DETAILS, and PAINT_AS for the walnut frame) ---------
EAVE_SHADE = np.array(srgb(150, 126, 130))  # the eave's shadow on cream: a cool plum-grey
WALL_SPLASH = np.array(srgb(170, 142, 106))  # rain splash off the plinth
ACCENT_FADE = {"cloth_teal": (np.array(srgb(108, 156, 160)), 0.8), "cloth_coral": (np.array(srgb(216, 132, 112)), 0.32),
               "cloth_gold": (np.array(srgb(222, 184, 104)), 0.26), "paint_sage": (np.array(srgb(138, 160, 140)), 0.2)}


def _eaves(c, col, only_barn=False):
    """The eave's shadow on the long walls, the verge's on the gables, the jetty's under an upper floor."""
    x, y, z = c["x"], c["y"], c["z"]
    for h in HOUSES:
        if only_barn and h["walls"] != "bark_timber":
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        hw, hd = h["w"] / 2, h["d"] / 2
        on = (np.abs(lx) < hw + 1.6) & (np.abs(ly) < hd + 1.6) & (lz > 1.2) & (lz < h["top"] + h["rise"] + 1.0)
        long_wall = np.abs(ly) > hd * 0.9
        t = P.smoothstep(h["lip"] - 3.4, h["lip"] + 0.4, lz) * 0.5 * long_wall
        zu = h["top"] + h["rise"] + 0.2 - np.abs(ly) * math.tan(h["pitch"]) - (h["th"] / 2) / math.cos(h["pitch"])
        t = np.maximum(t, P.smoothstep(zu - 3.0, zu - 0.2, lz) * 0.42 * (np.abs(lx) > hw * 0.9))
        if h["storeys"] == 2:
            zj = 1.5 + h["wall_h"] - 0.4
            t = np.maximum(t, P.smoothstep(zj - 2.4, zj, lz) * (lz < zj + 0.1) * 0.36)
        sp = (1.0 - P.smoothstep(1.5, 3.6, lz)) * 0.24 * (0.4 + 1.2 * P.fbm3(x * 0.3, y * 0.3, z * 0.3, 17, 2))
        col = np.where(on[..., None], P.mix(P.mix(col, EAVE_SHADE, t), WALL_SPLASH, np.clip(sp, 0.0, 0.4)), col)
    return col


def _wall_paint(c):
    return _eaves(c, c["col"] * np.array([0.985, 0.955, 0.9]))  # the cream a little softer and warmer


def _roof_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    col, nz = c["col"], c["N"][..., 2]
    thatch = c["key"] != "stone_slate"
    wob = 1.6 * (P.fbm3(x * 0.3, y * 0.3, z * 0.3, 77, 2) - 0.5)
    for inv, lo, hi, k1 in PATCHES:  # the newer patch first, so the courses run on across it
        if k1 != c["key"]:
            continue
        lx, ly, lz = art_local(inv, x, y, z)
        m_ = P.smoothstep(lo[0] - 0.6, lo[0] + 0.6, lx + wob) * (1.0 - P.smoothstep(hi[0] - 0.6, hi[0] + 0.6, lx + wob))
        m_ = m_ * P.smoothstep(lo[1] - 0.6, lo[1] + 0.6, ly - wob) * (1.0 - P.smoothstep(hi[1] - 0.6, hi[1] + 0.6, ly - wob)) * ((lz > lo[2]) & (lz < hi[2]))
        col = P.mix(col, col * (np.array(PAL[PATCH_KEY[k1]][0]) / np.array(PAL[k1][0])), 0.8 * m_)
    ph = z / (5.2 if thatch else 2.8) + 0.3 * (P.fbm3(x * 0.05, y * 0.05, 0.0, 3, 2) - 0.5)
    fr = ph - np.floor(ph)
    slope = nz > 0.3
    col = P.mix(col, c["dark"], (0.4 if thatch else 0.28) * slope * (1.0 - P.smoothstep(0.0, 0.2, fr)))  # under each course's butt
    col = P.mix(col, c["light"], 0.16 * slope * P.smoothstep(0.2, 0.5, fr) * (1.0 - P.smoothstep(0.5, 1.0, fr)))
    plumb = 1.0 - P.smoothstep(0.1, 0.3, np.abs(nz))  # the eave's and the verge's cut faces
    col = P.mix(col, np.array(srgb(128, 94, 62)) if thatch else np.array(srgb(70, 76, 98)), 0.74 * plumb)
    return P.mix(col, np.array(srgb(72, 54, 52)), 0.8 * P.smoothstep(0.15, 0.5, -nz))  # the soffit


def _timber_paint(c):
    """The frame is walnut (PAINT_AS); a barn's walls are oak boards."""
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    oak = np.array(srgb(190, 142, 94)) / np.array(PAL["ap_walnut"][0])
    for h in HOUSES:
        if h["walls"] != "bark_timber":
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        hw, hd = h["w"] / 2, h["d"] / 2
        on = (np.abs(lx) < hw + 0.12) & (np.abs(ly) < hd + 0.12) & (lz > 1.4) & (lz < h["top"] + h["rise"] + 0.5)
        q = np.where(np.abs(ly) > hd * 0.9, lx, ly) / 2.4
        gap = 1.0 - P.smoothstep(0.0, 0.1, np.abs(q - np.round(q)))
        tone = ((np.round(q) * 0.618) % 1.0) * 0.18 - 0.09
        boards = P.mix(col * oak * (1.0 + tone)[..., None], np.array(PAL["ap_walnut"][2]), 0.6 * gap)
        col = np.where(on[..., None], boards, col)
    return _eaves(c, col, only_barn=True)


def _accent_paint(c):
    to, k = ACCENT_FADE[c["key"]]
    n = P.fbm3(c["x"] * 0.5, c["y"] * 0.5, c["z"] * 0.5, 13, 2)
    return P.mix(c["col"], to, np.clip(k * (0.5 + n), 0.0, 0.8))


def _door_paint(c):
    """A door that is not its house's accent: oak boards and two cross boards, in its walnut frame."""
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    oak = np.array(srgb(198, 152, 102)) / np.array(PAL["bark_door"][0])
    for h in HOUSES:
        if not h["oak_door"]:
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        on = (np.abs(lx - h["door_x"]) < 2.3) & (ly < -h["d"] / 2 + 0.4) & (ly > -h["d"] / 2 - 1.0) & (lz > 1.4) & (lz < 9.0)
        q = (lx - h["door_x"]) / 1.1
        boards = P.mix(col * oak, np.array(PAL["ap_walnut"][2]), 0.55 * (1.0 - P.smoothstep(0.0, 0.12, np.abs(q - np.round(q)))))
        ledge = (np.abs(lz - 3.3) < 0.36) | (np.abs(lz - 7.3) < 0.36)
        col = np.where(on[..., None], P.mix(boards, np.array(PAL["ap_walnut"][0]), 0.7 * ledge), col)
    return col


def _house_detail(c):
    k = c["key"]
    if k == "bark_door":
        return _door_paint(c)
    if k.startswith("plaster"):
        return _wall_paint(c)
    if k in PATCH_KEY:
        return _roof_paint(c)
    if k == "bark_timber":
        return _timber_paint(c)
    if k in ACCENT_FADE:
        return _accent_paint(c)
    return c["col"]


def _wheat_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    f = WHEAT_FIELD
    ax, az = x - f["fx"], -y - f["fz"]
    u, v = ax * f["ux"] + az * f["uz"], ax * f["vx"] + az * f["vz"]
    N = c["N"]
    top = np.clip(N[..., 2], 0.0, 1.0)
    k = np.clip(np.floor((v + f["fd"] / 2) / f["sw"]), 0, 9).astype(int)
    cuts = np.array([WHEAT_CUT.get(i, -1e9) for i in range(10)])
    stubble = u < cuts[k] - 0.05
    col = c["col"]
    heads = P.smoothstep(0.42, 0.66, P.fbm3(u * 0.22, v * 0.9, 0.0, 5, 2))
    stand = P.mix(col, c["light"], 0.4 * top * heads)
    stalks = P.smoothstep(0.42, 0.62, P.fbm3(u * 1.7, v * 1.7, z * 0.1, 21, 2))
    stand = P.mix(stand, c["dark"], 0.42 * (1.0 - top) * (0.55 + 0.8 * stalks))
    face = P.smoothstep(0.6, 0.85, -(N[..., 0] * f["ux"] - N[..., 1] * f["uz"]))  # the cut face looks west, down the row
    stand = P.mix(stand, np.array(srgb(252, 238, 190)), 0.86 * face)
    stand = P.mix(stand, c["dark"], 0.3 * face * P.smoothstep(0.55, 0.7, P.fbm3(v * 2.4, z * 2.4, 0.0, 9, 1)))
    rows = 0.5 + 0.5 * np.sin(v * math.tau / 3.1)
    stub = P.mix(P.fill(z.shape, srgb(232, 204, 140)), c["dark"], 0.2 * rows + 0.14 * P.smoothstep(0.6, 0.75, P.fbm3(u * 0.8, v * 0.8, 0.0, 33, 2)))
    return np.where(stubble[..., None], stub, stand)


def _bale_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    twine = np.array(srgb(112, 78, 52))
    for inv in BALES:
        lx, ly, lz = art_local(inv, x, y, z)
        r, ang = np.hypot(lx, ly), np.arctan2(ly, lx)
        on = (r < 4.3) & (np.abs(lz) < 3.3)
        side = np.abs(lz) < 1.95
        wrap = P.fbm3(ang * 1.3, lz * 3.0, 0.0, 31, 2)  # straw running round the roll
        c2 = P.mix(col, c["dark"], 0.26 * side * P.smoothstep(0.5, 0.66, wrap))
        c2 = P.mix(c2, c["light"], 0.22 * side * P.smoothstep(0.5, 0.66, 1.0 - wrap))
        coil = 0.5 + 0.5 * np.sin(r * math.tau / 1.05 + ang)  # the end grain: the bundle's own spiral
        c2 = P.mix(c2, c["dark"], 0.34 * (~side) * P.smoothstep(0.55, 0.9, coil))
        c2 = P.mix(c2, c["light"], 0.3 * (~side) * (1.0 - P.smoothstep(0.0, 1.3, r)))
        band = side * (1.0 - P.smoothstep(0.2, 0.32, np.abs(np.abs(lz) - 0.95)))
        col = np.where(on[..., None], P.mix(c2, twine, 0.85 * band), col)
    return col


for _el in HOUSE_ELEMENTS:
    DETAILS.append((f"Map_{NAME}_{_el}_", _house_detail))  # noqa: F821
    PAINT_AS.append((f"Map_{NAME}_{_el}_Timber", "ap_walnut"))  # noqa: F821
DETAILS.append(("_Crops_Wheat", _wheat_paint))  # noqa: F821
DETAILS.append(("_Crops_Bales", _bale_paint))  # noqa: F821


def groves():
    """The tree islets near the arena's sides (the kit's trees, so they sway) and the far islands' cheap trees."""
    rng = random.Random(241)
    for name in ("GroveE", "GroveW"):
        _n, cx, cz, rx, rz = ISLE[name][:5]
        for k in range(5):
            a = rng.uniform(0, math.tau)
            r = rng.uniform(0.0, 0.55)
            x, z = cx + math.cos(a) * rx * r, cz + math.sin(a) * rz * r
            put(rng.choice(["Tree_A", "Tree_B", "Tree_C", "Tree_D", "Tree_E"]), x, z, H(x, z), rng.uniform(0, 6.28), rng.uniform(2.4, 3.0))
        for k in range(7):
            a = rng.uniform(0, math.tau)
            r = rng.uniform(0.3, 0.8)
            x, z = cx + math.cos(a) * rx * r, cz + math.sin(a) * rz * r
            put(rng.choice(["Bush_Round", "Bush_Wide", "Bush_Low", "Flowers_Tulip", "Flowers_Daisy_Big", "Flowers_Coral"]), x, z, H(x, z), rng.uniform(0, 6.28), rng.uniform(2.0, 2.6))
    for name in ("FarNE", "FarNW", "FarN"):
        _n, cx, cz, rx, rz = ISLE[name][:5]
        for k in range(rng.randint(7, 11)):
            a = rng.uniform(0, math.tau)
            r = math.sqrt(rng.uniform(0.0, 0.6))
            far_tree(cx + math.cos(a) * rx * r, cz + math.sin(a) * rz * r, rng.uniform(2.8, 3.8), rng, region=name)
    VREGION[0] = "FarN"
    _n, cx, cz = ISLE["FarN"][:3]
    house(cx + 40, cz + 50, facing(cx + 40, cz + 50, 0.0, 0.0), 34, 22, 13, rng, roof="bark_moss", walls="plaster", accent="cloth_gold", element="FarHouse")
    VREGION[0] = ""
    for (element, key, region), bm in VILLAGE.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)
    VILLAGE.clear()


# --- STUD FLOWERS on the floor (owner 2026-11-22: "maybe add like studlike flowers"; "make proportions of the flowers
# SMALL, like ... an actual flower compared to a human in real life ... slightly below the roblox character's ankle").
# A fighter is 5 studs tall, its ankle about 0.45 up: nothing here is taller than 0.42. Little builds of 0.14-stud
# blocks on a 0.14 grid (Raise a Fairy's Map Style: blocks stick out only where they add shape), sown in drifts of one
# colour so they read from the camera, never on the dirt. The approved mock's own layout (floor_mock.py, seed 404).
# They replace the old style's grass blades (38.6k triangles); the same budget, cheaper to draw:
#   - ONE small palette image for every flower (8 colours, a stud printed on each block face), so a mesh is one draw;
#   - two layers, each in 2 x 2 tiles so the camera culls what is behind it: A (phones keep it) holds FLOWER_SHARE_A of
#     the flowers, B the rest (MapEnvironments phoneHide "_FloorFlowers_B_"); no shadows (studio_map.py);
#   - faces nobody can see are left out (a block's underside, a stem's top under its bloom).
FLOWER_U = 0.14  # one flower block, studs
FLOWER_SHARE_A = 0.4
LEAF, LEAF_LIT, LEAF_DEEP = (70, 160, 74), (132, 206, 96), (52, 128, 66)
BLOOMS = [(255, 255, 255), (255, 150, 190), (255, 220, 92), (190, 150, 250)]
YOLK = (255, 206, 60)
FLOWER_PALETTE = [LEAF, LEAF_LIT, LEAF_DEEP, YOLK] + BLOOMS  # 4 x 2 cells of 64 px
FLOWER_SPOTS = 150  # drifts


def _stud_factor(px):
    """The owner's stud texture as the mock used it: one square, px x px, the factor on a colour
    (0.45 + 0.55 x texture / 128), rows bottom-up."""
    img = bpy.data.images.load(STUD_SOURCE, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    g = buf.reshape(h, w, 4)[..., 0].astype(np.float64) * 255.0
    one = g.reshape(8, h // 8, 8, w // 8).transpose(0, 2, 1, 3).reshape(64, h // 8, w // 8).mean(axis=0)
    k = one.shape[0] // px
    return 0.45 + 0.55 * one.reshape(px, k, px, k).mean(axis=(1, 3)) / 128.0


def _flower_palette(path):
    """256 x 128: a 64 px cell per colour, the colour everywhere and one stud printed in the cell's middle 32 px,
    which is all a block face shows (the 16 px of plain colour round it keep the next cell out of the small mips)."""
    f = _stud_factor(32)
    img = np.zeros((128, 256, 3))
    for k, rgb in enumerate(FLOWER_PALETTE):
        cx, cy = k % 4, k // 4
        cell = np.broadcast_to(P.rgb(*rgb), (64, 64, 3)).copy()
        cell[16:48, 16:48] = cell[16:48, 16:48] * f[..., None]
        img[cy * 64 : cy * 64 + 64, cx * 64 : cx * 64 + 64] = cell
    P.save_png(path, np.clip(img, 0, 1))


def floor_flowers():
    rng = random.Random(404)  # the mock's seed and order of draws: the layout the owner approved
    lay = random.Random(77)  # which layer a flower goes to (its own stream, so the layout above never changes)
    U = FLOWER_U
    mat = None
    if not DRY:
        path = os.path.join(TEX, f"Map_{NAME}_FloorFlowers_Color.png")
        _flower_palette(path)
        mat = S.image_material(f"Map_{NAME}_FloorFlowers_Painted", {"colour": path}, roughness=0.9)
    bags = {}  # (layer, tile) -> (bmesh, uv layer)
    here = [None]  # the bag the flower being built goes into

    def cube(rgb, x, y, z, s=U, h=None, top=True):
        """A block whose corner is at (x, y, z); no underside (it sits on the floor or on a block)."""
        bm, uvl = here[0]
        h = s if h is None else h
        k = FLOWER_PALETTE.index(rgb)
        u0, v0 = (k % 4 * 64 + 16) / 256.0, (k // 4 * 64 + 16) / 128.0
        uvs = ((u0, v0), (u0 + 0.125, v0), (u0 + 0.125, v0 + 0.25), (u0, v0 + 0.25))
        vs = [bm.verts.new((x + dx * s, y + dy * s, z + dz * h)) for dz in (0, 1) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) + (((4, 5, 6, 7),) if top else ()):  # wound to face out
            face = bm.faces.new([vs[q] for q in f])
            for lp, uv in zip(face.loops, uvs):
                lp[uvl].uv = uv

    def tulip(x, y, bloom):  # a stem of one or two blocks, a bloom block: 0.28 to 0.42 tall
        hgt = rng.choice((1, 1, 2))
        cube(LEAF, x, y, 0.0, h=U * hgt, top=False)
        cube(bloom, x, y, U * hgt)

    def daisy(x, y, bloom):  # a flat 2 x 2 of petals, a yolk block in the middle: 0.2 tall
        cube(bloom, x - U / 2, y - U / 2, 0.0, s=U * 2, h=U * 0.5)
        cube(YOLK, x, y, U * 0.5)

    def tuft(x, y, _bloom):  # two or three blades of grass
        for dx, dy in rng.sample([(0, 0), (1, 0), (0, 1), (-1, 0)], rng.randint(2, 3)):
            cube(rng.choice((LEAF, LEAF_LIT, LEAF_DEEP)), x + dx * U, y + dy * U, 0.0, h=U * rng.choice((1, 2, 2.6)))

    def snap(v):
        return round(v / U) * U

    # the mock's first drift stood at its close-up fighter's feet (the nearest clear ground to (34, -58)): kept, so
    # the draws and so the whole layout match the picture he approved
    show = min(((float(DIRT_X[i, j]), float(DIRT_Y[i, j])) for i in range(DIRT_X.shape[0]) for j in range(DIRT_X.shape[1])
                if DIRT_RAD[i, j] < 120 and not DIRT_MASK[max(0, i - 4):i + 5, max(0, j - 4):j + 5].any()),
               key=lambda q: math.hypot(q[0] - 34.0, q[1] + 58.0))
    DATA["flower_show"] = [round(show[0], 2), round(show[1], 2)]  # Blender x, y: the review's close-up stands here
    spots = [(show[0] + 1.2, show[1] + 1.0)] * 3 + [(22.0, 12.0), (-26.0, -2.0)]
    for _c in range(FLOWER_SPOTS):
        a, r = rng.uniform(0, math.tau), RADIUS * math.sqrt(rng.uniform(0.01, 0.92))
        spots.append((math.cos(a) * r, math.sin(a) * r))
    count = {"A": 0, "B": 0}
    for cx, cy in spots:
        bloom = rng.choice(BLOOMS)
        spread = 1.6 if (cx, cy) == spots[0] else rng.uniform(2.0, 5.0)
        for _f in range(rng.randint(9, 20)):
            x, y = snap(cx + rng.gauss(0, spread)), snap(cy + rng.gauss(0, spread))
            if math.hypot(x, y) > RADIUS - 4 or on_dirt(x, y):
                continue
            layer = "A" if lay.random() < FLOWER_SHARE_A else "B"
            key = (layer, f"{1 if x < 0 else 2}{1 if -y < 0 else 2}")  # tiles by arena-local x and z (z = -y)
            # in or at the pond (or on a cell the pond turned to dirt): drawn all the same, so every other flower keeps
            # its place in the approved layout, then thrown away
            gone = POND_ON and (float(pond_rho(x, y)) < 1.08 or on_floor_dirt(x, y))
            if gone:
                key = ("gone", "")
            if key not in bags:
                bm = bmesh.new()
                bags[key] = (bm, bm.loops.layers.uv.new("UVMap"))
            here[0] = bags[key]
            rng.choices((tulip, daisy, tuft), weights=(4, 4, 3))[0](x, y, bloom if rng.random() < 0.85 else rng.choice(BLOOMS))
            if gone:
                count["gone"] = count.get("gone", 0) + 1
                continue
            count[layer] += 1
    made = {"A": 0, "B": 0}
    tallest = 0.0
    for (layer, tile), (bm, _uvl) in sorted(bags.items()):
        if layer == "gone":
            bm.free()
            continue
        tallest = max(tallest, max(v.co.z for v in bm.verts))
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        obj = make(f"Map_{NAME}_FloorFlowers", f"{layer}_{tile}", "leaf_lip", bm, "Map")
        if obj is None:
            continue
        if mat is not None:
            obj.data.materials.append(mat)
            PAINTED.append(obj)
        made[layer] += len(obj.data.polygons)
    assert tallest <= 0.42 + 1e-6, f"a flower is {tallest} studs tall: over the ankle"
    print("FLOOR FLOWERS", count, "flowers;", made, "triangles;", len(bags), "meshes; tallest", round(tallest, 3), flush=True)


# --- packing the islands (fix round 2026-11-22, owner: "make sure the islands are kinda packed with stuff so it adds
# detail, and makes it so players fighting can catch a glimpse of the amount of detail") -----------------------------
# Everything here is big enough to read at 700-1,300 studs (houses 25-45 studs, trees about 35, haystacks 12): the
# kit's 1-10 stud pieces are specks at that range. Cheap merged meshes (far_tree, haystacks, hedges), houses through
# house() so each island's houses are a handful of meshes (region = the island).
def haystack(x, z, s, rng, region):
    y = H(x, z)
    b = bmesh.new()
    ring_prism(b, [(5.5 * s, -1.0), (6.0 * s, 5.0 * s), (4.6 * s, 8.5 * s), (0.8 * s, 12.0 * s)], 9)
    add("Crops", "Hay", "crop_hay", b, Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z"), region=grp(region))


def dovecote(x, z, rng, region):
    """A tall round dovecote: a stone drum, a plaster upper with rows of holes (dark bands), a conical slate cap."""
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y))
    vput("Village", "stone_wall", (lambda b: (ring_prism(b, [(13.0, -6.0), (12.5, 18.0)], 12), b)[1])(bmesh.new()), m, region=region)
    vput("Village", "plaster_sand", (lambda b: (ring_prism(b, [(11.5, 18.0), (10.5, 52.0)], 12), b)[1])(bmesh.new()), m, region=region)
    for hb in (26.0, 34.0, 42.0):
        bb = bmesh.new()
        annulus(bb, 10.6, 11.6, hb, hb + 2.2, 12)
        vput("Village", "bark_door", bb, m, region=region)
    cap = bmesh.new()
    ring_prism(cap, [(14.0, 51.0), (13.0, 54.0), (1.0, 80.0)], 12)
    vput("Village", "stone_slate", cap, m, region=region)
    vput("Village", "cloth_gold", bbox((1.6, 1.6, 6.0), 0.3), m @ T(0, 0, 79.0), region=region)


def spots_on(isl, count, rng, inner=0.0, outer=0.78, gap=30.0, taken=None):
    """Up to `count` points on an island's top between `inner` and `outer` of its size, `gap` studs apart."""
    _n, cx, cz, rx, rz = isl[:5]
    taken = taken if taken is not None else []
    out = []
    for _try in range(count * 30):
        if len(out) >= count:
            break
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.uniform(inner * inner, outer * outer))
        x, z = cx + math.cos(a) * rx * r, cz + math.sin(a) * rz * r
        if any(math.hypot(x - tx, z - tz) < gap for tx, tz in taken + out):
            continue
        out.append((x, z))
    taken.extend(out)
    return out


HOUSE_KINDS = [
    ("bark_thatch", "plaster", "cloth_teal", 1),
    ("stone_slate", "plaster_sand", "cloth_coral", 2),
    ("bark_moss", "plaster_sage", "cloth_gold", 1),
    ("bark_thatch", "plaster_sand", "paint_sage", 1),
    ("stone_slate", "plaster", "cloth_gold", 2),
    ("bark_thatch", "plaster_sage", "cloth_coral", 1),
]


def hamlet(isl, houses, trees, rng, taken, inner=0.0, outer=0.7, small=False, element="Village"):
    """Houses facing the island's middle, gardens of trees between them."""
    _n, cx, cz = isl[:3]
    VREGION[0] = isl[0]
    for k, (x, z) in enumerate(spots_on(isl, houses, rng, inner, outer, 46.0 if not small else 38.0, taken)):
        roof, walls, accent, storeys = HOUSE_KINDS[(k + len(taken)) % len(HOUSE_KINDS)]
        w = rng.uniform(26, 34) if small else (rng.uniform(32, 40) if storeys == 1 else rng.uniform(26, 32))
        house(x, z, facing(x, z, cx, cz) + rng.uniform(-0.3, 0.3), w, rng.uniform(20, 25), rng.uniform(12, 14), rng,
              roof=roof, walls=walls, accent=accent, storeys=storeys, chimney=rng.random() < 0.8,
              door_side=rng.choice((-1.0, 0.0, 1.0)), element=element)
    VREGION[0] = ""
    for x, z in spots_on(isl, trees, rng, 0.0, 0.88, 16.0, taken):
        far_tree(x, z, rng.uniform(2.6, 3.6), rng, region=isl[0])


def pack():
    rng = random.Random(331)
    taken = {name: [] for name in ISLE}
    # the village: a second, looser ring of cottages out to the island's edge, trees in every garden
    v = ISLE["Village"]
    taken["Village"] += [(VC[0], VC[1]), (VC[0] + 10, VC[1] - 165), (VC[0] + 225, VC[1] - 60)]
    for a in range(12):  # keep the first ring's houses and the green clear
        taken["Village"].append((VC[0] + math.cos(a / 12 * math.tau) * 140, VC[1] + math.sin(a / 12 * math.tau) * 112))
    hamlet(v, 9, 26, rng, taken["Village"], inner=0.72, outer=0.9, small=True)
    # the mill's island: the miller's house, a barn, haystacks, trees
    m = ISLE["Mill"]
    taken["Mill"].append(MILL)
    taken["Mill"].append((MILL[0], MILL[1]))
    hamlet(m, 2, 9, rng, taken["Mill"], inner=0.45, outer=0.75)
    for x, z in spots_on(m, 4, rng, 0.4, 0.8, 18.0, taken["Mill"]):
        haystack(x, z, rng.uniform(0.9, 1.2), rng, "Mill")
    # the farm: cottages, haystacks across the fields' edges, an orchard row
    f = ISLE["Farm"]
    taken["Farm"] += [(f[1] - 85, f[2] + 15), (f[1] + 95, f[2] - 45), (f[1] + 20, f[2] + 110), (f[1] + 105, f[2] + 85)]
    hamlet(f, 3, 14, rng, taken["Farm"], inner=0.55, outer=0.85, small=True)
    for x, z in spots_on(f, 7, rng, 0.5, 0.88, 16.0, taken["Farm"]):
        haystack(x, z, rng.uniform(0.9, 1.3), rng, "Farm")
    # the groves: a woodcutter's hut each and denser woods
    for name in ("GroveE", "GroveW"):
        hamlet(ISLE[name], 1, 10, rng, taken[name], inner=0.2, outer=0.6, small=True)
    # NEW: the orchard (east): rows of fruit trees, a cider barn, beehive stacks (haystacks' shape, gold)
    o = ISLE["Orchard"]
    _n, cx, cz, rx, rz = o[:5]
    for i in range(-6, 7):
        for j in range(-4, 5):
            x, z = cx + i * 26 + (13 if j % 2 else 0), cz + j * 24
            if ((x - cx) / (rx * 0.82)) ** 2 + ((z - cz) / (rz * 0.82)) ** 2 > 1 or math.hypot(x - (cx + 40), z - (cz - 20)) < 45:
                continue
            far_tree(x, z, rng.uniform(2.2, 2.8), rng, key=rng.choice(["leaf_tree", "leaf_treegold", "leaf_tree"]), region="Orchard")
    VREGION[0] = "Orchard"
    house(cx + 40, cz - 20, facing(cx + 40, cz - 20, 0.0, 0.0), 50, 30, 18, rng, roof="stone_slate", walls="bark_timber",
          accent="bark_door", chimney=False, element="Village")
    VREGION[0] = ""
    # NEW: the hamlet (west): a small village round a well
    hm = ISLE["Hamlet"]
    well(hm[1], hm[2])
    taken["Hamlet"].append((hm[1], hm[2]))
    hamlet(hm, 8, 22, rng, taken["Hamlet"], inner=0.3, outer=0.8)
    # NEW: the pasture (the lobby's east flank): hedged paddocks, a hay barn, haystacks
    p = ISLE["Pasture"]
    _n, cx, cz, rx, rz = p[:5]
    for (ox, oz, w, d) in ((-50, -20, 90, 70), (55, 25, 80, 60)):
        hedge([(cx + ox - w / 2, cz + oz - d / 2), (cx + ox + w / 2, cz + oz - d / 2), (cx + ox + w / 2, cz + oz + d / 2), (cx + ox - w / 2, cz + oz + d / 2)], rng, closed=True, region="Pasture")
    VREGION[0] = "Pasture"
    house(cx + 70, cz - 55, facing(cx + 70, cz - 55, 0.0, 0.0), 44, 28, 16, rng, roof="bark_thatch", walls="bark_timber",
          accent="bark_door", chimney=False, element="Village")
    VREGION[0] = ""
    taken["Pasture"] += [(cx + 70, cz - 55)]
    for x, z in spots_on(p, 6, rng, 0.0, 0.8, 18.0, taken["Pasture"]):
        haystack(x, z, rng.uniform(0.9, 1.3), rng, "Pasture")
    for x, z in spots_on(p, 10, rng, 0.6, 0.9, 16.0, taken["Pasture"]):
        far_tree(x, z, rng.uniform(2.6, 3.4), rng, region="Pasture")
    # NEW: the dovecote (the lobby's west flank): a tall dovecote, a cottage, a walled garden of trees
    dc = ISLE["Dovecote"]
    dovecote(dc[1], dc[2], rng, "Dovecote")
    taken["Dovecote"].append((dc[1], dc[2]))
    hamlet(dc, 2, 14, rng, taken["Dovecote"], inner=0.35, outer=0.75)
    # the far islands: a cluster of houses each among their trees
    for name in ("FarNE", "FarNW", "FarN"):
        hamlet(ISLE[name], 4, 0, rng, taken[name], inner=0.0, outer=0.6, small=True, element="FarHouse")
    for (element, key, region), bm in VILLAGE.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)
    VILLAGE.clear()


def meadow_cameras():
    """The standard views, a fighter's eye in all four directions (the owner's rule: no empty arc of sky), and the new
    floor up close: behind a fighter, at the ankle beside a flower drift, and straight down."""
    cams = standard_cameras()
    for name, (tx, tz) in (("LookN", (0, -900)), ("LookE", (900, 0)), ("LookS", (0, 900)), ("LookW", (-900, 0))):
        cams[name] = C.camera(name, W(0, 0, 14.0), W(tx, tz, 40.0), lens=22)
    sx, sy = DATA.get("flower_show", (34.0, -58.0))
    cams["Play"] = C.camera("Play", (3, -66, 12.5), (0, 60, 8.0), lens=20)
    cams["Ankle"] = C.camera("Ankle", (sx + 5.5, sy - 6.0, 1.5), (sx + 0.6, sy + 0.6, 0.75), lens=30)
    cams["Feet"] = C.camera("Feet", (16, -64, 6.0), (-4, -40, 1.0), lens=28)
    cams["Top"] = C.camera("Top", (0, -1, 2.9 * RADIUS), (0, 0, 0), lens=28)
    if POND_ON:  # the pond sheet's three views
        cams["PondFight"] = C.camera("PondFight", (6.0, -46.0, 9.5), (0.0, 4.0, -0.5), lens=24)
        cams["PondWade"] = C.camera("PondWade", (-6.0, -21.0, 4.8), (4.0, 3.0, -0.4), lens=26)
        cams["PondOver"] = C.camera("PondOver", (62.0, -88.0, 70.0), (0.0, 0.0, -1.0), lens=30)
    return cams


# --- the review scene: the game's stud look on the floor (in the game a Texture; here the owner's texture printed by
# the material), a few fighters for scale, and in a --near build the islands of the earlier full build -------------
def _stud_material(name, rgb, studs_per_square=1.0):
    """The approved mock's floor material: the flat colour x (0.45 + 0.55 x the stud texture / mid grey)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    k = 1.0 / (8.0 * studs_per_square)  # the image holds 8 x 8 squares
    mp.inputs["Scale"].default_value = (k, k, k)
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(STUD_SOURCE, check_existing=True)
    img.image.colorspace_settings.name = "Non-Color"
    img.extension = "REPEAT"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = 0.55 / (128.0 / 255.0)
    mul.inputs[2].default_value = 0.45
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs[0].default_value = tuple((c / 255.0) ** 2.2 for c in rgb)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs[0], sc.inputs["Scale"])
    nt.links.new(sc.outputs["Vector"], p.inputs["Base Color"])
    return m


def _fighter(x, y, shirt, face, z=0.0):
    ink, skin, top = flat_material("fighter", (30, 32, 46)), flat_material("fighter", (240, 200, 160)), flat_material("fighter", shirt)
    col = preview_collection()
    for size, off, m in (((0.95, 0.95, 2.0), (-0.5, 0, 1.0), ink), ((0.95, 0.95, 2.0), (0.5, 0, 1.0), ink), ((2.0, 1.0, 2.0), (0, 0, 3.0), top),
                         ((0.95, 0.95, 2.0), (-1.5, 0, 3.0), top), ((0.95, 0.95, 2.0), (1.5, 0, 3.0), top), ((1.25, 1.25, 1.25), (0, 0, 4.65), skin)):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        me = bpy.data.meshes.new("fighter")
        b.to_mesh(me)
        b.free()
        me.materials.append(m)
        o = bpy.data.objects.new("PreviewFighter", me)
        col.objects.link(o)
        v = Matrix.Rotation(face, 4, "Z") @ Vector(off)
        o.matrix_world = Matrix.Translation((x + v.x, y + v.y, z + v.z)) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Diagonal((*size, 1.0))


_base_add_lobby = add_lobby


def add_lobby():
    """base.run calls this once the export is written, just before the review renders."""
    if not DRY:
        for obj, rgb in ((bpy.data.objects.get(f"Map_{NAME}_Floor_Grass"), GRASS), (bpy.data.objects.get(f"Map_{NAME}_Floor_Dirt"), DIRT)):
            if obj is not None:
                obj.data.materials.clear()
                obj.data.materials.append(_stud_material(obj.name + "_Studs", rgb))
        for (x, y, shirt, face) in ((0, -46, (52, 96, 214), 0.0), (-22, -6, (238, 96, 92), 2.6), (26, 8, (250, 206, 70), -2.2), (-66, 52, (60, 196, 200), 1.0),
                                    (80, 40, (190, 150, 240), 3.6), (8, 92, (246, 146, 70), 0.3)):
            _fighter(x, y, shirt, face)
        sx, sy = DATA.get("flower_show", (34.0, -58.0))
        _fighter(sx, sy, (60, 170, 90), 0.5)
        if POND_ON:  # the pond's studded shore and bed, the water as on the sheet (80% opaque), someone wading
            for part, rgb in (("PondShore", POND_SAND), ("PondBed", POND_WET)):
                obj = bpy.data.objects.get(f"Map_{NAME}_Floor_{part}")
                if obj is not None:
                    obj.data.materials.clear()
                    obj.data.materials.append(_stud_material(obj.name + "_Studs", rgb))
            for band in ("Water", "WaterDeep", "WaterLip"):
                water = bpy.data.objects.get(f"Map_{NAME}_Pond_{band}")
                if water is not None:
                    bsdf = water.data.materials[0].node_tree.nodes["Principled BSDF"]
                    bsdf.inputs["Alpha"].default_value = 1.0 - POND_WATER_CLEAR
                    bsdf.inputs["Roughness"].default_value = 0.35
            _fighter(*POND_WADE, (52, 96, 214), 2.4, z=-float(pond_bed(*POND_WADE)))
    if NEAR_ONLY:
        build = os.path.join(MAPS, "out", "suite", ISLANDS_FROM)
        col = preview_collection()
        skip = ("_Floor_", "_Lip_", f"Map_{NAME}_Soil_", "_Crag_", "_Core_", "_FieldGrass_", "_FloorFlowers_")
        for f in sorted(os.listdir(os.path.join(build, "export"))):
            if f.endswith(".glb"):
                for o in _import_glb(os.path.join(build, "export", f), col):
                    if any(k in o.name for k in skip):
                        bpy.data.objects.remove(o, do_unlink=True)
        PLACE.extend(json.load(open(os.path.join(build, "placements.json"), encoding="utf-8")))  # for the renders only
    _base_add_lobby()


def more():
    """M4: the six new islands' own things (meadow_more.py), after pack() so they can use every helper above."""
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meadow_more.py")
    exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), globals())
    more_islands()  # noqa: F821  (meadow_more.py's)


BUILDERS = [surface, edge, crag, pond, floor_flowers] if NEAR_ONLY else [surface, edge, crag, pond, islands, village, farm, groves, pack, floor_flowers]
if NEXT and not NEAR_ONLY:
    BUILDERS.insert(BUILDERS.index(pack) + 1, more)
ART = next((a for a in sys.argv if a == "--art" or a.startswith("--art=")), None)
if ART:  # ONLY what the art pass changed, for a patch upload (art_patch_export.py); --art=mill (artpass-2: the pond, the
    # mill), --art=rim (artpass-3: the lip, the soil, the rock) and --art=houses (artpass-4: the houses, the farm's
    # crops) build one piece of it
    BUILDERS = {"--art": [surface, edge, crag, pond, islands, village, farm, groves, pack], "--art=mill": [surface, pond, mill_only],
                "--art=rim": [surface, edge, crag], "--art=houses": [islands, village, farm, groves, pack],
                "--art=floor": [surface, pond]}[ART]  # artpass-7: the cut floor and the pond's bank (meadow_floor.py)
    if ART == "--art=houses":  # the islands, trees and hedges are built (the houses stand on them and take their
        # shade in the bake) but only this piece's meshes are PAINTED; the rest of that build is not for upload
        ART_ONLY = ("_Village_", "_Farm_", "_FarHouse_", "_Crops_Wheat", "_Crops_Furrow", "_Crops_Green", "_Crops_Sage", "_Crops_Bales")
        _art_bake = K["bake_paint"]
        K["bake_paint"] = lambda obj, px: _art_bake(obj, px) if any(k in obj.name for k in ART_ONLY) else print("NOT PAINTED (not this piece's)", obj.name, flush=True)  # noqa: E731
run(NAME, BUILDERS, cameras=meadow_cameras)
