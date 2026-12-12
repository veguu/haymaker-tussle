"""The Dragon's ring-out finisher (design/ringout_vfx_plan.md, the Dragon section; agreed by the owner 2026-12-11:
"Yes, Dragon first"): a spirit dragon's head forms out of a smoke burst under the fallen fighter, strikes up and
closes its jaws on them, climbs into view above the arena's rim, swallows, and throws its head back to breathe a
column of fire. Made and keyed here, in Blender; the game only plays what is baked.

Run headless from the repository root, with Blender 5.3:
    blender.exe -b --factory-startup --python design/ringout/dragon_finisher.py -- [stills]

What it writes:
  design/kits/out/export/DragonHead.glb, DragonJaw.glb, DragonEyes.glb   the meshes, in the kit models' export folder (the one approved for Open Cloud uploads)
  design/kits/out/export/DragonSkin.png                               the head's and jaw's baked texture (1024)
  src/shared/Config/RingOutDragonTrack.luau                          the keyed motion, 60 rows a second
  design/ringout/out/stills/*.png                                    (with "stills") frames to look at
  design/ringout/out/dragon_finisher.blend                           the scene

SPACE. The finisher's ANCHOR: its origin is where the fighter crossed the out line, pushed past the edge
(Core/RingOutFinisher.place); +Y is up; -Z (its look) points flat toward the arena's centre. Roblox axes go to
Blender by M (Roblox (x, y, z) -> Blender (-x, z, y), animations/hand/r6_rig.py), so here the arena lies toward -Y
and Z is up. 1 Blender unit = 1 stud. The arena's floor is 30 studs above the origin (Arena.EliminationDepth) for a
fighter who fell straight through the line.

THE PIECES. Head (skull, snout, brow, horns, whiskers and upper teeth, one mesh; its origin is the jaw's hinge and its
snout points along its own -Y, Blender), Jaw (lower jaw and teeth, origin on the same hinge, opens by turning about
its own X), Eyes (two small balls, glowing gold in the game). Sizes from the reference study: the head is about 10
studs from the back of the skull to the snout, two R6 bodies long, so an open mouth takes a whole fighter.

THE MOTION (seconds from the crossing), keyed pose by pose with Bezier keys:
  0.00  the smoke burst under the fighter (the game's particles); the head is not there yet
  0.10  the head forms in the smoke, 14 studs below, snout up, small, and grows to full size by 0.40
  0.40  it sinks a little and the jaw opens wide (the rear before the strike)
  0.55  the strike: up to the fighter in 0.12 s, jaws open (the snake footage: open during the lunge)
  0.67  the jaws close on the fighter (closed at 0.73); from 0.70 the fighter is held in the mouth
  0.73  the climb: up past the rim to about 28 studs above the floor by 1.40, slowing as it goes
  1.40  the head turns its face toward the arena, 1.40 to 1.65
  1.65  the gulp: the jaw opens a little and snaps shut; the fighter is gone at 1.72
  1.95  the head throws itself back, snout to the sky, and opens its jaws: the fire column 2.05 to 2.55 (game)
  2.55  it sinks back and fades into smoke by 2.95
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

REPO = r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle"
OUT = os.path.join(REPO, "design", "ringout", "out")
EXPORT = os.path.join(REPO, "design", "kits", "out", "export")  # approved for Open Cloud uploads
STILLS = os.path.join(OUT, "stills")
TRACK = os.path.join(REPO, "src", "shared", "Config", "RingOutDragonTrack.luau")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox <-> Blender (its own inverse)
FPS = 100
LENGTH = 2.95
FLOOR = 30.0  # the arena's floor above the anchor, studs
BIG = 1.8  # the head's size in play: about 20 studs long, four fighters (the reference's dragon dwarfs its caster)

# the Dragon palette (src/client/Fx/Kits/KitM1Sets.luau, Sets.Dragon)
def rgb(r, g, b):
    return (r / 255) ** 2.2, (g / 255) ** 2.2, (b / 255) ** 2.2, 1.0


GREEN = rgb(40, 180, 110)  # mid
INK = rgb(15, 35, 25)  # dark
DEEP = rgb(25, 70, 45)  # deep
GOLD = rgb(255, 170, 60)  # light
HOT = rgb(255, 235, 170)  # hot
WHITE = rgb(250, 250, 245)


def frame_of(seconds):
    return int(round(seconds * FPS))


# ---------------------------------------------------------------- modelling


def blob_mesh(name, balls, extra=(), voxel=0.14, smooth=8, keep_tris=3500):
    """One solid organic mesh: ellipsoids (centre, radii) and any extra meshes merged by a voxel remesh into a single
    closed surface, smoothed, then decimated to about `keep_tris` triangles."""
    parts = []
    for i, (centre, radii) in enumerate(balls):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
        bmesh.ops.scale(bm, vec=radii, verts=bm.verts)
        bmesh.ops.translate(bm, vec=centre, verts=bm.verts)
        mesh = bpy.data.meshes.new(f"{name}_b{i}")
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(f"{name}_b{i}", mesh)
        bpy.context.collection.objects.link(ob)
        parts.append(ob)
    made = join(parts[0], parts[1:] + list(extra))
    made.name = name
    rem = made.modifiers.new("Remesh", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = voxel
    sm = made.modifiers.new("Smooth", "SMOOTH")
    sm.iterations = smooth
    sm.factor = 0.6
    bpy.context.view_layer.objects.active = made
    for mod in list(made.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    tris = sum(len(p.vertices) - 2 for p in made.data.polygons)
    if tris > keep_tris:
        dec = made.modifiers.new("Decimate", "DECIMATE")
        dec.ratio = keep_tris / tris
        bpy.ops.object.modifier_apply(modifier=dec.name)
    return made


def cut_below(ob, z, keep_above=True):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1),
                           clear_inner=keep_above, clear_outer=not keep_above)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(ob.data)
    bm.free()


def cone(name, base, tip, radius, segments=8):
    """A cone from `base` to `tip` (a tooth, a spike)."""
    base, tip = Vector(base), Vector(tip)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    axis = (tip - base)
    length = axis.length
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=0.0, depth=length)
    rot = axis.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((base + tip) / 2) @ rot, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    return ob


def tube(name, points, r0, r1, bevel_res=3):
    """A tapering curved tube through `points` (a horn, a whisker), made as a curve and turned into a mesh."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 1.0
    curve.bevel_resolution = bevel_res
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    n = len(points)
    for i, p in enumerate(points):
        bp = spline.bezier_points[i]
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r0 + (r1 - r0) * (i / (n - 1))
    ob = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    bpy.data.objects.remove(ob)
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    return made


