"""How the bow sits in the hand: as the game holds it now (KitWeapons Bow.Beside 0.58, the bow BESIDE the fist) next
to the bow through the fist (Beside 0), in the guard and at full draw, from the bow's side (like the R6 reference,
gallery sheet 115, `q6D0GlHKyNM`) and from behind (the game camera). The owner, 2026-12-02: "archer is still
holding the bow wrong". Nothing is exported.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_grip_compare.py -- [beside ...]

Writes design/kits/out/export/bow_grip_compare.png.
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[: sys.argv.index("--")] + ["--", "none"] if "--" in sys.argv else sys.argv + ["--", "none"]
import brief_views as views  # noqa: E402  (its own run is switched off by the "none" argument)

SIDES = [float(a) for a in args] if args else [-0.58, 0.0]


def posed(blend, frame, drawn, beside):
    scene, rig, body = views.open_clip(blend, frame)
    bow = views.load("archer_bow_drawn" if drawn else "archer_bow")
    grip = views.BOW_DRAWN_GRIP if drawn else views.BOW_REST_GRIP
    views.hold(rig, body, bow, "Left Arm", 0.0, grip=grip, beside=beside)
    if drawn:
        views.nock_arrow(views.load("archer_arrow"), bow, grip)
    views.studio(empty=False)
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    # The stave (model z) and the bow's facing (model -y, the way an arrow leaves) in the character's own space as
    # Roblox writes it (x right, y up, z BACK), to compare with the same numbers measured on the game's weld.
    m = bow.matrix_world.to_3x3()
    def rbx(v):
        v = v.normalized()
        return f"({-v.x:.2f},{v.z:.2f},{v.y:.2f})"
    print(f"AXES {blend} f{frame} beside {beside}: stave {rbx(m.col[2])} facing {rbx(-m.col[1])}")
    return scene, bow, grip


rows = []
for beside in SIDES:
    row = []
    label = "now (beside the fist)" if abs(beside + 0.58) < 1e-3 else f"beside {beside:+.2f}" + (" (through the fist)" if beside == 0 else "")
    for blend, frame, drawn, pose in (("bow_guard.blend", 1, False, "guard"), ("bowshotfull.blend", 14, True, "full draw")):
        scene, bow, grip = posed(blend, frame, drawn, beside)
        focus = bow.matrix_world @ grip
        focus = Vector((focus.x * 0.5, focus.y * 0.5, 3.4))
        cam = views.camera(scene, focus + Vector((13, -6, 1.0)), focus, 7.5, (440, 440))
        row.append(views.shot(scene, f"grip_{len(rows)}_{frame}_side", f"{label} | {pose} | bow side"))
        views.aim(cam, focus + Vector((-5, 11, 4)), focus, 7.5)
        row.append(views.shot(scene, f"grip_{len(rows)}_{frame}_back", f"{label} | {pose} | behind"))
    rows.append(row)
path = views.shots.sheet(rows, os.path.join(views.MODELS, "bow_grip_compare.png"))
for row in rows:
    for cell in row:
        os.remove(cell)
print("SHEET", path)
