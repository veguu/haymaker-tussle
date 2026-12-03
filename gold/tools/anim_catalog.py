"""Write a Markdown catalogue of dumped animations, with the timing of each strike.

"C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" gold/tools/anim_catalog.py <anims.json[.gz]> <groups.json> <out.md>
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_clips  # noqa: E402

TITLES = {
    "punch": "Punches and kicks",
    "barrage": "Barrages and fire specials",
    "hit_guard": "Getting hit, blocking and parrying",
    "move": "Dashes, rolls, runs and flips",
    "sword": "Weapon swings and equips",
    "idle": "Stances and holds",
    "other": "Specials, emotes and others",
    "single_pose": "Single poses (one key, no movement)",
}

clips, unique = r6_clips.load(sys.argv[1])
by_id = {clip.id: clip for clip in unique}
groups = json.load(open(sys.argv[2], encoding="utf-8"))
lines = [
    "# Toolbox animations: the full list",
    "",
    f"{len(clips)} animations read from the owner's Roblox inventory on 2026-12-02, {len(unique)} of them different."
    " Exact copies share a row. Made by `gold/tools/anim_catalog.py`.",
    "",
    "Limb: the hand or foot that moves forward fastest, which is the strike in a punch or kick. Out: when it stops"
    " gaining reach. Held: how long it then almost stops (under 8 studs/s). Twist and lean: how far the torso turns and tips,"
    " in degrees. For weapon swings, Limb is the hand, not the blade."
    " These columns mean little for dances and rolls.",
]
for group, title in TITLES.items():
    ids = groups.get(group, [])
    if not ids:
        continue
    lines += ["", f"## {title}", "", f"Sheets: `sheets/{group}*.jpg`", ""]
    still = group == "single_pose"
    if still:
        lines += ["| Name | Id | Copies |", "|---|---|---|"]
    else:
        lines += [
            "| Name | Id | Uploaded | Length | Keys | Limb | Out | Held | Twist | Lean | Copies |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
    for clip_id in ids:
        clip = by_id[clip_id]
        name = clip.name.replace("|", "/")
        copies = ", ".join(clip.copies)
        if still:
            lines.append(f"| {name} | {clip.id} | {copies} |")
            continue
        m = r6_clips.measure(clip)
        lines.append(
            f"| {name} | {clip.id} | {clip.uploaded} | {clip.length:.2f} | {len(clip.keys)} | {m['limb']} |"
            f" {m['contact']:.2f} | {m['hold']:.2f} | {m['twist']:.0f} | {m['lean']:.0f} | {copies} |"
        )
rest = [clip for clip in unique if not clip.r6]
lines += ["", "## Not R6", "", "Not drawn or measured: these need a different body.", "", "| Name | Id | Length |", "|---|---|---|"]
lines += [f"| {clip.name} | {clip.id} | {clip.length:.2f} |" for clip in rest]
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print(len(lines), "lines")
