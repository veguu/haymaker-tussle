"""Renders an emote master at real speed (every 2nd frame at 30 a second) from its GameCam, twice round the loop, to
animations/hand/q/emote/films/<Clip>.mp4. Sets no pose.

  blender -b animations/hand/q/emote/<Clip>.blend --python animations/hand/q/emote/emote_film.py"""
import os
import subprocess
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
FFMPEG = os.environ.get("FFMPEG") or "ffmpeg"
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 480, 480
tmp = tempfile.mkdtemp()
n = 0
for lap in range(2):
    for f in range(0, sc.frame_end, 2):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(tmp, "f%04d.png" % n)
        bpy.ops.render.render(write_still=True)
        n += 1
os.makedirs(os.path.join(HERE, "films"), exist_ok=True)
out = os.path.join(HERE, "films", CLIP + ".mp4")
subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(tmp, "f%04d.png"),
                "-pix_fmt", "yuv420p", "-vcodec", "libx264", out], check=True)
print("FILM", out)
