"""HardLand, the landing crouch after a hard landing (the Saitama landing), keyed in BLENDER on the project's R6 rig.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/hard_land_blender.py

Plan: design/push-dash-restart/landing-crouch-plan.md. The body lands already a third of the way down, sinks to its
deepest by frame 5 (fast, then slowing to a stop), eases up a little into the hold by 12, HOLDS STILL to 40 and rises
on an S-curve to standing by 70. The arms trail the torso by about three frames: the right one hangs down past the
right knee, the left one is thrown out to the side. Simple, no wobble: the hold is the same pose on both ends.

How it is keyed (no per-frame solver, no formulas in time): a handful of key poses on F-curves, Auto Clamped handles,
flat at the hold. Torso, head and arms are bone keys. The LEGS are a leg rig: per foot a Toe control on the floor at the
front edge of the sole, keyed once and never moved (foot locking), and a Knee control keyed at the beats; the leg stands
on its toe edge (COPY_TRANSFORMS) and aims at the Knee (DAMPED_TRACK), and the leg bone copies the result. So a knee
going forward lifts the heel instead of pushing the toe under the floor, and the sole cannot slide.

The pose numbers below are the key poses, in the game's root space (x right, y up, z back; studs, degrees): what a
pose looks like, not motion. Writes animations/hand/out/hard_land.json (every evaluated frame, r6 clip format, id and
name "HardLand") and animations/hand/hard_land.blend.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import r6_rig  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

NAME = "HardLand"
DEEP, HOLD, HOLD_END, UP, END = 5, 12, 40, 70, 72
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
JF = r6_rig.joint_frames()

# ---------------------------------------------------------------- the key poses
# TORSO: frame -> (drop, pitch forward, back, turn, roll)   drop = how far the torso centre is below standing
TORSO = {
    0: (0.35, 12, 0.03, 0, 0),        # contact: the fall carries straight into the sink
    DEEP: (1.06, 30, 0.16, -5, -3),   # the deepest, at once
    HOLD: (0.96, 26, 0.14, -5, -3),   # eased up a little: the hold
    HOLD_END: (0.96, 26, 0.14, -5, -3),
    UP: (0.0, 7, 0.0, 0, 0),          # standing, near the default Stance
    END: (0.0, 7, 0.0, 0, 0),
}
# ARMS: frame -> the way the arm points from the shoulder to the fist, in ROOT space (x right, y up, z back)
R_ARM = {
    0: (0.85, -0.55, -0.05),          # out from the air
    9: (0.58, -1.0, -0.66),           # hangs down, forward and out past the right knee
    HOLD_END: (0.58, -1.0, -0.66),
    UP: (0.12, -1.0, -0.12),
    END: (0.12, -1.0, -0.12),
}
L_ARM = {
    0: (-0.85, -0.45, 0.0),
    9: (-1.0, -0.28, 0.38),           # thrown out to the side and a little back
    HOLD_END - 2: (-1.0, -0.28, 0.38),
    UP - 4: (-0.14, -1.0, -0.06),
    END: (-0.14, -1.0, -0.06),
}
# HEAD: frame -> look up (degrees, relative to the torso), turn
HEAD = {0: (-4, 0), 7: (21, 4), HOLD_END: (19, 4), UP: (2, 0), END: (2, 0)}
# FEET: planted the whole clip. sole centre (x, z) and toe turn (degrees, + = toes out)
FEET = {"Right Leg": ((0.5, 0.10), 6), "Left Leg": ((-0.6, -0.12), 6)}
# KNEES: frame -> per leg (tilt forward, tilt out) in degrees: where the leg aims from its toe edge
KNEES = {
    0: {"Right Leg": (4, 0), "Left Leg": (5, 0)},
    DEEP: {"Right Leg": (15, 0), "Left Leg": (13, 0)},
    HOLD: {"Right Leg": (14, 0), "Left Leg": (12, 0)},
    HOLD_END: {"Right Leg": (14, 0), "Left Leg": (12, 0)},
    UP: {"Right Leg": (1, 0), "Left Leg": (1, 0)},
    END: {"Right Leg": (1, 0), "Left Leg": (1, 0)},
}
FAST_START = {"Torso": 0}  # the first key of these leaves at speed (the fall goes on into the sink)


# ---------------------------------------------------------------- pose maths (Roblox axes)
def rot_x(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")


def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


def rot_z(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def torso_part(drop, pitch, back, turn, roll):
    return Matrix.Translation((0, -drop, back)) @ rot_y(turn) @ rot_z(roll) @ rot_x(-pitch)


def transform(name, part_in_parent):
    """The Motor6D Transform that puts a part there: Part = Parent * C0 * T * C1^-1."""
    c0, c1 = JF[name]
    return c0.inverted() @ part_in_parent @ c1


def pinned(name, rot):
    """A limb turned by `rot` (in the torso's space) about its own joint, the joint staying put."""
    c0, c1 = JF[name]
    p = c0.translation - (rot.to_3x3() @ c1.translation)
    return Matrix.Translation(p) @ rot


def aim(direction):
    """The arm's turn that points its length (part -Y) along `direction`, its front kept forward."""
    y = -Vector(direction).normalized()
    x = y.cross(Vector((0, 0, 1))).normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_4x4()


def torso_at(f):
    """The torso's pose at frame f, read off its keys the way the curve passes them (only to aim the arms against)."""
    keys = sorted(TORSO)
    if f in TORSO:
        return torso_part(*TORSO[f])
    a = max(k for k in keys if k <= f)
    b = min(k for k in keys if k >= f)
    s = (f - a) / (b - a)
    s = s * s * (3 - 2 * s)
    return torso_part(*[u + (v - u) * s for u, v in zip(TORSO[a], TORSO[b])])


# ---------------------------------------------------------------- the scene
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, NAME)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = False, "Action", 0, END
memory = {}

