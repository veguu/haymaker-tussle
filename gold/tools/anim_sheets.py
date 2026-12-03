"""Draw dumped R6 animations as strips of frames, one row per animation, with Blender's Workbench renderer.

blender -b --factory-startup --python-exit-code 1 --python gold/tools/anim_sheets.py -- <anims.json> <groups.json> <out folder>

groups.json: {"sheet name": ["animation id", ...]}. Red arm is the right one, blue the left; the character faces right
and a little towards you. The small line under each figure is the floor.
"""

import json
import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_clips  # noqa: E402

source, groups_path, out = sys.argv[sys.argv.index("--") + 1 :][:3]
COLUMNS, ROWS = 12, 8
CELL_X, CELL_Y, LABEL = 6.6, 7.6, 15.0
COLOURS = {
    "Torso": (0.55, 0.55, 0.58),
    "Head": (0.95, 0.8, 0.45),
    "Right Arm": (0.9, 0.15, 0.12),
    "Left Arm": (0.12, 0.35, 0.95),
    "Right Leg": (0.45, 0.12, 0.1),
    "Left Leg": (0.08, 0.16, 0.42),
}

turn, tip = math.radians(233), math.radians(12)
YAW = np.array([[math.cos(turn), 0, math.sin(turn)], [0, 1, 0], [-math.sin(turn), 0, math.cos(turn)]])
PITCH = np.array([[1, 0, 0], [0, math.cos(tip), -math.sin(tip)], [0, math.sin(tip), math.cos(tip)]])
TO_BLENDER = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
VIEW = np.eye(4)
VIEW[:3, :3] = TO_BLENDER @ PITCH @ YAW

scene = bpy.context.scene
for start_object in list(bpy.data.objects):
    bpy.data.objects.remove(start_object)
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.show_cavity = True
scene.display.shading.show_object_outline = True
scene.world = scene.world or bpy.data.worlds.new("World")
scene.display.shading.background_type = "VIEWPORT"
scene.display.shading.background_color = (0.86, 0.87, 0.9)
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 82

camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
camera.data.clip_end = 1000
camera.rotation_euler = (math.radians(90), 0, 0)

meshes = {}
for part, (x, y, z) in r6_clips.SIZES.items():
    mesh = bpy.data.meshes.new(part)
    corners = [(a * x / 2, b * y / 2, c * z / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh.from_pydata(corners, [], faces)
    meshes[part] = mesh
floor_mesh = bpy.data.meshes.new("Floor")
floor_mesh.from_pydata([(-2, -3, -2), (2, -3, -2), (2, -3, 2), (-2, -3, 2)], [], [(0, 1, 2, 3)])

temporary = []


def place(mesh, matrix, colour):
    item = bpy.data.objects.new("x", mesh)
    item.matrix_world = mathutils.Matrix([tuple(map(float, row)) for row in matrix])
    item.color = (*colour, 1)
    scene.collection.objects.link(item)
    temporary.append(item)


def write(text, x, z, size):
    data = bpy.data.curves.new("t", "FONT")
    data.body = text
    data.size = size
    item = bpy.data.objects.new("t", data)
    item.location = (x, -20, z)
    item.rotation_euler = (math.radians(90), 0, 0)
    item.color = (0.05, 0.05, 0.05, 1)
    scene.collection.objects.link(item)
    temporary.append(item)


clips, _ = r6_clips.load(source)
by_id = {clip.id: clip for clip in clips}
os.makedirs(out, exist_ok=True)

for group, ids in json.load(open(groups_path, encoding="utf-8")).items():
    for page in range(0, len(ids), ROWS):
        rows = ids[page : page + ROWS]
        for r, clip_id in enumerate(rows):
            clip = by_id[clip_id]
            z = -r * CELL_Y
            write(clip.name[:22], -LABEL, z + 1.2, 1.5)
            write(f"{clip.length:.2f} s  ..{clip.id[-5:]}", -LABEL, z - 0.6, 1.2)
            columns = COLUMNS if clip.length > 0 else 1
            for c in range(columns):
                t = clip.length * c / max(columns - 1, 1)
                move = np.eye(4)
                move[:3, 3] = (c * CELL_X + 3, 0, z)
                base = move @ VIEW
                place(floor_mesh, base, (0.72, 0.74, 0.78))
                pose = clip.pose(t)
                home = np.eye(4)
                if np.hypot(*pose["Torso"][[0, 2], 3]) > 2.5:  # a fight that travels: keep the figure in its square
                    home[[0, 2], 3] = -pose["Torso"][[0, 2], 3]
                for part, matrix in pose.items():
                    place(meshes[part], base @ home @ matrix, COLOURS[part])
                write(f"{t:.2f}", c * CELL_X + 1.8, z - 4.3, 0.8)
        width = LABEL + COLUMNS * CELL_X + 1
        height = len(rows) * CELL_Y + 1
        camera.location = (width / 2 - LABEL - 0.5, -200, -(len(rows) - 1) * CELL_Y / 2 - 0.4)
        camera.data.ortho_scale = max(width, height)
        scene.render.resolution_x = 1900
        scene.render.resolution_y = int(1900 * height / width)
        suffix = "" if len(ids) <= ROWS else f"_{page // ROWS + 1}"
        scene.render.filepath = os.path.join(out, f"{group}{suffix}.jpg")
        bpy.ops.render.render(write_still=True)
        for item in temporary:
            data = item.data
            bpy.data.objects.remove(item)
            if isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)
        temporary.clear()
