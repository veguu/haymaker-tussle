"""MAP 4's SHARP PAINT: THE REPEATING SHEETS (map4-6, 2026-12-02). The owner: "can u make the textures for everything higher quality? ...
for some reason the castle and structure models look liek they're 420p". He was right: one 1024 picture was stretched over each huge
mesh (the castle's wall 0.26 pixels a stud, the whole map 0.94 on average). Here every material is ONE painted sheet that repeats
without a seam, laid over the surfaces at real size by castle_tex.py.

    python castle_sheets.py <out folder> [name,name]      # plain numpy; writes <name>.png and _sheets.jpg to look at

SHEETS[name] = (pixels, studs across, studs up): how much of the world one sheet covers, before castle_push.py. Style: the map's own
(Maps 1 to 3's hand-painted look): calm colour masses, a lit upper edge and a dark joint on every stone, no photo noise.
"""
import os
import sys

import numpy as np
try:
    from PIL import Image, ImageDraw
except ImportError:  # inside Blender (castle_tex.py reads only SHEETS)
    Image = ImageDraw = None

SHEETS = {  # name: (pixels, studs across, studs up)
    "stone_honey": (2048, 64, 64), "stone_podium": (2048, 64, 64), "stone_old": (2048, 64, 64), "stone_abbey": (2048, 64, 64), "stone_burnt": (1024, 64, 64), "stone_statue": (1024, 64, 64),
    "stone_seat": (1024, 64, 14), "stone_crag": (2048, 128, 128), "stone_deep": (1024, 128, 128), "stone_soot": (512, 32, 32),
    "stone_slate": (2048, 64, 64), "stone_tile": (2048, 64, 64), "stone_shingle": (1024, 32, 32), "leaf_thatch": (1024, 48, 48),
    "leaf_turf": (1024, 48, 48), "leaf_burntturf": (512, 48, 48), "sand_lists": (512, 48, 48), "leaf_oak": (1024, 32, 32), "leaf_oaksun": (1024, 32, 32), "leaf_ivy": (512, 16, 16), "leaf_yew": (512, 16, 16),
    "bark_timber": (1024, 16, 64), "bark_dark": (1024, 16, 64), "paint_plaster": (1024, 48, 48), "metal_steel": (512, 32, 32), "bone_pale": (256, 16, 16),
    "cloth_red": (1024, 96, 96), "cloth_blue": (1024, 96, 96), "cloth_gold": (1024, 96, 96), "cloth_white": (1024, 96, 96), "cloth_green": (512, 96, 96), "cloth_shadow": (256, 96, 96),
    "cloth_ember": (256, 96, 96), "skin_face": (64, 16, 16), "hide_bay": (256, 16, 16),
}


def C(r, g, b):
    return np.array([r, g, b], np.float64) / 255.0


