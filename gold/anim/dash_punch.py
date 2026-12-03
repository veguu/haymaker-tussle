"""A dash punch. The owner's "Dash" and "DashM1" clips (98797418926363, 115849418704295) share one idea: the body lies
forward with the back leg trailing, then that knee drives through and plants as the fist goes out. The hit is frame 24."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import bake, save  # noqa: E402

GUARD = dict(yaw=-20, up=(0, 1, -0.08), pos=(0, -0.1, 0), R=(0.95, 1.25, -1.1), L=(-0.75, 1.1, -1.75),
             RF=(0.75, -3, 0.75), LF=(-0.6, -3, -0.6), face=(-4, 6))
HIT = 24
KEYS = [
    (0, GUARD),
    # lies forward into the dash: hips go first, the fist is left behind, the back leg trails
    (9, dict(yaw=-40, up=(0.12, 1, -0.95), pos=(0, -0.32, -0.15), R=(1.95, 0.5, 1.2), L=(-0.35, 0.1, -2.2),
             RF=(0.55, -1.9, 2.5), LF=(-0.45, -2.9, 0.1), face=(0, -14), late=dict(R=3, L=1, RF=2, face=2))),
    # still winding while he flies
    (18, dict(yaw=-54, up=(0.2, 1, -0.9), pos=(0, -0.4, -0.1), R=(1.95, 0.75, 1.6), L=(-0.2, 0.3, -2.3),
              RF=(0.55, -1.75, 2.6), late=dict(R=2, L=1))),
    # the leg whips through late: it starts the whole turn. The arm swings level round the side, never hanging
    (21.7, dict(RF=(0.5, -2.15, 0.4), R=(2.75, 0.85, -0.9), snap=True)),
    # the trailing knee drives through, plants, and the body turns over it; the fist arrives last
    (HIT, dict(yaw=70, up=(-0.4, 1, -0.8), pos=(0, -0.42, -0.35), R=(0.25, 0.45, -4.1), L=(-1.7, 0.15, 0.9),
               RF=(0.35, -3, -1.2), LF=(-0.25, -2.6, 2.0), face=(6, 0), late=dict(yaw=-0.5, RF=-1.5, L=0.5))),
    # rides it out: everything keeps drifting on, each part running out of speed at its own time
    (40, dict(yaw=84, up=(-0.45, 1, -0.7), pos=(0, -0.5, -0.3), R=(-0.1, 0.1, -3.9), L=(-1.5, 0.5, 1.3),
              LF=(-0.3, -2.85, 1.9), RF=(0.35, -3, -1.2), face=(8, 4), late=dict(R=3, L=5, LF=2))),
    # steps back into guard one foot at a time, the hands coming home behind the body
    (52, dict(yaw=40, LF=(-0.5, -2.65, 0.6), late=dict(LF=2))),
    (60, dict(LF=(-0.6, -3, -0.6), RF=(0.45, -3, -0.9))),
    (66, dict(RF=(0.65, -2.8, 0.1))),
    (74, GUARD),
]
save(sys.argv[1], bake("Dash punch", KEYS, hit=HIT, smooth=2.6))
