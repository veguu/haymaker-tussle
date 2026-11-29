"""MAP 3's GAME EXPORT (map3s-1, 2026-11-29): the painted game build (harbour.py --game) packed and exported for Roblox,
with no re-bake.

    blender -b <painted build>/harbour.blend -P harbour_game.py -- <out folder>
        -> <out>/export/harbour_<n>.glb, <out>/textures/<pack>_Color.png, manifest.json, landmarks.json (+ "packs"),
           collision.json, placements.json

The build makes one mesh per (element, colour key, island): 333 with the swing pieces, too many draw calls for phones
(Map 2 shipped 228). Here:
  * THE SWING PIECES (harbour.py game_swings: 2 tip-ups, 7 hoisted crates, 16 cod pairs, 7 flags; element "Life",
    one mesh per key) become ONE mesh each, Map_Harbour_Life_<Piece>, so the game moves one part per piece.
  * THE SMALL MESHES OF EACH ISLAND (every mesh baked at 512 px or less: windows, trims, doors, icicles, bark, the
    small keys...; never the floor or the rim) are packed per island into meshes Map_Harbour_Pack_<Island>_<n>.
  Packing is LOSSLESS: every source keeps its own baked pixels, copied 1:1 into a square of a 1024 px atlas (four
  512s, or sixteen 256s), its UVs scaled into that square; the paint is exactly the approved bake's. Each pack stays
  under 19,000 triangles and its island's bounds (one island per pack, so under 2,048 studs).
Everything else (geometry, the 1024 px meshes, the floor's flat colours, names, settings) is base.export's. Nothing in
the blend is saved.
"""
import json
import os
import shutil
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SRC = os.path.dirname(bpy.data.filepath)
TEX = os.path.join(SRC, "textures")
TEX_OUT = os.path.join(OUT, "textures")
os.makedirs(os.path.join(OUT, "export"), exist_ok=True)
os.makedirs(TEX_OUT, exist_ok=True)
LM = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))
ATLAS = 1024  # Roblox's largest texture
SMALL_PX = 512  # meshes baked at this size or less are packed
TRI_CAP = 19000
KEEP_ELEMENTS = ("Floor", "Rim")  # the arena's own: never packed

# --- the bake's facet mask is a colour attribute: Roblox would multiply it in (base.export) -------------------------
for o in bpy.data.objects:
    if o.type == "MESH":
        for attr in list(o.data.color_attributes):
            o.data.color_attributes.remove(attr)


def tex_of(o):
    """The object's baked colour image (its material's image node), or None for the flat-colour floor."""
    for m in o.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None:
                    return n.image
    return None


def parse(name):
    """Map_Harbour_<Element>_<Material>[_<Region>][_<n>] -> (element, region)."""
    p = name.split("_")
    el = p[2]
    region = p[4] if len(p) > 4 and not p[4].isdigit() else ""
    return el, region


def pack_squares(sizes, A):
    """Power-of-two squares into an A x A square (a quadtree): returns [(x, y)] in input order, or None if they do not fit."""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i])
    free = [(0, 0, A)]
    at = [None] * len(sizes)
    for i in order:
        s = sizes[i]
        cands = [f for f in free if f[2] >= s]
        if not cands:
            return None
        f = min(cands, key=lambda f: (f[2], f[1], f[0]))
        free.remove(f)
        x, y, fs = f
        while fs > s:  # split down to s: keep the first quarter, free the other three
            fs //= 2
            free += [(x + fs, y, fs), (x, y + fs, fs), (x + fs, y + fs, fs)]
        at[i] = (x, y)
    return at


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def make_pack(name, objs, el_key):
    """Joins `objs` into one mesh named `name` with one atlas texture (lossless; see the docstring)."""
    imgs = [tex_of(o) for o in objs]
    sizes = [im.size[0] for im in imgs]
    assert all(im.size[0] == im.size[1] for im in imgs), name
    A = max(sizes)
    while True:
        at = pack_squares(sizes, A)
        if at is not None:
            break
        A *= 2
        assert A <= ATLAS, f"{name}: does not fit a {ATLAS} atlas"
    atlas = np.zeros((A, A, 4), dtype=np.float32)
    atlas[..., 3] = 1.0
    checks = []
    for o, im, s, (x, y) in zip(objs, imgs, sizes, at):
        src = pixels(im)
        atlas[y:y + s, x:x + s] = src  # bottom-up rows, like the UVs
        uv = o.data.uv_layers.active
        assert uv is not None, o.name
        co = np.empty(len(uv.data) * 2, dtype=np.float64)
        uv.data.foreach_get("uv", co)
        co = co.reshape(-1, 2)
        old = co.copy()
        co[:, 0] = (x + co[:, 0] * s) / A
        co[:, 1] = (y + co[:, 1] * s) / A
        uv.data.foreach_set("uv", co.ravel())
        # the self-check: the texel under every UV corner is the same colour before and after
        oi = np.clip((old * s).astype(int), 0, s - 1)
        ni = np.clip((co * A).astype(int), 0, A - 1)
        checks.append((src[oi[:, 1], oi[:, 0], :3], ni))
    for before, ni in checks:
        after = atlas[ni[:, 1], ni[:, 0], :3]
        assert np.abs(after - before).max() < 1e-6, f"{name}: the atlas moved a texel"
    out = bpy.data.images.new(f"{name}_Color", A, A, alpha=False)
    out.pixels.foreach_set(atlas.ravel())
    path = os.path.join(TEX_OUT, f"{name}_Color.png")
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    img = bpy.data.images.load(path)
    mat = bpy.data.materials.new(f"{name}_Painted")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Metallic"].default_value = 0.0
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    # join
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = name
    j.data.name = name
    j.data.materials.clear()
    j.data.materials.append(mat)
    for p in j.data.polygons:
        p.material_index = 0
    j["kit_key"] = el_key
    j["kit_asset"] = f"Map_{LM.get('map', 'Harbour')}"
    return j, A


