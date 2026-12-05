"""MAP 4's FLOOR PAINT, SHARP (map4s-6, 2026-12-04): castle_ground.py's approved picture (floor F, the courtyard, the crown) painted
again at about 10.8 pixels a stud instead of 2.8, as a 4 x 4 grid of tiles. The owner's rule for every map (2026-12-03): the floors
get as sharp as the islands, each keeping its own approved design.

    python castle_ground_sharp.py <out folder> [A|B] [n]
        -> tile_<i>_<j>.png (1024 square: i = column along +x, j = row along +z, Roblox axes), tiles.json, look.jpg

WHY TILES: a picture in the game stops at 1024 (an upload of 2048 reads back as 1024, measured map4s-1), and one picture over the
368-stud floor gives 2.8 a stud. Each tile covers 92 studs (TILE) of floor plus a MARGIN of 16 pixels painted past its edge on every
side (a picture WRAPS at its edge: SYMPTOMS, "thin lines along the edges of a floor split into textured tiles").
THE SAME RECIPE as castle_ground.ground_map, computed on a window round each tile (the fields are functions of the world position,
so tiles meet without a seam): the flag tones (same random draw, same order), the lit and shaded edges, the sand at the joints, the
calm clouds, the worn flags, the rim a little deeper. Widths are in studs, so they come out the same, only crisper.
  A  that recipe, sharp.
  B  A plus what the pixels now allow (the stone's own surface): fine dark pits and a faint hairline crack on some flags, and the
     lit edge chipped where a corner is worn. No bright flecks or dashes (his ruling 2026-12-01).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import castle_floor as CF  # noqa: E402
import castle_ground as G  # noqa: E402
import paint as P  # noqa: E402

T = G.T
N = 4
TILE = T / N  # 92 studs
PX = 1024
MARGIN = 16
K = (PX - 2 * MARGIN) / TILE  # pixels a stud, 10.78
PAD = 8.0  # studs of world computed round each tile, so the distance fields near its edge are whole


def fbm(X, Z, s, seed, oc=3):
    """castle_ground.fbm on a fixed coarse step in STUDS (not in pixels), so every tile samples the same field."""
    q = 3
    x, z = X[::q, ::q], Z[::q, ::q]
    f = ndi.zoom(P.fbm3(x * s, z * s, np.full_like(x, seed * 7.31), seed, oc), q, order=1, mode="nearest", grid_mode=True) - 0.5
    return f[: X.shape[0], : X.shape[1]]


def flags(emblem=None):
    """Every painted piece with its base colour and kind, drawn in castle_ground's order with its random draw (so tones match)."""
    rng = np.random.default_rng(17)
    out = []
    for key, q in CF.ordered(emblem):
        if key == "Joint":
            out.append((key, q, None, (0.0, 0.0)))
            continue
        v = rng.normal(0, 0.030 if key.startswith("Stone") else 0.05)
        w = rng.normal(0, 0.016)
        c = np.array(G.C[key], float) * (1 + v) * np.array([1 + w, 1.0, 1 - w * 1.4])
        out.append((key, q, c, (1.0 if key.startswith("Stone") else 0.5, 1.0 if key == "StoneWorn" else 0.0)))
    return out


