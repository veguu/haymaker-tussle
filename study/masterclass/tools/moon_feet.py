"""Where a baked body slides its planted feet, pulls a leg off the hip, or jolts: per frame, for tools/moon_blender.py's bake.
  python tools/moon_feet.py [Fighter|Target] [from] [to]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blendclip, numpy as np, fk
rig = sys.argv[1] if len(sys.argv) > 1 else "Fighter"; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else 9999
W = blendclip.clip("out/moon/bodies.json", rig); sl = []; gap = []; last = {}
for t, w in enumerate(W):
    for p in ("Right Leg", "Left Leg"):
        m = w[p]; sole = (m @ [0, -1, 0, 1])[:3]; top = (m @ [0, 1, 0, 1])[:3]
        if sole[1] < -2.97 and p in last and last[p][1] < -2.97:
            d = np.linalg.norm((sole - last[p])[[0, 2]])
            if d > .08 and a <= t <= b: sl.append((t, p[0], round(float(d), 2)))
        last[p] = sole
        q = (np.linalg.inv(w["Torso"]) @ [*top, 1])[:3]; g = np.linalg.norm(np.maximum(np.abs(q) - [1, 1, .5], 0))
        if g > .3 and a <= t <= b: gap.append((t, p[0], round(float(g), 2)))
print("slides", sl); print("leg off the hip over 0.3", gap[:30], "..." if len(gap) > 30 else "")
x = np.array([[(w[p] @ [*fk.TIPS[p], 1])[:3] for p in fk.PARTS] for w in W]); j = np.linalg.norm(np.diff(x, 2, axis=0), axis=2).max(1)
print("jolts", [(int(i) + 1, round(float(j[i]), 2)) for i in np.argsort(-j)[:14]])
