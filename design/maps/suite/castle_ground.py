"""MAP 4's FLOOR PAINT (map4s-1, 2026-12-02): the picture under the studs of the cut courtyard floor, and its stone grain. The quarry's
method (his benchmark, "THE BENCHMARK RULING" in Arena Maps.md) in this map's own stone.

    python castle_ground.py <out folder> [px]
        -> ground_map.png (px square over 368 studs: column = +x, row = +z, Roblox axes), stone_grain.png (512 over 16 studs), look.jpg

THE FLAGS READ BEFORE THE STUDS: the same polygons castle_floor.py cuts (so picture and meshes always agree). Each flag has its
key's tone moved a hair in value and temperature; its edges toward the SUN catch light in broken stretches and the far ones sit
in shade; sand lies in the joints and thins out over the stone beside them; worn flags are smoother and paler in their middles.
No bright flecks or dashes on the stone (his ruling, 2026-12-01), no medallion, nothing that reads as a road.
The colours were chosen ON THE FLOOR in the game's light (work/map4s-1): never retune them by number or in Blender.
"""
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
import paint as P  # noqa: E402

T = 368.0
SUN = np.array([-0.5, 0.866])  # toward the sun, Roblox x, z (light A: over the lobby's left shoulder)
C = {  # the picture's colours
    "StoneA": (176, 150, 112), "StoneB": (158, 138, 108), "StoneC": (180, 144, 98), "StoneWorn": (190, 168, 132),
    "Joint": (118, 94, 68), "BrickA": (152, 78, 60), "BrickB": (134, 66, 54), "Kerb": (116, 104, 92),
    "Gold": (204, 154, 78), "Blue": (78, 98, 138), "Steel": (164, 170, 176),  # the centrepiece's stones (castle_emblem.py)
}


def fbm(X, Z, s, seed, oc=3):
    q = 4 if X.shape[0] > 1024 else 2  # on a coarser grid and drawn up: these are soft fields
    x, z = X[::q, ::q], Z[::q, ::q]
    return ndi.zoom(P.fbm3(x * s, z * s, np.full_like(x, seed * 7.31), seed, oc), q, order=1, mode="nearest", grid_mode=True) - 0.5


