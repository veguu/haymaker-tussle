"""Bakes a Claw Drag master (animations/hand/q/bst/<Clip>.blend) to the r6 clip format: every evaluated frame of the six
deform bones, in root space (the body never travels in the master). Reads only; sets no pose.

  blender -b animations/hand/q/bst/<Clip>.blend --python-exit-code 1 --python animations/hand/q/bst/bst_bake.py

Writes animations/hand/out/<Clip>.json (id "new", name <Clip>; what animations/hand/blender_moves.py reads) and
animations/hand/out/<Clip>_check.json (id and name <Clip>, for gold/anim/smooth.py and knees.py)."""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402

CLIP = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
sc = bpy.context.scene
rig = bpy.data.objects["Fighter"]
keys = []
for f in range(sc.frame_end + 1):
    sc.frame_set(f)
    poses = {}
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        cf = [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
        poses[name] = {"cf": [round(v, 5) for v in cf], "style": "Linear", "dir": "In"}
    keys.append({"t": f / 60, "poses": poses})
out = os.path.join(REPO, "animations", "hand", "out")
os.makedirs(out, exist_ok=True)
json.dump([{"id": "new", "name": CLIP, "loop": False, "keys": keys}], open(os.path.join(out, CLIP + ".json"), "w"))
json.dump([{"id": CLIP, "name": CLIP, "loop": False, "keys": keys}], open(os.path.join(out, CLIP + "_check.json"), "w"))
print("BAKED %s frames 0-%d" % (CLIP, sc.frame_end))
