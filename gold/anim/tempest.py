"""The Tempest's basic string. Taekwondo: the legs do the work.

python gold/anim/tempest.py <out.json>

Lead round kick, rear round kick, a straight to close the gap, the head kick. Side-on, hands low; each kick is knee first, then the
shin, and folds back before it comes down. The fastest string in the game: a press every 16 frames."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin  # noqa: E402

m1, body, stroke, finish = begin("tempest", gap=16)
HIGH_R, HIGH_L = (0.75, 0.75, -1.4), (-0.75, 0.75, -1.4)
LOOSE_R, LOOSE_L = (1.05, -0.1, -1.35), (-1.05, -0.1, -1.35)  # an arm let drop in front as the hips turn
DOWN_R, DOWN_L = (1.35, -0.4, -0.3), (-1.35, -0.4, -0.3)
TOP_R, TOP_L = (1.45, 0.35, 0.0), (-1.45, 0.35, 0.0)
FEET = dict(LF=(-0.5, -2.97, -0.7), RF=(0.5, -2.97, 0.7))

MOVES = {
    # the lead leg, straight off the floor
    "TmpHit1": (9, [
        dict(at=2.2, s=0.46, pose=dict(body(-36, (-0.04, 1, 0.1), (0.05, 0.0, -0.1), R=HIGH_R, L=LOOSE_L), RE=DOWN_R, LE=TOP_L, LF=(-0.9, -1.5, -1.0), face=(0, 0)),
             lag=dict(LF=0.0), air=dict(LF=(0, 16))),
        dict(at=6.2, s=dict(LF=0.46, **{"*": 0.7}), hard=1.1, tail=0.16, pose=dict(body(-122, (0.06, 1, 0.42), (0.1, 0.05, -0.35), R=HIGH_R, L=LOOSE_L), LF=(0.75, 0.75, -3.85), face=(-2, 0)),
             lag=dict(LF=-0.2)),
        dict(at=14.4, s=0.58, pose=dict(body(-58, (0.0, 1, 0.0), (0.0, 0.0, -0.4), R=HIGH_R, L=HIGH_L), LE=DOWN_L, LF=(-0.4, -2.97, -0.4))),
    ], 24, 40),
    # the hips swing all the way over for the rear one
    "TmpHit2": (9, [
        dict(at=2.4, s=0.46, pose=dict(body(-8, (0.04, 1, 0.1), (-0.05, 0.0, -0.3), R=LOOSE_R, L=HIGH_L), RE=TOP_R, LE=DOWN_L, RF=(1.0, -1.4, -0.7), face=(0, 0)),
             lag=dict(RF=0.0), air=dict(RF=(0, 16))),
        dict(at=6.2, s=dict(RF=0.46, **{"*": 0.66}), hard=1.2, tail=0.16, pose=dict(body(102, (-0.08, 1, 0.45), (-0.1, 0.06, -0.4), R=LOOSE_R, L=HIGH_L), RF=(-0.8, 0.85, -3.85), face=(2, 0)),
             lag=dict(RF=-0.2)),
        dict(at=14.4, s=0.58, pose=dict(body(46, (0.0, 1, -0.02), (0.0, 0.0, -0.4), R=HIGH_R, L=HIGH_L), RE=DOWN_R, RF=(0.4, -2.97, -0.4))),
    ], 24, 41),
    # both feet down again: the lead hand, to close
    "TmpHit3": (9, [
        dict(at=5.6, s=stroke("L", 0.7), hard=1.15, tail=0.18, pose=dict(body(-80, (0.06, 1, -0.22), (0.05, -0.04, -0.6), R=HIGH_R), L=(0.25, 0.5, -4.0), LE=m1.PUNCH_L, RE=DOWN_R,
                                                                         face=(-3, 0), **FEET),
             lag=dict(L=-0.4, R=1.8, pos=-1.4, up=0.4), via=dict(L=(-1.6, 0.3, -1.1))),
    ], 24, 41),
    # leans right away from it, and the rear leg goes over the top, to the head
    "TmpHit4": (14, [
        dict(at=4.4, s=0.72, pose=dict(body(4, (0.02, 1, 0.16), (-0.05, 0.04, -0.25), R=LOOSE_R, L=HIGH_L), RE=TOP_R, LE=DOWN_L, RF=(0.8, -0.8, -1.2), LF=(-0.35, -2.97, -0.4), face=(0, 0)),
             lag=dict(RF=0.2), air=dict(RF=(1, 30))),
        dict(at=10.6, s=dict(RF=0.6, **{"*": 0.82}), hard=1.15, tail=0.17, pose=dict(body(112, (-0.12, 1, 0.85), (-0.12, 0.1, -0.15), R=LOOSE_R, L=HIGH_L), RF=(-0.7, 1.7, -3.6), face=(2, 4)),
             lag=dict(RF=-0.3, L=1.6)),
    ], 34, 58),
}

if __name__ == "__main__":
    finish(MOVES)
