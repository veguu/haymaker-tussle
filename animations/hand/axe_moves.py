"""SUPERSEDED 2026-12-02 by axe_v2.py (AxeBlock, two-handed, the axe keyed). The Greataxe's v1 block. Its other moves are in axe_cuts.py: the chain, the overhead chop (R and the slam), and the
charged swing and the rising scoop, which are the chain's fourth swing (it waits at its wound-up pose while M1 is
held, and it is the one swing that rises from beside the thigh).

The owner's animation brief (2026-11-30, GREATAXE): "F braces the shaft diagonally across the torso. A block rocks
the weapon and shoulders together."

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/axe_moves.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from axe_stance import GRIP  # noqa: E402

# The haft across the torso, low hand to the left hip and the head up past the right shoulder, well clear of the
# fighter's own head; the left hand braces it from below.
BLOCK = dict(lean=10, bank=0, turn=-10, fwd=-0.06, side=0, fist=(34, -44, 0.95), blade=(60, 44),
             left=("aim", -16, -46, 0.95), head=(8, 6))
punch_clip.make("AxeBlock",
                [(1, "BLOCK", BLOCK),
                 (25, "BREATH", dict(BLOCK, lean=11.6, fwd=-0.08, fist=(34, -46, 0.95), blade=(60, 42))),
                 (49, "BLOCK", BLOCK)],
                windup_end=None, strike=None, hold_end=None, sheet="axeblock", loop=True, priority="Action",
                weapon="greataxe_axe", grip=GRIP)
