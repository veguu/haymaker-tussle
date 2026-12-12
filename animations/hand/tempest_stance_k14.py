"""The Tempest's stance (TmpStance), K14: a taekwondo fighter bouncing lightly on the spot, keyed in BLENDER.
Plan: design/kits/tempest_stance_plan_v1.md, with section 10 (the amendment after K13; the owner said "Restart" on
2026-12-11). Reference: real taekwondo sparring footage (4q7VQQyyoKg, 0:27-0:31): side-on, standing tall, the knees
soft, on the balls of the feet, a dip about every half second, the weight rocking forward and back, the hands low.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_stance_k14.py -- <tag>

K14 is rebuilt from the amended plan, not from K13's numbers. Frame 0 was posed and measured on its own first: the trunk
sits between the feet with the chest upright to a touch back, the front leg nearly upright (its top at the torso's front
corner), the rear leg carrying the bent-knee read, and both arms outside the torso. Only then were the two lows posed
(the first with the weight forward, the second back) and the bounce keyed between them, with a quicker turn at the low
than at the top (shorter f-curve handles there) and never a corner.
What is keyed, every value posed by eye against renders from behind, the side and the front (no formula places anything):
- THE BODY: the torso, head and arms at the keys below, on bezier curves, cycling over 72 frames (two bounces). The head
  and arms follow the torso two and three frames late.
- THE FEET: a control per foot on the old stance's own spots, toes straight ahead (settled rule 5), its height set every two
  frames so the sole's lowest corner touches the floor.
- THE LEGS: each stands on its foot and aims its top at a point the torso carries (HIPS, in the torso part: x right, y up,
  -z front), like an IK foot: the rig solves the leg, the animator keys the body.
Writes animations/hand/tempest_stance_<tag>.blend and study/masterclass/out/tempest/<tag>.json (every frame, id "new")."""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import r6_rig  # noqa: E402
from hand_actions import new_clip, key_values  # noqa: E402
from bpy_extras import anim_utils  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = ARGS[0] if ARGS else "K1"
END = 72
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")

# ---------------------------------------------------------------- the keys (clip values: rx, ry, rz degrees; px, py, pz studs)
# Torso: rx + = leans forward, rz - = turns the chest right (side-on, left side to the target), px + = moves left,
# py + = moves back, pz + = moves up. Head: rz + = turns to its left (back against the chest's turn, so the eyes are on the
# target), rx + = chin down. Arms: rz swings the arm forward (- for the left, + for the right); ry turns a raised arm across
# (+ in for the right arm, toward the target for the left). Arm positions: right px + = forward, left px + = back;
# py + = up; pz + = out to the side.
# Frame 0 was posed alone first and measured against every target (plan section 10): the trunk between the feet, the
# chest 4 degrees back, the front leg about 3 degrees forward, the rear about 11, both arms clear of the torso. These are
# its values; the loop is then keyed around it. Two bounces of 36 frames: 9 is the low with the weight forward (the hips
# sink and go toward the front foot, the chest comes up a touch), 27 the top, 45 the low with the weight back (the hips
# sink toward the rear foot, the chest sits back), 63 the top. Frame 0 falls halfway down into the first low.
T0 = (-4, 0, -50, -0.28, 0.05, -0.15)
H0 = (6, 0, 45, 0, 0, 0)
LA0 = (0, 35, -45, 0, -0.05, 0.38)
RA0 = (0, 75, 135, 0.7, -0.6, -0.92)
TORSO = {
    9: (-2.5, 0, -50.5, -0.28, -0.01, -0.21),
    27: (-3.5, 0, -50, -0.28, 0.04, -0.09),
    45: (-5, 0, -49.5, -0.28, 0.10, -0.21),
    63: (-3.5, 0, -50, -0.28, 0.04, -0.09),
}
# the head takes back the chest's lean (about 2 degrees chin down in all), so the eyes stay level
HEAD_LAG = 2
HEAD = {9: (4.5, 0, 45.5, 0, 0, 0), 27: (5.5, 0, 45, 0, 0, 0), 45: (7, 0, 44.5, 0, 0, 0), 63: (5.5, 0, 45, 0, 0, 0)}
ARM_LAG = 3


def settle(v, d_rz, d_py):
    """An arm a touch lower at the bottom of a bounce (its swing and its height eased down)."""
    return (v[0], v[1], v[2] + d_rz, v[3], v[4] + d_py, v[5])


