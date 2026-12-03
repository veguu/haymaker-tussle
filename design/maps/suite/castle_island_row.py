"""Map 4's sample island beside ONE island of EACH of the three maps, on its own sheet (map4-3, 2026-12-02): a comparison,
never a pick. All four are compare_render.py's same camera (the same distance, height and field of view).

    python castle_island_row.py <map4 cmp.png> <folder with map1.png map2.png map3.png> <out.jpg>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

new, folder, out = sys.argv[1:4]
CELLS = ((new, "NEW: the medieval map's tiltyard"), (folder + "/map1.png", "the grass map's hamlet"),
         (folder + "/map2.png", "the quarry's village"), (folder + "/map3.png", "the snowy map's town"))
W, H, pad = 1280, 720, 10
sheet = Image.new("RGB", (W * 2 + pad * 3, H * 2 + pad * 3), (30, 32, 38))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("arialbd.ttf", 38)
except OSError:
    font = ImageFont.load_default()
for i, (p, label) in enumerate(CELLS):
    x, y = pad + (i % 2) * (W + pad), pad + (i // 2) * (H + pad)
    sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y))
    d.text((x + 18, y + H - 60), label, font=font, fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 22, 28))
sheet.save(out, quality=91)
print("SHEET", out)
