"""The Samurai's chain: four katana cuts that FLOW, keyed right-handed with the katana stand-in in the hand.

The owner's animation brief (2026-11-30): "Do not send every action through a symmetric upright idle. Let the finish
of a left-to-right cut be the starting position for its right-to-left return." and, for these four:
  1 SamCut1  "From low right, turn the torso and draw a diagonal toward upper left"
  2 SamCut2  "Return down from left to right ... without resetting the sword to neutral"
  3 SamCut3  "Use the resulting low-right position to make a short level cut across the waist ... Keep the guard
             close and the tip describing the wider arc"
  4 SamCut4  "Step, lift enough to show the tell, then sweep across ..., finishing outside the opposite shoulder.
             Give the point time to settle."
"All four tracks should agree on which side the sword currently occupies."

So each cut's FIRST key is where the cut before it finished (cut 1's is the guard), and each one's finish is held
before it comes home to the guard: thrown in rhythm, the next cut takes over from that held finish and the sword
never passes through the guard; thrown alone, it settles home.

The weapon stands square to the R6 arm (vault: Playtesting Through Studio MCP, section 19), so a cut is the arm
sweeping while `blade` (where the sword points, in the world) rolls it; the blade can only point forward when the arm
is about straight down, up, or out to the side, and the keys are chosen for that.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_cuts.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from sam_stance import GRIP, SAM_GUARD  # noqa: E402

GUARD = SAM_GUARD
FAIL = ("fist drift", "lowest corner", "half visible", "arms on Guard")


def cut(name, start, load, contact, finish, frames=(7, 8, 10, 13, 18, 34), bulge=(0, 0, 0)):
    """start: the pose the cut is entered from (the guard, or the finish of the cut before); load: the last coil
    before the edge moves; contact: the edge crossing the target; finish: where the blade's travel ends."""
    ant, loaded, hit, done, hold, end = frames
    eased = {key: start[key] + (load[key] - start[key]) * 0.82 for key in punch_clip.BODY_KEYS}
    poses = [(1, "FROM", start), (ant, "ANTICIPATION", dict(load, **eased)), (loaded, "LOADED", load),
             (hit, "CONTACT", contact), (done, "FINISH", finish),
             (hold, "SETTLE", dict(finish, lean=finish["lean"] - 1.5)), (end, "GUARD", GUARD)]
    drives = [dict(frame=hit - 1, a=loaded, b=hit, share=0.42, bulge=bulge, name="SWING")]
    punch_clip.make(name, poses, windup_end=loaded, strike=hit, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL, weapon="samurai_katana", grip=GRIP)


# 1: the rising diagonal, low right to upper left. The point trails out to the right, then leads the hand up.
L1 = dict(lean=11, bank=7, turn=-44, fwd=-0.20, side=0.14, fist=(8, -84, 1.0), blade=(108, -12),
          left=(0.16, -0.40, 0.00), head=(-2, 34))
C1 = dict(lean=9, bank=-3, turn=18, fwd=0.26, side=-0.06, fist=(-14, -56, 1.0), blade=(-6, 30),
          left=(0.08, -0.30, 0.30), head=(-4, -12))
F1 = dict(lean=4, bank=-8, turn=50, fwd=0.32, side=-0.14, fist=(-40, -10, 1.0), blade=(-72, 60),
          left=(0.05, -0.25, 0.40), head=(-6, -34))
cut("SamCut1", GUARD, L1, C1, F1, bulge=(0, -0.1, -0.4))

# 2: back down, upper left to low right, from where cut 1 finished.
L2 = dict(lean=3, bank=-9, turn=56, fwd=0.20, side=-0.16, fist=(-44, 2, 1.0), blade=(-84, 68),
          left=(0.05, -0.25, 0.40), head=(-6, -38))
C2 = dict(lean=13, bank=2, turn=-8, fwd=0.30, side=0.04, fist=(-4, -60, 1.02), blade=(6, 20),
          left=(0.10, -0.35, 0.15), head=(-2, 6))
F2 = dict(lean=17, bank=8, turn=-44, fwd=0.30, side=0.14, fist=(18, -98, 1.0), blade=(64, -26),
          left=(0.16, -0.45, -0.05), head=(2, 32))
cut("SamCut2", F1, L2, C2, F2, bulge=(0, 0.1, -0.4))

# 3: the short level cut across the waist, right to left: the hand stays close, the point draws the wide arc.
L3 = dict(lean=14, bank=6, turn=-50, fwd=0.16, side=0.16, fist=(22, -94, 1.0), blade=(112, -4),
          left=(0.16, -0.45, -0.05), head=(0, 38))
C3 = dict(lean=10, bank=-2, turn=6, fwd=0.30, side=-0.04, fist=(2, -89, 1.0), blade=(-4, 0),
          left=(0.10, -0.40, 0.20), head=(-3, -6))
F3 = dict(lean=8, bank=-6, turn=42, fwd=0.30, side=-0.12, fist=(-18, -86, 1.0), blade=(-96, 2),
          left=(0.05, -0.35, 0.35), head=(-4, -30))
cut("SamCut3", F2, L3, C3, F3, bulge=(0, 0, -0.3))

# 4: the finisher. A step and a visible lift on the left, then one wide sweep across, the forearm leading and the
# blade a quarter turn behind it, finishing outside the right shoulder. The point settles last.
L4 = dict(lean=-4, bank=-8, turn=54, fwd=-0.30, side=-0.18, fist=(-36, 30, 1.0), blade=(-126, 30),
          left=(0.05, -0.20, 0.30), head=(-6, -40))
C4 = dict(lean=14, bank=6, turn=-30, fwd=0.44, side=0.10, fist=(78, 2, 1.05), blade=(-10, 2),
          left=(0.12, -0.40, -0.20), head=(-3, 24))
F4 = dict(lean=17, bank=10, turn=-58, fwd=0.50, side=0.18, fist=(122, 6, 1.0), blade=(34, 4),
          left=(0.16, -0.50, -0.30), head=(0, 44))
cut("SamCut4", F3, L4, C4, F4, frames=(9, 10, 13, 16, 22, 42), bulge=(0.3, 0, -0.5))
