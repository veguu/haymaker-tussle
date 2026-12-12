"""The control rig for R6 bodies keyed in Blender: foot locking, reach and the socket, by constraints.

Built from design/kits/plans_v2/method_blender_r6.md, section 3 (its probes 1 to 6 proved every part of it), first for the
Moonburst fifth version (study/masterclass/plans/08 Moonburst - fifth version plan.md). It sits on r6_rig.build_rig()
UNCHANGED, so the six deform bones' local pose is still the game's Motor6D Transform and every bake and proof of r6_rig
still holds. What it adds are the controls an animator touches and the mechanism under them:

  Travel          the HumanoidRootPart's path (in a cutscene, keyed by the animator; in a game move, imported game data)
  Body            the hips: height, place, lean, turn and bank, pivoting at the hip line (tips the chest, not the belly)
  Knee.L/.R       the leg's top: slides forward of its socket (and, where a rig allows it, up into the torso, the R6 crouch)
  Foot.L/.R       where the sole is and which way it faces; custom property `plant` (0 carried, 1 pinned in the world)
  PIN-Foot.L/.R   a world spot per plant, keyed in CONSTANT
  head and arms   forward kinematics on their own deform bones (the chest throws the arm); arms may slide inside a box
  TRK-*           trackers on the hands, soles, toes, heels, the head's top, the chest's top and front (paths and checks)

With `plant` at 1 the Foot copies its pin, the leg's top is held 2.0 studs from it (`Reach`) and the leg aims at it, so a
planted sole cannot slide while the body moves; the price is the SOCKET ERROR (the leg's top pulled off its Knee), which
is shown and measured and removed by posing Body, never by a solver. With `plant` at 0 the leg's top sits on its Knee and
the leg aims at the carried Foot. Switches are always made with lift() and land() (section 3.6: the snap that stops pops).

Nothing here sets a pose. Scripts may build the rig, apply single edits, measure and bake (the method's section 2).
Run the proofs with: blender -b --factory-startup --python-exit-code 1 --python animations/hand/q_rig_proofs.py
"""
import os
import sys

import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import r6_rig  # noqa: E402

M = r6_rig.M
T = Matrix.Translation
SIDES = (("L", "Left"), ("R", "Right"))
LEG_LENGTH = 2.0  # a leg's top centre to its sole centre (probe: 2.0000)

# Tracker points on the parts, in each part's own Roblox axes (x right, y up, z back).
TRACKERS = {
    "TRK-Hand.R": ("Right Arm", (0, -1, 0)),
    "TRK-Hand.L": ("Left Arm", (0, -1, 0)),
    "TRK-Sole.L": ("Left Leg", (0, -1, 0)),
    "TRK-Toe.L": ("Left Leg", (0, -1, -0.5)),
    "TRK-Heel.L": ("Left Leg", (0, -1, 0.5)),
    "TRK-Sole.R": ("Right Leg", (0, -1, 0)),
    "TRK-Toe.R": ("Right Leg", (0, -1, -0.5)),
    "TRK-Heel.R": ("Right Leg", (0, -1, 0.5)),
    "TRK-HeadTop": ("Head", (0, 0.5, 0)),
    "TRK-ChestTop": ("Torso", (0, 1, 0)),
    "TRK-Chest": ("Torso", (0, 0.3, -0.5)),  # the chest's front, a little above the middle: where a blade lodges
}
CONTROLS = ("Travel", "Body", "Knee.L", "Knee.R", "Foot.L", "Foot.R", "Head", "Right Arm", "Left Arm")
PINS = ("PIN-Foot.L", "PIN-Foot.R")


def part_rest():
    """Each part's rest frame in Roblox root space, and the joint frames."""
    jf = r6_rig.joint_frames()
    c0t, c1t = jf["Torso"]
    torso = c0t @ c1t.inverted()
    rest = {"Torso": torso}
    for name in r6_rig.LIMBS:
        c0, c1 = jf[name]
        rest[name] = torso @ c0 @ c1.inverted()
    return rest, jf


