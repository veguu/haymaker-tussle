"""Flashover attacker plan v3: the pose study. Every key pose of the plan is built here with fk (joint turns), the legs from
footprints (steps.legs), the curves one per joint (flowcopy.joint), and measured. Nothing here is keyed into the game.
The searches (solve.py) run ONLY at key frames, to choose channel values; between keys the curves do the work.
python study.py  -> prints the keys and the checks, writes v3_clip.json (every frame, for the repo's checks) and v3_keys.json."""
import sys, json
import numpy as np
from lib import *
from solve import arm_grid, head_for, head_level, face_err, numbers_for, arm_aim

END = 254                      # 176 + 78 frames of flight up to the dip (the plan's recommended option, "After 176")
CY = 0.30                      # contact height above the root: 3.30 above the floor
SHARE = 0.7                    # a planted foot's heading follows the chest's turn by this share (field note: 0.7, build 6)
LIFT = 0.30                    # the stepping foot's highest lift (studs) in the step-through
SLIDE = -0.35                  # the striking arm slid forward off its joint at the contact (the check: pros 0.3-0.5, punch() -0.45)

S = SF["Torso"]
# ------------------------------------------------------------------ TORSO: (turn, lean, roll, x, y, z) at its own frames
TORSO = {
    0: tuple(S),
    5: (-16, 4, -2, -0.05, -0.09, -0.06),
    10: (-14, 1, -3, -0.08, -0.08, -0.08),
    14: (-22, 4, 0, -0.08, -0.11, -0.07),
    18: (-42, 8, 1, -0.05, -0.15, -0.03),
    34: (-71, 5, 1, -0.22, -0.16, 0.14),
    37: (-66, 5, 1, -0.22, -0.16, 0.14),
    39: (-67, 4.667, 1.0, -0.22, -0.163, 0.147),
    40: (-67.5, 4.5, 1, -0.22, -0.165, 0.15),
    41: (-66, 4.5, 1, -0.22, -0.17, 0.15),
    42: (-60.5, 5, 1, -0.24, -0.175, 0.13),
    43: (-52.5, 6, 1, -0.31, -0.19, 0.07),
    44: (-41.5, 8, 0.5, -0.42, -0.21, -0.01),
    45: (-26.5, 10, 0, -0.55, -0.23, -0.1),
    46: (-7.5, 12, 0, -0.61, -0.245, -0.2),
    47: (12, 14, 0, -0.65, -0.25, -0.27),
}
DRIVE_ARM_COIL = {34: (94, 44, 0), 37: (94, 44, 0), 40: (94, 45, 0), 42: (94.5, 44.5, 0)}
DRIVE_ARM = {43: (36, -0.05), 44: (24, -0.12), 45: (11, -0.22), 46: (0, -0.30)}
GUARD = {44: (60, 2, 0), 47: (72, 4, 0), 49: (84, 5, 0), 53: (92, 5, 0), 57: (94, 5, 0)}
HEAD_PRESS = [(55, -1.5, 0.10), (60, 2.5, -0.10), (66, -1.5, 0.12), (73, 2.5, -0.10), (79, -1.5, 0.10), (85, 3.0, -0.12), (93, 3.5, 0.0), (100, 4.0, 0.0)]
CARRY = {48: (17, 14.4, -0.3), 49: (20.5, 14.7, -0.6), 50: (23, 14.9, -0.8), 51: (24.5, 15, -0.9), 52: (25.5, 15.1, -1)}
# rotations ABOUT THE RIGHT SHOULDER JOINT (the hand pinned, the arm still in the world): (turn, lean, roll)
PRESS = {57: (27.5, 16, -2), 63: (26.3, 15, -2), 70: (28.3, 16.6, -3), 76: (27.5, 15.8, -3), 82: (29.3, 17.2, -3.5),
         88: (29.1, 17, -4), 98: (32.5, 18.2, -6), 100: (33, 18.4, -6.5)}
BOOMK = {104: (24.5, 10, -3), 107: (24, 10.5, -2.5), 110: (24.5, 12, -2), 113: (25.5, 13.5, -2), 117: (29.5, 16, -2), 119: (32.5, 17, -2)}
AFTER = {  # after the release: (turn, lean, roll, dx, dy, dz) from the 119 torso
    124: (38, 19, -2, 0.05, 0.02, -0.25), 131: (43, 18, -3, 0.15, 0.12, -0.55), 137: (45, 17, -3, 0.25, 0.20, -0.72),
    143: (46, 15, -3, 0.33, 0.12, -0.88), 149: (46.5, 11.5, -2, 0.40, -0.02, -1.00), 155: (45.5, 13.5, -2.5, 0.42, 0.05, -1.02),
    162: (45, 10.5, -1.5, 0.43, -0.01, -1.02), 169: (44, 12.5, -2, 0.44, 0.06, -1.03), 176: (43.5, 10, -1, 0.44, 0.0, -1.03),
    184: (42.5, 12, -1.5, 0.44, 0.07, -1.03), 192: (42, 9, -1, 0.44, 0.01, -1.03), 200: (41, 11, -1, 0.44, 0.07, -1.03),
    208: (40.5, 8.5, -1, 0.44, 0.01, -1.03), 216: (40, 10.5, -0.5, 0.44, 0.07, -1.02), 224: (39.5, 8, 0, 0.44, 0.02, -1.02),
    232: (39, 10, 0, 0.44, 0.08, -1.02), 240: (38.5, 7.5, 0, 0.44, 0.02, -1.02), 247: (38, 9, 0, 0.44, 0.07, -1.01), 254: (37, 6, 0, 0.44, 0.03, -1.01)}
