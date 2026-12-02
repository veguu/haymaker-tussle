"""Piece 4: the jump's three clips, keyed by hand on the R6 rig in Blender (Blender Mastery 1's route).

  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/jump_clips.py -- block
  blender.exe -b --factory-startup --python-exit-code 1 --python study/combat/04-dash-jump-airkick/art/jump_clips.py -- spline

The owner (2026-11-26): "Follow the old ones, improved". So the key poses start from the old game's script-made
Leap and Land (animations/build_clips.py bake_leap / bake_land), written in an animator's terms with its limb helpers,
then KEYED on the rig here and timed to the new bounce (about 0.5 s in the air):

  JumpUp   (0.32 s, Action):  push-off compression -> spring and stretch -> settle -> the air pose
  JumpAir  (0.8 s loop, Action): the air pose swaying (never frozen), between two waves of the old air(wave)
  JumpLand (0.37 s, Action):  weight down on touchdown -> up a little past level -> the Idle clip's first frame

The body leaves the ground the moment Space is pressed (an impulse), so JumpUp starts already compressed: there is no
squat on the ground first (that would delay the jump). Air poses keep the torso at height 0 (the root flies; an offset
would make the body lag it). Writes art/jump_clips.blend and contact sheets in art/out/.
"""
import os
import sys

import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import curve, key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
STAGE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "block"
ART = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ART, "out")
os.makedirs(OUT, exist_ok=True)
rl, ll, body_pose = bc.right_limb, bc.left_limb, bc.body_pose


def arms(out, forward=0.0):
    return rl(forward, out), ll(forward, out)


def planted(pose):
    """Sets the body down so the lower foot touches the floor (the old bake_leap's planted())."""
    torso = list(pose["Torso"])
    torso[5] = 0
    pose["Torso"] = tuple(torso)
    torso[5] = bc.GROUND - bc.lowest_foot(pose)
    pose["Torso"] = tuple(torso)
    return pose


def airborne(pose):
    torso = list(pose["Torso"])
    torso[5] = 0
    pose["Torso"] = tuple(torso)
    return pose


# ---- Key poses. Torso: (lean +forward, bank, turn, x, y, height). Limbs: (forward swing, out).
# Push-off: the old squat, body folded forward, arms back and out (improved: arms further back for the throw).
r, l_ = arms(24, -18)
PUSH = airborne(body_pose((26, 0, -4, 0, 0, 0), (-16, 0, 2, 0, 0, 0), r, l_, rl(44, 22), ll(44, 22)))
# Spring: the old stretch, body long and leaning back a touch, arms thrown up-forward with it (improved: a bigger
# arm throw so the whole body reads the jump), legs straight down.
r, l_ = arms(22, 38)
SPRING = airborne(body_pose((-10, 0, 2, 0, 0, 0), (12, 0, 0, 0, 0, 0), r, l_, rl(-12, 4), ll(-8, 4)))
r, l_ = arms(26, 8)
SETTLE = airborne(body_pose((2, 0, 0, 0, 0, 0), (2, 0, 0, 0, 0, 0), r, l_, rl(16, 7), ll(30, 7)))


def air(wave):
    r_, l2 = arms(26 + 4 * wave, 4 + 5 * wave)
    return airborne(body_pose(
        (6 + 2 * wave, 1.5 * wave, 3 * wave, 0, 0, 0), (-2, 0, -2 * wave, 0, 0, 0),
        r_, l2, rl(26 - 12 * wave, 8), ll(44 + 12 * wave, 8),
    ))


# Landing: the old squat (weight straight down into a wide stance), then up a little past level, then the Idle.
# Improved (block review): the old squat's legs left the front foot hanging ~45 deg forward in the air. A leg (and an arm)
# points forward in the WORLD by (its value - the torso lean): measured with build_clips.part_transforms 2026-11-27 (lean
# 30, value 0 -> 30 deg BACK). So the front leg is lean + A and the rear lean - A: both soles on the floor, the hips drop
# between them. (Until 2026-11-27 this file had the sign backwards: legs meant to tuck forward swung BEHIND the body.)


def split(lean, a, out_front=8, out_rear=10):
    return rl(lean + a, out_front), ll(lean - a, out_rear)


