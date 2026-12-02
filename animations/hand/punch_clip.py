"""The shared maker for hand-keyed right-arm clips on the Guard stance: straight_right.py's method (itself the
approved JabRight's), with the poses left to the clip's own file. A clip file is then only its poses:

    import punch_clip
    punch_clip.make("BoxHook", POSES, windup_end=9, strike=12, hold_end=21, drives=[...])

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/<clip>.py -- block|spline|video

A pose, in an animator's terms (torso space: +X the character's right, +Y up, -Z forward):
  lean  degrees the torso tips forward        bank  degrees it tips to its right
  turn  degrees it turns (+ = right shoulder forward)
  fwd, side  studs the hips travel forward / to the right over the planted feet
  fist  the RIGHT fist: ("guard", (right, up, back)) = its guard place plus an offset, or
        (sweep, lift, reach): aimed `sweep` degrees out to its own side of straight ahead (negative = across
        the body) and `lift` degrees above level, IN THE WORLD, the arm's centre `reach` studs from the shoulder
  left  the LEFT fist: (right, up, back) offset from its guard place, or ("aim", sweep, lift, reach) like `fist`
  head  (nod, + down; turn, + to its left) relative to the torso
  blade (optional, weapon kits) (sweep, lift): the way the weapon points IN THE WORLD, as for `fist`; the arm is
        rolled so its own forward side faces as near that as it can (the weapon stands square to the arm)

drives: breakdown frames made from two keyed poses, e.g. dict(frame=11, a=10, b=12, share=0.3, bulge=(0, 0, 0)):
the body `share` of the way from pose a to pose b, the right fist's END on the straight line between its two
places plus `bulge` (root space studs: right, up, back), which is how a hook or an uppercut gets its arc.

Left-handed clips are made by mirroring a finished clip (mirror_clips.py), never keyed here.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion_checks  # noqa: E402
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
STAGE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "block"
OUT = os.path.join(r6_rig.HERE, "out")
HIP = bc.HIP
GUARD = dict(lean=7, bank=0, turn=-12, fwd=0, side=0, fist=("guard", (0, 0, 0)), left=(0, 0, 0), head=(-4.1, 8.25))
# The Guard clip's first frame, not the bare constant: the idle rides a bounce, so they differ by 0.04 studs.
GUARD_ARMS = bc.idle_arms(0)
BODY_KEYS = ("lean", "bank", "turn", "fwd", "side")


def torso_values(spec):
    return (spec["lean"], -spec["bank"], spec["turn"], -spec["side"], -spec["fwd"], 0)


def corners_low(pose, leg):
    rot, pos = bc.part_transforms(pose)[leg]
    return min(bc.add(pos, bc.mat_vec(rot, (x, -1, z)))[1] for x in (-0.5, 0.5) for z in (-0.5, 0.5))


class Feet:
    """Plants the rigid legs: each sole's CENTRE stays over one spot on the floor and the foot keeps pointing
    the same way in the world; the sole only rocks. The body is then set down so the lower foot touches."""

    def __init__(self, guard_torso):
        pose = {"Torso": guard_torso}
        self.placers = {leg: bc.ArmPlacer(leg) for leg in ("Right Leg", "Left Leg")}
        bc.lock_feet(pose, bc.STANCE_FEET, self.placers)
        parts = bc.part_transforms(pose)
        self.spot, self.side = {}, {}
        for leg in self.placers:
            rot, pos = parts[leg]
            sole = bc.add(pos, bc.mat_vec(rot, (0, -1, 0)))
            self.spot[leg] = (sole[0], sole[2])
            self.side[leg] = bc.mat_vec(rot, (1, 0, 0))
        self.guard_gap = self.plant(guard_torso)[1]

    def plant(self, torso):
        pose = {"Torso": tuple(torso[:5]) + (0,)}
        rot, pos = bc.part_transforms(pose)["Torso"]
        back = bc.transpose(rot)
        for leg, placer in self.placers.items():
            top = bc.add(pos, bc.mat_vec(rot, HIP[leg]))
            dx, dz = self.spot[leg][0] - top[0], self.spot[leg][1] - top[2]
            down = math.sqrt(max(bc.LEG_LENGTH ** 2 - dx * dx - dz * dz, 1e-9))
            direction = bc.mat_vec(back, bc.norm((dx, -down, dz)))
            placer.side = bc.mat_vec(back, self.side[leg])
            pose[leg] = placer.pose(bc.add(HIP[leg], direction, bc.LEG_LENGTH / 2), direction)
        lows = {leg: corners_low(pose, leg) for leg in self.placers}
        pose["Torso"] = tuple(torso[:5]) + (bc.GROUND - min(lows.values()),)
        return pose, lows["Right Leg"] - lows["Left Leg"]

    def plant_level(self, torso, reach=30.0):
        """plant(), with the hips tilted (the torso's bank) until both feet touch the floor as in Stance."""
        def gap(tilt):
            return self.plant((torso[0], torso[1] + tilt, torso[2], torso[3], torso[4], 0))

        base = getattr(self, "guard_gap", 0.0)
        pose, g0 = gap(0.0)
        if abs(g0 - base) < 1e-5:
            return pose, 0.0
        lo, hi = -reach, reach
        g_lo, g_hi = gap(lo)[1] - base, gap(hi)[1] - base
        if g_lo * g_hi > 0:
            best = min((abs(gap(t)[1] - base), t) for t in [i / 30 * reach for i in range(-30, 31)])
            pose, g = gap(best[1])
            return pose, abs(g - base)
        for _ in range(48):
            mid = (lo + hi) / 2
            g_mid = gap(mid)[1] - base
            if g_lo * g_mid <= 0:
                hi, g_hi = mid, g_mid
            else:
                lo, g_lo = mid, g_mid
        pose, g = gap((lo + hi) / 2)
        return pose, abs(g - base)


def arms_and_head(pose, spec, placers, tip=None):
    rot, pos = bc.part_transforms({"Torso": pose["Torso"]})["Torso"]
    back = bc.transpose(rot)
    fist = spec["fist"]
    if tip:
        point, way = tip
        way = bc.norm(way)
        centre_world = bc.add(point, way, -1)
        centre = bc.mat_vec(back, tuple(centre_world[i] - pos[i] for i in range(3)))
        direction = bc.mat_vec(back, way)
    elif fist[0] == "guard":
        placers["Right Arm"].side = (1, 0, 0)
        centre, direction = GUARD_ARMS["Right Arm"]
        centre = bc.add(centre, fist[1])
    else:
        sweep, lift, reach = fist
        direction = bc.mat_vec(back, bc.aim(1, sweep, lift))
        centre = bc.add(bc.SHOULDER["Right Arm"], direction, reach)
    if spec.get("blade"):
        # Roll: the weapon points along the arm part's own forward (-back). back = side x up, so side = up x back.
        blade = bc.mat_vec(back, bc.aim(1, spec["blade"][0], spec["blade"][1]))
        up = tuple(-c for c in bc.norm(direction))
        placers["Right Arm"].side = bc.cross(up, tuple(-c for c in blade))
    pose["Right Arm"] = placers["Right Arm"].pose(centre, direction)
    left = spec["left"]
    if left[0] == "aim":
        _, sweep, lift, reach = left
        left_direction = bc.mat_vec(back, bc.aim(-1, sweep, lift))
        left_centre = bc.add(bc.SHOULDER["Left Arm"], left_direction, reach)
    else:
        placers["Left Arm"].side = (1, 0, 0)
        left_centre, left_direction = GUARD_ARMS["Left Arm"]
        left_centre = bc.add(left_centre, left)
    pose["Left Arm"] = placers["Left Arm"].pose(left_centre, left_direction)
    pose["Head"] = (spec["head"][0], 0, spec["head"][1], 0, 0, 0)
    return pose


def fist_tip(pose):
    rot, pos = bc.part_transforms(pose)["Right Arm"]
    return bc.add(pos, bc.mat_vec(rot, (0, -1, 0))), bc.mat_vec(rot, (0, -1, 0))


def solve_all(poses, drives):
    feet = Feet(torso_values(GUARD))
    placers = {name: bc.ArmPlacer(name) for name in ("Right Arm", "Left Arm")}
    specs = {frame: spec for frame, _name, spec in poses}
    solved, hovers = {}, {}
    for frame, _name, spec in poses:
        pose, hovers[frame] = feet.plant_level(torso_values(spec))
        solved[frame] = arms_and_head(pose, spec, placers)
    for drive in drives:
        a, b, share = specs[drive["a"]], specs[drive["b"]], drive["share"]
        mixed = {key: a[key] + (b[key] - a[key]) * share for key in BODY_KEYS}
        if a["left"][0] != "aim" and b["left"][0] != "aim":
            mixed["left"] = bc.lerp(a["left"], b["left"], share)
        elif a["left"][0] == "aim" and b["left"][0] == "aim":
            mixed["left"] = ("aim",) + tuple(a["left"][i] + (b["left"][i] - a["left"][i]) * share for i in (1, 2, 3))
        else:
            mixed["left"] = b["left"] if share >= 0.5 else a["left"]
        mixed["head"] = tuple(a["head"][i] + (b["head"][i] - a["head"][i]) * share for i in range(2))
        mixed["fist"] = (None,)
        if a.get("blade") and b.get("blade"):
            mixed["blade"] = tuple(a["blade"][i] + (b["blade"][i] - a["blade"][i]) * share for i in range(2))
        pose, hovers[drive["frame"]] = feet.plant_level(torso_values(mixed))
        (p0, d0), (p1, d1) = fist_tip(solved[drive["a"]]), fist_tip(solved[drive["b"]])
        point = bc.add(bc.lerp(p0, p1, share), drive.get("bulge", (0, 0, 0)))
        way = drive.get("way") or bc.lerp(d0, d1, share)
        arm = {"Right Arm": bc.ArmPlacer("Right Arm"), "Left Arm": placers["Left Arm"]}
        arm["Right Arm"].side = placers["Right Arm"].side
        if drive.get("blade"):
            mixed["blade"] = drive["blade"]
        solved[drive["frame"]] = arms_and_head(pose, mixed, arm, tip=(point, way))
    return solved, hovers, feet


def add_weapon(rig, name, grip):
    """A stand-in for the kit's weapon in the check renders: design/kits/out/export/<name>.glb, its handle
    (`grip` studs up the model) in the right hand, pointing along the arm's own forward with the edge down.
    The game welds the real MeshPart the same way. Never exported: the clips only move the arm."""
    path = os.path.join(r6_rig.HERE, "..", "..", "design", "kits", "out", "export", name + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.normpath(path))
    weapon = [ob for ob in bpy.data.objects if ob not in before and ob.type == "MESH"][0]
    body = bpy.data.objects[r6_rig.BODY_NAME]
    group = body.vertex_groups["Right Arm"].index
    points = [body.matrix_world @ v.co for v in body.data.vertices
              if any(g.group == group and g.weight > 0.5 for g in v.groups)]
    cx = sum(p.x for p in points) / len(points)
    cy = sum(p.y for p in points) / len(points)
    hand_z = min(p.z for p in points) + 0.3
    from mathutils import Matrix
    turn = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # model +Z -> forward (-Y), model -Y (edge) -> down
    weapon.parent = rig
    weapon.parent_type = "BONE"
    weapon.parent_bone = "Right Arm"
    bpy.context.view_layer.update()
    weapon.matrix_world = Matrix.Translation((cx, cy, hand_z)) @ turn @ Matrix.Translation((0, 0, -grip))
    return weapon


def make(clip, poses, windup_end, strike, hold_end, drives=(), sheet=None, expect_fail=(), loop=False,
         priority="Action2", views=("game", "side", "front"), weapon=None, grip=0.6):
    """Builds the clip at this run's stage and saves animations/hand/<sheet>.blend. Returns the checks' verdict
    (None at the block stage)."""
    sheet = sheet or clip.lower()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in ("Right Arm", "Left Arm"):
        rig.pose.bones[name].rotation_mode = "QUATERNION"
    cameras = shots.setup(scene)
    held = add_weapon(rig, weapon, grip) if weapon else None

    solved, hovers, feet = solve_all(poses, drives)
    action, bag = new_clip(rig, clip)
    memory = {}
    for frame in sorted(solved):
        for bone in r6_rig.BONES:
            key_values(rig, bag, frame, bone, solved[frame][bone], "CONSTANT", memory)
    first, last = poses[0][0], poses[-1][0]
    action["ht_loop"] = loop
    action["ht_priority"] = priority
    if strike is not None:
        action["ht_strike_frame"] = strike
        action["ht_windup_end"] = windup_end
        action["ht_hold_end"] = hold_end
    action["ht_start"] = first
    action["ht_end"] = last
    scene.frame_start, scene.frame_end = first, last
    print("HOVER of the higher foot at the keys:", {f: round(h, 3) for f, h in sorted(hovers.items())})
    for frame in sorted(solved):
        tip, _ = fist_tip(solved[frame])
        print(f"KEY f{frame:<3} fist right {tip[0]:5.2f} up {tip[1] + 3:5.2f} forward {-tip[2]:5.2f}")

    names = {frame: name for frame, name, _ in poses}
    for drive in drives:
        names[drive["frame"]] = drive.get("name", "DRIVE")
    keys = sorted(names)
    verdict = None
    if STAGE == "block":
        labels = [f"f{frame} {names[frame]}" for frame in keys]
        print("SHEET", shots.contact_sheet(scene, cameras, keys, labels, OUT, sheet + "_block", views=views))
    else:
        for fc in bag.fcurves:
            for point in fc.keyframe_points:
                point.interpolation = "BEZIER"
                point.handle_left_type = point.handle_right_type = "AUTO_CLAMPED"
            fc.update()
        baked, worst = [], 0.0
        for frame in range(first, last + 1):
            scene.frame_set(frame)
            torso = r6_rig.read_values(r6_rig.local_transform(rig, "Torso"))
            pose, hover = feet.plant_level(torso)
            worst = max(worst, hover)
            baked.append((frame, pose))
        for fc in list(bag.fcurves):
            if '"Right Leg"' in fc.data_path or '"Left Leg"' in fc.data_path:
                bag.fcurves.remove(fc)
        height = curve(bag, "Torso", "location", 2)
        height.keyframe_points.clear()
        shift = curve(bag, "Torso", "rotation_euler", 1)
        shift.keyframe_points.clear()
        memory = {}
        for frame, pose in baked:
            height.keyframe_points.insert(frame, pose["Torso"][5]).interpolation = "LINEAR"
            shift.keyframe_points.insert(frame, math.radians(pose["Torso"][1])).interpolation = "LINEAR"
            for leg in ("Right Leg", "Left Leg"):
                key_values(rig, bag, frame, leg, pose[leg], "LINEAR", memory)
        height.update()
        shift.update()
        print(f"HOVER worst over every frame: {worst:.3f} studs")
        if strike is not None:
            if held:
                held.hide_viewport = True  # the checks' rays are about the body
            _result, verdict = motion_checks.run()
            if held:
                held.hide_viewport = False
            for name, ok in verdict.items():
                if not ok and any(part in name for part in expect_fail):
                    print("  (expected for this clip)  ", name)
        if STAGE == "spline":
            if strike is not None:
                near = list(range(strike - 4, strike + 4))
                rest = [f for f in range(first + 1, last + 1, 2) if f not in near]
                if last not in rest:
                    rest.append(last)
                parts = ((sheet + "_contact", near), (sheet + "_rest", rest))
            else:
                parts = ((sheet + "_all", list(range(first, last + 1, max(1, (last - first) // 12)))),)
            for name, part in parts:
                labels = [f"f{frame}" + (" HIT" if frame == strike else "") for frame in part]
                print("SHEET", shots.contact_sheet(scene, cameras, part, labels, OUT, name, views=views))
        if STAGE == "video":
            print("VIDEO", shots.render_mp4(cameras["game"], os.path.join(OUT, clip + "_game_realspeed.mp4"),
                                             first - 30, last + 30, fps=60))
            print("VIDEO", shots.render_mp4(cameras["side"], os.path.join(OUT, clip + "_side_quarterspeed.mp4"),
                                             first - 8, last + 8, fps=15))
    scene.frame_set(first)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(r6_rig.HERE, sheet + ".blend"))
    print("SAVED", sheet + ".blend", "stage", STAGE)
    return verdict
