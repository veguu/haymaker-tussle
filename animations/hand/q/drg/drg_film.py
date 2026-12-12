"""Renders the Dragon's Wingbeat bakes (animations/hand/out/DrgT*.json) at real speed, the body carried along the path
the code gives the move (Core/QShape, wingbeat_plan.md 2.2): still for the 0.1 s startup, set-off on frame 6 at 90
studs/s forward and 22.8 up, the forward pace easing as 25 + 65 (1 - t/0.7)^2, the arc under a third of gravity; a floor
take-off finds the floor on frame 46 (root 0.78 up) and the landing clip takes over, its root path from
animations/hand/q/drg/drg_keys.py (the same curves the master's Travel was keyed on); an air take-off falls under full
gravity from 4.3 studs/s down after frame 47. The game camera (12.1 behind, 4.7 up, 70 degrees) follows the root, and a
side camera beside it. Copied from animations/hand/jet_dash_film.py (the Sprint fade, the boxes and the floor).

  blender.exe -b --factory-startup --python animations/hand/q/drg/drg_film.py -- <out folder> <case>

case: air (DrgT whole, falling), floor (DrgT then DrgTLand), coast (DrgT then DrgTLandCoast), fallland (DrgT's fall onto a
floor 12 studs down, then DrgTLandFall), stop (DrgTStop, a touchdown at 8 studs/s), wall (DrgT stopped by a wall on
frame 20, then DrgTWall), run (DrgTRun, pressed from a run at 50 studs/s, then landing as floor)."""
import json
import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path.insert(0, os.path.join(os.getcwd(), "gold", "tools"))
import r6_clips as R  # noqa: E402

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
FLOOR = box((60, .1, 400), (.34, .38, .42))
place(FLOOR, F)
LINES = []
for i in range(-7, 8):
    F = np.eye(4)
    F[:3, 3] = (i * 4, -3.04, -40)
    LINES.append((box((.12, .11, 160), (.28, .32, .36)), F.copy()))
    place(*LINES[-1])
for i in range(-10, 61):
    F = np.eye(4)
    F[:3, 3] = (0, -3.04, -i * 4)
    LINES.append((box((60, .11, .12), (.28, .32, .36)), F.copy()))
    place(*LINES[-1])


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



A = sys.argv[sys.argv.index("--") + 1:]
OUT, CASE = A[0], A[1]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(os.getcwd(), "animations", "hand", "q", "drg"))
import drg_keys as K  # noqa: E402


def load(name):
    return R.Clip(json.load(open("animations/hand/out/%s.json" % name))[0])


G = 196.2


def flight(f):
    """(height, forward studs) of the root at DrgT frame f, from the set-off on frame 6."""
    t = max(0.0, (f - 6) / 60)
    if t <= 0.7:
        x = 25 * t + 65 * 0.7 / 3 * (1 - (1 - t / 0.7) ** 3)
    else:
        x = 25 * t + 65 * 0.7 / 3
    return 22.8 * t - 0.5 * (G / 3) * t * t, x


def fall(f):
    """After frame 47 (air): full gravity from 4.3 down, 25 forward."""
    y0, x0 = flight(47)
    t = (f - 47) / 60
    return y0 - 4.3 * t - 0.5 * G * t * t, x0 + 25 * t


def land_y(k):
    pts = sorted(K.LAND_Y.items())
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if a <= k <= b:
            return ya + (yb - ya) * (k - a) / (b - a)
    return 0.0


NEED = {"air": ("DrgT",), "fallland": ("DrgT", "DrgTLandFall"), "stop": ("DrgTStop",), "wall": ("DrgT", "DrgTWall"),
        "floor": ("DrgT", "DrgTLand"), "coast": ("DrgT", "DrgTLandCoast"), "run": ("DrgTRun", "DrgTLand")}[CASE]
_C = {n: load(n) for n in NEED}
T, LAND, COAST, FALL, STOP, WALL, RUN = (_C.get(n) for n in ("DrgT", "DrgTLand", "DrgTLandCoast", "DrgTLandFall",
                                                             "DrgTStop", "DrgTWall", "DrgTRun"))


