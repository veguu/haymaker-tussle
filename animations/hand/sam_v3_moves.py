"""Samurai: the rest of the moveset, v3 (blueprint design/kits/samurai_moves_blueprint_v1.md; the owner handed me
the director's role for 2026-12-01, so its defaults are the decisions: T is its own two-handed clip, R's left hand
closes over the guard as if on a sheath, the dash cut is its own clip).

Every clip is timed to the game: AnimController.PlaySwing plays a clip at min(strike / windup, 1), so it is slowed to
fit a long windup but NEVER sped up. Each strike frame therefore sits at or before the windup the game passes:
  SamDash       DashPunch, windup 0.04 s (it strikes on arrival)        strike frame 3
  SamRise       Uppercut, 0.18 x the Slayer's 0.7 = 0.126 s              strike frame 8
  SamSlam       the slam, 0.3 s from the start of the dive              strike frame 19
  SamParry      Counter, 0.06 s                                          strike frame 4
  SamSlash      R, the special's 0.24 s startup                          strike frame 15
  SamBlinkTell  T's tell, the 0.18 s startup (no hit; it coils)          strike frame 11 (end of the coil)
  SamBlinkCut   T's arrival, 0.04 s                                      strike frame 3

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_moves.py -- block [Clip]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_block import BLOCK  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import DOWN, READY, SIDE, channels  # noqa: E402

TUCK = (-0.8, 3.2, 0.8)
STANCE_FEET = dict(l_foot=READY["l_foot"], r_foot=READY["r_foot"])

# --- DASH CUT (rung 2): a level waist-height sweep right to left, carried by the dash, the body leaning in.
D_START = dict(READY, turn=-30, lean=22, hips=(0, -0.3, 0.3), hilt=(1.4, 2.7, 0.3), blade=(0.9, 0.0, -0.4),
               l_hand=(-0.1, 2.85, 1.75))
D_PASS = dict(D_START, turn=-18, hilt=(1.25, 2.72, 0.75), blade=(0.88, 0.0, 0.1))
D_CROSS = dict(D_START, turn=12, lean=23, hilt=(0.2, 2.7, 1.8), blade=(-0.3, -0.03, 0.95), l_hand=(-0.6, 2.7, 1.5))
D_END = dict(D_START, turn=45, lean=24, hips=(-0.05, -0.32, 0.4), hilt=(-1.5, 2.55, 0.9), r_from=(-0.55, -0.2, 0.2),
             blade=(-0.9, 0.0, -0.4), l_hand=TUCK, l_foot=(-0.6, 0, 1.6, -5))
D_CARRY = dict(D_END, turn=50, hilt=(-1.6, 2.5, 0.7), r_from=(-0.6, -0.22, 0.15), blade=(-0.85, -0.08, -0.5))
D_UP = dict(D_END, turn=34, lean=10, hips=(-0.04, -0.24, 0.2), hilt=(-1.3, 2.65, 0.9), r_from=(-0.48, -0.15, 0.2),
            blade=(-0.9, 0.0, -0.4))

# --- UPPERCUT (rung 2): one hand, from beside the right knee straight up past the right shoulder (ending
# high on the LEFT dragged the arm across the face from the front; straight up also reads apart from the M1s).
R_DIP = dict(READY, turn=-30, lean=10, hips=(0, -0.42, 0), hilt=(1.2, 1.95, 0.6), blade=(0.45, -0.36, -0.82),
             l_hand=(-0.2, 2.8, 1.5))
R_PASS = dict(R_DIP, turn=-20, lean=8, hips=(0, -0.36, 0.06), hilt=(1.15, 2.2, 0.9), blade=(0.55, -0.32, 0.4))
R_CROSS = dict(R_DIP, turn=0, lean=1, hips=(0, -0.16, 0.15), hilt=(0.55, 3.2, 1.6), blade=(0.08, 0.25, 0.96),
               l_hand=(-0.7, 2.75, 1.2))  # rising THROUGH the target's chest (2026-12-02), not past its chin
R_END = dict(R_DIP, turn=-10, lean=-4, hips=(0, -0.14, 0.12), hilt=(0.75, 4.1, 0.85), r_from=(0, 0, 0),
             blade=(0.25, 0.95, -0.15), l_hand=(-1.2, 2.55, 0.7))
R_HOLD = dict(R_END, turn=-8, lean=-2, hilt=(0.75, 4.0, 0.85), blade=(0.28, 0.92, -0.2))
R_LOWER = dict(DOWN, turn=8, hilt=(0.1, 2.7, 1.1), r_from=(0, 0, 0), blade=(-0.25, -0.3, 0.9))

# --- SLAM (rung 3): raised in the air, a downward cut in front ending down and out to the RIGHT (straight ahead
# it hid behind the body from the game camera), a heavy landing crouch.
AIR_FEET = dict(l_foot=(-0.6, 0.45, 0.85, -5), r_foot=(0.7, 0.35, -0.65, 30))
S_AIR = dict(READY, **AIR_FEET, turn=-20, lean=8, hips=(0, -0.2, 0), hilt=(1.1, 4.4, 0.5), blade=(0.3, 0.8, -0.5),
             l_hand=(-1.9, 3.2, 0.5))
S_TIP = dict(S_AIR, turn=-5, lean=26, hilt=(0.6, 4.4, 0.9), blade=(0.15, 0.95, 0.15), l_hand=(-1.8, 3.0, 0.8))
S_TIP_HELD = dict(S_TIP, lean=24, hilt=(0.6, 4.45, 0.85), blade=(0.14, 0.97, 0.1))  # held up, then ONE frame down
# The strike frame is the blade going down THROUGH the target's chest (2026-12-02: it was already down and out to
# the right, in front of the target); the landing carries it on down to the right.
S_CROSS = dict(S_AIR, turn=0, lean=22, hips=(0, -0.25, 0.15), hilt=(0.5, 3.4, 1.6), blade=(0.15, -0.2, 0.97),
               l_hand=(-1.0, 2.6, 1.5), l_foot=(-0.6, 0.1, 1.3, -5), r_foot=(0.8, 0.1, -0.9, 32))
LAND_FEET = dict(l_foot=(-0.65, 0, 1.55, -5), r_foot=(0.85, 0, -1.25, 35))
S_LAND = dict(S_CROSS, **LAND_FEET, lean=24, hips=(0, -0.85, 0.2), hilt=(0.95, 2.1, 1.3),
              blade=(0.78, -0.33, 0.53), l_hand=(-0.85, 1.75, 1.0))
S_HOLD = dict(S_LAND, lean=22, hips=(0, -0.8, 0.18), hilt=(0.95, 2.15, 1.27), blade=(0.78, -0.3, 0.55))
S_RISE = dict(DOWN, **LAND_FEET, hips=(0, -0.4, 0.1))

# --- COUNTER (rung 1-2): from the block, the blade snaps out FORWARD through the attacker's chest (the counter
# sends the hit back at them; 2026-12-02, it used to flick up beside the body and never reach them), then on up to
# the right where it catches; the body barely moves.
P_OUT = dict(BLOCK, turn=-14, lean=4, hilt=(1.5, 3.25, 1.35), blade=(0.62, 0.75, 0.22), edge=(0.7, 0, 0.7),
             l_free=1.0, l_hand=(-0.5, 2.85, 1.35))
P_FLICK = dict(P_OUT, turn=-8, lean=5, hilt=(0.6, 3.2, 1.7), blade=(0.12, 0.1, 0.99), edge=(1, 0, 0))
P_CATCH = dict(P_OUT, turn=-15, hilt=(1.52, 3.28, 1.3), blade=(0.6, 0.77, 0.2))
P_SAG = dict(P_OUT, turn=-10, lean=6, hilt=(1.4, 2.95, 1.35), blade=(0.5, 0.45, 0.6))

# --- R, SLASH (rung 4): the draw cut. Sunk low and wound left, the sword drawn in at the left hip with the left
# hand closed over the guard (there is no sheath model), then one level release out to the right at chest height,
# the arms flung apart, a long held finish.
WIDE = dict(l_foot=(-0.8, 0, 1.6, -12), r_foot=(1.0, 0, -1.3, 40))
L_DRAW = dict(READY, **WIDE, turn=55, lean=12, hips=(0.05, -0.6, -0.05), hilt=(-0.75, 2.3, 0.45),
              r_from=(-0.45, -0.25, 0.2), blade=(-0.15, 0.02, -0.99), l_hand=(-0.65, 2.3, 0.75), head=(4, 0))
L_HELD = dict(L_DRAW, turn=58, hips=(0.05, -0.63, -0.07), hilt=(-0.78, 2.28, 0.4))
L_PASS = dict(L_DRAW, turn=48, hips=(0.04, -0.58, 0.0), hilt=(-0.68, 2.4, 0.62), r_from=(-0.38, -0.2, 0.18),
              blade=(-0.8, 0.0, -0.6), l_hand=(-0.8, 2.4, 0.8))
L_CROSS = dict(L_DRAW, turn=-5, hips=(0.02, -0.42, 0.3), hilt=(0.2, 3.1, 1.85), r_from=(0, 0, 0),
               blade=(0.25, 0.0, 0.97), l_hand=(-1.6, 2.9, -0.1), l_foot=(-0.8, 0, 1.9, -12))
L_END = dict(L_CROSS, turn=-40, lean=10, hips=(0.05, -0.4, 0.35), hilt=(1.9, 3.2, 0.9), blade=(0.96, 0.0, -0.25),
             l_hand=(-1.7, 3.05, -0.3))
L_HOLD = dict(L_END, turn=-42, hilt=(1.92, 3.18, 0.86), blade=(0.96, -0.02, -0.27), l_hand=(-1.65, 3.0, -0.28))
L_UP = dict(READY, turn=-30, hips=(0.02, -0.25, 0.15), hilt=(1.5, 2.6, 0.5), blade=(0.8, -0.25, -0.55),
            l_hand=(-0.4, 2.45, 1.5), l_foot=(-0.8, 0, 1.9, -12), r_foot=WIDE["r_foot"])

# --- T, BLINK CUT (rung 4): the one TWO-handed attack. The tell coils low on the LEFT, both hands on the hilt;
# at the arrival both drive the sword up across the body to high on the right. Two hands are laid side by side
# (kit_clip l_beside), never through each other.
TWO = dict(l_free=0.0, l_grip=0.5)
B_COIL = dict(READY, **TWO, **WIDE, turn=22, lean=14, hips=(0, -0.55, 0), hilt=(-0.7, 2.1, 1.0),
              r_from=(-0.35, -0.2, 0.15), l_beside=0.3, blade=(-0.45, -0.3, -0.85), head=(5, 0))
B_COILED = dict(B_COIL, turn=24, hips=(0, -0.57, -0.02))
B_CROSS = dict(B_COIL, turn=-10, lean=6, hips=(0, -0.3, 0.2), hilt=(0.2, 3.1, 1.6), r_from=(0, 0, 0),
               blade=(0.22, 0.25, 0.94))  # through the chest (2026-12-02)
B_END = dict(B_COIL, turn=-50, lean=-3, hips=(0.02, -0.12, 0.2), hilt=(1.25, 3.6, 1.0), r_from=(0, 0, 0), l_beside=0.3,
             blade=(0.42, 0.9, -0.1), r_foot=(0.85, 0.3, -1.0, 35))
B_HOLD = dict(B_END, turn=-48, lean=-1, hilt=(1.23, 3.55, 1.0), blade=(0.45, 0.87, -0.15), r_foot=(0.85, 0, -1.1, 35))
B_LET = dict(B_HOLD, l_free=1.0, l_hand=(-0.2, 2.6, 1.5), hilt=(1.3, 3.4, 0.6), blade=(0.7, 0.4, -0.55),
             **STANCE_FEET)

CLIPS = {
    "SamDash": (3, [(1, D_START, "io", "START"), (2, D_PASS, "lin", "PASS"), (3, D_CROSS, "lin", "CROSS"),
                    (6, D_END, "out2", "END"), (10, D_CARRY, "out2", "CARRY"), (20, D_UP, "io", "UP"),
                    (30, DOWN, "io", "DOWN"), (35, SIDE, "lin", "SIDE"), (42, READY, "out2", "HOME")]),
    "SamRise": (8, [(1, READY, "io", "READY"), (5, R_DIP, "out2", "DIP"), (7, R_PASS, "in2", "PASS"),
                    (8, R_CROSS, "lin", "CROSS"), (11, R_END, "out2", "END"), (19, R_HOLD, "io", "HOLD"),
                    (31, R_LOWER, "io", "LOWER"), (37, SIDE, "lin", "SIDE"), (45, READY, "out2", "HOME")]),
    "SamSlam": (19, [(1, S_AIR, "io", "AIR"), (12, S_TIP, "io", "TIP"), (18, S_TIP_HELD, "io", "HELD"), (19, S_CROSS, "lin", "CROSS"),
                     (22, S_LAND, "out2", "LAND"), (31, S_HOLD, "io", "HOLD"), (44, S_RISE, "io", "RISE"),
                     (50, SIDE, "lin", "SIDE"), (57, READY, "out2", "HOME")]),
    "SamParry": (4, [(1, BLOCK, "io", "BLOCK"), (4, P_FLICK, "in2", "CROSS"), (8, P_CATCH, "out2", "CATCH"),
                     (12, P_CATCH, "lin", "HOLD"), (20, P_SAG, "io", "SAG"), (30, BLOCK, "io", "BLOCK")]),
    "SamSlash": (15, [(1, READY, "io", "READY"), (10, L_DRAW, "out2", "DRAW"), (13, L_HELD, "io", "HELD"),
                      (14, L_PASS, "in2", "PASS"), (15, L_CROSS, "lin", "CROSS"), (17, L_END, "out2", "END"),
                      (29, L_HOLD, "io", "HOLD"), (36, dict(L_HOLD, turn=-36, l_hand=(-1.55, 2.2, 0.5)), "io", "DROP"),
                      (44, L_UP, "io", "UP"), (55, READY, "io", "HOME")]),
    "SamBlinkTell": (11, [(1, READY, "io", "READY"), (8, B_COIL, "out2", "COIL"), (11, B_COILED, "io", "HOLD"),
                          (13, B_COILED, "lin", "HELD")]),
    "SamBlinkCut": (3, [(1, B_COILED, "io", "COILED"), (2, dict(B_CROSS, turn=22, hilt=(-0.6, 2.35, 1.0),
                                                                 blade=(-0.85, -0.2, -0.2)), "in2", "PASS"),
                        (3, B_CROSS, "lin", "CROSS"), (6, B_END, "out2", "END"), (14, B_HOLD, "io", "HOLD"),
                        (22, B_LET, "io", "LET GO"), (32, SIDE, "io", "SIDE"), (40, READY, "out2", "HOME")]),
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, (strike, beats) in CLIPS.items():
        if only and name != only:
            continue
        kit_clip.make(name, channels(beats), 1, beats[-1][0], [(f, n) for f, _, _, n in beats],
                      sheet="sam_v3_" + name[3:].lower(), strike=strike, grip=GRIP, views=("zoom", "side", "front"))
