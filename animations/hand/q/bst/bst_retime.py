"""Make a new Claw Drag master from frames of another: keep the keys in [A, B] of the source, move them by SHIFT
frames, drop the rest, set the scene's end and save as <Clip>.blend. Used so BstTClose ends on BstTDrag's slam and
BstTHeave starts on the drag's strain pose with the same keys, not retyped ones.

  blender -b animations/hand/q/bst/<Source>.blend --python-exit-code 1 --python animations/hand/q/bst/bst_retime.py -- <Clip> A B SHIFT END"""
import os
import sys

import bpy

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
import q_rig  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
clip, a, b, shift, end = sys.argv[sys.argv.index("--") + 1:]
a, b, shift, end = float(a), float(b), float(shift), int(end)
n = 0
for ob in bpy.data.objects:
    if not (ob.animation_data and ob.animation_data.action):
        continue
    for fc in q_rig.channelbag(ob).fcurves:
        pts = fc.keyframe_points
        for i in range(len(pts) - 1, -1, -1):
            if not (a - 0.01 <= pts[i].co.x <= b + 0.01):
                pts.remove(pts[i], fast=True)
        for p in pts:
            p.co.x += shift
            p.handle_left.x += shift
            p.handle_right.x += shift
            n += 1
        fc.update()
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, end
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, clip + ".blend"))
print("RETIMED %s keys %d" % (clip, n))
