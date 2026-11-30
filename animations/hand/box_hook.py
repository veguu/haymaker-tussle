"""BoxHook: the Boxer's hook, keyed right-handed (mirror_clips.py makes BoxHookLeft, the LEAD hook that is
chain hit 3). A short, tight arc: the elbow out at shoulder height, the body whipping round over planted feet,
the fist coming in from the side and landing ACROSS the target, not through it. Lands on frame 10 (0.15 s,
the chain's light startup, like the jab), so the chain's rhythm does not change.

Taste (vault: Blender Mastery 1; owner's jab review): whole body, peak speed on the contact frame, an alive
hold, a slower way home, feet planted.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
CONTACT = dict(lean=11, bank=9, turn=56, fwd=0.20, side=-0.14,
               fist=(-28, 7, 1.00), left=(0.06, -0.30, 0.45), head=(-4, -38))
PRESS = dict(CONTACT, lean=13, turn=60, fwd=0.23, fist=(-33, 6, 1.00), left=(0.06, -0.34, 0.50), head=(-5, -34))
PULLED = dict(lean=4, bank=6, turn=-56, fwd=-0.22, side=0.14,
              fist=(98, 10, 0.42), left=(0.10, -0.05, -0.40), head=(-2, 42))
POSES = [
    (1, "GUARD", GUARD),
    (7, "ANTICIPATION", dict(lean=4.5, bank=5.5, turn=-50, fwd=-0.19, side=0.12,
                             fist=(88, 10, 0.44), left=(0.09, -0.05, -0.36), head=(-2, 38))),
    (8, "PULLED", PULLED),
    (10, "CONTACT", CONTACT),
    (14, "PRESS", PRESS),
    (19, "HOLD END", CONTACT),
    (34, "GUARD", GUARD),
]
# The arc: a third of the way round, the fist well OUTSIDE the straight line (to its right and ahead).
DRIVES = [dict(frame=9, a=8, b=10, share=0.36, bulge=(0.55, 0.0, -0.35), name="ARC")]

punch_clip.make("BoxHook", POSES, windup_end=8, strike=10, hold_end=19, drives=DRIVES, sheet="box_hook",
                expect_fail=("fist drift", "lowest corner", "half visible"))
