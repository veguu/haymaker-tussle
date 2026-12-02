"""Which way round the bow sits in the hand: the way it is now (A) beside the same bow turned half a turn about its
own length (B), aiming and in the guard, from the side and from behind like the game camera. A picture for the
owner to pick from (2026-11-30: "the bow is held the wrong way ... facing backwards"). Nothing is exported.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_hold_options.py

Writes design/kits/out/export/bow_hold_options.png.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[: sys.argv.index("--")] + ["--", "none"] if "--" in sys.argv else sys.argv + ["--", "none"]
import brief_views as views  # noqa: E402  (its own run is switched off by the "none" argument)

REST_GRIP, DRAWN_GRIP = Vector((0, -0.277, 2.381)), Vector((0, -0.979, 2.209))
BESIDE = -0.58


def held(blend, frame, model, grip, flipped):
    scene, rig, body = views.open_clip(blend, frame)
    bow = views.load(model)
    views.hold(rig, body, bow, "Left Arm", 0.0, grip=grip, beside=BESIDE)
    if flipped:
        # half a turn about the bow's own length, through the grip: the string goes to the far side
        rig.animation_data.action, action = None, rig.animation_data.action
        slot = action.slots[0] if action and action.slots else None
        for bone in rig.pose.bones:
            bone.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        bow.matrix_world = bow.matrix_world @ Matrix.Translation(grip) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-grip)
        bpy.context.view_layer.update()
        rig.animation_data.action = action
        if slot:
            rig.animation_data.action_slot = slot
    views.studio(empty=False)
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return scene, bow, grip


rows = []
for flipped, name in ((False, "A: as it is now"), (True, "B: turned half a turn")):
    row = []
    for blend, frame, model, grip, pose in (("bowshotfull.blend", 14, "archer_bow_drawn", DRAWN_GRIP, "aiming, full draw"),
                                           ("bow_guard.blend", 1, "archer_bow", REST_GRIP, "guard")):
        scene, bow, grip = held(blend, frame, model, grip, flipped)
        focus = bow.matrix_world @ grip
        focus = Vector((focus.x * 0.4, focus.y * 0.5, 3.6))
        cam = views.camera(scene, focus + Vector((-16, 0, 0)), focus, 8.2, (520, 520))
        row.append(views.shot(scene, f"hold_{int(flipped)}_{frame}_side", f"{name} | {pose} | from the side"))
        views.aim(cam, focus + Vector((-7, 10, 6)), focus, 8.6)
        row.append(views.shot(scene, f"hold_{int(flipped)}_{frame}_game", f"{name} | {pose} | from behind"))
    rows.append(row)
path = views.shots.sheet(rows, os.path.join(views.MODELS, "bow_hold_options.png"))
for row in rows:
    for cell in row:
        os.remove(cell)
print("SHEET", path)
