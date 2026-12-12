"""Moonburst fifth version: the crescent prop keyed on the master's timeline (plan: "The crescent, a keyed prop").

  blender -b out/moon5/moonburst5.blend --python-exit-code 1 --python tools/moon5_crescent.py      (from study/masterclass)

A stand-in for timing and framing; the look comes later from the effect (fx_moon.py reads this prop's baked track).
  - The mesh: a flat crescent, 1 stud tall at scale 1, outer curve toward +x, horns at +-y, its origin on the inner middle
    (the grip), so it grows about the fist.
  - In the hand (14 to 109): a Child Of on the fighter's TRK-Hand.R, its inverse set on the hold (frame 70) so that there it
    stands upright, the horns above and below the fist, the outer curve facing away from the target. It turns with the hand.
  - Size (scale = height in studs): a sliver on 14, 4 studs on 44, +6 % strain pulses on 60 and 80 (the plan's swells),
    opening past its size as it leaves (109 to 110), 8 studs in flight.
  - Release (109) and flight (110 to 141): the hand's hold switched off on 110 and the flight keyed pose by pose: leaving
    along the tangent at about 50 studs a second and slowing to about 40, a half-stud rise then a dip into the chest, a
    one-stud bow toward the camera's (+x) side, upright with its outer curve leading, rolling a few degrees.
  - The lodge on 141 (the Chest constraint) is keyed once the target's slice pose exists.
Every value below is a key typed on a frame (the plan's starting numbers), not a formula run over frames."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "animations", "hand"))
import r6_rig  # noqa: E402
import q_rig  # noqa: E402

M = r6_rig.M
M3 = M.to_3x3()
sc = bpy.context.scene
cr = bpy.data.objects["Crescent"]
F = bpy.data.objects["Fighter"]


def crescent_mesh():
    """Outer circle R 0.5 at the origin, inner circle R 0.42 at (-0.17, 0): horns where they cross, 1 stud tall,
    shifted so the inner middle (the grip) is the origin."""
    k = 1.0  # the outer circle's diameter is the height
    grip = (-0.17 + 0.42) * k
    a_out = math.degrees(math.atan2(0.399, -0.3015))
    a_in = math.degrees(math.atan2(0.399, -0.1315))
    n = 24
    outer = [(0.5 * math.cos(math.radians(a_out - 2 * a_out * i / n)), 0.5 * math.sin(math.radians(a_out - 2 * a_out * i / n))) for i in range(n + 1)]
    inner = [(-0.17 + 0.42 * math.cos(math.radians(-a_in + 2 * a_in * i / n)), 0.42 * math.sin(math.radians(-a_in + 2 * a_in * i / n))) for i in range(1, n)]
    ring = [(x * k - grip, y * k) for x, y in outer + inner]
    m = len(ring)
    verts = [(x, y, 0.035) for x, y in ring] + [(x, y, -0.035) for x, y in ring]
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
    me = bpy.data.meshes.new("Crescent")
    me.from_pydata(verts, [], faces)
    me.materials.append(cr.data.materials[0])
    old = cr.data
    cr.data = me
    bpy.data.meshes.remove(old)


def hand_world(f):
    sc.frame_set(f)
    return F.matrix_world @ F.pose.bones["TRK-Hand.R"].matrix


def roblox_point(x, y, z):
    return M @ Vector((x, y, z))


def upright(bulge_rbx, roll_deg=0.0):
    """Blender rotation whose mesh +x (the outer curve) points along a Roblox-space direction (flattened), +y up."""
    b = (M3 @ Vector(bulge_rbx)).normalized()
    b.z = 0
    b.normalize()
    up = Vector((0, 0, 1))
    nrm = b.cross(up)
    R = Matrix((b, up, nrm)).transposed()  # columns: mesh x, y, z
    return Matrix.Rotation(math.radians(roll_deg), 3, b) @ R


def key_scale(f, s):
    cr.scale = (s, s, s)
    cr.keyframe_insert("scale", frame=f)


def key_basis(f, mat3, loc):
    cr.matrix_basis = Matrix.Translation(loc) @ mat3.to_4x4()
    cr.keyframe_insert("location", frame=f)
    cr.keyframe_insert("rotation_euler", frame=f)


crescent_mesh()
if cr.animation_data:
    cr.animation_data_clear()
cr.rotation_mode = "XYZ"
hand, chest = cr.constraints["Hand"], cr.constraints["Chest"]

# the grip on the hold: upright, outer curve away from the target (Roblox +z), the grip on the hand tracker
H70 = hand_world(70)
hand.inverse_matrix = H70.inverted()
hold = upright((0, 0, 1))
key_basis(0, hold, H70.translation)
key_basis(109, hold, H70.translation)

# the hand's hold, then free flight, then (later) the chest
for f, h, c in ((0, 1.0, 0.0), (109, 1.0, 0.0), (110, 0.0, 0.0)):
    hand.influence, chest.influence = h, c
    hand.keyframe_insert("influence", frame=f)
    chest.keyframe_insert("influence", frame=f)

# where it leaves: the evaluated world place on 109
sc.frame_set(109)
W109 = cr.matrix_world.copy()
rel = (W109.to_3x3().normalized().inverted() @ upright((0, 0, -1)))
print("release 109: world place (Roblox) %s; turn between the hand's crescent and the flight pose %.1f deg" % (
    tuple(round(v, 2) for v in M.inverted() @ W109.translation), math.degrees(rel.to_quaternion().angle)))

# size: born on 14, full in the hand on 44, two strain swells, open past its size as it leaves, flying size
# 3.6 studs in the hand, not the plan's 4: the fist sits at 3.1, not 3.4 (the hold's sink), and the plan brings the size
# down rather than the fist, so the lower horn keeps about 1.3 studs over the floor
for f, s in ((0, 0.0), (13, 0.0), (14, 0.15), (22, 0.65), (31, 1.6), (44, 3.6), (56, 3.6), (60, 3.82), (70, 3.64), (76, 3.64),
             (80, 3.86), (90, 3.7), (98, 3.7), (104, 3.75), (108, 3.9), (109, 4.4), (110, 8.8), (113, 8.0), (140, 8.0)):
    key_scale(f, s)

# flight, Roblox coords: leaves along the tangent (-z), bows a stud toward +x, rises half a stud, dips into the chest
start = M.inverted() @ W109.translation
path = ((110, (start.x + 0.3, start.y + 0.02, start.z - 0.9), 0.0),
        (117, (2.75, start.y + 0.3, -6.6), 3.0),
        (125, (2.45, start.y + 0.48, -13.2), -2.0),
        (133, (1.45, start.y + 0.28, -19.7), 3.0),
        (141, (0.15, 3.35, -25.3), 0.0))
prev = None
for f, p, roll in path:
    here = Vector(p)
    ahead = (here - prev) if prev is not None else Vector((0, 0, -1))
    turn = upright((ahead.x, 0, ahead.z), roll)
    if f == 110:
        turn = W109.to_3x3().normalized()  # leaves at the hand's own angle and turns to the flight pose by 117
    key_basis(f, turn, roblox_point(*p))
    prev = here

# the lodge, 141: the target's slice pose decides where the chest is. The grip sits so that at the lodged size (5 studs,
# reached on 150) half the blade's width, about 0.6 studs, is inside the chest, upright, outer curve leading; from 141
# the Chest constraint (inverse set on 141) carries it with the body
T = bpy.data.objects["Target"]
LODGED = 3.0  # a 5-stud blade swung its lower horn 1.3 under the floor once the target doubled over
sc.frame_set(141)
chest_w = T.matrix_world @ T.pose.bones["TRK-Chest"].matrix
torso = q_rig.part_world(T, "Torso").to_3x3().normalized()
fwd = (torso @ Vector((0, 0, -1))).normalized()
front = chest_w.translation + fwd * 0.5
depth = (0.5 - 0.25) * LODGED  # the outer curve's lead over the grip at the lodged size
grip = front + fwd * (depth / 2)
key_basis(141, upright(tuple(M.inverted().to_3x3() @ -fwd)), grip)
chest.inverse_matrix = chest_w.inverted()
for f, h, c in ((140, 0.0, 0.0), (141, 0.0, 1.0)):
    hand.influence, chest.influence = h, c
    hand.keyframe_insert("influence", frame=f)
    chest.keyframe_insert("influence", frame=f)
key_scale(141, 6.0)  # 8 would cut the floor at the chest's height
key_scale(150, LODGED)
# the sink-in (plan: "The press"): squeezed smaller as the target folds over the fist from 213. The chest carries it down
# about 0.55 by 223, so the size is cut to keep its lower horn off the floor (lowest point = grip height - 0.68 x size)
key_scale(213, LODGED)
key_scale(217, 2.7)
key_scale(223, 2.5)
key_scale(264, 2.2)
key_scale(266, 2.2)
key_scale(267, 0.001)  # the burst (267): the prop goes, the effect's dome and flung moons take over
print("lodge 141: chest front (Roblox) %s, grip %s" % (tuple(round(v, 2) for v in M.inverted() @ front),
                                                      tuple(round(v, 2) for v in M.inverted() @ grip)))

# the hand phase holds still in its own space; the flight is smooth; switches are steps
for fc in cr.animation_data.action.fcurves if hasattr(cr.animation_data.action, "fcurves") else []:
    pass
from bpy_extras import anim_utils  # noqa: E402
bag = anim_utils.action_get_channelbag_for_slot(cr.animation_data.action, cr.animation_data.action_slot)
for fc in bag.fcurves:
    for k in fc.keyframe_points:
        if "influence" in fc.data_path or k.co[0] < 110:
            k.interpolation = "CONSTANT"
        else:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    fc.update()
# the size keys in the hand ease (a growth, not steps)
for fc in bag.fcurves:
    if fc.data_path == "scale":
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
        fc.update()

for f in (14, 44, 70, 98, 109, 110, 117, 125, 133, 141, 150, 165, 213, 217, 223, 264, 266, 267, 300):
    sc.frame_set(f)
    w = cr.matrix_world
    low = min((w @ v.co).z for v in cr.data.vertices)
    print("f%d crescent at %s, height %.2f, lowest point %.2f above the floor" % (
        f, tuple(round(v, 2) for v in M.inverted() @ w.translation), cr.scale[0], low))
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", bpy.data.filepath)
