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
    "JabLeft": dict(script="eclipse_m1.py", strike=10),
    "JabRight": dict(script="eclipse_m1.py", strike=10),
    "BoxHookLeft": dict(script="eclipse_m1.py", strike=10),
    "StraightRight": dict(script="eclipse_m1.py", strike=14),
    "BoxCharged": dict(script="charged.py", strike=21, hold=12),
    # the other kits', a file each (KitMoves): `limb` is what lands, `legs="own"` a kick that keeps both its own legs
    "BrzHit1": dict(script="bruiser.py", strike=10, limb="Left Arm"),
    "BrzHit2": dict(script="bruiser.py", strike=10, limb="Right Arm"),
    "BrzHit3": dict(script="bruiser.py", strike=10, limb="Left Arm"),
    "BrzHit4": dict(script="bruiser.py", strike=14, limb="Right Arm"),
    "TrkHit1": dict(script="trickster.py", strike=10, limb="Left Arm"),
    "TrkHit2": dict(script="trickster.py", strike=10, limb="Right Arm"),
    "TrkHit3": dict(script="trickster.py", strike=10, limb="Left Arm"),
    "TrkHit4": dict(script="trickster.py", strike=14, limb="Right Arm"),
    "InfHit1": dict(script="inferno.py", strike=10, limb="Left Arm"),
    "InfHit2": dict(script="inferno.py", strike=10, limb="Right Arm"),
    "InfHit3": dict(script="inferno.py", strike=10, limb="Left Arm"),
    "InfHit4": dict(script="inferno.py", strike=17, limb="Right Leg", legs="own", free=30),
    "FrsHit1": dict(script="frost.py", strike=10, limb="Left Arm"),
    "FrsHit2": dict(script="frost.py", strike=10, limb="Right Arm"),
    "FrsHit3": dict(script="frost.py", strike=10, limb="Left Arm"),
    "FrsHit4": dict(script="frost.py", strike=14, limb="Right Arm"),
    "TmpHit1": dict(script="tempest.py", strike=12, limb="Left Leg", legs="own", free=26),
    "TmpHit2": dict(script="tempest.py", strike=12, limb="Right Leg", legs="own", free=26),
    "TmpHit3": dict(script="tempest.py", strike=9, limb="Left Arm"),
    "TmpHit4": dict(script="tempest.py", strike=14, limb="Right Leg", legs="own", free=30),
    "BstHit1": dict(script="beast.py", strike=10, limb="Left Arm"),
    "BstHit2": dict(script="beast.py", strike=10, limb="Right Arm"),
    "BstHit3": dict(script="beast.py", strike=10, limb="Left Arm"),
    "BstHit4": dict(script="beast.py", strike=14, limb="Right Arm"),
    # the Beast's stance, remade with its claw string (study/masterclass/tools/beast_claws.py): a looping idle
    "BstStance": dict(script="beast.py", loop=True),
    "DrgHit1": dict(script="dragon.py", strike=10, limb="Left Arm"),
    "DrgHit2": dict(script="dragon.py", strike=10, limb="Right Arm"),
    "DrgHit3": dict(script="dragon.py", strike=10, limb="Left Arm"),
    "DrgHit4": dict(script="dragon.py", strike=14, limb="Right Arm"),
}
# their other moves (<kit>_moves.py): what lands, and the skills, which land when the skill fires
KITS = {
    "inferno": ("Inf", dict(Up="Left Arm", Slam="Right Arm", Ctr="Left Arm", Dash="Right Arm", R=13)),  # InfUlt and InfUltHit: keyed in Blender (animations/hand/blender_moves.py)
    "frost": ("Frs", dict(Up="Right Leg", Slam="Right Leg", Ctr="Right Arm", Dash="Right Arm", R=18, T=5)),
    "tempest": ("Tmp", dict(Up="Right Leg", Slam="Right Leg", Ctr="Left Leg", Dash="Right Leg", T=6)),
    "trickster": ("Trk", dict(Up="Right Arm", Ctr="Left Arm", Dash="Left Arm", R=5)),
    "beast": ("Bst", dict(Slam="Right Arm", Ctr="Head", Dash="Right Arm", T=6)),
    "dragon": ("Drg", dict(Up="Right Arm", Slam="Right Arm", Ctr="Right Arm", Dash="Right Leg", R=21, T=6)),
    "bruiser": ("Brz", dict(Up="Right Arm", Slam="Right Arm", Ctr="Right Arm", Dash="Right Arm", R=24)),
}
TIMES = {  # the hit frame, the pose it waits in, and when running off takes the legs back
    "Up": dict(strike=11),
    "Slam": dict(strike=37, hold=32, free=53),
    "Ctr": dict(strike=18, hold=12, free=32),
    "Dash": dict(strike=20, hold=15, free=34),
}
for kit, (prefix, moves) in KITS.items():
    for name, what in moves.items():
        times = TIMES[name] if name in TIMES else dict(strike=what) if what else {}  # a cutscene's clip has no hit of its own
        limb = dict(limb=what) if name in TIMES else {}
        MOVES[prefix + name] = dict(script=f"{kit}_moves.py", whole=True, **times, **limb)
