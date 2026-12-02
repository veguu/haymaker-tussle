"""Piece 4: the air kick preview: a bounce jump, the kick pressed at the top, the lunge down (Config.Kick: startup 0.08 s,
then 45 studs/s along 40 deg down), the touchdown and the landing, as JumpAnims plays them in the game: the kick
(Action2) plays over the landing until its strike (f17), then fades out into the landing over KICK_OUT.

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/kick_preview.py

Needs art/kick_clips.blend (spline) and art/jump_clips.blend. Writes art/out/kick_game.mp4 and kick_side.mp4.
"""
import math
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
FPS = 60
UP, G, EXTRA = 45.0, 196.2, 80.0
LUNGE, PITCH = 45.0, 40.0
STARTUP = 5  # frames (0.08 s)
STRIKE = 17  # the kick clip's strike frame
KICK_IN = 6  # frames (0.1 s): KickAir -> KickLand
HOLD, SQUAT_FRAMES = 20, 6

bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, "kick_clips.blend"))
with bpy.data.libraries.load(os.path.join(ART, "jump_clips.blend")) as (src, dst):
    dst.actions = [n for n in src.actions if n in ("JumpSquat", "JumpArc", "JumpLand")]
scene = bpy.context.scene
scene.render.fps = FPS
rig = bpy.data.objects[r6_rig.RIG_NAME]
cameras = shots.setup(scene)
IDLE0 = bc.stance_clip()["frames"][0]["pose"]


def read_action(name, frame):
    action = bpy.data.actions[name]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    scene.frame_set(frame)
    return {bone: r6_rig.read_values(r6_rig.local_transform(rig, bone)) for bone in r6_rig.BONES}


def mix(a, b, k):
    return {j: tuple(x + (y - x) * k for x, y in zip(a[j], b[j])) for j in a}


def sequence():
    """v2: KickAir from the press (held on its last frame while still airborne); on the floor, once the strike (f17) has
    played, KickLand takes over (a KICK_IN crossfade) and runs to the Idle. JumpLand is not used after a kick."""
    poses, heights = [IDLE0] * HOLD, [0.0] * HOLD
    end = int(bpy.data.actions["JumpSquat"]["ht_end"])
    for i in range(SQUAT_FRAMES):
        poses.append(read_action("JumpSquat", 1 + round(i * (end - 1) / (SQUAT_FRAMES - 1))))
        heights.append(0.0)
    h, vy, kick_frame, grounded, land_frame = 0.0, UP, None, False, None
    kick_end = int(bpy.data.actions["KickAir"]["ht_end"])
    land_end = int(bpy.data.actions["KickLand"]["ht_end"])
    while True:
        if not grounded:
            for _ in range(8):
                vy += -(G + (EXTRA if vy < 0 else 0)) / (FPS * 8)
                h += vy / (FPS * 8)
            if h <= 0:
                h, grounded = 0.0, True
        if kick_frame is None and vy <= 0:
            kick_frame = 1  # pressed at the top
        elif kick_frame is not None and land_frame is None:
            kick_frame += 1
            if kick_frame == 1 + STARTUP and not grounded:
                vy -= LUNGE * math.sin(math.radians(PITCH))
        if grounded and land_frame is None and kick_frame is not None and kick_frame >= STRIKE:
            land_frame = 0
        if land_frame is not None:
            land_frame += 1
        arc_phase = min(max(0.5 * (1 - vy / UP), 0.0), 1.0)
        pose = read_action("JumpArc", 1 + round(arc_phase * 60))
        if kick_frame is not None:
            kick = read_action("KickAir", min(kick_frame, kick_end))
            pose = mix(pose, kick, min(kick_frame / 3, 1.0))
        if land_frame is not None:
            land = read_action("KickLand", min(land_frame, land_end))
            pose = mix(pose, land, min(land_frame / KICK_IN, 1.0))
        poses.append(pose)
        heights.append(h)
        if land_frame is not None and land_frame >= land_end:
            break
    return poses + [IDLE0] * HOLD, heights + [0.0] * HOLD


def render(poses, heights):
    action, bag = new_clip(rig, "kick_preview")
    memory = {}
    for index, pose in enumerate(poses):
        for bone in r6_rig.BONES:
            key_values(rig, bag, index + 1, bone, pose.get(bone, IDLE0[bone]), "LINEAR", memory)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    base = rig.location.copy()
    for index, height in enumerate(heights):
        rig.location = (base.x, base.y, base.z + height)
        rig.keyframe_insert("location", frame=index + 1)
    for view in ("game", "side"):
        path = os.path.join(OUT, f"kick_{view}.mp4")
        print("VIDEO", shots.render_mp4(cameras[view], path, 1, len(poses), fps=FPS, res=(960, 1080)))


render(*sequence())
