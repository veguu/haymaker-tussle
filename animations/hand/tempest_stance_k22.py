"""The Tempest's stance (TmpStance), K15: a taekwondo fighter bouncing lightly on the spot, keyed in BLENDER.
Plan: design/kits/tempest_stance_plan_v1.md, sections 10 and 11 (the owner, 2026-12-11, on K14: "the stance looks weird",
then "Yes, restart" from K9's posture). Reference: real taekwondo sparring footage (4q7VQQyyoKg, 0:27-0:31) and K9's
posture, which the owner liked ("i like the passive animation").

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_stance_k15.py -- <tag>

K15: the look leads. K9's posture (the chest a few degrees into the target, the front leg nearly upright, the rear leg
bent, the lead hand reaching low toward the target, the rear hand by the jaw) with K9's faults left out (no head nod, no
arm inside the body) and K14's calm motion (a 0.6 s bounce of about 0.12, a quicker turn at the lows, a visible front and
back rock, the arms settling late). Frame 0 was posed and measured alone first, then the lows and tops around it.
What is keyed, every value posed by eye against renders from behind, the side and the front (no formula places anything):
- THE BODY: the torso, head and arms at the keys below, on bezier curves, cycling over 72 frames (two bounces). The head
  and arms follow the torso two and three frames late.
- THE FEET: a control per foot on the old stance's own spots, toes straight ahead (settled rule 5), its height set every two
  frames so the sole's lowest corner touches the floor.
- THE LEGS: each stands on its foot and aims its top at a point the torso carries (HIPS, in the torso part: x right, y up,
  -z front), like an IK foot: the rig solves the leg, the animator keys the body.
Writes animations/hand/tempest_stance_<tag>.blend and study/masterclass/out/tempest/<tag>.json (every frame, id "new")."""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import r6_rig  # noqa: E402
from hand_actions import new_clip, key_values  # noqa: E402
from bpy_extras import anim_utils  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = ARGS[0] if ARGS else "K1"
END = 72
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")

# ---------------------------------------------------------------- the keys (clip values: rx, ry, rz degrees; px, py, pz studs)
# Torso: rx + = leans forward, rz - = turns the chest right (side-on, left side to the target), px + = moves left,
# py + = moves back, pz + = moves up. Head: rz + = turns to its left (back against the chest's turn, so the eyes are on the
# target), rx + = chin down. Arms: rz swings the arm forward (- for the left, + for the right); ry turns a raised arm across
# (+ in for the right arm, toward the target for the left). Arm positions: right px + = forward, left px + = back;
# py + = up; pz + = out to the side.
# Frame 0, posed alone first (plan section 11): K9's posture, the chest 3.5 degrees into the target, the lead arm reaching
# forward at about chest height outside the torso, the rear hand by the jaw. The loop is keyed around it: two bounces of
# 36 frames, 9 the low with the weight forward, 27 the top, 45 the low with the weight back, 63 the top; frame 0 falls
# halfway down into the first low.
T0 = (5.5, 0, -30.0, -0.2, -0.2, 0.03)
H0 = (4, 0, 65.0, 0, 0, 0.18)
LA0 = (0, 40, -82, 0, -0.1, 0.37)
RA0 = (0, 75, 135, 0.72, -0.6, -0.92)
TORSO = {
    9: (6.3, 0, -30.5, -0.2, -0.25, -0.03),
    27: (5.8, 0, -30.0, -0.2, -0.18, 0.09),
    45: (5.3, 0, -29.5, -0.2, -0.15, -0.03),
    63: (5.8, 0, -30.0, -0.2, -0.18, 0.09),
}
# The head has its own beat: it arrives four frames after the body, dips its eyes about 4 degrees at each low (the weight of the
# head carrying on down) and lifts them again at the top, and looks a degree to each side as the weight rocks. Its tilt
# also takes back the chest's lean, so the eyes stay on the target.
HEAD_LAG = 4
HEAD = {9: (4.5, 0, 46, 0, 0, 0), 27: (4, 0, 45, 0, 0, 0), 45: (5, 0, 44, 0, 0, 0), 63: (4, 0, 45, 0, 0, 0)}
# The arms answer the two lows differently. The lead (left) hand reaches a little toward the target as the weight goes
# forward and draws back and down as it goes back; it arrives three frames late. The rear (right) hand sinks a touch with
# the forward low and comes up to the jaw with the back low; it arrives four frames late, so the two hands never move as twins.
LA_LAG, RA_LAG = 3, 4
LEFT_ARM = {9: (0, 42, -80, 0, -0.13, 0.37), 27: (0, 40, -77, 0, -0.08, 0.37), 45: (0, 37, -70, 0, -0.14, 0.38),
            63: (0, 40, -75, 0, -0.09, 0.37)}
