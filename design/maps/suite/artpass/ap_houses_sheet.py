"""Arena art pass, piece 4: the houses' and the field's BEFORE / A / B sheets, from ap_houses.py's renders.

    py ap_houses_sheet.py <artpass4 folder> <sheets folder> [<the game's own picture of centre_looking_N>]

<artpass4>/fullbefore, paintA, paintB hold the --full builds. Sheet 1 = up close, sheet 2 = from the arena's centre."""
import json
import os
import sys

from ap_sheet import sheet

SRC, OUT = sys.argv[1], sys.argv[2]
GAME = sys.argv[3] if len(sys.argv) > 3 else ""
os.makedirs(OUT, exist_ok=True)
SETS = (("BEFORE", "fullbefore", "before"), ("AFTER A", "paintA", "afterA"), ("AFTER B", "paintB", "afterB"))
stats = {tag: json.load(open(os.path.join(SRC, d, f"houses_{t}_stats.json"), encoding="utf-8")) for tag, d, t in SETS}
tri = {tag: f"{stats[tag]['total']:,}" for tag in stats}
note = (f"BEFORE: {tri['BEFORE']} triangles   A: {tri['AFTER A']}   B: {tri['AFTER B']}   70 meshes and their texture sizes the same in all three   Blender only")


def row(view, text, extra=("new shape and paint", "today's shapes, repainted")):
    out = []
    for (tag, d, t), more in zip(SETS, (text,) + extra):
        out.append((f"{tag}  {more}", os.path.join(SRC, d, f"houses_{t}_{view}.png")))
    return out


items = (row("house_front", "the farmhouse, its front (a fighter for size)") + row("house_back", "the same house from behind")
         + row("barn", "the farm's barn") + row("village", "the village's houses") + row("field", "the wheat field")
         + row("bales", "in the stubble, by the bales"))
sheet(os.path.join(OUT, "1 Map 1 houses and field up close - before, A, B.png"), "Map 1 houses and the farm's field, up close: BEFORE / AFTER A / AFTER B", 3, items, tile_h=400, note=note)

items = []
if GAME and os.path.exists(GAME):
    items += [("IN THE GAME TODAY  centre looking north, graphics 21: the haze leaves the far islands as pale shapes", GAME)] * 1
far = (row("look_N", "centre looking north (the game's view)", ("", "")) + row("zoom_village", "the village, zoomed from the centre", ("", ""))
       + row("zoom_farm", "the farm, zoomed from the centre", ("", "")) + row("zoom_hamlet", "the west hamlet, zoomed from the centre", ("", ""))
       + row("zoom_grove", "a grove's hut, zoomed from the centre", ("", "")))
sheet(os.path.join(OUT, "2 Map 1 houses from the arena - before, A, B.png"), "Map 1 houses from the arena's centre: BEFORE / AFTER A / AFTER B", 3, far, tile_h=400,
      note="haze OFF in every picture here (as the pack's clear shots); in the game the haze hides most of this from the floor: see sheet 3")
if items:
    sheet(os.path.join(OUT, "3 Map 1 the same view in the game today (haze on).png"), "The game today, centre looking north (graphics 21)", 1, items, tile_h=656)
