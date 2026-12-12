"""Single edits on a saved q_rig master, as an animator makes them in the viewport, then a look (a render sheet and a
readout) before the next. design/kits/plans_v2/method_blender_r6.md, sections 2, 5.2 and 6.3.

  blender -b <master.blend> --python-exit-code 1 --python animations/hand/q_edit.py -- "<edits>" [options]

Options:  --rigs Fighter         which bodies get the side and front views (default: every body)
          --look F[,F...]        frames to render and read out after the edits (default: the last `frame` edited)
          --views side,front,cam   which views: a close side view and front view of each body, the scene camera
          --why "text"           one line on why (what the reference showed, what the last render showed), for the journal
          --journal path.md      the posing journal (default: <master folder>/<master name>_journal.md)
          --dry                  apply, look and read out, but do not save

THE VOCABULARY (edits are separated by ";"; there is no command that sets a whole pose):
  rig NAME                         act on this armature (default: the first q_rig in the file)
  obj NAME                         act on this object (the camera, its aim, a prop) instead of a bone
  frame N
  move BONE AXIS STUDS [SPACE]     move a control along one axis           SPACE: local (default), body, world
  turn BONE AXIS DEGREES [SPACE]   turn a control about one axis, pivoting at its own joint
  aim BONE X Y Z [SPACE]           turn a control the shortest way until it points at a spot (an arm's hand end, the
                                   head's face): the turn an animator makes by dragging the gizmo until it points there.
                                   SPACE: body (default; from the hip centre in the body's axes) or world (the scene)
  place BONE X Y Z [world|body]    type where a control's joint sits (scene Roblox axes, or from the hip centre in body
                                   axes): the N panel's location, typed in the space the plan is written in
  orient Body H P R               type the body's facing in the scene: heading H (degrees turned right of facing down
                                   -z, the target's direction), pitch P forward, roll R right side down; pivots at its joint
  value BONE loc|rot AXIS N        type one channel's value (degrees for rot), as in the N panel
  key BONE|all|controls [TYPE]     key every open channel of a control (all: every control and pin; TYPE: KEYFRAME,
                                   BREAKDOWN, EXTREME, MOVING_HOLD, JITTER)
  copy BONE|controls FROM          put the value a control has on frame FROM onto the current frame and key it (a hold)
  seat L|R                         slide that Knee up into the torso (the R6 crouch, 0 to 0.8) until the planted leg
                                   meets its foot: the leg top on the hip, socket error 0 (reports when it cannot)
  pivot L|R [DEG]                  a planted foot pivots on the spot (about its sole, never sliding) until its leg block
                                   lines up with the body's heading (square legs: to the nearest quarter turn), or DEG
                                   degrees off it: the ball-of-the-foot pivot of a turning body
  ground L|R                       a slanted R6 leg stands on the edge of its sole: raise that planted foot's pin (and the
                                   Foot) until its lowest corner touches the floor (seat again after)
  lift L|R                         the current frame is the foot's LAST planted frame (snap, key, plant 0 next frame)
  land L|R [floor]                 the foot plants on the current frame (snap onto the sole, pin it, plant 1);
                                   with `floor`, laid flat on the floor under where it is
  delete BONE|controls|all F0 F1   delete keys from F0 to F1 (re-keying a beat: old keys go first)
  slide BONE F N                   slide one control's key on frame F by N frames
  interp TYPE [F0 F1]              CONSTANT, BEZIER or LINEAR on the rig's keys (pins and plants stay CONSTANT)
  handle BONE F TYPE               AUTO_CLAMPED, AUTO, ALIGNED, VECTOR or FREE on that key, every channel
  breakdown BONE FACTOR PREV NEXT  Blender's Breakdowner between the keys on PREV and NEXT (0..1 toward NEXT)
  lens N                           the active object's (a camera's) vertical field of view in degrees, keyed

SPACES. local: the bone's own axes (see the rig's sign table). body: the rig's Body control (x the body's right, y up,
z back), so `turn "Right Arm" x 30 body` swings a hanging arm forward and up, `turn Body y 20 body` turns the front to
the LEFT, `turn "Right Arm" z 30 body` swings a hanging right arm out to the right. world: the scene in Roblox axes
(x right of a body that faces -z at rest, y up, z back). Positive turns follow the right-hand rule about the axis.

Every run saves the master in place and keeps a checkpoint copy in versions/ (the last 15 are kept)."""
import datetime
import glob
import json
import math
import os
import shlex
import subprocess
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
M = r6_rig.M
M3 = M.to_3x3()
sc = bpy.context.scene
FFMPEG = os.environ.get("FFMPEG") or "ffmpeg"


