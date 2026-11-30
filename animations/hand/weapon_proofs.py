"""One view per weapon that proves the change (the owner's review list, 2026-11-29, second pass). Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/weapon_proofs.py

Writes animations/hand/out/_pf_<name>.png:
  axe_turn_0..3      the greataxe's head turning under one light: its arc and its thickness
  axe_sil_clean / axe_sil_worn   the clean and the nicked silhouettes at about combat size
  bow_draw           the Archer at full draw from a slight three-quarter, the drawn bow in the bow hand and the
                     arrow on the string: nock at the string's hand point, shaft beside the bow hand, point past the bow
  bow_draw_side      the same from the side
  katana_hilt        the wrap's diamonds and the guard's face together
  katana_blade       the blade's face and bevel under the same light
Prints how far the drawing hand is from the string's hand point (the clip was keyed before the bow existed).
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
BOW_GRIP, BOW_STRING_HAND = Vector((0, -0.979, 2.214)), Vector((0, 1.078, 2.214))  # printed by weapons.py bow_drawn


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    return [ob for ob in bpy.data.objects if ob not in before and ob.type == "MESH"][0]


def camera(scene, location, target, ortho=None, size=(640, 640)):
    data = bpy.data.cameras.new("Pf")
    if ortho:
        data.type, data.ortho_scale = "ORTHO", ortho
    else:
        data.sensor_fit, data.angle = "VERTICAL", 1.2217
    cam = bpy.data.objects.new("Pf", data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size


def render(scene, name):
    scene.render.use_stamp = False
    scene.render.filepath = os.path.join(OUT, f"_pf_{name}.png")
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
    shading.show_specular_highlight = True
    return scene, shading


# ---- the axe's head turning
scene, shading = empty_scene()
axe = load("greataxe_axe")
axe.rotation_mode = "XYZ"  # the importer leaves quaternions: rotation_euler would be ignored
head = Vector((0, 0, 4.55))
camera(scene, head + Vector((12, 0, 3.2)), head, ortho=4.1, size=(560, 560))
for index, turn in enumerate((0, 28, 56, 82)):
    axe.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    render(scene, f"axe_turn_{index}")
axe.rotation_euler = (0, 0, 0)
shading.light, shading.color_type, shading.single_color = "FLAT", "SINGLE", (0, 0, 0)
camera(scene, head + Vector((12, 0, 0)), head, ortho=4.1, size=(280, 280))
render(scene, "axe_sil_worn")
bpy.data.objects.remove(axe, do_unlink=True)
clean = load("greataxe_axe_clean")
render(scene, "axe_sil_clean")

# ---- the katana
scene, shading = empty_scene()
katana = load("samurai_katana")
katana.rotation_mode = "XYZ"
katana.rotation_euler = (0, 0, math.radians(-12))
camera(scene, Vector((7.5, -1.0, 3.3)), Vector((0, 0, 1.0)), ortho=2.0, size=(700, 700))
render(scene, "katana_hilt")
camera(scene, Vector((12, 0, 3.0)), Vector((0, 0.1, 3.0)), ortho=2.0, size=(420, 700))
render(scene, "katana_blade")

# ---- the Archer at full draw
bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "bowshotfull.blend"))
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


def arm_hand(arm):
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    return Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points) + 0.3))


left_rest, right_rest = arm_hand("Left Arm"), arm_hand("Right Arm")
bow = load("archer_bow_drawn")
arrow = load("archer_arrow")
bow.parent, bow.parent_type, bow.parent_bone = rig, "BONE", "Left Arm"
bpy.context.view_layer.update()
# the bow sits BESIDE the block fist (0.58 from the arm's axis), on the side SIDE picks, so the arrow clears the arm
SIDE = float(os.environ.get("BOW_SIDE", "-1"))
bow.matrix_world = Matrix.Translation(left_rest + Vector((0.58 * SIDE, 0, 0))) @ TURN @ Matrix.Translation(-BOW_GRIP)
bpy.context.view_layer.update()
# the arrow rides with the bow: its nock on the string's hand point, its point toward the bow's back (-Y), a
# finger's width to the side of the grip
arrow.parent = bow
arrow.matrix_parent_inverse = Matrix.Identity(4)
arrow.matrix_local = Matrix.Translation(BOW_STRING_HAND + Vector((0.0, 0, 0.05))) @ Matrix.Rotation(math.radians(90), 4, "X")
bpy.context.view_layer.update()
rig.animation_data.action = action
if action and action.slots:
    rig.animation_data.action_slot = action.slots[0]
shots.setup(scene)
scene.display.shading.color_type = "TEXTURE"
scene.display.shading.show_object_outline = False
scene.frame_set(14)
bpy.context.view_layer.update()


def now(arm, rest_point):
    bone = rig.pose.bones[arm]
    return rig.matrix_world @ (bone.matrix @ (rig.data.bones[arm].matrix_local.inverted() @ (rig.matrix_world.inverted() @ rest_point)))


string_hand = bow.matrix_world @ BOW_STRING_HAND
right_hand = now("Right Arm", right_rest)
shoulder = rig.matrix_world @ (rig.pose.bones["Right Arm"].matrix @ (rig.data.bones["Right Arm"].matrix_local.inverted() @ (rig.matrix_world.inverted() @ (right_rest + Vector((0, 0, 1.7))))))
need = string_hand - shoulder
root = Vector((-need.x, need.z, need.y))  # root space: x the character's right, y up, -z forward
print("AIM for the drawing arm: sweep", round(math.degrees(math.atan2(root.x, -root.z)), 1), "lift",
      round(math.degrees(math.asin(root.y / root.length)), 1), "distance", round(need.length, 2), "(the arm reaches 2)")
print("DRAW the drawing hand is", round((right_hand - string_hand).length, 2), "studs from the string's hand point; offset",
      tuple(round(c, 2) for c in (right_hand - string_hand)))
focus = (bow.matrix_world @ BOW_GRIP + string_hand) / 2
camera(scene, focus + Vector((-11, -7.5, 2.5)), focus, ortho=7.2, size=(820, 700))
render(scene, "bow_draw")
camera(scene, focus + Vector((-16, 0, 0)), focus, ortho=7.2, size=(820, 700))
render(scene, "bow_draw_side")
print("PROOFS done")
