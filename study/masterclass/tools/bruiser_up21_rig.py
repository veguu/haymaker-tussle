"""The Bruiser uppercut's Blender rig for attempt 21 (plan v3, design/kits/kit_moves_redo_plan.md 4.1), and the helpers it is
posed with. Run inside the open Blender (through the Blender connection):
    exec(open(r"<repo>/study/masterclass/tools/bruiser_up21_rig.py").read(), {"__name__": "rig21"})
It clears the scene and builds:
- the project's R6 rig (animations/hand/r6_rig.py: a bone's local pose IS the Motor6D Transform), with the stance keyed on
  frames 0 and 44 for the head and both arms;
- HIPS: an empty at the torso's hip line in the root's space. The torso bone copies it, so the body leans and turns about
  its hips. Its location is the pelvis's place, its rotation (mode ZXY) is the turn (Y), the lean (X, negative = forward)
  and the bank (Z); location and rotation are keyed on their own frames, so the pelvis can lead the chest;
- per leg a FOOT control (the sole's centre, planted; its Y rotation turns the foot on its ball) and a hip SOCKET that rides
  with the torso where the stance has the leg's top. The leg stands on its foot and aims its top at the socket
  (Copy Transforms + Damped Track), so a leg never leaves its hip by a sideways slide: if the socket is nearer than 2
  studs the leg pushes into the body, further and it gaps. report() says which, frame by frame;
- GameCam (behind, where the game's camera sits) and SideCam; a fist path (a tube through the fist's place on every frame,
  with a dot per frame) drawn into renders so a dog-leg or a stall is seen.
The helpers are kept in bpy.app.driver_namespace["A21"]. Nothing is solved per frame: poses are keyed on chosen frames and
Blender's curves make the in-betweens."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle"
for p in (os.path.join(ROOT, "animations", "hand"), os.path.join(ROOT, "study", "masterclass", "tools"),
          os.path.join(ROOT, "gold", "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.chdir(ROOT)
import importlib  # noqa: E402

import r6_rig  # noqa: E402
import hand_actions  # noqa: E402
import bruiser_up as U  # noqa: E402
import leg_room as LR  # noqa: E402

for mod in (r6_rig, hand_actions, U, LR):
    importlib.reload(mod)

MOVE, END, HIT = "BrzUp", 44, 11
SHOTS = r"C:\Users\spicy\AppData\Local\Temp\claude\s\409600465635\scratchpad\a21"
os.makedirs(SHOTS, exist_ok=True)
SIDES = {"R": "Right Leg", "L": "Left Leg"}


def npm(m):
    return np.array([list(r) for r in m], float)


def bm(a):
    return Matrix([list(map(float, r)) for r in a])


def build():
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for item in list(bpy.data.objects):
        bpy.data.objects.remove(item)
    for block in (bpy.data.armatures, bpy.data.meshes, bpy.data.cameras, bpy.data.actions, bpy.data.lights,
                  bpy.data.curves, bpy.data.materials):
        for item in list(block):
            block.remove(item)
    scene.render.fps = 60
    scene.frame_start, scene.frame_end = 0, END
    rig, body = r6_rig.build_rig()
    action, bag = hand_actions.new_clip(rig, MOVE)
    action["ht_loop"], action["ht_priority"], action["ht_start"], action["ht_end"], action["ht_strike_frame"] = (
        False, "Action", 0, END, float(HIT))
    w, _ = U.pose(U.STANCE_P)
    J = U.joints(w)
    for f in (0, END):
        for name in ("Head", "Right Arm", "Left Arm"):
            hand_actions.key_values(rig, bag, f, name, r6_rig.read_values(Matrix(J[name].tolist()), None))

    base = bpy.data.objects.new("RootSpace", None)
    scene.collection.objects.link(base)
    base.matrix_world = rig.matrix_world @ r6_rig.M

    def empty(name, parent, local=Matrix.Identity(4), size=0.3, shape="PLAIN_AXES"):
        e = bpy.data.objects.new(name, None)
        scene.collection.objects.link(e)
        e.empty_display_size, e.empty_display_type = size, shape
        e.parent = parent
        e.matrix_parent_inverse = Matrix.Identity(4)
        e.matrix_basis = local
        return e

    JF = r6_rig.joint_frames()
    hips = empty("Hips", base, size=0.7, shape="ARROWS")
    hips.rotation_mode = "ZXY"
    hips.matrix_basis = bm(U.T0 @ U.tr((0, -1, 0)))
    for f in (0, END):
        hips.keyframe_insert("location", frame=f)
        hips.keyframe_insert("rotation_euler", frame=f)
    torso_part = empty("TorsoPart", hips, Matrix.Translation((0, 1, 0)), 0.2)
    torso_joint = empty("TorsoJoint", torso_part, JF["Torso"][1], 0.1)
    c = rig.pose.bones["Torso"].constraints.new("COPY_TRANSFORMS")
    c.name, c.target = "Hips", torso_joint

    for side, lg in SIDES.items():
        socket = empty("Socket." + side, torso_part, Matrix.Translation(tuple(U.TOP0[lg])), 0.25, "SPHERE")
        foot = empty("Foot." + side, base, Matrix.Identity(4), 0.6, "CIRCLE")
        foot.rotation_mode = "XYZ"
        m = w[lg]
        foot.location = Vector(U.pt(m, (0, -1, 0)).tolist())
        foot.rotation_euler = (0.0, math.atan2(-m[2][0], m[0][0]), 0.0)
        for f in (0, END):
            foot.keyframe_insert("location", frame=f)
            foot.keyframe_insert("rotation_euler", frame=f)
        knee = empty("Knee." + side, base, Matrix.Identity(4), 0.2, "SPHERE")
        c = knee.constraints.new("COPY_LOCATION")
        c.name, c.target = "Socket", socket
        legctl = empty("Leg." + side, None)
        c = legctl.constraints.new("COPY_TRANSFORMS")
        c.target = foot
        c = legctl.constraints.new("DAMPED_TRACK")
        c.target, c.track_axis = knee, "TRACK_Y"
        part = empty("LegPart." + side, legctl, Matrix.Translation((0, 1, 0)))
        joint = empty("LegJoint." + side, part, JF[lg][1])
        c = rig.pose.bones[lg].constraints.new("COPY_TRANSFORMS")
        c.name, c.target = "Leg rig", joint

    floor = bpy.data.objects.new("Floor", bpy.data.meshes.new("Floor"))
    floor.data.from_pydata([(-15, -30, 0), (15, -30, 0), (15, 30, 0), (-15, 30, 0)], [], [(0, 1, 2, 3)])
    scene.collection.objects.link(floor)

    def to_blender(p):
        return Vector((-p[0], p[2], p[1] + r6_rig.ROOT_HEIGHT))

    def camera(name, eye, look, lens_deg):
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
        e, l_ = to_blender(eye), to_blender(look)
        cam.location = e
        cam.rotation_euler = (l_ - e).to_track_quat("-Z", "Y").to_euler()
        cam.data.angle = math.radians(lens_deg)
        return cam

    camera("GameCam", (2.2, 3.4, 9.5), (0.4, 0.2, -3), 60)  # the reel's back camera (gold/anim/reel.py)
    camera("SideCam", (12.5, 1.2, -2.8), (0, -0.6, -2.9), 60)
    scene.camera = bpy.data.objects["GameCam"]
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = scene.render.resolution_y = 480
    scene.frame_set(0)
    return rig


# ------------------------------------------------------------------ posing helpers
def rig():
    return bpy.data.objects["R6"]


def bag():
    from bpy_extras import anim_utils
    ad = rig().animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)


def hips_loc(f, dx=0.0, dip=0.0, dz=0.0):
    """the pelvis (hip line) moved from the stance's: dx right, dip down, dz back (negative: toward the target)"""
    h = bpy.data.objects["Hips"]
    h.location = Vector(U.pt(U.T0, (0, -1, 0)).tolist()) + Vector((dx, -dip, dz))
    h.keyframe_insert("location", frame=f)


