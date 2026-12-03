"""THE SNOWY MAP's NEW PLACES (sharp-3, 2026-12-02): the owner's distance rule ("A, this will apply to every map now": the big near
pieces about 470 studs from the middle at their nearest, the next islands about 580, NOTHING under 375) and where the new islands
stand. Pure Python, read by harbour.py (--next) and by the plan sheet.

    python harbour_places.py            # solves the moved and the new islands, prints every distance and gap

Arena-local Roblox axes: +x east, -z north (the lighthouse), the lobby south. Every outline is harbour.py's own (Isle.shape), its
lip 1.024 of it, so the distances are the real ones.
"""
import math

# name: (cx, cz, rx, rz) as they stand in the place today (harbour.py's own numbers)
TODAY = {
    "Town": (-470.0, -430.0, 180.0, 138.0), "Lighthouse": (0.0, -640.0, 112.0, 102.0), "Bay": (440.0, -470.0, 182.0, 152.0),
    "Quay": (610.0, 40.0, 162.0, 132.0), "Camp": (420.0, 420.0, 138.0, 120.0), "Racks": (-430.0, 400.0, 136.0, 114.0),
    "Pines": (-640.0, 20.0, 148.0, 130.0), "Cliff": (-270.0, -830.0, 106.0, 98.0), "Breaker": (290.0, -870.0, 150.0, 128.0),
    "FloeNW": (-407.0, -138.0, 44.0, 38.0), "FloeNE": (394.0, -172.0, 44.0, 38.0), "FloeSW": (-403.0, 149.0, 44.0, 38.0),
    "FloeSE": (389.0, 183.0, 44.0, 38.0), "Rookery": (-136.0, -424.0, 66.0, 56.0),
}
# what moves: (bearings it may take, the nearest its edge may stand, least gap to any other island)
MOVE = {
    "FloeNW": ((-75, -67), 470, 30), "FloeNE": ((63, 70), 470, 30), "FloeSW": ((-113, -106), 470, 30), "FloeSE": ((109, 119), 470, 18),
    "Rookery": ((-20, -16), 470, 24), "Cliff": ((-24, -16), 580, 24), "Breaker": ((17, 25), 580, 24),
}
# the new islands: (rx, rz, bearings, nearest, gap)
NEW = {
    "Iceberg": (88.0, 78.0, (64, 72), 580, 22), "Fair": (92.0, 80.0, (110, 119), 580, 22), "Whale": (88.0, 76.0, (-116, -106), 580, 22),
    "Spring": (82.0, 74.0, (-75, -67), 580, 22), "Jump": (112.0, 100.0, (40, 52), 580, 30), "Bear": (94.0, 84.0, (136, 146), 580, 26),
}


def outline(name, cx, cz, rx, rz, n=64, f=1.024):
    s = sum(map(ord, name))
    d = math.hypot(cx, cz)
    ix, iz = -cx / d, -cz / d  # toward the middle: local -v
    ax, az = -iz, ix
    out = []
    for i in range(n):
        a = i / n * math.tau
        k = f * (1.0 + 0.06 * math.sin(3 * a + s) + 0.035 * math.sin(5 * a + s * 0.7) + 0.02 * math.sin(9 * a + s * 1.3))
        u, v = math.cos(a) * rx * k, math.sin(a) * rz * k
        out.append((cx + ax * u - ix * v, cz + az * u - iz * v))
    return out


def near(P):
    return min(math.hypot(*p) for p in P)


def seg(p, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vz) / (vx * vx + vz * vz)))
    return math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vz * t)


def gap(P, Q):
    """Studs between two outlines seen from above (negative: they overlap)."""
    cq = (sum(q[0] for q in Q) / len(Q), sum(q[1] for q in Q) / len(Q))
    d = min(min(seg(p, Q[i - 1], Q[i]) for i in range(len(Q))) for p in P[::2])
    inside = any(math.hypot(p[0] - cq[0], p[1] - cq[1]) < min(math.hypot(q[0] - cq[0], q[1] - cq[1]) for q in Q) for p in P)
    return -d if inside else d


def solve(todo, stand):
    """Each island in turn to the nearest spot its bearings, its distance and the gaps allow."""
    got = {}
    for name, (rx, rz, (b0, b1), least, room) in todo.items():
        best = None
        for k in range(17):
            b = math.radians(b0 + (b1 - b0) * k / 16)
            r = least + rz * 0.9
            while r < 1150:
                cx, cz = math.sin(b) * r, -math.cos(b) * r
                P = outline(name, cx, cz, rx, rz)
                if near(P) >= least - 4 and all(gap(P, Q) >= room for q, Q in stand.items() if q != name):
                    break
                r += 4.0
            if best is None or r < best[0] - 0.1:
                best = (r, cx, cz, P)
        got[name] = (round(best[1], 1), round(best[2], 1), rx, rz)
        stand[name] = best[3]
    return got


def places():
    stand = {k: outline(k, *v) for k, v in TODAY.items() if k not in MOVE}
    m = solve({k: (TODAY[k][2], TODAY[k][3], *MOVE[k]) for k in MOVE}, stand)
    n = solve(NEW, stand)
    return m, n, stand


# the answer, written in (harbour.py reads this, so a later change of the rules above cannot move an uploaded island by itself)
NEXT = {'FloeNW': (-484.7, -152.8), 'FloeNE': (451.0, -225.5), 'FloeSW': (-469.3, 195.0), 'FloeSE': (464.3, 206.7), 'Rookery': (-180.7, -496.5), 'Cliff': (-261.0, -662.6), 'Breaker': (239.5, -783.4), 'Iceberg': (642.2, -253.0), 'Fair': (663.1, 310.1), 'Whale': (-631.9, 283.0), 'Spring': (-679.4, -234.0), 'Jump': (590.1, -703.2), 'Bear': (447.1, 662.9)}

if __name__ == "__main__":
    m, n, stand = places()
    allp = {**TODAY, **m, **n}
    print("NEXT = " + repr({k: v[:2] for k, v in {**m, **n}.items()}))
    for k, v in sorted(allp.items(), key=lambda kv: near(stand[kv[0]])):
        g, w = min((gap(stand[k], Q), q) for q, Q in stand.items() if q != k)
        was = "(was %4.0f)" % near(outline(k, *TODAY[k])) if k in m else "NEW       " if k in n else ""
        print("%-11s nearest %5.0f %-11s bearing %5.0f  gap %4.0f to %s" % (k, near(stand[k]), was, math.degrees(math.atan2(v[0], -v[1])), g, w))
