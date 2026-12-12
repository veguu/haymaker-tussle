from variants import *
from solve import face_err
T2 = {37: -66, 39: -67, 40: -67.5, 41: -66, 42: -60.5, 43: -52.5, 44: -41.5, 45: -26.5, 46: -7.5, 47: 12}
G = {44: (60, 10, 0), 47: (72, 8, 0), 49: (84, 6, 0), 53: (92, 5, 0), 57: (94, 5, 0)}
W = run("coil90", T2, coil={34: 90, 37: 90, 40: 91, 42: 91}, arm={44: (70, -0.08), 45: (42, -0.19), 46: (14, -0.29)}, guard=G)
K, PR, C0 = S.build()
print(sorted(K["Head"].items())[:20])
for f in range(38, 52):
    hf = -W[f]["Head"][:3, 2]; print(f, "face yaw %.1f pitch %.1f" % (yawdeg(hf), np.degrees(np.arcsin(hf[1]))), "err", [round(x, 1) for x in face_err(W[f], C0)])
