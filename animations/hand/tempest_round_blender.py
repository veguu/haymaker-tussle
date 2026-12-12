"""Tempest M1 hit 4, the hopping roundhouse, keyed in BLENDER (owner 2026-12-06, universal: Eclipse is dropped).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_round_blender.py -- <tag>

What is keyed, and by what (nothing here computes motion frame by frame):
- THE BODY (torso, head, arms): the approved kick's own key poses, read from the Eclipse retime the owner's plan fixed
  (study/masterclass/out/tempest/R4p_eclipse_bake.json, at its key frames 0, 3, 8, 10, 11, 12, 15, 18, 21, 44 and 48, plus
  28 and 36 to keep the shape of its slow settle). One bezier F-curve per channel through them. The hook (left) hand snaps
  back to the stance guard by frame 4 instead of drifting (the reviewer's "hook fist lingering" on R4p).
- THE WEIGHT: an additive NLA layer on the torso: over the standing (left) foot while it stands alone (13 -> 34), centred
  again as the right foot sets down (41 -> 48).
- B6 (the owner, 2026-12-07: "A, hop in place", and M1s never step): each foot lands on its own stance spot and stays.
- THE FEET: a control per foot (an empty), keyed only at land, held plant, lift, passing and plant, with bezier F-curves.
  Each leg is rigged to its control: it stands on the control (Copy Transforms) and aims its top at the hip (Damped Track to
  a point on the torso), like an IK foot. The rig solves the leg; the animator keys the foot.
- Each foot key is put down by snapping its lowest corner to the stance's own floor level (or 0.2 / 0.25 above it for a
  raised key), read from the evaluated rig at that key's frame.
Writes animations/hand/tempest_round4_<tag>.blend (open it to see the curves, the NLA layer, the controls and constraints) and
study/masterclass/out/tempest/<tag>.json (every evaluated frame, r6 clip format, entry id "new")."""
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

TAG = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "B4a"
END, STRIKE = 48, 12  # B6, the owner's pick 2026-12-07 ("A, hop in place"; M1s never step): no settle steps, the approved length
SRC = json.load(open(os.path.join(ROOT, "study", "masterclass", "out", "tempest", "R4p_eclipse_bake.json")))
SRC = next(x for x in SRC if x["id"] == "new")["keys"]
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
# the legs on their plain clip keys (no foot lock): the same retime with the legs left as the clip has them (R4f)
FKSRC = json.load(open(os.path.join(ROOT, "study", "masterclass", "out", "tempest", "R4f_eclipse_fk_legs.json")))
FKSRC = next(x for x in FKSRC if x["id"] == "new")["keys"]
# B8: the clip ends on the Tempest's new taekwondo stance (K15f, animations/hand/tempest_stance_k15.py, plan
# design/kits/tempest_stance_plan_v1.md): from 44 every part is the stance itself, carried on into its bounce, so 44 is the
# stance's frame 68 (on the way down from its top at 63) and 48 its frame 0, where the game's stance picks up.
STANCE_CLIP = json.load(open(os.path.join(ROOT, "study", "masterclass", "out", "tempest", "K15f.json")))
STANCE_CLIP = next(x for x in STANCE_CLIP if x["id"] == "new")["keys"]
INTO = 44  # from here on, the stance


def cfm(cf):
    """A clip 'cf' (x, y, z, then the rotation rows) as a 4x4 Matrix."""
    m = Matrix(((cf[3], cf[4], cf[5], cf[0]), (cf[6], cf[7], cf[8], cf[1]), (cf[9], cf[10], cf[11], cf[2]), (0, 0, 0, 1)))
    return m


def src(part, f):
    """The approved body (R4p) for the torso, head and arms and the clip's own legs (R4f), until the stance takes over at 44."""
    if f >= INTO:
        return cfm(STANCE_CLIP[(f - END) % (len(STANCE_CLIP) - 1)]["poses"][part]["cf"])
    if "Leg" in part:
        return cfm(FKSRC[min(f, 48)]["poses"][part]["cf"])
    return cfm(SRC[min(f, 48)]["poses"][part]["cf"])


# ---------------------------------------------------------------- the rig and the body keys
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, "TmpHit4")
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = False, "Action", 0, END, float(STRIKE)