def opt(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


EDITS = ARGS[0] if ARGS and not ARGS[0].startswith("--") else ""
STATE = {"rig": None, "obj": None, "frame": sc.frame_current, "touched": [], "log": []}


def rigs():
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("q_rig")]


def rig():
    if STATE["rig"] is None:
        STATE["rig"] = rigs()[0]
    return STATE["rig"]


def update():
    bpy.context.view_layer.update()


def goto(f):
    STATE["frame"] = f
    sc.frame_set(f)
    update()


def axes(space, bname=None):
    """3x3 (Blender world) whose columns are the space's x, y, z."""
    r = rig()
    if space == "world":
        return M3.copy()
    if space == "body":
        return (r.matrix_world @ r.pose.bones["Body"].matrix).to_3x3().normalized()
    if STATE["obj"] is not None:
        return STATE["obj"].matrix_world.to_3x3().normalized()
    return (r.matrix_world @ r.pose.bones[bname].matrix).to_3x3().normalized()


AX = {"x": 0, "y": 1, "z": 2}


def set_world(bname, new_world):
    r = rig()
    pb = r.pose.bones[bname]
    old = pb.rotation_euler.copy()
    pb.matrix = r.matrix_world.inverted() @ new_world
    update()
    pb.rotation_euler = pb.matrix_basis.to_euler(pb.rotation_mode, old)
    update()


def cur_world(bname):
    r = rig()
    return r.matrix_world @ r.pose.bones[bname].matrix


def do_move(target, axis, amount, space):
    if STATE["obj"] is not None:
        ob = STATE["obj"]
        d = axes(space if space != "local" else "local", None).col[AX[axis]] * amount
        ob.location = ob.location + d
        update()
        return
    pb = rig().pose.bones[target]
    if space == "local":
        loc = pb.location.copy()
        loc[AX[axis]] += amount
        pb.location = loc
        update()
        return
    d = axes(space, target).col[AX[axis]] * amount
    set_world(target, Matrix.Translation(d) @ cur_world(target))


def do_turn(target, axis, degrees, space):
    a = math.radians(degrees)
    if STATE["obj"] is not None:
        ob = STATE["obj"]
        ax = axes(space, None).col[AX[axis]]
        w = ob.matrix_world
        p = w.translation.copy()
        ob.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(a, 4, ax) @ Matrix.Translation(-p) @ w
        update()
        return
    pb = rig().pose.bones[target]
    if space == "local":
        e = pb.rotation_euler.copy()
        m = e.to_matrix() @ Matrix.Rotation(a, 3, "XYZ"[AX[axis]])
        pb.rotation_euler = m.to_euler(pb.rotation_mode, e)
        update()
        return
    ax = axes(space, target).col[AX[axis]]
    w = cur_world(target)
    p = w.translation.copy()
    set_world(target, Matrix.Translation(p) @ Matrix.Rotation(a, 4, ax) @ Matrix.Translation(-p) @ w)


def spot(x, y, z, space):
    if space == "world":
        return M @ Vector((x, y, z))
    return cur_world("Body").translation + axes("body") @ Vector((x, y, z))


def do_place(target, x, y, z, space):
    if STATE["obj"] is not None:
        STATE["obj"].location = spot(x, y, z, space)
        update()
        return
    w = cur_world(target)
    set_world(target, Matrix.Translation(spot(x, y, z, space) - w.translation) @ w)


def do_orient(target, h, p, rl):
    """The control's world rotation typed as heading, pitch and roll (its part's axes: x right, y up, z back)."""
    r = rig()
    part = {"Body": "Torso"}.get(target, target)
    w = cur_world(target)
    off = q_rig.part_world(r, part).to_3x3().normalized().inverted() @ w.to_3x3().normalized()
    R = Matrix.Rotation(math.radians(-h), 3, "Y") @ Matrix.Rotation(math.radians(-p), 3, "X") @ Matrix.Rotation(math.radians(-rl), 3, "Z")
    new = (M3 @ R @ off).to_4x4()
    new.translation = w.translation
    set_world(target, new)


