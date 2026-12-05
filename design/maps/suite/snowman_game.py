"""MAP 3's ARENA SNOWMEN, the GAME build, piece 3c (map3s-3c, 2026-11-30): the three designs he approved in the showroom
(snowman_kit.py build(), A CLASSIC seed 11, B COSY seed 12, C FISHER seed 13: "its good", map3-6) taken apart into the
pieces the game moves on its own (base, mid with its buttons, head with its face, carrot, hat, armL, armR, scarf, mound),
and the smash's own pieces (two chunk shapes, a coal bit, the snow ring). Headless, no file needed (the kit builds it all):

    blender -b --factory-startup -P snowman_game.py -- out/suite/snowman_game

    -> snowmen.glb      the upload: every TEMPLATE in its own frame on a shelf (pivot = the piece's own origin in the kit)
                        and one palette image (flat colours in 16 px cells; the bottom row is the snow's shade, white on
                        top to a cool blue underneath, as snow_mat: each snow vertex's UV picks it by its normal, so it
                        blends smoothly)
       snowmen.json     templates (centre, offset from the pivot, size, triangles), each design's parts (template, pivot
                        at the snowman's root), the balls, the palette
       palette.png      the colours
Axes: Roblox (x, y, z) = Blender (x, z, -y), as every other map build; the snowman faces Blender -y = Roblox +z.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)

# the kit's own code (everything above its runner): build(), BALLS, DESIGNS, the shapes and materials
src = open(os.path.join(HERE, "snowman_kit.py"), encoding="utf-8").read()
cut = src.index("\nCAMS = ")
KIT = {"__file__": os.path.join(HERE, "snowman_kit.py"), "__name__": "snowman_kit"}
exec(compile(src[:cut], "snowman_kit.py", "exec"), KIT)
# m2 (2026-12-04): the APPROVED designs are the art pass's build_v2 ("Yes, all four", artpass-1, 2026-11-30), never
# moved into the kit: its helpers and build_v2 run in the kit's namespace and replace build() (same pieces, names, pivots)
_ap = os.path.join(HERE, "artpass", "ap_snowmen.py")
_aps = open(_ap, encoding="utf-8").read()
exec(compile(_aps[_aps.index("\ndef pats(") : _aps.index("\ndef tris_of(")], _ap, "exec"), KIT)
KIT["build"] = KIT["build_v2"]

CELL, GRID = 16, 8  # 8 x 8 cells of 16 px; rows 0-6 flat colours, row 7 the snow's shade
SHADE = ((196, 212, 236), (250, 252, 255))  # snow_mat: underneath -> on top, by the normal's z from -0.6 to 0.7
SHELF = Vector((0.0, 2600.0, 0.0))  # Blender; Roblox z -2600, far off everything, for the fit
COLOURS, EXPORT, TRIS, TEMPLATES = [], [], {}, {}
scene = bpy.context.scene
for o in list(scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
COL = bpy.data.collections.new("SnowmanGame")
scene.collection.children.link(COL)


def rb(v):
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]


def rbs(v):
    return [round(v.x, 4), round(v.z, 4), round(v.y, 4)]


def colour_of(m):
    p = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
    c = p.inputs["Base Color"].default_value if p else (0.8, 0.8, 0.8, 1)
    return tuple(int(round(255 * max(0.0, min(1.0, x)) ** (1 / 2.2))) for x in c[:3])


def is_snow(m):
    return bool(m) and m.name.startswith("SM_Snow")


def cell(rgb):
    if rgb not in COLOURS:
        COLOURS.append(rgb)
        assert len(COLOURS) <= GRID * (GRID - 1), "palette full"
    i = COLOURS.index(rgb)
    return ((i % GRID) + 0.5) / GRID, 1 - ((i // GRID) + 0.5) / GRID


def shade_uv(nz):
    f = max(0.0, min(1.0, (nz + 0.6) / 1.3))
    size = CELL * GRID
    return (0.5 + f * (size - 1)) / size, 1 - (GRID - 0.5) / GRID


PALETTE_MAT = bpy.data.materials.new("Snowman_Palette")


def faces_of(o, m):
    """[(verts, uvs)] of o's mesh under m: flat cells, snow by each vertex's normal (rest = upright)."""
    me = o.data
    me.calc_loop_triangles()
    rot = m.to_3x3().normalized()
    out = []
    for poly in me.polygons:
        mt = o.material_slots[poly.material_index].material if o.material_slots else None
        vs = [m @ me.vertices[i].co for i in poly.vertices]
        if is_snow(mt):
            uvs = [shade_uv((rot @ (me.vertices[i].normal if poly.use_smooth else poly.normal)).z) for i in poly.vertices]
        else:
            uvs = [cell(colour_of(mt))] * len(vs)
        out.append((vs, uvs, poly.use_smooth))
    return out


def bake(name, faces):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for vs, uvs, smooth in faces:
        f = bm.faces.new([bm.verts.new(p) for p in vs])
        f.smooth = smooth
        for lp, t in zip(f.loops, uvs):
            lp[uv].uv = t
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)  # smooth shading across a piece's own seams
    # every face OUTWARD: the kit winds its tubes and caps by hand and Blender draws both sides, so a face wound inside
    # out would never show there; Roblox draws one side only
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(PALETTE_MAT)
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    EXPORT.append(ob)
    TRIS[name] = len(me.polygons)
    co = [v.co for v in me.vertices]
    lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    return (lo + hi) / 2, hi - lo


_shelf = [0.0]


def template(name, objs):
    """objs: [(object, its matrix in the template's frame)] -> one mesh on the shelf, pivot = the frame's origin."""
    reach = max((m @ v.co).length for o, m in objs for v in o.data.vertices)
    at = SHELF + Vector((_shelf[0] + reach, 0, 0))
    _shelf[0] += 2 * reach + 2.0
    faces = []
    for o, m in objs:
        faces += faces_of(o, Matrix.Translation(at) @ m)
    centre, size = bake(name, faces)
    TEMPLATES[name] = {"centre": rb(centre), "offset": rb(centre - at), "size": rbs(size), "tris": TRIS[name]}
    return name


# --- the three designs, as approved (the showroom's seeds) -------------------------------------------------------------
DESIGNS = {}
for k, d in enumerate("ABC"):
    P = KIT["build"](d, f"SMG_{d}", COL, seed=11 + k)
    parts = {}
    for nm, (o, loc) in P.items():
        objs = [(o, Matrix())] + [(c, c.matrix_basis.copy()) for c in o.children]  # the face, the buttons
        name = template(f"Snowman_{d}_{nm}", objs)
        parts[nm] = {"t": name, "at": rb(loc)}
    DESIGNS[d] = parts

# --- the smash's pieces -----------------------------------------------------------------------------------------------
snow_fade, coal = KIT["snow_mat"](fade=True), KIT["mat"]("Coal", (34, 34, 40), rough=0.3)
for k in (1, 2):  # packed-snow chunks (the kit's: radius 1, a game scales each)
    bm = bmesh.new()
    KIT["ico"](bm, 1.0, sub=1, jitter=0.22, seed=50 + k)
    o = KIT["make"](f"SMG_Chunk{k}", bm, [snow_fade], COL, smooth=False)
    template(f"Snowman_Chunk_{k}", [(o, Matrix())])
bm = bmesh.new()
KIT["ico"](bm, 0.11, sub=1, jitter=0.15, seed=3)
o = KIT["make"]("SMG_Coal", bm, [coal], COL, smooth=False)
template("Snowman_Coal", [(o, Matrix())])
# the ring of snow on the ground (radius 1, 0.8 inside, a thin slab so its size is never flat; a game scales it)
bm = bmesh.new()
n, TAU = 32, math.tau
rings = []
for r, z in ((0.8, 0.0), (1.0, 0.0), (1.0, 0.06), (0.8, 0.06)):
    rings.append([bm.verts.new((math.cos(i / n * TAU) * r, math.sin(i / n * TAU) * r, z)) for i in range(n)])
for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
    for i in range(n):
        bm.faces.new((rings[a][i], rings[b][i], rings[b][(i + 1) % n], rings[a][(i + 1) % n]))
bm.normal_update()
o = KIT["make"]("SMG_Ring", bm, [KIT["mat"]("Powder", (246, 249, 255), emit=0.3, alpha=True)], COL, smooth=False)
template("Snowman_Ring", [(o, Matrix())])

# --- the palette, the GLB, the data -------------------------------------------------------------------------------------
size = CELL * GRID
img = bpy.data.images.new("snowman_palette", size, size, alpha=False)
px = [1.0] * (size * size * 4)
for i, rgb in enumerate(COLOURS):
    cx, cy = i % GRID, GRID - 1 - i // GRID
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            k = (y * size + x) * 4
            px[k:k + 4] = [rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1.0]
for x in range(size):  # the snow's shade, row 7 (the image's bottom rows)
    f = x / (size - 1)
    rgb = [(SHADE[0][c] + (SHADE[1][c] - SHADE[0][c]) * f) / 255 for c in range(3)]
    for y in range(0, CELL):
        k = (y * size + x) * 4
        px[k:k + 4] = rgb + [1.0]
img.pixels = px
img.filepath_raw = os.path.join(OUT, "palette.png")
img.file_format = "PNG"
img.save()
PALETTE_MAT.use_nodes = True
nt = PALETTE_MAT.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9

for o in scene.objects:
    if o is not None:
        o.select_set(o in EXPORT)
glb = os.path.join(OUT, "snowmen.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
    export_image_format="AUTO", export_skins=False, export_animations=False,
)
data = {
    "templates": TEMPLATES, "designs": DESIGNS, "palette": COLOURS, "shade": SHADE,
    "balls": [{"name": nm, "r": r, "z": z} for nm, r, z in KIT["BALLS"]], "scale": KIT["H"],
    "triangles": {d: sum(TRIS[p["t"]] for p in DESIGNS[d].values()) for d in DESIGNS},
}
json.dump(data, open(os.path.join(OUT, "snowmen.json"), "w", encoding="utf-8", newline="\n"), indent=1)
print("SNOWMAN GAME", glb, round(os.path.getsize(glb) / 1e6, 3), "MB,", len(EXPORT), "meshes,", sum(TRIS.values()),
      "triangles,", len(COLOURS), "colours; per snowman", data["triangles"], flush=True)