if "--strings" in sys.argv:  # only the basic strings (fast)
    MOVES = {n: m for n, m in MOVES.items() if m["script"][:-3] in (*KITS, "eclipse_m1", "charged")}
JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def values(m):
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


def kept(clip, end, must):
    """The frames worth writing: the rest lie on a straight line between these (within 0.4 degrees and 0.008 studs)."""
    every = [{j: clip.transform(j, f / 60) for j in JOINTS} for f in range(end + 1)]
    out = [0]
    while out[-1] < end:
        a, best = out[-1], out[-1] + 1
        for b in range(a + 2, min(a + 6, end) + 1):
            if any(f in must for f in range(a + 1, b)):
                break
            ok = True
            for f in range(a + 1, b):
                k = (f - a) / (b - a)
                for j in JOINTS:
                    x, y, z = every[a][j], every[b][j], every[f][j]
                    q = R.slerp(R.to_quat(x[:3, :3]), R.to_quat(y[:3, :3]), k)
                    m = R.to_matrix(q, x[:3, 3] + (y[:3, 3] - x[:3, 3]) * k)
                    ok = ok and abs(m[:3, :3] - z[:3, :3]).max() < 0.007 and abs(m[:3, 3] - z[:3, 3]).max() < 0.008
            if not ok:
                break
            best = b
        out.append(best)
    return out


HEAD = [
    "--!strict",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: gold/anim/to_game.py",
    "-- The remade moves. A clip here replaces the hand-keyed one of the same name (AnimController).",
    "-- `hold` is the pose a move waits in (AnimController:HoldSwing).",
    "return {",
]
files = {}
baked = {}
for name, move in MOVES.items():
    punch = move["script"] in ("eclipse_m1.py", "charged.py")
    module = "".join(word.capitalize() for word in move["script"][:-3].split("_"))
    file = f"KitMoves/{module}" if "limb" in move or "whole" in move or "loop" in move else "AnimClipsBoxerPunches" if punch else "AnimClipsBoxer"
    lines = files.setdefault(file, [*HEAD])
    bake = f"{sys.argv[1]}/{name}.json"
    if move["script"] not in baked:  # a script bakes all its moves
        # (the kits' strings: what they throw is in their own script, how it moves was keyed in Eclipse)
        source = "eclipse_kits.py" if move["script"][:-3] in KITS else move["script"]
        subprocess.run([sys.executable, f"gold/anim/{source}", bake], check=True)
        baked[move["script"]] = bake
    bake = baked[move["script"]]
    clips = R.load(bake)[0]
    clip = next((c for c in clips if c.name == name), clips[0])
    end = round(clip.length * 60)
    looped = move.get("loop", False)  # a stance: loops, under everything
    lines += [f"\t{name} = {{", f"\t\tloop = {'true' if looped else 'false'},", f'\t\tpriority = "{"Idle" if looped else "Action2"}",', f"\t\tseconds = {end} / 60,"]
    if "strike" in move:
        lines.append(f"\t\tstrike = {move['strike']} / 60,")
    if "hold" in move:
        lines.append(f"\t\thold = {move['hold']} / 60,")
    if "free" in move:
        lines.append(f"\t\tfree = {move['free']} / 60, -- from here, running off takes the legs back")
    if "whole" in move:
        lines.append("\t\twhole = true, -- thrown on the run it keeps its legs")
    if "limb" in move:
        lines.append(f'\t\tlimb = "{move["limb"]}",')
        if "Leg" in move["limb"] and "whole" not in move:
            lines.append("\t\twhole = true, -- a kick: thrown on the run it keeps its legs")
            if move.get("legs") != "own":  # a real kick kept whole: both its legs are the animator's
                lines.append("\t\tsteps = true, -- and standing, the other leg steps in (AnimController)")
    lines.append("\t\tframes = {")
    for f in kept(clip, end, {move.get("strike", 31), move.get("hold", 0)}) if "whole" in move else range(end + 1):
        poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(clip.transform(j, f / 60)))} }}' for j in JOINTS)
        lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
    lines += ["\t\t},", "\t},"]
for file, lines in files.items():
    with open(f"src/shared/Config/{file}.luau", "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join([*lines, "}", ""]))
subprocess.run(["stylua", *[f"src/shared/Config/{file}.luau" for file in files]], check=True)