def join(target, others):
    bpy.ops.object.select_all(action="DESELECT")
    for o in others:
        o.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    return target


def set_material(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def skin_material(name, body, ink, under, scale):
    """The dragon's skin: a flat colour with inked scales (Voronoi cell edges), lighter underneath. Emission only, so
    the bake is exactly these colours: the game lights it flat, like the reference's spirit."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = scale
    nt.links.new(coord.outputs["Object"], vor.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "LESS_THAN"
    edge.inputs[1].default_value = 0.022
    nt.links.new(vor.outputs["Distance"], edge.inputs[0])
    # underneath (normal pointing down) goes toward the lighter belly colour
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    belly = nt.nodes.new("ShaderNodeMapRange")
    belly.inputs["From Min"].default_value = -0.2
    belly.inputs["From Max"].default_value = -0.7
    nt.links.new(sep.outputs["Z"], belly.inputs["Value"])
    mix_belly = nt.nodes.new("ShaderNodeMix")
    mix_belly.data_type = "RGBA"
    mix_belly.inputs[6].default_value = body
    mix_belly.inputs[7].default_value = under
    nt.links.new(belly.outputs["Result"], mix_belly.inputs[0])
    mix_ink = nt.nodes.new("ShaderNodeMix")
    mix_ink.data_type = "RGBA"
    nt.links.new(edge.outputs[0], mix_ink.inputs[0])
    nt.links.new(mix_belly.outputs[2], mix_ink.inputs[6])
    mix_ink.inputs[7].default_value = ink
    nt.links.new(mix_ink.outputs[2], emit.inputs["Color"])
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def flat_material(name, colour):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = colour
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def build_head():
    # Blender axes: the snout along -Y, up +Z, the jaw's hinge at the origin.
    # Chunky, like the reference's head: a broad skull, a heavy brow over the eyes, a long square snout with a
    # rounded end and flared nostrils, swept cheeks. All merged into one closed surface.
    balls = [
        ((0, 1.0, 1.6), (2.4, 2.6, 2.0)),  # skull
        ((0, -1.4, 1.35), (2.1, 2.4, 1.45)),  # cheeks into the snout
        ((0, -4.2, 1.15), (1.65, 2.6, 1.15)),  # snout
        ((0, -6.6, 1.15), (1.45, 1.6, 1.1)),  # the snout's end
        ((1.3, -1.1, 2.5), (0.95, 1.8, 0.7)),  # brow ridges
        ((-1.3, -1.1, 2.5), (0.95, 1.8, 0.7)),
        ((0.7, -7.1, 1.9), (0.55, 0.6, 0.45)),  # nostrils
        ((-0.7, -7.1, 1.9), (0.55, 0.6, 0.45)),
        ((2.1, 0.8, 0.9), (0.9, 1.7, 1.0)),  # cheeks
        ((-2.1, 0.8, 0.9), (0.9, 1.7, 1.0)),
        ((0, 3.4, 1.2), (1.6, 1.6, 1.4)),  # back of the head, into the neck's smoke
    ]
    head = blob_mesh("Head", balls)
    cut_below(head, 0.3)
    parts = []
    for side in (1, -1):
        # two swept horns, the reference's crown, kept short so the head reads as a head and not a bush of spikes
        parts.append(tube(f"Horn{side}", [(1.2 * side, 1.6, 3.1), (1.8 * side, 3.4, 3.9), (2.1 * side, 5.2, 4.9)],
                          0.5, 0.05))
        parts.append(tube(f"Whisker{side}", [(1.2 * side, -6.6, 1.3), (2.6 * side, -6.2, 0.7), (3.5 * side, -4.4, 0.9),
                                             (3.9 * side, -2.6, 0.4), (4.5 * side, -1.2, -0.2)], 0.17, 0.04))
        parts.append(tube(f"Frill{side}", [(2.6 * side, 1.4, 0.9), (3.5 * side, 2.6, 0.7), (4.2 * side, 3.7, 1.1)],
                          0.4, 0.05))
    for i, (y, z, h) in enumerate([(3.0, 3.0, 1.3), (4.0, 2.4, 1.0)]):  # the mane
        parts.append(cone(f"Mane{i}", (0, y, z - 0.3), (0, y + 1.3, z + h), 0.55, 6))
    join(head, parts)
    teeth = []
    for side in (1, -1):
        for i in range(7):
            y = -7.4 + i * 0.95
            x = (0.95 - 0.02 * i if i < 3 else 1.05 + 0.08 * (i - 3)) * side
            long = 1.3 if i == 1 else 0.62
            teeth.append(cone(f"UpTooth{side}{i}", (x, y, 0.42), (x * 0.96, y, 0.42 - long), 0.22, 6))
    tooth_ob = join(teeth[0], teeth[1:])
    tooth_ob.name = "UpperTeeth"
    return head, tooth_ob


def build_jaw():
    balls = [
        ((0, -0.3, -0.35), (1.9, 1.9, 0.95)),
        ((0, -3.4, -0.45), (1.5, 2.8, 0.8)),
        ((0, -6.2, -0.4), (1.25, 1.5, 0.7)),
        ((0, -6.9, -0.9), (0.6, 0.7, 0.6)),  # chin
    ]
    jaw = blob_mesh("Jaw", balls, keep_tris=1500)
    cut_below(jaw, 0.15, keep_above=False)
    spikes = [cone(f"Chin{side}", (0.5 * side, -6.0, -0.8), (0.9 * side, -5.0, -2.2), 0.3, 6) for side in (1, -1)]
    join(jaw, spikes)
    teeth = []
    for side in (1, -1):
        for i in range(6):
            y = -6.9 + i * 0.95
            x = (0.78 + 0.07 * i) * side
            long = 1.1 if i == 0 else 0.55
            teeth.append(cone(f"LowTooth{side}{i}", (x, y, 0.05), (x * 0.96, y, 0.05 + long), 0.2, 6))
    tooth_ob = join(teeth[0], teeth[1:])
    tooth_ob.name = "LowerTeeth"
    return jaw, tooth_ob


def build_eyes():
    made = []
    for side in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.55)
        bmesh.ops.scale(bm, vec=(0.8, 1.25, 0.6), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(1.8 * side, -1.95, 2.0), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Eye{side}")
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(f"Eye{side}", mesh)
        bpy.context.collection.objects.link(ob)
        made.append(ob)
    eyes = join(made[0], made[1:])
    eyes.name = "Eyes"
    return eyes


def uv_and_bake(objects, image_name, size=1024):
    """One texture for the head and the jaw: smart-unwrapped, then each surface's colour baked into it."""
    image = bpy.data.images.new(image_name, size, size)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.device = "CPU"
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in objects:
        for mat in ob.data.materials:
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            mat.node_tree.nodes.active = node
    bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)
    image.filepath_raw = os.path.join(EXPORT, image_name + ".png")
    image.file_format = "PNG"
    image.save()
    return image


