"""The Inferno's Jet Dash (InfT), keyed in BLENDER (owner 2026-12-06, universal: everything is made in Blender).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/jet_dash_blender.py -- <tag>

The plan: design/kits/ringout_mobility_anims_v1.md section 2 and its reference study (side-view dash xMybWUghySg, Jinwoo's
flight Dbm6SBghSTk, Bakugo's explosive speed HOuCj7gQB-c). The owner's six answers, 2026-12-07: the body alone first.

The beats are on the run's own shape (Config Specials.Combust: startup 0.08 s, a build from 50 to 140 studs/s over 0.42 s,
the flight 0.05 s longer, then a run at about 80): a coil 0-3, the blast 3-9 (thrown past the flight pose), the flight
9-33 with two thrusts, the jets cut and the legs scissor into a sprint stride 33-38 (`free`: the run takes over), and,
when a run is cut short, a stop 38-54 back to the stance.

What is keyed, and how (nothing here computes motion frame by frame):
- EACH KEY IS A POSE, written below as the body's own terms in the root's space: how far the chest tips forward and
  turns, where the hips are, which way each limb points (and how far its top slides). Each is turned into the joints'
  Transforms once, on its own frame, and keyed. Between keys Blender's bezier F-curves move the body (Auto handles on
  the frames the motion runs through, Auto Clamped where it settles).
- The first and last keys are the Inferno's stance exactly (Config AnimClipsKitStyles InfStance frame 0).
- THE LIFE: an additive NLA layer: the hands judder with the thrust (a little at first, more at the top speed), the
  feet drift. Keys every few frames, alternating.
- No foot controls: the feet are carried, never planted, until the arrival, and there the game's run takes the legs
  back (the clip's `free` frame). A foot locked to the floor would slide 1 to 2 studs a frame in the clip's own space.
  The stop after `free` (a run cut short) puts each foot on its stance spot, so nothing slides into the stance.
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

    def leg(p, s):
        """("leg", (fx, fz), top_dz, top_dy): the top (the knee) slid from where it hangs, the foot at fx, fz, its
        height what the leg's length gives. ("plant", (fx, fz), top_dz): the same with the foot's lowest corner on the
        floor (y -3), the top's height what the length gives."""
        side = -0.5 if p == "Left Leg" else 0.5
        top = torso @ Vector((side, -1, 0)) + Vector((0, 0, s[2]))
        if s[0] == "leg":
            top.y += s[3]
        fx, fz = s[1]
        flat = min(1.98, Vector((fx - top.x, fz - top.z)).length)
        fy = top.y - math.sqrt(4 - flat * flat)
        rot = None
        for _ in range(4):
            d = (Vector((fx, fy, fz)) - top).normalized()
            rot = aim_rot(rt, d)
            if s[0] != "plant":
                break
            low = 0.5 * (abs(rot[1][0]) + abs(rot[1][2]))
            fy = -3 + low
            top.y = fy + math.sqrt(4 - flat * flat)
        part = rot.to_4x4()
        part.translation = top - rot @ Vector((0, 1, 0))
        pivot = part @ JF[p][1].translation
        return rot, pivot - (torso @ JF[p][0]).translation

    def limb(p, s):
        if s[0] in ("leg", "plant"):
            return leg(p, s)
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
RL, LL = "Right Leg", "Left Leg"  # the Inferno stands orthodox: the left leg leads, the right is the rear (pushes off)
R, L = "Right Arm", "Left Arm"

# J5, rebuilt after the owner's verdict on J3 (2026-12-07: "animation lacks oomph, reads like a leaning slide"). J3 and J4
# grew one lean over the whole build, so nothing drove the body: it tipped and glided, a longer version of the Sprint's own
# 36-40 degree lean. Built again around a BLAST: a 3-frame coil (the chest dips, the hips sink, both hands loaded forward),
# the hands shoved back through the hips on the set-off frame while the rear leg pushes off the floor and the front knee
# drives up, the chest thrown PAST its flight pose and settling back (vault, 08 Animation/Timing Spacing and Frame Charts,
# "Dash": the early push past the travel pose is what reads as momentum rather than a slide), the head lagging the throw.
# The flight is a held shape with two thrusts as the speed builds (the hands shove again, the chest surges), not a lean
# that grows. The jets cut at the flight's end and the legs scissor into a sprint stride that matches the Sprint clip, so
# the fade to the run at `free` hands over cleanly. A run cut short (QClip jumps to `free`) plays a stop from there: the
# lead foot lands on its stance spot, the chest rocks back past upright and settles.
def arms(dr, dl, slide=(0, 0, 0)):
    return {R: ("aim", dr, slide), L: ("aim", dl, slide)}


def wings(out, down, slide=0.35):
    """Both hands swept back and apart (the jets): out = how far to the side, down = how far below level."""
    return arms((out, -down, 0.86), (-out, -down, 0.86), (0, 0, slide))


