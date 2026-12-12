"""Cross Burn: hand the target over to its six loose parts on the break frame (plumbing only; the falls are keyed by hand).

"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b out/crossburn/crossburn.blend --python tools/cross_break.py -- [BREAK]

On BREAK (default 384) each Loose-<part> box is snapped onto where the rig has that part (read from what was keyed, the way
an animator copies a world transform) and keyed; the boxes show from BREAK and the rig's body hides; the two chest-wound
strokes are handed from the rig's chest tracker to Loose-Torso with a second Child Of whose inverse makes the hand-over
seamless (influences switch on BREAK, constant). The loose boxes are set to XYZ rotation so q_edit's obj keys work on them.
Prints the worst corner difference between each box and its part (must be ~0). Saves a checkpoint in versions/ first.
"""
import datetime
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "animations", "hand")))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BREAK = int(argv[0]) if argv else 384
sc = bpy.context.scene
T = bpy.data.objects["Target"]
body = bpy.data.objects["Target_Body"]
# box local (Blender x, y, z sized sx, sz, sy) -> the part's Roblox local (x, y, z) = (bx, bz, -by); a proper rotation
P = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

folder = os.path.dirname(bpy.data.filepath)
os.makedirs(os.path.join(folder, "versions"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "versions", "break_%s.blend" % datetime.datetime.now().strftime("%H%M%S")), copy=True)


def key_hide(ob, frame, hidden):
    ob.hide_viewport = ob.hide_render = hidden
    ob.keyframe_insert("hide_viewport", frame=frame)
    ob.keyframe_insert("hide_render", frame=frame)


sc.frame_set(BREAK)
worst = 0.0
for part in r6_rig.BONES:
    lp = bpy.data.objects["Loose-" + part]
    sx, sy, sz = r6_rig.SIZES[part] if part in r6_rig.SIZES else (1, 2, 1)
    pw = q_rig.part_world(T, part)
    lp.rotation_mode = "XYZ"
    lp.matrix_world = pw @ P
    bpy.context.view_layer.update()
    lp.keyframe_insert("location", frame=BREAK)
    lp.keyframe_insert("rotation_euler", frame=BREAK)
    for f, on in ((BREAK - 1, 0.0), (BREAK, 1.0)):
        lp["on"] = on
        lp.keyframe_insert('["on"]', frame=f)
    key_hide(lp, BREAK - 1, True)
    key_hide(lp, BREAK, False)
    worst = max(worst, max(abs(lp.matrix_world[i][j] - (pw @ P)[i][j]) for i in range(4) for j in range(4)))
    if part == "Head":  # the visible head is a 1.2 cube, not the 2x1x1 part
        lp.scale = (0.6, 1.2, 1.2)
        lp.keyframe_insert("scale", frame=BREAK)
key_hide(body, BREAK - 1, False)
key_hide(body, BREAK, True)

# the wound strokes ride the loose torso from the break on
sc.frame_set(BREAK)
lt = bpy.data.objects["Loose-Torso"]
for n in ("Wound1", "Wound2"):
    w = bpy.data.objects[n]
    c1 = w.constraints["Chest"]
    c2 = w.constraints.get("Loose") or w.constraints.new("CHILD_OF")
    c2.name, c2.target = "Loose", lt
    chest = T.matrix_world @ T.pose.bones[c1.subtarget].matrix
    c2.inverse_matrix = lt.matrix_world.inverted() @ chest
    for f, a, b in ((BREAK - 1, 1.0, 0.0), (BREAK, 0.0, 1.0)):
        c1.influence, c2.influence = a, b
        w.keyframe_insert('constraints["Chest"].influence', frame=f)
        w.keyframe_insert('constraints["Loose"].influence', frame=f)
    for fc in (w.animation_data.action.fcurves if hasattr(w.animation_data.action, "fcurves") else []):
        if "influence" in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("cross_break: frame %d, six loose parts snapped (worst matrix difference %.5f), body hidden, wounds handed to Loose-Torso" % (BREAK, worst))
