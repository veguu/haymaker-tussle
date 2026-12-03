"""THE KING'S DRAGON, ALONE, in the owner's open Blender (map4-3, 2026-12-02): far off the map (x 6000), flying on the spot with
its whole loop (8 s), a fighter on a disc under it for scale. Exec this file. It replaces its own collection ("Map4 king's
dragon") and takes the four-design row (dragon_showroom.py's "Map4 dragon showroom") away, because he has picked A; that row
can be built again from its own script. Then exec cameras_panel.py with PANEL_TAB = "Map 4" for the buttons. Never saves.
"""
import math
import os

import bpy
from mathutils import Vector

_h = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(_h, "dragon_king.py")
ns = {"__name__": "dragon_king", "__file__": _p, "SHOWROOM": True}
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), ns)  # noqa: S102
sc = bpy.context.scene
for cn in ("Map4 dragon showroom", "Map4 king's dragon"):
    old = bpy.data.collections.get(cn)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
coll = bpy.data.collections.new("Map4 king's dragon")
sc.collection.children.link(coll)
for nm in ("dragon_body", "dragon_wing"):  # the newest painted images
    im = bpy.data.images.get(nm)
    if im:
        bpy.data.images.remove(im)
X0, Z0 = 6000.0, 400.0
root, P = ns["build"](coll, (X0, 0, Z0), math.pi / 2)
ns["animate"](root, P)


def flat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*ns["lin"](rgb), 1.0)
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = c, 0.9
    m.diffuse_color = c
    return m


def box(size, loc, mat):
    x, y, z = (s / 2 for s in size)
    me = bpy.data.meshes.new("Show_Fighter")
    me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new("Show_Fighter", me)
    o.location = loc
    coll.objects.link(o)


def cam(name, loc, tgt, fov):
    o = bpy.data.objects.get(name)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(name)
    cd.angle, cd.clip_end = math.radians(fov), 30000
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(o)


for o in [o for o in bpy.data.objects if o.name.startswith("Look_DragonShow")]:
    bpy.data.objects.remove(o, do_unlink=True)
SH, SK, PA = flat("M4show_shirt", (196, 40, 28)), flat("M4show_skin", (234, 184, 146)), flat("M4show_pants", (40, 48, 70))
n, DY, DZ = 20, 64.0, Z0 - 62
me = bpy.data.meshes.new("Show_Disc")
me.from_pydata([(math.cos(t / n * math.tau) * 14, math.sin(t / n * math.tau) * 14, z) for z in (0, -3) for t in range(n)], [],
               [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(t, t + n, (t + 1) % n + n, (t + 1) % n) for t in range(n)])
me.materials.append(flat("M4show_stone", (214, 188, 142)))
d = bpy.data.objects.new("Show_Disc_King", me)
d.location = (X0, DY, DZ)
coll.objects.link(d)
for s, l, m in (((0.95, 0.95, 2), (-0.5, 0, 1), PA), ((0.95, 0.95, 2), (0.5, 0, 1), PA), ((2, 1, 2), (0, 0, 3), SH),
                ((0.95, 0.95, 2), (-1.5, 0, 3), SK), ((0.95, 0.95, 2), (1.5, 0, 3), SK), ((1.2, 1.2, 1.2), (0, 0, 4.65), SK)):
    box(s, (X0 + l[0], DY + l[1], DZ + l[2]), m)
# the dragon faces +y here: its left is -x
cam("Look_KingDragon_Hero", (X0 - 205, 275, Z0 - 66), (X0 - 30, 2, Z0 + 16), 62)
cam("Look_KingDragon_Side", (X0 - 340, -8, Z0 - 70), (X0, -14, Z0 + 14), 52)
cam("Look_KingDragon_Below", (X0 - 40, 70, Z0 - 290), (X0, -4, Z0), 52)
cam("Look_KingDragon_Front", (X0 + 40, 280, Z0 - 20), (X0, 20, Z0 + 14), 62)
cam("Look_KingDragon_Head", (X0 - 72, 134, Z0 + 14), (X0, 62, Z0 + 18), 42)
cam("Look_KingDragon_Legs", (X0 - 110, 6, Z0 - 52), (X0, -2, Z0 - 6), 40)
cam("Look_KingDragon_Above", (X0 + 150, -190, Z0 + 170), (X0, -8, Z0), 52)
result = {"triangles": root["tris"], "pieces": len(P), "objects": len(coll.objects)}
