"""The Inferno's Jet Dash (InfT), keyed in BLENDER (owner 2026-12-06, universal: everything is made in Blender).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/jet_dash_blender.py -- <tag>

The plan: design/kits/ringout_mobility_anims_v1.md section 2 and its reference study (side-view dash xMybWUghySg, Jinwoo's
flight Dbm6SBghSTk, Bakugo's explosive speed HOuCj7gQB-c). The owner's six answers, 2026-12-07: the body alone first.

The beats are on the run's own shape (Config Specials.Combust: startup 0.08 s, a build from 50 to 140 studs/s over 0.42 s,
the flight 0.05 s longer, then a run at about 80): set-off 0-5, travel 5-30 (the lean grows with the speed), the flight's
tail 30-33, the arrival 33-45 (the hands forward to the guard, the first strides), recovery 45-54 to the stance.

What is keyed, and how (nothing here computes motion frame by frame):
- EACH KEY IS A POSE, written below as the body's own terms in the root's space: how far the chest tips forward and
  turns, where the hips are, which way each limb points (and how far its top slides). Each is turned into the joints'
  Transforms once, on its own frame, and keyed. Between keys Blender's bezier F-curves move the body (Auto handles on
  the frames the motion runs through, Auto Clamped where it settles).
- The first and last keys are the Inferno's stance exactly (Config AnimClipsKitStyles InfStance frame 0).
- THE LIFE: an additive NLA layer: the hands shiver a little at first and more as the push grows, the trailing foot
  drifts. Keys every few frames, alternating.
- No foot controls: the feet are carried, never planted, until the arrival, and there the game's run takes the legs
  back (the clip's `free` frame). A foot locked to the floor would slide 1 to 2 studs a frame in the clip's own space.
Writes animations/hand/jet_dash_<tag>.blend and animations/hand/out/jet_dash.json (every evaluated frame, r6 clip
format, entry id "new")."""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import r6_rig  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

TAG = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else "J1"
END, STRIKE, FREE = 54, 5, 38
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
# the Inferno's stance (InfStance frame 0): its joints' Transforms as clip values
STANCE = {
    "Torso": (9.15, -4.05, -23.68, 0, 0, -0.1),
    "Head": (-4.52, 2.44, 21, 0, 0, 0),
    "Right Arm": (-11.94, 17.67, 157.89, 0.53, -0.61, -0.47),
    "Left Arm": (-11.17, -18.75, -151.26, -0.82, -0.58, -0.48),
    "Right Leg": (-14.36, 10.45, 2.74, 0.08, 0.26, -0.06),
    "Left Leg": (-5.18, 14.71, -34.08, 0.17, 0.11, -0.04),
}
JF = r6_rig.joint_frames()  # (C0, C1) per joint, Roblox axes
LIMB = ("Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")


def tmat(values):
    m = Euler([math.radians(v) for v in values[:3]], "ZYX").to_matrix().to_4x4()
    m.translation = Vector(values[3:6])
    return m


def parts_of(transforms):
    """Each part in the root's space (Roblox axes: x right, y up, -z forward) from joint Transforms."""
    c0, c1 = JF["Torso"]
    torso = c0 @ transforms["Torso"] @ c1.inverted()
    out = {"Torso": torso}
    for p in LIMB:
        c0, c1 = JF[p]
        out[p] = torso @ c0 @ transforms[p] @ c1.inverted()
    return out


ST = parts_of({p: tmat(v) for p, v in STANCE.items()})
DOWN = Vector((0, -1, 0))


def look_angles(m):
    """A torso's forward tip (degrees, + = chest forward) and turn (degrees, + = to the left), from its matrix."""
    up = m.to_3x3() @ Vector((0, 1, 0))
    fwd = -(m.to_3x3() @ Vector((0, 0, 1)))
    return math.degrees(math.asin(max(-1, min(1, -up.z)))), math.degrees(math.atan2(-fwd.x, -fwd.z))


ST_PITCH, ST_YAW = look_angles(ST["Torso"])
ST_HIP = ST["Torso"] @ Vector((0, -1, 0))
# how far each stance limb's top is slid off its joint, in the torso's own frame (the stance's Transforms move them)
ST_SLIDE = {p: ST["Torso"].to_3x3().inverted() @ ((ST[p] @ JF[p][1].translation) - (ST["Torso"] @ JF[p][0]).translation)
            for p in LIMB}


