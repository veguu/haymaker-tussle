"""Renders a saved clip .blend as stills from the game camera at game size (960 x 1080), on a floor of 4-stud
tiles, for the side-by-side preview video (old clip on the left, new on the right; ffmpeg joins them).

  blender.exe -b animations/hand/<clip>.blend --python animations/hand/game_frames.py -- <out folder> [label]
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
folder, label = args[0], (args[1] if len(args) > 1 else "")
os.makedirs(folder, exist_ok=True)
scene = bpy.context.scene
action = bpy.data.objects["R6"].animation_data.action
first, last = int(action["ht_start"]), int(action["ht_end"])

cam = bpy.data.objects.get("Cam_game")
location, target, _ = shots.VIEWS["game"]
cam.location = location
cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
cam.data.type, cam.data.sensor_fit, cam.data.angle = "PERSP", "VERTICAL", math.radians(70)
scene.camera = cam

old = bpy.data.objects.get("Floor")
if old:
    old.hide_render = True
bm = bmesh.new()
size, tile = 80, 4
for i in range(size // tile):
    for j in range(size // tile):
        x0, y0 = -size / 2 + i * tile, -size / 2 + j * tile
        corners = [bm.verts.new((x0 + dx, y0 + dy, 0)) for dx, dy in ((0, 0), (tile, 0), (tile, tile), (0, tile))]
        bm.faces.new(corners).material_index = (i + j) % 2
mesh = bpy.data.meshes.new("StudFloor")
bm.to_mesh(mesh)
bm.free()
for k, colour in enumerate(((0.56, 0.58, 0.62, 1), (0.48, 0.50, 0.54, 1))):
    mat = bpy.data.materials.new(f"StudFloor{k}")
    mat.diffuse_color = colour
    mesh.materials.append(mat)
scene.collection.objects.link(bpy.data.objects.new("StudFloor", mesh))

render = scene.render
render.engine = "BLENDER_WORKBENCH"
render.resolution_x, render.resolution_y, render.resolution_percentage = 960, 1080, 100
render.image_settings.file_format = "PNG"
render.use_stamp = bool(label)
render.use_stamp_note = bool(label)
render.stamp_note_text = label
render.stamp_font_size = 34
for index, frame in enumerate(range(first, last + 1)):
    scene.frame_set(frame)
    render.filepath = os.path.join(folder, f"f_{index:04d}.png")
    bpy.ops.render.render(write_still=True)
print("FRAMES", folder, last - first + 1)
