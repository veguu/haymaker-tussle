"""SUPERSEDED 2026-12-02 by bow_v2.py (the Archer remade in kit_clip.py's bow mode; design/kits/archer_blueprint_v2.md). BowGuard: the Archer's looping guard stance (animations/hand/bow_stance.py says what it is). The game plays it in
place of the boxing Guard for a fighter wearing the Archer kit, breathing a little so the hold is alive.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_guard.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from bow_stance import BOW_GUARD  # noqa: E402

BREATH = dict(BOW_GUARD, lean=7.2, fist=(-10, -66, 1.0), left=("aim", 24, -26, 1.15))
POSES = [(1, "STANCE", BOW_GUARD), (37, "BREATH", BREATH), (73, "STANCE", BOW_GUARD)]

punch_clip.make("BowGuard", POSES, windup_end=None, strike=None, hold_end=None, sheet="bow_guard", loop=True,
                priority="Idle")
