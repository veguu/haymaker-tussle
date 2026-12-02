"""Piece 4: the Idle loop re-keyed in Blender with the lead (blue) foot flat (stance_fix.flat_left on every frame).

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/idle_clips.py

The owner (2026-11-27): "the blue leg should have its foot planted on the ground, but only the heel is because it is
tilted forwards". Keys the 48 stance frames (every 3rd frame at 60 fps, linear, like the old export) on the R6 rig as
the action "Idle" (loop, priority Idle), saves art/idle_clips.blend and a contact sheet; export_study_clip.py then
writes src/shared/Idle.luau.
"""
import os
import sys

import bpy

ART = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ART, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
sys.path.insert(0, ART)
import r6_rig  # noqa: E402
import shots  # noqa: E402
import stance_fix  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

OUT = os.path.join(ART, "out")
FPS = 60

bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
scene = bpy.context.scene
scene.render.fps = FPS
rig = bpy.data.objects[r6_rig.RIG_NAME]
for name in ("Right Arm", "Left Arm"):
    rig.pose.bones[name].rotation_mode = "QUATERNION"
cameras = shots.setup(scene)

clip, frames = stance_fix.idle_frames()
action, bag = new_clip(rig, "Idle")
memory = {}
last = 1
for f in frames:
    frame = 1 + round(f["t"] * FPS)
    for bone in r6_rig.BONES:
        key_values(rig, bag, frame, bone, f["pose"][bone], "LINEAR", memory)
    last = frame
action["ht_loop"] = True
action["ht_priority"] = "Idle"
action["ht_start"] = 1
action["ht_end"] = last
action.use_fake_user = True
rig.animation_data.action = action
rig.animation_data.action_slot = action.slots[0]
print("KEYED Idle frames", len(frames), "last", last)
sheet = [1, 37, 73, 109]
print("SHEET", shots.contact_sheet(scene, cameras, sheet, [f"Idle f{f}" for f in sheet], OUT, "Idle_flat",
                                   views=("side", "game", "front")))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ART, "idle_clips.blend"))
print("SAVED idle_clips.blend")
