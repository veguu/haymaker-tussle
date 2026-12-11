"""THE QUARRY's SHARP PAINT: ITS OWN REPEATING SHEETS (M3, 2026-12-09). castle_sheets.py's and harbour_sheets.py's painters, this map's
palette (quarry.py PAL: the approved colours, the owner's "more moss, less green" old quarry, map2-5) and its own materials: honey
limestone rock and rose-umber rock lower down, the old dressed courses with moss in their joints, the sandstone strata (honey, rose,
tan, umber, chalk), ruined rubble walls, lime plaster, moss in three tones, olive leaves, timber, the new islands' kiln brick, canopy
and crystals. Never the medieval map's or the snowy map's stone.

    python quarry_sheets.py <out folder> [name,name]      # writes <name>.png and _sheets.jpg to look at

Sizes: rock 8 pixels a stud (1024 over 128), cut stone 16 (1024 over 64); the island tops 4, moss 10.7, leaves 16, the big timbers
21 across their grain and 5 along it (M3, 2026-12-09: sheets that repeat too often cut big faces into many pieces; the map has to stay
near today's triangles plus a fifth, and at 470 studs and more the eye gets under 2 pixels a stud).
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
    "stone_rock": (1024, 128, 128), "stone_deep": (1024, 128, 128), "stone_blue": (1024, 128, 128),
    "stone_top": (1024, 256, 256),  # the island tops: 4 px a stud, a quarter of the cuts
   
    "stone_cut": (1024, 64, 64), "stone_wall": (512, 32, 32), "stone_slate": (1024, 64, 64), "plaster": (1024, 48, 48), "plaster_lime": (1024, 48, 48),
    "stone_honey": (1024, 64, 64), "stone_rose": (1024, 64, 64), "stone_tan": (1024, 64, 64), "stone_umber": (1024, 64, 64), "stone_chalk": (512, 32, 32),
    "stone_carved": (1024, 96, 96), "stone_carvedrose": (1024, 96, 96),
    "leaf_mossolive": (1024, 96, 96), "leaf_mossgold": (1024, 96, 96), "leaf_mossdark": (1024, 96, 96), "leaf_olive": (1024, 64, 64),
    "leaf_ivy": (512, 16, 16), "leaf_canopy": (1024, 64, 64), "leaf_cypress": (1024, 64, 64), "leaf_land": (1024, 48, 48), "leaf_wild": (1024, 64, 64), "leaf_birch": (1024, 64, 64),
    "bark_crane": (1024, 48, 192), "bark_plank": (1024, 48, 192), "bark_timber": (1024, 48, 192),  # the derrick's long, thick timbers cut a third as often (M3: the triangle cap)
    "bark_door": (512, 16, 64), "bark_birch": (512, 16, 64), "bark_oak": (1024, 16, 64),
    "cloth_rope": (512, 16, 16), "cloth_canvas": (512, 32, 32), "cloth_red": (512, 32, 32), "cloth_ochre": (512, 32, 32), "paint_faded": (512, 32, 32),
    "brick_kiln": (1024, 64, 64), "soil": (512, 64, 64),
    "water_lake": (256, 32, 32), "water_stream": (256, 32, 32), "water_fall": (256, 32, 32), "water_mist": (128, 16, 16),
    "glow_lantern": (128, 16, 16), "glow_crystal": (128, 16, 16), "glow_amethyst": (128, 16, 16),
}
PAL = {  # base, lit, shade: quarry.py's own numbers (and quarry_more.py's for the new islands' keys)
    "stone_rock": (C(206, 172, 128), C(240, 208, 160), C(132, 100, 96)), "stone_deep": (C(170, 128, 104), C(208, 166, 132), C(104, 80, 92)),
    "stone_top": (C(198, 188, 168), C(224, 214, 194), C(134, 126, 118)), "stone_blue": (C(146, 154, 164), C(184, 192, 200), C(92, 100, 114)),
    "stone_cut": (C(222, 204, 170), C(246, 230, 198), C(150, 136, 124)), "stone_wall": (C(206, 190, 162), C(232, 216, 190), C(138, 124, 118)),
    "stone_slate": (C(118, 126, 138), C(158, 166, 176), C(76, 82, 96)), "plaster": (C(234, 224, 202), C(252, 244, 226), C(168, 158, 154)),
    "plaster_lime": (C(240, 228, 206), C(255, 246, 228), C(176, 164, 158)),
    "stone_honey": (C(222, 176, 116), C(242, 206, 152), C(150, 112, 84)), "stone_rose": (C(208, 146, 116), C(232, 182, 152), C(140, 92, 84)),
    "stone_tan": (C(232, 200, 150), C(248, 224, 182), C(160, 130, 104)), "stone_umber": (C(178, 128, 92), C(210, 164, 124), C(114, 80, 66)),
    "stone_chalk": (C(242, 230, 208), C(255, 248, 234), C(172, 162, 156)),
    "stone_carved": (C(222, 176, 116), C(242, 206, 152), C(150, 112, 84)), "stone_carvedrose": (C(208, 146, 116), C(232, 182, 152), C(140, 92, 84)),
    "leaf_mossolive": (C(126, 132, 76), C(158, 162, 98), C(84, 90, 58)), "leaf_mossgold": (C(152, 146, 80), C(184, 176, 108), C(104, 98, 60)),
    "leaf_mossdark": (C(92, 100, 64), C(122, 130, 84), C(60, 68, 48)), "leaf_olive": (C(118, 128, 78), C(150, 158, 98), C(78, 88, 58)),
    "leaf_ivy": (C(56, 98, 60), C(88, 132, 80), C(36, 66, 46)), "leaf_canopy": (C(58, 104, 56), C(92, 142, 80), C(34, 70, 42)),
    "leaf_cypress": (C(62, 112, 74), C(96, 146, 96), C(38, 76, 56)), "leaf_land": (C(112, 150, 78), C(150, 186, 102), C(72, 108, 64)),
    "leaf_wild": (C(88, 140, 72), C(132, 180, 98), C(52, 96, 58)), "leaf_birch": (C(150, 184, 84), C(192, 214, 120), C(98, 134, 62)),
    "bark_crane": (C(160, 110, 68), C(200, 150, 100), C(96, 64, 48)), "bark_plank": (C(204, 160, 106), C(230, 194, 140), C(132, 96, 70)),
    "bark_timber": (C(128, 98, 74), C(166, 132, 100), C(80, 60, 52)), "bark_door": (C(70, 56, 50), C(104, 84, 72), C(44, 36, 36)),
    "bark_birch": (C(226, 220, 206), C(248, 244, 232), C(148, 142, 136)), "bark_oak": (C(104, 78, 58), C(140, 110, 84), C(64, 46, 38)),
    "cloth_rope": (C(214, 186, 132), C(236, 214, 170), C(150, 124, 90)), "cloth_canvas": (C(84, 150, 148), C(132, 192, 186), C(50, 98, 104)),
    "cloth_red": (C(196, 86, 70), C(226, 128, 108), C(130, 52, 50)), "cloth_ochre": (C(214, 168, 72), C(236, 200, 120), C(150, 110, 50)),
    "paint_faded": (C(112, 152, 150), C(146, 184, 178), C(76, 106, 108)), "brick_kiln": (C(152, 84, 62), C(188, 118, 90), C(96, 52, 44)),
    "soil": (C(122, 96, 74), C(158, 128, 98), C(80, 60, 50)),
    "water_lake": (C(64, 186, 190), C(120, 220, 220), C(36, 120, 140)), "water_stream": (C(120, 200, 214), C(176, 230, 236), C(80, 150, 170)),
    "water_fall": (C(170, 228, 232), C(220, 246, 248), C(120, 186, 200)), "water_mist": (C(232, 244, 246), C(250, 252, 252), C(196, 214, 222)),
    "glow_lantern": (C(255, 204, 104), C(255, 230, 160), C(214, 150, 70)), "glow_crystal": (C(88, 226, 214), C(170, 255, 245), C(40, 150, 160)),
    "glow_amethyst": (C(176, 112, 236), C(214, 170, 255), C(110, 60, 170)),
}


def limestone(name, seed, frost=False):
    """The quarry's natural rock: harbour_sheets.granite's calm broad facets (lit head, shaded foot, faint splits), warm and with no
    frost; a few moss flecks on the brows instead (the old quarry taken back)."""
    c = HS.granite(name, seed)
    n, w, h = SHEETS[name]
    ids, e, ox, oy = CS.cells(n, w, h, 26, seed, 0.7)
    g = ss(0.7, 0.9, noise(n, seed + 50, 4, 30)) * ss(0.0, 0.7, oy)
    return mix(c, np.broadcast_to(C(132, 138, 82), c.shape), 0.34 * g)


def top(name, seed):
    """The islands' weathered stone tops: big low-contrast slabs, worn, dust in the cracks."""
    c = HS.granite(name, seed)
    n = SHEETS[name][0]
    return mix(c, np.broadcast_to(PAL[name][0], c.shape), 0.45) * (1 + 0.04 * (noise(n, seed + 3, 30, 200) - 0.5))[..., None]


