"""The Trickster's basic string. Jeet Kune Do: side-on, hands low, hitting on the way in.

python gold/anim/trickster.py <out.json>      writes the four clips, and "String" (the four as the game plays them)

Lead straight, rear straight, a ducking shot to the body, side kick. Read off the combo "1m1" to "5m1" in the owner's inventory: he
stays upright, each hit turns further than the last, it is fastest at the moment it lands, and in the kick the body leans AWAY as
the leg goes out. Light strokes, a chain press every 16 frames (windup 0.85, recovery 0.8). Built like m1.py on his own stance."""

import os
import sys

os.environ["STANCE"] = "gold/anim/stance_trickster.json"
sys.path[:0] = ["gold/anim", "study/masterclass/tools"]
import m1  # noqa: E402
from m1 import PUNCH_L, PUNCH_R, body  # noqa: E402

m1.GAP = GAP = 16
REAR_R, ELBOW_R = (0.75, 0.35, -1.35), (1.3, -0.45, -0.1)  # the rear hand, open in front of the chest
LOW_L, HANG_L = (-1.35, -0.75, -0.95), (-1.45, 0.6, -0.1)  # the lead hand, low
FEET = dict(LF=(-0.5, -2.97, -0.9), RF=(0.5, -2.97, 0.7))  # the steps under it are Core/Legs'


def quick(hand, size):
    """The fist is quicker than the body behind it."""
    return {hand: size * 0.8, hand + "E": size * 0.8, "*": size}


MOVES = {
    # no wind-up at all: the lead hand goes from where it hangs
    "TrkHit1": (9, [
        dict(at=5.4, s=quick("L", 0.68), hard=1.1, tail=0.18, pose=dict(body(-90, (0.1, 1, -0.2), (0.06, 0.0, -0.55), R=REAR_R), L=(0.1, 0.65, -4.0), LE=PUNCH_L, RE=ELBOW_R,
                                                                         face=(-3, 1), **FEET),
             lag=dict(L=-0.4, R=1.8, pos=-1.4, up=0.6), via=dict(L=(-1.7, 0.1, -1.0))),
    ], 24, 40),
    "TrkHit2": (9, [
        dict(at=5.4, s=quick("R", 0.7), hard=1.1, tail=0.18, pose=dict(body(72, (-0.1, 1, -0.2), (-0.06, 0.02, -0.6), L=LOW_L), R=(-1.0, 0.7, -4.05), RE=PUNCH_R, LE=HANG_L,
                                                                        face=(4, 1), **FEET),
             lag=dict(R=-0.4, L=1.8, pos=-1.4, up=0.6), via=dict(R=(1.7, 0.5, -1.0))),
    ], 24, 41),
    # the head drops off the line and the lead hand goes in underneath
    "TrkHit3": (9, [
        dict(at=5.4, s=quick("L", 0.72), hard=1.1, tail=0.18, pose=dict(body(-82, (0.46, 1, -0.46), (0.34, -0.95, -0.5), R=REAR_R), L=(0.75, -0.6, -4.0), LE=PUNCH_L, RE=ELBOW_R,
                                                                         face=(-5, -8), **FEET),
             lag=dict(L=-0.4, R=1.8, pos=-1.6, up=0.2), via=dict(L=(-1.7, 0.0, -1.0))),
    ], 25, 42),
    # up out of the duck: the knee comes through, and the leg shoots out with the body leaning away from it
    "TrkHit4": (14, [
        dict(at=4.6, s=0.8, pose=dict(body(6, (-0.06, 1, 0.1), (0.0, 0.05, -0.2), R=REAR_R, L=(-1.1, 0.4, -1.0)), RE=ELBOW_R, LE=HANG_L,
                                     RF=(0.7, -1.2, -1.1), LF=(-0.35, -2.97, -0.3), face=(0, 0)),
             lag=dict(RF=0.4), air=dict(RF=(1, 30))),
        dict(at=10.8, s=dict(RF=0.62, **{"*": 0.8}), hard=1.15, tail=0.17, pose=dict(body(92, (0.0, 1, 0.62), (0.0, 0.06, -0.15), R=(1.0, 0.1, -1.3), L=(-1.2, 0.2, -1.0)),
                                                                                      RE=(1.45, 0.35, 0.0), LE=HANG_L, RF=(-0.7, 0.45, -3.8), face=(3, 2)),
             lag=dict(RF=-0.4, L=2.0, R=1.2)),
    ], 34, 58),
}

if __name__ == "__main__":
    m1.MOVES = MOVES
    made = m1.make()
    m1.save(sys.argv[1], *made, m1.string(made, [GAP] * 3))
