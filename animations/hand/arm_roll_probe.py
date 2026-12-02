"""Which way each side of an arm faces in a pose: prints, for a clip's frames, where the arm block's own sides
(named at REST, the arm hanging: front, outer side, and its end) point in the world. A glove's back of the hand
must be put on the side that faces UP at a jab's extension, and its thumb on the side toward the body.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/arm_roll_probe.py
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402

CASES = (("jab_right.blend", "Right Arm", (1, 10)), ("box_hook.blend", "Right Arm", (10,)),
         ("jab_right.blend", "Left Arm", (1, 10)))
NAMES = {"front (-Y at rest)": Vector((0, -1, 0)), "character-right side (-X at rest)": Vector((-1, 0, 0)),
         "end (-Z at rest)": Vector((0, 0, -1))}


def say(v):
    parts = []
    for value, plus, minus in ((v.z, "up", "down"), (-v.y, "forward", "back"), (-v.x, "char-right", "char-left")):
        if abs(value) > 0.35:
            parts.append(f"{plus if value > 0 else minus} {abs(value):.2f}")
    return ", ".join(parts)


for blend, arm, frames in CASES:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, blend))
    scene = bpy.context.scene
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    rest = rig.data.bones[arm].matrix_local.to_3x3()
    for frame in frames:
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        now = (rig.matrix_world @ rig.pose.bones[arm].matrix).to_3x3()
        turn = now @ rest.inverted()
        print(f"ROLL {blend} {arm} f{frame}: " + " | ".join(f"{name} -> {say(turn @ v)}" for name, v in NAMES.items()))
