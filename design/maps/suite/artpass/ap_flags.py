"""Arena art pass, piece 5 (HANDOFF "artpass-5", 2026-11-30): MAP 2's FLAGSTONES, BEFORE AND AFTER (working copy).

    python ap_flags.py            # -> design/maps/out/suite/artpass5/ground_{before,A,B}.png (1024 px, as the game's)

Map 2's floor in the game is flat-colour meshes (4 stone tones, sand, joints, edge) with ONE painted image over the
flags and the sand (HT_GroundMap, 1024 px over 368 studs, quarry_ground.py), a grain tile and the studs on top. So the
brief's flagstone paint is a repaint of that ONE image: no mesh changes, no new texture, the same memory.
BEFORE = quarry_ground.ground_map_v1() (the image that was in the game, 96417026874933; quarry_ground.ground_map()
is his pick B since the same day, so this file is the RECORD of the comparison).
AFTER (the brief's section 6, "keep the blue-grey studded flagstones, warm apricot sand patches, existing edge and
flush joints"), everything kept on the 2-stud grid and inside today's flag and sand layout (quarry_floor.py):
  - every flag its own stone: a modest hue step (most blue-grey, a few a little warmer, a few slate, a few
    grey-green) and value step, and a slight tilt of light across it, so neighbours part without lines;
  - a broad top face: a soft dark seam where a flag meets the next, a pale arris on the edge that faces the low sun;
  - an occasional chipped corner: a small dark break with a pale fresh edge, on a flag's outer corner;
  - the sand inside its own cells: thinned in wind streaks on the windward (west) side so stone shows through, full
    and crisp to leeward, ripples across the wind, warmer and deeper where it lies over a joint, and gathered in the
    seams of the stone just downwind;
  - olive moss creeping out of a few sheltered seams, toward the damp rim only.
A = modest (the brief's word), B = the same features bolder (larger steps, more chips and moss).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
sys.path.insert(0, SUITE)
sys.path.insert(0, os.path.dirname(SUITE))
import paint as P  # noqa: E402
import quarry_floor as QF  # noqa: E402
import quarry_ground as QG  # noqa: E402

OUT = os.path.normpath(os.path.join(SUITE, "..", "out", "suite", "artpass5"))
N, T = QG.N, QG.T
WIND = np.array([1.0, -0.3]) / np.hypot(1.0, 0.3)  # Blender x, y: the game's wind (1, 0.3) in x, z blows east

# strength of each feature: (A modest, B bolder)
S = {
    "hue": (0.30, 0.55), "value": (0.07, 0.12), "tilt": (0.025, 0.04), "seam": (0.10, 0.16), "arris": (0.07, 0.11),
    "chips": (0.10, 0.22), "moss": (0.74, 0.66), "moss_a": (0.7, 0.85), "thin": (1.0, 1.0), "warm": (0.22, 0.34),
}
STATS = {}
STONES = {"warm": (166, 160, 150), "slate": (122, 134, 154), "green": (140, 150, 142)}


def mix(a, b, t):
    return QG.mix(a, b, t)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ground_map(which):
    k = 0 if which == "A" else 1
    s_ = {name: v[k] for name, v in S.items()}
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
    dust = QG.soft(sandc_, 3)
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

    STATS[which] = {"sand kept (share of today's sand area)": round(float(alpha[sand].mean()), 3), "moss (share of the stone)": round(float((np.clip(moss, 0, 1) * (~sand))[r < QF.RADIUS].mean()), 4), "chips": int(one.sum())}
    col = col * (1 - alpha)[..., None] + sandc * alpha[..., None]
    col = col * (1 + 0.035 * fine)[..., None]
    col[r > QF.RADIUS + 2] = QF.EDGE_RGB
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    from PIL import Image

    os.makedirs(OUT, exist_ok=True)
    before = QG.ground_map_v1() if hasattr(QG, "ground_map_v1") else QG.ground_map()  # the BEFORE: the first painter
    live = np.asarray(Image.open(os.path.join(os.path.dirname(OUT), "quarry_ground", "ground_map.png")).convert("RGB"))
    print("before == the uploaded image:", bool((before == live).all()), flush=True)
    Image.fromarray(before, "RGB").save(os.path.join(OUT, "ground_before.png"), optimize=True)
    L = QF.layout()
    for which in ("A", "B"):
        img = ground_map(which)
        Image.fromarray(img, "RGB").save(os.path.join(OUT, f"ground_{which}.png"), optimize=True)
        m = np.hypot(*np.meshgrid((np.arange(N) + 0.5) / N * T - T / 2, (np.arange(N) + 0.5) / N * T - T / 2)) < 178
        lum = lambda a: float((a[m] @ np.array([0.299, 0.587, 0.114])).mean())
        print(which, os.path.getsize(os.path.join(OUT, f"ground_{which}.png")) // 1024, "KB; mean luma", round(lum(img.astype(float)), 1), "before", round(lum(before.astype(float)), 1), flush=True)
    print(STATS, flush=True)
    thumb = np.concatenate([np.asarray(Image.open(os.path.join(OUT, f"ground_{t}.png"))) for t in ("before", "A", "B")], axis=1)
    Image.fromarray(thumb).resize((1800, 600), Image.LANCZOS).save(os.path.join(OUT, "maps_before_A_B.jpg"), quality=90)
    # a 4x crop of the same place in all three, for my own look
    x0, y0, w = 430, 330, 200
    strip = np.concatenate([np.asarray(Image.open(os.path.join(OUT, f"ground_{t}.png")))[y0:y0 + w, x0:x0 + w] for t in ("before", "A", "B")], axis=1)
    Image.fromarray(strip).resize((strip.shape[1] * 4, strip.shape[0] * 4), Image.NEAREST).save(os.path.join(OUT, "crop_before_A_B.png"))
