"""Map 3 "The Frozen Harbour": the LAYOUT, first pass (map3-1, 2026-11-28). Rough stand-in models, NOT the look.

    blender -b --factory-startup -P harbour_layout.py -- --out=<folder>

Uses harbour_look.py's pieces (its helpers and arena, then its beam, spot light, lights and cameras) with his picks:
light B (snowy grey afternoon), floor "1" (packed snow, the winding clear-ice stream with frost from its banks, E's
plate-ice patches). Every island has ONE job that tells the story (a sky fishing town frozen in for winter, round a
huge lighthouse); the south stays open (the lobby fills it in the game); nothing under the arena. The lamp turns
(10 s a turn, noticeable) so its beam's flash sweeps across the arena once a turn. Labels name each island's job
(collection "Labels", hide it to look without them). Saves harbour_layout.blend in <out>; never renders.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(HERE, "harbour_look.py")
SRC = open(_p, encoding="utf-8").read()
A = SRC.index("# ------------------------------------------------------------------------------------------------- the stand-in world")
B = SRC.index("POOL = Vector((-75.0, -15.0, 0.0))")
exec(compile(SRC[:A], _p, "exec"))  # helpers, materials, the arena  # noqa: S102

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

JOBS = []


def job(name, x, y, top):
    JOBS.append((name, x, y, top))


def big_ship(x, y, z, yaw):
    """The old ice-breaker frozen in: a long hull, a red funnel, two masts."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 84, v.co.y * 22, v.co.z * 14))
        if v.co.x > 0:
            v.co.y *= 0.3 if v.co.z > 0 else 0.12
            v.co.x *= 1.2
            v.co.z += 3.0
    put("Ship_Hull", bm, mat("hull", C["navy"]), (x, y, z + 3), (0.05, -0.04, yaw))
    for lx, w, h, col in ((-14, 26, 12, C["white"]), (-16, 18, 8, C["white"])):
        px, py = at(x, y, yaw, lx, 0)
        box("Ship_House", (w, 14, h), (px, py, z + 12 + (8 if w == 18 else 0)), mat("white", col), yaw)
    px, py = at(x, y, yaw, -26, 0)
    cyl("Ship_Funnel", 4.5, 4.0, 18, (px, py, z + 22), mat("lh", C["red"]), seg=10)
    for lx in (10, 34):
        px, py = at(x, y, yaw, lx, 0)
        cyl("Ship_Mast", 0.8, 0.5, 34, (px, py, z + 9), mat("wood", C["wood"]), seg=6)
    px, py = at(x, y, yaw, -14, 0)
    box("Ship_Snow", (27, 15, 1.0), (px, py, z + 18.5), mat("snow", C["snow"]), yaw)


def frozen_fall(x, y, top, h):
    """A waterfall frozen solid down the cliff's face: stacked pale-blue icicle sheets, held by the cliff."""
    for k in range(9):
        w = 18 - k * 0.9
        cyl("Frozen_Fall", w * 0.5, w * 0.42, h / 9 + 2, (x, y, top - (k + 1) * h / 9), mat("icicle", C["icicle"], 0.2), seg=8)
    for k in range(7):
        cyl("Icicle", 2.4, 0.05, 14 + k % 3 * 6, (x - 8 + k * 2.6, y, top - h), mat("icicle", C["icicle"], 0.2), seg=5,
            rot=(math.pi, 0, 0))


# --------------------------------------------------------------------------------------------------- the layout
# N: the lighthouse rock (the landmark), its keeper's cottage and a few pines
LAMP = lighthouse(0.0, 640.0, 46.0)
island(0.0, 640.0, 46.0, 100, 101)
for k in range(5):
    a = 0.5 + k * 1.1
    pine(math.cos(a) * 72, 640 + math.sin(a) * 72, 46, 1.1)
job("The lighthouse", 0, 640, 470)

