"""The owner's choice sheet for MAP 2's tumbleweeds (map2-15): the four models on top (A-D) and a stroboscopic still of
each motion (1-4: one crossing, every 8th frame laid over one picture, so the path, the hops and the even roll show).

    python tumbleweed_options_sheet.py <folder written by tumbleweed_options.py --sheet>
        -> tumbleweed_sheet.jpg
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

MODELS = "A WICKER BALL     B BRAMBLE     C TWIG CAGE     D BRANCHING"
TRIS = (992, 1066, 916, 1368)  # tumbleweed_options.py's run log
MOTIONS = {1: "1 STEADY ROLL: even, ~17 studs/s, tiny joint bumps",
           2: "2 GUSTY BOUNDS: hops grow with the wind, 12-26 studs/s",
           3: "3 WANDER: curves with the wind, 11-21 studs/s, a hop now and then",
           4: "4 SKIP: quick ~27 studs/s, long low skips, a squash on each touch"}


def font(px):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def strobe(folder, m):
    files = sorted(glob.glob(os.path.join(folder, f"strobe_{m}_*.png")))
    if not files:
        return None
    stack = np.stack([np.asarray(Image.open(f).convert("RGB"), dtype=np.int16) for f in files])
    base = np.median(stack, axis=0).astype(np.int16)
    out = base.copy()
    for fr in stack:
        mask = np.abs(fr - base).max(-1) > 22
        out[mask] = fr[mask]
    return Image.fromarray(out.astype(np.uint8))


def main(folder):
    W = 1600
    top = Image.open(os.path.join(folder, "models_sheet.png")).convert("RGB")
    cells = [strobe(folder, m) for m in (1, 2, 3, 4)]
    cw, ch = W // 2, int(520 * (W // 2) / 1200)
    sheet = Image.new("RGB", (W, 60 + top.height + 2 * (ch + 44)), (24, 26, 32))
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), "TUMBLEWEED MODELS (pick a letter):  " + MODELS, font=font(28), fill=(255, 236, 200))
    sheet.paste(top, (0, 60))
    for i, (k, tris) in enumerate(zip("ABCD", TRIS)):  # the letters (the scene's own labels are hidden in the stills)
        cx = int(W * (2 * i + 1) / 8)
        d.text((cx, 60 + 150), k, font=font(110), fill=(255, 255, 255), anchor="mm")
        d.text((cx, 60 + top.height - 70), f"{tris} triangles", font=font(30), fill=(255, 255, 255), anchor="mm")
    y0 = 60 + top.height
    for i, c in enumerate(cells):
        x, y = (i % 2) * cw, y0 + (i // 2) * (ch + 44)
        d.text((x + 16, y + 8), MOTIONS[i + 1], font=font(24), fill=(255, 236, 200))
        if c is not None:
            sheet.paste(c.resize((cw, ch), Image.LANCZOS), (x, y + 44))
    path = os.path.join(folder, "tumbleweed_sheet.jpg")
    sheet.save(path, quality=88)
    print(path, sheet.size)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
