"""Put a claw's blade tip on a spot: the animator dragging the arm until the claw touches where it should (the claws model
is not on the q_rig body, so q_edit's `aim`, which points the hand end, cannot place the tip). Turns the arm control about
its own pivot, the shortest way, until the tip (arm space 0, -2.9, -0.28: the claws worn at ArmEnd 1.9, plan 4.3) points at
the spot; the arm's length does not change, so a spot out of reach is reported as the miss that is left. Keys the arm.

  blender -b animations/hand/q/bst/<Clip>.blend --python-exit-code 1 --python animations/hand/q/bst/bst_claw.py -- F:L|R:x:y:z [...]

x, y, z are the scene's Roblox axes (x right, y up from the floor, z back; the root at x 0 z 0)."""
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

M = r6_rig.M
TIP = Vector((0, -2.9, -0.28))
SLIDE = 0.4
rig = bpy.data.objects["Fighter"]
sc = bpy.context.scene


def upd():
    bpy.context.view_layer.update()


def tip(name):
    return q_rig.part_world(rig, name) @ TIP


for spec in sys.argv[sys.argv.index("--") + 1:]:
    f, s, x, y, z = spec.split(":")
    name = {"L": "Left Arm", "R": "Right Arm"}[s]
    sc.frame_set(int(f))
    upd()
    pb = rig.pose.bones[name]
    want = M @ Vector((float(x), float(y), float(z)))
    slid = 0.0
    for _ in range(8):
        w = rig.matrix_world @ pb.matrix
        pivot = w.translation.copy()
        R = (tip(name) - pivot).rotation_difference(want - pivot).to_matrix().to_4x4()
        old = pb.rotation_euler.copy()
        pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ w)
        upd()
        pb.rotation_euler = pb.matrix_basis.to_euler(pb.rotation_mode, old)
        upd()
        # short of the spot: slide the arm out of the shoulder along its length (the plan allows up to 0.4, 4.2)
        w = rig.matrix_world @ pb.matrix
        d = (tip(name) - w.translation).normalized()
        short = (want - w.translation).length - (tip(name) - w.translation).length
        step = max(-slid, min(SLIDE - slid, short))
        if abs(step) > 1e-4:
            slid += step
            pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(d * step) @ w)
            upd()
            pb.rotation_euler = pb.matrix_basis.to_euler(pb.rotation_mode, old)
            upd()
    q_rig.key_bone(rig, name, int(f))
    t = M.inverted() @ tip(name)
    print("CLAW f%s %s tip (%.2f, %.2f, %.2f) miss %.2f slide %.2f" % (f, s, t.x, t.y, t.z, (tip(name) - want).length, slid))
q_rig.constant_switches(rig)
bpy.ops.wm.save_mainfile()
