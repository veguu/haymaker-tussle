"""Hand-keyed clips: Blender -> src/shared/Config/AnimClipsHand.luau.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/export_hand_clips.py

Opens every .blend in animations/hand/ (except the bare rig) and exports every action that carries
`ht_start` / `ht_end`. Each frame the rig is EVALUATED (curves, constraints, anything) and every
keyed joint's Motor6D Transform is read back from the bone matrices, so what is exported is what
Blender shows. Same clip data and the same thinning as animations/build_clips.py, in its own module:
build_clips.py never touches this file, and this never touches AnimClips.luau.

Action properties: ht_start, ht_end (frames), ht_loop, ht_priority, ht_strike_frame (optional).
Also writes animations/hand/out/<Clip>.dense.json (every frame, before thinning) for the checks.
"""
import glob
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
HAND = os.path.join(HERE, "hand")
sys.path.insert(0, HAND)
import r6_rig  # noqa: E402
from hand_actions import channelbag_of, keyed_bones  # noqa: E402

from mathutils import Matrix, Vector  # noqa: E402

bc = r6_rig.build_clips
TARGET = os.path.join(os.path.dirname(HERE), "src", "shared", "Config", "AnimClipsHand.luau")
# A WEAPON A CLIP MOVES IN THE HAND (animations/hand/kit_clip.py tags the object with `ht_weapon_part`, the name
# of its part in the game). The game joins that part to the right arm with a Motor6D whose C0 is the resting
# hold (Config/KitWeapons, Client/Controllers/WeaponController heldC0); the clip carries the Motor6D's Transform
# under the part's name. These two numbers are KitWeapons' own: its Hand, and each animated piece's Grip.
HAND_POINT = 0.3
WEAPON_GRIPS = {"HT_Weapon_SamuraiKatana": (0, -0.022, 0.76), "HT_Weapon_GreataxeAxe": (0, 0, 1.7)}
MODEL_TO_ARM = Matrix(((-1, 0, 0), (0, 0, -1), (0, -1, 0))).to_4x4()  # the part's X, Y, Z in the arm's space
PART_TO_MODEL = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # the part's X, Y, Z in the model's Blender axes


def weapon_transform(rig, weapon):
    """The Motor6D Transform that puts the weapon's part where Blender shows the weapon, as a matrix."""
    corners = [Vector(corner) for corner in weapon.bound_box]
    low = Vector(min(c[i] for c in corners) for i in range(3))
    high = Vector(max(c[i] for c in corners) for i in range(3))
    height = high.z - low.z
    gx, gy, gz = WEAPON_GRIPS[weapon["ht_weapon_part"]]
    rest = Matrix.Translation((gx, -1 + HAND_POINT - gy, gz)) @ MODEL_TO_ARM @ Matrix.Translation((0, height / 2, 0))
    # The game's part has its origin at the mesh's centre.
    part = Matrix.Translation((low + high) / 2) @ PART_TO_MODEL
    arm = r6_rig.part_matrices(rig)["Right Arm"]
    shown = r6_rig.M.inverted() @ rig.matrix_world.inverted() @ weapon.matrix_world @ part
    return (arm @ rest).inverted() @ shown


def export_action(scene, rig, action):
    data = rig.animation_data
    data.action = action
    data.action_slot = action.slots[0]
    bag = channelbag_of(rig)
    bones = [name for name in r6_rig.BONES if name in keyed_bones(bag)]
    first, last = int(action["ht_start"]), int(action["ht_end"])
    strike = action.get("ht_strike_frame")
    weapon = next((ob for ob in bpy.data.objects if "ht_weapon_part" in ob), None)
    frames, previous = [], {}
    for number in range(first, last + 1):
        scene.frame_set(number)
        bpy.context.view_layer.update()
        pose = {}
        for name in bones:
            values = r6_rig.read_values(r6_rig.local_transform(rig, name), previous.get(name))
            previous[name] = values[:3]
            pose[name] = tuple(round(v, 6) for v in values)
        if weapon:
            name = weapon["ht_weapon_part"]
            values = r6_rig.read_values(weapon_transform(rig, weapon), previous.get(name))
            previous[name] = values[:3]
            pose[name] = tuple(round(v, 6) for v in values)
        frames.append({"t": (number - first) / r6_rig.FPS, "pose": pose})
    clip = {
        "loop": bool(action.get("ht_loop", False)),
        "priority": str(action.get("ht_priority", "Action2")),
        "seconds": (last - first) / r6_rig.FPS,
        "frames": frames,
    }
    if strike is not None:
        clip["strike"] = (float(strike) - first) / r6_rig.FPS
    return clip