PAL = {  # base, lit, shade (the map's palette: castle.py, castle_parts.py)
    "stone_honey": (C(214, 188, 142), C(246, 226, 184), C(144, 116, 100)), "stone_podium": (C(196, 166, 122), C(232, 206, 160), C(126, 98, 86)), "stone_old": (C(186, 170, 140), C(222, 208, 176), C(118, 104, 96)),
    "stone_abbey": (C(224, 213, 190), C(250, 243, 226), C(160, 146, 146)), "stone_burnt": (C(112, 96, 92), C(152, 132, 122), C(58, 48, 54)), "stone_statue": (C(202, 190, 164), C(238, 228, 204), C(124, 112, 108)),
    "stone_seat": (C(226, 204, 162), C(250, 234, 198), C(158, 132, 112)), "stone_crag": (C(148, 128, 112), C(192, 170, 148), C(90, 74, 78)), "stone_deep": (C(108, 92, 90), C(144, 126, 120), C(62, 52, 62)),
    "stone_soot": (C(66, 58, 62), C(96, 84, 84), C(36, 32, 40)), "stone_slate": (C(64, 84, 134), C(108, 130, 178), C(36, 46, 84)), "stone_tile": (C(190, 92, 62), C(228, 140, 102), C(112, 50, 50)),
    "stone_shingle": (C(122, 84, 66), C(164, 120, 92), C(70, 48, 46)), "leaf_thatch": (C(214, 172, 98), C(244, 212, 142), C(140, 102, 64)), "leaf_turf": (C(106, 148, 74), C(152, 186, 98), C(66, 102, 62)),
    "leaf_burntturf": (C(120, 112, 78), C(152, 142, 98), C(74, 66, 58)), "sand_lists": (C(224, 198, 148), C(244, 224, 180), C(168, 138, 106)), "leaf_oak": (C(62, 104, 58), C(104, 146, 78), C(34, 64, 46)),
    "leaf_oaksun": (C(98, 138, 64), C(146, 180, 92), C(56, 90, 50)), "leaf_ivy": (C(64, 98, 58), C(100, 136, 78), C(36, 60, 44)), "leaf_yew": (C(44, 84, 62), C(78, 122, 82), C(24, 50, 46)),
    "bark_timber": (C(150, 106, 68), C(194, 148, 102), C(86, 58, 46)), "bark_dark": (C(88, 62, 50), C(128, 94, 74), C(46, 33, 34)), "paint_plaster": (C(240, 228, 202), C(254, 247, 230), C(190, 170, 150)),
    "metal_steel": (C(164, 172, 186), C(224, 230, 240), C(94, 100, 120)), "bone_pale": (C(236, 226, 202), C(252, 246, 230), C(170, 156, 142)), "cloth_red": (C(196, 44, 42), C(232, 94, 78), C(124, 24, 42)),
    "cloth_blue": (C(44, 84, 168), C(92, 134, 210), C(28, 46, 106)), "cloth_gold": (C(238, 186, 62), C(252, 222, 128), C(176, 118, 44)), "cloth_white": (C(244, 238, 224), C(255, 252, 244), C(186, 176, 184)),
    "cloth_green": (C(64, 128, 76), C(114, 172, 110), C(34, 78, 60)), "cloth_shadow": (C(60, 46, 50), C(86, 68, 68), C(38, 28, 34)), "cloth_ember": (C(255, 150, 54), C(255, 214, 120), C(224, 92, 36)),
    "skin_face": (C(226, 174, 134), C(246, 204, 168), C(164, 114, 94)), "hide_bay": (C(126, 76, 50), C(168, 112, 76), C(72, 42, 36)),
}


# --- seamless tools (everything wraps) -----------------------------------------------------------------------------------------
def noise(n, seed, lo, hi, ax=1.0, ay=1.0):
    """Seamless soft noise, 0..1: random waves between `lo` and `hi` cycles a sheet, stretched by ax, ay."""
    rng = np.random.default_rng(seed)
    f = np.fft.rfft2(rng.standard_normal((n, n)))
    ky, kx = np.meshgrid(np.fft.fftfreq(n) * n * ay, np.fft.rfftfreq(n) * n * ax, indexing="ij")
    k = np.hypot(kx, ky)
    w = np.where((k >= lo) & (k <= hi), 1.0 / np.maximum(k, 1e-6), 0.0)
    g = np.fft.irfft2(f * w, (n, n))
    a, b = np.percentile(g, (1, 99))
    return np.clip((g - a) / (b - a), 0, 1)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)
    return a + (b - a) * (t[..., None] if t.ndim == 2 else t)


def grid(n, w, h):
    """Studs across (x) and up (y, 0 at the sheet's foot)."""
    y, x = np.meshgrid((n - 0.5 - np.arange(n)) / n * h, (np.arange(n) + 0.5) / n * w, indexing="ij")
    return x, y