for f, values in TORSO.items():
    memory = key_values(rig, bag, f, "Torso", r6_rig.read_values(transform("Torso", torso_part(*values))), memory=memory)
for arm, keys in (("Right Arm", R_ARM), ("Left Arm", L_ARM)):
    for f, direction in keys.items():
        torso = torso_at(f)
        local = torso.to_3x3().inverted() @ Vector(direction)
        memory = key_values(rig, bag, f, arm, r6_rig.read_values(transform(arm, pinned(arm, aim(local)))), memory=memory)
for f, (up, turn) in HEAD.items():
    memory = key_values(rig, bag, f, "Head", r6_rig.read_values(transform("Head", pinned("Head", rot_y(turn) @ rot_x(up)))),
                        memory=memory)

# ---------------------------------------------------------------- the leg rig
base = bpy.data.objects.new("RootSpace", None)
scene.collection.objects.link(base)
base.matrix_world = rig.matrix_world @ r6_rig.M


def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.empty_display_size, e.empty_display_type = size, shape
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = local
    return e


toes, knees = {}, {}
for leg, ((x, z), toe_out) in FEET.items():
    side = 1 if leg == "Right Leg" else -1
    turn = rot_y(-side * toe_out)
    edge = Vector((x, r6_rig.ROOT_HEIGHT * -1, z)) + turn.to_3x3() @ Vector((0, 0, -0.5))  # front edge of the sole
    toe = empty("Toe." + leg[0], base, Matrix.Translation(edge) @ turn, 0.6, "CIRCLE")
    toe.rotation_mode = "XYZ"
    for f in (0, END):  # planted: the same key at both ends
        toe.keyframe_insert("location", frame=f)
        toe.keyframe_insert("rotation_euler", frame=f)
    knee = empty("Knee." + leg[0], base, Matrix.Identity(4), 0.25, "SPHERE")
    for f, legs in KNEES.items():
        forward, out = legs[leg]
        way = turn.to_3x3() @ Vector((side * math.sin(math.radians(out)), math.cos(math.radians(forward)),
                                      -math.sin(math.radians(forward))))
        knee.location = edge + 2 * way.normalized()
        knee.keyframe_insert("location", frame=f)
    ctl = empty("Leg." + leg[0], None)
    c = ctl.constraints.new("COPY_TRANSFORMS")
    c.target = toe
    c = ctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = knee, "TRACK_Y"
    part = empty("LegPart." + leg[0], ctl, Matrix.Translation((0, 1, 0.5)))  # the leg's centre, from its toe edge
    joint = empty("LegJoint." + leg[0], part, JF[leg][1])
    c = rig.pose.bones[leg].constraints.new("COPY_TRANSFORMS")
    c.name = "Leg rig"
    c.target = joint
    toes[leg], knees[leg] = toe, knee

# ---------------------------------------------------------------- the curves: Auto Clamped, flat at the hold
from bpy_extras import anim_utils  # noqa: E402


