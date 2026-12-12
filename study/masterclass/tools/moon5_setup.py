"""Moonburst fifth version: the fresh master file, before any key (plans/08 Moonburst - fifth version plan.md, "Method").

  blender -b --factory-startup --python-exit-code 1 --python tools/moon5_setup.py      (from study/masterclass)

Makes out/moon5/moonburst5.blend and nothing else. Everything after this is keyed in that file, one edit at a time, with
animations/hand/q_edit.py (the method: design/kits/plans_v2/method_blender_r6.md). This script only builds and imports:
  - two control rigs (animations/hand/q_rig.py), the Fighter at the scene's origin facing -z and the Target 26 studs down
    the line turned to face him (each keyed in its own space, as bodies.json has always stored them);
  - the game's fighting Stance (src/shared/Config/AnimClips.luau, `Stance`) as both bodies' first pose, read through a
    plain r6 rig and snapped onto the controls (the method's section 4), both feet planted on pins on the floor;
  - the floor (4-stud tiles), the scene camera MoonCam with its aim MoonAim (keyed later, shot by shot), and the crescent
    prop with its two Child Of constraints (the throwing hand, the target's chest), both off until keyed;
  - the target's own colour: a mid grey, 0.42 with a slight cool tint (the plan's "Light on the pale target").
It checks the imported stance against the plain rig (every part within 0.01 studs) and prints it."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402
import moon_src as S  # noqa: E402

OUT = os.path.join(HERE, "..", "out", "moon5")
os.makedirs(OUT, exist_ok=True)
D = 26.0
END = 412
M = r6_rig.M

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 0, END
sc.frame_set(0)

F, FB = q_rig.build("Fighter")
T, TB = q_rig.build("Target")
# own spaces: the fighter's root at the scene origin, the target's 26 studs down -z, turned to face him
T.matrix_world = Matrix.Translation(M @ Vector((0, 3, -D))) @ M @ Matrix.Rotation(math.pi, 4, "Y") @ M.inverted()
bpy.context.view_layer.update()

# the target's own colour (a copy of each part's material, greyer and cooler)
for slot in TB.material_slots:
    m = slot.material.copy()
    m.name = "Target_" + slot.material.name
    if "Face" not in slot.material.name:
        m.diffuse_color = (0.40, 0.42, 0.46, 1)
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.40, 0.42, 0.46, 1)
    slot.link = "OBJECT"
    slot.material = m


# ------------------------------------------------------------------ the stance on the controls (method section 4)
def import_stance(rig, frame):
    w = S.world("stance", frame, loop=True)
    tr = S.transforms(w)
    vals = {n: r6_rig.read_values(Matrix(tr[n].tolist())) for n in r6_rig.BONES}
    plain, pbody = r6_rig.build_rig()
    plain.matrix_world = rig.matrix_world.copy()
    r6_rig.set_pose(plain, vals)
    bpy.context.view_layer.update()
    jf = r6_rig.joint_frames()
    part = {n: plain.pose.bones[n].matrix @ jf[n][1].inverted() for n in r6_rig.BONES}  # armature space
    P = rig.pose.bones
    P["Body"].matrix = part["Torso"] @ Matrix.Translation((0, -1, 0))
    bpy.context.view_layer.update()
    for s, side in q_rig.SIDES:
        sole = part[side + " Leg"] @ Matrix.Translation((0, -1, 0))
        P["Foot." + s].matrix = sole
        P["PIN-Foot." + s].matrix = sole
        P["Foot." + s]["plant"] = 1.0
        bpy.context.view_layer.update()
        top = part[side + " Leg"] @ Vector((0, 1, 0))
        kn = P["Knee." + s]
        kn.matrix = Matrix.Translation(top) @ part["Torso"].to_3x3().normalized().to_4x4()
        loc = kn.location.copy()
        clamped = Vector((0.0, min(max(loc.y, 0.0), 0.8), min(max(loc.z, -1.3), 0.0)))
        print("  %s knee from the stance %s -> kept %s" % (rig.name + "." + s, tuple(round(v, 3) for v in loc), tuple(round(v, 3) for v in clamped)))
        kn.location = clamped
    for n in ("Head", "Right Arm", "Left Arm"):
        P[n].rotation_euler = plain.pose.bones[n].rotation_euler.copy()
        P[n].location = plain.pose.bones[n].location.copy()
    bpy.context.view_layer.update()
    worst = 0.0
    for n in r6_rig.BONES:
        a = q_rig.part_world(rig, n)
        b = plain.matrix_world @ part[n]
        worst = max(worst, (a.translation - b.translation).length, max((a.to_3x3() @ Vector(v) - b.to_3x3() @ Vector(v)).length for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))))
    bpy.data.objects.remove(pbody)
    bpy.data.objects.remove(plain)
    print("  %s stance imported: worst part difference %.4f studs" % (rig.name, worst))
    for n in ("Travel", "Body", "Knee.L", "Knee.R", "Foot.L", "Foot.R", "Head", "Right Arm", "Left Arm", "PIN-Foot.L", "PIN-Foot.R"):
        q_rig.key_bone(rig, n, 0)
    for s in "LR":
        P["Foot." + s].keyframe_insert('["plant"]', frame=0)
    q_rig.constant_switches(rig)
    return worst


print("stance:")
wf = import_stance(F, 0)
wt = import_stance(T, 37)  # the target's own breath, out of phase with the fighter's
for r in (F, T):
    for s in "LR":
        print("  %s %s %s" % (r.name, s, q_rig.leg_report(r, s)))

# ------------------------------------------------------------------ the floor: 4-stud tiles in two greys, 80 x 120 studs
verts, faces, mats = [], [], []
for i in range(-10, 10):
    for j in range(-22, 8):
        x0, y0 = i * 4, j * 4  # Blender x (the body's left), y (Roblox z: back)
        n = len(verts)
        verts += [(x0, y0, 0), (x0 + 4, y0, 0), (x0 + 4, y0 + 4, 0), (x0, y0 + 4, 0)]
        faces.append((n, n + 1, n + 2, n + 3))
        mats.append((i + j) % 2)
mesh = bpy.data.meshes.new("Floor")
mesh.from_pydata(verts, [], faces)
for k, col in enumerate(((0.30, 0.31, 0.33, 1), (0.36, 0.37, 0.39, 1))):
    m = bpy.data.materials.new("Floor%d" % k)
    m.diffuse_color = col
    mesh.materials.append(m)
for poly, k in zip(mesh.polygons, mats):
    poly.material_index = k
floor = bpy.data.objects.new("Floor", mesh)
sc.collection.objects.link(floor)
# line marks every 5 studs down the line (where the leap starts, flies and lands can be read on any view)
for z in range(0, -40, -5):
    mm = bpy.data.meshes.new("Mark%d" % z)
    yb = -z  # Blender y = Roblox z
    mm.from_pydata([(-3, yb - 0.08, 0.01), (3, yb - 0.08, 0.01), (3, yb + 0.08, 0.01), (-3, yb + 0.08, 0.01)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("Mark%d" % z, mm))

# ------------------------------------------------------------------ the scene camera and its aim (shot 1's starting values)
SENSOR = 24.0
cam = bpy.data.objects.new("MoonCam", bpy.data.cameras.new("MoonCam"))
sc.collection.objects.link(cam)
aim = bpy.data.objects.new("MoonAim", None)
sc.collection.objects.link(aim)
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = SENSOR
cam.data.clip_start = 0.1
tt = cam.constraints.new("TRACK_TO")
tt.target, tt.track_axis, tt.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
# shot 1: low behind the fighter's right shoulder, 25 degrees round from side-on toward behind, about 5.5 studs out
ang = math.radians(25)
cam.location = M @ Vector((5.5 * math.cos(ang), 2.5, 5.5 * math.sin(ang)))
aim.location = M @ Vector((-0.5, 3.4, -10.0))
cam.data.lens = (SENSOR / 2) / math.tan(math.radians(48) / 2)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1280, 720

# ------------------------------------------------------------------ the crescent prop (a stand-in for timing and framing)
# a flat crescent in its own x-y plane: points up (+y) and down, the outer curve toward +x; 1 stud tall at scale 1
pts_o = [(0.5 * math.cos(a), 0.5 * math.sin(a)) for a in [math.radians(-80 + i * 8) for i in range(21)]]
pts_i = [(0.18 + 0.38 * math.cos(a), 0.46 * math.sin(a)) for a in [math.radians(80 - i * 8) for i in range(21)]]
cv = [(x, y, 0.04) for x, y in pts_o + pts_i] + [(x, y, -0.04) for x, y in pts_o + pts_i]
n = len(pts_o) + len(pts_i)
cf = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
cm = bpy.data.meshes.new("Crescent")
cm.from_pydata(cv, [], cf)
gold = bpy.data.materials.new("CrescentGlow")
gold.diffuse_color = (1.0, 0.92, 0.55, 1)
cm.materials.append(gold)
crescent = bpy.data.objects.new("Crescent", cm)
sc.collection.objects.link(crescent)
crescent.rotation_mode = "ZYX"
hand = crescent.constraints.new("CHILD_OF")
hand.name, hand.target, hand.subtarget = "Hand", F, "TRK-Hand.R"
hand.inverse_matrix = Matrix.Identity(4)
chest = crescent.constraints.new("CHILD_OF")
chest.name, chest.target, chest.subtarget = "Chest", T, "TRK-Chest"
chest.inverse_matrix = Matrix.Identity(4)
hand.influence, chest.influence = 1.0, 0.0
crescent.scale = (0.0, 0.0, 0.0)  # unborn until frame 14
for c in (hand, chest):
    c.keyframe_insert("influence", frame=0)
crescent.keyframe_insert("scale", frame=0)

sc.frame_set(0)
path = os.path.abspath(os.path.join(OUT, "moonburst5.blend"))
bpy.ops.wm.save_as_mainfile(filepath=path)
print("saved", path, "| stance worst %.4f / %.4f" % (wf, wt))