def do_aim(target, x, y, z, space):
    """One turn of one control, chosen by where it should point (the shortest arc from where it points now)."""
    r = rig()
    w = cur_world(target)
    pivot = w.translation.copy()
    face = Vector((0, 0, -1)) if target == "Head" else Vector((0, -1, 0))
    now = (q_rig.part_world(r, target).to_3x3().normalized() @ face).normalized()
    want = (spot(x, y, z, space) - pivot).normalized()
    R = now.rotation_difference(want).to_matrix().to_4x4()
    set_world(target, Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ w)


def do_seat(s):
    """Slide Knee.s along the torso's up axis so the leg top (2.0 from the planted foot) lands on it."""
    r = rig()
    kn = r.pose.bones["Knee." + s]
    foot = q_rig.point(r, "Foot." + s)
    loc = kn.location.copy()
    kn.location = Vector((loc.x, 0.0, loc.z))
    update()
    k0 = q_rig.point(r, "Knee." + s)
    up = axes("body").col[1].normalized()
    d = k0 - foot
    # |d + y up| = 2  ->  y^2 + 2 (d.up) y + |d|^2 - 4 = 0 ; take the smallest y >= 0
    b, c = d.dot(up), d.length_squared - 4.0
    disc = b * b - c
    if disc < 0:
        STATE["log"].append("seat %s: the foot is out of reach sideways (%.2f studs off)" % (s, math.sqrt(-disc)))
        y = 0.0
    else:
        roots = [(-b - math.sqrt(disc)), (-b + math.sqrt(disc))]
        ok = [v for v in roots if v >= -1e-6]
        y = min(ok) if ok else 0.0
        if not ok:
            STATE["log"].append("seat %s: the hip is too high for the leg (needs %.2f down)" % (s, -max(roots)))
        if y > 0.8:
            STATE["log"].append("seat %s: needs %.2f up, more than the 0.8 slide: widen or lift the hips" % (s, y))
    kn.location = Vector((loc.x, max(0.0, min(0.8, y)), loc.z))
    update()


def flat_heading(m3, face=Vector((0, 0, -1))):
    f = M3.inverted() @ (m3 @ face)
    return math.degrees(math.atan2(f.x, -f.z))


def do_pivot(s, off=None):
    r = rig()
    side = "Left" if s == "L" else "Right"
    body = flat_heading(q_rig.part_world(r, "Torso").to_3x3().normalized())
    leg = flat_heading(q_rig.part_world(r, side + " Leg").to_3x3().normalized())
    if off is None:
        d = (leg - body + 45) % 90 - 45  # square block: line up to the nearest quarter turn
    else:
        d = (leg - body - off + 180) % 360 - 180
    sole = q_rig.point(r, "TRK-Sole." + s)
    # heading is measured turning right (clockwise from above); Blender's +z turn is counter-clockwise in its own view:
    # world y (Roblox up) is Blender z, and Roblox's right-turn is a negative turn about it
    R = Matrix.Translation(sole) @ Matrix.Rotation(math.radians(d), 4, M3 @ Vector((0, 1, 0))) @ Matrix.Translation(-sole)
    for n in ("PIN-Foot." + s, "Foot." + s):
        set_world(n, R @ cur_world(n))
    STATE["log"].append("pivot %s: %.1f deg (leg %.1f, body %.1f)" % (s, d, leg, body))


def do_ground(s):
    r = rig()
    low = q_rig.leg_report(r, s)["sole_low"]
    for n in ("PIN-Foot." + s, "Foot." + s):
        w = cur_world(n)
        set_world(n, Matrix.Translation((0, 0, -low)) @ w)
    STATE["log"].append("ground %s: foot raised %.3f" % (s, -low))


def bones_of(spec):
    r = rig()
    if spec == "controls":
        return [n for n in q_rig.CONTROLS if n in r.pose.bones]
    if spec == "all":
        return [n for n in q_rig.CONTROLS + q_rig.PINS if n in r.pose.bones]
    return [spec]


