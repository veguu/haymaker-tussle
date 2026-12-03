"""An island of Map 4 AS A FIGHTER SEES IT (map4-3, 2026-12-02): the checks that compare_render.py's close camera
cannot give. Light A (tournament day). Never saves the blend.

    blender -b <castle build>.blend -P castle_views.py -- --x=<arena x> --z=<arena z> --top=<island top> --out=<prefix>

Writes <prefix>_eye.png (the game camera of a fighter at the arena's middle: 12 behind, 9.5 up, field of view 70,
1920 x 1080, cropped to the middle half, so a pixel is a pixel of a 1080p screen), <prefix>_edge.png (the same from a
fighter standing at the floor's edge nearest the island) and <prefix>_air.png (a fighter launched 70 studs up). The
film is transparent: castle_eye_sheet.py lays the sky and the game's haze over them.
"""
import math
import sys

import bpy
from mathutils import Vector

ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
x, z, top = float(ARGS["x"]), float(ARGS["z"]), float(ARGS["top"])
sc = bpy.context.scene
d = math.hypot(x, z)
ux, uy = x / d, -z / d  # Blender: y = -z
look = Vector((x, -z, top + 22.0))
sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun.data.color, sun.data.energy = (1.0, 0.95, 0.86), 4.2
sun.rotation_euler = (math.radians(90.0 - 46.0), 0.0, math.radians(-30.0))
sc.render.engine = "BLENDER_EEVEE"
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.render.use_border, sc.render.use_crop_to_border = True, True
sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = 0.25, 0.75, 0.25, 0.75
try:
    sc.eevee.taa_render_samples = 32
except AttributeError:
    pass
for name, back, up in (("eye", -12.0, 9.5), ("edge", 168.0, 9.5), ("air", -12.0, 70.0)):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit, cd.angle_y, cd.clip_end = "VERTICAL", math.radians(70.0), 20000
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((ux * back, uy * back, up))
    cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = ARGS["out"] + "_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath, flush=True)
