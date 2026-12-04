"""THE WHOLE PAINTED MAP 4 into the owner's open layout file (castle_layout.blend): every painted island and stand in place of
the stand-ins, the cut floor, THE KING'S DRAGON FLYING ITS LOOP, and the cameras (map4-4, 2026-12-02). Exec in his Blender; it
never saves. Run again after a new bake: it replaces its own collections only. Then cameras_panel.py with PANEL_TAB = "Map 4".

    MAP_SRC  (a global set before the exec, or the default) the painted castle.blend

The stand-ins are HIDDEN, not deleted (their names: the scene property "map4_4_hidden_standins", one a line). The painted
materials get the layout's own distance haze (the node group HT_Fog), so everything sits in the same air.

THE LOOP is castle_dragon_loop.py's (its path and its check: nothing inside the wings' arc with 12 studs of air round it).
"""
import math
import os

import bpy
from mathutils import Vector

HERE = globals().get("HERE") or os.path.dirname(os.path.abspath(__file__))
SRC = globals().get("MAP_SRC", os.path.join(HERE, "..", "out", "suite", "castle_r3_sharp", "castle.blend"))
KEEP = ("Arena_", "Buttress", "Av_", "Cloud", "Spawn", "Floor_", "F_", "Show_", "Map_", "KD_")
MAPC, DRAC, CAMC = "Map4 islands and stands (painted)", "Map4 dragon on its loop", "Map4 cameras"
sc = bpy.context.scene


def clear(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)


for c_ in [c for c in bpy.data.collections if c.name.startswith("Life ")]:
    clear(c_.name)
for n in ("Map4 life", MAPC, DRAC, CAMC, "Map4 tiltyard (painted sample)"):
    clear(n)
for m in [m for m in bpy.data.materials if m.name.startswith("Map_Castle_") and m.users == 0]:
    bpy.data.materials.remove(m)
for im in [i for i in bpy.data.images if i.name.startswith("Map_Castle_") and i.users == 0]:
    bpy.data.images.remove(im)
hid = []
for o in sc.collection.objects:
    if (o.type == "MESH" and not o.name.startswith(KEEP)) or o.name.startswith("Dr_"):
        o.hide_viewport = o.hide_render = True
        hid.append(o.name)
sc["map4_4_hidden_standins"] = "\n".join(hid)
for cn in ("Labels", "Dragon path"):
    c = bpy.data.collections.get(cn)
    if c:
        c.hide_viewport = c.hide_render = True
fog = bpy.data.node_groups.get("HT_Fog")


def hazed(mat):
    nt = mat.node_tree
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if fog is None or not out or not out.inputs["Surface"].links or any(n.type == "GROUP" and n.node_tree == fog for n in nt.nodes):
        return
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = fog
    nt.links.new(out.inputs["Surface"].links[0].from_socket, g.inputs[0])
    nt.links.new(g.outputs[0], out.inputs["Surface"])


# the painted map
coll = bpy.data.collections.new(MAPC)
sc.collection.children.link(coll)
with bpy.data.libraries.load(os.path.abspath(SRC)) as (a, b):
    b.objects = [n for n in a.objects if n.startswith("Map_Castle_")]
tris = 0
for o in b.objects:
    coll.objects.link(o)
    o.hide_viewport = o.hide_render = False
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    for m in o.data.materials:
        hazed(m)

# THE LIFE (castle_life.py): cuts the moving pieces out of the painted meshes just loaded and animates them
life_parts = None
if not globals().get("NO_LIFE"):
    lf = {"__name__": "castle_life", "__file__": os.path.join(HERE, "castle_life.py"), "HERE": HERE, "hazed": hazed}
    exec(compile(open(lf["__file__"], encoding="utf-8").read(), lf["__file__"], "exec"), lf)  # noqa: S102
    life_parts = lf["result_life"]

# the cut floor (castle_floor.py builds it and its own fighters and cameras)
ns = {"__name__": "castle_floor", "__file__": os.path.join(HERE, "castle_floor.py")}
exec(compile(open(ns["__file__"], encoding="utf-8").read(), ns["__file__"], "exec"), ns)  # noqa: S102
floor = ns["build"]()
ns["cameras"]()


