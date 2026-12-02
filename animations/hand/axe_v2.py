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

# HIT 1, the haft check: both hands take the haft across the chest and shove it forward, the head up on the right.
H1_LIFT = dict(READY, **TWO, turn=-25, hilt=(0.7, 3.1, 0.7), blade=(0.8, 0.55, -0.2), edge=(0, 0, 1))
H1_PASS = dict(H1_LIFT, turn=-20, hilt=(0.62, 3.1, 1.05))
H1_HIT = dict(H1_LIFT, turn=-10, lean=9, hips=(0, -0.32, 0.2), hilt=(0.55, 3.15, 1.75), blade=(0.85, 0.5, 0.1))
H1_OVER = dict(H1_HIT, lean=10, hilt=(0.52, 3.12, 1.85))
H1_SETTLE = dict(H1_HIT, hilt=(0.55, 3.1, 1.6))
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
              blade=(0.45, 0.2, 0.87), l_grip=0.85)
H3_END = dict(H3_HIT, turn=-40, lean=11, hips=(0.05, -0.34, 0.25), hilt=(1.3, 3.35, 0.95), blade=(0.85, 0.35, -0.38))
H3_CARRY = dict(H3_END, turn=-46, hilt=(1.4, 3.4, 0.8), blade=(0.82, 0.42, -0.4))
H3_SETTLE = dict(H3_END, turn=-43, hilt=(1.35, 3.35, 0.88), blade=(0.85, 0.36, -0.4))

# HIT 4, the driving swing (rung 2; also the charged M1 and the uppercut): wound far back on the right behind the
# body, a step in, a wide level sweep at waist height round to the left, carried far and held low.
H4_WIND = dict(READY, **dict(TWO, l_grip=1.55, l_beside=0.0), turn=-75, lean=8, hips=(0.1, -0.42, -0.15), hilt=(1.6, 2.85, -0.6), blade=(0.5, 0.15, -0.85),
               edge=(-0.85, 0, 0.5), head=(3, 0))
H4_HELD = dict(H4_WIND, turn=-78, l_grip=1.55, hips=(0.1, -0.44, -0.17), hilt=(1.62, 2.83, -0.65))
H4_PASS = dict(H4_WIND, l_grip=1.3, l_beside=0.2, turn=-40, lean=10, hips=(0.05, -0.42, 0.15), hilt=(1.4, 2.8, 0.8), blade=(0.95, 0.0, 0.25),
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
C_HIT = dict(C_RAISE, lean=30, hips=(0, -0.6, 0.3), hilt=(0.55, 2.6, 2.05), blade=(0.3, -0.55, 0.78), edge=(0, -1, 0),
             l_foot=(-0.75, 0, 1.55, -10))
C_STUCK = dict(C_HIT, lean=34, hips=(0, -0.72, 0.35), hilt=(0.55, 2.35, 1.95), blade=(0.3, -0.6, 0.74))  # right of centre: seen past the body
C_STUCK2 = dict(C_STUCK, lean=33, hips=(0, -0.7, 0.33))
C_HEAVE = dict(C_STUCK, lean=12, hips=(0, -0.5, 0.05), hilt=(0.3, 2.95, 1.45), blade=(0.05, 0.1, 0.99))

CLIPS = {
    "AxeGuard": (None, [(1, READY, "io", "READY"), (49, BREATH, "io", "BREATH"), (97, READY, "io", "READY")]),
    "AxeCut1": (10, [(1, READY, "io", "READY"), (6, H1_LIFT, "out2", "LIFT"), (9, H1_PASS, "in2", "PASS"),
                     (10, H1_HIT, "lin", "CROSS"), (12, H1_OVER, "out2", "OVER"), (18, H1_SETTLE, "io", "SETTLE"),
                     (26, CH1, "io", "CHAMBER"), (36, CH1, "lin", "WAIT"), (52, READY, "io", "HOME")]),
    "AxeCut2": (10, [(1, CH1, "io", "START"), (8, H2_HELD, "io", "HELD"), (9, H2_PASS, "in2", "PASS"),
                     (10, H2_HIT, "lin", "CROSS"), (12, H2_END, "out2", "END"), (17, H2_CARRY, "out2", "CARRY"),
                     (22, H2_SETTLE, "io", "SETTLE"), (26, CH2, "io", "CHAMBER"), (36, CH2, "lin", "WAIT"),
                     (46, H4_LOWER, "io", "LOWER"), (56, READY, "io", "HOME")]),
    "AxeCut3": (10, [(1, CH2, "io", "START"), (8, H3_HELD, "io", "HELD"), (9, H3_PASS, "in2", "PASS"),
                     (10, H3_HIT, "lin", "CROSS"), (12, H3_END, "out2", "END"), (17, H3_CARRY, "out2", "CARRY"),
                     (22, H3_SETTLE, "io", "SETTLE"), (36, H3_SETTLE, "lin", "WAIT"), (52, READY, "io", "HOME")]),
    "AxeCut4": (17, [(1, READY, "io", "READY"), (11, H4_WIND, "out2", "HOLD"), (15, H4_HELD, "io", "HELD"),
                     (16, H4_PASS, "in2", "PASS"), (17, H4_HIT, "lin", "CROSS"), (19, H4_END, "out2", "END"),
                     (24, H4_CARRY, "out2", "CARRY"), (40, H4_HOLD, "io", "HELD END"), (50, H4_LOWER, "io", "LOWER"),
                     (60, READY, "io", "HOME")]),
    "AxeChop": (26, [(1, READY, "io", "READY"), (16, C_RAISE, "out2", "RAISE"), (24, C_HOLD, "io", "HOLD"),
                     (25, C_PASS, "in2", "PASS"), (26, C_HIT, "lin", "CROSS"), (28, C_STUCK, "out2", "IMPACT"),
                     (42, C_STUCK2, "io", "STUCK"), (50, C_HEAVE, "io", "HEAVE"), (64, READY, "io", "HOME")]),
}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    for name, (strike, beats) in CLIPS.items():
        if only and name != only:
            continue
        loop = name == "AxeGuard"
        kit_clip.make(name, channels(beats), 1, beats[-1][0], [(f, n) for f, _, _, n in beats],
                      sheet="axe_v2_" + name[3:].lower(), strike=strike, loop=loop,
                      priority="Idle" if loop else "Action2", views=("zoom", "side", "front"), **WEAPON)