LEFT_ARM = {9: settle(LA0, 3, -0.03), 27: settle(LA0, -2, 0.02), 45: settle(LA0, 3, -0.03), 63: settle(LA0, -2, 0.02)}
RIGHT_ARM = {9: settle(RA0, -3, -0.03), 27: settle(RA0, 2, 0.02), 45: settle(RA0, -3, -0.03), 63: settle(RA0, 2, 0.02)}
# the spring: the torso turns quicker at the lows than at the tops (its handles there are shortened, the tops' lengthened)
LOWS, TOPS = (9, 45), (27, 63)
# where each leg's top is aimed, in the torso part
HIPS = {"Left Leg": (-1.04, -1.0, 0.0), "Right Leg": (0.42, -1.0, 0.0)}
# the feet: the old stance's own sole spots (root space), toes straight ahead
SPOTS = {"Left Leg": (-0.35, -0.70), "Right Leg": (0.50, 0.64)}
FLOOR = -3.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, "TmpStance")
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = True, "Idle", 0, END
memory = {}


def key_part(part, keys, lag=0):
    global memory
    frames = sorted(k for k in keys if k < END)
    for f in frames + [frames[0] + END]:
        memory = key_values(rig, bag, f + lag, part, keys[f if f < END else frames[0]], memory=memory)


key_part("Torso", TORSO)
key_part("Head", HEAD, HEAD_LAG)
key_part("Left Arm", LEFT_ARM, ARM_LAG)
key_part("Right Arm", RIGHT_ARM, ARM_LAG)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.modifiers.new("CYCLES")
    fc.update()
    if '"Torso"' in fc.data_path:
        for p in fc.keyframe_points:
            k = int(round(p.co[0])) % END
            scale = 0.5 if k in LOWS else 1.3 if k in TOPS else None
            if scale:
                p.handle_left_type = p.handle_right_type = "FREE"
                p.handle_left = p.co + (p.handle_left - p.co) * scale
                p.handle_right = p.co + (p.handle_right - p.co) * scale
        fc.update()

JF = r6_rig.joint_frames()
BASE = bpy.data.objects.new("RootSpace", None)
scene.collection.objects.link(BASE)
BASE.matrix_world = rig.matrix_world @ r6_rig.M


def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.empty_display_size, e.empty_display_type = size, shape
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = local
    return e


def fcurves_of(obj):
    ad = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


KEYF = sorted(TORSO)
FOOTF = list(range(0, END + 1, 2))  # the feet's height keys (the floor contact), every 2 frames
feet = {}
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    hipbase = empty("HipBase." + side, None)
    c = hipbase.constraints.new("COPY_TRANSFORMS")
    c.target, c.subtarget = rig, "Torso"
    hip = empty("Hip." + side, hipbase, Matrix.Identity(4), 0.2, "SPHERE")
    hip.location = JF["Torso"][1].inverted() @ Vector(HIPS[lg])  # the torso bone's frame is the part's @ C1
    foot = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    foot.rotation_mode = "XYZ"
    foot.rotation_euler = Euler((0, 0, 0), "XYZ")  # toes straight ahead
    for f in FOOTF:
        foot.location = Vector((SPOTS[lg][0], FLOOR + 0.0, SPOTS[lg][1]))
        foot.keyframe_insert("location", frame=f)
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = foot
    c = legctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = hip, "TRACK_Y"
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Foot lock"
    c.target = joint
    feet[lg] = foot
    for fc in fcurves_of(foot):
        for p in fc.keyframe_points:
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.modifiers.new("CYCLES")
        fc.update()


def low(lg):
    m = r6_rig.part_matrices(rig)[lg]
    return min((m @ Vector((x, -1, z))).y for x in (-0.5, 0.5) for z in (-0.5, 0.5))


# each sole's lowest corner on the floor at every key (the lean changes with the bounce, so its height does too)
for _ in range(4):
    for lg, foot in feet.items():
        ys = [fc for fc in fcurves_of(foot) if fc.data_path == "location" and fc.array_index == 1][0]
        for f in FOOTF:
            scene.frame_set(f)
            d = FLOOR - low(lg)
            for p in ys.keyframe_points:
                if int(round(p.co[0])) == f:
                    p.co[1] += d; p.handle_left[1] += d; p.handle_right[1] += d
        ys.update()

frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": TAG, "loop": True,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "tempest", TAG + ".json")
json.dump([clip], open(out, "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "animations", "hand", "tempest_stance_" + TAG + ".blend"))
print("KEYED IN BLENDER:", TAG, "->", out)
