"""Moonburst fourth version: the leap's reference, measured. The owner's favourite redcube download jumps (frames 9 to 80);
this prints the torso's path, speed and the fist's place frame by frame, so the crash-in is keyed from real timing, not a guess.
  python tools/moon_leap_study.py   (Blender's python, from study/masterclass)"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import moon_src as S  # noqa: E402

bank = json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8"))
ids = [x["id"] for x in bank if x["id"].startswith("redcube")]
print("redcube clips:", ids)
S.CLIPS["red"] = S.R.Clip(next(x for x in bank if x["id"].startswith("redcube.rbxl|dafadsf|Chewy_Good")))
print("length", S.length("red"), "frames")
prev = None
for f in range(0, 100, 2):
    w = S.world("red", f)
    t = w["Torso"][:3, 3]
    fist = (w["Right Arm"] @ [0, -1, 0, 1])[:3]
    low = min(S.sole(w, l)[1] for l in ("Right Leg", "Left Leg"))
    sp = 0 if prev is None else np.linalg.norm(t - prev) * 30
    prev = t
    print("%3d torso %6.2f %6.2f %6.2f  speed %5.1f  low sole %5.2f  facing %5.0f  pitch %5.0f" % (
        f, *t, sp, low, S.facing(w), np.degrees(np.arcsin(-w["Torso"][1, 2]))))
