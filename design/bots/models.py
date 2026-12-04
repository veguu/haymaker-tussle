"""The bots' head pieces, belt and trim (design/bots/plan.md), agreed by the owner 2026-12-03.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/bots/models.py -- [piece ...]

Every piece is modelled in the space of the body part it is worn on (its centre at 0, facing -Y), then moved so its
bounding box is centred with its bottom at z = 0, as the game places a MeshPart. Where that box's centre sits on the body
is written to out/pieces.json; Config/BotLooks carries the same numbers. Grey models: every colour is in the baked texture.
One shape per fighter (the owner's glove rule: two visible shapes and nothing else).
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kits"))
import kit_model_tools as tools  # noqa: E402

tools.OUT = os.path.join(HERE, "out")
tools.SIZE = 512
WHITE, INK, GOLD = "F4F1EA", "1B1B22", "F2B632"
SHIRTS = {
    "Crimson": "D9303E", "Cobalt": "2F5FE0", "Violet": "8A46D8", "Pink": "F0489A",
    "Orange": "F5701A", "Lemon": "FFD91A", "Charcoal": "2B2E3A", "Turquoise": "12B5C0",
}


def linear(hexa):
    out = []
    for i in (0, 2, 4):
        c = int(hexa[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)


def look(hexa):
    """A flat colour for the bake, a touch darker underneath so a round shape keeps its form without any light."""
    name = "L" + hexa
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    links.new(emit.outputs[0], out.inputs["Surface"])
    geo = nodes.new("ShaderNodeNewGeometry")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geo.outputs["Normal"], sep.inputs[0])
    shade = nodes.new("ShaderNodeMapRange")
    shade.inputs["From Min"].default_value, shade.inputs["From Max"].default_value = -1.0, 0.4
    shade.inputs["To Min"].default_value, shade.inputs["To Max"].default_value = 0.8, 1.0
    links.new(sep.outputs["Z"], shade.inputs["Value"])
    mix = nodes.new("ShaderNodeVectorMath")
    mix.operation = "SCALE"
    mix.inputs[0].default_value = linear(hexa)[:3]
    links.new(shade.outputs[0], mix.inputs["Scale"])
    links.new(mix.outputs[0], emit.inputs["Color"])
    return m


def own(ob, hexa):
    ob.data.materials.clear()
    ob.data.materials.append(look(hexa))
    return ob


def box(size, at, hexa, bevel=0.06, turn=(0, 0, 0), segments=2):
    ob = tools.rounded_box("p", size, at, bevel, segments)
    ob.rotation_euler = [math.radians(t) for t in turn]
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return own(ob, hexa)


def ball(size, at, hexa, detail=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=0.5, location=at)
    ob = bpy.context.active_object
    ob.scale = size
    bpy.ops.object.shade_smooth()
    return own(ob, hexa)


def ring(points, hexa, sides=28):
    """A round closed skin: `points` are (radius, z) from the bottom up."""
    rings = [[(r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides), z) for i in range(sides)]
             for r, z in points]
    ob = tools.loft("p", rings)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return own(ob, hexa)


def cone(at, lean, tall, hexa, radius=0.42, sides=18):
    a = math.radians(lean)
    bpy.ops.mesh.primitive_cone_add(radius1=radius, radius2=0.03, depth=tall, vertices=sides,
                                    location=(at[0] + math.sin(a) * tall / 2, at[1], at[2] + math.cos(a) * tall / 2),
                                    rotation=(0, a, 0))
    ob = bpy.context.active_object
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return own(ob, hexa)


# ---- the pieces. The R6 head is about 1.24 wide and 1.2 tall, its centre at 0; the torso is 2 x 1 x 2 (z up).

def rook():
    white = "D8202C"  # red like his gloves: white melted into the snow map (seen in the game)
    return [
        box((1.62, 1.42, 0.34), (0, 0.06, 0.66), white, 0.12),  # the crown
        box((1.62, 0.3, 1.2), (0, 0.66, 0.12), white, 0.12),  # the back
        box((0.3, 1.2, 1.02), (-0.74, 0.1, 0.08), white, 0.11),
        box((0.3, 1.2, 1.02), (0.74, 0.1, 0.08), white, 0.11),
        box((1.56, 0.3, 0.3), (0, -0.62, 0.52), white, 0.11),  # the brow bar
    ]


def spike():
    return [cone((0.0, 0, 0.42), 0, 1.55, GOLD), cone((-0.26, 0, 0.36), -36, 1.2, GOLD),
            cone((0.26, 0, 0.36), 36, 1.2, GOLD)]


def dock():
    return [ring([(0.74, 0.34), (0.76, 0.44), (0.74, 0.69), (0.6, 1.0), (0.34, 1.18), (0.1, 1.23)], "3A4152"),
            ring([(0.76, 0.27), (0.85, 0.32), (0.85, 0.56), (0.76, 0.61)], "252B38")]


def granite():
    ginger = "D96A22"
    return [
        box((1.5, 1.0, 0.72), (0, -0.2, -0.38), ginger, 0.2, segments=3),  # ear to ear, so it shows from behind too
        box((0.98, 0.42, 0.5), (0, -0.68, -0.74), ginger, 0.16, segments=3),  # and down over the chest
        box((0.36, 0.06, 0.07), (0, -0.71, -0.26), INK, 0.015, segments=1),
    ]


def hush(colour="Orange"):
    return [
        ball((1.84, 1.78, 1.96), (0, 0.16, 0.12), SHIRTS[colour]),
        ball((1.2, 0.9, 1.3), (0, -0.44, 0.04), "14151C"),
        box((0.14, 0.07, 0.19), (-0.21, -0.86, 0.12), WHITE, 0.02, segments=1),
        box((0.14, 0.07, 0.19), (0.21, -0.86, 0.12), WHITE, 0.02, segments=1),
    ]


def cloud():
    pink = "F7B7D6"
    # tall, not wide: an arm raised straight up starts 1 stud from the middle
    return [ball((1.72, 1.7, 1.8), (0, 0.16, 1.16), pink), ball((1.02, 1.1, 1.12), (-0.48, 0.06, 0.66), pink),
            ball((1.02, 1.1, 1.12), (0.48, 0.06, 0.66), pink), ball((1.4, 1.1, 1.3), (0, 0.52, 0.52), pink)]


def ace():
    hair, band = "2A1B14", "2F5FE0"  # a blue band: a white one was lost on the snow map
    return [ring([(0.66, 0.3), (0.68, 0.42), (0.6, 0.66), (0.4, 0.8), (0.1, 0.85)], hair),
            ring([(0.66, 0.14), (0.72, 0.18), (0.72, 0.36), (0.66, 0.4)], band),
            # the tails blow up over his shoulder: seen from the front, and clear of a raised arm
            box((0.3, 0.1, 1.75), (0.3, 0.72, 1.02), band, 0.03, (-12, 20, 0), 1),
            box((0.27, 0.1, 1.25), (0.02, 0.74, 0.9), band, 0.03, (-12, -16, 0), 1)]


def champ():
    return [box((1.32, 1.3, 0.74), (0, 0.02, 0.86), "2A1B14", 0.12)]


def belt():
    disc = ring([(0.1, -0.12), (0.5, -0.12), (0.6, -0.06), (0.6, 0.06), (0.5, 0.12), (0.1, 0.12)], GOLD, 30)
    disc.rotation_euler = (math.pi / 2, 0, 0)
    disc.location = (0, -0.62, -0.78)
    return [box((2.12, 1.12, 0.42), (0, 0, -0.78), INK, 0.05), disc]


def trim():
    return [box((2.06, 1.06, 0.24), (0, 0, -0.84), WHITE, 0.04, segments=1),
            box((0.94, 0.07, 0.94), (0, -0.5, 0.24), WHITE, 0.02, segments=1)]


# name: (its maker, the body part it is worn on, most triangles)
PIECES = {
    "Bot_Rook": (rook, "Head", 1300), "Bot_Spike": (spike, "Head", 500), "Bot_Dock": (dock, "Head", 900),
    "Bot_Granite": (granite, "Head", 1400), "Bot_Cloud": (cloud, "Head", 5200), "Bot_Ace": (ace, "Head", 1300),
    "Bot_Champ": (champ, "Head", 320), "Bot_Belt": (belt, "Torso", 900), "Bot_Trim": (trim, "Torso", 400),
    "Bot_Hush": (hush, "Head", 2800),
}


def build(name, maker, body, budget):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world = bpy.data.worlds.new("w")
    ob = tools.join(maker(), name)
    ob.data.name = name
    xs, ys, zs = ([v.co[i] for v in ob.data.vertices] for i in range(3))
    centre = [(max(a) + min(a)) / 2 for a in (xs, ys, zs)]
    size = [max(a) - min(a) for a in (xs, ys, zs)]
    tools.centre_on_floor(ob)
    tools.model_report(ob, budget, sum(1 for _ in maker_shells(ob)))
    looks = [m for m in ob.data.materials]
    tools.bake(ob, looks, name, roughness=0.6, split_materials=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    glb = os.path.join(tools.OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_apply=True, export_yup=True,
                              export_vertex_color="NONE", export_materials="EXPORT")
    tools.glb_report(glb)
    # In the game (x right, y up, the front at -z): the box's centre on the part it is worn on, and its size.
    return {"on": body, "at": [round(-centre[0], 3), round(centre[2], 3), round(centre[1], 3)],
            "size": [round(size[0], 3), round(size[2], 3), round(size[1], 3)]}


def maker_shells(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen = set()
    for v in bm.verts:
        if v.index in seen:
            continue
        yield v.index
        stack = [v]
        while stack:
            w = stack.pop()
            if w.index not in seen:
                seen.add(w.index)
                stack.extend(e.other_vert(w) for e in w.link_edges)
    bm.free()


def main():
    os.makedirs(tools.OUT, exist_ok=True)
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    path = os.path.join(tools.OUT, "pieces.json")
    pieces = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    for name, (maker, body, budget) in PIECES.items():
        if wanted and name not in wanted:
            continue
        pieces[name] = build(name, maker, body, budget)
        if name == "Bot_Hush":  # his hood is the shirt's colour: the same model, one texture for each
            for colour in SHIRTS:
                build("Bot_Hush", lambda c=colour: hush(c), body, budget)
                os.replace(os.path.join(tools.OUT, "Bot_Hush.png"), os.path.join(tools.OUT, f"Bot_Hush_{colour}.png"))
            build(name, maker, body, budget)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(pieces, handle, indent=1)
    for name, piece in pieces.items():
        print("PIECE", name, piece)


main()
