"""The two water textures for the in-game waterfalls (map2s-3, 2026-11-28; the approved look is quarry_falls.py's
Blender preview). MEASURED in the game (FxKit's Needle, "tip to the right", drew across a falling Beam, pointing
right; Ribbon's bright top row drew as bands across it): a Beam draws an image's Y ALONG the beam (one TextureLength
per image height) and its X ACROSS the width. The patterns below are made along X and TURNED a quarter on saving, so
the files are 128 wide (across the sheet) x 256 tall (along the flow):

  fall_body.png  - streaks running along the flow, uneven bright bands crossing them (they run down the fall as the
                   texture scrolls), soft ragged edges; nearly opaque (alpha 0.62-1 like the preview's body);
  fall_front.png - the faster, whiter front layer: broken bright dashes along the flow, mostly see-through.

Both are white (the Beam's Color tints them) and tile seamlessly along X. FxKit's Ribbon (the only streak image in
the game) is a trail image: bright along ONE edge and fading to nothing across the other, so on a waterfall half the
sheet would vanish.

    python falls_textures.py   -> out/suite/falls_game/fall_body.png, fall_front.png, preview_body.luau, preview_front.luau
Each luau makes the same image as an EditableImage in _G.HT_FALL_TEX. BUT a Beam draws an EditableImage as a plain
sheet (measured 2026-11-28: a red/white test image showed as plain white), so the look needs the uploaded files.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "suite", "falls_game")
W, H = 256, 128  # X along the flow (tiles), Y across the sheet
rng = np.random.default_rng(28)


def smooth_profile(n, scales, amps):
    """1D value noise across Y: a sum of smoothed random rows at a few scales."""
    out = np.zeros(n)
    for s, a in zip(scales, amps):
        k = max(2, n // s + 2)
        pts = rng.uniform(-1, 1, k)
        xs = np.linspace(0, k - 1, n)
        i0 = np.floor(xs).astype(int)
        t = xs - i0
        t = t * t * (3 - 2 * t)
        out += a * (pts[i0] * (1 - t) + pts[np.minimum(i0 + 1, k - 1)] * t)
    return out


def periodic(x, terms):
    """A smooth function of x that tiles every W: sum of whole-cycle sines."""
    return sum(a * np.sin(2 * np.pi * c * x / W + p) for c, a, p in terms)


def edge_mask(y, x, width=14.0):
    rag_a = 5.0 * periodic(x, [(3, 0.6, 0.3), (7, 0.3, 1.9), (11, 0.15, 4.0)])
    rag_b = 5.0 * periodic(x, [(4, 0.6, 2.2), (9, 0.3, 0.7), (13, 0.15, 5.1)])
    a = np.clip((y + rag_a) / width, 0, 1)
    b = np.clip((H - 1 - y + rag_b) / width, 0, 1)
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return a * b


def body():
    y, x = np.mgrid[0:H, 0:W].astype(float)
    # bold streaks along the flow: a few wide bright ribbons and darker gaps between them, wobbling a little
    coarse = smooth_profile(H * 4, [10, 5], [0.7, 0.3])
    fine = smooth_profile(H * 4, [2], [1.0])
    wob = 2.5 * periodic(x, [(1, 0.7, 0.0), (2, 0.3, 1.3)]) + 1.5 * periodic(x, [(5, 1.0, 0.4)]) * (y / H)
    yy = np.clip((y + wob) * 4, 0, H * 4 - 1).astype(int)
    streak = np.clip(0.5 + 0.85 * coarse[yy] + 0.12 * fine[yy], 0, 1) ** 1.4
    # bands crossing the flow, bent a little across the sheet so they are never ruler-straight
    bend = 9.0 * smooth_profile(H, [3], [1.0])[y.astype(int)]
    xb = x + bend
    wave = 0.5 + 0.5 * periodic(xb, [(2, 0.65, 0.4), (3, 0.35, 2.1)])
    band = 0.55 + 0.45 * wave ** 2.0 + 0.06 * periodic(xb, [(7, 1.0, 1.0)])  # bright crests, darker troughs
    val = np.clip(streak * band, 0, 1)
    val = (val - val.min()) / (val.max() - val.min())
    rgb = 0.42 + 0.58 * val  # the Beam's aqua shows in the dark streaks, near-white in the bright ones
    alpha = (0.8 + 0.2 * val) * edge_mask(y, x)
    return rgb, alpha


def front():
    y, x = np.mgrid[0:H, 0:W].astype(float)
    alpha = np.zeros((H, W))
    lanes = 30
    for _ in range(lanes):
        cy = rng.uniform(6, H - 7)
        half = rng.uniform(0.8, 2.4)
        lane_y = np.exp(-((y - cy) / half) ** 2)
        lane = np.zeros(W)
        n = rng.integers(2, 5)
        for _ in range(n):  # dashes along the flow, wrapping round the tile
            start = rng.uniform(0, W)
            length = rng.uniform(18, 70)
            d = (np.arange(W) - start) % W
            t = np.clip(d / length, 0, 1)
            inside = d < length
            lane = np.maximum(lane, np.where(inside, np.sin(np.pi * t) ** 0.6, 0.0) * rng.uniform(0.55, 1.0))
        alpha = np.maximum(alpha, lane_y * lane[None, :])
    glow = 0.04 + 0.03 * periodic(x, [(2, 1.0, 0.9)])  # a faint sheen under the dashes
    alpha = np.clip(alpha + glow, 0, 1) * edge_mask(y, x, width=18.0)
    return np.ones((H, W)), alpha


def save(name, rgb, alpha):
    img = np.dstack([rgb, rgb, rgb, alpha])
    img = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    img = np.ascontiguousarray(img.transpose(1, 0, 2))  # Y along the flow (see the docstring)
    path = os.path.join(OUT, name)
    Image.fromarray(img, "RGBA").save(path, optimize=True)
    return img


def luau_preview(key, img, grey):
    """An EditableImage from the same pixels, kept in _G.HT_FALL_TEX[key] (hex in 4 KB chunks: one huge literal is
    what a big push choked on before). `grey` false: white with this alpha."""
    data = (img[:, :, [0, 3]] if grey else img[:, :, 3:4]).reshape(-1).tobytes().hex()
    step = 2 if grey else 1
    chunks = ",\n".join(f'"{data[i:i + 4096]}"' for i in range(0, len(data), 4096))
    return f"""-- generated by design/maps/suite/falls_textures.py: the waterfall texture {key} as an EditableImage (no upload)
