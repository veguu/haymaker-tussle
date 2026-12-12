"""Bakes the Jet Dash master (animations/hand/q/inft/InfT.blend) to the r6 clip format: every evaluated frame of the six
deform bones, in root space (the body never travels in the master). Reads only; sets no pose.

  blender -b animations/hand/q/inft/InfT.blend --python-exit-code 1 --python animations/hand/q/inft/inft_bake.py

Writes animations/hand/out/jet_dash.json (id "new", name "InfT"), the file animations/hand/blender_moves.py turns into
KitMoves/BlenderMoves.luau, and animations/hand/out/InfT_check.json (the same clip with id and name "InfT", for the
check tools, which pick clips by name or id)."""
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
json.dump([{"id": "new", "name": "InfT", "loop": False, "keys": keys}], open(os.path.join(out, "jet_dash.json"), "w"))
json.dump([{"id": "InfT", "name": "InfT", "loop": False, "keys": keys}], open(os.path.join(out, "InfT_check.json"), "w"))
print("BAKED InfT frames 0-%d" % END)