# NE: the frozen bay, the fishing fleet iced in
island(440, 470, 12, 165, 102, ice=True)
for (dx, dy, yaw, col) in ((-50, 30, 0.6, C["teal"]), (30, -40, -0.9, C["red"]), (20, 60, 2.4, C["mustard"]), (75, 5, 1.6, C["navy"])):
    boat(440 + dx, 470 + dy, 12, yaw, col)
box("Jetty", (70, 8, 2), (380, 420, 13), mat("wood", C["wood"]), 0.8)
job("The frozen bay (the fleet iced in)", 440, 470, 120)

# NW: the harbour town, windows lit, chimneys
island(-470, 430, 80, 150, 103)
for k, (dx, dy, w) in enumerate(((-55, -30, 30), (-12, -55, 24), (38, -28, 28), (-38, 28, 26), (14, 22, 30), (58, 34, 22), (-5, 70, 26))):
    house(-470 + dx, 430 + dy, 80, w, 18, 14 + (k % 3) * 3, ((214, 196, 170), (176, 196, 210), (220, 180, 150))[k % 3],
          (C["red"], C["navy"], C["teal"])[k % 3], yaw=0.3 + k * 0.4)
for k in range(5):
    pine(-470 + math.cos(k * 1.3) * 118, 430 + math.sin(k * 1.3) * 118, 80, 1.2)
job("The harbour town", -470, 430, 190)

# E: the quay warehouses, snowed in
island(610, -40, 50, 128, 104)
for k, col in enumerate((C["brick"], C["ochre"], C["navy"])):
    warehouse(590 + (k - 1) * 10, -40 + (k - 1) * 42, 50, col, 1.45)