RIGHT_ARM = {9: (0, 74.5, 135, 0.72, -0.58, -0.92), 27: (0, 75, 135, 0.72, -0.59, -0.92), 45: (0, 77, 138, 0.7, -0.6, -0.93),
             63: (0, 75, 135, 0.72, -0.59, -0.92)}
# K21 (the owner: "Yes, copy both"): the white reference's high guard and its sideways torso tilt. Both arms stay in
# their shoulders (no slide: positions 0) and turn up so both fists sit in front of the face; they hold still and only
# ride the body's dip (simple, not lively). The torso tilts toward the straight front leg.
_g = [float(v) for v in os.environ.get("GUARD", "-35,-130,55,125,-8,0.3,0.6").split(",")]
_fw = _g[5] if len(_g) > 5 else 0.0  # both arms slid forward off the chest (R6: aesthetics over anatomy), studs
_lfw = _g[6] if len(_g) > 6 else _fw  # the lead arm can sit further forward, so the crossed arms pass in front of each other
LA_G = (0, _g[0], _g[1], -_lfw, 0, 0)
RA_G = (0, _g[2], _g[3], _fw, 0, 0)
LEFT_ARM = {k: LA_G for k in (9, 27, 45, 63)}
RIGHT_ARM = {k: RA_G for k in (9, 27, 45, 63)}
TORSO = {k: (v[0], _g[4], v[2], v[3], v[4], v[5]) for k, v in TORSO.items()}
# K22 (the owner on K21: "it still looks absolutely nothing like the reference"): the pose is FITTED to the white
# reference frame (2XNwnPyd110 at 0:34.5) instead of judged by eye. A search moved these very key values and a camera
# until the R6 boxes covered the reference rig's outline (83 % overlap) and hit the arms' hand and shoulder ends, the
# legs' tops and feet and the head's top read off the zoomed picture (scratchpad posefit2.py; fit picture in
# design/kits/out/stance_legs/k22_fit_vs_ref.jpg). The arms are the fit's, held still; the torso takes the fit's lean
# (+4 on the dip keys) and tilt; the legs' tops and feet and the feet's turns are the fit's, on the same foot-locked rig.
LA_G = (5.18, -36.39, -138.39, -0.45, -0.07, -0.17)
RA_G = (-73.09, 6.1, 96.63, 0.16, -0.1, 0.51)  # slid out 0.4 so it clears the chest
LEFT_ARM = {k: LA_G for k in (9, 27, 45, 63)}
RIGHT_ARM = {k: RA_G for k in (9, 27, 45, 63)}
TORSO = {k: (v[0] + 4.1, -4.22, v[2], v[3], v[4], v[5]) for k, v in TORSO.items()}
# the spring: the torso turns quicker at the lows than at the tops (its handles there are shortened, the tops' lengthened)
LOWS, TOPS = (9, 45), (27, 63)
# where each leg's top is aimed, in the torso part
# K16 (stance legs plan, section 6): each leg aims at its own socket, so its top stays in the hip and rides up into
# the torso as the body sinks; the feet spread in a wide A (front about 10 degrees out and 3 forward, rear about 17
# out and 10 forward, the rear heavier), wider than the plan's 8 and 13 because the side-on chest puts the two
# sockets only 0.64 apart side to side, and the game camera needs daylight between the legs.
# the tops aim a touch outside the sockets (0.64), as the Bruiser stance does, so the two leg tops never cut into each
# other under the torso where the side-on chest brings the sockets close
# K17, layout C (the owner's pick from R6 references, 2026-12-11: "C, staggered"): the front leg nearly straight
# under its hip, the rear leg set back about 22 degrees, a slight A, the body sunk a little (Untitled Boxing Game,
# Devlo and Kaks R6 stances: design/kits/out/stance_legs/layout_C_staggered.jpg).
# K18: both feet turned 25 degrees with the chest (the owner: "Fix waist first"), so the leg tops sit square under the
# side-on torso instead of poking their corners out of the waist. This goes against "toes straight ahead" for this
# stance: the waist read as broken with them straight.
# K20b: as K20 but the rear leg 20 out and 8 back, closer to the white reference seen at its own angle.
# K20 (the owner: 'how does it look from the front? ... it seems off compared to the white ref'): the legs turn
# with the torso as one R6 block, as in the white reference; the front leg nearly straight under its hip, the rear
# leg angled 12 out and 14 back in the torso's own frame. Foot yaw follows the chest.
# K19 (fixed against the references side by side): chest turned 30 not 50, feet 1.5 apart and 1.0 staggered so both
# legs show from behind, feet turned 10. The leg tops meet the torso's bottom edge, as in every layout C reference (no ride into the torso).
HIPS = {"Left Leg": (-0.65, -0.98, -0.38), "Right Leg": (0.52, -0.98, -0.28)}  # K22: the fit's leg tops
# the feet: the old stance's own sole spots (root space), toes straight ahead
SPOTS = {"Left Leg": (-0.42, -1.70), "Right Leg": (0.79, 0.10)}  # K22: the fit's feet
FLOOR = -3.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, "TmpStance")
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = True, "Idle", 0, END
memory = {}


