"""HardLand, the landing crouch after a hard landing (a superhero landing), keyed in BLENDER on the project's R6 rig.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/hard_land_blender.py

Plan: design/push-dash-restart/landing-crouch-plan.md (second version: the first one slid both legs up into the torso
and read as the body shrinking, with both arms out like a shrug). The pose is now taken from R6 references, not from a
real body: R6 has no knee, so the depth comes from ANGLED legs. The right leg is the kneeling leg, thrown back on a long
diagonal standing on its toe edge (the top of the leg, the knee, low and forward, the foot far behind). The left leg is
the front leg, laid out as the references do it (fix 2026-12-11, owner: "always follow the ref"): the whole leg is slid
forward and up into the pitched torso, its foot planted ahead with the top of the leg behind it (tilted back 18), heel
first. The hips drop and the torso pitches well forward. The right hand reaches down toward the floor by the front
foot; the left arm is held down and out to the side for balance. The head comes up to look ahead.

Timing (fix 2026-12-11, owner: "leg movement looks weird especially the start and easing"): lands with both legs
nearly under the hips and the torso only 0.10 down; the torso leads the sink (leaves frame 0 at speed, two thirds of
the way down by 5) and slows heavily into the hold by 12, with no overshoot and no ease back up; the legs follow a frame
or two behind (the front foot reaches forward just off the floor and plants heel first at 6 as the hips drop; the back
foot swings back and plants on its toe edge at 7, as in the references: toolbox 6:107428963708793 tilts its back leg
2-3 frames after the torso starts down). HOLDS STILL 12-40 (arms keyed at 12 too, so the fists do not drift), rises on
an S-curve to standing by 70; the back foot steps in first (lifts 41, 0.26 up at 49, plants under the hip at 55), then
the front foot steps back in under its hip (lifts 58, plants 66). 72 frames at 60 fps.

How it is keyed (no per-frame solver, no formulas in time): a handful of key poses on F-curves, Auto Clamped handles,
flat at the hold. Torso, head and arms are bone keys. The LEGS are a leg rig: per foot a control at the sole edge it
pivots on (the toe edge for the kneeling leg, the heel edge for the front leg; planted through the landing and the
hold = foot locking; both step in during the rise), and a Knee control keyed at the same beats; the leg stands on that
edge (COPY_TRANSFORMS) and aims at the Knee (DAMPED_TRACK), and the leg bone copies the result. So a tilting leg
lifts its other edge instead of pushing it under the floor, and the planted edge cannot slide.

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
from hand_actions import key_values, new_clip  # noqa: E402

NAME = "HardLand"
DEEP, HOLD, HOLD_END, UP, END = 5, 12, 40, 70, 72
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
JF = r6_rig.joint_frames()

# ---------------------------------------------------------------- the key poses
# TORSO: frame -> (drop, pitch forward, back, turn, roll). drop = how far the torso centre is below standing;
# back < 0 = the torso carried forward over the front knee. turn > 0 brings the right shoulder forward (toward the
# reaching hand), roll < 0 dips the right side.   R6 references: drop 0.9-1.4, pitch 30-45, forward 0.1-0.9.
HOLD_DROP = 0.72  # fourth fix: the references' hold with the body raised by the depth their back foot sinks
TORSO = {
    0: (0.10, 8, -0.04, 0, 0),          # contact: barely down yet, but falling fast (the first key leaves at speed)
    DEEP: (0.52, 31, -0.30, 5, -3),     # two thirds of the way down: the fast part of the sink
    HOLD: (HOLD_DROP, 43, -0.44, 7, -5),  # a long, heavy slow-down into the hold (no overshoot, no ease back up)
    HOLD_END: (HOLD_DROP, 43, -0.44, 7, -5),
    46: (0.70, 38, -0.60, 5, -4),       # the rise goes FORWARD: the body rolls onto the front foot as the back leg lifts
    54: (0.40, 22, -1.02, 3, -2),       # ... and travels on over it while the back leg swings through under it
    UP: (0.0, 7, -1.45, 0, 0),          # standing a step further forward, over both feet
    END: (0.0, 7, -1.45, 0, 0),
}
# ARMS: frame -> the way the arm points from the shoulder to the fist, in ROOT space (x right, y up, z back)
R_ARM = {                               # the reaching hand: down and a little forward, toward the floor
    0: (0.62, -0.78, 0.05),             # out from the air
    7: (0.10, -0.92, -0.40),
    HOLD: (0.10, -0.92, -0.40),  # keyed at the hold too, so the fist does not drift while the torso settles
    HOLD_END: (0.10, -0.92, -0.40),
    54: (0.40, -0.90, -0.10),            # a little out from the side while the back leg swings through past it
    UP - 2: (0.12, -1.0, -0.10),
    END: (0.12, -1.0, -0.10),
}
L_ARM = {                               # the balance arm: down, out a little and back (not flung out)
    0: (-0.62, -0.78, 0.05),
    8: (-0.86, -0.44, 0.26),
    HOLD: (-0.86, -0.44, 0.26),
    HOLD_END: (-0.86, -0.44, 0.26),
    UP: (-0.14, -1.0, -0.06),
    END: (-0.14, -1.0, -0.06),
}
# HEAD: frame -> look up (degrees, relative to the torso), turn
HEAD = {0: (-4, 0), 7: (30, -3), HOLD_END: (28, -3), UP: (2, 0), END: (2, 0)}
# LEGS: per leg, frame -> (edge x, edge z, lift, tilt forward, tilt out). The edge is the sole edge the leg pivots on:
# the TOE edge (front of the sole) for the kneeling leg, the HEEL edge (back of the sole) for the front leg, whose foot
# is ahead of its top. lift raises it off the floor; tilt forward = how far the leg's top leans ahead of its sole
# (negative: the foot ahead of the top); tilt out = the top leaning out past the foot (foot tucked in under it).
# R6 references, measured (fix 2026-12-11, the owner: "always follow the ref"):
#   front leg: toolbox 6:107428963708793 -16 to -19 in its hold, redcube iamfishyhehe|120 -23, OUSMANEJUMP -13; its
#     foot 0.5-0.8 ahead of its top and 1.1-1.5 ahead of the root; its top slid up INTO the torso (torso space y +0.1
#     to +0.3, against -1.0 at the hip) and forward (torso space z -0.4 to -0.5), i.e. the whole leg is moved forward
#     along the pitched torso, the foot leading, not hinged out from the hip.
#   back leg: 50 in the toolbox hold (redcube 50 -> 71, OUSMANE 39 -> 71 at their deepest), tilted out 15 (foot under
#     the body), foot 1.5-1.75 behind, its top kept at the hip (torso space y -1.0) 1.27-1.43 above the floor.
TOE_OUT = 6  # toes turned out, degrees, the whole clip
HEEL = {"Left Leg"}  # legs that pivot on the back edge of the sole
# Back leg, fourth fix (2026-12-11, owner: "the biggest problem was the back leg"): the references hang it FROM THE HIP
# (torso space 0.50, -1.00, 0.00), tilted 50, out 15, the foot tucked in under the body, and sink its far end 0.4 into
# the floor. Ours had its top slid 0.43 up into the torso and its sole hovering on one corner, so it read as kicked out.
# Now its top sits at the hip and the whole body is raised (HOLD_DROP) by what their foot sinks, instead.
# A key given as ("top", (x, y, z) in TORSO space, tilt forward, tilt out) places the leg by its top: the swing in the
# rise is keyed that way, the top sliding up into the hip and travelling forward with the body while the leg rotates.
BACK_HOLD = ("top", (0.50, -0.88, 0.02), 55, 9, "planted")  # tilt 55: the references 50-55
LEGS = {
    "Right Leg": {                      # the kneeling leg: lands under the hip, then trails back onto its toe edge
        0: (0.58, 0.05, 0.08, 14, 4),   # contact: under the hip, just off the floor
        3: (0.40, 0.66, 0.12, 32, 7),   # swinging back behind the falling hips, a frame or two behind the torso
        7: BACK_HOLD,                   # planted on its toe edge, after the torso's fast part
        HOLD: BACK_HOLD,
        HOLD_END: BACK_HOLD,
        # The rise (owner: "it should swing forwards on the ease back, not backwards"; "it needs to swing not just
        # shift, like it would go under the torso, rotated flat, and then out with the foot swinging forward"; "it must
        # also shift forwards during the swing"). One step, the foot only ever moving forward:
        43: ("top", (0.54, -0.80, -0.10), 60, 8),   # the foot peels off the floor, the top starting forward
        48: ("top", (0.60, -0.50, -0.55), 80, 4),   # under the torso, rotated flat: knee end forward, foot tucked up
        53: ("top", (0.58, -0.42, -0.70), 30, 1),   # the foot swings down and through under the body ...
        57: ("top", (0.56, -0.40, -0.36), -13, 0),  # ... and out in front, the foot leading last
        62: (0.58, -2.20, 0.10, -7, 0),              # plants ahead heel first, the body still coming over it
        66: (0.58, -2.20, 0.03, -2, 0),
        UP: (0.58, -2.20, 0.0, 0, 0),
        END: (0.58, -2.20, 0.0, 0, 0),
    },
    "Left Leg": {                       # the front leg: reaches forward heel first and plants as the hips drop
        0: (-0.58, -0.10, 0.06, -6, 0),
        3: (-0.68, -0.62, 0.10, -12, -2),
        6: (-0.72, -0.82, 0.0, -16, -7),  # the heel plants as the torso finishes its fast drop
        HOLD: (-0.72, -0.82, 0.0, -18, -9),
        HOLD_END: (-0.72, -0.82, 0.0, -18, -9),
        50: (-0.72, -0.82, 0.0, -8, -5),   # stays planted: the body rises onto it and travels over it
        UP: (-0.72, -0.82, 0.0, 0, 0),     # the foot rolls flat, the body now over it
        END: (-0.72, -0.82, 0.0, 0, 0),
    },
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
for leg, keys in LEGS.items():
    side = 1 if leg == "Right Leg" else -1
    turn = rot_y(-side * TOE_OUT)
    heel = leg in HEEL
    toe = empty("Toe." + leg[0], base, turn, 0.6, "CIRCLE")
    toe.rotation_mode = "XYZ"
    knee = empty("Knee." + leg[0], base, Matrix.Identity(4), 0.25, "SPHERE")
    for f, key in keys.items():
        if key[0] == "top":  # placed by its top: the sole edge is worked back from where the top of the leg sits
            _, top_in_torso, forward, out, *planted = key
            top = torso_at(f) @ Vector(top_in_torso)
            way = (turn.to_3x3() @ Vector((side * math.sin(math.radians(out)), math.cos(math.radians(forward)),
                                           -math.sin(math.radians(forward))))).normalized()
            back = turn.to_3x3() @ Vector((0, math.sin(math.radians(forward)), math.cos(math.radians(forward))))
            edge = top - 2 * way - (-0.5 if heel else 0.5) * back
            x, z = edge.x, edge.z
            lift = edge.y + r6_rig.ROOT_HEIGHT - 0.5 * math.sin(math.radians(abs(out))) - 0.008
            print(f"{leg} {f}: edge x {x:+.2f} z {z:+.2f} lift {lift:+.3f} (tilt {forward}, out {out})")
            lift = 0.0 if planted else max(lift, 0.0)  # a planted key stands on the floor
        else:
            x, z, lift, forward, out = key
        # a leg tilted out stands on the outer corner of its toe edge: lift it by that much so the inner one stays up
        edge = Vector((x, -r6_rig.ROOT_HEIGHT + lift + 0.5 * math.sin(math.radians(abs(out))) + 0.008, z))
        toe.location = edge
        toe.keyframe_insert("location", frame=f)
        toe.keyframe_insert("rotation_euler", frame=f)
        way = turn.to_3x3() @ Vector((side * math.sin(math.radians(out)), math.cos(math.radians(forward)),
                                      -math.sin(math.radians(forward))))
        knee.location = edge + 2 * way.normalized()
        knee.keyframe_insert("location", frame=f)
    ctl = empty("Leg." + leg[0], None)
    c = ctl.constraints.new("COPY_TRANSFORMS")
    c.target = toe
    c = ctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = knee, "TRACK_Y"
    part = empty("LegPart." + leg[0], ctl, Matrix.Translation((0, 1, -0.5 if heel else 0.5)))  # centre, from the edge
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
CORNERS = [(x, y, z) for x in (-0.5, 0.5) for y in (-1, 1) for z in (-0.5, 0.5)]
frames, notes = [], []
pins = {}
torso_joint, torso_back = [], []  # per frame: the root joint's Transform, and the torso centre's z (back) in root space
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        if name == "Torso":
            torso_joint.append(m.copy())
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append(row)
    pm = r6_rig.part_matrices(rig)
    torso_back.append(pm["Torso"].translation.z)
    low = min((pm[p] @ Vector(c)).y for p in ("Right Leg", "Left Leg", "Right Arm", "Left Arm") for c in CORNERS)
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
        sole_edge = pm[lg] @ Vector((0, -1, 0.5 if lg in HEEL else -0.5))
        ahead = (pm[lg] @ Vector((0, 1, 0))).z - (pm[lg] @ Vector((0, -1, 0))).z  # < 0: knee in front of the sole
        slide = (sole_edge - pins[lg]).length if lg in pins else 0.0
        pins[lg] = sole_edge.copy()
        up = pm[lg].to_3x3() @ Vector((0, 1, 0))
        tilt = math.degrees(math.atan2(-up.z, up.y))
        sole_mid = pm[lg] @ Vector((0, -1, 0))
        tops.append(f"{lg[0]} tilt {tilt:+.0f} foot z {sole_mid.z:+.2f} top({top_local.x:.2f},{top_local.y:.2f},{top_local.z:.2f}) knee-ahead {-ahead:+.2f} "
                    f"toe-move {slide:.3f}")
    head = (pm["Head"] @ Vector((0, 0.5, 0))).y
    fists = [(pm[a] @ Vector((0, -1, 0))).y + 3 for a in ("Right Arm", "Left Arm")]
    notes.append(f"{f:3d} torso {pm['Torso'].translation.y:+.2f} crown {head + 3:.2f} fists {fists[0]:.2f}/{fists[1]:.2f} "
                 f"low {low + 3:+.3f} | " + " | ".join(tops) + ("  HITS " + ", ".join(hits) if hits else ""))

# ---------------------------------------------------------------- root motion: the rise's forward travel goes to the root
# The rise stands the body up a step ahead (torso back -1.45 at UP). Played in place, the clip would end 1.45 ahead of
# the root and the fade-out would slide it back (the owner objects to any backward motion here). So the travel is taken
# OUT of the root joint and given to the root instead (root motion extraction): `carry` is how far forward the game
# moves the root along its facing at each frame (Controllers/AnimController, Core/RootCarry), and the torso is shifted
# back by the same amount, so root + clip shows exactly what was keyed and the clip ends over the root. The carry is
# read off the keyed torso curve itself (no new motion): 0 through the hold, then the torso's own forward travel from
# HOLD_END, scaled so it reaches the whole offset (1.45) at UP; never backward.
start_back, end_back = torso_back[HOLD_END], torso_back[UP]
travel = -end_back  # standing at UP, the torso centre's whole offset ahead of the root
carry = []
for f in range(END + 1):
    share = 0.0 if f <= HOLD_END else (start_back - torso_back[min(f, UP)]) / (start_back - end_back)
    carry.append(max(carry[-1] if carry else 0.0, min(travel, share * travel)))
c0 = JF["Torso"][0]
for f, row in enumerate(frames):
    m = c0.inverted() @ Matrix.Translation((0, 0, carry[f])) @ c0 @ torso_joint[f]  # the torso shifted back by the carry
    row[0:12] = [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames[f] = [round(v, 5) for v in row]
print("root carry (studs forward) at 40/46/54/62/70/72:", [round(carry[f], 3) for f in (HOLD_END, 46, 54, 62, UP, END)],
      "torso back after the carry at 70:", round(end_back + carry[UP], 4))

clip = {"id": NAME, "name": NAME, "loop": False, "carry": [round(v, 4) for v in carry],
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
