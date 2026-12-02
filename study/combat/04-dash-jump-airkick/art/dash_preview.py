"""Piece 4: the dash preview: the Idle's first frame held, DashLunge (art/dash_clips.blend, spline), then the Idle,
from the side and the game camera at 960 x 1080 (60 fps). The game plays the clip over the Sprint and fades it out
over its last part; here it ends on the Idle's first frame.

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/dash_preview.py
"""
import os
import sys

import bpy

ART = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ART, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
OUT = os.path.join(ART, "out")
HOLD = 20
bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, "dash_clips.blend"))
scene = bpy.context.scene
scene.render.fps = 60
rig = bpy.data.objects[r6_rig.RIG_NAME]
cameras = shots.setup(scene)
sys.path.insert(0, ART)
import stance_fix  # noqa: E402

IDLE0 = stance_fix.IDLE0  # the flat-foot Idle (owner 2026-11-27)


def read_action(name, frame):
    action = bpy.data.actions[name]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    scene.frame_set(frame)
    return {bone: r6_rig.read_values(r6_rig.local_transform(rig, bone)) for bone in r6_rig.BONES}


end = int(bpy.data.actions["DashLunge"]["ht_end"])
poses = [IDLE0] * HOLD + [read_action("DashLunge", f) for f in range(1, end + 1)] + [IDLE0] * HOLD
action, bag = new_clip(rig, "dash_preview")
memory = {}
for index, pose in enumerate(poses):
    for bone in r6_rig.BONES:
        key_values(rig, bag, index + 1, bone, pose.get(bone, IDLE0[bone]), "LINEAR", memory)
rig.animation_data.action = action
rig.animation_data.action_slot = action.slots[0]
for view in ("side", "game"):
    print("VIDEO", shots.render_mp4(cameras[view], os.path.join(OUT, f"dash_{view}.mp4"), 1, len(poses), fps=60,
                                    res=(960, 1080)))
