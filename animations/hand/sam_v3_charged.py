"""Samurai CHARGED M1 v3: SamCharged and SamChargedFull, the two ends of one move that the game blends by the charge
(Client/Controllers/AnimController CHARGE_BLENDS: no charge = SamCharged alone, full = SamChargedFull alone).

The director: "its better to not have a distinct animation, but rather to give the fully charged version just a more
powerful version of the regular slice given that its gonna be a spectrum of charge rather than a binary shift".
So both are v3 HIT 1 (sam_v3_hit1 / sam_v3_cut1), one-handed:
  SamCharged      hit 1 itself, on the charged clock
  SamChargedFull  the same slash one rung up (vault Guide 2, size ladder rung 2: "the last hit of a string, a
                  charged hit: turns and leans, reaches further, a short step"): wound further, a little higher,
                  a half-stud step in, the arm reaching further, the blade carried further, a longer settle.
                  Not a new shape: blended halfway it must still look like hit 1.

THE CHARGED CLOCK (AnimController: both wait at 7/60 s, frame 8, while M1 is held; Config/CombatConfig: the
charged startup 0.12 s x the Slayer's 0.7 windup = 5 frames): wind on frame 8 (held), the cut on frame 13. Both
clips share their key frames up to the strike so the blend never pulls two motions apart.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_charged.py -- block|video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import CHAMBER, CROSS, DOWN, PASS, READY, SIDE, WAIT, channels  # noqa: E402
from sam_v3_hit1 import POSES  # noqa: E402

P = dict(POSES)
LIFT, END, CARRY, SETTLE = P["LIFT"], P["END"], P["CARRY"], P["SETTLE"]
HOLD, STRIKE = 8, 13

F_STEP = (-0.6, 0, 1.75, -5)  # the front foot half a stud in
F_DRAG = (0.8, 0, -0.72, 32)  # the back foot drawn up after it
F_LIFT = dict(LIFT, turn=-60, lean=6, hips=(0.1, -0.3, -0.1), hilt=(1.3, 3.6, 0.2), blade=(0.72, 0.4, -0.56),
              l_hand=(-0.2, 2.6, 1.7))
F_PASS = dict(PASS, turn=-22, lean=9, hips=(0.03, -0.29, 0.2), hilt=(1.15, 3.45, 1.1), blade=(0.72, 0.22, 0.4),
              l_hand=(-0.45, 2.75, 1.45), l_foot=(-0.6, 0.15, 1.5, -5))
F_CROSS = dict(CROSS, turn=5, lean=11, hips=(0, -0.3, 0.45), hilt=(0.2, 3.2, 2.05), l_hand=(-0.85, 2.85, 1.5),
               l_foot=F_STEP)
F_END = dict(END, turn=50, lean=12, hips=(-0.08, -0.3, 0.5), hilt=(-1.7, 2.45, 1.0), r_from=(-0.6, -0.2, 0.25),
             blade=(-0.92, -0.1, -0.38), l_foot=F_STEP)
F_CARRY = dict(F_END, turn=58, lean=13, hilt=(-1.8, 2.35, 0.8), r_from=(-0.65, -0.22, 0.2), blade=(-0.8, -0.2, -0.56),
               l_hand=(-0.85, 3.25, 0.75), r_foot=F_DRAG)
F_SETTLE = dict(F_END, turn=52, lean=11, hilt=(-1.72, 2.45, 0.95), blade=(-0.88, -0.12, -0.45), r_foot=F_DRAG)
F_CHAMBER = dict(CHAMBER, hips=(-0.06, -0.26, 0.4), l_foot=F_STEP, r_foot=F_DRAG)
F_WAIT = dict(WAIT, hips=(-0.06, -0.28, 0.4), l_foot=F_STEP, r_foot=F_DRAG)
F_DOWN = dict(DOWN, l_foot=F_STEP, r_foot=F_DRAG)

CLIPS = {
    "SamCharged": [(1, READY, "io", "READY"), (HOLD, LIFT, "out2", "HOLD"), (12, PASS, "in2", "PASS"),
                   (STRIKE, CROSS, "lin", "CROSS"), (15, END, "out2", "END"), (19, CARRY, "out2", "CARRY"),
                   (24, SETTLE, "io", "SETTLE"), (34, CHAMBER, "io", "CHAMBER"), (43, WAIT, "lin", "WAIT"),
                   (50, DOWN, "io", "DOWN"), (54, SIDE, "lin", "SIDE"), (58, READY, "out2", "HOME")],
    "SamChargedFull": [(1, READY, "io", "READY"), (HOLD, F_LIFT, "out2", "HOLD"), (12, F_PASS, "in2", "PASS"),
                       (STRIKE, F_CROSS, "lin", "CROSS"), (15, F_END, "out2", "END"), (21, F_CARRY, "out2", "CARRY"),
                       (28, F_SETTLE, "io", "SETTLE"), (36, F_CHAMBER, "io", "CHAMBER"), (44, F_WAIT, "lin", "WAIT"),
                       (50, F_DOWN, "io", "DOWN"), (54, SIDE, "lin", "SIDE"), (58, READY, "out2", "HOME")],
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, beats in CLIPS.items():
        if only and name != only:
            continue
        kit_clip.make(name, channels(beats), 1, beats[-1][0], [(f, n) for f, _, _, n in beats],
                      sheet=name.lower() + "_v3", strike=STRIKE, grip=GRIP, views=("zoom", "side", "front"))
