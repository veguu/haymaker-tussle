"""Map 3's painted ground under the studs and its snow grain (map3-5, 2026-11-28). Plain Python (numpy, PIL):

    python harbour_ground.py          # -> design/maps/out/suite/harbour_ground/ground_map.png, snow_grain.png

Map 1's and Map 2's method (ground_map_image.py life-4, quarry_ground.py map2-11): ONE opaque map under the studs over the
floor meshes (Texture HT_GroundMap, 1024 px over 368 studs, the image's middle on the arena's centre, ZIndex 1; s = world
+X along a row, t = world +Z down the rows) and a seamless grain tile over it (8 studs, Transparency 0.3, ZIndex 2, phones
skip it), the studs on top (ZIndex 3). The floor's own layout (harbour_floor.py) decides every cell, so the paint and the
meshes agree. For the frozen harbour (his pick, kind "1"):
  - SNOW: packed and CALM (no ripples or streaks: he did not pick them), whiter on soft crests and cool blue in the
    hollows, a little whiter toward the rim where the cornice rolls over; a darker ring round the plates and the banks;
  - WORN (the middle, the spawn ring): grey-blue, scuffed, soft where it meets the snow;
  - the STREAM: clear ice, pale at its banks to deeper blue in the middle, a few faint fish under it, W's FROST creeping
    in from the banks;
  - E's ICE PATCHES: blue ice with NO lines (owner map3-5, "i HATE the lines through these little ice puddles"; no
    cracks, no plate tones) but its own pattern, HIS PICK from a sheet of four: MARBLED SLUSH, swirls of white slush
    frozen inside the ice; a gentle mottle, a soft frosty rim, a few faint fish under it;
  - the GRAIN: snow sparkle (tiny bright specks), cool blue-grey grains, a few ice glints, on a clear ground.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import harbour_floor as HF  # noqa: E402
import paint as P  # noqa: E402  (design/maps/paint.py: numpy only)

OUT = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "harbour_ground"))
NPX, T = 1024, 368.0


def mix(a, b, t):
    t = np.asarray(t, np.float64)
    if t.ndim == np.ndim(a) - 1:
        t = t[..., None]
    return a + (np.asarray(b, np.float64) - a) * t


def box_blur(a, r):
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
        a = (c[2 * r + 1 :] - c[: -2 * r - 1]) if ax == 0 else (c[:, 2 * r + 1 :] - c[:, : -2 * r - 1])
        a = a / (2 * r + 1)
    return a


def ground_map(seed=7, pattern="marble"):
    """pattern="marble" (HIS PICK, map3-5 option 4: "I like marbled slugh"): swirls of white slush frozen inside the
    patches' ice, no lines; pattern=None paints the patches plain (for comparison only)."""
    rng = np.random.default_rng(seed)
    L = HF.layout()
    k = (np.arange(NPX) + 0.5) / NPX * T - T / 2
    s, t = np.meshgrid(k, k, indexing="xy")
    bx, by = s, -t  # Blender x, y
    ii = np.clip(np.floor((bx + HF.R) / HF.CELL).astype(int), 0, HF.N - 1)
    jj = np.clip(np.floor((by + HF.R) / HF.CELL).astype(int), 0, HF.N - 1)
    snow, trod, stream, plate = (L[k_][jj, ii] for k_ in ("snow", "trod", "stream", "plate"))
    r = np.hypot(bx, by)
    big = (P.fbm2(bx / 40.0 + 2.1, by / 40.0 - 1.3, 71, 3) - 0.5) * 3.0
    mid = (P.fbm2(bx / 8.0 + 0.4, by / 8.0 + 3.2, 72, 2) - 0.5) * 2.0
    fine = (P.fbm2(bx / 1.8, by / 1.8, 73, 2) - 0.5) * 2.0
    # SNOW, wind-packed
    col = np.zeros(bx.shape + (3,)) + HF.SNOW_RGB
    col = np.where((big > 0)[..., None], mix(col, (234, 240, 248), np.clip(big, 0, 1) * 0.4), mix(col, (176, 190, 214), np.clip(-big, 0, 1) * 0.35))
    # (no wind streaks: they read as the round-2 ripples he did not pick; the floor stays calm, Arena Maps)
    rim =np.clip((r - 166.0) / 14.0, 0, 1) * np.clip(0.6 + 0.4 * mid, 0, 1)
    col = mix(col, (230, 236, 246), rim * 0.4)
    # WORN: grey-blue, scuffed, soft into the snow
    tf = box_blur(L["trod"].astype(np.float64), 1)[jj, ii]
    worn = np.zeros_like(col) + HF.TROD_RGB
    worn = worn * (0.95 + 0.06 * (mid > 0.1) + 0.04 * fine)[..., None]
    worn = mix(worn, (150, 160, 176), np.clip(-big, 0, 1) * 0.3)
    col = np.where(~(stream | plate)[..., None], mix(col, worn, np.clip(tf * 1.25, 0, 1) * (trod | snow)), col)
    # a darker ring of snow round the plates and the stream's banks (the picture's)
    ring_p = HF.grow(L["plate"], 1)[jj, ii] & ~plate & ~stream
    ring_s = HF.grow(L["stream"], 1)[jj, ii] & ~stream
    col[ring_p] *= 0.92
    col[ring_s] *= 0.94
    # E's ICE PATCHES: ONE smooth piece each, NO cracks and NO plate-by-plate tones (owner 2026-11-28, map3-5: "i HATE the
    # lines through these little ice puddles"): E's blue with a gentle mottle, a little deeper inside, a soft frosty rim
    # inside the edge (a smooth band, not the stream's feathery frost), the faint fish soft under the ice
    pp = plate.astype(np.float64)
    prad = max(1, int(round(1.6 * NPX / T)))
    pdepth = np.clip((box_blur(box_blur(pp, prad), prad) - 0.5) * 2.4, 0, 1)
    pcol = np.zeros_like(col) + HF.PATCH_RGB
    pcol = pcol * (0.95 + 0.07 * P.fbm2(bx / 9.0 + 5.0, by / 9.0 - 2.0, 77, 3))[..., None]
    pcol = mix(pcol, (124, 158, 182), pdepth * 0.35)
    pcol = mix(pcol, HF.PATCH_RIM, np.clip(1.0 - pdepth * 2.2, 0, 1) * 0.65)
    if pattern == "marble":  # domain-warped bands of white slush, soft-edged
        wx = P.fbm2(bx / 14.0 + 3.0, by / 14.0, 78, 3)
        wy = P.fbm2(bx / 14.0, by / 14.0 + 7.0, 79, 3)
        u = P.fbm2(bx / 7.0 + wx * 3.0, by / 7.0 + wy * 3.0, 80, 3)
        band = np.clip(1.0 - np.abs(np.sin(u * 14.0)) / 0.35, 0, 1)
        pcol = mix(pcol, (228, 238, 247), band * 0.7 * np.clip(pdepth * 3.0, 0, 1))
    fish = box_blur(L["fish"][jj, ii].astype(np.float64), 2)
    pcol = mix(pcol, HF.FISH_RGB, np.clip(fish * 1.3, 0, 1) * 0.6)
    col = np.where(plate[..., None], pcol, col)
    # the STREAM: clear ice, pale at its banks to deep blue in the middle, faint fish, frost from the banks
    sp = stream.astype(np.float64)
    rad = int(round(3.9 * NPX / T))
    depth = np.clip((box_blur(box_blur(sp, rad), rad) - 0.5) * 2.2, 0, 1)
    depth = depth * depth * (3 - 2 * depth)
    ice = (np.array(HF.ICE_EDGE, float) + (np.array(HF.ICE_DEEP, float) - np.array(HF.ICE_EDGE, float)) * depth[..., None])
    ice = ice * (0.96 + 0.08 * (P.fbm2(bx / 16.0, by / 16.0, 74, 3)))[..., None]
    ys, xs = np.nonzero((stream & (depth > 0.45))[::6, ::6])
    for q in rng.choice(len(ys), size=min(9, len(ys)), replace=False):
        cy, cx = ys[q] * 6, xs[q] * 6
        for s_ in range(-5, 6):
            yy, xx = np.mgrid[-4:5, -4:5]
            rr = 2.6 - abs(s_) * 0.22
            m = yy ** 2 + xx ** 2 <= rr * rr
            y0, x0 = int(cy + s_ * 0.3), int(cx + s_ * 0.9)
            for dy, dx in zip(yy[m], xx[m]):
                py, px = y0 + dy, x0 + dx
                if 0 <= py < NPX and 0 <= px < NPX and stream[py, px]:
                    ice[py, px] *= 0.9
    frost = (depth + (P.fbm2(bx / 5.4, by / 5.4, 75, 3) - 0.5) * 0.7) < 0.42
    fcol = np.array(HF.FROST_RGB, float) * (0.96 + 0.06 * P.fbm2(bx / 1.1, by / 1.1, 76, 2))[..., None]
    ice = np.where(frost[..., None], fcol, ice)
    col = np.where(stream[..., None], ice, col)
    col = col * (1 + 0.02 * fine)[..., None]
    col[r > HF.R + 2] = HF.EDGE_RGB
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


