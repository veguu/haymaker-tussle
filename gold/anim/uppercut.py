"""The Boxer's uppercut, timed for the game (the hit lands 0.18 s after the button: frame 11).

From the owner's clips "m1 (uppercut)" 133460444099385 and its quicker twin 133421301201396: the body drops over the right
knee with the fist low, the hips turn and push up, and the fist rises up the middle until he leans back under it. Theirs tips
the legs over in one block; here the feet stay down, the back heel lifts as he pushes."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import SHOULDER_R, bake, save, stance  # noqa: E402

GUARD = stance()
HIT = 11
TUCKED = (-1.45, -0.35, -0.6)  # the left elbow stays low, so that hand stays at the chin
KEYS = [
    (0, GUARD),
    (2.5, dict(R=(1.75, 0.0, -1.35), RE=(1.35, 0.35, -0.2))),  # the hand dips down the front, not round the back
    # drops over the right knee with the fist by the hip
    (5.5, dict(yaw=-56, up=(0.62, 1, -0.72), pos=(0.3, -0.78, -0.1), R=(2.0, -1.5, 0.75), L=(-0.35, 0.45, -1.95), RE=SHOULDER_R, LE=TUCKED,
               RF=(0.72, -2.95, 0.95), LF=(-0.6, -2.9, -1.0), face=(-4, 6), late=dict(R=0.5))),
    # the legs push and the hips lead; the fist is still low, coming under
    (8.5, dict(yaw=-4, R=(1.4, -1.15, -1.25), snap=True)),
    # up the middle, under the chin
    (HIT, dict(yaw=48, up=(-0.04, 1, -0.06), pos=(0.05, 0.0, -0.55), R=(0.35, 1.95, -2.35), RE=(1.25, 0.2, -0.35), L=(-1.2, 1.15, -1.25),
               RF=(0.55, -2.8, 0.3), face=(2, -4), snap=True)),
    # everything carries on up: onto the toes, the back foot drawn in under him, leaning back under the fist
    (17, dict(yaw=66, up=(0.1, 1, 0.42), pos=(0, 0.2, -0.6), R=(-0.1, 3.15, -1.2), RE=SHOULDER_R, L=(-1.4, 1.3, -0.95),
              RF=(0.55, -2.7, -0.05), LF=(-0.55, -2.8, -0.95), face=(4, -18), late=dict(R=1, L=2, face=2, RF=1))),
    (30, dict(yaw=58, up=(0.06, 1, 0.24), pos=(0, 0.1, -0.5), R=(0.0, 2.75, -1.5), LF=(-0.5, -2.88, -0.9), L=(-1.35, 1.25, -1.05), face=(3, -6))),
    # the weight comes down, the fist folds back to the chin, the back foot goes home
    (42, dict(yaw=14, up=(0, 1, -0.08), pos=(0, 0.0, -0.2), R=(0.95, 1.35, -1.9), RE=(1.2, -0.1, -0.3), LE=TUCKED, RF=(0.5, -2.72, 0.2),
              late=dict(R=1, RF=1))),
    (54, GUARD),
]
save(sys.argv[1], bake("Uppercut", KEYS, hit=HIT, smooth=2.2))
