"""The Trickster's other moves. Jeet Kune Do: no wind-up, side-on, hitting on the way in (trickster.py).

python gold/anim/trickster_moves.py <out.json>

The launcher slips outside and comes up the middle, the counter is the stop hit, the dash a ducking lead straight. R is the
one-inch punch from behind them. (His flip, his card throw and his flipping slam stay as they are.)"""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("trickster")
REAR_R, ELBOW_R = (0.75, 0.35, -1.35), (1.3, -0.45, -0.1)  # the rear hand, open in front of the chest
LOW_L, HANG_L = (-1.35, -0.75, -0.95), (-1.45, 0.6, -0.1)  # the lead hand, low
OUT_R, OUT_L = (1.4, 0.6, -0.1), (-1.4, 0.6, -0.1)

# slips outside an imaginary jab, and the rear hand comes up inside it
move("TrkUp", [
    dict(at=3.0, s=0.58, pose=dict(body(-40, (0.5, 1, -0.3), (0.4, -0.5, -0.1), R=(1.45, -1.1, -0.7), L=(-0.6, 0.3, -1.7)), RE=(1.45, 0.3, 0.2), LE=OUT_L,
                                   RF=(0.75, -2.97, 0.8), LF=(-0.5, -2.97, -0.6), face=(-2, 4))),
    hit(10.6, "R", dict(body(62, (-0.06, 1, 0.02), (-0.05, 0.02, -0.5), L=LOW_L), R=(-0.1, 2.2, -2.35), RE=(1.3, 0.35, -0.35), LE=HANG_L,
                        RF=(0.5, -2.97, -0.1), LF=(-0.5, -2.97, -0.9), face=(4, -6)), s=0.66, via=dict(R=(1.1, -0.9, -1.9), RF=(0.6, -2.5, 0.4))),
    dict(at=15, s=1.3, pose=dict(body(76, (-0.04, 1, 0.3), (-0.06, 0.14, -0.55), L=LOW_L), R=(-0.3, 2.95, -1.6), face=(5, -14))),
], home=36, end=55)

# sways back off their punch, and his own is there before it finishes
move("TrkCtr", [
    dict(at=4, s=0.62, pose=dict(body(-14, (0.06, 1, 0.44), (0.05, -0.2, 0.3), R=REAR_R, L=(-1.5, -0.6, -1.1)), RE=ELBOW_R, LE=HANG_L, LF=(-0.5, -2.97, -0.6),
                                 RF=(0.5, -2.97, 0.9), face=(0, -4))),
    hit(17.6, "L", dict(body(-94, (0.12, 1, -0.24), (0.06, -0.06, -0.75), R=REAR_R), L=(0.1, 0.75, -4.2), LE=OUT_L, RE=ELBOW_R, LF=(-0.5, -2.97, -1.4),
                        RF=(0.45, -2.97, 0.5), face=(-4, 1)), s=0.62, via=dict(L=(-1.7, 0.0, -1.6), LF=(-0.5, -2.6, -1.1))),
    dict(at=24, s=1.4, pose=dict(body(-104, (0.12, 1, -0.28), (0.06, -0.1, -0.8), R=REAR_R), L=(0.2, 0.65, -4.2))),
], home=36, end=55)

# runs in with his hands down, drops under, and the lead hand goes up the middle of them
move("TrkDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-20, (0.1, 1, -0.7), (0, -0.3, -0.1), R=(1.75, -1.1, 0.8), L=(-1.75, -1.1, 0.8)), RE=OUT_R, LE=OUT_L, RF=(0.5, -2.1, 2.0),
                                   LF=(-0.45, -2.9, -0.1), face=(0, -10)), lag=dict(RF=1)),
    hit(19.6, "L", dict(body(-88, (0.4, 1, -0.6), (0.25, -0.8, -0.8), R=REAR_R), L=(0.35, -0.2, -4.25), LE=OUT_L, RE=ELBOW_R, LF=(-0.5, -2.97, -1.4), RF=(0.45, -2.8, 1.8),
                        face=(-5, -4)), s=0.7, via=dict(L=(-1.9, -0.4, -1.2), LF=(-0.5, -2.55, -0.9)), lag=dict(LF=-2.5)),
    dict(at=27, s=1.4, pose=dict(body(-98, (0.4, 1, -0.66), (0.25, -0.9, -0.9), R=REAR_R), L=(0.45, -0.3, -4.25))),
], home=42, end=62, size=1.3)

# R, the Feint's answer: from standing still, the whole body turns into a punch that only travels an inch
move("TrkR", [
    dict(at=1.5, s=0.4, pose=dict(body(-36, (0.06, 1, -0.06), (0.05, -0.28, 0.0), R=(1.2, 0.3, -1.4), L=LOW_L), RE=(1.45, 0.1, 0.4), LE=HANG_L, RF=(0.5, -2.97, 0.8),
                                  LF=(-0.5, -2.97, -0.6), face=(-2, 2))),
    hit(5.6, "R", dict(body(84, (-0.12, 1, -0.2), (-0.06, -0.36, -0.75), L=LOW_L), R=(0.0, 0.5, -4.1), RE=OUT_R, LE=HANG_L, RF=(0.5, -2.97, -0.6), LF=(-0.45, -2.97, 0.6),
                       face=(5, 2)), s=0.5),
    dict(at=12, s=1.4, pose=dict(body(96, (-0.12, 1, -0.26), (-0.06, -0.44, -0.85), L=LOW_L), R=(-0.15, 0.42, -4.1))),
], home=24, end=42, size=1.0)

if __name__ == "__main__":
    finish()