BODY = (0, 8, 10, 11, 12, 15, 18, 21, 28, 36, 44, 48)
KEYS = {
    "Torso": BODY, "Head": BODY,
    "Right Arm": (0, 3) + BODY[1:],                # passes through the stance guard at 3, as the plan has it
    # the hook hand: back to the guard by 4 (the stance's own left arm). B10: no key at 36, where the approved kick
    # lowered it toward the old stance's low guard; it now carries on from 28 straight up into the new guard at 44.
    "Left Arm": (0, 4) + tuple(f for f in BODY[1:] if f != 36),
    "Right Leg": (0, 8, 10, 11, 12, 15, 18, 21, 28, 44, 48),  # FK until its foot control takes it (26-29)
    "Left Leg": (0, 4, 8, 10, 44, 48),                        # FK until its control takes it in the hop (4-6)
}
THROUGH = {10, 11, 12, 15, 18}  # the kick runs through these poses (Auto handles); the rest settle (Auto Clamped)
memory = {}
for part, frames in KEYS.items():
    for f in frames:
        m = src(part, END) if (part == "Left Arm" and f == 4) else src(part, f)
        memory = key_values(rig, bag, f, part, r6_rig.read_values(m, None), memory=memory)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO" if int(round(p.co[0])) in THROUGH else "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the weight layer (additive NLA strip on the torso)
base_track = rig.animation_data.nla_tracks.new()
base_track.name = "Body"
strip = base_track.strips.new("Body", 0, action)
strip.action_slot = rig.animation_data.action_slot
rig.animation_data.action = None
weight, wbag = new_clip(rig, "TmpHit4_weight")
rig.animation_data.action = None
# root-space shifts (x right, z back) -> the torso Transform's translation (RootJoint C0 maps t to root (-tx, tz, ty))
# B6, weight first: the approved kick keeps its mass centre near the root all through (measured, hopmeasure.py); on the one
# (left) foot it sits about 0.55 off that foot's stance spot, so the hips lean about 0.28 toward it (left and forward) as it
# lands, sinking 0.15 to take the hop (13), hold over it through the kick (18 -> 34), sink a little as the right foot sets
# down (41) and settle centred at the stance (48).
WEIGHT = ((6, 0.0, 0.0, 0.0), (13, -0.10, -0.15, -0.10), (18, -0.20, -0.05, -0.20), (34, -0.20, -0.03, -0.20), (41, 0.0, -0.08, 0.0), (48, 0.0, 0.0, 0.0))
from hand_actions import curve  # noqa: E402
for f, sx, sy, sz in WEIGHT:
    for i, v in enumerate((-sx, sz, sy)):
        curve(wbag, "Torso", "location", i).keyframe_points.insert(f, v)
for fc in wbag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.update()
wtrack = rig.animation_data.nla_tracks.new()
wtrack.name = "Weight"
wstrip = wtrack.strips.new("Weight", 0, weight)
wstrip.action_slot = weight.slots[0]
wstrip.blend_type = "ADD"
for st in (strip, wstrip):  # a strip spans its action's range when it was made: set it to the whole clip (B4d lost its layer)
    st.action_frame_start, st.action_frame_end = 0, END
    st.frame_start, st.frame_end = 0, END

# ---------------------------------------------------------------- the foot controls and the leg rig
BASE = bpy.data.objects.new("RootSpace", None)  # Roblox root space: the rig's place, axes turned by r6_rig.M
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


JF = r6_rig.joint_frames()  # (C0, C1) per joint, Roblox axes
# the stance (the clip's last frame): each leg's top in the torso joint frame, its sole, and the floor its corners stand on
def part_root(f):
    """Each part relative to the root (Roblox axes) from the source clip at frame f."""
    tc0, tc1 = JF["Torso"]
    torso = tc0 @ src("Torso", f) @ tc1.inverted()
    out = {"Torso": torso}
    for p in PARTS[1:]:
        c0, c1 = JF[p]
        out[p] = torso @ c0 @ src(p, f) @ c1.inverted()
    return out


def corners(m):
    return [m @ Vector((x, -1, z)) for x in (-0.5, 0.5) for z in (-0.5, 0.5)]


STANCE = part_root(END)
FLOOR = {lg: min(c.y for c in corners(STANCE[lg])) for lg in ("Left Leg", "Right Leg")}
torso_joint_stance = JF["Torso"][0] @ src("Torso", END)  # the torso bone's frame at the stance, root space

