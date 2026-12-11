"""THE GRASS MAP's SHARP PAINT: ITS OWN REPEATING SHEETS (M4, 2026-12-11). castle_sheets.py's and harbour_sheets.py's painters with
this map's palette (meadow.py PAL: the approved colours of the Meadow: warm cream rock with a violet shade, blue-grey rock under it,
fresh turf, thatch, plaster, slate, hay) and its own materials: turf on the rock's brows, thatch in three ages, lime plaster in
three tints, painted barn boards, crops, the sunflowers' petals and seed, the old grey standing stones with their lichen, the fair's
cloth. Never the quarry's honey limestone, the medieval map's dressed stone or the snowy map's granite.

    python meadow_sheets.py <out folder> [name,name]      # writes <name>.png and _sheets.jpg to look at

Sizes (quarry_sheets.py's lesson: a sheet that repeats too often cuts big faces into many pieces, and from the floor at 470 studs
the eye gets under 2 pixels a stud): rock 8 pixels a stud (1024 over 128), the islands' turf 5.3 (their tops are seen from below or edge on), walls and roofs 16 to 21, leaves
16, cloth 16.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_sheets as CS  # noqa: E402
import harbour_sheets as HS  # noqa: E402

C, ss, mix, noise, per = CS.C, CS.ss, CS.mix, CS.noise, CS.per

SHEETS = {  # name: (pixels, studs across, studs up)
    "stone_rock": (1024, 128, 128), "stone_deep": (1024, 128, 128),
    "leaf_land": (1024, 192, 192), "leaf_far": (512, 96, 96), "soil": (512, 64, 64),
    "leaf_tree": (1024, 64, 64), "leaf_treedeep": (1024, 64, 64), "leaf_treegold": (512, 32, 32), "leaf_hedge": (512, 32, 32),
    "bark": (512, 16, 64), "bark_timber": (512, 24, 96), "ap_walnut": (512, 24, 96), "bark_door": (512, 16, 64),
    "bark_thatch": (1024, 48, 48), "bark_moss": (1024, 48, 48), "stone_slate": (1024, 64, 64),
    "stone_wall": (1024, 48, 48), "plaster": (1024, 48, 48), "plaster_sand": (1024, 48, 48), "plaster_sage": (1024, 48, 48),
    "plaster_white": (512, 32, 32), "paint_sage": (512, 32, 32), "paint_barnred": (1024, 48, 48),
    "cloth_coral": (512, 32, 32), "cloth_gold": (512, 32, 32), "cloth_teal": (512, 32, 32), "cloth_cream": (512, 32, 32),
    "cloth_red": (512, 32, 32), "cloth_sky": (512, 32, 32), "cloth_violet": (512, 32, 32),
    "crop_wheat": (1024, 64, 64), "crop_green": (1024, 64, 64), "crop_sage": (1024, 64, 64), "crop_furrow": (512, 64, 64),
    "crop_hay": (512, 32, 32), "crop_sunflower": (512, 32, 32), "crop_seed": (256, 8, 8),
    "stone_menhir": (1024, 64, 64), "water_fall": (256, 32, 32),
}
PAL = {  # base, lit, shade: meadow.py's own numbers (base.py's for timber, bark and cloth; meadow_more.py's for the new keys)
    "stone_rock": (C(196, 176, 146), C(242, 216, 168), C(118, 108, 140)), "stone_deep": (C(150, 152, 168), C(204, 198, 196), C(84, 86, 130)),
    "leaf_land": (C(104, 164, 82), C(146, 198, 104), C(64, 118, 70)), "leaf_far": (C(122, 170, 142), C(162, 200, 172), C(86, 126, 114)),
    "soil": (C(132, 100, 74), C(168, 134, 100), C(86, 62, 52)),
    "leaf_tree": (C(84, 150, 82), C(126, 188, 106), C(50, 104, 64)), "leaf_treedeep": (C(64, 124, 76), C(102, 164, 98), C(38, 86, 58)),
    "leaf_treegold": (C(222, 178, 72), C(246, 212, 122), C(162, 120, 52)), "leaf_hedge": (C(66, 122, 68), C(100, 158, 88), C(40, 84, 54)),
    "bark": (C(112, 82, 64), C(152, 114, 88), C(64, 46, 44)), "bark_timber": (C(196, 150, 104), C(226, 186, 140), C(122, 86, 70)),
    "ap_walnut": (C(98, 70, 54), C(150, 112, 82), C(52, 38, 38)), "bark_door": (C(104, 76, 60), C(140, 106, 82), C(64, 46, 42)),
    "bark_thatch": (C(214, 172, 92), C(240, 206, 130), C(150, 108, 64)), "bark_moss": (C(152, 162, 84), C(186, 196, 116), C(102, 112, 60)),
    "stone_slate": (C(116, 132, 156), C(160, 176, 198), C(76, 86, 108)), "stone_wall": (C(212, 192, 158), C(234, 218, 188), C(146, 128, 120)),
    "plaster": (C(242, 230, 204), C(255, 248, 228), C(178, 166, 162)), "plaster_sand": (C(236, 214, 178), C(252, 234, 204), C(172, 152, 138)),
    "plaster_sage": (C(214, 226, 200), C(236, 244, 224), C(150, 162, 148)), "plaster_white": (C(242, 238, 226), C(255, 252, 244), C(176, 172, 176)),
    "paint_sage": (C(110, 156, 128), C(146, 190, 160), C(72, 108, 92)), "paint_barnred": (C(176, 58, 48), C(214, 96, 76), C(112, 36, 44)),
    "cloth_coral": (C(238, 122, 94), C(248, 166, 138), C(160, 76, 70)), "cloth_gold": (C(242, 199, 68), C(252, 226, 140), C(172, 132, 44)),
    "cloth_teal": (C(92, 198, 219), C(160, 226, 238), C(50, 124, 150)), "cloth_cream": (C(255, 248, 234), C(255, 252, 244), C(186, 180, 186)),
    "cloth_red": (C(214, 64, 58), C(240, 110, 96), C(140, 40, 54)), "cloth_sky": (C(84, 166, 224), C(132, 198, 240), C(52, 104, 160)),
    "cloth_violet": (C(150, 106, 200), C(188, 150, 226), C(96, 66, 140)),
    "crop_wheat": (C(228, 192, 100), C(246, 216, 136), C(172, 132, 74)), "crop_green": (C(150, 192, 92), C(186, 216, 122), C(100, 142, 72)),
    "crop_sage": (C(176, 196, 134), C(206, 220, 164), C(122, 142, 98)), "crop_furrow": (C(152, 114, 82), C(186, 148, 110), C(102, 74, 60)),
    "crop_hay": (C(222, 186, 104), C(244, 212, 140), C(160, 124, 72)),
    "crop_sunflower": (C(246, 196, 52), C(255, 224, 110), C(190, 130, 40)), "crop_seed": (C(98, 68, 44), C(140, 102, 66), C(58, 40, 34)),
    "stone_menhir": (C(132, 126, 118), C(182, 174, 158), C(80, 76, 84)), "water_fall": (C(190, 226, 236), C(232, 246, 250), C(120, 176, 200)),
}


def crag(name, seed, turf=0.3):
    """The meadow's rock: harbour_sheets.granite's calm broad facets (a lit head, a shaded foot, faint splits) in this map's warm
    cream and violet, no frost; turf and moss caught on the brows instead."""
    c = HS.granite(name, seed)
    n, w, h = SHEETS[name]
    ids, e, ox, oy = CS.cells(n, w, h, 26, seed, 0.7)
    g = ss(0.68, 0.9, noise(n, seed + 50, 4, 30)) * ss(0.0, 0.7, oy)
    return mix(c, np.broadcast_to(C(98, 150, 80), c.shape), turf * g)


def menhir(name, seed):
    """An old standing stone: grey, weathered in long upright streaks, gold and pale-green lichen in patches."""
    c = HS.granite(name, seed)
    n, w, h = SHEETS[name]
    st = noise(n, seed + 60, 14, 120, 1.0, 9.0)
    c = mix(c, np.broadcast_to(PAL[name][2], c.shape), 0.22 * ss(0.4, 0.1, st))
    gold, pale = noise(n, seed + 61, 3, 22), noise(n, seed + 62, 4, 30)
    c = mix(c, np.broadcast_to(C(206, 178, 84), c.shape), 0.5 * ss(0.74, 0.8, gold))
    return mix(c, np.broadcast_to(C(176, 196, 160), c.shape), 0.42 * ss(0.72, 0.8, pale))


def straw(name, seed):
    """Hay and stooks: thatch's strokes, shorter and tousled."""
    c = CS.dabs(name, seed, 2600, 2.2, "blade")
    n = SHEETS[name][0]
    return mix(c, np.broadcast_to(PAL[name][1], c.shape), 0.2 * ss(0.6, 0.9, noise(n, seed + 3, 6, 50, 1.0, 4.0)))


