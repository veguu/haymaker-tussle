"""Proofs of the control rig (q_rig.py), run before any key (design/kits/plans_v2/method_blender_r6.md, section 3.10).

  blender -b --factory-startup --python-exit-code 1 --python animations/hand/q_rig_proofs.py

Exits 1 on any failure. Builds two rigs in one empty scene (a cutscene has two bodies; their drivers must not cross),
then asserts what the method's probes 1 to 6 measured on Blender 5.2.3, again on whatever Blender runs it, and prints
the sign table: which way each control's positive turn or move sends the chest, the hand and the sole, in plain words.
Writes nothing but its printout."""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("  " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 0, 40
A, _ = q_rig.build("Fighter")
B, _ = q_rig.build("Target")
B.location.y -= 26  # the second body 26 studs away, as in a cutscene
bpy.context.view_layer.update()
check("two rigs keep their own names", A.name == "Fighter" and B.name == "Target", "%s %s" % (A.name, B.name))
drv_ok = all(d.driver.variables[0].targets[0].id == r for r in (A, B) for d in r.animation_data.drivers)
check("every plant driver reads its own rig", drv_ok)
P = A.pose.bones
up = lambda v: v  # noqa: E731


def ev(f):
    sc.frame_set(f)
    bpy.context.view_layer.update()


def sole(rig, s):
    return q_rig.point(rig, "TRK-Sole." + s)


def top(rig, s):
    side = "Left" if s == "L" else "Right"
    return q_rig.part_world(rig, side + " Leg") @ Vector((0, 1, 0))


# ---------------------------------------------------------------- rest: the rig shows r6_rig's rest pose exactly
ev(0)
q_rig.action_of(A)
worst = 0.0
for name in r6_rig.BONES:
    t = r6_rig.local_transform(A, name)
    worst = max(worst, max(abs(t[i][j] - (1.0 if i == j else 0.0)) for i in range(4) for j in range(4)))
check("at rest every joint's Transform is the identity", worst < 1e-4, "worst %.6f" % worst)
check("at rest both soles on the floor", all(abs(sole(A, s).z) < 1e-4 for s in "LR"),
      " ".join("%.4f" % sole(A, s).z for s in "LR"))

# ---------------------------------------------------------------- the run: Travel 0.3 studs a frame toward the front
for f, d in ((0, 0.0), (40, -12.0)):
    P["Travel"].location = (0, 0, d)  # Travel's local z is Roblox back: negative is forward
    P["Travel"].keyframe_insert("location", frame=f)
for fc in q_rig.channelbag(A).fcurves:
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
for s in "LR":
    P["Foot." + s]["plant"] = 1.0
    P["Foot." + s].keyframe_insert('["plant"]', frame=0)
    q_rig.key_bone(A, "PIN-Foot." + s, 0)
q_rig.constant_switches(A)
pin0 = {s: sole(A, s).copy() for s in "LR"}
ev(0)
pin0 = {s: sole(A, s).copy() for s in "LR"}
moves, lengths, torso_rel = [], [], 0.0
for f in (1, 2, 4):  # 0.3, 0.6, 1.2 studs of travel
    ev(f)
    moves.append(max((sole(A, s) - pin0[s]).length for s in "LR"))
    lengths += [(top(A, s) - sole(A, s)).length for s in "LR"]
    t = r6_rig.local_transform(A, "Torso")
    torso_rel = max(torso_rel, (t.translation - Vector((0, 0, 0))).length if False else 0.0)
check("planted soles stay on their pins at 0.3, 0.6, 1.2 studs of travel", max(moves) < 1e-4,
      "worst %.5f" % max(moves))
check("legs are 2.0 studs long on every frame", max(abs(x - 2.0) for x in lengths) < 1e-4,
      "range %.5f..%.5f" % (min(lengths), max(lengths)))
ev(4)
sock = max(q_rig.leg_report(A, s)["socket"] for s in "LR")
print("     socket error with 1.2 studs of travel and the hips not lowered: %.3f (probe 1 on 5.2: 0.332)" % sock)
check("the socket error appears when the body outruns a planted leg", 0.25 < sock < 0.45, "%.3f" % sock)

# The Torso's Transform stays relative to the HumanoidRootPart (Travel) while it moves: the bake is root-relative.
ev(20)
t = r6_rig.local_transform(A, "Torso")
off = max(abs(t[i][j] - (1.0 if i == j else 0.0)) for i in range(4) for j in range(4))
check("the Torso's Transform stays root-relative while Travel moves 6 studs", off < 1e-4, "worst %.6f" % off)

# ---------------------------------------------------------------- carried legs: the top sits on its Knee
for s in "LR":
    P["Foot." + s]["plant"] = 0.0
    P["Foot." + s].keyframe_insert('["plant"]', frame=0)
q_rig.constant_switches(A)
ev(10)
sockets = [q_rig.leg_report(A, s)["socket"] for s in "LR"]
check("plant 0: each leg's top sits on its Knee", max(sockets) < 1e-4, str(sockets))

# ---------------------------------------------------------------- the Knee's box: forward and up only
P["Knee.L"].location = (0.6, 1.5, 0.7)  # sideways, too far up, behind: all must be refused
ev(10)
rest_top = q_rig.part_rest()[0]["Torso"] @ Vector((-0.5, -1, 0))
loc = (A.matrix_world.inverted() @ q_rig.point(A, "Knee.L"))
local = r6_rig.local_transform(A, "Knee.L").translation
check("the Knee cannot go sideways, behind, or above its limit", abs(local.x) < 1e-4 and local.z <= 1e-4 and local.y <= 0.8 + 1e-4,
      "evaluated local %s" % (tuple(round(v, 3) for v in local),))
P["Knee.L"].location = (0, 0, 0)
del rest_top, loc

# ---------------------------------------------------------------- Body tips at the hip line
P["Body"].rotation_euler = Euler((math.radians(-40), 0, 0), "ZYX")
ev(0)
hip = A.matrix_world.inverted() @ q_rig.point(A, "Body")
chest = q_rig.part_world(A, "Torso") @ Vector((0, 1, 0))
P["Body"].rotation_euler = Euler((0, 0, 0), "ZYX")
ev(0)
chest0 = q_rig.part_world(A, "Torso") @ Vector((0, 1, 0))
hip0 = A.matrix_world.inverted() @ q_rig.point(A, "Body")
check("tipping Body 40 degrees leaves the hip line where it was", (hip - hip0).length < 1e-4, "%.5f" % (hip - hip0).length)
print("     Body x -40: the chest's top moves %s studs (Blender world: y negative is the body's front)"
      % (tuple(round(v, 3) for v in (chest - chest0)),))
check("Body x negative tips the chest forward", (chest - chest0).y < -0.5)

# ---------------------------------------------------------------- the switches, as edits (probe 6)
# a fresh run: Travel 0.3 a frame, the left foot planted 0..4, lifted, carried, landed on 20
for fc in list(q_rig.channelbag(A).fcurves):
    q_rig.channelbag(A).fcurves.remove(fc)
for f, d in ((0, 0.0), (40, -12.0)):
    P["Travel"].location = (0, 0, d)
    P["Travel"].keyframe_insert("location", frame=f)
for fc in q_rig.channelbag(A).fcurves:
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
P["Foot.L"].location = (0, 0, 0)
q_rig.key_bone(A, "Foot.L", 0)
P["Foot.L"]["plant"] = 1.0
P["Foot.L"].keyframe_insert('["plant"]', frame=0)
q_rig.key_bone(A, "PIN-Foot.L", 0)
q_rig.constant_switches(A)
# pose the body down over the planted leg so the socket error on the last planted frame is small (the rule)
ev(4)
q_rig.lift(A, "L", 4)
P["Foot.L"].location = (0, 0.5, 0.6)
q_rig.key_bone(A, "Foot.L", 10)


def steps(frames, fn):
    out, prev = [], None
    for f in frames:
        ev(f)
        p = fn().copy()
        out.append(round((p - prev).length, 4) if prev is not None else None)
        prev = p
    return out


st = steps(range(1, 9), lambda: sole(A, "L"))
print("     lift-off at 4/5, sole steps 1..8:", st)
check("lift: the switch frame's step stays near the run's own", st[4] is not None and st[4] < 0.75, "step %.3f" % st[4])
P["Foot.L"].location = (0, 0.4, 0)
q_rig.key_bone(A, "Foot.L", 19)
q_rig.land(A, "L", 20)
ev(20)
gap = q_rig.leg_report(A, "L")["reach_gap"]
st = steps(range(17, 23), lambda: top(A, "L"))
print("     landing at 20, leg-top steps 17..22:", st)
check("land: the Foot control sits on the sole (reach gap 0)", gap < 1e-3, "%.4f" % gap)
check("land: no leg-top jump on the landing frame", max(x for x in st if x is not None) < 0.36, str(st))
ev(24)
moved = (sole(A, "L") - (ev(21) or sole(A, "L"))).length
check("land: planted after the landing", moved < 1e-4, "%.5f" % moved)

# ---------------------------------------------------------------- the leg's roll follows the Foot's heading
rolls = []
for f in list(q_rig.channelbag(A).fcurves):
    if f.data_path.startswith('pose.bones["Foot.L"]') or f.data_path.startswith('pose.bones["PIN-Foot.L"]'):
        q_rig.channelbag(A).fcurves.remove(f)
P["Foot.L"]["plant"] = 0.0
for yaw in (0, 20, 45):
    P["Foot.L"].location = (0, 0.3, -0.6)
    P["Foot.L"].rotation_euler = Euler((0, math.radians(yaw), 0), "ZYX")
    ev(0)
    legx = q_rig.part_world(A, "Left Leg").to_3x3() @ Vector((1, 0, 0))
    rolls.append(round(math.degrees(math.atan2(legx.y, legx.x)), 1))
print("     the leg's x axis heading at foot yaw 0, 20, 45:", rolls)
turned = [abs((r - rolls[0] + 180) % 360 - 180) for r in rolls]
check("the leg's roll follows the foot's heading", abs(turned[1] - 20) < 3 and abs(turned[2] - 45) < 4, "turned %s" % turned)
P["Foot.L"].location = (0, 0, 0)
P["Foot.L"].rotation_euler = Euler((0, 0, 0), "ZYX")

# ---------------------------------------------------------------- bake round trip onto a plain r6 rig
P["Body"].rotation_euler = Euler((math.radians(-25), math.radians(15), 0), "ZYX")
P["Body"].location = (0, -0.4, 0)
P["Right Arm"].rotation_euler = Euler((math.radians(30), 0, math.radians(70)), "ZYX")
P["Knee.R"].location = (0, 0.4, -0.5)
ev(30)
vals = {n: r6_rig.read_values(r6_rig.local_transform(A, n)) for n in r6_rig.BONES}
plain, _ = r6_rig.build_rig()
plain.matrix_world = A.matrix_world @ P["Travel"].matrix @ r6_rig.M.inverted()  # the bake is relative to the root (Travel)
r6_rig.set_pose(plain, vals)
bpy.context.view_layer.update()
diffs = []
for n in r6_rig.BONES:
    a = q_rig.part_world(A, n)
    b = plain.matrix_world @ plain.pose.bones[n].matrix @ r6_rig.joint_frames()[n][1].inverted()
    diffs.append(max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)))
