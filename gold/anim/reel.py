"""A review reel: clips played one after another at real speed (60 fps), from behind (the game's camera) and from the side,
each clip's name burned into the frame. For the owner to mark clips keep or redo (the triage, design/triage-2026-12-06.md).
Bodies only: no lunge travel, no effects, and the clip's own legs (in the game an M1's legs are Core/Legs).

blender -b --factory-startup --python gold/anim/reel.py -- <out folder> <clips.json> <id> [<id> ...]
Then: ffmpeg -framerate 60 -i <out>/b_%05d.png -framerate 60 -i <out>/s_%05d.png -filter_complex hstack reel.mp4
The clips file comes from `lune run lune/clip_dump <clips.json>`.
"""

import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

out, path, *ids = sys.argv[sys.argv.index("--") + 1 :]
os.makedirs(out, exist_ok=True)
every = {c.id: c for c in R.load(path)[0]}
clips = [every[i] for i in ids]
REST, HOLD = 24, 12  # frames on the first pose before a clip plays, and on its last pose after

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
scene.render.resolution_x, scene.render.resolution_y = 640, 480
scene.render.image_settings.file_format = "PNG"
render = scene.render
for flag in dir(render):
    if flag.startswith("use_stamp_") and flag not in ("use_stamp_note",):
        try:
            setattr(render, flag, False)
        except (AttributeError, TypeError):
            pass
render.use_stamp = True
render.use_stamp_note = True
render.stamp_font_size = 22

TO = np.eye(4)
TO[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
SKIN, SHIRT, TROUSERS = (0.93, 0.76, 0.6), (0.16, 0.17, 0.2), (0.1, 0.11, 0.14)
FIGHTER = {"Torso": SHIRT, "Head": SKIN, "Right Arm": (0.85, 0.2, 0.15), "Left Arm": SKIN, "Right Leg": TROUSERS, "Left Leg": TROUSERS}


def box(name, size, colour):
    mesh = bpy.data.meshes.new(name)
    corners = [(a * size[0] / 2, b * size[1] / 2, c * size[2] / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    item = bpy.data.objects.new(name, mesh)
    item.color = (*colour, 1)
    scene.collection.objects.link(item)
    return item


def place(item, m):
    item.matrix_world = mathutils.Matrix((TO @ m).tolist())


floor = box("Floor", (30, 0.2, 60), (0.46, 0.66, 0.42))
place(floor, np.array([[1, 0, 0, 0], [0, 1, 0, -3.1], [0, 0, 1, -10], [0, 0, 0, 1.0]]))
for line in range(-4, 8):  # stud-like stripes, one every 2 studs, so reach and steps can be read
    stripe = box("Stripe", (30, 0.22, 0.25), (0.38, 0.57, 0.35))
    place(stripe, np.array([[1, 0, 0, 0], [0, 1, 0, -3.1], [0, 0, 1, -line * 2], [0, 0, 0, 1.0]]))
body = {part: box(part, R.SIZES[part], colour) for part, colour in FIGHTER.items()}


def camera(eye, look):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    eye, look = TO[:3, :3] @ np.array(eye, float), TO[:3, :3] @ np.array(look, float)
    cam.location = eye
    cam.rotation_euler = mathutils.Vector(look - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(60)
    return cam


views = {"b": camera((2.2, 3.4, 9.5), (0.4, 0.2, -3)), "s": camera((12.5, 1.2, -2.8), (0, -0.6, -2.9))}

frame = 0
for clip in clips:
    count = int(round(clip.length * 60))
    times = [0.0] * REST + [f / 60 for f in range(count + 1)] + [clip.length] * HOLD
    for t in times:
        pose = clip.pose(t)
        for part, item in body.items():
            place(item, pose[part])
        render.stamp_note_text = f"{clip.id}   {clip.length:.2f} s" + ("   (loop)" if clip.loop else "")
        for name, cam in views.items():
            scene.camera = cam
            render.filepath = os.path.join(out, f"{name}_{frame:05d}.png")
            bpy.ops.render.render(write_still=True)
        frame += 1
print("frames", frame)