RA_UP = {124: 4, 131: 8, 137: 10, 143: 11, 149: 13, 155: 11, 162: 13, 169: 11, 176: 12, 184: 10, 192: 11, 200: 9, 208: 10, 216: 8, 224: 9, 232: 7, 240: 8, 247: 6}      # the fist aimed this many degrees above the flying target

def tip_at(f, C0):
    d = float(np.interp(f, [47, 48, 49, 50, 52], [0, 0.055, 0.09, 0.11, 0.12]))
    return C0 + np.array([0, 0, -d])

def about_shoulder(Tref, rot, push=0.0):
    sh = P(Tref, (1, .5, 0)) + np.array([0, 0, -push]); a, b, c = rot; M = fk.turn("Torso", a, b, c); pos = sh - M @ np.array([1, .5, 0])
    return (a, b, c, *[round(float(x), 3) for x in pos])

def flying(f, C0):
    """a stand-in for the thrown target's chest (the target plan decides it): straight out along his line and up"""
    u = np.interp(f, [119, 124, 131, 143, 160, 176, 205, 236, 254], [0, .06, .2, .45, .75, 1, 1.6, 2.3, 2.7])
    return np.array([0, CY + 4.0 * min(u, 1) + 1.5 * max(u - 1, 0), C0[2] - 13 * u])

def look_point(f, C0, fist_at):
    if f < 12: return fist_at(f)
    if f < 30: return np.array([0, CY, -7.0])           # shot 1: the target at about his start distance
    if f < 119: return C0
    return flying(f, C0)

def interp_torso(K, f):
    ks = sorted(K)
    if f in K: return K[f]
    a = max(k for k in ks if k < f); b = min(k for k in ks if k > f); u = (f - a) / (b - a)
    return tuple(np.array(K[a]) * (1 - u) + np.array(K[b]) * u)