def fcurves_of(target):
    if STATE["obj"] is not None:
        ob = STATE["obj"]
        out = []
        for idb in (ob, getattr(ob, "data", None)):
            if idb is not None and idb.animation_data and idb.animation_data.action:
                from bpy_extras import anim_utils
                bag = anim_utils.action_get_channelbag_for_slot(idb.animation_data.action, idb.animation_data.action_slot)
                if bag:
                    out += list(bag.fcurves)
        return out
    prefix = 'pose.bones["%s"]' % target
    return [fc for fc in q_rig.channelbag(rig()).fcurves if fc.data_path.startswith(prefix)]


def do_key(spec, kind="KEYFRAME"):
    f = STATE["frame"]
    if STATE["obj"] is not None:
        ob = STATE["obj"]
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
        for fc in fcurves_of(None):
            for k in fc.keyframe_points:
                if abs(k.co[0] - f) < 1e-6:
                    k.type = kind
        return
    for b in bones_of(spec):
        q_rig.key_bone(rig(), b, f, kind)
        STATE["touched"].append(b)
    q_rig.constant_switches(rig())


def do_copy(spec, src):
    f = STATE["frame"]
    targets = bones_of(spec) if STATE["obj"] is None else [None]
    values = {}
    goto(src)
    for b in targets:
        if b is None:
            ob = STATE["obj"]
            values[b] = (ob.location.copy(), ob.rotation_euler.copy())
        else:
            pb = rig().pose.bones[b]
            values[b] = (pb.location.copy(), pb.rotation_euler.copy())
    goto(f)
    for b, (loc, rot) in values.items():
        if b is None:
            STATE["obj"].location, STATE["obj"].rotation_euler = loc, rot
            do_key(None)
        else:
            pb = rig().pose.bones[b]
            pb.location, pb.rotation_euler = loc, rot
            q_rig.key_bone(rig(), b, f)
    update()


def do_delete(spec, f0, f1):
    if STATE["obj"] is not None:
        curves = fcurves_of(None)
    else:
        names = bones_of(spec)
        if spec == "all":
            names = [pb.name for pb in rig().pose.bones]
        curves = [fc for n in names for fc in fcurves_of(n)]
    n = 0
    for fc in curves:
        for i in reversed(range(len(fc.keyframe_points))):
            if f0 - 1e-6 <= fc.keyframe_points[i].co[0] <= f1 + 1e-6:
                fc.keyframe_points.remove(fc.keyframe_points[i])
                n += 1
        fc.update()
    return n


def do_slide(target, f, n):
    for fc in fcurves_of(target):
        for k in fc.keyframe_points:
            if abs(k.co[0] - f) < 1e-6:
                k.co[0] += n
                k.handle_left[0] += n
                k.handle_right[0] += n
        fc.update()


def do_interp(kind, f0=None, f1=None):
    for fc in q_rig.channelbag(rig()).fcurves:
        for k in fc.keyframe_points:
            if f0 is None or f0 - 1e-6 <= k.co[0] <= f1 + 1e-6:
                k.interpolation = kind
        fc.update()
    q_rig.constant_switches(rig())


def do_handle(target, f, kind):
    for fc in fcurves_of(target):
        for k in fc.keyframe_points:
            if abs(k.co[0] - f) < 1e-6:
                k.handle_left_type = k.handle_right_type = kind
        fc.update()


def do_breakdown(target, factor, prev, nxt):
    r = rig()
    bpy.context.view_layer.objects.active = r
    if r.mode != "POSE":
        bpy.ops.object.mode_set(mode="POSE")
    for pb in r.pose.bones:
        pb.select = pb.name == target
    r.data.bones.active = r.data.bones[target]
    with bpy.context.temp_override(active_object=r, object=r, selected_pose_bones=[r.pose.bones[target]]):
        bpy.ops.pose.breakdown(factor=factor, prev_frame=prev, next_frame=nxt)
    update()


