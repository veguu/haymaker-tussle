"""Two compare renders side by side with a label on each (map3-2, 2026-11-28; Map 2's sample_vs_map1.jpg was made by
hand the same way).

    python compare_sheet.py <left.png> "<left label>" <right.png> "<right label>" <out.jpg>
"""
import sys

from PIL import Image, ImageDraw, ImageFont

left, left_label, right, right_label, out = sys.argv[1:6]
a, b = Image.open(left).convert("RGB"), Image.open(right).convert("RGB")
h = min(a.height, b.height)
a, b = a.resize((a.width * h // a.height, h)), b.resize((b.width * h // b.height, h))
pad = 8
sheet = Image.new("RGB", (a.width + b.width + pad * 3, h + pad * 2), (34, 36, 42))
sheet.paste(a, (pad, pad))
sheet.paste(b, (a.width + pad * 2, pad))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("arialbd.ttf", 30)
except OSError:
    font = ImageFont.load_default()
for x, label in ((pad + 16, left_label), (a.width + pad * 2 + 16, right_label)):
    d.text((x, pad + 12), label, font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 22, 28))
sheet.save(out, quality=90)
print("SHEET", out)
