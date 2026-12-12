"""What the game shows of the Bruiser stance's legs. In the game, client/LiveLegs runs Core/Legs.bend on every leg every frame,
so the foot trails the knee. This runs the game's own maths (gold/anim/legs_run.luau) on BrzStance and prints the bent
legs. The uppercut's first and last frames must match them, or the clip pops at the handoff.
  <blender python> study/masterclass/tools/bruiser_stance_bent.py      (repo root; needs lune)
Writes study/masterclass/out/bruiser/stance_bent.json: {"Right Leg": 12 numbers, "Left Leg": 12 numbers} (root space)."""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bruiser_up as U  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(ROOT, "study", "masterclass", "out", "bruiser")


def twelve(m):
    return [float(m[0, 3]), float(m[1, 3]), float(m[2, 3])] + [float(m[i, j]) for i in range(3) for j in range(3)]


def mat(n):
    m = np.eye(4)
    m[:3, 3] = n[:3]
    m[:3, :3] = np.array(n[3:]).reshape(3, 3)
    return m


S = U.STANCE
job = {"stance": [[twelve(S["Torso"]), twelve(S["Right Leg"]), twelve(S["Left Leg"])]]}
src, dst = os.path.join(OUT, "stance_in.json"), os.path.join(OUT, "stance_legs.json")
json.dump(job, open(src, "w"))
subprocess.run(["lune", "run", "gold/anim/legs_run.luau", "bend", src, dst], cwd=ROOT, check=True)
right, left = json.load(open(dst))["stance"][0]
out = {"Right Leg": right, "Left Leg": left}
json.dump(out, open(os.path.join(OUT, "stance_bent.json"), "w"), indent=1)
T_INV = np.linalg.inv(S["Torso"])
for name, n in out.items():
    old, new = S[name], mat(n)
    for tag, m in (("clip", old), ("game", new)):
        top, sole = U.pt(m, (0, 1, 0)), U.pt(m, (0, -1, 0))
        print(f"{name:9} {tag}: top in chest {np.round(U.pt(T_INV, top), 3)}  sole {np.round(sole, 3)}  "
              f"foot ahead of top {top[2] - sole[2]:+.2f}")