def snow_grain(size=256, seed=13):
    """Snow grit on a clear ground, seamless: tiny bright sparkles, cool blue-grey grains, a few small ice glints. In Studio:
    Texture HT_SnowGrain, StudsPerTile 8 (32 px a stud), Transparency 0.3, ZIndex 2 (phones skip it)."""
    rng = np.random.default_rng(seed)
    img = np.zeros((size, size, 4), np.float64)

    def dot(x, y, rad, c, a):
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad + 0.5:
                    px, py = (x + dx) % size, (y + dy) % size
                    if a > img[py, px, 3]:
                        img[py, px] = (c[0], c[1], c[2], a)
    for _ in range(1800):  # cool grains (shadowed crystals)
        x, y = rng.integers(0, size, 2)
        dot(int(x), int(y), 0, (150, 166, 192), rng.uniform(0.25, 0.45))
    for _ in range(2200):  # sparkle
        x, y = rng.integers(0, size, 2)
        dot(int(x), int(y), 0, (252, 254, 255), rng.uniform(0.5, 0.85))
    for _ in range(45):  # small ice glints: a plus of bright pale blue
        x, y = (int(v) for v in rng.integers(0, size, 2))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            dot(x + dx, y + dy, 0, (236, 248, 255), 0.9 if (dx, dy) == (0, 0) else 0.6)
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = img[..., :3].astype(np.uint8)
    out[..., 3] = np.round(img[..., 3] * 255).astype(np.uint8)
    return out


if __name__ == "__main__":
    from PIL import Image

    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(ground_map(), "RGB").save(os.path.join(OUT, "ground_map.png"), optimize=True)
    if "--plain" in sys.argv:  # the patches without the slush, for comparison
        Image.fromarray(ground_map(pattern=None), "RGB").save(os.path.join(OUT, "ground_map_plain.png"), optimize=True)
    Image.fromarray(snow_grain(), "RGBA").save(os.path.join(OUT, "snow_grain.png"), optimize=True)
    for f in ("ground_map.png", "snow_grain.png"):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
