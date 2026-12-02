"""Render a Roblox KeyframeSequence's keyframes on the R6 rig (the owner's CrossPunch_R6_Keyframes).
blender -b --python map_keyframes.py -- <keys.json> <name>"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
keys = json.load(open(args[0]))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "r6_rig.blend"))
scene = bpy.context.scene
rig = bpy.data.objects[r6_rig.RIG_NAME]
action, bag = new_clip(rig, "MapClip")
frames, labels, memory = [], [], {}
for k in keys:
    f = int(round(k["t"] * 60)) + 1
    for bone in r6_rig.BONES:
        v = k["pose"].get(bone, [0, 0, 0, 0, 0, 0])
        key_values(rig, bag, f, bone, tuple(v), "CONSTANT", memory)
    frames.append(f)
    labels.append(f'{k["name"]} {k["t"]:.2f}s')
cams = shots.setup(scene)
print("SHEET", shots.contact_sheet(scene, cams, frames, labels, os.path.join(HERE, "out"), args[1],
                                   views=("game", "side", "front")))
