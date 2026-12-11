import numpy as np
from lib import *
from solve import arm_grid
import study as S
K, PR, C0, errs = S.build()
def fistpos(tor, side, v):
    w = fk.world({"Torso": tor, side: v}); return P(w[side], (0, -1, 0)), w
# ignition: where is the right fist with stance slide, and what fwd/out put it in front of the face
for f in (5, 10):
    tor = K["Torso"][f]; hc = fk.world({"Torso": tor})["Torso"] @ np.array([0, 1.5, 0, 1])
    for goal_off in ((0.35, -0.05, -1.0), (0.15, 0.05, -1.05)):
        goal = hc[:3] + np.array(goal_off)
        tips, pit, ab, dw = arm_grid(tor, fwd=(90, 200, 0.5), out=(-60, 60, 0.5), slide=SF["Right Arm"][3:])
        i = int(np.argmin(np.linalg.norm(tips - goal, axis=1)))
        w = fk.world({"Torso": tor, "Right Arm": (*ab[i], 0, *SF["Right Arm"][3:]), "Head": (0, 0, 0)})
        print(f, "fist goal", np.round(goal, 2), "->", ab[i], "err %.2f" % np.linalg.norm(tips[i] - goal), "arm/head %.2f" % max(depth(w, "Right Arm", "Head"), depth(w, "Head", "Right Arm")), "low/torso %.2f" % depth(w, "Right Arm", "Torso", LOW["Right Arm"]))
# coil guard: stance slide, search the out so the fist is toward the target in front of the chin
for f in (37, 41):
    tor = K["Torso"][f]; w0 = fk.world({"Torso": tor}); hc = (w0["Torso"] @ np.array([0, 1.5, 0, 1]))[:3]
    d = C0 - hc; d[1] = 0; d /= np.linalg.norm(d)
    for ahead, down in ((0.9, 0.5), (1.1, 0.6), (1.2, 0.8)):
        goal = hc + d * ahead + np.array([-0.3, -down, 0])
        tips, pit, ab, dw = arm_grid(tor, side="Left Arm", fwd=(60, 200, 0.5), out=(-60, 120, 0.5), slide=SF["Left Arm"][3:])
        i = int(np.argmin(np.linalg.norm(tips - goal, axis=1)))
        v = (*ab[i], 0, *SF["Left Arm"][3:]); w = fk.world({"Torso": tor, "Left Arm": v, "Right Arm": K["Right Arm"][f], "Head": (80, 21, 0)})
        print(f, "guard ahead %.1f down %.1f" % (ahead, down), ab[i], "err %.2f" % np.linalg.norm(tips[i] - goal), "tip up %.2f ahead %.2f side %+.2f" % (tips[i][1] + 3, -tips[i][2], tips[i][0]),
              "L/head %.2f" % max(depth(w, "Left Arm", "Head"), depth(w, "Head", "Left Arm")), "L low/torso %.2f" % depth(w, "Left Arm", "Torso", LOW["Left Arm"]), "L/R %.2f" % max(depth(w, "Left Arm", "Right Arm"), depth(w, "Right Arm", "Left Arm")))
# where the stance guard (torso space) sits at 47/60/100
for f in (47, 52, 60, 100):
    tor = K["Torso"][f]; t, w = fistpos(tor, "Left Arm", K["Left Arm"].get(f, SF["Left Arm"]))
    w = fk.world({"Torso": tor, "Left Arm": K["Left Arm"].get(f, SF["Left Arm"]), "Right Arm": K["Right Arm"].get(f, (100, 0, 0)), "Head": K["Head"].get(f, (-45, 15, 0))})
    print(f, "stance guard fist up %.2f ahead %.2f side %+.2f" % (t[1] + 3, -t[2], t[0]), "L/head %.2f L/R %.2f" % (max(depth(w, "Left Arm", "Head"), depth(w, "Head", "Left Arm")), max(depth(w, "Left Arm", "Right Arm"), depth(w, "Right Arm", "Left Arm"))))
