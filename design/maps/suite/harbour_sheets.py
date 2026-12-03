"""THE SNOWY MAP's SHARP PAINT: ITS OWN REPEATING SHEETS (sharp-3, 2026-12-02). castle_sheets.py's tools, this map's palette (harbour.py
PAL: the approved colours) and its own materials: lapped boards, painted brick, ship's plate, granite, snow, ice. Never the medieval
map's honey stone. NO LINES IN THE ICE (owner 2026-11-28, "I HATE the lines through these little ice puddles"): no crack, joint or
split on any ice sheet, only soft frost and depth.

    python harbour_sheets.py <out folder> [name,name]      # writes <name>.png and _sheets.jpg to look at

1024 is the most the game keeps (map4s-1). From the floor's middle a wall 470 studs off has about 1.6 screen pixels a stud at 1080p, so
8 pixels a stud (rock, snow) and 16 (houses) are both well past what the eye gets.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_sheets as CS  # noqa: E402

C, ss, mix, noise, grid, per, rows_of = CS.C, CS.ss, CS.mix, CS.noise, CS.grid, CS.per, CS.rows_of

SHEETS = {  # name: (pixels, studs across, studs up)
    "snow_top": (1024, 128, 128), "snow_path": (512, 64, 64), "rock_granite": (1024, 128, 128), "rock_deep": (1024, 128, 128), "soil": (512, 64, 64),
    "ice_sheet": (1024, 128, 128), "ice_icicle": (512, 32, 64), "ice_dark": (128, 16, 16), "ice_berg": (1024, 64, 64), "ice_spring": (512, 64, 64),
    "stone_wall": (512, 32, 32), "stone_slate": (1024, 64, 64), "brick_red": (1024, 64, 64), "brick_tower": (1024, 64, 64), "brick_white": (1024, 64, 64), "plate_red": (1024, 64, 64),
    "board_red": (512, 32, 32), "board_teal": (512, 32, 32), "board_mustard": (512, 32, 32), "board_navy": (512, 32, 32), "board_ochre": (1024, 64, 64),
    "paint_red": (512, 32, 32), "paint_teal": (512, 32, 32), "paint_mustard": (512, 32, 32), "paint_navy": (512, 32, 32), "paint_white": (512, 32, 32), "paint_sail": (512, 64, 64),
    "wood_plank": (1024, 16, 64), "wood_bark": (512, 16, 64), "wood_log": (512, 16, 64), "wood_tar": (512, 16, 64), "wood_door": (512, 16, 64),
    "leaf_pine": (1024, 32, 32), "paint_bone": (512, 32, 32), "paint_fish": (128, 16, 16), "glass_lit": (128, 16, 16), "paint_carrot": (64, 16, 16),
}
_red, _teal = (C(190, 52, 44), C(226, 96, 80), C(118, 34, 42)), (C(52, 128, 132), C(94, 170, 170), C(30, 80, 94))
_must, _navy = (C(214, 166, 60), C(240, 202, 112), C(146, 106, 46)), (C(52, 70, 110), C(90, 110, 152), C(30, 40, 72))
_white = (C(236, 234, 228), C(252, 250, 246), C(168, 172, 186))
PAL = {  # base, lit, shade: harbour.py's own numbers, the approved colours
    "snow_top": (C(232, 238, 246), C(252, 253, 255), C(176, 190, 214)), "snow_path": (C(200, 210, 226), C(222, 230, 242), C(150, 162, 188)),
    "rock_granite": (C(124, 130, 146), C(172, 178, 192), C(74, 80, 102)), "rock_deep": (C(98, 104, 122), C(140, 146, 164), C(60, 64, 86)), "soil": (C(94, 88, 90), C(128, 122, 122), C(58, 54, 62)),
    "ice_sheet": (C(178, 212, 230), C(228, 243, 252), C(118, 158, 196)), "ice_icicle": (C(190, 222, 238), C(236, 248, 255), C(120, 162, 196)), "ice_dark": (C(46, 70, 98), C(70, 98, 128), C(28, 44, 66)),
    "ice_berg": (C(112, 178, 218), C(204, 236, 250), C(54, 106, 162)), "ice_spring": (C(84, 184, 190), C(160, 226, 222), C(44, 122, 146)),
    "stone_wall": (C(158, 154, 150), C(198, 194, 188), C(100, 100, 112)), "stone_slate": (C(76, 82, 98), C(114, 120, 136), C(46, 50, 66)),
    "brick_red": (C(156, 76, 60), C(192, 112, 92), C(98, 46, 44)), "brick_tower": _red, "brick_white": _white, "plate_red": _red,
    "board_red": _red, "board_teal": _teal, "board_mustard": _must, "board_navy": _navy, "board_ochre": (C(190, 140, 82), C(224, 178, 118), C(126, 88, 58)),
    "paint_red": _red, "paint_teal": _teal, "paint_mustard": _must, "paint_navy": _navy, "paint_white": _white, "paint_sail": (C(222, 210, 188), C(244, 236, 218), C(158, 144, 138)),
    "wood_plank": (C(138, 108, 82), C(174, 142, 110), C(88, 66, 56)), "wood_bark": (C(96, 74, 60), C(130, 102, 82), C(58, 44, 42)), "wood_log": (C(120, 90, 68), C(156, 122, 94), C(74, 54, 46)),
    "wood_tar": (C(66, 58, 56), C(98, 88, 84), C(40, 36, 38)), "wood_door": (C(70, 56, 50), C(104, 84, 72), C(44, 36, 36)), "leaf_pine": (C(46, 84, 72), C(74, 116, 96), C(26, 52, 50)),
    "paint_bone": (C(226, 216, 194), C(248, 242, 226), C(160, 148, 142)), "paint_fish": (C(150, 132, 114), C(190, 172, 150), C(96, 84, 78)), "glass_lit": (C(255, 204, 128), C(255, 232, 180), C(220, 150, 84)),
    "paint_carrot": (C(232, 126, 48), C(250, 170, 92), C(170, 84, 40)),
}


def _bc(c, like):
    return np.broadcast_to(c, like.shape)


def snow(name, seed, worn=False):
    """Wind-laid snow: long soft drifts with a lit brow and a blue hollow, a fine crust, a few glints. Packed: blue hollows trodden in."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    a, b = noise(n, seed, 2, 9, 1.9, 1.0), noise(n, seed + 1, 8, 60, 1.5, 1.0)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    g = np.clip((a - np.roll(a, max(2, n // 100), 0)) * 9, -1, 1)  # lit on the upper side of each drift, blue below it
    col = mix(col, _bc(lit, col), 0.8 * np.clip(g, 0, 1))
    col = mix(col, _bc(dark, col), 0.34 * np.clip(-g, 0, 1))
    col = mix(col, _bc(dark, col), 0.22 * ss(0.4, 0.05, a))
    col = mix(col, _bc(lit, col), 0.4 * ss(0.6, 0.95, b))
    col = mix(col, _bc(dark, col), 0.14 * ss(0.36, 0.06, b))
    col = mix(col, _bc(dark, col), 0.12 * ss(0.3, 0.05, noise(n, seed + 2, 60, 240)))
    if worn:
        col = mix(col, _bc(dark, col), 0.4 * ss(0.66, 0.8, noise(n, seed + 3, 10, 34)))
    return mix(col, _bc(C(255, 255, 255), col), 0.9 * (noise(n, seed + 4, 90, 400) > 0.985))