def top_at(name, z):
    """Puts an object's highest point at z."""
    o = bpy.data.objects.get(name)
    if o:
        bpy.context.view_layer.update()
        o.location.z += z - max((o.matrix_world @ v.co).z for v in o.data.vertices)


# THE FLOOR's HIDDEN LAYERS APART (owner 2026-12-02: "fix the arena glitching"): flags at 0, the joint disc 0.03 under them, the stand-in
# rim's and kerb's tops 0.05 and 0.2 under: from a far camera Blender could not tell which was in front and drew them in big
# triangles. A preview thing: in the game the floor is cut into pieces on ONE plane, with no disc under it.
for nm, z in (("Floor_Joint", -0.12), ("Arena_Rim", -0.6), ("Arena_Kerb", -1.1)):
    top_at(nm, z)
for o in bpy.data.collections[ns["COLLECTION"]].objects:  # the flags cast no shadow into the joints (the disc is 0.12 under them now): they look as before up close
    if o.name.startswith("Floor_"):
        o.visible_shadow = False

# the king's dragon on its loop
kp = os.path.join(HERE, "dragon_king.py")
kd = {"__name__": "dragon_king", "__file__": kp, "SHOWROOM": True}
exec(compile(open(kp, encoding="utf-8").read(), kp, "exec"), kd)  # noqa: S102
dc = bpy.data.collections.new(DRAC)
sc.collection.children.link(dc)
root, P_ = kd["build"](dc, (0, 0, 0), 0.0, "KD_Loop")
kd["animate"](root, P_)
for m in kd["materials"]():
    hazed(m)
dl = {"__name__": "castle_dragon_loop", "__file__": os.path.join(HERE, "castle_dragon_loop.py")}
exec(compile(open(dl["__file__"], encoding="utf-8").read(), dl["__file__"], "exec"), dl)  # noqa: S102
sc.render.fps = 24
LAP = int(dl["LOOP"]["lap"] * 24)
sc.frame_start, sc.frame_end = 1, LAP
root.rotation_mode = "QUATERNION"
last = None
for f in range(0, LAP + 1, 6):
    m4 = dl["frame"](f / LAP)
    q = m4.to_quaternion()
    if last is not None and last.dot(q) < 0:
        q = -q
    last = q
    root.location, root.rotation_quaternion = m4.translation, q
    root.keyframe_insert("location", frame=f + 1)
    root.keyframe_insert("rotation_quaternion", frame=f + 1)

# the cameras: look at the new stands, keep the layout's others; the dragon's camera follows the new dragon
cc = bpy.data.collections.new(CAMC)
sc.collection.children.link(cc)


def cam(name, eye, look, fov):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    d = bpy.data.cameras.new(name)
    far = max(abs(c) for c in eye) > 700 or name.startswith("Look_WholeMap")
    d.sensor_fit, d.clip_start, d.clip_end, d.angle_y = "VERTICAL", 60.0 if far else 1.5, 30000, math.radians(fov)  # a far camera needs a far near-clip, or close layers flicker
    o = bpy.data.objects.new(name, d)
    cc.objects.link(o)
    o.location = eye
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


pu = {"__name__": "castle_push", "__file__": os.path.join(HERE, "castle_push.py")}
exec(compile(open(pu["__file__"], encoding="utf-8").read(), pu["__file__"], "exec"), pu)  # noqa: S102


def pcam(region, name, eye, look, fov):
    """A camera set up for where the region was BUILT, taken out with it (castle_push.py)."""
    S = pu["matrix"](region)
    cam(name, S @ Vector(eye), S @ Vector(look), fov)


for nm, az in (("RoyalStand", 39.0), ("GreatStand", 139.0), ("OldStand", -42.0), ("FallenStand", 222.0)):
    d = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
    pcam(nm, "Look_" + nm, d * 120.0 + Vector((0, 0, 34.0)), d * 285.0 + Vector((0, 0, 30.0)), 66)
