"""The dragon's two sheets from dragon_kit.py's headless renders (map4-3, 2026-12-02).

    python dragon_sheet.py <renders folder> <pick sheet.jpg> <evidence sheet.jpg>

The PICK SHEET holds only the choices: four big pictures, four big letters. The EVIDENCE sheet is for judging, not for
picking: the outline from below, and each one at the size it has on a 1080p screen from the middle of the arena (400
studs out, 165 up), under a haze share of 0.42 (judged from the game's pictures of the three maps, not measured).
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

src, pick, evid = sys.argv[1:4]
NAMES = {"A": ("THE KING'S DRAGON", "red and gold, four legs, scalloped bat wings, spade tail"),
         "B": ("THE CASTLE DRAGON", "stout, green and cream, short round wings, battlement back, club tail"),
         "C": ("THE SWIFT", "long and thin, violet, narrow swept wings, antlers, sail back"),
         "D": ("THE BURNT ONE", "two legs, charcoal and ember, wide torn wings, spikes")}
HAZE = np.array([196, 212, 232], dtype=float)


def font(n, bold=True):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def sky(w, h, top=(126, 176, 230), low=(196, 214, 236)):
    t = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray(np.broadcast_to(np.array(top) * (1 - t) + np.array(low) * t, (h, w, 3)).astype(np.uint8)).copy()


def load(k, n):
    return Image.open(f"{src}/{k}_{n}.png").convert("RGBA")


# --- the pick sheet: the same scale for all four, so their sizes are honest
boxes = {k: load(k, "hero").getbbox() for k in NAMES}
W, H = 1180, 700
bw = max(b[2] - b[0] for b in boxes.values())
bh = max(b[3] - b[1] for b in boxes.values())
f = min((W - 110) / bw, (H - 170) / bh)
s = Image.new("RGB", (W * 2 + 30, H * 2 + 30), (30, 32, 38))
for i, (k, (nm, line)) in enumerate(NAMES.items()):
    x, y = 10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)
    c = sky(W, H)
    a = load(k, "hero").crop(boxes[k])
    a = a.resize((round(a.width * f), round(a.height * f)), Image.LANCZOS)
    c.paste(a, ((W - a.width) // 2 + 30, 70 + (H - 190 - a.height) // 2), a)
    d = ImageDraw.Draw(c)
    d.text((24, 4), k, font=font(130), fill=(255, 255, 255), stroke_width=7, stroke_fill=(24, 26, 34))
    d.text((28, H - 100), nm, font=font(42), fill=(255, 255, 255), stroke_width=4, stroke_fill=(24, 26, 34))
    d.text((28, H - 48), line, font=font(27), fill=(255, 255, 255), stroke_width=3, stroke_fill=(24, 26, 34))
    s.paste(c, (x, y))
s.save(pick, quality=92)

# --- the evidence sheet
W, H = 560, 330
rows = (("up", "the outline from straight below"), ("eyeup", "real size on a 1080p screen, under haze: wings up"), ("eyedown", "real size on a 1080p screen, under haze: wings down"))
s = Image.new("RGB", (W * 4 + 50, (H + 10) * 3 + 10), (30, 32, 38))
for r, (n, title) in enumerate(rows):
    for i, k in enumerate(NAMES):
        c = sky(W, H, *(((150, 190, 232), (196, 214, 236)) if r else ((214, 222, 234), (214, 222, 234))))
        a = load(k, n)
        if n == "up":
            al = np.asarray(a)[..., 3]
            a = Image.fromarray(np.dstack([np.full(al.shape, 22, np.uint8)] * 3 + [al]))
            a = a.resize((round(a.width * 0.315), round(a.height * 0.315)), Image.LANCZOS)
        else:
            v = np.asarray(a).astype(float)
            v[..., :3] = v[..., :3] * 0.58 + HAZE * 0.42
            a = Image.fromarray(v.astype(np.uint8))
        c.paste(a, ((W - a.width) // 2, (H - a.height) // 2 + 10), a)
        d = ImageDraw.Draw(c)
        d.text((10, 2), k, font=font(44), fill=(255, 255, 255), stroke_width=4, stroke_fill=(24, 26, 34))
        if i == 0:
            d.text((60, 14), title, font=font(19), fill=(255, 255, 255), stroke_width=3, stroke_fill=(24, 26, 34))
        s.paste(c, (10 + i * (W + 10), 10 + r * (H + 10)))
s.save(evid, quality=92)
print("SHEETS", pick, evid)