def moss(name, seed):
    """Moss cushions: small soft dabs packed close, a few gold tips."""
    return CS.dabs(name, seed, 4200, 0.55)


def birch(name, seed):
    """White birch bark: pale, its dark lenticels across the stem, darker near the foot."""
    c = CS.timber(name, seed)
    n, w, h = SHEETS[name]
    x, y = CS.grid(n, w, h)
    marks = ss(0.78, 0.86, noise(n, seed + 5, 6, 40, 6.0, 0.4)) * ss(0.4, 0.7, noise(n, seed + 6, 2, 10))
    return mix(mix(c, np.broadcast_to(PAL[name][0], c.shape), 0.6), np.broadcast_to(C(58, 52, 50), c.shape), 0.7 * marks)


MAKE = {
    "stone_rock": lambda k: limestone(k, 2101), "stone_deep": lambda k: limestone(k, 2131), "stone_top": lambda k: top(k, 2161), "stone_blue": lambda k: limestone(k, 2181),
    "stone_cut": lambda k: CS.stone(k, ch=6.0, lens=(9.0, 16.0), joint=0.2, seed=2201, tone=0.13, red=0.08, moss=0.42, crack=0.4),
    "stone_wall": lambda k: CS.stone(k, ch=2.6, lens=(3.4, 6.5), joint=0.24, seed=2231, tone=0.2, red=0.1, moss=0.3, crack=0.2),
    "stone_slate": lambda k: CS.scales(k, 3.2, 3.2, 2261),
    "plaster": lambda k: CS.plaster(k), "plaster_lime": lambda k: CS.plaster(k),
    "stone_honey": lambda k: CS.stone(k, ch=8.0, lens=(12.0, 20.0), joint=0.16, seed=2301, tone=0.1, red=0.0, moss=0.2, crack=0.5, soft=0.7),
    "stone_rose": lambda k: CS.stone(k, ch=8.0, lens=(12.0, 20.0), joint=0.16, seed=2331, tone=0.1, red=0.0, moss=0.15, crack=0.5, soft=0.7),
    "stone_tan": lambda k: CS.stone(k, ch=8.0, lens=(12.0, 20.0), joint=0.16, seed=2361, tone=0.1, red=0.0, moss=0.15, crack=0.4, soft=0.7),
    "stone_umber": lambda k: CS.stone(k, ch=8.0, lens=(12.0, 20.0), joint=0.16, seed=2391, tone=0.1, red=0.0, moss=0.2, crack=0.4, soft=0.7),
    "stone_chalk": lambda k: CS.plain(k, 2411),
    # carved from one stone: blocks so big and joints so faint that no course shows, the chisel's strokes, cracks, moss in them
    "stone_carved": lambda k: CS.stone(k, ch=40.0, lens=(60.0, 90.0), joint=0.05, seed=2421, tone=0.06, red=0.0, moss=0.25, crack=0.7, soft=0.5),
    "stone_carvedrose": lambda k: CS.stone(k, ch=40.0, lens=(60.0, 90.0), joint=0.05, seed=2431, tone=0.06, red=0.0, moss=0.2, crack=0.6, soft=0.5),
    "leaf_mossolive": lambda k: moss(k, 2501), "leaf_mossgold": lambda k: moss(k, 2511), "leaf_mossdark": lambda k: moss(k, 2521),
    "leaf_olive": lambda k: CS.dabs(k, 2531, 1500, 1.1), "leaf_ivy": lambda k: CS.dabs(k, 2541, 800, 0.85), "leaf_canopy": lambda k: CS.dabs(k, 2551, 1500, 1.15),
    "leaf_cypress": lambda k: CS.dabs(k, 2561, 1200, 0.7, "blade"), "leaf_land": lambda k: CS.dabs(k, 2571, 5200, 1.1, "blade"),
    "leaf_wild": lambda k: CS.dabs(k, 2581, 1500, 1.0), "leaf_birch": lambda k: CS.dabs(k, 2591, 1500, 1.0),
    "bark_crane": lambda k: CS.timber(k, 2601), "bark_plank": lambda k: CS.timber(k, 2611), "bark_timber": lambda k: CS.timber(k, 2621),
    "bark_door": lambda k: CS.timber(k, 2631), "bark_birch": lambda k: birch(k, 2641), "bark_oak": lambda k: CS.timber(k, 2651),
    "cloth_rope": lambda k: CS.cloth(k, 2701), "cloth_canvas": lambda k: CS.cloth(k, 2711), "cloth_red": lambda k: CS.cloth(k, 2721), "cloth_ochre": lambda k: CS.cloth(k, 2731),
    "paint_faded": lambda k: HS.coat(k, 2741, 0.4), "brick_kiln": lambda k: HS.bricks(k, 2751), "soil": lambda k: HS.soil(k, 2761),
    "water_lake": lambda k: CS.plain(k, 2801), "water_stream": lambda k: CS.plain(k, 2811), "water_fall": lambda k: CS.plain(k, 2821), "water_mist": lambda k: CS.plain(k, 2831),
    "glow_lantern": lambda k: CS.plain(k, 2841), "glow_crystal": lambda k: CS.plain(k, 2851), "glow_amethyst": lambda k: CS.plain(k, 2861),
}
GAIN = {}  # measured against the approved bake (work/sharp-3/colour.py's way) once the plan is seen; 1.0 until then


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