def frames():
    """(clip, clip frame, root height, root forward, floor height, sprint blend) for every film frame."""
    first = {"stop": STOP, "run": RUN}.get(CASE, T)
    out = [(first, 0, 0.5 if CASE == "stop" else 0.0, 0.0, 0.0, 0.0)] * 20
    if CASE in ("air", "fallland"):
        floor = -12.0 if CASE == "fallland" else -200.0
        f = 0
        while True:
            y, x = flight(f) if f <= 47 else fall(f)
            if CASE == "fallland" and y <= floor + 0.78:
                break
            out.append((T, min(f, 116), y, x, floor, 0.0))
            f += 1
            if f > 116 + 20:
                return out
        y0, x0 = y, x
        for k in range(0, 27 + 40):
            out.append((FALL, min(k, 26), floor + land_y(k), x0 - K.held(min(k, 26), 0)[1], floor,
                        min(1.0, max(0.0, (k - 14) / 12))))
        return out
    if CASE == "stop":
        for k in range(0, 37 + 30):
            out.append((STOP, min(k, 36), 0.5 * max(0.0, 1 - k / 4), -K.stop(min(k, 36), 0)[1], 0.0, 0.0))
        return out
    if CASE == "wall":
        for f in range(0, 21):
            y, x = flight(f)
            out.append((T, f, y, x, 0.0, 0.0))
        yw, xw = flight(20)
        for k in range(0, 65):
            t = k / 60
            y = max(0.0, yw - 0.5 * G * t * t)
            out.append((WALL, k, y, xw, 0.0, 0.0))
        return out
    clip0 = RUN if CASE == "run" else T
    pre = 50 / 60 if CASE == "run" else 0.0
    for f in range(0, 47):
        y, x = flight(f)
        x += pre * min(f, 6)
        out.append((clip0, f, y, x, 0.0, 0.0))
    land = COAST if CASE == "coast" else LAND
    end = 50 if CASE == "coast" else 26
    curve = K.coast if CASE == "coast" else K.held
    for k in range(0, end + 1 + 40):
        kk = min(k, end)
        dz = -curve(kk, 0)[1]
        if k > end and CASE != "coast":
            dz += 50 * (k - end) / 60
        out.append((land, kk, land_y(k), x + dz, 0.0, min(1.0, max(0.0, (k - 14) / 12)) if CASE != "coast" else 0.0))
    return out


def put(clip, f, y, z, floor, sprint, k):
    W = np.eye(4)
    W[1, 3], W[2, 3] = y, -z
    q = clip.pose(min(f / 60, clip.length))
    if sprint > 0:
        q = blend(q, sprint_at(k / 60 * STRIDE), sprint)
    for p, m in q.items():
        place(parts[p], W @ m)
    for o, F0 in LINES:
        F1 = F0.copy()
        F1[1, 3] += floor
        place(o, F1)
    FLOOR.matrix_world = mathutils.Matrix((TO @ np.array([[1, 0, 0, 0], [0, 1, 0, floor - 3.05], [0, 0, 1, -40 - z],
                                                          [0, 0, 0, 1]])).tolist())


STRIDE = 1.8
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 90
behind, side = cam("behind", 0, 0, 70), cam("side", 0, 0, 40)
s.render.resolution_x, s.render.resolution_y = 480, 360
for k, (clip, f, y, z, floor, sp) in enumerate(frames()):
    put(clip, f, y, z, floor, sp, k)
    for c, eye, look, tag in ((behind, (0, y + 4.74, 12.07 - z), (0, y + 1.5, -z), "b"),
                              (side, (16, y + 0.5, -z), (0, y - 0.5, -z), "s")):
        aim(c, eye, look)
        s.camera = c
        s.render.filepath = os.path.abspath(os.path.join(OUT, "%s_%04d.jpg" % (tag, k)))
        bpy.ops.render.render(write_still=True)
print("rendered", CASE, "->", OUT)
