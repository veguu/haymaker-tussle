"""Writes the Flashover attacker InfUlt (plan v3), keyed in Blender (animations/flashover/infult_v3.blend, baked to
animations/flashover/out/infult_v3_bake.json by infult_v3_blender.py), into src/shared/Config/KitMoves/InfernoMoves.luau,
replacing only the InfUlt entry. Same format as study/masterclass/tools/brzup_to_game.py (and gold/anim/to_game.py):
every frame keyed, so the planted feet and the pinned hand are not thinned into slides. KitMoves' entry takes the place of
AnimClipsKitStyles' keyed InfUlt in the game (Shared/ClipBuild).
  <blender python> animations/flashover/infult_to_game.py      (repo root)"""
import math
import os
import re
import sys

sys.path.insert(0, "gold/anim")
sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

JOINTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
BAKE = "animations/flashover/out/infult_v3_bake.json"
TARGET = "src/shared/Config/KitMoves/InfernoMoves.luau"


def values(m):  # as to_game.py
    r = m[:3, :3]
    rx, ry, rz = math.atan2(-r[1, 2], r[2, 2]), math.asin(max(-1, min(1, r[0, 2]))), math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) + 0.0 for a in (rx, ry, rz)] + [round(float(v), 3) + 0.0 for v in m[:3, 3]]


clip = R.load(BAKE)[0][0]
end = round(clip.length * 60)
lines = ["\tInfUlt = {", "\t\tloop = false,", '\t\tpriority = "Action2",', f"\t\tseconds = {end} / 60,",
         "\t\twhole = true, -- keyed in Blender with its own footprints (animations/flashover, plan v3)", "\t\tframes = {"]
for f in range(end + 1):
    poses = ", ".join(f'["{j}"] = {{ {", ".join(f"{v:g}" for v in values(clip.transform(j, f / 60)))} }}' for j in JOINTS)
    lines.append(f"\t\t\t{{ t = {f} / 60, pose = {{ {poses} }} }},")
lines += ["\t\t},", "\t},"]
text = open(TARGET, encoding="utf-8").read()
m = re.search(r"^\tInfUlt = \{\n.*?^\t\},\n", text, re.S | re.M)
assert m, "no InfUlt entry"
text = text[: m.start()] + "\n".join(lines) + "\n" + text[m.end():]
with open(TARGET, "w", encoding="utf-8", newline="\n") as out:
    out.write(text)
print(f"InfUlt: {end + 1} frames written to {TARGET} ({len(text)} chars)")
