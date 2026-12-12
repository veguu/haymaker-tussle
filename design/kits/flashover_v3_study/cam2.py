# shot 2 camera search: the cocked fist (37-42), the hand on the chest (47-101) and his face all inside the frame,
# the fist never hidden by his head or torso, the shot as close as possible (biggest fist-to-chest distance on screen)
import numpy as np, measure as M, cams as C
from lib import *
W, K, PR, C0 = M.frames()
tc = lambda f: C.target_chest(f)
best = []
for cx in np.arange(1.0, 4.01, 0.5):
  for cy in np.arange(0.5, 3.01, 0.5):
    for cz in np.arange(-1.0, 4.01, 0.5):
      for fov in (50, 60):
        cam = np.array([cx, cy, cz]); look = np.array([0.3, 0.3, -1.2]); ok = True; sz = 9
        for f in (37, 39, 41, 43, 47, 60, 80, 101):
            fist = hand(W[f], "Right Arm"); sf = C.proj(cam, look, fov, fist); sc = C.proj(cam, look, fov, tc(f)); sh = C.proj(cam, look, fov, W[f]["Head"][:3, 3])
            if not (C.onscreen(sf, .08) and C.onscreen(sc, .08) and C.onscreen(sh, .05)): ok = False; break
            if C.occluded(W[f], cam, fist, ["Head", "Torso"]): ok = False; break
            if f == 41: sz = np.hypot(sf[0] - sc[0], sf[1] - sc[1])
        if ok: best.append((round(float(sz), 2), cx, cy, cz, fov))
best.sort(reverse=True); print(len(best), best[:12])
