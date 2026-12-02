"""Fit the R6 rig's hold pose AND the cameras to reference frames (owner: "find the exact angle of the reference and
match the pose 1:1").

  "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" animations/hand/fit_ref_pose.py <points.json> <out.json>

points.json holds one or more VIEWS of the same pose (the reference video shows the punch from two camera angles; one
photo alone leaves the depth ambiguous, two pin it). Each view: image pixels of the full frame, each point at the
CENTRE of its limb (owner's rule), the principal point, the focal length (Roblox's 70-degree vertical lens at the
frame's height), the horizon row, and starting yaws for the search:
  {"views": [{"name":..,"cx":..,"cy":..,"f":..,"horizon":..,"yaws":[..],"sigma":{point: px},
              "points":{"head":[u,v], ...}}]}
Point names: head, neck, hip, waist_r, waist_l (torso); ps/fist (punching arm's top end / far end), os/oh (off arm);
rt/r_end (rear = Right Leg top / far end), rk (a point along the visible start of the rear leg: direction only);
ft/ff (front = Left Leg top / far end). Any point may be missing from a view.

Model (root space: +X right, +Y up, -Z forward, floor at y = -3): the torso is the rig's own Torso joint values
(rx, ry, rz, height; fwd/side fixed), each limb a 2-stud block given by its world direction and its top end, which
may sit off its socket (R6 limbs may disconnect) at a small cost. Cameras: position, yaw, pitch, no roll, fixed lens.
Extra terms: both feet on the floor, the punch straight forward (-Z), each view's horizon on its measured row.
Solved with Levenberg-Marquardt (numeric Jacobian) from several starting yaws. Writes the cameras and the pose.
"""
import importlib.util
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("bc", os.path.join(os.path.dirname(HERE), "build_clips.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

data = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
VIEWS = data["views"]
for view in VIEWS:
    view["P2"] = {k: np.array(v, float) for k, v in view["points"].items()}
GROUND = bc.GROUND
TORSO_FIXED = (0.12, -0.5)  # the torso's side and forward shift (the cross's CONTACT values)
HEAD = (-2, 0, -36, 0, 0, 0)
OFFSET_SIGMA = {"Right Arm": 0.15, "Left Arm": 0.15, "Right Leg": 0.45, "Left Leg": 0.45}
LIMBS = ("Right Arm", "Left Arm", "Right Leg", "Left Leg")
DEFAULT_SIGMA = {"head": 25.0, "neck": 15.0}
PRIORS = data.get("priors", {"torso_lean": [15.0, 25.0], "Left Leg": [-80.0, 15.0]})  # degrees: mean, sigma
NT = 4 + 6 * len(LIMBS)  # per limb: az, el, top offset (3), roll


def direction(az, el):
    """az: degrees from -Z toward +X; el: degrees above horizontal."""
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])


def unpack(p):
    q = {"torso": p[0:4], "cams": [p[NT + 5 * i:NT + 5 * i + 5] for i in range(len(VIEWS))]}
    i = 4
    for limb in LIMBS:
        q[limb] = (p[i:i + 2], p[i + 2:i + 5], p[i + 5])
        i += 6
    return q


def model(p):
    q = unpack(p)
    rx, ry, rz, h = q["torso"]
    torso_vals = (rx, ry, rz, TORSO_FIXED[0], TORSO_FIXED[1], h)
    parts = bc.part_transforms({"Torso": torso_vals, "Head": HEAD})
    rot = np.array(parts["Torso"][0])
    pos = np.array(parts["Torso"][1])
    pts = {"head": np.array(parts["Head"][1]), "neck": pos + rot @ [0, 1, 0], "hip": pos + rot @ [0, -1, 0],
           "waist_r": pos + rot @ [1, -1, 0], "waist_l": pos + rot @ [-1, -1, 0]}
    limbs = {}
    for limb in LIMBS:
        (az, el), off, roll = q[limb]
        d = direction(az, el)  # top -> far end
        if "Arm" in limb:
            socket = pos + rot @ np.array(bc.SHOULDER[limb]) + d * 0.4
        else:
            socket = pos + rot @ np.array(bc.HIP[limb])
        limbs[limb] = (socket + off, d, roll)
    pts["ps"], pts["fist"] = limbs["Right Arm"][0], limbs["Right Arm"][0] + 2 * limbs["Right Arm"][1]
    pts["os"], pts["oh"] = limbs["Left Arm"][0], limbs["Left Arm"][0] + 2 * limbs["Left Arm"][1]
    pts["rt"], pts["r_end"] = limbs["Right Leg"][0], limbs["Right Leg"][0] + 2 * limbs["Right Leg"][1]
    pts["ft"], pts["ff"] = limbs["Left Leg"][0], limbs["Left Leg"][0] + 2 * limbs["Left Leg"][1]
    return q, parts, pts, limbs, torso_vals


