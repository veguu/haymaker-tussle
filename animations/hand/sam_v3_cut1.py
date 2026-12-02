"""Samurai M1 string v3, HIT 1 timed and splined (key poses agreed 2026-11-30: animations/hand/sam_v3_hit1.py).

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md. One-handed plain slash, leftward "/", rung 1.

THE CLOCK IS THE GAME'S, 60 frames a second (Config/CombatConfig: a plain hit has 0.2 s startup, 0.07 s active,
0.28 s endlag):
  f1        READY, and something moves on the press (the lift eases OUT of the first frame)
  f1-8      LIFT: quick at first, slowing in
  f8-11     a short held moment, drifting a hair further back (the only wind-up in the string)
  f11-13    the sweep: accelerating, the blade crossing the centre at chest height ON FRAME 13, when the server
            says the hit lands
  f13-15    on through to the END out on the left, decelerating
  f15-19    CARRY: the blade's weight takes it a little further and lower
  f19-24    SETTLE: caught and back a few degrees (a short live hold, not a freeze)
  f24-34    CHAMBER: the arm draws in a little and the blade comes up toward level on the left. f34 is the first
            frame the next hit can start (strike + 21): in the string, hit 2 starts from this pose.
  f34-43    thrown alone, he waits out the chain's window here, drifting slightly
  f43-58    home: the sword is lowered and carried round the front at waist height (the tip kept off the
            floor) and back to the ready on the right. Under 1 s, so the exporter keeps every frame.

Overlap (vault, Principles of Animation for Games / the R6 study): the torso leads by a frame, the head trails by a
frame, the free left fist trails by two (a counterweight, never dead).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_cut1.py -- sheet|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_hit1 import POSES  # noqa: E402

P = dict(POSES)
READY, LIFT, SWEEP, END, CARRY, SETTLE = (P[n] for n in ("READY", "LIFT", "SWEEP", "END", "CARRY", "SETTLE"))

# The held wind-up: the hand and blade wait a hair further back, but the torso has ALREADY started to unwind: the
# body starts the cut (inside the two-frame sweep a one-frame lead would only pull the shoulder into the arm).
HELD = dict(LIFT, turn=LIFT["turn"] + 4, hilt=(1.2, 3.5, 0.38), blade=(0.78, 0.33, -0.6))
# The sweep, as keyed between the agreed stills. A straight line from the held hand to the crossing cut the corner
# past the shoulder (reach 0.49 on frame 12: the arm's top poked out behind it), so the hand ARCS out: PASS on frame
# 12 swings it forward first, the blade still lagging to the right. At the crossing the hand is a little further
# out than the still, since the torso, a frame ahead, has already turned toward it.
PASS = dict(SWEEP, turn=-18, hilt=(1.05, 3.42, 0.9), blade=(0.72, 0.25, 0.3), l_hand=(-0.5, 2.75, 1.35))
CROSS = dict(SWEEP, hilt=(0.2, 3.2, 1.75), l_hand=(-0.85, 2.95, 0.95))
# The end of the endlag: the arm drawn in a little, the blade up toward level on the left, pointing out past the
# body: hit 2's starting pose.
CHAMBER = dict(SETTLE, turn=38, lean=7, hilt=(-1.35, 2.6, 0.9), r_from=(-0.48, -0.15, 0.2), blade=(-0.9, 0.02, -0.4))
WAIT = dict(CHAMBER, lean=9, hips=(-0.05, -0.25, 0.15), hilt=(-1.35, 2.52, 0.9), blade=(-0.9, -0.07, -0.4))
# Home from the left: lowered in front at waist height, the point forward and down but off the floor, then round to
# the right side and down into the ready.
DOWN = dict(READY, turn=5, lean=6, hilt=(0.3, 2.5, 0.95), r_from=(0, 0, 0), blade=(-0.3, -0.35, 0.85),
            l_hand=(-0.45, 2.75, 1.1), l_foot=END["l_foot"])
SIDE = dict(READY, turn=-15, hilt=(1.0, 2.4, 0.45), blade=(0.9, -0.35, 0.1), l_hand=(-0.35, 2.7, 1.05))

STRIKE = 13
BEATS = [
    (1, READY, "io", "READY"),
    (8, LIFT, "out2", "LIFT"),
    (11, HELD, "io", "HELD"),
    (12, PASS, "in2", "PASS"),
    (STRIKE, CROSS, "lin", "CROSS"),
    (15, END, "out2", "END"),
    (19, CARRY, "out2", "CARRY"),
    (24, SETTLE, "io", "SETTLE"),
    (34, CHAMBER, "io", "CHAMBER"),
    (43, WAIT, "lin", "WAIT"),
    (50, DOWN, "io", "DOWN"),
    (54, SIDE, "lin", "SIDE"),
    (58, READY, "out2", "HOME"),
]
SHIFT = dict(turn=-1, lean=-1, bank=-1, hips=-1, head=1, l_hand=1)
UNSHIFTED = {"PASS", "CROSS", "HOLD"}  # the sweep itself: every part moves together, too fast to stagger;
# HOLD: a pose the game freezes on (the charged wind while M1 is held) must have every part arrived on its frame


def channels(beats):
    names = sorted({key for _, pose, _, _ in beats for key in pose})
    out = {}
    for name in names:
        keys = []
        frames = [beat[0] for beat in beats]
        for index, (frame, pose, how, label) in enumerate(beats):
            at = frame
            if 0 < index < len(beats) - 1 and label not in UNSHIFTED:
                # Offset for overlap, but never onto or past a neighbouring key: a shifted key landing on the same
                # frame as the next one silently dropped that key (found on the finisher, 2026-12-01).
                moved = frame + SHIFT.get(name, 0)
                if frames[index - 1] < moved < frames[index + 1]:
                    at = moved
            keys.append((at, pose.get(name, kit_clip.DEFAULTS.get(name)), how))
        keys.sort(key=lambda key: key[0])
        out[name] = keys
    return out


if __name__ == "__main__":
    chans = channels(BEATS)
    kit_clip.make("SamCut1", chans, BEATS[0][0], BEATS[-1][0], [(f, n) for f, _, _, n in BEATS],
                  sheet="sam_v3_cut1", strike=STRIKE, grip=GRIP, preview=False)
