"""Fighter's-eye views of a map from mid-arena, N/E/S/W, plus one from high over the lobby side (map2-6).

    blender -b <map>.blend -P views_render.py -- --out=<folder> [--golden] [--res=960]

EEVEE, 24 mm; --golden puts Map 2's light (his pick A) on the scene. Never saves the blend.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

# THE SKY NEVER SPLITS (owner 2026-11-20 and again 2026-11-26: "you can still transition from one color to another
# smoothly, but it should NEVER be a direct split"): one eased gradient, pale warm at the horizon through pale blue
# to blue overhead, the horizon's pale carried on below it (Map 1's sky). The first preview ramp blended LINEARLY
# through a muddy grey stop 8 degrees up, which read as a peach band, a grey stripe, then blue.
SKY_STOPS = ((0.0, (250, 218, 180)), (0.22, (196, 208, 224)), (0.7, (88, 146, 212)))


def smooth_sky(world):
    ramp = next((nd for nd in world.node_tree.nodes if nd.bl_idname == "ShaderNodeValToRGB"), None)
    if ramp is None:
        return False
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = SKY_STOPS[0][0]
    cr.elements[0].color = tuple((v / 255.0) ** 2.2 for v in SKY_STOPS[0][1]) + (1.0,)
    for pos, c in SKY_STOPS[1:]:
        e = cr.elements.new(pos)
        e.color = tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)
    return True


ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
out = ARGS["out"]
os.makedirs(out, exist_ok=True)
res = int(ARGS.get("res", 960))
sc = bpy.context.scene
W = lambda x, z, y: Vector((x, -z, y))
if "golden" in ARGS:
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.color, sun.data.energy = (1.0, 0.80, 0.58), 5.0
    sun.rotation_euler = (math.radians(66.0), 0.0, sun.rotation_euler[2])
    smooth_sky(sc.world)
views = {"N": (W(0, 60, 7), W(0, -600, 60)), "E": (W(-60, 0, 7), W(600, 0, 60)), "S": (W(0, -60, 7), W(0, 600, 60)),
         "W": (W(60, 0, 7), W(-600, 0, 60)), "Over": (W(380, 760, 460), W(-40, -420, -40))}
cd = bpy.data.cameras.new("VIEW")
cd.lens, cd.clip_end = 24, 20000
cam = bpy.data.objects.new("VIEW", cd)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res, res * 9 // 16, 100
try:
    sc.eevee.taa_render_samples = 24
except AttributeError:
    pass
for k, (eye, look) in views.items():
    if "only" in ARGS and k not in ARGS["only"].split(","):
        continue
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, f"view_{k}.png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", k, flush=True)