def run(edits):
    for raw in [e.strip() for e in edits.split(";") if e.strip()]:
        w = shlex.split(raw)
        cmd, a = w[0], w[1:]
        if cmd == "rig":
            STATE["rig"], STATE["obj"] = bpy.data.objects[a[0]], None
        elif cmd == "obj":
            STATE["obj"] = bpy.data.objects[a[0]]
        elif cmd == "frame":
            goto(int(a[0]))
        elif cmd == "move":
            do_move(a[0], a[1], float(a[2]), a[3] if len(a) > 3 else "local")
        elif cmd == "turn":
            do_turn(a[0], a[1], float(a[2]), a[3] if len(a) > 3 else "local")
        elif cmd == "place":
            do_place(a[0], float(a[1]), float(a[2]), float(a[3]), a[4] if len(a) > 4 else "world")
        elif cmd == "orient":
            do_orient(a[0], float(a[1]), float(a[2]), float(a[3]))
        elif cmd == "aim":
            do_aim(a[0], float(a[1]), float(a[2]), float(a[3]), a[4] if len(a) > 4 else "body")
        elif cmd == "value":
            tgt = STATE["obj"] if STATE["obj"] is not None else rig().pose.bones[a[0]]
            prop = "location" if a[1] == "loc" else "rotation_euler"
            v = getattr(tgt, prop).copy()
            v[AX[a[2]]] = math.radians(float(a[3])) if a[1] == "rot" else float(a[3])
            setattr(tgt, prop, v)
            update()
        elif cmd == "key":
            do_key(a[0] if a else None, a[1] if len(a) > 1 else "KEYFRAME")
        elif cmd == "copy":
            do_copy(a[0], int(a[1]))
        elif cmd == "pivot":
            do_pivot(a[0], float(a[1]) if len(a) > 1 else None)
        elif cmd == "ground":
            do_ground(a[0])
        elif cmd == "seat":
            do_seat(a[0])
        elif cmd in ("lift", "land"):
            # lift and land change frame inside (Blender re-reads the keys there), so the pose is keyed first, as an
            # animator keys the body before planting or lifting a foot
            do_key("all")
            if cmd == "lift":
                q_rig.lift(rig(), a[0], STATE["frame"])
            else:
                q_rig.land(rig(), a[0], STATE["frame"], 0.0 if len(a) > 1 and a[1] == "floor" else None)
            goto(STATE["frame"])
        elif cmd == "delete":
            STATE["log"].append("deleted %d keys" % do_delete(a[0], int(a[1]), int(a[2])))
        elif cmd == "slide":
            do_slide(a[0], int(a[1]), int(a[2]))
        elif cmd == "interp":
            do_interp(a[0], *(int(x) for x in a[1:3])) if len(a) > 1 else do_interp(a[0])
        elif cmd == "handle":
            do_handle(a[0], int(a[1]), a[2])
        elif cmd == "breakdown":
            do_breakdown(a[0], float(a[1]), int(a[2]), int(a[3]))
        elif cmd == "lens":
            cam = STATE["obj"].data
            cam.lens = (cam.sensor_height / 2) / math.tan(math.radians(float(a[0])) / 2)
            cam.keyframe_insert("lens", frame=STATE["frame"])
        else:
            raise SystemExit("q_edit: unknown edit %r" % raw)
    update()


# ------------------------------------------------------------------ the readout (reading only)
PAIRS = [("Right Arm", "Left Arm"), ("Right Arm", "Head"), ("Left Arm", "Head"), ("Right Arm", "Right Leg"), ("Right Arm", "Left Leg"),
         ("Left Arm", "Left Leg"), ("Left Arm", "Right Leg"), ("Right Leg", "Left Leg")]  # arm and torso touch at the shoulder by design (as bodycheck.py)
SIZE = {"Torso": (2, 2, 1), "Head": (1.2, 1.2, 1.2), "Right Arm": (1, 2, 1), "Left Arm": (1, 2, 1), "Right Leg": (1, 2, 1), "Left Leg": (1, 2, 1)}
GRID = [Vector((x, y, z)) for x in (-0.45, -0.15, 0.15, 0.45) for y in [i / 5 - 0.95 for i in range(11)] for z in (-0.45, -0.15, 0.15, 0.45)]


