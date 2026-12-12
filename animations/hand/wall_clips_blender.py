"""The wall clips, keyed in BLENDER on the project's R6 rig the way HardLand was (hard_land_blender.py):

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/wall_clips_blender.py -- WallStuck
  blender.exe ... -- WallPushOffR        (or WallPushOffL: the same clip mirrored)

WallStuck (design/push-dash-restart/wall-stick-plan-draft.md section 5): the body slammed back into the wall and held
there, lifted about a stud, then peeled off. WallPushOffR/L (wall-push-off-plan-draft.md section 5): the push dash
kicks off a wall, one leg driving back at it, the body springing away along the new way.

The poses come from R6 references (the owner, 2026-12-11: "our human to r6 rig translation is not great", and "dont
follow my rules they are highly specific. always follow the ref"), mined from study/toolbox_anims/anims.json.gz and
study/masterclass/out/clips.json:
  WallStuck: the pro hit reactions `enemy hit 1` 98688914003204, `Hit2` 83104362980123, `hurt_1` 9922603631 and
    `HeavyHitAnim` (Combat_System_Test_Place). All tip the torso BACK 15-25 degrees with the head whipping back with
    it (a frame ahead at most); the arms are FLUNG FORWARD and up (40-97 degrees, out 0.2-0.6), peaking 2-4 frames at
    30 fps after the torso; the legs go with the torso, so the feet swing forward 15-25. Here the wall stops the
    tip at 8 and the head's whip (R6's head is deeper than the torso: it would go into the wall), so the legs
    swing forward less and the head drops chin-down against it, dazed (the plan's settle beat).
  WallPushOff: `iamfishyhehe|12014` (redcube, a push from a crouch, frames 0-4), `Dash` 98797418926363 and `Front dash
    1` 109085600225982. The torso pitches 40-54 and LEADS (there by frame 3-5 at 30 fps); the pushing leg goes 50-76
    back and keeps extending 2-6 frames after the torso has stopped; the other leg stays under the body (21 back to
    23 forward: the foot ahead of the knee in iamfishyhehe, kept, it is in the air); both arms sweep back and out;
    the head looks ahead (25-30 up against the torso).

How it is keyed: a handful of key poses on F-curves, Auto Clamped handles, flat at holds, the body's first key leaving
at speed. Every part is keyed on its own frames: the torso first, the head with it, the limbs a few frames behind.
Arms and legs are aimed by the way they point in ROOT space (they hang or swing in the air here, so no leg rig: the
legs are pinned at the hip). Writes animations/hand/out/<name>.json (every evaluated frame, r6 clip format) and
animations/hand/<name>.blend, and prints the readout (floor, slide, limbs through each other) every frame.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, "animations", "hand")]
import r6_rig  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

NAME = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "WallStuck"
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
JF = r6_rig.joint_frames()

# ---------------------------------------------------------------- the key poses
# TORSO: frame -> (drop, pitch forward, back, turn, roll); drop < 0 = lifted; back > 0 = toward the wall behind.
# ARMS and LEGS: frame -> the way the limb points from its joint to its far end, in ROOT space (x right, y up, z back).
# HEAD: frame -> (look up, turn, tilt), degrees against the torso.
STANCE_TORSO = (0.0, 7, 0.0, 0, 0)  # HardLand's accepted end pose: near the first frame of Stance
STANCE_R, STANCE_L = (0.12, -1.0, -0.10), (-0.14, -1.0, -0.06)

if NAME == "WallStuck":
    SNAP, HOLD, HOLD_END, END = 4, 12, 24, 40
    PRIORITY = "Action4"
    TORSO = {
        0: (-0.50, -3, 0.10, 0, 0),         # contact: the slam has mostly arrived, and it leaves at speed
        SNAP: (-0.86, -6, 0.17, 0, -2),     # the fast part: shoved into the wall and up it
        HOLD: (-1.00, -8, 0.21, 0, -3),     # a long slow-down into the hold (no overshoot, no bounce)
        HOLD_END: (-1.00, -8, 0.21, 0, -3),
        32: (-0.80, 1, 0.08, 0, -1),        # the peel: the shoulders come off the wall first ...
        END: STANCE_TORSO,                  # ... and the body drops to its feet
    }
    HEAD = {0: (2, 0, 0), 2: (2, 0, 0), 9: (-10, 0, 8), HOLD_END: (-10, 0, 8), 34: (0, 0, 2), END: (-2, 0, 0)}
    ARMS = {
        "Right Arm": {                      # flung forward, out and up to about shoulder height
            0: (0.35, -0.86, -0.36),        # still where the knock left it
            2: (0.35, -0.86, -0.36),
            7: (0.52, -0.50, -0.68),
            14: (0.60, -0.20, -0.78),
            HOLD_END: (0.60, -0.20, -0.78),
            34: (0.40, -0.70, -0.45),
            END: STANCE_R,
        },
        "Left Arm": {                       # flung forward, across in front of the chest a little
            0: (-0.35, -0.86, -0.36),
            3: (-0.35, -0.86, -0.36),
            8: (-0.12, -0.42, -0.90),
            14: (0.06, -0.30, -0.95),
            HOLD_END: (0.06, -0.30, -0.95),
            35: (-0.25, -0.82, -0.50),
            END: STANCE_L,
        },
    }
    LEGS = {
        "Right Leg": {0: (0.03, -1, 0.04), 1: (0.03, -1, 0.04), 13: (0.05, -1, -0.12), HOLD_END: (0.05, -1, -0.12),
                      38: (0.0, -1, 0.0), END: (0.0, -1, 0.0)},
        "Left Leg": {0: (-0.03, -1, 0.06), 2: (-0.03, -1, 0.06), 13: (-0.06, -1, -0.20),
                     HOLD_END: (-0.06, -1, -0.20), 37: (0.0, -1, 0.0), END: (0.0, -1, 0.0)},
    }
    FLAT = {HOLD, HOLD_END}
else:  # WallPushOffR / WallPushOffL: keyed as R (the right leg pushes); L is the same mirrored
    SIDE = 1 if NAME.endswith("R") else -1
    END = 18
    PRIORITY = "Action"
    TORSO = {
        0: (-0.12, 28, 0.0, 0, 6),          # the push: already pitching into the new way, and leaving at speed
        5: (-0.18, 42, -0.05, -5, 9),       # the lean is there, sprung up off the floor: the body leads
        9: (-0.17, 42, -0.05, -5, 8),
        END: (-0.08, 27, 0.0, 0, 2),        # into the push dash's carry, the feet still clear of the floor
    }
    HEAD = {0: (8, 0, 0), 6: (26, 3, 0), END: (18, 0, 0)}
    ARMS = {
        "Right Arm": {0: (0.30, -0.88, -0.30), 2: (0.30, -0.88, -0.30), 9: (0.62, -0.50, 0.60),
                      END: (0.22, -0.78, -0.58)},       # out and swept back, then forward with the pushing leg back
        "Left Arm": {0: (-0.30, -0.88, -0.30), 3: (-0.30, -0.88, -0.30), 10: (-0.60, -0.52, 0.60),
                     END: (-0.26, -0.82, 0.50)},
    }
    LEGS = {
        "Right Leg": {0: (0.06, -0.77, 0.64), 4: (0.08, -0.57, 0.82), 8: (0.08, -0.37, 0.93),  # trails the torso
                      END: (0.03, -0.94, 0.34)},
        "Left Leg": {0: (-0.04, -1, 0.10), 2: (-0.04, -1, 0.10), 8: (-0.05, -0.94, -0.36), END: (-0.03, -0.99, -0.12)},
    }
    FLAT = set()
    if SIDE < 0:  # mirror: x flips, turn and roll flip, right and left swap
        TORSO = {f: (d, p, b, -t, -r) for f, (d, p, b, t, r) in TORSO.items()}
        HEAD = {f: (u, -t, -z) for f, (u, t, z) in HEAD.items()}

        def flip(keys):
            return {f: (-x, y, z) for f, (x, y, z) in keys.items()}

        ARMS = {"Right Arm": flip(ARMS["Left Arm"]), "Left Arm": flip(ARMS["Right Arm"])}
        LEGS = {"Right Leg": flip(LEGS["Left Leg"]), "Left Leg": flip(LEGS["Right Leg"])}
FAST_START = {"Torso"}  # its first key leaves at speed: the slam or the push is already under way


# ---------------------------------------------------------------- pose maths (Roblox axes)
def rot_x(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")


def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


def rot_z(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def torso_part(drop, pitch, back, turn, roll):
    return Matrix.Translation((0, -drop, back)) @ rot_y(turn) @ rot_z(roll) @ rot_x(-pitch)


def transform(name, part_in_parent):
    """The Motor6D Transform that puts a part there: Part = Parent * C0 * T * C1^-1."""
    c0, c1 = JF[name]
    return c0.inverted() @ part_in_parent @ c1


def pinned(name, rot):
    """A limb turned by `rot` (in the torso's space) about its own joint, the joint staying put."""
    c0, c1 = JF[name]
    p = c0.translation - (rot.to_3x3() @ c1.translation)
    return Matrix.Translation(p) @ rot


def aim(direction):
    """The limb's turn that points its length (part -Y) along `direction`, its front kept forward."""
    y = -Vector(direction).normalized()
    x = y.cross(Vector((0, 0, 1))).normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_4x4()


def torso_at(f):
    """The torso's pose at frame f, read off its keys the way the curve passes them (only to aim the limbs against)."""
    keys = sorted(TORSO)
    if f in TORSO:
        return torso_part(*TORSO[f])
    a = max(k for k in keys if k <= f)
    b = min(k for k in keys if k >= f)
    s = (f - a) / (b - a)
    s = s * s * (3 - 2 * s)
    return torso_part(*[u + (v - u) * s for u, v in zip(TORSO[a], TORSO[b])])


# ---------------------------------------------------------------- the scene and the keys
scene = bpy.context.scene
scene.render.fps = 60
scene.frame_start, scene.frame_end = 0, END
rig, body = r6_rig.build_rig()
action, bag = new_clip(rig, NAME)
action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"] = False, PRIORITY, 0, END
memory = {}

for f, values in TORSO.items():
    memory = key_values(rig, bag, f, "Torso", r6_rig.read_values(transform("Torso", torso_part(*values))), memory=memory)
for limb, keys in list(ARMS.items()) + list(LEGS.items()):
    before, prev = None, None
    for f, direction in sorted(keys.items()):
        # a limb waiting for the body (the same way as its key before) rides with the torso: it keeps its turn
        # against the torso, so it is carried, then follows a frame or two behind
        local = before if direction == keys.get(prev) else torso_at(f).to_3x3().inverted() @ Vector(direction)
        before, prev = local, f
        memory = key_values(rig, bag, f, limb, r6_rig.read_values(transform(limb, pinned(limb, aim(local)))),
                            memory=memory)
for f, (up, turn, tilt) in HEAD.items():
    rot = rot_y(turn) @ rot_z(tilt) @ rot_x(up)
    memory = key_values(rig, bag, f, "Head", r6_rig.read_values(transform("Head", pinned("Head", rot))), memory=memory)

for fc in bag.fcurves:
    for p in fc.keyframe_points:
        p.interpolation = "BEZIER"
        p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    if fc.data_path.split('"')[1] in FAST_START:
        fc.keyframe_points[0].handle_right_type = "VECTOR"
    fc.update()


# ---------------------------------------------------------------- bake the evaluated rig, with the readouts
def overlap(a, b):
    """Separating-axis test between two boxes (matrix, half sizes). Returns the smallest push depth, or 0."""
    (ma, ha), (mb, hb) = a, b
    ra, rb = ma.to_3x3(), mb.to_3x3()
    axes = [ra.col[i] for i in range(3)] + [rb.col[i] for i in range(3)]
    axes += [ra.col[i].cross(rb.col[j]) for i in range(3) for j in range(3)]
    d = mb.translation - ma.translation
    least = 1e9
    for ax in axes:
        if ax.length < 1e-6:
            continue
        ax = ax.normalized()
        pa = sum(abs(ra.col[i].dot(ax)) * ha[i] for i in range(3))
        pb = sum(abs(rb.col[i].dot(ax)) * hb[i] for i in range(3))
        gap = pa + pb - abs(d.dot(ax))
        if gap <= 0:
            return 0.0
        least = min(least, gap)
    return least


SIZES = dict(r6_rig.SIZES, Head=(1.25, 1.25, 1.25))  # the R6 head mesh, not its 2x1x1 part box
CORNERS = [(x, y, z) for x in (-0.5, 0.5) for y in (-1, 1) for z in (-0.5, 0.5)]
PAIRS = [("Right Arm", o) for o in ("Left Arm", "Right Leg", "Left Leg", "Head")]
PAIRS += [("Left Arm", o) for o in ("Right Leg", "Left Leg", "Head")] + [("Right Leg", "Left Leg")]
frames, notes, last_soles = [], [], {}
for f in range(END + 1):
    scene.frame_set(f)
    row = []
    for name in PARTS:
        m = r6_rig.local_transform(rig, name)
        row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
    frames.append([round(v, 5) for v in row])
    pm = r6_rig.part_matrices(rig)
    box = {p: (pm[p], Vector(SIZES[p]) / 2) for p in PARTS}
    # an arm raised past the shoulder always meets the head box a little on R6 (its top swings in about a pivot half a
    # stud down): the pro clips with an arm raised 90+ reach a median 0.19, so an arm/head touch counts from 0.2
    hits = [f"{a}/{b} {d:.2f}" for a, b in PAIRS if (d := overlap(box[a], box[b])) > (0.2 if b == "Head" else 0.02)]
    # an arm through the torso: R6's shoulder pivot always tucks the arm's top into it, so only the hand half counts
    inv = pm["Torso"].inverted()
    for a in ("Right Arm", "Left Arm"):
        for c in ((0, -1, 0), (0, -0.6, 0), (0.5, -1, 0), (-0.5, -1, 0), (0, -1, 0.5), (0, -1, -0.5)):
            q = inv @ (pm[a] @ Vector(c))
            if abs(q.x) < 1 and abs(q.y) < 1 and abs(q.z) < 0.5:
                hits.append(f"{a} hand in Torso")
                break
    low = min((pm[p] @ Vector(c)).y for p in ("Right Leg", "Left Leg", "Right Arm", "Left Arm") for c in CORNERS)
    feet = []
    for lg in ("Right Leg", "Left Leg"):
        sole = pm[lg] @ Vector((0, -1, 0))
        on = min((pm[lg] @ Vector(c)).y for c in CORNERS) + 3 < 0.03
        slide = (sole - last_soles[lg]).length if (on and lg in last_soles) else 0.0
        last_soles[lg] = sole.copy() if on else None
        if last_soles[lg] is None:
            del last_soles[lg]
        ahead = (pm[lg] @ Vector((0, 1, 0))).z - sole.z  # < 0: the top (knee) in front of the foot
        feet.append(f"{lg[0]} sole y {sole.y + 3:+.2f} z {sole.z:+.2f} knee-ahead {-ahead:+.2f}"
                    f"{' ON slide %.3f' % slide if on else ''}")
    t = pm["Torso"]
    if NAME == "WallStuck":  # the wall's face is 1.1 behind the root (Knock.WallStickGap): nothing goes in
        deep, part = max(((pm[p] @ Vector((x * h[0], y * h[1], z * h[2]))).z - 1.1, p) for p in PARTS
                         for h in [Vector(SIZES[p]) / 2] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))
        if deep > 0.01:  # touching the face is the slam; only going in counts
            hits.append(f"{part} in the wall {deep:.2f}")
    notes.append(f"{f:3d} torso y {t.translation.y:+.2f} z {t.translation.z:+.2f} low {low + 3:+.3f} | "
                 + " | ".join(feet) + ("  HITS " + ", ".join(hits) if hits else ""))

clip = {"id": NAME, "name": NAME, "loop": False,
        "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"}
                                         for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
os.makedirs(os.path.join(ROOT, "animations", "hand", "out"), exist_ok=True)
snake = "".join("_" + c.lower() if c.isupper() else c for c in NAME).lstrip("_")
out = os.path.join(ROOT, "animations", "hand", "out", snake + ".json")
json.dump([clip], open(out, "w"))
print("\n".join(notes))
blend = os.path.join(ROOT, "animations", "hand", snake + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("KEYED IN BLENDER:", NAME, "->", out, blend)
