"""MAP 4's SHEET 11: THE STANDS PUSHED OUT, before / now (map4-4, 2026-12-02): evidence, never a pick.

    python castle_push_sheet.py <renders> <out.jpg>

<renders>/before and <renders>/now: castle_map_render.py --nodragon (the first with --before), size 1280x900, views
"plan level:90:0,-40@440 level:35:115,80@300 level:226:-105,-108@100". The plan is an ORTHO camera 2100 studs wide over (0, 30).
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]


def font(size):
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        return ImageFont.load_default()


W, H, pad, bar, head = 1000, 703, 10, 46, 66
S = 2100.0 / 1280  # studs a pixel in the plan


def plan(p):
    im = Image.open(p).convert("RGB")
    d = ImageDraw.Draw(im)
    cx, cy = 640, 450 + 30 / S
    for r, col, w in ((240, (230, 40, 40), 5), (362, (255, 140, 0), 5)):
        q = r / S
        n = 72
        for k in range(0, n, 2):
            d.arc((cx - q, cy - q, cx + q, cy + q), 360 * k / n, 360 * (k + 1) / n, fill=col, width=w)
    return im.crop((240, 100, 1040, 662))


rows = (("the arena from above. Red: the ring-out line (240 studs). Orange: the farthest a hit body is still seen (362)", plan),
        ("a fighter near the middle, facing the castle", None), ("a fighter near the edge, facing the throne", None), ("a fighter near the edge, facing the stone fist", None))
B, N = (sorted(glob.glob(os.path.join(src, k, "v*.png"))) for k in ("before", "now"))
s = Image.new("RGB", (2 * W + 3 * pad, head + len(rows) * (H + bar + pad) + pad), (30, 32, 38))
d = ImageDraw.Draw(s)
d.text((pad + 4, 12), "BEFORE: the stands began 230 studs out", font=font(36), fill=(255, 170, 150))
d.text((W + 2 * pad + 4, 12), "NOW: 375 studs out", font=font(36), fill=(170, 240, 170))
for i, (t, fn) in enumerate(rows):
    y = head + i * (H + bar + pad)
    for k, L in enumerate((B, N)):
        im = fn(L[i]) if fn else Image.open(L[i]).convert("RGB")
        s.paste(im.resize((W, H), Image.LANCZOS), (pad + k * (W + pad), y))
    d.text((pad + 4, y + H + 8), t, font=font(27), fill=(255, 255, 255))
s.save(out, quality=90)
print("SHEET", out, s.size)
