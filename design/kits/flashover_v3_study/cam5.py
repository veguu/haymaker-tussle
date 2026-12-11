import numpy as np, measure as M, cams as C, statue as S
from lib import *
W, K, PR, C0 = M.frames()
sh = P(W[60]["Right Arm"], (0, 0.5, 0)); res = []
for dx in (0.2, 0.5, 0.8, 1.1):
  for dy in (0.0, 0.3, 0.6):
    for dz in (1.2, 1.8, 2.4, 3.0):
      for fov in (35, 45):
        for lx in (0.0, 0.4, 0.8):
          cam = sh + np.array([dx, dy, dz]); look = C0 + np.array([lx, 0, 0]); s = dict(cam=cam, look=look, fov=fov)
          q = C.proj(cam, look, fov, hand(W[60], "Right Arm"))
          if q is None: continue
          img = S.label(W[60], s); arm = (img == 3).mean(); head = (img == 2).mean()
          i41 = S.label(W[41], s); early = any(C.onscreen(C.proj(cam, look, fov, hand(W[f], "Right Arm")), 0) for f in (41, 43, 45))
          sc = abs((q[0] + 1) * 50 - 45) / 10 + abs((1 - q[1]) * 50 - 52) / 10 + abs(arm - 0.40) * 10 + head * 20 + (i41 > 0).mean() * 3 + early * 5
          res.append((round(sc, 2), np.round(cam, 2).tolist(), np.round(look, 2).tolist(), fov, "hand %.0f%%/%.0f%%" % ((q[0] + 1) * 50, (1 - q[1]) * 50), "arm %.2f head %.2f him-at-41 %.2f fist-before-46 %s" % (arm, head, (i41 > 0).mean(), early)))
res.sort(key=lambda r: r[0]); [print(r) for r in res[:6]]
