"""The Samurai's chain: four katana cuts, keyed right-handed on the Guard stance with the katana stand-in in the
hand (punch_clip.add_weapon). An R6 arm is one rigid block and the sword stands square to it, so a cut is the ARM
swinging through a wide angle while the body turns under it; `blade` says where the sword points at each key.

  1 SamCut1  the diagonal cut, from over the right shoulder down to the left hip
  2 SamCut2  the flat return cut, backhand from the left across to the right
  3 SamCut3  the rising cut, from low on the left up through the middle
  4 SamCut4  the finisher: a full overhead cut, the body folding over it (the launch)

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_cuts.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

from sam_stance import GRIP, SAM_GUARD  # noqa: E402

# Every cut starts and ends in the Samurai's own guard (sam_stance.py), the stance the game holds between cuts:
# the boxing Guard put the blade through the head.
GUARD = SAM_GUARD
FAIL = ("fist drift", "lowest corner", "half visible")


def light(name, pulled, contact, press, anticipation):
    poses = [(1, "GUARD", GUARD), (7, "ANTICIPATION", anticipation), (8, "PULLED", pulled), (10, "CONTACT", contact),
             (13, "PRESS", press), (17, "HOLD END", contact), (32, "GUARD", GUARD)]
    drives = [dict(frame=9, a=8, b=10, share=0.42, name="SWING")]
    punch_clip.make(name, poses, windup_end=8, strike=10, hold_end=17, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL, weapon="samurai_katana", grip=GRIP)


def near(pose, share, toward):
    """A pose `share` of the way from `pose` back toward `toward` (for the anticipation and the press)."""
    out = dict(pose)
    for key in punch_clip.BODY_KEYS:
        out[key] = pose[key] + (toward[key] - pose[key]) * share
    return out


# 1: diagonal, right shoulder to left hip
P1 = dict(lean=1, bank=6, turn=-46, fwd=-0.24, side=0.12, fist=(38, 68, 1.0), blade=(38, 158),
          left=(0.10, -0.05, -0.40), head=(-2, 36))
C1 = dict(lean=15, bank=9, turn=48, fwd=0.30, side=-0.14, fist=(-22, -52, 1.0), blade=(-22, 32),
          left=(0.05, -0.35, 0.45), head=(-5, -34))
light("SamCut1", P1, C1, dict(C1, lean=18, turn=54, fist=(-26.5, -60, 1.0), blade=(-26.5, 24)),
      dict(P1, turn=-40, fist=(36, 62, 1.0), blade=(36, 152)))

# 2: flat backhand, left to right
P2 = dict(lean=8, bank=-4, turn=44, fwd=-0.10, side=-0.14, fist=(-72, 6, 0.92), blade=(-158, 6),
          left=(0.05, -0.20, 0.20), head=(-3, -30))
C2 = dict(lean=10, bank=4, turn=-34, fwd=0.26, side=0.12, fist=(62, 2, 1.0), blade=(-24, 2),
          left=(0.10, -0.10, -0.30), head=(-4, 26))
light("SamCut2", P2, C2, dict(C2, lean=11.5, turn=-40, fist=(69.5, 2, 1.0), blade=(-16.5, 2)),
      dict(P2, turn=38, fist=(-66, 6, 0.92), blade=(-152, 6)))

# 3: rising, low left up through the middle
P3 = dict(lean=20, bank=-8, turn=36, fwd=-0.22, side=-0.20, fist=(-34, -72, 1.0), blade=(-34, -160),
          left=(0.05, -0.10, 0.10), head=(4, -24))
C3 = dict(lean=-2, bank=3, turn=-24, fwd=0.22, side=0.08, fist=(14, -24, 1.05), blade=(14, 62),
          left=(0.10, -0.20, -0.25), head=(-8, 18))
light("SamCut3", P3, C3, dict(C3, lean=-6, turn=-32, fist=(17, -10, 1.05), blade=(17, 76)),
      dict(P3, turn=30, fist=(-32, -66, 1.0), blade=(-32, -154)))

# 4: the finisher, straight overhead
P4 = dict(lean=-10, bank=3, turn=-22, fwd=-0.40, side=0.06, fist=(8, 96, 1.0), blade=(8, 178),
          left=(0.10, 0.10, -0.40), head=(-10, 18))
C4 = dict(lean=27, bank=6, turn=34, fwd=0.46, side=-0.10, fist=(4, -50, 1.1), blade=(4, 36),
          left=(0.05, -0.55, 0.70), head=(4, -24))
poses = [(1, "GUARD", GUARD), (9, "ANTICIPATION", dict(P4, lean=-8, fwd=-0.35, fist=(8, 88, 1.0), blade=(8, 170))),
         (10, "RAISED", P4), (12, "CONTACT", C4),
         (15, "PRESS", dict(C4, lean=31, fwd=0.52, fist=(4, -60, 1.1), blade=(4, 26))), (19, "HOLD END", C4),
         (40, "GUARD", GUARD)]
punch_clip.make("SamCut4", poses, windup_end=10, strike=12, hold_end=19,
                drives=[dict(frame=11, a=10, b=12, share=0.40, bulge=(0, 0.2, -0.5), name="SWING")],
                sheet="samcut4", expect_fail=FAIL, weapon="samurai_katana", grip=GRIP)
