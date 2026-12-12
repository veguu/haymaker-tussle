import re
s = open("study.py").read()
T2 = {37: -66, 39: -67, 40: -67.5, 41: -66, 42: -60.5, 43: -52.5, 44: -41.5, 45: -26.5, 46: -7.5, 47: 12}
# rebuild the TORSO block lines 34-47 with the new turns (other channels kept; 39 new, interpolated)
import ast
a = s.index("TORSO = {"); b = s.index("}", a) + 1
src = s[a:b]
d = {}
for line in src.splitlines()[1:-1]:
    k, v = line.strip().rstrip(",").split(":", 1); d[k.strip()] = v.strip()
out = ["TORSO = {"]
keys = sorted(set(int(k) for k in d) | {39})
for k in keys:
    if str(k) in d:
        v = d[str(k)]
        if k in T2:
            t = list(ast.literal_eval(v)); t[0] = T2[k]; v = "(" + ", ".join(str(x) for x in t) + ")"
    else:
        lo = ast.literal_eval(d["37"]); hi = ast.literal_eval(d["40"]); u = (k - 37) / 3
        t = [round(lo[i] * (1 - u) + hi[i] * u, 3) for i in range(6)]; t[0] = T2[k]; v = "(" + ", ".join(str(x) for x in t) + ")"
    out.append("    %d: %s," % (k, v))
out.append("}")
s = s[:a] + "\n".join(out) + s[b:]
s = s.replace("DRIVE_ARM_COIL = {34: 25, 37: 25, 40: 26, 42: 26}", "DRIVE_ARM_COIL = {34: 90, 37: 90, 40: 91, 42: 91}")
s = s.replace("DRIVE_ARM = {44: (18, -0.08), 45: (4, -0.19), 46: (-10, -0.29)}", "DRIVE_ARM = {44: (70, -0.08), 45: (42, -0.19), 46: (14, -0.29)}")
s = s.replace("GUARD = {44: (68, 10, 0), 47: (86, 6, 0), 50: (88, 6, 0)}", "GUARD = {44: (60, 10, 0), 47: (72, 8, 0), 49: (84, 6, 0), 53: (92, 5, 0), 57: (94, 5, 0)}")
s = s.replace("from solve import arm_grid, head_for, face_err, numbers_for, arm_aim", "from solve import arm_grid, head_for, head_level, face_err, numbers_for, arm_aim")
s = s.replace("    for f in (4, 9): H[f] = head_for(interp_torso(K[\"Torso\"], f), fist_at(f + 1))", "    for f in (4, 9): H[f] = head_level(interp_torso(K[\"Torso\"], f), fist_at(f + 1))")
s = s.replace("H[f] = head_for(interp_torso(K[\"Torso\"], f), np.array([0, CY, -7.0]))", "H[f] = head_level(interp_torso(K[\"Torso\"], f), np.array([0, CY, -7.0]))")
s = s.replace("        H[f] = head_for(interp_torso(K[\"Torso\"], f), C0)", "        H[f] = head_level(interp_torso(K[\"Torso\"], f), C0)")
s = s.replace("H[103] = tuple(np.add(head_for(interp_torso(K[\"Torso\"], 103), C0), (0, -14, 0)))", "H[103] = head_level(interp_torso(K[\"Torso\"], 103), C0, nod=-14)")
s = s.replace("H[108] = tuple(np.add(head_for(interp_torso(K[\"Torso\"], 108), C0), (0, -4, 0)))", "H[108] = head_level(interp_torso(K[\"Torso\"], 108), C0, nod=-4)")
s = s.replace("        H[f] = head_for(interp_torso(K[\"Torso\"], f), look_point(f, C0, fist_at))", "        H[f] = head_level(interp_torso(K[\"Torso\"], f), look_point(f, C0, fist_at))")
open("study.py", "w").write(s); print(s.count("head_level("), "head_level uses")
