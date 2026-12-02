"""Both gloves on the Boxer rig in the two poses the owner judges them in (2026-11-29): the raised guard and the
extended jab, each close up and at the game camera's distance. Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/glove_poses.py

Writes animations/hand/out/_pose_<name>.png: guard_close, guard_game, jab_close, jab_side, jab_game.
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

bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "jab_right.blend"))
for ob in list(bpy.data.objects):
    if ob.parent_type == "BONE" or ob.name == "Floor" or ob.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(ob, do_unlink=True)
scene = bpy.context.scene
rig = bpy.data.objects[r6_rig.RIG_NAME]
body = bpy.data.objects[r6_rig.BODY_NAME]
with open(os.path.join(MODELS, "boxer_glove.json"), encoding="utf-8") as handle:
    arm_end = Vector(json.load(handle)["arm_end"])
action = rig.animation_data.action
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
for arm in ("Right Arm", "Left Arm"):
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    end = Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points)))
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, "boxer_glove.glb"))
    glove = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    glove.parent, glove.parent_type, glove.parent_bone = rig, "BONE", arm
    bpy.context.view_layer.update()
    glove.matrix_world = Matrix.Translation(end) @ Matrix.Translation(-arm_end)
bpy.context.view_layer.update()
rig.animation_data.action = action
if action and action.slots:
    rig.animation_data.action_slot = action.slots[0]
shots.setup(scene)
scene.render.use_stamp = False
shading = scene.display.shading
shading.color_type = "TEXTURE"
shading.show_object_outline = False


def shoot(name, location, target, ortho=None, size=(640, 640)):
    data = bpy.data.cameras.new(name)
    if ortho:
        data.type, data.ortho_scale = "ORTHO", ortho
    else:
        data.sensor_fit, data.angle = "VERTICAL", 1.2217  # the game's 70 degrees
    cam = bpy.data.objects.new(name, data)
    scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(OUT, f"_pose_{name}.png")
    bpy.ops.render.render(write_still=True)


game_from, game_at, _ = shots.VIEWS["game"]
# the character faces -Y; its right is -X
scene.frame_set(1)
shoot("guard_close", (-5.5, -9.0, 5.6), (0, -0.4, 4.0), ortho=5.4)
shoot("guard_game", game_from, game_at)
scene.frame_set(10)
shoot("jab_close", (-6.5, -8.0, 5.6), (-0.3, -1.6, 4.0), ortho=6.2)
shoot("jab_side", (-14, -1.4, 4.0), (0, -1.4, 4.0), ortho=6.2)
shoot("jab_game", game_from, game_at)
print("POSES done")
