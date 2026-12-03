"""The upload's sheet for Map 3's life (piece 3a, map3s-3a): imports harbour_life.glb itself into an empty scene and
renders every mesh in a grid, one row per piece, each scaled to fit its cell (the number under it: its real size in
studs), so what is shown is exactly what would be uploaded.

    blender -b --factory-startup -P harbour_life_sheet.py -- out/suite/harbour_life_game
        -> sheet.png
"""
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, "harbour_life.glb"))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
rows = {}
for o in meshes:
    piece = o.name.split("_")[1] if o.name.count("_") >= 2 else "Other"
    rows.setdefault(piece, []).append(o)
CELL, PER = 6.0, 18
y = 0.0
labels = []
for piece in sorted(rows):
    objs = sorted(rows[piece], key=lambda o: (o.name.endswith("Still"), int(o.name.split("_")[-1]) if o.name.split("_")[-1].isdigit() else 999))
    for i, o in enumerate(objs):
        bpy.context.view_layer.update()
        co = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
        hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
        big = max(hi - lo)
        k = min(1.0, (CELL * 0.8) / big) if big > 0 else 1.0
        centre = (lo + hi) / 2
        col, row = i % PER, i // PER
        target = Vector((col * CELL, -(y + row * CELL), 0.0))
        o.location = o.location + (target - centre)
        o.scale = o.scale * k
        o.location = target + (o.location - target) * k + Vector((0, 0, (hi.z - lo.z) * k / 2))
    labels.append((piece, y))
    y += (len(objs) + PER - 1) // PER * CELL + 2.0
for piece, yy in labels:
    t = bpy.data.curves.new(piece, "FONT")
    t.body = piece
    t.size = 2.2
    ob = bpy.data.objects.new("Label_" + piece, t)
    ob.location = (-CELL * 2.6, -yy - 1.0, 0.0)
    ob.rotation_euler = (math.radians(60), 0, 0)
    bpy.context.scene.collection.objects.link(ob)
sc = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
cam.data.type = "ORTHO"
w, h = PER * CELL + CELL * 3, y + 2
cam.data.ortho_scale = max(w, h * 1.6)
cam.location = (PER * CELL / 2 - CELL * 1.5, -y / 2 - 6, 60)
cam.rotation_euler = (math.radians(28), 0, 0)
sc.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
sc.collection.objects.link(sun)
sc.world = sc.world or bpy.data.worlds.new("W")
sc.world.color = (0.55, 0.58, 0.62)
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"
sc.display.shading.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 2400, int(2400 * h * 1.15 / w) if w > h else 2400
sc.render.filepath = os.path.join(OUT, "sheet.png")
bpy.ops.render.render(write_still=True)
print("SHEET", len(meshes), "meshes", sorted((p, len(v)) for p, v in rows.items()), flush=True)
