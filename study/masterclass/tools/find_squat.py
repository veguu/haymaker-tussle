"""Search the owner's inventory clips (study/toolbox_anims, 325) and out/clips.json for a crouch that SQUATS: the torso sinks a long way
while the chest stays upright and both feet stay where they are. Written for Thunder Fall attempt 3, after the fresh reviewer read the
"Downslam_Downslam" crouch as a forward hunch (chest folded 40 to 50 degrees, head barely lower).
  python tools/find_squat.py   (Blender's python, from study/masterclass)
Prints the best stretches: clip, frames, how far the torso sinks, the most the chest leans, how far each foot slides."""
import gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolbox_anims")
tool = json.load(gzip.open(os.path.join(T, "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
clips = [(str(x.get("name")), x) for x in tool] + [(x["id"], x) for x in json.load(open("out/clips.json", encoding="utf-8"))]

def lean(m):  # degrees the torso's up axis is off vertical (rig: torso local up is +Y after the P6 turn; measure world up of the part)
    up = m[:3, 1]
    return float(np.degrees(np.arccos(np.clip(abs(up[1]), -1, 1))))

res = []
for name, x in clips:
    try:
        c = R.Clip(x)
    except Exception:
        continue
    n = int(c.length * 60) if hasattr(c, "length") else 0
    if n < 12:
        continue
    poses = []
    for f in range(0, n + 1, 2):
        try:
            poses.append(c.pose(f / 60))
        except Exception:
            break
    if len(poses) < 6:
        continue
    ty = np.array([p["Torso"][1, 3] for p in poses])
    top = ty[0]
    for i in range(1, len(poses)):
        drop = top - ty[i]
        if drop < .7:
            continue
        seg = poses[: i + 1]
        mx = max(lean(p["Torso"]) for p in seg)
        slide = max(np.linalg.norm((p[leg] @ [0, -1, 0, 1])[[0, 2]] - (seg[0][leg] @ [0, -1, 0, 1])[[0, 2]]) for p in seg for leg in ("Right Leg", "Left Leg"))
        res.append((mx, -drop, name, 0, i * 2, round(float(drop), 2), round(mx, 1), round(float(slide), 2)))
        break
res.sort(key=lambda r: (r[6] > 25, r[1]))
print("clip | frames | sink | most lean | most foot slide")
for r in [r for r in res if r[7] < .6][:20]:
    print(f"{r[2][:48]:48s} | {r[3]}-{r[4]} | {r[5]} | {r[6]} | {r[7]}")