def rows_of(x, y, w, h, ch, lens, rng, stagger=0.5):
    """Courses `ch` high cut into blocks whose lengths come from `lens` (they fill `w` exactly). -> (block id, distance to its left,
    right, foot, head), all in studs; the cut wraps round the sheet."""
    nr = int(round(h / ch))
    row = np.clip((y / ch).astype(int), 0, nr - 1)
    left, right, bid = np.zeros_like(x), np.zeros_like(x), np.zeros(x.shape, np.int64)
    off = 0.0
    for r in range(nr):
        cuts = [0.0]
        while cuts[-1] < w - 1e-6:
            rem = w - cuts[-1]
            c = rng.uniform(*lens)
            cuts.append(w if rem < lens[0] * 2 and rem <= lens[1] * 1.1 else min(w, cuts[-1] + min(c, rem - lens[0] if rem - c < lens[0] else c)))
        off = (off + stagger * lens[0] + rng.uniform(0, 3)) % w
        cuts = np.array(cuts)
        m = row == r
        q = (x[m] - off) % w
        i = np.clip(np.searchsorted(cuts, q, side="right") - 1, 0, len(cuts) - 2)
        left[m], right[m], bid[m] = q - cuts[i], cuts[i + 1] - q, r * 64 + i
    fy = y - row * ch
    return bid, left, right, fy, ch - fy


def per(bid, seed, lo=0.0, hi=1.0):
    rng = np.random.default_rng(seed)
    t = rng.uniform(lo, hi, int(bid.max()) + 1)
    return t[bid]


