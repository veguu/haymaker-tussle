"""Films two R6 clips side by side against a target, from behind (the game's camera) and from the side.

blender -b --factory-startup --python gold/anim/film.py -- <out folder> <clips.json:id:hit frame:travel> <the same for the other>
travel is the game's lunge, studs forward by frame: 34=0,40=1.6. Add a height for a fall: 0=0/7,37=8/0
THROW=up in the environment throws the target up instead of back, and stands it closer. THROW=down only staggers it.
HITS=9,28,47,70 films a string: every hit but the last pushes the target 3.5 studs, the last one throws it.
THROW=punch has the target throw a punch that is knocked aside at frame 7 (for a counter).
Then: ffmpeg -framerate 60 -i <out>/%04d.png film.mp4      The target is 3.9 studs past the lunge and is thrown from the hit frame on.
"""

import math
import os
import sys

import bpy
import mathutils
import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

THROW = os.environ.get("THROW")
HITS = [float(h) for h in os.environ.get("HITS", "").split(",") if h]
REACH = {"up": 3.3, "down": 3.4}.get(THROW, 3.9)
out, *specs = sys.argv[sys.argv.index("--") + 1 :]
os.makedirs(out, exist_ok=True)
takes, heights = [], []
for spec in specs:
    path, clip_id, hit, travel = spec.rsplit(":", 3)
    steps = [tuple(map(float, step.split("/")[0].split("="))) for step in travel.split(",")]
    heights.append([(float(step.split("=")[0]), float(step.split("/")[1]) if "/" in step else 0.0) for step in travel.split(",")])
    takes.append((next(c for c in R.load(path)[0] if c.id == clip_id), float(hit), steps))

scene = bpy.context.scene
for item in list(bpy.data.objects):
    bpy.data.objects.remove(item)
scene.render.engine = "BLENDER_WORKBENCH"
shade = scene.display.shading
shade.light, shade.color_type, shade.show_cavity, shade.show_shadows = "STUDIO", "OBJECT", True, True
shade.show_object_outline = True
scene.world = bpy.data.worlds.new("World")
shade.background_type, shade.background_color = "VIEWPORT", (0.62, 0.78, 0.9)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1280, 1000
scene.render.image_settings.file_format = "PNG"

