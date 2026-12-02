"""The acceptance views the art brief asks for (design/kits/three-weapon-art-brief.txt), one sheet per question.
Check renders only: nothing here is exported to the game.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/brief_views.py -- axe|bow|katana

Writes design/kits/out/export/brief_<name>.png. One steady sun and a soft graded sky for the reflections; the
models are read back from their exported GLB files, so what is checked is what would be uploaded.

  axe     brief_axe_silhouettes  clean and worn outlines at equal size
          brief_axe_turn         the head through a full turn incl. edge-on: textured, and in plain grey (the
                                 mesh alone, so a sliver, a fold or a facet has nowhere to hide)
          brief_axe_tips         the four horn tips and the two nicks, from the front and from behind
          brief_axe_pose         the overhead pose on the rig with the whole head in frame
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402
import shots  # noqa: E402

WHICH = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "axe"
MODELS = os.path.normpath(os.path.join(r6_rig.HERE, "..", "..", "design", "kits", "out", "export"))
TURN = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # model +Z -> the arm's front (-Y), model -Y -> down
BACKDROP = (0.80, 0.82, 0.86)


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    ob = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    ob.rotation_mode = "XYZ"  # the importer leaves quaternions: rotation_euler would be ignored
    return ob


def studio(empty=True):
    """EEVEE, one sun, a sky that is light above and darker below (so metal has something to reflect), a plain
    backdrop behind the model."""
    if empty:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 32
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("BriefSky")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")
    coord = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], split.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.30, (0.10, 0.11, 0.13, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.75, (1.0, 1.0, 1.0, 1)
    remap = nodes.new("ShaderNodeMath")
    remap.operation = "MULTIPLY_ADD"
    remap.inputs[1].default_value, remap.inputs[2].default_value = 0.5, 0.5
    links.new(split.outputs["Z"], remap.inputs[0])
    links.new(remap.outputs[0], ramp.inputs["Fac"])
    sky = nodes.new("ShaderNodeBackground")
    links.new(ramp.outputs["Color"], sky.inputs["Color"])
    sky.inputs["Strength"].default_value = 0.9
    plain = nodes.new("ShaderNodeBackground")
    plain.inputs["Color"].default_value = (*BACKDROP, 1)
    path = nodes.new("ShaderNodeLightPath")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    links.new(sky.outputs[0], mix.inputs[1])
    links.new(plain.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs["Surface"])
    scene.world = world
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(52), 0, math.radians(118)))
    bpy.context.active_object.data.energy = 3.2
    return scene


def camera(scene, location, target, ortho, size):
    data = bpy.data.cameras.new("Brief")
    data.type, data.ortho_scale = "ORTHO", ortho
    cam = bpy.data.objects.new("Brief", data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size
    return cam


def aim(cam, location, target, ortho=None):
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.ortho_scale = ortho


def shot(scene, name, label=""):
    render = scene.render
    render.use_stamp = bool(label)
    if label:
        for flag in ("date", "time", "render_time", "frame", "frame_range", "memory", "hostname", "camera", "lens",
                     "scene", "marker", "filename", "sequencer_strip"):
            if hasattr(render, "use_stamp_" + flag):
                setattr(render, "use_stamp_" + flag, False)
        render.use_stamp_note, render.use_stamp_labels = True, False
        render.stamp_note_text, render.stamp_font_size = label, 20
        render.stamp_foreground, render.stamp_background = (0.05, 0.05, 0.05, 1), (1, 1, 1, 0.75)
    render.filepath = os.path.join(MODELS, f"_brief_{name}.png")
    bpy.ops.render.render(write_still=True)
    return render.filepath


def finish(rows, name):
    path = shots.sheet(rows, os.path.join(MODELS, f"brief_{name}.png"))
    for row in rows:
        for cell in row:
            os.remove(cell)
    print("SHEET", path)


def clay(ob):
    """The mesh alone: one plain grey, so only the geometry and its shading are on show."""
    grey = bpy.data.materials.new("Clay")
    grey.use_nodes = True
    bsdf = grey.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.22, 0.23, 0.25, 1)
    bsdf.inputs["Roughness"].default_value = 0.45
    kept = list(ob.data.materials)
    ob.data.materials.clear()
    ob.data.materials.append(grey)
    return kept


def unclay(ob, kept):
    ob.data.materials.clear()
    for mat in kept:
        ob.data.materials.append(mat)


def spin(ob, degrees, point):
    """Turn the model about its own upright axis; returns where `point` (model space) is now."""
    ob.rotation_euler = (0, 0, math.radians(degrees))
    bpy.context.view_layer.update()
    return ob.matrix_world @ Vector(point)


def open_clip(blend, frame):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, blend))
    for ob in list(bpy.data.objects):
        if ob.parent_type == "BONE" or ob.name == "Floor" or ob.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    rig, body = bpy.data.objects[r6_rig.RIG_NAME], bpy.data.objects[r6_rig.BODY_NAME]
    return scene, rig, body


def hold(rig, body, ob, arm, height, grip=None, beside=0.0):
    """The weapon's handle (`grip` studs up the model) through the hand of `arm`, as punch_clip.add_weapon does it:
    placed with the rig at rest, then carried by the arm bone."""
    action = rig.animation_data.action
    slot = rig.animation_data.action_slot if action else None
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    cx, cy = sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points)
    ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", arm
    bpy.context.view_layer.update()
    grip = grip if grip is not None else Vector((0, 0, height))  # the point of the model that sits in the hand
    ob.matrix_world = Matrix.Translation((cx + beside, cy, min(p.z for p in points) + 0.3)) @ TURN @ Matrix.Translation(-grip)
    bpy.context.view_layer.update()
    rig.animation_data.action = action
    if slot:
        rig.animation_data.action_slot = slot


# ---------------------------------------------------------------- the greataxe
def axe():
    zc = 4.80
    head = Vector((0, 0, zc))
    # 1: clean and worn outlines at equal size
    scene = studio()
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type, shading.single_color = "FLAT", "SINGLE", (0, 0, 0)
    shading.show_object_outline = False
    scene.world.use_nodes = False
    scene.world.color = BACKDROP
    camera(scene, head + Vector((12, 0, 0)), head, 4.2, (520, 420))
    row = []
    for name, label in (("greataxe_axe_clean", "clean"), ("greataxe_axe", "worn: two nicks")):
        ob = load(name)
        row.append(shot(scene, "sil_" + name, label))
        bpy.data.objects.remove(ob, do_unlink=True)
    finish([row], "axe_silhouettes")

    # 2: the head through a full turn under one steady light, textured and in plain grey
    scene = studio()
    ob = load("greataxe_axe")
    cam = camera(scene, head + Vector((12, 0, 3.2)), head, 4.3, (380, 380))
    turns = (0, 28, 56, 82, 90, 124, 180, 236, 304)
    rows = [[shot(scene, f"turn_{t}", f"{t} deg" + (" (edge-on)" if t == 90 else "")) for t in turns if spin(ob, t, head) is not None]]
    kept = clay(ob)
    rows.append([shot(scene, f"clay_{t}", f"mesh only, {t}") for t in turns if spin(ob, t, head) is not None])
    unclay(ob, kept)
    finish(rows, "axe_turn")

    # 3: the four horn tips and the two nicks, close, from the front and from behind
    spots = [("upper-left horn", (0, -1.310, zc + 1.111)), ("upper-right horn", (0, 1.310, zc + 1.111)),
             ("lower-left horn", (0, -1.276, zc - 1.261)), ("lower-right horn", (0, 1.276, zc - 1.261)),
             ("left nick", (0, -1.715, zc + 0.375)), ("right nick", (0, 1.637, zc - 0.690))]
    scene.render.resolution_x, scene.render.resolution_y = 360, 360
    rows = []
    for turn, side in ((34, "front"), (214, "behind"), (70, "near edge-on")):
        row = []
        for label, point in spots:
            at = spin(ob, turn, point)
            aim(cam, at + Vector((12, 0, 2.4)), at, 0.85)
            row.append(shot(scene, f"tip_{turn}_{len(row)}", f"{label}, {side}"))
        rows.append(row)
    finish(rows, "axe_tips")

    # 4: the overhead pose with the whole head in frame, and the rest pose for the hand on the grip
    rows = []
    for frame, label in ((10, "overhead (AxeCut3, raised)"), (1, "guard")):
        scene, rig, body = open_clip("axecut3.blend", frame)
        weapon = load("greataxe_axe")
        hold(rig, body, weapon, "Right Arm", 1.7)
        studio(empty=False)
        scene = bpy.context.scene
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        at = weapon.matrix_world @ head
        middle = (at + Vector((0, 0, 3.0))) / 2
        cam = camera(scene, middle + Vector((-11, -9, 4)), middle, 12.5, (560, 620))
        row = [shot(scene, f"pose_{frame}_a", label + ", three-quarter")]
        aim(cam, middle + Vector((-16, 0, 0)), middle)
        row.append(shot(scene, f"pose_{frame}_b", label + ", side"))
        aim(cam, at + Vector((-9, -8, 3)), at, 4.6)
        row.append(shot(scene, f"pose_{frame}_c", label + ", the head"))
        rows.append(row)
    finish(rows, "axe_pose")


# ---------------------------------------------------------------- the bow and its arrow
BOW_DRAWN_GRIP, BOW_REST_GRIP = Vector((0, -0.979, 2.209)), Vector((0, -0.277, 2.381))  # printed by weapons.py
DRAW = 2.057            # grip to the string's hand point (weapons.GRIP_TO_STRING_HAND)
ARROW_AXIS = Vector((0, -0.0382, 0))  # the shaft's axis in the arrow model (printed by weapons.py arrow)
BESIDE = -1.0           # the bow sits beside the block fist on this side (x), the arrow on the bow's outer side


def nock_arrow(arrow, bow, grip, flown=0.0):
    """The arrow rides with the bow: its nock on the string's hand point, the shaft passing the grip on the bow's
    outer side with a shaft's clearance, the blue feather up. `flown`: studs travelled along its own line."""
    nock = grip + Vector((0, DRAW, 0))
    passing = grip + Vector((BESIDE * 0.135, 0, 0))
    forward = (passing - nock).normalized()
    up = Vector((0, 0, 1))
    side = up.cross(forward).normalized()
    up = forward.cross(side)
    turn = Matrix((side, up, forward)).transposed().to_4x4()
    arrow.parent = bow
    arrow.matrix_parent_inverse = Matrix.Identity(4)
    arrow.matrix_local = Matrix.Translation(nock + forward * flown) @ turn @ Matrix.Translation(-ARROW_AXIS)
    bpy.context.view_layer.update()
    return forward