# ---------------------------------------------------------------- the R6 stand-in for the fighter


def r6_copy():
    """Plain R6-sized blocks for the fighter, in the falling pose the game's copy keeps (arms up), root at the origin."""
    blocks = [("Torso", (0, 0, 0), (2, 1, 2)), ("Head", (0, 0, 1.6), (1.2, 1.2, 1.2)),
              ("LArm", (1.5, 0, 1.4), (1, 1, 2)), ("RArm", (-1.5, 0, 1.4), (1, 1, 2)),
              ("LLeg", (0.5, 0, -2.0), (1, 1, 2)), ("RLeg", (-0.5, 0, -2.0), (1, 1, 2))]
    pieces = []
    for name, at, size in blocks:
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
        ob = bpy.context.active_object
        ob.scale = size
        ob.name = "Copy" + name
        pieces.append(ob)
    copy = join(pieces[0], pieces[1:])
    copy.name = "Copy"
    set_material(copy, flat_material("CopyGrey", rgb(150, 155, 165)))
    return copy


# ---------------------------------------------------------------- the motion


def rob(x, y, z):
    """A Roblox anchor-space point in Blender."""
    return Vector((-x, z, y))


def key(ob, t, loc=None, rot=None, scale=None):
    f = frame_of(t)
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if rot is not None:
        ob.rotation_euler = [math.radians(a) for a in rot]
        ob.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        ob.scale = (scale, scale, scale)
        ob.keyframe_insert("scale", frame=f)


