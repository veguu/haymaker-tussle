"""Time-coloured trails: a study picture (not game art) that puts a stretch of motion into one still.

Input: raw RGB frames (ffmpeg -f rawvideo -pix_fmt rgb24) of a still-camera clip. Output: raw RGB images, which
ffmpeg turns into PNGs. Two pictures:

  ghosts  The scene's background (each pixel's median over the clip), with the character painted on it every
          `step` frames, each copy tinted by its time: blue first, through green and yellow, to red last.
          Later copies are drawn over earlier ones at 55% so the earlier ones still show. Shows SPACING
          (bunched copies = slow, spread = fast), ARCS (the path the copies make) and HOLDS (copies piled up).
  onset   Each pixel coloured by WHEN it first changed by a lot (same blue-to-red scale), on a grey copy of the
          first frame. Shows the ORDER parts move in: a part that moved early is blue, late is red.

  python trails.py <raw> <width> <height> <step> <out prefix>
"""
import colorsys
import sys

import numpy as np

path, w, h, step, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
data = np.fromfile(path, dtype=np.uint8)
n = data.size // (w * h * 3)
frames = data[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32)
bg = np.median(frames, axis=0)


def hue(t):
    """t from 0 to 1 -> blue (0.66) to red (0.0)."""
    return np.array(colorsys.hsv_to_rgb(0.66 * (1 - t), 1.0, 1.0)) * 255


# Foreground: far enough from the background in any channel (the character is the thing that is not always there).
diff = np.abs(frames - bg).max(axis=3)
fg = diff > 40

def outline(mask):
    """The edge of a mask, two pixels thick: the mask minus itself shrunk."""
    inner = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
        inner &= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return mask & ~inner


# Ghost OUTLINES: filled copies hide each other, outlines do not.
ghosts = bg * 0.35 + 255 * 0.65  # a pale background so the colours read
picks = list(range(0, n, step))
for k, i in enumerate(picks):
    edge = outline(fg[i])
    ghosts[edge] = hue(k / max(1, len(picks) - 1))
ghosts.clip(0, 255).astype(np.uint8).tofile(out + "_ghosts.raw")

# Peak time: each pixel coloured by WHEN it changed the most, i.e. when that region was moving fastest. Regions
# that peak early are blue, late red, so the colours show the order the parts moved in.
change = np.abs(frames[1:] - frames[:-1]).max(axis=3)
moved = change.max(axis=0) > 45
peak = change.argmax(axis=0)
onset = frames[0].mean(axis=2, keepdims=True).repeat(3, axis=2) * 0.35 + 140
ys, xs = np.nonzero(moved)
for y, x in zip(ys, xs):
    onset[y, x] = hue(peak[y, x] / max(1, n - 2))
onset.clip(0, 255).astype(np.uint8).tofile(out + "_onset.raw")
print("frames", n, "ghost copies", len(picks), "moving pixels", int(moved.sum()))