LAND = planted(body_pose(
    (24, 2, bc.STANCE_TURN, 0, 0, 0), (-14, 0, 8, 0, 0, 0), rl(30, 50), ll(30, 50), *split(24, 28),
))
# The impact goes on a frame deeper (improved: the weight keeps sinking a moment, alive, not a frozen hold).
DEEPER = planted(body_pose(
    (28, 3, bc.STANCE_TURN, 0, 0, 0), (-17, 0, 9, 0, 0, 0), rl(34, 42), ll(34, 42), *split(28, 32),
))
UP = bc.base_stance()
UP["Head"] = (-bc.STANCE_DIP * 0.5, 0, -bc.STANCE_TURN * 0.7, 0, 0, 0)
UP["Right Arm"] = rl(95, 12)
UP["Left Arm"] = ll(112, 12)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stance_fix  # noqa: E402

# The Idle's first frame with the lead foot FLAT (owner 2026-11-27; stance_fix.py), so clips meet the new Idle.
IDLE0 = stance_fix.IDLE0

# The owner on the first video: "Fix the foot slide first". The front (right) foot no longer slides 1.4 studs back to the
# stance: the body rises on the left leg while the right foot LIFTS (f8: its leg 30 deg forward in the world, the left
# 18 deg back, so the right sole is ~0.17 studs up), then PLACES it under the body in the stance (f12).
LIFT = planted(body_pose(
    (16, 1, bc.STANCE_TURN, 0, 0, 0), (-8, 0, 6, 0, 0, 0), rl(40, 30), ll(42, 30), rl(16 + 30, 8), ll(16 - 18, 10),
))
PLACE = bc.base_stance()
PLACE["Head"] = (-6, 0, 7, 0, 0, 0)
PLACE["Right Arm"] = rl(80, 14)
PLACE["Left Arm"] = ll(95, 14)

# The owner on anim-1 (2026-11-27): "looks less like a jump and moreso like a freefall animation ... the body should spring
# up, especially the legs ... [arms] a vertical change rather than rotating/ going out horizontally, and also the arms
# should change depending on where you are in the jump instead of being static". So ONE clip, JumpArc, scrubbed by the
# game from the body's vertical speed (phase 0 = take-off, 0.5 = the top, 1 = about to land), replaces JumpUp and the
# JumpAir loop. Arms swing in the body's side plane only (out 4-6, never spread): thrown up over the head at take-off,
# high at the top, coming down while falling, low in front for the landing. Legs: pushing straight down and back at
# take-off, tucked up toward the top (R6 has no knees: both legs swing forward-up, one more than the other), reaching
# down for the floor at the end.


def arc_pose(lean, arm_r, arm_l, leg_r, leg_l, head):
    """lean +forward; arms: raised OUT TO THE SIDE (0 down, 90 = T-pose; owner: "raise on the horizontal axis, like a
    T-pose ... on the side, not the front"), a touch forward; legs: WORLD forward angle (a leg swings forward in the
    world by its value - the lean, so value = lean + world)."""
    return airborne(body_pose((lean, 0, 0, 0, 0, 0), (head, 0, 0, 0, 0, 0), rl(lean + 8, arm_r), ll(lean + 8, arm_l),
                              rl(lean + leg_r, 3), ll(lean + leg_l, 3)))


# v5 (owner on the v4 video, with R15 jump/fall stills): "the falling should lead into the sink ... in both the jump and
# the fall ... the feet are still pointing behind the torso, and the leg joint is placed slsightly in front of the
# torso". So after the spring the legs stay SHINS the whole way: shifted forward (px) and up (py) off the hips, feet
# slanting back by `back` degrees, one foot a little higher at the top; the last frame matches the landing's touchdown
# (lean 18, back 18, forward 0.55, up 0.45), so the fall flows straight into the sink.
def arc_shins(lean, arms, back, px, py, head, turn=0.0, arm_fwd=8):
    """arms: (right, left) out to the side (90 = T); back: (right, left) feet-back degrees; py: (right, left);
    turn: the torso's turn (the fall turns into the landing's stance turn so touchdown doesn't snap round)."""

    def leg(limb, b, x, y):
        v = limb(lean - b, 0)
        return (v[0], v[1], v[2], v[3] + x, v[4] + y, v[5] + 0.1)

    return airborne(body_pose(
        (lean, 0, turn, 0, 0, 0), (head, 0, -turn * 0.5, 0, 0, 0), rl(lean + arm_fwd, arms[0]),
        ll(lean + arm_fwd, arms[1]), leg(rl, back[0], px, py[0]), leg(ll, back[1], -px, py[1]),
    ))


