"""One island from a fighter's side, for comparing models across maps (map2-4, 2026-11-26).

    blender -b <map>.blend -P compare_render.py -- --x=<arena x> --z=<arena z> --top=<island top> --out=<png>
        [--dist=430] [--golden | --snowy | --tourney]

The camera stands `dist` studs from the island's centre on the arena's side, 45 above its top, looking at it, 35 mm,
EEVEE, 1280 x 720. --golden puts Map 2's light (his pick A) on the scene first, --snowy Map 3's (his pick B),
--tourney Map 4's (his pick A). Never saves the blend.
"""
import math
import sys

import bpy
from mathutils import Vector

# THE SKY NEVER SPLITS (owner 2026-11-20 and again 2026-11-26: "you can still transition from one color to another
# smoothly, but it should NEVER be a direct split"): one eased gradient, pale warm at the horizon through pale blue
# to blue overhead, the horizon's pale carried on below it (Map 1's sky). The first preview ramp blended LINEARLY
# through a muddy grey stop 8 degrees up, which read as a peach band, a grey stripe, then blue.
SKY_STOPS = ((0.0, (250, 218, 180)), (0.22, (196, 208, 224)), (0.7, (88, 146, 212)))


# MAP 3's LIGHT B (owner 2026-11-28, "Snowy grey afternoon", harbour_look.py LIGHTS["B"]): a soft grey-white overcast, pale
# grey at the horizon easing to a cool grey-blue overhead (still never a split), a cool low sun with soft shadows.
SNOWY_STOPS = ((0.0, (222, 226, 232)), (0.22, (196, 204, 216)), (0.7, (156, 170, 192)))


# MAP 4's LIGHT A (owner 2026-12-02, "Tournament day", castle_look.py LIGHTS["A"]): a clear warm sun 46 degrees up.
TOURNEY_STOPS = ((0.0, (214, 228, 238)), (0.22, (104, 162, 224)), (0.7, (36, 88, 184)))


def smooth_sky(world, stops=SKY_STOPS):
    ramp = next((nd for nd in world.node_tree.nodes if nd.bl_idname == "ShaderNodeValToRGB"), None)
    if ramp is None:
        return False
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = tuple((v / 255.0) ** 2.2 for v in stops[0][1]) + (1.0,)
    for pos, c in stops[1:]:
        e = cr.elements.new(pos)
        e.color = tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)
    return True


ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
x, z, top = float(ARGS["x"]), float(ARGS["z"]), float(ARGS["top"])
dist = float(ARGS.get("dist", 430))
sc = bpy.context.scene
d = math.hypot(x, z)
ux, uz = -x / d, -z / d
eye = Vector((x + ux * dist, -(z + uz * dist), top + 45.0))
look = Vector((x, -z, top - 25.0))
cd = bpy.data.cameras.new("CMP")
cd.lens, cd.clip_end = 35, 20000
cam = bpy.data.objects.new("CMP", cd)
sc.collection.objects.link(cam)
cam.location = eye
cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
if "golden" in ARGS:
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.color, sun.data.energy = (1.0, 0.80, 0.58), 5.0
    sun.rotation_euler = (math.radians(66.0), 0.0, sun.rotation_euler[2])
    nodes = sc.world.node_tree.nodes
    smooth_sky(sc.world)
if "snowy" in ARGS:
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.color, sun.data.energy = (0.95, 0.97, 1.0), 3.2
    sun.data.angle = math.radians(12.0)
    sun.rotation_euler = (math.radians(90.0 - 32.0), 0.0, math.radians(230.0))
    smooth_sky(sc.world, SNOWY_STOPS)
if "tourney" in ARGS:
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.color, sun.data.energy = (1.0, 0.95, 0.86), 4.2
    sun.rotation_euler = (math.radians(90.0 - 46.0), 0.0, math.radians(-30.0))
    smooth_sky(sc.world, TOURNEY_STOPS)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
try:
    sc.eevee.taa_render_samples = 48
except AttributeError:
    pass
sc.render.filepath = ARGS["out"]
bpy.ops.render.render(write_still=True)
print("RENDERED", ARGS["out"], flush=True)
