"""THE SNOWY MAP's SHARP GAME EXPORT (sharp-3, 2026-12-03): castle_game.py's method (read its docstring) on harbour_tex.py's map.

    blender -b --factory-startup -P harbour.py -- ../out/suite/harbour_n3 --dry --no-render --next --game     # the swings as their own meshes
    blender -b ../out/suite/harbour_n3/harbour_dry.blend -P harbour_tex.py -- ../out/suite/harbour_sheets ../out/suite/harbour_n3/sharp.blend
    blender -b ../out/suite/harbour_n3/sharp.blend -P harbour_sharp_game.py -- ../out/suite/harbour_sharp
        -> export/harbour_<n>.glb (no pictures, vertex colours "Shade"), sheets/*.png (1024 at most), manifest.json, textures.json,
           raw.bin + raw.json (a play test's preview: work/sharp-3/preview.py)

THE FLOOR IS NOT IN HERE: the place keeps its own (art pass piece 8). What is: the arena's rim and body, every island, the far ring, and
the swinging pieces (Map_Harbour_Life_<Piece>, the names the life already uses). Everything still but the far ring carries castle_game's
anchor triangle, so the real painted map stands at the lowest graphics setting and the old low-graphics copy can go. Lit glass on the six
NEW islands is its own mesh (`Glow`), neon in the game; the older islands' windows stay as they were (the life's window lights sit on them).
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
sys.path.insert(0, HERE)
import harbour_places  # noqa: E402

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SUITE = os.path.join(HERE, "..", "out", "suite")
SHEETS = os.path.join(SUITE, "harbour_sheets")
for d in ("export", "sheets"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
NEW = set(harbour_places.NEW)
WHERE = {**{k: v[:2] for k, v in harbour_places.TODAY.items()}, **harbour_places.NEXT}
DIRS = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
MASS = ("Island", "Trees")
OWN = ("snow_top", "rock_granite", "rock_deep", "soil", "leaf_pine", "ice_sheet", "ice_berg", "ice_icicle")  # never in the shared little picture
ANCHOR_R, ANCHOR_Z, TRI_CAP, CELL, GRID, FEW = 150.0, -20.0, 19500, 256, 4, 700


def sector(reg):
    x, z = WHERE[reg]
    return DIRS[int(round(math.degrees(math.atan2(x, -z)) / 45.0)) % 8]


AZ = {"N": 90, "NE": 45, "E": 0, "SE": -45, "S": -90, "SW": -135, "W": 180, "NW": 135}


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
    name = me.materials[0].name.split(".")[0]
    assert name.startswith("M3_"), (o.name, name)
    return co[vi].reshape(-1, 3, 3), uv.reshape(-1, 2)[li].reshape(-1, 3, 2), sh[li][:, :3].reshape(-1, 3, 3), name[3:]


MESH, TEX = {}, {}


def add(name, P, U, S, sheet, anchor=None, at=None):
    parts = [(P, U, S)]
    if len(P) > TRI_CAP:
        order = np.argsort(P.mean(1)[:, 0])
        parts = [(P[i], U[i], S[i]) for i in np.array_split(order, math.ceil(len(P) / TRI_CAP))]
    for i, (p, u, s) in enumerate(parts, 1):
        if anchor is not None or at is not None:
            q = math.radians(anchor or 0.0)
            c = np.array(at, float) if at is not None else np.array([math.cos(q) * ANCHOR_R, math.sin(q) * ANCHOR_R, ANCHOR_Z])
            p = np.concatenate([p, np.array([[c, c + (0.05, 0, 0), c + (0, 0.05, 0.02)]])])
            u, s = np.concatenate([u, np.full((1, 3, 2), 0.5)]), np.concatenate([s, np.ones((1, 3, 3))])
        nm = name + ("_%d" % i if len(parts) > 1 else "")
        assert nm not in MESH, nm
        MESH[nm], TEX[nm] = (p, u, s), sheet


cells, cells_c = [], []  # cells_c (m1): a third little picture for new swinging pieces whose sheets are not all in the first


def in_atlas(rows, pool=None):
    """Many sheets in one small picture: (P, U, S, sheet) rows -> one mesh's arrays."""
    pool = cells if pool is None else pool
    P, U, S = [], [], []
    for p, u, s, sh in rows:
        if sh not in pool:
            pool.append(sh)
        c = pool.index(sh) % (GRID * GRID)
        q = np.clip(u, 0.0, 1.0) * 0.98 + 0.01
        P.append(p), S.append(s)
        U.append(np.stack([(c % GRID + q[..., 0]) / GRID, 1.0 - (c // GRID + 1.0 - q[..., 1]) / GRID], -1))
    return np.concatenate(P), np.concatenate(U), np.concatenate(S)


ARGS = sys.argv[sys.argv.index("--") + 2:]
OLD = next((os.path.abspath(a.split("=", 1)[1]) for a in ARGS if a.startswith("--delta-from=")), None)
# m1 (2026-12-03): with --delta-from=<an uploaded build>, its atlas keeps its cell order (new sheets go after), and only the meshes that
# differ from that build's go into export/harbour_delta.glb (delta.json says which), so a change re-uploads what changed, not the map
cells = list(json.load(open(os.path.join(OLD, "life.json")))["atlas"]) if OLD else []
groups, swing, small, rimz = defaultdict(list), defaultdict(list), defaultdict(list), []
src = 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_Harbour_")), key=lambda o: o.name):
    q = o.name.split(".")[0].split("_")
    el, reg = q[2], q[4] if len(q) > 4 else ""
    if el == "Floor":
        continue
    got = soup(o)
    if got is None:
        continue
    src += 1
    P, U, S, sh = got
    if el == "Life":
        swing[reg].append(got)
    elif reg == "Arena":
        rimz.append(P.reshape(-1, 3))
        groups[("Rim", sh, "Arena")].append(got)
    elif reg.startswith("Far"):
        groups[("Far", sh, reg[3:])].append(got)
    elif reg in ("Snowmen",):  # five on as many islands: each by where it stands
        c = P.mean(1)
        b = (np.round(np.degrees(np.arctan2(c[:, 0], c[:, 1])) / 45.0).astype(int)) % 8
        for k in np.unique(b):
            m = b == k
            groups[("Yard", sh, DIRS[k])].append((P[m], U[m], S[m], sh))
    elif sh == "glass_lit" and reg in NEW:
        groups[("Glow", sh, sector(reg))].append(got)
    else:
        groups[("Mass" if el in MASS else "Yard", sh, sector(reg))].append(got)
rim = np.concatenate(rimz)
band = rim[np.abs(rim[:, 2] - ANCHOR_Z) < 8.0]
assert len(band) and np.hypot(band[:, 0], band[:, 1]).max() > ANCHOR_R + 8, "the anchors would show under the arena"
SWG = {s["piece"]: s for s in json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), "landmarks.json"), encoding="utf-8")).get("swings", [])}
LOW = ("Wheel", "WheelGlow", "Cabin", "BearBlock")  # big movers that must still show at the lowest graphics from the floor (m1)


