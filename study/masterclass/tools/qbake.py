"""Bake a q_rig master (.blend) to bodies.json, the format twobody.py, moon_clips.py and the scene player read.

"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b <master.blend> --python study/masterclass/tools/qbake.py --
    [--rigs Fighter,Target] [--out <bodies.json>] [--cam CrossCam] [--objects A,B] [--from F --to F] [--D 9.5]

Written for the Cross Burn rebuild and the Moonburst fifth version (both keyed on animations/hand/q_rig.py rigs); the only
earlier writer, moon_blender.py (v4), read its own old rigs. Same format as that file:

- each body is a list of frames; each frame maps the six parts to a row-major 4x4 in Roblox axes (x right, y up, z back),
  relative to the body's root. The readers put the first body's root at (0, 3, 0) facing -z, and the second's at (0, 3, -D)
  turned round (diag(-1, 1, -1)) to face the first. So a part's world frame W (Roblox axes, read through
  q_rig.part_world and r6_rig.M inverse) is stored as root^-1 @ W, whatever the rig objects' own transforms are.
- "fps", "end", "D", "events" (the scene's timeline markers, name -> frame), and with --cam the camera as "Cam" (position,
  then the 3x3 rotation row by row, Roblox axes) and "Fov" (vertical degrees) and "Look" (the camera's numeric custom properties per
  frame: a grade keyed on it). With --objects, "Objects": name -> rows of {"m": the object's world 4x4 in Roblox axes,
  "hide": its hide_render, "p": its numeric custom properties} (props such as the wound, floor marks and loose parts).

D defaults to the second rig object's distance along -z (Roblox) from the first; --D overrides it.
After writing, it rebuilds every part from the file and prints the worst difference against the rig (should be < 0.0001),
and the lowest leg corner per body (the floor is y = 0; a planted sole reads about 0).
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "animations", "hand")))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
MI = r6_rig.M.inverted()
FLIP = Matrix.Diagonal((-1, 1, -1, 1))

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rigs", default="Fighter,Target")
ap.add_argument("--out")
ap.add_argument("--cam")
ap.add_argument("--objects", default="")
ap.add_argument("--from", dest="first", type=int)
ap.add_argument("--to", dest="last", type=int)
ap.add_argument("--D", type=float)
a = ap.parse_args(argv)

sc = bpy.context.scene
rigs = [bpy.data.objects[n] for n in a.rigs.split(",")]
first = sc.frame_start if a.first is None else a.first
last = sc.frame_end if a.last is None else a.last
out = a.out or os.path.join(os.path.dirname(bpy.data.filepath), "bodies.json")

sc.frame_set(first)
if a.D is not None:
    D = a.D
elif len(rigs) > 1:
    D = -((MI @ rigs[1].matrix_world).translation - (MI @ rigs[0].matrix_world).translation).z
else:
    D = 0.0
roots = [Matrix.Translation((0, 3, 0)), Matrix.Translation((0, 3, -D)) @ FLIP][: len(rigs)]
if len(rigs) > 2:
    sys.exit("qbake: at most two bodies (the readers place two)")


def flat(m, nd=5):
    return [round(m[i][j], nd) for i in range(4) for j in range(4)]


def props_of(ob):
    """the object's numeric custom properties (a prop's stage, crack, flood; the camera's look), as keyed on this frame"""
    return {k: round(float(ob[k]), 4) for k in ob.keys() if isinstance(ob[k], (int, float)) and not k.startswith("_")}


def world_parts(rig):
    return {p: MI @ q_rig.part_world(rig, p) for p in PARTS}


bake = {r.name: [] for r in rigs}
truth = {r.name: [] for r in rigs}
cam = bpy.data.objects[a.cam] if a.cam else None
if cam:
    bake["Cam"], bake["Fov"] = [], []
objs = [bpy.data.objects[n] for n in a.objects.split(",") if n]
if objs:
    bake["Objects"] = {o.name: [] for o in objs}

for f in range(first, last + 1):
    sc.frame_set(f)
    for r, root in zip(rigs, roots):
        w = world_parts(r)
        truth[r.name].append(w)
        bake[r.name].append({p: flat(root.inverted() @ w[p]) for p in PARTS})
    if cam:
        C = MI @ cam.matrix_world
        bake["Cam"].append([round(C[i][3], 4) for i in range(3)] + [round(C[i][j], 5) for i in range(3) for j in range(3)])
        d = cam.data
        if d.sensor_fit == "VERTICAL":
            fov = 2 * math.atan(d.sensor_height / 2 / d.lens)
        else:  # horizontal or auto (wide frame): the vertical angle from the horizontal one and the frame's shape
            fov = 2 * math.atan(math.tan(d.angle_x / 2) * sc.render.resolution_y / sc.render.resolution_x)
        bake["Fov"].append(round(math.degrees(fov), 3))
        bake.setdefault("Look", []).append(props_of(cam))
    for o in objs:
        bake["Objects"][o.name].append({"m": flat(MI @ o.matrix_world @ r6_rig.M), "hide": bool(o.hide_render), "p": props_of(o)})

events = {m.name: m.frame for m in sc.timeline_markers}
with open(out, "w") as fh:
    json.dump({"fps": round(sc.render.fps / sc.render.fps_base), "start": first, "end": last, "D": round(D, 4),
               "events": events, **bake}, fh)

# proof: rebuild each part's world frame from the file and compare with the rig; the lowest leg corner per body
d = json.load(open(out))
worst = 0.0
corners = [Vector((x, -1, z)) for x in (-0.5, 0.5) for z in (-0.5, 0.5)]
for r, root in zip(rigs, roots):
    low = (9e9, None)
    for i, row in enumerate(d[r.name]):
        for p in PARTS:
            m = Matrix([row[p][k * 4:(k + 1) * 4] for k in range(4)])
            w = root @ m
            worst = max(worst, max(abs(w[i2][j] - truth[r.name][i][p][i2][j]) for i2 in range(3) for j in range(4)))
            if "Leg" in p:
                y = min((w @ c).y for c in corners)
                if y < low[0]:
                    low = (y, first + i)
    print("qbake  %s: lowest leg corner %.3f on frame %d" % (r.name, low[0], low[1]))
print("qbake  %s -> %s  frames %d-%d, D %.2f, bodies %s%s%s, events %s"
      % (bpy.data.filepath, out, first, last, D, ",".join(r.name for r in rigs), ", camera " + cam.name if cam else "",
         ", objects " + ",".join(o.name for o in objs) if objs else "", ",".join(sorted(events)) or "none"))
print("qbake  rebuilt from the file: worst difference %.6f" % worst)
if worst > 1e-4:
    sys.exit("qbake: the file does not rebuild the rig")
