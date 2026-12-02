"""How near a held weapon comes to its fighter's own head, every frame of every clip of that kit (a check, nothing
is exported). Prints, per clip, the lowest clearance in studs (negative = inside the head block) and the frame.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/weapon_clear.py -- sam|axe
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402

WHICH = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "sam"
TURN = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()
# The weapon's solid part in its own model studs (x across, y toward/away from the edge, z up from the bottom).
if WHICH == "sam":
    SHEETS, GRIP = ("sam_guard", "samcut1", "samcut2", "samcut3", "samcut4", "samrise", "samcharged", "samslam",
                    "samslash", "samparry", "samblock"), 0.76
    POINTS = [Vector((0, 0, z / 20)) for z in range(34, 99)]  # the blade, above the guard
else:
    SHEETS, GRIP = ("axe_guard", "axecut1", "axecut2", "axecut3", "axecut4", "axechop", "axeblock"), 1.7
    POINTS = [Vector((0, 0, z / 10)) for z in range(24, 60)]  # the haft above the hand
    # the head: both crescents, 3.52 wide and 2.37 high about z = 4.8 (design/kits/weapons.py axe_blade)
    POINTS += [Vector((0, y / 5, 4.8 + z / 5)) for y in range(-9, 10) for z in range(-6, 6)
               if abs(y / 5) <= 1.76 and (abs(y / 5) - 0.5) ** 2 / 1.26 ** 2 + (z / 5) ** 2 / 1.5 ** 2 <= 1.0]


def box(body, name):
    group = body.vertex_groups[name].index
    points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    return (low + high) / 2, (high - low) / 2


for sheet in SHEETS:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, sheet + ".blend"))
    scene = bpy.context.scene
    rig, body = bpy.data.objects[r6_rig.RIG_NAME], bpy.data.objects[r6_rig.BODY_NAME]
    action = rig.animation_data.action
    slot = rig.animation_data.action_slot
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    head_centre, head_half = box(body, "Head")
    arm_centre, arm_half = box(body, "Right Arm")
    hand = Vector((arm_centre.x, arm_centre.y, arm_centre.z - arm_half.z + 0.3))
    rest = {name: rig.data.bones[name].matrix_local.inverted() for name in ("Head", "Right Arm")}
    held = Matrix.Translation(hand) @ TURN @ Matrix.Translation((0, 0, -GRIP))
    solid = [held @ point for point in POINTS]
    rig.animation_data.action = action
    rig.animation_data.action_slot = slot
    worst = (9.0, 0)
    for frame in range(int(action["ht_start"]), int(action["ht_end"]) + 1):
        scene.frame_set(frame)
        world = rig.matrix_world  # the rest boxes are in the world; the bones' matrices are in the rig's own space
        arm = world @ rig.pose.bones["Right Arm"].matrix @ rest["Right Arm"] @ world.inverted()
        head = (world @ rig.pose.bones["Head"].matrix @ rest["Head"] @ world.inverted()).inverted()
        for point in solid:
            local = head @ (arm @ point) - head_centre
            gap = max(abs(local[i]) - head_half[i] for i in range(3))
            if gap < worst[0]:
                worst = (gap, frame)
    print(f"CLEAR {sheet}: lowest {worst[0]:.2f} studs at frame {worst[1]}")
