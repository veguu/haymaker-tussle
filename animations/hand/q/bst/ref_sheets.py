"""Pose sheets of R6 reference clips from the studied toolbox set (study/toolbox_anims/anims.json.gz), to pick the
Claw Drag's reference (Claw Drag copy: also reads os_anims, old_anims and moon_anims; STEP env sets the frame step): each clip sampled every 3 frames, side view and behind view. Reads and renders only.

  blender -b --factory-startup --python animations/hand/q/inft/ref_sheets.py -- <out folder> <id> [<id> ...]"""
import gzip
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "gold", "tools"))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_clips as R  # noqa: E402
import r6_rig  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
STEP = int(os.environ.get("STEP", "3"))
OUT, IDS = os.path.abspath(A[0]), A[1:]
os.makedirs(OUT, exist_ok=True)
tool = json.load(gzip.open(os.path.join(REPO, "study", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
for extra in ("os_anims.json", "old_anims.json", "moon_anims.json"):  # the other studied banks (Shadow1-1 is in os_anims)
    more = json.load(open(os.path.join(REPO, "study", "toolbox_anims", extra), encoding="utf-8"))
    tool += list(more.values()) if isinstance(more, dict) else more

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig, body = r6_rig.build_rig()
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x = sc.render.resolution_y = 300
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
sc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 7.5
sc.camera = cam
M = r6_rig.M


def transforms(w):
    out = {}
    for part, (parent, c0, c1) in R.JOINTS.items():
        base = w[parent] if parent else np.eye(4)
        out[part] = np.linalg.inv(base @ c0) @ w[part] @ c1
    return out


for cid in IDS:
    c = R.Clip(next(x for x in tool if str(x.get("id")) == cid))
    n = int(round(c.length * 60))
    frames = list(range(0, n + 1, STEP))[:32]
    tiles = []
    for f in frames:
        w = {p: np.array(v, float) for p, v in c.pose(min(f / 60, c.length)).items()}
        tr = transforms(w)
        r6_rig.set_pose(rig, {k: r6_rig.read_values(Matrix(tr[k].tolist())) for k in r6_rig.BONES})
        bpy.context.view_layer.update()
        hip = rig.matrix_world @ rig.pose.bones["Torso"].matrix.translation
        for view, d in (("side", Vector((-1, 0, 0))), ("back", Vector((0, 1, 0)))):  # Blender: -x is the body's right, +y behind
            cam.location = hip + d * 20
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            p = os.path.join(OUT, "%s_%s_%03d.png" % (cid.replace(" ", "_"), view, f))
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            tiles.append(p)
    print("SHEET", cid, c.length, len(frames))
