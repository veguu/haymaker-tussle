"""Exports ONLY the named meshes of a suite build, with base.export's glTF settings: a PATCH upload (the art pass:
the meshes a piece changed, never the whole map).

    blender -b out/suite/<build>/<map>.blend -P art_patch_export.py -- out/suite/<build> <glb name> <name part> [<name part> ...]
        -> out/suite/<build>/export_patch/<glb name>.glb and <glb name>.json (each mesh: triangles, centre, size in
           Roblox axes, its texture's size), which the Studio script fits the import by

A mesh is taken when ANY name part is in its name. (pond_patch_export.py is the pond's first version of this.)
"""
import json
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
out, glb, parts = os.path.abspath(args[0]), args[1], args[2:]
names = sorted(o.name for o in bpy.data.objects if o.type == "MESH" and any(p in o.name for p in parts))
if not names:
    raise SystemExit(f"no mesh matches {parts}")
for o in bpy.data.objects:  # base.export strips these too: Roblox would multiply a colour attribute in
    if o.type == "MESH":
        for attr in list(o.data.color_attributes):
            o.data.color_attributes.remove(attr)
bpy.context.view_layer.update()
for o in bpy.context.view_layer.objects:
    o.select_set(o.name in names)
up = os.path.join(out, "export_patch")
os.makedirs(up, exist_ok=True)
path = os.path.join(up, glb + ".glb")
bpy.ops.export_scene.gltf(
    filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
    export_image_format="AUTO", export_skins=False, export_animations=False,
)
info = {}
for n in names:
    o = bpy.data.objects[n]
    co = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    c, s = (lo + hi) / 2, hi - lo
    tex = None
    for m in o.data.materials:
        if m and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image:
                    tex = [nd.image.name, nd.image.size[0], nd.image.size[1]]
    info[n] = {"tris": len(o.data.polygons), "x": round(c.x, 3), "y": round(c.z, 3), "z": round(-c.y, 3),
               "sx": round(s.x, 3), "sy": round(s.z, 3), "sz": round(s.y, 3), "texture": tex, "key": o.get("kit_key")}
json.dump({"glb": glb + ".glb", "bytes": os.path.getsize(path), "meshes": info}, open(os.path.join(up, glb + ".json"), "w", encoding="utf-8"), indent=1)
print("PATCH GLB", path, round(os.path.getsize(path) / 1e6, 2), "MB", len(names), "meshes", sum(v["tris"] for v in info.values()), "triangles", flush=True)
for n, v in info.items():
    print("  ", n, v["tris"], v["texture"], flush=True)
