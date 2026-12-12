# Shrinks finished pictures to the game's 256 px size (Blender's image scaler, alpha kept), for pictures drawn
# elsewhere (the Codex-drawn kit emblems, 2026-12-12) before upload.
#
# Run: blender -b --factory-startup --python design/ui_style/icons/shrink.py -- <out_dir> <png> [<png> ...]

import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :]
OUT, FILES = argv[0], argv[1:]
for path in FILES:
	img = bpy.data.images.load(os.path.abspath(path))
	img.scale(256, 256)
	img.filepath_raw = os.path.join(os.path.abspath(OUT), os.path.basename(path))
	img.file_format = "PNG"
	img.save()
	print("SHRUNK", os.path.basename(path))
