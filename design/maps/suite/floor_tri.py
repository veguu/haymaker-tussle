"""A flat polygon with holes into triangles (ear clipping with bridged holes; numpy only).

    triangulate(outer, holes) -> (points (n, 2), triangles (m, 3)): every triangle counter-clockwise in (x, z).
The floor's pieces are cut from one another with it (turf minus the trampled patches and the pond; a trampled patch
minus its earth), so the pieces share their outlines exactly and nothing overlaps."""
import numpy as np


def area2(p):
    p = np.asarray(p, float)
    x, z = p[:, 0], p[:, 1]
    return float(np.sum(x * np.roll(z, -1) - np.roll(x, -1) * z))


def _crosses(a, b, e0, e1):
    """Does segment a-b properly cross any of the edges e0[i]-e1[i]? (edges touching a or b do not count)"""
    if len(e0) == 0:
        return False
    d = b - a
    r0, r1 = e0 - a, e1 - a
    s0 = d[0] * r0[:, 1] - d[1] * r0[:, 0]
    s1 = d[0] * r1[:, 1] - d[1] * r1[:, 0]
    ed = e1 - e0
    t0 = ed[:, 0] * (a[1] - e0[:, 1]) - ed[:, 1] * (a[0] - e0[:, 0])
    t1 = ed[:, 0] * (b[1] - e0[:, 1]) - ed[:, 1] * (b[0] - e0[:, 0])
    eps = 1e-9
    touch = (np.abs(e0 - a).sum(1) < 1e-7) | (np.abs(e1 - a).sum(1) < 1e-7) | (np.abs(e0 - b).sum(1) < 1e-7) | (np.abs(e1 - b).sum(1) < 1e-7)
    hit = (((s0 > eps) & (s1 < -eps)) | ((s0 < -eps) & (s1 > eps))) & (((t0 > eps) & (t1 < -eps)) | ((t0 < -eps) & (t1 > eps)))
    # an edge end lying on the segment's inside also blocks it
    on0 = (np.abs(s0) <= eps) & (((r0 * d).sum(1) > eps) & ((r0 * d).sum(1) < (d * d).sum() - eps))
    on1 = (np.abs(s1) <= eps) & (((r1 * d).sum(1) > eps) & ((r1 * d).sum(1) < (d * d).sum() - eps))
    return bool(np.any((hit | on0 | on1) & ~touch))


def _merge(outer, holes):
    poly = [tuple(p) for p in outer]
    if area2(poly) < 0:
        poly.reverse()
    hs = []
    for h in holes:
        h = [tuple(p) for p in h]
        if area2(h) > 0:
            h.reverse()
        hs.append(h)
    hs.sort(key=lambda h: -max(p[0] for p in h))
    for n, h in enumerate(hs):
        m = max(range(len(h)), key=lambda i: h[i][0])
        M = np.asarray(h[m])
        P = np.asarray(poly)
        e0 = [P]
        e1 = [np.roll(P, -1, axis=0)]
        for g in hs[n:]:
            G = np.asarray(g)
            e0.append(G)
            e1.append(np.roll(G, -1, axis=0))
        e0, e1 = np.concatenate(e0), np.concatenate(e1)
        order = np.argsort(((P - M) ** 2).sum(1))
        for k in order[:400]:
            if not _crosses(M, P[k], e0, e1):
                break
        else:
            raise RuntimeError("no bridge for a hole")
        k = int(k)
        poly = poly[: k + 1] + h[m:] + h[: m + 1] + poly[k:]
    return np.asarray(poly, float)


FORCED = []  # how many points each forced corner covered (0 = harmless)


