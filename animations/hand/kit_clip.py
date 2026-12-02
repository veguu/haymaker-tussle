"""The maker for the weapon kits' REMADE clips (2026-11-30, after the first set was rejected).

punch_clip.py poses a boxer: a torso lean and turn, one arm aimed from its shoulder, legs solved onto the hips.
This one poses for the SILHOUETTE, in the world, the way Roblox animators cheat an R6 body (the owner: "disregard
all common sense rules, focus purely on aesthetic quality"; the study is the vault note "R6 Fight Animation - How
Each Body Part Moves"): the sword is placed first and is its OWN animated part, the hands go to its hilt, and the
arms and legs are laid from where a human's elbow or knee would be to the hand or the sole. A part's far end may
leave its joint. Nothing is interpolated in joint space: every frame is solved from the channels below and keyed.

Stage space (what a clip file writes): (right, up from the floor, forward), studs; the character faces forward.

Channels (each a value, a list of keys (frame, value[, ease]), or a function of the frame):
  lean, bank, turn   degrees: the torso tips forward / to its right / turns (+ = right shoulder forward)
  hips               (right, up, forward) the torso's travel from the standing stance
  hilt               the point of the hilt the RIGHT hand holds
  blade              the way the blade points (normalised; blended along the great circle)
  edge               the way the cutting edge faces (made square to the blade); default down
  r_from, l_from     offsets from the shoulder to where that arm is laid FROM (an elbow's place)
  l_grip             studs down the hilt from the right hand to the left
  l_beside           studs the left fist sits beside the right arm at the hilt, so the two arms never overlap
  l_hand, l_free     a free point for the left hand, and how far it has let go of the hilt (0 on it, 1 free)
  r_foot, l_foot     (right, lift, forward, heading): the sole's centre and how far the toe turns out
  r_knee, l_knee     offsets from the hip to where that leg is laid from (forward = a bent knee's shin)
  head               (nod down, turn to its left), in the WORLD (the head does not follow the torso's turn)
  head_off           (right, up, forward) the head slid off the neck

Eases, on the key a segment ARRIVES at: lin, step, io (smooth both ends), in2/in3/in4 (starts slow, arrives at
full speed), out2/out3/out4 (leaves fast, settles).

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/<clip>.py -- block|sheet|video
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402
import shots  # noqa: E402
from hand_actions import key_values, new_clip  # noqa: E402

bc = r6_rig.build_clips
STAGE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "block"
OUT = os.path.join(r6_rig.HERE, "out")
HAND = 0.7  # a hand's point is this far from an arm's centre toward its fist end
DEFAULTS = dict(lean=0.0, bank=0.0, turn=0.0, hips=(0, 0, 0), r_from=(0, 0, 0), l_from=(0, 0, 0), l_grip=0.5,
                r_knee=(0, 0, 0), l_knee=(0, 0, 0), head=(0, 0), head_off=(0, 0, 0), l_hand=(0, 0, 0), l_free=0.0, l_beside=1.0,
                edge=(0, -1, 0), bow_roll=0.0, pull=0.0, r_on=0.0, r_hand=(0.5, 2.4, 0.6))
# THE BOW MODE (2026-12-02, the Archer remake; design/kits/archer_blueprint_v2.md). The bow is not animated: the game
# welds it beside the LEFT fist (Config/KitWeapons Bow: Beside 0.58 toward the body, the hand's point 0.3 up from the
# arm's end), its stave along the arm's front face (-Z), its arrow line along the arm past the fist (-Y), the string
# toward the shoulder. Core/BowDraw slides the nock from RestString to Draw behind the grip, along the arm. So a bow
# clip poses the bow by posing the left arm (`l_hand`, `l_from`, and `bow_roll`: the arm's roll, the bow's cant), and
# the drawing hand is SOLVED onto the nock (`r_on` 1) for a pull share `pull` (0 at rest, 1 full draw), or left at a
# free point `r_hand` (`r_on` 0).
BOW = dict(beside=0.58, hand=0.3, rest=0.636, draw=2.057, arrow_pass=-0.135, arrow_len=3.4, half=2.3)
# An ordinary arrow flies LEVEL from its release point (WeaponController), so where it leaves decides what it hits.
ARROW_UP, ARROW_SIDE = (2.2, 3.9), 0.9


def turn_about(v, axis, degrees):
    """`v` turned `degrees` about the unit `axis` (Rodrigues)."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    cross = (axis[1] * v[2] - axis[2] * v[1], axis[2] * v[0] - axis[0] * v[2], axis[0] * v[1] - axis[1] * v[0])
    d = bc.dot(axis, v)
    return tuple(v[i] * c + cross[i] * s + axis[i] * d * (1 - c) for i in range(3))


