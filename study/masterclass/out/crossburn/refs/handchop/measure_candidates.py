"""Measure the candidate clips beat by beat: hip height, lowest foot, torso lean, where each hand is, crossed or open.

Run from the repo root with Blender's bundled python. Space is Roblox's (X right, Y up, faces -Z); the floor is
y = -3 under a standing torso centre at y = 0. Hands are given in the torso's own frame (side, up, forward), studs.
"""

import os
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
clips, _ = r6_clips.load(os.path.join(HERE, "handchop_anims.json"))
by_id = {c.id: c for c in clips}
IDS = sys.argv[1:] or [
    "109085600225982",
    "115849418704295",
    "130671630539128",
    "101992964912205",
    "130794229511507",
    "105352930924565",
    "133027959830755",
    "9885725006",
    "Combat_System_Test_Place (1).rbxl|Sprint|SwordAnimation|9096",
]
TIP = np.array([0, -1, 0, 1.0])


def row(clip, t):
    p = clip.pose(t)
    torso = p["Torso"]
    inv = np.linalg.inv(torso)
    lean = np.degrees(np.arccos(np.clip(torso[1, 1], -1, 1)))
    feet = min((p[leg] @ TIP)[1] for leg in ("Right Leg", "Left Leg")) + 3
    hands = {}
    for arm in ("Right Arm", "Left Arm"):
        local = (inv @ (p[arm] @ TIP))[:3]
        hands[arm] = (local[0], local[1], -local[2])  # side, up, forward
    r, l = hands["Right Arm"], hands["Left Arm"]
    state = "CROSS" if r[0] < l[0] else ("wide" if r[0] - l[0] > 3.5 else "")
    return (
        f"{t:5.2f} hip {torso[1, 3]:+5.2f} foot {feet:+5.2f} lean {lean:4.0f}"
        f" | R side {r[0]:+5.1f} up {r[1]:+5.1f} fwd {r[2]:+5.1f}"
        f" | L side {l[0]:+5.1f} up {l[1]:+5.1f} fwd {l[2]:+5.1f} {state}"
    )


for clip_id in IDS:
    clip = by_id[clip_id]
    print(f"\n== {clip.name} {clip.id} ({clip.length:.2f} s)")
    times = sorted({round(k["t"], 3) for k in clip.keys})
    if len(times) > 14:
        times = list(np.linspace(0, clip.length, 14))
    for t in times:
        print(row(clip, t))
