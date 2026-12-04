"""MAP 4's GAME EXPORT (map4s-1, 2026-12-02): the painted, sharp, moving map (castle_r3_sharp) as Roblox meshes.

    python castle_bake.py ... merge ... castle_r3_sharp                                   # the sharp map (castle_bake.py)
    blender -b --factory-startup -P castle.py -- ../out/suite/castle_g0_arena --dry --no-render --only Arena   # the arena's body
    blender -b ../out/suite/castle_r3_sharp/castle.blend -P castle_game.py -- ../out/suite/castle_game
        -> export/castle_<n>.glb (no pictures in them, vertex colours "Shade"), export/castle_floor.glb, manifest.json, textures.json
           (mesh -> sheet), life.json (every moving part: its frame and its parent), landmarks.json, collision.json, placements.json,
           sheets/life_atlas.png, raw.bin + raw.json (the same meshes for a play test's preview, work/map4s-1)

WHAT IT DOES
  1. THE MOVING PIECES are cut out by castle_life.py itself (A to G; H, the smoke and birds, is piece 2's own), so piece 2's keys fit the
     very same parts: one mesh a part, Map_Castle_Life_<name>, standing as it stands at the loop's first frame. A part painted with one
     sheet keeps it; the many-coloured ones (people, knights, banners) share ONE small picture of all their sheets (life_atlas.png, a
     4 x 4 grid of 512 px): 331 parts stay 331 meshes instead of 779.
  2. THE STILL MAP is joined by sheet and sector (the sheets are shared, so this costs nothing and saves draw calls), and cut so that
     what makes the silhouettes (island, wall, roof, seats, trees) is apart from the small things (yards, cloth).
  3. NO LOW-GRAPHICS COPY. Measured 2026-12-02 (work/map4s-1/cull.py): at the lowest level a mesh is drawn only when the nearest point of
     its bounds is within about 500 studs of the camera, whatever its size; from level 4 up all is drawn. So everything still, the crowd,
     the sails and the eggs carry ONE ANCHOR TRIANGLE (0.05 studs) at 150 from the middle on their own side, inside the arena's body (the lobby at 250 to 300 south reaches them too): the real painted
     map stands at every setting (the islands' small things too: without them the tiltyard's tree tops hung in the air). The far ring and
     the other moving parts have none: at the lowest level they go, as a saving.
  4. THE FLOOR is castle_floor.py's, cut on ONE plane: flags, joints, bricks and kerbs share their outlines (a constrained
     triangulation), nothing lies over anything.
Axes: arena-local Roblox x, y, z = Blender x, z, -y.
"""
import json
import math
import os
import shutil
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
# map4s-5 (2026-12-03): with --delta-from=<an uploaded build> only the meshes that differ from it go into export/castle_delta.glb (delta.json
# says which). The life parts already in the place stay as they are: castle_life_game.py keeps their frames from that build's life.json
OLD = next((os.path.abspath(a.split("=", 1)[1]) for a in ARGS if a.startswith("--delta-from=")), None)
SUITE = os.path.join(HERE, "..", "out", "suite")
SHEETS = os.path.join(SUITE, "castle_sheets")
ARENA = os.path.join(SUITE, "castle_g0_arena")
for d in ("export", "sheets"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

SECTOR = {"Keep": "N", "Bridge": "N", "Forest": "N", "RoyalStand": "NE", "Abbey": "NE", "GreatStand": "NW", "Roost": "NW", "Village": "W", "FallenStand": "SW",
          "Smithy": "SW", "OldStand": "SE", "Siege": "SE", "Tiltyard": "E"}
STANDS = ("RoyalStand", "GreatStand", "OldStand", "FallenStand")
MASS = ("Island", "Wall", "Roof", "Seat", "Trees")
ANCHOR_R, ANCHOR_Z, TRI_CAP = 150.0, -20.0, 19500
AZ = {"N": 90, "NE": 45, "E": 0, "SE": -45, "SW": -135, "W": 180, "NW": 135}
CELL, GRID = 512, 4
SHEET_PX = 1024

# --- 1. the moving pieces, cut by castle_life.py ------------------------------------------------------------------------------
bpy.context.scene.frame_set(1)
lf = {"__name__": "castle_life", "__file__": os.path.join(HERE, "castle_life.py"), "HERE": HERE, "hazed": lambda m: None, "LIFE_ONLY": "ABCDEFG"}
exec(compile(open(lf["__file__"], encoding="utf-8").read(), lf["__file__"], "exec"), lf)  # noqa: S102
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()


def sheet_of(m):
    im = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    return os.path.splitext(os.path.basename(im.filepath.replace("\\", "/")) or im.name)[0]


def soup(o, to_world=True):
    """An object's triangles: world positions (n, 3, 3), uvs (n, 3, 2), shade (n, 3, 3, sRGB 0..1), sheet name a triangle."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if n == 0:
        return None
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    vi, li, mi = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(n, np.int32)
    me.loop_triangles.foreach_get("vertices", vi)
    me.loop_triangles.foreach_get("loops", li)
    me.loop_triangles.foreach_get("material_index", mi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    sh = np.ones((len(me.loops), 4), np.float32)
    if "Shade" in me.color_attributes:
        q = np.empty(len(me.loops) * 4, np.float32)
        me.color_attributes["Shade"].data.foreach_get("color_srgb", q)
        sh = q.reshape(-1, 4)
    P = co[vi].reshape(-1, 3, 3)
    if np.linalg.det(M[:3, :3]) < 0:
        P = P[:, ::-1]
        li = li.reshape(-1, 3)[:, ::-1].reshape(-1)
    names = [sheet_of(m) for m in me.materials]
    return P, uv.reshape(-1, 2)[li].reshape(-1, 3, 2), sh[li][:, :3].reshape(-1, 3, 3), np.array([names[min(k, len(names) - 1)] for k in mi])


def join(parts):
    return tuple(np.concatenate([p[i] for p in parts]) for i in range(4))


# --- the arena's body: built dry, the sheets laid on here ----------------------------------------------------------------------
import castle_tex  # noqa: E402

with bpy.data.libraries.load(os.path.join(ARENA, "castle_dry.blend")) as (a, b):
    b.objects = [x for x in a.objects if x.startswith("Map_Castle_Rim_")]
rim = list(b.objects)
for o in rim:
    bpy.context.scene.collection.objects.link(o)
castle_tex.apply(rim, "Arena", SHEETS, castle_tex.records())
bpy.context.view_layer.update()

MESH, TEX = {}, {}  # name -> (P, UV, shade), name -> sheet


def add(name, P, U, S, sheet, anchor=None):
    """One mesh, cut in two when it is over the cap; `anchor` = the bearing (degrees) its anchor triangle stands at."""
    parts = [(P, U, S)]
    if len(P) > TRI_CAP:
        order = np.argsort(P.mean(1)[:, 0])
        k = math.ceil(len(P) / TRI_CAP)
        parts = [(P[i], U[i], S[i]) for i in np.array_split(order, k)]
    for i, (p, u, s) in enumerate(parts, 1):
        if anchor is not None:
            q = math.radians(anchor)
            c = np.array([math.cos(q) * ANCHOR_R, math.sin(q) * ANCHOR_R, ANCHOR_Z])
            t = np.array([[c, c + (0.05, 0, 0), c + (0, 0.05, 0.02)]])
            p, u, s = np.concatenate([p, t]), np.concatenate([u, np.full((1, 3, 2), 0.5)]), np.concatenate([s, np.ones((1, 3, 3))])
        nm = name + ("_%d" % i if len(parts) > 1 else "")
        assert nm not in MESH, nm
        MESH[nm], TEX[nm] = (p, u, s), sheet


# --- the still map, by sheet and sector ------------------------------------------------------------------------------------------
still = defaultdict(list)
src = 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_Castle_")), key=lambda o: o.name):
    got = soup(o)
    if got is None:
        continue
    src += 1
    q = o.name.split(".")[0].split("_")
    el, reg = q[2], q[4] if len(q) > 4 else ""
    still[(el, reg)].append(got)
for o in [o for o in bpy.data.objects if o.name.startswith("Life_still_")]:  # the king, the queen, the hour hand: they do not move
    i = int(o.name.split("_")[-1])
    still[("Yard", lf["REC"][i]["region"])].append(soup(o))
groups = defaultdict(list)
for (el, reg), parts in still.items():
    P, U, S, K = join(parts)
    for sh in np.unique(K):
        m = K == sh
        one = (P[m], U[m], S[m], K[m])
        if el == "Rim":
            groups[("Rim", sh, "Arena", None)].append(one)
        elif reg.startswith("Far"):
            groups[("Far", sh, reg[3:], None)].append(one)
        elif el in MASS:
            s = SECTOR[reg]
            groups[("Mass", sh, s, AZ[s])].append(one)
        elif reg in STANDS:
            groups[("Stand", sh, SECTOR[reg], AZ[SECTOR[reg]])].append(one)
        else:
            groups[("Yard", sh, SECTOR[reg], AZ[SECTOR[reg]])].append(one)
# a handful of triangles never makes a mesh: they wait in the life atlas's company below
small = defaultdict(list)
for (kind, sh, sec, az), parts in sorted(groups.items(), key=lambda x: str(x[0])):
    P, U, S, K = join(parts)
    if len(P) < 400 and kind in ("Stand", "Yard") and (sh.startswith(("cloth", "skin", "bark", "metal", "hide", "bone")) or sh == "paint_plaster") and sh != "cloth_ember":
        small[(kind, sec, az)].append((P, U, S, K))
        continue
    add("Map_Castle_%s_%s_%s" % (kind, sh.replace("_", "").replace("MapCastleClothEggRoostColor", "egg"), sec), P, U, S, sh, az)

# --- the moving parts ---------------------------------------------------------------------------------------------------------------
cells, life, many = [], {}, []


def in_atlas(P, U, S, K):
    V = U.copy()
    for sh in np.unique(K):
        if sh not in cells:
            cells.append(sh)
        c = cells.index(sh)
        m = K == sh
        inset = np.clip(U[m], 0.0, 1.0) * 0.98 + 0.01
        V[m] = np.stack([(c % GRID + inset[..., 0]) / GRID, 1.0 - (c // GRID + 1.0 - inset[..., 1]) / GRID], -1)
    return P, V, S


kinds = defaultdict(int)
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Life_") and not o.name.startswith("Life_still_")), key=lambda o: o.name):
    got = soup(o)
    if got is None:
        continue
    P, U, S, K = got
    nm = "Map_Castle_Life_" + o.name[5:].replace("_", "")
    sheets = np.unique(K)
    az = None
    if o.name.startswith(("Life_crowd_", "Life_sail_", "Life_egg_", "Life_royal_")):  # (a sail's few degrees move its anchor a few studs, under the floor;
        # the king and queen kept theirs: in the still yard they stood at every graphics level, map4s-5)
        c = P.reshape(-1, 3).mean(0)
        az = math.degrees(math.atan2(c[1], c[0]))
    if len(sheets) == 1:
        add(nm, P, U, S, str(sheets[0]), az)
    else:
        add(nm, *in_atlas(P, U, S, K), "life_atlas", az)
    life[nm] = {"blender": o.name, "parent": o.parent.name if o.parent else None, "piece": o.users_collection[0].name[5:], "m": [[round(v, 5) for v in r] for r in o.matrix_world]}
    kinds[life[nm]["piece"]] += 1
for (kind, sec, az), parts in small.items():
    add("Map_Castle_%s_mixed_%s" % (kind, sec), *in_atlas(*join(parts)), "life_atlas", az)
assert len(cells) <= GRID * GRID, cells

# the atlas: each sheet drawn small into its cell
atlas = np.ones((GRID * CELL, GRID * CELL, 4), np.float32)
for c, sh in enumerate(cells):
    im = bpy.data.images.load(os.path.join(SHEETS, sh + ".png"))
    im = im.copy()
    n = im.size[0]
    px = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(n, n, 4)
    if n >= CELL:
        k = n // CELL
        px = px.reshape(CELL, k, CELL, k, 4).mean((1, 3))
    else:
        px = np.repeat(np.repeat(px, CELL // n, 0), CELL // n, 1)
    x, y = (c % GRID) * CELL, (GRID - 1 - c // GRID) * CELL  # rows from the bottom
    atlas[y:y + CELL, x:x + CELL] = px
im = bpy.data.images.new("life_atlas", GRID * CELL, GRID * CELL, alpha=False)
im.pixels.foreach_set(atlas.ravel())
im.filepath_raw = os.path.join(OUT, "sheets", "life_atlas.png")
im.file_format = "PNG"
im.save()
used = sorted(set(TEX.values()) - {"life_atlas", ""})
for sh in used:
    p = os.path.join(SHEETS, sh + ".png")
    if not os.path.exists(p):
        p = os.path.join(SUITE, "castle_r3_sharp", "textures", sh + ".png")
    im = bpy.data.images.load(p)
    n = im.size[0]
    if n <= SHEET_PX:
        shutil.copyfile(p, os.path.join(OUT, "sheets", sh + ".png"))
        continue
    # half the pixels (map4s-1): from the floor's edge, the nearest a fighter can stand, a 1080p screen shows 4 pixels a stud of a
    # stand's wall and a 1024 sheet still has 9.8; seen so in the game (Map 4 sheets/15); a quarter of the memory
    px = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(px)
    k = n // SHEET_PX
    px = px.reshape(SHEET_PX, k, SHEET_PX, k, 4).mean((1, 3))
    q = bpy.data.images.new(sh, SHEET_PX, SHEET_PX, alpha=False)
    q.pixels.foreach_set(px.ravel())
    q.filepath_raw = os.path.join(OUT, "sheets", sh + ".png")
    q.file_format = "PNG"
    q.save()

# --- 4. the floor on one plane ------------------------------------------------------------------------------------------------------
import castle_floor  # noqa: E402


R = castle_floor.R
floor = castle_floor.cut()
floor_stats = {}
for key, t in sorted(floor.items()):
    t = np.array(t)
    e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    floor_stats[key] = (len(t), round(float(np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2)))
    add("Map_Castle_Floor_%s" % key, t, t[..., :2] / (2 * R) + 0.5, np.ones((len(t), 3, 3)), "")
print("FLOOR", floor_stats, "area sum", sum(v[1] for v in floor_stats.values()), "disc", round(math.pi * R * R), flush=True)

# --- the meshes and the export ------------------------------------------------------------------------------------------------------
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.context.scene.collection.children):
    bpy.context.scene.collection.children.unlink(c)
objs = {}
for nm, (P, U, S) in sorted(MESH.items()):
    flat = np.round(P.reshape(-1, 3), 4)
    uq, inv = np.unique(flat, axis=0, return_inverse=True)
    F3 = inv.reshape(-1, 3)
    good = (F3[:, 0] != F3[:, 1]) & (F3[:, 1] != F3[:, 2]) & (F3[:, 0] != F3[:, 2])
    _u, first = np.unique(np.sort(F3, axis=1), axis=0, return_index=True)  # the same three corners twice: a broken mesh
    one = np.zeros(len(F3), bool)
    one[first] = True
    good &= one
    F3, U, S = F3[good], U[good], S[good]
    me = bpy.data.meshes.new(nm)
    me.from_pydata([tuple(v) for v in uq], [], [tuple(int(i) for i in f) for f in F3])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.reshape(-1).astype(np.float32))
    ca = me.color_attributes.new("Shade", "FLOAT_COLOR", "CORNER")
    # "color", not "color_srgb": the GLB writes an attribute's LINEAR numbers, Roblox's importer keeps those numbers as they are and draws
    # them as sRGB (measured 2026-12-02: GetColor of an imported mesh read 0.654 where the shade was 0.821). So the linear slot holds the
    # sRGB number, and what arrives in the game is the approved shade.
    ca.data.foreach_set("color", np.concatenate([S.reshape(-1, 3), np.ones((len(F3) * 3, 1))], 1).clip(0, 1).reshape(-1).astype(np.float32))
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    me.update()
    o = bpy.data.objects.new(nm, me)
    bpy.context.scene.collection.objects.link(o)
    objs[nm] = o
bpy.context.view_layer.update()
files, cur, n = [], [], 0
for nm in sorted(objs):
    if "_Floor_" in nm:
        continue
    t = len(objs[nm].data.polygons)
    if cur and n + t > 90000:
        files.append(cur)
        cur, n = [], 0
    cur.append(nm)
    n += t
files.append(cur)
files.append([nm for nm in sorted(objs) if "_Floor_" in nm])
man = {"map": "Castle", "oval": [castle_floor.R, castle_floor.R], "meshes": {}, "files": []}
for i, group in enumerate(files, 1):
    for o in objs.values():
        o.select_set(o.name in group)
    is_floor = "_Floor_" in group[0]
    path = os.path.join(OUT, "export", "castle_%d.glb" % i)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials="NONE", export_skins=False, export_animations=False,
                              **({"export_vertex_color": "NONE"} if is_floor else {"export_vertex_color": "NAME", "export_vertex_color_name": "Shade", "export_all_vertex_colors": False}))
    mb = round(os.path.getsize(path) / 1e6, 2)
    assert mb < 19.5, (path, mb)
    man["files"].append({"file": os.path.basename(path), "mb": mb, "meshes": group})
    for nm in group:
        co = np.empty(len(objs[nm].data.vertices) * 3)
        objs[nm].data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0)
        mid, t = (lo + hi) / 2, len(objs[nm].data.polygons)
        man["meshes"][nm] = {"file": i, "key": TEX[nm], "x": round(mid[0], 3), "y": round(mid[2], 3), "z": round(-mid[1], 3), "sx": round(hi[0] - lo[0], 3), "sy": round(hi[2] - lo[2], 3),
                             "sz": round(hi[1] - lo[1], 3), "tris": t}
        assert (hi - lo).max() < 2040 and t < 20000, (nm, hi - lo, t)
    print("GLB", os.path.basename(path), mb, "MB", len(group), "meshes", flush=True)
man["triangles"] = sum(m["tris"] for m in man["meshes"].values())
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w", newline="\n"), indent=1)
json.dump(TEX, open(os.path.join(OUT, "textures.json"), "w", newline="\n"), indent=1)
json.dump({"parts": life, "atlas": cells}, open(os.path.join(OUT, "life.json"), "w", newline="\n"), indent=1)
lm = json.load(open(os.path.join(SUITE, "castle_r3_sharp", "landmarks.json"), encoding="utf-8"))
lm["near"] = ["Floor", "Rim"]
json.dump(lm, open(os.path.join(OUT, "landmarks.json"), "w", newline="\n"), indent=1)
shutil.copyfile(os.path.join(ARENA, "collision.json"), os.path.join(OUT, "collision.json"))
json.dump([], open(os.path.join(OUT, "placements.json"), "w"))

# the same meshes as raw arrays, for a play test's preview (work/map4s-1/proof_export.py's format)
raw, rows, at = [], [], 0
for nm in sorted(objs):
    me = objs[nm].data
    co, tri = np.empty(len(me.vertices) * 3), np.empty(len(me.loops), np.int32)
    me.vertices.foreach_get("co", co)
    me.loops.foreach_get("vertex_index", tri)
    co = co.reshape(-1, 3)
    uv, c = np.empty(len(me.loops) * 2, np.float32), np.empty(len(me.loops) * 4, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.color_attributes["Shade"].data.foreach_get("color", c)
    uv = uv.reshape(-1, 2)
    uv[:, 1] = 1.0 - uv[:, 1]
    b_ = np.stack([co[:, 0], co[:, 2], -co[:, 1]], -1).astype("<f4").tobytes() + tri.astype("<u4").tobytes() + uv.astype("<f4").tobytes()
    b_ += np.round(c.reshape(-1, 4)[:, :3] * 255).astype(np.uint8).tobytes()
    b_ += b"\0" * (-len(b_) % 4)
    rows.append({"name": nm, "tex": TEX[nm], "nv": len(co), "nt": len(tri) // 3, "at": at})
    raw.append(b_)
    at += len(b_)
open(os.path.join(OUT, "raw.bin"), "wb").write(b"".join(raw))
json.dump(rows, open(os.path.join(OUT, "raw.json"), "w"))
by = defaultdict(lambda: [0, 0])
for nm, m in man["meshes"].items():
    k = nm.split("_")[2]
    by[k][0] += 1
    by[k][1] += m["tris"]
print("GAME from", src, "still meshes ->", len(man["meshes"]), "meshes", man["triangles"], "triangles", dict(by), "| life", dict(kinds), "| atlas", cells, "| sheets", len(used), flush=True)

# --- map4s-5: THE DELTA against an uploaded build (harbour_sharp_game.py's way): which still meshes differ (bytes of raw.bin, then the
# triangles as an order-free set), which are new or gone. A life part the place already has is never re-sent: its frame-1 pose may differ
# (the cheering, map4s-3) and its node's frame absorbs that, so only its triangle count and paint are checked
if OLD:
    old_rows = {r["name"]: r for r in json.load(open(os.path.join(OLD, "raw.json")))}
    old_raw = open(os.path.join(OLD, "raw.bin"), "rb").read()
    old_atlas = json.load(open(os.path.join(OLD, "life.json")))["atlas"]
    assert cells == old_atlas, ("the life atlas's cells moved", cells, old_atlas)
    now = {r["name"]: (r, b) for r, b in zip(rows, raw)}

    def canon(buf, at, nv, nt, with_pos=True):
        """A mesh's triangles as sorted rows (position, uv, shade of each corner, starting at its smallest corner): order-free."""
        co = np.frombuffer(buf, "<f4", nv * 3, at).reshape(-1, 3)
        at += nv * 12
        tri = np.frombuffer(buf, "<u4", nt * 3, at).reshape(-1, 3)
        at += nt * 12
        uv = np.frombuffer(buf, "<f4", nt * 6, at).reshape(-1, 3, 2)
        at += nt * 24
        sh = np.frombuffer(buf, np.uint8, nt * 9, at).reshape(-1, 3, 3).astype(np.float64)
        parts = ([np.round(co[tri].astype(np.float64), 3)] if with_pos else []) + [np.round(uv.astype(np.float64), 4), sh]
        key = np.concatenate(parts, -1).reshape(nt, 3, -1)
        out = []
        for t in key:
            k = min(range(3), key=lambda i: tuple(t[i]))
            out.append(np.concatenate([t[k], t[(k + 1) % 3], t[(k + 2) % 3]]))
        out = np.array(out)
        return out[np.lexsort(out.T[::-1])]

    changed, new, same, life_kept, life_off = [], [], [], [], []
    for nm, (r1, b) in sorted(now.items()):
        r = old_rows.get(nm)
        if r is None:
            new.append(nm)
        elif "_Life_" in nm:
            ok = r["nv"] == r1["nv"] and r["nt"] == r1["nt"]
            if ok:
                x, y = canon(old_raw, r["at"], r["nv"], r["nt"], False), canon(b, 0, r1["nv"], r1["nt"], False)
                ok = x.shape == y.shape and np.abs(x - y).max() <= 1e-3
            (life_kept if ok else life_off).append(nm)
        elif r["nv"] != r1["nv"] or r["nt"] != r1["nt"]:
            changed.append(nm)
        elif old_raw[r["at"]:r["at"] + len(b)] != b:
            x, y = canon(old_raw, r["at"], r["nv"], r["nt"]), canon(b, 0, r1["nv"], r1["nt"])
            (changed if x.shape != y.shape or np.abs(x - y).max() > 1e-3 else same).append(nm)
        else:
            same.append(nm)
    gone = sorted(set(old_rows) - set(now))
    a, b = os.path.join(OLD, "sheets", "life_atlas.png"), os.path.join(OUT, "sheets", "life_atlas.png")
    atlas_same = open(a, "rb").read() == open(b, "rb").read()
    for o in objs.values():
        o.select_set(o.name in changed or o.name in new)
    dp = os.path.join(OUT, "export", "castle_delta.glb")
    bpy.ops.export_scene.gltf(filepath=dp, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_materials="NONE",
                              export_skins=False, export_animations=False, export_vertex_color="NAME", export_vertex_color_name="Shade", export_all_vertex_colors=False)
    delta = {"from": OLD, "changed": changed, "new": new, "gone": gone, "same": len(same), "life_kept": len(life_kept), "life_off": life_off, "atlas_same": atlas_same,
             "glb_mb": round(os.path.getsize(dp) / 1e6, 3), "triangles": {n: len(objs[n].data.polygons) for n in changed + new}}
    json.dump(delta, open(os.path.join(OUT, "delta.json"), "w", newline="\n"), indent=1)
    print("DELTA changed", changed, "new", new, "gone", gone, "same", len(same), "life kept", len(life_kept), "life off", life_off, "atlas same", atlas_same,
          "glb", delta["glb_mb"], "MB", flush=True)
