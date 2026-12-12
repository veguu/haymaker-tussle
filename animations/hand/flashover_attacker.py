"""InfUlt (Flashover), the ATTACKER, keyed in BLENDER (Eclipse dropped 2026-12-06; no copied clip). Build 7.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/flashover_attacker.py -- <tag>

The reference (the owner, 2026-12-07): Benimaru's Crimson Moon, Fire Force, YouTube Ux5899n3pek 2:13.5-2:18.5. The arm comes
in straight and LEVEL, the hand is driven into the MIDDLE OF THE CHEST and pressed there while the fire works, then white.

Build 6 was thrown away: one pose table keyed every part on the same frames, so the body snapped as one block and the press
was a statue. Build 7 keys EACH PART ON ITS OWN FRAMES (TORSO, ARM, OFF, HEAD below): the torso winds on after the
reappearance and turns through the drive over seven frames; the arm lags it and lands at 47; the off arm and the head land
after. Through the press the parts take turns, so something always moves and nothing sways. Arms and head are placed
against the torso as it stands at their own frames (the torso's typed values read between its keys).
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
STANCE = {"Left Leg": ((-0.72, -0.02), 3), "Right Leg": ((0.72, 0.62), -4)}   # small toe turns: the thighs clear
LF, RF = (-0.80, 0.26), (0.85, 0.52)              # the strike stance: front foot under its hip, rear foot back
FOOT_TRACK = {   # the feet pivot with the hips (so the thighs never cross); in the press the feet drive their toes round
    "Left Leg": [(0, STANCE["Left Leg"][0], 3, 0), (GO, STANCE["Left Leg"][0], -9, 0), (29, STANCE["Left Leg"][0], -9, 0),
                 (30, LF, -20, 0), (APPEAR, LF, -20, 0), (43, LF, -20, 0), (44, LF, -8, 0), (HIT, LF, 24, 0), (75, LF, 26, 0),
                 (BOOM, LF, 28, 0), (106, LF, 25, 0), (RELEASE, LF, 25, 0), (130, LF, 28, 0), (END, LF, 15, 0)],
    "Right Leg": [(0, STANCE["Right Leg"][0], -4, 0), (GO, STANCE["Right Leg"][0], -13, 0),
                  (29, STANCE["Right Leg"][0], -13, 0), (30, RF, -24, 0), (APPEAR, RF, -24, 0), (43, RF, -24, 0), (44, RF, -12, 0),
                  (HIT, RF, 20, 0), (75, RF, 23.5, 0), (BOOM, RF, 27, 0), (106, RF, 23, 0), (RELEASE, RF, 24, 0),
                  (130, RF, 27, 0), (148, RF, 22, 0),
                  (156, (0.80, 0.45), 16, 0.12), (164, (0.74, 0.36), 13, 0), (END, (0.74, 0.36), 11, 0)],
}
SWITCH = 30  # inside the vanish

# ---------------------------------------------------------------- the keys, PART BY PART (each part on its own frames)
# TORSO: frame -> (lean, bank, turn, fwd, side, h)   h = the torso's height, typed (about the nearer leg's reach + a gap)
TORSO = {
    0: (7, 0, -12, 0.0, 0.0, -0.064),
    10: (8, 0, -16, 0.0, 0.0, -0.07),                 # looks at the lit fist
    GO: (11, 0, -20, 0.05, 0.0, -0.10),
    38: (10, 1, -21, 0.03, 0.02, -0.08),              # (hidden) the wind starts before he shows
    APPEAR: (9, 2, -28, 0.0, 0.04, -0.056),           # reappears still winding back
    43: (9.5, 2, -34, -0.02, 0.04, -0.06),            # the end of the wind: the build-up
    45: (10, 1.5, -4, 0.10, 0.01, -0.05),             # the hips and chest drive (through)
    HIT: (10, 0.5, 25, 0.19, -0.02, -0.035),          # the hand lands; the chest carries on
    50: (10.5, 0, 31, 0.22, -0.03, -0.04),
    60: (13, 1, 33, 0.27, -0.04, -0.055),             # the ring opens: a shove
    70: (15, 0, 32, 0.31, -0.03, -0.08),              # the press comes in surges: in ...
    80: (15.5, 1.5, 34, 0.33, -0.04, -0.09),          # ... gathers ...
    92: (18, 0.5, 33.5, 0.38, -0.035, -0.12),         # ... in again
    100: (19.5, 1.5, 35, 0.41, -0.045, -0.14),        # all his weight in it
    103: (10, -2, 29, 0.28, -0.02, -0.06),            # the boom jolts him back
    112: (13, 0, 31, 0.32, -0.03, -0.09),
    RELEASE: (12, 0.5, 30.5, 0.30, -0.03, -0.085),    # a small gather ...
    128: (17, 1, 36, 0.40, -0.04, -0.13),             # ... and he pushes through
    142: (12, 0, 31, 0.30, -0.03, -0.06),             # watches it fly
    160: (7, -1, 24, 0.16, -0.02, -0.03),
    END: (5, -1, 18, 0.10, -0.01, -0.01),
}
# ARM (the right): ("guard", offset) or (sweep, lift, reach) in the world; it lags the chest and lands at HIT
ARM = {
    0: ("guard", (0, 0, -0.22)), 10: ("guard", (0.12, 0.04, -0.2)), GO: ("guard", (0.14, 0.04, -0.16)),
    APPEAR: (35, -14, 0.92), 44: (38, -15, 0.92),     # out to his right, still back while the chest has started
    46: (14, -10, 0.95),                              # arriving fast (through)
    HIT: (-3, -8, 1.10),                              # level, in the chest; arrives at full speed
    49: (-3, -8, 1.12), 58: (-3, -7.5, 1.14), 68: (-3, -6.5, 1.19), 80: (-3, -6, 1.22), 90: (-3, -4.5, 1.27),
    100: (-3, -4, 1.32), 104: (-3, -9, 1.26), 113: (-3, -7, 1.27), RELEASE: (-3, -6, 1.24),
    129: (-3, -1, 1.42), 143: (0, 2, 1.28), 161: (8, -20, 1.05), END: (15, -45, 1.0),
}
# OFF (the left): guard offset or ("aim", sweep, lift, reach); it draws back after the arm has gone
OFF = {
    0: (0, 0, 0), 10: (0, 0, 0), GO: (0, 0, 0),
    APPEAR: ("aim", 25, -45, 0.95), 46: ("aim", 60, -45, 0.97), 49: ("aim", 130, -50, 0.97), 52: ("aim", 150, -47, 0.98),
    56: ("aim", 156, -43, 0.98), 66: ("aim", 162, -38, 0.98), 76: ("aim", 160, -40, 0.98), 88: ("aim", 166, -34, 0.98),
    98: ("aim", 168, -32, 0.98), 105: ("aim", 158, -42, 0.98), 114: ("aim", 163, -38, 0.98), 121: ("aim", 160, -41, 0.98),
    131: ("aim", 167, -33, 0.98), 146: ("aim", 156, -45, 0.97), 164: ("aim", 148, -49, 0.96), END: ("aim", 112, -55, 0.95),
}
# HEAD: (nod, turn) on the neck; the eyes stay on the target's chest, so it turns against the torso and lands last
HEAD = {
    0: (-3, 8), 10: (4, 12), GO: (0, 12),
    42: (5, 17), 46: (3, -25), 49: (0, -44), 53: (-1, -46.5),
    62: (-2, -47), 74: (-3, -48.5), 86: (-2, -47.5), 98: (-3, -49.5), 104: (1, -44), 110: (0, -45), 121: (-1, -46),
    131: (-6, -50), 146: (-9, -45), 164: (-11, -38), END: (-9, -33),
}
THROUGH = {"Torso": {45}, "Right Arm": {46}, "Left Arm": {46, 49}, "Head": {46}}   # keys the motion runs through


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

def lerp_track(track, f):
    ks = sorted(track)
    if f <= ks[0]:
        return track[ks[0]]
    if f >= ks[-1]:
        return track[ks[-1]]
    a = max(k for k in ks if k <= f)
    b = min(k for k in ks if k > f)
    t = (f - a) / (b - a)
    return tuple(x + (y - x) * t for x, y in zip(track[a], track[b]))


def torso_at(f):
    """the torso's typed values at frame f (read between its own keys)"""
    lean, bank, turn, fwd, side, h = lerp_track(TORSO, f)
    tv = P.torso_values(dict(lean=lean, bank=bank, turn=turn, fwd=fwd, side=side))
    return tuple(tv[:5]) + (h,), tv


