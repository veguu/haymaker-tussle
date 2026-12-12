import numpy as np, measure as M, cams as C, statue as S
from lib import *
W, K, PR, C0 = M.frames()
s = dict(cam=np.array([1.18, 0.16, 0.53]), look=np.array([0.4, 0.3, -2.48]), fov=45)
for f in (41, 44, 45, 46, 47, 60, 101, 104, 119):
    q = C.proj(s["cam"], s["look"], s["fov"], hand(W[f], "Right Arm")); t = C.proj(s["cam"], s["look"], s["fov"], C.target_chest(min(f, 119)))
    img = S.label(W[f], s); arm = (img == 3).mean(); head = (img == 2).mean(); body = (img > 0).mean()
    print(f, "hand", None if q is None else "%.0f%% across %.0f%% down" % ((q[0] + 1) * 50, (1 - q[1]) * 50), "| target chest %.0f%% across" % ((t[0] + 1) * 50), "| frame share: his right arm %.2f, head %.2f, all of him %.2f" % (arm, head, body))
imgs = {f: S.label(W[f], s) for f in range(46, 102)}
ch = np.array([(imgs[f] != imgs[f - 1]).sum() for f in range(47, 102)]); print("changed px a frame 47-101: min %d median %d; frames 0-2: %d" % (ch.min(), np.median(ch), (ch <= 2).sum()))
