"""Map 2's painted ground under the studs and its stone grain (map2-11, 2026-11-26). Plain Python (numpy, PIL):

    python quarry_ground.py            # -> design/maps/out/suite/quarry_ground/ground_map.png, stone_grain.png

The owner: "add textures too/or coloring idk what it was but like how u added it to map 1", then "i meant AND
coloring, nor or, so add both". Map 1's method (ground_map_image.py, life-4): ONE opaque map under the studs over the
floor meshes (Texture HT_GroundMap, 1024 px over 368 studs, the image's middle on the arena's centre, ZIndex 1) and a
seamless grain tile over it (HT_GrassGrain, 8 studs, ZIndex 2, phones skip it), the studs on top (ZIndex 3).
For the old quarry:
  - the MAP: every flag its own tone from the build's own layout (quarry_floor.py), sun-bleached and darker damp
    patches across the floor, a damp mossy darkening toward the rim, chalk wear in the middle, the sand drifts with
    their own ripple and damp edges, and a dusting of sand blown onto the stone round them;
  - the GRAIN: limestone grit (light and dark specks, small pits) and tiny dots of lichen, on a clear ground.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import paint as P  # noqa: E402  (design/maps/paint.py: numpy only)
import quarry_floor as QF  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "quarry_ground"))
N, T = 1024, 368.0


def mix(a, b, t):
    t = np.asarray(t, np.float64)
    if t.ndim == a.ndim - 1:
        t = t[..., None]
    return a + (np.asarray(b, np.float64) - a) * t


def soft(mask, passes=3):
    m = mask.astype(np.float64)
    for _ in range(passes):
        m = (m + np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 5.0
    return m


def ground_map():
    L = QF.layout()
    n = L["N"]
    k = (np.arange(N) + 0.5) / N * T - T / 2
    s, t = np.meshgrid(k, k, indexing="xy")  # s: world +X along a row, t: world +Z down the rows (Map 1's layout)
    bx, by = s, -t  # Blender x, y
    ii = np.clip(np.floor(bx / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    jj = np.clip(np.floor(by / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    flag, tone, sand = L["flag"][ii, jj], L["tone"][ii, jj], L["sand"][ii, jj]
    r = np.hypot(bx, by)
    tones = np.array(QF.FLAG_TONES, np.float64)
    col = tones[tone] * (0.96 + 0.08 * QF._hash(flag, 0.0, 5))[..., None]
    big = (P.fbm2(bx / 46.0 + 1.7, by / 46.0 - 3.3, 41, 3) - 0.5) * 3.0
    mid = (P.fbm2(bx / 9.0 + 0.4, by / 9.0 + 2.2, 42, 2) - 0.5) * 2.0
    fine = (P.fbm2(bx / 2.2, by / 2.2, 43, 2) - 0.5) * 2.0
    col = np.where((big > 0)[..., None], mix(col, (186, 190, 194), np.clip(big, 0, 1) * 0.45), mix(col, (118, 126, 122), np.clip(-big, 0, 1) * 0.4))
    edge = np.clip(1.0 - (QF.RADIUS - r) / 14.0, 0, 1) * np.clip(0.6 + 0.4 * mid, 0, 1)
    col = mix(col, (112, 122, 104), edge * 0.35)  # damp and mossy toward the rim
    wear = np.clip(1.0 - r / 62.0, 0, 1) ** 1.3 * np.clip(0.55 + 0.45 * mid, 0, 1)
    col = mix(col, (204, 202, 194), wear * 0.32)  # chalk worn into the middle
    # sand blown onto the stone round the drifts
    dust = soft(L["sand"], 3)[ii, jj]
    col = mix(col, QF.SAND_RGB, np.clip(dust * 1.4, 0, 1) * 0.35 * (~sand))
    # the drifts themselves: ripples across them, damp and darker at their edges near the rim
    ripple = 0.5 + 0.5 * np.sin((bx * 0.8 + by * 0.6) / 1.6 + mid * 2.0)
    sandc = np.zeros_like(col) + QF.SAND_RGB
    sandc = sandc * (0.94 + 0.08 * ripple + 0.04 * fine)[..., None]
    sandc = mix(sandc, (204, 146, 92), edge * 0.45)  # damp orange sand toward the rim
    col = np.where(sand[..., None], sandc, col)
    col = col * (1 + 0.035 * fine)[..., None]
    outside = r > QF.RADIUS + 2
    col[outside] = QF.EDGE_RGB
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


def stone_grain(size=256, seed=11):
    """Limestone grit on a clear ground, seamless: light and dark specks, small pits, tiny dots of yellow and orange
    lichen. In Studio: Texture HT_StoneGrain, StudsPerTile 8 (32 px a stud), Transparency 0.3, ZIndex 2 (phones skip it)."""
    rng = np.random.default_rng(seed)
    img = np.zeros((size, size, 4), np.float64)

    def dot(x, y, rad, c, a):
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad + 0.5:
                    px, py = (x + dx) % size, (y + dy) % size
                    if a > img[py, px, 3]:
                        img[py, px] = (c[0], c[1], c[2], a)
    for _ in range(2600):  # specks
        x, y = rng.integers(0, size, 2)
        light = rng.random() < 0.5
        dot(int(x), int(y), 0, (226, 228, 230) if light else (74, 80, 90), rng.uniform(0.35, 0.6))
    for _ in range(260):  # small pits
        x, y = rng.integers(0, size, 2)
        dot(int(x), int(y), int(rng.integers(1, 3)), (88, 94, 104), rng.uniform(0.4, 0.6))
    for _ in range(70):  # lichen dots
        x, y = rng.integers(0, size, 2)
        c = (184, 190, 98) if rng.random() < 0.7 else (214, 150, 72)
        dot(int(x), int(y), int(rng.integers(1, 3)), c, rng.uniform(0.5, 0.75))
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = img[..., :3].astype(np.uint8)
    out[..., 3] = np.round(img[..., 3] * 255).astype(np.uint8)
    return out


if __name__ == "__main__":
    from PIL import Image

    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(ground_map(), "RGB").save(os.path.join(OUT, "ground_map.png"), optimize=True)
    Image.fromarray(stone_grain(), "RGBA").save(os.path.join(OUT, "stone_grain.png"), optimize=True)
    for f in ("ground_map.png", "stone_grain.png"):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
