"""The Quarry's LIVE Blender preview for the owner (map2-2, 2026-11-26). Run INSIDE his open Blender (the MCP's
execute_blender_code: `exec(open(<this file>).read())`) after opening `<build>/quarry_design.blend` (quarry.py --dry):

  - studs on the floor tiles (Map 1's preview method: colour x (0.45 + 0.55 x his stud texture), one square a stud);
  - the derrick at work: the boom, its ropes and block swing round the mast, 25 degrees each way, 16 s a swing
    (owner 2026-11-26: "maybe make the crain move"; the windmill rule: noticeable, never slow);
  - his light pick A, golden afternoon: a low warm sun and the sky blue overhead to a peach horizon;
  - the viewport through D_Fighter (a fighter behind the south spawn), Rendered, playing.

Safe to run twice. Never saves the file (the build's blend stays as quarry.py wrote it unless he saves).
"""
import json
import math
import os

import bpy
from mathutils import Vector

BUILD = os.path.dirname(bpy.data.filepath)
STUDS = os.path.abspath(os.path.join(BUILD, "..", "..", "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))
SWING_DEG, SWING_S = 25.0, 16.0

# THE SKY NEVER SPLITS (owner 2026-11-20 and again 2026-11-26: "you can still transition from one color to another
# smoothly, but it should NEVER be a direct split"): one eased gradient, pale warm at the horizon through pale blue
# to blue overhead, the horizon's pale carried on below it (Map 1's sky). The first preview ramp blended LINEARLY
# through a muddy grey stop 8 degrees up, which read as a peach band, a grey stripe, then blue.
SKY_STOPS = ((0.0, (250, 218, 180)), (0.22, (196, 208, 224)), (0.7, (88, 146, 212)))


def smooth_sky(world):
    ramp = next((nd for nd in world.node_tree.nodes if nd.bl_idname == "ShaderNodeValToRGB"), None)
    if ramp is None:
        return False
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = SKY_STOPS[0][0]
    cr.elements[0].color = tuple((v / 255.0) ** 2.2 for v in SKY_STOPS[0][1]) + (1.0,)
    for pos, c in SKY_STOPS[1:]:
        e = cr.elements.new(pos)
        e.color = tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)
    return True


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


GROUND = globals().get("GROUND_DIR") or os.path.normpath(os.path.join(BUILD, "..", "quarry_ground"))


def ground():
    """Map 1's layers on Map 2's flags and sand (map2-11): the painted ground map (368 studs, its middle on the
    arena's centre) and the stone grain tile (8 studs, 30% clear) over it; the studs go on top (studs())."""
    gp, sp_ = os.path.join(GROUND, "ground_map.png"), os.path.join(GROUND, "stone_grain.png")
    if not (os.path.exists(gp) and os.path.exists(sp_)):
        return 0
    gimg, simg = bpy.data.images.load(gp, check_existing=True), bpy.data.images.load(sp_, check_existing=True)
    n = 0
    for o in bpy.data.objects:
        if not any(t in o.name for t in ("_Floor_Stone", "_Floor_Sand")) or not o.active_material:
            continue
        nt = o.active_material.node_tree
        if nt.nodes.get("HT_GroundOut"):
            continue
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
        n += 1
    return n


def studs():
    img = bpy.data.images.load(STUDS, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    n = 0
    for o in bpy.data.objects:
        if "_Floor_" not in o.name or not o.active_material:
            continue
        nt = o.active_material.node_tree
        if nt.nodes.get("HT_Studs"):
            continue
        p = nt.nodes["Principled BSDF"]
        col = nt.nodes.get("HT_GroundOut") or next((nd for nd in nt.nodes if nd.bl_idname == "ShaderNodeTexImage"), None)
        if col is None:  # map2-6: the floor is flat-colour meshes; studs multiply its one colour
            col = nt.nodes.new("ShaderNodeRGB")
            col.outputs[0].default_value = tuple(p.inputs["Base Color"].default_value)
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
        nt.links.new(col.outputs[0], mix.inputs["A"])
        nt.links.new(mul.outputs[0], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
        n += 1
    return n


def _fcurves(action):
    if getattr(action, "layers", None):
        return [c for lay in action.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(action.fcurves)


def swing():
    sc = bpy.context.scene
    mast = json.load(open(os.path.join(BUILD, "landmarks.json"), encoding="utf-8"))["derrick"]["mast"]
    e = bpy.data.objects.get("DerrickSwing") or bpy.data.objects.new("DerrickSwing", None)
    if e.name not in sc.collection.objects:
        sc.collection.objects.link(e)
    e.location = Vector((mast[0], -mast[2], mast[1]))
    e.empty_display_size = 40
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if "DerrickBoom" in o.name and o.parent != e]:
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_parent_inverse = e.matrix_world.inverted()
        o.matrix_world = mw
    sc.render.fps = 24
    T = int(SWING_S * 24)
    sc.frame_start, sc.frame_end = 1, T
    a = math.radians(SWING_DEG)
    e.animation_data_clear()
    for f, v in ((1, -a), (1 + T // 2, a), (1 + T, -a)):
        e.rotation_euler = (0.0, 0.0, v)
        e.keyframe_insert("rotation_euler", index=2, frame=f)
    for fc in _fcurves(e.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = "SINE", "EASE_IN_OUT"
        if not fc.modifiers:
            fc.modifiers.new("CYCLES")
    return [round(v, 1) for v in e.location]


def golden():
    sun = bpy.data.objects["Sun"]
    sun.data.color, sun.data.energy = (1.0, 0.80, 0.58), 5.0
    sun.rotation_euler = (math.radians(66.0), 0.0, sun.rotation_euler[2])
    smooth_sky(bpy.context.scene.world)


def viewport():
    sc = bpy.context.scene
    want = globals().get("PREVIEW_CAMERA", "D_Fighter")  # the design scene names it D_Fighter, the paint build Fighter
    sc.camera = bpy.data.objects.get(want) or bpy.data.objects.get(want.replace("D_", "")) or next(o for o in bpy.data.objects if o.type == "CAMERA")
    sc.render.engine = "BLENDER_EEVEE"
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.shading.type = "RENDERED"
            sp.clip_end = 20000
            sp.region_3d.view_perspective = "CAMERA"
            region = next(r for r in area.regions if r.type == "WINDOW")
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.view3d.view_center_camera()
                if not bpy.context.screen.is_animation_playing:
                    bpy.ops.screen.animation_play()
            return f"rendered, {sc.camera.name}, playing"
    return "no 3D view"


result = {"ground": ground(), "studs": studs(), "mast": swing(), "view": (golden(), viewport())[1]}
