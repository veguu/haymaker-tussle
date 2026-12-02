"""Piece 4: the air kick's clip, keyed by hand on the R6 rig in Blender (same route as jump_clips.py).

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/kick_clips.py -- block
  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/kick_clips.py -- spline

The owner (2026-11-27): "like a falling kick that changes your jump animation to make it clearly distinct. you can make
it a roundhouse kick if you want"; picked "Falling roundhouse" and "Half twist" (hips and torso twist ~120 deg into the
kick, then unwind into the landing). Timed to Config.Kick at 60 fps: startup 0.08 s (f1-f6), active 0.18 s (f6-f17),
then the follow-through held while falling and the unwind into the landing's first pose (the jump's REACH DOWN = the
landing's TOUCH, so the kick hands over to JumpLand without a snap; vault Field Notes "Clip Handoffs").

The kicking (right) leg is AIMED: each key gives the foot's direction in the root's frame (+X right, +Y up, -Z forward)
and bc.ArmPlacer turns it into the joint values under that key's twisted torso. The strike points the foot along the
kick's lunge, 40 deg down (Config.Kick.Pitch). Torso turn: + faces LEFT (measured: turn 30 -> forward (-0.5, 0, -0.87)).
Writes art/kick_clips.blend and contact sheets in art/out/.
"""
import math
import os
import sys

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
STAGE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "block"
ART = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ART, "out")
os.makedirs(OUT, exist_ok=True)
rl, ll, body_pose = bc.right_limb, bc.left_limb, bc.body_pose
PITCH = 40  # Config.Kick.Pitch


def airborne(pose):
    torso = list(pose["Torso"])
    torso[5] = 0
    pose["Torso"] = tuple(torso)
    return pose


def shin(limb, lean, back, px, py):
    """A leg as a shin (jump_clips.arc_shins): foot slanting back by `back`, shifted forward px and up py."""
    v = limb(lean - back, 0)
    return (v[0], v[1], v[2], v[3] + px, v[4] + py, v[5] + 0.1)


def aimed_leg(torso, direction, lift=0.0):
    """The right leg pointing its foot along `direction` (root frame), under this torso; lift pulls it up into the hip
    (a bent knee on R6)."""
    rot, _ = bc.part_transforms({"Torso": torso})["Torso"]
    local = bc.norm(bc.mat_vec(bc.transpose(rot), bc.norm(direction)))
    placer = bc.ArmPlacer("Right Leg")
    centre = bc.add(bc.HIP["Right Leg"], local, bc.LEG_LENGTH / 2 - lift)
    return placer.pose(centre, local)


def down_forward(deg, side=0.0):
    a = math.radians(deg)
    return (side, -math.sin(a), -math.cos(a))


def kick_pose(lean, bank, turn, head, leg_dir, lift, left_leg, arm_r, arm_l):
    torso = (lean, bank, turn, 0, 0, 0)
    return airborne(body_pose(torso, (head, 0, -turn * 0.35, 0, 0, 0), arm_r, arm_l,
                              aimed_leg(torso, leg_dir, lift), left_leg))


# The jump's REACH DOWN (jump_clips.ARC_KEYS[-1], anim-4): the landing's first pose. Copied values, same helper maths.
def reach_down():
    lean, back, px, py, turn = 18, 18, 0.55, 0.3, bc.STANCE_TURN
    return airborne(body_pose((lean, 0, turn, 0, 0, 0), (-8, 0, -turn * 0.5, 0, 0, 0), rl(lean + 10, 42),
                              ll(lean + 10, 42), shin(rl, lean, back, px, py), shin(ll, lean, back, -px, py)))


KEYS = [
    # Entry: from the jump's air pose (the game fades in from the scrubbed arc), body square, legs as shins.
    (1, "ENTRY", kick_pose(6, 0, 0, 0, down_forward(70, 0.15), 0.6, shin(ll, 6, 30, -0.7, 0.8),
                           rl(14, 70), ll(14, 70))),
    # Chamber (end of startup): torso wound RIGHT, leaning back, the right knee drawn up out to the side (leg up into
    # the hip, foot out right and a little down), left leg tucked under; left arm across in front, right arm out back.
    (6, "CHAMBER", kick_pose(-8, -10, -30, 4, (0.9, -0.35, 0.1), 0.55, shin(ll, -8, 35, -0.8, 0.9),
                             rl(-20, 75), ll(55, 25))),
    # Whip (mid active): hips and torso swing round to the left, the leg extends and sweeps across the front,
    # about hip height; arms fling the other way.
    (11, "WHIP", kick_pose(-14, -14, 40, 6, (0.55, -0.3, -0.78), 0.15, shin(ll, -14, 30, -0.7, 0.8),
                           rl(-45, 55), ll(20, 80))),
    # Strike (end of active): ~120 deg of twist from the chamber, leaning back and away, the leg straight along the
    # lunge (40 deg down, a touch across), the arms flung out behind for balance.
    (17, "STRIKE", kick_pose(-20, -16, 90, 8, down_forward(PITCH, 0.12), 0.0, shin(ll, -20, 25, -0.6, 0.7),
                             rl(-60, 45), ll(-10, 85))),
    # v2 (owner on v1: "it snaps back to the idle too much. typically the kick would have some extra spin at the landing
    # and then ease back forward", with 3 references: vault VFX Reference Library "Spin kick"). In all three the leg
    # stays OUT for ~5 frames (30 fps) while the body keeps spinning past the target, then comes down. So: OVER-SPIN,
    # the leg still straight, swept on across to the left, the twist 45 deg past the strike.
    (24, "OVERSPIN", kick_pose(-14, -14, 125, 10, (-0.5, -0.55, -0.67), 0.0, shin(ll, -14, 25, -0.6, 0.7),
                               rl(-55, 40), ll(-25, 70))),
]


