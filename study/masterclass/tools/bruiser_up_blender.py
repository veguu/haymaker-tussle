"""Keys the Bruiser's uppercut (tools/bruiser_up.py, attempt 19: key poses placed by eye) in BLENDER and samples it for the checks and the game.
  blender -b --factory-startup --python-exit-code 1 --python study/masterclass/tools/bruiser_up_blender.py -- BrzUp   (repo root)
The chest, head and arms are keyed on the project's R6 rig (animations/hand/r6_rig.py: a bone's local pose IS the Motor6D
Transform) at the key poses, one bezier F-curve per channel: Auto handles on the frames the motion runs through (the drive, the hit,
the follow-through's breakdown), Auto Clamped elsewhere.
THE LEGS are rigged like an animator's IK leg (the same rig as animations/hand/tempest_round_blender.py): per leg a FOOT control
(an empty at the sole's centre, planted, keyed only where the heel rises or comes down) and a KNEE control (an empty where the
leg's top goes, keyed at the key poses, in the root's space like the feet). The leg stands on its foot (Copy Transforms) and aims
its top at the knee (Damped Track), and the leg bone follows it. Nothing is solved per frame: between keys the rig does it.
Writes animations/hand/bruiser_<move>.blend (open it to see the curves, the controls and the constraints) and
study/masterclass/out/bruiser/<move>_bake.json (every frame of the evaluated rig, r6 clip format)."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand"), os.path.join(ROOT, "study", "masterclass", "tools")]
import r6_rig  # noqa: E402
from hand_actions import new_clip, key_values  # noqa: E402
import bruiser_up as U  # noqa: E402

move = sys.argv[sys.argv.index("--") + 1]
spec = U.MOVES[move]
end, strike = spec["end"], spec["strike"]
THROUGH = {"BrzUp": {4, 9, 10, 11, 12, 18, 22}}[move]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, end
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, move)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = False, "Action", 0, end, float(strike)

POSES = {f: U.pose(p)[0] for f, p in sorted(spec["keys"].items())}
memory = {}
for f, w in POSES.items():
    J = U.joints(w)
    for name in ("Torso", "Head", "Right Arm", "Left Arm"):
        memory = key_values(rig, bag, f, name, r6_rig.read_values(Matrix(J[name].tolist()), None), memory=memory)
for fc in bag.fcurves:
    for k in fc.keyframe_points:
        k.handle_left_type = k.handle_right_type = "AUTO" if int(round(k.co[0])) in THROUGH else "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the leg rig
BASE = bpy.data.objects.new("RootSpace", None)  # Roblox root space: the rig's place, axes turned by r6_rig.M
scene.collection.objects.link(BASE)
BASE.matrix_world = rig.matrix_world @ r6_rig.M


def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.empty_display_size, e.empty_display_type = size, shape
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = local
    return e


JF = r6_rig.joint_frames()
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    foot = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    knee = empty("Knee." + side, BASE, Matrix.Identity(4), 0.25, "SPHERE")
    for f, w in POSES.items():
        m = w[lg]
        foot.location = Vector(U.pt(m, (0, -1, 0)).tolist())
        knee.location = Vector(U.pt(m, (0, 1, 0)).tolist())
        # the foot's turn on its ball (heel out): the leg block's heading about the root's up axis, keyed on the foot control
        foot.rotation_mode = "XYZ"
        foot.rotation_euler = (0.0, math.atan2(-m[2][0], m[0][0]), 0.0)
        foot.keyframe_insert("location", frame=f)
        foot.keyframe_insert("rotation_euler", frame=f)
        knee.keyframe_insert("location", frame=f)
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = foot
    c = legctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = knee, "TRACK_Y"
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Leg rig"
    c.target = joint


def fcurves_of(obj):
    from bpy_extras import anim_utils
    ad = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


for name in ("Foot.L", "Foot.R", "Knee.L", "Knee.R"):
    for fc in fcurves_of(bpy.data.objects[name]):
        for k in fc.keyframe_points:
            k.handle_left_type = k.handle_right_type = "AUTO" if int(round(k.co[0])) in THROUGH else "AUTO_CLAMPED"
        fc.update()

# ---------------------------------------------------------------- bake the evaluated rig
frames = []
for f in range(end + 1):
    scene.frame_set(f)
    row = []
    for name in U.PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": move, "name": move, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(U.PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "bruiser", move + "_bake.json")
json.dump([clip], open(out, "w"))
scene.frame_set(strike)
blend = os.path.join(ROOT, "animations", "hand", "bruiser_" + move + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", move, len(POSES), "key poses,", end + 1, "frames ->", out)
