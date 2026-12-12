"""Claw Drag (BstT and its endings): a fresh master file per clip, before any key (design/kits/plans_v2/jet_dash_plan.md, cut down to the
owner's 2026-12-11 rule for every animation: the best result in the simplest way, strong key poses, plain curves).

  blender -b --factory-startup --python-exit-code 1 --python animations/hand/q/bst/bst_setup.py -- <Clip> <end frame>

Builds only: one q_rig body (animations/hand/q_rig.py, unchanged) with the Beast's stance (BstStance frame 0, from
src/shared/Config/AnimClipsKitStyles.luau) snapped onto its controls, both feet planted; a 4-stud tiled floor; GameCam
behind the body (12.1 back, 4.7 up, lens 70). Every pose after this is set with animations/hand/q_edit.py, one pose
at a time, judged on its renders."""
import math
import os
import re
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

M = r6_rig.M
CLIP = sys.argv[sys.argv.index("--") + 1]
END = int(sys.argv[sys.argv.index("--") + 2])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 0, END
sc.frame_set(0)

# the stance's own legs sit 0.07-0.14 up the torso; allow exactly that much, never the R6 crouch
F, FB = q_rig.build("Fighter", knee_up=0.15, arm_slide=(-0.7, 0.7), arm_side=0.9, arm_in=0.6)


def stance_values():
    """BstStance frame 0, from KitMoves/Beast.luau (the stance the game plays: the Wolverine guard)."""
    text = open(os.path.join(REPO, "src", "shared", "Config", "KitMoves", "Beast.luau"), encoding="utf-8").read()
    body = text[text.index("\tBstStance = {"):]
    first = body[body.index("pose = {"):]
    first = first[:first.index("\n\t\t\t\t},")]
    vals = {}
    for part, nums in re.findall(r'\["([A-Za-z ]+)"\] = \{([^}]*)\}', first):
        vals[part] = tuple(float(v) for v in nums.split(","))
    return vals


def import_stance(rig):
    vals = stance_values()
    plain, pbody = r6_rig.build_rig()
    r6_rig.set_pose(plain, vals)
    bpy.context.view_layer.update()
    jf = r6_rig.joint_frames()
    part = {n: plain.pose.bones[n].matrix @ jf[n][1].inverted() for n in r6_rig.BONES}
    P = rig.pose.bones
    P["Body"].matrix = part["Torso"] @ Matrix.Translation((0, -1, 0))
    bpy.context.view_layer.update()
    for s, side in q_rig.SIDES:
        sole = part[side + " Leg"] @ Matrix.Translation((0, -1, 0))
        P["Foot." + s].matrix = sole
        P["PIN-Foot." + s].matrix = sole
        P["Foot." + s]["plant"] = 1.0
        bpy.context.view_layer.update()
        top = part[side + " Leg"] @ Vector((0, 1, 0))
        kn = P["Knee." + s]
        kn.matrix = Matrix.Translation(top) @ part["Torso"].to_3x3().normalized().to_4x4()
        loc = kn.location.copy()
        kn.location = Vector((0.0, min(max(loc.y, 0.0), 0.15), min(max(loc.z, -1.3), 0.0)))
        print("  knee %s from the stance %s" % (s, tuple(round(v, 3) for v in loc)))
    for n in ("Head", "Right Arm", "Left Arm"):
        P[n].rotation_euler = plain.pose.bones[n].rotation_euler.copy()
        P[n].location = plain.pose.bones[n].location.copy()
    bpy.context.view_layer.update()
    worst = 0.0
    for n in r6_rig.BONES:
        a = q_rig.part_world(rig, n)
        b = plain.matrix_world @ part[n]
        worst = max(worst, (a.translation - b.translation).length)
    bpy.data.objects.remove(pbody)
    bpy.data.objects.remove(plain)
    for n in q_rig.CONTROLS + q_rig.PINS:
        q_rig.key_bone(rig, n, 0)
    for s in "LR":
        P["Foot." + s].keyframe_insert('["plant"]', frame=0)
    q_rig.constant_switches(rig)
    return worst


worst = import_stance(F)
print("stance imported, worst part difference %.4f studs" % worst)
for s in "LR":
    print(" ", s, q_rig.leg_report(F, s))

# floor: 4-stud tiles, 40 x 80 studs, ahead of the body (Blender y = Roblox z, so ahead is -y)
verts, faces, mats = [], [], []
for i in range(-5, 5):
    for j in range(-16, 4):
        x0, y0 = i * 4, j * 4
        n = len(verts)
        verts += [(x0, y0, 0), (x0 + 4, y0, 0), (x0 + 4, y0 + 4, 0), (x0, y0 + 4, 0)]
        faces.append((n, n + 1, n + 2, n + 3))
        mats.append((i + j) % 2)
mesh = bpy.data.meshes.new("Floor")
mesh.from_pydata(verts, [], faces)
for k, col in enumerate(((0.30, 0.31, 0.33, 1), (0.36, 0.37, 0.39, 1))):
    m = bpy.data.materials.new("Floor%d" % k)
    m.diffuse_color = col
    mesh.materials.append(m)
for poly, k in zip(mesh.polygons, mats):
    poly.material_index = k
sc.collection.objects.link(bpy.data.objects.new("Floor", mesh))

# GameCam: behind the root, as the game's camera sits at the press (root space; the body never travels in this file)
SENSOR = 24.0
cam = bpy.data.objects.new("GameCam", bpy.data.cameras.new("GameCam"))
sc.collection.objects.link(cam)
aim = bpy.data.objects.new("GameAim", None)
sc.collection.objects.link(aim)
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = SENSOR
cam.data.clip_start = 0.1
tt = cam.constraints.new("TRACK_TO")
tt.target, tt.track_axis, tt.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
cam.location = M @ Vector((0, 3 + 4.7, 12.1))
aim.location = M @ Vector((0, 3 + 4.7 - 12.1 * math.tan(math.radians(15)), 0))
cam.data.lens = (SENSOR / 2) / math.tan(math.radians(70) / 2)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 960, 540

sc.frame_set(0)
os.makedirs(os.path.join(HERE, "versions"), exist_ok=True)
path = os.path.join(HERE, CLIP + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
print("saved", path)
