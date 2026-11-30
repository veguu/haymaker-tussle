"""SamGuard: the Samurai's looping guard stance (animations/hand/sam_stance.py says why it exists). The game plays
it in place of the boxing Guard for a fighter wearing the Samurai kit, breathing a little so the hold is alive.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_guard.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from sam_stance import GRIP, SAM_GUARD  # noqa: E402

BREATH = dict(SAM_GUARD, lean=8.2, fist=(-10, -43.5, 1.0), blade=(-16, 46.5), left=(0.10, -0.33, 0.05))
POSES = [(1, "STANCE", SAM_GUARD), (37, "BREATH", BREATH), (73, "STANCE", SAM_GUARD)]

punch_clip.make("SamGuard", POSES, windup_end=None, strike=None, hold_end=None, sheet="sam_guard", loop=True,
                priority="Idle", weapon="samurai_katana", grip=GRIP)
