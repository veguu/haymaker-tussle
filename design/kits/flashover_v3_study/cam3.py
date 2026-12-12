# shot 2 as the reference frames it: close behind his right shoulder at arm height, looking along the forearm; the hand at about
# 45% across and 52% down, the arm entering from the right edge, his head out of the frame. Search cameras in his root space.
import numpy as np, measure as M, cams as C
from lib import *
W, K, PR, C0 = M.frames()
w = W[60]; sh = P(w["Right Arm"], (0, 0.5, 0)); fist = hand(w, "Right Arm"); print("shoulder at 60", np.round(sh, 2), "fist", np.round(fist, 2))
res = []
for dx in np.arange(0.2, 1.61, 0.2):
  for dy in np.arange(-0.2, 0.81, 0.2):
    for dz in np.arange(0.4, 2.41, 0.4):
      for fov in (40, 50, 60, 70):
        cam = sh + np.array([dx, dy, dz]); 
        for lx in (-0.6, -0.3, 0.0):
          look = C0 + np.array([lx, 0, 0]); sf = C.proj(cam, look, fov, fist)
          if sf is None: continue
          sh_s = C.proj(cam, look, fov, sh); hd = C.proj(cam, look, fov, w["Head"][:3, 3])
          head_out = hd is None or not C.onscreen(hd, -0.15)
          err = abs(sf[0] - (-0.1)) + abs(sf[1] - (-0.04))
          entry = None
          for f in range(41, 48):
              q = C.proj(cam, look, fov, hand(W[f], "Right Arm"))
              if q is not None and C.onscreen(q, 0.0): entry = f; break
          if head_out and sh_s is not None and sh_s[0] > 0.6 and not C.occluded(w, cam, fist, ["Head", "Torso"]):
              res.append((round(err, 3), entry, round(dx, 1), round(dy, 1), round(dz, 1), fov, lx, np.round(cam, 2).tolist()))
res.sort(); print(len(res)); [print(r) for r in res[:10]]
