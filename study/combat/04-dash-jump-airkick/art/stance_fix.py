"""Piece 4: the boxer stance with the lead (blue, left) foot FLAT on the floor.

The owner (2026-11-27): "the idle is a bit off i realize, the blue leg should have its foot planted on the ground, but
only the heel is because it is tilted forwards". The script-made Idle (animations/build_clips.py stance_clip, not
touched: outside the study) swings the left leg ~16 deg forward in the world, so the rigid R6 foot stands on its heel.
flat_left() stands that leg straight up and down in the WORLD (sole flat), its top FORWARD_SHIFT studs ahead of the
hip so the foot stays out in front (a small R6 shift, not a big gap), and slides it along its own length so the sole
sits exactly where the old heel touched (no sinking, no floating). Used by idle_clips.py (the whole Idle loop) and by
every clip that starts or ends on the Idle's first frame (jump, kick, dash), so they all meet the new Idle.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations"))
import build_clips as bc  # noqa: E402

LEGS_FORWARD = 0.25


def _lowest(pose, leg):
    rot, pos = bc.part_transforms(pose)[leg]
    return min(bc.add(pos, bc.mat_vec(rot, (x, -1, z)))[1] for x in (-0.5, 0.5) for z in (-0.5, 0.5))


def flat_left(pose, placer=None, placer_r=None):
    """v3 (owner on v2: "you did the opposite, i want the blue leg aligned with the orange not the other way around"):
    the orange (right) leg stays exactly as the Idle has it; the blue (left) leg takes the SAME world direction (parallel
    to the orange), hanging from its own hip (connected), and the body is set so the lower sole is on the floor."""
    pose = dict(pose)
    parts = bc.part_transforms(pose)
    rot, pos = parts["Torso"]
    back = bc.transpose(rot)
    r_rot, _ = parts["Right Leg"]
    down = bc.norm(bc.mat_vec(back, bc.mat_vec(r_rot, (0, -1, 0))))
    pl = placer or bc.ArmPlacer("Left Leg")
    pl.side = bc.mat_vec(back, bc.mat_vec(r_rot, (1, 0, 0)))  # the same roll as the orange leg: feet face the same way
    pose["Left Leg"] = pl.pose(bc.add(bc.HIP["Left Leg"], down, bc.LEG_LENGTH / 2), down)
    # v4 (owner: "i want the legs pushed a little forward horizontal axis, no rotation"): both legs MOVED forward
    # (measured: px moves the right leg forward and the left leg backward), angles unchanged.
    for leg, sign in (("Right Leg", 1), ("Left Leg", -1)):
        v = pose[leg]
        pose[leg] = (v[0], v[1], v[2], v[3] + sign * LEGS_FORWARD, v[4], v[5])
    low = min(_lowest(pose, "Left Leg"), _lowest(pose, "Right Leg"))
    torso = list(pose["Torso"])
    torso[5] += bc.GROUND - low
    pose["Torso"] = tuple(torso)
    return pose


def idle_frames():
    clip = bc.stance_clip()
    placer, placer_r = bc.ArmPlacer("Left Leg"), bc.ArmPlacer("Right Leg")
    return clip, [dict(f, pose=flat_left(f["pose"], placer, placer_r)) for f in clip["frames"]]


IDLE0 = flat_left(bc.stance_clip()["frames"][0]["pose"])
