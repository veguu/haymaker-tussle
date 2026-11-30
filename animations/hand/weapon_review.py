"""The kit models ON THE MOVING RIG: each weapon worn by the R6 rig in its own clip, at rest and at the action
frame that shows its shape best, from the game camera, a front three-quarter and the side. Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/weapon_review.py -- glove|katana|axe|bow|all

The glove case also renders the shape alone in one grey material (the owner's acceptance check, 2026-11-29: "I
should recognize a boxing glove ... from the shape alone") and the old glove (boxer_glove_v1.glb) in the same
guard pose from the same angle. Writes animations/hand/out/review_<case>.png.

How each piece is worn (the game must weld the MeshPart the same way):
  glove   the arm's end face on the model's `arm_end` (boxer_glove.json); the thumb toward the body, so the
          glove is mirrored on whichever arm has the body on its other side
  katana, axe   the handle through the RIGHT hand, standing square to the arm along the arm's own front, edge down
  bow     the grip in the LEFT hand the same way, its back toward the arm's end (toward the target when aimed)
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
WHICH = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "all"
TURN = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # model +Z -> the arm's front (-Y), model -Y -> down
shots.VIEWS["three"] = ((6.5, -9.5, 5.2), (0, -0.8, 3.3), None)  # front three-quarter, from the character's left
shots.VIEWS["three_r"] = ((-6.5, -9.5, 5.2), (0, -0.8, 3.3), None)  # and from its right


def open_clip(blend):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, blend))
    for ob in list(bpy.data.objects):
        if ob.parent_type == "BONE" or ob.name == "Floor" or ob.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(ob, do_unlink=True)
    scene = bpy.context.scene
    scene.frame_set(int(scene.frame_start))
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    # the rest pose, for measuring where the arms are
    return scene, rig


def arm_box(arm):
    body = bpy.data.objects[r6_rig.BODY_NAME]
    group = body.vertex_groups[arm].index
    points = [body.matrix_world @ v.co for v in body.data.vertices
              if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    centre = Vector((sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points), 0))
    return centre, min(p.z for p in points)


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    return [ob for ob in bpy.data.objects if ob not in before and ob.type == "MESH"][0]


def wear(rig, ob, arm, world):
    """Parents `ob` to the arm bone so that, with the rig at REST, it sits at `world`."""
    action = rig.animation_data.action
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", arm
    bpy.context.view_layer.update()
    ob.matrix_world = world
    bpy.context.view_layer.update()
    rig.animation_data.action = action
    if action and action.slots:
        rig.animation_data.action_slot = action.slots[0]


def wear_glove(rig, arm, model="boxer_glove", arm_end=None):
    if arm_end is None:
        with open(os.path.join(MODELS, "boxer_glove.json"), encoding="utf-8") as handle:
            arm_end = json.load(handle)["arm_end"]
    centre, low = arm_box(arm)
    ob = load(model)
    flip = Matrix.Diagonal((-1 if centre.x < 0 else 1, 1, 1, 1))  # the model's thumb is on -X: toward the body
    wear(rig, ob, arm, Matrix.Translation((centre.x, centre.y, low)) @ flip @ Matrix.Translation(-Vector(arm_end)))
    return ob


def wear_weapon(rig, arm, model, grip):
    centre, low = arm_box(arm)
    ob = load(model)
    wear(rig, ob, arm, Matrix.Translation((centre.x, centre.y, low + 0.3)) @ TURN @ Matrix.Translation((0, 0, -grip)))
    return ob


def sheet(scene, name, frames, labels, views, grey=False):
    cameras = shots.setup(scene)
    shading = scene.display.shading
    shading.color_type = "SINGLE" if grey else "TEXTURE"
    shading.single_color = (0.62, 0.62, 0.64)
    path = shots.contact_sheet(scene, cameras, frames, labels, OUT, name, views=views)
    print("SHEET", path)
    return path


def glove():
    views = ("three", "three_r", "side", "game")
    scene, rig = open_clip("jab_right.blend")
    for arm in ("Right Arm", "Left Arm"):
        wear_glove(rig, arm)
    sheet(scene, "review_glove_grey", [1, 10], ["guard", "jab"], views, grey=True)
    scene, rig = open_clip("jab_right.blend")
    for arm in ("Right Arm", "Left Arm"):
        wear_glove(rig, arm)
    sheet(scene, "review_glove", [1, 10], ["guard", "jab"], views)
    scene, rig = open_clip("jab_right.blend")
    for arm in ("Right Arm", "Left Arm"):
        wear_glove(rig, arm, "boxer_glove_v1", (0.11, 0.0, 0.3))
    sheet(scene, "review_glove_v1", [1, 10], ["guard (old)", "jab (old)"], views)
    scene, rig = open_clip("box_hook.blend")
    for arm in ("Right Arm", "Left Arm"):
        wear_glove(rig, arm)
    sheet(scene, "review_glove_hook", [10], ["hook"], ("side", "three_r"))


def katana():
    scene, rig = open_clip("samcut1.blend")
    wear_weapon(rig, "Right Arm", "samurai_katana", 0.6)
    sheet(scene, "review_katana", [1, 8, 10], ["rest", "raised", "diagonal cut"], ("three_r", "side", "game"))


def axe():
    scene, rig = open_clip("axecut3.blend")
    wear_weapon(rig, "Right Arm", "greataxe_axe", 1.7)
    sheet(scene, "review_axe", [1, 10, 12], ["rest", "raised", "overhead chop"], ("three_r", "side", "game"))


def bow():
    scene, rig = open_clip("bowshotfull.blend")
    wear_weapon(rig, "Left Arm", "archer_bow", 2.45)
    sheet(scene, "review_bow", [1, 14, 16], ["rest", "full draw", "release"], ("three", "side", "game"))


for case in ((glove, katana, axe, bow) if WHICH == "all" else ({"glove": glove, "katana": katana, "axe": axe, "bow": bow}[WHICH],)):
    case()
