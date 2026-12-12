"""Proof sheet for the multi-view fit: every view at 2x with the shared pose's boxes as a wireframe (seen edges solid).
  python mvoverlay.py <mvfit.json> <out.png>"""
import json
import subprocess
import sys

import numpy as np

argv = sys.argv
sys.argv = [argv[0]]
import boxfit as B  # noqa: E402
import multiview as M  # noqa: E402

x = json.load(open(argv[1]))
wd = B.world(x["pose"])
EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
K = 2
tiles = []
for i, (c, V) in enumerate(zip(x["cams"], M.VIEWS)):
    if i == 0:
        img = B.img
    else:
        img = np.frombuffer(open(f"{M.HERE}/mv/v{i}.rgb", "rb").read(), np.uint8).reshape(290, 240, 3).astype(float)
    big = np.kron(img, np.ones((K, K, 1))) * 0.8
    look = wd["Torso"][:3, 3] - np.array([0, 0.5, 0])
    cam = M.camera(c, look, V.H)
    for p in B.JOINTS:
        size = B.HEAD_BOX if p == "Head" else B.R.SIZES[p]
        c3 = B.box_corners(wd[p], size)
        c2 = M.project(c3, c, cam, V.W, V.H) * K
        col = (60, 255, 90) if p != "Head" else (255, 230, 0)
        for a, b in EDGES:
            for t in np.linspace(0, 1, 300):
                q = c2[a] + (c2[b] - c2[a]) * t
                xi, yi = int(q[0]), int(q[1])
                if 0 <= xi < big.shape[1] - 1 and 0 <= yi < big.shape[0] - 1:
                    big[yi:yi + 2, xi:xi + 2] = col
    # to a common tile height
    h = 580
    w = int(big.shape[1] * h / big.shape[0])
    ys = (np.arange(h) * big.shape[0] / h).astype(int)
    xs = (np.arange(w) * big.shape[1] / w).astype(int)
    tiles.append(big[ys][:, xs])
sheet = np.concatenate(tiles, 1)
h, w = sheet.shape[:2]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", argv[2]],
               input=np.clip(sheet, 0, 255).astype(np.uint8).tobytes(), check=True)
print(argv[2])
