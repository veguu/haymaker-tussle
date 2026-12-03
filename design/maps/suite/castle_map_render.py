"""Pictures of the WHOLE painted Map 4 in the layout's own light and haze, headless (map4-4, 2026-12-02). Opens the saved layout,
puts the map in with castle_map_in.py, renders, saves nothing.

    blender -b ../out/suite/castle_r1/castle_layout.blend -P castle_map_render.py -- --src=<castle.blend> --out=<folder>
        [--views=<names>] [--size=1600x900] [--clear]      (--clear: no haze)

A view is a camera's name, optionally @frame ("Look_Turn_North@430"), or "game:<bearing>:<x>,<y>" (the GAME's own camera behind a
fighter there: 12 back, 7.7 up, 13.5 degrees down, field of view 70), or "level:<bearing>:<x>,<y>" (the same, looking level), "up:..." (12 up), or "plan" (straight down). --before: everything where it was
before castle_push.py; --nodragon; --depth (a distance picture d*.png beside each v*.png).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
out = os.path.abspath(ARGS["out"])
os.makedirs(out, exist_ok=True)
g = {"HERE": HERE, "MAP_SRC": os.path.abspath(ARGS["src"]), "__file__": os.path.join(HERE, "castle_map_in.py"), "__name__": "castle_map_in"}
exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)  # noqa: S102
print("IN", g["result"], flush=True)
sc = bpy.context.scene
if "clear" in ARGS:
    bpy.data.node_groups["HT_Fog"].nodes["Density"].outputs[0].default_value = 0.0
if "before" in ARGS:  # the stands and islands where they were first built (before castle_push.py), for a before / now sheet
    for o in bpy.data.objects:
        if o.name.startswith("Map_Castle_") and o.name.split("_")[4] in g["pu"]["PUSH"]:
            o.data.transform(g["pu"]["matrix"](o.name.split("_")[4]).inverted())
if "nodragon" in ARGS:
    for o in bpy.data.collections["Map4 dragon on its loop"].all_objects:
        o.hide_render = True
W, H = (int(v) for v in ARGS.get("size", "1600x900").split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.image_settings.file_format = "PNG"


def dummy():
    """A fighter to stand in front of the game camera."""
    objs = []
    for sx, sy, sz, x, z, col in ((0.95, 0.95, 2, -0.5, 1, (40, 48, 70)), (0.95, 0.95, 2, 0.5, 1, (40, 48, 70)), (2, 1, 2, 0, 3, (60, 90, 170)), (0.95, 0.95, 2, -1.5, 3, (234, 184, 146)), (0.95, 0.95, 2, 1.5, 3, (234, 184, 146)), (1.2, 1.2, 1.2, 0, 4.65, (234, 184, 146))):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name, o.scale = "Chk_Fighter", (sx, sy, sz)
        m = bpy.data.materials.new("Chk")
        m.use_nodes = True
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*((v / 255) ** 2.2 for v in col), 1)
        o.data.materials.append(m)
        objs.append((o, x, z))
    return objs


D_ = dummy()
for k, v in enumerate(ARGS.get("views", "Look_Turn_North@430 Look_Turn_East@300 Look_Turn_West@60 Look_Turn_South@120").split()):
    v, _, fr = v.partition("@")
    sc.frame_set(int(fr or 1))
    for o, _x, _z in D_:
        o.hide_render = True
    if v.startswith("plan"):  # straight down on the whole ring
        cd = bpy.data.cameras.new("G")
        cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", 2100.0, 1.0, 30000
        cam = bpy.data.objects.new("G", cd)
        sc.collection.objects.link(cam)
        cam.location = (0, 30, 440)
        cd.clip_end = 2000
    elif v.split(":")[0] in ("game", "level", "up"):
        kind, az, at = v.split(":")
        x, y = (float(q) for q in at.split(","))
        a = math.radians(float(az))
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((math.sin(a), -math.cos(a), 0))
        for o, ox, oz in D_:
            o.hide_render = False
            o.location = Vector((x, y, oz)) + s * ox
            o.rotation_euler = (0, 0, a - math.pi / 2)
        tilt = math.radians({"game": -13.5, "level": 0.0, "up": 12.0}[kind])
        cd = bpy.data.cameras.new("G")
        cd.sensor_fit, cd.angle_y, cd.clip_start, cd.clip_end = "VERTICAL", math.radians(70), 0.3, 30000
        cam = bpy.data.objects.new("G", cd)
        sc.collection.objects.link(cam)
        cam.location = Vector((x, y, 7.7 + (0 if kind == "game" else 1.0))) - d * 12.0
        cam.rotation_euler = (d * math.cos(tilt) + Vector((0, 0, math.sin(tilt)))).to_track_quat("-Z", "Y").to_euler()
    else:
        cam = bpy.data.objects[v]
    sc.camera = cam
    sc.render.filepath = os.path.join(out, "v%02d_%s.png" % (k, v.replace(":", "_").replace(",", "_")))
    bpy.ops.render.render(write_still=True)
    if "depth" in ARGS:  # the same view as distance: 16 bit, 0 at the camera, white at 2,000 studs and for the sky (castle_blur_sheet.py)
        dm = bpy.data.materials.get("Chk_Depth")
        if dm is None:
            dm = bpy.data.materials.new("Chk_Depth")
            dm.use_nodes = True
            nt = dm.node_tree
            nt.nodes.clear()
            cdn, mt, em, oo = (nt.nodes.new(t) for t in ("ShaderNodeCameraData", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
            mt.operation, mt.inputs[1].default_value = "DIVIDE", 2000.0
            nt.links.new(cdn.outputs["View Distance"], mt.inputs[0])
            nt.links.new(mt.outputs[0], em.inputs["Color"])
            nt.links.new(em.outputs[0], oo.inputs["Surface"])
            DW = bpy.data.worlds.new("Chk_White")
            DW.use_nodes = True
            next(n for n in DW.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (1, 1, 1, 1)
        vl, wo, vt, p0, cdp = sc.view_layers[0], sc.world, sc.view_settings.view_transform, sc.render.filepath, sc.render.image_settings.color_depth
        vl.material_override, sc.world, sc.view_settings.view_transform = dm, bpy.data.worlds["Chk_White"], "Raw"
        sc.render.image_settings.color_depth, sc.render.filepath = "16", p0.replace("%sv" % os.sep, "%sd" % os.sep)
        bpy.ops.render.render(write_still=True)
        vl.material_override, sc.world, sc.view_settings.view_transform = None, wo, vt
        sc.render.image_settings.color_depth, sc.render.filepath = cdp, p0
    print("VIEW", v, flush=True)