ctl, hips = {}, {}
for side, lg in (("L", "Left Leg"), ("R", "Right Leg")):
    # the hip point: where the stance leg's top sits, carried by the torso bone
    hipbase = empty("HipBase." + side, None)
    c = hipbase.constraints.new("COPY_TRANSFORMS")
    c.target, c.subtarget = rig, "Torso"
    hip = empty("Hip." + side, hipbase, Matrix.Identity(4), 0.2, "SPHERE")
    hips[lg] = hip  # keyed below (B7), once the foot spots are known
    # the foot control: origin at the sole centre, turned only about the vertical (its heading), keyed by hand below
    sole = empty("Foot." + side, BASE, Matrix.Identity(4), 0.6, "CIRCLE")
    sole.rotation_mode = "XYZ"
    # the leg: stands on the control, its top aimed at the hip (local Y = the R6 leg's up)
    legctl = empty("Leg." + side, None)
    c = legctl.constraints.new("COPY_TRANSFORMS")
    c.target = sole
    c = legctl.constraints.new("DAMPED_TRACK")
    c.target, c.track_axis = hip, "TRACK_Y"
    part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
    joint = empty("LegJoint." + side, part, JF[lg][1])
    # the bone follows (Blender axes: the joint frame in root space, turned by M, is the bone's armature matrix)
    c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
    c.name = "Foot lock"
    c.target = joint
    ctl[lg] = (sole, c)
# Copy Transforms on the bone copies the WORLD matrix of LegJoint, which is RootSpace-based: RootSpace = rig @ M, so
# LegJoint world = rig @ M @ (root-space joint) = rig @ (armature-space bone matrix). Right.


def heading(m):
    f = -(m.to_3x3() @ Vector((0, 0, 1)))
    return math.atan2(-f.x, -f.z)  # the yaw that turns +Z onto -look


def key_foot(lg, f, pos, yaw, last):
    sole = ctl[lg][0]
    if last is not None:
        while yaw - last > math.pi: yaw -= 2 * math.pi
        while yaw - last < -math.pi: yaw += 2 * math.pi
    sole.location = pos
    sole.rotation_euler = Euler((0, yaw, 0), "XYZ")
    sole.keyframe_insert("location", frame=f)
    sole.keyframe_insert("rotation_euler", frame=f)
    return yaw


# ---------------------------------------------------------------- B7: the feet and the hips, as one leg performance
FK = {f: part_root(f) for f in range(END + 1)}
sole_of = lambda m: m @ Vector((0, -1, 0))
top_of = lambda m: m @ Vector((0, 1, 0))
HOME = {lg: sole_of(STANCE[lg]) for lg in FLOOR}
HL, HR = HOME["Left Leg"], HOME["Right Leg"]
# Both feet start where the game shows them after the hook (on their stance spots: the game's live legs hold them there), so
# the clip takes the legs over with no jump. Left: hops straight up off its spot (the clip's own height) and comes back down on
# it at contact; it stands there, turning with the body, to the end. Right: rises off its spot into the clip's own kick (its own
# leg from 7 to 24), then is pulled back close under its hip, round the outside of the standing leg (not through it, not out to
# the clip's old landing spot), and set down on its spot. (frame, spot, lift, heading); lift None = the clip's own height.
OWN = "own"
TURN33 = float(os.environ.get("TURN33", "-15"))  # the returning foot's heading as it passes the standing leg
PASS33 = float(os.environ.get("PASS33", "0.9"))  # how far out (x) the returning foot passes the standing leg
PLAN = {
    "Left Leg": [(0, HL, 0, "home"), (3, HL, 0.25, "home"), (7, HL, 0.9, OWN), (10, HL, 0.35, OWN), (12, HL, 0, OWN)]
                + [(f, HL, 0, OWN) for f in (15, 18, 21, 24, 28, 32, 36, 40)] + [(44, HL, 0, "home"), (48, HL, 0, "home")],
    "Right Leg": [(0, HR, 0, "home"), (1, HR, 0.12, "home"), (3, OWN, None, OWN), (5, OWN, None, OWN), (7, OWN, None, OWN),
                  (24, OWN, None, OWN), (25, OWN, None, OWN), (26, OWN, None, OWN),
                  (29, Vector((0.55, 0, -2.0)), 0.7, OWN), (33, Vector((PASS33, 0, -0.6)), 0.35, TURN33),
                  (36, Vector((0.95 * HR.x + 0.0375, 0, 0.95 * HR.z - 0.03)), 0.05, "home"), (37, HR, 0, "home"),  # just over its spot, then down: no skid
                  (40, HR, 0, "home"), (44, HR, 0, "home"), (48, HR, 0, "home")],
}
LAND = {("Left Leg", 12), ("Right Leg", 37)}
INFL = {"Left Leg": ((0, 1.0), (END - 1, 1.0), (END, 0.0)),
        "Right Leg": ((0, 1.0), (5, 1.0), (7, 0.0), (24, 0.0), (27, 1.0), (END - 1, 1.0), (END, 0.0))}
