"""Bot looks, the picture board for the owner's review (design/bots/plan.md). Concept figures, not game models.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/bots/cast_board.py

Two pictures: cast.png (the eight fighters side by side) and floors.png (the same eight, small, on each map's floor
colour, to see whether they still read). An R6 body: legs 0-2, torso 2-4, head 4-5.25, facing -Y.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))

SKIN = ["F2C9A0", "8D5A3B", "E0A878", "5C3A28", "F6D7B8", "B97A50", "C98F63", "74462F"]
# Shirt colours: none close to a map's floor (measured below).
SHIRTS = {
    "crimson": "D9303E", "cobalt": "2F5FE0", "violet": "8A46D8", "pink": "F0489A",
    "orange": "F5701A", "lemon": "FFD91A", "charcoal": "2B2E3A", "turquoise": "12B5C0",
}
FLOORS = {"Grassy Plains": "568045", "Quarry": "8E959E", "Snow": "C4CCD8", "Castle": "907A5B"}
RED, WHITE, GOLD = "D8202C", "F4F1EA", "F2B632"
CAST = ["ROOK", "SPIKE", "DOCK", "GRANITE", "HUSH", "CLOUD", "ACE", "CHAMP"]


def rgb(hexa):
    return [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lab(hexa):
    r, g, b = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb(hexa)]
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    f = [(v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116) for v in xyz]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def apart(a, b):
    return math.dist(lab(a), lab(b))


mats = {}


def mat(hexa):
    if hexa not in mats:
        m = bpy.data.materials.new(hexa)
        m.diffuse_color = (*[(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb(hexa)], 1)
        mats[hexa] = m
    return mats[hexa]


def finish(o, hexa, bevel=0.0):
    o.data.materials.clear()
    o.data.materials.append(mat(hexa))
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 3
    return o


def box(size, at, hexa, bevel=0.06, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=[math.radians(t) for t in turn])
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, hexa, bevel)


def ball(size, at, hexa, half=False):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=32, ring_count=16, location=at)
    o = bpy.context.object
    if half:  # the upper half only
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    o.scale = size
    bpy.ops.object.shade_smooth()
    return finish(o, hexa)


def tube(radius, height, at, hexa, sides=40, bevel=0.12):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=height, location=at, vertices=sides)
    o = finish(bpy.context.object, hexa, bevel)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return o


def darker(hexa, share):
    return "".join(f"{int(c * 255 * (1 - share)):02X}" for c in rgb(hexa))


def fighter(index, x, y, shirt, skin, s=None):
    """One of the eight. The body is the same for all; only the head (and Champ's belt) differs."""
    before = set(bpy.data.objects)
    legs = darker(shirt, 0.55)
    for side in (-1, 1):
        box((0.97, 0.97, 2), (x + side * 0.5, y, 1), legs)
        box((0.97, 0.97, 1.95), (x + side * 1.53, y, 3.02), skin)
        box((1.14, 1.14, 0.95), (x + side * 1.53, y, 2.35), RED, 0.1)  # the glove the Boxer kit already has
        box((1.16, 1.16, 0.2), (x + side * 1.53, y, 2.92), WHITE, 0.04)
    box((2, 0.98, 1.75), (x, y, 3.12), shirt)
    box((2.04, 1.02, 0.28), (x, y, 2.14), WHITE, 0.04)  # waistband: the light line between shirt and shorts
    box((0.95, 0.06, 0.95), (x, y - 0.5, 3.25), WHITE, 0.02)  # the chest's bright square
    tube(0.62, 1.2, (x, y, 4.62), skin, bevel=0.22)
    for side in (-1, 1):
        box((0.11, 0.06, 0.22), (x + side * 0.2, y - 0.61, 4.72), "1B1B22", 0.02)
    box((0.34, 0.06, 0.07), (x, y - 0.61, 4.4), "1B1B22", 0.02)

    if index == 0:  # ROOK: the sparring headguard
        box((1.5, 1.0, 0.36), (x, y + 0.16, 5.2), WHITE, 0.12)
        box((1.5, 0.34, 1.2), (x, y + 0.58, 4.72), WHITE, 0.12)
        for side in (-1, 1):
            box((0.28, 1.05, 0.95), (x + side * 0.68, y + 0.1, 4.62), WHITE, 0.1)
        box((1.5, 0.28, 0.32), (x, y - 0.52, 5.12), WHITE, 0.1)
    elif index == 1:  # SPIKE: three big spikes fanned across the head, the same from any side
        for lean, tall in ((-38, 1.15), (0, 1.5), (38, 1.15)):
            a = math.radians(lean)
            bpy.ops.mesh.primitive_cone_add(radius1=0.42, radius2=0.04, depth=tall, vertices=24,
                                            location=(x + math.sin(a) * (0.35 + tall / 2), y, 4.85 + math.cos(a) * (0.35 + tall / 2)),
                                            rotation=(0, a, 0))
            finish(bpy.context.object, "F2B632", 0.03)
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    elif index == 2:  # DOCK: the beanie
        ball((1.5, 1.5, 1.5), (x, y, 4.95), "3A4152", half=True)
        tube(0.76, 0.34, (x, y, 5.0), darker("3A4152", 0.3), bevel=0.08)
    elif index == 3:  # GRANITE: bald, with a slab of a beard
        box((1.3, 0.6, 0.95), (x, y - 0.46, 4.1), "D96A22", 0.14)
        box((0.34, 0.06, 0.07), (x, y - 0.78, 4.38), "1B1B22", 0.02)
    elif index == 4:  # HUSH: the hood up
        ball((1.85, 1.75, 1.95), (x, y + 0.2, 4.72), shirt)
        ball((1.3, 1.0, 1.4), (x, y - 0.5, 4.66), "14151C")
        box((0.12, 0.06, 0.16), (x - 0.2, y - 1.0, 4.72), WHITE, 0.02)
        box((0.12, 0.06, 0.16), (x + 0.2, y - 1.0, 4.72), WHITE, 0.02)
    elif index == 5:  # CLOUD: a huge round head of hair
        for dx, dy, dz, r in ((0, 0.2, 0.55, 1.7), (-0.62, 0.1, 0.25, 1.15), (0.62, 0.1, 0.25, 1.15), (0, 0.5, 0.1, 1.4)):
            ball((r, r, r), (x + dx, y + dy, 4.95 + dz), "F7B7D6")
    elif index == 6:  # ACE: a headband, its tails flying
        tube(0.68, 0.26, (x, y, 4.98), WHITE, bevel=0.05)
        ball((1.28, 1.28, 0.8), (x, y, 5.08), "2A1B14", half=True)
        box((1.5, 0.1, 0.26), (x + 1.15, y + 0.45, 5.1), WHITE, 0.03, (0, -18, 0))
        box((1.2, 0.1, 0.24), (x + 1.0, y + 0.5, 4.72), WHITE, 0.03, (0, 14, 0))
    elif index == 7:  # CHAMP: a flat top and the big gold belt
        box((1.26, 1.26, 0.62), (x, y, 5.42), "2A1B14", 0.1)
        box((2.1, 1.1, 0.42), (x, y, 2.2), "1B1B22", 0.05)
        tube(0.56, 0.2, (x, y - 0.6, 2.22), GOLD, bevel=0.05).rotation_euler = (math.pi / 2, 0, 0)
    new = [o for o in bpy.data.objects if o not in before]
    return new


def word(text, at, size, hexa, turn=(90, 0, 0)):
    bpy.ops.object.text_add(location=at, rotation=[math.radians(t) for t in turn])
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x = text, size, "CENTER"
    o.data.extrude = 0.01
    o.data.materials.append(mat(hexa))
    return o


def render(name, width, height, back):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    d = scene.display.shading
    d.light, d.color_type = "FLAT", "MATERIAL"  # the colours as they are: the game's sun is bright
    d.show_shadows, d.shadow_intensity = True, 0.25
    d.show_cavity, d.cavity_type = True, "BOTH"
    d.show_object_outline = True
    d.object_outline_color = (0.07, 0.07, 0.1)
    scene.display.render_aa = "16"
    scene.view_settings.view_transform = "Standard"
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.world.color = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb(back)]
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = os.path.join(HERE, name)
    bpy.ops.render.render(write_still=True)


