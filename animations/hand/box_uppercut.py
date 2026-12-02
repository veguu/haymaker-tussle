"""BoxUppercut: the Boxer's uppercut (Shift-less combo move and the T follow-ups). Keyed right-handed: a dip to
the punching side with the fist dropped by the hip, then the whole body rising and turning as the fist scoops
forward and UP under the chin, the head thrown back with it. Timing after the boxing reference T11 (vault VFX
Reference Library: a short dip, 2-frame strike, long hold); the game stretches the lead-in to its own windup.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
DIPPED = dict(lean=24, bank=12, turn=-48, fwd=-0.34, side=0.34,
              fist=(24, -62, 0.80), left=(0.08, 0.05, -0.30), head=(6, 30))
CONTACT = dict(lean=-8, bank=-3, turn=26, fwd=0.10, side=-0.04,
               fist=(-4, 72, 1.12), left=(0.05, -0.35, 0.40), head=(-14, -22))
PRESS = dict(CONTACT, lean=-11, turn=30, fwd=0.13, fist=(-4, 77, 1.14), left=(0.05, -0.40, 0.46), head=(-16, -24))
POSES = [
    (1, "GUARD", GUARD),
    (8, "ANTICIPATION", dict(lean=21, bank=11, turn=-42, fwd=-0.30, side=0.30,
                             fist=(24, -55, 0.74), left=(0.07, 0.05, -0.26), head=(5, 26))),
    (10, "DIPPED", DIPPED),
    (12, "CONTACT", CONTACT),
    (16, "PRESS", PRESS),
    (17, "HOLD END", CONTACT),
    (31, "GUARD", GUARD),
]
# The scoop: a third of the way, the fist AHEAD of the straight line (forward first, then up).
DRIVES = [dict(frame=11, a=10, b=12, share=0.34, bulge=(0.0, -0.35, -0.55), name="SCOOP")]

punch_clip.make("BoxUppercut", POSES, windup_end=10, strike=12, hold_end=17, drives=DRIVES, sheet="box_uppercut",
                expect_fail=("fist drift", "lowest corner"))
