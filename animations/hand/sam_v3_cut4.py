"""Samurai M1 string v3, the FINISHER: key poses and timing in one file.

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md, section 5, and the director's earlier words on this hit:
"swing to the right but in a slightly upwards angle, as if you are knocking them away"; "just make it a bit higher
than the other ones ... just noticeable more than the previous swings so it feels impactful. leave the crazy stuff
for charged swings and special moves only". Rung 2 on the size ladder: the torso turns AND leans a little, the arm
reaches further, one short step. One hand.

It starts where hit 3 leaves the sword (sam_v3_cut3.CHAMBER3: settled on the left at chest height).

THE CLOCK (Config/CombatConfig, the finisher: 0.36 s startup, 0.09 s active, 0.52 s endlag), 60 frames a second:
  f1-8     GATHER: a short beat of recovery: the hand settles lower on the left and re-grips (the blade turns a few
           degrees), the knees soften
  f8-18    DRAW: the sword drawn back low on the left, the torso wound left, the left fist tucked
  f18-21   the held tell
  f21-23   the rising sweep: the front foot steps in half a stud, the blade crossing the chest ON FRAME 23 (strike)
  f23-25   up and out to the right
  f25-29   a small carry, up
  f29-37   the HELD finish (about 12 frames from the end pose): blade out on the right at about shoulder height,
           past the body, the left fist out as the counterweight, the back foot drags up
  f37-59   lowered on the right into the ready (strike + 36, the end of the endlag)

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_cut4.py -- block|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import READY, channels  # noqa: E402
from sam_v3_cut3 import CHAMBER3  # noqa: E402

STEP = (-0.6, 0, 1.65, -5)  # the front foot half a stud in from the stance
STEP_UP = (-0.6, 0.15, 1.5, -5)  # on its way, lifted
DRAG = (0.8, 0, -0.7, 34)  # the back foot drawn up after the step

START = CHAMBER3
GATHER = dict(CHAMBER3, lean=8, hips=(-0.05, -0.29, 0.12), hilt=(-1.4, 2.5, 0.8), blade=(-0.88, -0.12, -0.45),
              l_hand=(-0.8, 3.2, 0.85))
DRAW = dict(GATHER, turn=55, lean=7, hips=(-0.08, -0.3, 0.05), hilt=(-1.5, 2.4, 0.3), r_from=(-0.55, -0.2, 0.1),
            blade=(-0.65, -0.3, -0.7), l_hand=(-0.7, 3.25, 0.7))
HELD = dict(DRAW, turn=50, hilt=(-1.5, 2.4, 0.28), blade=(-0.63, -0.32, -0.72))
PASS = dict(DRAW, turn=22, lean=9, hips=(-0.03, -0.28, 0.2), hilt=(-0.95, 2.6, 1.0), r_from=(-0.35, -0.12, 0.15),
            blade=(-0.7, -0.28, 0.25), l_hand=(-0.75, 3.0, 0.95), l_foot=STEP_UP)
CROSS = dict(PASS, turn=-10, lean=10, hips=(0, -0.26, 0.35), hilt=(0.3, 3.05, 1.8), r_from=(0, 0, 0),
             blade=(0.22, 0.06, 0.97), l_hand=(-0.9, 2.6, 1.5), l_foot=STEP)  # through the chest (2026-12-02)
END = dict(CROSS, turn=-40, lean=11, hips=(0.05, -0.25, 0.4), hilt=(1.75, 3.3, 0.75), blade=(0.88, 0.14, -0.45),
           l_hand=(-1.6, 2.5, 0.75))
CARRY = dict(END, turn=-45, lean=12, hilt=(1.82, 3.36, 0.62), blade=(0.86, 0.2, -0.47), l_hand=(-1.65, 2.45, 0.65))
HOLD = dict(END, turn=-42, lean=11, hilt=(1.78, 3.32, 0.68), blade=(0.88, 0.15, -0.45), l_hand=(-1.6, 2.5, 0.72),
            r_foot=DRAG)
LOWER = dict(READY, turn=-30, lean=7, hips=(0.02, -0.22, 0.2), hilt=(1.45, 2.6, 0.45), blade=(0.75, -0.3, -0.6),
             l_hand=(-0.9, 2.2, 1.5), l_foot=STEP, r_foot=DRAG)

STRIKE = 23
BEATS = [
    (1, START, "io", "START"),
    (8, GATHER, "io", "GATHER"),
    (18, DRAW, "io", "DRAW"),
    (21, HELD, "io", "HELD"),
    (22, PASS, "in2", "PASS"),
    (STRIKE, CROSS, "lin", "CROSS"),
    (25, END, "out2", "END"),
    (29, CARRY, "out2", "CARRY"),
    (37, HOLD, "io", "HOLD"),
    (49, LOWER, "io", "LOWER"),
    (59, READY, "out2", "HOME"),
]

if __name__ == "__main__":
    kit_clip.make("SamCut4", channels(BEATS), BEATS[0][0], BEATS[-1][0], [(f, n) for f, _, _, n in BEATS],
                  sheet="sam_v3_cut4", strike=STRIKE, grip=GRIP, views=("zoom", "side", "front"), preview=False)