def camera(at, look, lens=None, ortho=None):
    from mathutils import Vector
    cam = bpy.data.cameras.new("c")
    o = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    else:
        cam.lens = lens
    bpy.context.scene.camera = o


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


print("how far each shirt is from its CLOSEST floor (over about 35 reads at a glance):")
for name, hexa in SHIRTS.items():
    floor = min(FLOORS, key=lambda f: apart(hexa, FLOORS[f]))
    print(f"  {name:10s} {apart(hexa, FLOORS[floor]):5.0f}  ({floor})")
for name, hexa in {"old green": "38A878", "old gold": "EEBA3C", "old sky": "60C4DC"}.items():
    floor = min(FLOORS, key=lambda f: apart(hexa, FLOORS[f]))
    print(f"  {name:10s} {apart(hexa, FLOORS[floor]):5.0f}  ({floor})")

shirts = list(SHIRTS.values())
clear()
for i, who in enumerate(CAST):
    x = i * 4.9
    fighter(i, x, 0, shirts[i], SKIN[i])
    word(who, (x, -0.9, -1.1), 0.8, WHITE)
camera((17.15, -60, 12), (17.15, 0, 2.3), ortho=40)
render("cast.png", 2000, 520, "3A4256")

clear()
for f, (floor, hexa) in enumerate(FLOORS.items()):
    ox, oy = (f % 2) * 46, -(f // 2) * 30
    box((44, 28, 0.2), (ox, oy, -0.1), hexa, 0)
    for i in range(12):
        # twelve of a round's bots: shapes and colours step at different rates, so no two match and none look like teams
        look, shirt = i % 8, (i * 3 + i // 8) % 8
        fighter(look, ox - 17 + (i % 6) * 6.8, oy + (5 if i < 6 else -5) + (i % 2) * 1.6, shirts[shirt], SKIN[(i * 5) % 8])
    word(floor.upper(), (ox, oy - 13.2, 0.3), 1.9, WHITE, (35, 0, 0))
camera((23, -100, 78), (23, -17, 0), ortho=94)
render("floors.png", 1800, 900, "262A36")
print("rendered")
