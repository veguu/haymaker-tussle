"""The Frost's basic string. Karate: long, low and exact.

python gold/anim/frost.py <out.json>

Lunge punch, reverse punch, front kick, the deep reverse punch. The back stays straight and the whole body drives forward low; each
hit stops sharply (a harder stroke, a short tail) as the other fist snaps back to the hip. A press every 20 frames."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin  # noqa: E402

m1, body, stroke, finish = begin("frost", gap=20)
HIP_R, HIP_L = (1.45, -0.5, -0.75), (-1.45, -0.5, -0.75)  # the fist drawn back, on the body
BACK_R, BACK_L = (1.5, 0.7, 0.8), (-1.5, 0.7, 0.8)
FEET = dict(LF=(-0.5, -2.97, -0.9), RF=(0.5, -2.97, 0.9))
SHARP = dict(hard=1.35, tail=0.13)

MOVES = {
    "FrsHit1": (11, [
        dict(at=2.8, s=0.55, pose=dict(body(-8, (0.0, 1, -0.02), (0.0, -0.34, 0.0), R=(0.7, 0.5, -1.7), L=HIP_L), RE=(1.45, 0.4, -0.1), LE=BACK_L)),
        dict(at=7.8, s=stroke("L", 0.72), **SHARP, pose=dict(body(-56, (0.02, 1, -0.1), (0.05, -0.5, -0.85), R=HIP_R), L=(0.3, 0.35, -4.05), LE=m1.PUNCH_L, RE=BACK_R, face=(-2, 0), **FEET),
             lag=dict(L=-0.2, R=0.2, pos=-2.2, up=0.0), via=dict(L=(-1.5, 0.1, -1.2))),
    ], 30, 47),
    "FrsHit2": (11, [
        dict(at=7.2, s=stroke("R", 0.78), **SHARP, pose=dict(body(62, (-0.02, 1, -0.1), (-0.05, -0.56, -0.8), L=HIP_L), R=(-0.75, 0.35, -4.05), RE=m1.PUNCH_R, LE=BACK_L, face=(3, 0), **FEET),
             lag=dict(R=-0.2, L=0.2, pos=-2.2, up=0.0), via=dict(R=(1.5, 0.1, -1.2))),
    ], 30, 48),
    # the knee first, then the foot snaps out on the centre line, and comes down in front for the next
    "FrsHit3": (11, [
        dict(at=3.4, s=0.56, pose=dict(body(6, (0.0, 1, 0.1), (0.0, -0.06, -0.35), R=(0.9, 0.3, -1.4), L=(-0.95, 0.3, -1.4)), RE=(1.45, 0.3, 0.0), LE=(-1.45, 0.3, 0.0),
                                      LF=(-0.45, -1.5, -1.5), face=(0, 0)), lag=dict(LF=0.0), air=dict(LF=(0, 22))),
        dict(at=8.0, s=dict(LF=0.5, **{"*": 0.7}), hard=1.3, tail=0.14, pose=dict(body(-34, (0.04, 1, 0.3), (0.05, 0.0, -0.6), R=(0.9, 0.3, -1.4), L=(-1.3, -0.1, -0.9)), RE=(1.45, 0.3, 0.0),
                                                                                  LE=(-1.5, 0.6, 0.3), LF=(0.35, 0.55, -3.95), face=(0, 2)), lag=dict(LF=-0.2)),
        dict(at=16.5, s=0.75, pose=dict(body(-30, (0.0, 1, 0.0), (0.0, -0.3, -0.5), R=HIP_R, L=(-0.7, 0.4, -1.7)), RE=BACK_R, LE=(-1.45, 0.4, -0.1), LF=(-0.5, -2.97, -0.45))),
    ], 30, 48),
    # sinks, then the hips go through and everything stops at once
    "FrsHit4": (15, [
        dict(at=4.6, s=0.75, pose=dict(body(-74, (0.02, 1, 0.0), (0.06, -0.62, -0.15), R=HIP_R, L=(-0.5, 0.5, -1.8)), RE=BACK_R, LE=(-1.45, 0.4, -0.1), **FEET)),
        dict(at=11.0, s=stroke("R", 1.0, 0.7), hard=1.35, tail=0.15, pose=dict(body(72, (-0.04, 1, -0.16), (-0.06, -0.86, -0.95), L=HIP_L), R=(-0.8, 0.2, -4.3), RE=m1.PUNCH_R, LE=BACK_L, face=(4, 2),
                                                                           **FEET),
             lag=dict(R=-0.2, L=0.2, pos=-2.4, up=0.0), via=dict(R=(1.5, 0.0, -1.1))),
    ], 40, 62),
}

if __name__ == "__main__":
    finish(MOVES)
