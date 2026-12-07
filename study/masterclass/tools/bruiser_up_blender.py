"""Keys the Bruiser's uppercut rebuild (tools/bruiser_up.py) in BLENDER (owner 2026-12-06: Eclipse dropped, all animation in
Blender) and samples it for the checks and the game.
  blender -b --factory-startup --python-exit-code 1 --python study/masterclass/tools/bruiser_up_blender.py -- BrzUp   (repo root)
The chest, head and arms are keyed on the project's R6 rig (animations/hand/r6_rig.py: a bone's local pose IS the Motor6D
Transform) at the key poses only, one bezier F-curve per channel through them: Auto handles on the frames the motion runs
through (the drive, the hit, the follow-through's breakdown), Auto Clamped elsewhere. The LEGS are the foot lock, not posed:
on every frame each rigid leg is solved from wherever the curves put the chest, its sole on the stance's own spot and height,
its top sliding in the hip (bruiser_up.leg_for), so no foot can sink, float or slide on any frame.
Writes animations/hand/bruiser_<move>.blend and study/masterclass/out/bruiser/<move>_bake.json (every frame, r6 clip format)."""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand"), os.path.join(ROOT, "study", "masterclass", "tools")]
import r6_rig  # noqa: E402
from hand_actions import new_clip, key_values  # noqa: E402
import bruiser_up as U  # noqa: E402

move = sys.argv[sys.argv.index("--") + 1]
spec = U.MOVES[move]
end, strike = spec["end"], spec["strike"]
THROUGH = {"BrzUp": {9, 10, 11, 12}}[move]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, end
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, move)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = False, "Action", 0, end, float(strike)

memory = {}
UPPER = ("Torso", "Head", "Right Arm", "Left Arm")
for f, p in sorted(spec["keys"].items()):
    w, _ = U.pose(p)
    J = U.joints(w)
    for name in UPPER:
        memory = key_values(rig, bag, f, name, r6_rig.read_values(Matrix(J[name].tolist()), None), memory=memory)
for fc in bag.fcurves:
    for k in fc.keyframe_points:
        k.handle_left_type = k.handle_right_type = "AUTO" if int(round(k.co[0])) in THROUGH else "AUTO_CLAMPED"
    fc.update()

# the foot lock: every frame, from the evaluated chest
for f in range(end + 1):
    scene.frame_set(f)
    torso = np.array(r6_rig.part_matrices(rig)["Torso"])
    w = {p: torso for p in U.PARTS}
    for leg in ("Right Leg", "Left Leg"):
        w[leg], _ = U.leg_for(torso, leg)
    J = U.joints(w)
    for leg in ("Right Leg", "Left Leg"):
        memory = key_values(rig, bag, f, leg, r6_rig.read_values(Matrix(J[leg].tolist()), None), memory=memory)

frames = []
for f in range(end + 1):
    scene.frame_set(f)
    row = []
    for name in U.PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 4) for v in row])
clip = {"id": move, "name": move, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(U.PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "bruiser", move + "_bake.json")
json.dump([clip], open(out, "w"))
scene.frame_set(strike)
blend = os.path.join(ROOT, "animations", "hand", "bruiser_" + move + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", move, len(spec["keys"]), "key poses,", end + 1, "frames ->", out)