ARC_KEYS = [
    # Take-off is the SPRING: body and legs fully long (owner: "fully elongating their legs and torso"), arms sweeping up;
    # the only straight-leg moment.
    (1, "SPRING", arc_shins(-8, (70, 66), (8, 8), 0, (0, 0), 10)),
    # anim-4 (owner: "the arms go up a little too much in the jump"): every arm ~16 deg lower (top now a little under T).
    (16, "RISING", arc_shins(0, (88, 84), (32, 26), 0.5, (0.45, 0.55), 6)),
    (31, "TOP", arc_shins(6, (82, 79), (40, 32), 0.75, (0.7, 0.95), 0)),
    (46, "FALLING", arc_shins(12, (66, 62), (28, 24), 0.65, (0.45, 0.5), -4, turn=bc.STANCE_TURN * 0.5)),
    # anim-4 (owner: "the transition between fall and land is not smooth at all"): REACH DOWN is now EXACTLY the
    # landing's first pose (TOUCH, same values, only its height set by the floor): turned into the stance, arms out 42,
    # legs up 0.3 so the pelvis stays up at contact (vault: hold the pelvis up until contact).
    (61, "REACH DOWN", arc_shins(18, (42, 42), (18, 18), 0.55, (0.3, 0.3), -8, turn=bc.STANCE_TURN, arm_fwd=10)),
]

# The crouch before the spring (owner: "squished first and THEN spring up ... sorta crouching"): from the Idle's first
# frame down into a crouch in 0.1 s (Jump.SquatSeconds; the game plays it at whatever length that page sets). R6 has
# no knees: the hips drop between legs split front and back and a little out, the torso folds forward, the head
# ducks, the arms go down and back. The left foot is pinned (PinLeft), the body set on the lower foot.
# Rebuilt from the owner's 4 R6 crouch pictures (2026-11-27; vault VFX Reference Library "Jump CROUCH"): "the arms
# shouldnt be rotated alongside the torso, the fists should be facing a little forward ... in front", "the legs ...
# shoudlnt be behind torso". Torso unchanged (approved). The body sits LOW: both legs are shifted UP into the hips (an R6
# "bent knee" = the leg off its joint; allowed, see the memory note on R6 limbs), the right leg out in FRONT like a bent
# thigh (55 deg forward in the world), the left down under the body (5 deg forward). Arms hang in front, 30 deg forward in
# the world (not swung back with the lean). Leg shifts: the right leg's px moves its foot forward, the left's backward
# (measured), py lifts both.


def shifted(values, px=0.0, py=0.0, pz=0.0, twist=0.0):
    """Moves a limb off its joint (px, py, pz) and twists it about its own length (twist, degrees: the ry channel)."""
    return (values[0], values[1] + twist, values[2], values[3] + px, values[4] + py, values[5] + pz)


SQUAT = planted(body_pose(
    (28, 0, bc.STANCE_TURN, 0, 0, 0), (-16, 0, 6, 0, 0, 0), rl(28 + 30, 4), ll(28 + 30, 4),
    # v3 (owner: "both legs should be planted on the ground, and should be rotated inwards towards the torso not out.
    # still should be positioned vertically forward"): both legs nearly upright IN FRONT of the body, feet 15 deg ahead
    # of their tops (the tops lean back in toward the torso, like shins in a crouch), a little knees-in, both shifted
    # forward and up the same amount so both soles touch the floor.
    # v4 ("the feet are still flared out not in"): measured toe yaw vs the body was right 2 deg in, left 7 deg OUT; these
    # twists turn both toes ~12 deg IN (the left needs more because of the stance turn).
    # v5 ("i want them poiting towards the torso"): like shins in a crouch, each leg's top (the knee end) is FORWARD and its
    # foot slants BACK toward the body: 25 deg foot-back in the world, shifted forward 0.9 so the knee end sits in front of
    # the torso, up 0.8 so the body is low. No twist (v4's twist undone).
    shifted(rl(28 - 25, 0), px=0.9, py=0.8, pz=0.1), shifted(ll(28 - 25, 0), px=-0.9, py=0.8, pz=0.1),
))


