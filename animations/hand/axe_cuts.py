"""The Greataxe's chain: four heavy swings, keyed right-handed on the Guard stance with the axe stand-in in the hand.
Everything is bigger and slower than the katana: deeper coils, the whole body thrown after the head of the axe,
longer holds and a slower way home. (The game stretches each lead-in to the class's own startup.)

  1 AxeCut1  the wide flat sweep, right to left
  2 AxeCut2  the backhand sweep back, left to right
  3 AxeCut3  the overhead chop
  4 AxeCut4  the finisher: a full wind-up over the far shoulder into a diagonal cleave (the launch)

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/axe_cuts.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

GUARD = punch_clip.GUARD
FAIL = ("fist drift", "lowest corner", "half visible")


def swing(name, pulled, contact, press, anticipation, frames=(9, 10, 11, 12, 15, 20, 40), bulge=(0, 0, 0)):
    ant, pull, mid, hit, pressed, hold, end = frames
    poses = [(1, "GUARD", GUARD), (ant, "ANTICIPATION", anticipation), (pull, "PULLED", pulled),
             (hit, "CONTACT", contact), (pressed, "PRESS", press), (hold, "HOLD END", contact), (end, "GUARD", GUARD)]
    drives = [dict(frame=mid, a=pull, b=hit, share=0.42, bulge=bulge, name="SWING")]
    punch_clip.make(name, poses, windup_end=pull, strike=hit, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL, weapon="greataxe_axe", grip=1.7)


# 1: wide flat sweep, right to left
P1 = dict(lean=4, bank=7, turn=-62, fwd=-0.30, side=0.16, fist=(96, 4, 1.0), blade=(170, 4),
          left=(0.12, -0.05, -0.50), head=(-2, 48))
C1 = dict(lean=14, bank=9, turn=58, fwd=0.34, side=-0.18, fist=(-48, -4, 1.0), blade=(38, -4),
          left=(0.05, -0.40, 0.50), head=(-5, -40))
swing("AxeCut1", P1, C1, dict(C1, lean=15.5, turn=62, fist=(-53, -4, 1.0), blade=(33, -4)),
      dict(P1, turn=-55, fist=(90, 4, 1.0), blade=(164, 4)))

# 2: backhand, left to right
P2 = dict(lean=10, bank=-6, turn=56, fwd=-0.16, side=-0.18, fist=(-78, 4, 0.92), blade=(-166, 4),
          left=(0.05, -0.25, 0.25), head=(-3, -38))
C2 = dict(lean=12, bank=6, turn=-46, fwd=0.30, side=0.16, fist=(68, 0, 1.0), blade=(-20, 0),
          left=(0.10, -0.10, -0.35), head=(-4, 34))
swing("AxeCut2", P2, C2, dict(C2, lean=14.5, turn=-53, fist=(76, 0, 1.0), blade=(-12, 0)),
      dict(P2, turn=50, fist=(-72, 4, 0.92), blade=(-160, 4)))

# 3: overhead chop
P3 = dict(lean=-12, bank=3, turn=-18, fwd=-0.42, side=0.06, fist=(8, 100, 1.0), blade=(8, 184),
          left=(0.10, 0.10, -0.40), head=(-12, 14))
C3 = dict(lean=30, bank=5, turn=28, fwd=0.48, side=-0.08, fist=(4, -56, 1.1), blade=(4, 30),
          left=(0.05, -0.55, 0.70), head=(6, -20))
swing("AxeCut3", P3, C3, dict(C3, lean=36, fwd=0.56, fist=(4, -68, 1.1), blade=(4, 18)),
      dict(P3, lean=-10, fwd=-0.37, fist=(8, 93, 1.0), blade=(8, 177)), bulge=(0, 0.2, -0.5))

# 4: the finisher, a diagonal cleave from over the right shoulder, the body thrown all the way round
P4 = dict(lean=-6, bank=9, turn=-84, fwd=-0.50, side=0.18, fist=(50, 72, 1.0), blade=(50, 162),
          left=(0.14, -0.10, -0.60), head=(-3, 62))
C4 = dict(lean=27, bank=11, turn=70, fwd=0.54, side=-0.18, fist=(-30, -50, 1.05), blade=(-30, 34),
          left=(0.05, -0.62, 0.85), head=(-8, -46))
swing("AxeCut4", P4, C4, dict(C4, lean=29, turn=73, fwd=0.58, fist=(-32, -54, 1.05), blade=(-32, 30)),
      dict(P4, turn=-76, fwd=-0.44, fist=(48, 66, 1.0), blade=(48, 156)), frames=(13, 14, 15, 16, 20, 25, 50))
