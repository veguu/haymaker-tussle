"""Map 3's arena floor and edge into the owner's open Blender (map3-5, 2026-11-28): exec in the open map with
FLOOR_FROM = a harbour.py build folder made with `--only Arena` (painted: harbour_r5_arena_paint) and, optionally,
GROUND_DIR = harbour_ground.py's output (default <suite>/../out/suite/harbour_ground). Never saves.

  - appends every Map_Harbour_Floor_* and Map_Harbour_Rim_* mesh into the collection `Map3_arena (floor + edge)`;
  - hides the look's stand-ins (Arena_Floor, Arena_Lip, Arena_Rim, Arena_Under; names kept in the scene's
    `map3_5_hidden_standins` to bring them back);
  - lays Map 1's layers on the floor meshes, as quarry_preview.py does for Map 2: the painted ground map (368 studs, its
    middle on the arena's centre) and the snow grain (8 studs, 30% clear) under the studs, then the studs on every floor
    mesh (Raise a Fairy's stud texture, Map 1's strength). (map3-5 later: no crack mesh any more; a build that still has
    one keeps it flat.)
"""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(globals().get("__file__") or bpy.data.filepath))
SRC = globals()["FLOOR_FROM"]
GROUND = globals().get("GROUND_DIR") or os.path.normpath(os.path.join(HERE, "..", "out", "suite", "harbour_ground"))
STUDS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))
sc = bpy.context.scene

col = bpy.data.collections.get("Map3_arena (floor + edge)")
if col is None:
    col = bpy.data.collections.new("Map3_arena (floor + edge)")
    sc.collection.children.link(col)
for o in list(col.objects):
    bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(os.path.join(SRC, "harbour.blend"), link=False) as (df, dt):
    dt.objects = [n for n in df.objects if n.startswith(("Map_Harbour_Floor_", "Map_Harbour_Rim_"))]
added = []
for o in dt.objects:
    if o is not None:
        col.objects.link(o)
        added.append(o.name)

hidden = []
for n in ("Arena_Floor", "Arena_Lip", "Arena_Rim", "Arena_Under"):
    o = bpy.data.objects.get(n)
    if o and not o.hide_get():
        o.hide_set(True)
        o.hide_render = True
        hidden.append(n)
if hidden:
    sc["map3_5_hidden_standins"] = sorted(set(list(sc.get("map3_5_hidden_standins", [])) + hidden))


def ground_layers(o, gimg, simg):
    nt = o.active_material.node_tree
    if nt.nodes.get("HT_GroundOut"):
        return False
    p = nt.nodes["Principled BSDF"]
    N = nt.nodes.new
    tc = N("ShaderNodeTexCoord")
    mg, mt = N("ShaderNodeMapping"), N("ShaderNodeMapping")
    mg.inputs["Scale"].default_value = (1 / 368.0, 1 / 368.0, 1.0)
    mg.inputs["Location"].default_value = (0.5, 0.5, 0.0)
    mt.inputs["Scale"].default_value = (1 / 8.0, 1 / 8.0, 1.0)
    gi, ti = N("ShaderNodeTexImage"), N("ShaderNodeTexImage")
    gi.image, ti.image = gimg, simg
    gi.extension, ti.extension = "EXTEND", "REPEAT"
    nt.links.new(tc.outputs["Object"], mg.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], mt.inputs["Vector"])
    nt.links.new(mg.outputs["Vector"], gi.inputs["Vector"])
    nt.links.new(mt.outputs["Vector"], ti.inputs["Vector"])
    fac = N("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    fac.inputs[1].default_value = 0.7  # Transparency 0.3 in the game
    nt.links.new(ti.outputs["Alpha"], fac.inputs[0])
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(fac.outputs[0], mx.inputs["Factor"])
    nt.links.new(gi.outputs["Color"], mx.inputs["A"])
    nt.links.new(ti.outputs["Color"], mx.inputs["B"])
    out = N("ShaderNodeVectorMath")
    out.name, out.operation = "HT_GroundOut", "SCALE"
    out.inputs["Scale"].default_value = 1.0
    nt.links.new([o_ for o_ in mx.outputs if o_.type == "RGBA"][0], out.inputs[0])
    nt.links.new(out.outputs[0], p.inputs["Base Color"])
    return True


def studs(o, img):
    nt = o.active_material.node_tree
    if nt.nodes.get("HT_Studs"):
        return False
    p = nt.nodes["Principled BSDF"]
    src = nt.nodes.get("HT_GroundOut")
    if src is None:
        src = nt.nodes.new("ShaderNodeRGB")
        src.outputs[0].default_value = tuple(p.inputs["Base Color"].default_value)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 8, 1 / 8, 1 / 8)  # the image holds 8 x 8 squares
    st = nt.nodes.new("ShaderNodeTexImage")
    st.name, st.image, st.extension = "HT_Studs", img, "REPEAT"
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
    nt.links.new(src.outputs[0], mix.inputs["A"])
    nt.links.new(mul.outputs[0], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    return True


gimg = bpy.data.images.load(os.path.join(GROUND, "ground_map.png"), check_existing=True)
simg = bpy.data.images.load(os.path.join(GROUND, "snow_grain.png"), check_existing=True)
for im in (gimg, simg):
    im.reload()
stud_img = bpy.data.images.load(STUDS, check_existing=True)
stud_img.colorspace_settings.name = "Non-Color"
ng = ns = 0
for o in col.objects:
    if "_Floor_" not in o.name or not o.active_material:
        continue
    if not o.name.endswith("_Crack"):
        ng += ground_layers(o, gimg, simg)
    ns += studs(o, stud_img)
result = {"added": len(added), "names": sorted(added), "hidden": hidden, "ground_on": ng, "studs_on": ns}
