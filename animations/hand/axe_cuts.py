# SUPERSEDED 2026-12-01 by axe_v2.py (the v2 Greataxe stance, string and chop). Its .blend outputs were moved to
# superseded_v2/. Running it again would recreate clips with the same names and stop the exporter.
"""The Greataxe's chain: four swings that FLOW, keyed right-handed with the axe stand-in in the hand, and the
overhead chop of its R.

The owner's animation brief (2026-11-30), for these four:
  1 AxeCut1  "Short haft check from a narrow step ... Move the socket a little, keeping the blade outside the head
             silhouette."
  2 AxeCut2  "Use the recoil to load a short diagonal cleave"
  3 AxeCut3  "Return low across the body ..., allowing the torso to lead the haft a little."
  4 AxeCut4  "Plant wide and carry the blade around in one driving waist-to-shoulder arc ... Let the rear hand and
             hips brake the finish, with the head visibly settling last."
"Keep the early attacks compact enough to share the common M1 rhythm. Reserve the high overhead silhouette for the
special."  So the chain never goes overhead; the overhead chop is its own clip (AxeChop), for the R and the slam.

As with the Samurai (sam_cuts.py), each swing's FIRST key is where the one before it finished (swing 1's is the
guard, axe_stance.py), and each finish is held before it comes home: thrown in rhythm the axe never passes through
the guard. Everything is heavier than the katana: longer holds, a slower way home.

The weapon stands square to the R6 arm, so a swing is the arm sweeping while `blade` (where the haft points, in the
world) rolls it.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/axe_cuts.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from axe_stance import AXE_GUARD, GRIP  # noqa: E402

GUARD = AXE_GUARD
FAIL = ("fist drift", "lowest corner", "half visible", "arms on Guard")
ACROSS = ("aim", -30, -38, 1.0)  # the left hand, low across toward the butt of the haft


def swing(name, start, load, contact, finish, frames=(8, 9, 11, 14, 20, 38), bulge=(0, 0, 0)):
    """start: the pose the swing is entered from (the guard, or the finish of the swing before); load: the last coil
    before the head moves; contact: the edge crossing the target; finish: where the head's travel ends."""
    ant, loaded, hit, done, hold, end = frames
    eased = {key: start[key] + (load[key] - start[key]) * 0.82 for key in punch_clip.BODY_KEYS}
    poses = [(1, "FROM", start), (ant, "ANTICIPATION", dict(load, **eased)), (loaded, "LOADED", load),
             (hit, "CONTACT", contact), (done, "FINISH", finish),
             (hold, "SETTLE", dict(finish, lean=finish["lean"] - 2)), (end, "GUARD", GUARD)]
    drives = [dict(frame=hit - 1, a=loaded, b=hit, share=0.42, bulge=bulge, name="SWING")]
    punch_clip.make(name, poses, windup_end=loaded, strike=hit, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL, weapon="greataxe_axe", grip=GRIP)


# 1: the short haft check. The haft tips forward out of the guard and the socket punches out; the head stays high
# and to the right of the fighter's own.
L1 = dict(lean=3, bank=2, turn=-30, fwd=-0.14, side=0.06, fist=(42, -32, 0.94), blade=(42, 66),
          left=ACROSS, head=(-3, 20))
C1 = dict(lean=13, bank=-1, turn=6, fwd=0.30, side=-0.04, fist=(12, -30, 1.08), blade=(10, 46),
          left=("aim", -22, -30, 1.05), head=(-5, -4))
F1 = dict(lean=15, bank=-2, turn=12, fwd=0.34, side=-0.06, fist=(10, -36, 1.06), blade=(8, 38),
          left=("aim", -22, -32, 1.05), head=(-5, -8))
swing("AxeCut1", GUARD, L1, C1, F1, bulge=(0, 0.1, -0.3))

