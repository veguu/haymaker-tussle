"""Piece 4: the jump preview (Blender Mastery 1, step 5): one full bounce as it plays in the game, the OLD clips
(Leap + Land, script-made) and the NEW hand-keyed clips (JumpUp + JumpAir + JumpLand from jump_clips.blend), each from
the game camera at 960 x 1080. The rig moves along the real bounce arc (up 45 studs/s at rest, gravity 196.2 plus the
+80 extra fall while falling), with the Idle's first frame held 20 frames before and after.

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/jump_preview.py

Writes art/out/jump_old_game.mp4 and art/out/jump_new_game.mp4 (ffmpeg then puts them side by side, looped 3 times).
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
FPS = 60
UP, G, EXTRA = 45.0, 196.2, 80.0
HOLD = 20

bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, "jump_clips.blend"))
scene = bpy.context.scene
scene.render.fps = FPS
rig = bpy.data.objects[r6_rig.RIG_NAME]
cameras = shots.setup(scene)
IDLE0 = bc.stance_clip()["frames"][0]["pose"]


def arc():
    """Heights (studs) and vertical speeds per frame of the bounce until touchdown."""
    h, vy, out, speeds = 0.0, UP, [], []
    while True:
        for _ in range(8):  # 8 sub-steps a frame
            a = -(G + (EXTRA if vy < 0 else 0))
            vy += a / (FPS * 8)
            h += vy / (FPS * 8)
        if h <= 0:
            return out, speeds
        out.append(h)
        speeds.append(vy)


HEIGHTS, SPEEDS = arc()
AIR = len(HEIGHTS)  # frames in the air


def read_action(name, frame):
    action = bpy.data.actions[name]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    scene.frame_set(frame)
    return {bone: r6_rig.read_values(r6_rig.local_transform(rig, bone)) for bone in r6_rig.BONES}


def sample_clip(clip, t):
    frames = clip["frames"]
    t = min(max(t, 0), clip["seconds"])
    for a, b in zip(frames, frames[1:]):
        if a["t"] <= t <= b["t"]:
            k = (t - a["t"]) / max(b["t"] - a["t"], 1e-9)
            return {j: tuple(x + (y - x) * k for x, y in zip(a["pose"][j], b["pose"].get(j, a["pose"][j])))
                    for j in a["pose"]}
    return frames[-1]["pose"]


SQUAT_FRAMES = 6  # Jump.SquatSeconds 0.1 at 60 fps


def new_sequence():
    """Crouch (JumpSquat over 0.1 s), then the arc SCRUBBED by vertical speed the way JumpAnims does it in the game
    (phase = 0.5 x (1 - vy / take-off speed): 0 at take-off, 0.5 at the top, 1 falling as fast as it rose), then land."""
    poses = [IDLE0] * HOLD
    squat_end = int(bpy.data.actions["JumpSquat"]["ht_end"])
    for i in range(SQUAT_FRAMES):
        poses.append(read_action("JumpSquat", 1 + round(i * (squat_end - 1) / (SQUAT_FRAMES - 1))))
    for i in range(AIR):
        phase = min(max(0.5 * (1 - SPEEDS[i] / UP), 0.0), 1.0)
        poses.append(read_action("JumpArc", 1 + round(phase * 60)))
    for f in range(1, int(bpy.data.actions["JumpLand"]["ht_end"]) + 1):
        poses.append(read_action("JumpLand", f))
    return poses + [IDLE0] * HOLD


def old_sequence():
    leap, land = bc.bake_leap(), bc.bake_land()
    squat = round(bc.JUMP_SQUAT * FPS)
    poses = [IDLE0] * (HOLD - squat)
    for i in range(squat):  # the old clip squatted on the ground before leaving it
        poses.append(sample_clip(leap, i / FPS))
    for i in range(AIR):
        poses.append(sample_clip(leap, bc.JUMP_SQUAT + i / FPS))
    for i in range(round(land["seconds"] * FPS) + 1):
        poses.append(sample_clip(land, i / FPS))
    return poses + [IDLE0] * HOLD


def render(name, poses, air_start):
    action, bag = new_clip(rig, name)
    memory = {}
    for index, pose in enumerate(poses):
        for bone in r6_rig.BONES:
            key_values(rig, bag, index + 1, bone, pose.get(bone, IDLE0[bone]), "LINEAR", memory)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    rig.animation_data_create()
    base = rig.location.copy()
    rig.keyframe_insert("location", frame=1)
    for index in range(len(poses)):
        i = index - air_start
        height = HEIGHTS[i] if 0 <= i < AIR else 0.0
        rig.location = (base.x, base.y, base.z + height)
        rig.keyframe_insert("location", frame=index + 1)
    path = os.path.join(OUT, f"{name}_game.mp4")
    print("VIDEO", shots.render_mp4(cameras["game"], path, 1, len(poses), fps=FPS, res=(960, 1080)))
    if name == "jump_new":
        side = os.path.join(OUT, f"{name}_side.mp4")
        print("VIDEO", shots.render_mp4(cameras["side"], side, 1, len(poses), fps=FPS, res=(960, 1080)))
    rig.location = base


render("jump_new", new_sequence(), HOLD + SQUAT_FRAMES)
render("jump_old", old_sequence(), HOLD)
print("AIR frames", AIR, "apex", round(max(HEIGHTS), 2))