# --- the sheets ---------------------------------------------------------------------------------------------------------------------
def stone(name, ch=8.0, lens=(11.0, 19.0), joint=0.24, seed=1, tone=0.15, red=0.22, moss=0.0, crack=0.5, soft=1.0):
    """Dressed stone: every block its own tone and bed, a dark joint, a lit upper and left edge, a shaded foot, worn corners, brushed
    strokes inside, a hair crack here and there."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    rng = np.random.default_rng(seed)
    x, y = grid(n, w, h)
    wob, wob2 = noise(n, seed + 1, 6, 60) - 0.5, noise(n, seed + 2, 20, 160) - 0.5
    x2, y2 = (x + wob * 0.5 + wob2 * 0.16) % w, np.clip(y + (noise(n, seed + 3, 6, 60) - 0.5) * 0.42 + wob2 * 0.14, 0, h - 1e-4)
    bid, l, r, f, t = rows_of(x2, y2, w, h, ch, lens, rng)
    cx, cy = np.minimum(l, r), np.minimum(f, t)
    rad = 0.9  # rounded corners
    d = np.where((cx < rad) & (cy < rad), rad - np.hypot(rad - cx, rad - cy), np.minimum(cx, cy))
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = col * (1 + tone * (per(bid, seed + 4) - 0.5) * 2 * 0.62)[..., None]
    col = mix(col, np.broadcast_to(C(206, 158, 118) if name != "stone_abbey" else C(214, 190, 160), col.shape), (per(bid, seed + 5) > 0.78) * red)
    col = mix(col, np.broadcast_to(dark, col.shape), (per(bid, seed + 6) > 0.86) * 0.16)
    up = f / ch
    col = mix(col, np.broadcast_to(lit, col.shape), 0.2 * ss(0.45, 1.0, up) * soft)  # light comes from above
    col = mix(col, np.broadcast_to(dark, col.shape), 0.17 * ss(0.42, 0.0, up) * soft)
    st = noise(n, seed + 7, 6, 90, 1.0, 3.2)  # brushed along the block
    col = mix(col, np.broadcast_to(lit, col.shape), 0.2 * ss(0.6, 0.92, st))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.15 * ss(0.4, 0.08, st))
    pit = noise(n, seed + 8, 90, 320)
    col = mix(col, np.broadcast_to(dark, col.shape), 0.22 * ss(0.8, 0.93, pit))
    hi = ss(joint * 0.8, joint * 1.5, d) * (1 - ss(joint * 1.6 + 0.35, joint * 1.6 + 0.8, d))  # the bevel just inside the joint
    col = mix(col, np.broadcast_to(lit, col.shape), 0.62 * hi * ((t < f) & (t <= cx + 0.2) | (l < r) & (l < cy)))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.42 * hi * ((f < t) & (f <= cx + 0.2) | (r < l) & (r < cy)))
    if crack:
        run = (l + (noise(n, seed + 9, 6, 50) - 0.5) * 3.4) - per(bid, seed + 14, 0.25, 0.75) * (l + r) - (f - ch / 2) * per(bid, seed + 15, -0.6, 0.6)
        on = per(bid, seed + 10) > 0.84  # one wandering split from head to foot of a few blocks
        col = mix(col, np.broadcast_to(dark * 0.8, col.shape), crack * on * ss(0.16, 0.04, np.abs(run)) * ss(per(bid, seed + 16, 0.2, 1.0), 0.0, t / ch * 0.8))
    chip = ss(0.62, 0.7, noise(n, seed + 11, 12, 50)) * ss(1.1, 0.3, d)  # knocked corners and edges
    col = mix(col, np.broadcast_to((dark + base) / 2, col.shape), 0.5 * chip)
    col = mix(col, np.broadcast_to(dark * 0.72, col.shape), 0.92 * ss(joint, joint * 0.45, d))  # the joint
    if moss:
        g = ss(0.56, 0.74, noise(n, seed + 12, 2, 12) * 0.75 + 0.25 * ss(1.4, 0.0, d))
        col = mix(col, mix(np.broadcast_to(C(118, 134, 84), col.shape), np.broadcast_to(C(150, 166, 98), col.shape), noise(n, seed + 13, 30, 160)), moss * g)
    return col


def seats(name):
    """Two bands: the lower half of the sheet is a riser (5.5 studs high), the upper half a tread (7 deep), slabs 10 to 20 long."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    x, y = grid(n, w, h)
    q = y / h  # 0..0.5 riser (foot to nose), 0.5..1 tread (nose to the next riser's foot)
    rng = np.random.default_rng(31)
    x2 = (x + (noise(n, 32, 5, 40) - 0.5) * 0.3) % w
    bid, l, r, f, t = rows_of(x2, np.where(q < 0.5, 0.5, 1.5), w, 2.0, 1.0, (10.0, 20.0), rng)
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.1 * (per(bid, 33) - 0.5))[..., None]
    st = noise(n, 34, 5, 80, 1.0, 3.0)
    col = mix(col, np.broadcast_to(lit, col.shape), 0.25 * ss(0.6, 0.92, st))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.15 * ss(0.4, 0.1, st))
    ris = q < 0.5
    v = np.where(ris, q * 2, (q - 0.5) * 2)
    col = np.where(ris[..., None], mix(col, np.broadcast_to(dark, col.shape), 0.34 + 0.2 * ss(0.4, 0.0, v)), col)
    col = mix(col, np.broadcast_to(lit, col.shape), 0.75 * np.where(ris, ss(0.86, 0.9, v), ss(0.14, 0.05, v)))  # the worn nose
    col = mix(col, np.broadcast_to(dark, col.shape), np.where(ris, 0.0, 0.4 * ss(0.8, 1.0, v)))
    scuff = ss(0.6, 0.8, noise(n, 35, 3, 16)) * ~ris
    col = mix(col, np.broadcast_to(mix(base, dark, 0.5), col.shape), 0.22 * scuff)
    return mix(col, np.broadcast_to(dark * 0.75, col.shape), 0.85 * ss(0.22, 0.08, np.minimum(l, r)))


def cells(n, w, h, count, seed, ax=1.0):
    """Seamless Voronoi cells (wider than tall when ax > 1): (cell number, distance to the cell's edge in studs, how far across and up
    the cell a point lies, -1..1)."""
    rng = np.random.default_rng(seed)
    px, py = rng.uniform(0, w, count), rng.uniform(0, h, count)
    x, y = grid(n, w, h)
    wx, wy = (noise(n, seed + 1, 3, 30) - 0.5) * w * 0.02, (noise(n, seed + 2, 3, 30) - 0.5) * h * 0.02
    x, y = x + wx, y + wy
    d1, d2, idx = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), np.int64)
    ox, oy = np.zeros((n, n)), np.zeros((n, n))
    for i in range(count):
        dx = (x - px[i] + w / 2) % w - w / 2
        dy = (y - py[i] + h / 2) % h - h / 2
        d = np.hypot(dx / ax, dy)
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        ox, oy, idx, d1 = np.where(m, dx, ox), np.where(m, dy, oy), np.where(m, i, idx), np.where(m, d, d1)
    r = np.sqrt(w * h / count / np.pi)
    return idx, (d2 - d1) / 2, ox / (r * ax), oy / r


