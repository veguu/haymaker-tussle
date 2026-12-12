"""The pros' own numbers for the limits this study uses: leg-in-torso, leg-leg, arm low half in torso, leg top outside the torso
(the same measures as lib.overlaps / lib.loose), per clip 95th percentile, then the spread over clips (bodystats' clip filter)."""
import sys, os, json, warnings; warnings.filterwarnings("ignore")
import numpy as np
from lib import *
sys.path.insert(0, os.path.join(ROOT, "study/masterclass/tools")); import flowprint as F
D = json.load(open(os.path.join(ROOT, "study/masterclass/out/clips.json"))); rows = []
for d in D:
    if not .5 < d["keys"][-1]["t"] < 6 or len({p for k in d["keys"] for p in k["poses"]} & {"Right Leg", "Left Leg", "Right Arm", "Left Arm", "Torso"}) < 5: continue
    try:
        c = F.R.Clip(d); n = int(c.length * 60); Ps = [c.pose(i / 60) for i in range(0, n + 1, 2)]
    except Exception: continue
    v = {k: [] for k in ("legtorso", "legleg", "armlow", "loose", "headarm", "armarm")}
    for w in Ps:
        o = overlaps(w)
        v["legtorso"].append(max(o["Right Leg|Torso(below hip)"], o["Left Leg|Torso(below hip)"])); v["legleg"].append(o["Right Leg|Left Leg"])
        v["armlow"].append(max(o["Right Arm|Torso(low half)"], o["Left Arm|Torso(low half)"])); v["loose"].append(max(loose(w, "Right Leg"), loose(w, "Left Leg")))
        v["headarm"].append(max(o["Head|Right Arm"], o["Head|Left Arm"])); v["armarm"].append(o["Right Arm|Left Arm"])
    rows.append({k: np.percentile(x, 95) for k, x in v.items()})
print(len(rows), "pro clips; each clip's 95th-percentile frame, then the spread over clips (10/25/50/75/90 %)")
for k in rows[0]:
    a = np.array([r[k] for r in rows]); print("  %-9s" % k, " ".join("%+.3f" % x for x in np.percentile(a, [10, 25, 50, 75, 90])), "| share of clips over 0: %.0f%%" % (100 * (a > 0).mean()))
