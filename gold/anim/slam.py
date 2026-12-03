"""The Boxer's slam: M1 in the air. He arches back with the fist behind his head, falls like that, and punches the floor as
he lands on one knee.

From the owner's clips "Swing4" (Combat System, both fists up and over), "Meteor Crash Start" (the landing on one knee) and
"m1 (downslam)" 94532388665153 (the body folds as it lands). The fall can be short or long, so frames 11 to 32 are one slow
drift: in the game it plays during the fall and the punch goes at the landing (frame 37)."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import SHOULDER_L, SHOULDER_R, bake, save, stance  # noqa: E402

GUARD = stance()
HIT = 37
KEYS = [
    (0, GUARD),
    (4, dict(R=(1.85, 1.6, -0.2), RE=(1.55, 0.3, 0.0))),  # the fist goes up past the ear
    # arched back like a bow: fist behind the head, the other hand aims at the floor, front knee up, back leg trailing
    (11, dict(yaw=-42, up=(0.1, 1, 0.42), pos=(0, 0.05, 0), R=(1.2, 2.45, 1.0), RE=SHOULDER_R, L=(-0.75, 0.2, -2.25), LE=SHOULDER_L,
              RF=(0.6, -2.35, 1.35), LF=(-0.5, -2.0, -1.0), face=(-2, 14), late=dict(R=2, L=1, RF=2))),
    (32, dict(yaw=-54, up=(0.12, 1, 0.6), pos=(0, 0.0, 0.05), R=(1.05, 2.3, 1.35), L=(-0.6, 0.0, -2.3), RF=(0.6, -2.15, 1.6),
              LF=(-0.5, -1.85, -1.15), face=(-2, 20))),
    # the hips fold first and the fist comes over the top
    (34.7, dict(yaw=-8, up=(0.02, 1, -0.2), R=(0.95, 2.35, -1.75), L=(-1.5, 0.7, -1.5), snap=True)),
    # front foot and back knee take the floor, the fist goes into it
    (HIT, dict(yaw=40, up=(-0.1, 1, -0.95), pos=(0, -0.95, -0.25), R=(0.45, -2.45, -2.45), L=(-2.1, 0.5, 0.5), RF=(0.6, -2.5, 1.85),
               LF=(-0.75, -2.85, -1.0), face=(2, 18), snap=True)),
    # the weight goes on down into it, then slowly lets go
    (42, dict(yaw=48, up=(-0.12, 1, -1.05), pos=(0, -1.06, -0.32), R=(0.42, -2.4, -2.45), L=(-1.9, 1.0, 0.9), face=(2, 10), late=dict(L=3))),
    (54, dict(yaw=42, up=(-0.1, 1, -0.9), pos=(0, -0.98, -0.3), R=(0.45, -2.48, -2.4), L=(-1.9, 0.6, 0.6), face=(2, 2))),
    # pushes up off the front foot, the back leg comes under him
    (67, dict(yaw=10, up=(0, 1, -0.4), pos=(0, -0.45, -0.25), R=(1.5, -0.4, -1.7), RE=(1.5, 0.2, -0.25), L=(-1.5, 0.2, -1.4),
              LE=(-1.3, -0.1, -0.4), RF=(0.5, -2.75, 0.95), LF=(-0.5, -2.95, -0.8), late=dict(R=1, L=-1))),
    (80, GUARD),
]
save(sys.argv[1], bake("Slam", KEYS, hit=HIT, smooth=2.6))
