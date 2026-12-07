"""Renders the Jet Dash bake (animations/hand/out/jet_dash.json) to judge it: a pose sheet, or a real-speed film with the
body carried along the run's shape (startup 5 frames, 50 rising to 140 studs/s over 25.2 frames, 3 more at 140, then
the run at the measured 80). The camera is the game's (vault: Blender Mastery 1: 12.1 behind, 4.7 up, 70 degrees
vertical) following the body, and a side camera beside it.

  blender.exe -b --factory-startup --python animations/hand/jet_dash_film.py -- <out folder> sheet|film

The ground is a grid of 4-stud squares, so the speed reads. Nothing here moves the body's parts: they are the bake's."""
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
clip = R.Clip(next(c for c in json.load(open("animations/hand/out/jet_dash.json")) if c["id"] == "new"))
END = int(round(clip.length * 60))

s = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows, sh.show_object_outline = "STUDIO", "OBJECT", True, True, True
s.world = bpy.data.worlds.new("W")
sh.background_type, sh.background_color = "VIEWPORT", (0.42, 0.55, 0.70)
s.view_settings.view_transform = "Standard"
TO = np.eye(4)
TO[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]  # Roblox (x, y up, -z forward) -> Blender (x, -z.., z up)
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
F[1, 3], F[2, 3] = -3.05, -40
place(box((60, .1, 160), (.34, .38, .42)), F)
for i in range(-7, 8):
    F = np.eye(4)
    F[:3, 3] = (i * 4, -3.04, -40)
    place(box((.12, .11, 160), (.28, .32, .36)), F)
for i in range(-10, 31):
    F = np.eye(4)
    F[:3, 3] = (0, -3.04, -i * 4)
    place(box((60, .11, .12), (.28, .32, .36)), F)


def cam(name, eye, look, fov):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    s.collection.objects.link(c)
    c.data.sensor_fit, c.data.angle = "VERTICAL", math.radians(fov)
    return c


def aim(c, eye, look):
    e = mathutils.Vector((TO @ np.array([*eye, 1]))[:3])
    t = mathutils.Vector((TO @ np.array([*look, 1]))[:3])
    c.location = e
    c.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()


def travelled(f):
    """Studs along the run at frame f (60 a second): the run's shape, as the game measured it."""
    t = (f - 5) / 60
    if t <= 0:
        return 0.0
    if t <= 0.42:
        return 50 * t + 0.5 * (90 / 0.42) * t * t
    d = 50 * 0.42 + 0.5 * 90 * 0.42
    if t <= 0.47:
        return d + 140 * (t - 0.42)
    return d + 140 * 0.05 + 80 * (t - 0.47)


def pose_at(f, z):
    W = np.eye(4)
    W[2, 3] = -z
    for p, m in clip.pose(min(f / 60, clip.length)).items():
        place(parts[p], W @ m)


s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 90
behind, side = cam("behind", 0, 0, 70 if MODE == "film" else 24), cam("side", 0, 0, 40)
if MODE == "sheet":
    s.render.resolution_x, s.render.resolution_y = 360, 300
    for f in (0, 2, 5, 11, 17, 24, 30, 33, 36, 39, 42, 45, 50, 54):
        pose_at(f, 0)
        for c, eye, look, tag in ((side, (9, 0.3, -0.3), (0, -0.7, -0.3), "s"), (behind, (0, 4.74, 12.07), (0, 1.5, 0), "b")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%02d.jpg" % (tag, f)))
            bpy.ops.render.render(write_still=True)
else:
    s.render.resolution_x, s.render.resolution_y = 480, 360
    frames = list(range(-20, END + 30))
    for k, f in enumerate(frames):
        ff = max(0, min(f, END))
        z = travelled(f) if f >= 0 else 0.0
        pose_at(ff, z)
        for c, eye, look, tag in ((behind, (0, 4.74, 12.07 - z), (0, 1.5, -z), "b"), (side, (16, 0.5, -z), (0, -0.5, -z), "s")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
            bpy.ops.render.render(write_still=True)
print("rendered", MODE, "->", OUT)
