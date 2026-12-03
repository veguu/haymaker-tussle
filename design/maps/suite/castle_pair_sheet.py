"""A BEFORE / NOW sheet, or a plain grid, from castle_map_render.py's pictures (map4-6, 2026-12-02): evidence, never a pick sheet.

    python castle_pair_sheet.py pair <out.jpg> "<title left>|<title right>" "<before.png>|<now.png>|<words>" ...
    python castle_pair_sheet.py grid <out.jpg> "<title>" <columns> "<picture.png>|<words>" ...
"""
import sys

from PIL import Image, ImageDraw, ImageFont


def font(size):
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        return ImageFont.load_default()


def put(s, p, x, y, w, h):
    s.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))


kind, out = sys.argv[1:3]
pad = 10
if kind == "pair":
    tl, tr = sys.argv[3].split("|")
    rows = [r.split("|") for r in sys.argv[4:]]
    W, H, bar, head = 1120, 630, 46, 70
    s = Image.new("RGB", (2 * W + 3 * pad, head + len(rows) * (H + bar + pad) + pad), (30, 32, 38))
    d = ImageDraw.Draw(s)
    d.text((pad + 4, 14), tl, font=font(34), fill=(255, 170, 150))
    d.text((W + 2 * pad + 4, 14), tr, font=font(34), fill=(170, 240, 170))
    for i, (a, b, t) in enumerate(rows):
        y = head + i * (H + bar + pad)
        put(s, a, pad, y, W, H)
        put(s, b, W + 2 * pad, y, W, H)
        d.text((pad + 4, y + H + 8), t, font=font(27), fill=(255, 255, 255))
else:
    title, cols = sys.argv[3], int(sys.argv[4])
    cells = [c.split("|") for c in sys.argv[5:]]
    W, H, bar, head = 820, 461, 40, 62
    s = Image.new("RGB", (cols * (W + pad) + pad, head + -(-len(cells) // cols) * (H + bar + pad) + pad), (30, 32, 38))
    d = ImageDraw.Draw(s)
    d.text((pad + 4, 14), title, font=font(30), fill=(255, 226, 150))
    for i, (p, t) in enumerate(cells):
        x, y = pad + (i % cols) * (W + pad), head + (i // cols) * (H + bar + pad)
        put(s, p, x, y, W, H)
        d.text((x + 4, y + H + 6), t, font=font(23), fill=(255, 255, 255))
s.save(out, quality=90)
print("SHEET", out, s.size)
