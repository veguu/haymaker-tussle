"""The Boxer's basic punches as one string: lead jab, rear jab, lead hook, driving straight.

python gold/anim/m1.py <out.json>      writes the four clips, and "String" (the four as the game plays them, for filming)

Each clip starts in the pose the one before is in when the next press comes (GAP frames), so in a combo the end of one punch is
the wind-up of the next and he never resets to guard. Let go at any point and he recovers to his stance.

Legs (the owner, 2026-12-03: "one of my problems with all the previous m1s were the leg movement"): the old feet were fixed while
the hips turned 100 degrees. Here he walks into the string, the foot of the punching side stepping through each time, and the
legs turn with the hips. (The game carries him about 3.5 studs forward a punch.)
The upper-body poses are the old clips' own (the jab is approved); the movement is the measured strokes (flow.py)."""

import sys

import numpy as np

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "study/masterclass/tools")
import flow  # noqa: E402
import pose_lab as PL  # noqa: E402
from pose_lab import STANCE, save, stance  # noqa: E402

R = PL.R
GUARD = stance()
GAP = 19  # frames from one press to the next in a chain (CombatConfig.Timing.Light: 0.31 s)
CHIN_R, CHIN_L = (0.85, 0.95, -1.35), (-0.85, 0.95, -1.35)  # a guarding fist, on the body
ELBOW_R, ELBOW_L = (1.15, -0.55, -0.55), (-1.15, -0.55, -0.55)
PUNCH_R, PUNCH_L = (1.4, 0.6, -0.1), (-1.4, 0.6, -0.1)  # where a thrown arm comes from


def body(yaw, up, pos, **hands):
    """A pose whose hands are placed on the body, not in the world."""
    torso = flow.torso(yaw, up, pos)
    return dict(yaw=yaw, up=up, pos=pos, **{k: (torso @ np.array([*v, 1.0]))[:3] for k, v in hands.items()})


def home(at, end):
    return dict(at=at, s=1.15, pose=dict(GUARD), lag=dict(LF=-2, RF=2, R=1, L=1)), end


MOVES = {
    # a small load, then the left foot steps in under the jab
    "JabLeft": (10, [
        dict(at=2.2, s=0.5, pose=dict(body(6, (0, 1, -0.08), (-0.05, 0.0, 0.05), R=CHIN_R, L=(-1.2, 0.75, -0.85)), LE=(-1.45, -0.1, 0.0), RE=ELBOW_R)),
        dict(at=7.2, s=0.64, hard=1.0, tail=0.2, pose=dict(body(-70, (0.2, 1, -0.22), (0.08, -0.12, -0.35), R=CHIN_R), L=(0.15, 0.36, -3.7), LE=PUNCH_L,
                                                            RE=ELBOW_R, LF=(-0.5, -2.97, -1.2), RF=(0.5, -2.88, 1.05), face=(-4, 3)),
             lag=dict(LF=-1.5, RF=0, R=2.2, L=0.3, pos=-2.2, up=1.2), via=dict(LF=(-0.55, -2.75, -0.8), L=(-1.75, 0.55, -1.2))),
    ], 28, 44),
    # the right foot walks through and lands with the right hand
    "JabRight": (10, [
        dict(at=6.9, s=0.8, hard=1.1, tail=0.17, pose=dict(body(66, (-0.2, 1, -0.22), (-0.08, -0.12, -0.35), L=CHIN_L), R=(-0.15, 0.4, -3.7), RE=PUNCH_R,
                                                           LE=ELBOW_L, RF=(0.5, -2.97, -1.2), LF=(-0.5, -2.88, 0.95), face=(4, 3)),
             lag=dict(RF=-1.5, LF=0.5, L=2.4, R=0.3, pos=-2.2, up=1.2), via=dict(R=(2.1, 0.6, -0.9), RF=(0.6, -2.7, -0.1))),
    ], 28, 46),
    # and the left one under the hook
    "BoxHookLeft": (10, [
        dict(at=6.9, s=0.8, hard=1.1, tail=0.17, pose=dict(body(-76, (0.24, 1, -0.2), (0.1, -0.2, -0.4), R=CHIN_R), L=(0.8, 0.45, -3.2), LE=PUNCH_L,
                                                           RE=ELBOW_R, LF=(-0.5, -2.97, -1.25), RF=(0.5, -2.88, 1.05), face=(-4, 3)),
             lag=dict(LF=-1.5, RF=0.5, R=2.4, L=0.3, pos=-2.2, up=1.2), via=dict(L=(-2.6, 0.5, -0.7), LF=(-0.6, -2.7, -0.1))),
    ], 29, 45),
    # the last one is a notch bigger: turns a little further away, then steps right in behind the straight
    "StraightRight": (14, [
        dict(at=4.0, s=0.7, pose=dict(body(-90, (0.16, 1, -0.04), (0.12, -0.24, -0.1), R=(1.4, 0.5, -0.6), L=CHIN_L), RE=(1.5, 0.1, 0.3), LE=ELBOW_L,
                                      LF=(-0.5, -2.97, -0.6), RF=(0.5, -2.88, 1.2))),
        dict(at=11.0, s=0.84, hard=1.1, tail=0.18, pose=dict(body(78, (-0.32, 1, -0.34), (-0.1, -0.34, -0.65), L=(-1.05, 0.6, -1.2)), R=(-0.1, 0.4, -4.05),
                                                            RE=PUNCH_R, LE=ELBOW_L, RF=(0.5, -2.97, -1.6), LF=(-0.5, -2.82, 1.25), face=(6, 4)),
             lag=dict(RF=-1.5, LF=0.5, L=2.4, R=0.3, pos=-2.2, up=1.2), via=dict(R=(2.2, 0.55, -0.7), RF=(0.6, -2.65, -0.1))),
    ], 37, 58),
}


