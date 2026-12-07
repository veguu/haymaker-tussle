"""InfUlt (Flashover), the ATTACKER, keyed in BLENDER (Eclipse dropped 2026-12-06; no copied clip). Build 4.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/flashover_attacker.py -- <tag>

Builds 1-3 were thrown away: a falling plank (1); typed pose sets with per-frame legs that stopped dead and froze (2);
poses solved by script (heights by bisection), so the off arm went forward and into the body, the rear leg lay out at 50
degrees and Auto handles looped the fist over the stomach (3).

Build 4: every key's height and pose is typed by hand and judged from renders of both review cameras before filming.
- THE BODY: key poses on bezier F-curves, Auto Clamped everywhere (the fist lands at 47 and stays put). The chest leads at
  44 (turned through while the arm is still under the shoulder); the arm lands at 47; the body lifts a little at contact.
- THE OFF ARM: low by the left hip from the reappearance (never a guard), drawn back outside the thigh to peak at 47.
- THE LIFE: an additive NLA layer on the torso and head through the press and the follow-through.
- THE LEGS: foot controls the legs stand on (Copy Transforms) and aim from (Damped Track to the hip points). The rear foot
  sits nearer than build 3 (a split near the pros' range). The front foot pivots on its ball through the drive (toe turn);
  after the release the rear foot steps in (lifted mid-step). Keys on the floor are set down by their lowest corner.

The plan: design/kits/flashover_restage_plan.md ("Build 6 plan: teleport and gut punch", "Counter-pull reference", the last
sections). Beats at 60 fps: lit stance 0-18, GO 18, hidden 19-40, reappears coiled 41, HIT 47 (the target's stomach), BOOM
101, RELEASE 119, END 176. References: the owner's blue punch (YSf3yNcJFyA 20.2-22.2 s): bent forward, head down at the
target's chest, off arm low by the hip; the P1 cross (X1SlPWUjW3k): the off arm snaps back past the ribs with the punch.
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

# ---------------------------------------------------------------- the feet (root space: x right, z back)
# per leg: (frame, (x, z), toe turn, lift above the floor)
STANCE = {"Left Leg": ((-0.62, -0.02), 6), "Right Leg": ((0.62, 0.62), -18)}
LF, RF = (-0.88, 0.26), (0.95, 0.50)              # the punch stance
FOOT_TRACK = {
    "Left Leg": [(0, STANCE["Left Leg"][0], 6, 0), (GO, STANCE["Left Leg"][0], 6, 0), (29, STANCE["Left Leg"][0], 6, 0),
                 (30, LF, 8, 0), (APPEAR, LF, 8, 0), (44, LF, 14, 0), (HIT, LF, 22, 0), (52, LF, 21, 0), (64, LF, 18, 0),
                 (80, LF, 18, 0), (BOOM, LF, 19, 0), (RELEASE, LF, 18, 0),
                 (140, LF, 14, 0), (END, LF, 12, 0)],
    "Right Leg": [(0, STANCE["Right Leg"][0], -18, 0), (GO, STANCE["Right Leg"][0], -18, 0),
                  (29, STANCE["Right Leg"][0], -18, 0), (30, RF, -12, 0), (APPEAR, RF, -12, 0), (44, RF, -14, 0), (HIT, RF, -17, 0),
                  (52, RF, -16, 0), (64, RF, -15, 0), (80, RF, -15, 0), (BOOM, RF, -15, 0), (RELEASE, RF, -15, 0), (136, RF, -15, 0), (145, (0.84, 0.44), -14, 0.12),
                  (154, (0.74, 0.36), -12, 0), (END, (0.74, 0.36), -12, 0)],
}
SWITCH = 30  # inside the vanish

# ---------------------------------------------------------------- the key poses (punch_clip terms; h = the torso's height)
G = P.GUARD
POSES = {
    0: dict(G, fist=("guard", (0, 0, -0.22)), head=(-3, 8), h=-0.064),
    10: dict(G, lean=8, turn=-16, fist=("guard", (0.02, 0.12, -0.18)), head=(4, 12), h=-0.07),   # looks at the lit fist
    GO: dict(G, lean=11, turn=-20, fwd=0.05, fist=("guard", (0.14, 0.04, -0.16)), head=(0, 12), h=-0.1),
    APPEAR: dict(lean=20, bank=5, turn=-36, fwd=0.06, side=0.05, fist=(164, -41, 0.97),           # coiled, fist behind the hip
                 left=("aim", 94, -55, 0.98), head=(24, 26), h=-0.06),
    44: dict(lean=22, bank=4, turn=6, fwd=0.14, side=0.0, fist=(95, -52, 0.95),                   # the chest leads
             left=("aim", 118, -48, 0.98), head=(25, 21), h=-0.12),
    46: dict(lean=21.5, bank=3, turn=16, fwd=0.22, side=-0.02, fist=(10, -30, 1.24),            # still arriving fast
             left=("aim", 150, -34, 0.98), head=(28, -3), h=-0.075),
    HIT: dict(lean=20.0, bank=3, turn=20, fwd=0.24, side=-0.03, fist=(-4, -24, 1.32),               # lands, body lifts
              left=("aim", 159, -30, 0.98), head=(30, -10), h=-0.05),
    52: dict(lean=21.0, bank=3, turn=22, fwd=0.26, side=-0.03, fist=(-4, -24, 1.35), left=("aim", 161, -30, 0.98),
             head=(33, -13), h=-0.055),
    64: dict(lean=21.5, bank=2, turn=21, fwd=0.26, side=-0.03, fist=(-4, -24, 1.35), left=("aim", 156, -29, 0.98),
             head=(35, -9), h=-0.05),
    78: dict(lean=22.0, bank=4, turn=23, fwd=0.27, side=-0.04, fist=(-4, -24, 1.36), left=("aim", 156, -27, 0.98),
             head=(33, -15), h=-0.055),
    92: dict(lean=22.5, bank=3, turn=21, fwd=0.27, side=-0.03, fist=(-4, -24, 1.36), left=("aim", 155, -27, 0.98),
             head=(37, -11), h=-0.048),
    104: dict(lean=22, bank=6, turn=23, fwd=0.25, side=-0.04, fist=(-4, -22, 1.36), left=("aim", 156, -23, 0.98),
              head=(20, -18), h=-0.05),                                                 # the boom: a jolt
    112: dict(lean=21.5, bank=3, turn=22, fwd=0.27, side=-0.03, fist=(-4, -24, 1.36), left=("aim", 160, -31, 0.98),
              head=(33, -14), h=-0.058),
    RELEASE: dict(lean=22.0, bank=3, turn=22, fwd=0.27, side=-0.03, fist=(-4, -24, 1.37), left=("aim", 160, -31, 0.98),
                  head=(32, -15), h=-0.057),
    128: dict(lean=17, bank=2, turn=26, fwd=0.24, side=-0.03, fist=(-2, 10, 1.42), left=("aim", 159, -38, 0.98),
              head=(10, -20), h=-0.057),                                                 # the fist carries on up
    142: dict(lean=14, bank=1, turn=24, fwd=0.21, side=-0.02, fist=(0, 4, 1.38), left=("aim", 152, -41, 0.98),
              head=(2, -16), h=-0.015),
    158: dict(lean=11, bank=-1, turn=20, fwd=0.17, side=-0.02, fist=(3, -12, 1.25), left=("aim", 142, -50, 0.98),
              head=(-4, -10), h=-0.025),                                                 # watches the throw
    END: dict(lean=9, bank=-1, turn=16, fwd=0.14, side=-0.01, fist=(4, -25, 1.1), left=("aim", 128, -56, 0.98),
              head=(-4, -4), h=-0.02),                                                  # the arm comes down
}

# ---------------------------------------------------------------- the life layer (additive: degrees, studs)
# frame, lean (+ forward), turn, head nod, head turn, height. Small turns in the press (the fist stays in the gut).
LIFE = [(52, 0, 0, 0, 0, 0), (58, 1.0, -0.4, 3, 2, 0.008), (65, -0.8, 0.4, -2, -2, -0.008), (72, 1.2, -0.3, 3, 1.5, 0.01),
        (80, -0.8, 0.5, -2.5, -2.5, -0.008), (88, 1.2, -0.4, 3.5, 2, 0.008), (95, -0.6, 0.3, -2, -1, 0),
        (101, 0, 0, 0, 0, 0), (110, 0.8, -0.3, 2.5, 2, 0.008), (119, 0, 0, 0, 0, 0),
        (128, 0, 0, 0, 0, 0), (136, -2.0, 2.0, -4, 4, 0.015), (146, 2.0, -1.4, 3.5, -4, -0.01),
        (156, -1.6, 1.6, -3.5, 4, 0.012), (166, 1.6, -1.4, 3, -3.5, -0.01), (176, -0.6, 1.0, -1.5, 2, 0.006)]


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
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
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
