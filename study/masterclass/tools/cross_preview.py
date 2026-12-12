"""Cross Burn: a real-speed preview film of the master from its scene camera (Workbench, 60 fps, frame numbers stamped).

"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b out/crossburn/crossburn.blend --python tools/cross_preview.py -- [out.mp4]

Renders what was keyed, nothing more: no effects, sound or grade (those come from the effects script and Studio).
Does not save the master.
"""
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
out = argv[0] if argv else os.path.join(os.path.dirname(bpy.data.filepath), "crossburn_preview.mp4")
sc.camera = bpy.data.objects["CrossCam"]
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type = "STUDIO", "MATERIAL"
sh.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
sc.render.fps, sc.render.fps_base = 60, 1
sc.render.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker"):
    setattr(sc.render, "use_stamp_" + k, False)
sc.render.use_stamp_frame = True
sc.render.use_stamp_marker = True
sc.render.image_settings.media_type = "VIDEO" if hasattr(sc.render.image_settings, "media_type") else None
sc.render.image_settings.file_format = "FFMPEG"
sc.render.ffmpeg.format, sc.render.ffmpeg.codec = "MPEG4", "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("cross_preview: %s, frames %d-%d at 60 fps" % (out, sc.frame_start, sc.frame_end))
