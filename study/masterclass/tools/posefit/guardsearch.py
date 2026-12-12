"""Search every clip we hold (toolbox 254, downloads 168) for held fist-guard poses: both arms reaching forward
in front of the chest, in the torso's own frame, nearly still for a moment. Ranks clip+time and writes the top list.
  python guardsearch.py <out.json>"""
import gzip
import json
import sys

import numpy as np

sys.path.insert(0, "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/gold/tools")
import r6_clips as R  # noqa: E402

ROOT = "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/"
SOURCES = [("toolbox", ROOT + "study/toolbox_anims/anims.json.gz"), ("downloads", ROOT + "study/masterclass/out/clips.json")]


def descriptor(w):
    t = w["Torso"]
    rt = t[:3, :3]
    out = {}
    for p in ("Right Arm", "Left Arm", "Right Leg", "Left Leg"):
        d = rt.T @ (-w[p][:3, 1])  # where the limb points, torso frame (x right, y up, z back)
        hand = rt.T @ (w[p][:3, 3] - w[p][:3, 1] * 1.0 - t[:3, 3])  # hand/foot end, torso frame
        out[p] = (d, hand)
    up = rt[:, 1]
    return out, up


rows = []
for src, path in SOURCES:
    op = gzip.open if path.endswith(".gz") else open
    for data in json.load(op(path, "rt", encoding="utf-8")):
        try:
            clip = R.Clip(data)
        except Exception:
            continue
        if not clip.r6 or clip.length <= 0:
            continue
        prev = None
        for t in np.arange(0, clip.length + 1e-6, 1 / 15):
            w = {k: np.array(m) for k, m in clip.pose(float(t)).items()}
            d, up = descriptor(w)
            ra, la = d["Right Arm"], d["Left Arm"]
            # guard: both hands in front of the chest (z < -0.6 in torso frame), between belly and eyes,
            # within the body's width, torso fairly upright
            score = 0.0
            for (vec, hand), side in ((ra, 1), (la, -1)):
                score += max(0, -hand[2] - 0.5) * 2  # forward
                score -= abs(hand[1] - 0.9) * 1.0  # height near the chin/chest
                score -= max(0, abs(hand[0]) - 1.6) * 2  # not out wide
            score -= max(0, 0.85 - up[1]) * 4
            legs = d["Right Leg"][0], d["Left Leg"][0]
            stance = abs(legs[0][0] - legs[1][0]) + abs(legs[0][2] - legs[1][2])
            score += min(stance, 0.6) * 0.5  # a stance, not legs together
            vec = np.concatenate([d[p][1] for p in d])
            still = 0.0 if prev is None else float(np.linalg.norm(vec - prev))
            prev = vec
            rows.append((score - still * 3, src, clip.id, clip.name, round(float(t), 3), bool(clip.loop)))
rows.sort(key=lambda r: -r[0])
best, seen = [], set()
for r in rows:
    if (r[1], r[2]) in seen:
        continue
    seen.add((r[1], r[2]))
    best.append(r)
    if len(best) >= 40:
        break
json.dump(best, open(sys.argv[1], "w"), indent=1)
for r in best[:40]:
    print(round(r[0], 2), r[1], r[2], r[3][:30], r[4], "loop" if r[5] else "")