def bow():
    rows = []
    cases = ((14, "full draw", "archer_bow_drawn", BOW_DRAWN_GRIP, 0.0),
             (15, "frame 15: the hand has already left the string (the game looses on 16)", "archer_bow_drawn", BOW_DRAWN_GRIP, 0.0),
             (17, "one frame after: bow at rest, arrow 2 studs on (stand-in for the game's flight arrow)", "archer_bow", BOW_REST_GRIP, 2.0))
    for frame, label, model, grip, flown in cases:
        scene, rig, body = open_clip("bowshotfull.blend", frame)
        held = load(model)
        hold(rig, body, held, "Left Arm", 0.0, grip=grip, beside=0.58 * BESIDE)
        arrow = load("archer_arrow")
        nock_arrow(arrow, held, grip, flown)
        studio(empty=False)
        scene = bpy.context.scene
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        focus = held.matrix_world @ (grip + Vector((0, DRAW / 2 - 0.4, 0)))
        cam = camera(scene, focus + Vector((-16, 0, 0)), focus, 7.4, (640, 560))
        row = [shot(scene, f"bow_{frame}_side", label + " | side")]
        aim(cam, focus + Vector((-9, 9, 6.5)), focus, 8.4)
        row.append(shot(scene, f"bow_{frame}_game", "three-quarter, from behind like the game camera"))
        aim(cam, focus + Vector((0.01, 0, 16)), focus, 7.4)
        row.append(shot(scene, f"bow_{frame}_top", "from above"))
        rows.append(row)
    finish(rows, "bow_draw")

    # the models alone: the rest bow from the side and from the back, the feather and grip close, the arrow
    scene = studio()
    rest = load("archer_bow")
    middle = Vector((0, 0, 2.38))
    cam = camera(scene, middle + Vector((14, 0, 0)), middle, 5.2, (420, 620))
    row = [shot(scene, "bow_rest_side", "at rest, side")]
    aim(cam, middle + Vector((9, -9, 2)), middle)
    row.append(shot(scene, "bow_rest_back", "three-quarter, the back"))
    at = Vector((0, BOW_REST_GRIP.y, 2.38 + 0.55))
    aim(cam, at + Vector((14, 0, 1.5)), at, 2.3)
    row.append(shot(scene, "bow_feather", "the grip and the feather, side"))
    aim(cam, at + Vector((7, -11, 2.5)), at, 2.3)
    row.append(shot(scene, "bow_feather_b", "the same, three-quarter"))
    bpy.data.objects.remove(rest, do_unlink=True)
    arrow = load("archer_arrow")
    arrow.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    at = Vector((0, -1.7, 0))
    aim(cam, at + Vector((12, 3, 3)), at, 3.9)
    row.append(shot(scene, "arrow_a", "the arrow: point half"))
    at = Vector((0, -0.45, 0))
    aim(cam, at + Vector((12, 3, 3)), at, 1.5)
    row.append(shot(scene, "arrow_b", "the arrow: nock and fletching"))
    finish([row], "bow_model")


