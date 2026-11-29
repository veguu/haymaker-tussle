"""Map 3's ice-patch PATTERNS (map3-5, 2026-11-28), numpy only: thin pale marks on E's ice patches, as polylines in Blender
x, y, for the build (a flat-colour strip mesh 0.2 over the floor, like Map 2's joints: crisp at every graphics quality)
and the Blender mock.

The owner: "i HATE the lines through these little ice puddles, they're TOO similar to the patterns on the entire floor of
map 2", then "DON'T MAKE IT ONE SMOOTH PIECE, JUST MAKE SOMETHING DIFFERENT, FIND DIFFERENT PATTERNS FOR EACH MAP. MAYBE
MAKE THE CRACKS DIFFERENT IDK FIGURE OUT URSELF". So never straight joints closing into blocks on a grid (Map 2). Options:
  1 STAR: each puddle struck once (twice if big): jagged cracks spreading from the strike, a few branches, a broken ring
  2 LAKE: one to three long wandering hairlines crossing each puddle, with short forks
  3 RIPPLES: wobbly rings frozen round one or two centres, as if the puddle froze mid-ripple
  (4 MARBLE has no lines: swirls of white slush in the ice, paint only: harbour_ground.py pattern="marble")
    marks(kind) -> [(points (k, 2), width), ...]
"""
import math

import numpy as np

import harbour_floor as HF


def patches(plate):
    """Connected puddles (4-neighbour) of the plate cells -> list of (k, 2) [j, i] arrays."""
    lab = np.zeros(plate.shape, int)
    out, n = [], 0
    for j, i in zip(*np.nonzero(plate)):
        if lab[j, i]:
            continue
        n += 1
        lab[j, i] = n
        stack, cells = [(j, i)], []
        while stack:
            a, b = stack.pop()
            cells.append((a, b))
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c, d = a + da, b + db
                if 0 <= c < HF.N and 0 <= d < HF.N and plate[c, d] and not lab[c, d]:
                    lab[c, d] = n
                    stack.append((c, d))
        out.append(np.array(cells))
    return out