local hex = table.concat({{
{chunks}
}})
local w, h, step = {H}, {W}, {step}
local buf = buffer.create(w * h * 4)
for i = 0, w * h - 1 do
	local o = i * step * 2
	local g = if step == 2 then tonumber(string.sub(hex, o + 1, o + 2), 16) else 255
	local a = tonumber(string.sub(hex, o + step * 2 - 1, o + step * 2), 16)
	buffer.writeu8(buf, i * 4, g); buffer.writeu8(buf, i * 4 + 1, g); buffer.writeu8(buf, i * 4 + 2, g); buffer.writeu8(buf, i * 4 + 3, a)
end
local img = game:GetService("AssetService"):CreateEditableImage({{ Size = Vector2.new(w, h) }})
img:WritePixelsBuffer(Vector2.zero, Vector2.new(w, h), buf)
_G.HT_FALL_TEX = _G.HT_FALL_TEX or {{}}
_G.HT_FALL_TEX["{key}"] = img
return "{key} ready " .. tostring(img.Size)
"""


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    imgs = {"Body": save("fall_body.png", *body()), "Front": save("fall_front.png", *front())}
    for key, grey in (("Body", True), ("Front", False)):
        with open(os.path.join(OUT, f"preview_{key.lower()}.luau"), "w", encoding="utf-8", newline="\n") as f:
            f.write(luau_preview(key, imgs[key], grey))
    # a look at both on a dark slate and on sky blue (what the haze will be behind them)
    sheet = Image.new("RGB", (H * 4 + 50, W + 20), (30, 32, 36))
    for i, key in enumerate(("Body", "Front")):
        im = Image.fromarray(imgs[key], "RGBA")
        for j, bg in enumerate(((70, 74, 80), (164, 176, 194))):
            tile = Image.new("RGB", (H, W), bg)
            tint = Image.new("RGBA", (H, W), (110, 200, 230, 255) if key == "Body" else (255, 255, 255, 255))
            col = Image.fromarray((np.asarray(im).astype(float) * np.asarray(tint).astype(float) / 255).astype(np.uint8), "RGBA")
            tile.paste(col, (0, 0), col)
            sheet.paste(tile, (10 + (i * 2 + j) * (H + 10), 10))
    sheet.save(os.path.join(OUT, "textures_look.png"))
    for k in ("fall_body.png", "fall_front.png", "preview_body.luau", "preview_front.luau"):
        print(k, os.path.getsize(os.path.join(OUT, k)), "bytes")
