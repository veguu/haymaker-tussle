"""Scan both banks for an empty-handed X cut: hands gathered at the middle in front, then flung apart within 0.3 s.

Run from the repo root with Blender's bundled python. Skips clips that key a weapon part (anything beyond the six
R6 parts). Prints the crossing time, the open time, hip height and lean at the open, and the lowest foot height.
"""

import gzip
import json
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips  # noqa: E402

R6 = {"Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg", "HumanoidRootPart", "Cam"}
TIP = np.array([0, -1, 0, 1.0])
data = json.load(gzip.open("study/toolbox_anims/anims.json.gz")) + json.load(
    open("study/masterclass/out/clips.json", encoding="utf-8")
)
hits = []
for raw in data:
    raw = dict(raw, id=str(raw["id"]))
    parts = set()
    for key in raw["keys"]:
        parts |= set(key["poses"])
    if parts - R6 or not {"Left Arm", "Right Arm"} <= parts:
        continue
    clip = r6_clips.Clip(raw)
    if clip.length <= 0 or clip.length > 4:
        continue
    times = np.arange(0, clip.length + 1e-6, 1 / 30)
    rows = []
    for t in times:
        p = clip.pose(t)
        inv = np.linalg.inv(p["Torso"])
        r = (inv @ (p["Right Arm"] @ TIP))[:3]
        l = (inv @ (p["Left Arm"] @ TIP))[:3]
        rows.append((t, r[0] - l[0], -r[2], -l[2], p["Torso"][1, 3], p["Torso"][1, 1]))
    for i, (t, gap, rf, lf, _, _) in enumerate(rows):
        if gap < 1.6 and rf > 0.3 and lf > 0.3:  # gathered to the middle (R6 arms barely cross), both in front
            for t2, gap2, _, _, hip, up in rows[i + 1 : i + 10]:
                if gap2 > 3.5:
                    feet = min(
                        (clip.pose(t2)[leg] @ TIP)[1] + 3 for leg in ("Right Leg", "Left Leg")
                    )
                    lean = float(np.degrees(np.arccos(np.clip(up, -1, 1))))
                    hits.append((clip.name, clip.id, round(t, 2), round(t2, 2), round(hip, 2), round(lean), round(feet, 2)))
                    break
            else:
                continue
            break
for h in hits:
    print(h)
print(len(hits), "clips with a cross-then-open")