# v6 (owner on the v3 video): "during the landing the feet should be rotated inwards so that the feet are actually
# planted on the ground, doesnt really make sense to land on your heels", "the crouch should have a longer windup, at
# least 0.5s". One crouch shape serves both: legs as shins, knee end forward, foot slanting back under the body (the
# approved crouch v5), shifted up into the hips so the body is low and both feet are flat on the floor.
def crouch(lean, back, px, py, arms, head):
    """back: degrees the feet slant back toward the body; px/py: how far the legs shift forward/up off their hips;
    arms: (right, left) values for both arms."""
    return planted(body_pose(
        (lean, 0, bc.STANCE_TURN, 0, 0, 0), (head, 0, 6, 0, 0, 0), arms[0], arms[1],
        shifted(rl(lean - back, 0), px=px, py=py, pz=0.1), shifted(ll(lean - back, 0), px=-px, py=py, pz=0.1),
    ))


# The 0.5 s crouch: sinks over the first 0.3 s, then keeps compressing (deeper, alive, never frozen) until the spring.
DEEP = crouch(33, 28, 1.0, 0.95, (rl(33 + 26, 4), ll(33 + 26, 4)), -20)
# The landing comes DOWN into the crouch, feet flat: touchdown (half down, arms still out from the fall), sink (the
# full crouch, arms in front), rise, then the Idle's first frame.
# anim-4: TOUCH = the arc's REACH DOWN set on the floor (same pose: no snap at contact; the drop is only 0.04 studs).
TOUCH = planted(dict(ARC_KEYS[-1][2]))
SINK = crouch(30, 26, 0.95, 0.85, (rl(30 + 28, 6), ll(30 + 28, 6)), -16)
# anim-5 (owner: "the body snaps to the idle anim too fast"): the weight stays down a moment (SETTLE, a touch higher than
# SINK, never frozen), then rises slowly: UP at f30, the Idle's first frame at f44 (0.72 s, was 0.43 s).
SETTLE = crouch(27, 24, 0.85, 0.72, (rl(27 + 30, 7), ll(27 + 30, 7)), -14)

CLIPS = {
    "JumpSquat": dict(loop=False, planted="simple", keys=[(1, "IDLE f0", IDLE0), (19, "CROUCH", SQUAT), (31, "DEEPER", DEEP)]),
    "JumpArc": dict(loop=False, keys=ARC_KEYS),
    "JumpLand": dict(loop=False, planted="simple", keys=[(1, "TOUCHDOWN", TOUCH), (7, "SINK", SINK), (14, "SETTLE", SETTLE),
                                                       (30, "UP", UP), (44, "IDLE f0", IDLE0)]),
}


def open_rig():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in ("Right Arm", "Left Arm"):
        rig.pose.bones[name].rotation_mode = "QUATERNION"
    return scene, rig


def corners_low(pose, leg):
    rot, pos = bc.part_transforms(pose)[leg]
    return min(bc.add(pos, bc.mat_vec(rot, (x, -1, z)))[1] for x in (-0.5, 0.5) for z in (-0.5, 0.5))


class PinLeft:
    """The landing's support foot (left) PINNED to its spot in the Idle stance on every frame (the jab's Feet solver,
    one leg): its sole's centre stays on that spot and the foot keeps its heading; the body is then set down so the
    lower foot touches. Without it the left sole crept 0.74 studs while the right foot stepped."""

    def __init__(self):
        self.placer = bc.ArmPlacer("Left Leg")
        rot, pos = bc.part_transforms(IDLE0)["Left Leg"]
        sole = bc.add(pos, bc.mat_vec(rot, (0, -1, 0)))
        self.spot = (sole[0], sole[2])
        self.side = bc.mat_vec(rot, (1, 0, 0))

    def apply(self, pose):
        pose = dict(pose)
        torso = tuple(pose["Torso"][:5]) + (0,)
        pose["Torso"] = torso
        rot, pos = bc.part_transforms({"Torso": torso})["Torso"]
        back = bc.transpose(rot)
        top = bc.add(pos, bc.mat_vec(rot, bc.HIP["Left Leg"]))
        dx, dz = self.spot[0] - top[0], self.spot[1] - top[2]
        down = (max(bc.LEG_LENGTH ** 2 - dx * dx - dz * dz, 1e-9)) ** 0.5
        direction = bc.mat_vec(back, bc.norm((dx, -down, dz)))
        self.placer.side = bc.mat_vec(back, self.side)
        pose["Left Leg"] = self.placer.pose(bc.add(bc.HIP["Left Leg"], direction, bc.LEG_LENGTH / 2), direction)
        low = min(corners_low(pose, "Left Leg"), corners_low(pose, "Right Leg"))
        pose["Torso"] = torso[:5] + (bc.GROUND - low,)
        return pose


