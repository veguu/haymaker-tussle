s = open("study.py").read()
a = s.index("SLIDE = -0.22"); b = s.index("def tip_at")
s = s[:a] + '''SLIDE = -0.35                  # the striking arm slid forward off its joint at the contact (the check: pros 0.3-0.5, punch() -0.45)

S = SF["Torso"]
# ------------------------------------------------------------------ TORSO: (turn, lean, roll, x, y, z) at its own frames
TORSO = {
    0: tuple(S),
    5: (-16, 4, -2, 0.03, -0.09, 0.08),
    10: (-14, 1, -3, 0.04, -0.08, 0.03),
    14: (-22, 4, 0, 0.05, -0.11, 0.04),
    18: (-42, 8, 1, 0.06, -0.15, 0.06),
    34: (-71, 5, 1, -0.35, -0.16, 0.20),
    37: (-72, 5, 1, -0.35, -0.16, 0.20),
    40: (-74, 4.5, 1, -0.35, -0.165, 0.21),
    41: (-74.5, 4.5, 1, -0.35, -0.17, 0.21),
    42: (-72, 5, 1, -0.36, -0.175, 0.19),
    43: (-63, 6, 1, -0.40, -0.19, 0.12),
    44: (-47, 8, 0.5, -0.47, -0.21, 0.02),
    45: (-26, 10, 0, -0.55, -0.23, -0.10),
    46: (-6, 12, 0, -0.61, -0.245, -0.20),
    47: (12, 14, 0, -0.65, -0.25, -0.27),
}
CARRY = {48: (17, 14.4, -0.3), 49: (20.5, 14.7, -0.6), 50: (23, 14.9, -0.8), 51: (24.5, 15, -0.9), 52: (25.5, 15.1, -1)}
# rotations ABOUT THE RIGHT SHOULDER JOINT (the hand pinned, the arm still in the world): (turn, lean, roll)
PRESS = {57: (27.5, 17, -2), 63: (26.3, 16, -2), 70: (28.3, 17.6, -3), 76: (27.5, 16.8, -3), 82: (29.3, 18.2, -3.5),
         88: (29.1, 18, -4), 98: (32.5, 19.2, -6), 100: (33, 19.4, -6.5)}
BOOMK = {104: (24.5, 9, -3), 108: (23.5, 9, -2), 113: (25.5, 13, -2), 117: (29.5, 17, -2), 119: (32.5, 18, -2)}
AFTER = {  # after the release: (turn, lean, roll, dx, dy, dz) from the 119 torso
    124: (38, 19, -2, 0.05, 0.02, -0.25), 131: (43, 18, -3, 0.15, 0.12, -0.55), 137: (45, 17, -3, 0.25, 0.20, -0.72),
    143: (46, 15, -3, 0.33, 0.12, -0.88), 149: (46, 12, -2, 0.40, 0.0, -1.00), 160: (45, 11, -2, 0.43, 0.04, -1.02),
    176: (44, 10, -1, 0.44, 0.06, -1.03), 192: (43, 8.5, -1, 0.44, 0.08, -1.03), 208: (42, 9, -1, 0.44, 0.06, -1.03),
    224: (41, 7.5, 0, 0.44, 0.09, -1.02), 240: (40, 8, 0, 0.44, 0.07, -1.02), 254: (37, 5, 0, 0.44, 0.09, -1.01)}
RA_UP = {124: 4, 131: 8, 137: 10, 143: 11, 149: 13, 160: 13, 176: 12, 208: 11, 240: 9}      # the fist aimed this many degrees above the flying target

''' + s[b:]
s = s.replace('''def about_shoulder(Tref, rot):
    sh = P(Tref, (1, .5, 0)); a, b, c = rot''', '''def about_shoulder(Tref, rot, push=0.0):
    sh = P(Tref, (1, .5, 0)) + np.array([0, 0, -push]); a, b, c = rot''')
a = s.index("    RA[34] = level_arm(34, 25)"); b = s.index('    t = K["Torso"][119]')
s = s[:a] + '''    RA[34] = level_arm(34, 25); RA[37] = level_arm(37, 25); RA[40] = level_arm(40, 26); RA[42] = level_arm(42, 26)
    tips, pit, ab, dw = arm_grid(K["Torso"][47], fwd=(80, 130, 0.25), out=(-40, 40, 0.25), slide=(0, 0, SLIDE))
    i = int(np.argmin(np.abs(tips[:, 0]) + np.abs(tips[:, 1] - CY) + 0.01 * np.abs(pit)))
    RA[47] = (float(ab[i][0]), float(ab[i][1]), 0, 0, 0, SLIDE); C0 = tips[i].copy()
    # the drive: the arm's own sweep against the chest (out 26 -> about -15; the check's pros: about 35 deg over the last 5
    # frames) with the slide arriving at 47, while the chest turns -74 -> +12; the hand sweeps the arc the two give it
    RA[44] = level_arm(44, 18, (0, 0, -0.08), want=0.5); RA[45] = level_arm(45, 8, (0, 0, -0.17), want=0.5)
    RA[46] = level_arm(46, -4, (0, 0, -0.27), want=0.3)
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
''' + s[b:]
s = s.replace("    for f in (34, 37, 41, 44, 46, 48, 51, 60, 74, 88, 96, 100):", "    for f in (34, 37, 41, 43, 45, 47, 49, 52, 57, 63, 70, 76, 82, 88, 98, 100):")
a = s.index("    LA[34] = left_to("); b = s.index("    LA[104] =")
s = s[:a] + '''    # the pros' other arm: about 52-56 forward at -10, rising about 30-35 against the chest to the hit (the check), the fist by
    # the chin; then held there, clenching on the surges
    LA[34] = (52, 12, 0); LA[38] = (54, 12, 0); LA[41] = (55, 13, 0); LA[44] = (68, 10, 0); LA[47] = (86, 6, 0); LA[50] = (88, 6, 0)
    LA[57] = (91, 5, 0); LA[63] = (89, 6, 0); LA[70] = (92, 5, 0); LA[76] = (90, 6, 0); LA[82] = (93, 5, 0); LA[88] = (92, 5, 0)
    LA[98] = (97, 4, 0)
''' + s[b:]
open("study.py", "w").write(s)
print("ok")