def key_prop(ob, name, t, value):
    ob[name] = value
    ob.keyframe_insert(f'["{name}"]', frame=frame_of(t))


def animate(head, jaw, copy):
    # rotation_mode YXZ: the roll about the snout (Y) first, then the pitch (X). Snout up, turned on its side so the
    # jaws open across the view from the arena: (-90, 90, 0). Facing the arena, upright: (8, 0, 0).
    UP = (-90, 90, 0)
    LEVEL = (8, 0, 0)  # face toward the arena, tipped a touch down to look at it
    BACK = (-112, 0, 0)  # thrown back past upright, the throat toward the arena
    head.rotation_mode = "YXZ"
    # the hinge sits below and a little out from the fighter, so the open mouth comes up round them
    key(head, 0.00, loc=rob(0, -26, 1.5), rot=UP, scale=0.09)
    key(head, 0.10, loc=rob(0, -25, 1.5), rot=UP, scale=0.54)
    key(head, 0.40, loc=rob(0, -23, 1.3), rot=UP, scale=BIG)
    key(head, 0.55, loc=rob(0, -26.5, 1.6), rot=(-96, 90, 0), scale=BIG)  # the rear: sinks, snout a touch out
    key(head, 0.67, loc=rob(0, -11.5, 0.0), rot=UP, scale=BIG)  # the strike, 0.12 s
    key(head, 0.73, loc=rob(0, -9.3, 0.0), rot=UP, scale=BIG)
    key(head, 1.40, loc=rob(0, FLOOR + 22, 1.0), rot=UP, scale=BIG)  # the climb, slowing
    key(head, 1.65, loc=rob(0, FLOOR + 25, 3.0), rot=LEVEL, scale=BIG)  # faces the arena
    key(head, 1.95, loc=rob(0, FLOOR + 25, 3.0), rot=LEVEL, scale=BIG)
    key(head, 2.05, loc=rob(0, FLOOR + 23.5, 4.0), rot=BACK, scale=BIG)  # thrown back
    key(head, 2.55, loc=rob(0, FLOOR + 23, 4.2), rot=BACK, scale=BIG)
    key(head, 2.95, loc=rob(0, FLOOR + 14, 4.5), rot=(-100, 0, 0), scale=BIG * 0.85)  # sinks as it fades
    jaw.rotation_mode = "XYZ"
    # the jaw opens by turning DOWN about its hinge (+X here)
    for t, a in [(0.00, 0), (0.40, 0), (0.55, 58), (0.67, 55), (0.73, 0), (1.65, 0), (1.70, 14), (1.76, 0),
                 (1.95, 0), (2.05, 62), (2.55, 60), (2.80, 20), (2.95, 10)]:
        key(jaw, t, rot=(a, 0, 0))
    # how much of each shows (the game turns these into transparency): the head forms and fades with its smoke
    for t, v in [(0.0, 0.0), (0.10, 0.0), (0.30, 1.0), (2.55, 1.0), (2.95, 0.0)]:
        key_prop(head, "show", t, v)
    for t, v in [(0.0, 1.0), (1.71, 1.0), (1.72, 0.0)]:
        key_prop(copy, "show", t, v)
    # the copy stays where it crossed until the jaws hold it, then goes where the head goes
    con = copy.constraints.new("CHILD_OF")
    con.target = head
    con.use_scale_x = con.use_scale_y = con.use_scale_z = False
    scene = bpy.context.scene
    scene.frame_set(frame_of(0.70))
    loc, rot, _scale = head.matrix_world.decompose()  # the constraint ignores the head's scale, so must its inverse
    con.inverse_matrix = (Matrix.Translation(loc) @ rot.to_matrix().to_4x4()).inverted()
    con.influence = 0.0
    con.keyframe_insert("influence", frame=frame_of(0.69))
    con.influence = 1.0
    con.keyframe_insert("influence", frame=frame_of(0.70))
    for ob in (head, jaw, copy):
        if ob.animation_data and ob.animation_data.action:
            for fc in fcurves(ob.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    # the influence and show switches are steps
    for ob in (copy,):
        for fc in fcurves(ob.animation_data.action):
            if "influence" in fc.data_path or "show" in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def fcurves(action):
    """F-curves of an action, for both the old flat layout and Blender 5's layered actions."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])) > 0:
        return list(action.fcurves)
    found = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                found.extend(bag.fcurves)
    return found


# ---------------------------------------------------------------- baking for the game


def roblox_cframe(world):
    """A Blender world matrix as a Roblox anchor-space CFrame's 12 numbers (scale taken out)."""
    loc, rot, _ = world.decompose()
    r = (M @ rot.to_matrix().to_4x4() @ M)
    p = M @ loc.to_4d()
    return [round(p.x, 3), round(p.y, 3), round(p.z, 3),
            round(r[0][0], 4), round(r[0][1], 4), round(r[0][2], 4),
            round(r[1][0], 4), round(r[1][1], 4), round(r[1][2], 4),
            round(r[2][0], 4), round(r[2][1], 4), round(r[2][2], 4)]


def set_time(scene, seconds):
    f = seconds * FPS
    scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))