TRAIL = ("leg", (0.5, 1.9), 0.0, 0.05)  # the rear leg, trailing off the push
TUCK = ("leg", (-0.5, 0.35), -0.8, 0.3)  # the front knee tucked under the chest
FLY_HIP = Vector((0, -1.0, 0.45))
KEYS = {
    # the coil: the chest dips and squares up, the hips sink, both hands loaded forward and low, the feet where they stood
    3: dict(pitch=ST_PITCH + 13, yaw=ST_YAW * 0.45, hip=ST_HIP + Vector((0.03, -0.17, 0.05)), head=(10, ST_YAW * 0.3),
            **arms((0.28, -0.78, -0.56), (-0.2, -0.8, -0.56)),
            **{RL: ("plant", (0.55, 0.85), 0.0), LL: ("plant", (-0.55, -0.85), 0.0)}),
    # the blast (the set-off frame): the hands whip back past the hips, the rear foot still pushing on the floor, the
    # front knee driving up, the chest already thrown
    5: dict(pitch=36, yaw=ST_YAW * 0.15, hip=Vector((0, -1.12, 0.3)), head=(6, 0),
            **arms((0.42, -0.95, 0.1), (-0.42, -0.95, 0.1)),
            **{RL: ("plant", (0.55, 1.35), 0.0), LL: ("leg", (-0.5, -0.45), -0.55, 0.2)}),
    7: dict(pitch=58, yaw=0, hip=Vector((0, -1.02, 0.42)), head=(2, 0),
            **wings(0.62, 0.42, 0.3),
            **{RL: ("leg", (0.5, 1.75), 0.0, 0.0), LL: ("leg", (-0.5, 0.15), -0.85, 0.3)}),
    # past the flight pose: the chest furthest over, the hands furthest back and up, the rear leg kicked high
    9: dict(pitch=67, yaw=0, hip=FLY_HIP + Vector((0, 0.06, -0.03)), head=(9, 0),
            **wings(0.58, 0.12, 0.45),
            **{RL: ("leg", (0.5, 2.0), 0.0, 0.12), LL: ("leg", (-0.5, 0.45), -0.95, 0.38)}),
    # settled into the flight: the hands recoil a little forward, the chest back to its flight tip. The flight is this one
    # shape held while the speed builds; its two thrusts are on the life layer (below), so the parts can overlap
    14: dict(pitch=55, yaw=0, hip=FLY_HIP, head=(7, 0), **wings(0.6, 0.34), **{RL: TRAIL, LL: TUCK}),
    22: dict(pitch=56, yaw=0, hip=FLY_HIP + Vector((0, 0.02, 0)), head=(7, 0), **wings(0.6, 0.31, 0.38),
             **{RL: ("leg", (0.5, 1.92), 0.0, 0.07), LL: TUCK}),
    31: dict(pitch=58, yaw=0, hip=FLY_HIP + Vector((0, 0.03, 0)), head=(8, 0), **wings(0.6, 0.28, 0.4),
             **{RL: ("leg", (0.5, 1.95), 0.0, 0.1), LL: ("leg", (-0.5, 0.4), -0.85, 0.34)}),
    # the jets cut: the hands swing down through the sides, the chest comes up, the legs scissor (the trailing leg
    # comes through, the tucked one reaches back)
    35: dict(pitch=50, yaw=0, hip=Vector((0, -0.98, 0.55)), head=(9, 0),
             **{R: ("aim", (0.4, -0.92, -0.02)), L: ("aim", (-0.3, -0.95, -0.2)),
                RL: ("leg", (0.45, 0.9), -0.45, 0.2), LL: ("leg", (-0.4, 1.3), -0.1, 0.05)}),
    # a sprint stride (the Sprint clip's own pose at its start): the fade to the run starts here
    38: dict(pitch=40, yaw=0, hip=Vector((0, -0.95, 0.62)), head=(12, 0),
             **{R: ("aim", (-0.53, -0.5, -0.67)), L: ("aim", (0.42, -0.18, -0.54)),
                RL: ("leg", (0.27, -0.45), -0.3, 0.15), LL: ("leg", (-0.3, 2.5), 0.0, 0.1)}),
    # a run cut short stops from here: the lead (left) foot swings through and lands on its stance spot, the chest
    # rocks back past upright, the hands come out for balance and on to the guard; the rear foot is picked up and put
    # back on its own spot. While a leg swings under the hips its top rides up, so the foot clears the floor
    41: dict(pitch=20, yaw=ST_YAW * 0.2, hip=Vector((0, -0.97, 0.42)), head=(6, 0),
             **{R: ("aim", (0.2, -0.45, -0.87)), L: ("aim", (0.1, -0.35, -0.93)),
                RL: ("leg", (0.45, 0.6), -0.1, 0.18), LL: ("leg", (-0.5, -0.7), -0.25, 0.12)}),
    44: dict(pitch=-3, yaw=ST_YAW * 0.4, hip=ST_HIP + Vector((0, -0.12, 0.1)), head=(-1, ST_YAW * 0.3),
             **{L: ("mix", ("aim", (-0.35, -0.4, -0.85)), ("guard",), 0.45), R: ("mix", ("aim", (0.4, -0.5, -0.77)), ("guard",), 0.35),
                RL: ("leg", (0.55, 0.85), 0.0, 0.3), LL: ("plant", (-0.55, -0.85), 0.0)}),
    48: dict(pitch=ST_PITCH + 5, yaw=ST_YAW * 0.8, hip=ST_HIP + Vector((0, -0.07, 0.03)), head=(6, ST_YAW * 0.7),
             **{L: ("guard",), R: ("guard",), RL: ("plant", (0.55, 0.85), 0.0), LL: ("plant", (-0.55, -0.85), 0.0)}),
    51: dict(pitch=ST_PITCH - 1.5, yaw=ST_YAW, hip=ST_HIP + Vector((0, 0.01, 0)), head=(3, ST_YAW),
             **{L: ("guard",), R: ("guard",),
                RL: ("mix", ("plant", (0.55, 0.85), 0.0), ("stance",), 0.8),
                LL: ("mix", ("plant", (-0.55, -0.85), 0.0), ("stance",), 0.8)}),
}
THROUGH = {5, 7, 14, 22, 31, 35, 38, 41}  # the motion runs through these (Auto); the rest are extremes (Auto Clamped)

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
# OVERLAP: the blast's furthest-thrown frame is not one frame for the whole body. The hands get there first, the legs and
# the head after (the head lags the throw most). Each part's key on that frame is slid along its own F-curves.
LATE = {9: {R: -1, L: -1, RL: 1, LL: 1, "Head": 2}, 7: {"Head": 1}}
for fc in bag.fcurves:
    bone = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
    for p in fc.keyframe_points:
        off = LATE.get(int(round(p.co[0])), {}).get(bone, 0)
        if off:
            p.co[0] += off
            p.handle_left[0] += off
            p.handle_right[0] += off
    fc.update()
