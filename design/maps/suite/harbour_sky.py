"""MAP 3's SKY as Roblox skybox images (map3s-1, 2026-11-29): light B's snowy grey afternoon (owner's pick B,
harbour_look.py LIGHTS["B"]), one EASED gradient on sin(elevation), the horizon's colour carried on below it. NEVER a
split (owner 2026-11-26): every pixel is the ramp at its own direction, so the cube's faces meet with no seam. Map 2's
quarry_sky.py, with the owner's choice of gradient (2026-11-28: "When making enviornment remmeber to give me choices"):

    A  as approved: the Blender preview's own ramp (pale grey horizon to a cool grey-blue overhead)
    B  softer snow sky: whiter and flatter, less darkening overhead
    C  cooler: the same horizon, a clearer blue-grey overhead
    D  a warm hint: a faint warm-grey horizon under the same overhead
    E-H (round 2, his "greyish blueish, SLIGHTLY dark ... winter vibe"): E C a step darker, F deeper slate, G even
        misty blue-grey, H a pale winter horizon under a deep blue (each with its own light level on the sheet)

    python harbour_sky.py <out folder> [--letter=A]   (no letter: all four, each in <out>/<letter>/)
        -> sky_side.png (512 px, the same on the four sides), sky_up.png (512 px), sky_down.png (16 px, the horizon
           colour), sky_strip.png (a check strip: the side face's middle column, the up face's edge row)
"""
import os
import sys

import numpy as np
from PIL import Image

# (ramp position = sin(elevation), sRGB), interpolated in linear light like Blender's ramp, EASE between stops
OPTIONS = {
    "A": ((0.0, (222, 226, 232)), (0.22, (196, 204, 216)), (0.7, (156, 170, 192))),
    "B": ((0.0, (228, 231, 236)), (0.22, (210, 216, 225)), (0.7, (180, 190, 206))),
    "C": ((0.0, (222, 227, 234)), (0.22, (190, 203, 220)), (0.7, (138, 160, 196))),
    "D": ((0.0, (232, 226, 220)), (0.22, (202, 206, 214)), (0.7, (156, 170, 192))),
    # round 2 (owner 2026-11-29, no letter picked: "greyish blueish, SLIGHTLY dark, but still able to see everybody ...
    # winter vibe"): grey-blue and a step darker than A, each its own way
    "E": ((0.0, (206, 214, 226)), (0.22, (176, 190, 210)), (0.7, (128, 148, 182))),  # C's blue-grey, a step darker
    "F": ((0.0, (196, 206, 222)), (0.22, (160, 176, 202)), (0.7, (104, 124, 164))),  # deeper slate blue overhead
    "G": ((0.0, (190, 200, 214)), (0.22, (172, 184, 204)), (0.7, (140, 156, 186))),  # an even, misty blue-grey
    "H": ((0.0, (214, 220, 230)), (0.22, (170, 184, 206)), (0.7, (96, 116, 156))),  # pale winter horizon, deep blue above
}


def ramp(t, stops):
    t = np.clip(t, 0.0, 1.0)
    pos = np.array([s[0] for s in stops])
    lin = (np.array([s[1] for s in stops], dtype=float) / 255.0) ** 2.2
    out = np.zeros(t.shape + (3,))
    out[...] = lin[0]
    for k in range(len(stops) - 1):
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


def write(out, stops):
    os.makedirs(out, exist_ok=True)
    side = ramp(face(512, False), stops)
    upf = ramp(face(512, True), stops)
    to_png(side, 1).save(os.path.join(out, "sky_side.png"), optimize=True)
    to_png(upf, 2).save(os.path.join(out, "sky_up.png"), optimize=True)
    Image.new("RGB", (16, 16), stops[0][1]).save(os.path.join(out, "sky_down.png"))
    col = to_png(side[:, 256:257, :].repeat(64, 1), 3)
    edge = to_png(np.repeat(upf[0:1, :, :], 64, 0), 4)
    strip = Image.new("RGB", (64 + 16 + 512, 512), (40, 40, 40))
    strip.paste(col, (0, 0))
    strip.paste(edge.rotate(90, expand=True), (80, 0))
    strip.save(os.path.join(out, "sky_strip.png"))
    s = np.round(side ** (1 / 2.2) * 255).astype(int)
    print(out, {f: os.path.getsize(os.path.join(out, f)) for f in ("sky_side.png", "sky_up.png", "sky_down.png")},
          "side top", s[0, 256].tolist(), "horizon", s[255, 256].tolist(), flush=True)


if __name__ == "__main__":
    root = os.path.abspath(sys.argv[1])
    letter = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--letter=")), None)
    for k in ([letter] if letter else list(OPTIONS)):
        write(os.path.join(root, k), OPTIONS[k])