def chest(pitch, yaw, roll=0.0):
    return (Matrix.Rotation(math.radians(yaw), 3, "Y") @ Matrix.Rotation(math.radians(-pitch), 3, "X")
            @ Matrix.Rotation(math.radians(roll), 3, "Z"))


def aim_rot(torso_rot, d, twist=0.0):
    """A limb pointing along d (its sole or hand end), turned no more than it must be from hanging off the torso."""
    d = Vector(d).normalized()
    q = (torso_rot @ DOWN).rotation_difference(d)
    return Matrix.Rotation(math.radians(twist), 3, d) @ q.to_matrix() @ torso_rot


def guard_rot(torso_rot, part):
    """The stance's own limb, carried by this torso (the guard held as the chest moves)."""
    return torso_rot @ ST["Torso"].to_3x3().inverted() @ ST[part].to_3x3()


def slerp_rot(a, b, k):
    return a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix()


def pose(spec):
    """A key pose -> the joints' Transforms. spec: pitch, yaw, hip (x, y, z), head (pitch, yaw) in the world, and per
    limb ("aim", d[, slide]) / ("guard",) / ("mix", spec_a, spec_b, k)."""
    rt = chest(spec["pitch"], spec["yaw"], spec.get("roll", 0.0))
    hip = Vector(spec["hip"])
    torso = rt.to_4x4()
    torso.translation = hip - rt @ Vector((0, -1, 0))
    rots, slides = {}, {}

    def limb(p, s):
        if s[0] == "aim":
            return aim_rot(rt, s[1], s[3] if len(s) > 3 else 0.0), Vector(s[2] if len(s) > 2 else (0, 0, 0))
        extra = Vector(s[1]) if s[0] in ("guard", "stance") and len(s) > 1 else Vector((0, 0, 0))
        if s[0] == "guard":
            return guard_rot(rt, p), rt @ ST_SLIDE[p] + extra
        if s[0] == "stance":  # the stance's own limb in the world (the legs standing where they stood)
            return ST[p].to_3x3(), rt @ ST_SLIDE[p] + extra
        ra, sa = limb(p, s[1])
        rb, sb = limb(p, s[2])
        return slerp_rot(ra, rb, s[3]), sa.lerp(sb, s[3])

    hr = chest(spec["head"][0], spec["head"][1])
    rots["Head"], slides["Head"] = hr, Vector((0, 0, 0))
    for p in LIMB[1:]:
        rots[p], slides[p] = limb(p, spec[p])
    out = {"Torso": JF["Torso"][0].inverted() @ torso @ JF["Torso"][1]}
    for p in LIMB:
        c0, c1 = JF[p]
        pivot = (torso @ c0).translation + slides[p]
        part = rots[p].to_4x4()
        part.translation = pivot - rots[p] @ c1.translation
        out[p] = (torso @ c0).inverted() @ part @ c1
    return out


# ---------------------------------------------------------------- the key poses (start values; judged in renders)
R, L = "Right Arm", "Left Arm"
RL, LL = "Right Leg", "Left Leg"  # the Inferno stands orthodox: the left leg leads, the right is the rear (pushes off)
def arms(dr, dl):
    return {R: ("aim", dr), L: ("aim", dl)}


