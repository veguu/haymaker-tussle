"""Set a foot's plant switch to 0 (carried) on given frames of a Claw Drag master: an ending clip entered by a blend starts
with its feet in the air, which q_edit's `lift` cannot say on frame 0 (it makes that frame the foot's LAST planted one).

  blender -b animations/hand/q/bst/<Clip>.blend --python-exit-code 1 --python animations/hand/q/bst/bst_unplant.py -- F:L|R [...]"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402

rig = bpy.data.objects["Fighter"]
for spec in sys.argv[sys.argv.index("--") + 1:]:
    f, s = spec.split(":")
    pb = rig.pose.bones["Foot." + s]
    pb["plant"] = 0.0
    pb.keyframe_insert('["plant"]', frame=int(f))
    print("UNPLANT f%s %s" % (f, s))
q_rig.constant_switches(rig)
bpy.ops.wm.save_mainfile()
