"""THE QUARRY's FLOOR PAINT, SHARP (M3, 2026-12-05): quarry_ground.ground_map (his floor B, "the bolder one", artpass-5: THE
BENCHMARK of every map's floor) painted again at about 10.8 pixels a stud instead of 2.8, as a 4 x 4 grid of tiles. The owner's
rule for every map (2026-12-03, "we will ALSO do this for all other maps"): the floors get as sharp as the islands, each keeping
its own approved design. Sharpen B, never redesign it (Remaining maps prompt).

    python quarry_ground_sharp.py <out folder> [A|B]
        -> tile_<i>_<j>.png (1024 square: i = column along +x, j = row along +z, Roblox axes), tiles.json, look.jpg
    python quarry_ground_sharp.py --proof <out folder>
        -> A painted over the whole floor at the old 1024 grid, beside the old picture: the mean difference printed

The tiling is castle_ground_sharp.py's (map4s-6): each tile covers 92 studs (TILE) plus a MARGIN of 16 pixels painted past its edge
on every side (a picture WRAPS at its edge); every field is a function of the world position, so tiles meet without a seam.
  Both looks paint B's recipe sharp. Only change of method: the fields read from the 2-stud cell grid that are NOT edges (the
  sand's cover and lee, the dust blown onto the stone) are read with a linear blend between cells, as the old 2.8 px picture's
  own smoothing did; read cell by cell at 10.8 px they would show as 2-stud stairs. Sharp ALONE changes almost nothing at play
  distance (the recipe's seams are soft by design: measured on a crop, M3), and a floor's sharper pass must change its MAIN
  surface visibly (the snowy map, m2), so the looks add a face to the grey pieces (88% of the floor).
  THE GREY PIECES ARE METAL PLATES (his ruling 2026-12-06: "the paint should ... pertain to its material", "i WANT them to look
  like metal plates, not stone"): metal() paints them fresh as worn steel (METAL, PLATES); the sand, the dust blown on, the moss in
  the seams and the layout are the recipe's.
  A  WORN STEEL: brushed grain each plate its own way, edges rubbed bright, the middle polished, faint scratches, grime in the
     seams, rust in a few seam corners.
  B  OLD AND RUSTING: rust blooms from seams and corners, darker oxidised patches, fewer bright edges.
  No bright flecks or dashes (his ruling 2026-12-01): the scratches were cut to faint after a crop read them as white dashes.
  stoneA / stoneB = the first stone looks (weathering, cracks, flaked patches), dropped on his metal ruling.
  "plain" = the recipe sharp with nothing added (for the proof and the comparison only).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.dirname(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import paint as P  # noqa: E402
import quarry_floor as QF  # noqa: E402
import quarry_ground as G  # noqa: E402

T = G.T  # 368 studs: the old picture's span
N = 4
TILE = T / N  # 92 studs
PX = 1024
MARGIN = 16
K = (PX - 2 * MARGIN) / TILE  # pixels a stud, 10.78
mix, smooth, soft, ART, STONES, WIND = G.mix, G.smooth, G.soft, G.ART, G.STONES, G.WIND
# the first stone looks (dropped 2026-12-06: his "i WANT them to look like metal plates, not stone"); kept for the record
LOOKS = {"stoneA": {"cloud": 0.06, "crack": 0.125, "crack_a": 0.36, "spall": 0.0, "edge_break": 0.5},
         "stoneB": {"cloud": 0.10, "crack": 0.25, "crack_a": 0.46, "spall": 0.2, "edge_break": 0.6}}
# THE METAL PLATES (his ruling 2026-12-06): every grey flag a worn steel plate. Same layout, joints, studs and sand.
#   A  WORN STEEL: brushed grain each plate its own way, edges rubbed bright by boots, the middle polished, scratches,
#      grime in the seams, rust only in a few seam corners.
#   B  OLD AND RUSTING: the same plates left out for years: rust blooms spreading from seams and corners, darker
#      oxidised patches, fewer bright edges. Rust stays darker and redder than the sand, so the two never read as one.
METAL = {"A": {"grain": 0.05, "rub": 0.42, "polish": 0.30, "scratch": 0.22, "grime": 0.5, "rust": 0.10, "oxide": 0.10},
         "B": {"grain": 0.04, "rub": 0.22, "polish": 0.16, "scratch": 0.14, "grime": 0.6, "rust": 0.55, "oxide": 0.22}}
PLATES = [(150, 156, 164), (160, 164, 170), (138, 146, 158), (152, 150, 148)]  # steel, galvanised, blued, worn iron

_L = None


def lay():
    global _L
    if _L is None:
        _L = QF.layout()
    return _L


def paint(bx, by, look="A"):
    face = LOOKS.get(look)
    """The floor's colour at Blender (bx, by) (x east, y north; studs from the middle). B's recipe, line for line, with the
    non-edge cell fields blended between cells (see the module's note)."""
    s_ = ART
    L = lay()
    n = L["N"]
    ii = np.clip(np.floor(bx / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    jj = np.clip(np.floor(by / QF.CELL).astype(int) + n, 0, 2 * n - 1)
    fx, fy = bx / QF.CELL - np.floor(bx / QF.CELL), by / QF.CELL - np.floor(by / QF.CELL)
    flagc, tonec, sandc_, inside = L["flag"], L["tone"], L["sand"], L["inside"]
    flag, tone, sand = flagc[ii, jj], tonec[ii, jj], sandc_[ii, jj]
    r = np.hypot(bx, by)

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

    def fdiff(di, dj):
        return np.roll(flagc, (-di, -dj), (0, 1)) != flagc
    uW = np.where(fdiff(-1, 0)[ii, jj], fx * QF.CELL, far)
    uE = np.where(fdiff(1, 0)[ii, jj], (1 - fx) * QF.CELL, far)
    uS = np.where(fdiff(0, -1)[ii, jj], fy * QF.CELL, far)
    uN = np.where(fdiff(0, 1)[ii, jj], (1 - fy) * QF.CELL, far)
    umin = np.minimum(np.minimum(uW, uE), np.minimum(uS, uN))

    tones = np.array(QF.FLAG_TONES, np.float64)
    col = tones[tone].copy()
    h6, h8 = QF._hash(flag, 0.0, 6), QF._hash(flag, 0.0, 8)
    col = np.where((h6 < 0.14)[..., None], mix(col, STONES["warm"], s_["hue"]), col)
    col = np.where((h6 > 0.84)[..., None], mix(col, STONES["slate"], s_["hue"]), col)
    col = np.where(((h6 > 0.42) & (h6 < 0.54))[..., None], mix(col, STONES["green"], s_["hue"] * 0.8), col)
    col = col * (1.0 - s_["value"] + 2 * s_["value"] * QF._hash(flag, 0.0, 5))[..., None]
    ids, inv = np.unique(flagc, return_inverse=True)
    inv = inv.reshape(flagc.shape)
    cnt = np.bincount(inv.ravel())
    ci = np.bincount(inv.ravel(), weights=L["CI"].ravel()) / cnt
    cj = np.bincount(inv.ravel(), weights=L["CJ"].ravel()) / cnt
    mx, my = (ci[inv][ii, jj] + 0.5) * QF.CELL, (cj[inv][ii, jj] + 0.5) * QF.CELL
    ang = h8 * np.pi * 2
    tilt = ((bx - mx) * np.cos(ang) + (by - my) * np.sin(ang)) / 6.0
    col = col * (1.0 + s_["tilt"] * np.clip(tilt, -1, 1))[..., None]

    big = (P.fbm2(bx / 46.0 + 1.7, by / 46.0 - 3.3, 41, 3) - 0.5) * 3.0
    mid = (P.fbm2(bx / 9.0 + 0.4, by / 9.0 + 2.2, 42, 2) - 0.5) * 2.0
    fine = (P.fbm2(bx / 2.2, by / 2.2, 43, 2) - 0.5) * 2.0
    col = np.where((big > 0)[..., None], mix(col, (186, 190, 194), np.clip(big, 0, 1) * 0.45), mix(col, (118, 126, 122), np.clip(-big, 0, 1) * 0.4))
    edge = np.clip(1.0 - (QF.RADIUS - r) / 14.0, 0, 1) * np.clip(0.6 + 0.4 * mid, 0, 1)
    col = mix(col, (112, 122, 104), edge * 0.35)
    wear = np.clip(1.0 - r / 62.0, 0, 1) ** 1.3 * np.clip(0.55 + 0.45 * mid, 0, 1)
    col = mix(col, (204, 202, 194), wear * 0.32)

    seam = 1.0 - smooth(0.15, 1.15, dmin)
    col = mix(col, (96, 102, 104), seam * s_["seam"] * 1.6)
    lit = 1.0 - smooth(0.2, 0.95, np.minimum(pW, pS))
    col = mix(col, (214, 216, 214), lit * s_["arris"] * 1.5)

    # the cell fields that are not edges, blended between cell middles (map_coordinates, order 1)
    def blend(x, y, arr):
        return ndi.map_coordinates(arr.astype(np.float64), [x / QF.CELL + n - 0.5, y / QF.CELL + n - 0.5], order=1, mode="nearest")
    cover = sum(blend(bx - WIND[0] * d, by - WIND[1] * d, sandc_) for d in (0.8, 1.6, 2.4, 3.2)) / 4.0
    lee = sum(blend(bx + WIND[0] * d, by + WIND[1] * d, sandc_) for d in (1.5, 3.0)) / 2.0
    along, across = bx * WIND[0] + by * WIND[1], -bx * WIND[1] + by * WIND[0]
    streak = P.fbm2(along / 11.0 + 3.1, across / 2.4 - 1.2, 71, 2)
    thick = cover * 1.6 + (streak - 0.5) * 0.5 + 0.25
    alpha = np.where(sand, smooth(0.1, 0.6, thick), 0.0) * s_["thin"]
    ripple = 0.5 + 0.5 * np.sin(along / 0.95 + mid * 2.0 + across * 0.12)
    sandc = np.zeros_like(col) + QF.SAND_RGB
    sandc = sandc * (0.93 + 0.09 * ripple + 0.04 * fine)[..., None]
    sandc = mix(sandc, (204, 146, 92), edge * 0.45)
    sandc = mix(sandc, (226, 150, 82), (1.0 - smooth(0.0, 0.9, umin)) * s_["warm"] * 1.4)
    sandc = mix(sandc, (255, 214, 150), np.where(sand, (1.0 - lee) * 0.22 * smooth(0.5, 1.0, cover), 0.0))
    dust = soft(sandc_, 3)
    tail = np.maximum(blend(bx, by, dust), blend(bx - WIND[0] * 4.0, by - WIND[1] * 4.0, dust) * 0.9)
    stone_dust = np.clip(tail * 1.4, 0, 1) * (0.28 + 0.5 * seam * s_["warm"] / 0.22)
    col = mix(col, QF.SAND_RGB, np.clip(stone_dust, 0, 0.8) * (~sand))

    chip = np.zeros(col.shape[:2])
    frac = np.zeros(col.shape[:2])
    stone_cell = inside & ~sandc_
    hc = QF._hash(L["CI"].astype(float), L["CJ"].astype(float), 12)
    types = ((dW, dS, fx, fy), (dW, dN, fx, 1 - fy), (dE, dS, 1 - fx, fy), (dE, dN, 1 - fx, 1 - fy))
    cand = (types[0][0] & types[0][1]) | (types[1][0] & types[1][1]) | (types[2][0] & types[2][1]) | (types[3][0] & types[3][1])
    cand &= stone_cell & (QF._hash(flagc, 0.0, 7) < s_["chips"])
    best = np.zeros(len(ids))
    np.maximum.at(best, inv[cand], hc[cand])
    one = cand & (hc >= best[inv])
    size = (0.9 + 0.6 * QF._hash(L["CI"].astype(float), L["CJ"].astype(float), 13))[ii, jj]
    taken = np.zeros(col.shape[:2], bool)
    brk = (P.fbm2(bx / 0.35, by / 0.35, 91, 2) - 0.5) * 0.5 * face["edge_break"] if face else 0.0  # the break's edge is broken, not a ruler line
    for (a, b, da, db) in types:
        here = (one & a & b)[ii, jj] & ~taken
        d = (da + db) * QF.CELL + brk
        chip = np.maximum(chip, np.where(here & (d < size), 1.0, 0.0))
        frac = np.maximum(frac, np.where(here & (d >= size) & (d < size + 0.4), 1.0, 0.0))
        taken |= here
    col = mix(col, (110, 116, 108), chip * 0.7)
    col = mix(col, (204, 208, 210), frac * 0.4)

    where = P.fbm2(bx / 26.0 - 4.0, by / 26.0 + 9.0, 81, 2)
    creep = P.fbm2(bx / 1.6, by / 1.6, 82, 2)
    damp = smooth(40.0, 150.0, r)
    moss = smooth(s_["moss"], s_["moss"] + 0.08, where * (0.75 + 0.25 * damp)) * (1.0 - smooth(0.2, 0.7 + 1.2 * creep, np.minimum(pE, pN)))
    col = mix(col, (118, 128, 82), np.clip(moss, 0, 1) * s_["moss_a"] * (~sand) * (1.0 - chip))

    if face:
        stone = (~sand) & inside[ii, jj] & (chip < 0.5)
        inner = smooth(0.25, 0.7, dmin)  # nothing of the face reaches into the seams
        # soft weathering clouds inside each flag (a step of value and a touch of hue, the stone's own bedding)
        cl = (P.fbm2(bx / 1.7 + h8 * 37.0, by / 1.7 - h6 * 23.0, 93, 3) - 0.5) * 2.0
        bed = 0.5 + 0.5 * np.sin(((bx - mx) * np.cos(ang + 1.3) + (by - my) * np.sin(ang + 1.3)) / 0.9 + cl * 1.6)
        v = (cl * 0.75 + (bed - 0.5) * 0.5) * face["cloud"] * stone
        col = col * (1.0 + v)[..., None]
        # a flaked patch on some flags (B): the top skin spalled off, the fresh stone a little paler and warmer, its rim crisp,
        # shaded on the side away from the low western sun and lit on the sun's side
        if face["spall"]:
            hs = QF._hash(flag, 0.0, 41)
            sa = QF._hash(flag, 0.0, 42) * np.pi * 2
            sr = 2.0 + 1.2 * QF._hash(flag, 0.0, 43)
            cx_, cy_ = mx + np.cos(sa) * 0.6, my + np.sin(sa) * 0.6
            dx_, dy_ = bx - cx_, by - cy_
            rr = np.hypot(dx_ * 1.25, dy_) / sr + (P.fbm2(bx / 0.7, by / 0.7, 44, 2) - 0.5) * 0.55
            on = (hs < face["spall"]) & stone
            inside_s = (1.0 - smooth(0.9, 1.0, rr)) * on * inner
            col = mix(col, (178, 176, 168), inside_s * 0.38)
            rim = (smooth(0.84, 0.97, rr) - smooth(0.99, 1.06, rr)) * on * inner
            side = np.clip((dx_ * 0.8 + dy_ * 0.6) / np.maximum(np.hypot(dx_, dy_), 1e-6), -1, 1)  # +: toward the east and north
            col = mix(col, (92, 98, 102), rim * smooth(0.15, 0.7, side) * 0.5)  # the step's shade, away from the low sun only
        # a hairline crack across some flags: from one seam to another, wandering, a pale lip beside it
        hk = QF._hash(flag, 0.0, 21)
        ca = QF._hash(flag, 0.0, 22) * np.pi
        off = (QF._hash(flag, 0.0, 23) - 0.5) * 2.4
        wander = (P.fbm2(bx / 1.3, by / 1.3, 95, 2) - 0.5) * 0.9
        dist = np.abs((bx - mx) * np.cos(ca) + (by - my) * np.sin(ca) - off + wander)
        width = 0.07 + 0.05 * P.fbm2(bx / 0.8, by / 0.8, 96, 1)
        has = (hk < face["crack"]) * stone * inner
        crack = (1.0 - smooth(width, width + 0.09, dist)) * has
        col = mix(col, (78, 84, 88), crack * face["crack_a"])
        col = mix(col, (196, 200, 200), (1.0 - smooth(width + 0.09, width + 0.2, dist)) * (1.0 - crack) * has * 0.10)

    mt = METAL.get(look)
    if mt:
        col = metal(bx, by, mt, flag, h6, h8, mx, my, ang, big, mid, fine, edge, wear, seam, dmin, chip, stone_dust, moss, sand, s_)

    col = col * (1 - alpha)[..., None] + sandc * alpha[..., None]
    col = col * (1 + (0.035 if not mt else 0.015) * fine)[..., None]
    col[r > QF.RADIUS + 2] = QF.EDGE_RGB
    return np.clip(np.round(col), 0, 255).astype(np.uint8)


def metal(bx, by, mt, flag, h6, h8, mx, my, ang, big, mid, fine, edge, wear, seam, dmin, chip, stone_dust, moss, sand, s_):
    """The grey pieces as worn steel plates (his ruling 2026-12-06). Built fresh, then the sand blown on and the moss in the
    seams laid over as on the stone."""
    pl = np.array(PLATES, np.float64)
    k = np.clip((h6 * 4).astype(int), 0, 3)
    col = pl[k] * (0.95 + 0.10 * QF._hash(flag, 0.0, 5))[..., None]
    # brushed grain: fine streaks along each plate's own direction (about a pixel wide at 10.8 px a stud)
    u = (bx - mx) * np.cos(ang) + (by - my) * np.sin(ang)
    v = -(bx - mx) * np.sin(ang) + (by - my) * np.cos(ang)
    brush = (P.fbm2(u / 2.5 + h8 * 31.0, v / 0.06 + h6 * 17.0, 101, 2) - 0.5) * 2.0
    col = col * (1.0 + mt["grain"] * brush)[..., None]
    # oxidised patches: broad, darker and a touch warmer, more toward the damp rim
    ox = smooth(0.1, 0.9, (P.fbm2(bx / 7.0 + 5.0, by / 7.0 - 2.0, 102, 3) - 0.5) * 2.4 + edge * 0.8 + np.clip(-big, 0, 1) * 0.5)
    col = mix(col, (104, 104, 104), ox * mt["oxide"] * 1.6)
    # the fighting middle polished by boots, the big bleached patches a little brighter
    col = mix(col, (188, 192, 198), wear * mt["polish"])
    col = mix(col, (176, 180, 186), np.clip(big, 0, 1) * 0.18)
    # plate edges rubbed bright where boots catch them, broken by wear; grime packed in the seam just inside them
    ragged = P.fbm2(bx / 0.6, by / 0.6, 103, 2)
    rub = (1.0 - smooth(0.12, 0.45 + 0.35 * ragged, dmin)) * smooth(0.04, 0.12, dmin) * smooth(0.35, 0.6, ragged + 0.2)
    grime = 1.0 - smooth(0.0, 0.16, dmin)
    col = mix(col, (70, 72, 76), grime * mt["grime"])
    col = mix(col, (206, 210, 214), rub * mt["rub"])
    # scratches: short straight bright lines, each in its own direction, two layers on 3-stud cells
    for (cell, seed, off) in ((3.0, 111, 0.0), (2.2, 121, 1.1)):
        gx, gy = np.floor((bx + off) / cell), np.floor((by - off) / cell)
        on = QF._hash(gx, gy, seed) < mt["scratch"]
        a = QF._hash(gx, gy, seed + 1) * np.pi
        px_, py_ = (gx + 0.25 + 0.5 * QF._hash(gx, gy, seed + 2)) * cell - off, (gy + 0.25 + 0.5 * QF._hash(gx, gy, seed + 3)) * cell + off
        ln = 0.5 + 1.2 * QF._hash(gx, gy, seed + 4)
        du, dv = (bx - px_) * np.cos(a) + (by - py_) * np.sin(a), -(bx - px_) * np.sin(a) + (by - py_) * np.cos(a)
        sc = (1.0 - smooth(0.03, 0.08, np.abs(dv))) * (1.0 - smooth(ln * 0.7, ln, np.abs(du))) * on * smooth(0.2, 0.4, dmin)
        col = mix(col, (196, 200, 206), sc * 0.18)
    # rust: blooms out of the seams and the plates' corners (where the stone had its chips), spreading onto the plate in B
    rn = P.fbm2(bx / 1.4 + 3.0, by / 1.4 - 7.0, 104, 3)
    reach = 0.25 + 1.6 * mt["rust"] * smooth(0.45, 0.8, P.fbm2(bx / 9.0, by / 9.0, 105, 2) + edge * 0.4)
    rust = (1.0 - smooth(reach * 0.6, reach + 0.1, dmin - (rn - 0.5) * 0.8)) * smooth(0.55 - mt["rust"] * 0.3, 0.75 - mt["rust"] * 0.3, rn)
    rust = np.maximum(rust, chip * smooth(0.4, 0.6, rn) * min(1.0, mt["rust"] * 3.0))
    rust = np.clip(rust, 0, 1) * (1.0 - rub)
    deep = smooth(0.6, 0.85, rn)
    col = mix(col, mix(np.zeros_like(col) + (150, 92, 62), (112, 62, 44), deep), rust * 0.75)
    # the sand blown on and the moss in the seams, as on the stone
    col = mix(col, QF.SAND_RGB, np.clip(stone_dust, 0, 0.8) * 0.85 * (~sand))
    col = mix(col, (118, 128, 82), np.clip(moss, 0, 1) * s_["moss_a"] * 0.8 * (~sand))
    return col


def window(x0, z0, size, look="A"):
    """The paint over Roblox x in [x0, x0+size], z in [z0, z0+size] at K pixels a stud (rows run along +z)."""
    n = int(round(size * K))
    w = (np.arange(n) + 0.5) / K
    sx, tz = np.meshgrid(x0 + w, z0 + w, indexing="xy")
    return paint(sx, -tz, look)


def tiles(out, look="A"):
    os.makedirs(out, exist_ok=True)
    meta = []
    ps = PX / K  # studs one picture covers, margin included
    for j in range(N):
        for i in range(N):
            x0, z0 = -T / 2 + i * TILE, -T / 2 + j * TILE
            img = window(x0 - MARGIN / K, z0 - MARGIN / K, ps, look)
            assert img.shape[:2] == (PX, PX), img.shape
            Image.fromarray(img, "RGB").save(os.path.join(out, "tile_%d_%d.png" % (i, j)), optimize=True)
            meta.append({"i": i, "j": j, "centre": [x0 + TILE / 2, z0 + TILE / 2]})
            print("tile", i, j, flush=True)
    json.dump({"look": look, "px_per_stud": K, "picture_studs": ps, "tile": TILE, "margin_px": MARGIN, "tiles": meta}, open(os.path.join(out, "tiles.json"), "w"), indent=1)
    # a small look at the whole floor (each tile without its margin)
    small = Image.new("RGB", (N * 256, N * 256))
    for j in range(N):
        for i in range(N):
            t = Image.open(os.path.join(out, "tile_%d_%d.png" % (i, j))).crop((MARGIN, MARGIN, PX - MARGIN, PX - MARGIN)).resize((256, 256), Image.LANCZOS)
            small.paste(t, (i * 256, j * 256))
    small.save(os.path.join(out, "look.jpg"), quality=90)


def proof(out):
    """The recipe alone ("plain") at the old picture's own grid against ground_map(): what changed besides the sharpness."""
    os.makedirs(out, exist_ok=True)
    px = (np.arange(G.N) + 0.5) / G.N * T - T / 2
    sx, tz = np.meshgrid(px, px, indexing="xy")
    a = paint(sx, -tz, "plain").astype(float)
    old = G.ground_map().astype(float)
    d = np.abs(a - old).sum(-1)
    print("PROOF mean |diff| %.3f, pixels over 6: %.3f%%, mean colour new %s old %s" % (d.mean() / 3, (d > 18).mean() * 100, a.reshape(-1, 3).mean(0).round(2), old.reshape(-1, 3).mean(0).round(2)))
    Image.fromarray(np.clip(np.concatenate([old, a, np.repeat(np.clip(d[..., None] * 4, 0, 255), 3, -1)], 1), 0, 255).astype(np.uint8)).save(os.path.join(out, "proof_old_A_diff.png"))


if __name__ == "__main__":
    if sys.argv[1] == "--proof":
        proof(sys.argv[2])
    else:
        tiles(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "A")
