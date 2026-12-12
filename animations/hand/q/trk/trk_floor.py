"""Trickster Roll: the floor check for a bake (animations/hand/out/<Clip>_check.json): per frame, the lowest corner of
every part (the floor is 3 studs under the root) and the torso's height, so a limb through the floor shows at once.

  <Blender's python> animations/hand/q/trk/trk_floor.py <Clip> [...]"""
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "gold", "tools"))
import r6_clips as R  # noqa: E402

for name in sys.argv[1:]:
    clip = R.Clip(json.load(open(os.path.join(REPO, "animations", "hand", "out", name + "_check.json")))[0])
    n = int(round(clip.length * 60))
    bad = []
    for f in range(n + 1):
        w = clip.pose(f / 60)
        for p, m in w.items():
            m = np.asarray(m, float)
            sx, sy, sz = R.SIZES[p]
            lo = min((m @ np.array([a * sx / 2, b * sy / 2, d * sz / 2, 1.0]))[1]
                     for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)) + 3.0
            if lo < -0.08:
                bad.append((f, p, round(lo, 2)))
    worst = min(bad, key=lambda b: b[2]) if bad else None
    frames = sorted({b[0] for b in bad})
    print("%-12s under the floor on %d frames %s; worst %s" % (name, len(frames), frames, worst))
