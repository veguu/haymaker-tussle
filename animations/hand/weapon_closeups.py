"""One close-up and one gameplay view per weapon, each close-up answering its own question (the owner's review
list, 2026-11-29). Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/weapon_closeups.py

Writes animations/hand/out/_cu_<name>.png:
  axe_silhouette / axe_head   the head alone, black on pale and then textured: can you see background through the chips?
  axe_raised_wide             the side view of the raised axe, wide enough to hold the whole head (the earlier
                              thumbnail cut it at the frame's edge)
  axe_game                    the overhead chop from the game camera
  bow_draw                    full draw from the side, the drawn bow in the bow hand: a slender arc tip to tip?
  bow_game
  katana_a / katana_b         the blade under one light at two turns: does a highlight move while the wave stays put?
  katana_game                 the diagonal cut from the game camera
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402
import shots  # noqa: E402

OUT = os.path.join(r6_rig.HERE, "out")
MODELS = os.path.normpath(os.path.join(r6_rig.HERE, "..", "..", "design", "kits", "out", "export"))
TURN = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # model +Z -> the arm's front (-Y), model -Y -> down


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    return [ob for ob in bpy.data.objects if ob not in before and ob.type == "MESH"][0]


def camera(scene, location, target, ortho=None, size=(640, 640), roll=0.0):
    data = bpy.data.cameras.new("Cu")
    if ortho:
        data.type, data.ortho_scale = "ORTHO", ortho
    else:
        data.sensor_fit, data.angle = "VERTICAL", 1.2217
    cam = bpy.data.objects.new("Cu", data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    if roll:
        cam.matrix_world = cam.matrix_world @ Matrix.Rotation(math.radians(roll), 4, "Z")
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size


def render(scene, name):
    scene.render.use_stamp = False
    scene.render.filepath = os.path.join(OUT, f"_cu_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


def empty_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("W")
    world.color = (0.80, 0.82, 0.86)
    scene.world = world
    shading = scene.display.shading
    shading.light, shading.color_type = "STUDIO", "TEXTURE"
    shading.show_object_outline = False
    shading.show_shadows = False
    return scene, shading


def on_rig(blend, arm, model, grip_z, grip_y=None):
    """The rig in a clip with `model` in the hand: its grip point (model studs; grip_y defaults to the model's
    middle) at the hand, standing square to the arm."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, blend))
    for ob in list(bpy.data.objects):
        if ob.parent_type == "BONE" or ob.name == "Floor" or ob.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    body = bpy.data.objects[r6_rig.BODY_NAME]
    action = rig.animation_data.action
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    hand = Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points) + 0.3))
    ob = load(model)
    ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", arm
    bpy.context.view_layer.update()
    ob.matrix_world = Matrix.Translation(hand) @ TURN @ Matrix.Translation((0, -(grip_y or 0.0), -grip_z))
    bpy.context.view_layer.update()
    rig.animation_data.action = action
    if action and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    shots.setup(scene)
    scene.display.shading.color_type = "TEXTURE"
    scene.display.shading.show_object_outline = False
    return scene, ob


GAME_FROM, GAME_AT, _ = shots.VIEWS["game"]

# ---- the axe's head, alone
scene, shading = empty_scene()
axe = load("greataxe_axe")
head = Vector((0, 0, 4.55))
camera(scene, head + Vector((12, 0, 0)), head, ortho=3.9, size=(760, 760))
shading.light, shading.color_type, shading.single_color = "FLAT", "SINGLE", (0, 0, 0)
render(scene, "axe_silhouette")
shading.light, shading.color_type = "STUDIO", "TEXTURE"
camera(scene, head + Vector((10, -5, 2.5)), head, ortho=3.9, size=(760, 760))
render(scene, "axe_head")

# ---- the axe on the rig
scene, _ = on_rig("axecut3.blend", "Right Arm", "greataxe_axe", 1.7)
scene.frame_set(10)
camera(scene, (-22, -0.6, 4.6), (0, -0.6, 4.6), ortho=13.0, size=(760, 760))
render(scene, "axe_raised_wide")
scene.frame_set(12)
camera(scene, GAME_FROM, GAME_AT)
render(scene, "axe_game")

# ---- the bow at full draw
scene, drawn = on_rig("bowshotfull.blend", "Left Arm", "archer_bow_drawn", 4.427 / 2)
# the drawn bow's grip is at the FRONT of its bounding box (the string reaches far back): find it from the mesh
low_y = min((drawn.matrix_world.inverted() @ (drawn.matrix_world @ v.co)).y for v in drawn.data.vertices)
drawn.matrix_world = drawn.matrix_world @ Matrix.Translation((0, -(low_y + 0.134), 0))
bpy.context.view_layer.update()
scene.frame_set(14)
camera(scene, (-18, -1.0, 4.0), (0, -1.0, 4.0), ortho=7.0, size=(760, 760))
render(scene, "bow_draw")
camera(scene, GAME_FROM, GAME_AT)
render(scene, "bow_game")

# ---- the katana's blade under one light, at two turns
scene, shading = empty_scene()
shading.show_specular_highlight = True
katana = load("samurai_katana")
for tag, turn in (("a", -32), ("b", 14)):
    katana.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    camera(scene, Vector((12, 0, 2.2)), Vector((0, 0, 2.2)), ortho=3.3, size=(420, 760), roll=0)
    render(scene, "katana_" + tag)

# ---- the katana on the rig
scene, _ = on_rig("samcut1.blend", "Right Arm", "samurai_katana", 0.6)
scene.frame_set(10)
camera(scene, GAME_FROM, GAME_AT)
render(scene, "katana_game")
print("CLOSEUPS done")