def granite(name, seed):
    """Cold granite: broad planes each its own tone with a lit head and a shaded foot, brushed, frost caught on the brows; the splits
    between the planes stay faint (the approved rock is calm facets; castle_sheets.rock's dark splits read as a wall of cobbles here)."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    ids, e, ox, oy = CS.cells(n, w, h, 26, seed, 0.7)
    i2, e2, ox2, oy2 = CS.cells(n, w, h, 150, seed + 9, 0.9)
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.2 * (per(ids, seed + 3) - 0.5) + 0.12 * (per(i2, seed + 4) - 0.5))[..., None]
    col = mix(col, _bc(lit, col), 0.36 * ss(0.1, 1.1, oy + 0.35 * (per(ids, seed + 5) - 0.5)) + 0.14 * ss(0.2, 1.0, oy2))
    col = mix(col, _bc(dark, col), 0.3 * ss(0.0, -1.1, oy) + 0.14 * ss(-0.2, -1.0, oy2))
    st, s2 = noise(n, seed + 6, 5, 90, 1.0, 4.0), noise(n, seed + 7, 20, 240, 1.0, 2.6)
    col = mix(col, _bc(lit, col), 0.24 * ss(0.58, 0.92, st) + 0.14 * ss(0.62, 0.95, s2))
    col = mix(col, _bc(dark, col), 0.24 * ss(0.42, 0.08, st) + 0.14 * ss(0.38, 0.05, s2))
    col = mix(col, _bc(lit, col), 0.34 * ss(0.4, 0.8, e) * ss(1.7, 0.95, e) * ss(0.1, 0.7, oy))
    col = mix(col, _bc(dark, col), 0.42 * ss(0.5, 0.1, e) + 0.12 * ss(0.3, 0.04, e2))
    fr = noise(n, seed + 40, 4, 34, 1.7, 1.0)
    col = mix(col, _bc(C(206, 216, 232), col), (0.3 if name == "rock_granite" else 0.14) * ss(0.74, 0.94, fr) * ss(-0.3, 0.6, oy))
    return mix(col, _bc(lit, col), 0.4 * (noise(n, seed + 41, 70, 300) > 0.95))


def ice(name, seed, streak=1.0, deep=0.4):
    """Ice with no line in it anywhere: clouds of depth, white frost blooming, a soft sheen; `streak` pulls it into hanging runs."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    a, b = noise(n, seed, 2, 10, 1.0, streak), noise(n, seed + 1, 6, 44, 1.0, streak)  # (in castle_sheets.noise the LAST number pulls it out upward, the one before it sideways)
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, _bc(dark, col), deep * ss(0.5, 0.05, a))
    col = mix(col, _bc(lit, col), 0.55 * ss(0.55, 0.95, a))
    col = mix(col, _bc(lit, col), 0.34 * ss(0.62, 0.95, b))
    col = mix(col, _bc(dark, col), 0.2 * ss(0.36, 0.06, b))
    return mix(col, _bc(C(255, 255, 255), col), 0.5 * ss(0.72, 0.95, noise(n, seed + 2, 20, 130)) * ss(0.5, 0.85, a))