# ---------------------------------------------------------------- the katana
def katana():
    grip = 0.76  # the hand's point up the model (printed by weapons.py katana)
    # 1: the whole sword in guard and midway through the diagonal cut, from a view that keeps the blade clear of the torso
    rows = []
    for frame, label in ((1, "guard"), (9, "midway through the diagonal cut (SamCut1)")):
        scene, rig, body = open_clip("samcut1.blend", frame)
        sword = load("samurai_katana")
        hold(rig, body, sword, "Right Arm", grip)
        studio(empty=False)
        scene = bpy.context.scene
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        blade_middle = sword.matrix_world @ Vector((0, 0, 2.6))
        away = blade_middle - Vector((0, 0, blade_middle.z))  # from the body's upright line out to the blade
        away = away.normalized() if away.length > 0.3 else Vector((-1, 0, 0))
        middle = (blade_middle + Vector((0, 0, 3.2))) / 2
        cam = camera(scene, middle + away * 14 + Vector((0, 0, 4)), middle, 10.5, (560, 600))
        row = [shot(scene, f"kat_{frame}_a", label + ", from the blade's side")]
        aim(cam, middle + Vector((-away.y, away.x, 0)) * 14 + Vector((0, 0, 1)), middle)
        row.append(shot(scene, f"kat_{frame}_b", label + ", across it"))
        at = sword.matrix_world @ Vector((0, 0, 0.9))
        aim(cam, at + away * 10 + Vector((0, 0, 5)), at, 3.2)
        row.append(shot(scene, f"kat_{frame}_c", label + ", the hand on the grip"))
        rows.append(row)
    finish(rows, "katana_pose")

    # 2: the grip at three-quarter with the guard's face visible; the guard face-on; the cap
    scene = studio()
    sword = load("samurai_katana")
    at = Vector((0, 0, 0.85))
    cam = camera(scene, at + Vector((9, -5, 7.5)), at, 2.0, (560, 620))
    row = [shot(scene, "kat_grip_a", "the grip and the guard's face, three-quarter")]
    spin(sword, 150, at)
    row.append(shot(scene, "kat_grip_b", "the same, turned: follow a band round the side"))
    spin(sword, 0, at)
    at = Vector((0, 0, 1.475))
    aim(cam, at + Vector((0.01, 0, -10)), at, 0.9)
    row.append(shot(scene, "kat_guard", "the guard's face, from the handle side"))
    at = Vector((0, 0, 1.62))
    aim(cam, at + Vector((9, -6, 3.5)), at, 0.75)
    row.append(shot(scene, "kat_collar", "the collar meeting the blade"))
    finish([row], "katana_hilt")

    # 3: the sword turning under one steady light: a long reflection, the temper line still readable
    at = Vector((0, 0.12, 3.2))
    aim(cam, at + Vector((12, 0, 0)), at, 3.9)
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT")  # still one light: level with the blade for this turn
    sun.rotation_euler = Vector((-math.cos(math.radians(40)), math.sin(math.radians(40)), 0)).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 300, 700
    row = [shot(scene, f"kat_turn_{t}", f"{t} deg") for t in (-30, -10, 0, 8, 14, 20, 26, 40, 90, 180) if spin(sword, t, at) is not None]
    spin(sword, 0, at)
    at = Vector((0, 0.3, 4.55))
    aim(cam, at + Vector((12, 0, 0)), at, 0.95)
    row.append(shot(scene, "kat_tip", "the point"))
    finish([row], "katana_turn")


{"axe": axe, "bow": bow, "katana": katana}.get(WHICH, lambda: None)()  # "none": used as a library
print("BRIEF VIEWS done", WHICH)
