"""Onion skins of our clips: a STUDY picture (not game art) that puts a whole move into one still, the way the
reference ghost trails (study/refs/r6_fight_anim/tools/trails.py) put a video into one.

For each clip in a JSON of baked clips (lune/dump_kit_clips.luau writes animations/hand/out/kit_clips.json), the
R6 rig is posed every `step` frames and each pose is left behind as a see-through copy tinted by time: blue first,
through green and yellow, to red last. The strike frame is drawn solid white-outlined. Two views per clip, side by
side: the GAME CAMERA (behind and a little above the fighter, as players see their own moves) and the TRUE SIDE.
A row of the key poses (every pose where the motion nearly stops, plus the strike) is drawn underneath as solid
figures, so the held poses can be read on their own.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/onion.py -- <clips.json> <out dir> [clip ...]

Writes <out dir>/<clip>_onion.png (1600 x 900).
"""
import colorsys
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6_rig  # noqa: E402


STEP = 3  # frames between ghosts (20 a second)
W, H = 800, 620


def time_colour(t):
    r, g, b = colorsys.hsv_to_rgb(0.66 * (1 - t), 0.85, 1.0)
    return (r, g, b, 1.0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_object_outline = True
    scene.display.shading.object_outline_color = (0.05, 0.05, 0.05)
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("w")
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.93, 0.93, 0.9)
    scene.render.resolution_x, scene.render.resolution_y = W, H
    return scene


def floor(scene):
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    plane = bpy.context.active_object
    plane.color = (0.82, 0.82, 0.78, 1)
    # 4-stud tiles as thin lines, so distance travelled reads
    for i in range(-5, 6):
        for axis in (0, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 4 if axis == 0 else 0, i * 4 if axis == 1 else 0, 0.01))
            line = bpy.context.active_object
            line.scale = (0.03, 40, 0.01) if axis == 0 else (40, 0.03, 0.01)
            line.color = (0.6, 0.6, 0.56, 1)


def ghost(scene, rig, body, pose, colour, alpha):
    r6_rig.set_pose(rig, pose)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = body.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(evaluated)
    obj = bpy.data.objects.new("ghost", mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world = body.matrix_world.copy()
    obj.color = (colour[0], colour[1], colour[2], alpha)
    return obj


def camera(scene, name, location, target, lens=35, ortho=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = location
    direction = Vector(target) - Vector(location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cam


def render(scene, cam, path):
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def motion(a, b):
    total = 0.0
    for joint, va in a.items():
        vb = b.get(joint, va)
        total += sum(abs(x - y) for x, y in zip(va[:3], vb[:3])) + 20 * sum(abs(x - y) for x, y in zip(va[3:], vb[3:]))
    return total




def feet(rig):
    """Each foot's lowest corner above the floor (studs), from the posed rig: (right, left)."""
    out = []
    parts = r6_rig.part_matrices(rig)
    for leg in ("Right Leg", "Left Leg"):
        m = parts[leg]
        low = min((m @ Vector((x, -1.0, z))).y for x in (-0.5, 0.5) for z in (-0.5, 0.5))
        out.append(r6_rig.ROOT_HEIGHT + low)
    return out


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    clips_path, out_dir = os.path.abspath(args[0]), os.path.abspath(args[1])  # Blender reads "//" paths oddly
    wanted = args[2:]
    os.makedirs(out_dir, exist_ok=True)
    with open(clips_path, encoding="utf-8") as f:
        clips = json.load(f)
    for name in sorted(clips):
        if wanted and name not in wanted:
            continue
        clip = clips[name]
        frames = clip["frames"]
        n = len(frames)
        strike = clip.get("strike")
        strike_index = None
        if strike is not None:
            strike_index = min(range(n), key=lambda i: abs(frames[i]["t"] - strike))

        scene = reset()
        floor(scene)
        rig, body = r6_rig.build_rig()
        body.hide_render = True
        picks = list(range(0, n, STEP))
        foot_log = []
        if picks[-1] != n - 1:
            picks.append(n - 1)
        # the root moves nowhere in these clips; the character faces -Y in Blender (Roblox -Z forward)
        for i in picks:
            t = i / max(n - 1, 1)
            alpha = 0.95 if i == strike_index else 0.35
            g = ghost(scene, rig, body, frames[i]["pose"], time_colour(t), alpha)
            foot_log.append((frames[i]["t"], *feet(rig)))
        if strike_index is not None and strike_index not in picks:
            ghost(scene, rig, body, frames[strike_index]["pose"], (1, 1, 1, 1), 0.95)
        scene.display.shading.show_xray = False
        # Workbench draws object-colour alpha as see-through only with xray off and transparency on
        scene.display.shading.color_type = "OBJECT"
        scene.render.film_transparent = False
        # the game camera: behind the fighter (+Y in Blender is behind, since it faces -Y), above the head
        behind = camera(scene, "behind", (3.0, 13.0, 7.0), (0, -1.5, 2.4), lens=40)
        side = camera(scene, "side", (20.0, -1.0, 2.6), (0, -1.0, 2.6), ortho=10.5)
        tmp = os.path.join(out_dir, "_tmp")
        os.makedirs(tmp, exist_ok=True)
        render(scene, behind, os.path.join(tmp, name + "_behind.png"))
        render(scene, side, os.path.join(tmp, name + "_side.png"))

        # key poses: local minima of motion between neighbouring frames, plus the strike, as solid figures in a row
        speeds = [motion(frames[i]["pose"], frames[min(i + 1, n - 1)]["pose"]) for i in range(n)]
        keys = [0]
        for i in range(1, n - 1):
            if speeds[i] <= speeds[i - 1] and speeds[i] <= speeds[i + 1] and i - keys[-1] >= 4:
                keys.append(i)
        if strike_index is not None and strike_index not in keys:
            keys.append(strike_index)
        keys.append(n - 1)
        # the filmstrip shows every STEP-th frame (and the strike), so spacing and holds read along the row
        keys = sorted(set(picks + ([strike_index] if strike_index is not None else [])))[:16]
        for obj in list(scene.collection.objects):
            if obj.name.startswith("ghost"):
                bpy.data.objects.remove(obj)
        spacing = 4.0
        for k, i in enumerate(keys):
            g = ghost(scene, rig, body, frames[i]["pose"], time_colour(i / max(n - 1, 1)), 1.0)
            g.location.x -= (k - (len(keys) - 1) / 2) * spacing
        scene.render.resolution_x, scene.render.resolution_y = 1600, 300
        # three-quarter from behind (the camera players swing to in combos), orthographic so every figure is equal size
        strip = camera(scene, "strip", (14.0, 22.0, 7.0), (0, 0, 2.4), ortho=len(keys) * spacing * 0.95)
        render(scene, strip, os.path.join(tmp, name + "_strip.png"))
        labels = ",".join(f"{frames[i]['t']:.2f}" for i in keys)
        with open(os.path.join(tmp, name + "_keys.txt"), "w") as f:
            f.write(f"{name}: {n} frames ({frames[-1]['t']:.2f} s), strike {strike}, key poses at {labels}\n")
            f.write("  feet (t: right, left above floor): ")
            f.write("  ".join(f"{t:.2f}: {r:+.2f} {lft:+.2f}" for t, r, lft in foot_log) + "\n")
        print("rendered", name)
        print("FEET", name, " ".join(f"{t:.2f}:{r:+.2f}/{lft:+.2f}" for t, r, lft in foot_log))


if __name__ == "__main__":
    main()
