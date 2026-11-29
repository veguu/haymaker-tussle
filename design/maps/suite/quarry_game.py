"""MAP 2's GAME EXPORT (map2s-1, 2026-11-27): the approved painted build re-exported for Roblox, with no re-bake.

    blender -b <painted build>/quarry.blend -P quarry_game.py -- <out folder>
        -> <out>/export/quarry_<n>.glb, manifest.json, landmarks.json, collision.json, placements.json

What changes from the painted build's own export (base.export):
  * THE DRIFTING BLOCKS (owner's life list, HANDOFF map2-10): the build merged the 12 loose blocks by sector and key
    (Map_Quarry_Loose_<Key>_<N|E|W>); each block is now its own pair of meshes, Map_Quarry_Loose_<Key>_<NN> (its stone
    and its moss cap, NN = the block's place in landmarks.json "loose", 01 to 12), so the game can bob each one.
    The pieces keep their painted UVs and share their sector's texture (one image per GLB).
  * landmarks.json: each "loose" entry names its meshes ("meshes"); floor_studs' sand colour is quarry_floor.SAND_RGB
    (246, 190, 118 since map2-13: the paint build still carried 230, 162, 96). The floor meshes are flat colours set
    in Studio, so the GLBs need no change for it.
Everything else (geometry, textures, grouping, names, settings) is base.export's. Nothing in the blend is saved.
"""
import json
import os
import re
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SRC = os.path.dirname(bpy.data.filepath)
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "export"), exist_ok=True)
LM = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))
_m = re.search(r"^SAND_RGB = \((\d+), (\d+), (\d+)\)", open(os.path.join(HERE, "quarry_floor.py"), encoding="utf-8").read(), re.M)
SAND = [int(_m.group(k)) for k in (1, 2, 3)]

# --- the bake's facet mask is a colour attribute: Roblox would multiply it in (base.export) -------------------------
for o in bpy.data.objects:
    if o.type == "MESH":
        for attr in list(o.data.color_attributes):
            o.data.color_attributes.remove(attr)


# --- split the loose blocks -----------------------------------------------------------------------------------------
def nearest_block(x, z):
    best, bi = 1e18, -1
    for i, b in enumerate(LM["loose"]):
        d = (b["x"] - x) ** 2 + (b["z"] - z) ** 2
        if d < best:
            best, bi = d, i
    return bi, best ** 0.5


made = {}
for src in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_Quarry_Loose_")]:
    key_tok = src.name.split("_")[3]
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.verts.ensure_lookup_table()
    seen, islands = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        islands.append(isl)
    uv_src = bm.loops.layers.uv.active
    for isl in islands:
        vs = {v for f in isl for v in f.verts}
        c = sum((v.co for v in vs), Vector()) / len(vs)
        bi, dist = nearest_block(c.x, -c.y)  # arena-local Roblox x, z = Blender x, -y
        assert dist < 40, f"{src.name}: a piece at {c.x:.0f}, {-c.y:.0f} is {dist:.0f} from every loose block"
        name = f"Map_Quarry_Loose_{key_tok}_{bi + 1:02d}"
        assert name not in made, f"two pieces for {name}"
        nb = bmesh.new()
        uv = nb.loops.layers.uv.new("UVMap")
        vmap = {v: nb.verts.new(v.co) for v in vs}
        for f in isl:
            nf = nb.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index
            nf.smooth = f.smooth
            for lp, sp in zip(nf.loops, f.loops):
                lp[uv].uv = sp[uv_src].uv
        me = bpy.data.meshes.new(name)
        nb.to_mesh(me)
        nb.free()
        for mat in src.data.materials:
            me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        for k in src.keys():
            ob[k] = src[k]
        for col in src.users_collection:
            col.objects.link(ob)
        made[name] = bi
    bm.free()
    bpy.data.objects.remove(src, do_unlink=True)
assert len(made) == 2 * len(LM["loose"]), f"{len(made)} loose pieces for {len(LM['loose'])} blocks (expected a stone and a moss cap each)"
for i, b in enumerate(LM["loose"]):
    b["meshes"] = sorted(n for n, bi in made.items() if bi == i)
print("LOOSE split into", len(made), "meshes", flush=True)

# --- export exactly as base.export does ------------------------------------------------------------------------------
TEX = os.path.join(SRC, "textures")
bpy.context.view_layer.update()
objs = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)
groups, current, budget = [], [], 0
for o in objs:
    tex = os.path.join(TEX, f"{o.name}_Color.png")
    size = (os.path.getsize(tex) if os.path.exists(tex) else 0) + len(o.data.polygons) * 110
    if current and budget + size > 13e6:
        groups.append(current)
        current, budget = [], 0
    current.append(o)
    budget += size
groups.append(current)
semi = json.load(open(os.path.join(SRC, "manifest.json"), encoding="utf-8"))["oval"]
manifest = {"map": "Quarry", "oval": semi, "meshes": {}, "files": []}
for index, group in enumerate(groups, 1):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in group)
    path = os.path.join(OUT, "export", f"quarry_{index}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_skins=False, export_animations=False,
    )
    mb = round(os.path.getsize(path) / 1e6, 2)
    assert mb < 19.5, f"{path} is {mb} MB: over the 20 MB upload cap"
    manifest["files"].append({"file": os.path.basename(path), "mb": mb, "meshes": [o.name for o in group]})
    for o in group:
        co = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [min(c[k] for c in co) for k in range(3)]
        hi = [max(c[k] for c in co) for k in range(3)]
        mid = [(lo[k] + hi[k]) / 2 for k in range(3)]
        manifest["meshes"][o.name] = {  # arena-local Roblox axes: x, y = Blender z, z = -Blender y
            "file": index, "key": o["kit_key"], "x": round(mid[0], 3), "y": round(mid[2], 3), "z": round(-mid[1], 3),
            "sx": round(hi[0] - lo[0], 3), "sy": round(hi[2] - lo[2], 3), "sz": round(hi[1] - lo[1], 3),
            "tris": sum(len(p.vertices) - 2 for p in o.data.polygons),
        }
        span = max(hi[k] - lo[k] for k in range(3))
        assert span < 2040, f"{o.name} spans {span:.0f} studs: over Roblox's 2048"
    print("GLB", os.path.basename(path), mb, "MB", len(group), "meshes", flush=True)
manifest["triangles"] = sum(m["tris"] for m in manifest["meshes"].values())
json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8", newline="\n"), indent=1)
LM["floor_studs"]["colours"]["Map_Quarry_Floor_Sand"] = SAND
json.dump(LM, open(os.path.join(OUT, "landmarks.json"), "w", encoding="utf-8", newline="\n"), indent=1)
for f in ("collision.json", "placements.json"):
    shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
print("TRIANGLES", manifest["triangles"], "MESHES", len(manifest["meshes"]), "FILES",
      [(f["file"], f["mb"]) for f in manifest["files"]], "SAND", SAND, flush=True)
