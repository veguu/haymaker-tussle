"""The Inferno's basic string. Kickboxing, pressure: always leaning in, one hand starting the next.

python gold/anim/inferno.py <out.json>

Jab, cross, lead hook to the head, then the rear round kick the hands were hiding. A press every 19 frames."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin  # noqa: E402

m1, body, stroke, finish = begin("inferno", gap=19)
CHIN_R, CHIN_L = (0.85, 0.75, -1.4), (-0.85, 0.75, -1.4)
ELBOW_R, ELBOW_L = (1.25, -0.6, -0.45), (-1.25, -0.6, -0.45)
FEET = dict(LF=(-0.5, -2.97, -0.9), RF=(0.5, -2.97, 0.8))

MOVES = {
    "InfHit1": (10, [
        dict(at=6.2, s=stroke("L", 0.72), hard=1.15, tail=0.18, pose=dict(body(-64, (0.08, 1, -0.34), (0.05, -0.12, -0.6), R=CHIN_R), L=(0.1, 0.45, -3.95), LE=m1.PUNCH_L, RE=ELBOW_R,
                                                                          face=(-3, 4), **FEET),
             lag=dict(L=-0.4, R=2.0, pos=-1.8, up=0.5), via=dict(L=(-1.6, 0.6, -1.1))),
    ], 28, 44),
    "InfHit2": (10, [
        dict(at=6.2, s=stroke("R", 0.8), hard=1.1, tail=0.18, pose=dict(body(80, (-0.18, 1, -0.42), (-0.08, -0.18, -0.75), L=CHIN_L), R=(-1.0, 0.35, -4.05), RE=m1.PUNCH_R, LE=ELBOW_L,
                                                                         face=(5, 5), **FEET),
             lag=dict(R=-0.5, L=2.2, pos=-1.8, up=0.5), via=dict(R=(1.7, 0.7, -0.9))),
    ], 28, 45),
    # high and round, at the head, the shoulder rolling over behind it
    "InfHit3": (10, [
        dict(at=6.2, s=stroke("L", 0.82), hard=1.1, tail=0.18, pose=dict(body(-92, (0.3, 1, -0.3), (0.14, -0.1, -0.7), R=CHIN_R), L=(1.0, 0.95, -3.35), LE=(-1.35, 0.8, -0.2), RE=ELBOW_R,
                                                                          face=(-6, 3), **FEET),
             lag=dict(L=-0.5, R=2.2, pos=-1.8, up=0.5), via=dict(L=(-2.5, 0.9, -0.8))),
    ], 28, 46),
    # the hips open, the knee comes round, the shin follows; the same side's arm is thrown down against it
    "InfHit4": (14, [
        dict(at=4.4, s=0.8, pose=dict(body(-34, (0.12, 1, 0.02), (-0.1, 0.0, -0.35), R=(1.0, 0.8, -1.2), L=CHIN_L), RE=ELBOW_R, LE=ELBOW_L, RF=(1.1, -2.1, 0.9), LF=(-0.35, -2.97, -0.5),
                                     face=(0, 0)), lag=dict(RF=0.8), air=dict(RF=(1, 30))),
        dict(at=10.4, s=dict(RF=0.66, **{"*": 0.84}), hard=1.15, tail=0.17, pose=dict(body(104, (-0.16, 1, 0.5), (-0.18, 0.08, -0.35), R=(0.95, 0.45, -1.35), L=(-0.9, 0.7, -1.3)),
                                                                                       RE=(1.45, 0.3, 0.0), LE=ELBOW_L, RF=(-0.9, 0.75, -3.75), face=(2, 2)),
             lag=dict(RF=-0.2, L=2.0, R=0.6)),
    ], 34, 58),
}

if __name__ == "__main__":
    finish(MOVES)
