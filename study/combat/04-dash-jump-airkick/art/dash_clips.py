"""Piece 4: the Q dash's clip, keyed by hand on the R6 rig in Blender (same route as jump_clips.py / kick_clips.py).

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/dash_clips.py -- block
  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/dash_clips.py -- spline

The owner (2026-11-27) picked "Low lunge, fists up": the body drops and leans hard forward, the guard stays up in front
of the face, the back leg pushes long, the front knee drives forward; then it rises back into the run. Timed to
Config.Dash at 60 fps: the burst holds 0.08 s and fades over 0.12 s (0.2 s), so the push lands by f4, the lunge holds
(alive, still sinking) to ~f14, then rises; the game fades the clip out over its last part into the Sprint.

Poses in the stance's terms: the LEFT shoulder and the LEFT leg lead (STANCE_TURN -12). A leg's world forward angle =
value - lean, so value = lean + world (vault Field Notes "R6 Limb Angles Under a Leaning Torso"). The body is set down
on its lower foot on every key (planted), the front leg shifted up into the hip like a bent knee.
"""
import os
import sys

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
STAGE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "block"
ART = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ART, "out")
os.makedirs(OUT, exist_ok=True)
rl, ll, body_pose = bc.right_limb, bc.left_limb, bc.body_pose
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stance_fix  # noqa: E402

# The Idle's first frame with the lead foot FLAT (owner 2026-11-27; stance_fix.py), so clips meet the new Idle.
IDLE0 = stance_fix.IDLE0


def shifted(values, px=0.0, py=0.0, pz=0.0):
    return (values[0], values[1], values[2], values[3] + px, values[4] + py, values[5] + pz)


def planted(pose):
    torso = list(pose["Torso"])
    torso[5] = 0
    pose["Torso"] = tuple(torso)
    torso[5] = bc.GROUND - bc.lowest_foot(pose)
    pose["Torso"] = tuple(torso)
    return pose


def guard(raise_by, tuck=0.0):
    """The Idle's guard (fists up in front of the face), raised by `raise_by` degrees against the lean and tucked in."""
    r, l_ = IDLE0["Right Arm"], IDLE0["Left Arm"]
    return ((r[0], r[1], r[2] + raise_by, r[3] - tuck, r[4], r[5]),
            (l_[0], l_[1], l_[2] - raise_by, l_[3] + tuck, l_[4], l_[5]))


def lunge(lean, back, front_x, back_x, up, raise_by, head, turn=bc.STANCE_TURN, tuck=0.0, rear_back=None):
    """v2 (owner on the block: "blue leg should be planted on the ground not forward, and then during the dash it the
    feet should be bent inwards towards the torso"): BOTH legs planted as shins like the approved jump crouch, each leg's
    top (knee end) forward and its foot slanting `back` degrees back in toward the body, shifted up `up` into the hips so
    the body is low. The LEFT (blue, leading) leg shifts forward `front_x`, the RIGHT a little behind `back_x` (a stride;
    measured: px moves the right foot forward and the left foot backward)."""
    arm_r, arm_l = guard(raise_by, tuck)
    pose = planted(body_pose(
        (lean, 0, turn, 0, 0, 0), (head, 0, -turn * 0.6, 0, 0, 0), arm_r, arm_l,
        shifted(rl(lean - (back if rear_back is None else rear_back), 0), px=-back_x, py=up, pz=0.05),
        shifted(ll(lean - back, 0), px=-front_x, py=up, pz=0.1),
    ))
    return both_feet_down(pose)


def sole_low(pose, leg):
    rot, pos = bc.part_transforms(pose)[leg]
    return min(bc.add(pos, bc.mat_vec(rot, (x, -1, z)))[1] for x in (-0.5, 0.5) for z in (-0.5, 0.5))


def both_feet_down(pose, adjust="Left Leg"):
    """Both soles on the floor without pulling a leg off its hip (owner v4: "they shouldnt be that much disconnected
    from the torso"): the rear (right) leg stays ON its hip, only rotated; the FRONT (left) leg slides along its own
    length (py) until its lowest corner is level with the rear foot's: up INTO the hip (a bent knee, hidden in the
    body) when the rotated rear leg reaches higher. Then the body is set down again."""
    for _ in range(16):
        other = "Right Leg" if adjust == "Left Leg" else "Left Leg"
        gap = sole_low(pose, other) - sole_low(pose, adjust)  # + = the adjusted foot is lower
        if abs(gap) < 0.01:
            break
        v = pose[adjust]
        pose[adjust] = (v[0], v[1], v[2], v[3], v[4] + gap * 0.8, v[5])
        pose = planted(pose)
    return pose