def stage(p):
    """Root space -> stage (right, up from the floor, forward)."""
    return (p[0], p[1] - bc.GROUND, -p[2])


def way_stage(v):
    """A root-space direction -> stage (right, up, forward)."""
    return (v[0], v[1], -v[2])


def dress_bow(rig, facts, first, last):
    """The bow mode's review renders: the real bow models and the arrow where the game puts them (the two bows welded
    to the left arm exactly as WeaponController does, as animations/hand/bow_check.py holds them; the drawn one shows
    from half a pull; the arrow rides the string). Render-only: no ht_weapon_part, so nothing here is exported."""
    import brief_views as bv  # its own run is a no-op for a clip stage name

    body = bpy.data.objects[r6_rig.BODY_NAME]
    rest, drawn, arrow = bv.load("archer_bow"), bv.load("archer_bow_drawn"), bv.load("archer_arrow")
    bv.hold(rig, body, rest, "Left Arm", 0.0, grip=bv.BOW_REST_GRIP, beside=-BOW["beside"])
    bv.hold(rig, body, drawn, "Left Arm", 0.0, grip=bv.BOW_DRAWN_GRIP, beside=-BOW["beside"])
    arrow.parent = drawn
    arrow.matrix_parent_inverse = Matrix.Identity(4)
    grip = bv.BOW_DRAWN_GRIP
    for frame in range(first, last + 1):
        f = facts[frame]
        pulling = f["on"] >= 0.5 and f["share"] >= 0.5
        for ob, shown in ((drawn, pulling), (rest, not pulling), (arrow, f["on"] >= 0.9)):
            ob.hide_render = ob.hide_viewport = not shown
            ob.keyframe_insert("hide_render", frame=frame)
            ob.keyframe_insert("hide_viewport", frame=frame)
        nock = grip + Vector((0, f["d"], 0))
        forward = (grip + Vector((BOW["arrow_pass"], 0, 0)) - nock).normalized()
        side = Vector((0, 0, 1)).cross(forward).normalized()
        up = forward.cross(side)
        arrow.matrix_local = (Matrix.Translation(nock) @ Matrix((side, up, forward)).transposed().to_4x4()
                              @ Matrix.Translation(-bv.ARROW_AXIS))
        arrow.keyframe_insert("location", frame=frame)
        arrow.keyframe_insert("rotation_euler", frame=frame)
VECTORS = ("blade", "edge")
# THE TARGET (the owner, 2026-12-02: "make sure all the wep animations actually hit in front of them into the torso
# of the target, notice that some of them barely move"). The chain holds the target this far ahead, root to root
# (CombatConfig Overrides.Punch: LockMinDistance 4.2, LockDistance 4, LockMaxDistance 5.2); its torso is the R6 box,
# 2 studs wide, 1 deep, from 2 to 4 studs up. A strike's weapon should be INSIDE that box on its strike frame.
TARGET_FWD = 4.2
TORSO_X, TORSO_UP, TORSO_DEPTH = (-1.0, 1.0), (2.0, 4.0), 0.5


def torso_gap(point, fwd):
    """How far a stage point (right, up, forward) is outside the target's torso box; 0 inside it."""
    x, up, f = point
    dx = max(TORSO_X[0] - x, 0.0, x - TORSO_X[1])
    dy = max(TORSO_UP[0] - up, 0.0, up - TORSO_UP[1])
    dz = max(fwd - TORSO_DEPTH - f, 0.0, f - (fwd + TORSO_DEPTH))
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def root(p):
    """Stage (right, up from the floor, forward) -> root space (x right, y up from the root, z back)."""
    return (p[0], p[1] + bc.GROUND, -p[2])


def offset(p):
    return (p[0], p[1], -p[2])


def way(v):
    return bc.norm((v[0], v[1], -v[2]))


def blender(p):
    """Root space -> Blender world (the character faces -Y, its right is -X, the floor is z 0)."""
    return Vector((-p[0], p[2], p[1] - bc.GROUND))


