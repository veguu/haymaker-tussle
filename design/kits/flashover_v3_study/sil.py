import numpy as np
from lib import *
import measure as M, cams as C
W, K, PR, C0 = M.frames()
s = C.SHOTS["shot 3 (101-119), square side, the game's BOOM camera"]; cam, look, fov = s["cam"], s["look"], s["fov"]
def outside(w):
    to = C.part_box(w, cam, look, fov, "Torso"); hd = C.part_box(w, cam, look, fov, "Head")
    lo = np.minimum(to[0], hd[0]); hi = np.maximum(to[1], hd[1])
    pts = np.array([C.proj(cam, look, fov, P(w["Left Arm"], c))[:2] for c in C.CORNERS["Left Arm"]])
    d = np.maximum(lo - pts, 0) + np.maximum(pts - hi, 0); return float(np.linalg.norm(d, axis=1).max())
for f in (101, 104, 107, 110, 113, 119):
    w0 = W[f]; tor = fk.read(w0)["Torso"]; cur = outside(w0); res = []
    for a in range(-100, 200, 10):
        for b in range(-30, 100, 10):
            w = dict(w0); w["Left Arm"] = fk.world({"Torso": tor, "Left Arm": (a, b, 0)})["Left Arm"]
            ov = overlaps(w)
            if ov["Head|Left Arm"] > -0.06 or ov["Left Arm|Torso(low half)"] > 0.06 or max(ov["Left Arm|Left Leg"], ov["Left Arm|Right Leg"], ov["Right Arm|Left Arm"]) > -0.06: continue
            res.append((round(outside(w), 3), a, b))
    res.sort(reverse=True); print(f, "current", K["Left Arm"].get(f), "outside %.3f" % cur, "| best", res[:8])
