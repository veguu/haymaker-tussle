"""SamCut1, REMADE (2026-11-30): the Samurai's first cut, a rising diagonal from the low right to the upper
left, out of the ready stance (sam_ready.py).

Three silhouettes, each held, each arrived at in one or two frames (the R6 reference study in the vault):
  LOAD    LOW. The back turns to the enemy, the body drops over the rear leg, the front leg reaches long ahead,
          and the sword is drawn far behind in one line with the arm, the point near the floor.
  STRIKE  A LINE. The body drives up and forward: rear foot, rear leg, torso, arms and blade on one diagonal,
          both hands on the hilt, the blade carrying the arms' line on up through the target. It presses on
          along that line for two frames (PRESS) so the eye catches it.
  FINISH  TALL. The body stands up on the front leg, the rear foot drawn in, the sword arm straight up with the
          blade high over the left shoulder; the left hand lets go and is thrown back and down, arriving late.
Then the heavy way home. The body starts each change a frame before the hands; the head and the free hand
arrive a frame or two after.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_cut1.py -- block|sheet|frames
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_ready import GRIP, READY  # noqa: E402

R = READY
LOAD, HELD, DRAG, STRIKE, PRESS, END, OVER, SET, GO, HOME = 6, 12, 13, 14, 16, 19, 22, 27, 33, 50
FRONT = (-0.55, 0, 2.5, -4)  # the lead foot's reach, kept from the load to the way home
REAR_IN = (0.25, 0.12, 1.2, 12)  # the rear foot drawn up under the body for the tall finish
UP_ARM = (-1.9, 0.2, 0.2)  # the sword arm laid from beside the head, so it stands clear of the face
TALL = (-0.1, 0.14, 1.25)
CHANNELS = dict(
    R,
    turn=[(1, R["turn"]), (LOAD, -104, "out3"), (HELD - 1, -110, "lin"), (STRIKE, 14, "in2"), (PRESS, 24, "out2"),
          (END, 52, "io"), (OVER, 60, "out2"), (SET, 56, "io"), (GO, 54, "lin"), (HOME, R["turn"], "io")],
    lean=[(1, R["lean"]), (LOAD, 44, "out3"), (HELD - 1, 50, "lin"), (STRIKE, 36, "in2"), (PRESS, 33, "out2"),
          (END, -6, "io"), (OVER, -11, "out2"), (SET, -8, "io"), (GO, -6, "lin"), (HOME, R["lean"], "io")],
    bank=[(1, R["bank"]), (LOAD, 10, "out3"), (HELD - 1, 11, "lin"), (STRIKE, 0, "in2"), (END, -6, "io"),
          (GO, -5, "io"), (HOME, R["bank"], "io")],
    hips=[(1, R["hips"]), (LOAD, (0.25, -1.15, -0.45), "out3"), (HELD - 1, (0.3, -1.3, -0.58), "lin"),
          (STRIKE, (0.0, -0.55, 1.05), "in2"), (PRESS, (0.0, -0.45, 1.22), "out2"), (END, (-0.1, 0.12, 1.25), "io"),
          (OVER, (-0.1, 0.2, 1.25), "out2"), (SET, TALL, "io"), (GO, (-0.1, 0.09, 1.25), "lin"),
          (HOME, R["hips"], "io")],
    hilt=[(1, R["hilt"]), (LOAD, (1.6, 1.25, -1.5), "out3"), (HELD, (1.72, 1.1, -1.75), "lin"),
          (DRAG, (1.5, 1.7, 0.6), "in2"), (STRIKE, (-0.15, 3.9, 2.9), "lin"), (PRESS, (-0.35, 4.3, 3.05), "out2"),
          (END, (-1.45, 5.6, 1.6), "io"), (OVER, (-1.55, 5.8, 1.4), "out2"), (SET, (-1.5, 5.7, 1.47), "io"),
          (GO, (-1.5, 5.6, 1.5), "lin"), (41, (0.6, 3.2, 1.3), "in2"), (HOME, R["hilt"], "out2")],
    blade=[(1, R["blade"]), (LOAD, (0.5, -0.12, -0.86), "out3"), (HELD, (0.52, -0.08, -0.85), "lin"),
           (DRAG, (0.85, -0.4, 0.3), "in2"), (STRIKE, (-0.22, 0.6, 0.77), "lin"), (PRESS, (-0.3, 0.76, 0.58), "out2"),
           (END, (-0.4, 0.85, -0.3), "io"), (OVER, (-0.32, 0.7, -0.62), "out2"), (SET, (-0.38, 0.82, -0.42), "io"),
           (GO, (-0.41, 0.82, -0.37), "lin"), (41, (0.75, -0.2, 0.6), "in2"), (HOME, R["blade"], "out2")],
    edge=[(1, (0, -1, 0)), (HELD, (0, -1, 0)), (STRIKE, (-0.5, 0.6, -0.6), "in2"), (END, (-0.6, -0.2, -0.8), "io"),
          (GO, (-0.6, -0.2, -0.8)), (HOME, (0, -1, 0), "io")],
    r_from=[(1, R["r_from"]), (HELD, (0.1, 0.1, -0.2)), (STRIKE, (0, 0, 0), "in2"), (PRESS, (0, 0, 0)),
            (END, UP_ARM, "io"), (GO, UP_ARM), (HOME, R["r_from"], "io")],
    l_from=[(1, R["l_from"]), (STRIKE, (0, 0, 0), "in2"), (PRESS, (0, 0, 0)), (END, (-0.3, 0.1, -0.2), "io"),
            (GO, (-0.3, 0.1, -0.2)), (HOME, R["l_from"], "io")],
    # The left hand rides the hilt through the strike, then lets go and is thrown back and down, late.
    l_free=[(1, 0), (PRESS, 0), (END + 1, 1, "out2"), (GO, 1), (43, 0, "io")],
    l_hand=[(1, (-1.6, 2.6, 1.6)), (END + 2, (-2.1, 2.5, 0.2), "out2"), (OVER + 2, (-2.3, 2.2, -0.3), "out2"),
            (SET + 2, (-2.15, 2.4, 0.0), "io"), (GO, (-2.12, 2.36, 0.05), "lin"), (43, (0.4, 2.6, 0.9), "io")],
    head=[(1, R["head"]), (LOAD, (6, -18), "out3"), (HELD, (6, -20), "lin"), (STRIKE + 1, (4, 4), "in2"),
          (PRESS, (4, 5)), (END + 2, (-6, 14), "io"), (GO, (-4, 12), "io"), (HOME, R["head"], "io")],
    head_off=[(1, R["head_off"]), (LOAD, (0.1, -0.1, 0.1), "out3"), (HELD, (0.1, -0.1, 0.1)),
              (STRIKE, (0, -0.1, 0.35), "in2"), (PRESS, (0, -0.1, 0.4)), (END + 1, (0, 0, 0.05), "io"),
              (GO, (0, 0, 0.05)), (HOME, R["head_off"], "io")],
    l_foot=[(1, R["l_foot"]), (3, (-0.55, 0.3, 2.2, -6), "out2"), (LOAD, FRONT, "in2"), (GO, FRONT),
            (40, (-0.55, 0.25, 2.2, -5), "io"), (45, R["l_foot"], "in2")],
    l_knee=[(1, R["l_knee"]), (LOAD, (0, 0.5, 1.6), "out3"), (HELD, (0, 0.5, 1.6)), (STRIKE, (0, 0.2, 0.9), "in2"),
            (PRESS, (0, 0.2, 0.8)), (END, (0, 0, 0), "io"), (GO, (0, 0, 0)), (HOME, R["l_knee"], "io")],
    r_foot=[(1, R["r_foot"]), (LOAD, (1.05, 0, -1.25, 75), "out3"), (HELD, (1.05, 0, -1.25, 75)),
            (STRIKE, (0.85, 0, -1.6, 30), "in2"), (PRESS, (0.85, 0, -1.55, 30)), (END, REAR_IN, "io"), (GO, REAR_IN),
            (41, (0.8, 0.3, -0.6, 40), "io"), (46, R["r_foot"], "in2")],
    r_knee=[(1, R["r_knee"]), (LOAD, (0.2, 0.4, 0.5), "out3"), (HELD, (0.2, 0.4, 0.5)), (STRIKE, (0, 0, -0.3), "in2"),
            (PRESS, (0, 0, -0.3)), (END, (0, 0.2, -0.3), "io"), (GO, (0, 0.2, -0.3)), (HOME, R["r_knee"], "io")],
)
BEATS = [(1, "READY"), (LOAD, "LOAD"), (HELD, "LOAD END"), (DRAG, "DRAG"), (STRIKE, "STRIKE"), (PRESS, "PRESS"),
         (END, "FINISH"), (OVER, "OVER"), (SET, "SETTLED"), (37, "HOME 1"), (43, "HOME 2"), (HOME, "READY")]

if __name__ == "__main__":
    kit_clip.make("SamCut1", CHANNELS, 1, HOME, BEATS, sheet="sam_cut1", strike=STRIKE, grip=GRIP)
