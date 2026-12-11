"""THE GRASS MAP's SHARP GAME EXPORT (M4, 2026-12-11): quarry_sharp_game.py's method (castle_game.py's, read its docstring) on
meadow_tex.py's painted --next build.

    blender -b --factory-startup -P meadow.py -- ../out/suite/meadow_n1_dry --dry --no-render --next
    blender -b ../out/suite/meadow_n1_dry/meadow_dry.blend -P meadow_tex.py -- ../out/suite/meadow_sheets ../out/suite/meadow_n1_dry/sharp.blend
    blender -b ../out/suite/meadow_n1_dry/sharp.blend -P meadow_sharp_game.py -- ../out/suite/meadow_sharp
        -> export/meadow_<n>.glb (no pictures, vertex colours "Shade"), sheets/*.png, manifest.json, textures.json, atlas.json,
           landmarks.json, more.json, raw.bin + raw.json (a play test's preview: work/m4/preview_m.py)

NOT IN HERE (they stay in the place as they are): the fighting floor with its flowers, pond, dirt paths, turf lip and soil (the
approved cut floor), and THE MILL with its sails (the approved art-pass meshes and the sails' low-graphics copy: moved in the place
by meadow_places.STEP["Mill"], with the waterfall and its catch island).
What is: the rock under the arena (Crag), every island with its trees, hedges, crops and houses, the six new islands. NAMES keep the
words the game's phone list reads (MapEnvironments meadow phoneHide: "_Trees_", "_Crops_", "_Hedges_", "_FarHouse_", "_FarN..").
Everything still and near carries castle_game's anchor triangle (under the arena, inside its rock), so the painted islands stand at
the lowest graphics setting and the old low-graphics copies of the islands (Map_Meadow_Backdrop_1..4) can go. The far islands carry
none (as on the quarry).
THE MILL's LOW-GRAPHICS COPY is made here: Map_Meadow_Backdrop_Mill (its tower's own shapes with the sharp sheets, 2 percent
smaller about its foot, anchored): the old copy was inside Map_Meadow_Backdrop_1..4.
THE MOVING PIECES are their own meshes, each from the small-things atlas: Map_Meadow_Kite_01..06 (a kite with its string and
tail; its peg is in more.json "kite_pegs"; ANCHORED: it sways only a few degrees about its peg, so it flies at the lowest graphics
too), and with NO anchor (they turn, so at the lowest graphics they are not drawn): Map_Meadow_Ribbons (the maypole's ribbons with their tassels; they turn
about the pole: more.json "maypole"), Map_Meadow_Wheel (the water wheel: more.json "watermill" hub), Map_Meadow_WatermillFall (the
still ribbon of falling water, until the map's real waterfall stands there).
"""
import json
import math
import os
import shutil
import sys
from collections import defaultdict

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SUITE = os.path.join(HERE, "..", "out", "suite")
SHEETS = os.path.join(SUITE, "meadow_sheets")
SRC = os.path.dirname(bpy.data.filepath)
for d in ("export", "sheets"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
SKIP = ("Floor", "FloorFlowers", "Pond", "Path", "Lip", "Soil", "WindmillSails")
MASS = ("Island", "Trees", "Hedges", "Crops")  # their own meshes under their own names (the phone list reads three of them)
OWN = ("stone_rock", "stone_deep", "leaf_land", "leaf_far", "soil", "stone_menhir", "paint_barnred", "crop_sunflower", "crop_seed",
       "bark_thatch", "stone_slate", "stone_wall", "plaster", "plaster_sand", "plaster_sage")  # never into the small-things atlas
AZ = {"N": 90, "E": 0, "W": 180}
ANCHOR_R, ANCHOR_Z, TRI_CAP, CELL, GRID, FEW = 150.0, -40.0, 16000, 256, 4, 700  # 16,000: a play test's in-memory preview takes at most 50,000 UVs a mesh ("UV count above limit" at 17,082 triangles, M4)
MOVER = {"Ribbons": "Map_Meadow_Ribbons", "Wheel": "Map_Meadow_Wheel", "Fall": "Map_Meadow_WatermillFall"}


def soup(o):
    """An object's triangles in world axes: positions, uvs, shade (sRGB), its sheet."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if n == 0:
        return None
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    vi, li = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", vi)
    me.loop_triangles.foreach_get("loops", li)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    sh = np.ones((len(me.loops), 4), np.float32)
    if "Shade" in me.color_attributes:
        q = np.empty(len(me.loops) * 4, np.float32)
        me.color_attributes["Shade"].data.foreach_get("color_srgb", q)
        sh = q.reshape(-1, 4)
    assert len(me.materials) == 1, (o.name, len(me.materials))
    name = me.materials[0].name.split(".")[0]
    assert name.startswith("M1_"), (o.name, name)
    return co[vi].reshape(-1, 3, 3), uv.reshape(-1, 2)[li].reshape(-1, 3, 2), sh[li][:, :3].reshape(-1, 3, 3), name[3:]


MESH, TEX = {}, {}


def add(name, P, U, S, sheet, anchor=None):
    parts = [(P, U, S)]
    if len(P) > TRI_CAP:
        order = np.argsort(P.mean(1)[:, 0])
        parts = [(P[i], U[i], S[i]) for i in np.array_split(order, math.ceil(len(P) / TRI_CAP))]
    for i, (p, u, s) in enumerate(parts, 1):
        if anchor is not None:
            q = math.radians(anchor)
            c = np.array([math.cos(q) * ANCHOR_R, math.sin(q) * ANCHOR_R, ANCHOR_Z])
            p = np.concatenate([p, np.array([[c, c + (0.05, 0, 0), c + (0, 0.05, 0.02)]])])
            u, s = np.concatenate([u, np.full((1, 3, 2), 0.5)]), np.concatenate([s, np.ones((1, 3, 3))])
        nm = name + ("_%d" % i if len(parts) > 1 else "")
        assert nm not in MESH, nm
        MESH[nm], TEX[nm] = (p, u, s), sheet


cells = []


def in_atlas(rows):
    """Many sheets in one small picture: (P, U, S, sheet) rows -> one mesh's arrays and the atlas it is in."""
    P, U, S, ks = [], [], [], set()
    for p, u, s, sh in rows:
        if sh not in cells:
            cells.append(sh)
        k, c = divmod(cells.index(sh), GRID * GRID)
        ks.add(k)
        q = np.clip(u, 0.0, 1.0) * 0.98 + 0.01
        P.append(p), S.append(s)
        U.append(np.stack([(c % GRID + q[..., 0]) / GRID, 1.0 - (c // GRID + 1.0 - q[..., 1]) / GRID], -1))
    assert len(ks) == 1, ("one mesh, one atlas", ks, [r[3] for r in rows])
    return np.concatenate(P), np.concatenate(U), np.concatenate(S), "yard_atlas" + "b" * ks.pop()


groups, small, crag, movers, mill = defaultdict(list), defaultdict(list), [], defaultdict(list), []
src = skipped = 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_Meadow_")), key=lambda o: o.name):
    q = o.name.split(".")[0].split("_")
    el, reg = q[2], q[4] if len(q) > 4 else ""
    if el in SKIP:
        skipped += 1
        continue
    got = soup(o)
    if got is None:
        continue
    src += 1
    P, U, S, sh = got
    if el in ("Crag", "Core"):
        crag.append(P.reshape(-1, 3))
        groups[("Crag", sh, "")].append(got)
    elif el.startswith("Kite") and el[4:].isdigit():
        movers["Map_Meadow_Kite_%02d" % int(el[4:])].append(got)
    elif el in MOVER:
        movers[MOVER[el]].append(got)
    elif el == "Windmill":  # only for its low-graphics copy (the real mill stays the place's own meshes)
        mill.append(got)
    elif reg.startswith("Far"):
        groups[(el if el in MASS else "FarHouse", sh, reg)].append(got)
    elif el in MASS:
        groups[(el, sh, reg)].append(got)
    else:
        groups[("Yard", sh, reg)].append(got)
rock = np.concatenate(crag)
band = rock[np.abs(rock[:, 2] - ANCHOR_Z) < 8.0]
assert len(band) and np.hypot(band[:, 0], band[:, 1]).max() > ANCHOR_R + 8, "the anchors would show under the arena"

# the moving pieces first, so their sheets take the first atlas (a mesh may read one picture only)
for nm, rows in sorted(movers.items()) + [("mill", mill)]:
    for r in rows:
        if r[3] not in cells:
            cells.append(r[3])
assert len(cells) <= GRID * GRID, ("the moving pieces' and the mill copy's sheets must fit one atlas", len(cells), cells)
for nm, rows in sorted(movers.items()):
    P, U, S, at = in_atlas(rows)
    add(nm, P, U, S, at, AZ["W"] if "_Kite_" in nm else None)  # a kite sways a few degrees about its peg: its anchor stays in the rock
# THE MILL's LOW-GRAPHICS COPY: its own shapes, 2 percent smaller about its foot, so the real mill hides it wherever that draws
P, U, S, at = in_atlas(mill)
lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
foot = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
add("Map_Meadow_Backdrop_Mill", foot + (P - foot) * 0.98, U, S, at, AZ["N"])
for (kind, sh, sec), rows in sorted(groups.items()):
    P, U, S = (np.concatenate([r[i] for r in rows]) for i in range(3))
    if (kind == "Yard" and len(P) < FEW and sh not in OWN) or (kind == "FarHouse" and len(P) < 4 * FEW):  # the far houses: all of them
        if sh not in cells:
            cells.append(sh)
        small[(kind, sec, cells.index(sh) // (GRID * GRID))].append((P, U, S, sh))
        continue
    nm = "Map_Meadow_%s_%s" % (kind, sh.replace("_", "")) + ("_" + sec if sec else "")
    add(nm, P, U, S, sh, None if kind == "Crag" or sec.startswith("Far") else AZ[sec])
for (kind, sec, k), rows in sorted(small.items()):
    P, U, S, at = in_atlas(rows)
    add("Map_Meadow_%s_mixed%s_%s" % (kind, "b" * k, sec), P, U, S, at, None if sec.startswith("Far") else AZ[sec])
assert len(cells) <= 2 * GRID * GRID, (len(cells), cells)

atlas = np.ones((2, GRID * CELL, GRID * CELL, 4), np.float32)


def pixels(sh):
    im = bpy.data.images.load(os.path.join(SHEETS, sh + ".png"), check_existing=False)
    n = im.size[0]
    px = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(px)
    return px.reshape(n, n, 4), n


for c, sh in enumerate(cells):
    px, n = pixels(sh)
    px = px.reshape(CELL, n // CELL, CELL, n // CELL, 4).mean((1, 3)) if n >= CELL else np.repeat(np.repeat(px, CELL // n, 0), CELL // n, 1)
    k, d = divmod(c, GRID * GRID)
    x, y = (d % GRID) * CELL, (GRID - 1 - d // GRID) * CELL
    atlas[k, y:y + CELL, x:x + CELL] = px
for f in os.listdir(os.path.join(OUT, "sheets")):
    os.remove(os.path.join(OUT, "sheets", f))
for k, nm in enumerate(("yard_atlas", "yard_atlasb")[:1 + (len(cells) > GRID * GRID)]):
    im = bpy.data.images.new(nm, GRID * CELL, GRID * CELL, alpha=False)
    im.pixels.foreach_set(atlas[k].ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, "sheets", nm + ".png"), "PNG"
    im.save()
used = sorted(set(TEX.values()) - {"yard_atlas", "yard_atlasb"})
for sh in used:
    shutil.copyfile(os.path.join(SHEETS, sh + ".png"), os.path.join(OUT, "sheets", sh + ".png"))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.context.scene.collection.children):
    bpy.context.scene.collection.children.unlink(c)
objs = {}
for nm, (P, U, S) in sorted(MESH.items()):
    uq, inv = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True)
    F3 = inv.reshape(-1, 3)
    good = (F3[:, 0] != F3[:, 1]) & (F3[:, 1] != F3[:, 2]) & (F3[:, 0] != F3[:, 2])
    if nm not in movers:  # a moving piece's sails and ribbons are two-sided plates: both faces stay
        _u, first = np.unique(np.sort(F3, axis=1), axis=0, return_index=True)
        one = np.zeros(len(F3), bool)
        one[first] = True
        good &= one
    F3, U, S = F3[good], U[good], S[good]
    me = bpy.data.meshes.new(nm)
    me.from_pydata([tuple(v) for v in uq], [], [tuple(int(i) for i in f) for f in F3])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.reshape(-1).astype(np.float32))
    ca = me.color_attributes.new("Shade", "FLOAT_COLOR", "CORNER")  # castle_game.py: the sRGB number in the linear slot
    ca.data.foreach_set("color", np.concatenate([S.reshape(-1, 3), np.ones((len(F3) * 3, 1))], 1).clip(0, 1).reshape(-1).astype(np.float32))
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    me.update()
    objs[nm] = bpy.data.objects.new(nm, me)
    bpy.context.scene.collection.objects.link(objs[nm])
bpy.context.view_layer.update()
files, cur, n = [], [], 0
for nm in sorted(objs):
    t = len(objs[nm].data.polygons)
    if cur and n + t > 90000:
        files.append(cur)
        cur, n = [], 0
    cur.append(nm)
    n += t
files.append(cur)
man = {"map": "Meadow", "meshes": {}, "files": [], "movers": sorted(movers)}
for f in os.listdir(os.path.join(OUT, "export")):
    os.remove(os.path.join(OUT, "export", f))
for i, group in enumerate(files, 1):
    for o in objs.values():
        o.select_set(o.name in group)
    path = os.path.join(OUT, "export", "meadow_%d.glb" % i)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_materials="NONE",
                              export_skins=False, export_animations=False, export_vertex_color="NAME", export_vertex_color_name="Shade", export_all_vertex_colors=False)
    mb = round(os.path.getsize(path) / 1e6, 2)
    assert mb < 19.5, (path, mb)
    man["files"].append({"file": os.path.basename(path), "mb": mb, "meshes": group})
    for nm in group:
        co = np.empty(len(objs[nm].data.vertices) * 3)
        objs[nm].data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0)
        mid, t = (lo + hi) / 2, len(objs[nm].data.polygons)
        man["meshes"][nm] = {"file": i, "key": TEX[nm], "x": round(mid[0], 3), "y": round(mid[2], 3), "z": round(-mid[1], 3), "sx": round(hi[0] - lo[0], 3), "sy": round(hi[2] - lo[2], 3), "sz": round(hi[1] - lo[1], 3), "tris": t}
        assert (hi - lo).max() < 2040 and t < 20000, (nm, hi - lo, t)
    print("GLB", os.path.basename(path), mb, "MB", len(group), "meshes", flush=True)
man["triangles"] = sum(m["tris"] for m in man["meshes"].values())
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w", newline="\n"), indent=1)
json.dump(TEX, open(os.path.join(OUT, "textures.json"), "w", newline="\n"), indent=1)
json.dump({"atlas": cells}, open(os.path.join(OUT, "atlas.json"), "w", newline="\n"), indent=1)
for f in ("landmarks.json", "more.json"):
    shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))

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
    b = np.stack([co[:, 0], co[:, 2], -co[:, 1]], -1).astype("<f4").tobytes() + tri.astype("<u4").tobytes() + uv.astype("<f4").tobytes()
    b += np.round(c.reshape(-1, 4)[:, :3] * 255).astype(np.uint8).tobytes()
    b += b"\0" * (-len(b) % 4)
    rows.append({"name": nm, "tex": TEX[nm], "nv": len(co), "nt": len(tri) // 3, "at": at})
    raw.append(b)
    at += len(b)
open(os.path.join(OUT, "raw.bin"), "wb").write(b"".join(raw))
json.dump(rows, open(os.path.join(OUT, "raw.json"), "w"))
by = defaultdict(lambda: [0, 0])
for nm, m in man["meshes"].items():
    by[nm.split("_")[2]][0] += 1
    by[nm.split("_")[2]][1] += m["tris"]
pics = len(os.listdir(os.path.join(OUT, "sheets")))
print("GAME from", src, "meshes (skipped", skipped, ") ->", len(man["meshes"]), "meshes", man["triangles"], "triangles", dict(by), "| atlas", len(cells), cells,
      "| pictures", pics, flush=True)
