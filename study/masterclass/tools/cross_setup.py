"""Cross Burn, the brutal rebuild: the fresh master file, before any key (plans/02 Cross Burn - brutal rebuild.md, section 4).

  blender -b --factory-startup --python-exit-code 1 --python tools/cross_setup.py      (from study/masterclass)

Makes out/crossburn/crossburn.blend and nothing else. Everything after this is keyed in that file, one edit at a time, with
animations/hand/q_edit.py (the method: design/kits/plans_v2/method_blender_r6.md). This script only builds and imports:
  - two control rigs (animations/hand/q_rig.py): the Fighter at the scene's origin facing -z, the Target 9.5 studs down the
    line turned to face him (each keyed in its own space, as bodies.json stores them);
  - the game's fighting Stance as both bodies' first pose, snapped onto the controls, both feet planted on floor pins
    (the same import as tools/moon5_setup.py, checked against a plain r6 rig to 0.01 studs);
  - the floor (4-stud tiles in two greys) and line marks every 5 studs;
  - the scene camera CrossCam with its aim CrossAim, and the look channels on the camera as custom properties (saturation,
    contrast, brightness, vignette, blur, tint), so the grade is keyed on the timeline, not typed in the effect script;
  - the props, all off until keyed: the chest wound (two strokes on the target's chest through Child Of), the floor X (two
    strips on the floor under the target, with crack, flood and ember channels) and the six loose parts for the target's
    end (it comes apart, the owner's pick of 2026-12-11);
  - the target's own colour, a mid grey with a slight cool tint (plan section 8).
No pose, no key beyond frame 0's stance and the props' "off" keys is set here."""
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

OUT = os.path.join(HERE, "..", "out", "crossburn")
os.makedirs(OUT, exist_ok=True)
D = 9.5  # the target stands 9.5 studs in front of the fighter (take 16's distance)
END = 570
M = r6_rig.M

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 0, END
sc.frame_set(0)

F, FB = q_rig.build("Fighter")
T, TB = q_rig.build("Target")
T.matrix_world = Matrix.Translation(M @ Vector((0, 3, -D))) @ M @ Matrix.Rotation(math.pi, 4, "Y") @ M.inverted()
bpy.context.view_layer.update()

GREY = (0.40, 0.42, 0.46, 1)
target_mats = []
for slot in TB.material_slots:
    m = slot.material.copy()
    m.name = "Target_" + slot.material.name
    if "Face" not in slot.material.name:
        m.diffuse_color = GREY
        bsdf = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
        if bsdf:
            bsdf.inputs["Base Color"].default_value = GREY
    slot.link = "OBJECT"
    slot.material = m
    target_mats.append(m)


def import_stance(rig, frame):
    """The game's Stance at `frame` onto the controls, feet planted on pins (moon5_setup.py's import, unchanged)."""
    w = S.world("stance", frame, loop=True)
    tr = S.transforms(w)
    vals = {n: r6_rig.read_values(Matrix(tr[n].tolist())) for n in r6_rig.BONES}
    plain, pbody = r6_rig.build_rig()
    plain.matrix_world = rig.matrix_world.copy()
    r6_rig.set_pose(plain, vals)
    bpy.context.view_layer.update()
    jf = r6_rig.joint_frames()
    part = {n: plain.pose.bones[n].matrix @ jf[n][1].inverted() for n in r6_rig.BONES}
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
        kn.location = Vector((0.0, min(max(loc.y, 0.0), 0.8), min(max(loc.z, -1.3), 0.0)))
    for n in ("Head", "Right Arm", "Left Arm"):
        P[n].rotation_euler = plain.pose.bones[n].rotation_euler.copy()
        P[n].location = plain.pose.bones[n].location.copy()
    bpy.context.view_layer.update()
    worst = 0.0
    for n in r6_rig.BONES:
        a = q_rig.part_world(rig, n)
        b = plain.matrix_world @ part[n]
        worst = max(worst, (a.translation - b.translation).length,
                    max((a.to_3x3() @ Vector(v) - b.to_3x3() @ Vector(v)).length for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))))
    bpy.data.objects.remove(pbody)
    bpy.data.objects.remove(plain)
    for n in ("Travel", "Body", "Knee.L", "Knee.R", "Foot.L", "Foot.R", "Head", "Right Arm", "Left Arm", "PIN-Foot.L", "PIN-Foot.R"):
        q_rig.key_bone(rig, n, 0)
    for s in "LR":
        P["Foot." + s].keyframe_insert('["plant"]', frame=0)
    q_rig.constant_switches(rig)
    print("  %s stance imported: worst part difference %.4f studs" % (rig.name, worst))
    return worst


