"""Analysis pictures for the box fit (drawn lines over the reference; not art).
  python overlay.py <fit.json> <out_prefix> [clip.json:id@frame]
<prefix>_proof.png    the reference at 2x with the measured boxes as a wireframe (seen edges solid, hidden dotted)
<prefix>_compare.png  the same with our clip's pose (red) from the very same camera
<prefix>_views.png    both poses from the front, the side and above (reference green, ours red), in root space"""
import json
import subprocess
import sys

import numpy as np

sys.argv_saved = list(sys.argv)
sys.argv = [sys.argv[0]]
import boxfit as B  # noqa: E402

sys.argv = sys.argv_saved
sys.path.insert(0, "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/gold/tools")
import r6_clips as R  # noqa: E402

fit = json.load(open(sys.argv[1]))
fit["pose"] = {p: [float(t) for t in fit["pose"][p]] for p in B.JOINTS}
prefix = sys.argv[2]
ours = sys.argv[3] if len(sys.argv) > 3 else None
EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
K = 2
GREEN, RED, YEL = (60, 255, 90), (255, 60, 60), (255, 230, 0)


def save(a, path):
    h, w = a.shape[:2]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path],
                   input=np.clip(a, 0, 255).astype(np.uint8).tobytes(), check=True)


def line(a, p, q, col, dotted=False, thick=1):
    n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) + 1
    for i, t in enumerate(np.linspace(0, 1, n)):
        if dotted and (i // 3) % 2:
            continue
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        for dx in range(-(thick // 2), thick - thick // 2):
            for dy in range(-(thick // 2), thick - thick // 2):
                xi, yi = int(round(x)) + dx, int(round(y)) + dy
                if 0 <= xi < a.shape[1] and 0 <= yi < a.shape[0]:
                    a[yi, xi] = col


def wd_of(src):
    if isinstance(src, dict):
        return B.world(src["pose"])
    path, rest = src.rsplit(":", 1)
    cid, frame = rest.split("@")
    clip = R.Clip(next(c for c in json.load(open(path)) if c["id"] == cid))
    return {k: np.array(m) for k, m in clip.pose(int(frame) / 60).items()}


def boxes(wd):
    out = {}
    for p, m in wd.items():
        size = B.HEAD_BOX if p == "Head" else R.SIZES[p]
        out[p] = (m, size, B.box_corners(m, size))
    return out


# the fitted camera, fixed in world space
wfit = wd_of(fit)
look = wfit["Torso"][:3, 3] - np.array([0, 0.5, 0])
CAM = B.camera(fit["cam"], look)


def proj(c3):
    return B.project(c3, fit["cam"], CAM) * K


def visible_ids(bx):
    """Full-res face-id picture of these boxes, to tell seen edges from hidden ones."""
    old = (B.xs, B.ys, B.S)
    B.ys, B.xs = np.mgrid[0:B.H * K, 0:B.W * K].astype(float) / K
    B.S = 1.0 / K
    sc = {p: (m, size, c3, B.project(c3, fit["cam"], CAM)) for p, (m, size, c3) in bx.items()}
    ids = B.raster(sc, CAM)
    B.xs, B.ys, B.S = old
    return ids


def draw_boxes(a, bx, col, ids):
    for pi, p in enumerate(B.JOINTS):
        m, size, c3 = bx[p]
        c2 = proj(c3)
        for i, j in EDGES:
            mid3 = (c3[i] + c3[j]) / 2
            mid = proj(mid3[None])[0]
            seen = False
            for t in (0.3, 0.5, 0.7):
                q = c2[i] + (c2[j] - c2[i]) * t
                x0, y0 = int(q[0]), int(q[1])
                win = ids[max(0, y0 - 2):y0 + 3, max(0, x0 - 2):x0 + 3]
                if ((win // 6) == pi).any():
                    seen = True
            line(a, c2[i], c2[j], col, dotted=not seen, thick=2 if seen else 1)


ref = B.img.copy()
big = np.kron(ref, np.ones((K, K, 1))) * 0.75
bfit = boxes(wfit)
ids_fit = visible_ids(bfit)
proof = big.copy()
draw_boxes(proof, bfit, GREEN, ids_fit)
for p, obs in B.PTS.items():
    for x, y in obs:
        for dx in range(-3, 4):
            for dy in (-3, 3):
                proof[int(y * K) + dy, int(x * K) + dx] = YEL
                proof[int(y * K) + dx, int(x * K) + dy] = YEL
save(proof, prefix + "_proof.png")
print("loss", B.loss(fit, True))

if ours:
    bour = boxes(wd_of(ours))
    comp = big.copy()
    draw_boxes(comp, bfit, GREEN, ids_fit)
    draw_boxes(comp, bour, RED, visible_ids(bour))
    save(comp, prefix + "_compare.png")
    # front, side, top views in root space (orthographic): front looks down -Z... the character faces -Z,
    # so "front" is seen from -Z looking +Z; side from +X; top from +Y
    views = []
    for name, (u, v) in (("front", ((-1, 0, 0), (0, 1, 0))), ("side", ((0, 0, -1), (0, 1, 0))), ("top", ((-1, 0, 0), (0, 0, -1)))):
        canvas = np.full((420, 300, 3), 24.0)
        for bx, col in ((bfit, GREEN), (bour, RED)):
            for p in B.JOINTS:
                c3 = bx[p][2]
                c2 = np.stack([150 + 40 * (c3 @ np.array(u, float)), 230 - 40 * (c3 @ np.array(v, float))], 1)
                if name == "top":
                    c2[:, 1] += -90
                for i, j in EDGES:
                    line(canvas, c2[i], c2[j], col, thick=1)
        views.append(canvas)
    save(np.concatenate(views, 1), prefix + "_views.png")
