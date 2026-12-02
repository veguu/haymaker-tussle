# SUPERSEDED 2026-12-01 by axe_v2.py (the v2 Greataxe stance, string and chop). Its .blend outputs were moved to
# superseded_v2/. Running it again would recreate clips with the same names and stop the exporter.
"""AxeGuard: the Greataxe's looping guard stance (animations/hand/axe_stance.py says what it is). The game plays it
in place of the boxing Guard for a fighter wearing the Greataxe kit. The weight of the head makes the haft sway a
little as the fighter breathes.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/axe_guard.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from axe_stance import AXE_GUARD, GRIP  # noqa: E402

BREATH = dict(AXE_GUARD, lean=7.4, fist=(40, -32, 1.0), blade=(38, 57), left=("aim", -30, -40, 1.0))
POSES = [(1, "STANCE", AXE_GUARD), (43, "BREATH", BREATH), (85, "STANCE", AXE_GUARD)]

punch_clip.make("AxeGuard", POSES, windup_end=None, strike=None, hold_end=None, sheet="axe_guard", loop=True,
                priority="Idle", weapon="greataxe_axe", grip=GRIP)
