"""Renders a wall clip's bake (wall_clips_blender.py) to judge it: a real-speed film (60 fps, a game camera beside a
side camera) or a pose sheet (side and game camera at the clip's beats). hard_land_film.py, made general.

  blender.exe -b --factory-startup --python animations/hand/wall_film.py -- <Name> <out folder> film|sheet

WallStuck shows the wall behind the body (its face 1.1 studs behind the root, the game's WallStickGap) and is seen
from in front, where the hitter stands; the push-offs are seen from behind, as the pusher's own camera sees them. The
body stays in place: the game's movement is not shown, so the limbs can be judged. Nothing here moves the body's
parts: they are the bake's."""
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
NAME, OUT, MODE = A[0], A[1], A[2]
os.makedirs(OUT, exist_ok=True)
snake = "".join("_" + c.lower() if c.isupper() else c for c in NAME).lstrip("_")
clip = R.Clip(next(c for c in json.load(open(f"animations/hand/out/{snake}.json")) if c["id"] == NAME))
END = int(round(clip.length * 60))
STUCK = NAME == "WallStuck"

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
if STUCK:  # the wall: its face 1.1 behind the root (CombatConfig.Knock.WallStickGap)
    F = np.eye(4)
    F[:3, 3] = (0, 2, 1.1 + 0.5)
    place(box((14, 10, 1), (.55, .52, .48)), F)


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


# the game camera (vault, Blender Mastery 1: 12.1 behind, 4.7 up, 70 degrees), turned a little to the side
GAME = ((3.0, 4.74, -11.7), (0, 0.6, 0)) if STUCK else ((3.0, 4.74, 11.7), (0, 0.6, 0))
SIDE = ((-10 if STUCK else 10, 0.4, 0), (0, -0.6, 0))  # from the left for WallStuck (its raised arm is right)
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 92
game, side = cam("game", 70 if MODE == "film" else 30), cam("side", 40)
aim(game, *GAME)
aim(side, *SIDE)
if MODE == "sheet":
    s.render.resolution_x, s.render.resolution_y = 400, 360
    beats = (0, 2, 4, 8, 12, 24, 28, 32, 36, 40) if STUCK else (0, 2, 4, 6, 8, 10, 12, 14, 16, 18)
    for f in beats:
        pose_at(f)
        for c, tag in ((side, "s"), (game, "g")):
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%02d.jpg" % (tag, f)))
            bpy.ops.render.render(write_still=True)
else:
    s.render.resolution_x, s.render.resolution_y = 480, 400
    for k, f in enumerate(range(-6, END + 24)):
        pose_at(f)
        for c, tag in ((game, "b"), (side, "s")):
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
            bpy.ops.render.render(write_still=True)
print("rendered", NAME, MODE, "->", OUT)
