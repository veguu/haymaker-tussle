"""Review films of InfUlt v3 at real speed (60 fps), plan v3 section 9, with a floor and a STAND-IN target (R6 boxes;
the target clip InfUltHit is not built yet).

  blender -b animations/flashover/infult_v3.blend --python animations/flashover/films_v3.py -- <out folder>

shots.mp4  the plan's shot cameras cut on their frames: A 0-18 (shot 1), hidden 19-40, B 41-46 (empty-chest insert),
           C 47-100 (press camera along the forearm), E 101-142 (shot 3's side camera; shot 4 travels with the target in
           the game and is filmed in Studio), F 143-254 (shot 5).
side.mp4   G: the plain side view of the whole clip, nothing hidden.
Cameras are in his root space (x right, y up, -z toward the target); fov is vertical, as Roblox's FieldOfView.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.getcwd(), "animations", "hand"))
import shots  # noqa: E402

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
base = bpy.data.objects["RootSpace"]
sc.display.shading.color_type = "OBJECT"
GAP = 3.015                     # target torso centre at z -GAP in his root space (plan section 3)


def box(name, size, loc, col, parent):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name, o.scale, o.color = name, size, col
    o.parent, o.matrix_parent_inverse, o.location = parent, Matrix.Identity(4), loc
    return o


box("Floor", (60, 0.02, 60), (0, -3.01, -6), (0.35, 0.36, 0.38, 1), base)
tgt = bpy.data.objects.new("Target", None)
sc.collection.objects.link(tgt)
tgt.parent, tgt.matrix_parent_inverse = base, Matrix.Identity(4)
for n, s, l in (("T_Torso", (2, 2, 1), (0, 0, 0)), ("T_Head", (1.2, 1, 1.2), (0, 1.5, 0)), ("T_RA", (1, 2, 1), (1.5, 0, 0)),
                ("T_LA", (1, 2, 1), (-1.5, 0, 0)), ("T_RL", (1, 2, 1), (0.5, -2, 0)), ("T_LL", (1, 2, 1), (-0.5, -2, 0))):
    box(n, s, l, (0.78, 0.55, 0.42, 1), tgt)
# the stand-in: still to the hit, the 0.12 settle over 47-52 (plan section 3), still to 119, then thrown (a stand-in arc)
PUSH = [(47, 0), (48, 0.055), (49, 0.09), (50, 0.11), (52, 0.12)]
for f in range(0, sc.frame_end + 1):
    push = 0.0 if f < 47 else next((p for g, p in reversed(PUSH) if f >= g), 0.12)
    z, y = -GAP - push, 0.0
    if f > 119:
        t = (f - 119) / 60
        z -= 30 * t
        y = 9 * t - 4.9 * t * t
    tgt.location = (0, y, z)
    tgt.keyframe_insert("location", frame=f)

# the attacker is hidden from GO (18) until he reappears (41): only in the shot film
body = [o for o in bpy.data.objects if o.type == "MESH" and o.parent and o.parent.name == "R6"]


def hide(on):
    for o in body:
        for f, h in ((0, False), (19, on), (41, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
        for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
            for p in fc.keyframe_points:
                p.interpolation = "CONSTANT"


def cam(name, loc, look, fov):
    data = bpy.data.cameras.new(name)
    data.sensor_fit, data.angle, data.clip_start = "VERTICAL", math.radians(fov), 0.05
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    ob.parent, ob.matrix_parent_inverse = base, Matrix.Identity(4)
    ob.location = loc
    # built by hand: to_track_quat's up axis points at Blender's Z, but root space is Y-up (it rolled the films 90 degrees)
    f = (Vector(look) - Vector(loc)).normalized()
    r = f.cross(Vector((0, 1, 0))).normalized()
    u = r.cross(f)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Matrix((r, u, -f)).transposed().to_quaternion()
    return ob


A = cam("A_shot1", (3.6, 0.5, -11.4), (0, 0.1, 0), 30)
B = cam("B_insert", (-1.5, 1.0, -2.0), (0, 0.3, -2.515), 45)
C = cam("C_press", (1.18, 0.16, 0.53), (0.4, 0.3, -2.48), 45)
E = cam("E_shot3", (11, -0.6, -1.51), (0, 0.3, -1.51), 46)
F = cam("F_shot5", (5.6, -1.5, 7.2), (0.4, 3, -10), 68)
G = cam("G_side", (11, -0.6, -1.51), (0, 0.3, -1.51), 46)

hide(False)
print("VIDEO", shots.render_mp4(G, os.path.join(out, "side.mp4"), 0, sc.frame_end, fps=60))
hide(True)
for f, c in ((0, A), (41, B), (47, C), (101, E), (143, F)):
    m = sc.timeline_markers.new("cut%d" % f, frame=f)
    m.camera = c
print("VIDEO", shots.render_mp4(A, os.path.join(out, "shots.mp4"), 0, sc.frame_end, fps=60))
