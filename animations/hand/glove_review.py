"""The boxing glove, close up, on the moving rig. Check renders only (the owner's review list, 2026-11-29).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/glove_review.py

Writes single frames to animations/hand/out/_glove_<name>.png (the shell joins them into sheets):
  grey_side / grey_front / grey_palm   ONE glove, one grey material, at the jab's extension: true side, front
                                       three-quarter, palm three-quarter (the shape-only test)
  old_side                             the previous glove (boxer_glove_v3.glb) from the same true side
  red_guard / red_jab / red_jab_side / red_hook / red_hook_side   both gloves, textured, close
  red_game                             the jab from the game camera's distance
Each close view is an orthographic camera aimed at the punching fist, so the glove fills the frame.
"""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402
import shots  # noqa: E402

OUT = os.path.join(r6_rig.HERE, "out")
MODELS = os.path.normpath(os.path.join(r6_rig.HERE, "..", "..", "design", "kits", "out", "export"))
# camera directions (from the fist toward the camera), world: -Y is the character's front, -X its right
SIDE = Vector((-1, 0, 0))
FRONT = Vector((-0.62, -0.72, 0.30))
PALM = Vector((0.55, -0.55, -0.62))
FACE_ON = Vector((0.45, -0.85, 0.28))


def arm_box(arm):
    body = bpy.data.objects[r6_rig.BODY_NAME]
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices
              if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    return Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points)))


def open_clip(blend, gloves, model="boxer_glove", arm_end=None, thumb_inward_flip=False):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, blend))
    for ob in list(bpy.data.objects):
        if ob.parent_type == "BONE" or ob.name == "Floor" or ob.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    if arm_end is None:
        with open(os.path.join(MODELS, "boxer_glove.json"), encoding="utf-8") as handle:
            arm_end = json.load(handle)["arm_end"]
    action = rig.animation_data.action
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    ends = {}
    for arm in gloves:
        end = arm_box(arm)
        ends[arm] = end
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, model + ".glb"))
        ob = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
        right = end.x < 0  # the character's right arm is on world -X
        mirrored = (not right) if not thumb_inward_flip else right
        flip = Matrix.Diagonal((-1 if mirrored else 1, 1, 1, 1))
        ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", arm
        bpy.context.view_layer.update()
        ob.matrix_world = Matrix.Translation(end) @ flip @ Matrix.Translation(-Vector(arm_end))
    bpy.context.view_layer.update()
    rig.animation_data.action = action
    if action and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    shots.setup(scene)
    return scene, rig, ends


def fist(rig, arm, rest_end):
    """Where the arm's end is now (the rest end point carried by the bone)."""
    bone = rig.pose.bones[arm]
    rest = rig.data.bones[arm].matrix_local
    return rig.matrix_world @ (bone.matrix @ (rest.inverted() @ (rig.matrix_world.inverted() @ rest_end)))


def shoot(scene, name, target, direction, scale=4.4, grey=False, size=(560, 560)):
    data = bpy.data.cameras.new("Close")
    data.type, data.ortho_scale = "ORTHO", scale
    cam = bpy.data.objects.new("Close", data)
    scene.collection.objects.link(cam)
    cam.location = target + direction.normalized() * 14
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    for ob in bpy.data.objects:
        if ob.name.startswith("Floor"):
            ob.hide_render = True
    scene.render.use_stamp = False
    shading = scene.display.shading
    shading.color_type = "SINGLE" if grey else "TEXTURE"
    shading.single_color = (0.62, 0.62, 0.64)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(OUT, f"_glove_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", scene.render.filepath)


# 1: one glove, grey, at the jab's extension
scene, rig, ends = open_clip("jab_right.blend", ["Right Arm"])
scene.frame_set(10)
at = fist(rig, "Right Arm", ends["Right Arm"])
shoot(scene, "grey_side", at, SIDE, grey=True)
shoot(scene, "grey_front", at, FRONT, grey=True)
shoot(scene, "grey_palm", at, PALM, grey=True)
# 2: the previous glove from the same true side
if os.path.exists(os.path.join(MODELS, "boxer_glove_v3.glb")):
    scene, rig, ends = open_clip("jab_right.blend", ["Right Arm"], "boxer_glove_v3", (0.134, 0.142, 0.34), True)
    scene.frame_set(10)
    shoot(scene, "old_side", fist(rig, "Right Arm", ends["Right Arm"]), SIDE, grey=True)
# 3: both gloves, textured
scene, rig, ends = open_clip("jab_right.blend", ["Right Arm", "Left Arm"])
scene.frame_set(1)
at = fist(rig, "Right Arm", ends["Right Arm"])
middle = (at + fist(rig, "Left Arm", ends["Left Arm"])) / 2
shoot(scene, "red_guard", middle, FACE_ON, scale=6.0)
scene.frame_set(10)
at = fist(rig, "Right Arm", ends["Right Arm"])
shoot(scene, "red_jab", at, FRONT)
shoot(scene, "red_jab_side", at, SIDE)
shoot(scene, "red_jab_palm", at, PALM)
game_from, game_at, _ = shots.VIEWS["game"]
data = bpy.data.cameras.new("Game")
data.sensor_fit, data.angle = "VERTICAL", 1.2217
cam = bpy.data.objects.new("Game", data)
scene.collection.objects.link(cam)
cam.location = game_from
cam.rotation_euler = (Vector(game_at) - Vector(game_from)).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x, scene.render.resolution_y = 560, 560
scene.render.filepath = os.path.join(OUT, "_glove_red_game.png")
bpy.ops.render.render(write_still=True)
scene, rig, ends = open_clip("box_hook.blend", ["Right Arm", "Left Arm"])
scene.frame_set(10)
at = fist(rig, "Right Arm", ends["Right Arm"])
shoot(scene, "red_hook", at, FRONT)
shoot(scene, "red_hook_side", at, SIDE)
