"""The Tempest's other moves. Taekwondo: the hands stay home and low, the body leans away, the legs do the work (tempest.py).

python gold/anim/tempest_moves.py <out.json>

The launcher is a side kick straight up, the slam an axe kick out of the air, the counter a cut kick off the front leg, the dash
a jumping round kick. T is the flying side kick."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("tempest")
HOME_R, HOME_L = (1.0, 0.1, -1.3), (-1.0, 0.1, -1.3)  # the hands in front of the chest
OUT_R, OUT_L = (1.45, 0.4, 0.1), (-1.45, 0.4, 0.1)
DOWN_R, DOWN_L = (1.9, -1.2, 0.7), (-1.9, -1.2, 0.7)

# turns side-on over the standing leg and the foot goes straight up, the body tipping away under it
move("TmpUp", [
    dict(at=3.0, s=0.56, pose=dict(body(40, (0.05, 1, -0.2), (-0.05, -0.34, -0.1), R=HOME_R, L=HOME_L), RE=OUT_R, LE=OUT_L,
                                   RF=(0.45, -2.2, -0.4), LF=(-0.4, -2.97, -0.2), face=(3, 4)), air=dict(RF=(0, 30))),
    hit(10, "RF", dict(body(86, (0.0, 1, 0.95), (-0.1, 0.0, -0.1), R=(1.5, -1.0, -0.8), L=HOME_L), RF=(0.0, 1.75, -2.45), LF=(-0.35, -2.97, 0.1), face=(5, 10)),
        s=0.7, via=dict(RF=(0.5, -1.4, -1.5))),
    dict(at=16, s=1.2, pose=dict(body(94, (0.0, 1, 1.1), (-0.1, 0.04, -0.05), R=(1.5, -1.0, -0.8), L=HOME_L), RF=(0.0, 2.05, -2.2))),
    dict(at=29, s=0.9, pose=dict(body(44, (0, 1, 0.1), (-0.05, -0.1, -0.2), R=HOME_R, L=HOME_L), RF=(0.5, -2.1, -0.8), face=(3, 2))),
], home=39, end=57)

# the leg swung up over his head on the way up, and dropped heel first
move("TmpSlam", [
    dict(at=5.5, s=0.85, pose=dict(body(14, (0, 1, 0.34), (0, 0.05, 0), R=DOWN_R, L=DOWN_L), RE=OUT_R, LE=OUT_L, RF=(0.25, 1.1, -2.2), LF=(-0.5, -2.6, 0.7),
                                   face=(0, 14)), via=dict(RF=(0.5, -1.6, -1.6)), air=dict(RF=(0, 32))),
    dict(at=20, s=3.0, pose=dict(body(8, (0, 1, 0.46), (0, 0.05, 0), R=(2.2, -0.8, 0.9), L=(-2.2, -0.8, 0.9)), RF=(0.25, 1.4, -2.0), LF=(-0.5, -2.45, 0.9), face=(0, 20))),
    hit(36.6, "RF", dict(body(18, (0, 1, -0.6), (0, -0.46, -0.45), R=(1.9, -0.6, 1.4), L=(-1.9, -0.6, 1.4)), RF=(0.42, -2.97, -1.2), LF=(-0.6, -2.97, 1.0), face=(0, 16)), s=0.6),
    dict(at=43, s=1.3, pose=dict(body(22, (0, 1, -0.72), (0, -0.62, -0.5), R=(1.9, -0.4, 1.6), L=(-1.9, -0.4, 1.6)), face=(0, 10))),
], home=62, end=80)

# draws back with the front knee up, and the foot stops them
move("TmpCtr", [
    dict(at=4, s=0.62, pose=dict(body(-30, (0.04, 1, 0.3), (0.05, -0.06, 0.25), R=HOME_R, L=HOME_L), RE=OUT_R, LE=OUT_L, LF=(-0.45, -1.4, -1.3), RF=(0.45, -2.97, 0.4),
                                 face=(-2, 2)), air=dict(LF=(0, 32))),
    hit(16.2, "LF", dict(body(-84, (0.0, 1, 0.6), (0.05, 0.05, -0.25), R=HOME_R, L=(-1.4, -1.0, -0.9)), LF=(-0.3, 0.5, -3.85), RF=(0.4, -2.97, 0.3), face=(-5, 3)), s=0.64,
        via=dict(LF=(-0.5, -0.9, -2.2))),
    dict(at=30, s=0.9, pose=dict(body(-40, (0, 1, 0.05), (0.02, -0.08, -0.2), R=HOME_R, L=HOME_L), LF=(-0.5, -2.2, -1.1), face=(-2, 2))),
], home=40, end=58)

# skips in with the back knee coming, leaves the floor, and whips it round at the head
move("TmpDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-26, (0.08, 1, -0.55), (0, -0.2, -0.1), R=HOME_R, L=HOME_L), RE=OUT_R, LE=OUT_L, RF=(0.55, -2.1, 1.7), LF=(-0.45, -2.8, -0.2),
                                   face=(0, -6)), lag=dict(RF=1)),
    hit(19.4, "RF", dict(body(86, (0.1, 1, 0.6), (-0.1, 0.3, -0.35), R=(1.6, -1.0, -0.4), L=HOME_L), RF=(-0.35, 0.95, -3.7), LF=(-0.45, -2.3, 0.6), face=(5, 4)), s=0.68,
        via=dict(RF=(1.6, -0.7, -1.2)), air=dict(RF=(15, 34))),
    dict(at=25, s=1.0, pose=dict(body(112, (0.05, 1, 0.5), (-0.1, 0.12, -0.45), R=(1.6, -1.0, -0.4), L=HOME_L), RF=(-1.0, 0.5, -3.5), LF=(-0.4, -2.95, 0.3), face=(7, 4))),
    dict(at=36, s=1.0, pose=dict(body(40, (0, 1, -0.05), (-0.05, -0.12, -0.4), R=HOME_R, L=HOME_L), RF=(0.4, -2.5, -0.9), face=(3, 2))),
], home=47, end=66)

# T, the Gale Step: he is there already, side-on in the air behind the foot, the other leg tucked under him
move("TmpT", [
    hit(6, "RF", dict(body(88, (0.0, 1, 0.9), (-0.1, 0.3, -0.5), R=(1.4, -0.4, -1.2), L=HOME_L), RE=OUT_R, LE=OUT_L, RF=(-0.2, 0.5, -3.75), LF=(-0.4, -1.7, 0.4), face=(5, 4)), s=0.58,
        via=dict(RF=(0.3, -0.8, -2.0)), air=dict(RF=(0, 26))),
    dict(at=15, s=1.8, pose=dict(body(96, (0.0, 1, 0.85), (-0.1, 0.16, -0.5), R=(1.4, -0.5, -1.2), L=HOME_L), RF=(-0.3, 0.35, -3.7), LF=(-0.4, -2.1, 0.6))),
    dict(at=27, s=0.85, pose=dict(body(44, (0, 1, 0.0), (-0.05, -0.16, -0.4), R=HOME_R, L=HOME_L), RF=(0.45, -2.4, -0.9), LF=(-0.45, -2.97, 0.2), face=(3, 4))),
], home=37, end=54)

if __name__ == "__main__":
    finish()