def ground_map(px, emblem=None):
    ids = Image.new("I", (px, px), 0)
    d = ImageDraw.Draw(ids)
    polys, base = [], [C["Joint"]]
    k = px / T
    rng = np.random.default_rng(17)
    meta = [(0.0, 0.0)]
    for key, q in CF.ordered(emblem):
        if key == "Joint":  # the centrepiece's joints (a joint is never in the picture: below)
            d.polygon([((x + T / 2) * k, (-y + T / 2) * k) for x, y in q], fill=0)
            continue
        polys.append(key)
        d.polygon([((x + T / 2) * k, (-y + T / 2) * k) for x, y in q], fill=len(polys))
        v = rng.normal(0, 0.030 if key.startswith("Stone") else 0.05)
        w = rng.normal(0, 0.016)  # warmer or cooler
        c = np.array(C[key], float) * (1 + v) * np.array([1 + w, 1.0, 1 - w * 1.4])
        base.append(tuple(c))
        meta.append((1.0 if key.startswith("Stone") else 0.5, 1.0 if key == "StoneWorn" else 0.0))
    ids = np.asarray(ids).astype(int)
    # the joints are meshes of their own (flat sand): under them the picture carries the nearest stone's paint on, so a joint's edge is the
    # cut itself at any distance and never a soft line of the picture
    _d, (jz, jx) = ndi.distance_transform_edt(ids == 0, return_indices=True)
    ids = ids[jz, jx]
    base, meta = np.array(base), np.array(meta)
    g = (np.arange(px) + 0.5) / k - T / 2
    X, Z = np.meshgrid(g, g)
    img = base[ids]
    stone, worn = meta[ids][..., 0], meta[ids][..., 1]
    edge = np.zeros_like(ids, bool)
    edge[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    edge[:, :-1] |= ids[:, 1:] != ids[:, :-1]
    edge[1:] |= ids[1:] != ids[:-1]
    edge[:-1] |= ids[1:] != ids[:-1]
    dist = ndi.distance_transform_edt(~edge) / k  # studs from the piece's edge
    soft = ndi.gaussian_filter(dist, 1.6 * px / 2048)
    out = -np.stack([ndi.sobel(soft, 1), ndi.sobel(soft, 0)], -1)  # toward the nearest edge (its slope: no combed edges)
    out /= np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-6)
    toward = out @ SUN
    patch = fbm(X, Z, 0.16, 3)  # where an edge is whole enough to catch light
    S = P.smoothstep
    lit = S(0.15, 0.75, toward) * S(1.15, 0.35, dist) * S(-0.04, 0.12, patch) * stone
    dark = S(0.1, 0.8, -toward) * S(1.3, 0.3, dist) * stone
    img = img * (1 + 0.15 * lit - 0.12 * dark)[..., None]
    # sand: in every joint, thinning over the stone beside it where a slow field lets it lie
    lie = S(-0.02, 0.22, fbm(X, Z, 0.022, 5) + 0.35 * fbm(X, Z, 0.12, 6))
    sand = np.clip(lie * S(2.6, 0.2, dist + 2.2 * fbm(X, Z, 0.5, 8)), 0, 1) * 0.34 * (stone > 0)
    img = img * (1 - sand[..., None]) + np.array(C["Joint"], float) * 1.22 * sand[..., None]
    # the stone itself: slow calm clouds; a worn flag smoother and paler in its middle
    img = img * (1 + (0.075 * fbm(X, Z, 0.05, 11) + 0.06 * fbm(X, Z, 0.32, 12, 2)) * np.where(ids > 0, 1.0, 1.6))[..., None]
    img = img * (1 + 0.05 * worn * S(1.0, 5.0, dist))[..., None]
    # the whole floor: a little deeper toward the rim, so the middle is where the eye rests
    r = np.hypot(X, Z)
    img = img * (1 - 0.05 * S(90.0, 180.0, r))[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def stone_grain(size=512, seed=23):
    """Tooled limestone on a clear ground, seamless, 16 studs: soft short chisel marks in two leanings, small pits. Faint on purpose."""
    rng = np.random.default_rng(seed)
    val, al = np.zeros((size, size)), np.zeros((size, size))
    yy, xx = np.mgrid[-14:15, -14:15].astype(float)
    for _ in range(1500):
        a = math.radians(rng.choice((32.0, 58.0)) + rng.normal(0, 7))
        u, v = xx * math.cos(a) + yy * math.sin(a), -xx * math.sin(a) + yy * math.cos(a)
        L, w = rng.uniform(5, 11), rng.uniform(0.8, 1.5)
        m = np.exp(-((u / L) ** 4) - (v / w) ** 2) * rng.uniform(0.12, 0.3)
        x, y = rng.integers(0, size, 2)
        ii, jj = (y + yy.astype(int)) % size, (x + xx.astype(int)) % size
        light = 1.0 if rng.random() < 0.4 else 0.0
        val[ii, jj] = np.where(m > al[ii, jj], light, val[ii, jj])
        al[ii, jj] = np.maximum(al[ii, jj], m)
    for _ in range(420):  # pits
        x, y = rng.integers(0, size, 2)
        rad = rng.uniform(1.0, 2.6)
        m = np.exp(-((xx ** 2 + yy ** 2) / rad ** 2) ** 2) * rng.uniform(0.3, 0.5)
        ii, jj = (y + yy.astype(int)) % size, (x + xx.astype(int)) % size
        val[ii, jj] = np.where(m > al[ii, jj], 0.0, val[ii, jj])
        al[ii, jj] = np.maximum(al[ii, jj], m)
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = np.where(val[..., None] > 0.5, (236, 220, 188), (84, 66, 52))
    out[..., 3] = np.round(np.clip(al, 0, 1) * 255)
    return out


if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1])
    px = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
    os.makedirs(out, exist_ok=True)
    m = ground_map(px * 2).reshape(px, 2, px, 2, 3).mean((1, 3)).astype(np.uint8) if px <= 1024 else ground_map(px)
    Image.fromarray(m).save(os.path.join(out, "ground_map.png"), optimize=True)
    Image.fromarray(stone_grain(), "RGBA").save(os.path.join(out, "stone_grain.png"), optimize=True)
    c = m.shape[0] // 2
    q = m.shape[0] // 8
    Image.fromarray(np.concatenate([np.asarray(Image.fromarray(m).resize((1000, 1000), Image.LANCZOS)), np.asarray(Image.fromarray(m[c - q:c + q, c - q:c + q]).resize((1000, 1000), Image.BICUBIC))], 1)).save(os.path.join(out, "look.jpg"), quality=88)
    print("ground", m.shape, "mean", m.reshape(-1, 3).mean(0).round())