def triangulate(outer, holes=()):
    P = _merge(outer, holes)
    n = len(P)
    prev = np.arange(n) - 1
    prev[0] = n - 1
    nxt = (np.arange(n) + 1) % n
    alive = np.ones(n, bool)
    tris = []
    left = n
    i = 0
    stuck = 0
    eps = 1e-10
    while left > 3:
        a, b, c = prev[i], i, nxt[i]
        A, B, Cc = P[a], P[b], P[c]
        cr = (B[0] - A[0]) * (Cc[1] - B[1]) - (B[1] - A[1]) * (Cc[0] - B[0])
        ok = cr > eps
        if ok:
            Q = P[alive]
            s1 = (B[0] - A[0]) * (Q[:, 1] - A[1]) - (B[1] - A[1]) * (Q[:, 0] - A[0])
            s2 = (Cc[0] - B[0]) * (Q[:, 1] - B[1]) - (Cc[1] - B[1]) * (Q[:, 0] - B[0])
            s3 = (A[0] - Cc[0]) * (Q[:, 1] - Cc[1]) - (A[1] - Cc[1]) * (Q[:, 0] - Cc[0])
            ok = not bool(np.any((s1 > 1e-9) & (s2 > 1e-9) & (s3 > 1e-9)))
        if not ok and stuck > left:  # a numerical corner: take the least bad convex corner and go on
            best, best_n = None, None
            j = i
            for _ in range(left):
                a2, b2, c2 = prev[j], j, nxt[j]
                A2, B2, C2 = P[a2], P[b2], P[c2]
                cr2 = (B2[0] - A2[0]) * (C2[1] - B2[1]) - (B2[1] - A2[1]) * (C2[0] - B2[0])
                if abs(cr2) <= 1e-7:  # a flat or doubled point: drop it without a triangle
                    best, best_n = (a2, b2, c2, False), -1
                    break
                if cr2 > 0:
                    Q = P[alive]
                    t1 = (B2[0] - A2[0]) * (Q[:, 1] - A2[1]) - (B2[1] - A2[1]) * (Q[:, 0] - A2[0])
                    t2 = (C2[0] - B2[0]) * (Q[:, 1] - B2[1]) - (C2[1] - B2[1]) * (Q[:, 0] - B2[0])
                    t3 = (A2[0] - C2[0]) * (Q[:, 1] - C2[1]) - (A2[1] - C2[1]) * (Q[:, 0] - C2[0])
                    n_in = int(np.sum((t1 > 1e-6) & (t2 > 1e-6) & (t3 > 1e-6)))
                    if best_n is None or n_in < best_n:
                        best, best_n = (a2, b2, c2, True), n_in
                j = nxt[j]
            if best is None:
                raise RuntimeError("ear clipping is stuck")
            a, b, c, make = best
            if make:
                tris.append((a, b, c))
                FORCED.append(best_n)
            alive[b] = False
            nxt[a], prev[c] = c, a
            left -= 1
            stuck = 0
            i = a
            continue
        if ok:
            tris.append((a, b, c))
            alive[b] = False
            nxt[a], prev[c] = c, a
            left -= 1
            stuck = 0
            i = a
        else:
            i = c
            stuck += 1
    i = int(np.nonzero(alive)[0][0])
    tris.append((prev[i], i, nxt[i]))
    # weld the bridge's doubled points
    key = {}
    remap = np.zeros(n, np.int64)
    pts = []
    for k in range(n):
        q = (round(P[k, 0], 4), round(P[k, 1], 4))
        if q not in key:
            key[q] = len(pts)
            pts.append(P[k])
        remap[k] = key[q]
    T = remap[np.asarray(tris, np.int64)]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    return np.asarray(pts), T


def tri_area(pts, T):
    a, b, c = pts[T[:, 0]], pts[T[:, 1]], pts[T[:, 2]]
    return float(np.sum((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2)


if __name__ == "__main__":
    import math

    ring = [(math.cos(t) * 10, math.sin(t) * 10) for t in np.linspace(0, math.tau, 64, endpoint=False)]
    h1 = [(math.cos(t) * 2 + 3, math.sin(t) * 2) for t in np.linspace(0, math.tau, 16, endpoint=False)]
    h2 = [(math.cos(t) * 1.5 - 4, math.sin(t) * 1.5 + 2) for t in np.linspace(0, math.tau, 12, endpoint=False)]
    pts, T = triangulate(ring, [h1, h2])
    print(len(pts), len(T), tri_area(pts, T), (area2(ring) - abs(area2(h1)) - abs(area2(h2))) / 2)
