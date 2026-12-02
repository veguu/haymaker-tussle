"""Piece 4: show the OLD game's script-made jump (bake_leap), air kick (bake_kick = "KickDown") and landing (bake_land)
on the R6 rig, as contact sheets, so the owner can say what to keep before the new clips are keyed by hand in Blender.

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/preview_old_air.py

Writes art/old_clips/Old_<clip>.png (side, game and front rows, 6 moments each).
"""
import os
import sys

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import shots  # noqa: E402

bc = r6_rig.build_clips
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "old_clips")
os.makedirs(OUT, exist_ok=True)
FPS = 60

bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
scene = bpy.context.scene
scene.render.fps = FPS
rig = bpy.data.objects[r6_rig.RIG_NAME]
for name in r6_rig.BONES:
    rig.pose.bones[name].rotation_mode = "ZYX"
cameras = shots.setup(scene)


def sample(clip, t):
    frames = clip["frames"]
    t = min(max(t, 0), clip["seconds"])
    for a, b in zip(frames, frames[1:]):
        if a["t"] <= t <= b["t"]:
            k = (t - a["t"]) / max(b["t"] - a["t"], 1e-9)
            pose = {}
            for joint in set(a["pose"]) | set(b["pose"]):
                va = a["pose"].get(joint, (0, 0, 0, 0, 0, 0))
                vb = b["pose"].get(joint, va)
                pose[joint] = tuple(x + (y - x) * k for x, y in zip(va, vb))
            return pose
    return frames[-1]["pose"]


def key_clip(clip):
    rig.animation_data_clear()
    count = round(clip["seconds"] * FPS)
    for frame in range(count + 1):
        r6_rig.set_pose(rig, sample(clip, frame / FPS))
        for name in r6_rig.BONES:
            pb = rig.pose.bones[name]
            pb.keyframe_insert("rotation_euler", frame=frame + 1)
            pb.keyframe_insert("location", frame=frame + 1)
    return count + 1


for name, clip in {"Leap": bc.bake_leap(), "KickDown": bc.bake_kick(), "Land": bc.bake_land()}.items():
    last = key_clip(clip)
    picks = [1 + round((last - 1) * i / 5) for i in range(6)]
    labels = [f"{name} {(f - 1) / FPS:.2f}s" for f in picks]
    print("SHEET", shots.contact_sheet(scene, cameras, picks, labels, OUT, f"Old_{name}", views=("side", "game", "front")))