def rock(name, seed):
    """Cliff rock: blocky planes, each its own tone with a lit head and a shaded foot, dark splits between them, level brush strokes."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    half = n // 2 if n > 1024 else n
    ids, e, ox, oy = cells(half, w, h, 34, seed, 0.62)
    i2, e2, ox2, oy2 = cells(half, w, h, 170, seed + 9, 0.9)
    if half != n:
        ids, e, ox, oy, i2, e2, ox2, oy2 = (np.repeat(np.repeat(q, n // half, 0), n // half, 1) for q in (ids, e, ox, oy, i2, e2, ox2, oy2))
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.2 * (per(ids, seed + 3) - 0.5) + 0.12 * (per(i2, seed + 4) - 0.5))[..., None]
    col = mix(col, np.broadcast_to(lit, col.shape), 0.4 * ss(0.1, 1.1, oy + 0.35 * (per(ids, seed + 5) - 0.5)) + 0.14 * ss(0.2, 1.0, oy2))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.36 * ss(0.0, -1.1, oy) + 0.14 * ss(-0.2, -1.0, oy2))
    st, s2 = noise(n, seed + 6, 5, 90, 1.0, 5.0), noise(n, seed + 7, 20, 240, 1.0, 3.0)
    col = mix(col, np.broadcast_to(lit, col.shape), 0.26 * ss(0.58, 0.92, st) + 0.14 * ss(0.62, 0.95, s2))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.24 * ss(0.42, 0.08, st) + 0.14 * ss(0.38, 0.05, s2))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.22 * ss(0.3, 0.04, e2))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.4 * ss(0.5, 0.75, e) * ss(1.5, 0.95, e) * ss(0.2, -0.5, oy * -1))
    thin = 0.16 + 0.5 * noise(n, seed + 12, 1, 8)  # a split opens and closes along its way
    return mix(col, np.broadcast_to(dark * 0.7, col.shape), 0.8 * ss(thin, thin * 0.35, e))


def scales(name, rh, cw, seed, shape="slate", tone=0.2):
    """Slates, shingles or pantiles in rows, each its own tone, its foot rounded or ragged, a shadow under each row."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    x, y = grid(n, w, h)
    nr, nc = int(round(h / rh)), int(round(w / cw))
    rng = np.random.default_rng(seed)
    tones, drops = rng.uniform(0, 1, (nr + 1, nc)), rng.uniform(0, 1, (nr + 1, nc))
    best = None

    def cell(row):
        sh = 0.5 * (row % 2)
        u = x / cw - sh
        i = np.floor(u).astype(int) % nc
        return i, u - np.floor(u)

    row = np.floor(y / rh).astype(int)
    for dr in (1, 0):  # the row above hangs over this one: its foot decides who is in front
        r2 = row + dr
        i, u = cell(r2)
        foot = {"slate": 0.1 * np.abs(u - 0.5) ** 2 * 4, "pan": 0.34 * (1 - np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))), "shingle": 0.06 * (drops[r2 % nr, i])}[shape] + 0.1 * (drops[r2 % nr, i] - 0.5)
        v = y / rh - r2 + 0.26  # 0 at this scale's nominal foot (it hangs 0.26 of a row over the next)
        inside = v > foot
        if best is None:
            best = (inside, r2, i, u, v - foot)
        else:
            m = best[0]
            best = (m, np.where(m, best[1], r2), np.where(m, best[2], i), np.where(m, best[3], u), np.where(m, best[4], v - foot))
            under = ~m * ss(0.2, 0.0, 0.26 * 0 + (foot_above - (y / rh - row - 1 + 0.26)))
        foot_above = foot
    _m, r2, i, u, v = best
    col = np.broadcast_to(base, (n, n, 3)) * (1 + tone * (tones[r2 % nr, i] - 0.5) * 2 * 0.7)[..., None]
    if shape == "pan":
        rn = np.sin(np.pi * u)
        col = mix(col, np.broadcast_to(lit, col.shape), 0.45 * ss(0.55, 1.0, np.sin(np.pi * np.clip(u * 1.15, 0, 1))))
        col = mix(col, np.broadcast_to(dark, col.shape), 0.55 * ss(0.42, 0.0, rn))
    st = noise(n, seed + 1, 8, 110, 3.0, 1.0)
    col = mix(col, np.broadcast_to(lit, col.shape), 0.22 * ss(0.6, 0.95, st))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.18 * ss(0.4, 0.05, st))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.6 * ss(0.0, 0.02, v) * ss(0.12, 0.06, v))  # the lit foot
    if shape != "pan":
        e = np.minimum(u, 1 - u) * cw
        col = mix(col, np.broadcast_to(dark * 0.8, col.shape), 0.8 * ss(0.2, 0.06, e))
    col = mix(col, np.broadcast_to(dark * 0.7, col.shape), 0.75 * ss(0.22, 0.0, under_shadow(y, rh, x, cw, nc, nr, drops, shape)))
    return col


