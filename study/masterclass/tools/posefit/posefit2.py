"""Fit the stance's own key values (rx, ry, rz, px, py, pz per joint, as the stance script keys them) and a camera
to the reference picture: the outline of the white rig plus points read off the zoomed picture (each arm's hand and
shoulder end, each leg's top and foot, the head's top). The torso's turn is held at the stance's -30 so the body
keeps facing the target; the camera orbits instead. Measuring a reference: the stance is then keyed in Blender.
  python posefit2.py <start.json or -> <out.json> [iterations]"""
import json
import math
import sys

import numpy as np

import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/gold/tools")
import r6_clips as R  # noqa: E402

W, H = 384, 540
IGNORE_Y = 395
img = np.frombuffer(open(HERE + "/ref_crop.rgb", "rb").read(), np.uint8).reshape(H, W, 3).astype(float)
mx, mn = img.max(2), img.min(2)
sat = (mx - mn) / np.maximum(mx, 1)
g_, b_ = img[..., 1], img[..., 2]
REF = ((b_ >= g_ - 4) & (mx > 110) & (sat < 0.3)) | ((mx > 240) & (sat < 0.3))
REF &= np.roll(REF, 4, 0) & np.roll(REF, -4, 0)
REF[IGNORE_Y:] = False
S = 2
REFs = REF[::S, ::S]
VALID = np.zeros_like(REFs)
VALID[: IGNORE_Y // S] = True
ys, xs = np.mgrid[0:H:S, 0:W:S].astype(float)
POINTS = [("Left Arm", -1, (208, 157)), ("Left Arm", 1, (287, 252)), ("Right Arm", -1, (120, 230)),
          ("Right Arm", 1, (167, 187)), ("Left Leg", -1, (265, 438)), ("Left Leg", 1, (243, 300)),
          ("Right Leg", -1, (180, 402)), ("Right Leg", 1, (178, 298)), ("Head", 0.6, (213, 92))]


def rx(a):
    a = math.radians(a)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def ry(a):
    a = math.radians(a)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def rz(a):
    a = math.radians(a)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


SAMPLE = np.array([[dx, t, dz, 1] for t in np.linspace(-0.95, 0.95, 12) for dx in (-0.45, 0, 0.45) for dz in (-0.45, 0.45)]).T
JOINTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")


def world(v):
    out = {}
    for part in JOINTS:
        parent, c0, c1 = R.JOINTS[part]
        t = np.eye(4)
        a = v[part]
        t[:3, :3] = rx(a[0]) @ ry(a[1]) @ rz(a[2])
        t[:3, 3] = a[3:]
        out[part] = (out[parent] if parent else np.eye(4)) @ c0 @ t @ R.INVERSE[part]
    return out


def corners(m, size):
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


def hull(P):
    P = sorted(map(tuple, P))

    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h

    lo, up = half(P), half(P[::-1])
    return np.array(lo[:-1] + up[:-1])


def fill(poly):
    m = np.ones(xs.shape, bool)
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        m &= (b[0] - a[0]) * (ys - a[1]) - (b[1] - a[1]) * (xs - a[0]) >= 0
    return m


def unpack(x):
    v = {p: list(x["pose"][p]) for p in JOINTS}
    return v, x["cam"]


def loss(x, detail=False):
    v, c = unpack(x)
    wd = world(v)
    look = wd["Torso"][:3, 3] - np.array([0, 0.5, 0])
    cam = camera(c, look)
    mask = np.zeros(xs.shape, bool)
    for p, m in wd.items():
        mask |= fill(hull(project(corners(m, R.SIZES[p]), c, cam)))
    a, b = mask & VALID, REFs & VALID
    iou = (a & b).sum() / max((a | b).sum(), 1)
    pts = 0.0
    for p, end, xy in POINTS:
        q = project((wd[p] @ np.array([0, end, 0, 1.0]))[:3][None], c, cam)[0]
        pts += np.hypot(q[0] - xy[0], q[1] - xy[1]) / 120
    floor = sum(abs(corners(wd[p], R.SIZES[p])[:, 1].min() + 3.0) for p in ("Left Leg", "Right Leg"))
    slide = sum(max(0, float(np.linalg.norm(v[p][3:])) - 0.5) for p in ("Left Arm", "Right Arm"))
    slide += sum(max(0, float(np.linalg.norm(v[p][3:])) - 0.3) for p in ("Left Leg", "Right Leg"))
    # parts never pass through each other: sampled points of each arm inside the head, the torso or the other arm
    clash = 0
    inv = {p: np.linalg.inv(wd[p]) for p in ("Head", "Torso", "Left Arm", "Right Arm")}
    for a in ("Left Arm", "Right Arm"):
        pts3 = (wd[a] @ SAMPLE)[:3]
        for o in ("Head", "Torso", "Right Arm" if a == "Left Arm" else "Left Arm"):
            l = (inv[o] @ np.vstack([pts3, np.ones(pts3.shape[1])]))[:3]
            half = np.array(R.SIZES[o])[:, None] / 2 - 0.02
            clash += int(np.all(np.abs(l) < half, 0).sum())
    total = 2 * (1 - iou) + pts + floor + slide + clash * 0.25
    if detail:
        return dict(iou=round(iou, 3), points=round(pts, 3), floor=round(floor, 3), slide=round(slide, 3), clash=clash)
    return total


# what may move, and by how much per step
FREE = [("cam", "az", 6), ("cam", "el", 4), ("cam", "dist", 1.2), ("cam", "fov", 5), ("cam", "sx", 8), ("cam", "sy", 8)]
FREE += [("Torso", 0, 4), ("Torso", 1, 4), ("Torso", 4, 0.1)]  # lean, tilt, height (turn held)
for p in ("Left Arm", "Right Arm"):
    FREE += [(p, 0, 12), (p, 1, 12), (p, 2, 12), (p, 3, 0.15), (p, 4, 0.15), (p, 5, 0.15)]
for p in ("Left Leg", "Right Leg"):
    FREE += [(p, 0, 6), (p, 1, 6), (p, 2, 6), (p, 3, 0.1), (p, 4, 0.1), (p, 5, 0.1)]


def get(x, k, i):
    return x["cam"][i] if k == "cam" else x["pose"][k][i]


def put(x, k, i, val):
    y = json.loads(json.dumps(x))
    if k == "cam":
        y["cam"][i] = val
    else:
        y["pose"][k][i] = val
    return y


if __name__ == "__main__":
    if sys.argv[1] == "-":
        x = {"cam": dict(az=15, el=16, dist=9, fov=55, sx=25, sy=0),
             "pose": {"Torso": [5.5, -8, -30, -0.2, -0.2, 0.03], "Head": [4, 0, 45, 0, 0, 0],
                      "Left Arm": [0, -35, -130, -0.3, 0, 0], "Right Arm": [0, 55, 125, 0.3, 0, 0],
                      "Right Leg": [0, 0, 0, 0, 0, 0], "Left Leg": [0, 0, 0, 0, 0, 0]}}
    else:
        x = json.load(open(sys.argv[1]))
    best, bl = x, loss(x)
    print("start", round(bl, 4), loss(x, True))
    rng = np.random.default_rng(2)
    scale = 1.0
    for it in range(int(sys.argv[3]) if len(sys.argv) > 3 else 60):
        improved = False
        for k, i, st in FREE:
            for sgn in (1, -1):
                q = put(best, k, i, get(best, k, i) + sgn * st * scale)
                lq = loss(q)
                if lq < bl - 1e-5:
                    best, bl, improved = q, lq, True
        for _ in range(25):
            q = best
            for j in rng.choice(len(FREE), 3, replace=False):
                k, i, st = FREE[j]
                q = put(q, k, i, get(q, k, i) + rng.normal() * st * scale)
            lq = loss(q)
            if lq < bl - 1e-5:
                best, bl, improved = q, lq, True
        if not improved:
            scale *= 0.6
            if scale < 0.05:
                break
        if it % 5 == 0:
            print(it, round(bl, 4), round(scale, 3), flush=True)
    print("final", round(bl, 4), loss(best, True))
    json.dump(best, open(sys.argv[2], "w"), indent=1)
    print(json.dumps({k: [round(t, 2) for t in v] for k, v in best["pose"].items()}))
    print(json.dumps({k: round(t, 2) for k, t in best["cam"].items()}))
