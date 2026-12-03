"""The Boxer's gut punch (T): runs in low with the fist at his hip, steps under the guard and digs it into the belly, then up.

From the owner's clip "6" 107428963708793 (the deep step, back leg long, fist at belly height) and "1" 130671630539128 (the
low punch that goes on rising). In the game the run takes up to half a second (frames 9 to 39) and ends when he reaches
someone, so the run is in the clip, strides and all, and the punch goes from frame 39 whenever he arrives."""

import sys

sys.path.insert(0, "gold/anim")
from pose_lab import SHOULDER_R, bake, save, stance  # noqa: E402

GUARD = stance()
HIT = 43
TUCKED = (-1.45, -0.35, -0.6)  # the left elbow stays low, so that hand stays at the chin
BODY = [
    (0, GUARD),
    # drops low, the fist goes down past the front to the hip
    (4, dict(R=(1.95, -0.1, -0.9), RE=(1.5, 0.3, -0.1))),
    (9, dict(yaw=-34, up=(0.12, 1, -0.62), pos=(0.05, -0.42, -0.1), R=(1.9, -0.95, 0.85), RE=SHOULDER_R, L=(-0.6, 0.75, -1.85), LE=TUCKED,
             face=(-2, 8), late=dict(R=1))),
    (39, dict(yaw=-46, up=(0.16, 1, -0.7), pos=(0.05, -0.5, -0.15), R=(1.85, -0.95, 1.15), L=(-0.5, 0.65, -1.9), face=(-2, 10))),
    # the hips turn first, the fist is still by the hip
    (41.3, dict(yaw=2, R=(1.35, -0.85, -0.9), snap=True)),
    # sunk under the guard, fist in the belly
    (HIT, dict(yaw=50, up=(-0.08, 1, -0.5), pos=(0, -0.85, -0.7), R=(0.3, -0.4, -3.4), L=(-1.2, 0.35, -1.45), face=(3, 4), snap=True)),
    # it goes on digging, in and up, as the back leg pushes
    (49, dict(yaw=66, up=(-0.05, 1, -0.28), pos=(0, -0.5, -0.95), R=(0.15, 0.85, -3.4), L=(-1.5, 0.75, -1.15), face=(4, -4), late=dict(R=1, L=2))),
    (60, dict(yaw=60, up=(-0.04, 1, -0.3), pos=(0, -0.48, -0.85), R=(0.2, 0.7, -3.1), L=(-1.4, 0.75, -1.25), face=(3, 0))),
    # the front foot steps back under him and the hands come home
    (72, dict(yaw=12, up=(0, 1, -0.15), pos=(0, -0.12, -0.3), R=(1.0, 0.85, -2.0), RE=(1.3, -0.2, -0.35), late=dict(R=1))),
    (82, GUARD),
]
BACK, SWING, FRONT, UNDER = (-2.45, 1.9), (-1.6, 0.3), (-2.75, -1.75), (-2.95, 0.1)  # a foot's height and how far back
STRIDE = [BACK, SWING, FRONT, UNDER]
FEET = [(9 + 3.5 * i, {"RF": (0.5, *STRIDE[i % 4]), "LF": (-0.5, *STRIDE[(i + 2) % 4])}) for i in range(9)]
FEET += [
    (HIT, dict(RF=(0.65, -2.8, 1.75), LF=(-0.6, -2.92, -1.85))),
    (49, dict(RF=(0.6, -2.7, 1.3), LF=(-0.6, -2.92, -1.85))),
    (60, dict(RF=(0.58, -2.72, 1.2), LF=(-0.6, -2.92, -1.85))),
    (69, dict(RF=(0.5, -2.85, 0.75), LF=(-0.45, -2.55, -1.1))),
]
# the body isn't carried along stiff: it rises on every push-off, and the shoulders and left hand work against the legs
RUN = [
    (9 + 3.5 * i, dict(pos=(0.05, -0.47 + (0.2 if i % 2 else -0.16), -0.12), yaw=-40 + (9 if i % 4 == 0 else -9 if i % 4 == 2 else 0),
                       L=(-0.55, 0.7 + (0.12 if i % 2 else -0.1), -1.85 + (0.4 if i % 4 == 0 else -0.4 if i % 4 == 2 else 0))))
    for i in range(1, 8)
]
keys = {}
for frame, pose in [*BODY, *RUN, *FEET]:
    keys[frame] = {**keys.get(frame, {}), **pose}
save(sys.argv[1], bake("Gut punch", sorted(keys.items()), hit=HIT, smooth=1.7))
