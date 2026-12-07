"""InfUlt (Flashover), the ATTACKER, keyed in BLENDER (Eclipse dropped 2026-12-06; no copied clip). Build 3.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/flashover_attacker.py -- <tag>

Builds 1 and 2 were thrown away. Build 1 was a falling plank. Build 2 (reviewer RESTART) was typed pose sets with legs
solved per frame and clamped stops on every key: the body stopped dead on contact, the holds were statues, and the off arm
went forward into the belly.

What is keyed, and by what (nothing here computes motion frame by frame):
- THE BODY (torso, head, arms): key poses in an animator's terms (punch_clip's lean, bank, turn, fwd, side; the fist aimed in
  the world; the head's nod and turn). One bezier F-curve per channel. Through the strike and the press the handles are Auto
  (the motion runs through the contact and carries into the press); elsewhere Auto Clamped.
- THE LIFE: an additive NLA layer on the torso and head, hand-keyed swings through the sink-in (52-119) and the held
  follow-through (128-176). Nothing in the body stands still.
- THE FEET: a control per foot (an empty in root space), keyed at the stance and at the punch stance (they change at 30,
  inside the vanish). Each leg stands on its control (Copy Transforms) and aims its top at the hip (Damped Track), like an IK
  foot. Each key's foot is set down by snapping its lowest corner to the floor.
- The torso's height at each key is set so the farther leg just reaches its hip (an R6 leg shows a knee bend by its top
  sliding into the hip, never by a gap).

The plan: design/kits/flashover_restage_plan.md ("Build 6 plan: teleport and gut punch", "Counter-pull reference", the last
sections). Beats at 60 fps: lit stance 0-18, GO 18, hidden 19-40, reappears coiled 41, HIT 47 (the target's stomach), BOOM
101, RELEASE 119, END 176. References: the owner's blue punch (YSf3yNcJFyA 20.2-22.2 s) for the low bent body and the fist
dug upward into the gut; the P1 cross punch (X1SlPWUjW3k) for the off arm snapping back past the ribs to finish behind the
body line outside the thigh, peaking with the punch.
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
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")

# ---------------------------------------------------------------- the feet (root space: x right, z back) and the toes' turn
FEET = {
    "stance": {"Left Leg": ((-0.62, -0.02), 6), "Right Leg": ((0.62, 0.62), -18)},
    # under the body: the front foot just behind its hip, the rear one back and out (the reviewer: feet near the hips)
    "punch": {"Left Leg": ((-0.85, 0.32), 10), "Right Leg": ((0.95, 1.00), -22)},
}
SWITCH = 30  # inside the vanish

# ---------------------------------------------------------------- the key poses (punch_clip terms; rise = extra height)
G = P.GUARD
POSES = {
    0: dict(G, fist=("guard", (0, 0, -0.22)), head=(-3, 8)),
    10: dict(G, lean=8, turn=-16, fist=("guard", (0.02, 0.12, -0.18)), head=(4, 12)),            # looks at the lit fist
    GO: dict(G, lean=11, turn=-20, fwd=0.05, fist=("guard", (0, 0.02, -0.12)), head=(0, 12)),      # sinks to go
    APPEAR: dict(lean=16, bank=5, turn=-38, fwd=0.05, side=0.06, fist=(150, -60, 0.9),            # coiled, fist back at the hip
                 left=(0.05, 0.12, -0.08), head=(18, 30)),
    HIT: dict(lean=18, bank=3, turn=18, fwd=0.22, side=-0.03, fist=(-4, -14, 1.32),               # dug in, the off arm back
              left=("aim", 150, -50, 0.9), head=(20, -14)),
    52: dict(lean=20, bank=3, turn=24, fwd=0.27, side=-0.04, fist=(-4, -12, 1.38),                # carried on: the press
             left=("aim", 158, -48, 0.92), head=(24, -16), rise=0.04),
    64: dict(lean=21, bank=2, turn=21, fwd=0.27, side=-0.03, fist=(-4, -12, 1.37), left=("aim", 150, -55, 0.9),
             head=(27, -11), rise=0.03),
    78: dict(lean=22, bank=4, turn=25, fwd=0.29, side=-0.05, fist=(-3, -12, 1.38), left=("aim", 156, -50, 0.92),
             head=(25, -19), rise=0.03),
    92: dict(lean=23.5, bank=3, turn=22, fwd=0.30, side=-0.04, fist=(-4, -11, 1.38), left=("aim", 152, -53, 0.9),
             head=(30, -13), rise=0.02),
    104: dict(lean=19, bank=6, turn=25, fwd=0.28, side=-0.05, fist=(-4, -9, 1.38), left=("aim", 145, -45, 0.95),
              head=(14, -20), rise=0.05),                                                         # the boom: a jolt
    112: dict(lean=22, bank=3, turn=23, fwd=0.29, side=-0.04, fist=(-4, -11, 1.38), left=("aim", 150, -52, 0.9),
              head=(26, -15), rise=0.03),
    RELEASE: dict(lean=22.5, bank=3, turn=24, fwd=0.29, side=-0.04, fist=(-4, -11, 1.39), left=("aim", 150, -52, 0.9),
                  head=(24, -17), rise=0.03),
    128: dict(lean=14, bank=2, turn=27, fwd=0.25, side=-0.04, fist=(-2, 14, 1.45), left=("aim", 140, -50, 0.92),
              head=(6, -20), rise=0.05),                                                          # the fist carries on up
    142: dict(lean=13, bank=1, turn=26, fwd=0.24, side=-0.03, fist=(-1, 11, 1.43), left=("aim", 138, -52, 0.9),
              head=(0, -17), rise=0.04),
    158: dict(lean=12.5, bank=2, turn=24, fwd=0.24, side=-0.03, fist=(0, 9, 1.42), left=("aim", 135, -52, 0.9),
              head=(-5, -12), rise=0.03),                                                         # watches the throw
    END: dict(lean=8, bank=-1, turn=19, fwd=0.17, side=-0.02, fist=(4, -6, 1.36), left=("aim", 112, -62, 0.88),
              head=(-6, -4), rise=0.06),                                                          # the arm comes down
}
THROUGH = {HIT, 52}   # the strike runs through the contact into the press (Auto handles)

# ---------------------------------------------------------------- the life layer (additive: degrees, studs)
# frame, lean (+ forward), turn, head nod, head turn, height
LIFE = [(52, 0, 0, 0, 0, 0), (58, 1.5, -0.7, 3, 2, 0.01), (65, -1, 0.7, -2, -2, -0.01), (72, 1.8, -0.5, 3, 1.5, 0.015),
        (80, -1.2, 1, -2.5, -2.5, -0.01), (88, 2, -0.7, 3.5, 2, 0.01), (95, -1, 0.5, -2, -1, 0), (101, 0, 0, 0, 0, 0),
        (110, 1.2, -0.6, 2.5, 2, 0.01), (119, 0, 0, 0, 0, 0),
        (128, 0, 0, 0, 0, 0), (136, -2.4, 2.4, -4.8, 4.8, 0.02), (146, 2.4, -1.6, 4, -4.8, -0.013),
        (156, -2, 2, -4, 4.8, 0.016), (166, 2, -1.6, 3.2, -4, -0.013), (176, -0.8, 1.2, -2, 2.5, 0.008)]


def feet_at(frame):
    return FEET["stance" if frame < SWITCH else "punch"]


def hip_point(torso_vals, leg):
    rot, pos = bc.part_transforms({"Torso": torso_vals})["Torso"]
    return bc.add(pos, bc.mat_vec(rot, P.HIP[leg]))


def fit_height(torso_vals, feet):
    """the height at which the farther leg just reaches its hip (sole centre on the floor, leg length 2)"""
    def far(h):
        t = tuple(torso_vals[:5]) + (h,)
        return max(math.dist(hip_point(t, leg), (x, -3.0, z)) for leg, ((x, z), _) in feet.items())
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
    h = fit_height(tv, feet_at(f)) + spec.get("rise", 0.0)
    pose = {"Torso": tuple(tv[:5]) + (h,)}
    pose = P.arms_and_head(pose, spec, placers)
    for bone in ("Torso", "Head", "Right Arm", "Left Arm"):
        memory = key_values(rig, bag, f, bone, pose[bone], memory=memory)
    tip, _ = P.fist_tip(pose)
    report[f] = (round(h, 3), round(tip[1] + 3, 2), round(-tip[2], 2))
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO" if int(round(p.co[0])) in THROUGH else "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the life layer (additive NLA strip)
ad = rig.animation_data
base_track = ad.nla_tracks.new()
base_track.name = "Body"
strip = base_track.strips.new("Body", 0, action)
strip.action_slot = ad.action_slot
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

FOOT_KEYS = (0, GO, SWITCH - 1, SWITCH, APPEAR, 44, HIT, 64, 92, BOOM, RELEASE, 142, END)
for lg, sole in ctl.items():
    for f in FOOT_KEYS:
        (x, z), turn = feet_at(f)[lg]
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