def step_pose(lean, front_back, rear_back, raise_by, head, rear_lift=0.0, front_lift=0.0, tuck=0.0, front_bend=0.0,
              rear_bend=0.0, level="Left Leg", front_out=0.1, front_fwd=0.0, rear_fwd=0.0, body=None):
    """v6: legs on their hips, ROTATED (front_back / rear_back: degrees each leg's foot trails behind, negative = the foot
    in front). A lifted leg (rear_lift / front_lift: studs drawn up into the hip = a bent knee) is in the air: the body
    stands on the other foot. With both feet down, both_feet_down levels them (the blue leg tucks into its hip).
    front_bend: the planted front leg drawn into its hip (a bent knee) so the body stays LOW while it stands on it.
    front_fwd / rear_fwd: the leg MOVED forward off its hip (studs; v8: legs in front of the torso, the brake leg
    placed forward without tilting it). Measured: px moves the right foot forward and the left foot backward."""
    arm_r, arm_l = guard(raise_by, tuck)
    pose = planted(body_pose(
        (lean, 0, bc.STANCE_TURN, 0, 0, 0), (head, 0, -bc.STANCE_TURN * 0.6, 0, 0, 0), arm_r, arm_l,
        shifted(rl(lean - rear_back, 0), px=rear_fwd, py=rear_lift + rear_bend, pz=0.05),
        shifted(ll(lean - front_back, 0), px=-front_fwd, py=front_lift + front_bend, pz=front_out),
    ))
    if rear_lift == 0 and front_lift == 0:
        pose = both_feet_down(pose, level)
    if body is not None:
        pose = body_at(pose, body, [leg for leg, lift in (("Right Leg", rear_lift), ("Left Leg", front_lift)) if lift == 0],
                       level if rear_lift == 0 and front_lift == 0 else None)
    return pose


def body_at(pose, target, planted_legs, level):
    """v8: the body's height (studs from standing, - = lower) held at `target`: the planted legs bend into (or out of)
    their hips together until it is reached, so heights flow between keys instead of jumping (shifting a leg along a
    steeply leaning torso also moves it up or down)."""
    for _ in range(20):
        diff = pose["Torso"][5] - target  # + = too high: bend more
        if abs(diff) < 0.01:
            break
        for leg in planted_legs:
            v = pose[leg]
            pose[leg] = (v[0], v[1], v[2], v[3], v[4] + diff * 0.8, v[5])
        pose = planted(pose)
        if level:
            pose = both_feet_down(pose, level)
    return pose