memory = {}
for f in sorted(TORSO):
    pose_t, tv = torso_at(f)
    reach = fit_height(tv, feet_at(f))
    if abs(pose_t[5] - reach) > 0.01:
        print("NOTE f%d typed height %.3f, nearer leg reaches at %.3f" % (f, pose_t[5], reach))
    memory = key_values(rig, bag, f, "Torso", pose_t, memory=memory)
SPARE_L, SPARE_R = ("aim", 0, -80, 0.9), (0, -80, 0.9)   # the other arm while one is placed (not keyed)
pl_r = {n: bc.ArmPlacer(n) for n in ("Right Arm", "Left Arm")}
for f in sorted(ARM):
    pose = P.arms_and_head({"Torso": torso_at(f)[0]}, {"fist": ARM[f], "left": SPARE_L, "head": (0, 0)}, pl_r)
    memory = key_values(rig, bag, f, "Right Arm", pose["Right Arm"], memory=memory)
pl_l = {n: bc.ArmPlacer(n) for n in ("Right Arm", "Left Arm")}
for f in sorted(OFF):
    pose = P.arms_and_head({"Torso": torso_at(f)[0]}, {"fist": SPARE_R, "left": OFF[f], "head": (0, 0)}, pl_l)
    memory = key_values(rig, bag, f, "Left Arm", pose["Left Arm"], memory=memory)
for f in sorted(HEAD):
    memory = key_values(rig, bag, f, "Head", (HEAD[f][0], 0, HEAD[f][1], 0, 0, 0), memory=memory)
for fc in bag.fcurves:
    bone = fc.data_path.split('"')[1]
    for p in fc.keyframe_points:
        fr = int(round(p.co[0]))
        p.handle_left_type = p.handle_right_type = "AUTO" if fr in THROUGH.get(bone, ()) else "AUTO_CLAMPED"
        if bone == "Right Arm" and fr == HIT:   # the hand arrives at full speed (a landing), then stops in the chest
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
scene.frame_set(HIT)
tip = r6_rig.part_matrices(rig)["Right Arm"] @ Vector((0, -1, 0))
print("FIST AT HIT up %.2f forward %.2f" % (tip.y + 3, -tip.z))
scene.frame_set(HIT)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "animations", "hand", "flashover_attacker_" + TAG + ".blend"))
print("KEYED IN BLENDER:", TAG, "->", out)
