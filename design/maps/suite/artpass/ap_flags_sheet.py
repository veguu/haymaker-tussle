"""Arena art pass, piece 5: the flagstones' BEFORE / A / B sheets, from ap_flags_render.py's renders (sheet 1, Blender)
and, when the play test's stills exist, the same three laid on the live floor in the game with no upload (sheet 2).

    py ap_flags_sheet.py <artpass5 folder> <sheets folder> [<folder of in-game stills: <view>_<before|A|B>.png>]
"""
import os
import sys

from ap_sheet import sheet

SRC, OUT = sys.argv[1], sys.argv[2]
GAME = sys.argv[3] if len(sys.argv) > 3 else ""
os.makedirs(OUT, exist_ok=True)
SETS = (("BEFORE (kept as it is)", "before"), ("AFTER A  modest", "A"), ("AFTER B  bolder", "B"))
NOTE = "ONE painted image under the studs changes (1024 px, as today): no mesh, no triangle, no extra memory. Flags, joints, sand cells, studs and edge as they are."


def row(view, text):
    return [(f"{tag}   {text}", os.path.join(SRC, "render", f"flags_{t}_{view}.png")) for tag, t in SETS]


items = row("close", "straight down on a drift") + row("player", "behind a fighter") + row("detail", "the tour's floor_detail camera") + row("low", "the tour's floor_low_across camera")
sheet(os.path.join(OUT, "1 Map 2 flagstones - before, A, B (Blender).png"), "Map 2 flagstones: BEFORE / AFTER A / AFTER B (Blender, no haze; the game's own light is on sheet 2)", 3, items, tile_h=400, note=NOTE)

if GAME and os.path.isdir(GAME):
    views = (("detail", "the tour's floor_detail camera"), ("player", "behind a fighter"), ("low", "floor low across"), ("west", "centre looking west, into the low sun"))
    items = []
    for v, text in views:
        if all(os.path.exists(os.path.join(GAME, f"{v}_{t}.png")) for _, t in SETS):
            items += [(f"{tag}   {text}", os.path.join(GAME, f"{v}_{t}.png")) for tag, t in SETS]
    streak = [("BEFORE (kept): SmoothPlastic", os.path.join(GAME, "west_before.png")),
              ("AFTER S1: Plastic, a soft sheen", os.path.join(GAME, "west_mat_Plastic.png")),
              ("AFTER S2: Concrete, matte", os.path.join(GAME, "west_mat_Concrete.png")),
              ("BEFORE (kept)   up close", os.path.join(GAME, "close_before.png")), ("AFTER S1   up close", os.path.join(GAME, "close_Plastic.png")),
              ("AFTER S2   up close", os.path.join(GAME, "close_Concrete.png"))]
    if all(os.path.exists(p) for _, p in streak):
        sheet(os.path.join(OUT, "3 Map 2 the bright streak toward the sun - kept, S1, S2 (in the game).png"),
              "Map 2, the bright streak on the floor, centre looking west into the low sun (in the game, graphics 21)", 3, streak, tile_h=400,
              note="A property of the 7 floor meshes: no upload, no cost. Brightness in the streak: 248 today, 197 S1, 180 S2; the floor beside it 138 to 142 in all three.")
    if items:
        sheet(os.path.join(OUT, "2 Map 2 flagstones in the game - before, A, B (no upload).png"),
              "Map 2 flagstones IN THE GAME (graphics 21, a play test's client only, nothing uploaded or changed in the place)", 3, items, tile_h=400, note=NOTE)