MAKE = {
    "stone_rock": lambda k: crag(k, 3101), "stone_deep": lambda k: crag(k, 3131, 0.12),
    "leaf_land": lambda k: CS.dabs(k, 3201, 5200, 3.0, "blade"), "leaf_far": lambda k: CS.dabs(k, 3211, 2600, 2.4, "blade"),
    "soil": lambda k: HS.soil(k, 3221),
    "leaf_tree": lambda k: CS.dabs(k, 3301, 1500, 1.15), "leaf_treedeep": lambda k: CS.dabs(k, 3311, 1500, 1.15),
    "leaf_treegold": lambda k: CS.dabs(k, 3321, 700, 1.0), "leaf_hedge": lambda k: CS.dabs(k, 3331, 900, 0.8),
    "bark": lambda k: CS.timber(k, 3401), "bark_timber": lambda k: CS.timber(k, 3411), "ap_walnut": lambda k: CS.timber(k, 3421),
    "bark_door": lambda k: CS.timber(k, 3431),
    "bark_thatch": lambda k: CS.thatch(k), "bark_moss": lambda k: CS.thatch(k), "stone_slate": lambda k: CS.scales(k, 3.2, 3.2, 3461),
    "stone_wall": lambda k: CS.stone(k, ch=2.6, lens=(3.4, 6.5), joint=0.24, seed=3501, tone=0.2, red=0.1, moss=0.2, crack=0.2),
    "plaster": lambda k: CS.plaster(k), "plaster_sand": lambda k: CS.plaster(k), "plaster_sage": lambda k: CS.plaster(k),
    "plaster_white": lambda k: HS.coat(k, 3541, 0.12), "paint_sage": lambda k: HS.coat(k, 3551, 0.3),
    "paint_barnred": lambda k: HS.boards(k, 3561, bh=3.0, lens=(12.0, 20.0)),
    "cloth_coral": lambda k: CS.cloth(k, 3601), "cloth_gold": lambda k: CS.cloth(k, 3611), "cloth_teal": lambda k: CS.cloth(k, 3621),
    "cloth_cream": lambda k: CS.cloth(k, 3631), "cloth_red": lambda k: CS.cloth(k, 3641), "cloth_sky": lambda k: CS.cloth(k, 3651),
    "cloth_violet": lambda k: CS.cloth(k, 3661),
    "crop_wheat": lambda k: CS.dabs(k, 3701, 5200, 1.3, "blade"), "crop_green": lambda k: CS.dabs(k, 3711, 3200, 1.2),
    "crop_sage": lambda k: CS.dabs(k, 3721, 3200, 1.2), "crop_furrow": lambda k: HS.soil(k, 3731), "crop_hay": lambda k: straw(k, 3741),
    "crop_sunflower": lambda k: CS.dabs(k, 3751, 620, 2.6), "crop_seed": lambda k: CS.dabs(k, 3761, 420, 0.42),
    "stone_menhir": lambda k: menhir(k, 3801), "water_fall": lambda k: CS.plain(k, 3821),
}
GAIN = {}  # measured against the approved look in the game's light once it is seen there; 1.0 until then


def make(name):
    """The sheet with its AVERAGE at the map's approved colour for it (one number for all three channels keeps the hue)."""
    HS.SHEETS, HS.PAL = SHEETS, PAL  # harbour_sheets' painters read their tables by name
    c = MAKE[name](name)
    want = PAL[name][0] * GAIN.get(name, 1.0)
    for _ in range(3):
        c = np.clip(c * np.clip(want.mean() / np.clip(c, 0, 1).mean(), 0.8, 1.4), 0, 1)
    return c


def main(out, only=None):
    CS.SHEETS, CS.PAL, CS.MAKE, CS.make = SHEETS, PAL, MAKE, make  # castle_sheets' painters read these by name
    HS.SHEETS, HS.PAL = SHEETS, PAL
    CS.main(out, only)


if __name__ == "__main__" and len(sys.argv) > 1:
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None)
