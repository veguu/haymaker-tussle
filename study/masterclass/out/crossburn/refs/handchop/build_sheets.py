"""Collect candidate clips for the Cross Burn hand-chop study into one anims.json plus groups.json.

Run with the Blender-bundled python from the repo root. Reads the toolbox bank and the pro bank, writes
handchop_anims.json and handchop_groups.json next to this file.
"""

import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
toolbox = json.load(gzip.open("study/toolbox_anims/anims.json.gz"))
pro = json.load(open("study/masterclass/out/clips.json", encoding="utf-8"))

GROUPS = {
    "run_dash": [
        "133027959830755",  # Running
        "9866243643",  # wd_RUn
        "9885725006",  # Normal running_Scythist
        "136261611954156",  # Dash Forward
        "4591569621",  # DASH
        "109085600225982",  # Front dash 1
        "107153984171953",  # dash move
        "97469734910680",  # LeftDash
    ],
    "run_dash_pro": [
        "115849418704295",  # DashM1
        "Combat_System_Test_Place (1).rbxl|Sprint|SwordAnimation|9096",
        "Combat_System_Test_Place (1).rbxl|Sprint|DaggerAnimation|42768",
        "Combat_System_Test_Place (1).rbxl|Sprint|NaginataAnimation|19950",
        "9885475948",  # dashanim
        "7042862947",  # dashanim pose
        "83438697689021",  # left dash
        "98797418926363",  # Dash (known leap, for comparison)
    ],
    "strike_toolbox": [
        "130671630539128",  # 1
        "101992964912205",  # 2
        "129041303411933",  # 3
        "128002245799092",  # 4
        "130794229511507",  # 5
        "107428963708793",  # 6
        "133421301201396",  # Imported Animation Clip
        "126449724528198",  # Imported Animation Clip
    ],
    "strike_slash": [
        "138778288729603",  # Slash1
        "100503909242030",  # Slash2
        "122487588982965",  # Slash3
        "95260103314018",  # Slash4
        "105352930924565",  # Slash5
        "9873278704",  # LightingPalm
        "114111851145876",  # Imported Animation Clip
        "97908480101119",  # Attack1
    ],
    "strike_pro_dagger": [
        "Combat_System_Test_Place (1).rbxl|Swing1|DaggerAnimation|40500",
        "Combat_System_Test_Place (1).rbxl|Swing2|DaggerAnimation|40762",
        "Combat_System_Test_Place (1).rbxl|Swing3|DaggerAnimation|40952",
        "Combat_System_Test_Place (1).rbxl|Swing4|DaggerAnimation|40393",
        "Combat_System_Test_Place (1).rbxl|Heavy|DaggerAnimation|37155",
        "Combat_System_Test_Place (1).rbxl|Swing1|Blocking|25190",
        "Combat_System_Test_Place (1).rbxl|Swing2|Blocking|25406",
        "Combat_System_Test_Place (1).rbxl|Swing3|Blocking|25750",
    ],
    "pro_specials": [
        "read shadow slave.rbxm|KeyframeSequence|riftkuro|1644",
        "day4.rbxm|gravthrust|LightThrust|128",
        "day3.rbxm|dragonwoundnohieghmo|Dragonwound|60",
        "stuff.rbxm|KeyframeSequence_4|ilovekeyframes|4360",
        "stuff.rbxm|KeyframeSequence_3|TemplateR6|3",
        "Roblox_TSBG_Combat.rbxl|Imported Animation Clip|Rig|1837",
        "battlegroundsFile.rbxl|Imported Animation Clip|Rig|3279",
        "Roblox_TSBG_Combat.rbxl|1 finisher|Dummy|2217",
    ],
}

by_id = {}
for clip in toolbox:
    by_id[str(clip["id"])] = clip
for clip in pro:
    by_id[str(clip["id"])] = clip

out_clips, out_groups = {}, {}
for group, ids in GROUPS.items():
    kept = []
    for clip_id in ids:
        if clip_id in by_id:
            clip = dict(by_id[clip_id])
            clip["id"] = clip_id
            out_clips[clip_id] = clip
            kept.append(clip_id)
        else:
            print("missing", clip_id)
    out_groups[group] = kept

json.dump(list(out_clips.values()), open(os.path.join(HERE, "handchop_anims.json"), "w"))
json.dump(out_groups, open(os.path.join(HERE, "handchop_groups.json"), "w"), indent=1)
print(len(out_clips), "clips")
