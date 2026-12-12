# the empty-chest insert 41-46 (the reference's target chest with no hand, 2:13.88-2:13.97): the target's chest framed, the
# camera clear of every part of him on 41-47, his hand entering the frame only at 46-47, as little of him in frame as possible
import numpy as np, measure as M, cams as C, statue as S
from lib import *
W, K, PR, C0 = M.frames()
TC = C.target_chest(41); res = []
def clear(cam, f): 
    return min(np.linalg.norm(np.maximum(np.abs((np.linalg.inv(W[f][p]) @ np.append(cam, 1))[:3]) - np.array(HALF[p]), 0)) for p in HALF)
for cx in np.arange(-2.0, 2.01, 0.5):
  for cy in (-0.5, 0.0, 0.5, 1.0):
    for cz in np.arange(-2.0, 1.01, 0.5):
      cam = np.array([cx, cy, cz]); look = TC + np.array([0, 0, 0.5]); fov = 45
      if np.linalg.norm(cam - TC) < 1.2 or min(clear(cam, f) for f in range(41, 48)) < 0.3: continue
      if np.linalg.norm(cam - TC) > 3.2: continue
      vis = [C.onscreen(C.proj(cam, look, fov, hand(W[f], "Right Arm")), 0) for f in range(41, 48)]
      first = next((f for f, v in zip(range(41, 48), vis) if v), None)
      him = np.mean([(S.label(W[f], dict(cam=cam, look=look, fov=fov)) > 0).mean() for f in (41, 44)])
      if first in (46, 47): res.append((round(float(him), 2), first, cam.tolist(), round(float(np.linalg.norm(cam - TC)), 2)))
res.sort(); [print(r) for r in res[:6]]
