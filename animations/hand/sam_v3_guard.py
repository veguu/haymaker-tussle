"""Samurai ready stance v3 (SamGuard): ONE-handed, to match the v3 M1 string (the director, 2026-11-30: "one handed
is better"; blueprint v3: "The ready stance becomes one-handed to match, the blade low at the right side, the left
fist loose at the front").

A loop of 72 frames (1.2 s): the sword hand low by the right hip, the blade trailing back and down where the game
camera sees it, the left fist loose in front of the stomach. Rung 0 (idle): the body only breathes. The breath
rises and falls through the chest; the blade tip drifts with the hand, and the free fist lags the chest by a few
frames (vault: the off hand is never dead). The game builds SamGuardStance from it (AnimController: the joints the
boxing Guard poses, plus the weapon).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_guard.py -- block|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_hit1 import POSES  # noqa: E402

READY = dict(POSES)["READY"]
BREATH = dict(READY, lean=READY["lean"] + 1.3, hips=(0, -0.245, 0), hilt=(1.25, 2.26, 0.12),
              blade=(0.4, -0.43, -0.8), head=(2.4, 0))
FIST_IN = dict(READY, l_hand=(-0.3, 2.62, 1.0))
FIST_OUT = dict(READY, l_hand=(-0.32, 2.67, 1.08))


def channels():
    out = {}
    for name in sorted(set(READY) | set(BREATH)):
        a, b = READY.get(name, kit_clip.DEFAULTS.get(name)), BREATH.get(name, kit_clip.DEFAULTS.get(name))
        out[name] = [(1, a, "io"), (37, b, "io"), (73, a, "io")]
    # The free fist trails the breath by four frames.
    out["l_hand"] = [(1, FIST_OUT["l_hand"], "io"), (5, FIST_OUT["l_hand"], "io"), (41, FIST_IN["l_hand"], "io"),
                     (73, FIST_OUT["l_hand"], "io")]
    return out


if __name__ == "__main__":
    kit_clip.make("SamGuard", channels(), 1, 73, [(1, "READY"), (37, "BREATH")], sheet="sam_v3_guard", loop=True,
                  priority="Idle", grip=GRIP, views=("zoom", "side", "front"))
