# the reviewer's still-frame test, offline: rasterise every part's box (convex hull of its 8 projected corners) at 320x180,
# far parts first, and count the pixels whose part label changes from one frame to the next
import numpy as np, measure as M, cams as C
from lib import *
W, K, PR, C0 = M.frames()
X, Y = np.meshgrid((np.arange(320) + 0.5) / 160 - 1, 1 - (np.arange(180) + 0.5) / 90)
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
def hull(pts):
    pts = sorted(map(tuple, pts)); lo, up = [], []
    cr = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def label(w, s):
    img = np.zeros(X.shape, np.int8); order = []
    for i, p in enumerate(PARTS):
        sc = [C.proj(s["cam"], s["look"], s["fov"], P(w[p], c)) for c in C.CORNERS[p]]
        if any(q is None for q in sc): continue
        order.append((-np.linalg.norm(w[p][:3, 3] - s["cam"]), i, hull([q[:2] for q in sc])))
    for _, i, h in sorted(order):
        inside = np.ones(X.shape, bool)
        for k in range(len(h)):
            (x0, y0), (x1, y1) = h[k], h[(k + 1) % len(h)]
            inside &= (x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0) >= 0
        img[inside] = i + 1
    return img
for name, s in C.SHOTS.items():
    fr = list(range(s["frames"][0], 255) if "shot 5" in name else s["frames"]); imgs = {f: label(W[f], s) for f in [fr[0] - 1] + fr if f >= 0}
    ch = np.array([int((imgs[f] != imgs[f - 1]).sum()) for f in fr if f - 1 in imgs])
    body = np.mean([(imgs[f] > 0).sum() for f in fr])
    runs, r = [], 0
    for v in ch:
        r = r + 1 if v <= 2 else 0; runs.append(r)
    print("%-8s body %5.0f px | changed px a frame: min %d, 10%% %d, median %d | frames with 0-2 changed: %d | longest run of them: %d" % (name[:8], body, ch.min(), np.percentile(ch, 10), np.median(ch), (ch <= 2).sum(), max(runs)))
