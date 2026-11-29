"""Lays harbour_env_sheet.py's renders out as one lettered picture sheet (map3s-1): one row per option, the full-quality
view on the left, the lowest quality (mocked: far meshes dropped, the backdrop drawn) on the right.

    python harbour_env_sheet_compose.py <render folder> <out.jpg> --view=fighter --title="..." [--letters=A,B,C,D]
        [--note=A:"as approved" --note=B:"..."]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
view = next((a.split("=", 1)[1] for a in args if a.startswith("--view=")), "fighter")
title = next((a.split("=", 1)[1] for a in args if a.startswith("--title=")), "")
letters = next((a.split("=", 1)[1] for a in args if a.startswith("--letters=")), "A,B,C,D").split(",")
sub = next((a.split("=", 1)[1] for a in args if a.startswith("--sub=")), "")
notes = dict(a.split("=", 1)[1].split(":", 1) for a in args if a.startswith("--note="))
W = 720
cells = []
for L in letters:
    row = []
    for q in ("q21", "q1"):
        im = Image.open(os.path.join(src, f"{view}_{L}_{q}.png")).convert("RGB")
        row.append(im.resize((W, im.height * W // im.width), Image.LANCZOS))
    cells.append(row)
H = cells[0][0].height
pad, head, label = 16, (96 if sub else 70), 34
sheet = Image.new("RGB", (pad * 3 + W * 2, head + len(letters) * (H + label + pad) + pad), (28, 30, 36))
d = ImageDraw.Draw(sheet)
try:
    big = ImageFont.truetype("arialbd.ttf", 26)
    mid = ImageFont.truetype("arial.ttf", 19)
except OSError:
    big = mid = ImageFont.load_default()
d.text((pad, 14), title, fill=(240, 240, 240), font=big)
legend = next((a.split("=", 1)[1] for a in args if a.startswith("--legend=")), "left: full graphics quality (21)   right: the LOWEST quality (1), mocked: far meshes dropped, the island backdrop drawn")
d.text((pad, 44), legend, fill=(180, 186, 196), font=mid)
if sub:
    d.text((pad, 68), sub, fill=(180, 186, 196), font=mid)
y = head
for L, (a, b) in zip(letters, cells):
    d.text((pad, y + 4), f"{L}   {notes.get(L, '')}", fill=(255, 214, 120), font=big)
    sheet.paste(a, (pad, y + label))
    sheet.paste(b, (pad * 2 + W, y + label))
    y += H + label + pad
sheet.save(out, quality=90)
print("SHEET", out, sheet.size)