def bake(name, start, moves, end):
    """flow.clip, with the legs turning with the hips, and settling into the stance only at the end."""
    tr = flow.tracks(start, moves, end)
    bodies, limbs = zip(*[PL.world({f: v[i] for f, v in tr.items()}) for i in range(end + 1)])
    frames = [dict(b) for b in bodies]
    for part in limbs[0]:
        for i, m in enumerate(PL.carry(part, [tips[part] for tips in limbs])):
            frames[i][part] = m
    rest = float(np.atleast_1d(GUARD["yaw"])[0])
    for i in range(end + 1):
        turn = np.radians((float(tr["yaw"][i][0]) - rest) * 0.75)
        twist = np.eye(4)
        twist[:3, :3] = [[np.cos(turn), 0, np.sin(turn)], [0, 1, 0], [-np.sin(turn), 0, np.cos(turn)]]
        for leg in ("Right Leg", "Left Leg"):
            frames[i][leg] = frames[i][leg] @ twist
    for part in R.SIZES:  # what the poses can't say about the stance fades in over the last frames
        fix = np.linalg.inv(frames[end][part]) @ STANCE[part]
        q, off = R.to_quat(fix[:3, :3]), fix[:3, 3].copy()
        for f in range(end - 14, end + 1):
            k = 1 - (end - f) / 14
            k = k * k * (3 - 2 * k)
            frames[f][part] = frames[f][part] @ R.to_matrix(R.slerp(np.array([1.0, 0, 0, 0]), q, k), off * k)
    keys = []
    for i, w in enumerate(frames):
        poses = {}
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            t = np.linalg.inv(base @ c0) @ w[part] @ c1
            poses[part] = {"cf": [*t[:3, 3].tolist(), *t[:3, :3].flatten().tolist()], "style": "Linear", "dir": "In"}
        keys.append({"t": i / 60, "poses": poses, "name": "Keyframe"})
    return {"id": name, "name": name, "loop": False, "keys": keys}, {f: v[GAP] for f, v in tr.items()}


def string(clips, gaps, name="String", fade=2):
    """The clips as the game plays them in a chain: each cut off by the next, faded over `fade` frames."""
    out = []
    for n, clip in enumerate(clips):
        take = clip["keys"] if n == len(clips) - 1 else clip["keys"][: gaps[n]]
        for i, key in enumerate(take):
            poses = key["poses"]
            if n and i < fade:
                old, k = R.Clip(clips[n - 1]), (i + 1) / (fade + 1)
                mixed = {}
                for part, pose in poses.items():
                    a, b = old.transform(part, (gaps[n - 1] + i) / 60), np.eye(4)
                    b[:3, 3], b[:3, :3] = pose["cf"][:3], np.array(pose["cf"][3:]).reshape(3, 3)
                    m = R.to_matrix(R.slerp(R.to_quat(a[:3, :3]), R.to_quat(b[:3, :3]), k), a[:3, 3] + (b[:3, 3] - a[:3, 3]) * k)
                    mixed[part] = {**pose, "cf": [*m[:3, 3].tolist(), *m[:3, :3].flatten().tolist()]}
                poses = mixed
            out.append({"t": len(out) / 60, "poses": poses, "name": "Keyframe"})
    return {"id": name, "name": name, "loop": False, "keys": out}


def make():
    clips, start = [], GUARD
    for name, (_, moves, back, end) in MOVES.items():
        clip, start = bake(name, start, [*moves, home(back, end)[0]], end)
        clips.append(clip)
    return clips


if __name__ == "__main__":
    made = make()
    save(sys.argv[1], *made, string(made, [GAP] * 3))
