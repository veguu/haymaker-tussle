"""MAP 4's SHEET 12: THE STADIUM UNDER THE THREE MAPS' HAZE AND BLUR (map4-4, 2026-12-02): evidence, never a pick.

    blender -b castle_layout.blend -P castle_map_render.py -- --src=... --out=<folder> --clear --depth --views="..."
    python castle_blur_sheet.py <folder> <out.jpg> "label|label|..."

The owner: "will the blur effected these stadium as well? ... i still wanna kep all 4 maps consistent with the same blur effeects in
tact". The settings every map shares (MapEnvironments.luau): blur sharp to 220 studs from the camera, farIntensity 0.4; Atmosphere
density 0.34. ESTIMATED here, not the engine: how much haze and blur a distance gets is read off the game's own picture of the snowy
map (graphics 21, 2026-11-30): its lighthouse, 640 studs off, keeps about 45% of its colour (by eye) and its stripes' edges are 6.8
pixels wide of 656 (measured; a blur of 2.7 px). Between: haze = 1 - exp(-k d); the blur grows from nothing at 220 to full at 500 (the
ramp is my guess). Left: the top graphics settings (Roblox draws the blur only there, quality 17 and up); right: everyone else (haze).
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, labels = sys.argv[1], sys.argv[2], sys.argv[3].split("|")
HAZE = np.array([206, 222, 238], np.float64)  # light A's horizon
K = -np.log(1 - 0.55) / 640.0
SIG = 2.7 / 656.0  # of the picture's height, at full


def grade(v, d):
    im = Image.open(v).convert("RGB")
    h = im.height
    dist = np.array(Image.open(d)).astype(np.float64)
    dist = (dist[..., 0] if dist.ndim == 3 else dist)
    dist = dist / (65535.0 if dist.max() > 255 else 255.0) * 2000.0
    sky = dist > 1990
    a = np.array(im).astype(np.float64)
    share = np.where(sky, 0.0, 1 - np.exp(-K * np.maximum(dist - 20.0, 0)))[..., None]
    hazed = a * (1 - share) + HAZE * share
    H = Image.fromarray(hazed.clip(0, 255).astype("uint8"))
    full = SIG * h
    t = np.clip((dist - 220.0) / 280.0, 0, 1)
    t = t * t * (3 - 2 * t)
    lv = [0.0, 0.33, 0.66, 1.0]
    st = [np.array(H.filter(ImageFilter.GaussianBlur(full * q)) if q else H).astype(np.float64) for q in lv]
    x = np.clip(t * 3, 0, 2.9999)
    i = x.astype(int)
    f = (x - i)[..., None]
    S = np.stack(st)
    yy, xx = np.indices(i.shape)
    return H, Image.fromarray((S[i, yy, xx] * (1 - f) + S[i + 1, yy, xx] * f).clip(0, 255).astype("uint8"))


def font(size):
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        return ImageFont.load_default()


V, D = (sorted(glob.glob(os.path.join(src, k + "*.png"))) for k in "vd")
W, Hh, pad, bar, head = 1240, 698, 10, 46, 66
s = Image.new("RGB", (2 * W + 3 * pad, head + len(V) * (Hh + bar + pad) + pad), (30, 32, 38))
d = ImageDraw.Draw(s)
d.text((pad + 4, 14), "TOP GRAPHICS SETTINGS: the same haze AND blur as the three maps (estimate)", font=font(29), fill=(255, 226, 150))
d.text((W + 2 * pad + 4, 14), "EVERYONE ELSE: the same haze, no blur drawn (estimate)", font=font(29), fill=(255, 226, 150))
for k, (v, q, t) in enumerate(zip(V, D, labels)):
    y = head + k * (Hh + bar + pad)
    hz, bl = grade(v, q)
    s.paste(bl.resize((W, Hh), Image.LANCZOS), (pad, y))
    s.paste(hz.resize((W, Hh), Image.LANCZOS), (W + 2 * pad, y))
    d.text((pad + 4, y + Hh + 8), t, font=font(27), fill=(255, 255, 255))
s.save(out, quality=91)
print("SHEET", out, s.size)
