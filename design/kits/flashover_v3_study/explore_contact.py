"""Where can a LEVEL arm, carried by the chest, land on his centre line at 3.3 up? (contact pose search, frame 47)"""
import numpy as np
from lib import *
from solve import arm_grid
print("turn lean  z     y   slide| arm fwd out | tip x   up   ahead | pitch yaw | arm low in torso | arm-head")
for turn in (15, 20, 25, 30, 35, 40, 45):
    for lean in (10, 14, 18):
        for z in (-0.2, -0.45):
            for sl in (0.0, -0.25):
                y = -0.14; tor = (turn, lean, 0, 0, y, z)
                tips, pit, ab, dw = arm_grid(tor, slide=(0, 0, sl), fwd=(70, 130, 0.5), out=(-35, 45, 0.5))
                e = np.abs(tips[:, 0]) + np.abs(tips[:, 1] - 0.30) + 0.02 * np.abs(pit)
                i = int(np.argmin(e)); a, b = ab[i]; t = tips[i]
                w = fk.world({"Torso": tor, "Right Arm": (a, b, 0, 0, 0, sl), "Head": (-turn, 10, 0)})
                print("%+4d %4d %5.2f %5.2f %5.2f| %6.1f %5.1f | %+5.2f %5.2f %5.2f | %+5.1f %+6.1f | %+5.2f | %+5.2f" % (
                    turn, lean, z, y, sl, a, b, t[0], t[1] - FLOOR, -t[2], pit[i], yawdeg(dw[i]), depth(w, "Right Arm", "Torso", LOW["Right Arm"]), max(depth(w, "Right Arm", "Head"), depth(w, "Head", "Right Arm"))))
