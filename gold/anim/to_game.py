"""Writes the approved practice moves for the game: Config/AnimClipsBoxer.luau.

python gold/anim/to_game.py <folder for the bakes>

Each move is baked by its own script here. A move with `times` is retimed, not reposed: the dash punch was posed at its own
pace, but the game dashes for about 0.22 s and the hit lands 0.04 s after it arrives, so its lean plays during the dash,
waits at `hold`, and the punch goes when the dash arrives."""

import math
import subprocess
import sys

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402
from pose_lab import curve  # noqa: E402

MOVES = {  # the clip's name in the game: its script, the hit frame, and (game frame, frame of the approved clip)
    "BoxDash": dict(script="dash_punch.py", strike=16, hold=13, times=[(0, 0), (7, 9), (13, 18), (16, 24), (27, 38), (57, 78)]),
    "BoxUppercut": dict(script="uppercut.py", strike=11),
    "BoxSlam": dict(script="slam.py", strike=37, hold=32),
    "BoxGut": dict(script="gut.py", strike=43, hold=39),
    "BoxHook": dict(script="counter.py", strike=18, hold=12),  # the counter's name in the game
}
JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def when(times, frame):
    """The approved clip's frame to show at a game frame. The first and last stretch run straight, the middle is smooth."""
    if not times:
        return frame
    game, source = zip(*times)
    if frame <= game[1] or frame >= game[-2]:
        i = 0 if frame <= game[1] else len(times) - 2
        return source[i] + (frame - game[i]) * (source[i + 1] - source[i]) / (game[i + 1] - game[i])
    return curve(game, source, frame, [False, False, False, True, False, False])


def values(m):
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


lines = [
    "--!strict",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: gold/anim/to_game.py",
    "-- The Boxer's remade moves. A clip here replaces the hand-keyed one of the same name (AnimController).",
    "-- `hold` is the pose a move waits in (AnimController:HoldSwing).",
    "return {",
]
for name, move in MOVES.items():
    bake = f"{sys.argv[1]}/{name}.json"
    subprocess.run([sys.executable, f"gold/anim/{move['script']}", bake], check=True)
    clip = R.load(bake)[0][0]
    times = move.get("times")
    end = times[-1][0] if times else round(clip.length * 60)
    lines += [f"\t{name} = {{", "\t\tloop = false,", '\t\tpriority = "Action2",', f"\t\tseconds = {end} / 60,", f"\t\tstrike = {move['strike']} / 60,"]
    if "hold" in move:
        lines.append(f"\t\thold = {move['hold']} / 60,")
    lines.append("\t\tframes = {")
    for f in range(end + 1):
        poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(clip.transform(j, when(times, f) / 60)))} }}' for j in JOINTS)
        lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
    lines += ["\t\t},", "\t},"]
lines += ["}", ""]
open("src/shared/Config/AnimClipsBoxer.luau", "w", encoding="utf-8", newline="\n").write("\n".join(lines))
