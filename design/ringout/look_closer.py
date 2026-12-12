"""Close stills of the dragon from the saved scene (design/ringout/out/dragon_finisher.blend), for checking the model.

    blender.exe -b design/ringout/out/dragon_finisher.blend --python design/ringout/look_closer.py -- <t> [<t> ...]
Each time gets three views of the head, framed on it: from the arena's side, from the side, and three-quarter.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = os.path.join(os.path.dirname(bpy.data.filepath), "stills")
times = [float(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [1.8]
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items:
    if e.identifier == "BLENDER_EEVEE_NEXT":
        scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x, scene.render.resolution_y = 640, 480
if scene.world is None:
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.6, 0.8, 1)
    scene.world = world
head = bpy.data.objects["Head"]
cam_data = bpy.data.cameras.new("Close")
cam_data.lens = 35
cam = bpy.data.objects.new("Close", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
os.makedirs(OUT, exist_ok=True)
for t in times:
    f = t * 100
    scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    centre = head.matrix_world @ Vector((0, -3.5, 1.0))
    for label, offset in (("front", Vector((0, -22, 4))), ("side", Vector((22, -2, 2))), ("quarter", Vector((15, -15, 7)))):
        cam.location = centre + offset
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"close_{label}_{t:.2f}.png")
        bpy.ops.render.render(write_still=True)
