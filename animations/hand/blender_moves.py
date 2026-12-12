"""Writes src/shared/Config/KitMoves/BlenderMoves.luau: the kits' clips keyed in Blender (owner 2026-12-06: Eclipse is
dropped, everything is made in Blender), from each one's bake (every evaluated frame, r6 clip format, written by its
own keying script).

  <Blender's python> animations/hand/blender_moves.py

A clip here must not also be made by gold/anim/to_game.py (tests/QClip.spec.luau checks no name is in two modules).
`strike` is where it sets off or lands, `free` where its arrival starts (running off from there takes the legs back,
and a run cut short jumps there: Core/QClip). All its frames are written: these clips are short."""

import json
import math
import os
import subprocess

ROOT = os.getcwd()
MOVES = {  # the clip's name in the game: its bake and its markers (frames at 60 a second)
    # the Inferno's Jet Dash (design/kits/ringout_mobility_anims_v1.md section 2): animations/hand/jet_dash_blender.py
    "InfT": dict(bake="animations/hand/out/jet_dash.json", strike=5, free=38),
    # the landing crouch after a hard landing (design/push-dash-restart/landing-crouch-plan.md):
    # animations/hand/hard_land_blender.py. No kit has it: `own` (Shared/ClipBuild takes it as it is).
    "HardLand": dict(bake="animations/hand/out/hard_land.json", id="HardLand", priority="Action", own=True),
    # the wall stick's slam and peel (design/push-dash-restart/wall-stick-plan-draft.md section 5) and the wall
    # push-off's kick, right and left (wall-push-off-plan-draft.md section 5): animations/hand/wall_clips_blender.py.
    # No kit has them: `own`. AnimController:WallStuck and :PushOff set their priority when they play them.
    "WallStuck": dict(bake="animations/hand/out/wall_stuck.json", id="WallStuck", priority="Action4", own=True),
    "WallPushOffR": dict(bake="animations/hand/out/wall_push_off_r.json", id="WallPushOffR", priority="Action", own=True),
    "WallPushOffL": dict(bake="animations/hand/out/wall_push_off_l.json", id="WallPushOffL", priority="Action", own=True),
}
JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def values(cf):
    """A clip 'cf' (x, y, z, then the rotation rows) as clip values: CFrame.Angles degrees, then studs."""
    x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = cf
    rx, ry, rz = math.atan2(-r12, r22), math.asin(max(-1, min(1, r02))), math.atan2(-r01, r00)
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(v, 3) + 0.0 for v in (x, y, z)]


lines = [
    "--!strict",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: animations/hand/blender_moves.py",
    "-- The kits' clips keyed in Blender. A clip here replaces the hand-keyed one of the same name (AnimController).",
    "-- `free` is where its arrival starts (Core/QClip).",
    "return {",
]
for name, move in MOVES.items():
    clip = json.load(open(os.path.join(ROOT, move["bake"])))
    clip = next(c for c in clip if c["id"] == move.get("id", "new"))
    keys = clip["keys"]
    end = round(keys[-1]["t"] * 60)
    priority = move.get("priority", "Action2")
    lines += [f"\t{name} = {{", "\t\tloop = false,", f'\t\tpriority = "{priority}",', f"\t\tseconds = {end} / 60,"]
    if "strike" in move:
        lines.append(f"\t\tstrike = {move['strike']} / 60,")
    if "free" in move:
        lines.append(f"\t\tfree = {move['free']} / 60, -- from here, running off takes the legs back")
    if move.get("own"):
        lines.append("\t\town = true, -- no kit has this clip: Shared/ClipBuild plays it as it is")
    else:
        lines.append("\t\twhole = true, -- thrown on the run it keeps its legs")
    if "carry" in clip:  # root motion taken out of the clip by its keying script: the game carries the root instead
        lines.append("\t\t-- studs the root is carried forward along its facing at each frame, 60 a second (Core/RootCarry)")
        lines.append(f"\t\tcarry = {{ {', '.join(f'{v:g}' for v in clip['carry'])} }},")
    lines.append("\t\tframes = {")
    for key in keys:
        f = round(key["t"] * 60)
        poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(key["poses"][j]["cf"]))} }}' for j in JOINTS)
        lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
    lines += ["\t\t},", "\t},"]
out = os.path.join(ROOT, "src", "shared", "Config", "KitMoves", "BlenderMoves.luau")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join([*lines, "}", ""]))
subprocess.run(["stylua", out], check=True)
print("wrote", out, list(MOVES))