def under_shadow(y, rh, x, cw, nc, nr, drops, shape):
    """How far below the hanging foot of the row above a point lies (in rows): the shadow it stands in. Big when far."""
    row = np.floor(y / rh).astype(int) + 1
    u = x / cw - 0.5 * (row % 2)
    i = np.floor(u).astype(int) % nc
    u = u - np.floor(u)
    foot = {"slate": 0.1 * np.abs(u - 0.5) ** 2 * 4, "pan": 0.34 * (1 - np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))), "shingle": 0.06 * (drops[row % nr, i])}[shape] + 0.1 * (drops[row % nr, i] - 0.5)
    g = foot - (y / rh - row + 0.26)
    return np.where(g > 0, g, 1.0)


def thatch(name):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    x, y = grid(n, w, h)
    a, b = noise(n, 61, 30, 260, 1.0, 14.0), noise(n, 62, 10, 90, 1.0, 9.0)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, np.broadcast_to(lit, col.shape), 0.55 * ss(0.5, 0.9, a))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.5 * ss(0.45, 0.08, a) + 0.0 * b)
    col = mix(col, np.broadcast_to(dark, col.shape), 0.25 * ss(0.45, 0.1, b))
    q = np.mod(y + (noise(n, 63, 6, 60) - 0.5) * 1.6, 8.0)
    col = mix(col, np.broadcast_to(dark * 0.85, col.shape), 0.6 * ss(0.9, 0.1, 8.0 - q))
    return mix(col, np.broadcast_to(lit, col.shape), 0.4 * ss(0.1, 0.4, q) * ss(1.7, 0.9, q))


def dabs(name, seed, count, size, shape="leaf"):
    """Leaves or grass as brush dabs, dark ones under, lit ones over (it wraps)."""
    n, w, _h = SHEETS[name]
    base, lit, dark = PAL[name]
    rng = np.random.default_rng(seed)
    im = Image.new("RGB", (n, n), tuple(int(v * 255) for v in mix(base, dark, 0.45)))
    d = ImageDraw.Draw(im)
    s = size * n / w
    for layer, (t0, t1) in enumerate(((0.0, 0.4), (0.3, 0.7), (0.6, 1.0))):
        for _ in range(count):
            cx, cy = rng.uniform(0, n, 2)
            t = rng.uniform(t0, t1)
            col = mix(dark, base, t * 2) if t < 0.5 else mix(base, lit, t * 2 - 1)
            col = tuple(int(v * 255) for v in np.clip(col * rng.uniform(0.95, 1.05), 0, 1))
            a = rng.uniform(0, 2 * np.pi) if shape == "leaf" else np.pi / 2 + rng.uniform(-0.45, 0.45)
            L, W = s * rng.uniform(0.7, 1.25), s * rng.uniform(0.3, 0.48) * (1.0 if shape == "leaf" else 0.3)
            ux, uy = np.cos(a), -np.sin(a)
            pts = [(L, 0), (L * 0.3, W), (-L * 0.7, W * 0.7), (-L, 0), (-L * 0.7, -W * 0.7), (L * 0.3, -W)]
            poly = [(cx + p * ux - q * uy, cy + p * uy + q * ux) for p, q in pts]
            for ox in (-n, 0, n):
                for oy in (-n, 0, n):
                    if -s * 2 < cx + ox < n + s * 2 and -s * 2 < cy + oy < n + s * 2:
                        d.polygon([(px + ox, py + oy) for px, py in poly], fill=col)
    col = np.asarray(im).astype(np.float64) / 255.0
    return mix(col, np.broadcast_to(dark, col.shape), 0.18 * ss(0.5, 0.1, noise(n, seed + 9, 2, 9)))