BACK5 = arms((0.16, -0.66, 0.73), (-0.16, -0.66, 0.73))
KEYS = {
    # set-off: the chest dips, the knees sink, both hands sweep down past the hips (outside the body), then back
    2: dict(pitch=ST_PITCH + 9, yaw=ST_YAW * 0.8, hip=ST_HIP + Vector((0, -0.12, 0.04)), head=(4, ST_YAW * 0.5),
            **{R: ("aim", (0.3, -0.5, -0.81)), L: ("aim", (-0.15, -0.55, -0.82)),
               RL: ("stance", (0, 0.12, 0)), LL: ("stance", (0, 0.12, 0))}),
    5: dict(pitch=30, yaw=ST_YAW * 0.4, hip=(0, -1.12, 0.1), head=(10, 0), **BACK5,
            **{RL: ("aim", (0.12, -0.66, 0.74)), LL: ("aim", (-0.10, -0.88, 0.46), (0, 0.1, -0.15))}),
    # travel: the lean grows with the speed; the hands stay out behind, a little apart, rising level in the world
    11: dict(pitch=38, yaw=ST_YAW * 0.15, hip=(0, -1.2, 0.12), head=(14, 0),
             **arms((0.16, -0.52, 0.84), (-0.16, -0.52, 0.84)),
             **{RL: ("aim", (0.12, -0.55, 0.83)), LL: ("aim", (-0.10, -0.76, 0.64), (0, 0.22, -0.3))}),
    17: dict(pitch=46, yaw=0, hip=(0, -1.3, 0.12), head=(17, 0),
             **arms((0.17, -0.38, 0.91), (-0.17, -0.38, 0.91)),
             **{RL: ("aim", (0.10, -0.45, 0.89)), LL: ("aim", (-0.08, -0.72, 0.69), (0, 0.2, -0.55))}),
    24: dict(pitch=55, yaw=0, hip=(0, -1.32, 0.12), head=(20, 0),
             **arms((0.19, -0.26, 0.95), (-0.19, -0.26, 0.95)),
             **{RL: ("aim", (0.08, -0.38, 0.92)), LL: ("aim", (-0.08, -0.70, 0.71), (0, 0.15, -0.6))}),
    30: dict(pitch=60, yaw=0, hip=(0, -1.33, 0.12), head=(21, 0),
             **arms((0.21, -0.18, 0.96), (-0.21, -0.18, 0.96)),
             **{RL: ("aim", (0.08, -0.34, 0.94)), LL: ("aim", (-0.08, -0.70, 0.71), (0, 0.15, -0.6))}),
    33: dict(pitch=60, yaw=0, hip=(0, -1.33, 0.1), head=(21, 0),
             **arms((0.22, -0.20, 0.95), (-0.22, -0.20, 0.95)),
             **{RL: ("aim", (0.08, -0.36, 0.93)), LL: ("aim", (-0.08, -0.76, 0.64), (0, 0.12, -0.5))}),
    # arrival: the hands come forward through the sides, the lead first; the carried front leg reaches down for a stride
    36: dict(pitch=50, yaw=0, hip=(0, -1.02, 0.05), head=(16, 0),
             **{L: ("aim", (-0.75, -0.62, 0.20)), R: ("aim", (0.60, -0.65, 0.45)),
                RL: ("aim", (0.08, -0.55, 0.83)), LL: ("aim", (-0.06, -0.93, 0.36), (0, 0.05, -0.35))}),
    39: dict(pitch=42, yaw=ST_YAW * 0.2, hip=(0, -1.05, 0.0), head=(12, ST_YAW * 0.2),
             **{L: ("mix", ("aim", (-0.75, -0.62, 0.20)), ("guard",), 0.7), R: ("mix", ("aim", (0.60, -0.65, 0.45)), ("guard",), 0.45),
                RL: ("aim", (0.08, -0.80, 0.60), (0, 0.15, -0.5)), LL: ("aim", (-0.06, -0.90, 0.43))}),
    42: dict(pitch=34, yaw=ST_YAW * 0.35, hip=(0, -1.04, 0.0), head=(9, ST_YAW * 0.35),
             **{L: ("guard",), R: ("mix", ("aim", (0.75, -0.62, 0.20)), ("guard",), 0.7),
                RL: ("aim", (0.08, -0.92, 0.38), (0, 0.1, -0.6)), LL: ("aim", (-0.06, -0.80, 0.60))}),
    45: dict(pitch=25, yaw=ST_YAW * 0.5, hip=(0, -1.03, 0.0), head=(6, ST_YAW * 0.5),
             **{L: ("guard",), R: ("guard",),
                RL: ("aim", (0.06, -0.94, 0.33), (0, 0.04, -0.35)), LL: ("aim", (-0.06, -0.86, 0.50), (0, 0.06, 0))}),
    50: dict(pitch=ST_PITCH + 5, yaw=ST_YAW * 0.8, hip=ST_HIP + Vector((0, -0.03, 0)), head=(2, ST_YAW * 0.8),
             **{L: ("guard",), R: ("guard",),
                RL: ("mix", ("aim", (0.06, -0.94, 0.33), (0, 0.04, -0.35)), ("stance",), 0.7),
                LL: ("mix", ("aim", (-0.06, -0.86, 0.50)), ("stance",), 0.7)}),
}
THROUGH = {2, 5, 11, 17, 24, 36, 39, 42}  # the motion runs through these (Auto); the rest settle (Auto Clamped)

