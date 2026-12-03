"""The Boxer's dash punch, moving like the measured pro clips. The poses are the approved ones (dash_punch.py); what changed is
how he gets between them: strokes that overlap (study/masterclass/tools/flow.py), so the body never stops dead after the hit.

Timed for the game. The lean (to HOLD) plays while he dashes, and the punch goes when he arrives."""

import sys

import numpy as np

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "study/masterclass/tools")
import flow  # noqa: E402
from pose_lab import SHOULDER_L, SHOULDER_R, save, stance  # noqa: E402

GUARD = stance()
TUCK_R, TUCK_L = (1.45, -0.25, -0.55), (-1.45, -0.25, -0.55)
HOLD, HIT = 15, 20


def body(yaw, up, pos, **hands):
    """A pose whose hands are placed on the body, not in the world."""
    torso = flow.torso(yaw, up, pos)
    return dict(yaw=yaw, up=up, pos=pos, **{k: (torso @ np.array([*v, 1.0]))[:3] for k, v in hands.items()})


MOVES = [
    # lies forward into the dash, the fist left behind, the back leg trailing
    dict(at=4.5, s=0.75, pose=dict(yaw=-50, up=(0.18, 1, -0.92), pos=(0, -0.38, -0.12), R=(1.95, 0.7, 1.5), L=(-0.25, 0.25, -2.3),
                                   RE=SHOULDER_R, LE=SHOULDER_L, RF=(0.55, -1.8, 2.55), LF=(-0.45, -2.9, 0.1), face=(0, -14)),
         lag=dict(RF=1, LF=0), via=dict(R=(2.75, -0.1, -0.2), RE=(1.95, 0.35, 0.0))),
    # the trailing knee drives through and plants, the body turns over it, the fist comes round last
    dict(at=19, s=0.72, hard=1.05, pose=dict(yaw=72, up=(-0.4, 1, -0.78), pos=(0, -0.44, -0.4), R=(0.2, 0.45, -4.15), L=(-1.75, -0.55, 0.6),
                                             RF=(0.35, -3, -1.2), LF=(-0.25, -2.6, 2.0), face=(6, 2)),
         lag=dict(RF=-2.5, LF=-1, pos=-1, R=1.0), via=dict(R=(2.6, 0.95, -0.5), RF=(0.5, -2.05, 0.6))),
    dict(at=28, s=1.3, pose=dict(yaw=82, pos=(0, -0.52, -0.5), R=(0.0, 0.25, -4.0), L=(-1.6, -0.35, 0.85), face=(8, 4))),
    # comes up over the front foot and brings the back one through
    dict(at=42, s=1.15, pose=dict(yaw=14, up=(0, 1, -0.3), pos=(0.02, -0.16, -0.8), R=(1.0, 0.75, -2.4), L=(-1.5, 0.75, -1.9), RE=TUCK_R, LE=TUCK_L,
                                  LF=(-0.35, -2.88, -0.75), face=(0, 6)),
         lag=dict(LF=0, R=1, L=2), via=dict(LF=(-0.6, -2.5, 0.6))),
    # and settles back into his stance
    dict(at=56, s=1.15, pose=dict(GUARD), lag=dict(RF=-1, LF=1, R=1, L=2), via=dict(RF=(0.55, -2.62, -0.2))),
]
END = 76
if __name__ == "__main__":
    save(sys.argv[1], flow.clip("Dash punch", GUARD, MOVES, END))
