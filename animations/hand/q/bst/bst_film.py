"""(Claw Drag copy of animations/hand/jet_dash_film.py: any Claw Drag clip, the claws drawn on the arms, the run from
bst_run.py or a constant carry speed.)

  blender.exe -b --factory-startup --python animations/hand/q/bst/bst_film.py -- <out folder> sheet|film <Clip> [run|still|carry:SPEED] [runoff]

Original notes: renders the Jet Dash bake (animations/hand/out/jet_dash.json) to judge it: a pose sheet, or a real-speed film with the
body carried along the run's shape (startup 5 frames, 50 rising to 140 studs/s over 25.2 frames, 3 more at 140, then
the run at the measured 80). The camera is the game's (vault: Blender Mastery 1: 12.1 behind, 4.7 up, 70 degrees
vertical) following the body, and a side camera beside it.

  blender.exe -b --factory-startup --python animations/hand/jet_dash_film.py -- <out folder> sheet|film

The ground is a grid of 4-stud squares, so the speed reads. Nothing here moves the body's parts: they are the bake's.
In the film, from the clip's `free` frame (38) the game fades it out over 0.2 s (AnimController FREE_FADE) into the
Sprint clip (Config AnimClips, played at its top stride 1.8x), because the body leaves at about 80 studs/s: the film
does the same, so it shows what the game plays."""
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
OUT, MODE, CLIPNAME = A[0], A[1], A[2]
SHAPE = A[3] if len(A) > 3 else "run"
RUNOFF = "runoff" in A[4:]
os.makedirs(OUT, exist_ok=True)
clip = R.Clip(next(c for c in json.load(open("animations/hand/out/%s.json" % CLIPNAME)) if c["id"] == "new"))
END = int(round(clip.length * 60))
FREE, FADE, STRIDE = 38, 12, 1.8
sys.path.insert(0, os.path.join(os.getcwd(), "animations", "hand", "q", "bst"))
import bst_run  # noqa: E402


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
# the claws (KitWeapons ArmEnd 1.9, blades to arm y -2.9 on the knuckle edge, -z): one slab per arm, posed with it
claws = {p: box((0.5, 1.9, 0.12), (.78, .8, .84)) for p in ("Right Arm", "Left Arm")}
CLAW_OFF = np.eye(4)
CLAW_OFF[:3, 3] = (0, -1.95, -0.28)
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
    """Studs along the run at frame f: the Claw Drag's run (bst_run), standing still, or a carry at a constant speed."""
    if SHAPE == "run":
        return bst_run.travelled(f)
    if SHAPE == "still":
        return 0.0
    if SHAPE.startswith("carry:"):
        return max(0.0, f - 12) / 60 * float(SHAPE.split(":")[1])
    return jet_travelled(f)


def jet_travelled(f):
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


def pose_at(f, z, run_off=False):
    W = np.eye(4)
    W[2, 3] = -z
    q = clip.pose(min(f / 60, clip.length))
    if run_off and f > FREE:
        q = blend(q, sprint_at((f - FREE) / 60 * STRIDE), min(1.0, (f - FREE) / FADE))
    for p, m in q.items():
        place(parts[p], W @ m)
        if p in claws:
            place(claws[p], W @ m @ CLAW_OFF)


s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 90
behind, side = cam("behind", 0, 0, 70 if MODE == "film" else 24), cam("side", 0, 0, 40)
if MODE == "sheet":
    s.render.resolution_x, s.render.resolution_y = 360, 300
    for f in range(0, END + 1, max(2, END // 20)):
        pose_at(f, 0)
        for c, eye, look, tag in ((side, (9, 0.3, -0.3), (0, -0.7, -0.3), "s"), (behind, (0, 4.74, 12.07), (0, 1.5, 0), "b")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%02d.jpg" % (tag, f)))
            bpy.ops.render.render(write_still=True)
else:
    s.render.resolution_x, s.render.resolution_y = 480, 360
    frames = list(range(-20, END + 20))
    for k, f in enumerate(frames):
        z = travelled(f) if f >= 0 else 0.0
        pose_at(max(0, f), z, run_off=RUNOFF)
        for c, eye, look, tag in ((behind, (0, 4.74, 12.07 - z), (0, 1.5, -z), "b"), (side, (16, 0.5, -z), (0, -0.5, -z), "s")):
            aim(c, eye, look)
            s.camera = c
            s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
            bpy.ops.render.render(write_still=True)
print("rendered", MODE, "->", OUT)
