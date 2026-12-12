"""Claw tips of a baked Claw Drag clip, frame by frame: where each claw's blade tip is (arm space 0, -2.9, -0.28: the
claws model worn at ArmEnd 1.9, plan 4.3) in root space, as x (right), height above the floor, z (back; ahead is -),
plus each tip's world z along the run if a run shape is given (to see a pinned claw hold its spot).

  python animations/hand/q/bst/bst_claws.py <Clip> [F0 F1] [--run]"""
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "gold", "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_clips as R  # noqa: E402
from bst_run import travelled  # noqa: E402

a = [x for x in sys.argv[1:] if not x.startswith("--")]
clip = R.Clip(json.load(open(os.path.join(REPO, "animations", "hand", "out", a[0] + ".json")))[0])
n = int(round(clip.length * 60))
f0, f1 = (int(a[1]), int(a[2])) if len(a) > 2 else (0, n)
run = "--run" in sys.argv
TIP = np.array([0, -2.9, -0.28, 1])
for f in range(f0, f1 + 1):
    w = {p: np.array(v, float) for p, v in clip.pose(min(f / 60, clip.length)).items()}
    row = []
    for side in ("Left", "Right"):
        t = w[side + " Arm"] @ TIP
        s = "%s %5.2f %5.2f %6.2f" % (side[0], t[0], t[1] + 3.0, t[2])
        if run:
            s += " w%6.2f" % (t[2] - travelled(f))
        row.append(s)
    print("%3d  %s   |  %s" % (f, row[0], row[1]))