def height_pass(rig, bag, spec):
    """The foot pass for a clip on the floor: on EVERY frame the body is set so the lower foot touches the floor
    (nothing sinks or floats between keys), keyed linear. Prints each sole's height so a lifted foot shows."""
    scene = bpy.context.scene
    first, last = spec["keys"][0][0], spec["keys"][-1][0]
    rows = []
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        pose = {b: r6_rig.read_values(r6_rig.local_transform(rig, b)) for b in r6_rig.BONES}
        set_down = planted(dict(pose)) if spec.get("planted") == "simple" else PIN.apply(pose)
        rows.append((frame, set_down["Torso"][5], {leg: bc.part_foot(set_down, leg) for leg in ("Right Leg", "Left Leg")},
                     set_down["Left Leg"]))
    height = curve(bag, "Torso", "location", 2)
    height.keyframe_points.clear()
    for frame, h, _feet, _legs in rows:
        height.keyframe_points.insert(frame, h).interpolation = "LINEAR"
    height.update()
    # The pinned left leg, keyed on every frame (linear), like the jab's foot pass (not for "simple": its legs are
    # shifted off their joints and keyed as posed).
    if spec.get("planted") == "simple":
        return
    for fc in list(bag.fcurves):
        if '"Left Leg"' in fc.data_path:
            bag.fcurves.remove(fc)
    memory = {}
    for frame, _h, _feet, legs in rows:
        key_values(rig, bag, frame, "Left Leg", legs, "LINEAR", memory)
    prev = None
    for frame, h, feet, _legs in rows:
        moved = {leg: 0.0 for leg in feet}
        if prev:
            moved = {leg: ((feet[leg][0] - prev[leg][0]) ** 2 + (feet[leg][2] - prev[leg][2]) ** 2) ** 0.5 for leg in feet}
        lows = {leg: feet[leg][1] for leg in feet}
        floor = min(lows.values())
        print(f"FOOT f{frame:<3} body {h:6.3f}  right up {lows['Right Leg'] - floor:5.2f} moved {moved['Right Leg']:4.2f}"
              f"  left up {lows['Left Leg'] - floor:5.2f} moved {moved['Left Leg']:4.2f}")
        prev = feet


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
    if interpolation == "BEZIER" and spec.get("planted"):
        height_pass(rig, bag, spec)
    first, last = spec["keys"][0][0], spec["keys"][-1][0]
    action["ht_loop"] = spec["loop"]
    action["ht_priority"] = "Action"
    action["ht_start"] = first
    action["ht_end"] = last
    action.use_fake_user = True
    return action


scene, rig = open_rig()
cameras = shots.setup(scene)
PIN = PinLeft()
interp = "CONSTANT" if STAGE == "block" else "BEZIER"
for name, spec in CLIPS.items():
    action = build(rig, name, spec, interp)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    if STAGE == "block":
        frames = [k[0] for k in spec["keys"]]
        labels = [f"{name} f{k[0]} {k[1]}" for k in spec["keys"]]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_block",
                                           views=("side", "game", "front")))
    else:
        first, last = spec["keys"][0][0], spec["keys"][-1][0]
        frames = list(range(first, last + 1, 3))
        if frames[-1] != last:
            frames.append(last)
        labels = [f"{name} f{f}" for f in frames]
        print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{name}_spline",
                                           views=("side", "game")))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ART, "jump_clips.blend"))
print("SAVED jump_clips.blend stage", STAGE)