BOXES = {}


def bake_track(head, jaw, copy):
    scene = bpy.context.scene
    rows = []
    for i in range(int(round(LENGTH * 60)) + 1):
        t = i / 60
        set_time(scene, t)
        rows.append([round(t, 4)] + roblox_cframe(head.matrix_world) + roblox_cframe(jaw.matrix_world)
                    + roblox_cframe(copy.matrix_world)
                    + [round(head.scale.x, 3), round(float(head.get("show", 1)), 3),
                       round(float(copy.get("show", 1)), 3)])
    lines = [
        "--!strict",
        "-- GENERATED by design/ringout/dragon_finisher.py (keyed in Blender). Do not edit by hand: change the keys and",
        "-- run it again. The Dragon's ring-out finisher (design/ringout_vfx_plan.md), 60 rows a second, in the",
        "-- finisher's anchor space (origin where the fighter crossed, pushed past the edge; +Y up; -Z toward the arena).",
        "-- Each row: t, head CFrame (12), jaw CFrame (12), the fighter's copy CFrame (12), head scale, head show (0-1),",
        "-- copy show (0-1). A CFrame is x, y, z, then the rotation's rows, as CFrame.new takes them.",
        "return {",
        f"\tlength = {LENGTH},",
        "\tfps = 60,",
        "\tbeats = { burst = 0, close = 0.70, gulp = 1.72, fireStart = 2.05, fireEnd = 2.55, fade = 2.55 },",
        "\t-- each mesh's box at scale 1, in its own (glTF) axes: centre x, y, z from the hinge, then size x, y, z",
        "\tmeshes = {",
    ] + [f"\t\t{name} = {{ " + ", ".join(f"{v:g}" for v in box) + " }," for name, box in BOXES.items()] + [
        "\t},",
        "\trows = {",
    ]
    for row in rows:
        lines.append("\t\t{ " + ", ".join(repr(v) if not isinstance(v, float) else f"{v:g}" for v in row) + " },")
    lines += ["\t},", "}", ""]
    with open(TRACK, "w", newline="\n") as f:
        f.write("\n".join(lines))
    return len(rows)


