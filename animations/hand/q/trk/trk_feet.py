"""Trickster Roll: keep every foot facing the stance's way after the roll (frames FROM on), so no leg twists about its
own length (easing over the BLEND frames before FROM). The R6 source steps (the backroll's landing, the walk used for the steps back to the stance) turn the feet
up to 150 degrees about the vertical; on the method's rig a foot's heading turns its whole leg, which read as a leg
spinning 60-155 degrees in one frame. Each Foot / PIN-Foot key from FROM keeps its tilt (where the sole's up axis
points) and takes the heading of the same control at frame 0.

  blender -b animations/hand/q/trk/<Clip>.blend --python-exit-code 1 --python animations/hand/q/trk/trk_feet.py -- [FROM [BLEND]]"""
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FROM = int(A[0]) if A else 17
BLEND = int(A[1]) if len(A) > 1 else 4  # frames before FROM eased toward the stance heading

rig = bpy.data.objects["Fighter"]
fcs = q_rig.channelbag(rig).fcurves
UP = Vector((0, 1, 0))
changed = 0
for name in ("Foot.L", "Foot.R", "PIN-Foot.L", "PIN-Foot.R"):
    pb = rig.pose.bones[name]
    mode = pb.rotation_mode
    chans = {fc.array_index: fc for fc in fcs if fc.data_path == f'pose.bones["{name}"].rotation_euler'}
    if len(chans) < 3:
        continue
    R0 = Euler([chans[i].evaluate(0) for i in range(3)], mode).to_matrix()
    up0 = R0 @ UP
    frames = sorted({round(k.co[0]) for fc in chans.values() for k in fc.keyframe_points if k.co[0] >= FROM - BLEND})
    prev = None
    for f in frames:
        e = Euler([chans[i].evaluate(f) for i in range(3)], mode)
        u = e.to_matrix() @ UP
        R = up0.rotation_difference(u).to_matrix() @ R0
        if f < FROM:
            w = (f - (FROM - BLEND - 1)) / (BLEND + 1)
            R = e.to_quaternion().slerp(R.to_quaternion(), w).to_matrix()
        ne = R.to_euler(mode, prev if prev is not None else e)
        for i in range(3):
            for k in chans[i].keyframe_points:
                if round(k.co[0]) == f:
                    d = ne[i] - k.co[1]
                    k.co[1] += d
                    k.handle_left[1] += d
                    k.handle_right[1] += d
                    changed += 1
        prev = ne
    for fc in chans.values():
        fc.update()
print("FEET keys turned to the stance heading:", changed)
bpy.ops.wm.save_mainfile()
