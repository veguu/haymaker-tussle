"""BoxCharged: the Boxer's charged punch, an overhand haymaker. Keyed right-handed. The wind-up is the HOLD the
player charges in: the body coiled far round and back, the fist up behind the ear; the release throws the whole
body forward and down over planted feet, the fist coming over the top. The heaviest clip of the kit (owner's
picks for heavy blows, 2026-11-25: hold 12, recover 22+, anime exaggerated; "wind back further and punch more
forward", 2026-11-26).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
COILED = dict(lean=-5, bank=8, turn=-82, fwd=-0.50, side=0.16,
              fist=(40, 38, 0.10), left=(0.14, -0.10, -0.60), head=(-3, 60))
CONTACT = dict(lean=24, bank=10, turn=64, fwd=0.52, side=-0.16,
               fist=(15, -9, 1.42), left=(0.05, -0.62, 0.85), head=(-8, -44))
PRESS = dict(CONTACT, lean=25.5, turn=66.5, fwd=0.54, fist=(15, -10, 1.43), left=(0.05, -0.68, 0.92), head=(-10, -47))
POSES = [
    (1, "GUARD", GUARD),
    (12, "ANTICIPATION", dict(lean=-3, bank=7, turn=-74, fwd=-0.44, side=0.14,
                              fist=(40, 34, 0.14), left=(0.13, -0.10, -0.54), head=(-3, 54))),
    (14, "COILED", COILED),
    (16, "CONTACT", CONTACT),
    (20, "PRESS", PRESS),
    (25, "HOLD END", CONTACT),
    (49, "GUARD", GUARD),
]
# Over the top: the fist ABOVE the straight line on the way in.
DRIVES = [dict(frame=15, a=14, b=16, share=0.32, bulge=(0.0, 0.45, 0.0), name="OVER")]

punch_clip.make("BoxCharged", POSES, windup_end=14, strike=16, hold_end=25, drives=DRIVES, sheet="box_charged",
                expect_fail=("fist drift", "lowest corner"))
