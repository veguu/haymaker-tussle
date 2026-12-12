"""Measure the reference pose box by box (analysis only).

The reference rig is six boxes of known size (R6). This solves the camera and every joint's full Transform
(rotation AND slide, as a clip keys it) so the boxes reproject onto the reference picture face for face:
  - each box face must cover one evenly lit patch of the picture (the variance of the picture's brightness inside
    each projected face is the main cost: a face that straddles two real faces has high variance),
  - the union of the boxes must cover the white rig (outline IoU),
  - the box corners read off the zoomed edge maps by hand must sit on projected corners (soft).
A tiny software rasteriser (painter's order, back faces culled) gives the face id of every pixel.
  python boxfit.py <start.json> <out.json> [rounds]"""
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/gold/tools")
import r6_clips as R  # noqa: E402

W, H, OX, OY = 384, 540, 422, 108
FLOOR_Y = 395
img = np.frombuffer(open(HERE + "/ref_crop.rgb", "rb").read(), np.uint8).reshape(H, W, 3).astype(float)
mx, mn = img.max(2), img.min(2)
sat = (mx - mn) / np.maximum(mx, 1)
REF = ((img[..., 2] >= img[..., 1] - 4) & (mx > 110) & (sat < 0.3)) | ((mx > 240) & (sat < 0.3))
REF &= np.roll(REF, 4, 0) & np.roll(REF, -4, 0)
LUM = img.mean(2)
S = 2
REFs, LUMs = REF[::S, ::S], LUM[::S, ::S]
VALID = np.zeros_like(REFs)
VALID[: FLOOR_Y // S] = True
ys, xs = np.mgrid[0:H:S, 0:W:S].astype(float)
GVAR = LUMs[REFs & VALID].var()
# hand-read corners (full-frame pixels from the zoomed edge maps), by part
PTS = {
    "Right Arm": [(549, 245), (600, 270), (578, 320), (513, 291), (518, 357), (573, 386)],
    "Left Arm": [(591, 302), (656, 281), (670, 392), (730, 378), (740, 326)],
    "Torso": [(575, 397), (667, 414), (710, 409), (711, 276)],
    "Right Leg": [(562, 410), (616, 430), (610, 517), (564, 504), (638, 506)],
    "Left Leg": [(650, 549), (726, 550), (627, 436), (699, 406)],
    "Head": [(598, 200), (679, 200)],
}
PTS = {p: np.array([(x - OX, y - OY) for x, y in v], float) for p, v in PTS.items()}
JOINTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
HEAD_BOX = (1.25, 1.25, 1.25)
FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
NORMALS = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]


def rot(a):
    x, y, z = (math.radians(t) for t in a)
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return rx @ ry @ rz


def world(v):
    out = {}
    for part in JOINTS:
        parent, c0, _ = R.JOINTS[part]
        t = np.eye(4)
        t[:3, :3] = rot(v[part][:3])
        t[:3, 3] = v[part][3:]
        out[part] = (out[parent] if parent else np.eye(4)) @ c0 @ t @ R.INVERSE[part]
    return out


def box_corners(m, size):
    sx, sy, sz = (s / 2 for s in size)
    c = np.array([[a, b, d, 1] for a in (-sx, sx) for b in (-sy, sy) for d in (-sz, sz)]).T
    return (m @ c)[:3].T


def camera(c, look):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    d = np.array([math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)])
    eye = look + d * c["dist"]
    f = (look - eye) / np.linalg.norm(look - eye)
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return eye, f, r, u, (H / 2) / math.tan(math.radians(c["fov"]) / 2)


def project(pts, c, cam):
    eye, f, r, u, focal = cam
    v = pts - eye
    z = v @ f
    return np.stack([W / 2 + c["sx"] + focal * (v @ r) / z, H / 2 + c["sy"] - focal * (v @ u) / z], 1)


def scene(x):
    """Every box: world matrix, size, 3D corners, 2D corners."""
    wd = world(x["pose"])
    look = wd["Torso"][:3, 3] - np.array([0, 0.5, 0])
    cam = camera(x["cam"], look)
    out = {}
    for p, m in wd.items():
        size = HEAD_BOX if p == "Head" else R.SIZES[p]
        c3 = box_corners(m, size)
        out[p] = (m, size, c3, project(c3, x["cam"], cam))
    return out, cam