mesh_objs = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)
src_count = len(mesh_objs)
swing, small = defaultdict(list), defaultdict(list)
for o in mesh_objs:
    el, region = parse(o.name)
    if el == "Life":
        swing[region].append(o)
        continue
    if el in KEEP_ELEMENTS:
        continue
    im = tex_of(o)
    if im is None or im.size[0] > SMALL_PX:
        continue
    small[region].append(o)
packs, atlases = {}, []
for piece, objs in sorted(swing.items()):
    name = f"Map_Harbour_Life_{piece}"
    packs[name] = [o.name for o in objs]
    j, A = make_pack(name, objs, "life")
    atlases.append((name, A, len(objs)))
for region, objs in sorted(small.items()):
    objs.sort(key=lambda o: -tex_of(o).size[0])
    bins = []  # [area, tris, objs]
    for o in objs:
        s = tex_of(o).size[0]
        t = sum(len(p.vertices) - 2 for p in o.data.polygons)
        for b in bins:
            if b[0] + s * s <= ATLAS * ATLAS and b[1] + t < TRI_CAP:
                b[0] += s * s
                b[1] += t
                b[2].append(o)
                break
        else:
            bins.append([s * s, t, [o]])
    for k, (_a, _t, bobjs) in enumerate(bins, 1):
        if len(bobjs) == 1:
            continue  # alone in its pack: stays as it is
        name = f"Map_Harbour_Pack_{region or 'Arena'}_{k}"
        packs[name] = [o.name for o in bobjs]
        j, A = make_pack(name, bobjs, "pack")
        atlases.append((name, A, len(bobjs)))
print("PACKED", src_count, "meshes ->", len([o for o in bpy.data.objects if o.type == "MESH"]), "|", len(atlases), "atlases", flush=True)


# --- export exactly as base.export does (quarry_game.py) ------------------------------------------------------------
def tex_path(o):
    for d in (TEX_OUT, TEX):
        p = os.path.join(d, f"{o.name}_Color.png")
        if os.path.exists(p):
            return p
    return None


bpy.context.view_layer.update()
objs = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)
groups, current, budget = [], [], 0
for o in objs:
    tp = tex_path(o)
    size = (os.path.getsize(tp) if tp else 0) + len(o.data.polygons) * 110
    if current and budget + size > 13e6:
        groups.append(current)
        current, budget = [], 0
    current.append(o)
    budget += size
groups.append(current)
semi = json.load(open(os.path.join(SRC, "manifest.json"), encoding="utf-8"))["oval"]
manifest = {"map": "Harbour", "oval": semi, "meshes": {}, "files": []}
for index, group in enumerate(groups, 1):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in group)
    path = os.path.join(OUT, "export", f"harbour_{index}.glb")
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
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        manifest["meshes"][o.name] = {  # arena-local Roblox axes: x, y = Blender z, z = -Blender y
            "file": index, "key": o["kit_key"], "x": round(mid[0], 3), "y": round(mid[2], 3), "z": round(-mid[1], 3),
            "sx": round(hi[0] - lo[0], 3), "sy": round(hi[2] - lo[2], 3), "sz": round(hi[1] - lo[1], 3), "tris": tris,
        }
        span = max(hi[k] - lo[k] for k in range(3))
        assert span < 2040, f"{o.name} spans {span:.0f} studs: over Roblox's 2048"
        assert tris < 20000, f"{o.name} has {tris} triangles: over Roblox's 20,000"
    print("GLB", os.path.basename(path), mb, "MB", len(group), "meshes", flush=True)
manifest["triangles"] = sum(m["tris"] for m in manifest["meshes"].values())
manifest["atlases"] = [{"mesh": n, "px": A, "sources": k} for n, A, k in atlases]
json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8", newline="\n"), indent=1)
LM["packs"] = packs
json.dump(LM, open(os.path.join(OUT, "landmarks.json"), "w", encoding="utf-8", newline="\n"), indent=1)
for f in ("collision.json", "placements.json"):
    shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
print("TRIANGLES", manifest["triangles"], "MESHES", len(manifest["meshes"]), "FILES",
      [(f["file"], f["mb"]) for f in manifest["files"]], flush=True)
