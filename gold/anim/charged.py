"""The Boxer's charged punch: the same overhand haymaker, with weight in it.

python gold/anim/charged.py <out.json>

M1 held, he waits coiled (frame 12, where the game holds the clip: the shoulder turned away, the fist behind his ear). Let go, the
hips turn first and the fist comes OVER the top and down into the chest (frame 21). The old one turned 157 degrees in two frames."""

import sys

sys.path[:0] = ["gold/anim", "study/masterclass/tools"]
import m1  # noqa: E402
from m1 import CHIN_L, ELBOW_L, body  # noqa: E402

m1.MOVES = {
    "BoxCharged": (21, [
        dict(at=5.6, s=0.85, pose=dict(body(-84, (0.06, 1, 0.06), (0.14, -0.16, 0.22), R=(0.95, 1.3, 0.55), L=CHIN_L), RE=(1.75, 1.1, -0.1), LE=ELBOW_L,
                                      LF=(-0.6, -2.97, -0.6), RF=(0.6, -2.97, 0.7))),
        dict(at=17.0, s=dict(R=0.72, RE=0.72, **{"*": 0.92}), hard=1.2, tail=0.17, pose=dict(body(84, (-0.5, 1, -0.56), (-0.14, -0.5, -0.8), L=(-1.15, 0.2, -1.0)), R=(-0.05, -0.75, -4.45), RE=(1.35, 1.0, 0.0),
                                                              LE=ELBOW_L, LF=(-0.6, -2.97, -0.6), RF=(0.6, -2.97, -0.9), face=(8, 6)),
             lag=dict(R=0.0, L=2.6, pos=-1.8, up=0.8), via=dict(R=(1.35, 1.5, -1.3))),
    ], 48, 74),
}

if __name__ == "__main__":
    m1.save(sys.argv[1], *m1.make())