for nm, x, y, top, dist, up in (("Castle", 0, 770, 40, 640, 130), ("Roost", -299, 375, 80, 330, 92), ("Abbey", 411, 490, 205, 400, 74), ("Tiltyard", 645, 10, 14, 330, 24), ("Village", -655, -10, 34, 330, 26),
                                ("Siege", 432, -432, 125, 380, 84), ("Smithy", -487, -367, 140, 330, 44), ("Forest", -372, 990, 150, 380, 60), ("Bridge", 400, 970, 130, 380, 20)):
    d = Vector((x, y, 0)).normalized()
    pcam(nm, "Look_" + nm, Vector((x, y, top + up + 18.0)) - d * dist, (x, y, top + up), 50)
for nm, az in (("NE", 35.0), ("NW", 139.0), ("SE", -42.0), ("SW", 226.0)):  # a fighter at the floor's edge, looking at the stand on that side
    d = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
    cam("Look_FromTheRim_" + nm, d * 162.0 + Vector((0, 0, 9.5)), d * 400.0 + Vector((0, 0, 60.0)), 70)
# the life, close (places as BUILT: pcam takes them out with their region)
def pol(az, r, z):
    return Vector((math.cos(math.radians(az)) * r, math.sin(math.radians(az)) * r, z))


for reg, nm, eye, look, fov in (
        ("Keep", "A_CastleFlag", (30, 610, 455), (12, 804, 438), 42), ("Keep", "A_Banners", (-10, 470, 96), (0, 606, 88), 50), ("RoyalStand", "B_Crowd", pol(46, 120, 58), pol(48, 270, 42), 56),
        ("Tiltyard", "C_Joust", (455, 10, 66), (604, 10, 30), 52), ("Tiltyard", "C_KingQueen", (582, 9.6, 70), (643.5, 9.6, 44), 32), ("Village", "D_Maypole", (-478, 26, 104), (-622, -10, 78), 48), ("Village", "D_Washing", (-420, -20, 20), (-500, -18, 14), 60),
        ("Keep", "E_Gate", (40, 520, 78), (0, 606, 66), 46), ("GreatStand", "F_Sails", pol(139, 150, 30), pol(139, 300, 84), 60), ("GreatStand", "F_BeastGate", pol(139, 172, -4), pol(139, 233, -14), 44),
        ("OldStand", "F_Bunting", pol(-38, 170, 50), pol(-36, 290, 56), 60), ("Siege", "G_Swing", (270, -270, 220), (440, -432, 210), 52), ("Abbey", "G_Bell", (300, 372, 300), (398, 506, 306), 40),
        ("Smithy", "H_Forge", (-345, -262, 190), (-487, -367, 205), 62), ("Roost", "H_Ravens", (-205, 262, 215), (-299, 375, 205), 56), ("Abbey", "H_Doves", (270, 330, 330), (411, 490, 345), 56)):
    pcam(reg, "Look_" + nm, eye, look, fov)
cam("Look_WholeMap_Angle", (0, -1900, 1180), (0, 190, -60), 46)
cam("Look_WholeMap_Near", (0, -1180, 760), (0, 150, 0), 56)
cam("Look_WholeMap_Top", (0, 150, 2600), (0, 150.001, 0), 50)
c = cam("Look_DragonLoop", (40, -150, 9.5), (0, 300, 200), 62)
t = c.constraints.new("TRACK_TO")
t.target, t.track_axis, t.up_axis = root, "TRACK_NEGATIVE_Z", "UP_Y"
old = bpy.data.objects.get("Look_Dragon")
if old:
    bpy.data.objects.remove(old, do_unlink=True)
for nm in ("Over",):
    if nm in bpy.data.objects:
        bpy.data.objects[nm].data.clip_start = 60.0
for win in bpy.context.window_manager.windows:  # the free view (orbiting): the same
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.clip_start, area.spaces.active.clip_end = 2.0, 30000
sc.camera = bpy.data.objects.get("Fighter") or sc.camera
sc.frame_set(1)
result = {"hidden": len(hid), "meshes": len(b.objects), "triangles": tris, "floor": floor["total"], "dragon": root["tris"], "life": life_parts}
