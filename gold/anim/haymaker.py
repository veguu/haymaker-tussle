"""The Haymaker: an overhand finisher. Its engine (hang coiled on one leg, then the body turns in 3 frames onto a stamped
front foot) is from the owner's toolbox clip 126449724528198; the path, the deepening coil and the stumble are new."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import bake, save  # noqa: E402

GUARD = dict(yaw=-20, up=(0, 1, -0.08), pos=(0, -0.1, 0), R=(0.95, 1.25, -1.1), L=(-0.75, 1.1, -1.75),
             RF=(0.75, -3, 0.75), LF=(-0.6, -3, -0.6), face=(-4, 6))

# The game's lunge carries the body: studs forward by frame. Planted feet only stand still with it.
TRAVEL = [(34, 0), (40, 1.6), (64, 1.6), (84, 2.9), (106, 2.9)]

KEYS = [
    (0, GUARD),
    (5, dict(LF=(-0.55, -2.8, -0.2), yaw=-28)),  # a small gathering step back, off the floor
    # sits back and coils: fist goes up behind the ear, front hand measures the distance, knee comes up
    (11, dict(yaw=-42, up=(0.2, 1, 0.25), pos=(0.1, -0.1, 0.35), R=(2.1, 1.6, 1.4), L=(-0.1, 0.7, -2.4),
              RF=(0.5, -2.2, 0.2), LF=(-0.45, -3, 0.2), face=(-2, 8))),
    # the hang: keeps winding, never still
    (30, dict(yaw=-58, up=(0.32, 1, 0.42), pos=(0.15, -0.22, 0.5), R=(2.0, 1.95, 2.0), L=(0.2, 0.9, -2.2),
              RF=(0.5, -1.7, -0.5), face=(0, 12))),
    (34, dict(yaw=-60, up=(0.3, 1, 0.34), pos=(0.15, -0.36, 0.5), R=(2.0, 1.8, 2.1), LF=(-0.45, -3, 0.2))),  # sinks first
    # stamp, and the body throws the arm over the top
    (37, dict(yaw=-34, up=(0.05, 1, -0.15), pos=(0.1, -0.26, 0.1), R=(2.0, 2.4, 0.7), L=(-0.8, 0.4, -1.8),
              RF=(0.35, -3, -1.1), LF=(-0.35, -3, 1.0), snap=True)),
    (39, dict(yaw=34, up=(-0.25, 1, -0.5), pos=(0, -0.34, -0.2), R=(1.2, 1.9, -2.5), L=(-1.8, 0.1, -0.2),
              LF=(-0.2, -3, 1.53), snap=True)),
    # one line from the back foot through the shoulder to the fist
    (40, dict(yaw=68, up=(-0.5, 1, -0.62), pos=(0, -0.4, -0.35), R=(0.3, 0.45, -3.9), L=(-1.7, 0.0, 0.9),
              LF=(-0.1, -3, 1.8), face=(6, 0))),
    (45, dict(yaw=80, up=(-0.6, 1, -0.75), pos=(0, -0.45, -0.45), R=(0.05, 0.15, -4.1), L=(-1.5, 0.35, 1.5))),
    # nothing left to hold him up: the arm carries on down and the body follows it, back heel leaving the floor
    (58, dict(yaw=92, up=(-0.7, 1, -1.0), pos=(0, -0.62, -0.7), R=(-0.9, -1.2, -3.2), L=(-1.1, 1.1, 1.7),
              LF=(-0.1, -2.8, 1.7), face=(12, 14))),
    (64, dict(yaw=90, up=(-0.68, 1, -0.95), pos=(0.03, -0.6, -0.75), R=(-0.8, -1.35, -3.0), RF=(0.35, -3, -1.1),
              LF=(-0.2, -2.6, 1.5))),
    # catches himself: the back foot swings through, hands come up, a small sway to settle
    (74, dict(yaw=40, up=(-0.2, 1, -0.5), pos=(0.1, -0.36, -0.35), R=(0.6, -0.3, -2.2), L=(-1.5, 0.9, 0.0),
              LF=(-0.5, -2.6, 0.2), RF=(0.45, -3, -0.45))),
    (84, dict(yaw=-10, up=(0.1, 1, -0.16), pos=(0.08, -0.26, 0.05), R=(1.0, 0.8, -1.2), L=(-0.9, 0.9, -1.6),
              LF=(-0.6, -3, -0.6), RF=(0.6, -3, 0.2), face=(0, 8))),
    (90, dict(RF=(0.7, -2.85, 0.5))),
    (95, dict(yaw=-24, up=(-0.04, 1, -0.05), pos=(-0.02, -0.14, 0), R=(0.95, 1.3, -1.0), L=(-0.75, 1.15, -1.8),
              RF=(0.75, -3, 0.75), face=(-4, 6))),
    (106, GUARD),
]

save(sys.argv[1], bake("Haymaker", KEYS))