clips = {}
for path in sorted(glob.glob(os.path.join(HAND, "*.blend"))):
    if os.path.basename(path) == "r6_rig.blend":
        continue
    bpy.ops.wm.open_mainfile(filepath=path)
    scene = bpy.context.scene
    rig = bpy.data.objects[r6_rig.RIG_NAME]
    for action in bpy.data.actions:
        if "ht_start" not in action or not action.slots or action.get("ht_preview"):
            continue  # not a clip, or a preview made only to be looked at (a whole string, a sheet of poses)
        assert action.name not in clips, f"two actions are called {action.name}"
        clip = export_action(scene, rig, action)
        os.makedirs(os.path.join(HAND, "out"), exist_ok=True)
        with open(os.path.join(HAND, "out", action.name + ".dense.json"), "w", encoding="utf-8") as out:
            json.dump(clip, out)
        dense = len(clip["frames"])
        # Short clips keep every frame: thinning makes the keys uneven, and the Animator then blends
        # rotations differently (vault: Blender Mastery 1, section 6). Only long clips are thinned.
        clips[action.name] = bc.simplify(clip) if clip["seconds"] >= 1.0 else clip
        print(f"CLIP {action.name}: {dense} frames sampled, {len(clip['frames'])} kept, "
              f"{clip['seconds']:.3f} s, strike {clip.get('strike')}, joints {sorted(clip['frames'][0]['pose'])}")

assert clips, "no hand-keyed clips found"
# One module per kit: Studio refuses a script much past 185,000 characters. A clip whose name starts with a kit's
# prefix goes to that kit's file; the rest (the Boxer's and the shared ones) stay in AnimClipsHand.
# The Samurai's M1 string and stance carry the katana's own motion on every frame, so they get a module to themselves
# (the first matching prefix wins: the longer ones come first).
# The Samurai's other moves (v3, 2026-12-01) carry the katana too and would put AnimClipsHandSamurai over the limit.
# The guard breaks (2026-12-02) go to each kit's smaller module: AnimClipsHandGreataxe would pass the limit.
KIT_FILES = {"SamGuardBreak": "AnimClipsHandSamuraiMoves", "AxeGuardBreak": "AnimClipsHandGreataxeMoves",
             "BowGuardBreak": "AnimClipsHandArcherGuard",
             "SamCut": "AnimClipsHandSamuraiChain", "SamGuard": "AnimClipsHandSamuraiChain",
             "SamBlink": "AnimClipsHandSamuraiMoves", "SamDash": "AnimClipsHandSamuraiMoves",
             "SamRise": "AnimClipsHandSamuraiMoves", "SamSlam": "AnimClipsHandSamuraiMoves",
             "Sam": "AnimClipsHandSamurai", "AxeRise": "AnimClipsHandGreataxeMoves",
             "AxeDash": "AnimClipsHandGreataxeMoves", "AxeSlam": "AnimClipsHandGreataxeMoves", "Axe": "AnimClipsHandGreataxe",
             # the Archer's module neared the limit with its block rock (180k): its guard and block clips go apart
             "BowGuard": "AnimClipsHandArcherGuard", "BowBlock": "AnimClipsHandArcherGuard", "Bow": "AnimClipsHandArcher"}
groups = {"AnimClipsHand": {}}
for name, clip in clips.items():
    module = next((KIT_FILES[prefix] for prefix in KIT_FILES if name.startswith(prefix)), "AnimClipsHand")
    groups.setdefault(module, {})[name] = clip
for module, group in groups.items():
    source = bc.to_luau(group).replace(
        "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: animations/build_clips.py",
        "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: the .blend files in animations/hand/, written by\n"
        "-- animations/export_hand_clips.py (hand-keyed in Blender, sampled from the R6 rig at 60 fps).\n"
        "-- Same format as Config/AnimClips; AnimController merges it in.",
    )
    assert len(source) < bc.MAX_SCRIPT_CHARS, f"{module} is {len(source)} characters"
    target = os.path.join(os.path.dirname(TARGET), module + ".luau")
    with open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write(source)
    print("WROTE", target, len(source), "characters,", len(group), "clips")
