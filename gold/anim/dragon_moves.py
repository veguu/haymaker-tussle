"""The Dragon's other moves. Muay Thai: tall, the long high guard, elbows and knees (dragon.py).

python gold/anim/dragon_moves.py <out.json>

The launcher is a rising elbow, the slam a falling one, the counter a short elbow over their punch, the dash a flying knee.
R, the Breath, fills the chest and throws it forward; T, the Wingbeat, beats both arms down as the knee drives up."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("dragon")
HIGH_R, HIGH_L = (0.95, 1.0, -1.55), (-0.95, 1.0, -1.55)  # the long, high guard
UNDER_R, UNDER_L = (1.4, -0.35, -0.2), (-1.4, -0.35, -0.2)
TOP_R, TOP_L = (1.45, 0.65, 0.0), (-1.45, 0.65, 0.0)
BACK_R, BACK_L = (1.9, -0.8, 1.4), (-1.9, -0.8, 1.4)
WING_R, WING_L = (3.1, 1.7, -0.2), (-3.1, 1.7, -0.2)

# sinks over the back leg, and the whole right side rises behind a bent arm
move("DrgUp", [
    dict(at=3.2, s=0.6, pose=dict(body(-42, (0.28, 1, -0.4), (0.2, -0.56, -0.05), R=(1.35, -0.8, -1.3), L=HIGH_L), RE=(1.5, 0.35, 0.2), LE=UNDER_L, RF=(0.7, -2.97, 0.85),
                                   LF=(-0.55, -2.97, -0.7), face=(-2, 6))),
    hit(10.4, "R", dict(body(66, (-0.1, 1, -0.04), (-0.05, 0.05, -0.95), L=HIGH_L), R=(-0.3, 2.1, -2.75), RE=(1.45, 0.75, -0.2), RF=(0.55, -2.97, -0.2), LF=(-0.5, -2.97, -0.95),
                        face=(4, -4)), s=0.68, via=dict(R=(1.6, -0.2, -1.6), RF=(0.65, -2.5, 0.3))),
    dict(at=15, s=1.3, pose=dict(body(82, (-0.1, 1, 0.22), (-0.06, 0.16, -1.0), L=HIGH_L), R=(-0.35, 2.5, -2.2), face=(6, -10))),
], home=36, end=55)

# falls behind a raised elbow, the other hand pointing the way
move("DrgSlam", [
    dict(at=5.5, s=0.9, pose=dict(body(-46, (0.08, 1, 0.2), (0, 0.05, 0), R=(1.2, 2.4, 0.5), L=(-0.4, 0.7, -2.4)), RE=(1.5, 0.75, -0.1), LE=TOP_L, RF=(0.55, -2.2, 1.4),
                                  LF=(-0.5, -1.4, -1.5), face=(-2, 14)), via=dict(R=(2.1, 1.0, -1.1))),
    dict(at=20, s=3.0, pose=dict(body(-58, (0.12, 1, 0.34), (0, 0, 0.05), R=(1.2, 2.4, 0.9), L=(-0.4, 0.5, -2.5)), RF=(0.55, -2.0, 1.6), LF=(-0.5, -1.3, -1.6), face=(-3, 20))),
    hit(36.6, "R", dict(body(64, (-0.22, 1, -0.9), (-0.05, -0.78, -0.9), L=(-0.9, 0.5, -1.6)), R=(-0.5, -2.15, -3.0), RE=(1.45, 0.85, -0.2), LE=UNDER_L, RF=(0.65, -2.9, 1.2),
                        LF=(-0.65, -2.97, -1.2), face=(3, 18)), s=0.62, via=dict(R=(1.5, 1.9, -1.2))),
    dict(at=44, s=1.4, pose=dict(body(74, (-0.22, 1, -1.0), (-0.05, -0.92, -0.96), L=(-0.9, 0.5, -1.6)), R=(-0.6, -2.3, -2.9), face=(3, 10))),
], home=63, end=82)

# lifts the guard so their punch slides along it, steps in under it, and the elbow comes across
move("DrgCtr", [
    dict(at=4, s=0.62, pose=dict(body(-30, (0.1, 1, 0.2), (0.12, -0.22, 0.15), R=(1.3, 1.1, -1.1), L=(-0.5, 1.5, -1.6)), RE=(1.55, 0.1, 0.4), LE=UNDER_L, LF=(-0.5, -2.97, -0.6),
                                 RF=(0.6, -2.97, 0.9), face=(-2, 4))),
    hit(17.6, "R", dict(body(90, (-0.2, 1, -0.28), (-0.1, -0.1, -1.3), L=HIGH_L), R=(-1.2, 0.85, -3.2), RE=(1.5, 0.75, -0.1), LF=(-0.5, -2.97, -1.4), RF=(0.55, -2.97, 0.2),
                        face=(5, 3)), s=0.7, via=dict(R=(2.5, 1.0, -0.6), LF=(-0.5, -2.55, -1.1), RF=(0.6, -2.6, 0.6))),
    dict(at=24, s=1.4, pose=dict(body(106, (-0.2, 1, -0.32), (-0.1, -0.16, -1.35), L=HIGH_L), R=(-1.6, 0.75, -2.8), face=(7, 3))),
], home=37, end=58)

# runs in tall with both hands reaching for their neck, and the knee comes off the floor with him
move("DrgDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-16, (0.04, 1, -0.6), (0, -0.2, -0.1), R=(0.8, 1.1, -2.0), L=(-0.8, 1.1, -2.0)), RE=TOP_R, LE=TOP_L, RF=(0.5, -2.1, 1.9), LF=(-0.45, -2.85, -0.1),
                                   face=(0, -8)), lag=dict(RF=1)),
    hit(19.4, "RF", dict(body(34, (-0.04, 1, 0.5), (-0.05, 0.4, -0.75), R=(1.4, -0.7, -0.5), L=(-0.95, -0.2, -1.3)), RF=(-0.1, 0.5, -3.3), LF=(-0.4, -2.3, 0.9), face=(2, 8)), s=0.7,
        via=dict(RF=(0.5, -1.6, -0.8)), air=dict(RF=(14, 34)), lag=dict(R=0.2, L=0.6)),
    dict(at=26, s=1.2, pose=dict(body(38, (-0.02, 1, 0.34), (-0.05, 0.16, -0.85), R=(1.4, -0.7, -0.5), L=(-0.95, 0.0, -1.4)), RF=(-0.05, 0.1, -3.2), LF=(-0.4, -2.85, 0.5), face=(2, 4))),
    dict(at=36, s=0.95, pose=dict(body(12, (0, 1, -0.1), (0, -0.14, -0.5), R=HIGH_R, L=HIGH_L), RE=UNDER_R, LE=UNDER_L, RF=(0.5, -2.6, -0.8), LF=(-0.45, -2.97, 0.4), face=(0, 2))),
], home=47, end=66)

# R, the Breath: the chest fills, the head goes back and the arms open with it; then all of it is thrown forward, and kept there
move("DrgR", [
    dict(at=9.0, s=1.9, pose=dict(body(-8, (0, 1, 0.42), (0, 0.04, 0.25), R=(2.75, 1.6, 1.0), L=(-2.75, 1.6, 1.0)), RE=TOP_R, LE=TOP_L, RF=(0.65, -2.97, 0.9), LF=(-0.55, -2.97, -0.6),
                                  face=(0, -20)), lag=dict(R=1.5, L=0.5, face=2.5)),
    hit(21, "up", dict(body(4, (0, 1, -0.56), (0, -0.42, -0.6), R=BACK_R, L=BACK_L), RF=(0.7, -2.97, 1.0), LF=(-0.6, -2.97, -1.2), face=(0, 16)), s=0.76,
        via=dict(LF=(-0.55, -2.55, -0.9)), lag=dict(up=0.0, R=1.4, L=2.2, face=0.6)),
    dict(at=38, s=3.0, pose=dict(body(14, (-0.03, 1, -0.62), (0, -0.46, -0.64), R=(2.0, -0.6, 1.2), L=(-1.8, -0.8, 1.6)), face=(1, 14)), lag=dict(R=2, L=-1)),
    dict(at=55, s=3.0, pose=dict(body(-12, (0.03, 1, -0.66), (0, -0.5, -0.66), R=(1.8, -0.8, 1.6), L=(-2.0, -0.6, 1.2)), face=(-1, 14)), lag=dict(R=-1, L=2)),
], home=78, end=96)

# T, the Wingbeat: arms up and wide, beaten down, and the knee goes up as they do
move("DrgT", [
    dict(at=1.5, s=0.42, pose=dict(body(0, (0, 1, -0.2), (0, -0.5, 0), R=WING_R, L=WING_L), RE=TOP_R, LE=TOP_L, RF=(0.55, -2.97, 0.5), LF=(-0.55, -2.97, -0.4), face=(0, 4))),
    hit(6.4, "RF", dict(body(14, (0, 1, 0.14), (0, 0.05, -0.2), R=(2.1, -1.2, 0.3), L=(-2.1, -1.2, 0.3)), RF=(0.05, -0.3, -2.15), LF=(-0.45, -3.0, 0.4), face=(0, 0)), s=0.54,
        air=dict(RF=(0, 24)), lag=dict(R=0.4, L=1.0)),
    dict(at=15, s=1.7, pose=dict(body(10, (0, 1, 0.0), (0, 0, -0.15), R=(2.6, -0.7, 0.2), L=(-2.6, -0.7, 0.2)), RF=(0.1, -0.8, -2.05), LF=(-0.4, -2.85, 0.9), face=(0, 6))),
], home=29, end=46, size=1.0)

if __name__ == "__main__":
    finish()
