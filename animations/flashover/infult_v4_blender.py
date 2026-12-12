"""Flashover attacker InfUlt, plan v4 (design/kits/flashover_attacker_plan_v4_r6.md, from R6 references), keyed in Blender.

Run from the repo root:
  blender --background --python animations/flashover/infult_v3_blender.py

Route (plan section 2): every key pose comes from study_final.build() (the agreed, computed poses), as fk numbers per part
at that part's own key frames. Each is turned into its joint Transform, read as clip values (r6_rig.read_values) and keyed
on the bone's F-curves (hand_actions.key_values), Auto Clamped handles, one continuous curve per joint. No per-frame
streams: only the plan's key frames are keyed.

The legs are footprints: a sole empty per foot, keyed where each print starts and ends, at the steps' passing frames and
at the torso's key frames, carrying the study's leg (steps.leg: sole point and tilt); the leg bone copies it. Build 6's
Damped Track to the hip was dropped: it put every leg top on the hip and broke the knee rule (bake 1, 356 frames).

Writes:
  animations/flashover/out/infult_v4_bake.json   every frame of the evaluated rig (r6 clip json, for the checks and films)
  animations/flashover/infult_v4.blend
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras import anim_utils
from mathutils import Euler, Matrix, Vector

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "animations", "flashover")
sys.path[:0] = [HERE, os.path.join(ROOT, "animations", "hand")]
os.chdir(HERE)
import study_v4 as S  # noqa: E402
from lib import R, fk, CORN  # noqa: E402

os.chdir(ROOT)
import punch_clip as PC  # noqa: E402  (HIP points only)
import r6_rig  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

GO, APPEAR, HIT, BOOM, RELEASE, WIDE, CINE_END = 18, 41, 47, 101, 119, 143, 176
END = S.END
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
UPPER = ("Torso", "Head", "Right Arm", "Left Arm")


def pad(v):
    v = tuple(float(x) for x in v)
    return v + (0.0,) * (6 - len(v))


# ---------------------------------------------------------------- the agreed poses
K, PR, C0 = S.build()
TR = {p: [(f, pad(v)) for f, v in sorted(K[p].items())] for p in UPPER}
W = S.body(TR, PR, END, share=S.SHARE, lift_max=S.LIFT)       # the study's frames: the legs' source and the yardstick


def joint_transform(part, f):
    """the Motor6D Transform of `part` at its key frame f, from the study's fk numbers"""
    nums = {"Torso": pad(S.interp_torso(K["Torso"], f))}
    if part != "Torso":
        nums[part] = pad(K[part][f])
    w = fk.world(nums)
    parent, c0, c1 = R.JOINTS[part]
    base = w[parent] if parent else np.eye(4)
    return Matrix((np.linalg.inv(base @ c0) @ w[part] @ c1).tolist())


# ---------------------------------------------------------------- the scene, the rig, the clip
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
for name in ("Right Arm", "Left Arm"):
    rig.pose.bones[name].rotation_mode = "QUATERNION"
action, bag = new_clip(rig, "InfUlt")
action["ht_loop"], action["ht_priority"] = False, "Action4"
action["ht_start"], action["ht_end"], action["ht_strike_frame"] = 0, END, float(HIT)
action["ht_windup_end"], action["ht_hold_end"] = APPEAR, BOOM

memory, prev = {}, {}
for part in UPPER:
    for f, _ in TR[part]:
        vals = r6_rig.read_values(joint_transform(part, f), prev.get(part))
        prev[part] = vals[:3]
        memory = key_values(rig, bag, f, part, vals, memory=memory)


def study_values(part, f):
    """a part's Transform on frame f of the study (its curves between keys), as clip values"""
    w = W[f]
    parent, c0, c1 = R.JOINTS[part]
    return r6_rig.read_values(Matrix((np.linalg.inv(w[parent] @ c0) @ w[part] @ c1).tolist()), None)


def seed(part, f):
    """key_values' memory for `part`, set to the study's frame f, so the next key turns the short way"""
    rot = Euler([math.radians(v) for v in study_values(part, f)[:3]], "ZYX").to_matrix()
    pb = rig.pose.bones[part]
    return rot.to_quaternion() if pb.rotation_mode == "QUATERNION" else rot.to_euler(pb.rotation_mode)


# Bake 2 against the study: Blender's Auto Clamped curves ran 2-3.7 degrees from the study's curves on four fast frames
# (the head's snap at 11, the coil arm at 16, the off arm's fling at 102-104, where it touched the head by 0.001). Those
# frames are keyed with the study's own values, so the clip follows the agreed motion there.
EXTRA = {}  # v4: few keys, held poses; no extra keys needed
for part, fs in EXTRA.items():
    for f in fs:
        key_values(rig, bag, f, part, study_values(part, f), memory={part: seed(part, f - 1)})
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the foot rig (build 6/7)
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


def corners(m):
    return [m @ Vector(c) for c in CORN]


# The leg part copies its sole empty. The sole empty carries the study's whole leg: its sole point on the floor and the
# leg's tilt (steps.leg: the top over or ahead of the hip, never simply aimed at it; aiming at the hip broke the knee rule).
ctl = {}
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    sole = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    sole.rotation_mode = "QUATERNION"
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = sole
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Foot lock"
    c.target = joint
    ctl[lg] = sole


torso_keys = [f for f, _ in TR["Torso"]]
FOOT_KEYS = {}
for side, lg in ((1, "Right Leg"), (-1, "Left Leg")):
    keys = {0, END}
    prints = PR[side]
    for i, (a, b, *_rest) in enumerate(prints):
        keys |= {a, min(b, END)}
        keys |= {f for f in torso_keys if a <= f <= min(b, END)}          # the leg's tilt follows the chest
        if i + 1 < len(prints):                                          # a step: its passing frames
            n = prints[i + 1][0]
            keys |= {round(b + (n - b) * k) for k in (0.25, 0.5, 0.75)}
    FOOT_KEYS[lg] = sorted(k for k in keys if 0 <= k <= END)

for lg, sole in ctl.items():
    last = None
    for f in FOOT_KEYS[lg]:
        m = W[f][lg]
        s = m @ np.array([0, -1, 0, 1.0])
        q = Matrix(m[:3, :3].tolist()).to_quaternion()
        if last is not None and last.dot(q) < 0:
            q.negate()
        last = q
        sole.location = (float(s[0]), float(s[1]), float(s[2]))
        sole.rotation_quaternion = q
        sole.keyframe_insert("location", frame=f)
        sole.keyframe_insert("rotation_quaternion", frame=f)


def fcurves_of(obj):
    a = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(a.action, a.action_slot).fcurves


for sole in ctl.values():
    for fc in fcurves_of(sole):
        for p in fc.keyframe_points:
            p.interpolation = "BEZIER"
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.update()

# ---------------------------------------------------------------- bake the evaluated rig
frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": "InfUlt", "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"}
                                         for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
out = os.path.join(HERE, "out", "infult_v4_bake.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump([clip], open(out, "w"))
scene.frame_set(HIT)
tip = Matrix(r6_rig.part_matrices(rig)["Right Arm"]) @ Vector((0, -1, 0))
print("FIST AT HIT x %+.3f up %.3f ahead %.3f (study: %+.3f %.3f %.3f)" % (tip.x, tip.y + 3, -tip.z, C0[0], C0[1] + 3, -C0[2]))
print("KEYS:", {p: len(TR[p]) for p in UPPER}, {lg: len(v) for lg, v in FOOT_KEYS.items()})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "infult_v4.blend"))
print("KEYED IN BLENDER ->", out)