def boards(name, seed, bh=2.0, lens=(9.0, 16.0)):
    """Lapped weatherboards: each board its own tone, a shadow under its lower edge, a lit nose, butt joints, paint worn to grey wood."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    rng = np.random.default_rng(seed)
    x, y = grid(n, w, h)
    y2 = np.clip(y + (noise(n, seed + 1, 2, 14) - 0.5) * 0.16, 0, h - 1e-4)
    bid, l, r, f, t = rows_of(x, y2, w, h, bh, lens, rng)
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.15 * (per(bid, seed + 2) - 0.5))[..., None]
    col = mix(col, _bc(lit, col), 0.3 * (per(bid, seed + 3) > 0.84))
    st, s2 = noise(n, seed + 4, 6, 90, 9.0, 1.0), noise(n, seed + 5, 20, 220, 12.0, 1.0)
    col = mix(col, _bc(lit, col), 0.26 * ss(0.6, 0.94, st))
    col = mix(col, _bc(dark, col), 0.22 * ss(0.4, 0.06, st) + 0.12 * ss(0.38, 0.05, s2))
    q = f / bh
    col = mix(col, _bc(dark, col), 0.24 * ss(0.66, 1.0, q))  # the next board's shadow on its top
    col = mix(col, _bc(lit, col), 0.55 * ss(0.05, 0.12, q) * ss(0.34, 0.16, q))  # the lit nose
    col = mix(col, _bc(dark * 0.8, col), 0.8 * ss(0.1, 0.03, q))
    col = mix(col, _bc(dark * 0.7, col), 0.8 * ss(0.1, 0.03, np.minimum(l, r)))
    worn = ss(0.8, 0.9, noise(n, seed + 6, 5, 40, 4.0, 1.0)) * ss(0.1, 0.3, q)
    return mix(col, _bc(mix(base, C(168, 160, 156), 0.6), col), (0.2 if name == "board_navy" else 0.34) * worn)


def bricks(name, seed, bh=2.0, bl=4.0):
    """Straight courses of real bricks, half a brick over each row, every brick its own tone, a thin pale mortar, frost low on a few."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    x, y = grid(n, w, h)
    row = np.floor(y / bh).astype(int)
    u = x / bl + 0.5 * (row % 2)
    i = np.floor(u).astype(int) % int(round(w / bl))
    bid = row * 64 + i
    f, l = y - row * bh, (u - np.floor(u)) * bl
    d = np.minimum(np.minimum(f, bh - f), np.minimum(l, bl - l))
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.34 * (per(bid, seed + 1) - 0.5))[..., None]
    col = mix(col, _bc(dark, col), 0.5 * (per(bid, seed + 2) > 0.9))
    col = mix(col, _bc(lit, col), 0.4 * (per(bid, seed + 3) > 0.86))
    a = noise(n, seed + 4, 20, 200, 2.0, 1.0)
    col = mix(col, _bc(lit, col), 0.2 * ss(0.62, 0.95, a))
    col = mix(col, _bc(dark, col), 0.22 * ss(0.38, 0.06, a))
    col = mix(col, _bc(lit, col), 0.3 * ss(0.5, 0.2, bh - f))
    col = mix(col, _bc(dark, col), 0.26 * ss(0.5, 0.2, f))
    return mix(col, _bc(C(176, 160, 152), col), 0.6 * ss(0.17, 0.1, d))