def depth(r1, a, r2, b):
    """How deep the deepest grid point of part a sits inside part b's box (studs; negative means clear)."""
    wa, wb = q_rig.part_world(r1, a), q_rig.part_world(r2, b)
    inv = wb.inverted()
    sa, sb = SIZE[a], SIZE[b]
    best = -9.0
    for g in GRID:
        p = inv @ (wa @ Vector((g.x * sa[0], g.y * sa[1] / 2, g.z * sa[2])))
        d = min(sb[0] / 2 - abs(p.x), sb[1] / 2 - abs(p.y), sb[2] / 2 - abs(p.z))
        best = max(best, d)
    return best


def rbx(v):
    return tuple(round(c, 2) for c in (M.inverted() @ v))


def heading(m3, face=Vector((0, 0, -1))):
    """Degrees turned right of facing down -z (the target's direction for the fighter), and pitch forward."""
    f = M3.inverted() @ (m3 @ face)
    return round(math.degrees(math.atan2(f.x, -f.z)), 1), round(math.degrees(math.asin(max(-1, min(1, -f.y)))), 1)


def where(r):
    """Scene places in Roblox axes (x right of the fighter, y up, z back): what the next edit is planned from."""
    t = q_rig.part_world(r, "Torso")
    out = {"hips": rbx(q_rig.point(r, "Body")), "torso_heading_pitch": heading(t.to_3x3().normalized()),
           "head_heading_pitch": heading(q_rig.part_world(r, "Head").to_3x3().normalized())}
    for s in "LR":
        out["sole_" + s] = rbx(q_rig.point(r, "TRK-Sole." + s))
    for h in ("R", "L"):
        out["hand_" + h] = rbx(q_rig.point(r, "TRK-Hand." + h))
    return out


def readout(f):
    goto(f)
    out = {"frame": f}
    for r in rigs():
        STATE["rig"] = r
        legs = {s: q_rig.leg_report(r, s) for s in "LR"}
        arms = {a: tuple(round(v, 2) for v in r.pose.bones[a].location) for a in ("Right Arm", "Left Arm")}
        worst = max(((depth(r, a, r, b), a, b) for a, b in PAIRS), key=lambda t: t[0])
        out[r.name] = {"legs": legs, "arm_slide": arms, "deepest": (round(worst[0], 3), worst[1], worst[2]), "where": where(r)}
    rs = rigs()
    if len(rs) == 2:
        best = max(((depth(rs[0], a, rs[1], b), a, b) for a in SIZE for b in SIZE), key=lambda t: t[0])
        out["between"] = (round(best[0], 3), best[1], best[2])
    return out


def flags(ro):
    msg = []
    for r in rigs():
        d = ro[r.name]
        for s, L in d["legs"].items():
            if L["sole_low"] < -0.02:
                msg.append("%s %s sole %.2f under the floor" % (r.name, s, -L["sole_low"]))
            if L["plant"] >= 1 and L["socket"] > 0.10:
                msg.append("%s %s socket error %.2f" % (r.name, s, L["socket"]))
            if L["knee_lead"] < -0.12 and L["sole_low"] < 0.4:
                msg.append("%s %s foot %.2f ahead of the knee" % (r.name, s, -L["knee_lead"]))
        if d["deepest"][0] > 0.12:
            msg.append("%s %s in %s by %.2f" % (r.name, d["deepest"][1], d["deepest"][2], d["deepest"][0]))
    if "between" in ro and ro["between"][0] > -0.1:
        msg.append("bodies within 0.1: %s/%s %.2f" % (ro["between"][1], ro["between"][2], ro["between"][0]))
    return msg


# ------------------------------------------------------------------ the look: renders
def ensure_view_cams():
    cams = {}
    for n in ("QSide", "QFront"):
        ob = bpy.data.objects.get(n)
        if ob is None:
            ob = bpy.data.objects.new(n, bpy.data.cameras.new(n))
            sc.collection.objects.link(ob)
            ob.data.type = "ORTHO"
        cams[n] = ob
    return cams


def frame_body(cam, r, kind):
    """Point an orthographic camera at a body: the side view from its right, the front view from its front."""
    body = q_rig.point(r, "Body")
    centre = body + Vector((0, 0, 0.6))
    w = (r.matrix_world @ r.pose.bones["Body"].matrix).to_3x3()
    right = w @ Vector((1, 0, 0))
    right.z = 0
    right = right.normalized() if right.length > 1e-6 else Vector((-1, 0, 0))
    front = w @ Vector((0, 0, -1))
    front.z = 0
    front = front.normalized() if front.length > 1e-6 else Vector((0, -1, 0))
    look_from = right if kind == "side" else front
    cam.location = centre + look_from * 20
    d = (centre - cam.location).normalized()
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 8.5