def timber(name, seed):
    """Grain running up the sheet, knots, the odd split; for posts, beams and boards alike."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    x, y = grid(n, w, h)
    warp = noise(n, seed, 1, 4, 1.0, 5.0)
    g = np.sin((x / w * 13 + (warp - 0.5) * 2.6) * 2 * np.pi)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, np.broadcast_to(dark, col.shape), 0.3 * ss(0.35, 0.97, g))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.26 * ss(-0.3, -0.95, g))
    fine, broad = noise(n, seed + 1, 30, 240, 1.0, 16.0), noise(n, seed + 3, 3, 24, 1.0, 7.0)
    col = mix(col, np.broadcast_to(dark, col.shape), 0.36 * ss(0.4, 0.06, fine) + 0.2 * ss(0.4, 0.1, broad))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.3 * ss(0.62, 0.94, fine) + 0.16 * ss(0.6, 0.9, broad))
    return mix(col, np.broadcast_to(dark * 0.75, col.shape), 0.6 * ss(0.9, 0.97, noise(n, seed + 2, 8, 70, 1.0, 14.0)))


def cloth(name, seed):
    """Folds hanging down the sheet (soft, uneven), a fine weave, a little wear: no pattern that could read as a coat of arms."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    f = noise(n, seed, 2, 16, 1.0, 8.0)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    k = 0.5 if name != "cloth_white" else 0.4
    col = mix(col, np.broadcast_to(dark, col.shape), k * ss(0.42, 0.05, f))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.42 * ss(0.6, 0.95, f))
    if n >= 512:
        x, y = grid(n, w, h)
        wv = np.sin(x * 2 * np.pi * 2.0) * np.sin(y * 2 * np.pi * 2.0)
        col = col * (1 + 0.018 * wv)[..., None]
        col = mix(col, np.broadcast_to(dark, col.shape), 0.08 * ss(0.4, 0.1, noise(n, seed + 1, 20, 160)))
    return col


def plaster(name):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, np.broadcast_to(C(224, 198, 152), col.shape), 0.45 * ss(0.5, 0.85, noise(n, 71, 2, 14)))
    col = mix(col, np.broadcast_to(lit, col.shape), 0.5 * ss(0.55, 0.9, noise(n, 72, 8, 70, 1.0, 1.6)))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.2 * ss(0.4, 0.08, noise(n, 73, 8, 90)))
    cr = np.abs(noise(n, 74, 3, 12) - 0.5)
    return mix(col, np.broadcast_to(dark * 0.85, col.shape), 0.55 * ss(0.007, 0.002, cr) * ss(0.5, 0.7, noise(n, 75, 2, 6)))


def plain(name, seed):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    f = noise(n, seed, 2, min(40, n // 4))
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, np.broadcast_to(lit, col.shape), 0.4 * ss(0.55, 0.95, f))
    return mix(col, np.broadcast_to(dark, col.shape), 0.36 * ss(0.45, 0.05, f))


def steel(name):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    b = noise(n, 81, 8, 120, 7.0, 1.0)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, np.broadcast_to(lit, col.shape), 0.5 * ss(0.5, 0.95, b))
    col = mix(col, np.broadcast_to(dark, col.shape), 0.4 * ss(0.45, 0.05, b))
    return mix(col, np.broadcast_to(dark, col.shape), 0.35 * ss(0.76, 0.9, noise(n, 82, 6, 40)))


