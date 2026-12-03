"""The Boxer's counter (block, then M1 as the hit comes): the left hand knocks the punch aside while the head slips off the
line, then the right hand goes back over the top.

The slip is from the owner's clips "Slash2" 100503909242030 and "Swing2"; the rest is a boxer's slip and cross, no clip of his
has one. Made with the measured strokes (study/masterclass/tools/flow.py), which keep the body moving after the hit.
In the game the first part (to frame 12) plays on the press, and the punch only when the counter catches something."""

import sys

import numpy as np

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "study/masterclass/tools")
import flow  # noqa: E402
from pose_lab import SHOULDER_R, save, stance  # noqa: E402

GUARD = stance()
TUCK_R, TUCK_L = (1.45, -0.25, -0.55), (-1.45, -0.25, -0.55)
HOLD, HIT = 12, 18


def body(yaw, up, pos, **hands):
    """A pose whose hands are placed on the body, not in the world."""
    torso = flow.torso(yaw, up, pos)
    return dict(yaw=yaw, up=up, pos=pos, **{k: (torso @ np.array([*v, 1.0]))[:3] for k, v in hands.items()})


MOVES = [
    # slips down to his right while the left hand sweeps the punch across; the right is cocked by the ear
    dict(at=4, s=0.62, pose=dict(body(-40, (0.46, 1, -0.3), (0.42, -0.45, -0.1), L=(0.45, 1.2, -1.75), R=(1.55, 0.85, -0.45)),
                                 LE=(-1.2, 0.15, -0.6), RE=TUCK_R, RF=(0.85, -3, 0.75), LF=(-0.5, -3, -0.9), face=(-2, 6)),
         via=dict(L=(-1.5, 0.9, -1.9)), lag=dict(L=0.3)),
    # over the top: the back foot drives, the body swings side-on and past
    dict(at=17, s=0.7, hard=1.1, pose=dict(body(76, (-0.3, 1, -0.3), (-0.2, -0.42, -0.85), L=(-1.15, 0.85, -1.3)), R=(0.1, 1.0, -3.8),
                                           RE=SHOULDER_R, LE=(-1.5, -0.35, -0.6), RF=(0.75, -2.8, 0.35), LF=(-0.6, -3, -1.55), face=(8, 4)),
         via=dict(R=(2.05, 2.1, -0.75))),
    # home, in no hurry
    dict(at=38, s=1.25, pose=dict(GUARD), lag=dict(R=1.5, L=0.5, RF=2, LF=-1)),
]
END = 60
if __name__ == "__main__":
    save(sys.argv[1], flow.clip("Counter", GUARD, MOVES, END))
