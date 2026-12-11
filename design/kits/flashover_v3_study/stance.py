"""Step 0: the Inferno stance as it stands (frame 0 of the cutscene), read in fk numbers and measured."""
import numpy as np
from lib import *
print("InfStance key 0 in fk numbers:")
for p in PARTS: print("  %-9s %s" % (p, np.round(SF[p], 2)))
w = SW
print("torso centre y %.3f -> hip line %.2f above the floor; chest yaw %+.1f" % (w["Torso"][1, 3], w["Torso"][1, 3] - 1 - FLOOR, chest_yaw(w)))
for s, n in ((1, "Right Leg"), (-1, "Left Leg")):
    so, hp = sole(w, n), hip(w, s)
    print("  %s sole (x %.2f z %.2f) lowest corner %.3f | hip (x %.2f z %.2f) | foot-hip %.2f | knee rule %.2f | leg yaw %+.1f" % (
        n, so[0], so[2], lowest(w, n), hp[0], hp[2], np.hypot(*(so - hp)[[0, 2]]), knee(w, n), yawdeg(-w[n][:3, 2])))
for a in ("Right Arm", "Left Arm"):
    h = hand(w, a); print("  %s hand up %.2f ahead %.2f side %+.2f" % (a, h[1] - FLOOR, -h[2], h[0]))
hd = w["Head"]; f = -hd[:3, 2]; print("  face yaw %+.1f pitch %+.1f; head centre %s" % (yawdeg(f), np.degrees(np.arcsin(f[1])), np.round(hd[:3, 3], 2)))
print("overlaps (studs, + = inside):", {k: round(v, 2) for k, v in overlaps(w).items() if v > -0.05})
