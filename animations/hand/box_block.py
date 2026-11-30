"""BlockHold: the block (F held), a looping high guard. Both forearms brought together in front of the face, the
chin tucked, the body hunched and squared behind them, breathing a little so the hold is alive. The game plays
it without its leg tracks, so a blocking fighter can still step.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

TIGHT = dict(lean=13, bank=0, turn=-5, fwd=-0.06, side=0, fist=("guard", (-0.34, 0.22, -0.30)),
             left=(0.34, 0.22, -0.30), head=(9, 3))
BREATH = dict(TIGHT, lean=14.5, fwd=-0.08, fist=("guard", (-0.34, 0.26, -0.32)), left=(0.34, 0.26, -0.32),
              head=(10, 3))
POSES = [(1, "TIGHT", TIGHT), (25, "BREATH", BREATH), (49, "TIGHT", TIGHT)]

punch_clip.make("BlockHold", POSES, windup_end=None, strike=None, hold_end=None, sheet="box_block", loop=True,
                priority="Action")
