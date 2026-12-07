"""Sets up a LIVE Blender scene for posing the Bruiser's uppercut by hand (attempt 20).
Run inside the open Blender (Text editor, or exec through the Blender connection):
  exec(open(r"<repo>/study/masterclass/tools/bruiser_up20_setup.py").read())
It builds the project's R6 rig (animations/hand/r6_rig.py), the animator's leg rig (per leg a Foot control and a Knee
control: the leg stands on its foot and aims its top at the knee), keys the Bruiser's game stance on frames 0 and 44,
and adds two cameras: GameCam (behind, where the game's camera sits) and SideCam. Everything after this is posed by
hand in Blender: bone rotations for the chest, head and arms, the Foot and Knee controls for the legs."""
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle"
for p in (os.path.join(ROOT, "animations", "hand"), os.path.join(ROOT, "study", "masterclass", "tools"),
          os.path.join(ROOT, "gold", "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
import importlib  # noqa: E402

import r6_rig  # noqa: E402
import hand_actions  # noqa: E402
import bruiser_up as U  # noqa: E402

for mod in (r6_rig, hand_actions, U):
    importlib.reload(mod)

MOVE, END, HIT = "BrzUp", 44, 11

scene = bpy.context.scene  # a fresh scene, cleared by hand (factory settings would switch off the Blender connection)
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
for item in list(bpy.data.objects):
    bpy.data.objects.remove(item)
for block in (bpy.data.armatures, bpy.data.meshes, bpy.data.cameras, bpy.data.actions, bpy.data.lights):
    for item in list(block):
        block.remove(item)
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = hand_actions.new_clip(rig, MOVE)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = False, "Action", 0, END, float(HIT)

# the stance on 0 and 44: chest, head and arms on the bones
w, _ = U.pose(U.STANCE_P)
J = U.joints(w)
memory = {}
for f in (0, END):
    for name in ("Torso", "Head", "Right Arm", "Left Arm"):
        memory = hand_actions.key_values(rig, bag, f, name, r6_rig.read_values(Matrix(J[name].tolist()), None), memory=memory)

# the leg rig
BASE = bpy.data.objects.new("RootSpace", None)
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
    foot.rotation_mode = "XYZ"
    m = w[lg]
    for f in (0, END):
        foot.location = Vector(U.pt(m, (0, -1, 0)).tolist())
        knee.location = Vector(U.pt(m, (0, 1, 0)).tolist())
        foot.rotation_euler = (0.0, 0.0, 0.0)
        for item, props in ((foot, ("location", "rotation_euler")), (knee, ("location",))):
            for prop in props:
                item.keyframe_insert(prop, frame=f)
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

# floor and cameras (Roblox root space -> Blender: (x, y, z) -> (-x, z, y), root 3 studs up)
floor = bpy.data.objects.new("Floor", bpy.data.meshes.new("Floor"))
floor.data.from_pydata([(-15, -30, 0), (15, -30, 0), (15, 30, 0), (-15, 30, 0)], [], [(0, 1, 2, 3)])
scene.collection.objects.link(floor)


def to_blender(p):
    return Vector((-p[0], p[2], p[1] + r6_rig.ROOT_HEIGHT))


def camera(name, eye, look, lens_deg):
    import math
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scene.collection.objects.link(cam)
    e, l_ = to_blender(eye), to_blender(look)
    cam.location = e
    cam.rotation_euler = (l_ - e).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(lens_deg)
    return cam


game = camera("GameCam", (2.2, 3.4, 9.5), (0.4, 0.2, -3), 60)   # the reel's back camera (gold/anim/reel.py)
side = camera("SideCam", (12.5, 1.2, -2.8), (0, -0.6, -2.9), 60)
scene.camera = game
scene.frame_set(0)
result = {"rig": rig.name, "keys": [0, END], "cameras": [game.name, side.name]}
