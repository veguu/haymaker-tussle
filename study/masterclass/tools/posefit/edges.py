"""Analysis only: an edge map of the reference figure (gradient of brightness) with a labelled pixel grid, so each
box's corners can be read exactly. Usage: python edges.py <frame.png> <x0> <y0> <w> <h> <scale> <out.png>"""
import subprocess, sys
import numpy as np
src, x0, y0, w, h, k, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"crop={w}:{h}:{x0}:{y0}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
img = np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(float)
L = img.mean(2)
gx = np.zeros_like(L); gy = np.zeros_like(L)
gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
g = np.hypot(gx, gy)
g = np.clip(g / 40, 0, 1)
base = (img * 0.35 + 255 * g[..., None] * np.array([1, 1, 1]) * 0.9).clip(0, 255)
big = np.kron(base, np.ones((k, k, 1)))
for i in range(0, w + 1, 5):
    c = (0, 200, 255) if i % 50 == 0 else ((255, 200, 0) if i % 10 == 0 else (90, 70, 0))
    if i * k < big.shape[1]: big[:, i * k] = c
for j in range(0, h + 1, 5):
    c = (0, 200, 255) if j % 50 == 0 else ((255, 200, 0) if j % 10 == 0 else (90, 70, 0))
    if j * k < big.shape[0]: big[j * k] = c
H2, W2 = big.shape[:2]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W2}x{H2}", "-i", "-", out], input=big.astype(np.uint8).tobytes())
print(out, "grid: cyan every 50px, yellow every 10px, dim every 5px; origin", x0, y0)
