"""Reads a clip's pose back as pose_lab fields, to build a move on poses that are already right.

python gold/anim/read_pose.py <clips.json> <clip> <frame> [frame ...]"""

import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402


def fields(p):
    t = p["Torso"]
    end = lambda part, y: (p[part] @ [0, y, 0, 1])[:3]  # noqa: E731
    on = lambda v: (np.linalg.inv(t) @ [*v, 1])[:3]  # noqa: E731
    out = dict(yaw=np.degrees(np.arctan2(-t[2, 0], t[0, 0])), up=t[:3, 1], pos=t[:3, 3])
    out.update(R=end("Right Arm", -1), L=end("Left Arm", -1), RE=on(end("Right Arm", 1)), LE=on(end("Left Arm", 1)))
    out.update(RF=end("Right Leg", -1), LF=end("Left Leg", -1))
    return out


def show(f):
    return ", ".join(f"{k}={round(float(v))}" if k == "yaw" else f"{k}=({', '.join(f'{x:.2f}' for x in v)})" for k, v in f.items())


if __name__ == "__main__":
    clip = next(c for c in R.load(sys.argv[1])[0] if c.name == sys.argv[2])
    for frame in sys.argv[3:]:
        print(frame, show(fields(clip.pose(float(frame) / 60))))
