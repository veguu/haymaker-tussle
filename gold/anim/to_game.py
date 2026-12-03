"""Writes the approved dash punch for the game: Config/AnimClipsDashPunch.luau.

python gold/anim/to_game.py <dash.json> [<retimed.json>]      (dash.json comes from dash_punch.py)

The game dashes for about 0.22 s and the hit lands 0.04 s after it arrives, so the clip is retimed, not reposed: the lean
plays during the dash, waits at HOLD, and the punch goes when the dash arrives."""

import json
import math
import sys

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402
from pose_lab import curve  # noqa: E402

# game frame, frame of the approved clip
TIMES = [(0, 0), (7, 9), (13, 18), (16, 24), (27, 38), (57, 78)]
HOLD, STRIKE, END = 13, 16, 57
JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]

clip = R.load(sys.argv[1])[0][0]
game, source = zip(*TIMES)
fast = [False, False, False, True, False, False]


def at(frame):
    return curve(game, source, frame, fast) if 0 < frame < END else source[0 if frame <= 0 else -1]


# the curve eases in and out at its ends; the clip already does that itself, so the first and last stretch run straight
def when(frame):
    if frame <= 7:
        return frame * 9 / 7
    if frame >= 27:
        return 38 + (frame - 27) * 40 / 30
    return at(frame)


def values(m):
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


lines = [
    "--!strict",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: gold/anim/to_game.py",
    "-- The Boxer's dash punch. `hold` is the lean it waits in while the dash flies (AnimController:HoldSwing).",
    "return {",
    "\tBoxDash = {",
    "\t\tloop = false,",
    '\t\tpriority = "Action2",',
    f"\t\tseconds = {END} / 60,",
    f"\t\tstrike = {STRIKE} / 60,",
    f"\t\thold = {HOLD} / 60,",
    "\t\tframes = {",
]
keys = []
for f in range(END + 1):
    poses = {j: clip.transform(j, when(f) / 60) for j in JOINTS}
    inner = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(m))} }}' for j, m in poses.items())
    lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {inner} }} }},")
    keys.append({"t": f / 60, "poses": {j: {"cf": [*m[:3, 3].tolist(), *m[:3, :3].ravel().tolist()], "style": "Linear", "dir": "Out"} for j, m in poses.items()}})
lines += ["\t\t},", "\t},", "}", ""]
open("src/shared/Config/AnimClipsDashPunch.luau", "w", encoding="utf-8", newline="\n").write("\n".join(lines))
if len(sys.argv) > 2:
    json.dump([{"id": "game", "name": "game", "loop": False, "keys": keys}], open(sys.argv[2], "w"))
