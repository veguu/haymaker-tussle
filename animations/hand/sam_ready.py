"""The Samurai's REMADE ready stance (second blocking, 2026-11-30, after the R6 reference study).

Low and wide, side-on, the left shoulder leading: the torso leans well forward over a front leg that stands as a
shin (its top pushed ahead of the hip), the rear leg long behind. Both hands hold the hilt beside the right hip
and the blade trails back and down in one line with the right arm, clear of the body, so the camera behind the
fighter sees the whole sword. The head stays level on the enemy, slid a little forward off the neck.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_ready.py -- block|sheet|video
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402

GRIP = 0.76
READY = dict(
    lean=24, bank=4, turn=-58, hips=(0.1, -0.75, 0.1),
    hilt=(1.35, 2.0, -0.55), blade=(0.42, -0.3, -0.86), edge=(0, -1, 0),
    r_from=(0.2, 0.2, -0.3), l_from=(0.0, 0.0, 0.3), l_grip=0.5,
    l_foot=(-0.55, 0, 1.9, -6), l_knee=(0.0, 0.2, 0.75),
    r_foot=(1.0, 0, -1.6, 60), r_knee=(0.1, 0.0, -0.1),
    head=(2, 6), head_off=(0, -0.05, 0.2),
)
LOOP = 72


def breathing(frame):
    return math.sin((frame - 1) / LOOP * 2 * math.pi)


def channels():
    out = dict(READY)
    out["lean"] = lambda f: READY["lean"] + 1.5 * breathing(f)
    out["hips"] = lambda f: (0.1, -0.75 - 0.05 * breathing(f), 0.1)
    # The hands ride the breath a beat late, and the point sways the other way, later still.
    out["hilt"] = lambda f: (1.35, 2.0 - 0.05 * breathing(f - 6), -0.55)
    out["blade"] = lambda f: (0.42, -0.3 + 0.04 * breathing(f - 12), -0.86)
    return out


if __name__ == "__main__":
    kit_clip.make("SamGuard", channels(), 1, LOOP + 1, [(1, "READY"), (19, "BREATH IN"), (55, "BREATH OUT")],
                  sheet="sam_ready", loop=True, priority="Idle", grip=GRIP)
