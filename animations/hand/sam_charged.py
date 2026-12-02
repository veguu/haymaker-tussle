# SUPERSEDED 2026-12-01 by the one-handed v3 clips (sam_v3_cut1-4.py, sam_v3_guard.py, sam_v3_charged.py). Its .blend
# outputs were moved to superseded_v2/. Running it again would recreate clips with the same names and stop the exporter.
"""The Samurai's CHARGED M1 (blueprint agreed 2026-11-30): no move of its own. The owner: "its better to not have
a distinct animation, but rather to give the fully charged version just a more powerful version of the regular
slice given that its gonna be a spectrum of charge rather than a binary shift".

Two ENDS of one move, on one clock, which the game blends by the charge (Client/Controllers/AnimController
CHARGE_BLENDS): at no charge the fighter throws SamCharged alone, at a full charge SamChargedFull alone, and
anything between is that share of each. The same blend shapes the pose that waits while M1 is held, so the
wind deepens for as long as the charge builds.

  SamCharged      the plain slash leftwards (hit 1's poses)
  SamChargedFull  the same slash with the whole body: the sword drawn right round behind on the right, a step
                  in, longer arms, and the blade carried far past on the left; a longer settle

Both wait at HOLD (frame 8, the wind) while M1 is held, and strike 5 frames after the release: the game's
charged startup at the Slayer's pace (Config/CombatConfig Timing.Charged.Startup 0.12 s x Windup 0.7).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_charged.py -- block|sheet
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP, KNEE, P  # noqa: E402
from sam_string import DOWN, READY, channels, past, rest  # noqa: E402

HOLD, STRIKE, LAST = 8, 13, 57
WIND, CUT, END = P["1 WIND"], P["1 CUT"], P["1 END"]
FEET = dict(l_foot=(-0.6, 0, 1.15, -5), l_knee=KNEE, r_foot=(0.85, 0, -1.1, 45), l_grip=0.5)
STEP = dict(l_foot=(-0.6, 0, 1.9, -5), l_knee=KNEE, r_foot=(0.8, 0, -0.8, 30), l_grip=0.5)
# The full-power end. The blade passes OUT TO THE SIDE on its way round (DRAG, THROUGH): from pointing behind to
# pointing ahead is half a turn, and without those two the blend between them could go over the head.
F_WIND = dict(FEET, turn=-80, lean=12, bank=4, hips=(0.25, -0.45, -0.35), hilt=(1.35, 3.3, -1.1),
              blade=(0.35, 0.08, -0.95), head=(4, -10))
F_DRAG = dict(FEET, turn=-38, lean=13, bank=2, hips=(0.14, -0.43, 0.05), hilt=(1.25, 3.3, 0.45),
              blade=(0.95, 0.03, 0.3), head=(4, -5), l_foot=(-0.6, 0.2, 1.45, -5))
F_CUT = dict(STEP, turn=5, lean=14, hips=(0.0, -0.4, 0.5), hilt=(0.1, 3.35, 1.9), blade=(-0.1, 0, 1),
             head=(4, 0), l_foot=(-0.6, 0.08, 1.8, -5), r_foot=(0.85, 0, -1.1, 45))
F_THROUGH = dict(STEP, turn=42, lean=15, bank=-2, hips=(-0.08, -0.41, 0.65), hilt=(-1.1, 3.33, 1.3),
                 blade=(-0.98, 0, 0.15), head=(4, 6))
F_END = dict(STEP, turn=75, lean=16, bank=-4, hips=(-0.15, -0.42, 0.75), hilt=(-1.7, 3.3, 0.35),
             blade=(-0.35, 0.0, -0.95), head=(4, 14))
F_PAST = dict(F_END, turn=86, hilt=(-1.58, 3.26, 0.08), blade=(-0.12, -0.02, -1.0))
CLIPS = {
    "SamCharged": [(1, READY, "io"), (HOLD, WIND, "out2"), (STRIKE, CUT, "in3"), (STRIKE + 2, END, "lin"),
                   (STRIKE + 5, past(END), "out2"), (STRIKE + 9, END, "io"), (STRIKE + 21, rest(END), "io"),
                   (STRIKE + 30, rest(END, 0.15), "lin"), (STRIKE + 37, DOWN, "in2"), (LAST, READY, "out2")],
    "SamChargedFull": [(1, READY, "io"), (HOLD, F_WIND, "out2"), (STRIKE - 1, F_DRAG, "in3"), (STRIKE, F_CUT, "lin"),
                       (STRIKE + 1, F_THROUGH, "lin"), (STRIKE + 3, F_END, "lin"), (STRIKE + 7, F_PAST, "out2"),
                       (STRIKE + 14, F_END, "io"), (STRIKE + 27, rest(F_END), "io"),
                       (STRIKE + 33, rest(F_END, 0.15), "lin"), (STRIKE + 38, DOWN, "in2"), (LAST, READY, "out2")],
}

if __name__ == "__main__":
    for name, beats in CLIPS.items():
        chans, first, last = channels(beats)
        shown = [(HOLD, "HOLD"), (STRIKE - 1, "DRAG"), (STRIKE, "CUT"), (STRIKE + 1, "THROUGH"), (STRIKE + 3, "END"),
                 (STRIKE + 7, "OVER")]
        kit_clip.make(name, chans, first, last, shown, sheet=name.lower(), strike=STRIKE, grip=GRIP,
                      views=("zoom", "side", "front"))