def mover_anchor(piece, rows):
    """None for a little swing (no anchor since m1: one stretched each little swing's bounds to the arena, so it was drawn in every
    direction, about 40 draw calls; measured in sharp-3). A wheel: a point of its axle line about ANCHOR_R from the middle (on the axle it
    never moves as the wheel turns). A piece that only shifts (a cabin round the rim, the hoist's block): far under the arena."""
    if piece.rstrip("0123456789") not in LOW:
        return None
    m = np.array(SWG[piece]["m"])
    if SWG[piece]["kind"] == "wheel":
        h, a = m[:3, 3], m[:3, 1] / np.linalg.norm(m[:3, 1])
        A, B, C = a[0] ** 2 + a[1] ** 2, 2 * (h[0] * a[0] + h[1] * a[1]), h[0] ** 2 + h[1] ** 2 - ANCHOR_R ** 2
        disc = B * B - 4 * A * C
        ts = [(-B - math.sqrt(disc)) / (2 * A), (-B + math.sqrt(disc)) / (2 * A)] if disc >= 0 else [-B / (2 * A)]
        t = min(ts, key=abs)
        return (h + t * a).tolist()
    c = np.concatenate([r[0] for r in rows]).reshape(-1, 3).mean(0)
    q = math.atan2(c[1], c[0])
    return [math.cos(q) * ANCHOR_R, math.sin(q) * ANCHOR_R, -80.0]


