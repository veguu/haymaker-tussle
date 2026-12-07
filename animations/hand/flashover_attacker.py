"""InfUlt (Flashover), the ATTACKER, keyed by hand in Blender (Eclipse dropped 2026-12-06; no copied clip).

The plan: design/kits/flashover_restage_plan.md, "Build 6 plan: teleport and gut punch" and "The thrown body". Beats at 60 fps:
the lit stance 0..18, GO 18 (he vanishes), hidden until 41, reappears low and coiled at 41, the fist rises from the hip into
the target's stomach and lands at HIT 47 (about 2.3 studs above the floor), buried and alive through the sink-in to BOOM 101,
RELEASE 119 (the target leaves), the follow-through held with the fist out to END 176 (the One Piece shot: the puncher holds).

References, read before posing: the owner's "blue punch" (Sorcerer Battlegrounds Yuji, YSf3yNcJFyA 20.2-22.2 s): bent forward
and low, head down at the target's chest, fist in the stomach, the other arm low by the hip, legs wide; Type Soul Suzumebachi
(PIiyWgQVqko 26.4 s) for the vanish-and-reappear timing; the owner's P1 cross punch (X1SlPWUjW3k) for the counter-pull of the off
arm. The actor: the Inferno fighter at full power, calm and certain, one blow meant to finish; no wasted motion before it, all
weight driven up through the target after it.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/flashover_attacker.py -- block|spline|video

Torso space: +X his right, +Y up, -Z forward. Pose terms are punch_clip's (lean, bank, turn, fwd, side, fist, left, head).
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion_checks  # noqa: E402
import punch_clip as P  # noqa: E402
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

bc = P.bc
STAGE = P.STAGE
CLIP = "InfUlt"
GO, APPEAR, HIT, BOOM, RELEASE, WIDE, END = 18, 41, 47, 101, 119, 143, 176
SWITCH = 30  # hidden frame where the feet change from the stance to the punch's split (the body is not shown 18..41)

# ---- the feet after the reappear (build 2): a moderate split, the body kept over its feet. Build 1 lowered the whole body
# to reach a 2.3-stud fist (feet 1.4 out, 38-degree lean): torso and legs made one falling 40-degree plank, thrown away.
# Now the front (left) foot sits just outside and behind its hip, the rear foot back and out; the hips drop about 0.2 and
# the arm's dig takes the fist down. Root space (x right, z back); the angle turns the toes out.
SPLIT = {"Left Leg": ((-1.05, 0.20), 10), "Right Leg": ((1.15, 1.10), -24)}


class SplitFeet(P.Feet):
    def __init__(self):
        self.placers = {leg: bc.ArmPlacer(leg) for leg in ("Right Leg", "Left Leg")}
        self.spot = {leg: spot for leg, (spot, _) in SPLIT.items()}
        self.side = {leg: (math.cos(math.radians(a)), 0.0, math.sin(math.radians(a))) for leg, (_, a) in SPLIT.items()}
        self.guard_gap = 0.0

    def plant_level(self, torso, reach=12.0):
        """On this wide stance the levelling tilt has two answers (about 0 and about 29 degrees of bank) and the shared
        bisection jumped between them on single frames (the fist leapt 0.88 studs). Search only within 12 degrees, and
        take the tilt nearest level among the best."""
        def gap(tilt):
            return self.plant((torso[0], torso[1] + tilt, torso[2], torso[3], torso[4], 0))
        prev = getattr(self, "prev", None)
        # frame to frame the tilt follows the last one (within 3 degrees), so it can never hop to another answer
        grid = [i * 0.5 for i in range(-24, 25)] if prev is None else [prev + i * 0.1 for i in range(-30, 31)]
        best = min((abs(gap(t)[1]) + 0.002 * abs(t), t) for t in grid)
        lo, hi = best[1] - 0.1, best[1] + 0.1
        for _ in range(20):
            a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if abs(gap(a)[1]) + 0.002 * abs(a) < abs(gap(b)[1]) + 0.002 * abs(b):
                hi = b
            else:
                lo = a
        if prev is not None:
            self.prev = (lo + hi) / 2
        pose, g = gap((lo + hi) / 2)
        return pose, abs(g)


STANCE = P.GUARD
LIT = dict(STANCE, lean=8, turn=-16, fist=("guard", (0.02, 0.10, 0.06)), head=(2, 10))      # looks at the lit fist
GO_DIP = dict(STANCE, lean=13, turn=-20, fwd=0.08, fist=("guard", (0.0, 0.0, 0.14)), head=(-2, 12))  # sinks to go
COIL = dict(lean=18, bank=6, turn=-40, fwd=0.12, side=0.08,
            fist=(18, -62, 0.95), left=(0.05, 0.15, -0.05), head=(16, 32))                 # fist at the hip, guard up
CONTACT = dict(lean=24, bank=3, turn=20, fwd=0.34, side=-0.04,
               fist=(-4, -17, 1.32), left=("aim", 28, -68, 0.95), head=(18, -14))          # dug in under the ribs
PRESS = dict(CONTACT, lean=25.5, turn=22, fwd=0.37, fist=(-4, -16, 1.37), head=(21, -16))
# the hold: the fist stays buried where the press leaves it (the target is held on it); the life is in the lean, the chest's
# small turns, the head and the off arm, never in the fist
DRIVE1 = dict(PRESS, lean=26.5, turn=21, fwd=0.38, fist=(-4, -16, 1.36), head=(24, -12))         # the weight keeps going in
DRIVE2 = dict(PRESS, lean=27, turn=23, fwd=0.39, fist=(-4, -16, 1.36), left=("aim", 32, -64, 0.95), head=(26, -18))
LOAD = dict(PRESS, lean=27.5, turn=22, fwd=0.40, fist=(-4, -16, 1.35), head=(28, -14))           # the heat builds: he leans on it
FLINCH = dict(LOAD, lean=25, turn=23, fwd=0.38, bank=5, fist=(-4, -15, 1.37), head=(15, -19))    # the boom: shoulders jolt up
THROUGH = dict(lean=21, bank=2, turn=32, fwd=0.30, side=-0.05,
               fist=(-2, 18, 1.45), left=("aim", 36, -58, 0.95), head=(4, -22))             # the fist carries on up
SETTLE = dict(THROUGH, lean=20, turn=31, fwd=0.28, fist=(-1, 15, 1.43), head=(-1, -20))        # watches the throw
LAST = dict(THROUGH, lean=18.5, turn=31, fwd=0.27, fist=(1, 13, 1.41), left=("aim", 33, -54, 0.93), head=(-7, -12))

POSES = [
    (0, "STANCE", STANCE), (10, "LIT", LIT), (GO, "GO", GO_DIP),
    (APPEAR, "COIL (reappears)", COIL),
    (HIT, "CONTACT", CONTACT), (51, "PRESS", PRESS), (66, "DRIVE", DRIVE1), (84, "DRIVE", DRIVE2), (98, "LOAD", LOAD),
    (104, "FLINCH (boom)", FLINCH), (116, "LOAD", dict(LOAD, head=(26, -15))),
    (RELEASE, "RELEASE", dict(LOAD, lean=26.5, head=(24, -16))), (131, "THROUGH", THROUGH), (WIDE + 8, "SETTLE", SETTLE),
    (163, "WATCHES", dict(SETTLE, lean=19, turn=30, fist=(0, 14, 1.42), left=("aim", 35, -56, 0.94), head=(-5, -16))),
    (END, "HOLDS", LAST),
]
# the strike: one breakdown, the fist ON the straight line from the coil to the contact (the plan: forward and up, no swing out)
DRIVES = [dict(frame=44, a=APPEAR, b=HIT, share=0.20, name="DRIVE"), dict(frame=46, a=APPEAR, b=HIT, share=0.60, name="DRIVE")]
# shares 0.2 and 0.6: the fist gathers speed and is fastest INTO the contact (0.35/0.78 gave 0.49, 0.25, 0.47: a hitch)


def feet_for(frame):
    return FEET_A if frame <= SWITCH else FEET_B


def solve():
    placers = {name: bc.ArmPlacer(name) for name in ("Right Arm", "Left Arm")}
    specs = {f: s for f, _, s in POSES}
    solved, hovers = {}, {}
    for frame, _n, spec in POSES:
        pose, hovers[frame] = feet_for(frame).plant_level(P.torso_values(spec))
        solved[frame] = P.arms_and_head(pose, spec, placers)
    for d in DRIVES:
        a, b, share = specs[d["a"]], specs[d["b"]], d["share"]
        mixed = {k: a[k] + (b[k] - a[k]) * share for k in P.BODY_KEYS}
        mixed["left"] = b["left"] if share >= 0.5 else a["left"]
        mixed["head"] = tuple(a["head"][i] + (b["head"][i] - a["head"][i]) * share for i in range(2))
        mixed["fist"] = (None,)
        pose, hovers[d["frame"]] = feet_for(d["frame"]).plant_level(P.torso_values(mixed))
        (p0, d0), (p1, d1) = P.fist_tip(solved[d["a"]]), P.fist_tip(solved[d["b"]])
        arm = {"Right Arm": bc.ArmPlacer("Right Arm"), "Left Arm": placers["Left Arm"]}
        solved[d["frame"]] = P.arms_and_head(pose, mixed, arm, tip=(bc.lerp(p0, p1, share), bc.lerp(d0, d1, share)))
    return solved, hovers


FEET_A = P.Feet(P.torso_values(P.GUARD))
FEET_B = SplitFeet()


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in ("Right Arm", "Left Arm"):
        rig.pose.bones[name].rotation_mode = "QUATERNION"
    cameras = shots.setup(scene)
    solved, hovers = solve()
    action, bag = new_clip(rig, CLIP)
    memory = {}
    for frame in sorted(solved):
        for bone in r6_rig.BONES:
            key_values(rig, bag, frame, bone, solved[frame][bone], "CONSTANT", memory)
    action["ht_loop"] = False
    action["ht_priority"] = "Action4"
    action["ht_strike_frame"], action["ht_windup_end"], action["ht_hold_end"] = HIT, APPEAR, BOOM
    action["ht_start"], action["ht_end"] = 0, END
    scene.frame_start, scene.frame_end = 0, END
    print("HOVER at the keys:", {f: round(h, 3) for f, h in sorted(hovers.items())})
    for frame in sorted(solved):
        tip, _ = P.fist_tip(solved[frame])
        print(f"KEY f{frame:<3} fist right {tip[0]:5.2f} up {tip[1] + 3:5.2f} forward {-tip[2]:5.2f}")
    names = {f: n for f, n, _ in POSES}
    for d in DRIVES:
        names[d["frame"]] = d["name"]
    if STAGE == "block":
        keys = [f for f in sorted(names) if not (GO < f < APPEAR)]
        print("SHEET", shots.contact_sheet(scene, cameras, keys, [f"f{f} {names[f]}" for f in keys], P.OUT,
                                           "flashover_attacker_block", views=("game", "side", "front")))
    else:
        for fc in bag.fcurves:
            for pt in fc.keyframe_points:
                pt.interpolation = "BEZIER"
                pt.handle_left_type = pt.handle_right_type = "AUTO_CLAMPED"
            fc.update()
        baked, worst, hov = [], 0.0, {}
        FEET_B.prev = 0.0
        for frame in range(0, END + 1):
            scene.frame_set(frame)
            torso = r6_rig.read_values(r6_rig.local_transform(rig, "Torso"))
            pose, hover = feet_for(frame).plant_level(torso)
            if not (GO < frame < APPEAR):
                worst = max(worst, hover)
                hov[frame] = hover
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
        print(f"HOVER worst over every shown frame: {worst:.3f} studs")
        print("HOVER over 0.06:", {f: round(h, 2) for f, h in hov.items() if h > 0.06})
        motion_checks.run()
        if STAGE == "spline":
            near = list(range(HIT - 6, HIT + 5))
            rest = [f for f in list(range(0, GO + 1, 3)) + list(range(HIT + 6, END + 1, 4))] + [END]
            for name, part in (("flashover_attacker_contact", near), ("flashover_attacker_rest", rest)):
                print("SHEET", shots.contact_sheet(scene, cameras, part,
                                                   [f"f{f}" + (" HIT" if f == HIT else "") for f in part], P.OUT, name,
                                                   views=("game", "side", "front")))
        if STAGE == "video":
            print("VIDEO", shots.render_mp4(cameras["side"], os.path.join(P.OUT, CLIP + "_side_realspeed.mp4"), 0, END, fps=60))
            print("VIDEO", shots.render_mp4(cameras["game"], os.path.join(P.OUT, CLIP + "_game_realspeed.mp4"), 0, END, fps=60))
    scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(r6_rig.HERE, "flashover_attacker.blend"))
    print("SAVED flashover_attacker.blend stage", STAGE)


main()
