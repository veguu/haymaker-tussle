"""Map 4: THE FLOOR ROW (map4-2, 2026-12-02): the cut-floor sample at fighter height beside the three maps' floors.
A COMPARISON sheet, never a pick sheet (LESSONS: no comparison row inside a pick sheet).

    python castle_floor_row.py <stills folder> <sample folder> <out.jpg>

<stills folder>: centre_<map>.png and spawn_<map>.png for quarry, meadow, harbour, taken in a play test of the place
(work/artpass-8/setmap.py + shoot.py). <sample folder>: Look_Floor_Centre.png, Look_Floor_Spawn.png from
castle_floor_sample.py. Prints each tile's floor luma (a patch beside the fighter) so "too bright / too dark" is a
number: the three maps' numbers are the game's, Map 4's is Blender's and is retuned in the game's light.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

stills, sample, out = sys.argv[1:4]
W = 1000
COLS = (("quarry", "the quarry", "in the game now"), ("meadow", "the grass map", "in the game now"),
        ("harbour", "the snowy map", "in the game now"), (None, "MAP 4: the courtyard", "a Blender sample, not the game's light yet"))
ROWS = (("centre", "Look_Floor_Centre", "near the middle"), ("spawn", "Look_Floor_Spawn", "on the spawn ring"))


def font(size, bold=False):
    for name in (("arialbd.ttf",) if bold else ()) + ("arial.ttf",):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def luma(im):
    a = np.asarray(im.convert("RGB"), dtype=np.float32)
    h, w = a.shape[:2]
    p = a[int(h * 0.62):int(h * 0.72), int(w * 0.62):int(w * 0.74)]  # the floor beside the fighter, clear of the HUD
    return float((p @ np.array([0.299, 0.587, 0.114], dtype=np.float32)).mean())


tiles, H = [], None
for view, cam, _ in ROWS:
    row = []
    for key, _, _ in COLS:
        path = os.path.join(stills, f"{view}_{key}.png") if key else os.path.join(sample, cam + ".png")
        im = Image.open(path).convert("RGB")
        print(view, key or "map4", "floor luma %.0f" % luma(im))
        H = H or int(W * im.height / im.width)
        row.append(im.resize((W, H), Image.LANCZOS))
    tiles.append(row)

PAD, HEAD, CAP = 14, 150, 76
sheet = Image.new("RGB", (PAD + len(COLS) * (W + PAD), HEAD + len(ROWS) * (H + CAP + PAD)), (18, 19, 24))
d = ImageDraw.Draw(sheet)
d.text((PAD, 18), "MAP 4's floor beside the three maps (a comparison, nothing to pick here)", font=font(46, True), fill=(255, 255, 255))
d.text((PAD, 82), "Each map in its own light, at fighter height. The courtyard is cut the same way as the three: every flag, joint, "
       "brick and kerb is its own piece; studs over everything.", font=font(26), fill=(190, 194, 204))
for r, (view, cam, where) in enumerate(ROWS):
    y = HEAD + r * (H + CAP + PAD)
    for c, (key, name, note) in enumerate(COLS):
        x = PAD + c * (W + PAD)
        sheet.paste(tiles[r][c], (x, y))
        d.text((x, y + H + 8), name, font=font(34, True), fill=(255, 204, 92) if key is None else (255, 255, 255))
        d.text((x, y + H + 46), f"{where}; {note}", font=font(22), fill=(170, 174, 184))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
sheet.save(out, quality=90)
print("WROTE", out, sheet.size)