def ease(name, t):
    if name == "step":
        return 0.0 if t < 1 else 1.0
    if name == "io":
        return t * t * (3 - 2 * t)
    if name.startswith("in"):
        return t ** float(name[2:] or 2)
    if name.startswith("out"):
        return 1 - (1 - t) ** float(name[3:] or 2)
    return t


def slerp(a, b, t):
    a, b = bc.norm(a), bc.norm(b)
    angle = math.acos(max(-1.0, min(1.0, bc.dot(a, b))))
    if angle < 1e-5:
        return a
    if math.pi - angle < 1e-3:
        # Exactly opposite: no unique arc. Turn through a perpendicular instead (two quarter turns).
        side = bc.add((0, 1, 0), a, -bc.dot((0, 1, 0), a))
        if bc.dot(side, side) < 1e-6:
            side = bc.add((1, 0, 0), a, -bc.dot((1, 0, 0), a))
        side = bc.norm(side)
        return slerp(a, side, t * 2) if t < 0.5 else slerp(side, b, t * 2 - 1)
    s = math.sin(angle)
    return bc.norm(tuple(a[i] * math.sin((1 - t) * angle) / s + b[i] * math.sin(t * angle) / s for i in range(3)))


def sample(name, keys, frame):
    if callable(keys):
        return keys(frame)
    if not isinstance(keys, list):
        return keys
    if frame <= keys[0][0]:
        return keys[0][1]
    for k0, k1 in zip(keys, keys[1:]):
        if frame <= k1[0]:
            t = ease(k1[2] if len(k1) > 2 else "io", (frame - k0[0]) / (k1[0] - k0[0]))
            a, b = k0[1], k1[1]
            if name in VECTORS:
                return slerp(a, b, t)
            if isinstance(a, (int, float)):
                return a + (b - a) * t
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
    return keys[-1][1]


def spec_at(channels, frame):
    spec = dict(DEFAULTS)
    for name, keys in channels.items():
        spec[name] = sample(name, keys, frame)
    return spec


def solve_bow_arms(spec, placers, pose, joint, local, back):
    """The bow mode's arms (see BOW): the left arm aims the welded bow, the right hand goes onto its nock."""
    left_start = bc.add(joint(bc.SHOULDER["Left Arm"]), offset(spec["l_from"]))
    left_hand = root(spec["l_hand"])
    along = bc.norm(tuple(left_hand[i] - left_start[i] for i in range(3)))
    local_along = bc.mat_vec(back, along)
    placers["Left Arm"].side = turn_about(bc.mat_vec(back, (1, 0, 0)), local_along, spec["bow_roll"])
    pose["Left Arm"] = placers["Left Arm"].pose(local(bc.add(left_hand, along, -HAND)), local_along)
    arm_rot, arm_pos = bc.part_transforms(pose)["Left Arm"]

    def on_arm(p):
        return bc.add(arm_pos, bc.mat_vec(arm_rot, p))

    share = max(0.0, min(1.0, spec["pull"]))
    d = BOW["rest"] + (BOW["draw"] - BOW["rest"]) * share
    grip = on_arm((BOW["beside"], -1 + BOW["hand"], 0))
    nock = on_arm((BOW["beside"], -1 + BOW["hand"] + d, 0))
    fwd = bc.norm(bc.mat_vec(arm_rot, bc.norm((-BOW["arrow_pass"], -d, 0))))
    stave = bc.mat_vec(arm_rot, (0, 0, -1))
    facing = bc.mat_vec(arm_rot, (0, -1, 0))
    on = max(0.0, min(1.0, spec["r_on"]))
    free = root(spec["r_hand"])
    right_hand = tuple(free[i] + (nock[i] - free[i]) * on for i in range(3))
    right_start = bc.add(joint(bc.SHOULDER["Right Arm"]), offset(spec["r_from"]))
    r_along = bc.norm(tuple(right_hand[i] - right_start[i] for i in range(3)))
    placers["Right Arm"].side = bc.mat_vec(back, (1, 0, 0))
    pose["Right Arm"] = placers["Right Arm"].pose(local(bc.add(right_hand, r_along, -HAND)), bc.mat_vec(back, r_along))
    reach = {"Right Arm": math.dist(right_hand, right_start), "Left Arm": math.dist(left_hand, left_start)}
    return dict(hilt=grip, blade=stave, edge=facing, reach=reach, nock=nock, fwd=fwd, d=d, share=share, on=on,
                right_hand=right_hand, centre=bc.add(nock, fwd, BOW["arrow_len"] / 2))