print("stance:")
wf = import_stance(F, 0)
wt = import_stance(T, 37)  # the target's breath out of phase with the fighter's
for r in (F, T):
    for s in "LR":
        print("  %s %s %s" % (r.name, s, q_rig.leg_report(r, s)))


def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m


def box_mesh(name, sx, sy, sz):
    """A box sx by sy by sz centred on the origin, in Blender axes."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    return me


# ------------------------------------------------------------------ the floor: 4-stud tiles in two greys, 80 x 96 studs
verts, faces, mats = [], [], []
for i in range(-10, 10):
    for j in range(-14, 10):
        x0, y0 = i * 4, j * 4
        n = len(verts)
        verts += [(x0, y0, 0), (x0 + 4, y0, 0), (x0 + 4, y0 + 4, 0), (x0, y0 + 4, 0)]
        faces.append((n, n + 1, n + 2, n + 3))
        mats.append((i + j) % 2)
mesh = bpy.data.meshes.new("Floor")
mesh.from_pydata(verts, [], faces)
for k, col in enumerate(((0.30, 0.31, 0.33, 1), (0.36, 0.37, 0.39, 1))):
    mesh.materials.append(mat("Floor%d" % k, col))
for poly, k in zip(mesh.polygons, mats):
    poly.material_index = k
floor = bpy.data.objects.new("Floor", mesh)
sc.collection.objects.link(floor)
for z in range(0, -30, -5):  # along the line toward the target (Roblox z negative = Blender y negative)
    mm = bpy.data.meshes.new("Mark%d" % z)
    yb = z
    mm.from_pydata([(-3, yb - 0.08, 0.01), (3, yb - 0.08, 0.01), (3, yb + 0.08, 0.01), (-3, yb + 0.08, 0.01)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("Mark%d" % z, mm))

# ------------------------------------------------------------------ the camera, its aim and the look channels
SENSOR = 24.0
cam = bpy.data.objects.new("CrossCam", bpy.data.cameras.new("CrossCam"))
sc.collection.objects.link(cam)
aim = bpy.data.objects.new("CrossAim", None)
sc.collection.objects.link(aim)
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = SENSOR
cam.data.clip_start = 0.1
tt = cam.constraints.new("TRACK_TO")
tt.target, tt.track_axis, tt.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
# the opening, starting values (plan beat 1): the side view, 16 studs out from the midpoint, chest height, 30 degrees.
# Blocked 2026-12-11 from the fighter's RIGHT (+x), the side he passes the target on: from the plan's side (-x) the target
# hid the pass. So the fighter is on the left of the frame facing right, the target on the right, and the target stays on
# screen-right across the cut into the foreground framing.
mid = Vector((0, 3, -D / 2))
cam.location = M @ (mid + Vector((16, 0, 0)))
aim.location = M @ mid
cam.data.lens = (SENSOR / 2) / math.tan(math.radians(30) / 2)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
LOOK = {"saturation": 0.0, "contrast": 0.0, "brightness": 0.0, "vignette": 0.0, "blur": 0.0,
        "tint_r": 1.0, "tint_g": 1.0, "tint_b": 1.0}
for k, v in LOOK.items():
    cam[k] = v
    cam.keyframe_insert('["%s"]' % k, frame=0)
for o in (cam, aim):
    o.keyframe_insert("location", frame=0)
cam.data.keyframe_insert("lens", frame=0)

# ------------------------------------------------------------------ props (all off at frame 0)
dark = mat("WoundDark", (0.10, 0.02, 0.02, 1))
crimson = mat("FloorFlood", (0.35, 0.02, 0.03, 1))
crack = mat("FloorCrack", (0.04, 0.04, 0.04, 1))

# the chest wound: two strokes crossing on the chest's front, each 2.2 studs long (the torso is 2 wide), at +-50 degrees
# from level (take 16's approved X read from its frames); width and stage are keyed later
for i, ang in enumerate((50, -50)):
    w = bpy.data.objects.new("Wound%d" % (i + 1), box_mesh("Wound%d" % (i + 1), 2.2, 0.04, 0.02))
    sc.collection.objects.link(w)
    w.data.materials.append(dark)
    c = w.constraints.new("CHILD_OF")
    c.name, c.target, c.subtarget = "Chest", T, "TRK-Chest"
    c.inverse_matrix = Matrix.Identity(4)
    w.rotation_mode = "XYZ"
    w.rotation_euler = (0, 0, math.radians(ang))  # about the chest tracker's z, its outward normal (x across the chest, y up it)
    w["stage"] = 0.0  # 0 none, 1 hairline, 2 open, 3 char
    w.keyframe_insert('["stage"]', frame=0)
    w.scale = (0.0, 1.0, 1.0)  # unborn until the cut: length 0
    w.keyframe_insert("scale", frame=0)

# the floor X: two strips crossing under the target's feet, each arm 3.5 studs (7 long), flat on the floor
tgt_floor = M @ Vector((0, 0.012, -D))
for i, ang in enumerate((40, -40)):
    s = bpy.data.objects.new("FloorX%d" % (i + 1), box_mesh("FloorX%d" % (i + 1), 7.0, 0.5, 0.01))
    sc.collection.objects.link(s)
    s.data.materials.append(crack)
    s.location = tgt_floor
    s.rotation_euler = (0, 0, math.radians(ang))
    for k in ("crack", "flood", "ember"):
        s[k] = 0.0
        s.keyframe_insert('["%s"]' % k, frame=0)
    # its length follows the largest of its three channels (a crack 0 to 1 runs out from the centre); a MAX driver, no Python
    fc = s.driver_add("scale", 0)
    dr = fc.driver
    dr.type = "MAX"
    for k in ("crack", "flood", "ember"):
        v = dr.variables.new()
        v.name, v.type = k, "SINGLE_PROP"
        v.targets[0].id_type, v.targets[0].id, v.targets[0].data_path = "OBJECT", s, '["%s"]' % k

# the six loose parts for the target's end, sized as the R6 parts, hidden ("on" 0) until the break frame
for name in r6_rig.BONES:
    sx, sy, sz = r6_rig.SIZES[name] if name in r6_rig.SIZES else (1, 2, 1)
    lp = bpy.data.objects.new("Loose-" + name, box_mesh("Loose-" + name, sx, sz, sy))
    sc.collection.objects.link(lp)
    lp.data.materials.append(target_mats[0] if target_mats else mat("LooseGrey", GREY))
    lp.rotation_mode = "QUATERNION"
    lp["on"] = 0.0
    lp.keyframe_insert('["on"]', frame=0)
    lp.hide_viewport = lp.hide_render = True
    lp.keyframe_insert("hide_viewport", frame=0)
    lp.keyframe_insert("hide_render", frame=0)

sc.frame_set(0)
path = os.path.abspath(os.path.join(OUT, "crossburn.blend"))
bpy.ops.wm.save_as_mainfile(filepath=path)
print("saved", path, "| stance worst %.4f / %.4f" % (wf, wt))
