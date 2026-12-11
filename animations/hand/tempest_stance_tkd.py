"""The Tempest's stance (TmpStance): a taekwondo fighter bouncing lightly on the spot, keyed in BLENDER
(design/kits/tempest_stance_plan_v1.md, agreed by the owner 2026-12-07: "Yes, build it").

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_stance_tkd.py -- <tag>

Reference: real taekwondo sparring footage (Your House Fitness, 4q7VQQyyoKg, 0:27-0:31 at 10 fps): side-on, the knees soft,
on the balls of the feet, a dip about every half second with the weight rocking forward and back, the hands low.
K10 (rebuilt): K9 was thrown away. The owner: "i like the passive animation, but i think its a little too exaggerated and
bouncy. looks like some hyper kid"; the reviewer: its bounce was a torso height curve with a hard landing, sliding over legs
that never bent, the rear forearm in the chin and the head nodding at each low. So here each bounce is a body sinking into
its knees: at each low the hips go down AND forward over the feet, so both legs lean further (the R6 knee bend), rounded
over several frames; half K9's dip (0.09), a little slower (0.6 s a bounce); the head stays level; the hands ride low.
What is keyed, every value posed by eye against renders from behind, the side and the front (no formula places anything):
- THE BODY: the torso, head and arms at the keys below, on bezier curves, cycling over 72 frames (two bounces). The head
  and arms follow the torso two and three frames late.
- THE FEET: a control per foot on the old stance's own spots, toes straight ahead (settled rule 5), its height set every two
  frames so the sole's lowest corner touches the floor.
- THE LEGS: each stands on its foot and aims its top at a point the torso carries (HIPS, keyed in the torso part: x right,
  y up, -z front). The front (left) leg's point sits out at the torso's front-left corner, the rear's a little out the
  other side, so two feet 1.6 apart meet a torso turned side-on without a leg leaning sideways or a foot ahead of its knee.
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
# py + = moves back, pz + = moves up. Two bounces of 36 frames: 9 low with the weight forward (the hips sink and the knees
# go forward), 27 up, 45 low with the weight toward the rear foot (the hips sink toward it, the chest a touch upright), 63 up.
# Frame 0 falls on the way down into the first low.
TOP = (4, 0, -50, -0.2, -0.23, -0.13)
TORSO = {
    9: (5.5, 0, -50.5, -0.2, -0.31, -0.22),
    27: TOP,
    45: (3.5, 0, -49.5, -0.22, -0.28, -0.22),
    63: TOP,
}
# Head: rz + = turns to its left (back against the chest's turn, so the eyes are on the target), rx + = chin down. It
# takes back the chest's lean, so the eyes stay level through the bounce.
HEAD_LAG = 2
HEAD = {9: (3.5, 0, 45.5, 0, 0, 0), 27: (5, 0, 45, 0, 0, 0), 45: (5.5, 0, 44.5, 0, 0, 0), 63: (5, 0, 45, 0, 0, 0)}
# Arms: rz swings the arm forward (- for the left, + for the right); ry turns a raised arm across (+ in for the right arm,
# toward the target for the left). Positions: right px + = forward, left px + = back; py + = up; pz + = out to the side.
# The lead (left) hand hangs loose and low toward the target, the rear (right) rides by the jaw, clear of it; each settles
# a little at the bottom of a bounce.
ARM_LAG = 3
LA = (0, 40, -60, 0, -0.1, -0.15)
RA = (0, 75, 135, 0.6, -0.6, -0.92)


def dip(v, d_rz, d_py):
    return (v[0], v[1], v[2] + d_rz, v[3], v[4] + d_py, v[5])


LEFT_ARM = {9: dip(LA, 3, -0.03), 27: LA, 45: dip(LA, 3, -0.03), 63: LA}
RIGHT_ARM = {9: dip(RA, -3, -0.03), 27: RA, 45: dip(RA, -3, -0.03), 63: RA}
# where each leg's top is aimed, in the torso part
HIPS = {"Left Leg": (-0.9, -1.0, 0.0), "Right Leg": (0.55, -1.0, 0.0)}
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