# ---------------------------------------------------------------- the rig and the body keys
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, "InfT")
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = False, "Action2", 0, END
action["ht_strike_frame"], action["ht_free_frame"] = float(STRIKE), float(FREE)
memory = {}
for f in (0, *sorted(KEYS), END):
    transforms = {p: tmat(v) for p, v in STANCE.items()} if f in (0, END) else pose(KEYS[f])
    for p in PARTS:
        memory = key_values(rig, bag, f, p, r6_rig.read_values(transforms[p], None), memory=memory)
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO" if int(round(p.co[0])) in THROUGH else "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the life layer (additive NLA strip)
base_track = rig.animation_data.nla_tracks.new()
base_track.name = "Body"
strip = base_track.strips.new("Body", 0, action)
strip.action_slot = rig.animation_data.action_slot
rig.animation_data.action = None
life, lbag = new_clip(rig, "InfT_life")
rig.animation_data.action = None
# the hands shiver with the push: about 1 degree at the set-off, 3 at the top speed, a beat every 4 frames; the
# trailing foot drifts about 0.1 studs, a beat every 6
LIFE = []
for i, f in enumerate(range(10, 31, 4)):
    amp = math.radians(1 + 2 * (f - 10) / 20) * (1 if i % 2 == 0 else -1)
    LIFE.append((f, amp))
for bone in (R, L):
    for idx in (0, 2):
        fc = curve(lbag, bone, "rotation_euler", idx)
        fc.keyframe_points.insert(7, 0.0)
        for f, a in LIFE:
            fc.keyframe_points.insert(f, a * (1 if idx == 0 else 0.6) * (1 if bone == R else -1))
        fc.keyframe_points.insert(33, 0.0)
fc = curve(lbag, RL, "location", 1)
fc.keyframe_points.insert(8, 0.0)
for i, f in enumerate(range(12, 34, 6)):
    fc.keyframe_points.insert(f, 0.05 if i % 2 == 0 else -0.05)
fc.keyframe_points.insert(36, 0.0)
for fc in lbag.fcurves:
    for p in fc.keyframe_points:
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.update()
ltrack = rig.animation_data.nla_tracks.new()
ltrack.name = "Life"
lstrip = ltrack.strips.new("Life", 0, life)
lstrip.action_slot = life.slots[0]
lstrip.blend_type = "ADD"
for st in (strip, lstrip):
    st.action_frame_start, st.action_frame_end = 0, END
    st.frame_start, st.frame_end = 0, END


# ---------------------------------------------------------------- mute test: the life layer must move the hands
def hand_at(f):
    scene.frame_set(f)
    return r6_rig.part_matrices(rig)[R] @ Vector((0, -1, 0))


on = {f: hand_at(f) for f in (14, 30)}
ltrack.mute = True
off = {f: hand_at(f) for f in (14, 30)}
ltrack.mute = False
print("MUTE TEST (right hand moved by the life layer):", {f: round((on[f] - off[f]).length, 3) for f in on})

# ---------------------------------------------------------------- bake the evaluated rig
frames, lows = [], []
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
    pm = r6_rig.part_matrices(rig)
    lows.append(min((pm[lg] @ Vector((x, -1, z))).y for lg in (RL, LL) for x in (-0.5, 0.5) for z in (-0.5, 0.5)))
clip = {"id": "new", "name": TAG, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}}
                 for f, v in enumerate(frames)]}
os.makedirs(os.path.join(ROOT, "animations", "hand", "out"), exist_ok=True)
out = os.path.join(ROOT, "animations", "hand", "out", "jet_dash.json")
json.dump([clip], open(out, "w"))
print("LOWEST FOOT CORNER per frame (floor is -3):", " ".join("%d:%.2f" % (f, y) for f, y in enumerate(lows)))
print("STANCE pitch %.1f yaw %.1f hip %s" % (ST_PITCH, ST_YAW, tuple(round(v, 2) for v in ST_HIP)))
for lg in (RL, LL):
    print(lg, "stance sole", tuple(round(v, 2) for v in ST[lg] @ Vector((0, -1, 0))))
scene.frame_set(24)
blend = os.path.join(ROOT, "animations", "hand", "jet_dash_" + TAG + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", TAG, "->", out, blend)
