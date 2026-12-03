"""THE DRAGON SHOWROOM in the owner's open Blender (map4-3, 2026-12-02): dragon_kit.py's four, far off the map (x 6000),
each flying on the spot with its own wing beat, a letter under it and a fighter on a disc for scale. Exec this file; it
replaces its own collection only ("Map4 dragon showroom") and touches nothing else. Then exec cameras_panel.py with
PANEL_TAB = "Map 4" for the buttons (group "Dragon showroom"). It never saves the file.
"""
import math
import os

import bpy
from mathutils import Vector

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dragon_kit.py")
ns = {"__name__": "dragon_kit", "__file__": _p, "SHOWROOM": True}
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"), ns)  # noqa: S102
sc = bpy.context.scene
CN = "Map4 dragon showroom"
old = bpy.data.collections.get(CN)
if old:
    for o in list(old.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(CN)
sc.collection.children.link(coll)


def flat(name, rgb, emit=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*ns["lin"](rgb), 1.0)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 1.0
    m.diffuse_color = c
    return m


INK, STONE = flat("M4show_ink", (24, 26, 34), True), flat("M4show_stone", (214, 188, 142))
SH, SK, PA = flat("M4show_shirt", (196, 40, 28)), flat("M4show_skin", (234, 184, 146)), flat("M4show_pants", (40, 48, 70))


def box(name, size, loc, mat):
    x, y, z = (s / 2 for s in size)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location = loc
    coll.objects.link(o)
    return o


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
    return o


X0, Z0, STEP = 6000.0, 400.0, 225.0
tris = {}
for i, k in enumerate("ABCD"):
    x = X0 - i * STEP  # the cameras look toward -y, so their right is -x: A stands on the left
    root, P = ns["build"](k, coll, (x, 0, Z0), math.pi / 2)
    ns["animate"](k, root, P)
    tris[k] = root["tris"]
    n = 20
    me = bpy.data.meshes.new("Show_Disc")
    me.from_pydata([(math.cos(t / n * math.tau) * 14, math.sin(t / n * math.tau) * 14, z) for z in (0, -3) for t in range(n)], [],
                   [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(t, t + n, (t + 1) % n + n, (t + 1) % n) for t in range(n)])
    me.materials.append(STONE)
    d = bpy.data.objects.new("Show_Disc_" + k, me)
    d.location = (x, 40, Z0 - 44)
    coll.objects.link(d)
    for nm, s, l, m in (("Leg", (0.95, 0.95, 2), (-0.5, 0, 1), PA), ("Leg", (0.95, 0.95, 2), (0.5, 0, 1), PA), ("Torso", (2, 1, 2), (0, 0, 3), SH),
                        ("Arm", (0.95, 0.95, 2), (-1.5, 0, 3), SK), ("Arm", (0.95, 0.95, 2), (1.5, 0, 3), SK), ("Head", (1.2, 1.2, 1.2), (0, 0, 4.65), SK)):
        box("Show_" + nm, s, (x + l[0], 40 + l[1], Z0 - 44 + l[2]), m)
    cu = bpy.data.curves.new("Show_Letter_" + k, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.offset = k, 46, "CENTER", "CENTER", 0.6, 0.9
    cu.materials.append(INK)
    t = bpy.data.objects.new("Show_Letter_" + k, cu)
    coll.objects.link(t)
    t.location = (x, 40, Z0 - 74)
    t.rotation_euler = (math.radians(90), 0, math.pi)
    cam("Look_DragonShow_" + k, (x - 160, 218, Z0 - 78), (x - 22, 2, Z0 - 8), 54)
    cam("Look_DragonShow_%s_Below" % k, (x + 2, 6, Z0 - 290), (x - 18, 0, Z0), 52)
mid = X0 - 1.5 * STEP
cam("Look_DragonShow_All", (mid - 40, 900, Z0 - 170), (mid - 60, 0, Z0 - 14), 68)
result = {"tris": tris, "objects": len(coll.objects)}
