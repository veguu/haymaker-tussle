"""Path traces: a study picture (not game art) of where the parts of a hand-keyed clip travel, frame by frame.

Opens a clip's .blend (made by kit_clip.py or punch_clip.py), samples every frame, and puts a small dot at each
tracked point: the sword tip, both fists, the head and both feet. Dots are coloured by time, blue at the first
frame through green and yellow to red at the last, and the strike frame's dots are drawn black and bigger. The
body is shown in the strike pose. Read it like an animator's spacing chart:
  - dots far apart = that part is fast there; bunched = slow; piled up = a hold
  - the line the dots make is the arc
  - where one part's dots change colour compared with another's shows which part moved first

Renders the game camera, the side and the front, side by side, to animations/hand/out/<clip>_paths.png.

  blender.exe -b animations/hand/<clip>.blend --python-exit-code 1 --python animations/hand/paths.py -- [first last]
"""
import colorsys
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
scene = bpy.context.scene
rig = bpy.data.objects[r6_rig.RIG_NAME]
action = rig.animation_data.action
first = int(args[0]) if args else int(action["ht_start"])
last = int(args[1]) if len(args) > 1 else int(action["ht_end"])
strike = int(action.get("ht_strike_frame", -1))
weapon = next((ob for ob in bpy.data.objects if "ht_weapon_part" in ob), None)
frames_dir = os.path.join(r6_rig.HERE, "out")


def weapon_tip():
    corners = [weapon.matrix_world @ Vector(c) for c in weapon.bound_box]
    local = [Vector(c) for c in weapon.bound_box]
    top = max(c.z for c in local)
    pts = [weapon.matrix_world @ c for c in local if abs(c.z - top) < 1e-4]
    return sum(pts, Vector()) / len(pts) if pts else corners[0]


def part_point(name, local):
    frames = r6_rig.joint_frames()
    part = rig.pose.bones[name].matrix @ frames[name][1].inverted()
    return rig.matrix_world @ (part @ Vector(local))


TRACKS = {
    "Right fist": lambda: r6_rig.fist_world(rig, "Right Arm"),
    "Left fist": lambda: r6_rig.fist_world(rig, "Left Arm"),
    "Head": lambda: part_point("Head", (0, 0, 0)),
    "Right foot": lambda: part_point("Right Leg", (0, -1, 0)),
    "Left foot": lambda: part_point("Left Leg", (0, -1, 0)),
}
if weapon:
    TRACKS = {"Sword tip": weapon_tip, **TRACKS}

points = {name: [] for name in TRACKS}
for f in range(first, last + 1):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    for name, get in TRACKS.items():
        points[name].append((f, get().copy()))

mesh = bpy.data.meshes.new("Dot")
import bmesh  # noqa: E402

bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
bm.to_mesh(mesh)
bm.free()
rod_mesh = bpy.data.meshes.new("Rod")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=1.0, radius2=1.0, depth=2.0)
bm.to_mesh(rod_mesh)
bm.free()
collection = bpy.data.collections.new("PathDots")
scene.collection.children.link(collection)
for name, samples in points.items():
    size = 0.085 if name == "Sword tip" else 0.07
    for f, p in samples:
        dot = bpy.data.objects.new(f"dot_{name}_{f}", mesh)
        t = (f - first) / max(1, last - first)
        if f == strike:
            dot.color = (0.02, 0.02, 0.02, 1)
            dot.scale = (size * 1.9,) * 3
        else:
            dot.color = colorsys.hsv_to_rgb(0.66 * (1 - t), 0.95, 1.0) + (1,)
            dot.scale = (size,) * 3
        dot.location = p
        collection.objects.link(dot)
    # A thin rod from each dot to the next, in the earlier dot's colour, so the path stays readable across the
    # big jumps of a strike (where the dots are several studs apart).
    for (f0, p0), (f1, p1) in zip(samples, samples[1:]):
        gap = p1 - p0
        if gap.length < 1e-4:
            continue
        rod = bpy.data.objects.new(f"dot_rod_{name}_{f0}", rod_mesh)
        t = (f0 - first) / max(1, last - first)
        rod.color = colorsys.hsv_to_rgb(0.66 * (1 - t), 0.95, 1.0) + (1,)
        rod.location = p0 + gap / 2
        rod.rotation_mode = "QUATERNION"
        rod.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(gap.normalized())
        rod.scale = (0.025, 0.025, gap.length / 2)
        collection.objects.link(rod)

shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "OBJECT"
shading.show_object_outline = True
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.use_stamp = False
for ob in bpy.data.objects:
    if ob.type == "MESH" and not ob.name.startswith("dot_"):
        ob.color = (0.82, 0.82, 0.84, 1)
floor = bpy.data.objects.get("Floor")
if floor:
    floor.hide_render = True  # a plain background keeps the dots readable
shading.show_shadows = False
scene.frame_set(strike if strike >= first else first)

VIEWS = {
    # name: (location, look at, orthographic scale or None). The character faces -Y, its right is -X.
    "game": ((0, 15.5, 9.4), (0, 0, 3.6), None),  # the game camera's line, pulled back to fit a sword's sweep
    "side": ((-30, -1.0, 3.6), (0, -1.0, 3.6), 13.0),
    "top": ((0, -1.0, 30), (0, -1.0, 0), 13.0),  # straight down: the plane a level slash sweeps in
}


def camera(name, location, target, ortho):
    data = bpy.data.cameras.new("PathCam_" + name)
    if ortho:
        data.type, data.ortho_scale = "ORTHO", ortho
    else:
        data.sensor_fit, data.angle = "VERTICAL", math.radians(70)
    cam = bpy.data.objects.new("PathCam_" + name, data)
    cam.location = location
    up = "Y" if name != "top" else "Z"
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", up).to_euler()
    if name == "top":
        cam.rotation_euler = (0, 0, math.pi)  # looking down with the character's front at the bottom of the picture
    scene.collection.objects.link(cam)
    return cam


paths = []
for view, (location, target, ortho) in VIEWS.items():
    cam = camera(view, location, target, ortho)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 560, 700
    scene.render.filepath = os.path.join(frames_dir, f"_paths_{view}.png")
    bpy.ops.render.render(write_still=True)
    paths.append(scene.render.filepath)
print("PATHS", action.name, first, last, "strike", strike, "views", len(paths))
for p in paths:
    print("VIEW", p)