for k in range(6):
    box("Crate", (6, 6, 6), (660 + (k % 3) * 7, -110 + (k // 3) * 7, 53), mat("wood", C["wood"]), 0.3)
job("The quay warehouses", 610, -40, 160)

# SE: the ice-fishing camp
island(420, -420, 0, 112, 105, ice=True)
for k, col in enumerate((C["red"], C["navy"], C["mustard"], C["teal"], C["red"], C["mustard"])):
    hut(380 + (k % 3) * 36, -450 + (k // 3) * 46, 0, col, k * 0.7)
job("The ice-fishing camp", 420, -420, 90)

# SW: the drying racks and the smokehouse
island(-430, -400, 20, 104, 106)
for k in range(5):
    rack(-470 + k * 20, -420 + (k % 2) * 18, 20, 0.5)
house(-380, -350, 20, 22, 16, 12, (92, 80, 72), C["dark"], yaw=0.8)
job("Fish racks and the smokehouse", -430, -400, 110)

# W: the pine hill
island(-640, -20, 110, 125, 107)
for k in range(18):
    a, q = RNG.random() * 6.28, 15 + RNG.random() * 92
    pine(-640 + math.cos(a) * q, -20 + math.sin(a) * q, 110, 0.9 + RNG.random() * 0.7)
job("The pine hill", -640, -20, 230)

# NNW: the cliff with the frozen waterfall (frozen: it hangs off the cliff, nothing to catch)
island(-270, 830, 120, 95, 108)
cyl("Cliff", 46, 30, 110, (-270, 850, 120), mat("rock", C["rock"]), seg=7)
ico("Cliff_Snow", 34, (-270, 850, 230), mat("snow", C["snow"]), scale=(1.1, 1.1, 0.3), sub=2)
frozen_fall(-270, 806, 228, 160)
job("The frozen waterfall", -270, 830, 300)

# NNE: the old ice-breaker frozen in
island(290, 870, 28, 125, 109, ice=True)
big_ship(290, 870, 28, 2.6)
job("The old ice-breaker", 290, 870, 110)

# close floes in the gaps (life comes later: seals?), lifted, never under the arena
for k, (fx, fy, ft) in enumerate(((-330, 150, 14), (330, 160, 4), (-300, -230, -6), (310, -230, 8))):
    island(fx, fy, ft, 36, 120 + k, ice=True)
job("Ice floes", -330, 150, 60)

# far: a ring of snowy peaks and pine islands (the south left open for the lobby)
for k in range(12):
    a = k * math.tau / 12 + 0.2
    q = 1200 + (k % 3) * 170
    fx, fy = math.cos(a) * q, math.sin(a) * q
    if fy < -700:
        continue
    t = 40 + (k % 4) * 40
    island(fx, fy, t, 130 + (k % 3) * 35, 200 + k)
    cyl("Peak", 70, 6, 160 + (k % 3) * 60, (fx, fy, t), mat("rock", C["rock"]), seg=6)
    cyl("Peak_Snow", 40, 4, 90 + (k % 3) * 34, (fx, fy, t + 70 + (k % 3) * 26), mat("snow", C["snow"]), seg=6)
    for s in range(5):
        pine(fx + math.cos(s * 1.2) * 90, fy + math.sin(s * 1.2) * 90, t, 1.6)
for k in range(18):  # clouds below
    a = RNG.random() * 6.28
    q = 500 + RNG.random() * 1400
    ico("Cloud", 120 + RNG.random() * 120, (math.cos(a) * q, math.sin(a) * q, -320 - RNG.random() * 260),
        mat("cloud", (246, 248, 252), 1.0), scale=(1.6, 1.0, 0.35), sub=2)

ARGS["only"] = "none"
exec(compile(SRC[B:], _p, "exec"))  # the beam, spot, fighters, snowfall, light, cameras  # noqa: S102

# his picks
floor_image("1")
FLOOR_TEX.image = bpy.data.images["HT_FloorPaint"]
set_light("B")
FLOOR_TEX.image.pack()

# labels: each island's job, facing the camera
lab_col = bpy.data.collections.new("Labels")
SC.collection.children.link(lab_col)
lab_mat = mat("label", (255, 255, 255), 1.0, (255, 255, 255), 3.0, fog=False)
for name, x, y, top in JOBS:
    cu = bpy.data.curves.new("Label", "FONT")
    cu.body, cu.align_x, cu.size = name, "CENTER", 26
    o = bpy.data.objects.new("Label_" + name, cu)
    lab_col.objects.link(o)
    o.data.materials.append(lab_mat)
    o.location = (x, y, top + 40)
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = CAM, "TRACK_Z", "UP_Y"

# the lamp turns: both beams and the spot light ride an empty at the lamp, 10 s a turn
turn = bpy.data.objects.new("LampTurn", None)
SC.collection.objects.link(turn)
turn.location = LAMP
bpy.context.view_layer.update()
for o in (BEAM_A, BEAM_B, spot):
    mw = o.matrix_world.copy()
    o.parent = turn
    o.matrix_parent_inverse = turn.matrix_world.inverted()
    o.matrix_world = mw
SC.render.fps = 24
SC.frame_start, SC.frame_end = 1, 240
turn.rotation_euler = (0, 0, 0)
turn.keyframe_insert("rotation_euler", index=2, frame=1)
turn.rotation_euler = (0, 0, -math.tau)
turn.keyframe_insert("rotation_euler", index=2, frame=241)


def fcurves_of(obj):
    act = obj.animation_data.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


for fc in fcurves_of(turn):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
    fc.modifiers.new("CYCLES")

# cameras: the fighter's (the scene camera) and one over the whole layout
eye, look, fov = CAMS["fighter"]
CAM.location = eye
CAM.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
cd.angle_y = math.radians(fov)
CAM.name = "Fighter"
od = bpy.data.cameras.new("Over")
od.clip_end, od.lens = 30000, 30
over = bpy.data.objects.new("Over", od)
SC.collection.objects.link(over)
over.location = Vector((0, -1500, 1150))
over.rotation_euler = (Vector((0, 260, 0)) - over.location).to_track_quat("-Z", "Y").to_euler()
SC.frame_set(1)
out = os.path.join(OUT, "harbour_layout.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, len(JOBS), "jobs", flush=True)