def camera(cam):
    x, y, z, yaw, pitch = cam
    a, t = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.sin(a) * math.cos(t), -math.sin(t), -math.cos(a) * math.cos(t)])  # pitch + looks DOWN
    right = np.array([math.cos(a), 0.0, -math.sin(a)])
    up = np.cross(right, fwd)
    return np.array([x, y, z]), right, up, fwd


def project(view, cam, X):
    P, right, up, fwd = camera(cam)
    r = X - P
    zc = max(r @ fwd, 0.1)
    return np.array([view["cx"] + view["f"] * (r @ right) / zc, view["cy"] - view["f"] * (r @ up) / zc])


POLY_NAMES = {"punch arm": "Right Arm", "off arm": "Left Arm", "rear leg": "Right Leg", "front leg": "Left Leg"}
PART_POINTS = {"Right Arm": ("ps", "fist"), "Left Arm": ("os", "oh"), "Right Leg": ("rt", "r_end", "rk"),
               "Left Leg": ("ft", "ff")}


def hull(points):
    pts = sorted(map(tuple, points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for q_ in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q_) <= 0:
            lower.pop()
        lower.append(q_)
    for q_ in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q_) <= 0:
            upper.pop()
        upper.append(q_)
    return np.array(lower[:-1] + upper[:-1], float)


def moments(poly):
    """Area-weighted centroid and covariance of a polygon (Green's theorem)."""
    x, y = poly[:, 0], poly[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    c = x * y1 - x1 * y
    a = c.sum() / 2
    cx = ((x + x1) * c).sum() / (6 * a)
    cy = ((y + y1) * c).sum() / (6 * a)
    ixx = ((x * x + x * x1 + x1 * x1) * c).sum() / (12 * a) - cx * cx
    iyy = ((y * y + y * y1 + y1 * y1) * c).sum() / (12 * a) - cy * cy
    ixy = ((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * c).sum() / (24 * a) - cx * cy
    return np.array([cx, cy]), np.array([ixx, ixy, iyy])


def limb_side(d, rot, roll):
    """The block's side axis: the torso's X made square to the block, then turned `roll` degrees about the block."""
    up = -d
    side = rot[:, 0] - (rot[:, 0] @ up) * up
    side = side / (np.linalg.norm(side) + 1e-9)
    back = np.cross(side, up)
    r = math.radians(roll)
    return side * math.cos(r) + back * math.sin(r)


def limb_corners(limb_top, d, roll, rot):
    """The 8 corners of a 1 x 2 x 1 limb block from its top end, direction and roll."""
    centre = limb_top + d
    up = -d
    side = limb_side(d, rot, roll)
    back = np.cross(side, up)
    return [centre + sx * 0.5 * side + sy * 1.0 * up + sz * 0.5 * back
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


for view in VIEWS:
    view["M"] = {POLY_NAMES[k]: moments(hull(np.array(v, float))) for k, v in view.get("polys", {}).items()}


def seg_dist(x, a, b):
    ab = b - a
    t = np.clip(((x - a) @ ab) / (ab @ ab + 1e-9), 0.0, 1.0)
    return float(np.linalg.norm(x - (a + t * ab)))


EDGE_NAMES = {"punch arm": "Right Arm", "off arm": "Left Arm", "rear leg": "Right Leg", "front leg": "Left Leg"}
if data.get("edges_file") and not os.environ.get("FIT_NO_EDGES"):
    _edges = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), data["edges_file"])))
    for view in VIEWS:
        view["E"] = {EDGE_NAMES[k]: v for k, v in _edges.get(view["name"], {}).items()}
        # The exact edges replace the rough outlines, except a SILHOUETTE the owner drew (the whole block's outline,
        # e.g. the rear leg in A: its top edge is the leg's top end, so the block is that short).
        view["M"] = {POLY_NAMES[k]: moments(hull(np.array(v, float))) for k, v in view.get("silhouettes", {}).items()}
        view["T"] = {POLY_NAMES[k]: moments(hull(np.array(v, float))) for k, v in view.get("tops", {}).items()}