def shape(channelbag, fast_start):
    for fc in channelbag.fcurves:
        for p in fc.keyframe_points:
            p.interpolation = "BEZIER"
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        if fast_start(fc):  # leaves its first key at speed: the fall carries on into the sink
            fc.keyframe_points[0].handle_right_type = "VECTOR"
        fc.update()


shape(bag, lambda fc: fc.data_path.split('"')[1] in FAST_START)
for item in list(toes.values()) + list(knees.values()):
    data = item.animation_data
    shape(anim_utils.action_get_channelbag_for_slot(data.action, data.action_slot), lambda fc, item=item: item in knees.values())


# ---------------------------------------------------------------- bake the evaluated rig, with the readouts
def obb(m, size):
    return m, Vector(size) / 2


def overlap(a, b):
    """Separating-axis test between two boxes (matrix, half sizes). Returns the smallest push depth, or 0."""
    (ma, ha), (mb, hb) = a, b
    ra, rb = ma.to_3x3(), mb.to_3x3()
    axes = [ra.col[i] for i in range(3)] + [rb.col[i] for i in range(3)]
    axes += [ra.col[i].cross(rb.col[j]) for i in range(3) for j in range(3)]
    d = mb.translation - ma.translation
    least = 1e9
    for ax in axes:
        if ax.length < 1e-6:
            continue
        ax = ax.normalized()
        pa = sum(abs(ra.col[i].dot(ax)) * ha[i] for i in range(3))
        pb = sum(abs(rb.col[i].dot(ax)) * hb[i] for i in range(3))
        gap = pa + pb - abs(d.dot(ax))
        if gap <= 0:
            return 0.0
        least = min(least, gap)
    return least


SIZES = dict(r6_rig.SIZES, Head=(1.25, 1.25, 1.25))  # the R6 head mesh, not its 2x1x1 part box
frames, notes = [], []
pins = {}
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
    pm = r6_rig.part_matrices(rig)
    low = min((pm[lg] @ Vector((x, -1, z))).y for lg in ("Right Leg", "Left Leg") for x in (-0.5, 0.5) for z in (-0.5, 0.5))
    hits = []
    for arm in ("Right Arm", "Left Arm"):
        for other in ("Right Leg", "Left Leg", "Head"):
            depth = overlap(obb(pm[arm], SIZES[arm]), obb(pm[other], SIZES[other]))
            if depth > 0.02:
                hits.append(f"{arm}/{other} {depth:.2f}")
    legs_cross = overlap(obb(pm["Right Leg"], SIZES["Right Leg"]), obb(pm["Left Leg"], SIZES["Left Leg"]))
    if legs_cross > 0.02:
        hits.append(f"legs {legs_cross:.2f}")
    tops = []
    for lg in ("Right Leg", "Left Leg"):
        top_local = pm["Torso"].inverted() @ (pm[lg] @ Vector((0, 1, 0)))
        sole_edge = pm[lg] @ Vector((0, -1, -0.5))
        pins.setdefault(lg, sole_edge.copy())
        ahead = (pm[lg] @ Vector((0, 1, 0))).z - (pm[lg] @ Vector((0, -1, 0))).z  # < 0: knee in front of the sole
        tops.append(f"{lg[0]} top({top_local.x:.2f},{top_local.y:.2f},{top_local.z:.2f}) knee-ahead {-ahead:.2f} "
                    f"toe-slide {(sole_edge - pins[lg]).length:.3f}")
    head = (pm["Head"] @ Vector((0, 0.5, 0))).y
    fists = [(pm[a] @ Vector((0, -1, 0))).y + 3 for a in ("Right Arm", "Left Arm")]
    notes.append(f"{f:3d} torso {pm['Torso'].translation.y:+.2f} crown {head + 3:.2f} fists {fists[0]:.2f}/{fists[1]:.2f} "
                 f"low {low + 3:+.3f} | " + " | ".join(tops) + ("  HITS " + ", ".join(hits) if hits else ""))

clip = {"id": NAME, "name": NAME, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}}
                 for f, v in enumerate(frames)]}
os.makedirs(os.path.join(ROOT, "animations", "hand", "out"), exist_ok=True)
out = os.path.join(ROOT, "animations", "hand", "out", "hard_land.json")
json.dump([clip], open(out, "w"))
print("\n".join(notes))
scene.frame_set(HOLD)
blend = os.path.join(ROOT, "animations", "hand", "hard_land.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", NAME, "->", out, blend)
