"""Renders single test poses on the R6 rig in a row, from behind (the game camera) and from the right side, and
prints the lowest point of the body for each, so an axis's direction is SEEN before keying with it (vault field
note: measure, don't assume). Study picture only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/pose_probe.py -- <poses.json> <out.png>

poses.json: [ { "label": "...", "pose": { "<joint>": [rx, ry, rz, px, py, pz], ... } }, ... ]
(joints missing from a pose are at rest)
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onion  # noqa: E402  (reuses its scene helpers; running it with no clips does nothing)
import r6_rig  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
poses = json.load(open(os.path.abspath(args[0]), encoding="utf-8"))
out = os.path.abspath(args[1])

scene = onion.reset()
onion.floor(scene)
rig, body = r6_rig.build_rig()
body.hide_render = True
spacing = 5.0
lows = []
for k, item in enumerate(poses):
    g = onion.ghost(scene, rig, body, item["pose"], onion.time_colour(k / max(len(poses) - 1, 1)), 1.0)
    g.location.x -= (k - (len(poses) - 1) / 2) * spacing
    zs = [(g.matrix_world @ v.co).z for v in g.data.vertices]
    lows.append((item["label"], min(zs)))
n = len(poses)
scene.render.resolution_x, scene.render.resolution_y = 1800, 420
cam = onion.camera(scene, "behind", (0.0, 30.0, 6.0), (0, 0, 2.6), ortho=n * spacing * 1.02)
onion.render(scene, cam, out.replace(".png", "_behind.png"))
side = onion.camera(scene, "side", (60.0, 0.0, 3.0), (0, 0, 2.6), ortho=n * spacing * 1.02)
# from the side the row overlaps; stack them in depth instead by moving each ghost along Y as well
for obj in scene.collection.objects:
    if obj.name.startswith("ghost"):
        obj.location.y = obj.location.x
        obj.location.x = 0
onion.render(scene, side, out.replace(".png", "_side.png"))
for label, low in lows:
    print(f"POSE {label}: lowest point {low:+.2f} studs above the floor")
