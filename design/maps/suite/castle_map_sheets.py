"""MAP 4's SHEETS FOR THE WHOLE MAP (map4-4, 2026-12-02): evidence, never pick sheets.

    python castle_map_sheets.py <renders of castle_map_render.py> <'Map 4 sheets' folder> <'Map pictures for Codex' folder>

Wants in <renders>: fighter/v*.png (six views from the floor, in the layout's haze), isles/v*.png (thirteen close looks, clear).
Writes sheets 8 (as a fighter sees it), 9 (every island and stand, its idea under it), 10 (beside the three maps in the game).
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, dst, codex = sys.argv[1:4]


def font(size):
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        return ImageFont.load_default()


def sheet(cells, cols, w, out, title, fs=30):
    ims = [(Image.open(p).convert("RGB"), t) for p, t in cells]
    h = w * 9 // 16
    pad, bar, head = 10, int(fs * 1.55), int(fs * 2.1)
    rows = -(-len(ims) // cols)
    s = Image.new("RGB", (cols * (w + pad) + pad, head + rows * (h + bar + pad) + pad), (30, 32, 38))
    d = ImageDraw.Draw(s)
    d.text((pad + 4, int(fs * 0.4)), title, font=font(int(fs * 1.15)), fill=(255, 226, 150))
    for i, (im, t) in enumerate(ims):
        x, y = pad + (i % cols) * (w + pad), head + (i // cols) * (h + bar + pad)
        W, H = im.size
        if W * 9 > H * 16:  # crop to 16:9
            q = H * 16 // 9
            im = im.crop(((W - q) // 2, 0, (W + q) // 2, H))
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 4, y + h + int(fs * 0.2)), t, font=font(fs), fill=(255, 255, 255))
    s.save(out, quality=90)
    print("SHEET", out, s.size)


def ren(sub):
    return sorted(glob.glob(os.path.join(src, sub, "v*.png")))


F = ren("fighter")
FT = ("north: the castle in the gap", "east: the throne and the tiltyard", "west: the village, the great stand", "south: the open side (lobby)",
      "the game's own camera, facing the castle: the dragon at the top", "the game's own camera, facing south")
sheet(list(zip(F, FT)), 2, 1240, os.path.join(dst, "8 THE WHOLE MAP AS A FIGHTER SEES IT (evidence, not a pick).jpg"),
      "THE MEDIEVAL MAP, every island and stand painted. Blender, with my haze estimate; not the game's light yet")
IT = (("NE, the royal stand", "the throne waits for the champion"), ("NW, the great stand", "a full house under sails"), ("SE, the old stand", "half stone, half timber"), ("SW, the fallen stand", "the stone champion fell here"),
      ("N, the great castle", "every tower climbs to one"), ("NW, the dragon's roost", "her nest on a burnt tower"), ("NE, the abbey", "one great rose window"), ("E, the tiltyard (approved)", "red knight against blue knight"),
      ("W, the market village", "the maypole in the market"), ("SE, the siege yard", "the trebuchet became a swing"), ("SW, the smithy", "the hall roofed with shields"), ("NNW, the royal forest", "the king's oak"),
      ("NNE, the king's bridge", "one span over nothing"))
sheet([(p, "%s: %s" % t) for p, t in zip(ren("isles"), IT)], 3, 900, os.path.join(dst, "9 EVERY ISLAND AND STAND (evidence, not a pick).jpg"), "EVERY STAND AND ISLAND UP CLOSE, clear (no haze), with its one idea", 25)


def game(m, n):
    return os.path.join(codex, m, "in-game views", n)


sheet([(F[0], "NEW: the medieval map (Blender, haze estimated)"), (game("Map 1 - The Meadow", "13_centre_looking_NW.png"), "the grass map (the game, 2026-11-30)"),
       (game("Map 2 - The Old Quarry", "07_centre_looking_NE.png"), "the quarry (the game, 2026-11-30)"), (game("Map 3 - The Frozen Harbour", "06_centre_looking_N.png"), "the snowy map (the game, 2026-11-30)")],
      2, 1168, os.path.join(dst, "10 THE WHOLE MAP beside the three maps (a comparison, not a pick).jpg"), "A fighter at the middle of the floor. The three maps are the game's own pictures; the medieval map is Blender", 28)