KEYS = [
    (1, "IDLE f0", IDLE0),
    # v6 (owner on the v5 video: "it looks as if the legs are just going back and then they just slide back in place.
    # we need some in between animations for the initial propulsion, and the landing"). The legs now STEP.
    # Propulsion: LOAD (weight drops onto the front leg, the rear foot sets behind), PUSH-OFF (the rear leg extends and
    # its foot leaves the floor as the body pitches forward), then the lunge with the rear leg trailing in the air.
    # v8 (owner on v7, with 5 references, vault VFX Reference Library "Dash"): "the start crouch looks weird, not like
    # an actual crouch. the legs should be placed forward in front of the torso, not under it. also i think the torso
    # should be tilted more forwards"; the brake: "i dont want the foot to be tilted forward, i want it still behind
    # but just placed forward on the horizontal axis". In the refs (RSB "NEW dash VFX" side view) the torso leans ~50
    # deg, the front leg sits low OUT IN FRONT of the torso, the rear leg trails long behind.
    # COIL: a real crouch, legs moved forward in front of the torso as shins (feet slanting back toward the body), body
    # folded far forward over them, guard tucked, head down.
    (5, "COIL", step_pose(38, 18, 22, 2, -18, tuck=0.2, front_fwd=0.6, rear_fwd=0.3, body=-0.75)),  # v9: "the coil is a little too much"
    # Push-off: the front leg stays out in front, the rear leg rotated far back on its hip, pushing.
    # Push-off: the front leg stays out in front, the rear leg rotated far back on its hip, pushing.
    (8, "PUSH-OFF", step_pose(50, 26, 58, 12, -20, tuck=0.15, front_fwd=0.7, body=-0.95)),
    # v13 (owner on dash-1: "i cant differentiate the dash from the landing, i see the leg planted during the leap"):
    # f12-f20 is a real FLIGHT: both feet off the floor (AIR: studs of clear floor under the lower foot, kept on every
    # frame by floor_pass), the lead knee tucked up and back under the body, the rear leg trailing long; the lead leg
    # only reaches forward at DRIVE ON and plants at SKID IN.
    (12, "LEAP", step_pose(56, 50, 72, 20, -28, rear_lift=0.1, front_lift=0.2, tuck=0.15, front_fwd=0.3)),
    (16, "FLIGHT", step_pose(60, 48, 70, 22, -30, rear_lift=0.1, front_lift=0.2, tuck=0.15, front_fwd=0.25)),
    (20, "REACH", step_pose(48, 46, 60, 20, -26, rear_lift=0.15, front_lift=0.2, tuck=0.15, front_fwd=0.6)),
    (24, "SKID IN", step_pose(18, 20, 40, 14, -14, level="Right Leg", front_out=0.0, front_fwd=1.0, body=-0.8)),
    (28, "SKID", step_pose(6, 20, 34, 10, -8, level="Right Leg", front_out=0.0, front_fwd=1.1, body=-0.68)),
    (32, "SKID END", step_pose(4, 18, 30, 8, -6, level="Right Leg", front_out=0.0, front_fwd=1.0, body=-0.6)),
    # v16 (owner: "i want the landing to be more smooth and less snappy to cleanly ease into the idle/run anim"): a
    # longer recovery after the skid, big change first and small last: RISE (f42), SETTLE (f52, 80% of the way to the
    # Idle), then the Idle at f62 (1.03 s).
    # v17 (owner on dash-2: "shorten the dash end time so the legs are able to quickly return running"): the same
    # eased recovery, tighter: RISE f38, SETTLE f44, Idle f50 (0.82 s).
    (38, "RISE", step_pose(6, 8, 16, 6, -5, level="Right Leg", front_out=0.03, front_fwd=0.5, body=-0.25)),
    (44, "SETTLE", planted(bc.blend_pose(
        step_pose(6, 8, 16, 6, -5, level="Right Leg", front_out=0.03, front_fwd=0.5, body=-0.25), IDLE0, 0.8))),
    (50, "IDLE f0", IDLE0),
]

# v13: at the flight keys the body is held LOW (BODY, studs from standing) and the legs are tucked enough that both
# feet clear the floor; floor_pass keeps that between f8 and f24 (never letting a foot sink).
BODY = {12: -0.25, 16: -0.15, 20: -0.15}
# v15 (owner on v14: "i want the blue leg ahead (horizontal wise, dont need to rotate it any angle than backwards), but
# the knee is further out than the foot"): the blue leg keeps its backward angle and is MOVED forward along the floor
# (world horizontal, not along the leaning torso, which would push it down). AHEAD: studs per flight key.
AHEAD = {12: 0.9, 16: 1.0, 20: 0.9}


def foot_x(pose, leg):
    """World forward (-Z) position of the leg's sole centre."""
    rot, pos = bc.part_transforms(pose)[leg]
    return -bc.add(pos, bc.mat_vec(rot, (0, -1, 0)))[2]


def move_ahead(pose, leg, studs):
    """Move `leg` `studs` forward along the floor: the world shift in torso space, then in the hip joint's px/py
    (measured: right px forward, left px backward; py up the torso)."""
    rot, _ = bc.part_transforms(pose)["Torso"]
    d = bc.mat_vec(bc.transpose(rot), (0, 0, -studs))  # torso space: +Y up, -Z forward
    v = pose[leg]
    px = -d[2] if leg == "Right Leg" else d[2]
    pose[leg] = (v[0], v[1], v[2], v[3] + px, v[4] + d[1], v[5])
    return pose