def build(name, collection=None, knee_up=0.8, knee_forward=1.3, arm_slide=(-1.0, 1.0), arm_side=0.95, arm_in=0.9):
    """The R6 rig of r6_rig plus the controls. knee_up: how far a leg's top may slide up into the torso (the R6 crouch,
    vault: "both legs are buried to about a third of their length"); knee_forward: how far forward of its socket.
    arm_slide: the arm's slide along its own length (y of its joint, + toward the shoulder); arm_side: forward and back
    (x of the joint); arm_in: inward toward the body's middle (z of the joint, negative), never outward. The game's own
    Stance slides each arm about 0.63 to 0.9 forward, 0.63 to 0.77 down and 0.63 to 0.69 inward into its guard.
    Returns (rig, body)."""
    rig, body = r6_rig.build_rig(collection)
    rig.name, rig.data.name, body.name = name, name, name + "_Body"
    rest, jf = part_rest()
    torso = rest["Torso"]

    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones

    def bone(bname, rest_roblox, parent=None, length=0.3):
        b = eb.new(bname)
        b.head, b.tail = (0, 0, 0), (0, length, 0)
        b.matrix = M @ rest_roblox
        b.use_deform = False
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
        return b

    bone("Travel", Matrix.Identity(4), length=0.8)
    eb["Torso"].parent = eb["Travel"]
    bone("Body", torso @ T((0, -1, 0)), "Travel", 0.6)
    bone("MCH-TorsoJoint", jf["Torso"][0], "Body")
    for s, side in SIDES:
        leg = side + " Leg"
        lp = rest[leg]
        x = -0.5 if s == "L" else 0.5
        bone("Knee." + s, torso @ T((x, -1, 0)), "Torso", 0.25)
        bone("Foot." + s, lp @ T((0, -1, 0)), "Travel", 0.4)
        bone("PIN-Foot." + s, lp @ T((0, -1, 0)), None, 0.3)
        bone("MCH-LegTop." + s, lp @ T((0, 1, 0)))
        bone("MCH-LegAim." + s, lp @ T((0, 1, 0)))
        bone("MCH-LegJoint." + s, lp @ jf[leg][1], "MCH-LegAim." + s)
    for tname, (part, point) in TRACKERS.items():
        bone(tname, rest[part] @ T(point), part, 0.15)
    bpy.ops.object.mode_set(mode="OBJECT")

    P = rig.pose.bones
    for pb in P:
        pb.rotation_mode = "ZYX"
    # The controls that turn the whole body or a foot take the heading OUTERMOST (Euler ZXY: the turn about the up
    # axis is applied last), so a lean or a tilt keyed after a turn tips about the body's own right, not the world's.
    # The deform bones keep ZYX, the game's CFrame.Angles order; the bake reads matrices, so this changes nothing there.
    for n in ("Travel", "Body", "Foot.L", "Foot.R", "PIN-Foot.L", "PIN-Foot.R"):
        P[n].rotation_mode = "ZXY"

    def con(bname, kind, sub, **kw):
        c = P[bname].constraints.new(kind)
        c.target, c.subtarget = rig, sub
        for k, v in kw.items():
            setattr(c, k, v)
        return c

    con("Torso", "COPY_TRANSFORMS", "MCH-TorsoJoint")
    for s, side in SIDES:
        leg = side + " Leg"
        lim = P["Knee." + s].constraints.new("LIMIT_LOCATION")
        lim.name = "Socket"
        lim.owner_space = "LOCAL"
        lim.use_min_x = lim.use_max_x = True
        lim.min_x = lim.max_x = 0.0
        lim.use_min_y, lim.min_y, lim.use_max_y, lim.max_y = True, 0.0, True, knee_up
        lim.use_min_z, lim.min_z, lim.use_max_z, lim.max_z = True, -knee_forward, True, 0.0
        lock = con("Foot." + s, "COPY_TRANSFORMS", "PIN-Foot." + s, name="Plant")
        con("MCH-LegTop." + s, "COPY_LOCATION", "Knee." + s)
        reach = con("MCH-LegTop." + s, "LIMIT_DISTANCE", "Foot." + s, name="Reach", limit_mode="LIMITDIST_ONSURFACE")
        reach.distance = LEG_LENGTH
        con("MCH-LegAim." + s, "COPY_LOCATION", "MCH-LegTop." + s)
        con("MCH-LegAim." + s, "COPY_ROTATION", "Foot." + s)
        con("MCH-LegAim." + s, "DAMPED_TRACK", "Foot." + s, track_axis="TRACK_NEGATIVE_Y")
        con(leg, "COPY_TRANSFORMS", "MCH-LegJoint." + s)
        P["Foot." + s]["plant"] = 1.0
        for c in (lock, reach):
            fc = c.driver_add("influence")
            fc.driver.type = "AVERAGE"
            v = fc.driver.variables.new()
            v.type = "SINGLE_PROP"
            v.targets[0].id = rig
            v.targets[0].data_path = 'pose.bones["Foot.%s"]["plant"]' % s
    for arm in ("Right Arm", "Left Arm"):
        box = P[arm].constraints.new("LIMIT_LOCATION")
        box.name = "Slide"
        box.owner_space = "LOCAL"
        box.use_min_x = box.use_max_x = box.use_min_z = box.use_max_z = True
        box.min_x, box.max_x = -arm_side, arm_side
        box.min_z, box.max_z = -arm_in, 0.05
        box.use_min_y, box.min_y, box.use_max_y, box.max_y = True, arm_slide[0], True, arm_slide[1]

    # Locks: nothing that should not be keyed can be keyed.
    for bname in ("Torso", "Right Leg", "Left Leg") + tuple(b.name for b in P if b.name.startswith(("MCH-", "TRK-"))):
        pb = P[bname]
        pb.lock_location = pb.lock_rotation = (True, True, True)
        pb.lock_rotation_w = True
    for pb in P:
        pb.lock_scale = (True, True, True)
    for s, _ in SIDES:
        P["Knee." + s].lock_rotation = (True, True, True)
        P["Knee." + s].lock_location = (True, knee_up <= 0, False)
    P["Head"].lock_location = (True, True, True)

    # Collections and colours, so a person can read the rig (section 3.9).
    arm_data = rig.data
    groups = {}
    for gname in ("Controls", "Pins", "Mechanism", "Deform", "Trackers"):
        groups[gname] = arm_data.collections.new(gname)
    for b in arm_data.bones:
        n = b.name
        if n.startswith("MCH-"):
            groups["Mechanism"].assign(b)
        elif n.startswith("TRK-"):
            groups["Trackers"].assign(b)
        elif n.startswith("PIN-"):
            groups["Pins"].assign(b)
        elif n in ("Torso", "Right Leg", "Left Leg"):
            groups["Deform"].assign(b)
        else:
            groups["Controls"].assign(b)
    groups["Mechanism"].is_visible = groups["Trackers"].is_visible = False
    for pb in P:
        n = pb.name
        theme = "THEME09" if n == "Body" else "THEME03" if n.endswith((".R", "Right Arm")) else "THEME04" if n.endswith((".L", "Left Arm")) else None
        if n.startswith("PIN-"):
            theme = "THEME10"
        if theme:
            pb.color.palette = theme
    notes = {
        "Body": "the hips; turn about its own x NEGATIVE to tip the chest forward",
        "Knee.L": "the left leg's top; z negative slides it forward, y positive slides it up into the torso",
        "Knee.R": "the right leg's top; z negative slides it forward, y positive slides it up into the torso",
        "Foot.L": "the left sole; plant 1 holds it on PIN-Foot.L. Switch only with q_rig.lift / q_rig.land",
        "Foot.R": "the right sole; plant 1 holds it on PIN-Foot.R. Switch only with q_rig.lift / q_rig.land",
    }
    for n, text in notes.items():
        P[n]["note"] = text
    rig["q_rig"] = 1
    return rig, body


