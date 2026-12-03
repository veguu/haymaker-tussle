"""The Beast's other moves. Lethwei: in close, hunched, both hands grabbing, and the head is a weapon too (beast.py).

python gold/anim/beast_moves.py <out.json>

The slam brings both fists down from over his head, the counter is the headbutt, the dash a wild swinging right. T, the Pounce,
is a long leap with the fist drawn back that comes down with him. (His uppercut and his rush stay as they are.)"""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("beast")
OPEN_R, OPEN_L = (1.25, -0.25, -1.35), (-1.25, -0.25, -1.35)  # a hand ready to grab, low and open
OUT_R, OUT_L = (1.6, 0.3, 0.35), (-1.6, 0.3, 0.35)
TOP_R, TOP_L = (1.5, 0.75, 0.0), (-1.5, 0.75, 0.0)
PULL_R, PULL_L = (1.9, -0.9, 1.4), (-1.9, -0.9, 1.4)  # dragged back past the hips

# bent backwards with both fists over his head, and the whole body folds round them
move("BstSlam", [
    dict(at=5.5, s=0.9, pose=dict(body(0, (0, 1, 0.36), (0, 0.05, 0), R=(0.95, 2.55, 0.5), L=(-0.95, 2.55, 0.5)), RE=TOP_R, LE=TOP_L, RF=(0.6, -2.3, 1.2), LF=(-0.6, -2.3, 1.2),
                                  face=(0, 14)), via=dict(R=(2.2, 1.0, -1.0), L=(-2.2, 1.0, -1.0)), lag=dict(L=1.2, LF=0)),
    dict(at=20, s=3.0, pose=dict(body(-6, (0, 1, 0.54), (0, 0, 0.05), R=(0.95, 2.5, 0.9), L=(-0.95, 2.5, 0.9)), RF=(0.6, -2.1, 1.4), LF=(-0.6, -2.15, 1.35), face=(0, 22))),
    hit(36.6, "R", dict(body(6, (0, 1, -1.05), (0, -0.85, -0.3)), R=(0.45, -2.4, -2.7), L=(-0.45, -2.4, -2.6), RF=(0.75, -2.97, 1.0), LF=(-0.75, -2.97, -0.8), face=(0, 20)), s=0.64,
        via=dict(R=(1.0, 2.2, -1.7), L=(-1.0, 2.2, -1.7)), lag=dict(L=0.8)),
    dict(at=44, s=1.5, pose=dict(body(4, (0, 1, -1.2), (0, -1.0, -0.36)), R=(0.45, -2.45, -2.6), L=(-0.45, -2.45, -2.5), face=(0, 8))),
], home=64, end=84, size=1.35)

# rears back with his hands out for their head, then drags it onto his own
move("BstCtr", [
    dict(at=4, s=0.62, pose=dict(body(-10, (0.04, 1, 0.5), (0.05, -0.2, 0.25), R=(0.75, 0.7, -1.95), L=(-0.75, 0.7, -1.95)), RE=TOP_R, LE=TOP_L, LF=(-0.6, -2.97, -0.6),
                                 RF=(0.65, -2.97, 0.9), face=(0, -14))),
    hit(17.4, "up", dict(body(4, (0.0, 1, -1.0), (0.0, -0.5, -1.35), R=PULL_R, L=PULL_L), RE=TOP_R, LE=TOP_L, LF=(-0.65, -2.97, -1.5), RF=(0.65, -2.97, 0.3), face=(0, 30)), s=0.68,
        via=dict(LF=(-0.6, -2.55, -1.1)), lag=dict(up=0.0, L=2.0)),
    dict(at=24, s=1.4, pose=dict(body(6, (0.0, 1, -1.1), (0.0, -0.62, -1.45), R=(1.9, -0.6, 1.6), L=(-1.9, -0.6, 1.6)), face=(0, 24))),
], home=38, end=58)

# on all but four feet, then he swings from right behind him
move("BstDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-40, (0.12, 1, -1.05), (0, -0.6, -0.15), R=(2.4, -0.4, 1.1), L=OPEN_L), RE=TOP_R, LE=OUT_L, RF=(0.6, -2.1, 2.1), LF=(-0.55, -2.9, 0.1),
                                   face=(0, -16)), via=dict(R=(2.6, -0.4, -0.3)), lag=dict(RF=1)),
    hit(20, "R", dict(body(92, (-0.44, 1, -0.62), (-0.15, -0.4, -0.8), L=PULL_L), R=(-0.5, 0.5, -3.8), RE=(1.4, 0.8, -0.2), LE=TOP_L, RF=(0.55, -2.97, -1.1), LF=(-0.55, -2.2, 1.9),
                      face=(7, 6)), s=0.74, via=dict(R=(3.0, 1.1, -0.2), RF=(0.65, -2.3, 0.5)), lag=dict(RF=-2.5, LF=-0.5)),
    dict(at=28, s=1.5, pose=dict(body(110, (-0.44, 1, -0.66), (-0.15, -0.54, -0.9), L=PULL_L), R=(-1.1, 0.2, -3.5), LF=(-0.55, -2.8, 1.6), face=(9, 6))),
], home=45, end=66, size=1.35)

# T, the Pounce: off the floor with the fist drawn back, hangs there stretching, and it lands with him
move("BstT", [
    dict(at=1.4, s=0.4, pose=dict(body(-16, (0.06, 1, -0.5), (0, -0.7, 0), R=PULL_R, L=PULL_L), RE=TOP_R, LE=TOP_L, RF=(0.7, -2.97, 0.6), LF=(-0.6, -2.97, -0.5), face=(0, 10))),
    hit(6, "R", dict(body(-52, (0.1, 1, 0.12), (0, 0.05, 0), R=(1.7, 1.9, 1.2), L=(-0.6, 0.7, -2.1)), RF=(0.55, -2.2, 1.7), LF=(-0.5, -1.7, -1.0), face=(-2, 4)), s=0.5,
        lag=dict(L=0.6)),
    dict(at=22, s=3.6, pose=dict(body(-68, (0.14, 1, 0.34), (0, 0, 0.05), R=(1.7, 1.8, 1.5), L=(-0.6, 0.5, -2.2)), RF=(0.55, -2.0, 1.9), LF=(-0.5, -1.6, -1.1), face=(-3, 16))),
    hit(47, "R", dict(body(72, (-0.4, 1, -0.78), (-0.05, -0.6, -0.6), L=PULL_L), R=(0.0, -0.8, -3.7), RE=(1.35, 0.9, 0.0), LE=TOP_L, RF=(0.7, -2.97, -1.0), LF=(-0.6, -2.97, 1.1), face=(4, 10)),
        s=0.8, via=dict(R=(1.7, 1.8, -1.0), RF=(0.6, -2.2, 0.2))),
    dict(at=54, s=1.4, pose=dict(body(80, (-0.42, 1, -0.88), (-0.05, -0.74, -0.66), L=PULL_L), R=(-0.05, -1.0, -3.6))),
], home=67, end=86)

if __name__ == "__main__":
    finish()
