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


def ground_map_v1():
    """The first painted ground (map2-11), in the game until artpass-5: kept as the record of the BEFORE."""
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


# --- THE ART PASS (artpass-5, 2026-11-30; the brief's section 6, his pick B over A the modest one and over the kept
# floor): the same ONE image, repainted. Every flag its own stone (a hue step: a few a little warmer, a few slate, a few
# grey-green; a value step; a slight tilt of light across it), a broad top face (a soft dark seam where a flag meets the
# next, a pale arris toward the low western sun), ONE chipped corner on about a fifth of the flags, the sand thinned in
# wind streaks over the first two studs of its windward (west) side, full to leeward with a pale crest, ripples across
# the wind, deeper and warmer over a joint, a tail of dust downwind gathered in the seams, and olive moss out of a few
# sheltered seams toward the damp rim. Everything stays on the 2-stud grid inside quarry_floor.py's flags and sand.
WIND = np.array([1.0, -0.3]) / np.hypot(1.0, 0.3)  # Blender x, y: the game's wind (1, 0.3) in x, z blows east
ART = {"hue": 0.55, "value": 0.12, "tilt": 0.04, "seam": 0.16, "arris": 0.11, "chips": 0.22, "moss": 0.66, "moss_a": 0.85, "thin": 1.0, "warm": 0.34}
STONES = {"warm": (166, 160, 150), "slate": (122, 134, 154), "green": (140, 150, 142)}


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ground_map():
    """THE PAINTED GROUND IN THE GAME since artpass-5 (2026-11-30; his pick B, "the bolder one", from the game's own
    before / A / B pictures): see ART above. Flags, sand cells and the map's 1024 px over 368 studs as before."""
    s_ = ART
    L = QF.layout()
    n = L["N"]
    px = (np.arange(N) + 0.5) / N * T - T / 2
    sx, tz = np.meshgrid(px, px, indexing="xy")
    bx, by = sx, -tz
    ii = np.clip(np.floor(bx / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    jj = np.clip(np.floor(by / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    fx, fy = bx / QF.CELL - np.floor(bx / QF.CELL), by / QF.CELL - np.floor(by / QF.CELL)
    flagc, tonec, sandc_, inside = L["flag"], L["tone"], L["sand"], L["inside"]
    flag, tone, sand = flagc[ii, jj], tonec[ii, jj], sandc_[ii, jj]
    r = np.hypot(bx, by)

    # --- the cells' sides that are a seam between two flags (the sand is not a flag: its rim is a seam too) -----------
    owner = np.where(sandc_, -1.0, flagc)

    def differs(di, dj):
        return np.roll(owner, (-di, -dj), (0, 1)) != owner
    dW, dE, dS, dN = differs(-1, 0), differs(1, 0), differs(0, -1), differs(0, 1)
    far = 9.0
    pW = np.where(dW[ii, jj], fx * QF.CELL, far)
    pE = np.where(dE[ii, jj], (1 - fx) * QF.CELL, far)
    pS = np.where(dS[ii, jj], fy * QF.CELL, far)
    pN = np.where(dN[ii, jj], (1 - fy) * QF.CELL, far)
    dmin = np.minimum(np.minimum(pW, pE), np.minimum(pS, pN))
    # the flags' own seams under the sand (the sand ignores itself: where it lies over a joint)
    def fdiff(di, dj):
        return np.roll(flagc, (-di, -dj), (0, 1)) != flagc
    uW = np.where(fdiff(-1, 0)[ii, jj], fx * QF.CELL, far)
    uE = np.where(fdiff(1, 0)[ii, jj], (1 - fx) * QF.CELL, far)
    uS = np.where(fdiff(0, -1)[ii, jj], fy * QF.CELL, far)
    uN = np.where(fdiff(0, 1)[ii, jj], (1 - fy) * QF.CELL, far)
    umin = np.minimum(np.minimum(uW, uE), np.minimum(uS, uN))

    # --- each flag's own stone ------------------------------------------------------------------------------------
    tones = np.array(QF.FLAG_TONES, np.float64)
    col = tones[tone].copy()
    h6, h7, h8, h9 = (QF._hash(flag, 0.0, q) for q in (6, 7, 8, 9))
    col = np.where((h6 < 0.14)[..., None], mix(col, STONES["warm"], s_["hue"]), col)
    col = np.where((h6 > 0.84)[..., None], mix(col, STONES["slate"], s_["hue"]), col)
    col = np.where(((h6 > 0.42) & (h6 < 0.54))[..., None], mix(col, STONES["green"], s_["hue"] * 0.8), col)
    col = col * (1.0 - s_["value"] + 2 * s_["value"] * QF._hash(flag, 0.0, 5))[..., None]
    # a slight tilt of light across each flag, about its own middle
    ids, inv = np.unique(flagc, return_inverse=True)
    inv = inv.reshape(flagc.shape)
    cnt = np.bincount(inv.ravel())
    ci = np.bincount(inv.ravel(), weights=L["CI"].ravel()) / cnt
    cj = np.bincount(inv.ravel(), weights=L["CJ"].ravel()) / cnt
    mx, my = (ci[inv][ii, jj] + 0.5) * QF.CELL, (cj[inv][ii, jj] + 0.5) * QF.CELL
    ang = h8 * np.pi * 2
    tilt = ((bx - mx) * np.cos(ang) + (by - my) * np.sin(ang)) / 6.0
    col = col * (1.0 + s_["tilt"] * np.clip(tilt, -1, 1))[..., None]

    # --- today's large patches, rim damp and chalk wear (quarry_ground.py, unchanged numbers) ----------------------
    big = (P.fbm2(bx / 46.0 + 1.7, by / 46.0 - 3.3, 41, 3) - 0.5) * 3.0
    mid = (P.fbm2(bx / 9.0 + 0.4, by / 9.0 + 2.2, 42, 2) - 0.5) * 2.0
    fine = (P.fbm2(bx / 2.2, by / 2.2, 43, 2) - 0.5) * 2.0
    col = np.where((big > 0)[..., None], mix(col, (186, 190, 194), np.clip(big, 0, 1) * 0.45), mix(col, (118, 126, 122), np.clip(-big, 0, 1) * 0.4))
    edge = np.clip(1.0 - (QF.RADIUS - r) / 14.0, 0, 1) * np.clip(0.6 + 0.4 * mid, 0, 1)
    col = mix(col, (112, 122, 104), edge * 0.35)
    wear = np.clip(1.0 - r / 62.0, 0, 1) ** 1.3 * np.clip(0.55 + 0.45 * mid, 0, 1)
    col = mix(col, (204, 202, 194), wear * 0.32)

    # --- the broad top face: a dark seam all round, a pale arris toward the low western sun -------------------------
    seam = 1.0 - smooth(0.15, 1.15, dmin)
    col = mix(col, (96, 102, 104), seam * s_["seam"] * 1.6)
    lit = 1.0 - smooth(0.2, 0.95, np.minimum(pW, pS))
    col = mix(col, (214, 216, 214), lit * s_["arris"] * 1.5)

    # --- sand: the drifts, thinned to windward --------------------------------------------------------------------
    def cell_at(x, y, arr):
        a = np.clip(np.floor(x / QF.CELL).astype(int) + n, 0, 2 * n - 1)
        b = np.clip(np.floor(y / QF.CELL).astype(int) + n, 0, 2 * n - 1)
        return arr[a, b]
    cover = sum(cell_at(bx - WIND[0] * d, by - WIND[1] * d, sandc_).astype(np.float64) for d in (0.8, 1.6, 2.4, 3.2)) / 4.0
    lee = sum(cell_at(bx + WIND[0] * d, by + WIND[1] * d, sandc_).astype(np.float64) for d in (1.5, 3.0)) / 2.0
    along, across = bx * WIND[0] + by * WIND[1], -bx * WIND[1] + by * WIND[0]
    streak = P.fbm2(along / 11.0 + 3.1, across / 2.4 - 1.2, 71, 2)
    thick = cover * 1.6 + (streak - 0.5) * 0.5 + 0.25  # thin only in the first two studs: a small patch keeps its body
    alpha = np.where(sand, smooth(0.1, 0.6, thick), 0.0) * s_["thin"]
    ripple = 0.5 + 0.5 * np.sin(along / 0.95 + mid * 2.0 + across * 0.12)
    sandc = np.zeros_like(col) + QF.SAND_RGB
    sandc = sandc * (0.93 + 0.09 * ripple + 0.04 * fine)[..., None]
    sandc = mix(sandc, (204, 146, 92), edge * 0.45)
    sandc = mix(sandc, (226, 150, 82), (1.0 - smooth(0.0, 0.9, umin)) * s_["warm"] * 1.4)  # deeper and warmer over a joint
    sandc = mix(sandc, (255, 214, 150), np.where(sand, (1.0 - lee) * 0.22 * smooth(0.5, 1.0, cover), 0.0))  # the lee crest
    # sand blown onto the stone: a tail downwind of each drift, gathered in the seams
    dust = soft(sandc_, 3)
    tail = np.maximum(dust[ii, jj], cell_at(bx - WIND[0] * 4.0, by - WIND[1] * 4.0, dust) * 0.9)
    stone_dust = np.clip(tail * 1.4, 0, 1) * (0.28 + 0.5 * seam * s_["warm"] / 0.22)
    col = mix(col, QF.SAND_RGB, np.clip(stone_dust, 0, 0.8) * (~sand))

    # --- chipped corners ------------------------------------------------------------------------------------------
    chip = np.zeros(col.shape[:2])
    frac = np.zeros(col.shape[:2])
    stone_cell = inside & ~sandc_
    hc = QF._hash(L["CI"].astype(float), L["CJ"].astype(float), 12)
    types = ((dW, dS, fx, fy), (dW, dN, fx, 1 - fy), (dE, dS, 1 - fx, fy), (dE, dN, 1 - fx, 1 - fy))
    cand = (types[0][0] & types[0][1]) | (types[1][0] & types[1][1]) | (types[2][0] & types[2][1]) | (types[3][0] & types[3][1])
    cand &= stone_cell & (QF._hash(flagc, 0.0, 7) < s_["chips"])
    best = np.zeros(len(ids))
    np.maximum.at(best, inv[cand], hc[cand])
    one = cand & (hc >= best[inv])  # ONE chipped corner a flag, never an octagon
    size = (0.9 + 0.6 * QF._hash(L["CI"].astype(float), L["CJ"].astype(float), 13))[ii, jj]
    taken = np.zeros(col.shape[:2], bool)
    for (a, b, da, db) in types:
        here = (one & a & b)[ii, jj] & ~taken
        d = (da + db) * QF.CELL
        chip = np.maximum(chip, np.where(here & (d < size), 1.0, 0.0))
        frac = np.maximum(frac, np.where(here & (d >= size) & (d < size + 0.4), 1.0, 0.0))
        taken |= here
    col = mix(col, (110, 116, 108), chip * 0.7)
    col = mix(col, (204, 208, 210), frac * 0.4)

    # --- moss in a few sheltered seams, toward the damp rim -------------------------------------------------------
    where = P.fbm2(bx / 26.0 - 4.0, by / 26.0 + 9.0, 81, 2)
    creep = P.fbm2(bx / 1.6, by / 1.6, 82, 2)
    damp = smooth(40.0, 150.0, r)
    moss = smooth(s_["moss"], s_["moss"] + 0.08, where * (0.75 + 0.25 * damp)) * (1.0 - smooth(0.2, 0.7 + 1.2 * creep, np.minimum(pE, pN)))
    col = mix(col, (118, 128, 82), np.clip(moss, 0, 1) * s_["moss_a"] * (~sand) * (1.0 - chip))

    col = col * (1 - alpha)[..., None] + sandc * alpha[..., None]
    col = col * (1 + 0.035 * fine)[..., None]
    col[r > QF.RADIUS + 2] = QF.EDGE_RGB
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
