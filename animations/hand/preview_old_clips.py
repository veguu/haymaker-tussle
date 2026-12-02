"""Preview the OLD script-made idle (stance_clip) and Sprint (bake_sprint) from animations/build_clips.py on the R6
rig, so the owner can judge them before the new Blender idle/run (2026-11-26, owner: "Show the old ones").

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/preview_old_clips.py

Writes out/Old_<clip>_<view>.mp4 (real speed, looped) and keys the clips on the rig in out/old_clips.blend.
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402
import shots  # noqa: E402

bc = r6_rig.build_clips
OUT = os.path.join(r6_rig.HERE, "out")
FPS = 60

bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
scene = bpy.context.scene
scene.render.fps = FPS
rig = bpy.data.objects[r6_rig.RIG_NAME]
for name in r6_rig.BONES:
    rig.pose.bones[name].rotation_mode = "ZYX"
cameras = shots.setup(scene)


def sample(clip, t):
    """The clip's pose at time t (looped), each channel lerped between its two nearest samples."""
    frames = clip["frames"]
    t %= clip["seconds"]
    for a, b in zip(frames, frames[1:]):
        if a["t"] <= t <= b["t"]:
            k = (t - a["t"]) / max(b["t"] - a["t"], 1e-9)
            pose = {}
            for joint in set(a["pose"]) | set(b["pose"]):
                va = a["pose"].get(joint, (0, 0, 0, 0, 0, 0))
                vb = b["pose"].get(joint, va)
                pose[joint] = tuple(x + (y - x) * k for x, y in zip(va, vb))
            return pose
    return frames[0]["pose"]


def key_clip(clip, loops):
    rig.animation_data_clear()
    count = round(clip["seconds"] * loops * FPS)
    for frame in range(count + 1):
        r6_rig.set_pose(rig, sample(clip, frame / FPS))
        for name in r6_rig.BONES:
            pb = rig.pose.bones[name]
            pb.keyframe_insert("rotation_euler", frame=frame + 1)
            pb.keyframe_insert("location", frame=frame + 1)
    return count + 1


clips = {"Idle": (bc.stance_clip(), 2), "Sprint": (bc.bake_sprint(), 6)}
for name, (clip, loops) in clips.items():
    last = key_clip(clip, loops)
    for view in ("game", "side", "front"):
        path = os.path.join(OUT, f"Old_{name}_{view}.mp4")
        print("VIDEO", shots.render_mp4(cameras[view], path, 1, last, fps=FPS))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "old_clips.blend"))