def coat(name, seed, chip=0.35):
    """Painted wood or iron: calm, brushed, worn pale at a few places."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    col = np.broadcast_to(base, (n, n, 3)).copy()
    a, b = noise(n, seed, 2, 14), noise(n, seed + 1, 8, 110, 1.0, 5.0)
    col = mix(col, _bc(lit, col), 0.28 * ss(0.56, 0.95, a) + 0.26 * ss(0.62, 0.95, b))
    col = mix(col, _bc(dark, col), 0.22 * ss(0.44, 0.05, a) + 0.18 * ss(0.38, 0.05, b))
    c = ss(0.86, 0.9, noise(n, seed + 2, 14, 80))
    return mix(col, _bc(mix(dark, C(150, 146, 146), 0.5), col), chip * c)


def plate(name, seed):
    """Ship's plate: riveted strakes 8 high, plates 16 to 26 long, each its own tone, rust run down from some seams, frost low on a few."""
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    rng = np.random.default_rng(seed)
    x, y = grid(n, w, h)
    bid, l, r, f, t = rows_of(x, y, w, h, 8.0, (16.0, 26.0), rng)
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.16 * (per(bid, seed + 1) - 0.5))[..., None]
    a = noise(n, seed + 2, 4, 60, 4.0, 1.0)
    col = mix(col, _bc(lit, col), 0.22 * ss(0.6, 0.95, a))
    col = mix(col, _bc(dark, col), 0.22 * ss(0.4, 0.06, a))
    d = np.minimum(np.minimum(l, r), np.minimum(f, t))
    col = mix(col, _bc(lit, col), 0.45 * ss(0.14, 0.2, d) * ss(0.5, 0.3, d) * (t < f))
    col = mix(col, _bc(dark * 0.65, col), 0.85 * ss(0.16, 0.06, d))
    for k, (u, v) in enumerate(((x % 1.6, np.minimum(f, t)), (f % 1.6, np.minimum(l, r)))):  # rivets along the seams
        rr = np.hypot(u - 0.8, v - 0.62)
        col = mix(col, _bc(dark, col), 0.6 * ss(0.3, 0.22, rr))
        col = mix(col, _bc(lit, col), 0.7 * ss(0.2, 0.1, np.hypot(u - 0.74, v - 0.68)))
    rust = ss(0.6, 0.8, noise(n, seed + 3, 10, 60, 1.0, 5.0)) * ss(7.5, 1.0, t) * (per(bid, seed + 4) > 0.55)
    return mix(col, _bc(C(134, 66, 40), col), 0.5 * rust)


def soil(name, seed):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    i1, e, ox, oy = CS.cells(n, w, h, 150, seed, 1.5)
    col = np.broadcast_to(base, (n, n, 3)) * (1 + 0.16 * (per(i1, seed + 1) - 0.5))[..., None]
    on = per(i1, seed + 2) > 0.72  # stones in the frozen earth
    col = mix(col, _bc(C(132, 134, 146), col), 0.6 * on * ss(0.2, 0.7, e))
    col = mix(col, _bc(lit, col), 0.4 * on * ss(0.2, 0.9, oy) * ss(0.2, 0.6, e))
    b = noise(n, seed + 3, 6, 70, 1.0, 2.4)
    col = mix(col, _bc(lit, col), 0.24 * ss(0.6, 0.94, b))
    col = mix(col, _bc(dark, col), 0.3 * ss(0.4, 0.06, b) + 0.2 * ss(0.24, 0.05, e))
    return mix(col, _bc(C(206, 214, 230), col), 0.3 * ss(0.8, 0.95, noise(n, seed + 4, 5, 40)))


