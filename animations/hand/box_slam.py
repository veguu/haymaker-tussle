"""BoxSlam: the Boxer's slam, a falling hammer fist. Keyed right-handed on the Guard stance; the game plays it
in the air WITHOUT its leg tracks (the Run variant), so only the body and arms matter. The fist is hauled up
and back overhead as the body arches, then the whole body folds and the fist comes down in front.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
RAISED = dict(lean=-12, bank=4, turn=-30, fwd=-0.25, side=0.08,
              fist=(14, 80, 1.05), left=(0.10, 0.20, -0.30), head=(-10, 24))
CONTACT = dict(lean=30, bank=6, turn=38, fwd=0.40, side=-0.10,
               fist=(4, -50, 1.36), left=(0.05, -0.50, 0.60), head=(8, -26))
PRESS = dict(CONTACT, lean=33, turn=41, fwd=0.44, fist=(4, -54, 1.40), left=(0.05, -0.55, 0.66), head=(9, -28))
POSES = [
    (1, "GUARD", GUARD),
    (10, "ANTICIPATION", dict(lean=-10, bank=4, turn=-26, fwd=-0.22, side=0.07,
                              fist=(14, 74, 1.00), left=(0.09, 0.18, -0.26), head=(-9, 21))),
    (12, "RAISED", RAISED),
    (14, "CONTACT", CONTACT),
    (18, "PRESS", PRESS),
    (22, "HOLD END", CONTACT),
    (42, "GUARD", GUARD),
]
# The hammer's arc: the fist swings out AHEAD of the straight line on the way down.
DRIVES = [dict(frame=13, a=12, b=14, share=0.36, bulge=(0.0, 0.2, -0.75), name="ARC")]

punch_clip.make("BoxSlam", POSES, windup_end=12, strike=14, hold_end=22, drives=DRIVES, sheet="box_slam",
                expect_fail=("fist drift", "lowest corner", "half visible"))