for _frame, _label, _pose in KEYS:
    if _frame in AHEAD:
        _before = foot_x(_pose, "Left Leg")
        move_ahead(_pose, "Left Leg", AHEAD[_frame])
        print(f"AHEAD f{_frame} blue foot moved {foot_x(_pose, 'Left Leg') - _before:.2f} forward,",
              f"ahead of orange by {foot_x(_pose, 'Left Leg') - foot_x(_pose, 'Right Leg'):.2f}")
    if _frame in BODY:
        _t = list(_pose["Torso"])
        _t[5] = BODY[_frame]
        _pose["Torso"] = tuple(_t)
        _clear = min(stance_fix._lowest(_pose, leg) for leg in ("Left Leg", "Right Leg")) - bc.GROUND
        print(f"FLIGHT f{_frame} clearance {_clear:.2f}", {leg: round(stance_fix._lowest(_pose, leg) - bc.GROUND, 2) for leg in ("Left Leg", "Right Leg")})

CLIPS = {"DashLunge": dict(loop=False, keys=KEYS)}


def flight_weight(frame):
    """0 on the floor, 1 in the flight (f12-f20), smoothstep in and out over the push-off and the reach."""
    if frame <= 8 or frame >= 24:
        return 0.0
    u = min((frame - 8) / 4, 1.0, (24 - frame) / 4)
    return u * u * (3 - 2 * u)


def open_rig():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in ("Right Arm", "Left Arm"):
        rig.pose.bones[name].rotation_mode = "QUATERNION"  # big swings: the short way round, no Euler wobble
    return scene, rig


def floor_pass(rig, bag, spec):
    """v11: on EVERY frame the body is set so the lower foot touches the floor (no floating or sinking between keys),
    keyed linear on the Torso's height (like jump_clips.height_pass, "simple")."""
    from hand_actions import curve
    scene = bpy.context.scene
    first, last = spec["keys"][0][0], spec["keys"][-1][0]
    rows = []
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        pose = {b: r6_rig.read_values(r6_rig.local_transform(rig, b)) for b in r6_rig.BONES}
        floor = planted(dict(pose))["Torso"][5]
        rows.append((frame, max(floor, floor + flight_weight(frame) * (pose["Torso"][5] - floor))))
    height = curve(bag, "Torso", "location", 2)
    height.keyframe_points.clear()
    for frame, h in rows:
        height.keyframe_points.insert(frame, h).interpolation = "LINEAR"
    height.update()


def build(rig, name, spec, interpolation):
    action, bag = new_clip(rig, name)
    memory = {}
    for frame, _label, pose in spec["keys"]:
        for bone in r6_rig.BONES:
            key_values(rig, bag, frame, bone, pose[bone], interpolation, memory)
    if interpolation == "BEZIER":
        for fc in bag.fcurves:
            for point in fc.keyframe_points:
                point.handle_left_type = point.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    if interpolation == "BEZIER":
        floor_pass(rig, bag, spec)
    first, last = spec["keys"][0][0], spec["keys"][-1][0]
    action["ht_loop"] = spec["loop"]
    action["ht_priority"] = "Action"
    action["ht_start"] = first
    action["ht_end"] = last
    action.use_fake_user = True
    return action


scene, rig = open_rig()
cameras = shots.setup(scene)
interp = "CONSTANT" if STAGE in ("block", "compare") else "BEZIER"
for name, spec in CLIPS.items():
    for frame, label, pose in spec["keys"]:
        feet = {leg: round(bc.part_foot(pose, leg)[1] - bc.GROUND, 2) for leg in ("Right Leg", "Left Leg")}
        print(f"KEY f{frame:<3} {label:<8} body {pose['Torso'][5]:6.2f}  feet up {feet}")
    action = build(rig, name, spec, interp)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    if STAGE in ("block", "compare"):
        frames = [k[0] for k in spec["keys"]]
        labels = [f"{name} f{k[0]} {k[1]}" for k in spec["keys"]]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_block",
                                           views=("side", "game", "front")))
    else:
        first, last = spec["keys"][0][0], spec["keys"][-1][0]
        frames = list(range(first, last + 1, 2))
        if frames[-1] != last:
            frames.append(last)
        labels = [f"{name} f{f}" for f in frames]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_spline",
                                           views=("side", "game")))
if STAGE != "compare":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ART, "dash_clips.blend"))
print("SAVED dash_clips.blend stage", STAGE)
