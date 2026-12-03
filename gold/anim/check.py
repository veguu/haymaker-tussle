"""Measures a clip's motion: feet sliding on the floor, the fist's speed at the hit, dead spots, jumps.
python gold/anim/check.py <clips.json> <id> <hit frame> <travel, e.g. 34=0,40=1.6>"""

import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

path, clip_id, hit, travel = sys.argv[1:5]
hit = float(hit)
clip = next(c for c in R.load(path)[0] if c.id == clip_id)
steps = [tuple(map(float, s.split("="))) for s in travel.split(",")]
frames = np.arange(int(round(clip.length * 60)) + 1)
poses = [clip.pose(f / 60) for f in frames]
gone = np.array([np.interp(f, *zip(*steps)) for f in frames])
tips = {p: np.array([(q[p] @ np.array([0, -1, 0, 1.0]))[:3] for q in poses]) for p in R.TIP}
for p in tips:
    tips[p][:, 2] -= gone
for leg in ("Right Leg", "Left Leg"):
    foot = tips[leg]
    down = foot[:, 1] < -2.93
    slide = np.linalg.norm(np.diff(foot[:, [0, 2]], axis=0), axis=1) * (down[1:] & down[:-1])
    worst = int(np.argmax(slide))
    print(f"{leg}: slides {slide.sum():.2f} studs in all, worst {slide[worst]:.2f} at frame {worst}")
speed = np.linalg.norm(np.diff(tips["Right Arm"], axis=0), axis=1) * 60
print("fist speed peaks at frame", int(np.argmax(speed)) + 1, f"({speed.max():.0f} studs/s), the hit is frame", hit)
print("fist speed each frame round the hit:", np.round(speed[int(hit) - 8 : int(hit) + 6]).astype(int))
move = sum(np.linalg.norm(np.diff(np.array([q[p][:3, 3] for q in poses]), axis=0), axis=1) for p in R.SIZES) * 60
print("still frames (whole body under 1 stud/s):", [int(f) for f in np.where(move < 1)[0]])
yaw = np.degrees(np.unwrap([np.arctan2(q["Torso"][0, 2], q["Torso"][2, 2]) for q in poses]))
print("torso turns", round(float(yaw[int(hit)] - yaw[int(hit) - 6])), "degrees in the 6 frames before the hit")
ends = max(np.abs(poses[0][p] - poses[-1][p]).max() for p in R.SIZES)
print("first and last pose differ by", round(float(ends), 3))
