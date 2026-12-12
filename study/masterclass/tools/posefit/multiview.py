"""Multi-view fit of the reference stance (analysis only).

The same fist guard is seen in the front showcase frame and in seven frames of the video's closing camera sweep
(rig 2). One shared pose (real R6 joints: every limb only turns; the torso may turn and move) and one camera per view
are solved so the boxes cover each view's white rig with each box face on one evenly lit patch. A wrong depth reading
(the box "optical illusion") fits one view but misses in the others.
  python multiview.py <start.json> <out.json> [rounds]
start.json: {"pose": {...}, "cams": [cam per view] } or a single-view pose json (its cam is used for view 0)."""
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv
sys.argv = [sys.argv[0]]
import boxfit as B  # noqa: E402

sys.argv = argv
JOINTS = B.JOINTS
S = 2


def seg(img):
    mx, mn = img.max(2), img.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    m = ((img[..., 2] >= img[..., 1] - 4) & (mx > 110) & (sat < 0.3)) | ((mx > 240) & (sat < 0.3))
    return m & np.roll(m, 4, 0) & np.roll(m, -4, 0)


class View:
    def __init__(self, img, valid):
        self.H, self.W = img.shape[:2]
        self.ref = seg(img)[::S, ::S]
        self.lum = img.mean(2)[::S, ::S]
        self.valid = valid[::S, ::S]
        self.ys, self.xs = np.mgrid[0:self.H:S, 0:self.W:S].astype(float)
        self.gvar = self.lum[self.ref & self.valid].var()


VIEWS = []
v0 = B.img.copy()
val0 = np.zeros(v0.shape[:2], bool)
val0[:B.FLOOR_Y] = True
VIEWS.append(View(v0, val0))
for k in range(1, 8):
    im = np.frombuffer(open(f"{HERE}/mv/v{k}.rgb", "rb").read(), np.uint8).reshape(290, 240, 3).astype(float)
    val = np.zeros((290, 240), bool)
    val[:262, 38:212] = True  # the rig only: neighbours at the edges and the floor disc left out
    VIEWS.append(View(im, val))


def camera(c, look, H):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    d = np.array([math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)])
    eye = look + d * c["dist"]
    f = (look - eye) / np.linalg.norm(look - eye)
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return eye, f, r, u, (H / 2) / math.tan(math.radians(c["fov"]) / 2)


def project(pts, c, cam, W, H):
    eye, f, r, u, focal = cam
    v = pts - eye
    z = v @ f
    return np.stack([W / 2 + c["sx"] + focal * (v @ r) / z, H / 2 + c["sy"] - focal * (v @ u) / z], 1)


