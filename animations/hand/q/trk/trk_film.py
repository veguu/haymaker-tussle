"""Renders a Trickster Roll bake (animations/hand/out/<Clip>.json) at real speed, the body carried along the roll's
measured path (design/kits/plans_v2/roll_plan.md 2.2: CombatConfig.Specials.FlipTrap, 135 studs/s at frame 3 falling
to 10 at 14, then the coast, or the key-held run-up toward RunSpeed 50). Backward clips travel back (+z) at 125/135 of it.
TrkT fades into the game's Sprint from frame 25 over 12 frames (the run-off hand-off at 18 studs/s), as the game does.
The cameras: the game's (12.1 behind, 4.7 up, 70 degrees) and a side camera, both following the root.

  blender.exe -b --factory-startup --python animations/hand/q/trk/trk_film.py -- <Clip> <out folder>

Nothing here moves the body's parts: they are the bake's."""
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
NAME, OUT, MODE = A[0], A[1], "film"
os.makedirs(OUT, exist_ok=True)
clip = R.Clip(next(c for c in json.load(open("animations/hand/out/%s.json" % NAME)) if c["id"] == "new"))
END = int(round(clip.length * 60))
FREE, FADE, STRIDE = (25 if NAME == "TrkT" else 10 ** 6), 12, 1.0
BACK = NAME.startswith("TrkTBack")
HELD = NAME in ("TrkT", "TrkTBackRun")


def sprint_frames():
    """The Sprint clip's frames (AnimClips.luau) as part matrices in the root's space, numpy, Roblox axes."""
    import re
    sys.path.insert(0, os.path.join(os.getcwd(), "animations", "hand"))
    import r6_rig
    src = open("src/shared/Config/AnimClips.luau", encoding="utf-8").read()
    blk = src[src.index("\tSprint = {"):]
    blk = blk[:blk.index("\n\t},\n")]
    jf = r6_rig.joint_frames()
    out = []
    for line in blk.split("\n"):
        m = re.search(r"t = ([\d.]+), pose = \{(.*)\} \}", line)
        if not m:
            continue
        vals = {k: [float(x) for x in v.split(",")] for k, v in re.findall(r'\["([^"]+)"\] = \{ ([^}]*) \}', m.group(2))}
        T = {}
        for p in R.SIZES:
            v = vals.get(p, [0.0] * 6)
            mt = mathutils.Euler([math.radians(a) for a in v[:3]], "ZYX").to_matrix().to_4x4()
            mt.translation = mathutils.Vector(v[3:6])
            T[p] = mt
        c0, c1 = jf["Torso"]
        torso = c0 @ T["Torso"] @ c1.inverted()
        parts = {"Torso": np.array(torso)}
        for p in R.SIZES:
            if p != "Torso":
                c0, c1 = jf[p]
                parts[p] = np.array(torso @ c0 @ T[p] @ c1.inverted())
        out.append((float(m.group(1)), parts))
    return out


SPRINT = sprint_frames()
SPRINT_LEN = SPRINT[-1][0]


def sprint_at(t):
    t = t % SPRINT_LEN
    for (ta, a), (tb, b) in zip(SPRINT, SPRINT[1:]):
        if ta <= t <= tb:
            return blend(a, b, (t - ta) / max(1e-6, tb - ta))
    return SPRINT[-1][1]


def blend(a, b, k):
    out = {}
    for p in a:
        qa = mathutils.Matrix(a[p].tolist()).to_quaternion()
        qb = mathutils.Matrix(b[p].tolist()).to_quaternion()
        m = np.eye(4)
        m[:3, :3] = np.array(qa.slerp(qb, k).to_matrix())
        m[:3, 3] = a[p][:3, 3] * (1 - k) + b[p][:3, 3] * k
        out[p] = m
    return out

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


RUN = [0, 0, 0, 0, 2.25, 4.34, 6.28, 8.05, 9.67, 11.13, 12.44, 13.58, 14.57, 15.40, 15.95]


def travelled(f):
    """Studs along the roll at frame f (60 a second), signed: forward is -z."""
    if f <= 14:
        d = RUN[max(0, int(f))] if f == int(f) else RUN[int(f)]
    elif HELD:
        d, v = 15.95, 10.0
        for _ in range(int(f) - 14):
            v = min(50.0, v + 0.75)
            d += v / 60
    else:
        d, v = 15.95, 10.0
        for _ in range(int(f) - 14):
            v = max(0.0, v - 0.67)
            d += v / 60
    return -d * 125 / 135 if BACK else d


def pose_at(f, z, run_off=False):
    W = np.eye(4)
    W[2, 3] = -z
    q = clip.pose(min(f / 60, clip.length))
    if run_off and f > FREE:
        q = blend(q, sprint_at((f - FREE) / 60 * STRIDE), min(1.0, (f - FREE) / FADE))
    for p, m in q.items():
        place(parts[p], W @ m)


s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 90
behind, side = cam("behind", 0, 0, 70 if MODE == "film" else 24), cam("side", 0, 0, 40)
if MODE == "sheet":
    s.render.resolution_x, s.render.resolution_y = 360, 300
    for f in (0, 3, 5, 7, 9, 13, 17, 19, 23, 26, 28, 32, 35, 38, 42, 46, 50, 54):
        pose_at(f, 0)
        for c, eye, look, tag in ((side, (9, 0.3, -0.3), (0, -0.7, -0.3), "s"), (behind, (0, 4.74, 12.07), (0, 1.5, 0), "b")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%02d.jpg" % (tag, f)))
            bpy.ops.render.render(write_still=True)
else:
    s.render.resolution_x, s.render.resolution_y = 480, 360
    frames = list(range(-15, END + 20))
    for k, f in enumerate(frames):
        z = travelled(f) if f >= 0 else 0.0
        pose_at(min(max(0, f), END), z, run_off=True)
        for c, eye, look, tag in ((behind, (0, 4.74, 12.07 - z), (0, 1.5, -z), "b"), (side, (16, 0.5, -z), (0, -0.5, -z), "s")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
            bpy.ops.render.render(write_still=True)
print("rendered", MODE, "->", OUT)
