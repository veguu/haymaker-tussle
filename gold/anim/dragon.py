"""The Dragon's basic string. Muay Thai: tall and heavy.

python gold/anim/dragon.py <out.json>

The push kick, an elbow from each side, the driving knee. He stands tall with a high guard and walks people down: the kick shoves, the
elbows are short and close with the whole torso turning over them, and the last knee comes up with the hips thrown in. A press every
20 frames."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin  # noqa: E402

m1, body, stroke, finish = begin("dragon", gap=20)
HIGH_R, HIGH_L = (0.95, 1.0, -1.55), (-0.95, 1.0, -1.55)  # the long, high guard
UNDER_R, UNDER_L = (1.4, -0.35, -0.2), (-1.4, -0.35, -0.2)
TOP_R, TOP_L = (1.45, 0.65, 0.0), (-1.45, 0.65, 0.0)
FEET = dict(LF=(-0.5, -2.97, -0.7), RF=(0.5, -2.97, 0.7))

MOVES = {
    # the knee rises to the chest, then the foot shoves straight out
    "DrgHit1": (11, [
        dict(at=3.2, s=0.6, pose=dict(body(-8, (0.0, 1, 0.08), (0.0, 0.05, -0.1), R=HIGH_R, L=HIGH_L), RE=UNDER_R, LE=UNDER_L, LF=(-0.45, -1.2, -1.4), face=(0, 0)),
             lag=dict(LF=0.0), air=dict(LF=(0, 22))),
        dict(at=8.0, s=dict(LF=0.56, **{"*": 0.8}), hard=1.1, tail=0.18, pose=dict(body(-40, (0.04, 1, 0.42), (0.05, 0.08, -0.45), R=HIGH_R, L=(-1.4, -0.6, -0.6)), LE=TOP_L, LF=(0.35, 0.35, -3.85),
                                                                                   face=(-2, 2)), lag=dict(LF=-0.2)),
        dict(at=17.0, s=0.72, pose=dict(body(-26, (0.0, 1, -0.06), (0.0, 0.0, -0.4), R=HIGH_R, L=HIGH_L), LE=UNDER_L, LF=(-0.5, -2.97, -0.45))),
    ], 30, 48),
    # a short rear elbow across the jaw, the shoulder coming over with it
    "DrgHit2": (11, [
        dict(at=7.4, s=stroke("R", 0.94, 0.8), hard=1.1, tail=0.2, pose=dict(body(86, (-0.2, 1, -0.26), (-0.1, 0.0, -1.15), L=HIGH_L), R=(-0.7, 0.75, -3.25), RE=(1.5, 0.75, -0.2), LE=UNDER_L,
                                                                              face=(4, 2), **FEET),
             lag=dict(R=-0.3, L=2.2, pos=-2.0, up=0.6), via=dict(R=(2.3, 0.9, -0.5))),
    ], 30, 49),
    # and the lead one back the other way, rising
    "DrgHit3": (11, [
        dict(at=7.4, s=stroke("L", 0.94, 0.8), hard=1.1, tail=0.2, pose=dict(body(-88, (0.16, 1, -0.2), (0.1, 0.06, -1.2), R=HIGH_R), L=(0.75, 0.95, -3.25), LE=(-1.5, 0.65, -0.2), RE=UNDER_R,
                                                                              face=(-5, 0), **FEET),
             lag=dict(L=-0.3, R=2.2, pos=-2.0, up=0.6), via=dict(L=(-2.3, 0.4, -0.6))),
    ], 30, 49),
    # the hands pull down, the hips go through, and the knee is driven up into the middle
    "DrgHit4": (16, [
        dict(at=5.0, s=0.84, pose=dict(body(-20, (0.02, 1, -0.26), (0.0, -0.22, -0.3), R=(0.8, 1.1, -2.0), L=(-0.8, 1.1, -2.0)), RE=TOP_R, LE=TOP_L, RF=(0.6, -2.7, 0.9), LF=(-0.35, -2.97, -0.5),
                                      face=(0, 0)), lag=dict(RF=0.4), air=dict(RF=(1, 34))),
        dict(at=12.0, s=dict(RF=0.74, **{"*": 0.92}), hard=1.15, tail=0.18, pose=dict(body(46, (-0.04, 1, 0.46), (-0.05, 0.28, -0.95), R=(1.3, -0.5, -0.8), L=(-1.0, -0.2, -1.4)), RE=TOP_R, LE=TOP_L,
                                                                                       RF=(-0.3, 0.75, -3.7), face=(2, 10)),
             lag=dict(RF=-0.2, R=0.2, L=0.6)),
    ], 40, 66),
}

if __name__ == "__main__":
    finish(MOVES)
