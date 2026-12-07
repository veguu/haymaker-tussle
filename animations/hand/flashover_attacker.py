"""InfUlt (Flashover), the ATTACKER, keyed in BLENDER (Eclipse dropped 2026-12-06; no copied clip). Build 6.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/flashover_attacker.py -- <tag>

The reference (the owner, 2026-12-07: "remember that this is the reference"): Benimaru's Crimson Moon, Fire Force,
YouTube Ux5899n3pek 2:13.5-2:18.5. The arm comes in straight and LEVEL, the hand is driven into the MIDDLE OF THE CHEST,
and everything HOLDS while the fire works (gold ring, then the blue second ignition), then white. Builds 1-4 followed the
blue punch instead (a fist dug down into the stomach) and build 4 wobbled (a sway layer) with its head nodded at the floor.

Build 5: key poses on bezier F-curves (Auto Clamped), every height typed by hand. The right shoulder drives forward and the
arm lands level at 47; the off arm pulls back to the hip with it (P1 cross, X1SlPWUjW3k). The head keeps its eyes on the
target's chest. Through the hold (47-101) the body only settles: one slow lean into the arm and a sink of 0.03, no sways.
The boom (101) jolts the body back a little; at the release (119) the arm pushes through, then it lowers while the head
follows the target away. Feet: controls the legs stand on (Copy Transforms) and aim from (Damped Track to the hips); the
front foot pivots on its ball through the drive; the rear foot steps in on the recovery.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import punch_clip as P  # noqa: E402  (pose helpers only: torso_values, arms_and_head, fist_tip)
import r6_rig  # noqa: E402
from bpy_extras import anim_utils  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

bc = P.bc
TAG = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "A3"
GO, APPEAR, HIT, BOOM, RELEASE, END = 18, 41, 47, 101, 119, 176
DRIVE = (44, 46)   # the drive runs through these keys
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")

# ---------------------------------------------------------------- the feet (root space: x right, z back)
# per leg: (frame, (x, z), toe turn, lift above the floor)
STANCE = {"Left Leg": ((-0.66, -0.02), 3), "Right Leg": ((0.66, 0.62), -4)}   # small toe turns: the thighs clear
LF, RF = (-0.80, 0.26), (0.85, 0.52)              # the strike stance: front foot under its hip, rear foot back
FOOT_TRACK = {   # the feet pivot with the hips (turn about 0.7 of the torso's), so the thighs never cross
    "Left Leg": [(0, STANCE["Left Leg"][0], 3, 0), (GO, STANCE["Left Leg"][0], -9, 0), (29, STANCE["Left Leg"][0], -9, 0),
                 (30, LF, -20, 0), (APPEAR, LF, -20, 0), (43, LF, -20, 0), (44, LF, -8, 0), (HIT, LF, 24, 0), (75, LF, 25, 0),
                 (BOOM, LF, 24, 0), (RELEASE, LF, 24, 0), (130, LF, 26, 0), (END, LF, 15, 0)],
    "Right Leg": [(0, STANCE["Right Leg"][0], -4, 0), (GO, STANCE["Right Leg"][0], -13, 0),
                  (29, STANCE["Right Leg"][0], -13, 0), (30, RF, -24, 0), (APPEAR, RF, -24, 0), (43, RF, -24, 0), (44, RF, -12, 0),
                  (HIT, RF, 20, 0), (75, RF, 21, 0), (BOOM, RF, 20, 0), (RELEASE, RF, 20, 0), (148, RF, 19, 0),
                  (156, (0.80, 0.45), 16, 0.12), (164, (0.74, 0.36), 13, 0), (END, (0.74, 0.36), 11, 0)],
}
SWITCH = 30  # inside the vanish

# ---------------------------------------------------------------- the key poses (punch_clip terms; h = the torso's height)
G = P.GUARD
POSES = {
    0: dict(G, fist=("guard", (0, 0, -0.22)), head=(-3, 8), h=-0.064),
    10: dict(G, lean=8, turn=-16, fist=("guard", (0.12, 0.04, -0.2)), head=(4, 12), h=-0.07),   # looks at the lit fist
    GO: dict(G, lean=11, turn=-20, fwd=0.05, fist=("guard", (0.14, 0.04, -0.16)), head=(0, 12), h=-0.1),
    APPEAR: dict(lean=9, bank=2, turn=-32, fwd=0.0, side=0.04, fist=(28, -11, 0.62),             # set: shoulder back, arm level
                 left=("aim", 25, -45, 0.95), head=(5, 20), h=-0.056),
    43: dict(lean=9.5, bank=2, turn=-34, fwd=-0.02, side=0.04, fist=(30, -11, 0.58),            # a last coil
             left=("aim", 22, -44, 0.95), head=(5, 22), h=-0.06),
    44: dict(lean=10, bank=2, turn=-12, fwd=0.06, side=0.02, fist=(20, -10, 0.60),                  # the shoulder drives
             left=("aim", 60, -50, 0.95), head=(5, -13), h=-0.055),
    46: dict(lean=10.5, bank=1, turn=20, fwd=0.17, side=-0.01, fist=(4, -8, 0.82),               # arriving fast
             left=("aim", 125, -50, 0.97), head=(6, -36), h=-0.03),
    HIT: dict(lean=10, bank=0, turn=30, fwd=0.20, side=-0.03, fist=(-3, -8, 1.10),                # level, in the chest
              left=("aim", 145, -48, 0.98), head=(-1, -46), h=-0.035),
    52: dict(lean=10.5, bank=0, turn=31, fwd=0.22, side=-0.03, fist=(-3, -8, 1.11),               # driven in a little more
             left=("aim", 148, -47, 0.98), head=(-0.5, -47), h=-0.04),
    60: dict(lean=13, bank=1, turn=33, fwd=0.28, side=-0.04, fist=(-3, -7.5, 1.12),                # the ring opens: a shove
             left=("aim", 160, -40, 0.98), head=(-2, -48), h=-0.055),
    75: dict(lean=14.5, bank=1, turn=33.5, fwd=0.30, side=-0.035, fist=(-3, -7, 1.10),             # pressing on
             left=("aim", 160, -39, 0.98), head=(-2, -48), h=-0.068),
    100: dict(lean=17, bank=1.5, turn=34, fwd=0.33, side=-0.04, fist=(-3, -4, 1.06),               # all his weight in it
              left=("aim", 165, -35, 0.98), head=(-2, -49), h=-0.085),
    104: dict(lean=8, bank=-2, turn=28, fwd=0.20, side=-0.02, fist=(-3, -10.5, 1.10),                # the boom jolts him back
              left=("aim", 158, -40, 0.98), head=(0, -44), h=-0.01),
    112: dict(lean=11, bank=0, turn=30, fwd=0.23, side=-0.03, fist=(-3, -8, 1.10),
              left=("aim", 161, -41, 0.98), head=(0, -46), h=-0.04),
    RELEASE: dict(lean=12, bank=0.5, turn=30, fwd=0.24, side=-0.03, fist=(-3, -8, 1.11),
                  left=("aim", 161, -40, 0.98), head=(-1, -46), h=-0.05),
    126: dict(lean=14, bank=1, turn=34, fwd=0.30, side=-0.04, fist=(-3, -3, 1.20),                # pushes through
              left=("aim", 164, -37, 0.98), head=(-6, -50), h=-0.08),
    140: dict(lean=10, bank=0, turn=30, fwd=0.24, side=-0.03, fist=(0, 2, 1.12),                  # watches it fly
              left=("aim", 156, -45, 0.97), head=(-8, -46), h=-0.03),
    158: dict(lean=7, bank=-1, turn=24, fwd=0.16, side=-0.02, fist=(8, -20, 1.05),
              left=("aim", 150, -48, 0.96), head=(-11, -38), h=-0.03),
    END: dict(lean=5, bank=-1, turn=18, fwd=0.10, side=-0.01, fist=(15, -45, 1.0),                # the arm comes down
              left=("aim", 112, -55, 0.95), head=(-9, -32), h=-0.01),
}

# ---------------------------------------------------------------- the life layer (additive: degrees, studs)
# frame, lean (+ forward), turn, head nod, head turn, height. Small turns in the press (the fist stays in the gut).
LIFE = []   # no sway layer: build 4's waves read as wobbling


def foot_at(lg, frame):
    keys = [k for k in FOOT_TRACK[lg] if k[0] <= frame]
    return keys[-1]


def feet_at(frame):
    return {lg: (foot_at(lg, frame)[1], foot_at(lg, frame)[2]) for lg in FOOT_TRACK}


def hip_point(torso_vals, leg):
    rot, pos = bc.part_transforms({"Torso": torso_vals})["Torso"]
    return bc.add(pos, bc.mat_vec(rot, P.HIP[leg]))


def fit_height(torso_vals, feet):
    """READING: the height at which the NEARER leg just reaches its hip; the farther leg then shows a gap at its top
    (as the pros' clips do) instead of the nearer leg cutting into the torso"""
    def far(h):
        t = tuple(torso_vals[:5]) + (h,)
        return min(math.dist(hip_point(t, leg), (x, -3.0, z)) for leg, ((x, z), _) in feet.items())
    lo, hi = -1.5, 0.5
    for _ in range(40):
        mid = (lo + hi) / 2
        if far(mid) > 2.0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- the rig and the body keys
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
for name in ("Right Arm", "Left Arm"):
    rig.pose.bones[name].rotation_mode = "QUATERNION"
action, bag = new_clip(rig, "InfUlt")
action["ht_loop"], action["ht_priority"] = False, "Action4"
action["ht_start"], action["ht_end"], action["ht_strike_frame"] = 0, END, float(HIT)
action["ht_windup_end"], action["ht_hold_end"] = APPEAR, BOOM

placers = {name: bc.ArmPlacer(name) for name in ("Right Arm", "Left Arm")}
memory = {}
report = {}
for f in sorted(POSES):
    spec = POSES[f]
    tv = P.torso_values(spec)
    reach = fit_height(tv, feet_at(f))          # a READING: the highest the torso can stand over these feet
    h = spec["h"] if spec.get("h") is not None else round(reach + spec.get("rise", 0.0), 3)
    if abs(h - reach) > 0.01:
        print("NOTE f%d typed height %.3f, nearer leg reaches at %.3f" % (f, h, reach))
    pose = {"Torso": tuple(tv[:5]) + (h,)}
    pose = P.arms_and_head(pose, spec, placers)
    for bone in ("Torso", "Head", "Right Arm", "Left Arm"):
        memory = key_values(rig, bag, f, bone, pose[bone], memory=memory)
    tip, _ = P.fist_tip(pose)
    report[f] = (round(h, 3), round(tip[1] + 3, 2), round(-tip[2], 2))
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        fr = int(round(p.co[0]))
        p.handle_left_type = p.handle_right_type = "AUTO" if fr in DRIVE else "AUTO_CLAMPED"
        if fr == HIT:   # the hand arrives at full speed (a landing), then stops in the chest
            p.handle_left_type = "VECTOR"
    fc.update()

# ---------------------------------------------------------------- the life layer (additive NLA strip)
ad = rig.animation_data
base_track = ad.nla_tracks.new()
base_track.name = "Body"
strip = base_track.strips.new("Body", 0, action)
strip.action_slot = ad.action_slot
if LIFE:
    life, lbag = new_clip(rig, "InfUlt_life")
    lslot = ad.action_slot
    ad.action = None
    for f, lean, turn, nod, hturn, up in LIFE:
        curve(lbag, "Torso", "rotation_euler", 0).keyframe_points.insert(f, math.radians(lean))
        curve(lbag, "Torso", "rotation_euler", 2).keyframe_points.insert(f, math.radians(turn))
        curve(lbag, "Torso", "location", 2).keyframe_points.insert(f, up)
        curve(lbag, "Head", "rotation_euler", 0).keyframe_points.insert(f, math.radians(nod))
        curve(lbag, "Head", "rotation_euler", 2).keyframe_points.insert(f, math.radians(hturn))
    for fc in lbag.fcurves:
        fc.extrapolation = "CONSTANT"
        for p in fc.keyframe_points:
            p.handle_left_type = p.handle_right_type = "AUTO"
        fc.update()
    ltrack = ad.nla_tracks.new()
    ltrack.name = "Life"
    lstrip = ltrack.strips.new("Life", int(life.frame_range[0]), life)  # placed at its own keys (a strip at 0 plays them early)
    lstrip.action_slot = lslot
    lstrip.blend_type = "ADD"
    lstrip.extrapolation = "HOLD_FORWARD"
    print("LIFE STRIP", lstrip.frame_start, lstrip.frame_end, "action", tuple(life.frame_range))

# ---------------------------------------------------------------- the foot controls and the leg rig (as tempest_round_blender)
BASE = bpy.data.objects.new("RootSpace", None)
scene.collection.objects.link(BASE)
BASE.matrix_world = rig.matrix_world @ r6_rig.M
JF = r6_rig.joint_frames()


def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.empty_display_size, e.empty_display_type = size, shape
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = local
    return e


def corners(m):
    return [m @ Vector((x, -1, z)) for x in (-0.5, 0.5) for z in (-0.5, 0.5)]


ctl = {}
tc1 = JF["Torso"][1]
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    hipbase = empty("HipBase." + side, None)
    c = hipbase.constraints.new("COPY_TRANSFORMS")
    c.target, c.subtarget = rig, "Torso"
    hip = empty("Hip." + side, hipbase, Matrix.Translation(tc1.inverted() @ Vector(P.HIP[lg])), 0.2, "SPHERE")
    sole = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    sole.rotation_mode = "XYZ"
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = sole
    c = legctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = hip, "TRACK_Y"
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Foot lock"
    c.target = joint
    ctl[lg] = sole

for lg, sole in ctl.items():
    for f, (x, z), turn, lift in FOOT_TRACK[lg]:
        sole.location = (x, -3.0, z)
        sole.rotation_euler = Euler((0, math.radians(turn), 0), "XYZ")
        sole.keyframe_insert("location", frame=f)
        sole.keyframe_insert("rotation_euler", frame=f)


def fcurves_of(obj):
    a = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(a.action, a.action_slot).fcurves


for sole in ctl.values():
    for fc in fcurves_of(sole):
        for p in fc.keyframe_points:
            p.interpolation = "CONSTANT" if int(round(p.co[0])) == SWITCH - 1 else "BEZIER"
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.update()

# put each key's foot down: its lowest corner on the floor (-3), read from the evaluated rig
for _ in range(4):
    for lg, sole in ctl.items():
        ys = [fc for fc in fcurves_of(sole) if fc.data_path == "location" and fc.array_index == 1][0]
        for p in ys.keyframe_points:
            scene.frame_set(int(round(p.co[0])))
            d = -3.0 - min(c.y for c in corners(r6_rig.part_matrices(rig)[lg]))
            p.co[1] += d
            p.handle_left[1] += d
            p.handle_right[1] += d
        ys.update()
for lg, sole in ctl.items():          # lifted keys (a step) go up from their set-down height
    ys = [fc for fc in fcurves_of(sole) if fc.data_path == "location" and fc.array_index == 1][0]
    lifts = {k[0]: k[3] for k in FOOT_TRACK[lg] if k[3]}
    for p in ys.keyframe_points:
        d = lifts.get(int(round(p.co[0])), 0)
        p.co[1] += d
        p.handle_left[1] += d
        p.handle_right[1] += d
    ys.update()

# ---------------------------------------------------------------- bake the evaluated rig (for the checks and the films)
frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": TAG, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"}
                                         for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "flashover", "attacker_" + TAG + ".json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump([clip], open(out, "w"))
for f in sorted(report):
    print("KEY f%-3d height %6.3f fist up %.2f forward %.2f" % ((f,) + report[f]))
scene.frame_set(HIT)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "animations", "hand", "flashover_attacker_" + TAG + ".blend"))
print("KEYED IN BLENDER:", TAG, "->", out)
