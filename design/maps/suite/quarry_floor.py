"""Map 2's floor layout, numpy only, shared by the build (quarry.py arena_floor, in Blender) and the ground painter
(quarry_ground.py, plain Python), so the meshes and the painted map always agree (map2-11, 2026-11-26).

Cells of 2 studs on the stud grid inside the circle; FLAGS: irregular flags about 9 studs (nearest jittered, weighted
seed every 4.5 cells), spurs tidied; SAND (owner 2026-11-26: "add some like sand on the arena"): wind-blown drifts in
patches along the rim (never a whole ring: a clean ring reads as a pitch line), a few patches across the floor and
grit worn into the middle, about an eighth of the floor, its cells cut from the flags like Map 1's dirt.
Cell (i, j) spans Blender x [i*2, i*2+2], y [j*2, j*2+2]; arrays are indexed [i + N, j + N].
"""
import numpy as np

CELL = 2.0
RADIUS = 180.0
FLAG_L = 4.5
FLAG_TONES = [(150, 157, 165), (142, 149, 158), (158, 164, 170), (136, 144, 154)]
JOINT_RGB = (124, 129, 116)
EDGE_RGB = (126, 128, 116)
SAND_RGB = (246, 190, 118)  # the islands' orange rock (owner 2026-11-26: "make it like MORE orange"; his reference, the cut courses, reads 239,184,126 on screen; at 230,162,96 the floor read 192,136,91 in the golden light: lifted to the same hue)


def _hash(a, b, s):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


def flag_owner(ci, cj, L=FLAG_L):
    gi, gj = np.floor(ci / L), np.floor(cj / L)
    best = np.full(np.shape(ci), 1e9)
    bid = np.zeros(np.shape(ci))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = gi + di, gj + dj
            sx = (a + 0.5 + (_hash(a, b, 1) - 0.5) * 0.7) * L
            sz = (b + 0.5 + (_hash(a, b, 2) - 0.5) * 0.7) * L
            d = np.hypot(ci + 0.5 - sx, cj + 0.5 - sz) / (0.85 + 0.33 * _hash(a, b, 3))
            m = d < best
            best = np.where(m, d, best)
            bid = np.where(m, a * 7919.0 + b, bid)
    return bid


def vnoise(x, y, scale, seed):
    """Smooth value noise in [0, 1] (bilinear over a hashed lattice, smoothstepped)."""
    gx, gy = x / scale, y / scale
    i0, j0 = np.floor(gx), np.floor(gy)
    fx, fy = gx - i0, gy - j0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    h = lambda a, b: _hash(a, b, seed)
    top = h(i0, j0) * (1 - fx) + h(i0 + 1, j0) * fx
    bot = h(i0, j0 + 1) * (1 - fx) + h(i0 + 1, j0 + 1) * fx
    return top * (1 - fy) + bot * fy


def layout():
    """-> dict: idx, CI, CJ (cell indices), inside, flag (ids, tidied), tone (0-3), sand (bool)."""
    N = int(RADIUS // CELL) + 1
    idx = np.arange(-N, N)
    CI, CJ = np.meshgrid(idx, idx, indexing="ij")
    corners = [np.hypot((CI + dx) * CELL, (CJ + dy) * CELL) for dx in (0, 1) for dy in (0, 1)]
    inside = np.maximum.reduce(corners) <= RADIUS - 0.6
    flag = flag_owner(CI.astype(float), CJ.astype(float))
    for _ in range(3):
        nb = np.stack([np.roll(flag, 1, 0), np.roll(flag, -1, 0), np.roll(flag, 1, 1), np.roll(flag, -1, 1)])
        same = (nb == flag[None]).sum(0)
        for i, j in zip(*np.nonzero((same <= 1) & inside)):
            vals, counts = np.unique(nb[:, i, j], return_counts=True)
            flag[i, j] = vals[np.argmax(counts)]
    tone = (np.floor(_hash(flag, 0.0, 4) * len(FLAG_TONES))).astype(int) % len(FLAG_TONES)
    # sand: cell centres
    x, y = (CI + 0.5) * CELL, (CJ + 0.5) * CELL
    r = np.hypot(x, y)
    edge = RADIUS - r
    n1 = vnoise(x, y, 14.0, 61) * 0.6 + vnoise(x, y, 6.0, 62) * 0.4
    n2 = vnoise(x, y, 46.0, 63)
    n3 = vnoise(np.arctan2(y, x) * RADIUS, r, 30.0, 65)  # along the rim: where the wind piles it, where it doesn't
    drift = (edge < 1.0 + 16.0 * n1) & (n3 > 0.56) & (n1 > 0.3)  # drifts in patches against the rim, open stone between
    patch = (n2 * 0.55 + n1 * 0.45) > 0.70  # patches across the floor
    grit = (r < 46.0) & (n1 > 0.6) & (vnoise(x, y, 20.0, 64) > 0.45)  # worn into the middle
    sand = (drift | patch | grit) & inside
    for _ in range(2):  # no stray single cells
        nb = np.stack([np.roll(sand, 1, 0), np.roll(sand, -1, 0), np.roll(sand, 1, 1), np.roll(sand, -1, 1)])
        cnt = nb.sum(0)
        sand = (sand & (cnt >= 2)) | (~sand & (cnt >= 3) & inside)
    return {"idx": idx, "CI": CI, "CJ": CJ, "inside": inside, "flag": flag, "tone": tone, "sand": sand, "N": N}
