"""Renders the HardLand bake (animations/hand/out/hard_land.json) to judge it: a pose sheet (side and game camera, the
landing's beats) or a real-speed film (60 fps, the game camera beside a side camera).

  blender.exe -b --factory-startup --python animations/hand/hard_land_film.py -- <out folder> sheet|film|strip|slow|compare|riseStrip
   (strip: every frame 0-14; slow: the start at 4x slower; compare: the three R6 references' holds beside ours, set
   HT_MAIN to the main checkout when run in a worktree; riseStrip: every second frame of the rise 40-72)

The body stays in place (the skid the game adds is not shown, so the legs can be judged). The game camera is the
vault's (Blender Mastery 1: 12.1 behind, 4.7 up, 70 degrees vertical), turned a little to the side like a player's.
The ground is a grid of 4-stud squares. Nothing here moves the body's parts: they are the bake's."""
import json
import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path.insert(0, os.path.join(os.getcwd(), "gold", "tools"))
import r6_clips as R  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
OUT, MODE = A[0], A[1]
os.makedirs(OUT, exist_ok=True)
clip = R.Clip(next(c for c in json.load(open("animations/hand/out/hard_land.json")) if c["id"] == "HardLand"))
END = int(round(clip.length * 60))

s = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows, sh.show_object_outline = "STUDIO", "OBJECT", True, True, True
s.world = bpy.data.worlds.new("W")
sh.background_type, sh.background_color = "VIEWPORT", (0.62, 0.74, 0.86)
s.view_settings.view_transform = "Standard"
TO = np.eye(4)
TO[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]  # Roblox (x, y up, -z forward) -> Blender
COL = {"Torso": (.2, .23, .32), "Head": (.96, .8, .62), "Right Arm": (.9, .3, .22), "Left Arm": (.3, .55, .95),
       "Right Leg": (.62, .18, .16), "Left Leg": (.17, .33, .66)}


def box(sz, c):
    m = bpy.data.meshes.new("b")
    co = [(a * sz[0] / 2, b * sz[1] / 2, d * sz[2] / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    m.from_pydata(co, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new("b", m)
    o.color = (*c, 1)
    s.collection.objects.link(o)
    return o


def place(o, m):
    o.matrix_world = mathutils.Matrix((TO @ m).tolist())


parts = {p: box(R.SIZES[p], COL[p]) for p in R.SIZES}
F = np.eye(4)
F[1, 3] = -3.05
place(box((60, .1, 60), (.42, .5, .4)), F)
for i in range(-7, 8):
    F = np.eye(4)
    F[:3, 3] = (i * 4, -3.04, 0)
    place(box((.08, .11, 60), (.33, .4, .32)), F)
    F[:3, 3] = (0, -3.04, i * 4)
    place(box((60, .11, .08), (.33, .4, .32)), F)


def cam(name, fov):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    s.collection.objects.link(c)
    c.data.sensor_fit, c.data.angle = "VERTICAL", math.radians(fov)
    return c


def aim(c, eye, look):
    e = mathutils.Vector((TO @ np.array([*eye, 1]))[:3])
    t = mathutils.Vector((TO @ np.array([*look, 1]))[:3])
    c.location = e
    c.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()


def pose_at(f):
    for p, m in clip.pose(min(max(f, 0) / 60, clip.length)).items():
        place(parts[p], m)


GAME = ((3.0, 4.74, 11.7), (0, 0.6, 0))  # behind and a little to the right, as a player looks
SIDE = ((-10, 0.2, 0), (0, -0.9, 0))     # from the fighter's left (the front leg's side), level with the hips
RIGHT = ((10, 0.2, 0), (0, -0.9, 0))     # from the right (the reaching hand's side)
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 92
behind, side, right = cam("behind", 70 if MODE == "film" else 26), cam("side", 36), cam("right", 36)
aim(behind, *GAME)
aim(side, *SIDE)
aim(right, *RIGHT)
if MODE == "sheet":
    s.render.resolution_x, s.render.resolution_y = 400, 360
    for f in (0, 2, 5, 12, 40, 46, 52, 58, 64, 72):
        pose_at(f)
        for c, tag in ((side, "s"), (right, "r"), (behind, "b")):
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%02d.jpg" % (tag, f)))
            bpy.ops.render.render(write_still=True)
elif MODE == "compare":  # the R6 references' hold frames on the same boxes, floor and cameras, beside our hold
    import r6_clips  # noqa: E402  (same module as R)
    MAIN = os.environ.get("HT_MAIN", os.getcwd())  # the study files live in the main checkout, not in a worktree

    def ref(path, key, f):
        _, uniq = r6_clips.load(os.path.join(MAIN, path))
        c = next(c for c in uniq if key in c.id)
        return c.pose(f / 60)

    poses = [("ref1_toolbox_f22", ref("study/toolbox_anims/anims.json.gz", "107428963708793", 22)),
             ("ref2_redcube_f0", ref("study/masterclass/out/clips.json", "iamfishyhehe|120", 0)),
             ("ref3_ousmane_f22", ref("study/masterclass/out/clips.json", "OUSMANEJUMP", 22)),
             ("ours_f12", clip.pose(12 / 60))]
    s.render.resolution_x, s.render.resolution_y = 400, 360
    for tag, pose in poses:
        for p, m in pose.items():
            place(parts[p], m)
        for c, view in ((right, "r"), (side, "s"), (behind, "b")):
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%s.jpg" % (view, tag)))
            bpy.ops.render.render(write_still=True)
elif MODE == "riseStrip":  # the rise, every second frame 40-72 from the right: the back leg's swing forward
    s.render.resolution_x, s.render.resolution_y = 400, 360
    s.camera = right
    for f in range(40, 73, 2):
        pose_at(f)
        s.render.filepath = os.path.abspath(os.path.join(OUT, "t_%02d.jpg" % f))
        bpy.ops.render.render(write_still=True)
elif MODE == "strip":  # the start, every frame 0-14 from the right: how the legs follow the torso into the sink
    s.render.resolution_x, s.render.resolution_y = 400, 360
    s.camera = right
    for f in range(15):
        pose_at(f)
        s.render.filepath = os.path.abspath(os.path.join(OUT, "t_%02d.jpg" % f))
        bpy.ops.render.render(write_still=True)
elif MODE == "slow":  # the start at quarter frames (played at 60 fps = 4x slower), game camera beside the right side
    s.render.resolution_x, s.render.resolution_y = 480, 400
    for k in range(-8, 14 * 4 + 1):
        pose_at(k / 4)
        for c, tag in ((behind, "b"), (right, "s")):
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k + 8)))
            bpy.ops.render.render(write_still=True)
else:
    s.render.resolution_x, s.render.resolution_y = 480, 400
    for k, f in enumerate(range(-6, END + 24)):
        pose_at(f)
        for c, tag in ((behind, "b"), (right, "s")):  # the film shows the clearer side: the reaching hand's
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
            bpy.ops.render.render(write_still=True)
print("rendered", MODE, "->", OUT)
