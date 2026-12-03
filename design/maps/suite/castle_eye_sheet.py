"""castle_views.py's transparent renders over Map 4's sky, clear and under the game's haze (map4-3, 2026-12-02).

    python castle_eye_sheet.py <prefix> <out.jpg> [haze share, default 0.55] [labels: 1 or 0]

One row a view (eye, edge, air): left the clear render, right the same under haze. The haze share is the part of an
island's colour the game replaces with the haze's own colour at that distance. JUDGED BY EYE (not measured in pixels) from
the game's pictures of the three maps (`Map pictures for Codex/*/in-game views/08_centre_looking_E`, `13_centre_looking_NW`): about half at
640 studs on the snowy map, a little more on the grass map. Map 4's own haze is not chosen yet: this is the bar's.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

prefix, out = sys.argv[1], sys.argv[2]
share = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55
labels = (sys.argv[4] != "0") if len(sys.argv) > 4 else True
HAZE = np.array([196, 212, 232], dtype=np.float64)  # light A's fog colour (castle_look.py LIGHTS["A"])
TOP = np.array([104, 162, 224], dtype=np.float64)


def over_sky(path, h):
    im = np.asarray(Image.open(path).convert("RGBA")).astype(np.float64)
    hh, ww = im.shape[:2]
    t = (np.linspace(0, 1, hh)[:, None, None]) ** 0.8  # the sky: blue above easing to the haze's pale at the horizon
    sky = TOP + (HAZE - TOP) * np.clip(t * 1.5, 0, 1)
    sky = np.broadcast_to(sky, (hh, ww, 3))
    a = im[..., 3:4] / 255.0
    rgb = im[..., :3] * (1 - h) + HAZE * h
    return Image.fromarray(np.clip(sky * (1 - a) + rgb * a, 0, 255).astype(np.uint8))


rows = []
for name, title in (("eye", "from the middle of the floor"), ("edge", "from the floor's edge on its side"), ("air", "launched 70 studs up")):
    a, b = over_sky(f"{prefix}_{name}.png", 0.0), over_sky(f"{prefix}_{name}.png", share)
    rows.append((title, a, b))
w, h = rows[0][1].size
pad = 8
sheet = Image.new("RGB", (w * 2 + pad * 3, (h + pad) * len(rows) + pad), (34, 36, 42))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("arialbd.ttf", 26)
except OSError:
    font = ImageFont.load_default()
for k, (title, a, b) in enumerate(rows):
    y = pad + k * (h + pad)
    sheet.paste(a, (pad, y))
    sheet.paste(b, (w + pad * 2, y))
    if labels:
        d.text((pad + 14, y + 10), f"{title}: clear", font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 22, 28))
        d.text((w + pad * 2 + 14, y + 10), f"{title}: under haze (my estimate)", font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 22, 28))
sheet.save(out, quality=90)
print("SHEET", out)
