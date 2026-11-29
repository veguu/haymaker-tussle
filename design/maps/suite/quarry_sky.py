"""MAP 2's SKY as Roblox skybox images (map2s-1, 2026-11-27): the golden afternoon's own smooth gradient, blue overhead to
a peach horizon, exactly the approved Blender preview's sky (quarry_preview.py SKY_STOPS, an EASE colour ramp driven by
the view direction's height, sin(elevation); below the horizon it holds the horizon colour). NEVER a split (owner
2026-11-26: "it should NEVER be a direct split"): every pixel is the ramp at its own direction, so the faces meet with
no seam and there is no hard line anywhere.

    python quarry_sky.py <out folder>
        -> sky_side.png (512 px, the same image on the four sides: top edge 45 degrees up at its middle, the middle
           row the horizon), sky_up.png (512 px), sky_down.png (16 px, the horizon colour), sky_strip.png (a check:
           the side face's middle column as a strip, and the up face's edge row)
"""
import os
import sys

import numpy as np
from PIL import Image

# (ramp position = sin(elevation), sRGB) from quarry_preview.py, interpolated in linear light like Blender's ramp
STOPS = ((0.0, (250, 218, 180)), (0.22, (196, 208, 224)), (0.7, (88, 146, 212)))


def ramp(t):
    t = np.clip(t, 0.0, 1.0)
    pos = np.array([s[0] for s in STOPS])
    lin = (np.array([s[1] for s in STOPS], dtype=float) / 255.0) ** 2.2
    out = np.zeros(t.shape + (3,))
    out[...] = lin[0]
    for k in range(len(STOPS) - 1):
        a, b = pos[k], pos[k + 1]
        m = (t >= a) & (t <= b)
        u = (t[m] - a) / (b - a)
        u = u * u * (3 - 2 * u)  # Blender's EASE
        out[m] = lin[k] * (1 - u)[:, None] + lin[k + 1] * u[:, None]
    out[t > pos[-1]] = lin[-1]
    return out


def to_png(lin, seed):
    srgb = lin ** (1 / 2.2) * 255.0
    rng = np.random.default_rng(seed)  # a half-step of dither so the long ramp never bands
    srgb += rng.uniform(-0.5, 0.5, srgb.shape) + rng.uniform(-0.5, 0.5, srgb.shape)
    return Image.fromarray(np.clip(np.round(srgb), 0, 255).astype(np.uint8), "RGB")


def face(n, up):
    """sin(elevation) for every pixel of a cube face (n x n): a side face looks along +X with rows going down, the up
    face looks straight up."""
    c = (np.arange(n) + 0.5) / n * 2 - 1  # -1 .. 1
    u, v = np.meshgrid(c, c)  # u across, v down
    if up:
        d = np.stack([u, v, np.ones_like(u)], -1)
    else:
        d = np.stack([np.ones_like(u), u, -v], -1)
    return d[..., 2] / np.linalg.norm(d, axis=-1)


def main(out):
    os.makedirs(out, exist_ok=True)
    side = ramp(face(512, False))
    upf = ramp(face(512, True))
    to_png(side, 1).save(os.path.join(out, "sky_side.png"), optimize=True)
    to_png(upf, 2).save(os.path.join(out, "sky_up.png"), optimize=True)
    Image.new("RGB", (16, 16), STOPS[0][1]).save(os.path.join(out, "sky_down.png"))
    # the check strip: the side face's middle column (top -> horizon -> below), then the up face's edge row
    col = to_png(side[:, 256:257, :].repeat(64, 1), 3)
    edge = to_png(np.repeat(upf[0:1, :, :], 64, 0), 4)
    strip = Image.new("RGB", (64 + 16 + 512, 512), (40, 40, 40))
    strip.paste(col, (0, 0))
    strip.paste(edge.rotate(90, expand=True), (80, 0))
    strip.save(os.path.join(out, "sky_strip.png"))
    for f in ("sky_side.png", "sky_up.png", "sky_down.png"):
        print(f, os.path.getsize(os.path.join(out, f)), "bytes")
    s = np.round(side ** (1 / 2.2) * 255).astype(int)
    print("side top-middle", s[0, 256].tolist(), "corner", s[0, 0].tolist(), "horizon", s[255, 256].tolist(), "bottom", s[-1, 256].tolist())
    u_ = np.round(upf ** (1 / 2.2) * 255).astype(int)
    print("up centre", u_[256, 256].tolist(), "edge middle", u_[0, 256].tolist(), "corner", u_[0, 0].tolist())


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
