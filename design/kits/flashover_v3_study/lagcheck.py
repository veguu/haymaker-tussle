import os, sys, json, numpy as np
from lib import *
sys.path[:0] = [os.path.join(ROOT, p) for p in ("gold/tools", "study/masterclass/tools")]
here = os.getcwd(); os.chdir(ROOT)
import r6_clips as RC, flowprint as F
os.chdir(here)
c = RC.Clip(json.load(open("v3_vis.json"))[0]); f = F.fingerprint(c); print("lags", dict(f["lag"]))
sp = {p: F.smooth(v) for p, v in F.speeds(c).items()}
for p, v in sp.items(): print("%-10s" % p, " ".join("%5.1f" % x for x in v[3:17]))
