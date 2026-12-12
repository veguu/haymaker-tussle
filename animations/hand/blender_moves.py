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
    # the Inferno's Jet Dash (design/kits/plans_v2/jet_dash_plan.md, K6): keyed in animations/hand/q/inft/InfT.blend, baked
    # by animations/hand/q/inft/inft_bake.py. Its frames after `free` run on into the Sprint, so a run cut short fades
    # it out instead of jumping there (early = "stop", Core/QClip).
    "InfT": dict(bake="animations/hand/out/jet_dash.json", strike=5, free=38, early="stop"),
    # the Inferno's ultimate, Flashover, the attacker (design/kits/flashover_attacker_plan_v4_r6.md, R6 refs): animations/flashover/infult_v4_blender.py
    "InfUlt": dict(bake="animations/flashover/out/infult_v4_bake.json", strike=47),
    # its target (design/kits/flashover_target_plan_v1.md): animations/flashover/infulthit_blender.py
    "InfUltHit": dict(bake="animations/flashover/out/infulthit_bake.json", strike=47),
    # the Dragon's forward Wingbeat (design/kits/plans_v2/wingbeat_plan.md v6): keyed in animations/hand/q/drg/<Clip>.blend,
    # baked by animations/hand/q/drg/drg_bake.py. The flight clip has no `free`: Core/QClip.wing ends it (the landing,
    # the wall, the fall loop) by its markers, and the endings are their own clips swapped in by AnimController.
    "DrgT": dict(bake="animations/hand/out/DrgT.json", strike=6, land=27, loopStart=56, loopEnd=96, stop="DrgTWall", stopBefore=40),
    # pressed while moving fast: the same flight with an unplanted, tucking load (PlaySwing picks <clip>Run)
    "DrgTRun": dict(bake="animations/hand/out/DrgTRun.json", strike=6, land=27, loopStart=56, loopEnd=96, stop="DrgTWall", stopBefore=40),
    "DrgTWall": dict(bake="animations/hand/out/DrgTWall.json", strike=0, land=6, loopStart=24, loopEnd=64),
    "DrgTLand": dict(bake="animations/hand/out/DrgTLand.json", strike=0, landing=True, contact=4, branch=8, ownUntil=10, free=14, coast="DrgTLandCoast"),
    "DrgTLandFall": dict(bake="animations/hand/out/DrgTLandFall.json", strike=0, landing=True, contact=4, branch=8, ownUntil=10, free=14, coast="DrgTLandCoast"),
    "DrgTLandCoast": dict(bake="animations/hand/out/DrgTLandCoast.json", strike=0, landing=True, contact=4, free=14, ownUntil=40),
    "DrgTStop": dict(bake="animations/hand/out/DrgTStop.json", strike=0, landing=True, contact=4, free=12, ownUntil=27),
    # the Beast's Claw Drag (design/kits/plans_v2/claw_drag_plan.md, body B): keyed in animations/hand/q/bst/<Clip>.blend,
    # baked by animations/hand/q/bst/bst_bake.py. The run swaps to the carry when it meets a fighter (Core/QClip.claw),
    # the carry plays by the distance carried and ends in the throw or the stop, and a run ended before its own stop
    # at `arriveAt` swaps in BstTStop (Core/QClip.onRunEnd).
    "BstT": dict(bake="animations/hand/out/BstT.json", strike=6, free=38, arriveAt=40, limb="Left Arm", stop="BstTStop", drag="BstTDrag", close="BstTClose"),
    "BstTStop": dict(bake="animations/hand/out/BstTStop.json", strike=0, free=6),
    "BstTClose": dict(bake="animations/hand/out/BstTClose.json", strike=6, limb="Left Arm", drag="BstTDrag", dragAt=2),
    "BstTDrag": dict(bake="animations/hand/out/BstTDrag.json", strike=0, heave="BstTHeave", stop="BstTStop", waitStart=6, waitEnd=12, loopStart=44, loopEnd=60),
    "BstTHeave": dict(bake="animations/hand/out/BstTHeave.json", strike=0, resume="BstT", resumeAt=29, backAt=10),
    # the landing crouch after a hard landing (design/push-dash-restart/landing-crouch-plan.md):
    # animations/hand/hard_land_blender.py. No kit has it: `own` (Shared/ClipBuild takes it as it is).
    "HardLand": dict(bake="animations/hand/out/hard_land.json", id="HardLand", priority="Action", own=True),
    # the wall stick's slam and peel (design/push-dash-restart/wall-stick-plan-draft.md section 5) and the wall
    # push-off's kick, right and left (wall-push-off-plan-draft.md section 5): animations/hand/wall_clips_blender.py.
    # No kit has them: `own`. AnimController:WallStuck and :PushOff set their priority when they play them.
    "WallStuck": dict(bake="animations/hand/out/wall_stuck.json", id="WallStuck", priority="Action4", own=True),
    "WallPushOffR": dict(bake="animations/hand/out/wall_push_off_r.json", id="WallPushOffR", priority="Action", own=True),
    "WallPushOffL": dict(bake="animations/hand/out/wall_push_off_l.json", id="WallPushOffL", priority="Action", own=True),
    # the Trickster Roll (design/kits/plans_v2/roll_plan.md, animations/hand/q/trk/INTEGRATION.md): keyed in
    # animations/hand/q/trk/<Clip>.blend, baked by trk_bake.py. Forward or backward from the press (`back`); at frame 16
    # it splits by the speed along the travel (Core/QClip.branch); its stop and run-out play whatever ended the run
    # (early "keep"); after frame 17 a key pressed hands the stops back to the game (Core/QClip.lateKey).
    "TrkT": dict(bake="animations/hand/out/TrkT.json", strike=3, free=20, early="keep", back="TrkTBack", branch=16, branchTo="TrkTStop", branchWhen="slow"),
    "TrkTStop": dict(bake="animations/hand/out/TrkTStop.json", strike=3, free=20, early="keep", lateFrom=17),
    "TrkTBack": dict(bake="animations/hand/out/TrkTBack.json", strike=3, free=20, early="keep", branch=16, branchTo="TrkTBackRun", branchWhen="fast", lateFrom=17),
    "TrkTBackRun": dict(bake="animations/hand/out/TrkTBackRun.json", strike=3, free=20, early="keep"),
}
# Marker fields beyond strike/free/early, written as frames / 60 or as clip names: Core/QClip reads them.
FRAME_FIELDS = ["land", "loopStart", "loopEnd", "stopBefore", "contact", "branch", "ownUntil", "arriveAt", "dragAt", "waitStart", "waitEnd", "resumeAt", "backAt", "lateFrom"]
NAME_FIELDS = ["stop", "coast", "limb", "drag", "close", "heave", "resume", "back", "branchTo", "branchWhen"]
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
    if "early" in move:
        lines.append(f'\t\tearly = "{move["early"]}", -- a run cut short fades the clip out (Core/QClip)')
    for field in FRAME_FIELDS:
        if field in move:
            lines.append(f"\t\t{field} = {move[field]} / 60,")
    for field in NAME_FIELDS:
        if field in move:
            lines.append(f'\t\t{field} = "{move[field]}",')
    if move.get("landing"):
        lines.append("\t\tlanding = true, -- an ending piece of a flight (Core/QClip.wing)")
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
