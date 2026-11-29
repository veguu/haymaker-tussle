"""The ice-patch pattern options (harbour_icemarks.py) in the owner's open Blender, and a sheet of them (map3-5).
Exec in his open map (after harbour_floor_preview.py). SHEET_OUT = a folder for the shots + sheet; SHOW = the option left
visible at the end ("1".."4"). Never saves; never touches his view (renders through the scene camera).

  1 star cracks   2 lake cracks   3 frozen ripples   (meshes: flat pale strips 0.2 over the floor, studs on them)
  4 marbled slush (no lines: the ground map's marble version on every floor mesh)
"""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(globals().get("__file__")))
sys.path.insert(0, HERE)
import importlib  # noqa: E402

import harbour_floor as HF  # noqa: E402
import harbour_icemarks as IM  # noqa: E402

importlib.reload(HF)
importlib.reload(IM)
OUT = globals()["SHEET_OUT"]
SHOW = globals().get("SHOW", "1")
GROUND = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "harbour_ground"))
sc = bpy.context.scene
JL, RGB = 0.2, (214, 232, 244)
OPTS = (("1", "star", "1 Star cracks"), ("2", "lake", "2 Lake cracks"), ("3", "ripples", "3 Frozen ripples"))

parent = bpy.data.collections.get("Map3_icemarks (options)")
if parent is None:
    parent = bpy.data.collections.new("Map3_icemarks (options)")
    sc.collection.children.link(parent)
stud_img = bpy.data.images.get("stud-texture.png")


def strip_mesh(lines):
    bm = bmesh.new()
    for pts, w in lines:
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            n = np.array((-d[1], d[0])) / max(1e-6, np.hypot(*d)) * w / 2
            e = d / max(1e-6, np.hypot(*d)) * 0.08  # a hair of overlap so the joints don't gap
            q = [a - e + n, a - e - n, b + e - n, b + e + n]
            bm.faces.new([bm.verts.new((float(p[0]), float(p[1]), JL)) for p in q])
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    return bm


def flat_studs_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.9
    if not nt.nodes.get("HT_Studs") and stud_img:
        col = nt.nodes.new("ShaderNodeRGB")
        col.outputs[0].default_value = tuple((c / 255.0) ** 2.2 for c in RGB) + (1.0,)
        tc, mp, st = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexImage")
        mp.inputs["Scale"].default_value = (1 / 8, 1 / 8, 1 / 8)
        st.name, st.image, st.extension = "HT_Studs", stud_img, "REPEAT"
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY_ADD"
        mul.inputs[1].default_value = 0.55 / (128.0 / 255.0)
        mul.inputs[2].default_value = 0.45
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
        nt.links.new(st.outputs["Color"], mul.inputs[0])
        nt.links.new(col.outputs[0], mix.inputs["A"])
        nt.links.new(mul.outputs[0], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    return m


stats = {}
cols = {}
for key, kind, label in OPTS:
    name = f"IceMarks_{key}_{kind}"
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    lines = IM.marks(kind)
    me = bpy.data.meshes.new(f"Map_Harbour_Floor_IceMarks_{kind}")
    bm = strip_mesh(lines)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(flat_studs_mat("Map_Harbour_Floor_IceMarks_Flat"))
    o = bpy.data.objects.new(f"Map_Harbour_Floor_IceMarks_{kind}", me)
    c.objects.link(o)
    o.visible_shadow = False
    cols[key] = c
    stats[key] = {"lines": len(lines), "tris": len(me.polygons) * 2}

# the marble ground map as a second image, swapped in for option 4
plain = bpy.data.images.load(os.path.join(GROUND, "ground_map.png"), check_existing=True)
marble = bpy.data.images.load(os.path.join(GROUND, "ground_map_marble.png"), check_existing=True)
floor_mats = [o.active_material for o in bpy.data.collections["Map3_arena (floor + edge)"].objects if "_Floor_" in o.name and o.active_material]


def set_ground(img):
    for m in floor_mats:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image in (plain, marble):
                n.image = img


def show(key):
    for k, c in cols.items():
        hide = k != key
        for o in c.objects:
            o.hide_set(hide)
            o.hide_render = hide
    set_ground(marble if key == "4" else plain)


# cameras: a close one over a puddle (his screenshot's angle) and one a little higher over a few puddles
L = HF.layout()
js, is_ = np.nonzero(L["plate"] & (HF.DIST < 0.6))
big = max(IM.patches(L["plate"]), key=len)
c0, _ = IM.centre(big, L["plate"])


def cam(name, eye, look, lens):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.5, 20000
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    if not o.users_collection:
        sc.collection.objects.link(o)
    o.location = Vector(eye)
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


t = Vector((float(c0[0]), float(c0[1]), 0.0))
cam("Look_IceMarks_Close", t + Vector((4, -22, 24)), t, 35)
cam("Look_IceMarks_Wide", t + Vector((10, -70, 55)), t + Vector((0, 8, 0)), 35)
os.makedirs(OUT, exist_ok=True)
r = sc.render
keep = (r.resolution_percentage, r.filepath, sc.camera, sc.frame_current)
r.resolution_percentage = 40
shots = []
for key in ("1", "2", "3", "4"):
    show(key)
    for cname in ("Look_IceMarks_Close", "Look_IceMarks_Wide"):
        sc.camera = bpy.data.objects[cname]
        sc.frame_set(200)
        r.filepath = os.path.join(OUT, f"ice_{key}_{cname}.png")
        bpy.ops.render.render(write_still=True)
        shots.append(r.filepath)
r.resolution_percentage, r.filepath = keep[0], keep[1]
sc.camera = keep[2]
sc.frame_set(keep[3])
show(SHOW)
result = {"stats": stats, "shots": len(shots), "showing": SHOW, "puddle": [round(float(c0[0]), 1), round(float(c0[1]), 1)]}
