"""Map 4: the CUT-FLOOR SAMPLE in the played view (map4-2, 2026-12-02), headless.

    blender -b --factory-startup -P castle_floor_sample.py -- --out=<folder>

Builds the layout (castle_layout.py), swaps the look's painted disc for castle_floor.py's cut pieces, puts a fighter
with a sword on it and renders the floor cameras (Look_Floor_Centre / _Spawn / _Boot / _Over) at the game's own frame
(1488 x 670, field of view 70). Saves castle_floor_sample.blend. In the owner's OPEN layout the same two calls do it:
castle_floor.build(); castle_floor.cameras().
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
_p = os.path.join(HERE, "castle_layout.py")
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))  # noqa: S102

import bpy  # noqa: E402

import castle_floor  # noqa: E402

info = castle_floor.build()
names = castle_floor.cameras()
print("FLOOR", info, flush=True)
for cname in ("Labels", "Dragon path", "Spawns (0.9 of the radius)"):
    c = bpy.data.collections.get(cname)
    if c:
        c.hide_render = True
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1488, 670, 100
SC.frame_set(300)
for n in names:
    SC.camera = bpy.data.objects[n]
    SC.render.filepath = os.path.join(OUT, n + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", SC.render.filepath, flush=True)
SC.camera = bpy.data.objects["Look_Floor_Centre"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "castle_floor_sample.blend"))
print("DONE", flush=True)