DRIVE_ERR = {}
def build():
    K = {"Torso": dict(TORSO)}
    RA = {0: tuple(SF["Right Arm"]), 5: (150, 14, 0), 10: (166, 16, 0), 14: (150, 22, 0), 18: (118, 26, 0)}
    def level_arm(f, out, slide=(0, 0, 0), want=0.0):
        tips, pit, ab, dw = arm_grid(K["Torso"][f], fwd=(60, 140, 0.25), out=(out, out + 0.01, 1), slide=slide)
        i = int(np.argmin(np.abs(pit - want))); return (float(ab[i][0]), out, 0, *slide)
    for f, v in DRIVE_ARM_COIL.items(): RA[f] = v
    tips, pit, ab, dw = arm_grid(K["Torso"][47], fwd=(80, 130, 0.25), out=(-40, 40, 0.25), slide=(0, 0, SLIDE))
    i = int(np.argmin(np.abs(tips[:, 0]) + np.abs(tips[:, 1] - CY) + 0.01 * np.abs(pit)))
    RA[47] = (float(ab[i][0]), float(ab[i][1]), 0, 0, 0, SLIDE); C0 = tips[i].copy()
    # the drive: the arm's own sweep against the chest (out 26 -> about -15; the check's pros: about 35 deg over the last 5
    # frames) with the slide arriving at 47, while the chest turns -74 -> +12; the hand sweeps the arc the two give it
    for f, (o, sl) in DRIVE_ARM.items(): RA[f] = level_arm(f, o, (0, 0, sl), want=0.4)
    A47 = fk.world({"Torso": K["Torso"][47], "Right Arm": RA[47]})["Right Arm"]
    def arm_moved(dz):
        m = A47.copy(); m[2, 3] += -dz; return m
    T47 = fk.place("Torso", K["Torso"][47])
    for f, rot in CARRY.items():
        dz = float(np.interp(f, [47, 48, 49, 50, 52], [0, 0.055, 0.09, 0.11, 0.12]))
        K["Torso"][f] = about_shoulder(T47, rot, dz); RA[f] = numbers_for("Right Arm", K["Torso"][f], arm_moved(dz))
    T52 = fk.place("Torso", K["Torso"][52]); A52 = arm_moved(0.12)
    for f, rot in {**PRESS, **BOOMK}.items():
        K["Torso"][f] = about_shoulder(T52, rot); RA[f] = numbers_for("Right Arm", K["Torso"][f], A52)
    t = K["Torso"][119]
    for f, (a, b, c, dx, dy, dz) in AFTER.items(): K["Torso"][f] = (a, b, c, round(t[3] + dx, 3), round(t[4] + dy, 3), round(t[5] + dz, 3))
    sl119 = RA[119][3:]
    for f, up in RA_UP.items():
        k = (f - 119) / (236 - 119); sl = tuple(np.array(sl119) * (1 - k) + np.array((0, 0, -0.12)) * k)
        RA[f], _ = arm_aim(K["Torso"][f], flying(f, C0), slide=tuple(round(float(x), 3) for x in sl), up=up)
    RA[254] = (60, 14, 0)                                     # dropped heavily into the black (from 236)
    K["Right Arm"] = RA
    fist_at = lambda f: P(fk.world({"Torso": interp_torso(K["Torso"], f), "Right Arm": RA[max(k for k in RA if k <= f)]})["Right Arm"], (0, -1, 0))
    # ---------------- head: the face aimed at what he looks at, at the head's own keys
    H = {0: tuple(SF["Head"])}
    for f in (4, 9): H[f] = head_level(interp_torso(K["Torso"], f), fist_at(f + 1))
    for f in (13, 18): H[f] = head_level(interp_torso(K["Torso"], f), np.array([0, CY, -7.0]))       # the snap lands on 13
    for f in (34, 37, 41, 43, 45, 47, 49, 52):
        H[f] = head_level(interp_torso(K["Torso"], f), C0)
    # the press: the eyes stay on the hand in the chest, the head strains in its own rhythm, half a beat off the chest's pulses
    for f, nod, dx in HEAD_PRESS: H[f] = head_level(interp_torso(K["Torso"], f), C0 + np.array([dx, 0, 0]), nod=nod)
    H[103] = head_level(interp_torso(K["Torso"], 103), C0, nod=-14)                # blast: head snapped back
    H[108] = head_level(interp_torso(K["Torso"], 108), C0, nod=-6)
    for f in (113, 119, 125, 132, 143, 160, 176, 205, 236, 254):
        H[f] = head_level(interp_torso(K["Torso"], f), look_point(f, C0, fist_at))
    K["Head"] = H
    # ---------------- left arm: guard, lead out toward him, yanked to the hip (hikite), clench, flung back, balance
    LA = {0: tuple(SF["Left Arm"]), 6: (140, -10, -8, 0.35, -0.5, -0.6), 12: (128, 8, -4, 0.2, -0.3, -0.35), 18: (110, 40, 0, 0.05, -0.05, -0.05)}
    def left_to(f, goal):
        tips, pit, ab, dw = arm_grid(interp_torso(K["Torso"], f), side="Left Arm", fwd=(-60, 200, 0.5), out=(-60, 130, 0.5))
        i = int(np.argmin(np.linalg.norm(tips - goal, axis=1))); return (float(ab[i][0]), float(ab[i][1]), 0)
    # the pros' other arm: about 52-56 forward at -10, rising about 30-35 against the chest to the hit (the check), the fist by
    # the chin; then held there, clenching on the surges
    LA[34] = (54, 0, 0); LA[38] = (55, 1, 0); LA[41] = (56, 1, 0)
    for f, v in GUARD.items(): LA[f] = v
    LA[57] = (91, 5, 0); LA[63] = (89, 6, 0); LA[70] = (92, 5, 0); LA[76] = (90, 6, 0); LA[82] = (93, 5, 0); LA[88] = (92, 5, 0)
    LA[98] = (97, 4, 0)
    LA[101] = (92, 12, 0); LA[103] = (10, 30, 0); LA[105] = (-60, 26, 0); LA[108] = (-70, 30, 0); LA[113] = (-56, 22, 0); LA[119] = (-40, 20, 0)
    LA[128] = (-50, 5, 0); LA[143] = (-60, 4, 0); LA[152] = (-54, 6, 0); LA[162] = (-62, 4, 0); LA[172] = (-55, 6, 0); LA[184] = (-61, 4, 0); LA[198] = (-54, 6, 0); LA[212] = (-60, 4, 0); LA[228] = (-53, 6, 0); LA[242] = (-57, 4, 0); LA[254] = (-48, 4, 0)
    K["Left Arm"] = LA
    # ---------------- feet: (first frame it stands, last frame, x, z, heading in degrees, + = toes to his left)
    PR = {1: [(0, 18, 0.70, 0.75, -13), (33, 127, 0.57, 0.29, -95), (148, 999, 0.88, -1.55, -17)],
          -1: [(0, 18, -0.60, -0.90, -14), (33, 999, -0.89, -0.56, -24)]}
    return K, PR, C0

def tracks(K): return {p: sorted(K[p].items()) for p in ("Torso", "Head", "Right Arm", "Left Arm")}

if __name__ == "__main__":
    K, PR, C0 = build()
    print("contact tip:", np.round(C0, 3), "-> %.2f up, %.2f ahead, %+.2f side" % (C0[1] - FLOOR, -C0[2], C0[0]))
    for p in ("Torso", "Right Arm", "Left Arm", "Head"):
        print("==", p); print("  " + " | ".join("%d:%s" % (f, tuple(round(float(x), 2) for x in v)) for f, v in sorted(K[p].items())))
