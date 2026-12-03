"""Map 4's own look-round for a castle.py build (map4-4, 2026-12-02). Light A, the sky, a plain honey floor of 180 and one
fighter for scale; no haze (say so when showing it). Never saves the blend.

    blender -b <castle build>.blend -P castle_check.py -- --out=<folder> [--views=<names>] [--cull] [--size=960x540] [--haze]

Views: "az:<degrees>" a fighter at the middle turned to that bearing (0 east, 90 north: the castle), "rim:<degrees>" the same
from the floor's edge on that side (camera 12 behind a fighter 6 from the edge), "far:<degrees>" from the opposite edge,
"stand:<degrees>" hovering before a stand (40 off the rim side), "isle:<x>,<y>,<top>,<dist>" an island at compare_render.py's
framing (Blender x, y), "top:<x>,<y>,<z>,<dist>" from above. --cull hides back faces, as Roblox does. --haze mixes the layout's
distance haze in (the same density as castle_layout.blend's HT_Fog, read here as HAZE).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
out = ARGS["out"]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare_render.py"), encoding="utf-8").read()
ns = {}
exec(src[src.index("TOURNEY_STOPS"):src.index("ARGS = dict")], {"SKY_STOPS": ()}, ns)  # noqa: S102  (its light A sky)
ns["smooth_sky"](sc.world, ns["TOURNEY_STOPS"])
sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun.data.color, sun.data.energy = (1.0, 0.95, 0.86), 4.2
sun.rotation_euler = (math.radians(44.0), 0.0, math.radians(-30.0))
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name.startswith("Proxy") or "_Floor" in o.name):
        o.hide_render = True


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*((v / 255.0) ** 2.2 for v in rgb), 1.0)
    b.inputs["Roughness"].default_value = 0.9
    return m


bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=180, depth=10, location=(0, 0, -5))
bpy.context.object.data.materials.append(flat("ChkFloor", (200, 172, 124)))
fig = []
for sx, sy, sz, z, col in ((2, 1, 2, 2, (60, 90, 170)), (1, 1, 1, 4, (226, 174, 134)), (2, 1, 2, 0, (60, 50, 50))):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + sz / 2))
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    o.data.materials.append(flat("ChkFig", col))
    fig.append((o, z + sz / 2))
if "cull" in ARGS:
    for m in bpy.data.materials:
        m.use_backface_culling = True
W, H = (int(v) for v in ARGS.get("size", "960x540").split("x"))
sc.render.engine = "BLENDER_EEVEE"
sc.render.film_transparent = False
sc.render.use_border = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.image_settings.file_format = "PNG"
try:
    sc.eevee.taa_render_samples = 24
except AttributeError:
    pass
for k, v in enumerate(ARGS.get("views", "az:90 az:0 az:180 az:270").split()):
    kind, val = v.split(":")
    q = [float(x) for x in val.split(",")]
    fov = 70.0
    for o, _z in fig:
        o.hide_render = kind not in ("az", "rim", "far")
    if kind in ("az", "rim", "far"):
        a = math.radians(q[0])
        d = Vector((math.cos(a), math.sin(a), 0))
        p = d * {"az": 0.0, "rim": 174.0, "far": -170.0}[kind]
        eye = p - d * 12.0 + Vector((0, 0, 9.5))
        look = eye + d * 100 + Vector((0, 0, 14.0 if len(q) < 2 else q[1]))
        for o, z in fig:
            o.location = (p.x, p.y, z)
            o.rotation_euler = (0, 0, a - math.pi / 2)
    elif kind == "stand":
        a = math.radians(q[0])
        d = Vector((math.cos(a), math.sin(a), 0))
        eye, look, fov = d * 75.0 + Vector((0, 0, 62.0)), d * 285.0 + Vector((0, 0, 22.0)), 62.0
    elif kind == "isle":
        x, y, top, dist = q
        d = Vector((x, y, 0)).normalized()
        eye, look, fov = Vector((x, y, top + 45.0)) - d * dist, Vector((x, y, top + (q[4] if len(q) > 4 else -25.0) if False else top)), 34.0
    else:
        x, y, z, dist = q
        d = Vector((x, y, 0)).normalized()
        eye, look, fov = Vector((x, y, z + dist * 0.6)) - d * dist * 0.8, Vector((x, y, z)), 40.0
    cd = bpy.data.cameras.new("Chk")
    cd.sensor_fit, cd.angle_y, cd.clip_end, cd.clip_start = "VERTICAL", math.radians(fov), 20000, 0.5
    cam = bpy.data.objects.new("Chk", cd)
    sc.collection.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = os.path.join(out, "v%02d_%s_%s.png" % (k, kind, val.replace(",", "_").replace("-", "m").split(".")[0]))
    bpy.ops.render.render(write_still=True)
    print("VIEW", v, flush=True)
