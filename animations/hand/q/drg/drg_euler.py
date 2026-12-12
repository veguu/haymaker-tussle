"""Curve cleanup on a Wingbeat master (copied from inft_euler.py): the Euler discontinuity filter, made thorough. Every key of every rotating control
is rewritten as the Euler equivalent of its own rotation that is nearest the key before it (Blender's
graph.euler_filter only fixes jumps of whole turns on one channel; an arm aimed twice can land on the other Euler
solution, which spins it the long way between keys). Changes no pose on any key.

  blender -b animations/hand/q/drg/<Clip>.blend --python-exit-code 1 --python animations/hand/q/drg/drg_euler.py"""
import os
import sys

import bpy
from mathutils import Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402

rig = bpy.data.objects["Fighter"]
fcs = q_rig.channelbag(rig).fcurves
by_bone = {}
for fc in fcs:
    if fc.data_path.endswith("rotation_euler"):
        bone = fc.data_path.split('"')[1]
        by_bone.setdefault(bone, {})[fc.array_index] = fc
changed = 0
for bone, chans in by_bone.items():
    if len(chans) < 3:
        continue
    mode = rig.pose.bones[bone].rotation_mode
    frames = sorted({round(k.co[0]) for fc in chans.values() for k in fc.keyframe_points})
    prev = None
    for f in frames:
        vals = [chans[i].evaluate(f) for i in range(3)]
        e = Euler(vals, mode)
        if prev is not None:
            e = e.to_matrix().to_euler(mode, prev)
        for i in range(3):
            for k in chans[i].keyframe_points:
                if round(k.co[0]) == f and abs(k.co[1] - e[i]) > 1e-6:
                    d = e[i] - k.co[1]
                    k.co[1] += d
                    k.handle_left[1] += d
                    k.handle_right[1] += d
                    changed += 1
        prev = e
    for fc in chans.values():
        fc.update()
print("EULER keys rewritten:", changed)
bpy.ops.wm.save_mainfile()