for fc in bag.fcurves:
    for p in fc.keyframe_points:
        f = int(round(p.co[0]))
        p.handle_left_type = p.handle_right_type = "AUTO" if f in THROUGH or f in (8, 10, 11) else "AUTO_CLAMPED"
    fc.update()

# ---------------------------------------------------------------- the life layer (additive NLA strip)
base_track = rig.animation_data.nla_tracks.new()
base_track.name = "Body"
strip = base_track.strips.new("Body", 0, action)
strip.action_slot = rig.animation_data.action_slot
rig.animation_data.action = None
life, lbag = new_clip(rig, "InfT_life")
rig.animation_data.action = None
# the hands judder with the thrust: about 1 degree after the blast, 2.5 at the top speed, a beat every 3 frames; the
# trailing foot drifts about 0.1 studs, a beat every 6
LIFE = []
for i, f in enumerate(range(11, 32, 3)):
    amp = math.radians(1 + 1.5 * (f - 11) / 20) * (1 if i % 2 == 0 else -1)
    LIFE.append((f, amp))
for bone in (R, L):
    fc = curve(lbag, bone, "rotation_euler", 0)
    fc.keyframe_points.insert(9, 0.0)
    for f, a in LIFE:
        fc.keyframe_points.insert(f, a * (1 if bone == R else -1))
    fc.keyframe_points.insert(33, 0.0)


def pulse(bone, attr, idx, beats):
    """beats: (frame, value) keys of one thrust channel; values are degrees for rotations, studs for locations."""
    fc = curve(lbag, bone, attr, idx)
    for f, v in beats:
        fc.keyframe_points.insert(f, math.radians(v) if attr == "rotation_euler" else v)


# THE THRUSTS (two, the second bigger, as the speed builds to its top): the hands give forward a little, then shove
# back hard (2 frames) and drift back over 5; the chest surges forward a frame after the hands; the rear leg kicks back
# two frames after them. In the arm's own frame +rz swings the right arm forward and the left arm back (r6_rig).
for bone, sign in ((R, 1), (L, -1)):
    pulse(bone, "rotation_euler", 2, [(12, 0), (16, 5 * sign), (18, -14 * sign), (24, 3 * sign), (27, -18 * sign), (33, 0)])
pulse("Torso", "rotation_euler", 0, [(13, 0), (19, 3.5), (24, 0.5), (28, 4.5), (34, 0)])
pulse(RL, "rotation_euler", 2, [(14, 0), (20, -9), (25, -1), (29, -12), (35, 0)])
# the trailing foot drifts a little between the thrusts
fc = curve(lbag, LL, "location", 1)
fc.keyframe_points.insert(9, 0.0)
for i, f in enumerate(range(14, 33, 5)):
    fc.keyframe_points.insert(f, -0.04 if i % 2 == 0 else 0.04)
fc.keyframe_points.insert(35, 0.0)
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


on = {f: hand_at(f) for f in (18, 27)}
ltrack.mute = True
off = {f: hand_at(f) for f in (18, 27)}
ltrack.mute = False
print("MUTE TEST (right hand moved by the life layer, and how far back):", {f: (round((on[f] - off[f]).length, 3), round(on[f].z - off[f].z, 3)) for f in on})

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
