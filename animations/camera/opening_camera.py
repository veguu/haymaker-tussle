"""The round's opening (design/combat-cinematics-plan.md, M1): two camera tracks keyed in Blender.

Run headless from the repository root:
    blender --background --factory-startup --python animations/camera/opening_camera.py -- <out dir for stills>

Keyed in ANCHOR SPACE like round_end_camera.py (camera_kit's conventions: Roblox axes moved to Blender, 100 frames a
second, vertical FOV; Bezier keys, a cut is a CONSTANT key on a shot's last frame):
  * OpeningArena (1.4 s, everyone): the anchor is the arena's centre at standing height, -Z the map's chosen facing
    (a bearing per map in RoundEndCinematic.opening). All four arenas are the same 180-stud circle with the spawn ring
    at 0.9 of it (MapEnvironments `arena`), so one keyed track serves every map; no Blender file of the current maps
    exists to key over (only their build scripts), so the stills show a stand-in disc and the shot is judged on the
    real map in Studio. A slow drift past the ring from high outside its edge, the whole circle in frame.
  * OpeningFighter (2.0 s, fighters only, from 1.4 s of the opening): the anchor is YOUR root at the start of
    Starting, -Z the way you face (the middle: every spawn faces it). Low and close, front and to one side, looking
    up at the fists and face (the plan's shot 2, 1.3 s); then one move that rises and swings round behind your
    shoulder (shot 3, 0.55 s) and settles on the play view for the last 0.15 s.
The play view is the game camera as measured for the map renders (design/maps/suite/castle_map_render.py: 12 studs
back, 7.7 up, 13.5 degrees down, field of view 70). Stand-ins are R6-sized blocks.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camera_kit as kit  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
TRACKS = os.path.join(ROOT, "animations", "camera", "tracks")
STILLS = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(HERE, "out", "opening")

RING = 180  # the arena's radius, every map
SPAWN = 162  # the spawn ring (0.9 of it)
PLAY_EYE = (0.0, 7.7, 12.0)  # the play view behind your root
PLAY_LOOK = (0.0, 7.7 - 12.0 * math.tan(math.radians(13.5)), 0.0)  # 13.5 degrees down

SHOTS = {
    "OpeningArena": [
        (0.0, 1.4, [
            (0.0, (-62.0, 106.0, 262.0), (0.0, -12.0, -20.0), 56, 0),
            (1.4, (-28.0, 99.0, 258.0), (0.0, -11.0, -20.0), 54, 0),
        ]),
    ],
    "OpeningFighter": [
        (0.0, 1.3, [  # low and close: knee height, front and to one side, looking up at the fists and face
            (0.0, (2.2, -1.7, -5.0), (0.0, 0.7, 0.0), 50, 3),
            (1.3, (1.8, -1.6, -4.3), (0.0, 0.9, 0.0), 48, 3),
        ]),
        (1.3, 2.0, [  # the return: rises and swings round behind the shoulder onto the play view
            (1.3, (1.8, -1.6, -4.3), (0.0, 0.9, 0.0), 48, 3),
            (1.5, (5.6, 0.6, -3.8), (0.0, 1.2, 0.0), 54, 1),  # out to the side first, clear of the arm
            (1.68, (8.5, 4.2, 4.6), (0.0, 2.6, -6.0), 64, 0),
            (1.85, PLAY_EYE, PLAY_LOOK, 70, 0),
            (2.0, PLAY_EYE, PLAY_LOOK, 70, 0),
        ]),
    ],
}
# OpeningFighter's two parts are one move (no cut between them): the first key of the return repeats the last key of
# the low shot, so key_track keys it on the same frame instead of the frame after.
NO_CUT = {"OpeningFighter"}


def r6_block(name, offset, colour=(0.85, 0.85, 0.85, 1)):
    parts = [
        ((0, 0, 0), (2, 2, 1)),
        ((0, 1.6, 0), (1.2, 1.2, 1.2)),
        ((-1.5, 0, 0), (1, 2, 1)),
        ((1.5, 0, 0), (1, 2, 1)),
        ((-0.5, -2, 0), (1, 2, 1)),
        ((0.5, -2, 0), (1, 2, 1)),
    ]
    mat = bpy.data.materials.new(name + "_mat")
    mat.diffuse_color = colour
    made = []
    for i, (p, s) in enumerate(parts):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"{name}_{i}"
        ob.location = kit.to_blender(Vector(offset) + Vector(p))
        ob.scale = (s[0], s[2], s[1])
        ob.data.materials.append(mat)
        made.append(ob)
    return made


def key_track(scene, name):
    cam = kit.new_camera(scene, "Cam_" + name)
    shots = SHOTS[name]
    holds, ends = set(), set()
    for si, (_start, _end, keys) in enumerate(shots):
        for ki, (t, eye, look, fov, roll) in enumerate(keys):
            frame = kit.frame_of(t)
            if si > 0 and ki == 0 and name not in NO_CUT:
                frame += 1
            if ki == len(keys) - 1 and si < len(shots) - 1 and name not in NO_CUT:
                holds.add(frame)
            kit.key_camera(cam, frame, eye, look, fov, roll)
        ends.add(kit.frame_of(keys[0][0]) + (1 if si > 0 and name not in NO_CUT else 0))
        ends.add(kit.frame_of(keys[-1][0]))
    for owner in (cam, cam.data):
        for fc in kit.fcurves_of(owner):
            for p in fc.keyframe_points:
                p.interpolation = "CONSTANT" if any(abs(p.co.x - h) < 0.5 for h in holds) else "BEZIER"
                p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
            fc.update()
            pts = list(fc.keyframe_points)
            for i, p in enumerate(pts):
                if not any(abs(p.co.x - e) < 0.5 for e in ends):
                    continue
                p.handle_left_type = p.handle_right_type = "FREE"
                left = pts[i - 1].co.x if i > 0 else p.co.x - 3
                right = pts[i + 1].co.x if i + 1 < len(pts) else p.co.x + 3
                p.handle_left = (p.co.x - max(1.0, (p.co.x - left) / 3), p.co.y)
                p.handle_right = (p.co.x + max(1.0, (right - p.co.x) / 3), p.co.y)
    return cam


def set_time(scene, seconds):
    f = seconds * kit.FPS
    scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))


def bake(scene, cam, name):
    length = SHOTS[name][-1][1]
    rows = []
    for i in range(int(round(length * 60)) + 1):
        set_time(scene, i / 60)
        pos, forward, fov, roll = kit.read_camera(cam)
        look = pos + forward * 10
        rows.append([i, round(pos.x, 4), round(pos.y, 4), round(pos.z, 4), round(look.x, 4), round(look.y, 4),
                     round(look.z, 4), round(roll, 3), round(fov, 3)])
    data = {"name": name, "fps": 60, "firstFrame": 0, "start": 0, "target": [0, 0, 0], "attacker": [0, 0, 1],
            "cutJump": 2 if name not in NO_CUT else 50, "rows": rows}
    os.makedirs(TRACKS, exist_ok=True)
    with open(os.path.join(TRACKS, name + ".json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))
    return len(rows)


def stills(scene, cam, name, times):
    os.makedirs(STILLS, exist_ok=True)
    scene.camera = cam
    for t in times:
        set_time(scene, t)
        scene.render.filepath = os.path.join(STILLS, f"{name}_{int(round(t * 100)):03d}.png")
        bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    kit.setup_scene(scene)
    report = {}
    # the arena: a stand-in disc of the ring's size at the floor (-3 under the anchor), fighters on the spawn ring
    for ob in scene.objects:
        if ob.type == "MESH":
            ob.hide_render = True
    bpy.ops.mesh.primitive_cylinder_add(radius=RING, depth=6, vertices=128)
    disc = bpy.context.active_object
    disc.location = kit.to_blender(Vector((0, -6, 0)))
    grass = bpy.data.materials.new("Disc")
    grass.diffuse_color = (0.42, 0.62, 0.36, 1)
    disc.data.materials.append(grass)
    crowd = []
    for i in range(8):
        a = math.tau * i / 8 + 0.2
        crowd += r6_block(f"Spawn{i}", (SPAWN * math.sin(a), 0, SPAWN * math.cos(a)), (0.2, 0.2, 0.25, 1))
    cam = key_track(scene, "OpeningArena")
    report["OpeningArena"] = bake(scene, cam, "OpeningArena")
    stills(scene, cam, "arena", [0.0, 0.7, 1.4])
    for ob in [disc] + crowd:
        ob.hide_render = True
    # your fighter at the anchor facing -Z (the middle), on the stud floor, with two neighbours on the spawn ring
    for ob in scene.objects:
        if ob.name.startswith("Floor"):
            ob.hide_render = False
    r6_block("You", (0, 0, 0), (0.15, 0.15, 0.18, 1))
    step = 2 * SPAWN * math.sin(math.tau / 50)  # neighbours about 20 studs apart, as 25 spawns on the ring would be
    r6_block("Left", (-step, 0, 1.2), (0.5, 0.3, 0.3, 1))
    r6_block("Right", (step, 0, 1.2), (0.3, 0.3, 0.5, 1))
    cam2 = key_track(scene, "OpeningFighter")
    report["OpeningFighter"] = bake(scene, cam2, "OpeningFighter")
    stills(scene, cam2, "fighter", [0.0, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0])
    print("BAKED", json.dumps(report))


main()
