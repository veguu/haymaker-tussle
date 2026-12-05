"""MAP 4's SHARP FLOOR, THE GAME BUILD (map4s-6, 2026-12-04, the owner's pick A): the floor's painted pieces as 16 tile meshes, one a
tile of castle_ground_sharp.py's grid (every painted key together: the tile's picture carries their colours). The joints mesh is NOT
rebuilt: castle_floor.cut() gives the same joints as the build in the place.

    blender -b --factory-startup -P castle_floor_sharp_game.py -- <tiles.bin> <tiles.json> <out folder>
        (tiles.bin / tiles.json: work/map4s-6/tile_mesh.py, Roblox axes, arena-local)
        -> <out>/export/castle_floor_sharp.glb, <out>/manifest.json (mesh centres in Roblox axes, for the fit in the place)

Exported as castle_game.py exports the floor: Y up, UVs, normals, no vertex colours, no materials. The importer turns these meshes
half round (RightVector -X), as it did the floor in the place; castle_floor_sharp_studio.py checks that before it changes anything."""
import json
import os
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
raw, rows, out = open(a[0], "rb").read(), json.load(open(a[1])), os.path.abspath(a[2])
os.makedirs(os.path.join(out, "export"), exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
man = {"map": "Castle", "meshes": {}}
objs = []
for r in rows:
    if "_Tile_" not in r["name"]:
        continue
    at, nv, nt = r["at"], r["nv"], r["nt"]
    P = np.frombuffer(raw, "<f4", nv * 3, at).reshape(-1, 3).astype(np.float64)
    F = np.frombuffer(raw, "<u4", nt * 3, at + nv * 12).reshape(-1, 3)
    UV = np.frombuffer(raw, "<f4", nt * 6, at + nv * 12 + nt * 12).reshape(-1, 3, 2)
    B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1)  # Roblox (x, y, z) -> Blender (x, -z, y)
    me = bpy.data.meshes.new(r["name"])
    me.from_pydata([tuple(v) for v in B], [], [tuple(int(i) for i in f) for f in F])
    # a triangle's winding must face up in Blender (+z): the Roblox order (x, z) faces +y there once z is flipped
    me.update()
    up = np.array([p.normal.z for p in me.polygons])
    if (up < 0).any():
        for p in me.polygons:
            if p.normal.z < 0:
                p.flip()
        me.update()
    uvd = np.stack([UV[..., 0], 1.0 - UV[..., 1]], -1).reshape(-1).astype(np.float32)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uvd)
    me.update()
    o = bpy.data.objects.new(r["name"], me)
    bpy.context.scene.collection.objects.link(o)
    objs.append(o)
    lo, hi = P.min(0), P.max(0)
    mid = (lo + hi) / 2
    man["meshes"][r["name"]] = {"x": round(float(mid[0]), 4), "y": round(float(mid[1]), 4), "z": round(float(mid[2]), 4), "tris": nt,
                                "down": int((np.array([p.normal.z for p in me.polygons]) < 0).sum())}
bpy.context.view_layer.update()
for o in bpy.data.objects:
    o.select_set(o in objs)
path = os.path.join(out, "export", "castle_floor_sharp.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True,
                          export_tangents=False, export_materials="NONE", export_skins=False, export_animations=False, export_vertex_color="NONE")
man["mb"] = round(os.path.getsize(path) / 1e6, 3)
man["triangles"] = sum(m["tris"] for m in man["meshes"].values())
json.dump(man, open(os.path.join(out, "manifest.json"), "w", newline="\n"), indent=1)
print("SHARPFLOOR", len(objs), "meshes", man["triangles"], "triangles", man["mb"], "MB", "down-facing", sum(m["down"] for m in man["meshes"].values()))