def solve(spec, placers, bow=False):
    """One frame's joint values from its channels. Returns (pose, facts): facts holds root-space points."""
    side, rise, fwd = spec["hips"]
    torso = (spec["lean"], -spec["bank"], spec["turn"], -side, -fwd, bc.STANCE_HEIGHT + rise)
    pose = {"Torso": torso}
    rot, pos = bc.part_transforms(pose)["Torso"]
    back = bc.transpose(rot)

    def local(point):
        return bc.mat_vec(back, tuple(point[i] - pos[i] for i in range(3)))

    def joint(spot):
        return bc.add(pos, bc.mat_vec(rot, spot))

    if bow:
        bow_facts = solve_bow_arms(spec, placers, pose, joint, local, back)
        return solve_legs_head(spec, placers, pose, joint, local, back), bow_facts

    hilt, blade = root(spec["hilt"]), way(spec["blade"])
    grip = bc.add(hilt, blade, -spec["l_grip"])
    # TWO HANDS ON ONE HILT: R6 arms are a stud thick, so two hands half a stud apart put one arm through the
    # other (the owner, 2026-11-30: "doesnt look right, arms are inside each other"). The left fist is laid
    # BESIDE the right one instead, a stud off the right arm's line on the left shoulder's side: the two arms
    # touch at the hilt and part toward their own shoulders, and it still reads as a two-handed grip.
    right_start = bc.add(joint(bc.SHOULDER["Right Arm"]), offset(spec["r_from"]))
    right_along = bc.norm(tuple(hilt[i] - right_start[i] for i in range(3)))
    left_start = bc.add(joint(bc.SHOULDER["Left Arm"]), offset(spec["l_from"]))
    toward = tuple(left_start[i] - grip[i] for i in range(3))
    across = bc.add(toward, right_along, -bc.dot(toward, right_along))
    if math.sqrt(bc.dot(across, across)) > 1e-4:
        grip = bc.add(grip, bc.norm(across), spec["l_beside"])
    free = root(spec["l_hand"])
    left_hand = tuple(grip[i] + (free[i] - grip[i]) * spec["l_free"] for i in range(3))
    reach = {}
    for arm, hand, start in (("Right Arm", hilt, right_start), ("Left Arm", left_hand, left_start)):
        reach[arm] = math.dist(hand, start)  # about 1.7 fits the arm; much less pokes its top out past the shoulder
        along = bc.norm(tuple(hand[i] - start[i] for i in range(3)))
        placers[arm].side = bc.mat_vec(back, (1, 0, 0))
        pose[arm] = placers[arm].pose(local(bc.add(hand, along, -HAND)), bc.mat_vec(back, along))

    solve_legs_head(spec, placers, pose, joint, local, back)
    edge = way(spec["edge"])
    edge = bc.add(edge, blade, -bc.dot(edge, blade))
    if bc.dot(edge, edge) < 1e-4:
        # The edge direction ran along the weapon itself (an axe's edge eased between poses can pass through the
        # haft's line): fall back to "down", then "back", whichever is not along it.
        for fallback in ((0, -1, 0), (0, 0, 1)):
            edge = bc.add(fallback, blade, -bc.dot(fallback, blade))
            if bc.dot(edge, edge) > 1e-4:
                break
    edge = bc.norm(edge)
    return pose, dict(hilt=hilt, blade=blade, edge=edge, reach=reach)


def solve_legs_head(spec, placers, pose, joint, local, back):
    """The legs (laid from the hip toward each sole) and the head; fills `pose` and returns it."""
    for leg, foot, knee in (("Right Leg", "r_foot", "r_knee"), ("Left Leg", "l_foot", "l_knee")):
        x, lift, forward, heading = spec[foot]
        sole = root((x, lift, forward))
        start = bc.add(joint(bc.HIP[leg]), offset(spec[knee]))
        down = bc.norm(tuple(sole[i] - start[i] for i in range(3)))
        h = math.radians(heading)
        placers[leg].side = bc.mat_vec(back, (math.cos(h), 0, math.sin(h)))
        centre = bc.add(sole, down, -1)
        for _ in range(2):  # a tilted sole's low corner would dig into the floor: lift the leg by that much
            pose[leg] = placers[leg].pose(local(centre), bc.mat_vec(back, down))
            part_rot, part_pos = bc.part_transforms(pose)[leg]
            low = min(bc.add(part_pos, bc.mat_vec(part_rot, (cx, -1, cz)))[1] for cx in (-0.5, 0.5) for cz in (-0.5, 0.5))
            centre = bc.add(centre, (0, 1, 0), (bc.GROUND + lift) - low)

    nod, look = spec["head"]
    slide = bc.mat_vec(bc.transpose(bc.JOINTS["Head"][0]), bc.mat_vec(back, offset(spec["head_off"])))
    pose["Head"] = (nod - spec["lean"] * math.cos(math.radians(look - spec["turn"])), 0, look - spec["turn"]) + slide
    return pose