def export_glb(ob, name):
    """GLB, Y up, as the kit models go (design/kits/kit_model_tools.py). glTF's axes are Blender's (x, z, -y): a turn
    of 180 degrees about Y from the track's (-x, z, y), which the game adds (Fx/RingOut/Dragon.luau)."""
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    path = os.path.join(EXPORT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True, export_yup=True,
                              export_vertex_color="NONE", export_materials="EXPORT")
    return path


def mesh_box(ob):
    """The mesh's box in glTF axes (x, z, -y) about its own origin, the hinge: Roblox centres a MeshPart on its box,
    so the game shifts each part by the centre (times the head's scale) from the hinge."""
    xs, ys, zs = ([v.co[i] for v in ob.data.vertices] for i in range(3))
    cx, cy, cz = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2
    sx, sy, sz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    return [round(v, 3) for v in (cx, cz, -cy, sx, sz, sy)]


# ---------------------------------------------------------------- stills


def stills(scene, times):
    os.makedirs(STILLS, exist_ok=True)
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [
        e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 960, 720
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.6, 0.8, 1)
    scene.world = world
    # the arena's rim: a slab whose edge is 18 studs in from the anchor, its top 30 above
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -18 - 50, FLOOR - 3))
    rim = bpy.context.active_object
    rim.scale = (120, 100, 6)
    set_material(rim, flat_material("RimGrey", rgb(120, 125, 120)))
    cams = {
        "across": (rob(0, FLOOR + 6, -150), rob(0, FLOOR + 14, 0)),  # a fighter on the far side of the arena
        "near": (rob(14, FLOOR + 6, -40), rob(0, FLOOR + 10, 0)),  # the knocker near the edge
        "below": (rob(26, 4, -30), rob(0, 0, 0)),  # under the rim, for the catch
    }
    for label, (at, look) in cams.items():
        cam_data = bpy.data.cameras.new(label)
        cam_data.lens = 28
        cam = bpy.data.objects.new("Cam_" + label, cam_data)
        scene.collection.objects.link(cam)
        cam.location = at
        cam.rotation_euler = (look - at).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam
        for t in times:
            set_time(scene, t)
            scene.render.filepath = os.path.join(STILLS, f"{label}_{t:.2f}.png")
            bpy.ops.render.render(write_still=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 0, frame_of(LENGTH)

    head, upper_teeth = build_head()
    jaw, lower_teeth = build_jaw()
    eyes = build_eyes()
    skin = skin_material("DragonSkin", GREEN, INK, HOT, 0.6)
    tooth = flat_material("Tooth", WHITE)
    set_material(head, skin)
    set_material(jaw, skin)
    set_material(upper_teeth, tooth)
    set_material(lower_teeth, tooth)
    join(head, [upper_teeth])
    join(jaw, [lower_teeth])
    for ob in (head, jaw):
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.shade_flat()
    set_material(eyes, flat_material("EyeGold", HOT))
    uv_and_bake([head, jaw], "DragonSkin")
    # each object's colour is now one image: put it back on as an image texture, so the FBX carries it
    tris = {}
    for ob in (head, jaw, eyes):
        tris[ob.name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)

    for name, ob in (("DragonHead", head), ("DragonJaw", jaw), ("DragonEyes", eyes)):
        export_glb(ob, name)
        BOXES[name] = mesh_box(ob)

    jaw.parent = head
    eyes.parent = head
    copy = r6_copy()
    animate(head, jaw, copy)
    rows = bake_track(head, jaw, copy)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "dragon_finisher.blend"))
    report = {"rows": rows, "tris": tris,
              "head_size": [round(v, 2) for v in head.dimensions], "jaw_size": [round(v, 2) for v in jaw.dimensions]}
    if "stills" in ARGS:
        stills(scene, [0.30, 0.55, 0.70, 1.00, 1.40, 1.70, 2.20])
    print("DRAGON " + json.dumps(report))


main()