def render_look(frames, views, tag):
    folder = os.path.join(os.path.dirname(bpy.data.filepath), "looks")
    os.makedirs(folder, exist_ok=True)
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.render.resolution_x, sc.render.resolution_y = 400, 400
    for k in [a for a in dir(sc.render) if a.startswith("use_stamp")]:
        try:
            setattr(sc.render, k, False)
        except Exception:
            pass
    cams = ensure_view_cams()
    keep = sc.camera
    made = []
    for f in frames:
        goto(f)
        tiles = []
        for v in views:
            if v == "cam":
                if keep is None:
                    continue
                sc.camera = keep
                sc.render.resolution_x, sc.render.resolution_y = 711, 400
                path = os.path.join(folder, "%s_f%03d_cam.png" % (tag, f))
                sc.render.filepath = path
                bpy.ops.render.render(write_still=True)
                tiles.append(path)
                sc.render.resolution_x, sc.render.resolution_y = 400, 400
                continue
            for r in [x for x in rigs() if opt("--rigs") is None or x.name in opt("--rigs").split(",")]:
                cam = cams["QSide" if v == "side" else "QFront"]
                frame_body(cam, r, v)
                sc.camera = cam
                path = os.path.join(folder, "%s_f%03d_%s_%s.png" % (tag, f, r.name, v))
                sc.render.filepath = path
                bpy.ops.render.render(write_still=True)
                tiles.append(path)
        sheet = os.path.join(folder, "%s_f%03d.png" % (tag, f))
        if len(tiles) > 1:
            ins = []
            for t in tiles:
                ins += ["-i", t]
            filt = "".join("[%d:v]scale=-1:400[v%d];" % (i, i) for i in range(len(tiles))) + \
                   "".join("[v%d]" % i for i in range(len(tiles))) + "hstack=inputs=%d" % len(tiles)
            subprocess.run([FFMPEG, "-y", "-loglevel", "error"] + ins + ["-filter_complex", filt, sheet], check=False)
            for t in tiles:
                os.remove(t)
        elif tiles:
            os.replace(tiles[0], sheet)
        made.append(sheet)
    sc.camera = keep
    return made


# ------------------------------------------------------------------ main
if not rigs():
    raise SystemExit("q_edit: no q_rig armature in this file")
master = bpy.data.filepath
run(EDITS)
look = [int(x) for x in opt("--look", str(STATE["frame"])).split(",") if x != ""]
views = opt("--views", "side,front,cam").split(",")
ros = []
for f in look:
    ro = readout(f)
    ros.append(ro)
    print("READOUT", json.dumps(ro))
    for m in flags(ro):
        print("FLAG f%d: %s" % (f, m))
for line in STATE["log"]:
    print("NOTE", line)
if "--dry" not in ARGS:
    folder = os.path.dirname(master)
    stem = os.path.splitext(os.path.basename(master))[0]
    vdir = os.path.join(folder, "versions")
    os.makedirs(vdir, exist_ok=True)
    have = sorted(glob.glob(os.path.join(vdir, stem + "_v*.blend")))
    n = int(have[-1].rsplit("_v", 1)[1].split(".")[0]) + 1 if have else 1
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.wm.save_as_mainfile(filepath=master)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(vdir, "%s_v%03d.blend" % (stem, n)), copy=True)
    for old in have[:-14]:
        os.remove(old)
    tag = "v%03d" % n
else:
    tag = "dry"
sheets = render_look(look, views, tag) if views != [""] else []
for s in sheets:
    print("LOOK", s)
journal = opt("--journal", os.path.join(os.path.dirname(master), os.path.splitext(os.path.basename(master))[0] + "_journal.md"))
if "--dry" not in ARGS and EDITS:
    with open(journal, "a", encoding="utf-8") as fh:
        fh.write("- %s %s | %s | why: %s | look: %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), tag, EDITS,
                                                         opt("--why", ""), ", ".join(os.path.basename(s) for s in sheets)))