def raster(sc, cam):
    """Face-id image (-1 = empty): painter's order over the visible (front-facing) faces."""
    eye = cam[0]
    faces = []
    for pi, p in enumerate(JOINTS):
        m, size, c3, c2 = sc[p]
        for fi, (q, n) in enumerate(zip(FACES, NORMALS)):
            centre = c3[list(q)].mean(0)
            normal = m[:3, :3] @ np.array(n, float)
            if normal @ (eye - centre) <= 0:
                continue
            faces.append((np.linalg.norm(eye - centre), pi * 6 + fi, c2[list(q)]))
    faces.sort(key=lambda t: -t[0])
    ids = np.full(xs.shape, -1)
    hh, ww = xs.shape
    for _, fid, poly in faces:
        area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
        sgn = 1 if area > 0 else -1
        c0, c1 = max(0, int(poly[:, 0].min() // S)), min(ww, int(poly[:, 0].max() // S) + 2)
        r0, r1 = max(0, int(poly[:, 1].min() // S)), min(hh, int(poly[:, 1].max() // S) + 2)
        if c0 >= c1 or r0 >= r1:
            continue
        X, Y = xs[r0:r1, c0:c1], ys[r0:r1, c0:c1]
        m = np.ones(X.shape, bool)
        for i in range(4):
            a, b = poly[i], poly[(i + 1) % 4]
            m &= sgn * ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) >= 0
        ids[r0:r1, c0:c1][m] = fid
    return ids


def loss(x, detail=False):
    sc, cam = scene(x)
    ids = raster(sc, cam)
    a, b = (ids >= 0) & VALID, REFs & VALID
    iou = (a & b).sum() / max((a | b).sum(), 1)
    inside = (ids >= 0) & REFs & VALID
    fid, lum = ids[inside], LUMs[inside]
    var = 0.0
    if fid.size:
        cnt = np.bincount(fid, minlength=36)
        s1 = np.bincount(fid, lum, minlength=36)
        s2 = np.bincount(fid, lum * lum, minlength=36)
        k = cnt > 0
        var = float((s2[k] - s1[k] ** 2 / cnt[k]).sum() / fid.size / GVAR)
    pts = 0.0
    n = 0
    for p, obs in PTS.items():
        c2 = sc[p][3]
        d = np.sqrt(((obs[:, None, :] - c2[None]) ** 2).sum(2)).min(1)
        pts += float((np.minimum(d, 40) ** 2).sum())
        n += len(obs)
    pts = math.sqrt(pts / n)
    slide = sum(float(np.linalg.norm(x["pose"][p][3:])) for p in JOINTS if p != "Torso")
    floor = sum(max(0.0, -3.0 - float(sc[p][2][:, 1].min())) for p in ("Right Leg", "Left Leg"))
    total = (1 - iou) * 4 + var * 1.5 + pts / 5 + slide * 0.05 + floor * 5
    if detail:
        return total, dict(iou=round(iou, 3), var=round(var, 3), pts_px=round(pts, 1), slide=round(slide, 2), floor=round(floor, 3))
    return total


STEPS = [("cam", k, s) for k, s in (("az", 4), ("el", 3), ("dist", 0.8), ("fov", 4), ("sx", 6), ("sy", 6))]
for p in JOINTS:
    STEPS += [(p, i, 10 if i < 3 else 0.12) for i in (range(6) if p == 'Torso' else range(3))]  # limbs only turn on their R6 joint


def get(x, k):
    return x["cam"][k[1]] if k[0] == "cam" else x["pose"][k[0]][k[1]]


def put(x, k, val):
    if k[0] == "cam":
        x["cam"][k[1]] = val
    else:
        x["pose"][k[0]][k[1]] = val


if __name__ == "__main__":
    start, outp = sys.argv[1], sys.argv[2]
    rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    x = json.load(open(start))
    x["pose"] = {p: [float(t) for t in x["pose"][p]] for p in JOINTS}
    best = loss(x)
    scale = 1.0
    random.seed(1)
    for rnd in range(rounds):
        improved = False
        for kp_, kk_, s in STEPS:
            k = (kp_, kk_)
            for sgn in (1, -1):
                old = get(x, k)
                put(x, k, old + sgn * s * scale)
                v = loss(x)
                if v < best - 1e-6:
                    best, improved = v, True
                    break
                put(x, k, old)
        # random joint nudges to hop out of shallow pits
        for _ in range(30):
            ks = random.sample(STEPS, 3)
            olds = [get(x, (k[0], k[1])) for k in ks]
            for (kp, kk, ks_), o in zip(ks, olds):
                put(x, (kp, kk), o + random.gauss(0, 1) * ks_ * scale)
            v = loss(x)
            if v < best - 1e-6:
                best, improved = v, True
            else:
                for k, o in zip(ks, olds):
                    put(x, (k[0], k[1]), o)
        if not improved:
            scale *= 0.6
            if scale < 0.05:
                break
        print(rnd, round(best, 4), loss(x, True)[1], "scale", round(scale, 3), flush=True)
    json.dump(x, open(outp, "w"), indent=1)
    print("final", round(best, 4), loss(x, True)[1])
