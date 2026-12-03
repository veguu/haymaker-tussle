"""The Beast's basic string. Lethwei, bare-knuckle: crowd them.

python gold/anim/beast.py <out.json>

Two swinging hooks, a grab into the knee, the overhand right. Crouched, the head low and forward, the arms thrown in from far
outside with the whole back behind them; nothing is ever pulled in neatly. A press every 17 frames."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin  # noqa: E402

m1, body, stroke, finish = begin("beast", gap=17)
OPEN_R, OPEN_L = (1.25, -0.25, -1.35), (-1.25, -0.25, -1.35)  # a hand ready to grab, low and open
OUT_R, OUT_L = (1.6, 0.3, 0.35), (-1.6, 0.3, 0.35)
FEET = dict(LF=(-0.6, -2.97, -0.9), RF=(0.6, -2.97, 0.8))

MOVES = {
    "BstHit1": (10, [
        dict(at=2.2, s=0.5, pose=dict(body(14, (-0.2, 1, -0.4), (-0.1, -0.5, 0.0), R=OPEN_R, L=(-2.2, 0.3, 0.1)), LE=(-1.5, 0.8, -0.1), RE=OUT_R)),
        dict(at=6.8, s=stroke("L", 0.8, 0.82), hard=1.05, tail=0.22, pose=dict(body(-88, (0.36, 1, -0.5), (0.2, -0.5, -0.75), R=OPEN_R), L=(1.15, 0.55, -3.35), LE=(-1.4, 0.8, -0.2), RE=OUT_R,
                                                                               face=(-6, 8), **FEET),
             lag=dict(L=-0.3, R=2.6, pos=-1.6, up=1.0), via=dict(L=(-2.7, 0.9, -0.9))),
    ], 28, 45),
    "BstHit2": (10, [
        dict(at=6.4, s=stroke("R", 0.84, 0.82), hard=1.05, tail=0.22, pose=dict(body(88, (-0.36, 1, -0.52), (-0.2, -0.46, -0.8), L=OPEN_L), R=(-1.25, 0.5, -3.4), RE=(1.4, 0.8, -0.2), LE=OUT_L,
                                                                                face=(6, 8), **FEET),
             lag=dict(R=-0.4, L=2.6, pos=-1.6, up=1.0), via=dict(R=(2.7, 0.9, -0.9))),
    ], 28, 46),
    # both hands go out round the neck and drag it down onto the knee
    "BstHit3": (10, [
        dict(at=2.8, s=0.5, pose=dict(body(4, (0.0, 1, -0.4), (0.0, -0.3, -0.6), R=(0.75, 0.9, -2.1), L=(-0.75, 0.9, -2.1)), RE=(1.3, 0.75, -0.1), LE=(-1.3, 0.75, -0.1),
                                      LF=(-0.45, -2.2, -0.6), face=(0, 0)), lag=dict(LF=0.0, R=-0.3, L=-0.3), air=dict(LF=(0, 22))),
        dict(at=7.4, s=dict(LF=0.5, **{"*": 0.66}), hard=1.15, tail=0.16, pose=dict(body(22, (0.04, 1, 0.26), (0.05, 0.12, -1.0), R=(0.8, -0.3, -1.45), L=(-0.75, -0.3, -1.45)), RE=(1.35, 0.6, 0.1),
                                                                                    LE=(-1.35, 0.6, 0.1), LF=(-0.1, 0.55, -3.6), face=(0, 14)), lag=dict(LF=-0.2)),
        dict(at=15.0, s=0.62, pose=dict(body(-30, (0.1, 1, -0.3), (0.05, -0.3, -0.5), R=(1.3, 0.2, -0.6), L=OPEN_L), RE=OUT_R, LE=OUT_L, LF=(-0.5, -2.97, -0.45))),
    ], 28, 46),
    # the whole back goes into it: up, over and down
    "BstHit4": (14, [
        dict(at=4.4, s=0.74, pose=dict(body(-92, (0.2, 1, -0.16), (0.14, -0.5, 0.0), R=(1.5, 0.95, 1.5), L=OPEN_L), RE=(1.5, 0.6, 0.0), LE=OUT_L, **FEET), via=dict(R=(2.9, 0.6, 0.0))),
        dict(at=10.6, s=stroke("R", 0.9, 0.76), hard=1.15, tail=0.2, pose=dict(body(86, (-0.5, 1, -0.62), (-0.16, -0.62, -0.9), L=(-1.65, -1.25, 0.35)), R=(-0.3, -0.6, -4.2), RE=(1.35, 0.95, 0.0),
                                                                               LE=(-1.5, 0.6, 0.0), face=(8, 8), **FEET),
             lag=dict(R=-0.2, L=2.6, pos=-1.8, up=0.8), via=dict(R=(1.4, 1.5, -1.2))),
    ], 36, 60),
}

if __name__ == "__main__":
    finish(MOVES)