TO = np.eye(4)
TO[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
SKIN, SHIRT, TROUSERS = (0.93, 0.76, 0.6), (0.16, 0.17, 0.2), (0.1, 0.11, 0.14)
FIGHTER = {"Torso": SHIRT, "Head": SKIN, "Right Arm": (0.85, 0.2, 0.15), "Left Arm": SKIN, "Right Leg": TROUSERS, "Left Leg": TROUSERS}
TARGET = dict.fromkeys(FIGHTER, (0.95, 0.6, 0.12))


def box(name, size, colour):
    mesh = bpy.data.meshes.new(name)
    corners = [(a * size[0] / 2, b * size[1] / 2, c * size[2] / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    item = bpy.data.objects.new(name, mesh)
    item.color = (*colour, 1)
    scene.collection.objects.link(item)
    return item


def body(colours):
    return {part: box(part, R.SIZES[part], colour) for part, colour in colours.items()}


GAP = 40.0  # the two takes stand this far apart, each with its own cameras
sets = []
for n, (clip, hit, steps) in enumerate(takes):
    floor = box("Floor", (30, 0.2, 110), (0.46, 0.66, 0.42))
    for line in range(-2, 12):  # stripes, or a dash over plain grass looks like standing still
        stripe = box("Stripe", (30, 0.22, 0.5), (0.38, 0.57, 0.35))
        stripe.matrix_world = mathutils.Matrix((TO @ np.array([[1, 0, 0, n * GAP], [0, 1, 0, -3.1], [0, 0, 1, -line * 5], [0, 0, 0, 1.0]])).tolist())
    floor.matrix_world = mathutils.Matrix((TO @ np.array([[1, 0, 0, n * GAP], [0, 1, 0, -3.1], [0, 0, 1, -25], [0, 0, 0, 1.0]])).tolist())
    sets.append((clip, hit, body(FIGHTER), body(TARGET), n * GAP, steps))


def put(items, pose, where):
    for part, item in items.items():
        item.matrix_world = mathutils.Matrix((TO @ where @ pose[part]).tolist())


def camera(eye, look):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    eye, look = TO[:3, :3] @ np.array(eye, float), TO[:3, :3] @ np.array(look, float)
    cam.location = eye
    cam.rotation_euler = mathutils.Vector(look - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(60)
    return cam


views = []
for _, _, _, _, x, _ in sets:
    views.append((camera((x + 2.2, 3.4, 9.5), (x + 0.4, 0.2, -3)), camera((x + 12.5, 1.2, -2.8), (x, -0.6, -2.9))))

stand = {p: (np.array(m)) for p, m in R.Clip({"id": "", "name": "", "loop": False, "keys": []}).pose(0).items()}
length = max(c.length for c, *_ in takes) + 0.25
scene.render.resolution_x, scene.render.resolution_y = 640, 480
for f in range(int(length * 60)):
    for (clip, hit, me, target, x, steps), fall in zip(sets, heights):
        where = np.eye(4)
        where[0, 3], where[1, 3] = x, np.interp(f, *zip(*fall))
        where[2, 3] = -np.interp(f, *zip(*steps))
        put(me, clip.pose(min(f / 60, clip.length)), where)
        t = max(0.0, (f - hit) / 60)
        back = np.eye(4)
        tip = math.radians(min(t * 420, 38))
        rise, away = 0.35 * math.sin(min(t * 6, math.pi)), 22 * (1 - math.exp(-2.6 * t)) / 2.6
        if THROW == "up":
            rise, away = max(0.0, 26 * t - 32 * t * t), 3 * min(t, 0.8)
        elif THROW == "down":
            rise, away, tip = 0.0, 2.5 * (1 - math.exp(-5 * t)), math.radians(min(t * 300, 22))
        back[:3, :3] = [[-math.cos(0), 0, 0], [0, math.cos(tip), math.sin(tip)], [0, math.sin(tip), -math.cos(tip)]]
        back[:3, 3] = (x, rise, -REACH - np.interp(hit, *zip(*steps)) - away)
        if HITS and f < HITS[-1]:
            jolt = max((math.exp(-(f - h) / 4) for h in HITS if f >= h), default=0.0)
            back[:3, :3] = [[-1, 0, 0], [0, math.cos(0.22 * jolt), math.sin(0.22 * jolt)], [0, math.sin(0.22 * jolt), -math.cos(0.22 * jolt)]]
            back[1, 3] = 0.0
        if HITS:
            pushed = 3.5 * sum(min(max(f - h, 0.0) / 9, 1.0) for h in HITS[:-1])
            away = 22 * (1 - math.exp(-2.6 * max(0.0, f - HITS[-1]) / 60)) / 2.6
            back[2, 3] = -REACH - np.interp(HITS[0], *zip(*steps)) - pushed - away
        shown = stand
        if THROW == "punch":
            lift, side = np.radians(np.interp(f, [1, 7, 14, 24], [0, 92, 80, 20])), np.radians(np.interp(f, [6, 10, 24], [0, 48, 20]))
            up = np.array([[1, 0, 0], [0, math.cos(lift), -math.sin(lift)], [0, math.sin(lift), math.cos(lift)]])
            over = np.array([[math.cos(side), 0, math.sin(side)], [0, 1, 0], [-math.sin(side), 0, math.cos(side)]])
            arm = np.eye(4)
            arm[:3, :3] = over @ up
            arm[:3, 3] = np.array([1.5, 0.6, 0]) + arm[:3, :3] @ np.array([0, -0.6, 0])
            shown = {**stand, "Right Arm": arm}
        put(target, shown, back)
    for n, (behind, side) in enumerate(views):
        for v, cam in enumerate((behind, side)):
            scene.camera = cam
            if f == 0:
                cam["home"], cam["low"] = cam.location.y, cam.location.z
            eased = [np.interp(f - lag, *zip(*sets[n][5])) for lag in range(9)]
            cam.location.y = cam["home"] + float(np.mean(eased))  # the camera follows the dash, a little behind
            cam.location.z = cam["low"] + 0.75 * float(np.interp(f, *zip(*heights[n])))
            scene.render.filepath = os.path.join(out, f"{n}{v}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
