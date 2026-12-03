"""A dash punch. The owner's "Dash" and "DashM1" clips (98797418926363, 115849418704295) share one idea: the body lies
forward with the back leg trailing, then that knee drives through and plants as the fist goes out. The hit is frame 24."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import SHOULDER_L, SHOULDER_R, bake, save, stance  # noqa: E402

GUARD = stance()
HIT = 24
KEYS = [
    (0, GUARD),
    (5, dict(R=(1.9, 0.9, -0.5), RE=(1.75, 0.1, 0.0))),  # the fist goes back round the outside of the body
    # lies forward into the dash: hips go first, the fist is left behind, the back leg trails
    (9, dict(yaw=-40, up=(0.12, 1, -0.95), pos=(0, -0.32, -0.15), R=(1.95, 0.5, 1.2), L=(-0.35, 0.1, -2.2), RE=SHOULDER_R,
             LE=SHOULDER_L, RF=(0.55, -1.9, 2.5), LF=(-0.45, -2.9, 0.1), face=(0, -14), late=dict(R=3, L=1, RF=2, face=2))),
    # still winding while he flies
    (18, dict(yaw=-54, up=(0.2, 1, -0.9), pos=(0, -0.4, -0.1), R=(1.95, 0.75, 1.6), L=(-0.2, 0.3, -2.3),
              RF=(0.55, -1.75, 2.6), late=dict(R=2, L=1))),
    # the leg whips through late: it starts the whole turn. The arm swings level round the side, never hanging
    (21.7, dict(RF=(0.5, -2.15, 0.4), R=(2.75, 0.85, -0.9), snap=True)),
    # the knee plants and the body turns over it; the fist arrives last
    (HIT, dict(yaw=70, up=(-0.4, 1, -0.8), pos=(0, -0.42, -0.35), R=(0.25, 0.45, -4.1), L=(-1.7, 0.15, 0.9), RE=SHOULDER_R,
               LE=SHOULDER_L, RF=(0.35, -3, -1.2), LF=(-0.25, -2.6, 2.0), face=(6, 0), late=dict(yaw=-0.5, RF=-1.5, L=0.5))),
    # rides it out: everything keeps drifting on, each part running out of speed at its own time
    (38, dict(yaw=80, up=(-0.42, 1, -0.72), pos=(0, -0.48, -0.45), R=(-0.05, 0.2, -3.95), L=(-1.6, 0.35, 1.1), RE=SHOULDER_R,
              LE=SHOULDER_L, LF=(-0.3, -2.85, 1.8), RF=(0.35, -3, -1.2), face=(8, 4), late=dict(L=3, LF=2))),
    # comes up over the front foot and switches feet: the back one lands in front, then the front one goes back.
    # The weight stays over that front foot until it moves, and the left hand comes home round the outside of the body.
    (47, dict(yaw=46, up=(-0.18, 1, -0.5), pos=(0.1, -0.24, -0.95), L=(-2.5, 0.35, 0.3), RE=(1.6, 0.45, -0.1), LE=(-1.5, 0.6, 0),
              LF=(-0.62, -2.6, 0.5))),
    (55, dict(yaw=8, up=(0, 1, -0.32), pos=(0.02, -0.16, -0.85), R=(1.0, 0.75, -2.35), RE=(1.6, 0, -0.35), L=(-1.9, 0.65, -1.9), LE=(-1.6, 0.4, -0.2),
              LF=(-0.35, -2.88, -0.7), RF=(0.5, -2.95, -1.1), face=(0, 8), late=dict(R=-1, L=2, LE=2))),
    (61, dict(pos=(0, -0.1, -0.5), RE=(1.4, -0.5, -0.5), RF=(0.55, -2.62, -0.1))),
    (67, dict(yaw=-14, up=(0, 1, -0.18), pos=(0, 0.0, -0.1), RF=GUARD["RF"], LF=GUARD["LF"], RE=GUARD["RE"], R=GUARD["R"],
              LE=GUARD["LE"], L=GUARD["L"], late=dict(RE=-2, LE=3, L=2))),
    (78, GUARD),
]
save(sys.argv[1], bake("Dash punch", KEYS, hit=HIT, smooth=2.6))
