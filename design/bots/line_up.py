"""The exported pieces (out/*.glb, with their baked textures) on R6 bodies, to check them as the game gets them.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/bots/line_up.py

line_up.png: front, then back, then with the arms straight up (nothing on a head may pass through an arm).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PIECES = json.load(open(os.path.join(OUT, "pieces.json"), encoding="utf-8"))
SHIRTS = ["D9303E", "2F5FE0", "8A46D8", "F0489A", "F5701A", "FFD91A", "2B2E3A", "12B5C0"]
SKIN = ["F2C9A0", "8D5A3B", "E0A878", "5C3A28", "F6D7B8", "B97A50", "C98F63", "74462F"]
CAST = ["Bot_Rook", "Bot_Spike", "Bot_Dock", "Bot_Granite", "Bot_Hush", "Bot_Cloud", "Bot_Ace", "Bot_Champ"]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
made = {}


def mat(hexa):
    if hexa not in made:
        m = bpy.data.materials.new(hexa)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        nodes.clear()
        out, emit = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeEmission")
        emit.inputs[0].default_value = [
            (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
            for c in (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))] + [1]
        m.node_tree.links.new(emit.outputs[0], out.inputs[0])
        made[hexa] = m
    return made[hexa]


def box(size, at, hexa, parent, turn=None, pivot=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.06, 2
    o.data.materials.append(mat(hexa))
    m = Matrix.Translation(at)
    if turn:
        p = Vector(pivot)
        m = Matrix.Translation(p) @ Euler([math.radians(t) for t in turn]).to_matrix().to_4x4() @ Matrix.Translation(-p) @ m
    o.matrix_world = parent @ m
    return o


def piece(name, parent, centre):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    for m in new.data.materials:  # the texture alone, unlit
        nodes = m.node_tree.nodes
        tex = next(n for n in nodes if n.type == "TEX_IMAGE")
        out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        emit = nodes.new("ShaderNodeEmission")
        m.node_tree.links.new(tex.outputs[0], emit.inputs[0])
        m.node_tree.links.new(emit.outputs[0], out.inputs[0])
    # the same numbers the game uses: the box's centre on the body part, and the box's height to stand it on its floor
    at, size = PIECES[name]["at"], PIECES[name]["size"]
    new.parent = None
    new.matrix_world = parent @ Matrix.Translation(Vector(centre) + Vector((-at[0], at[2], at[1] - size[1] / 2)))


def fighter(index, at, turn=0, up=False):
    parent = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    shirt, skin = SHIRTS[index], SKIN[index]
    dark = "".join(f"{int(int(shirt[i:i + 2], 16) * 0.45):02X}" for i in (0, 2, 4))
    for side in (-1, 1):
        box((0.97, 0.97, 2), (side * 0.5, 0, 1), dark, parent)
        arm = {"turn": (180, 0, 0), "pivot": (side * 1.5, 0, 3.5)} if up else {}
        box((0.97, 0.97, 2), (side * 1.5, 0, 3), skin, parent, **arm)
        box((1.14, 1.14, 1.0), (side * 1.5, 0, 2.35), "D8202C", parent, **arm)
    box((2, 0.98, 2), (0, 0, 3), shirt, parent)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.62, depth=1.2, vertices=32)
    head = bpy.context.object
    b = head.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.2, 3
    head.data.materials.append(mat(skin))
    head.matrix_world = parent @ Matrix.Translation((0, 0, 4.5))
    for side in (-1, 1):
        box((0.1, 0.05, 0.2), (side * 0.2, -0.62, 4.6), "1B1B22", parent)
    piece("Bot_Trim", parent, (0, 0, 3))
    piece(CAST[index], parent, (0, 0, 4.5))
    if CAST[index] == "Bot_Champ":
        piece("Bot_Belt", parent, (0, 0, 3))


for i in range(8):
    fighter(i, (i * 4.9, 0, 18), 20)
    fighter(i, (i * 4.9, 0, 9.3), 200)
    fighter(i, (i * 4.9, 0, 0), 20, up=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.045, 0.056, 0.095, 1)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
scene.collection.objects.link(cam)
cam.data.type, cam.data.ortho_scale = "ORTHO", 41
cam.location = (17.15, -60, 20)
cam.rotation_euler = (Vector((17.15, 0, 12.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 2000, 1330
scene.render.use_freestyle = True
bpy.context.view_layer.freestyle_settings.crease_angle = math.radians(120)
scene.render.filepath = os.path.join(HERE, "line_up.png")
bpy.ops.render.render(write_still=True)
print("rendered", sys.argv[0])
