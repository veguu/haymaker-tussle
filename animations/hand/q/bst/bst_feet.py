"""Put a carried (unplanted) R6 foot on the floor: the leg is a rigid 2-stud strut from its top, so with the body where it
is there is one spot behind (or under) the top where the sole touches the floor. This finds it and keys the Foot there
(sideways it keeps the foot's x), the way an animator drags the foot down until the sole meets the floor.

  blender -b animations/hand/q/bst/<Clip>.blend --python-exit-code 1 --python animations/hand/q/bst/bst_feet.py -- F:L|R[:lift] [...]

`lift` (studs) keeps the sole that far above the floor instead (a foot skimming, or a toe about to land)."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

M = r6_rig.M
MI = M.inverted()
rig = bpy.data.objects["Fighter"]
sc = bpy.context.scene
P = rig.pose.bones


def upd():
    bpy.context.view_layer.update()


for spec in sys.argv[sys.argv.index("--") + 1:]:
    parts = spec.split(":")
    f, s = int(parts[0]), parts[1]
    lift = float(parts[2]) if len(parts) > 2 else 0.0
    sc.frame_set(f)
    upd()
    top = MI @ (rig.matrix_world @ P["MCH-LegTop." + s].head)
    foot = MI @ (rig.matrix_world @ P["Foot." + s].head)
    h = top.y - lift - 0.05  # the sole's lowest edge sits a little below the sole centre on a slanted leg
    if h >= 2.0:
        print("FEET f%d %s: the top is %.2f high, the leg cannot reach the floor" % (f, s, top.y))
        continue
    r = math.sqrt(4.0 - h * h)
    dx = foot.x - top.x
    back = math.sqrt(max(0.0, r * r - dx * dx))
    want = Vector((foot.x, lift + 0.05, top.z + back))
    w = rig.matrix_world @ P["Foot." + s].matrix
    w.translation = M @ want
    P["Foot." + s].matrix = rig.matrix_world.inverted() @ w
    upd()
    q_rig.key_bone(rig, "Foot." + s, f)
    sole = q_rig.leg_report(rig, s)
    print("FEET f%d %s top (%.2f %.2f %.2f) foot -> (%.2f %.2f %.2f) sole_low %s" % (f, s, top.x, top.y, top.z, want.x, want.y, want.z, sole["sole_low"]))
q_rig.constant_switches(rig)
bpy.ops.wm.save_mainfile()
