"""Writes the approved practice moves for the game: Config/AnimClipsBoxer.luau, AnimClipsBoxerPunches.luau for his
basic punches and KitMoves/<kit>.luau for the other kits (a module past 200,000 characters doesn't fit in Studio).

python gold/anim/to_game.py <folder for the bakes>

Each move is baked by its own script here, at the game's own timing. `hold` is the pose it waits in (a dash, a fall, a run)
until the game says the punch goes."""

import math
import subprocess
import sys

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

MOVES = {  # the clip's name in the game: its script, the hit frame and the frame it waits on
    "BoxDash": dict(script="dash_punch_flow.py", strike=20, hold=15),
    "BoxUppercut": dict(script="uppercut.py", strike=11),
    "BoxSlam": dict(script="slam.py", strike=37, hold=32),
    "BoxGut": dict(script="gut.py", strike=43, hold=39),
    "BoxHook": dict(script="counter.py", strike=18, hold=12),  # the counter's name in the game
    # the basic punches, one string (their feet are Core/Legs': these legs only show where it hands over)
    "JabLeft": dict(script="m1.py", strike=10),
    "JabRight": dict(script="m1.py", strike=10),
    "BoxHookLeft": dict(script="m1.py", strike=10),
    "StraightRight": dict(script="m1.py", strike=14),
    "BoxCharged": dict(script="charged.py", strike=21, hold=12),
    # the other kits', a file each (KitMoves): `limb` is what lands
    "BrzHit1": dict(script="bruiser.py", strike=12, limb="Left Arm"),
    "BrzHit2": dict(script="bruiser.py", strike=12, limb="Right Arm"),
    "BrzHit3": dict(script="bruiser.py", strike=12, limb="Left Arm"),
    "BrzHit4": dict(script="bruiser.py", strike=17, limb="Right Arm"),
    "TrkHit1": dict(script="trickster.py", strike=9, limb="Left Arm"),
    "TrkHit2": dict(script="trickster.py", strike=9, limb="Right Arm"),
    "TrkHit3": dict(script="trickster.py", strike=9, limb="Left Arm"),
    "TrkHit4": dict(script="trickster.py", strike=14, limb="Right Leg"),
    "InfHit1": dict(script="inferno.py", strike=10, limb="Left Arm"),
    "InfHit2": dict(script="inferno.py", strike=10, limb="Right Arm"),
    "InfHit3": dict(script="inferno.py", strike=10, limb="Left Arm"),
    "InfHit4": dict(script="inferno.py", strike=14, limb="Right Leg"),
    "FrsHit1": dict(script="frost.py", strike=11, limb="Left Arm"),
    "FrsHit2": dict(script="frost.py", strike=11, limb="Right Arm"),
    "FrsHit3": dict(script="frost.py", strike=11, limb="Left Leg"),
    "FrsHit4": dict(script="frost.py", strike=15, limb="Right Arm"),
    "TmpHit1": dict(script="tempest.py", strike=9, limb="Left Leg"),
    "TmpHit2": dict(script="tempest.py", strike=9, limb="Right Leg"),
    "TmpHit3": dict(script="tempest.py", strike=9, limb="Left Arm"),
    "TmpHit4": dict(script="tempest.py", strike=14, limb="Right Leg"),
    "BstHit1": dict(script="beast.py", strike=10, limb="Left Arm"),
    "BstHit2": dict(script="beast.py", strike=10, limb="Right Arm"),
    "BstHit3": dict(script="beast.py", strike=10, limb="Left Leg"),
    "BstHit4": dict(script="beast.py", strike=14, limb="Right Arm"),
    "DrgHit1": dict(script="dragon.py", strike=11, limb="Left Leg"),
    "DrgHit2": dict(script="dragon.py", strike=11, limb="Right Arm"),
    "DrgHit3": dict(script="dragon.py", strike=11, limb="Left Arm"),
    "DrgHit4": dict(script="dragon.py", strike=16, limb="Right Leg"),
}
JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def values(m):
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


HEAD = [
    "--!strict",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: gold/anim/to_game.py",
    "-- The remade moves. A clip here replaces the hand-keyed one of the same name (AnimController).",
    "-- `hold` is the pose a move waits in (AnimController:HoldSwing).",
    "return {",
]
files = {}
for name, move in MOVES.items():
    punch = move["script"] in ("m1.py", "charged.py")
    file = f"KitMoves/{move['script'][:-3].capitalize()}" if "limb" in move else "AnimClipsBoxerPunches" if punch else "AnimClipsBoxer"
    lines = files.setdefault(file, [*HEAD])
    bake = f"{sys.argv[1]}/{name}.json"
    subprocess.run([sys.executable, f"gold/anim/{move['script']}", bake], check=True)
    clips = R.load(bake)[0]
    clip = next((c for c in clips if c.name == name), clips[0])
    end = round(clip.length * 60)
    lines += [f"\t{name} = {{", "\t\tloop = false,", '\t\tpriority = "Action2",', f"\t\tseconds = {end} / 60,", f"\t\tstrike = {move['strike']} / 60,"]
    if "hold" in move:
        lines.append(f"\t\thold = {move['hold']} / 60,")
    if "limb" in move:
        lines.append(f'\t\tlimb = "{move["limb"]}",')
        if "Leg" in move["limb"]:
            lines.append("\t\twhole = true, -- a kick: thrown on the run it keeps its legs")
            lines.append("\t\tsteps = true, -- and standing, the other leg steps in (AnimController)")
    lines.append("\t\tframes = {")
    for f in range(end + 1):
        poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(clip.transform(j, f / 60)))} }}' for j in JOINTS)
        lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
    lines += ["\t\t},", "\t},"]
for file, lines in files.items():
    with open(f"src/shared/Config/{file}.luau", "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join([*lines, "}", ""]))
subprocess.run(["stylua", *[f"src/shared/Config/{file}.luau" for file in files]], check=True)
