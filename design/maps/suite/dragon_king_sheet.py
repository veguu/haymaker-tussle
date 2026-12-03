"""The king's dragon's evidence sheet (map4-3, 2026-12-02): the new one beside the A he picked, the weapons it was built to, and
how it looks from the arena floor. A comparison, never a pick.

    python dragon_king_sheet.py <renders folder> <weapon pictures' folder> <out.jpg>
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, weapons, out = sys.argv[1:4]


def font(n):
    try:
        return ImageFont.truetype("arialbd.ttf", n)
    except OSError:
        return ImageFont.load_default()


def sky(w, h):
    t = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray(np.broadcast_to(np.array((112, 166, 228)) * (1 - t) + np.array((206, 222, 240)) * t, (h, w, 3)).astype(np.uint8)).copy()


def clear(name, w, h, box=None, f=None):
    c = sky(w, h)
    a = Image.open(f"{src}/{name}.png").convert("RGBA")
    a = a.crop(box) if box else a
    f = f or min(w / a.width, h / a.height)
    a = a.resize((round(a.width * f), round(a.height * f)), Image.LANCZOS)
    c.paste(a, ((w - a.width) // 2, (h - a.height) // 2), a)
    return c


def say(im, text, n=34):
    d = ImageDraw.Draw(im)
    d.text((20, im.height - n - 20), text, font=font(n), fill=(255, 255, 255), stroke_width=4, stroke_fill=(24, 26, 34))
    return im


W, pad = 2400, 10
s = Image.new("RGB", (W, 3200), (30, 32, 38))
y = pad
bo, bn = (Image.open(f"{src}/duo_{k}.png").convert("RGBA").getbbox() for k in ("old", "new"))
h1 = 820
wo, wn = 900, W - 900 - 3 * pad
f = min((wn - 60) / (bn[2] - bn[0]), (h1 - 120) / (bn[3] - bn[1]), (wo - 60) / (bo[2] - bo[0]))  # ONE scale for both
s.paste(say(clear("duo_old", wo, h1, bo, f), "BEFORE: the A you picked"), (pad, y))
s.paste(say(clear("duo_new", wn, h1, bn, f), "NOW: the same view, the same scale"), (wo + 2 * pad, y))
y += h1 + pad
w2 = (W - 3 * pad) // 2
h2 = w2 * 900 // 1280
s.paste(say(clear("duo_head", w2, h2), "the roar, once every 8 seconds"), (pad, y))
s.paste(say(clear("duo_legs", w2, h2), "jointed legs, coronet, painted scales"), (w2 + 2 * pad, y))
y += h2 + pad
for i, n in enumerate(("axe.jpg", "bow_katana.jpg")):
    a = Image.open(f"{weapons}/{n}").convert("RGB")
    a = a.resize((w2, a.height * w2 // a.width), Image.LANCZOS)
    a = a.crop((0, 0, w2, 520))
    s.paste(say(a, "the weapons it was built to") if i == 0 else a, (pad + i * (w2 + pad), y))
y += 520 + pad
h3 = w2 * 9 // 16
for i, (n, t) in enumerate((("map_north", "from the floor, across the arena, in the layout's haze"), ("map_south", "the near side"))):
    a = Image.open(f"{src}/{n}.png").convert("RGB").filter(ImageFilter.GaussianBlur(0.8)).resize((w2, h3), Image.LANCZOS)
    s.paste(say(a, t), (pad + i * (w2 + pad), y))
y += h3 + pad
s.crop((0, 0, W, y)).save(out, quality=91)
print("SHEET", out, (W, y))
