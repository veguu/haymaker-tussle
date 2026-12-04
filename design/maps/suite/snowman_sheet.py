"""The sheet of what the arena snowmen's upload holds (map3s-3c), rendered from the GLB itself (not the kit), so what is
seen is what goes up: the three designs put together from their pieces as the game does (each piece's pivot at its
place on the root), and the smash's pieces beside them.

    blender -b --factory-startup -P snowman_sheet.py -- out/suite/snowman_game
        -> out/suite/snowman_game/snowmen_sheet.png
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
d = json.load(open(os.path.join(OUT, "snowmen.json"), encoding="utf-8"))
sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, "snowmen.glb"))
objs = {o.name: o for o in sc.objects if o.type == "MESH"}


def bl(v):  # Roblox axes -> Blender
    return Vector((v[0], -v[2], v[1]))


def place(name, at):
    """Move template `name` so its pivot sits at Blender point `at` (its mesh is on the shelf)."""
    t = d["templates"][name]
    pivot = bl(t["centre"]) - bl(t["offset"])
    o = objs[name]
    o.location = o.location + (at - pivot)
    bpy.context.view_layer.update()  # matrix_world follows the new location before anyone reads it
    return o


for k, des in enumerate("ABC"):
    root = Vector(((k - 1) * 7.0, 0, 0))
    for nm, p in d["designs"][des].items():
        o = place(p["t"], root + bl(p["at"]))
        if nm == "carrot":  # the kit's rest: its tip a touch down, about its own pivot
            pv = root + bl(p["at"])
            o.matrix_world = Matrix.Translation(pv) @ Matrix.Rotation(0.12, 4, "X") @ Matrix.Translation(-pv) @ o.matrix_world
for i, name in enumerate(("Snowman_Chunk_1", "Snowman_Chunk_2", "Snowman_Coal", "Snowman_Ring")):
    place(name, Vector((12.5, -1.5 + i * 2.6, 0.8 if "Chunk" in name else 0.2)))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = sc.objects[-1] if sc.objects[-1].type == "MESH" else bpy.context.active_object
gm = bpy.data.materials.new("Ground")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.8, 0.88, 1)
bpy.context.active_object.data.materials.append(gm)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
cam.location = (-13.0, -21.0, 7.5)
cam.rotation_euler = ((Vector((2.0, 0, 2.6)) - cam.location).to_track_quat("-Z", "Y").to_euler())
cam.data.lens = 36
sc.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))
sc.collection.objects.link(sun)
w = sc.world or bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1500, 760
sc.view_settings.view_transform = "Standard"
sc.render.filepath = os.path.join(OUT, "snowmen_sheet.png")
bpy.ops.render.render(write_still=True)
print("SHEET", sc.render.filepath, flush=True)
