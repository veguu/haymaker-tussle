"""The Tempest's stance (TmpStance, a 72-frame looping idle), its legs rebuilt in BLENDER (owner 2026-12-07: "Fix the stance too").

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_stance_blender.py -- <tag> [slide]

Why: the old stance's left (front) foot stood 0.32 studs in front of the top of its leg (the knee rule), the leg leaning 6.5
degrees back, so the Tempest looked to stand on its heel. The pros' fighting idles in our bank (study/masterclass/tools/
pro_stances.py) keep every foot 0.03 to 0.46 behind its leg's top, the legs leaning 5 to 20 degrees forward, the tops slid
0.10 to 0.61 in front of the hips.
What is keyed:
- THE BODY (torso, head, arms): the stance's own keys, unchanged (Config/AnimClipsKitStyles TmpStance: 0, 33 and 72 for the torso
  and head, 0, 40 and 72 for the arms), on bezier curves that ease in and out, cycling.
- THE FEET: a control per foot, held on the old stance's own sole spot and heading the whole loop (the floor contact does not
  change, so every clip that ends on the stance still lands where it did).
- THE LEGS: each stands on its control and aims its top at a hip point carried by the torso. The right's hip point is where its
  top was; the left's is slid `slide` studs (default 0.5) in front of where it was, along its own toes, so the leg leans
  forward and its foot sits behind its top, as the pros' front legs do.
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
from hand_actions import curve, new_clip, key_values  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = ARGS[0] if ARGS else "S1"
SLIDE = float(ARGS[1]) if len(ARGS) > 1 else 0.5
END = 72
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
# the stance's own keys (Config/AnimClipsKitStyles.luau TmpStance), clip values: rx, ry, rz degrees, px, py, pz studs
K0 = {"Torso": (1.29, -1.53, -49.98, 0, 0, -0.02), "Head": (1.87, 4.59, 43.84, 0, 0, 0),
      "Right Arm": (-6.44, 17.2, 130.82, 0.61, -0.44, -0.42), "Left Arm": (-4.31, 12.87, -53.13, -0.5, -0.48, 0.03),
      "Right Leg": (-10.45, 24.65, 2.17, 0.21, 0.15, -0.07), "Left Leg": (-3.83, 25.42, -9.35, 0.23, 0.1, -0.06)}
KEYS = {
    0: K0,
    33: {"Torso": (2.19, -2.6, -49.95, 0, 0, -0.06), "Head": (0.47, 4.59, 43.84, 0, 0, 0),
         "Right Leg": (-11.62, 24.29, 4.49, 0.2, 0.2, -0.07), "Left Leg": (-2.92, 25.51, -11.89, 0.24, 0.13, -0.07)},
    40: {"Right Arm": K0["Right Arm"], "Left Arm": (-4.31, 12.88, -53.13, -0.5, -0.48, 0.03)},
    72: K0,
}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, "TmpStance")
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = True, "Idle", 0, END
memory = {}
for f in sorted(KEYS):
    for part, v in KEYS[f].items():
        memory = key_values(rig, bag, f, part, v, memory=memory)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"  # Sine/InOut: eases out of and into each key
    fc.modifiers.new("CYCLES")
    fc.update()

JF = r6_rig.joint_frames()


def parts_now():
    return r6_rig.part_matrices(rig)


def corners(m):
    return [m @ Vector((x, -1, z)) for x in (-0.5, 0.5) for z in (-0.5, 0.5)]


def heading(m):
    f = -(m.to_3x3() @ Vector((0, 0, 1)))
    return math.atan2(-f.x, -f.z)


# the old stance's legs (their own keys, no rig yet): each sole's spot, heading and floor; each leg's top per key frame
OLD = {}
for f in (0, 33, 72):
    scene.frame_set(f)
    OLD[f] = {k: v.copy() for k, v in parts_now().items()}
SOLE = {lg: OLD[0][lg] @ Vector((0, -1, 0)) for lg in ("Left Leg", "Right Leg")}
YAW = {lg: heading(OLD[0][lg]) for lg in SOLE}
FLOOR = {lg: min(c.y for c in corners(OLD[0][lg])) for lg in SOLE}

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


ctl = {}
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    hipbase = empty("HipBase." + side, None)
    c = hipbase.constraints.new("COPY_TRANSFORMS")
    c.target, c.subtarget = rig, "Torso"
    hip = empty("Hip." + side, hipbase, Matrix.Identity(4), 0.2, "SPHERE")
    for f in (0, 33, 72):
        torso = OLD[f]["Torso"]
        top = OLD[f][lg] @ Vector((0, 1, 0))
        if lg == "Left Leg":  # along the leg's own toes (S1 slid it along the chest's front: in this side-on stance that drove
            # the front leg 0.16 into the rear one)
            way = -(OLD[0][lg].to_3x3() @ Vector((0, 0, 1)))
            way.y = 0
            top = top + way.normalized() * SLIDE
        tj = torso @ JF["Torso"][1]  # the torso bone's frame in root space (part = joint @ C1^-1)
        hip.location = tj.inverted() @ top
        hip.keyframe_insert("location", frame=f)
    sole = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    sole.rotation_mode = "XYZ"
    for f in (0, 33, 72):
        sole.location = SOLE[lg]
        sole.rotation_euler = Euler((0, YAW[lg], 0), "XYZ")
        sole.keyframe_insert("location", frame=f)
        sole.keyframe_insert("rotation_euler", frame=f)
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


def fcurves_of(obj):
    from bpy_extras import anim_utils
    ad = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


for obj in list(ctl.values()) + [o for o in bpy.data.objects if o.name.startswith("Hip.")]:
    for fc in fcurves_of(obj):
        for p in fc.keyframe_points:
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.modifiers.new("CYCLES")
        fc.update()

# put each foot down: its lowest corner on the old stance's own floor level at every key
for _ in range(4):
    for lg, sole in ctl.items():
        ys = [fc for fc in fcurves_of(sole) if fc.data_path == "location" and fc.array_index == 1][0]
        for f in (0, 33, 72):
            scene.frame_set(f)
            d = FLOOR[lg] - min(c.y for c in corners(parts_now()[lg]))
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
# against the stance file the tools use (gold/anim/stance_tempest.json, one pose): the upper body must match exactly at frame 0
st = json.load(open(os.path.join(ROOT, "gold", "anim", "stance_tempest.json")))[0]["keys"][0]["poses"]
print("FRAME 0 vs stance_tempest.json:", {p: round(max(abs(a - b) for a, b in zip(frames[0][i * 12:i * 12 + 12], st[p]["cf"])), 4)
                                         for i, p in enumerate(PARTS)})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "animations", "hand", "tempest_stance_" + TAG + ".blend"))
print("KEYED IN BLENDER:", TAG, "slide", SLIDE, "->", out)
