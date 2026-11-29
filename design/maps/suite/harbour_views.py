"""Map 3 (The Frozen Harbour) review renders in his light B (map3-3, 2026-11-28).

    blender -b <harbour.blend> -P harbour_views.py -- --out=<folder> [--islands] [--fighter] [--res=1280]

--islands: each island alone at compare_render.py's camera (on the arena side, out ~2.6 x its size, 45 over its top,
35 mm), so every island can be judged beside Map 1's at the same framing. --fighter: a fighter's eye from mid-arena
looking N, E, S, W (24 mm) and one from high over the lobby side. Light B as compare_render.py --snowy (eased grey
sky, never a split; a cool low soft sun). EEVEE. Never saves the blend.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
OUT = ARGS["out"]
os.makedirs(OUT, exist_ok=True)
RES = int(ARGS.get("res", 1280))
SNOWY_STOPS = ((0.0, (222, 226, 232)), (0.22, (196, 204, 216)), (0.7, (156, 170, 192)))
# (name, arena x, arena z, top, size) as harbour.py builds them
ISLANDS = [
    ("Town", -470, -430, 80, 165), ("Lighthouse", 0, -640, 46, 300), ("Bay", 440, -470, -24, 170), ("Quay", 610, 40, 50, 150),
    ("Camp", 420, 420, -36, 130), ("Racks", -430, 400, 20, 126), ("Pines", -640, 20, 130, 140), ("Cliff", -270, -830, 160, 130),
    ("Breaker", 290, -870, 28, 140), ("FloeNW", -330, -150, 14, 60), ("FloeSE", 310, 230, 8, 60),
]

sc = bpy.context.scene
sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
if sun:
    sun.data.color, sun.data.energy = (0.95, 0.97, 1.0), 3.2
    sun.data.angle = math.radians(12.0)
    sun.rotation_euler = (math.radians(90.0 - 32.0), 0.0, math.radians(230.0))
ramp = next((nd for nd in sc.world.node_tree.nodes if nd.bl_idname == "ShaderNodeValToRGB"), None) if sc.world else None
if ramp:
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = 0.0
    cr.elements[0].color = tuple((v / 255.0) ** 2.2 for v in SNOWY_STOPS[0][1]) + (1.0,)
    for pos, c in SNOWY_STOPS[1:]:
        e = cr.elements.new(pos)
        e.color = tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RES, RES * 9 // 16, 100
try:
    sc.eevee.taa_render_samples = 32
except AttributeError:
    pass
cd = bpy.data.cameras.new("HV")
cd.clip_end = 30000
cam = bpy.data.objects.new("HV", cd)
sc.collection.objects.link(cam)
sc.camera = cam


def shoot(eye, look, lens, path):
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path, flush=True)


if "islands" in ARGS:
    for name, x, z, top, size in ISLANDS:
        d = math.hypot(x, z)
        ux, uz = -x / d, -z / d
        dist = size * 2.6
        eye = Vector((x + ux * dist, -(z + uz * dist), top + 45.0))
        shoot(eye, Vector((x, -z, top - 25.0 + (size - 160) * 0.35 if name == "Lighthouse" else top - 25.0)), 35, os.path.join(OUT, "isle_%s.png" % name))
if "fighter" in ARGS:
    eye = Vector((0.0, 0.0, 7.0))
    for tag, (dx, dy) in (("N", (0, 1)), ("E", (1, 0)), ("S", (0, -1)), ("W", (-1, 0))):
        shoot(eye, Vector((dx * 600.0, dy * 600.0, 70.0)), 24, os.path.join(OUT, "fighter_%s.png" % tag))
    shoot(Vector((0.0, -620.0, 420.0)), Vector((0.0, 120.0, 0.0)), 24, os.path.join(OUT, "over_S.png"))
