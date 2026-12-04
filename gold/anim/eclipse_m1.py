"""The Boxer's four basic punches, keyed in Eclipse Animator (2026-12-03, approved by the owner from the film).

python gold/anim/eclipse_m1.py <out.json>      writes the four clips for to_game.py

`eclipse_m1.json` holds what Eclipse baked, a pose for every frame. The Eclipse projects are in study/masterclass/Practice.rbxl
(local), and study/masterclass/tools/punch_builder.luau rebuilds them. In the game the feet are Core/Legs'."""

import json
import sys

PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]

clips = []
for name, frames in json.load(open("gold/anim/eclipse_m1.json")).items():
    keys = [{"t": f / 60, "poses": {p: {"cf": frame[i * 12 : i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}} for f, frame in enumerate(frames)]
    clips.append({"id": name, "name": name, "loop": False, "keys": keys})
json.dump(clips, open(sys.argv[1], "w"))
