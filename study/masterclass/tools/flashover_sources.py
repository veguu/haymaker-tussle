"""Flashover re-stage: read the two source clips before keying (measures only, makes nothing).
  python tools/flashover_sources.py     (from study/masterclass, Blender's python)
Prints, per frame, where the torso is, how far it has turned, and where the right fist is relative to the torso, for the
owner's DashM1 (the attacker) and HeavyHitAnim (the target)."""
import gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolbox_anims")
tool = json.load(gzip.open(os.path.join(T, "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
clips = json.load(open("out/clips.json", encoding="utf-8"))


def show(title, raw):
    clip = R.Clip(raw)
    keys = [round(k["t"] * 60) for k in raw["keys"]]
    print("==", title, "keys at frames", keys)
    last = keys[-1]
    for f in range(0, last + 1, 2 if last < 50 else 3):
        w = clip.pose(f / 60)
        t = w["Torso"]
        yaw = np.degrees(np.arctan2(t[0, 2], t[2, 2]))
        lean = np.degrees(np.arccos(np.clip(t[1, 1], -1, 1)))
        fist = (w["Right Arm"] @ [0, -1, 0, 1])[:3] - t[:3, 3]
        lf = (w["Left Leg"] @ [0, -1, 0, 1])[:3]
        rf = (w["Right Leg"] @ [0, -1, 0, 1])[:3]
        head = np.degrees(np.arccos(np.clip((np.linalg.inv(t) @ w["Head"])[1, 1], -1, 1)))
        print("f%3d torso xyz %5.2f %5.2f %5.2f yaw %6.1f lean %5.1f | fist from torso %5.2f %5.2f %5.2f | feet y %5.2f %5.2f z %5.2f %5.2f | head %4.1f"
              % (f, t[0, 3], t[1, 3], t[2, 3], yaw, lean, fist[0], fist[1], fist[2], lf[1], rf[1], lf[2], rf[2], head))


show("DashM1", next(x for x in tool if str(x.get("name")) == "DashM1"))
show("Dash", next(x for x in tool if str(x.get("name")) == "Dash"))
show("HeavyHitAnim", next(x for x in clips if x["name"] == "HeavyHitAnim"))
