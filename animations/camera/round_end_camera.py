"""The round's end (design/combat-cinematics-plan.md, M4 light version + M5): two camera tracks keyed in Blender.

Run headless from the repository root:
    blender --background --factory-startup --python animations/camera/round_end_camera.py -- <out dir for stills>

Both tracks are keyed in ANCHOR SPACE (camera_kit's conventions: Roblox axes moved to Blender by M, 100 frames a
second, vertical FOV):
  * RoundEndLastBlow (1.5 s): the anchor is the WINNER's root, -Z pointing level toward where the round's last
    fighter crossed the ring-out line. Seen by everyone at RoundOver: over the winner's shoulder, looking out at the
    edge the last fighter went over, a slow push-in. (A first version anchored on the crossing and tilted down after
    the fall; at Roblox's gravity the body left the frame in under half a second and the shot was empty sky, so the
    shot keeps the winner in the foreground and the place of the last blow behind.)
  * RoundEndWinner (3.5 s): the anchor is the winner's root, -Z the way the winner faces. Three shots (the plan's
    starting values, from Armstrong's slab move 0:43.0-0:46.2): low and close on the legs, the rise from below to the
    face, the wide of the winner alone in the ring.
The camera is keyed pose by pose (key_camera: position, quaternion, lens) on Bezier keys with auto-clamped handles;
each cut is a CONSTANT key on the last frame of a shot and the next shot's first key on the following frame. The track
is then read back from the keyed camera at 60 rows a second and written to animations/camera/tracks/<name>.json
(README format, target at the origin and attacker behind it, so the anchor is identity and the rows ARE anchor space).
The stand-ins in the stills are plain R6-sized blocks, for framing only.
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
STILLS = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(HERE, "out", "round_end")

# Each shot: (start s, end s, [(t, cam, look, fov, roll), ...]) in anchor space (studs, Roblox axes). Keys inside a
# shot are eased by Bezier handles; shots meet at hard cuts.
SHOTS = {
    "RoundEndLastBlow": [
        (0.0, 1.5, [
            (0.0, (3.8, 2.4, 7.6), (1.2, -1.3, -24.0), 56, 0),
            (0.75, (3.55, 2.2, 6.8), (1.2, -1.7, -24.0), 53, 0.5),
            (1.5, (3.35, 2.05, 6.1), (1.2, -2.2, -24.0), 50, 1),
        ]),
    ],
    "RoundEndWinner": [
        (0.0, 1.3, [  # low and close on the legs
            (0.0, (1.7, -2.4, -4.8), (0.0, -1.9, 0.0), 50, 4),
            (1.3, (1.35, -2.35, -4.1), (0.0, -1.7, 0.0), 48, 4),
        ]),
        (1.3, 2.6, [  # the rise from below to the face and fists
            (1.3, (-1.0, -2.1, -5.4), (0.0, -0.3, 0.0), 44, -3),
            (2.6, (-1.35, 0.4, -6.1), (0.0, 1.55, 0.0), 43, 0),  # head clear of the top letterbox bar (film 1 cut it)
        ]),
        (2.6, 3.5, [  # the wide: alone in the ring
            (2.6, (5.0, 3.5, -18.0), (0.0, 0.4, 0.0), 48, 0),
            (3.5, (6.0, 4.4, -22.0), (0.0, 0.5, 0.0), 48, 0),
        ]),
    ],
}


def r6_block(name, offset):
    """An R6-sized stand-in made of boxes; `offset` is the root (torso centre) in anchor space."""
    parts = [
        ((0, 0, 0), (2, 2, 1)),  # torso
        ((0, 1.6, 0), (1.2, 1.2, 1.2)),  # head
        ((-1.5, 0, 0), (1, 2, 1)),
        ((1.5, 0, 0), (1, 2, 1)),
        ((-0.5, -2, 0), (1, 2, 1)),
        ((0.5, -2, 0), (1, 2, 1)),
    ]
    made = []
    for i, (p, s) in enumerate(parts):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"{name}_{i}"
        ob.location = kit.to_blender(Vector(offset) + Vector(p))
        ob.scale = (s[0], s[2], s[1])  # Roblox sizes (x, y up, z) -> Blender (x, y = Roblox z, z up)
        made.append(ob)
    return made


def key_track(scene, name):
    cam = kit.new_camera(scene, "Cam_" + name)
    shots = SHOTS[name]
    holds = set()  # the last key of every shot but the final one: held flat until the cut
    for si, (_start, _end, keys) in enumerate(shots):
        for ki, (t, eye, look, fov, roll) in enumerate(keys):
            frame = kit.frame_of(t)
            if si > 0 and ki == 0:
                frame += 1  # the cut: the new shot arrives on the frame after the last shot's final key
            if ki == len(keys) - 1 and si < len(shots) - 1:
                holds.add(frame)
            kit.key_camera(cam, frame, eye, look, fov, roll)
    # Set every key's interpolation outright: Blender gives a new key the interpolation of the key before it, so a
    # hold would otherwise spread into the next shot (it did: the rise and the wide came out as still frames).
    # A shot's first and last keys get flat handles a third of the way to their neighbour inside the shot (the shot
    # eases in and out on its own); keys inside a shot stay auto-clamped. Auto handles at a shot's ends read across
    # the cut and made the rise surge, stall and surge again.
    ends = set(holds)
    for si, (_s, _e, keys) in enumerate(shots):
        ends.add(kit.frame_of(keys[0][0]) + (1 if si > 0 else 0))
        ends.add(kit.frame_of(keys[-1][0]))
    for owner in (cam, cam.data):
        for fc in kit.fcurves_of(owner):
            pts = list(fc.keyframe_points)
            for p in pts:
                p.interpolation = "CONSTANT" if any(abs(p.co.x - h) < 0.5 for h in holds) else "BEZIER"
                p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
            fc.update()
            pts = list(fc.keyframe_points)  # re-read: update() moves them, and old references write to the wrong keys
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
            "cutJump": 2, "rows": rows}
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
    winner = r6_block("Winner", (0, 0, 0))  # at the anchor, facing -Z
    cam = key_track(scene, "RoundEndWinner")
    report["RoundEndWinner"] = bake(scene, cam, "RoundEndWinner")
    stills(scene, cam, "winner", [0.0, 0.65, 1.29, 1.32, 1.95, 2.58, 2.62, 3.05, 3.5])
    # the last blow: the winner stays (seen from behind); a stand-in for the last fighter just past the edge
    r6_block("Out", (0, -6, -26))
    cam2 = key_track(scene, "RoundEndLastBlow")
    report["RoundEndLastBlow"] = bake(scene, cam2, "RoundEndLastBlow")
    stills(scene, cam2, "lastblow", [0.0, 0.75, 1.5])
    print("BAKED", json.dumps(report))


main()
