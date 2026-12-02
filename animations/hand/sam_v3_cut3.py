"""Samurai M1 string v3, HIT 3: key poses and timing in one file (the director, 2026-12-01: build an agreed
blueprint straight through and report once).

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md, section 5: "Like hit 1 but pressed: the lift on the right
is flatter and quicker; the cut lands a little low, around the stomach, and carries about 10 degrees further than
hit 1; the back foot takes a small corrective shuffle during the hold. The head stays on the target. The
imperfection is small and caused, not a stumble." One hand, rung 1, leftward "/". It starts in hit 2's CHAMBER2
(the sword out on the right, near level) and ends in the pose the finisher gathers from (the sword settled on the
left at chest height).

The game's clock as hits 1 and 2: strike on frame 13, the next hit may start on frame 34.
  f1-5    a quick, flat lift on the right (pressed: less height than hit 1)
  f5-11   the held tell, the torso already unwinding
  f11-13  the sweep, crossing low (stomach) ON FRAME 13
  f13-15  on through to the END, low on the left
  f15-20  a LONGER carry than hit 1 (the weight wins for a moment): the back foot lifts to catch it
  f20-26  the foot sets down a little further forward (the corrective shuffle) and the sword is caught
  f26-34  CHAMBER3: the sword brought up to chest height on the left, where the finisher gathers
  f34-58  alone: waits out the window, then home the same way as hit 1

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_cut3.py -- block|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import CHAMBER, DOWN, READY, SIDE, channels  # noqa: E402
from sam_v3_cut2 import CHAMBER2  # noqa: E402
from sam_v3_hit1 import SLID  # noqa: E402

TUCK = (-0.8, 3.3, 0.8)  # the left fist tucked at the chest, as on hit 1
CATCH = (0.85, 0.12, -0.9, 30)  # the back foot lifted to catch the overswing
STEPPED = (0.75, 0, -0.7, 32)  # and set down a little further forward

START = CHAMBER2
LIFT = dict(CHAMBER2, turn=-42, lean=5, hips=(0.05, -0.2, 0.05), hilt=(1.15, 3.3, 0.45), r_from=(0, 0, 0),
            blade=(0.8, 0.2, -0.55), l_hand=(-0.3, 2.6, 1.55), l_foot=SLID, head=(3, 0))
HELD = dict(LIFT, turn=-38, hilt=(1.2, 3.3, 0.38), blade=(0.82, 0.2, -0.58))
PASS = dict(LIFT, turn=-18, lean=7, hilt=(1.05, 3.3, 0.9), blade=(0.72, 0.12, 0.35), l_hand=(-0.5, 2.75, 1.35))
CROSS = dict(LIFT, turn=0, lean=8, hips=(0, -0.22, 0.1), hilt=(0.2, 3.0, 1.75), blade=(-0.3, -0.12, 0.95),
             l_hand=(-0.85, 2.95, 0.95))
END = dict(LIFT, turn=45, lean=9, hips=(-0.05, -0.23, 0.15), hilt=(-1.55, 2.35, 0.75), r_from=(-0.58, -0.22, 0.2),
           blade=(-0.88, -0.18, -0.45), l_hand=TUCK)
CARRY = dict(END, turn=52, lean=10, hips=(-0.07, -0.25, 0.15), hilt=(-1.65, 2.25, 0.55), r_from=(-0.62, -0.24, 0.12),
             blade=(-0.76, -0.22, -0.62), l_hand=(-0.85, 3.25, 0.7), r_foot=CATCH)
SETTLE = dict(END, turn=46, lean=9, hilt=(-1.55, 2.4, 0.72), blade=(-0.86, -0.12, -0.48), r_foot=STEPPED)
CHAMBER3 = dict(CHAMBER, r_foot=STEPPED)
WAIT3 = dict(CHAMBER3, lean=9, hips=(-0.05, -0.25, 0.15), hilt=(-1.35, 2.52, 0.9), blade=(-0.9, -0.07, -0.4))

STRIKE = 13
BEATS = [
    (1, START, "io", "START"),
    (5, LIFT, "out2", "LIFT"),
    (11, HELD, "io", "HELD"),
    (12, PASS, "in2", "PASS"),
    (STRIKE, CROSS, "lin", "CROSS"),
    (15, END, "out2", "END"),
    (20, CARRY, "out2", "CARRY"),
    (26, SETTLE, "io", "SETTLE"),
    (34, CHAMBER3, "io", "CHAMBER"),
    (43, WAIT3, "lin", "WAIT"),
    (50, dict(DOWN, r_foot=STEPPED), "io", "DOWN"),
    (54, SIDE, "lin", "SIDE"),
    (58, READY, "out2", "HOME"),
]

if __name__ == "__main__":
    kit_clip.make("SamCut3", channels(BEATS), BEATS[0][0], BEATS[-1][0], [(f, n) for f, _, _, n in BEATS],
                  sheet="sam_v3_cut3", strike=STRIKE, grip=GRIP, views=("zoom", "side", "front"), preview=False)