def residuals(p):
    q, parts, pts, limbs, _ = model(p)
    res = []
    for view, cam in zip(VIEWS, q["cams"]):
        sig = dict(DEFAULT_SIGMA, **view.get("sigma", {}))
        skip = {pt for limb in list(view["M"]) + list(view.get("E", {})) + list(view.get("T", {})) for pt in PART_POINTS[limb]}
        rot_e = np.array(parts["Torso"][0])
        for limb, segs in view.get("E", {}).items():
            # EXACT edges (owner: trace around the limbs, exactness matters): every traced edge must lie on one of the
            # block's 12 projected edges - 3 samples along it, each its distance to the best-fitting projected edge.
            top, d, roll = limbs[limb]
            c2 = [project(view, cam, X) for X in limb_corners(top, d, roll, rot_e)]
            box_edges = [(c2[i], c2[j]) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") == 1]
            for seg in segs:
                a_, b_ = np.array(seg[:2], float), np.array(seg[2:], float)
                samples = [a_, (a_ + b_) / 2, b_]
                best = None
                for e0, e1 in box_edges:
                    ds = [seg_dist(x, e0, e1) for x in samples]
                    if best is None or sum(ds) < sum(best):
                        best = ds
                res.extend(np.array(best) / 4.0)
        rot = np.array(parts["Torso"][0])
        for limb, (c_ref, m_ref) in view.get("T", {}).items():
            # TOP-END cap only (owner: "the smaller square represents the top of the leg"; the rest is swung back out
            # of sight): the block's top face (the hip end) projects onto the drawn square.
            top, d, roll = limbs[limb]
            cs = limb_corners(top, d, roll, rot)
            cap = [cs[i] for i in range(8) if (i >> 1) & 1]  # the corners on the +up (top) end
            c, m = moments(hull([project(view, cam, X) for X in cap]))
            res.extend((c - c_ref) / 1.5)  # the owner's own drawing: weighted hard
            res.extend((m - m_ref) / (0.06 * (m_ref[0] + m_ref[2]) / 2))
        for limb, (c_ref, m_ref) in view["M"].items():
            # Outline match (owner: compare OUTLINES, not eyeballed points): the block's projected hull has the
            # traced block's centroid, size and slant (its second moments).
            top, d, roll = limbs[limb]
            poly = hull([project(view, cam, X) for X in limb_corners(top, d, roll, rot)])
            c, m = moments(poly)
            res.extend((c - c_ref) / 5.0)
            scale = 0.12 * (m_ref[0] + m_ref[2]) / 2
            res.extend((m - m_ref) / scale)
        for k, target in view["P2"].items():
            if k == "rk" or k in skip:
                continue
            res.extend((project(view, cam, pts[k]) - target) / sig.get(k, 6.0))
        if "rk" in view["P2"] and "rt" in view["P2"] and "rk" not in skip:
            # Only the start of the rear leg's block shows here: match its 2D direction.
            a2 = project(view, cam, pts["rt"])
            b2 = project(view, cam, pts["rt"] + 0.6 * limbs["Right Leg"][1])
            want = view["P2"]["rk"] - view["P2"]["rt"]
            got = b2 - a2
            ang = math.atan2(got[1], got[0]) - math.atan2(want[1], want[0])
            res.append(((ang + math.pi) % (2 * math.pi) - math.pi) / math.radians(10))
        res.append((view["cy"] - view["f"] * math.tan(math.radians(cam[4])) - view["horizon"]) / 3.0)
        # Cameras stay outside the body and at a follow-camera distance (soft).
        res.append((np.linalg.norm(np.array(cam[:3])) - 10.0) / 6.0)
    for key, (mean, sigma) in PRIORS.items():
        if key == "rear_az":  # the rear leg swings BACK (owner), so it cannot slide out sideways
            daz = (q["Right Leg"][0][0] - mean + 180) % 360 - 180
            res.append(daz / sigma)
            continue
        res.append(((q["torso"][0] if key == "torso_lean" else q[key][0][1]) - mean) / sigma)
    # Feet on the floor (the far end of each leg block; a slanted block's end sits ~0.25 above its lowest corner).
    # The front foot's LOWEST corner on the floor; no corner of either leg under it.
    rot_t = np.array(parts["Torso"][0])
    low_f = min(c[1] for c in limb_corners(limbs["Left Leg"][0], limbs["Left Leg"][1], limbs["Left Leg"][2], rot_t))
    low_r = min(c[1] for c in limb_corners(limbs["Right Leg"][0], limbs["Right Leg"][1], limbs["Right Leg"][2], rot_t))
    res.append((low_f - GROUND) / 0.03)
    res.append(min(low_r - GROUND, 0.0) / 0.03)
    res.append((low_r - GROUND) / 0.1)  # the rear foot ON the floor (its far end rests on it)
    # The punch goes straight forward.
    res.append(limbs["Right Arm"][1][0] / 0.05)
    for limb in LIMBS:
        res.extend(np.array(q[limb][1]) / OFFSET_SIGMA[limb])
    res.append((q["torso"][3] - (-0.5)) / 1.0)
    return np.array(res, float)


def lm(p, iters=300):
    lam = 1e-2
    r = residuals(p)
    cost = r @ r
    for _ in range(iters):  # noqa: B007
        J = np.zeros((len(r), len(p)))
        for j in range(len(p)):
            dp = np.zeros(len(p))
            dp[j] = 1e-4 * max(1.0, abs(p[j]))
            J[:, j] = (residuals(p + dp) - r) / dp[j]
        A = J.T @ J
        g = J.T @ r
        while True:
            step = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g)
            pn = p + step
            rn = residuals(pn)
            cn = rn @ rn
            if cn < cost:
                p, r, cost = pn, rn, cn
                lam = max(lam / 3, 1e-7)
                break
            lam *= 4
            if lam > 1e8:
                return p, cost
        if np.linalg.norm(step) < 1e-7:
            break
    return p, cost


