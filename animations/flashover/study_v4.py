"""Flashover attacker plan v4 (design/kits/flashover_attacker_plan_v4_r6.md): the poses, from R6 references only.
Owner picks 2026-12-11: slight lean, hand on the chest (ref 3, EEGjuu6oX1E); frozen through the blast (refs 1 and 3); no step.
Same interface as study.py v3 (build() -> K, PR, C0), so infult_v4_blender.py and measure.py reuse the v3 tools.
Few keys, held poses identical (still), one curve per joint between them."""
import numpy as np
from lib import *  # noqa: F403
from solve import arm_grid, head_level, numbers_for, arm_aim

END = 254
CY = 0.30            # contact height above the root (3.30 above the floor), as v3: the game's GAP 3.015 stays
TIP_Z = -2.485       # the hand's front 0.03 short of the chest face at z -2.515
SHARE = 0.7
LIFT = 0.30
SLIDE = -0.35        # the arm slid forward off its joint at contact (R6 trick; pros 0.3-0.5)
PUSH = 0.12          # the target settles back this much over 47-52; the hand follows (arm only, the body stays still)

S = SF["Torso"]
# torso (turn + = right shoulder forward, lean forward, lean right, x, y, z): ref 3's slight lean, about 12 degrees
STRIKE = (16, 12, 0, -0.25, -0.20, -0.31)
APPROACH = (15, 9, 0, -0.24, -0.18, -0.12)         # frame 41: a little less lean, 0.3 further back, so the hand is short
UPRIGHT = (10, 3, 0, -0.18, -0.10, -0.05)         # 139 on: stood up taller, watching
TORSO = {0: tuple(S), 18: tuple(S), 34: APPROACH, 41: APPROACH, 47: STRIKE, 52: STRIKE, 101: STRIKE, 119: STRIKE,
         139: UPRIGHT, 254: UPRIGHT}

DOWN_R = (14, 20, 0)       # an arm hanging by the side
LOW_L = (10, 8, 0)       # ref 1's other arm: low by the hip, still


def flying(f, C0):
    """a stand-in for the thrown target's chest: straight out along his line and up"""
    u = np.interp(f, [119, 124, 131, 143, 160, 176, 205, 236, 254], [0, .06, .2, .45, .75, 1, 1.6, 2.3, 2.7])
    return np.array([0, CY + 4.0 * min(u, 1) + 1.5 * max(u - 1, 0), C0[2] - 13 * u])


def look_point(f, C0, fist_at):
    if f < 41: return np.array([0, CY, -7.0])
    if f < 119: return C0
    return flying(f, C0)


def interp_torso(K, f):
    if f in K: return K[f]
    a = max(k for k in K if k < f); b = min(k for k in K if k > f); u = (f - a) / (b - a)
    return tuple(np.array(K[a]) * (1 - u) + np.array(K[b]) * u)


def build():
    K = {"Torso": dict(TORSO)}
    # ---- the contact: a straight, level arm whose hand lands on the chest point
    tips, pit, ab, dw = arm_grid(STRIKE, fwd=(70, 120, 0.25), out=(-40, 30, 0.25), slide=(0, 0, SLIDE))
    goal = np.array([0.0, CY, TIP_Z])
    i = int(np.argmin(np.linalg.norm(tips - goal, axis=1) + 0.004 * np.abs(pit)))
    fwd, out = float(ab[i][0]), float(ab[i][1]); C0 = tips[i].copy()
    RA = {0: tuple(SF["Right Arm"]), 18: tuple(SF["Right Arm"])}
    RA[34] = (fwd, out, 0, 0, 0, -0.2)                       # in place while still hidden
    RA[41] = (fwd, out, 0, 0, 0, -0.2)                       # the same arm, not yet slid: the hand short of the chest
    RA[44] = (fwd, out, 0, 0, 0, SLIDE * 0.9)
    RA[47] = (fwd, out, 0, 0, 0, SLIDE)
    A47 = fk.world({"Torso": STRIKE, "Right Arm": RA[47]})["Right Arm"]
    m = A47.copy(); m[2, 3] -= PUSH
    RA[52] = numbers_for("Right Arm", STRIKE, m)
    RA[101] = RA[52]; RA[119] = RA[52]
    # after: stood up, the arm still out, level, along his line (ref 3), then lowered slowly (176-216)
    RA[139], _ = arm_aim(UPRIGHT, np.array([0, CY, -9.0]), slide=(0, 0, -0.2), up=0.0)
    RA[176] = RA[139]
    RA[216] = DOWN_R; RA[254] = DOWN_R
    K["Right Arm"] = RA
    K["Left Arm"] = {0: tuple(SF["Left Arm"]), 18: tuple(SF["Left Arm"]), 34: LOW_L, 41: LOW_L, 254: LOW_L}
    # ---- head: level, on the chest through the hold, then after the flying target
    H = {0: tuple(SF["Head"]), 18: tuple(SF["Head"])}
    for f in (34, 41, 47, 101, 119):
        H[f] = head_level(interp_torso(K["Torso"], f), C0)
    for f in (131, 143, 160, 176, 216, 254):
        H[f] = head_level(interp_torso(K["Torso"], f), flying(f, C0))
    K["Head"] = H
    # ---- feet (first frame, last frame, x, z, heading): left foot forward, right back; moved while hidden, then planted
    PR = {1: [(0, 18, 0.70, 0.75, -13), (33, 999, 1.00, 0.55, -30)],
          -1: [(0, 18, -0.60, -0.90, -14), (33, 999, -0.85, -0.65, -8)]}
    return K, PR, C0


def tracks(K): return {p: sorted(K[p].items()) for p in ("Torso", "Head", "Right Arm", "Left Arm")}


if __name__ == "__main__":
    K, PR, C0 = build()
    print("contact tip:", np.round(C0, 3), "goal (0, %.2f, %.3f)" % (CY, TIP_Z))
    for p in ("Torso", "Right Arm", "Left Arm", "Head"):
        print("==", p); print("  " + " | ".join("%d:%s" % (f, tuple(round(float(x), 2) for x in v)) for f, v in sorted(K[p].items())))
