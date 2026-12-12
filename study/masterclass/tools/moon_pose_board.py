"""Moonburst fourth version: a board of a study clip's poses, to pick the leap and crash frames by eye before keying.
Every Nth frame of one clip, the R6 rig posed from it, seen from the side (the clip's front toward the left), grey on a floor line.
  blender.exe -b --factory-startup --python tools/moon_pose_board.py -- <clip> <first> <last> <step> [<toolbox id>]
<clip> is a moon_src name (ink, stance, sprint, hurt, ...), "red" for the redcube download's body, or "tool" with a toolbox id.
Writes out/moon/board_<clip>.png (via tools/sheet tiles in out/moon/board/)."""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import moon_src as S  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
name, a, b, step = A[0], int(A[1]), int(A[2]), int(A[3])
if name == "red":
    bank = json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8"))
    S.CLIPS["red"] = S.R.Clip(next(x for x in bank if x["id"].startswith("redcube.rbxl|dafadsf|Chewy_Good")))
elif name == "tool":
    S.CLIPS["tool"] = S.R.Clip(next(x for x in S._tool if str(x.get("id")) == A[4]))
    name = "tool"
tag = A[4] if name == "tool" else name

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig, body = r6_rig.build_rig()
floor = bpy.data.meshes.new("Floor"); floor.from_pydata([(-40, -40, -.02), (40, -40, -.02), (40, 40, -.02), (-40, 40, -.02)], [], [(0, 1, 2, 3)])
sc.collection.objects.link(bpy.data.objects.new("Floor", floor))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 14
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 240, 300
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "RANDOM"
sc.world = bpy.data.worlds.new("W"); sc.world.color = (.8, .82, .86)
os.makedirs(os.path.join(HERE, "..", "out", "moon", "board"), exist_ok=True)
for f in range(a, b + 1, step):
    w = S.world(name, f)
    # the clip's own floor: it stands 3 over the floor at rest, so the root is put 3 up; the camera follows the chest sideways
    T = S.transforms(w)
    rig.matrix_world = Matrix.Translation(r6_rig.M @ Vector((0, 3, 0))) @ r6_rig.M @ r6_rig.M.inverted()
    for bn in r6_rig.BONES:
        pb = rig.pose.bones[bn]; m = Matrix(T[bn].tolist());
        pb.rotation_euler = m.to_3x3().normalized().to_euler("ZYX"); pb.location = m.translation
    bpy.context.view_layer.update()
    c = r6_rig.M @ Vector(w["Torso"][:3, 3] + [0, 3, 0])
    cam.location = (c.x + 30, c.y, max(c.z, 4.5)); cam.rotation_euler = (math.radians(90), 0, math.radians(90))
    sc.render.filepath = os.path.join(HERE, "..", "out", "moon", "board", "%s_%03d.png" % (tag, f))
    bpy.ops.render.render(write_still=True)
print("board", tag, a, b, step)
