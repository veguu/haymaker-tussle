"""The Bruiser's other moves. He gets low, waits a moment, and everything he weighs comes with the fist (bruiser.py).

python gold/anim/bruiser_moves.py <out.json>

The uppercut starts from the knee, the slam is a hammer fist down on one knee, the counter a hook to the ribs under their punch,
the dash a falling right hand. R, the Quake, is a punch straight down through the floor."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("bruiser")
RIBS_R, RIBS_L = (1.5, -0.35, -0.8), (-1.5, -0.35, -0.8)
BACK_R, BACK_L = (1.5, 0.75, 0.75), (-1.5, 0.75, 0.75)
OUT_R, OUT_L = (1.4, 0.6, -0.1), (-1.4, 0.6, -0.1)
TOP_R, TOP_L = (1.5, 0.75, 0.1), (-1.5, 0.75, 0.1)

# right down over the back knee, then the legs lift the whole of him behind the fist
move("BrzUp", [
    dict(at=3.6, s=0.66, pose=dict(body(-44, (0.4, 1, -0.66), (0.25, -0.95, -0.05), R=(1.5, -1.25, -0.3), L=RIBS_L), RE=OUT_R, LE=BACK_L,
                                   RF=(0.85, -2.97, 0.9), LF=(-0.7, -2.97, -0.7), face=(-3, 8))),
    hit(10.8, "R", dict(body(58, (-0.06, 1, 0.0), (-0.05, 0.0, -0.5), L=RIBS_L), R=(-0.05, 2.2, -2.4), RE=(1.3, 0.35, -0.35), RF=(0.65, -2.97, 0.05), LF=(-0.65, -2.97, -0.9),
                        face=(4, -6)), s=0.72, via=dict(R=(1.2, -1.2, -1.7), RF=(0.75, -2.5, 0.4))),
    dict(at=16, s=1.4, pose=dict(body(72, (-0.04, 1, 0.32), (-0.06, 0.16, -0.55), L=RIBS_L), R=(-0.25, 3.05, -1.5), face=(5, -14))),
], home=39, end=60, size=1.3)

# the fist raised like a hammer the whole way down, and he lands on one knee behind it
move("BrzSlam", [
    dict(at=5.5, s=0.9, pose=dict(body(-34, (0.04, 1, 0.3), (0, 0.05, 0), R=(1.5, 2.5, 0.3), L=(-1.0, 0.3, -1.6)), RE=TOP_R, LE=OUT_L, RF=(0.65, -2.3, 1.3), LF=(-0.65, -2.1, -0.6),
                                  face=(0, 14)), via=dict(R=(2.2, 0.9, -1.0))),
    dict(at=20, s=3.0, pose=dict(body(-44, (0.06, 1, 0.46), (0, 0, 0.05), R=(1.5, 2.5, 0.7), L=(-1.0, 0.1, -1.7)), RF=(0.65, -2.1, 1.5), LF=(-0.65, -1.95, -0.75), face=(0, 20))),
    hit(36.6, "R", dict(body(36, (-0.14, 1, -1.0), (0, -1.0, -0.2), L=RIBS_L), R=(0.3, -2.45, -2.4), RE=TOP_R, LE=BACK_L, RF=(0.8, -2.8, 1.6), LF=(-0.85, -2.97, -0.8), face=(2, 18)),
        s=0.62, via=dict(R=(1.1, 2.3, -1.4))),
    dict(at=44, s=1.5, pose=dict(body(44, (-0.16, 1, -1.12), (0, -1.14, -0.26), L=RIBS_L), R=(0.28, -2.45, -2.4), face=(2, 8))),
], home=66, end=86, size=1.4)

# lets it go over his shoulder on the way down, and the hook goes in under it
move("BrzCtr", [
    dict(at=4, s=0.64, pose=dict(body(-34, (0.5, 1, -0.4), (0.35, -0.8, -0.05), R=(1.7, -0.4, -1.1), L=(-0.7, 0.75, -1.5)), RE=(1.6, 0.5, 0.5), LE=(-1.4, -0.4, -0.2),
                                 RF=(0.9, -2.97, 0.7), LF=(-0.6, -2.97, -0.7), face=(-2, 8))),
    hit(17.6, "R", dict(body(84, (-0.22, 1, -0.4), (-0.15, -0.62, -0.75), L=RIBS_L), R=(-0.35, 0.0, -3.5), RE=(1.5, 0.35, -0.2), LE=BACK_L, RF=(0.65, -2.97, 0.1), LF=(-0.65, -2.97, -1.1),
                        face=(6, 4)), s=0.72, via=dict(R=(2.6, 0.0, -0.8), RF=(0.8, -2.55, 0.4))),
    dict(at=25, s=1.5, pose=dict(body(98, (-0.24, 1, -0.44), (-0.15, -0.7, -0.8), L=RIBS_L), R=(-0.75, 0.0, -3.4))),
], home=40, end=62, size=1.35)

# head down behind the lead shoulder, the fist dragged along behind, then he falls onto them with it
move("BrzDash", [
    dict(at=4.5, s=0.8, pose=dict(body(-62, (0.24, 1, -0.78), (0.05, -0.5, -0.1), R=(1.8, -0.7, 1.5), L=(-1.1, 0.9, -1.4)), RE=TOP_R, LE=(-1.5, -0.3, -0.2), RF=(0.65, -2.1, 2.1),
                                  LF=(-0.6, -2.9, 0.0), face=(-2, -8)), via=dict(R=(2.2, -0.4, -0.2)), lag=dict(RF=1)),
    hit(20, "R", dict(body(82, (-0.4, 1, -0.66), (-0.1, -0.5, -0.8), L=RIBS_L), R=(-0.1, 0.1, -4.2), RE=OUT_R, LE=BACK_L, RF=(0.55, -2.97, -1.1), LF=(-0.55, -2.97, 1.5), face=(6, 4)),
        s=0.78, via=dict(R=(2.9, 1.1, -0.1), RF=(0.7, -2.4, 0.4)), lag=dict(RF=-2.5)),
    dict(at=29, s=1.6, pose=dict(body(92, (-0.42, 1, -0.78), (-0.1, -0.66, -0.95), L=RIBS_L), R=(-0.15, -0.15, -4.1), face=(7, 6))),
], home=47, end=70, size=1.4)

# R, the Quake: breathes in tall with the fist by his ear, and puts it through the floor
move("BrzR", [
    dict(at=6.0, s=0.9, pose=dict(body(-30, (0.06, 1, -0.3), (0.05, -0.5, -0.05), R=(1.5, -0.9, -0.9), L=(-0.9, -0.3, -1.6)), RE=OUT_R, LE=OUT_L, RF=(0.8, -2.97, 0.8),
                                  LF=(-0.75, -2.97, -0.7), face=(-2, 10))),
    dict(at=14.6, s=0.95, pose=dict(body(-58, (0.0, 1, 0.26), (0.05, 0.1, 0.1), R=(1.5, 2.5, 0.6), L=(-0.8, -0.2, -1.8)), RE=TOP_R, face=(-3, 4)), via=dict(R=(2.2, 0.8, -0.4))),
    hit(24, "R", dict(body(40, (-0.2, 1, -1.0), (0, -1.0, -0.25), L=RIBS_L), R=(0.2, -2.5, -2.4), LE=BACK_L, RF=(0.9, -2.97, 1.1), LF=(-0.8, -2.97, -0.9), face=(2, 16)), s=0.66,
        via=dict(R=(1.2, 2.2, -1.4))),
    dict(at=32, s=1.6, pose=dict(body(48, (-0.22, 1, -1.14), (0, -1.16, -0.3), L=RIBS_L), R=(0.2, -2.5, -2.4), face=(2, 8))),
], home=50, end=72, size=1.4)

if __name__ == "__main__":
    finish()