def key_part(part, keys, lag=0):
    global memory
    frames = sorted(k for k in keys if k < END)
    for f in frames + [frames[0] + END]:
        memory = key_values(rig, bag, f + lag, part, keys[f if f < END else frames[0]], memory=memory)


key_part("Torso", TORSO)
key_part("Head", HEAD, HEAD_LAG)
key_part("Left Arm", LEFT_ARM, LA_LAG)
key_part("Right Arm", RIGHT_ARM, RA_LAG)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.modifiers.new("CYCLES")
    fc.update()
    if '"Torso"' in fc.data_path:
        for p in fc.keyframe_points:
            k = int(round(p.co[0])) % END
            scale = 0.5 if k in LOWS else 1.3 if k in TOPS else None
            if scale:
                p.handle_left_type = p.handle_right_type = "FREE"
                p.handle_left = p.co + (p.handle_left - p.co) * scale
                p.handle_right = p.co + (p.handle_right - p.co) * scale
        fc.update()

JF = r6_rig.joint_frames()
BASE = bpy.data.objects.new("RootSpace", None)
scene.collection.objects.link(BASE)
BASE.matrix_world = rig.matrix_world @ r6_rig.M


def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.empty_display_size, e.empty_display_type = size, shape
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.matrix_basis = local
    return e


def fcurves_of(obj):
    ad = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


KEYF = sorted(TORSO)
FOOTF = list(range(0, END + 1, 2))  # the feet's height keys (the floor contact), every 2 frames
feet = {}
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    hipbase = empty("HipBase." + side, None)
    c = hipbase.constraints.new("COPY_TRANSFORMS")
    c.target, c.subtarget = rig, "Torso"
    hip = empty("Hip." + side, hipbase, Matrix.Identity(4), 0.2, "SPHERE")
    hip.location = JF["Torso"][1].inverted() @ Vector(HIPS[lg])  # the torso bone's frame is the part's @ C1
    foot = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    foot.rotation_mode = "XYZ"
    foot.rotation_euler = Euler((0, math.radians({"L": 5.2, "R": -41.3}[side]), 0), "XYZ")  # K22: the fit's foot turns
    for f in FOOTF:
        foot.location = Vector((SPOTS[lg][0], FLOOR + 0.0, SPOTS[lg][1]))
        foot.keyframe_insert("location", frame=f)
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = foot
    c = legctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = hip, "TRACK_Y"
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Foot lock"
    c.target = joint
    feet[lg] = foot
    for fc in fcurves_of(foot):
        for p in fc.keyframe_points:
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.modifiers.new("CYCLES")
        fc.update()


def low(lg):
    m = r6_rig.part_matrices(rig)[lg]
    return min((m @ Vector((x, -1, z))).y for x in (-0.5, 0.5) for z in (-0.5, 0.5))


# each sole's lowest corner on the floor at every key (the lean changes with the bounce, so its height does too)
for _ in range(4):
    for lg, foot in feet.items():
        ys = [fc for fc in fcurves_of(foot) if fc.data_path == "location" and fc.array_index == 1][0]
        for f in FOOTF:
            scene.frame_set(f)
            d = FLOOR - low(lg)
            for p in ys.keyframe_points:
                if int(round(p.co[0])) == f:
                    p.co[1] += d; p.handle_left[1] += d; p.handle_right[1] += d
        ys.update()

frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": TAG, "loop": True,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "tempest", TAG + ".json")
json.dump([clip], open(out, "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "animations", "hand", "tempest_stance_" + TAG + ".blend"))
print("KEYED IN BLENDER:", TAG, "->", out)
