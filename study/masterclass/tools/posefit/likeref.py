"""Blender: render an R6 pose the way the reference shows its rig (white, rounded edges, warm key light, dark warm
background) from a fitted camera, at the reference crop's size, so the two can be compared like for like.
  blender -b --factory-startup --python likeref.py -- <fit.json | clip.json:id@frame> <camfit.json> <out.png>
The pose comes from a posefit json (its key values) or from a clip at a frame (60 fps)."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

S = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [S, "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/gold/tools"]
import r6_clips as R  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
src, camfit, out = args
cam_v = json.load(open(camfit))["cam"]


def world_from_values(v):
    def rx(a):
        a = math.radians(a)
        return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])

    def ry(a):
        a = math.radians(a)
        return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])

    def rz(a):
        a = math.radians(a)
        return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])

    w = {}
    for part in ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"):
        parent, c0, c1 = R.JOINTS[part]
        t = np.eye(4)
        a = v[part]
        t[:3, :3] = rx(a[0]) @ ry(a[1]) @ rz(a[2])
        t[:3, 3] = a[3:]
        w[part] = (w[parent] if parent else np.eye(4)) @ c0 @ t @ R.INVERSE[part]
    return w


if src.endswith(".json") and ":" not in os.path.basename(src):
    wd = world_from_values(json.load(open(src))["pose"])
else:
    path, rest = src.rsplit(":", 1)
    cid, frame = rest.split("@")
    clip = R.Clip(next(x for x in json.load(open(path)) if x["id"] == cid))
    wd = {k: np.array(m) for k, m in clip.pose(int(frame) / 60).items()}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 384, 540
scene.render.film_transparent = False
B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox (x, y up, z back) to Blender (x, y back->-z up)

mat = bpy.data.materials.new("Rig")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.86, 0.80, 0.86, 1)
bsdf.inputs["Roughness"].default_value = 0.45
for part, m in wd.items():
    sx, sy, sz = R.SIZES[part]
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    o.matrix_world = B @ Matrix([list(r) for r in m])
    bev = o.modifiers.new("Bevel", "BEVEL")
    bev.width, bev.segments = 0.12, 4
    if part == "Head":
        o.scale = (0.85, 1.0, 0.85)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
# floor disc and floor
bpy.ops.mesh.primitive_cylinder_add(radius=2.2, depth=0.05, location=(0, 0, -3.0))
disc = bpy.context.active_object
dm = bpy.data.materials.new("Disc")
dm.use_nodes = True
dm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.88, 0.8, 1)
disc.data.materials.append(dm)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -3.03))
fl = bpy.context.active_object
fm = bpy.data.materials.new("Floor")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.08, 0.03, 1)
fl.data.materials.append(fm)
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.09, 0.03, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
sun.data.energy, sun.data.color = 3.2, (1.0, 0.82, 0.68)
scene.collection.objects.link(sun)

# the fitted camera (same maths as posefit2.camera / project)
look = wd["Torso"][:3, 3] - np.array([0, 0.5, 0])
az, el = math.radians(cam_v["az"]), math.radians(cam_v["el"])
d = np.array([math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)])
eye = look + d * cam_v["dist"]
f = (look - eye) / np.linalg.norm(look - eye)
r = np.cross(f, [0, 1, 0])
r /= np.linalg.norm(r)
u = np.cross(r, f)
rot = np.stack([r, u, -f], 1)
cm = np.eye(4)
cm[:3, :3], cm[:3, 3] = rot, eye
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
scene.collection.objects.link(cam)
cam.matrix_world = B @ Matrix([list(x) for x in cm])
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 36.0
cam.data.lens = 18.0 / math.tan(math.radians(cam_v["fov"]) / 2)
cam.data.shift_x = -cam_v["sx"] / 540
cam.data.shift_y = cam_v["sy"] / 540
scene.camera = cam
# key light from above the camera's left shoulder, a soft fill from its right, like the reference's warm studio
for name, side, up, energy in (("Key", -0.6, 0.9, 3.4), ("Fill", 0.8, 0.3, 1.2)):
    src = eye + r * side * 6 + np.array([0, up * 6, 0])
    dvec = look - src
    dvec /= np.linalg.norm(dvec)
    z = -dvec
    x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    lm = np.eye(4); lm[:3, :3] = np.stack([x, y, z], 1); lm[:3, 3] = src
    lo = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    if lo.name not in scene.collection.objects:
        scene.collection.objects.link(lo)
    lo.data.energy, lo.data.color = energy, (1.0, 0.84, 0.72)
    lo.matrix_world = B @ Matrix([list(t) for t in lm])
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