# 2: the recoil of the check loads a short diagonal cleave, down from the right shoulder to the low left.
L2 = dict(lean=1, bank=5, turn=-38, fwd=-0.18, side=0.12, fist=(44, -12, 1.0), blade=(52, 78),
          left=ACROSS, head=(-4, 28))
C2 = dict(lean=17, bank=-3, turn=22, fwd=0.34, side=-0.08, fist=(-6, -62, 1.02), blade=(-10, 26),
          left=("aim", -10, -50, 0.95), head=(-2, -16))
F2 = dict(lean=21, bank=-7, turn=42, fwd=0.36, side=-0.14, fist=(-14, -92, 1.0), blade=(-40, -6),
          left=("aim", 4, -62, 0.9), head=(2, -30))
swing("AxeCut2", F1, L2, C2, F2, bulge=(0, 0.2, -0.4))

# 3: back low across the body, left to right. The torso turns first and the haft follows it.
L3 = dict(lean=19, bank=-8, turn=48, fwd=0.22, side=-0.16, fist=(-16, -90, 1.0), blade=(-90, -6),
          left=("aim", 4, -62, 0.9), head=(2, -34))
C3 = dict(lean=15, bank=2, turn=-12, fwd=0.32, side=0.04, fist=(2, -88, 1.0), blade=(2, -4),
          left=("aim", -14, -55, 0.95), head=(-2, 10))
F3 = dict(lean=13, bank=8, turn=-48, fwd=0.32, side=0.16, fist=(20, -92, 1.0), blade=(94, -2),
          left=ACROSS, head=(0, 38))
swing("AxeCut3", F2, L3, C3, F3, bulge=(0, 0, -0.3))

# 4: the finisher. Planted wide and wound right round to the right, then ONE driving arc from the waist up to the
# left shoulder. The hips brake it and the head of the axe settles last.
L4 = dict(lean=8, bank=10, turn=-64, fwd=-0.32, side=0.22, fist=(24, -96, 1.0), blade=(138, -8),
          left=ACROSS, head=(-2, 50))
C4 = dict(lean=17, bank=-2, turn=24, fwd=0.46, side=-0.08, fist=(-6, -66, 1.05), blade=(-4, 22),
          left=("aim", -10, -50, 0.95), head=(-4, -18))
F4 = dict(lean=8, bank=-9, turn=58, fwd=0.52, side=-0.18, fist=(-34, -30, 1.0), blade=(-70, 46),
          left=("aim", 0, -45, 0.9), head=(-6, -40))
swing("AxeCut4", F3, L4, C4, F4, frames=(11, 13, 16, 19, 27, 50), bulge=(0, 0.1, -0.6))

# The overhead chop: the R's committed chop, and the falling slam. Out of the guard and back to it.
RAISED = dict(lean=-12, bank=3, turn=-18, fwd=-0.42, side=0.06, fist=(20, 100, 1.0), blade=(20, 184),
              left=(0.10, 0.10, -0.40), head=(-12, 14))
CHOP = dict(lean=30, bank=5, turn=28, fwd=0.48, side=-0.08, fist=(4, -56, 1.1), blade=(4, 30),
            left=(0.05, -0.55, 0.70), head=(6, -20))
punch_clip.make("AxeChop",
                [(1, "GUARD", GUARD),
                 (9, "ANTICIPATION", dict(RAISED, lean=-10, fwd=-0.37, fist=(20, 93, 1.0), blade=(20, 177))),
                 (10, "RAISED", RAISED), (12, "CONTACT", CHOP),
                 (15, "PRESS", dict(CHOP, lean=36, fwd=0.56, fist=(4, -68, 1.1), blade=(4, 18))),
                 (20, "HOLD END", CHOP), (40, "GUARD", GUARD)],
                windup_end=10, strike=12, hold_end=20,
                drives=[dict(frame=11, a=10, b=12, share=0.42, bulge=(0.35, 0.5, -0.9), name="SWING")],
                sheet="axechop", expect_fail=FAIL, weapon="greataxe_axe", grip=GRIP)
