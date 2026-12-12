from variants import *
import flowprint as F
T2 = {37: -66, 39: -67, 40: -67.5, 41: -66, 42: -60.5, 43: -52.5, 44: -41.5, 45: -26.5, 46: -7.5, 47: 12}
G = {44: (60, 10, 0), 47: (72, 8, 0), 49: (84, 6, 0), 53: (92, 5, 0), 57: (94, 5, 0)}
W = run("coil90", T2, coil={34: 90, 37: 90, 40: 91, 42: 91}, arm={44: (70, -0.08), 45: (42, -0.19), 46: (14, -0.29)}, guard=G)
c = RC.Clip(to_clip(W[37:], "v")); f = F.fingerprint(c); print(dict(f["lag"]))
sp = {p: F.smooth(v) for p, v in F.speeds(c).items()}
for p, v in sp.items(): print("%-10s" % p, " ".join("%5.1f" % x for x in v[4:16]))
