"""Keys one Bruiser move in BLENDER (owner 2026-12-06, universal: Eclipse is dropped, every animation is made in Blender).
  blender -b --factory-startup --python study/masterclass/tools/bruiser_blender.py -- <move>     (from the repo root)
The poses are tools/bruiser_pose.py's (posed from principles learned from the references). Here they become keys on the
project's R6 rig (animations/hand/r6_rig.py: a bone's local pose IS the Motor6D Transform), one bezier F-curve per channel through
all of them, so the motion is continuous through the keys (what Eclipse's per-segment easing could not give at the hit).
The feet are locked by constraints: each leg bone's -Y axis (the leg hangs down it) is Damped-Tracked to a target pinned where
the stance puts that foot, so the planted feet stay put while the hips turn and sink.
Writes animations/hand/bruiser_<move>.blend (the animator's file: open it to see the curves, motion paths and the constraints)
and study/masterclass/out/bruiser/<move>_bake.json (every frame of the EVALUATED rig, r6 clip format) for the checks and the game."""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand"), os.path.join(ROOT, "study", "masterclass", "tools")]
import r6_rig  # noqa: E402
from hand_actions import new_clip, key_values  # noqa: E402
import bruiser_pose as BP  # noqa: E402

move = sys.argv[sys.argv.index("--") + 1]
make, _speed = BP.MOVES[move]
keys = make()
end = keys[-1][0]
STRIKE = {"BrzUp": 11}[move]
# keys where the motion runs THROUGH without settling (the drive, the hit, the follow-through's breakdown): plain Auto handles,
# so no channel is flattened there; everywhere else Auto Clamped (no overshoot past a pose)
THROUGH = {"BrzUp": {10, 11, 12}}[move]
if "--through" in sys.argv: THROUGH = {int(x) for x in sys.argv[sys.argv.index("--through") + 1].split(",") if x}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, end
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, move)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = False, "Action", 0, end, float(STRIKE)

memory = {}
for f, w in keys:
    J = BP.joints(w)
    for name in r6_rig.BONES:
        values = r6_rig.read_values(Matrix(J[name].tolist()), None)
        memory = key_values(rig, bag, f, name, values, memory=memory)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        t = "AUTO" if int(round(p.co[0])) in THROUGH else "AUTO_CLAMPED"
        p.handle_left_type = p.handle_right_type = t
    fc.update()

# THE FEET: planted on the stance's spots, the legs solved from them on every frame, as a foot lock does (this is the rig's
# job, like IK: nothing here is posed). The house rule (gold/anim/knees.py, the owner's "knee in front, foot behind"): the top
# of an R6 leg is the knee, slid forward of the hip by E.ahead's measured table, so the sole always trails it. The back foot
# turns with the hips by 0.45 of the turn, as the old foot lock did.
import math  # noqa: E402
import numpy as np  # noqa: E402
X, Y = (-1.6, -1.0, -0.6, 0, 0.5, 0.9, 1.4), (0, 0, 0.2, 0.12, 0.39, 0.82, 1.1)
def knee_ahead(d): return float(np.interp(d, X, Y))
for fc in [fc for fc in bag.fcurves if "Leg" in fc.data_path]: bag.fcurves.remove(fc)
legs = {}
for f in range(end + 1):
    scene.frame_set(f)
    parts = r6_rig.part_matrices(rig)
    torso = np.array(parts["Torso"])
    yaw = math.degrees(math.atan2(torso[0, 2], torso[2, 2]))
    h = math.radians(BP.FOOT_HEADING + 0.45 * (yaw - BP.FOOT_HEADING))
    fwd = np.array([-math.sin(h), 0, -math.cos(h)])
    w = {"Torso": torso}
    for side, part in ((1, "Right Leg"), (-1, "Left Leg")):
        hip = (torso @ [side * 0.5, -1, 0, 1])[:3]
        foot = BP.FEET[part]
        d = float((foot - hip) @ fwd)
        top = hip + fwd * max(knee_ahead(d), d + 0.04)  # the knee: at the hip, slid forward so the sole trails it
        up = top - foot; up /= np.linalg.norm(up)
        z = -(fwd - up * (fwd @ up)); z /= np.linalg.norm(z); x = np.cross(up, z)
        m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = top - up
        w[part] = m
    J = BP.joints({**{p: torso for p in BP.PARTS}, **w})
    for part in ("Right Leg", "Left Leg"):
        memory = key_values(rig, bag, f, part, r6_rig.read_values(Matrix(J[part].tolist()), None), memory=memory)

# sample the evaluated rig (constraints included) on every frame
frames = []
for f in range(end + 1):
    scene.frame_set(f)
    row = []
    for name in BP.PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 4) for v in row])
clip = {"id": move, "name": move, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(BP.PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "bruiser", move + "_bake.json")
json.dump([clip], open(out, "w"))
scene.frame_set(STRIKE)
blend = os.path.join(ROOT, "animations", "hand", "bruiser_" + move + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", move, len(keys), "keys,", end + 1, "frames ->", out, "and", blend)