def bone(name, seed):
    n, w, h = SHEETS[name]
    base, lit, dark = PAL[name]
    col = np.broadcast_to(base, (n, n, 3)).copy()
    a, b = noise(n, seed, 2, 14, 1.0, 1.0), noise(n, seed + 1, 16, 150, 5.0, 1.0)
    col = mix(col, _bc(dark, col), 0.4 * ss(0.42, 0.05, a) + 0.22 * ss(0.36, 0.05, b))
    col = mix(col, _bc(lit, col), 0.4 * ss(0.58, 0.95, a) + 0.2 * ss(0.66, 0.95, b))
    return mix(col, _bc(dark * 0.8, col), 0.5 * ss(0.9, 0.95, noise(n, seed + 2, 20, 120)))


MAKE = {
    "snow_top": lambda k: snow(k, 1101), "snow_path": lambda k: snow(k, 1111, True), "rock_granite": lambda k: granite(k, 1121), "rock_deep": lambda k: granite(k, 1151), "soil": lambda k: soil(k, 1181),
    "ice_sheet": lambda k: ice(k, 1201), "ice_icicle": lambda k: ice(k, 1211, 5.0), "ice_berg": lambda k: ice(k, 1221, 2.6, 0.62), "ice_spring": lambda k: ice(k, 1231, 1.0, 0.5), "ice_dark": lambda k: CS.plain(k, 1241),
    "stone_wall": lambda k: CS.stone(k, ch=4.0, lens=(5.0, 9.0), joint=0.2, seed=1251, red=0.0, crack=0.3), "stone_slate": lambda k: CS.scales(k, 3.2, 3.2, 1261),
    "brick_red": lambda k: bricks(k, 1271),
    "brick_tower": lambda k: CS.stone(k, ch=4.0, lens=(6.5, 10.0), joint=0.12, seed=1281, tone=0.1, red=0.0, crack=0.0, soft=0.5),
    "brick_white": lambda k: CS.stone(k, ch=4.0, lens=(6.5, 10.0), joint=0.12, seed=1291, tone=0.07, red=0.0, crack=0.0, soft=0.5),
    "plate_red": lambda k: plate(k, 1301), "board_red": lambda k: boards(k, 1311), "board_teal": lambda k: boards(k, 1321), "board_mustard": lambda k: boards(k, 1331), "board_navy": lambda k: boards(k, 1341),
    "board_ochre": lambda k: boards(k, 1351, 2.0, (12.0, 22.0)), "paint_red": lambda k: coat(k, 1361), "paint_teal": lambda k: coat(k, 1371), "paint_mustard": lambda k: coat(k, 1381), "paint_navy": lambda k: coat(k, 1391),
    "paint_white": lambda k: coat(k, 1401, 0.22), "paint_sail": lambda k: CS.cloth(k, 1411), "wood_plank": lambda k: CS.timber(k, 1421), "wood_bark": lambda k: CS.timber(k, 1431), "wood_log": lambda k: CS.timber(k, 1441),
    "wood_tar": lambda k: CS.timber(k, 1451), "wood_door": lambda k: CS.timber(k, 1461), "leaf_pine": lambda k: CS.dabs(k, 1471, 2600, 1.2, "blade"), "paint_bone": lambda k: bone(k, 1481),
    "paint_fish": lambda k: CS.plain(k, 1491), "glass_lit": lambda k: CS.plain(k, 1501), "paint_carrot": lambda k: CS.plain(k, 1511),
}


# measured (work/sharp-3/colour.py): the same pixels of the same islands, the approved bake against these sheets, until they agree
GAIN = {"board": 1.1, "brick": 1.08, "plate": 1.05, "rock": 1.02, "snow": 1.02, "leaf": 1.04, "wood": 1.04, "stone": 1.04, "paint": 1.03}


def make(name):
    """The sheet with its AVERAGE at the map's approved colour for it; a sheet full of joints may stay a little under it, or the paint
    between them goes neon (the first reds did)."""
    c = MAKE[name](name)
    if name in ("brick_tower", "brick_white"):  # painted over: the courses only just show
        c = c + (coat(name, 1601, 0.1) - c) * 0.5
    want = PAL[name][0] * GAIN.get(name, GAIN.get(name.split("_")[0], 1.0))
    for _ in range(3):
        c = np.clip(c * np.clip(want.mean() / np.clip(c, 0, 1).mean(), 0.8, 1.4), 0, 1)  # one number for all three channels keeps the hue
    return c


def main(out, only=None):
    CS.SHEETS, CS.PAL, CS.MAKE, CS.make = SHEETS, PAL, MAKE, make  # castle_sheets' painters read these by name
    CS.main(out, only)


if __name__ == "__main__" and len(sys.argv) > 1:
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None)