MAKE = {
    "stone_honey": lambda k: stone(k, seed=101), "stone_podium": lambda k: stone(k, seed=131, lens=(13.0, 22.0), joint=0.28), "stone_old": lambda k: stone(k, seed=161, moss=0.55, crack=0.9, red=0.12),
    "stone_abbey": lambda k: stone(k, seed=191, tone=0.1, red=0.2), "stone_burnt": lambda k: stone(k, seed=221, tone=0.22, red=0.0, crack=0.9), "stone_statue": lambda k: stone(k, seed=251, ch=16.0, lens=(22.0, 34.0), joint=0.16, tone=0.07, red=0.0, moss=0.35, soft=0.5),
    "stone_seat": seats, "stone_crag": lambda k: rock(k, 301), "stone_deep": lambda k: rock(k, 331), "stone_soot": lambda k: plain(k, 351),
    "stone_slate": lambda k: scales(k, 4.0, 4.0, 401), "stone_tile": lambda k: scales(k, 4.0, 3.2, 431, "pan", 0.16), "stone_shingle": lambda k: scales(k, 4.0, 2.0, 461, "shingle", 0.26), "leaf_thatch": thatch,
    "leaf_turf": lambda k: dabs(k, 501, 5200, 1.1, "blade"), "leaf_burntturf": lambda k: dabs(k, 511, 2400, 1.1, "blade"), "sand_lists": lambda k: plain(k, 521),
    "leaf_oak": lambda k: dabs(k, 541, 1500, 1.15), "leaf_oaksun": lambda k: dabs(k, 551, 1500, 1.15), "leaf_ivy": lambda k: dabs(k, 561, 800, 0.85), "leaf_yew": lambda k: dabs(k, 571, 1200, 0.7, "blade"),
    "bark_timber": lambda k: timber(k, 601), "bark_dark": lambda k: timber(k, 631), "paint_plaster": plaster, "metal_steel": steel,
    "bone_pale": lambda k: plain(k, 651), "skin_face": lambda k: plain(k, 661), "hide_bay": lambda k: plain(k, 671), "cloth_ember": lambda k: plain(k, 681),
}


def make(name):
    c = (MAKE.get(name) or (lambda k: cloth(k, 700 + sum(map(ord, k)) % 97)))(name)
    want = PAL[name][0] * (1.03 if name.startswith("stone") else 1.0)
    for _ in range(3):  # its average IS the map's own colour for it (the owner approved those): joints and strokes may not darken the map
        c = np.clip(c * np.clip(want / np.clip(c, 0, 1).mean((0, 1)), 0.7, 1.5), 0, 1)
    return c


def main(out, only=None):
    os.makedirs(out, exist_ok=True)
    names = only or list(SHEETS)
    for k in names:
        Image.fromarray((make(k) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, k + ".png"))
        print("SHEET", k, SHEETS[k], flush=True)
    W = 420
    cols = 7
    s = Image.new("RGB", (cols * (W + 6), -(-len(names) // cols) * (W + 30)), (30, 32, 38))
    d = ImageDraw.Draw(s)
    for i, k in enumerate(names):
        im = Image.open(os.path.join(out, k + ".png"))
        s.paste(im.resize((W, W), Image.LANCZOS), ((i % cols) * (W + 6), (i // cols) * (W + 30)))
        d.text(((i % cols) * (W + 6) + 4, (i // cols) * (W + 30) + W + 6), k, fill=(255, 255, 255))
    s.save(os.path.join(out, "_sheets.jpg"), quality=90)
    px = sum(SHEETS[k][0] ** 2 for k in names) / 1e6
    print("SHEETS", len(names), "%.0f M pixels" % px)


if __name__ == "__main__" and len(sys.argv) > 1:
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None)
