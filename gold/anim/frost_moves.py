"""The Frost's other moves. Karate: one hand out, the other pulled back to the ribs, and they trade places (frost.py).

python gold/anim/frost_moves.py <out.json>

The launcher is a front kick up under the chin, the slam a stamp with a low block, the counter the reverse punch out of a
sweeping block, the dash a lunge punch. R is the axe kick, T the long slide behind the lead fist."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("frost")
RIBS_R, RIBS_L = (1.3, -0.35, -1.0), (-1.3, -0.35, -1.0)  # the pulled-back fist, and its elbow behind him
BEHIND_R, BEHIND_L = (1.5, 0.15, 0.9), (-1.5, 0.15, 0.9)
OUT_R, OUT_L = (1.4, 0.6, -0.1), (-1.4, 0.6, -0.1)  # where a straight arm comes from
WIDE_R, WIDE_L = (2.75, 1.7, -0.5), (-2.75, 1.7, -0.5)
DOWN_R, DOWN_L = (1.85, -1.2, 0.5), (-1.85, -1.2, 0.5)

# the knee comes up the middle and the foot goes on up from it, the body leaning away
move("FrsUp", [
    dict(at=3.2, s=0.58, pose=dict(body(-14, (0.04, 1, -0.3), (-0.05, -0.36, -0.15), R=RIBS_R, L=(-0.7, 0.35, -1.75)), RE=BEHIND_R, LE=OUT_L,
                                   RF=(0.5, -2.5, 0.5), LF=(-0.45, -2.97, -0.3), face=(0, 6))),
    hit(10, "RF", dict(body(16, (0.04, 1, 0.52), (-0.05, 0.02, -0.25), R=DOWN_R, L=(-1.0, 0.5, -1.45)), RE=OUT_R, LE=OUT_L,
                       RF=(0.1, 1.6, -2.45), LF=(-0.35, -2.97, 0.0), face=(2, 12)), s=0.7, via=dict(RF=(0.55, -1.55, -1.5)), air=dict(RF=(1, 30))),
    dict(at=16, s=1.2, pose=dict(body(20, (0.04, 1, 0.6), (-0.05, 0.06, -0.2), R=DOWN_R, L=(-1.0, 0.5, -1.45)), RF=(0.05, 1.9, -2.2))),
    dict(at=29, s=0.9, pose=dict(body(6, (0, 1, 0.02), (-0.02, -0.1, -0.3), R=RIBS_R, L=(-0.7, 0.4, -1.75)), RE=BEHIND_R, RF=(0.55, -2.2, -0.9), face=(0, 2))),
], home=40, end=58)

# the knee high, both hands up; the leg locks straight down and one arm sweeps low with it
move("FrsSlam", [
    dict(at=5, s=0.85, pose=dict(body(-8, (0, 1, -0.06), (0, 0.05, 0), R=WIDE_R, L=WIDE_L), RE=(1.5, 0.7, 0.0), LE=(-1.5, 0.7, 0.0),
                                 RF=(0.4, -1.0, -2.1), LF=(-0.55, -2.5, 1.0), face=(0, 14)), air=dict(RF=(0, 30))),
    dict(at=20, s=3.0, pose=dict(body(-14, (0, 1, 0.1), (0, 0.05, 0), R=(2.6, 1.95, -0.1), L=(-2.6, 1.95, -0.1)), RF=(0.4, -0.75, -2.1), LF=(-0.55, -2.35, 1.2), face=(0, 20))),
    hit(36.6, "RF", dict(body(14, (0, 1, -0.3), (0, -0.46, -0.2), R=RIBS_R), L=(-1.3, -1.9, -1.6), RE=BEHIND_R, LE=OUT_L,
                         RF=(0.4, -2.97, -0.7), LF=(-0.6, -2.97, 1.1), face=(0, 14)), s=0.6),
    dict(at=43, s=1.3, pose=dict(body(18, (0, 1, -0.38), (0, -0.62, -0.25), R=RIBS_R), L=(-1.4, -2.0, -1.4), face=(0, 8))),
], home=62, end=80)

# sweeps it aside with the lead arm, the other fist waiting at the ribs, and they trade places
move("FrsCtr", [
    dict(at=4, s=0.62, pose=dict(body(-36, (0.1, 1, 0.06), (0.08, -0.4, 0.12), R=RIBS_R, L=(0.1, 0.9, -1.55)), RE=BEHIND_R, LE=(-1.4, 0.3, 0.1),
                                 LF=(-0.5, -2.97, -0.8), RF=(0.65, -2.97, 1.1), face=(-2, 4)), via=dict(L=(-1.6, 1.1, -1.5))),
    hit(18, "R", dict(body(66, (-0.06, 1, -0.16), (-0.05, -0.42, -0.6), L=RIBS_L), R=(0.0, 0.4, -4.1), RE=OUT_R, LE=BEHIND_L,
                      LF=(-0.55, -2.97, -1.35), RF=(0.6, -2.97, 0.7), face=(4, 3)), s=0.66, via=dict(R=(1.3, 0.1, -2.2), LF=(-0.55, -2.6, -1.1))),
    dict(at=25, s=1.5, pose=dict(body(74, (-0.06, 1, -0.2), (-0.05, -0.48, -0.65), L=RIBS_L), R=(-0.1, 0.35, -4.05))),
], home=38, end=58)

# glides in low and upright behind the lead hand, then the back leg and the back fist arrive together
move("FrsDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-58, (0.14, 1, -0.4), (0, -0.5, -0.1), R=RIBS_R), L=(-0.3, 0.2, -2.7), RE=BEHIND_R, LE=OUT_L,
                                   RF=(0.6, -2.6, 1.9), LF=(-0.5, -2.97, -0.4), face=(-2, -4)), lag=dict(RF=1)),
    hit(20, "R", dict(body(74, (-0.1, 1, -0.36), (-0.05, -0.56, -0.8), L=RIBS_L), R=(-0.05, 0.3, -4.3), RE=OUT_R, LE=BEHIND_L,
                      RF=(0.5, -2.97, -1.3), LF=(-0.45, -2.97, 1.4), face=(5, 3)), s=0.74, via=dict(R=(1.4, 0.1, -2.0), RF=(0.6, -2.45, 0.4)), lag=dict(RF=-2.5)),
    dict(at=28, s=1.5, pose=dict(body(82, (-0.1, 1, -0.42), (-0.05, -0.64, -0.9), L=RIBS_L), R=(-0.1, 0.22, -4.25))),
], home=44, end=66, size=1.4)

# R, the Glacier: a dip, the heel goes straight up, and it chops down through the ice with the body folding after it
move("FrsR", [
    dict(at=3.2, s=0.62, pose=dict(body(-22, (0.1, 1, -0.4), (0.05, -0.42, -0.05), R=DOWN_R, L=(-0.7, 0.1, -1.8)), RE=OUT_R, LE=OUT_L,
                                   RF=(0.6, -2.97, 0.7), LF=(-0.5, -2.97, -0.5), face=(-2, 8))),
    dict(at=9.4, s=0.66, pose=dict(body(14, (0.04, 1, 0.46), (-0.1, 0.06, -0.2), R=DOWN_R, L=DOWN_L), RF=(0.25, 1.75, -2.15), LF=(-0.35, -2.97, -0.1), face=(2, 6)),
         via=dict(RF=(0.55, -1.6, -1.5)), air=dict(RF=(2, 13))),
    hit(18, "RF", dict(body(16, (-0.06, 1, -0.62), (0, -0.46, -0.6), R=(1.9, -0.7, 1.4), L=(-1.9, -0.7, 1.4)), RE=OUT_R, LE=OUT_L,
                       RF=(0.42, -2.97, -1.25), LF=(-0.55, -2.97, 0.8), face=(2, 12)), s=0.6),
    dict(at=25, s=1.5, pose=dict(body(18, (-0.06, 1, -0.74), (0, -0.6, -0.66), R=(1.9, -0.4, 1.6), L=(-1.9, -0.4, 1.6)), face=(2, 6))),
], home=41, end=60)

# T, the Frostbite: out behind the lead fist at once, and held there all the way across
move("FrsT", [
    hit(4.6, "L", dict(body(-80, (0.2, 1, -0.2), (0.05, -0.6, -0.7), R=RIBS_R), L=(0.0, 0.3, -4.0), RE=BEHIND_R, LE=OUT_L,
                     RF=(0.5, -2.97, 1.4), LF=(-0.5, -2.97, -1.3), face=(-5, 3)), s=0.56),
    dict(at=15, s=2.6, pose=dict(body(-90, (0.22, 1, -0.3), (0.05, -0.74, -0.85), R=RIBS_R), L=(0.1, 0.2, -4.1), RF=(0.45, -2.97, 1.6), face=(-7, 4))),
], home=32, end=50)

if __name__ == "__main__":
    finish()
