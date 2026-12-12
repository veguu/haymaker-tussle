"""Flashover target InfUltHit, plan v1 (design/kits/flashover_target_plan_v1.md), keyed in Blender.

  blender --background --python animations/flashover/infulthit_blender.py      (from the repo root)

Every part keyed from study_target.K (fk joint turns) at its own key frames, Auto Clamped curves. No foot rig: the torso is
still from 0 to 119, so the legs hanging from it stand planted; after 119 the body flies.
Writes animations/flashover/out/infulthit_bake.json (r6 clip json, every frame) and animations/flashover/infulthit.blend.
"""

import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "animations", "flashover")
sys.path[:0] = [HERE, os.path.join(ROOT, "animations", "hand")]
os.chdir(HERE)
import study_target as S  # noqa: E402
from lib import R, fk  # noqa: E402

os.chdir(ROOT)
import r6_rig  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
END = S.END


def pad(v):
    v = tuple(float(x) for x in v)
    return v + (0.0,) * (6 - len(v))


def joint_transform(part, f):
    nums = S.pose_at(f)
    w = fk.world({p: pad(v) if p == "Torso" else v for p, v in nums.items()})
    parent, c0, c1 = R.JOINTS[part]
    base = w[parent] if parent else np.eye(4)
    return Matrix((np.linalg.inv(base @ c0) @ w[part] @ c1).tolist())


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
for name in ("Right Arm", "Left Arm", "Right Leg", "Left Leg"):
    rig.pose.bones[name].rotation_mode = "QUATERNION"
action, bag = new_clip(rig, "InfUltHit")
action["ht_loop"], action["ht_priority"] = False, "Action4"
action["ht_start"], action["ht_end"], action["ht_strike_frame"] = 0, END, float(S.HIT)

memory, prev = {}, {}
for part in PARTS:
    for f in sorted(S.K[part]):
        vals = r6_rig.read_values(joint_transform(part, f), prev.get(part))
        prev[part] = vals[:3]
        memory = key_values(rig, bag, f, part, vals, memory=memory)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.update()

frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": "InfUltHit", "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"}
                                         for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
out = os.path.join(HERE, "out", "infulthit_bake.json")
json.dump([clip], open(out, "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "infulthit.blend"))
print("KEYED IN BLENDER ->", out, {p: len(S.K[p]) for p in PARTS})
