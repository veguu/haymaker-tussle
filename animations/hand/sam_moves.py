"""The Samurai's other moves, keyed right-handed with the katana stand-in in the hand. Each comes out of the guard
(sam_stance.py) and goes home to it; the chain's four cuts are in sam_cuts.py.

The owner's animation brief (2026-11-30, SAMURAI):
  SamRise     M1 then Space, and the arrival of T: "an upward diagonal draw with the front leg extending; the lift is
              apparent in the blade tip before the victim starts rising" / "a rising cut from beside the front knee
              to beyond shoulder height"
  SamCharged  M1 held: "Charge with the hands pulled back near the hip and the edge turned into the eventual cutting
              plane" (the clip waits at that pose while M1 is held)
  SamSlam     jump then M1: "Raise the hands across the opposite shoulder ... Cut down and across the legal landing
              point, finishing the sword low beside the front shin."
  SamSlash    R: "Draw the hilt in close under the ribs ... A single broad cut releases the wave exactly as the tip
              reaches its release plane ... the hands finish across the body."
  SamBlock    F held: "F raises a diagonal guard across the torso." (loops)
  SamParry    the counter: "turns the opposing line outward with a short parry and a step off-center"

The weapon stands square to the R6 arm, so `blade` (where the sword points) is always about a quarter turn from the
arm's own line.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_moves.py -- block|spline
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from sam_stance import GRIP, SAM_GUARD  # noqa: E402

GUARD = SAM_GUARD
FAIL = ("fist drift", "lowest corner", "half visible", "arms on Guard")


def move(name, load, contact, finish, frames, bulge=(0, 0, 0)):
    """Out of the guard: load (the last coil), contact (the edge crossing the target), finish (the end of the
    blade's travel, held), and home."""
    ant, loaded, hit, done, hold, end = frames
    eased = {key: GUARD[key] + (load[key] - GUARD[key]) * 0.82 for key in punch_clip.BODY_KEYS}
    poses = [(1, "GUARD", GUARD), (ant, "ANTICIPATION", dict(load, **eased)), (loaded, "LOADED", load),
             (hit, "CONTACT", contact), (done, "FINISH", finish),
             (hold, "SETTLE", dict(finish, lean=finish["lean"] - 1.5)), (end, "GUARD", GUARD)]
    drives = [dict(frame=hit - 1, a=loaded, b=hit, share=0.42, bulge=bulge, name="SWING")]
    punch_clip.make(name, poses, windup_end=loaded, strike=hit, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL, weapon="samurai_katana", grip=GRIP)


# The rising cut: from beside the front knee, up through the middle, to beyond shoulder height.
move("SamRise",
     dict(lean=19, bank=6, turn=-34, fwd=-0.14, side=0.12, fist=(10, -100, 1.0), blade=(34, -30),
          left=(0.16, -0.45, 0.00), head=(4, 24)),
     dict(lean=5, bank=-2, turn=20, fwd=0.30, side=-0.06, fist=(-8, -52, 1.05), blade=(-4, 38),
          left=(0.08, -0.30, 0.30), head=(-6, -14)),
     dict(lean=-8, bank=-6, turn=42, fwd=0.34, side=-0.12, fist=(-22, 18, 1.0), blade=(-34, 104),
          left=(0.05, -0.20, 0.40), head=(-12, -30)),
     (7, 8, 10, 13, 19, 36), bulge=(0, -0.1, -0.5))

# The charged cut: wound up over the right shoulder with the edge already in its plane (the clip waits here while
# M1 is held), then one heavy diagonal down to the low left.
move("SamCharged",
     dict(lean=-4, bank=8, turn=-58, fwd=-0.30, side=0.16, fist=(42, 28, 1.0), blade=(132, 36),
          left=(0.16, -0.30, -0.20), head=(-4, 46)),
     dict(lean=16, bank=-2, turn=14, fwd=0.40, side=-0.06, fist=(0, -58, 1.05), blade=(-6, 24),
          left=(0.08, -0.35, 0.30), head=(-2, -10)),
     dict(lean=22, bank=-8, turn=46, fwd=0.44, side=-0.16, fist=(-20, -95, 1.0), blade=(-52, -20),
          left=(0.05, -0.40, 0.40), head=(2, -32)),
     (9, 11, 14, 17, 26, 46), bulge=(0, 0.2, -0.5))

# The slam: the hands raised across the left shoulder, then down and across, the sword finishing low beside the
# front shin while the body absorbs the landing.
move("SamSlam",
     dict(lean=-8, bank=-8, turn=42, fwd=-0.20, side=-0.14, fist=(-42, 40, 1.0), blade=(-132, 40),
          left=(0.05, -0.10, 0.20), head=(-8, -34)),
     dict(lean=24, bank=2, turn=-8, fwd=0.34, side=0.04, fist=(0, -60, 1.05), blade=(5, 18),
          left=(0.10, -0.40, 0.20), head=(4, 6)),
     dict(lean=32, bank=8, turn=-36, fwd=0.36, side=0.14, fist=(20, -100, 1.0), blade=(42, -30),
          left=(0.16, -0.50, 0.00), head=(8, 28)),
     (7, 8, 10, 13, 22, 40), bulge=(0, 0.3, -0.9))

# The R: the hilt drawn in under the right ribs, the blade trailing behind, then ONE broad level cut, the forearm
# leading and the blade a quarter turn behind it, the hands finishing across the body.
move("SamSlash",
     dict(lean=8, bank=8, turn=-72, fwd=-0.26, side=0.18, fist=(140, -12, 0.92), blade=(50, -4),
          left=(0.16, -0.40, -0.20), head=(-2, 56)),
     dict(lean=12, bank=2, turn=-8, fwd=0.36, side=0.02, fist=(88, 0, 1.05), blade=(-2, 0),
          left=(0.12, -0.40, 0.00), head=(-3, 8)),
     dict(lean=14, bank=-7, turn=56, fwd=0.44, side=-0.16, fist=(10, -4, 1.0), blade=(-80, 0),
          left=(0.05, -0.35, 0.40), head=(-4, -40)),
     (14, 16, 19, 22, 31, 50), bulge=(0.3, 0, -0.5))

# The counter: a short parry that turns the line outward, with a step off-centre.
move("SamParry",
     dict(lean=10, bank=-3, turn=6, fwd=-0.06, side=-0.06, fist=(-6, -40, 0.95), blade=(-58, 55),
          left=(0.10, -0.30, 0.20), head=(-4, -4)),
     dict(lean=9, bank=5, turn=-26, fwd=0.10, side=0.22, fist=(26, -36, 1.0), blade=(72, 50),
          left=(0.16, -0.40, 0.00), head=(-3, 20)),
     dict(lean=8, bank=6, turn=-30, fwd=0.12, side=0.24, fist=(30, -38, 1.0), blade=(80, 46),
          left=(0.16, -0.42, 0.00), head=(-3, 24)),
     (4, 5, 7, 10, 15, 30))

# The block: the blade raised diagonally across the torso, breathing while it is held.
BLOCK = dict(lean=11, bank=0, turn=-4, fwd=-0.06, side=0, fist=(-6, -40, 0.95), blade=(-58, 55),
             left=(0.20, -0.20, -0.20), head=(8, 2))
punch_clip.make("SamBlock",
                [(1, "BLOCK", BLOCK),
                 (25, "BREATH", dict(BLOCK, lean=12.5, fwd=-0.08, fist=(-6, -42, 0.95), blade=(-58, 53))),
                 (49, "BLOCK", BLOCK)],
                windup_end=None, strike=None, hold_end=None, sheet="samblock", loop=True, priority="Action",
                weapon="samurai_katana", grip=GRIP)
