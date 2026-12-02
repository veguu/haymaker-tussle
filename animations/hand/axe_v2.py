"""Greataxe (Berserker) v2: the stance, the four-hit string and the R chop (blueprint design/kits/greataxe_string_blueprint_v1.md,
decided 2026-12-01 under the owner's delegation). Replaces the v1 clips (axe_cuts.py, axe_guard.py) rejected on 2026-11-30.

Two hands on the haft for every attack, about 1.2 studs apart along it (l_grip), so the arms never overlap; the axe
is an ANIMATED piece now (KitWeapons Animated, a Motor6D like the katana), so the clips turn it freely.

THE CLOCK (Config/CombatConfig, the Berserker: Windup 1.5, Cooldown 1.45), 60 frames a second. PlaySwing never speeds a
clip up, so every strike frame sits at or before its windup:
  AxeCut1-3  plain hits: 0.1 x 1.5 = 0.15 s, strike frame 10; the next may start at strike + 16 (frame 26)
  AxeCut4    the driving swing: 0.18 x 1.5 = 0.27 s, strike frame 17; ALSO the charged M1 (held at 10/60 s,
             frame 11, AnimController) and the uppercut (0.18 x 1.5 = 0.27 s)
  AxeChop    R: the special's 0.43 s startup, strike frame 26 (the slam borrows it: 0.3 s, it plays at full speed)
  AxeGuard   the stance loop: the axe on the right shoulder

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/axe_v2.py -- block [Clip]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_v3_cut1 import channels  # noqa: E402

GRIP = 1.7  # the hand's point up the axe model (design/kits/weapons.py greataxe: 5.9 studs, the head at the top)
WEAPON = dict(weapon="greataxe_axe", grip=GRIP, part="HT_Weapon_GreataxeAxe")
FEET = dict(l_foot=(-0.75, 0, 1.2, -10), l_knee=(0, 0.15, 0.6), r_foot=(0.95, 0, -1.1, 38), r_knee=(0.05, 0, -0.1))
TWO = dict(l_free=0.0, l_grip=1.2, l_beside=0.3)

# THE STANCE: heavy and patient. The haft rests over the right shoulder, the head behind and above it where the game
# camera sees it; the right hand at the chest; the left hand loose. One hand (two only for attacks).
READY = dict(FEET, turn=-20, lean=5, hips=(0, -0.3, 0), hilt=(0.8, 2.85, 0.9), blade=(0.12, 0.55, -0.83),
             l_free=1.0, l_hand=(-0.9, 2.35, 0.7), head=(2, 0))
BREATH = dict(READY, lean=6.5, hips=(0, -0.35, 0), hilt=(0.8, 2.8, 0.92), l_hand=(-0.92, 2.3, 0.72))

# HIT 1, the chop off the shoulder (REMADE 2026-12-02: the haft check shoved the axe about a stud and never reached
# the target, the owner: "some of them barely move like the axe"). Both hands tip the axe upright off the shoulder
# rest (the small wind-up), bring it over and down through the target's chest (frame 10, the head biting in at 4
# studs), follow through low, then rise to the raised-right chamber hit 2 starts from.
H1_LIFT = dict(READY, **TWO, turn=-25, lean=4, hilt=(0.75, 3.3, 0.8), blade=(0.2, 0.95, -0.2), edge=(0, 0, 1))
H1_PASS = dict(H1_LIFT, turn=-18, lean=6, hilt=(0.65, 3.45, 1.3), blade=(0.15, 0.75, 0.65))
H1_HIT = dict(H1_LIFT, turn=-10, lean=9, hips=(0, -0.32, 0.2), hilt=(0.55, 3.3, 1.7), blade=(0.1, -0.1, 0.99),
              edge=(0, -1, 0))
# The follow-through carries down and OUT TO THE RIGHT: straight ahead it hides behind the body from the game camera.
H1_OVER = dict(H1_HIT, turn=-16, lean=11, hips=(0, -0.36, 0.22), hilt=(0.75, 2.95, 1.6), blade=(0.5, -0.5, 0.71))
H1_SETTLE = dict(H1_HIT, turn=-18, lean=10, hilt=(0.8, 3.0, 1.45), blade=(0.5, -0.35, 0.79))
H1_RISE = dict(H1_HIT, turn=-22, lean=8, hilt=(0.75, 3.3, 1.45), blade=(0.3, 0.55, 0.78), edge=(0, 0, 1))  # out in front on the way up: the left arm never folds into its shoulder
# Hit 2 starts here: the axe raised on the right for the "/".
CH1 = dict(H1_HIT, turn=-35, lean=7, hips=(0, -0.3, 0.1), hilt=(0.9, 3.6, 0.6), blade=(0.45, 0.75, -0.5),
           edge=(-0.6, -0.6, 0.3))

# HIT 2, the short diagonal "/": from high right down across to low left; the shoulders counter-rotate past the hips.
H2_HELD = dict(CH1, turn=-40, hilt=(0.95, 3.65, 0.5), blade=(0.4, 0.78, -0.48))
H2_PASS = dict(CH1, turn=-15, hilt=(0.8, 3.4, 1.2), blade=(0.6, 0.6, 0.5))
H2_HIT = dict(CH1, turn=10, lean=10, hips=(0, -0.33, 0.2), hilt=(0.0, 3.0, 1.75), blade=(-0.45, 0.05, 0.9),
              edge=(-0.7, -0.7, 0))
H2_END = dict(H2_HIT, turn=40, lean=12, hips=(-0.05, -0.36, 0.22), hilt=(-1.1, 2.45, 1.1), r_from=(-0.4, -0.15, 0.2),
              blade=(-0.75, -0.42, -0.45))
H2_CARRY = dict(H2_END, turn=46, hilt=(-1.2, 2.35, 0.95), blade=(-0.7, -0.48, -0.52), r_foot=(0.85, 0, -0.8, 35))
H2_SETTLE = dict(H2_CARRY, turn=43, hilt=(-1.15, 2.42, 1.0), blade=(-0.74, -0.42, -0.5))
CH2 = dict(H2_SETTLE, turn=44, hilt=(-1.15, 2.5, 0.95), blade=(-0.8, -0.3, -0.5))  # the head is double: the same edge cuts back

# HIT 3, the returning "\": from low left back up across and out to the right, lifting a little.
H3_HELD = dict(CH2, turn=47, hilt=(-1.2, 2.5, 0.88), blade=(-0.76, -0.35, -0.55))
H3_PASS = dict(CH2, turn=28, hilt=(-0.85, 2.75, 1.3), blade=(-0.65, -0.15, 0.55))
H3_HIT = dict(CH2, turn=0, lean=10, hips=(0, -0.33, 0.25), hilt=(0.15, 3.1, 1.95), r_from=(0, 0, 0),
              blade=(0.3, 0.2, 0.93), l_grip=0.85)  # through the target's chest, not past its right side
H3_END = dict(H3_HIT, turn=-40, lean=11, hips=(0.05, -0.34, 0.25), hilt=(1.3, 3.35, 0.95), blade=(0.85, 0.35, -0.38),
              l_grip=0.6, l_beside=0.3)  # the left hand nearer the right: it never folds into its own shoulder
H3_CARRY = dict(H3_END, turn=-46, hilt=(1.4, 3.4, 0.8), blade=(0.82, 0.42, -0.4))
H3_SETTLE = dict(H3_END, turn=-43, hilt=(1.35, 3.35, 0.88), blade=(0.85, 0.36, -0.4))

# HIT 4, the driving swing (rung 2; also the charged M1 and the uppercut): wound far back on the right behind the
# body, a step in, a wide level sweep at waist height round to the left, carried far and held low.
H4_WIND = dict(READY, **dict(TWO, l_grip=1.55, l_beside=0.0), turn=-75, lean=8, hips=(0.1, -0.42, -0.15), hilt=(1.6, 2.85, -0.6), blade=(0.5, 0.15, -0.85),
               edge=(-0.85, 0, 0.5), head=(3, 0))
H4_HELD = dict(H4_WIND, turn=-78, l_grip=1.55, hips=(0.1, -0.44, -0.17), hilt=(1.62, 2.83, -0.65))
H4_PASS = dict(H4_WIND, l_grip=1.0, l_beside=0.3, turn=-40, lean=10, hips=(0.05, -0.42, 0.15), hilt=(1.4, 2.8, 0.8), blade=(0.95, 0.0, 0.25),
               l_foot=(-0.75, 0.15, 1.5, -10))
H4_HIT = dict(H4_WIND, l_grip=1.2, l_beside=0.3, turn=0, lean=12, hips=(0, -0.4, 0.45), hilt=(0.1, 2.7, 1.9), blade=(-0.2, -0.02, 0.98),
              edge=(-1, 0, 0), l_foot=(-0.75, 0, 1.75, -10))
H4_END = dict(H4_HIT, turn=60, lean=14, hips=(-0.1, -0.45, 0.55), hilt=(-1.7, 2.5, 0.9), r_from=(-0.6, -0.2, 0.2),
              blade=(-0.95, -0.05, -0.3))
H4_CARRY = dict(H4_END, turn=70, lean=15, hilt=(-1.8, 2.4, 0.6), r_from=(-0.65, -0.22, 0.15), blade=(-0.82, -0.12, -0.55),
                r_foot=(0.85, 0, -0.75, 35))
H4_HOLD = dict(H4_CARRY, turn=66, lean=14, hilt=(-1.75, 2.42, 0.68), blade=(-0.85, -0.1, -0.5))
H4_LOWER = dict(READY, turn=-5, hips=(0, -0.32, 0.3), hilt=(0.5, 2.6, 1.2), blade=(-0.2, 0.3, 0.93),
                l_hand=(-0.7, 2.4, 1.0), l_foot=(-0.75, 0, 1.75, -10), r_foot=(0.85, 0, -0.75, 35))

# R, THE CHOP (rung 4): lifted into a readable overhead hold, held, brought straight down into the ground in front,
# the body folding over it; then a visible heave to free it.
C_RAISE = dict(READY, **TWO, turn=-5, lean=-4, hips=(0, -0.25, 0), hilt=(0.3, 4.55, 0.25), blade=(0.05, 0.6, -0.8),
               edge=(0, 0, 1), head=(4, 0))
C_HOLD = dict(C_RAISE, lean=-5, hilt=(0.3, 4.65, 0.15), blade=(0.05, 0.55, -0.83))
C_PASS = dict(C_RAISE, lean=4, hips=(0, -0.32, 0.08), hilt=(0.3, 4.5, 0.75), blade=(0.05, 0.85, 0.3))
# The strike frame is the head going THROUGH the target's chest (2026-12-02: it used to be the ground impact, in
# front of the target); the floor comes two frames later.
C_HIT = dict(C_RAISE, lean=18, hips=(0, -0.42, 0.25), hilt=(0.5, 3.3, 1.6), blade=(0.12, -0.15, 0.98), edge=(0, -1, 0),
             l_foot=(-0.75, 0, 1.55, -10))
C_STUCK = dict(C_HIT, lean=34, hips=(0, -0.72, 0.35), hilt=(0.85, 2.35, 1.85), blade=(0.55, -0.55, 0.63))  # right of centre: seen past the body
C_STUCK2 = dict(C_STUCK, lean=33, hips=(0, -0.7, 0.33))
C_HEAVE = dict(C_STUCK, lean=12, hips=(0, -0.5, 0.05), hilt=(0.3, 2.95, 1.45), blade=(0.05, 0.1, 0.99))


# UPPERCUT, the axe-head scoop (rung 2; the owner's prompt: "Uppercut is a rising axe-head scoop"). The Berserker's
# uppercut windup is 0.18 x 1.5 = 0.27 s: strike frame 17. The head drops low behind on the right, the body dips,
# then the axe scoops up through the front and finishes high above the head, the body rising onto it.
U_DIP = dict(READY, **TWO, turn=-45, lean=14, hips=(0.05, -0.55, -0.05), hilt=(1.15, 2.0, 0.2), blade=(0.35, -0.42, -0.84),
             edge=(0, 0, 1), head=(4, 0))
U_HELD = dict(U_DIP, turn=-48, hips=(0.05, -0.57, -0.07), hilt=(1.17, 1.97, 0.15))
U_PASS = dict(U_DIP, turn=-35, lean=12, hips=(0.04, -0.52, 0.02), hilt=(1.1, 2.05, 0.6), blade=(0.45, -0.4, 0.35))
U_HIT = dict(U_DIP, turn=-5, lean=2, hips=(0, -0.28, 0.25), hilt=(0.4, 3.0, 1.75), blade=(0.1, 0.35, 0.93), edge=(0, 1, 0))  # rising through the chest
U_END = dict(U_HIT, turn=-5, lean=-6, hips=(0, -0.2, 0.2), hilt=(0.8, 4.1, 0.95), blade=(0.15, 0.95, 0.25))  # right of the head
U_HOLD = dict(U_END, lean=-5, hilt=(0.8, 4.03, 0.98), blade=(0.16, 0.93, 0.3))
U_LOWER = dict(H4_LOWER, l_foot=FEET["l_foot"], r_foot=FEET["r_foot"])

# DASH CUT, the shoulder-led advancing cleave (rung 2; "Dash punch is a shoulder-led advancing cleave"): the game
# swings it on arrival with a 0.04 s windup, so the strike is frame 3. Leaning into the dash, the right shoulder
# first, the axe held back low on the right, one level cleave across the waist to the left.
D_START = dict(READY, **TWO, turn=-40, lean=22, hips=(0.05, -0.4, 0.3), hilt=(1.45, 2.6, 0.2), blade=(0.85, 0.05, -0.5),
               edge=(-0.5, 0, 0.85), head=(3, 0))
D_PASS = dict(D_START, turn=-25, hilt=(1.45, 2.6, 0.7), blade=(0.95, 0.02, -0.1))
D_HIT = dict(D_START, turn=5, lean=24, hips=(0, -0.42, 0.5), hilt=(0.1, 2.6, 1.9), blade=(-0.25, -0.02, 0.97),
             edge=(-1, 0, 0))
D_END = dict(D_HIT, turn=55, lean=24, hips=(-0.08, -0.44, 0.6), hilt=(-1.65, 2.5, 0.85), r_from=(-0.6, -0.2, 0.2),
             blade=(-0.95, -0.05, -0.3))
D_CARRY = dict(D_END, turn=62, hilt=(-1.75, 2.42, 0.6), r_from=(-0.65, -0.22, 0.15), blade=(-0.85, -0.1, -0.5))
D_UP = dict(D_CARRY, turn=40, lean=10, hips=(-0.05, -0.32, 0.25), hilt=(-1.4, 2.6, 0.85), r_from=(-0.5, -0.15, 0.2),
            blade=(-0.9, -0.05, -0.42))

# SLAM, blade-down with both arms absorbing the landing (rung 3): the game swings it at the start of the dive with a
# 0.3 s windup, so the strike is frame 19. Overhead in the air, the head comes over and down in front (a little
# right of centre, so the game camera sees it), and the landing folds the body and bends both arms.
AIR = dict(l_foot=(-0.75, 0.45, 0.9, -10), r_foot=(0.85, 0.35, -0.7, 35))
S_AIR = dict(C_RAISE, **AIR)
S_TIP = dict(C_RAISE, **AIR, lean=18, hilt=(0.35, 4.5, 0.75), blade=(0.08, 0.85, 0.3))
S_TIP_HELD = dict(S_TIP, lean=16, hilt=(0.35, 4.55, 0.7), blade=(0.08, 0.88, 0.22))  # held up, then ONE frame down (like the chop)
S_HIT = dict(C_HIT, l_foot=(-0.75, 0.1, 1.4, -10), r_foot=(0.85, 0.1, -0.9, 35), hips=(0, -0.45, 0.3))
S_LAND = dict(C_STUCK, l_foot=(-0.8, 0, 1.55, -10), r_foot=(0.95, 0, -1.25, 38), hips=(0, -0.95, 0.3), lean=30,
              hilt=(0.85, 2.0, 1.65), blade=(0.55, -0.45, 0.7))
S_HOLD = dict(S_LAND, hips=(0, -0.9, 0.28), lean=28)
S_RISE = dict(C_HEAVE, l_foot=(-0.8, 0, 1.55, -10), r_foot=(0.95, 0, -1.25, 38))

# F, THE BLOCK (a hold, looping; 2026-12-02, replacing axe_moves.py's v1 block, which never keyed the axe and so,
# once the axe was animated, showed it at the stance's shoulder rest). The owner's brief: "F braces the shaft
# diagonally across the torso." The approved Samurai block's rules (sam_block.py): the weapon a bar in front of the
# chest, the two hands apart so each arm stays on its own side, sunk a little, chin tucked, a slow breath. It is hit
# 1's haft check held close: the butt low at the left hip, the head up past the right shoulder (clear of the
# fighter's head and seen by the game camera), the edge toward the enemy. Calm legs, as on every hold.
B_HOLD = dict(READY, **TWO, turn=-12, lean=6, hips=(0, -0.32, -0.05), hilt=(0.6, 3.05, 1.25), blade=(0.65, 0.72, 0.12),
              edge=(0, 0, 1), head=(7, 0), head_off=(0, -0.04, 0.08))
B_BREATH = dict(B_HOLD, lean=7.3, hips=(0, -0.37, -0.07), hilt=(0.6, 3.0, 1.22), blade=(0.64, 0.73, 0.13))
# THE BLOCK ROCK (a blocked hit; design/kits/block_rock_blueprint_v1.md): "A block rocks the weapon and shoulders
# together." The haft is knocked back toward the chest and up as one piece with both hands, the axe head knocked back a
# few degrees, the shoulders rocking back, the head ducking; a give, a small rebound past the block, settled by frame 20.
R_IMPACT = dict(B_HOLD, turn=-16, lean=0, hips=(0, -0.37, -0.1), hilt=(0.6, 3.15, 0.9), blade=(0.6, 0.78, 0.02),
                head=(11, 0))
R_GIVE = dict(R_IMPACT, lean=-1, hips=(0, -0.38, -0.12), hilt=(0.6, 3.17, 0.8), blade=(0.58, 0.8, -0.03))
R_REBOUND = dict(B_HOLD, turn=-11, lean=8, hips=(0, -0.33, -0.03), hilt=(0.6, 3.03, 1.37), blade=(0.66, 0.71, 0.16))

CLIPS = {
    "AxeGuard": (None, [(1, READY, "io", "READY"), (49, BREATH, "io", "BREATH"), (97, READY, "io", "READY")]),
    "AxeBlock": (None, [(1, B_HOLD, "io", "BLOCK"), (25, B_BREATH, "io", "BREATH"), (49, B_HOLD, "io", "BLOCK")]),
    "AxeBlockRock": (None, [(1, B_HOLD, "io", "BLOCK"), (3, R_IMPACT, "out2", "IMPACT"), (7, R_GIVE, "io", "GIVE"),
                            (12, R_REBOUND, "io", "REBOUND"), (20, B_HOLD, "io", "SETTLED")]),
    "AxeCut1": (10, [(1, READY, "io", "READY"), (6, H1_LIFT, "out2", "LIFT"), (9, H1_PASS, "in2", "PASS"),
                     (10, H1_HIT, "lin", "CROSS"), (12, H1_OVER, "out2", "OVER"), (18, H1_SETTLE, "io", "SETTLE"),
                     (22, H1_RISE, "io", "RISE"), (26, CH1, "io", "CHAMBER"), (36, CH1, "lin", "WAIT"), (52, READY, "io", "HOME")]),
    "AxeCut2": (10, [(1, CH1, "io", "START"), (8, H2_HELD, "io", "HELD"), (9, H2_PASS, "in2", "PASS"),
                     (10, H2_HIT, "lin", "CROSS"), (12, H2_END, "out2", "END"), (17, H2_CARRY, "out2", "CARRY"),
                     (22, H2_SETTLE, "io", "SETTLE"), (26, CH2, "io", "CHAMBER"), (36, CH2, "lin", "WAIT"),
                     (46, H4_LOWER, "io", "LOWER"), (56, READY, "io", "HOME")]),
    "AxeCut3": (10, [(1, CH2, "io", "START"), (8, H3_HELD, "io", "HELD"), (9, H3_PASS, "in2", "PASS"),
                     (10, H3_HIT, "lin", "CROSS"), (12, H3_END, "out2", "END"), (17, H3_CARRY, "out2", "CARRY"),
                     (22, H3_SETTLE, "io", "SETTLE"), (36, H3_SETTLE, "lin", "WAIT"),
                     (44, dict(H3_SETTLE, turn=-36, l_free=1.0, l_hand=(-0.45, 2.05, 1.7), l_from=(-0.15, 0, -0.2)), "io", "LET GO"), (52, READY, "io", "HOME")]),
    "AxeCut4": (17, [(1, READY, "io", "READY"), (5, dict(READY, turn=-45, l_hand=(-0.2, 2.1, 1.45)), "io", "REACH"),
                     (11, H4_WIND, "out2", "HOLD"), (15, H4_HELD, "io", "HELD"),
                     (16, H4_PASS, "in2", "PASS"), (17, H4_HIT, "lin", "CROSS"), (19, H4_END, "out2", "END"),
                     (24, H4_CARRY, "out2", "CARRY"), (40, H4_HOLD, "io", "HELD END"), (50, H4_LOWER, "io", "LOWER"),
                     (60, READY, "io", "HOME")]),
    "AxeChop": (26, [(1, READY, "io", "READY"), (16, C_RAISE, "out2", "RAISE"), (24, C_HOLD, "io", "HOLD"),
                     (25, C_PASS, "in2", "PASS"), (26, C_HIT, "lin", "CROSS"), (28, C_STUCK, "out2", "IMPACT"),
                     (42, C_STUCK2, "io", "STUCK"), (50, C_HEAVE, "io", "HEAVE"), (64, READY, "io", "HOME")]),
    "AxeRise": (17, [(1, READY, "io", "READY"), (12, U_DIP, "out2", "DIP"), (15, U_HELD, "io", "HELD"),
                     (16, U_PASS, "in2", "PASS"), (17, U_HIT, "lin", "CROSS"), (20, U_END, "out2", "END"),
                     (30, U_HOLD, "io", "HOLD"), (44, U_LOWER, "io", "LOWER"), (56, READY, "io", "HOME")]),
    "AxeDash": (3, [(1, D_START, "io", "START"), (2, D_PASS, "lin", "PASS"), (3, D_HIT, "lin", "CROSS"),
                    (6, D_END, "out2", "END"), (11, D_CARRY, "out2", "CARRY"), (24, D_UP, "io", "UP"),
                    (36, H4_LOWER, "io", "LOWER"), (48, READY, "io", "HOME")]),
    "AxeSlam": (19, [(1, S_AIR, "io", "AIR"), (12, S_TIP, "out2", "TIP"), (18, S_TIP_HELD, "io", "HELD"), (19, S_HIT, "lin", "CROSS"),
                     (22, S_LAND, "out2", "LAND"), (32, S_HOLD, "io", "HOLD"), (46, S_RISE, "io", "RISE"),
                     (60, READY, "io", "HOME")]),
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, (strike, beats) in CLIPS.items():
        if only and name != only:
            continue
        loop = name in ("AxeGuard", "AxeBlock")
        priority = {"AxeGuard": "Idle", "AxeBlock": "Action", "AxeBlockRock": "Action3"}.get(name, "Action2")
        kit_clip.make(name, channels(beats), 1, beats[-1][0], [(f, n) for f, _, _, n in beats],
                      sheet="axe_v2_" + name[3:].lower(), strike=strike, loop=loop,
                      priority=priority, views=("zoom", "side", "front"), **WEAPON)
