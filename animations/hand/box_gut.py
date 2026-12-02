"""BoxGut: the Boxer's T special, a gut punch. Keyed right-handed: a low coil, then a short digging straight
driven DOWN-forward into the body, the whole torso folding over it. Compact wind-up (the game stretches it to
the special's startup), a long pressed hold: the hit is meant to read as sinking in.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
COILED = dict(lean=14, bank=9, turn=-58, fwd=-0.30, side=0.16,
              fist=(30, -35, 0.30), left=(0.10, 0.00, -0.40), head=(2, 44))
CONTACT = dict(lean=27, bank=8, turn=50, fwd=0.44, side=-0.20,
               fist=(23, -24, 1.36), left=(0.05, -0.30, 0.50), head=(-12, -36))
PRESS = dict(CONTACT, lean=28.5, turn=52, fwd=0.46, fist=(23, -26, 1.40), left=(0.05, -0.34, 0.56), head=(-14, -39))
POSES = [
    (1, "GUARD", GUARD),
    (8, "ANTICIPATION", dict(lean=13, bank=8, turn=-52, fwd=-0.26, side=0.14,
                             fist=(30, -32, 0.32), left=(0.09, 0.00, -0.36), head=(2, 40))),
    (9, "COILED", COILED),
    (11, "CONTACT", CONTACT),
    (15, "PRESS", PRESS),
    (19, "HOLD END", CONTACT),
    (41, "GUARD", GUARD),
]
DRIVES = [dict(frame=10, a=9, b=11, share=0.30, name="DRIVE")]

punch_clip.make("BoxGut", POSES, windup_end=9, strike=11, hold_end=19, drives=DRIVES, sheet="box_gut",
                expect_fail=("lowest corner",))