def hips_rot(f, turn=0.0, lean=0.0, bank=0.0):
    """degrees beyond the stance: turn away (+) or toward the target (-), lean forward (+), bank right shoulder down (+)"""
    h = bpy.data.objects["Hips"]
    m = LR.torso_at(0, turn, lean, bank, (0, 0))
    prev = h.rotation_euler.copy()
    h.rotation_euler = bm(m).to_3x3().to_euler("ZXY", prev)
    h.keyframe_insert("rotation_euler", frame=f)


def foot(side, f, dx=0.0, dz=0.0, yaw=0.0, snap=True):
    """the foot moved on the floor from its stance spot and turned `yaw` degrees on its ball (heel out +). With snap, its
    height is set so the leg's lowest corner stands on the stance's own floor for that leg (as an animator snaps a foot)."""
    ft = bpy.data.objects["Foot." + side]
    lg = SIDES[side]
    sole0 = U.SOLE[lg]
    stance_yaw = math.atan2(-U.STANCE[lg][2][0], U.STANCE[lg][0][0])
    sign = 1 if side == "R" else -1
    turn = (0.0, stance_yaw + math.radians(sign * yaw), 0.0)
    y = float(sole0[1])
    for _ in range(4):
        if not snap:
            break
        bpy.context.scene.frame_set(f)
        ft.rotation_euler = turn
        ft.location = Vector((float(sole0[0]) + dx, y, float(sole0[2]) + dz))
        bpy.context.view_layer.update()
        leg = npm(r6_rig.part_matrices(rig())[lg])
        low = min(U.pt(leg, (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
        y += U.FLOORS[lg] - low
    ft.rotation_euler = turn
    ft.location = Vector((float(sole0[0]) + dx, y, float(sole0[2]) + dz))
    ft.keyframe_insert("location", frame=f)
    ft.keyframe_insert("rotation_euler", frame=f)


def key_bone(name, f, values):
    """a bone keyed from clip values (rx, ry, rz degrees, px, py, pz), the Euler kept next to what the curve has there"""
    pb = rig().pose.bones[name]
    from mathutils import Euler
    rot = Euler([math.radians(v) for v in values[:3]], "ZYX").to_matrix()
    bpy.context.scene.frame_set(f)
    if pb.rotation_mode == "QUATERNION":
        q = rot.to_quaternion()
        if pb.rotation_quaternion.dot(q) < 0:
            q.negate()
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=f)
    else:
        pb.rotation_euler = rot.to_euler(pb.rotation_mode, pb.rotation_euler)
        pb.keyframe_insert("rotation_euler", frame=f)
    pb.location = Vector(values[3:6])
    pb.keyframe_insert("location", frame=f)


def parts(f):
    bpy.context.scene.frame_set(f)
    return {k: npm(v) for k, v in r6_rig.part_matrices(rig()).items()}


def arm_to(f, side, fist, top_chest=None, roll=0.0):
    """IK snap at one key (then keyed as FK): the arm's tip on `fist` (root space), its top toward `top_chest` (chest space;
    default the stance's shoulder top), turned `roll` degrees about its own length"""
    P = parts(f)
    part = "Right Arm" if side > 0 else "Left Arm"
    top = top_chest if top_chest is not None else U.pt(U.ARM0[part], (0, 1, 0))
    arm, off = U.arm_for(P["Torso"], side, np.array(fist, float), top)
    if roll:
        arm = arm @ U.ry(roll)
    c0, c1 = U.REST[part]
    jt = np.linalg.inv(c0) @ np.linalg.inv(P["Torso"]) @ arm @ c1
    vals = r6_rig.read_values(bm(jt), None)
    key_bone(part, f, vals)
    return {"off": round(float(off), 2), "vals": [round(v, 2) for v in vals]}


def head_look(H):
    fwd = -H[:3, 2]
    return math.degrees(math.atan2(-fwd[0], -fwd[2])), math.degrees(math.asin(max(-1, min(1, -fwd[1]))))


def head_to(f, heading=0.0, pitch=0.0):
    """the head turned about the neck (U.head_for) until it looks at a world heading (degrees, 0 = the target, + = to its
    left, as report() measures) and pitch (+ = looking down); keyed as the neck joint"""
    T = parts(f)["Torso"]
    turn, nod = 0.0, 0.0
    for _ in range(8):
        h0, p0 = head_look(U.head_for(T, turn, nod))
        h1, _ = head_look(U.head_for(T, turn + 1, nod))
        _, p2 = head_look(U.head_for(T, turn, nod + 1))
        dh, dp = (h1 - h0) or 1.0, (p2 - p0) or 1.0
        turn += (heading - h0) / dh
        nod += (pitch - p0) / dp
    head = U.head_for(T, turn, nod)
    c0, c1 = U.REST["Head"]
    jt = np.linalg.inv(c0) @ np.linalg.inv(T) @ head @ c1
    vals = r6_rig.read_values(bm(jt), None)
    key_bone("Head", f, vals)
    return [round(v, 1) for v in head_look(head)]


def handles(frames_auto=()):
    """Auto Clamped everywhere, Auto on the frames the motion runs through"""
    curves = list(bag().fcurves)
    for name in ("Hips", "Foot.L", "Foot.R", "Fist.R", "Shoulder.R"):
        if name not in bpy.data.objects:
            continue
        ad = bpy.data.objects[name].animation_data
        if ad and ad.action:
            from bpy_extras import anim_utils
            curves += list(anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves)
    for fc in curves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO" if int(round(k.co[0])) in frames_auto else "AUTO_CLAMPED"
        fc.update()


# ------------------------------------------------------------------ measuring
G5 = np.array([[x, y, z, 1] for x in np.linspace(-.5, .5, 5) for y in np.linspace(-1, 1, 9) for z in np.linspace(-.5, .5, 5)]).T


def depth(P, a, b):
    worst = 0.0
    for p_, q_ in ((a, b), (b, a)):
        at = (np.linalg.inv(P[q_]) @ P[p_] @ G5)[:3]
        d = np.min(np.stack([.5 - np.abs(at[0]), 1 - np.abs(at[1]), .5 - np.abs(at[2])]), axis=0)
        worst = max(worst, float(d.max()))
    return worst


def report(frames=range(0, END + 1)):
    """per frame: legs (err: socket to sole minus 2, below 0 into the body; ahead: hip in front of foot; low: lowest corner
    above that leg's stance floor), the deepest arm-in-leg, arms in the chest, the fist (place, speed, turn of direction),
    the head's world heading and pitch, the left fist's drift from its stance place in the head's space"""
    rows, prev, prevdir = [], None, None
    lf0 = U.pt(np.linalg.inv(U.T0 @ U.HEAD0) @ U.STANCE["Left Arm"], (0, -1, 0))
    for f in frames:
        P = parts(f)
        row = {"f": f}
        for side, lg in SIDES.items():
            sock = U.pt(P["Torso"], U.TOP0[lg])
            sole = U.pt(P[lg], (0, -1, 0))
            top = U.pt(P[lg], (0, 1, 0))
            low = min(U.pt(P[lg], (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
            row[side] = [round(float(np.linalg.norm(sock - sole)) - 2, 2), round(float(sole[2] - top[2]), 2),
                         round(float(low - U.FLOORS[lg]), 2)]
        row["armleg"] = round(max(depth(P, a, b) for a in ("Right Arm", "Left Arm") for b in ("Right Leg", "Left Leg")), 2)
        row["inside"] = U.inside(P)
        fist = U.pt(P["Right Arm"], (0, -1, 0))
        row["fist"] = [round(float(v), 2) for v in fist]
        if prev is not None:
            v = fist - prev
            row["speed"] = round(float(np.linalg.norm(v)), 2)
            if prevdir is not None and np.linalg.norm(v) > 1e-4 and np.linalg.norm(prevdir) > 1e-4:
                row["bend"] = round(math.degrees(math.acos(max(-1, min(1, float(v @ prevdir) / np.linalg.norm(v) / np.linalg.norm(prevdir))))))
            prevdir = v
        prev = fist
        H = P["Head"]
        fwd = -H[:3, 2]
        row["head"] = [round(math.degrees(math.atan2(-fwd[0], -fwd[2]))), round(math.degrees(math.asin(max(-1, min(1, -fwd[1])))))]
        lf = U.pt(np.linalg.inv(H) @ P["Left Arm"], (0, -1, 0))
        row["lglove"] = round(float(np.linalg.norm(lf - lf0)), 2)
        rows.append(row)
    return rows


def path():
    """the fist's path as a tube with a dot per frame, for the renders"""
    for name in [o.name for o in bpy.data.objects if o.name.startswith("FistPath") or o.name.startswith("FistDot")]:
        bpy.data.objects.remove(bpy.data.objects[name])
    pts = []
    r = rig()
    for f in range(0, END + 1):
        bpy.context.scene.frame_set(f)
        pts.append(r6_rig.fist_world(r))
    cu = bpy.data.curves.get("FistPath") or bpy.data.curves.new("FistPath", "CURVE")
    cu.splines.clear()
    cu.dimensions, cu.bevel_depth = "3D", 0.025
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    ob = bpy.data.objects.new("FistPath", cu)
    bpy.context.scene.collection.objects.link(ob)
    mesh = bpy.data.meshes.get("FistDotMesh")
    if mesh is None:
        import bmesh
        mesh = bpy.data.meshes.new("FistDotMesh")
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.07)
        b.to_mesh(mesh)
        b.free()
    for f, p in enumerate(pts):
        d = bpy.data.objects.new(f"FistDot{f:02d}", mesh)
        d.location = p
        bpy.context.scene.collection.objects.link(d)
    return [list(p) for p in pts]


def snap(tag, frames, cams=("GameCam", "SideCam"), show_path=True):
    scene = bpy.context.scene
    for o in bpy.data.objects:
        if o.name.startswith("FistPath") or o.name.startswith("FistDot"):
            o.hide_render = not show_path
    for o in bpy.data.objects:
        if o.type == "EMPTY":
            o.hide_render = True
    out = []
    for cam in cams:
        scene.camera = bpy.data.objects[cam]
        for f in frames:
            scene.frame_set(f)
            scene.render.filepath = os.path.join(SHOTS, f"{tag}_{cam}_{f:02d}.png")
            bpy.ops.render.render(write_still=True)
            out.append(scene.render.filepath)
    scene.camera = bpy.data.objects["GameCam"]
    return out


def bake():
    frames = []
    r = rig()
    for f in range(END + 1):
        bpy.context.scene.frame_set(f)
        row = []
        for name in U.PARTS:
            m = r6_rig.local_transform(r, name)
            row += [m[0][3], m[1][3], m[2][3]] + [m[i][j] for i in range(3) for j in range(3)]
        frames.append([round(v, 5) for v in row])
    clip = {"id": MOVE, "name": MOVE, "loop": False,
            "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12:i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(U.PARTS)}}
                     for f, v in enumerate(frames)]}
    out = os.path.join(ROOT, "study", "masterclass", "out", "bruiser", MOVE + "_bake.json")
    json.dump([clip], open(out, "w"))
    return out


def stance_error(f):
    """how far frame f is from the stance clip, per part (studs, worst corner)"""
    P = parts(f)
    out = {}
    for k in U.PARTS:
        g = np.array([[x, y, z, 1] for x in (-.5, .5) for y in (-1, 1) for z in (-.5, .5)]).T
        out[k] = round(float(np.abs(P[k] @ g - U.STANCE[k] @ g).max()), 3)
    return out


def arm_rig(side="R"):
    """the punching arm rigged like the legs (added 2026-12-11, after joint-angle keys swung the fist over the top between
    snapped poses): FIST.x, a control riding with the chest (its location keyed: the fist's path IS its curve), and SHOULDER.x,
    a control riding with the chest (its location keyed in chest space, starting where the stance has the arm's top). The arm
    stands on the fist and aims its top at the shoulder control (Copy Location + Damped Track from the stance arm's own
    orientation in the chest, so its roll follows the chest). The bone's own keys are overridden."""
    part = "Right Arm" if side == "R" else "Left Arm"
    base = bpy.data.objects["RootSpace"]
    torso_part = bpy.data.objects["TorsoPart"]
    JF = r6_rig.joint_frames()
    for name in ("Fist.", "Shoulder.", "ArmCtl.", "ArmPart.", "ArmJoint."):
        if name + side in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name + side])

    def empty(name, parent, local, size=0.25, shape="PLAIN_AXES"):
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.empty_display_size, e.empty_display_type = size, shape
        e.parent = parent
        e.matrix_parent_inverse = Matrix.Identity(4)
        e.matrix_basis = local
        return e

    # Changed in the session after the first build (2026-12-11), all needed to stop the arm flipping between keys:
    # both controls ride with the chest (the fist is keyed in CHEST space too: convert a root-space target with the
    # torso's matrix at that frame, and keep every key an arm's length, 2 studs, from its shoulder key); the aim is a
    # Track To whose up axis is the chest's SIDE axis (the shoulder control turned 90 degrees about Y so its Z is the
    # chest's X), since a Damped Track rolled and a Track To with the chest's Z as up flipped 180 degrees.
    arm0 = U.ARM0[part]
    fist = empty("Fist." + side, torso_part, Matrix.Translation(tuple(U.pt(arm0, (0, -1, 0)))), 0.35, "CUBE")
    shoulder = empty("Shoulder." + side, torso_part, Matrix.Translation(tuple(U.pt(arm0, (0, 1, 0)))), 0.25, "SPHERE")
    shoulder.rotation_euler = (0.0, math.pi / 2, 0.0)
    for f in (0, END):
        fist.keyframe_insert("location", frame=f)
        shoulder.keyframe_insert("location", frame=f)
    ctl = empty("ArmCtl." + side, torso_part, bm(arm0 @ U.tr((0, -1, 0))))
    c = ctl.constraints.new("COPY_LOCATION")
    c.target = fist
    c = ctl.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis, c.use_target_z = shoulder, "TRACK_Y", "UP_X", True
    # the roll the Track To leaves at the stance, taken back out so frame 0 is the stance arm exactly
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    want = torso_part.matrix_world @ bm(arm0 @ U.tr((0, -1, 0)))
    offset = ctl.matrix_world.inverted() @ want
    offset.translation = Vector((0, 0, 0))
    p = empty("ArmPart." + side, ctl, offset @ Matrix.Translation((0, 1, 0)))
    j = empty("ArmJoint." + side, p, JF[part][1])
    pb = rig().pose.bones[part]
    for old in [k for k in pb.constraints if k.name == "Arm rig"]:
        pb.constraints.remove(old)
    c = pb.constraints.new("COPY_TRANSFORMS")
    c.name, c.target = "Arm rig", j
    return fist, shoulder


def fist_at(f, p, side="R"):
    """the fist control keyed at a root-space place"""
    o = bpy.data.objects["Fist." + side]
    o.location = Vector(tuple(float(v) for v in p))
    o.keyframe_insert("location", frame=f)


def shoulder_at(f, p, side="R"):
    """the shoulder control keyed at a chest-space place"""
    o = bpy.data.objects["Shoulder." + side]
    o.location = Vector(tuple(float(v) for v in p))
    o.keyframe_insert("location", frame=f)


A21 = dict(arm_rig=arm_rig, fist_at=fist_at, shoulder_at=shoulder_at, build=build, rig=rig, bag=bag, hips_loc=hips_loc, hips_rot=hips_rot, foot=foot, key_bone=key_bone, parts=parts,
           arm_to=arm_to, head_to=head_to, head_look=head_look, handles=handles, report=report, path=path, snap=snap, bake=bake,
           stance_error=stance_error, U=U, LR=LR, np=np)
bpy.app.driver_namespace["A21"] = A21
