"""The Archer's string check: opens a bow clip's .blend, holds the REAL bow in the left hand the way the game does
(Config/KitWeapons Bow: the drawn model while the string is pulled, the resting one otherwise, `Beside` 0.58 toward
the body), and measures, on every frame, how far the drawing hand's point is from the string's nock point.

The full-draw frames must keep the hand on the string (about 0.4 studs or less; Studio measured 0.36 on the v1
clips). Optionally renders game-camera stills with the bow shown, for the review sheet.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_check.py -- <clip.blend> [first last] [render_dir]
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[: sys.argv.index("--")] + ["--", "none"] if "--" in sys.argv else sys.argv + ["--", "none"]
import brief_views as views  # noqa: E402  (its own run is switched off by the "none" argument)
import r6_rig  # noqa: E402
import shots  # noqa: E402

BESIDE = -0.58  # KitWeapons Bow.Beside, toward the body (the left arm's +X in the game is -X here)
HAND = 0.3  # KitWeapons Hand: the hand's point, studs up from the arm's end

blend = args[0]
scene, rig, body = views.open_clip(blend, 1)
action = rig.animation_data.action
first = int(args[1]) if len(args) > 2 else int(action["ht_start"])
last = int(args[2]) if len(args) > 2 else int(action["ht_end"])
out_dir = args[3] if len(args) > 3 else None

drawn = views.load("archer_bow_drawn")
rest = views.load("archer_bow")
views.hold(rig, body, drawn, "Left Arm", 0.0, grip=views.BOW_DRAWN_GRIP, beside=BESIDE)
views.hold(rig, body, rest, "Left Arm", 0.0, grip=views.BOW_REST_GRIP, beside=BESIDE)

# The right hand's point in the rest pose, carried by the arm bone.
group = body.vertex_groups["Right Arm"].index
points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
rest_hand = Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points) + HAND))
bone = rig.data.bones["Right Arm"]
local_hand = (rig.matrix_world @ bone.matrix_local).inverted() @ rest_hand
nock_local = views.BOW_DRAWN_GRIP + Vector((0, views.DRAW, 0))

if out_dir:
    views.studio(empty=False)
    os.makedirs(out_dir, exist_ok=True)
    cam = shots.setup(scene)["game"]
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 480, 540

line = []
for frame in range(first, last + 1):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    hand = rig.matrix_world @ rig.pose.bones["Right Arm"].matrix @ local_hand
    nock = drawn.matrix_world @ nock_local
    gap = (hand - nock).length
    line.append(f"{frame}:{gap:.2f}")
    if out_dir:
        pulled = gap < 1.0
        drawn.hide_render, rest.hide_render = not pulled, pulled
        scene.render.filepath = os.path.join(out_dir, f"f_{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
print("NOCK GAP", os.path.basename(blend), " ".join(line))