def initial(yaws):
    p = [15, 0, 55, -0.5]
    # Right Arm forward, Left Arm back and down, Right Leg back and down, Left Leg straight down.
    for az, el in ((0, 0), (160, -35), (180, -50), (0, -85)):
        p += [az, el, 0, 0, 0, 0]
    for yaw, view in zip(yaws, VIEWS):
        a = math.radians(yaw)
        dist = 11.0
        # Camera on a ring around the body, looking at it (yaw = the way it looks).
        p += [math.sin(a) * dist, 1.0, math.cos(a) * dist, yaw, 9.0]
    return np.array(p, float)


best = None
INIT = os.environ.get("FIT_INIT")  # start from an earlier fit's parameters (its "p") instead of the yaw search
starts = [None] if INIT else list(itertools.product(*[view["yaws"] for view in VIEWS]))
def rear_grid(p):
    """Brute-force the rear leg's direction and roll (others fixed), so the fit cannot settle a few degrees off."""
    best_c, best_p = None, p
    for az in range(0, 360, 6):
        for el in range(-90, 61, 6):
            for roll in range(-180, 180, 15):
                q_ = p.copy()
                q_[16], q_[17], q_[21] = az, el, roll
                r = residuals(q_)
                c = r @ r
                if best_c is None or c < best_c:
                    best_c, best_p = c, q_
    print("GRID best az", best_p[16], "el", best_p[17], "roll", best_p[21], "cost", round(best_c, 1))
    return best_p


for yaws in starts:
    p0 = np.array(json.load(open(INIT))["p"], float) if INIT else initial(yaws)
    if os.environ.get("FIT_REAR_GRID"):
        p0 = rear_grid(p0)
    p, cost = lm(p0)
    q = unpack(p)
    print("start", yaws, "-> cost", round(cost, 2), "cams yaw", [round(c[3], 1) for c in q["cams"]],
          "torso", [round(v, 1) for v in q["torso"]])
    if best is None or cost < best[1]:
        best = (p, cost)
p, cost = best
q, parts, pts, limbs, torso_vals = model(p)
print("BEST cost", round(cost, 2))
for view, cam in zip(VIEWS, q["cams"]):
    print(" view", view["name"], "camera pos", [round(v, 2) for v in cam[:3]], "yaw", round(cam[3], 1),
          "pitch", round(cam[4], 1))
    for k, target in view["P2"].items():
        if k != "rk":
            e = project(view, cam, pts[k]) - target
            print(f"   {k:7s} error {e[0]:6.1f} {e[1]:6.1f} px")
print("torso values", [round(float(v), 2) for v in torso_vals])
out = {"torso": [float(v) for v in torso_vals], "views": [], "limbs": {}, "p": [float(v) for v in p]}
for view, cam in zip(VIEWS, q["cams"]):
    out["views"].append({"name": view["name"], "pos": [float(v) for v in cam[:3]], "yaw": float(cam[3]),
                         "pitch": float(cam[4]), "f": view["f"], "cx": view["cx"], "cy": view["cy"],
                         "time": view.get("time")})
for limb in LIMBS:
    top, d, roll = limbs[limb]
    side = limb_side(d, np.array(parts["Torso"][0]), roll)
    print(f"  {limb:9s} dir {np.round(d, 3)}  top {np.round(top, 2)}  off {np.round(q[limb][1], 2)}  roll {roll:.1f}")
    out["limbs"][limb] = {"top": [float(v) for v in top], "dir": [float(v) for v in d],
                          "side": [float(v) for v in side]}
json.dump(out, open(OUT, "w"), indent=1)
print("WROTE", OUT)
