"""MAP 2's LIFE, the GAME build (piece 3 of Map 2's Studio build, map2s-4, 2026-11-28). Reads the APPROVED preview
(a copy of his open quarry_painted_preview_v3.blend, saved with `copy=True` as out/suite/quarry_life/
quarry_life_approved.blend: the 64 s loop, his tumbleweeds A + D, the tufts and the bump; never saved here) and writes
what the game needs, the way meadow_life_game.py does for Map 1:

    blender -b out/suite/quarry_life/quarry_life_approved.blend -P quarry_life_game.py -- out/suite/quarry_life_game
        -> quarry_life.glb   the upload: one TEMPLATE mesh per moving kind on a shelf off the arena (cloned in Studio, so
                             each kind is one instanced draw), and the STILL pieces in place; one palette image
           life.json         templates (centre, offset, hinges), statics, and every instance: the perched jackdaws, the
                             ropes and the banner strips at rest (whole CFrames), the kestrel, the flocks round the mast,
                             the dragonflies' lakes, the 1,517 tufts; studio_quarry_life.py turns it into Luau
           life_palette.png  the flat colours, 16 px cells
           sheet.png         the templates as they will be uploaded, side by side (the mock shown before the upload)

What is NOT here: the drifting blocks (the map's own Map_Quarry_Loose_* meshes, landmarks.json "loose": the game moves
those), the leaves and the blown sand (ParticleEmitters with FxKit's own images, no upload), the chalk dust (held: it
overlaps effects the owner gave to someone else), no lizards (owner 2026-11-26).
Positions are arena-local, Roblox axes (x, y = Blender z, z = -Blender y). Rest pose = the derrick's swing at 0 (the boom
as the map's GLB has it, which is the game spinner's home).
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
O = bpy.data.objects
CELL, GRID = 16, 8  # 8 x 8 cells of 16 px: a 128 px palette
SHELF = Vector((-120.0, -300.0, 0.0))  # templates in a row here (Blender), off the arena (Roblox z +300), for the fit
I4 = Matrix.Identity(4)
M3 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # Blender axes -> Roblox axes


def rb(v):
    """Blender (x, y, z) -> Roblox arena-local [x, y, z], rounded."""
    return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]


def rbs(v):
    return [round(v.x, 3), round(v.z, 3), round(v.y, 3)]


def cf(m):
    """A Blender world matrix -> a Roblox CFrame as [x, y, z, R00, R01, R02, R10, R11, R12, R20, R21, R22]."""
    r = M3 @ m.to_3x3().normalized() @ M3.transposed()
    return rb(m.translation) + [round(r[i][j], 5) for i in range(3) for j in range(3)]


# --- the REST pose: the swing at 0, every waving channel at its middle --------------------------------------------------
def channels(o):
    ad = o.animation_data
    if not (ad and ad.action):
        return []
    from bpy_extras import anim_utils

    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(bag.fcurves) if bag else []


def middle(o, path, index):
    """The middle of a keyed sine (its keys' mean, the last key left out: it repeats the first), else the value now."""
    for fc in channels(o):
        if fc.data_path == path and fc.array_index == index:
            vals = [kp.co[1] for kp in fc.keyframe_points][:-1]
            if vals:
                return sum(vals) / len(vals)
    return getattr(o, path)[index]


def settle(o, rot_paths=((0, 0), (1, 0), (2, 0))):
    """Clears o's keys, putting each rotation channel at its middle (a perch's head bob) or at the given value."""
    keep = {i: middle(o, "rotation_euler", i) for i in range(3)}
    o.animation_data_clear()
    for i, v in keep.items():
        o.rotation_euler[i] = v


swing = O["DerrickSwing"]
swing.animation_data_clear()
swing.rotation_euler = (0.0, 0.0, 0.0)
for o in O:
    if o.name.startswith(("Life_JackdawPerch", "Life_Rope", "Life_Banner")):
        settle(o)
for o in O:  # ropes and banner strips hang straight at rest (their sines are about 0)
    if (o.name.startswith("Life_Rope") and "Knot" not in o.name) or "_Strip" in o.name:
        o.rotation_euler = (0.0, 0.0, 0.0)
scene.frame_set(1)  # the tufts stand at rest at frame 1 (the mock's fighters come at 8 s)
bpy.context.view_layer.update()

# --- the palette ---------------------------------------------------------------------------------------------------------
COLOURS = []


def colour_of(mat):
    p = mat.node_tree.nodes.get("Principled BSDF") if mat and mat.use_nodes else None
    lin = p.inputs["Base Color"].default_value if p else (0.8, 0.8, 0.8, 1)
    return tuple(int(round(255 * max(0.0, min(1.0, c)) ** (1 / 2.2))) for c in lin[:3])


def cell(rgb):
    if rgb not in COLOURS:
        COLOURS.append(rgb)
        if len(COLOURS) > GRID * GRID:
            raise SystemExit("palette full")
    i = COLOURS.index(rgb)
    return ((i % GRID) + 0.5) / GRID, 1 - ((i // GRID) + 0.5) / GRID


PALETTE_MAT = bpy.data.materials.new("Life_Palette")
EXPORT, TRIS = [], {}


def bake(name, sources, keep_bottom=True, faces=None):
    """One export mesh from [(object, matrix)], every face UV'd to its material's palette cell; keep_bottom=False drops
    faces pointing straight down (on the floor: never seen); faces(o, poly) -> bool keeps only some."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for o, m in sources:
        me = o.data
        for poly in me.polygons:
            n = (m.to_3x3() @ poly.normal).normalized()
            if (not keep_bottom and n.z < -0.95) or (faces and not faces(o, poly)):
                continue
            mat = o.material_slots[poly.material_index].material if o.material_slots else None
            u, v = cell(colour_of(mat))
            f = bm.faces.new([bm.verts.new(m @ me.vertices[i].co) for i in poly.vertices])
            for lp in f.loops:
                lp[uv].uv = (u, v)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(PALETTE_MAT)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    EXPORT.append(ob)
    TRIS[name] = len(me.polygons)
    co = [v.co for v in me.vertices]
    lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    return (lo + hi) / 2, hi - lo


TEMPLATES, STATICS = {}, {}
_shelf = [0]


def template(name, obj, gap=8.0):
    """A kind's template: obj's mesh in its OWN frame (its origin = the pivot), on the shelf."""
    at = SHELF + Vector((_shelf[0], 0, 0))
    _shelf[0] += gap
    centre, size = bake(name, [(obj, Matrix.Translation(at))])
    TEMPLATES[name] = {"centre": rb(centre), "offset": rb(centre - at), "size": rbs(size)}
    return TEMPLATES[name]


def static(name, sources, **kw):
    centre, size = bake(name, sources, **kw)
    STATICS[name] = {"centre": rb(centre), "size": rbs(size)}


def right_wing(body):
    wings = [c for c in body.children if c.type == "MESH"]
    return max(wings, key=lambda w: w.location.x), wings


def rb_local(v):
    """A position in a parent's own frame (Blender) -> the same in Roblox axes."""
    return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]


# --- birds: the jackdaw (6 round the mast, 2 perched on the boom) and the kestrel -------------------------------------
jd = O["Life_Jackdaw0"]
wr, _ = right_wing(jd)
template("Life_JackdawBody", jd)
template("Life_JackdawWing", wr)["hinge"] = rb_local(wr.location)
perches = []
for k in range(2):
    p = O[f"Life_JackdawPerch{k}"]
    pw, _ = right_wing(p)
    perches.append({"cf": cf(p.matrix_world), "wing": [round(c, 4) for c in pw.rotation_euler]})
kes = O["Life_Kestrel"]
kw, _ = right_wing(kes)
template("Life_KestrelBody", kes)
template("Life_KestrelWing", kw)["hinge"] = rb_local(kw.location)
def highest(o, i):
    for fc in channels(o):
        if fc.data_path == "location" and fc.array_index == i:
            return max(kp.co[1] for kp in fc.keyframe_points)
    return o.location[i]


kes_at = Vector((middle(kes, "location", 0), middle(kes, "location", 1), highest(kes, 2)))  # where it hovers (dives go down)
kestrel = {"cf": cf(Matrix.Translation(kes_at) @ kes.rotation_euler.to_matrix().to_4x4())}

# the six round the mast head: each its own circle (radius, height, way round, turns a 16 s loop), read off its keys
MAST = Vector((560.0, 760.0, 410.0))
flocks = []
for k in range(6):
    o = O[f"Life_Jackdaw{k}"]
    pts = []
    for f in range(1, 386, 4):
        scene.frame_set(f)
        pts.append(o.matrix_world.translation.copy())
    rx = (max(p.x for p in pts) - min(p.x for p in pts)) / 2
    ry = (max(p.y for p in pts) - min(p.y for p in pts)) / 2
    h = sum(p.z for p in pts) / len(pts) - MAST.z
    angs = [math.atan2(p.y - MAST.y, p.x - MAST.x) for p in pts]
    turn = sum(((b - a + math.pi) % math.tau) - math.pi for a, b in zip(angs, angs[1:]))
    flocks.append({"radii": [round(rx, 1), round(ry, 1)], "h": round(h, 1), "dir": 1 if turn > 0 else -1,
                   "turns": round(abs(turn) / math.tau), "phase": round((angs[0] / math.tau) % 1.0, 3)})
scene.frame_set(1)

# --- dragonflies: body + the right wing (front and back hinges), over the flooded pit and the cliff lake -------------
df = O["Life_Dragonfly0"]
dwings = [c for c in df.children if c.type == "MESH"]
dr = [w for w in dwings if w.matrix_local.translation.x >= 0 and any((w.matrix_local @ v.co).x > 0.5 for v in w.data.vertices)]
dr.sort(key=lambda w: -w.location.y)  # front first
template("Life_DragonflyBody", df)
template("Life_DragonflyWing", dr[0])["hinges"] = [rb_local(w.location) for w in dr]
lakes = [{"centre": [-150.0, 118.1, -1205.0], "radius": 60.0, "count": 4}, {"centre": [1180.0, 98.2, -560.0], "radius": 28.0, "count": 3}]

# --- ropes from the boom (4 segments of 8 studs and a knot) and the two torn banners ------------------------------------
template("Life_RopeSeg", O["Life_Rope0_0"])
template("Life_RopeKnot", O["Life_RopeKnot0"])
ropes = [{"cf": cf(O[f"Life_Rope{k}_0"].matrix_world)} for k in range(3) if O.get(f"Life_Rope{k}_0")]
banners = []
for name in ("Life_BannerRaftE", "Life_BannerDerrick"):
    pole = O[name]
    strips = []
    for k in range(4):
        s = O[f"{name}_Strip{k}"]
        template(f"{name}_Strip{k}", s, gap=6.0)
        strips.append({"template": f"{name}_Strip{k}", "cf": cf(s.matrix_world), "hinge": rb_local(s.location)})
    banners.append({"name": name, "strips": strips})
static("Life_BannerPoles", [(O[n], O[n].matrix_world) for n in ("Life_BannerRaftE", "Life_BannerDerrick")], keep_bottom=False)

# --- tumbleweeds A (wicker ball) and D (branching): the pivot is the ball's centre ------------------------------------
for key in ("A", "D"):
    ball = next(o for o in O if o.type == "MESH" and o.data.name.startswith(f"TW_Life_{key}"))
    template(f"Life_Tumbleweed{key}", ball, gap=10.0)

# --- the tufts in the floor's cracks (4 shapes, 1,517 in place) and the joint moss with its tiny flowers ----------------
tuft_objs = sorted((o for o in O if o.name.startswith("Detail_Tuft") and o.name[11:].isdigit()), key=lambda o: o.name)
shapes = sorted({o.data.name for o in tuft_objs})
for i, sname in enumerate(shapes):
    template(f"Life_Tuft{i}", next(o for o in tuft_objs if o.data.name == sname), gap=3.0)
tufts = []
for o in tuft_objs:
    q = o.matrix_world.to_quaternion()
    yaw = 2 * math.atan2(q.z, q.w)  # a turn about Blender z = about Roblox y, the same sign
    tufts.append([shapes.index(o.data.name)] + rb(o.matrix_world.translation) + [round(yaw, 3)])


def moss_layer(want_a):
    """The phone path: layer A keeps about 40% of the moss spots, by 6-stud cells (a flower's blocks stay together)."""
    me = O["Life_JointMoss"].data

    def keep(o, poly):
        c = poly.center
        cx, cy = math.floor(c.x / 6.0), math.floor(c.y / 6.0)
        v = math.sin(cx * 127.1 + cy * 311.7) * 43758.5453
        return ((v - math.floor(v)) < 0.4) == want_a

    return keep


moss = O["Life_JointMoss"]
static("Life_JointMoss_A", [(moss, moss.matrix_world)], keep_bottom=False, faces=moss_layer(True))
static("Life_JointMoss_B", [(moss, moss.matrix_world)], keep_bottom=False, faces=moss_layer(False))

# --- the palette image, the GLB, the data, the sheet -------------------------------------------------------------------
size = CELL * GRID
img = bpy.data.images.new("life_palette", size, size, alpha=False)
px = [0.0] * (size * size * 4)
for i, rgb in enumerate(COLOURS):
    cx, cy = i % GRID, GRID - 1 - i // GRID
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            k = (y * size + x) * 4
            px[k:k + 4] = [rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1.0]
img.pixels = px
img.filepath_raw = os.path.join(OUT, "life_palette.png")
img.file_format = "PNG"
img.save()
PALETTE_MAT.use_nodes = True
nt = PALETTE_MAT.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9

for o in bpy.context.view_layer.objects:
    o.select_set(o in EXPORT)
glb = os.path.join(OUT, "quarry_life.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
    export_image_format="AUTO", export_skins=False, export_animations=False,
)
data = {
    "templates": TEMPLATES, "statics": STATICS, "triangles": TRIS, "palette": COLOURS,
    "mast": rb(MAST), "flocks": flocks, "perches": perches, "kestrel": kestrel, "lakes": lakes, "ropes": ropes,
    "rope_segments": 4, "rope_length": 8.0, "banners": banners, "tufts": tufts,
}
json.dump(data, open(os.path.join(OUT, "life.json"), "w", encoding="utf-8", newline="\n"), indent=1)

# the sheet: the shelf as it will be uploaded, lit plainly, nothing else drawn
for o in scene.objects:
    o.hide_render = o not in EXPORT or o.name.startswith("Life_JointMoss") or o.name == "Life_BannerPoles"
cam = bpy.data.objects.new("SheetCam", bpy.data.cameras.new("SheetCam"))
scene.collection.objects.link(cam)
span = _shelf[0]
cam.data.type = "ORTHO"
cam.data.ortho_scale = span + 6
cam.location = SHELF + Vector((span / 2 - 4, -60.0, 14.0))
cam.rotation_euler = (math.radians(80), 0, 0)
cam.data.clip_end = 500
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 2400, 520
scene.render.film_transparent = False
scene.render.filepath = os.path.join(OUT, "sheet.png")
try:
    bpy.ops.render.render(write_still=True)
except Exception as e:  # noqa: BLE001
    print("sheet render failed:", e, flush=True)

print("QUARRY LIFE GAME", glb, round(os.path.getsize(glb) / 1e6, 3), "MB", len(EXPORT), "meshes", sum(TRIS.values()),
      "triangles", len(COLOURS), "colours", flush=True)
for n in sorted(TRIS):
    print("  ", n, TRIS[n], flush=True)
print("  counts: perches", len(perches), "flocks", len(flocks), "ropes", len(ropes), "banners", len(banners), "tufts",
      len(tufts), "shapes", len(shapes), flush=True)
print("  flocks", flocks, flush=True)
