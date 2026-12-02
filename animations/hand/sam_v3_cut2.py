"""Samurai M1 string v3, HIT 2 timed and splined: the rightward "\" backhand (key poses: sam_v3_hit2.py).

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md, section 5. The game's clock, 60 frames a second, the same
plain-hit numbers as hit 1 (0.2 s startup, strike on frame 13, the next hit can start on frame 34). It starts in hit
1's CHAMBER, so the sword is already up and moving: the lift is QUICKER (done by frame 6) and the wait before the
cut longer, and the carry is shorter (caught by frame 18, not 19).

  f1        START (hit 1's chamber), moving on the press
  f1-6      LIFT in front of the left shoulder
  f6-11     the held tell; the torso already unwinding to the right
  f11-13    the sweep (arcing PASS on 12), crossing the chest ON FRAME 13
  f13-15    on through to the END out on the right
  f15-18    a short CARRY
  f18-22    SETTLE
  f22-34    CHAMBER2: the arm in a little, the blade up toward level on the right (hit 3 starts here, frame 34)
  f34-43    alone, it waits out the chain window
  f43-56    home: lowered on the right into the ready

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_cut2.py -- block|sheet|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import READY, channels  # noqa: E402
from sam_v3_hit2 import POSES  # noqa: E402

P = dict(POSES)
START, LIFT, SWEEP, END, CARRY, SETTLE = (P[n] for n in ("START", "LIFT", "SWEEP", "END", "CARRY", "SETTLE"))

# The tell: the hand waits a hair further back on the left, the torso has started back to the right.
HELD = dict(LIFT, turn=LIFT["turn"] - 4, hilt=(-1.15, 3.42, 0.75), blade=(-0.78, 0.33, -0.6))
# The hand arcs out in front on the way across (a straight line would cut past the shoulder); the blade lags left.
PASS = dict(SWEEP, turn=20, hilt=(-0.7, 3.35, 1.25), r_from=(-0.3, -0.05, 0.15), blade=(-0.72, 0.25, 0.3),
            l_hand=(-1.0, 3.05, 1.05))
# End of the endlag: hit 3's starting pose, the sword out on the right, near level.
CHAMBER2 = dict(SETTLE, turn=-28, lean=7, hilt=(1.45, 2.75, 0.7), blade=(0.9, 0.03, -0.4), l_hand=(-0.55, 2.45, 1.25))
WAIT2 = dict(CHAMBER2, lean=8, hips=(0.05, -0.24, 0.15), hilt=(1.45, 2.68, 0.7), blade=(0.9, -0.03, -0.4))
LOWER = dict(READY, turn=-22, lean=6, hilt=(1.35, 2.4, 0.35), blade=(0.7, -0.4, -0.55), l_hand=(-0.4, 2.65, 1.0),
             r_foot=END["r_foot"])

STRIKE = 13
BEATS = [
    (1, START, "io", "START"),
    (6, LIFT, "out2", "LIFT"),
    (11, HELD, "io", "HELD"),
    (12, PASS, "in2", "PASS"),
    (STRIKE, SWEEP, "lin", "CROSS"),
    (15, END, "out2", "END"),
    (18, CARRY, "out2", "CARRY"),
    (22, SETTLE, "io", "SETTLE"),
    (34, CHAMBER2, "io", "CHAMBER"),
    (43, WAIT2, "lin", "WAIT"),
    (50, LOWER, "io", "LOWER"),
    (56, READY, "out2", "HOME"),
]

if __name__ == "__main__":
    kit_clip.make("SamCut2", channels(BEATS), BEATS[0][0], BEATS[-1][0], [(f, n) for f, _, _, n in BEATS],
                  sheet="sam_v3_cut2", strike=STRIKE, grip=GRIP, preview=False)
