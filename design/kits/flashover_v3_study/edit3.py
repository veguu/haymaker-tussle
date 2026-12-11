s = open("study.py").read()
s = s.replace('    RA[34] = level_arm(34, 25); RA[37] = level_arm(37, 25); RA[40] = level_arm(40, 26); RA[42] = level_arm(42, 26)',
              '    for f, o in DRIVE_ARM_COIL.items(): RA[f] = level_arm(f, o)')
s = s.replace('''    RA[44] = level_arm(44, 18, (0, 0, -0.08), want=0.5); RA[45] = level_arm(45, 4, (0, 0, -0.19), want=0.5)
    RA[46] = level_arm(46, -10, (0, 0, -0.29), want=0.3)''', '''    for f, (o, sl) in DRIVE_ARM.items(): RA[f] = level_arm(f, o, (0, 0, sl), want=0.4)''')
s = s.replace('    LA[34] = (52, 12, 0); LA[38] = (54, 12, 0); LA[41] = (55, 13, 0); LA[44] = (68, 10, 0); LA[47] = (86, 6, 0); LA[50] = (88, 6, 0)',
              '    LA[34] = (52, 12, 0); LA[38] = (54, 12, 0); LA[41] = (55, 13, 0)\n    for f, v in GUARD.items(): LA[f] = v')
s = s.replace("CARRY = {", '''DRIVE_ARM_COIL = {34: 25, 37: 25, 40: 26, 42: 26}
DRIVE_ARM = {44: (18, -0.08), 45: (4, -0.19), 46: (-10, -0.29)}
GUARD = {44: (68, 10, 0), 47: (86, 6, 0), 50: (88, 6, 0)}
CARRY = {''')
open("study.py", "w").write(s); print("ok")
