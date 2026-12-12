"""Draws key poses of tools/bruiser_up.py from behind (the game camera) and from the side, so each pose can be judged by eye
against the references before it is keyed. Poses come from a JSON file of pose dicts (or the file's own UP keys).
  blender -b --factory-startup --python study/masterclass/tools/bruiser_pose_preview.py -- <out folder> [poses.json]   (repo root)
Writes <out>/<name>_b.png and <name>_s.png per pose."""
import json
import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path[:0] = ["gold/tools", "study/masterclass/tools"]
import r6_clips as RC  # noqa: E402
import bruiser_up as U  # noqa: E402

out = sys.argv[sys.argv.index("--") + 1]
src = sys.argv[sys.argv.index("--") + 2] if len(sys.argv) > sys.argv.index("--") + 2 else None
os.makedirs(out, exist_ok=True)
poses = json.load(open(src)) if src else {str(k): v for k, v in U.UP.items()}

scene = bpy.context.scene
for item in list(bpy.data.objects):
    bpy.data.objects.remove(item)
scene.render.engine = "BLENDER_WORKBENCH"
shade = scene.display.shading
shade.light, shade.color_type, shade.show_cavity, shade.show_shadows = "STUDIO", "OBJECT", True, True
shade.show_object_outline = True
scene.world = bpy.data.worlds.new("World")
shade.background_type, shade.background_color = "VIEWPORT", (0.62, 0.78, 0.9)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 420, 420
scene.render.image_settings.file_format = "PNG"
render = scene.render
render.use_stamp, render.use_stamp_note, render.stamp_font_size = True, True, 20
for flag in dir(render):
    if flag.startswith("use_stamp_") and flag not in ("use_stamp_note",):
        try:
            setattr(render, flag, False)
        except (AttributeError, TypeError):
            pass

TO = np.eye(4)
TO[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
COL = {"Torso": (0.16, 0.17, 0.2), "Head": (0.93, 0.76, 0.6), "Right Arm": (0.85, 0.2, 0.15), "Left Arm": (0.93, 0.76, 0.6),
       "Right Leg": (0.45, 0.45, 0.5), "Left Leg": (0.1, 0.11, 0.14)}


def box(name, size, colour):
    mesh = bpy.data.meshes.new(name)
    c = [(a * size[0] / 2, b * size[1] / 2, d * size[2] / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    mesh.from_pydata(c, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    item = bpy.data.objects.new(name, mesh)
    item.color = (*colour, 1)
    scene.collection.objects.link(item)
    return item


def place(item, m):
    item.matrix_world = mathutils.Matrix((TO @ m).tolist())


floor = box("Floor", (30, 0.2, 60), (0.46, 0.66, 0.42))
place(floor, np.array([[1, 0, 0, 0], [0, 1, 0, U.FLOORS["Left Leg"] - 0.1], [0, 0, 1, -10], [0, 0, 0, 1.0]]))
for line in range(-4, 8):
    stripe = box("Stripe", (30, 0.22, 0.25), (0.38, 0.57, 0.35))
    place(stripe, np.array([[1, 0, 0, 0], [0, 1, 0, U.FLOORS["Left Leg"] - 0.1], [0, 0, 1, -line * 2], [0, 0, 0, 1.0]]))
body = {part: box(part, RC.SIZES[part], colour) for part, colour in COL.items()}


def camera(eye, look):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    eye, look = TO[:3, :3] @ np.array(eye, float), TO[:3, :3] @ np.array(look, float)
    cam.location = eye
    cam.rotation_euler = mathutils.Vector(look - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(45)
    return cam


views = {"b": camera((2.2, 3.4, 9.5), (0.2, -0.6, -1)), "s": camera((11, 0.6, -0.6), (0, -0.9, -0.6))}
for name, p in poses.items():
    w, m = U.pose(p)
    for part, item in body.items():
        place(item, w[part])
    render.stamp_note_text = f"{name}"
    for v, cam in views.items():
        scene.camera = cam
        render.filepath = os.path.join(out, f"{name}_{v}.png")
        bpy.ops.render.render(write_still=True)
print("PREVIEW", len(poses))