def view_loss(wd, c, V):
    look = wd["Torso"][:3, 3] - np.array([0, 0.5, 0])
    cam = camera(c, look, V.H)
    eye = cam[0]
    faces = []
    for pi, p in enumerate(JOINTS):
        m = wd[p]
        size = B.HEAD_BOX if p == "Head" else B.R.SIZES[p]
        c3 = B.box_corners(m, size)
        c2 = project(c3, c, cam, V.W, V.H)
        for fi, (q, n) in enumerate(zip(B.FACES, B.NORMALS)):
            centre = c3[list(q)].mean(0)
            if (m[:3, :3] @ np.array(n, float)) @ (eye - centre) <= 0:
                continue
            faces.append((np.linalg.norm(eye - centre), pi * 6 + fi, c2[list(q)]))
    faces.sort(key=lambda t: -t[0])
    ids = np.full(V.xs.shape, -1)
    hh, ww = V.xs.shape
    for _, fid, poly in faces:
        area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
        sgn = 1 if area > 0 else -1
        c0, c1 = max(0, int(poly[:, 0].min() // S)), min(ww, int(poly[:, 0].max() // S) + 2)
        r0, r1 = max(0, int(poly[:, 1].min() // S)), min(hh, int(poly[:, 1].max() // S) + 2)
        if c0 >= c1 or r0 >= r1:
            continue
        X, Y = V.xs[r0:r1, c0:c1], V.ys[r0:r1, c0:c1]
        mk = np.ones(X.shape, bool)
        for i in range(4):
            a, b = poly[i], poly[(i + 1) % 4]
            mk &= sgn * ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) >= 0
        ids[r0:r1, c0:c1][mk] = fid
    a, b = (ids >= 0) & V.valid, V.ref & V.valid
    iou = (a & b).sum() / max((a | b).sum(), 1)
    inside = (ids >= 0) & V.ref & V.valid
    var = 0.0
    if inside.any():
        fid, lum = ids[inside], V.lum[inside]
        cnt = np.bincount(fid, minlength=36)
        s1 = np.bincount(fid, lum, minlength=36)
        s2 = np.bincount(fid, lum * lum, minlength=36)
        k = cnt > 0
        var = float((s2[k] - s1[k] ** 2 / cnt[k]).sum() / fid.size / V.gvar)
    return (1 - iou) * 4 + var * 1.5, iou, var


def total(x, detail=False):
    wd = B.world(x["pose"])
    floor = sum(max(0.0, -3.0 - float(B.box_corners(wd[p], B.R.SIZES[p])[:, 1].min())) for p in ("Right Leg", "Left Leg"))
    parts = [view_loss(wd, c, V) for c, V in zip(x["cams"], VIEWS)]
    t = sum(p[0] for p in parts) / len(parts) + floor * 5
    if detail:
        return t, [(round(p[1], 3), round(p[2], 3)) for p in parts]
    return t


CAMSTEPS = (("az", 4), ("el", 3), ("dist", 0.8), ("fov", 4), ("sx", 5), ("sy", 5))


def descend(x, keys, rounds, label):
    best = total(x)
    scale = 1.0
    random.seed(len(keys))
    for rnd in range(rounds):
        improved = False
        for k in keys:
            for sgn in (1, -1):
                ref, idx, step = k
                old = ref[idx]
                ref[idx] = old + sgn * step * scale
                v = total(x)
                if v < best - 1e-6:
                    best, improved = v, True
                    break
                ref[idx] = old
        for _ in range(20):
            ks = random.sample(keys, min(3, len(keys)))
            olds = [k[0][k[1]] for k in ks]
            for (ref, idx, step), o in zip(ks, olds):
                ref[idx] = o + random.gauss(0, 1) * step * scale
            v = total(x)
            if v < best - 1e-6:
                best, improved = v, True
            else:
                for (ref, idx, _), o in zip(ks, olds):
                    ref[idx] = o
        if not improved:
            scale *= 0.6
            if scale < 0.05:
                break
        print(label, rnd, round(best, 4), flush=True)
    return best


if __name__ == "__main__":
    x = json.load(open(argv[1]))
    rounds = int(argv[3]) if len(argv) > 3 else 40
    x["pose"] = {p: [float(t) for t in x["pose"][p]] for p in JOINTS}
    if "cams" not in x:
        c0 = {k: v for k, v in x["cam"].items() if k != "look"}
        x["cams"] = [c0] + [None] * 7
    # each new view's camera: coarse search over orbit first, pose held
    for i in range(1, 8):
        if x["cams"][i] is not None:
            continue
        best = None
        for az in range(-60, 61, 15):
            for el in (5, 15, 25):
                c = dict(az=float(az), el=float(el), dist=9.0, fov=40.0, sx=0.0, sy=0.0)
                wd = B.world(x["pose"])
                v = view_loss(wd, c, VIEWS[i])[0]
                if best is None or v < best[0]:
                    best = (v, c)
        x["cams"][i] = best[1]
    # cameras alone, then pose and cameras together
    camkeys = [(c, k, s) for c in x["cams"] for k, s in CAMSTEPS]
    descend(x, camkeys, rounds, "cams")
    posekeys = [(x["pose"][p], i, 8.0) for p in JOINTS for i in range(3)]
    posekeys += [(x["pose"]["Torso"], i, 0.1) for i in (3, 4, 5)]
    descend(x, posekeys + camkeys, rounds, "all")
    json.dump(x, open(argv[2], "w"), indent=1)
    print("final", total(x, True))
