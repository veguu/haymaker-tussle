"""Bakes a Trickster Roll master (animations/hand/q/trk/<Clip>.blend) to the r6 clip format: every evaluated frame of
the six deform bones, in root space (the body never travels in the master). Reads only; sets no pose.

  blender -b animations/hand/q/trk/TrkT.blend --python-exit-code 1 --python animations/hand/q/trk/trk_bake.py

The clip's name is the file's. Writes animations/hand/out/<Clip>.json (id "new", the form blender_moves.py reads) and
animations/hand/out/<Clip>_check.json (id and name the clip's, for the check tools)."""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402

PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
sc = bpy.context.scene
rig = bpy.data.objects["Fighter"]
END = sc.frame_end
keys = []
for f in range(END + 1):
    sc.frame_set(f)
    poses = {}
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        cf = [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
        poses[name] = {"cf": [round(v, 5) for v in cf], "style": "Linear", "dir": "In"}
    keys.append({"t": f / 60, "poses": poses})
out = os.path.join(REPO, "animations", "hand", "out")
os.makedirs(out, exist_ok=True)
NAME = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
json.dump([{"id": "new", "name": NAME, "loop": False, "keys": keys}], open(os.path.join(out, NAME + ".json"), "w"))
json.dump([{"id": NAME, "name": NAME, "loop": False, "keys": keys}], open(os.path.join(out, NAME + "_check.json"), "w"))
print("BAKED %s frames 0-%d" % (NAME, END))
