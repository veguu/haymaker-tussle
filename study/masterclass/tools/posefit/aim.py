"""aim.py <in.json> <out.json> part=dx,dy,dz[,twist] ... : point each limb (shoulder/hip to hand/foot) along a world
direction (character faces -Z, its right is +X, up is +Y), turning only its R6 joint. The twist (degrees) turns the
limb about its own length, 0 = its front face kept as close to the body's front as possible."""
import json, math, sys
import numpy as np
argv = sys.argv; sys.argv = ["x"]
import boxfit as B
x = json.load(open(argv[1]))
for spec in argv[3:]:
    part, vals = spec.split("=")
    v = [float(t) for t in vals.split(",")]
    d = np.array(v[:3]) / np.linalg.norm(v[:3]); twist = v[3] if len(v) > 3 else 0.0
    def cost(a):
        y = {p: list(t) for p, t in x["pose"].items()}; y[part] = list(a) + [0, 0, 0]
        m = B.world(y)[part][:3, :3]
        down = -m[:, 1]; front = -m[:, 2]
        want_front = np.array([math.sin(math.radians(twist)), 0, -math.cos(math.radians(twist))])
        want_front = want_front - d * (want_front @ d)
        n = np.linalg.norm(want_front)
        c = 10 * np.linalg.norm(down - d) ** 2
        if n > 1e-3: c += np.linalg.norm(front - want_front / n) ** 2
        return c
    best = None
    for a0 in (-150, -90, -30, 30, 90, 150):
        for b0 in (-90, 0, 90):
            for c0 in (-150, -90, -30, 30, 90, 150):
                a = np.array([a0, b0, c0], float); f = cost(a); step = 20.0
                while step > 0.05:
                    moved = False
                    for i in range(3):
                        for s in (step, -step):
                            t = a.copy(); t[i] += s; g = cost(t)
                            if g < f: a, f, moved = t, g, True
                    if not moved: step /= 2
                if best is None or f < best[0]: best = (f, a)
    x["pose"][part] = [round(float(t), 2) for t in best[1]] + [0, 0, 0]
    print(part, x["pose"][part][:3], "cost", round(best[0], 4))
json.dump(x, open(argv[2], "w"), indent=1)