# ------------------------------------------------------------------ actions (Blender 5.x: slots and channelbags)
def action_of(rig, name=None):
    """The rig's action and its channelbag, made if missing."""
    data = rig.animation_data or rig.animation_data_create()
    if data.action is None:
        act = bpy.data.actions.new(name or rig.name + "Action")
        slot = act.slots.new(id_type="OBJECT", name=rig.name)
        data.action, data.action_slot = act, slot
    return data.action, anim_utils.action_ensure_channelbag_for_slot(data.action, data.action_slot)


def channelbag(rig):
    return action_of(rig)[1]


def constant_switches(rig):
    """The plant switches and the pins hold their value until the next key (CONSTANT): a pin is a spot, not a path."""
    for fc in channelbag(rig).fcurves:
        if fc.data_path.endswith('["plant"]') or '"PIN-' in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
            fc.update()


def key_bone(rig, bname, frame, kind="KEYFRAME"):
    """Keys every open channel of one control (location and rotation, never one channel alone)."""
    pb = rig.pose.bones[bname]
    for prop, locks in (("location", pb.lock_location), ("rotation_euler", pb.lock_rotation)):
        for i in range(3):
            if not locks[i]:
                pb.keyframe_insert(prop, index=i, frame=frame)
    bag = channelbag(rig)
    for fc in bag.fcurves:
        if fc.data_path.startswith('pose.bones["%s"]' % bname):
            for k in fc.keyframe_points:
                if abs(k.co[0] - frame) < 1e-6:
                    k.type = kind


# ------------------------------------------------------------------ the plant switches (section 3.6)
def _apply_visual(rig, bname):
    bpy.context.view_layer.objects.active = rig
    if rig.mode != "POSE":
        bpy.ops.object.mode_set(mode="POSE")
    P = rig.pose.bones
    for pb in P:
        pb.select = pb.name == bname
    rig.data.bones.active = rig.data.bones[bname]
    with bpy.context.temp_override(active_object=rig, object=rig, selected_pose_bones=[P[bname]]):
        res = bpy.ops.pose.visual_transform_apply()
    return res