def window(x0, z0, size, look="A", pieces=None):
    """The floor's paint over world x in [x0, x0+size], z in [z0, z0+size] (studs from the middle, Roblox axes), K pixels a stud."""
    pieces = pieces or flags()
    n = int(round(size * K))
    k = n / size
    ids = Image.new("I", (n, n), 0)
    d = ImageDraw.Draw(ids)
    base, meta = [G.C["Joint"]], [(0.0, 0.0)]
    seed_of = [0]
    for i, (key, q, c, m) in enumerate(pieces):
        pts = [((x - x0) * k, (-y - z0) * k) for x, y in q]
        if c is None:
            d.polygon(pts, fill=0)
            continue
        base.append(tuple(c))
        meta.append(m)
        seed_of.append(i)
        d.polygon(pts, fill=len(base) - 1)
    ids = np.asarray(ids).astype(int)
    _d, (jz, jx) = ndi.distance_transform_edt(ids == 0, return_indices=True)
    ids = ids[jz, jx]
    base, meta, seed_of = np.array(base), np.array(meta), np.array(seed_of)
    gx = x0 + (np.arange(n) + 0.5) / k
    gz = z0 + (np.arange(n) + 0.5) / k
    X, Z = np.meshgrid(gx, gz)
    img = base[ids]
    stone, worn = meta[ids][..., 0], meta[ids][..., 1]
    edge = np.zeros_like(ids, bool)
    edge[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    edge[:, :-1] |= ids[:, 1:] != ids[:, :-1]
    edge[1:] |= ids[1:] != ids[:-1]
    edge[:-1] |= ids[1:] != ids[:-1]
    dist = ndi.distance_transform_edt(~edge) / k
    soft = ndi.gaussian_filter(dist, 0.29 * k)  # castle_ground's 1.6 px at 2048 over 368 = 0.29 studs
    out = -np.stack([ndi.sobel(soft, 1), ndi.sobel(soft, 0)], -1)
    out /= np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-6)
    toward = out @ G.SUN
    patch = fbm(X, Z, 0.16, 3)
    S = P.smoothstep
    lit = S(0.15, 0.75, toward) * S(1.15, 0.35, dist) * S(-0.04, 0.12, patch) * stone
    dark = S(0.1, 0.8, -toward) * S(1.3, 0.3, dist) * stone
    if look == "B":  # the lit edge broken where a corner is worn: short gaps along it, not a dash pattern
        lit = lit * S(-0.1, 0.06, fbm(X, Z, 0.9, 21) + 0.12)
    img = img * (1 + 0.15 * lit - 0.12 * dark)[..., None]
    lie = S(-0.02, 0.22, fbm(X, Z, 0.022, 5) + 0.35 * fbm(X, Z, 0.12, 6))
    sand = np.clip(lie * S(2.6, 0.2, dist + 2.2 * fbm(X, Z, 0.5, 8)), 0, 1) * 0.34 * (stone > 0)
    img = img * (1 - sand[..., None]) + np.array(G.C["Joint"], float) * 1.22 * sand[..., None]
    img = img * (1 + (0.075 * fbm(X, Z, 0.05, 11) + 0.06 * fbm(X, Z, 0.32, 12, 2)) * np.where(ids > 0, 1.0, 1.6))[..., None]
    img = img * (1 + 0.05 * worn * S(1.0, 5.0, dist))[..., None]
    if look == "B":
        full = stone >= 1.0
        # pits: small soft dark dots, sparse, fewer on worn flags (worn smooth)
        rng = np.random.default_rng(int(abs(x0) * 7 + abs(z0) * 13 + 5))
        pit = np.zeros(ids.shape)
        cnt = int(n * n / (k * k) * 0.12)
        py, pxs = rng.integers(0, n, cnt), rng.integers(0, n, cnt)
        pit[py, pxs] = rng.uniform(0.5, 1.0, cnt)
        pit = ndi.gaussian_filter(pit, 0.08 * k) * (2 * math.pi * (0.08 * k) ** 2)
        pit = np.clip(pit, 0, 1) * full * (1 - 0.6 * worn)
        img = img * (1 - 0.12 * pit)[..., None]
        # hairlines: on about one flag in five, one wandering crack from an edge, dark and thin, soft at its ends
        crack = np.zeros(ids.shape)
        for pid in np.unique(ids):
            if pid == 0 or meta[pid][0] < 1.0 or meta[pid][1] > 0:
                continue
            r = np.random.default_rng(int(seed_of[pid]) * 31 + 7)
            if r.random() > 0.2:
                continue
            zz, xx = np.nonzero(ids == pid)
            if len(zz) < 400 or zz.min() == 0 or xx.min() == 0 or zz.max() == n - 1 or xx.max() == n - 1:
                continue  # whole flags only: a crack cut by the window would not match its neighbour tile
            j = r.integers(len(zz))
            cz, cx = float(zz[j]), float(xx[j])
            a = r.uniform(0, math.tau)
            L = r.uniform(3.0, 7.0) * k
            steps = int(L / 0.5)
            img_c = Image.new("L", (n, n), 0)
            dd = ImageDraw.Draw(img_c)
            pts = []
            for s in range(steps):
                a += r.normal(0, 0.18)
                cx += math.cos(a) * 0.5
                cz += math.sin(a) * 0.5
                pts.append((cx, cz))
            dd.line(pts, fill=255, width=max(1, int(round(0.09 * k))))
            c = np.asarray(img_c, float) / 255 * (ids == pid)
            crack = np.maximum(crack, ndi.gaussian_filter(c, 0.6))
        img = img * (1 - 0.22 * np.clip(crack * 1.6, 0, 1) * S(0.25, 1.2, dist))[..., None]
    r = np.hypot(X, Z)
    img = img * (1 - 0.05 * S(90.0, 180.0, r))[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def tiles(out, look="A", n_side=N):
    os.makedirs(out, exist_ok=True)
    pieces = flags()
    pad_px = int(round(PAD * K))
    meta = {"tile_studs": TILE, "px": PX, "margin_px": MARGIN, "px_a_stud": K, "picture_studs": PX / K, "look": look, "tiles": []}
    for j in range(n_side):
        for i in range(n_side):
            x0, z0 = -T / 2 + i * TILE, -T / 2 + j * TILE
            w = window(x0 - PAD, z0 - PAD, TILE + 2 * PAD, look, pieces)
            c0 = pad_px - MARGIN
            t = w[c0 : c0 + PX, c0 : c0 + PX]
            assert t.shape[:2] == (PX, PX), t.shape
            Image.fromarray(t).save(os.path.join(out, "tile_%d_%d.png" % (i, j)), optimize=True)
            meta["tiles"].append({"i": i, "j": j, "centre": [x0 + TILE / 2, z0 + TILE / 2]})
            print("tile", i, j, flush=True)
    json.dump(meta, open(os.path.join(out, "tiles.json"), "w"), indent=1)
    core = PX - 2 * MARGIN
    big = np.zeros((core * n_side, core * n_side, 3), np.uint8)
    for j in range(n_side):
        for i in range(n_side):
            t = np.asarray(Image.open(os.path.join(out, "tile_%d_%d.png" % (i, j))))
            big[j * core : (j + 1) * core, i * core : (i + 1) * core] = t[MARGIN:-MARGIN, MARGIN:-MARGIN]
    Image.fromarray(big).resize((1600, 1600), Image.LANCZOS).save(os.path.join(out, "look.jpg"), quality=88)
    c = big.shape[0] // 2
    q = big.shape[0] // 16
    Image.fromarray(big[c - q : c + q, c + 3 * q : c + 5 * q]).resize((1000, 1000), Image.NEAREST).save(os.path.join(out, "look_near.png"))


if __name__ == "__main__":
    tiles(os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "A", int(sys.argv[3]) if len(sys.argv) > 3 else N)
