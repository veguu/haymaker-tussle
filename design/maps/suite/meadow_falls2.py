"""M4 (2026-12-11), the grass map: THE WATERMILL'S OWN WATERFALL, a real one like the mill's.

Writes out/suite/meadow_sharp_falls2/landmarks.json = the mill's fall as it stands (out/suite/meadow_sharp_falls/landmarks.json,
written by meadow_sharp_studio.py) + the watermill's (its lip and the way out from out/suite/meadow_sharp/more.json, which holds
Blender coordinates for the watermill: Roblox x, y, z = Blender x, z, -y). No catch island under it: it thins out as it drops,
the length of the still ribbon it replaces (Map_Meadow_WatermillFall, 130 studs).

    python meadow_falls2.py
    python studio_falls.py meadow_sharp_falls2 Meadow    -> out/suite/meadow_sharp_falls2/studio_falls.luau (HT_Waterfalls only)
    blender -b --factory-startup -P backdrop_extras.py -- meadow ../out/suite/meadow_extras_m4 --falls=meadow_sharp_falls2 --only=Falls
                                                         -> the still copy of both falls for the lowest graphics
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.normpath(os.path.join(HERE, "..", "out", "suite"))
WIDTH = 5.0  # the data width: studio_falls draws an edge fall 1.6x this at the lip (8 studs; the race is 7.2 wide), 2.4x wider below
LENGTH = 130.0

mill = json.load(open(os.path.join(S, "meadow_sharp_falls", "landmarks.json"), encoding="utf-8"))["falls"]
assert len(mill) == 1 and mill[0]["island"] == "Mill", mill
wm = json.load(open(os.path.join(S, "meadow_sharp", "more.json"), encoding="utf-8"))["watermill"]
bx, by, bz = wm["lip"]
yaw = wm["yaw"]
out_b = (math.sin(yaw), -math.cos(yaw))  # meadow_more.watermill: local -y, toward the arena (Blender x, y)
fall = {
    "kind": "edge",
    "top": [round(bx, 2), round(bz, 2), round(-by, 2)],
    "out": [round(out_b[0], 4), round(-out_b[1], 4)],  # Roblox x, z
    "length": LENGTH,
    "width": WIDTH,
    "stream": None,
    "island": "Watermill",
    "catch": None,
}
# the way out must point at the arena's middle (within 15 degrees)
d = math.hypot(fall["top"][0], fall["top"][2])
toward = (-fall["top"][0] / d, -fall["top"][2] / d)
assert toward[0] * fall["out"][0] + toward[1] * fall["out"][1] > math.cos(math.radians(15)), (toward, fall["out"])
FO = os.path.join(S, "meadow_sharp_falls2")
os.makedirs(FO, exist_ok=True)
json.dump({"falls": [mill[0], fall]}, open(os.path.join(FO, "landmarks.json"), "w", newline="\n"), indent=1)
print("wrote", os.path.join(FO, "landmarks.json"), fall)