check("a bake read back onto a plain r6 rig shows the same body", max(diffs) < 1e-3, "worst %.5f" % max(diffs))
bpy.data.objects.remove(plain)
P["Body"].rotation_euler = Euler((0, 0, 0), "ZYX")
P["Body"].location = (0, 0, 0)
P["Right Arm"].rotation_euler = Euler((0, 0, 0), "ZYX")
P["Knee.R"].location = (0, 0, 0)

# ---------------------------------------------------------------- the sign table (Blender world: x is the body's LEFT
# because Roblox x right maps to Blender -x; y negative is the body's front; z up)
for fc in list(q_rig.channelbag(A).fcurves):
    q_rig.channelbag(A).fcurves.remove(fc)
ev(0)
for s in "LR":
    P["Foot." + s]["plant"] = 1.0


def word(v):
    out = []
    for axis, neg, pos in ((0, "right", "left"), (1, "forward", "back"), (2, "down", "up")):
        if abs(v[axis]) > 0.05:
            out.append("%s %.2f" % (pos if v[axis] > 0 else neg, abs(v[axis])))
    return ", ".join(out) or "still"


print("SIGN TABLE (each turn +20 degrees about the bone's own axis; what moves, in the body's own words)")
probes = {"Body": ("TRK-Chest",), "Head": ("TRK-HeadTop",), "Right Arm": ("TRK-Hand.R",), "Left Arm": ("TRK-Hand.L",)}
for bname, tracks in probes.items():
    for i, axis in enumerate("xyz"):
        ev(0)
        before = q_rig.point(A, tracks[0]).copy()
        e = Euler((0, 0, 0), "ZYX")
        e[i] = math.radians(20)
        P[bname].rotation_euler = e
        ev(0)
        after = q_rig.point(A, tracks[0]).copy()
        P[bname].rotation_euler = Euler((0, 0, 0), "ZYX")
        print("  %-10s %s +20: %s %s" % (bname, axis, tracks[0], word(after - before)))
for bname, track in (("Knee.L", "MCH-LegTop.L"), ("Knee.R", "MCH-LegTop.R")):
    for i, axis in enumerate("yz"):
        for s in "LR":
            P["Foot." + s]["plant"] = 0.0
        ev(0)
        before = q_rig.point(A, track).copy()
        v = Vector((0, 0, 0))
        v[i + 1] = 0.5 if axis == "y" else -0.5
        P[bname].location = v
        ev(0)
        after = q_rig.point(A, track).copy()
        P[bname].location = (0, 0, 0)
        print("  %-10s location %s %+.1f: the leg's top %s" % (bname, axis, v[i + 1], word(after - before)))

print("\n%d failure(s)" % len(FAIL) if FAIL else "\nALL PROOFS PASS on Blender %s" % bpy.app.version_string)
sys.exit(1 if FAIL else 0)