def lift(rig, s, frame):
    """Lift-off: `frame` is the LAST planted frame. Snap the Foot onto where it is under the pin, key it, key plant 0 on
    the next frame. The socket error on `frame` must already be under 0.05 (pose Body first)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    _apply_visual(rig, "Foot." + s)
    key_bone(rig, "Foot." + s, frame)
    pb = rig.pose.bones["Foot." + s]
    pb["plant"] = 1.0
    pb.keyframe_insert('["plant"]', frame=frame)
    pb["plant"] = 0.0
    pb.keyframe_insert('["plant"]', frame=frame + 1)
    constant_switches(rig)


def land(rig, s, frame, floor=None):
    """Landing on `frame`: with plant still 0, snap the Foot onto the evaluated sole, key it, put the pin on that spot,
    key plant 1. With floor=<height in the rig's world z>, the pin is put flat on the floor under that spot instead
    (heading kept), and the Foot is keyed there too, so the carried foot arrives exactly where it plants."""
    sc = bpy.context.scene
    P = rig.pose.bones
    foot, pin = P["Foot." + s], P["PIN-Foot." + s]
    foot["plant"] = 0.0
    foot.keyframe_insert('["plant"]', frame=frame)
    constant_switches(rig)
    sc.frame_set(frame)
    target = P["TRK-Sole." + s].matrix.copy()
    if floor is not None:
        target = flat_on_floor(rig, target, floor)
    foot.matrix = target
    bpy.context.view_layer.update()
    key_bone(rig, "Foot." + s, frame)
    sc.frame_set(frame)
    pin.matrix = target
    bpy.context.view_layer.update()
    key_bone(rig, "PIN-Foot." + s, frame)
    foot["plant"] = 1.0
    foot.keyframe_insert('["plant"]', frame=frame)
    constant_switches(rig)


def flat_on_floor(rig, sole_matrix, floor):
    """A sole frame (armature space) laid flat at the floor's height (world z), its heading kept. A bone frame's local
    axes are the part's Roblox axes (x right, y up, z back), so flat means local y along the world's up."""
    w = rig.matrix_world @ sole_matrix
    back = w.to_3x3() @ Vector((0, 0, 1))
    back.z = 0
    back = back.normalized() if back.length > 1e-6 else Vector((0, 1, 0))
    up = Vector((0, 0, 1))
    right = up.cross(back)
    rot = Matrix((right, up, back)).transposed()
    out = Matrix.Translation((w.translation.x, w.translation.y, floor)) @ rot.to_4x4()
    return rig.matrix_world.inverted() @ out


# ------------------------------------------------------------------ reading (no keys)
def world(rig, bname):
    return rig.matrix_world @ rig.pose.bones[bname].matrix


def point(rig, bname):
    return (rig.matrix_world @ rig.pose.bones[bname].matrix).translation


def part_world(rig, part):
    """A part's frame in Blender world space; a point given in the part's Roblox axes maps through it unchanged
    (a bone's local axes are its joint's Roblox axes, and the part is the joint frame times C1 inverse)."""
    return rig.matrix_world @ rig.pose.bones[part].matrix @ r6_rig.joint_frames()[part][1].inverted()


def leg_report(rig, s):
    """Per leg on the current frame: plant, socket error, reach gap, the knee's lead over the sole along the body's
    facing (+ is the knee ahead: the owner's knee rule), the sole's lowest corner (world z, the floor is 0), the Knee's
    slide."""
    P = rig.pose.bones
    side = "Left" if s == "L" else "Right"
    top, knee = point(rig, "MCH-LegTop." + s), point(rig, "Knee." + s)
    sole, ctrl = point(rig, "TRK-Sole." + s), point(rig, "Foot." + s)
    leg = part_world(rig, side + " Leg")
    lowest = min((leg @ Vector((x, -1, z))).z for x in (-0.5, 0.5) for z in (-0.5, 0.5))
    forward = part_world(rig, "Torso").to_3x3() @ Vector((0, 0, -1))
    forward.z = 0
    forward = forward.normalized() if forward.length > 1e-6 else Vector((0, -1, 0))
    return {
        "plant": round(float(P["Foot." + s].get("plant", 0.0)), 2),
        "socket": round((top - knee).length, 3),
        "reach_gap": round((ctrl - sole).length, 3),
        "knee_lead": round((top - sole).dot(forward), 3),
        "sole_low": round(lowest, 3),
        "knee_slide": tuple(round(v, 3) for v in P["Knee." + s].location),
    }