def import_weapon(name):
    """The kit's weapon as a free object (design/kits/out/export/<name>.glb: the blade along +Z, the edge on -Y)."""
    path = os.path.join(r6_rig.HERE, "..", "..", "design", "kits", "out", "export", name + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.normpath(path))
    weapon = [ob for ob in bpy.data.objects if ob not in before and ob.type == "MESH"][0]
    weapon.parent = None
    weapon.rotation_mode = "QUATERNION"
    return weapon


def place_weapon(weapon, facts, grip, frame, last):
    z = blender(facts["blade"]) - blender((0, 0, 0))
    y = -(blender(facts["edge"]) - blender((0, 0, 0)))
    x = y.cross(z)
    turn = Matrix((x, y, z)).transposed().to_4x4()
    matrix = Matrix.Translation(blender(facts["hilt"])) @ turn @ Matrix.Translation((0, 0, -grip))
    quat = matrix.to_quaternion()
    if last is not None and last.dot(quat) < 0:
        quat.negate()
    weapon.location, weapon.rotation_quaternion = matrix.translation, quat
    weapon.keyframe_insert("location", frame=frame)
    weapon.keyframe_insert("rotation_quaternion", frame=frame)
    return quat


def make(clip, channels, first, last, beats, sheet=None, loop=False, priority="Action2", strike=None,
         weapon="samurai_katana", grip=0.76, views=("near", "side", "front"), cell=(400, 500), preview=False,
         part="HT_Weapon_SamuraiKatana", target_at=TARGET_FWD, bow=False, check="weapon"):
    """beats: [(frame, name)], the poses shown at the block stage. Saves animations/hand/<sheet>.blend.
    bow: the bow mode (BOW). check: "weapon" (the weapon inside the target's torso on the strike frame), "arrow" (a
    bow shot: where the arrow leaves on the drawn frame, strike - 1) or None."""
    sheet = sheet or clip.lower()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(r6_rig.HERE, "r6_rig.blend"))
    scene = bpy.context.scene
    scene.render.fps = r6_rig.FPS
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for name in r6_rig.LIMBS:
        rig.pose.bones[name].rotation_mode = "QUATERNION"
    # A closer look from behind the right shoulder, and wider side and front views for a long sword.
    shots.VIEWS["near"] = ((-5.2, 8.2, 5.6), (0, -0.8, 3.2), None)
    # The game camera's own line of sight, from closer in: what the player sees, big enough to judge a pose.
    shots.VIEWS["zoom"] = ((0, 8.6, 6.8), (0, 0, 4.5), None)
    shots.VIEWS["side"] = ((-20, -0.8, 4.2), (0, -0.8, 4.2), 12.0)
    shots.VIEWS["front"] = ((0, -20, 4.2), (0, 0, 4.2), 12.0)
    cameras = shots.setup(scene)
    scene.render.resolution_x, scene.render.resolution_y = cell
    held, length = None, 0.0
    # weapon=None (2026-12-02, the guard break): an empty-handed fighter (the Boxer, whose gloves are welded, never
    # animated). `hilt` is then simply the right hand's point; nothing is imported, placed or exported as a weapon.
    if not bow and weapon is not None:
        held = import_weapon(weapon)
        held["ht_weapon_part"] = part  # the exporter writes its motion under this name (export_hand_clips.py)
        length = max(held.dimensions) - grip

    placers = {name: bc.ArmPlacer(name) for name in ("Right Arm", "Left Arm", "Right Leg", "Left Leg")}
    action, bag = new_clip(rig, clip)
    memory, tips, turned, reaches = {}, {}, None, {}
    along, ways = {}, {}  # the weapon from the hand to the tip in stage space, and its direction, every frame
    bowed = {}  # the bow mode's facts, every frame
    heads = {}  # the fighter's own head centre (stage space), every frame: for the CLEAR check
    for frame in range(first, last + 1):
        pose, facts = solve(spec_at(channels, frame), placers, bow=bow)
        reaches[frame] = facts["reach"]
        heads[frame] = stage(bc.part_transforms(pose)["Head"][1])
        for bone in r6_rig.BONES:
            key_values(rig, bag, frame, bone, pose[bone], "LINEAR", memory)
        if bow:
            # The "tip" is the drawing hand (its snap off the string is a shot's contact); the weapon is the stave.
            bowed[frame] = facts
            tips[frame] = facts["right_hand"]
            along[frame] = [stage(bc.add(facts["hilt"], facts["blade"], BOW["half"] * k / 6)) for k in range(-6, 7)]
            ways[frame] = facts["blade"]
            continue
        if held is not None:
            turned = place_weapon(held, facts, grip, frame, turned)
        tips[frame] = bc.add(facts["hilt"], facts["blade"], length)
        steps = max(2, int(length / 0.2))
        along[frame] = [(q[0], q[1] - bc.GROUND, -q[2])
                        for q in (bc.add(facts["hilt"], facts["blade"], length * k / steps) for k in range(steps + 1))]
        ways[frame] = facts["blade"]
    if held is not None:
        for fc in held.animation_data.action.fcurves if hasattr(held.animation_data.action, "fcurves") else ():
            for point in fc.keyframe_points:
                point.interpolation = "LINEAR"
    if bow:
        dress_bow(rig, bowed, first, last)
    action["ht_loop"] = loop
    action["ht_preview"] = preview  # a preview is looked at, never exported
    action["ht_priority"] = priority
    action["ht_start"], action["ht_end"] = first, last
    if strike is not None:
        action["ht_strike_frame"] = strike
    scene.frame_start, scene.frame_end = first, last

    speeds = {f: math.dist(tips[f], tips[f - 1]) for f in range(first + 1, last + 1)}
    print("TIP speed, studs a frame:", " ".join(f"{f}:{speeds[f]:.2f}" for f in sorted(speeds)))
    if along:
        # How close the held weapon (or bow stave) comes to the fighter's OWN head: the R6 head is a 1.2 x 1 x 1 box
        # round its centre, so under about 0.75 studs from the centre the weapon is touching or inside it.
        clear = {f: min(math.dist(p, heads[f]) for p in along[f]) for f in along}
        worst = min(clear, key=clear.get)
        close = [f for f in sorted(clear) if clear[f] < 0.75]
        print(f"CLEAR of its own head: nearest {clear[worst]:.2f} studs on f{worst}; under 0.75 on:",
              close if close else "no frame")
    if bow:
        # Which way the bow faces (its arrow line) and how far its stave leans from upright, every frame. The owner,
        # 2026-12-02: "archer is still holding the bow wrong ... make sure to always check".
        behind = [f for f in sorted(bowed) if way_stage(bowed[f]["edge"])[2] < 0]
        tilt = {f: math.degrees(math.acos(max(-1.0, min(1.0, abs(way_stage(bowed[f]["blade"])[1]))))) for f in bowed}
        print("BOW faces BEHIND the body on:", behind if behind else "no frame",
              f"| stave from upright: {min(tilt.values()):.0f} to {max(tilt.values()):.0f} deg")
    if strike is not None and bow and check == "arrow":
        drawn = strike - 1  # the arrow leaves from where it is on the drawn frame (Core/BowDraw)
        f = bowed[drawn]
        c, w = stage(f["centre"]), way_stage(f["fwd"])
        inside = ARROW_UP[0] <= c[1] <= ARROW_UP[1] and abs(c[0]) <= ARROW_SIDE
        off = math.degrees(math.acos(max(-1.0, min(1.0, w[2]))))
        print(f"ARROW leaves from f{drawn}: right {c[0]:.2f} up {c[1]:.2f} forward {c[2]:.2f} -> "
              f"{'IN the target band' if inside else 'OUT of the band'}; the shaft {off:.0f} deg off straight ahead "
              f"(pitch {math.degrees(math.asin(max(-1.0, min(1.0, w[1])))):.0f}); hand on the string {f['on']:.2f}, "
              f"pull {f['share']:.2f}")
        peak = max(speeds, key=speeds.get)
        print(f"SNAP the drawing hand moves {speeds[strike]:.2f} studs on the release frame f{strike} "
              f"(its fastest: {speeds[peak]:.2f} on f{peak})")
    elif strike is not None and check == "weapon":
        peak = max(speeds, key=speeds.get)
        print(f"TIP peak {speeds[peak]:.2f} on frame {peak} (strike {strike})")
        # Does the weapon reach the target's torso, in front, on the strike frame? And does it really travel?
        gaps = {f: min(torso_gap(p, target_at) for p in along[f]) for f in along}
        inside = [f for f in sorted(gaps) if gaps[f] == 0.0]
        near = min(along[strike], key=lambda p: torso_gap(p, target_at))
        print(f"CONTACT target {target_at} ahead: strike f{strike} gap {gaps[strike]:.2f} (nearest at right {near[0]:.2f}"
              f" up {near[1]:.2f} forward {near[2]:.2f}); inside on {inside if inside else 'NO FRAME'}")
        lo, hi = max(first, strike - 6), min(last, strike + 6)
        travel = sum(speeds[f] for f in range(lo + 1, hi + 1))
        swing = math.degrees(math.acos(max(-1.0, min(1.0, bc.dot(ways[lo], ways[hi])))))
        print(f"SWEEP f{lo}-f{hi}: the tip travels {travel:.1f} studs, the weapon turns {swing:.0f} degrees")
    # Every frame where an arm is far from its natural reach (about 1.2): under 0.85 its top pokes out past the
    # shoulder, over 1.9 it floats off it. In-betweens can do this even when every key pose is fine.
    odd = [f"{f}:R{r['Right Arm']:.2f}/L{r['Left Arm']:.2f}" for f, r in sorted(reaches.items())
           if not all(0.85 <= v <= 1.9 for v in r.values())]
    print("REACH outside 0.85-1.9 on:", " ".join(odd) if odd else "none")
    for frame, name in beats:
        t = tips[frame]
        r = reaches[frame]
        extra = ""
        if bow:
            f = bowed[frame]
            g, s, w = stage(f["hilt"]), way_stage(f["blade"]), way_stage(f["edge"])
            extra = (f"  | bow hand right {g[0]:.2f} up {g[1]:.2f} fwd {g[2]:.2f}, stave ({s[0]:.2f},{s[1]:.2f},{s[2]:.2f})"
                     f", faces ({w[0]:.2f},{w[1]:.2f},{w[2]:.2f}), on string {f['on']:.2f} pull {f['share']:.2f}")
        print(f"BEAT f{frame:<3} {name:<10} {'hand' if bow else 'tip'} right {t[0]:5.2f} up {t[1] - bc.GROUND:5.2f} "
              f"forward {-t[2]:5.2f}  reach R {r['Right Arm']:.2f} L {r['Left Arm']:.2f}{extra}")

    if STAGE == "block":
        for index in range(0, len(beats), 6):  # six poses a sheet, so each is big enough to judge
            part = beats[index:index + 6]
            frames = [f for f, _ in part]
            labels = [f"f{f} {name}" for f, name in part]
            print("SHEET", shots.contact_sheet(scene, cameras, frames, labels, OUT, f"{sheet}_block{index // 6}",
                                               views=views))
    elif STAGE == "sheet":
        # Every frame to a little after the finish has settled, then every second one; eight a sheet.
        dense = (strike or first) + 12
        frames = [f for f in range(first, last + 1) if f <= dense or (f - dense) % 2 == 0 or f == last]
        for index in range(0, len(frames), 8):
            part = frames[index:index + 8]
            labels = [f"f{f}" + (" HIT" if f == strike else "") for f in part]
            print("SHEET", shots.contact_sheet(scene, cameras, part, labels, OUT, f"{sheet}_all{index // 8}",
                                               views=("side", "near")))
    elif STAGE == "video":
        print("VIDEO", shots.render_mp4(cameras["game"], os.path.join(OUT, clip + "_game_realspeed.mp4"),
                                         first, last, fps=60, res=(960, 1080)))
        print("VIDEO", shots.render_mp4(cameras["side"], os.path.join(OUT, clip + "_side_quarterspeed.mp4"),
                                         first, last, fps=15))
    scene.frame_set(first)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(r6_rig.HERE, sheet + ".blend"))
    print("SAVED", sheet + ".blend", "stage", STAGE)
    return tips
