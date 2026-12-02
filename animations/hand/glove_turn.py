"""The glove on the Boxer rig with the forearm held still, seen from a camera that goes ROUND THE ARM: from the
back of the hand, round the knuckles' outside, to the palm (the owner's test, 2026-11-29: does the padding stay
continuous, does the thumb emerge on the inside, does the cuff stay wrapped round the wrist). Plus the view matched
to the reference (design/kits/refs/work/target_glove.png). Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/glove_turn.py

Pose: JabRight's contact frame (the right arm straight out in front, the back of the hand up). Writes
animations/hand/out/_turn_<n>.png (grey and red rows) and _match_grey.png / _match_red.png.
THE MATCHED CAMERA (kept for every later comparison): looking down on the back of the hand from above and a little
in front, the wrist toward the top right of the picture, the thumb's side to the right, so the cuff and the
knuckle ridge both slope DOWN to the right as in the reference.
"""
import json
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
ARM = "Right Arm"
MATCH = dict(elevation=66.0, yaw=-24.0, roll=-20.0, scale=2.5)  # degrees; found by overlaying on the reference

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
group = body.vertex_groups[ARM].index
points = [body.matrix_world @ v.co for v in body.data.vertices if any(g.group == group and g.weight > 0.5 for g in v.groups)]
end = Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), min(p.z for p in points)))
bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, "boxer_glove.glb"))
glove = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
glove.parent, glove.parent_type, glove.parent_bone = rig, "BONE", ARM
bpy.context.view_layer.update()
glove.matrix_world = Matrix.Translation(end) @ Matrix.Translation(-arm_end)
bpy.context.view_layer.update()
rig.animation_data.action = action
if action and action.slots:
    rig.animation_data.action_slot = action.slots[0]
shots.setup(scene)
for ob in bpy.data.objects:
    if ob.name.startswith("Floor"):
        ob.hide_render = True
scene.render.use_stamp = False
scene.frame_set(10)
bpy.context.view_layer.update()

# the arm's own frame now: its axis (toward the fist), the back of the hand, the thumb's side
turn = (rig.matrix_world @ rig.pose.bones[ARM].matrix).to_3x3() @ rig.data.bones[ARM].matrix_local.to_3x3().inverted()
axis = (turn @ Vector((0, 0, -1))).normalized()
back = (turn @ Vector((0, 1, 0))).normalized()
thumb = (turn @ Vector((-1, 0, 0))).normalized()
fist = rig.matrix_world @ (rig.pose.bones[ARM].matrix @ (rig.data.bones[ARM].matrix_local.inverted() @ (rig.matrix_world.inverted() @ end)))
centre = fist - axis * 0.25  # the middle of the glove

data = bpy.data.cameras.new("Turn")
data.type = "ORTHO"
cam = bpy.data.objects.new("Turn", data)
scene.collection.objects.link(cam)
scene.camera = cam
shading = scene.display.shading
shading.light = "STUDIO"
shading.show_object_outline = False
shading.show_shadows = False


def shoot(name, toward_camera, up, scale, grey):
    data.ortho_scale = scale
    z = toward_camera.normalized()
    x = up.cross(z).normalized()
    y = z.cross(x)
    cam.matrix_world = Matrix.Translation(centre + z * 14) @ Matrix((x, y, z)).transposed().to_4x4()
    shading.color_type = "SINGLE" if grey else "TEXTURE"
    shading.single_color = (0.62, 0.62, 0.64)
    scene.render.resolution_x, scene.render.resolution_y = 520, 520
    scene.render.filepath = os.path.join(OUT, f"_{name}.png")
    bpy.ops.render.render(write_still=True)


# round the arm: 0 = square on the back of the hand, 90 = the outside, 180 = the palm (the wrist to the left)
for grey in (True, False):
    for index, angle in enumerate((0, 45, 90, 135, 180)):
        a = math.radians(angle)
        outside = -thumb
        way = back * math.cos(a) + outside * math.sin(a)
        shoot(f"turn_{'grey' if grey else 'red'}_{index}", way + axis * 0.18, -axis, 3.6, grey)
    # from the thumb's side too: how it joins the palm
    shoot(f"turn_{'grey' if grey else 'red'}_5", -back * 0.75 + thumb * 0.65 + axis * 0.15, -axis, 3.6, grey)
    # the matched view
    e, yaw, roll = (math.radians(MATCH[k]) for k in ("elevation", "yaw", "roll"))
    way = back * math.sin(e) + axis * math.cos(e) * math.cos(yaw) + thumb * math.cos(e) * math.sin(yaw)
    up = (-axis * math.cos(roll) + thumb * math.sin(roll))
    data.ortho_scale = MATCH["scale"]
    z = way.normalized()
    x = up.cross(z).normalized()
    y = z.cross(x)
    cam.matrix_world = Matrix.Translation(centre + z * 14) @ Matrix((x, y, z)).transposed().to_4x4()
    shading.color_type = "SINGLE" if grey else "TEXTURE"
    scene.render.resolution_x, scene.render.resolution_y = 800, 920
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = os.path.join(OUT, f"_match_{'grey' if grey else 'red'}.png")
    bpy.ops.render.render(write_still=True)
    scene.render.film_transparent = False
print("TURN done")
