"""Emote masters (design/emotes.md): a fresh q_rig file per emote, the body standing as R6 stands at rest (hips at 2.0,
legs straight down, arms hanging), both feet planted on the floor, a floor and a front three-quarter camera (an emote is
seen by the others, from the front). Modelled on animations/hand/q/drg/drg_setup.py.

  blender -b --factory-startup --python-exit-code 1 --python animations/hand/q/emote/emote_setup.py -- <Clip> <END>

Saves animations/hand/q/emote/<Clip>.blend. Poses are then set with animations/hand/q_edit.py (emote/qe.sh)."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

M = r6_rig.M
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CLIP = A[0] if A else "EmoteWave"
END = int(A[1]) if len(A) > 1 else 120

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 0, END
sc.frame_set(0)

# no R6 crouch in an emote: the leg tops may only slide a little; arms may slide forward to clear the torso
F, FB = q_rig.build("Fighter", knee_up=0.15, arm_slide=(-0.7, 0.7), arm_side=0.9, arm_in=0.6)
for s in "LR":
    q_rig.land(F, s, 0, floor=0.0)
for n in q_rig.CONTROLS:
    q_rig.key_bone(F, n, 0)
q_rig.constant_switches(F)
for s in "LR":
    print(" ", s, q_rig.leg_report(F, s))

# floor: 4-stud tiles around the body
verts, faces, mats = [], [], []
for i in range(-4, 4):
    for j in range(-4, 4):
        x0, y0 = i * 4, j * 4
        n = len(verts)
        verts += [(x0, y0, 0), (x0 + 4, y0, 0), (x0 + 4, y0 + 4, 0), (x0, y0 + 4, 0)]
        faces.append((n, n + 1, n + 2, n + 3))
        mats.append((i + j) % 2)
mesh = bpy.data.meshes.new("Floor")
mesh.from_pydata(verts, [], faces)
for k, col in enumerate(((0.30, 0.31, 0.33, 1), (0.36, 0.37, 0.39, 1))):
    m = bpy.data.materials.new("Floor%d" % k)
    m.diffuse_color = col
    mesh.materials.append(m)
for poly, k in zip(mesh.polygons, mats):
    poly.material_index = k
sc.collection.objects.link(bpy.data.objects.new("Floor", mesh))

# GameCam: in front of the body and a little to its right, at head height, looking at the chest (Roblox root space:
# the body faces -z, so in front is -z)
SENSOR = 24.0
cam = bpy.data.objects.new("GameCam", bpy.data.cameras.new("GameCam"))
sc.collection.objects.link(cam)
aim = bpy.data.objects.new("GameAim", None)
sc.collection.objects.link(aim)
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = SENSOR
cam.data.clip_start = 0.1
tt = cam.constraints.new("TRACK_TO")
tt.target, tt.track_axis, tt.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
cam.location = M @ Vector((5.0, 4.2, -11.0))
aim.location = M @ Vector((0, 2.6, 0))
cam.data.lens = (SENSOR / 2) / math.tan(math.radians(40) / 2)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 540, 540

sc.frame_set(0)
os.makedirs(os.path.join(HERE, "versions"), exist_ok=True)
path = os.path.join(HERE, CLIP + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
print("saved", path)