def shifted(values, px=0.0, py=0.0, pz=0.0):
    return (values[0], values[1], values[2], values[3] + px, values[4] + py, values[5] + pz)


def planted(pose):
    """Sets the body down so the lower foot touches the floor (jump_clips.planted)."""
    torso = list(pose["Torso"])
    torso[5] = 0
    pose["Torso"] = tuple(torso)
    torso[5] = bc.GROUND - bc.lowest_foot(pose)
    pose["Torso"] = tuple(torso)
    return pose


def twisted_crouch(lean, turn, back, px, py, arms, head):
    """The jump's landing crouch (legs as shins, feet flat) with the whole body still turned by `turn` (the feet pivot
    with it); the head looks back toward the front (half the twist)."""
    return planted(body_pose(
        (lean, 0, turn, 0, 0, 0), (head, 0, -turn * 0.5, 0, 0, 0), arms[0], arms[1],
        shifted(rl(lean - back, 0), px, py, 0.1), shifted(ll(lean - back, 0), -px, py, 0.1),
    ))


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stance_fix  # noqa: E402

# The Idle's first frame with the lead foot FLAT (owner 2026-11-27; stance_fix.py), so clips meet the new Idle.
IDLE0 = stance_fix.IDLE0
UP = bc.base_stance()
UP["Head"] = (-bc.STANCE_DIP * 0.5, 0, -bc.STANCE_TURN * 0.7, 0, 0, 0)
UP["Right Arm"] = rl(95, 12)
UP["Left Arm"] = ll(112, 12)

# KickLand: from touchdown (once the strike has been seen) to the Idle. The refs land LOW and still twisted, then ease
# back to face the front: big turn early, small late (the pro ref takes over half a second). 0.72 s like JumpLand.
LAND_KEYS = [
    (1, "PLANT", twisted_crouch(14, 115, 18, 0.55, 0.45, (rl(14 + 20, 40), ll(14 + 40, 50)), -6)),
    (8, "SINK", twisted_crouch(22, 105, 24, 0.9, 0.8, (rl(22 + 28, 12), ll(22 + 30, 14)), -14)),
    (20, "UNWIND", twisted_crouch(20, 45, 22, 0.8, 0.65, (rl(20 + 30, 8), ll(20 + 30, 8)), -12)),
    (32, "UP", UP),
    (44, "IDLE f0", IDLE0),
]

CLIPS = {
    "KickAir": dict(loop=False, keys=KEYS),
    "KickLand": dict(loop=False, keys=LAND_KEYS),
}


def open_rig():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in ("Right Arm", "Left Arm"):
        rig.pose.bones[name].rotation_mode = "QUATERNION"
    return scene, rig


def build(rig, name, spec, interpolation):
    action, bag = new_clip(rig, name)
    memory = {}
    for frame, _label, pose in spec["keys"]:
        for bone in r6_rig.BONES:
            key_values(rig, bag, frame, bone, pose[bone], interpolation, memory)
    if interpolation == "BEZIER":
        for fc in bag.fcurves:
            for point in fc.keyframe_points:
                point.handle_left_type = point.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    first, last = spec["keys"][0][0], spec["keys"][-1][0]
    action["ht_loop"] = spec["loop"]
    action["ht_priority"] = "Action2"
    action["ht_start"] = first
    action["ht_end"] = last
    action.use_fake_user = True
    return action


def foot_report(spec):
    """Prints where the kicking foot points (root frame) on each key, and its angle down from level."""
    for frame, label, pose in spec["keys"]:
        rot, pos = bc.part_transforms(pose)["Right Leg"]
        d = bc.norm(bc.mat_vec(rot, (0, -1, 0)))
        down = math.degrees(math.asin(-d[1]))
        print(f"FOOT f{frame:<3} {label:<10} dir ({d[0]:5.2f},{d[1]:5.2f},{d[2]:5.2f}) down {down:5.1f} deg")


scene, rig = open_rig()
cameras = shots.setup(scene)
interp = "CONSTANT" if STAGE == "block" else "BEZIER"
for name, spec in CLIPS.items():
    foot_report(spec)
    action = build(rig, name, spec, interp)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    if STAGE == "block":
        frames = [k[0] for k in spec["keys"]]
        labels = [f"{name} f{k[0]} {k[1]}" for k in spec["keys"]]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_block",
                                           views=("side", "game", "front")))
    else:
        first, last = spec["keys"][0][0], spec["keys"][-1][0]
        frames = list(range(first, last + 1, 3))
        if frames[-1] != last:
            frames.append(last)
        labels = [f"{name} f{f}" for f in frames]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_spline",
                                           views=("side", "game")))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ART, "kick_clips.blend"))
print("SAVED kick_clips.blend stage", STAGE)