for lg, keys in PLAN.items():
    last = None
    for f, what, lift, turn in keys:
        own = FK[f][lg]
        pos = sole_of(own) if isinstance(what, str) else what.copy()
        h_own, h_home = heading(own), heading(STANCE[lg])
        if last is not None:
            while h_home - last > math.pi: h_home -= 2 * math.pi
            while h_home - last < -math.pi: h_home += 2 * math.pi
        if isinstance(turn, (int, float)):  # degrees off the stance's heading
            yaw = h_home + math.radians(turn)
        else:
            yaw = h_own if turn == OWN else h_home if turn == "home" else (last + h_home) / 2
        last = key_foot(lg, f, pos, yaw, last)
for lg, on in INFL.items():
    c = ctl[lg][1]
    for f, v in on:
        c.influence = v
        c.keyframe_insert("influence", frame=f)
# The hip points (in the torso bone's frame): the top of the clip's own leg. The STANDING left leg's is slid forward along its
# own toes until its foot sits 0.12 behind its top (the stance's own value; the pros' fighting stances: 0.03 to 0.46), at most
# 0.6 (the pros' furthest). From 44 both are the stance's own tops.
WAY = lambda m: (lambda w: Vector((w.x, 0, w.z)).normalized())(-(m.to_3x3() @ Vector((0, 0, 1))))
SLIDES = {}
# B8: at 0 the legs are the stance's own legs, where the stance has them (the game holds the stance's feet and legs through
# hits 1 to 3, so the clip takes them over as they are)
for lg, hip in hips.items():
    for f in sorted(set(BODY) | {k[0] for k in PLAN[lg]}):
        top = top_of(STANCE[lg]) if f == 0 or (f == 1 and lg == "Right Leg") else top_of(FK[f][lg])  # the kicking leg rises first
        if lg == "Left Leg" and 0 < f < 44:  # through the hop too, so the lean builds without a jump
            way = WAY(FK[f][lg])
            s = max(0.0, min(0.6, (HL - top).dot(way) + 0.12))
            top = top + way * s
            SLIDES[f] = round(s, 2)
        tj = JF["Torso"][0] @ src("Torso", f)
        hip.location = tj.inverted() @ top
        hip.keyframe_insert("location", frame=f)
print("LEFT HIP SLIDES:", SLIDES)


def fcurves_of(obj):
    from bpy_extras import anim_utils
    ad = obj.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


for lg in ctl:
    for fc in fcurves_of(ctl[lg][0]):
        for p in fc.keyframe_points:
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
        fc.update()


# ---------------------------------------------------------------- put each key's foot down (snap to the floor)
def leg_now(lg):
    return r6_rig.part_matrices(rig)[lg]


for _ in range(4):
    for lg, keys in PLAN.items():
        sole = ctl[lg][0]
        ys = [fc for fc in fcurves_of(sole) if fc.data_path == "location" and fc.array_index == 1][0]
        for f, what, lift, _turn in keys:
            if lift is None or f >= END:
                continue
            scene.frame_set(f)
            low = min(c.y for c in corners(leg_now(lg)))
            for p in ys.keyframe_points:
                if int(round(p.co[0])) == f:
                    p.co[1] += FLOOR[lg] + lift - low
                    p.handle_left[1] += FLOOR[lg] + lift - low
                    p.handle_right[1] += FLOOR[lg] + lift - low
        ys.update()
# a landing comes down without easing into the floor: the falling side of each landing key is straight (Vector)
for lg in ctl:
    for fc in fcurves_of(ctl[lg][0]):
        if fc.data_path == "location" and fc.array_index == 1:
            for p in fc.keyframe_points:
                if (lg, int(round(p.co[0]))) in LAND:
                    p.handle_left_type = "VECTOR"
            fc.update()

# ---------------------------------------------------------------- mute test: the weight layer must move the torso
def torso_at(f):
    scene.frame_set(f); return r6_rig.part_matrices(rig)["Torso"].translation.copy()
on = {f: torso_at(f) for f, *_ in WEIGHT}
wtrack.mute = True
off = {f: torso_at(f) for f, *_ in WEIGHT}
wtrack.mute = False
print("MUTE TEST (torso moved by the weight layer, root x y z):", "  ".join("%d: %.2f %.2f %.2f" % (f, *(on[f] - off[f])) for f in on))
# ---------------------------------------------------------------- bake the evaluated rig
frames = []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
clip = {"id": "new", "name": TAG, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}}
                 for f, v in enumerate(frames)]}
out = os.path.join(ROOT, "study", "masterclass", "out", "tempest", TAG + ".json")
json.dump([clip], open(out, "w"))
scene.frame_set(STRIKE)
blend = os.path.join(ROOT, "animations", "hand", "tempest_round4_" + TAG + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", TAG, "floor", {k: round(v, 3) for k, v in FLOOR.items()}, "->", out)