for piece, rows in sorted(swing.items()):  # first, so every swing's sheets are in the first little picture
    at = mover_anchor(piece, rows)
    if OLD is None or all(r[3] in cells[:GRID * GRID] for r in rows):
        add("Map_Harbour_Life_%s" % piece, *in_atlas(rows), "life_atlas", at=at)
    else:  # the uploaded first picture is full: the new pieces' paint goes into a third one (the first two stay as uploaded)
        add("Map_Harbour_Life_%s" % piece, *in_atlas(rows, cells_c), "life_atlasc", at=at)
assert len(cells) <= GRID * GRID or OLD, cells
assert len(cells_c) <= GRID * GRID, cells_c
for (kind, sh, sec), rows in sorted(groups.items()):
    P, U, S = (np.concatenate([r[i] for r in rows]) for i in range(3))
    if kind == "Yard" and len(P) < FEW and sh not in OWN:
        if sh not in cells:
            cells.append(sh)
        small[(sec, cells.index(sh) // (GRID * GRID))].append((P, U, S, sh))
        continue
    add("Map_Harbour_%s_%s_%s" % (kind, sh.replace("_", ""), sec), P, U, S, sh, None if kind in ("Far", "Rim") else AZ[sec])
for (sec, k), rows in sorted(small.items()):
    add("Map_Harbour_Yard_mixed%s_%s" % ("b" * k, sec), *in_atlas(rows), "life_atlas" + "b" * k, AZ[sec])
assert len(cells) <= 2 * GRID * GRID, (len(cells), cells)

atlas = np.ones((3, GRID * CELL, GRID * CELL, 4), np.float32)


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
for c, sh in enumerate(cells_c):
    px, n = pixels(sh)
    px = px.reshape(CELL, n // CELL, CELL, n // CELL, 4).mean((1, 3)) if n >= CELL else np.repeat(np.repeat(px, CELL // n, 0), CELL // n, 1)
    x, y = (c % GRID) * CELL, (GRID - 1 - c // GRID) * CELL
    atlas[2, y:y + CELL, x:x + CELL] = px
for f in os.listdir(os.path.join(OUT, "sheets")):
    os.remove(os.path.join(OUT, "sheets", f))
for k, nm in enumerate(("life_atlas", "life_atlasb", "life_atlasc")[:3 if cells_c else 2]):
    im = bpy.data.images.new(nm, GRID * CELL, GRID * CELL, alpha=False)
    im.pixels.foreach_set(atlas[k].ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, "sheets", nm + ".png"), "PNG"
    im.save()
used = sorted(set(TEX.values()) - {"life_atlas", "life_atlasb", "life_atlasc"})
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
man = {"map": "Harbour", "meshes": {}, "files": []}
for f in os.listdir(os.path.join(OUT, "export")):
    os.remove(os.path.join(OUT, "export", f))
for i, group in enumerate(files, 1):
    for o in objs.values():
        o.select_set(o.name in group)
    path = os.path.join(OUT, "export", "harbour_%d.glb" % i)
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
json.dump({"atlas": cells, "atlasc": cells_c}, open(os.path.join(OUT, "life.json"), "w", newline="\n"), indent=1)
shutil.copyfile(os.path.join(os.path.dirname(bpy.data.filepath), "landmarks.json"), os.path.join(OUT, "landmarks.json"))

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
print("GAME from", src, "meshes ->", len(man["meshes"]), "meshes", man["triangles"], "triangles", dict(by), "| atlas", len(cells), cells, "| sheets", len(used), flush=True)

# --- m1 (2026-12-03): THE DELTA against an uploaded build: which meshes differ (bytes of raw.bin), which are new or gone, which pictures
# differ; the changed and new meshes alone into export/harbour_delta.glb, so only they are uploaded
if OLD:
    old_rows = {r["name"]: r for r in json.load(open(os.path.join(OLD, "raw.json")))}
    old_raw = open(os.path.join(OLD, "raw.bin"), "rb").read()
    now = {r["name"]: (r, b) for r, b in zip(rows, raw)}

    def canon(buf, at, nv, nt):
        """A mesh's triangles as sorted rows (position, uv, shade of each corner, starting at its smallest corner): order-free."""
        co = np.frombuffer(buf, "<f4", nv * 3, at).reshape(-1, 3)
        at += nv * 12
        tri = np.frombuffer(buf, "<u4", nt * 3, at).reshape(-1, 3)
        at += nt * 12
        uv = np.frombuffer(buf, "<f4", nt * 6, at).reshape(-1, 3, 2)
        at += nt * 24
        sh = np.frombuffer(buf, np.uint8, nt * 9, at).reshape(-1, 3, 3).astype(np.float64)
        rows_ = np.concatenate([np.round(co[tri], 3), np.round(uv.astype(np.float64), 4), sh], -1)  # (nt, 3 corners, 8)
        key = rows_.reshape(nt, 3, -1)
        out = []
        for t in key:
            k = min(range(3), key=lambda i: tuple(t[i]))
            out.append(np.concatenate([t[k], t[(k + 1) % 3], t[(k + 2) % 3]]))
        out = np.array(out)
        return out[np.lexsort(out.T[::-1])]

    def shape(buf, at, nv, nt):
        co = np.frombuffer(buf, "<f4", nv * 3, at).reshape(-1, 3)
        tri = np.frombuffer(buf, "<u4", nt * 3, at + nv * 12).reshape(-1, 3)
        c = np.round(co[tri].astype(np.float64), 3)
        t = np.array([sum(sorted(map(tuple, x)), ()) for x in c]).reshape(nt, 9)
        return t[np.lexsort(t.T[::-1])]

    changed, new, same_shape = [], [], []
    for nm, (r1, b) in sorted(now.items()):
        r = old_rows.get(nm)
        if r is None:
            new.append(nm)
        elif r["nv"] != r1["nv"] or r["nt"] != r1["nt"]:
            changed.append(nm)
        elif old_raw[r["at"]:r["at"] + len(b)] != b:
            x, y = canon(old_raw, r["at"], r["nv"], r["nt"]), canon(b, 0, r1["nv"], r1["nt"])
            if x.shape != y.shape or np.abs(x - y).max() > 1e-3:
                # the same shape (corner positions as a set)? then only paint offsets / shade moved: the uploaded one stays
                sx, sy = shape(old_raw, r["at"], r["nv"], r["nt"]), shape(b, 0, r1["nv"], r1["nt"])
                (changed if sx.shape != sy.shape or np.abs(sx - sy).max() > 1e-3 else same_shape).append(nm)
    gone = sorted(set(old_rows) - set(now))
    pics = {}
    for nm in ("life_atlas", "life_atlasb", "life_atlasc"):
        a, b = os.path.join(OLD, "sheets", nm + ".png"), os.path.join(OUT, "sheets", nm + ".png")
        if os.path.exists(b):
            pics[nm] = "new" if not os.path.exists(a) else ("same" if open(a, "rb").read() == open(b, "rb").read() else "changed")
    for o in objs.values():
        o.select_set(o.name in changed or o.name in new)
    dp = os.path.join(OUT, "export", "harbour_delta.glb")
    bpy.ops.export_scene.gltf(filepath=dp, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_materials="NONE",
                              export_skins=False, export_animations=False, export_vertex_color="NAME", export_vertex_color_name="Shade", export_all_vertex_colors=False)
    delta = {"from": OLD, "changed": changed, "new": new, "gone": gone, "same_shape_kept": same_shape, "pictures": pics, "glb_mb": round(os.path.getsize(dp) / 1e6, 2),
             "triangles": sum(len(objs[n].data.polygons) for n in changed + new)}
    json.dump(delta, open(os.path.join(OUT, "delta.json"), "w", newline="\n"), indent=1)
    print("DELTA changed", len(changed), "new", len(new), "gone", len(gone), "same shape kept", len(same_shape), "pictures", pics, "glb", delta["glb_mb"], "MB", flush=True)
