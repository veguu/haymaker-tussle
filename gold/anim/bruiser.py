"""The Bruiser's basic punches as one string. Kyokushin, full contact: planted, square, everything to the body.

python gold/anim/bruiser.py <out.json>      writes the four clips, and "String" (the four as the game plays them)

Lead hook, rear straight, lead hook, stepping straight. The weight is read off the combo "1" to "6" in the owner's inventory:
the body DROPS into one hit and RISES through the next, and the whole torso (120 degrees) is thrown into each. The free fist is
pulled back to the ribs, as in karate, where the Boxer keeps his by the chin. Built like m1.py, on its own stance and a heavier
stroke; a chain press every 23 frames (a Bruiser's windup 1.3 and recovery 1.25)."""

import os
import sys

os.environ["STANCE"] = "gold/anim/stance_bruiser.json"
sys.path[:0] = ["gold/anim", "study/masterclass/tools"]
import m1  # noqa: E402
from m1 import PUNCH_L, PUNCH_R, body  # noqa: E402

m1.GAP = GAP = 23
RIBS_R, RIBS_L = (1.5, -0.35, -0.8), (-1.5, -0.35, -0.8)  # the free fist, on the body
BACK_R, BACK_L = (1.5, 0.75, 0.75), (-1.5, 0.75, 0.75)  # and its elbow behind it, by the shoulder
FEET = dict(LF=(-0.6, -2.97, -0.8), RF=(0.6, -2.97, 0.8))  # the steps under it are Core/Legs'



def heavy(hand, size):
    """The stroke's size: the whole body is slow, and the fist quicker, so it is on the centre line as it lands."""
    return {hand: size * 0.76, hand + "E": size * 0.8, "*": size}


MOVES = {
    # dips to its own side, then the whole body falls into a short hook at the ribs
    "BrzHit1": (12, [
        dict(at=2.6, s=0.6, pose=dict(body(16, (-0.12, 1, -0.2), (-0.05, -0.42, 0.0), R=RIBS_R, L=(-1.45, -0.1, -0.5)), LE=(-1.6, 0.3, 0.5), RE=BACK_R)),
        dict(at=7.5, s=heavy("L", 0.92), hard=1.1, tail=0.2, pose=dict(body(-78, (0.2, 1, -0.36), (0.1, -0.68, -0.5), R=RIBS_R), L=(0.6, 0.15, -3.5), LE=PUNCH_L, RE=BACK_R,
                                                            face=(-4, 6), **FEET),
             lag=dict(L=-0.4, R=2.4, pos=-1.6, up=0.8), via=dict(L=(-2.4, 0.0, -1.0))),
    ], 32, 52),
    # and rises out of it behind the rear hand
    "BrzHit2": (12, [
        dict(at=7.2, s=heavy("R", 0.96), hard=1.1, tail=0.19, pose=dict(body(74, (-0.16, 1, -0.3), (-0.08, -0.28, -0.55), L=RIBS_L), R=(-0.85, 0.3, -3.85), RE=PUNCH_R, LE=BACK_L,
                                                             face=(5, 4), **FEET),
             lag=dict(R=-0.4, L=2.4, pos=-1.6, up=0.8), via=dict(R=(1.6, 0.1, -1.1))),
    ], 32, 54),
    # down again, deeper, into the second hook
    "BrzHit3": (12, [
        dict(at=7.2, s=heavy("L", 0.96), hard=1.1, tail=0.19, pose=dict(body(-84, (0.24, 1, -0.42), (0.12, -0.8, -0.55), R=RIBS_R), L=(0.8, 0.15, -3.5), LE=PUNCH_L, RE=BACK_R,
                                                             face=(-5, 8), **FEET),
             lag=dict(L=-0.4, R=2.4, pos=-1.6, up=0.8), via=dict(L=(-2.3, 0.0, -1.1))),
    ], 33, 55),
    # gathers low for a moment, then drives up and through with everything behind the fist
    "BrzHit4": (17, [
        dict(at=4.6, s=0.85, pose=dict(body(-98, (0.2, 1, -0.2), (0.14, -0.92, -0.1), R=(1.5, -0.15, -0.35), L=RIBS_L), RE=(1.5, 0.85, 0.85), LE=BACK_L)),
        dict(at=12.0, s=heavy("R", 1.0), hard=1.15, tail=0.2, pose=dict(body(82, (-0.3, 1, -0.44), (-0.1, -0.42, -0.85), L=RIBS_L), R=(-0.85, 0.35, -4.05), RE=PUNCH_R, LE=BACK_L,
                                                              face=(7, 5), **FEET),
             lag=dict(R=-0.4, L=2.6, pos=-1.8, up=0.8), via=dict(R=(1.6, 0.1, -1.0))),
    ], 44, 70),
}

if __name__ == "__main__":
    m1.MOVES = MOVES
    made = m1.make()
    m1.save(sys.argv[1], *made, m1.string(made, [GAP] * 3))
