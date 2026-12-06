"""THE QUARRY's METAL GRAIN (M3, 2026-12-06): the fine detail over the metal plates (his ruling: "i WANT them to look like metal
plates, not stone"), replacing the limestone grit of quarry_ground.stone_grain() (its dark specks and lichen dots read as stone).
Seamless, on a clear ground. In Studio: Texture HT_StoneGrain (the name kept: the phone rule hides it), 8 studs a tile (32 px a
stud), Transparency 0.3, ZIndex 2.

    python quarry_metal_grain.py <out.png>
  - brushed streaks along one way (each plate's own direction is in the big picture; this only adds the fine lines),
  - faint light scuffs (short soft arcs from boots), a few pale sand grains caught in it; no dark specks, no lichen.
"""
import sys

import numpy as np
from PIL import Image


def grain(size=256, seed=21):
    rng = np.random.default_rng(seed)
    a = np.zeros((size, size), np.float64)  # signed brightness: + light, - dark
    # brushed: each row a random value, smoothed a little along the row, wrapped
    rows = rng.normal(0, 1, (size, 1)) * np.ones((1, size))
    rows += np.roll(rng.normal(0, 0.6, (size, size)), 0, 1)
    k = np.ones(9) / 9
    rows = np.apply_along_axis(lambda r: np.convolve(np.concatenate([r[-4:], r, r[:4]]), k, "valid"), 1, rows)
    a += rows * 0.28
    yy, xx = np.mgrid[0:size, 0:size]
    for _ in range(18):  # boot scuffs: soft arcs, light
        cx, cy = rng.uniform(0, size, 2)
        rad = rng.uniform(18, 60)
        a0, span = rng.uniform(0, 2 * np.pi), rng.uniform(0.4, 1.2)
        dx = (xx - cx + size / 2) % size - size / 2
        dy = (yy - cy + size / 2) % size - size / 2
        d = np.abs(np.hypot(dx, dy) - rad)
        ang = (np.arctan2(dy, dx) - a0) % (2 * np.pi)
        a += np.where((d < 1.2) & (ang < span), 0.45 * (1 - d / 1.2), 0.0)
    img = np.zeros((size, size, 4), np.float64)
    light = np.clip(a, 0, None)
    dark = np.clip(-a, 0, None)
    alpha = np.clip(light * 0.55 + dark * 0.35, 0, 0.75)
    col = np.where((a > 0)[..., None], np.array([226, 230, 236.0]), np.array([86, 90, 98.0]))
    img[..., :3] = col
    img[..., 3] = alpha
    for _ in range(90):  # sand grains caught in the brushing
        x, y = rng.integers(0, size, 2)
        img[y, x] = (232, 188, 128, rng.uniform(0.5, 0.8))
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = np.clip(img[..., :3], 0, 255).astype(np.uint8)
    out[..., 3] = np.round(img[..., 3] * 255).astype(np.uint8)
    return out


if __name__ == "__main__":
    Image.fromarray(grain(), "RGBA").save(sys.argv[1])
    print("saved", sys.argv[1])
