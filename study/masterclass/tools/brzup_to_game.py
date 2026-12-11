"""Writes the Bruiser uppercut (BrzUp), keyed in Blender (study/masterclass/out/bruiser/BrzUp_v4.blend, baked to
out/bruiser/BrzUp_bake.json by the rig's bake()), into src/shared/Config/KitMoves/BruiserMoves.luau, replacing only the
BrzUp entry, in exactly the format gold/anim/to_game.py writes (it imports to_game's own `values` and `kept`).
  <blender python> study/masterclass/tools/brzup_to_game.py      (repo root)
Why not to_game.py itself: it re-bakes and rewrites every kit's moves from their old scripts (bruiser_moves.py would put
the OLD uppercut back). Until to_game.py learns to take this bake, run this after it."""
import math
import os
import re
import sys

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
BAKE = "study/masterclass/out/bruiser/BrzUp_bake.json"
TARGET = "src/shared/Config/KitMoves/BruiserMoves.luau"
STRIKE = 11


def values(m):  # as to_game.py
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


clip = R.load(BAKE)[0][0]
end = round(clip.length * 60)
lines = ["\tBrzUp = {", "\t\tloop = false,", '\t\tpriority = "Action2",', f"\t\tseconds = {end} / 60,", f"\t\tstrike = {STRIKE} / 60,",
         "\t\twhole = true, -- thrown on the run it keeps its legs", '\t\tlimb = "Right Arm",', "\t\tframes = {"]
for f in range(end + 1):  # every frame: the planted feet and the ball pivot must not be thinned into slides
    poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(clip.transform(j, f / 60)))} }}' for j in JOINTS)
    lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
lines += ["\t\t},", "\t},"]
text = open(TARGET, encoding="utf-8").read()
m = re.search(r"^\tBrzUp = \{\n.*?^\t\},\n", text, re.S | re.M)
assert m, "no BrzUp entry"
text = text[: m.start()] + "\n".join(lines) + "\n" + text[m.end():]
with open(TARGET, "w", encoding="utf-8", newline="\n") as out:
    out.write(text)
print(f"BrzUp: {end + 1} frames, strike {STRIKE}, written to {TARGET}")