def centre(cells, plate):
    """The puddle's most inner cell centre (farthest from any cell outside it), Blender x, y."""
    xy = np.stack((-HF.R + cells[:, 1] * HF.CELL + 1, -HF.R + cells[:, 0] * HF.CELL + 1), 1)
    edge = [c for c in cells if not all(0 <= c[0] + a < HF.N and 0 <= c[1] + b < HF.N and plate[c[0] + a, c[1] + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    exy = np.stack((-HF.R + np.array(edge)[:, 1] * HF.CELL + 1, -HF.R + np.array(edge)[:, 0] * HF.CELL + 1), 1)
    d = np.min(np.linalg.norm(xy[:, None] - exy[None], axis=2), axis=1)
    k = int(np.argmax(d))
    return xy[k], float(d[k])


def marks(kind, seed=3801):
    L = HF.layout()
    plate = L["plate"]
    rng = np.random.default_rng(seed)

    def ok(x, y, m=0.75):
        for dx, dy in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m)):
            i, j = int((x + dx + HF.R) // HF.CELL), int((y + dy + HF.R) // HF.CELL)
            if not (0 <= i < HF.N and 0 <= j < HF.N and plate[j, i]):
                return False
        return True

    def walk(p, a, step, jit, maxlen, drift=0.0):
        pts, run = [np.array(p, float)], 0.0
        while run < maxlen:
            a += rng.uniform(-jit, jit) + drift
            q = pts[-1] + step * np.array((math.cos(a), math.sin(a)))
            if not ok(*q):
                break
            pts.append(q)
            run += step
        return np.array(pts)

    out = []
    for cells in patches(plate):
        if len(cells) < 5:
            continue
        c, depth = centre(cells, plate)
        big = len(cells) > 70
        if kind == "star":
            strikes = [c]
            if big:  # a second strike, away from the first
                far = cells[np.argmax(np.linalg.norm(np.stack((-HF.R + cells[:, 1] * 2 + 1, -HF.R + cells[:, 0] * 2 + 1), 1) - c, axis=1))]
                f = np.array((-HF.R + far[1] * 2 + 1, -HF.R + far[0] * 2 + 1))
                strikes.append(c + (f - c) * 0.6)
            for s in strikes:
                if not ok(*s):
                    continue
                n = int(rng.integers(5, 9))
                for r in range(n):
                    a = (r + rng.uniform(-0.3, 0.3)) / n * math.tau
                    ray = walk(s, a, rng.uniform(0.9, 1.4), 0.35, rng.uniform(8, 40))
                    if len(ray) >= 3:
                        out.append((ray, 0.34))
                        if len(ray) >= 5 and rng.random() < 0.6:
                            m_ = int(rng.integers(2, len(ray) - 1))
                            br = walk(ray[m_], a + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9), 1.0, 0.3, rng.uniform(3, 8))
                            if len(br) >= 3:
                                out.append((br, 0.26))
                rr = rng.uniform(1.8, 2.6)  # the broken ring round the strike
                a0 = rng.uniform(0, math.tau)
                for piece in range(int(rng.integers(3, 5))):
                    a1 = a0 + piece * math.tau / 4 + rng.uniform(0, 0.3)
                    arc = [s + (rr + rng.uniform(-0.25, 0.25)) * np.array((math.cos(a1 + t), math.sin(a1 + t))) for t in np.linspace(0, rng.uniform(0.7, 1.2), 5)]
                    arc = [p for p in arc if ok(*p, m=0.3)]
                    if len(arc) >= 3:
                        out.append((np.array(arc), 0.26))
        elif kind == "lake":
            n = 1 + min(2, len(cells) // 45)
            for k in range(n):
                p = c + rng.normal(0, 2.0, 2) if k else c
                if not ok(*p):
                    continue
                a = rng.uniform(0, math.pi)
                drift = rng.uniform(-0.05, 0.05)
                one = walk(p, a, 1.2, 0.12, 80, drift)
                two = walk(p, a + math.pi, 1.2, 0.12, 80, -drift)
                line = np.vstack((two[::-1], one[1:]))
                if len(line) >= 4:
                    out.append((line, 0.3))
                    for f in range(int(rng.integers(1, 3))):
                        m_ = int(rng.integers(1, len(line) - 1))
                        d = line[min(m_ + 1, len(line) - 1)] - line[m_ - 1]
                        fa = math.atan2(d[1], d[0]) + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9)
                        fk = walk(line[m_], fa, 1.0, 0.2, rng.uniform(3, 7))
                        if len(fk) >= 3:
                            out.append((fk, 0.24))
        else:  # ripples
            cs = [c] if not big else [c, c + rng.normal(0, depth * 0.6, 2)]
            for cc in cs:
                ph = rng.uniform(0, math.tau, 2)
                r = rng.uniform(1.4, 1.9)
                while r < max(4.0, depth * 2.4) and r < 22:
                    th = np.linspace(0, math.tau, max(16, int(r * 4)), endpoint=False)
                    rad = r * (1 + 0.07 * np.sin(3 * th + ph[0]) + 0.04 * np.sin(5 * th + ph[1]))
                    ring = cc + np.stack((np.cos(th) * rad, np.sin(th) * rad), 1)
                    good = np.array([ok(*p, m=0.4) for p in ring])
                    if good.all():
                        out.append((np.vstack((ring, ring[:1])), 0.26))
                    else:  # the pieces that stay on the ice
                        run = []
                        for p, g in zip(ring, good):
                            if g:
                                run.append(p)
                            elif len(run) >= 3:
                                out.append((np.array(run), 0.26))
                                run = []
                            else:
                                run = []
                        if len(run) >= 3:
                            out.append((np.array(run), 0.26))
                    r += rng.uniform(1.6, 2.3)
    return out


if __name__ == "__main__":
    for k in ("star", "lake", "ripples"):
        m = marks(k)
        print(k, len(m), "lines,", int(sum(len(p) - 1 for p, _ in m)), "segments")
