"""Art pass, piece 2: PROVES the mill's sails clear the tower through a whole turn, and shows four points of the turn.

    blender -b out/suite/<build>/meadow[_dry].blend -P artpass/ap_sail_scan.py -- out/suite/<build> [<picture.png>]

Turns the WindmillSails meshes about the hub and axis in the build's landmarks.json (what the game turns them about),
every 3 degrees: any triangle of the sails crossing a triangle of the tower fails (the axle itself left out: it
runs into the boss on the turning axis by design); the nearest the sails come to the
tower, and to each of its meshes, is printed. With a picture path: four views (0, 90, 180, 270 degrees) from the arena
side, close on the hub, the cheeks, the lintel and the gallery, side by side.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1 :]
out = os.path.abspath(args[0])
pic = args[1] if len(args) > 1 else None
lm = json.load(open(os.path.join(out, "landmarks.json"), encoding="utf-8"))["windmill"]
hub = Vector((lm["hub"][0], -lm["hub"][2], lm["hub"][1]))  # arena-local Roblox (x, y, z) -> Blender (x, -z, y)
axis = Vector((lm["axis"][0], -lm["axis"][2], lm["axis"][1])).normalized()
sails = [o for o in bpy.data.objects if o.type == "MESH" and "_WindmillSails_" in o.name]
tower = [o for o in bpy.data.objects if o.type == "MESH" and "_Windmill_" in o.name]
assert sails and tower, "no mill in this blend"


def world_bm(objs):
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return bm


tb = world_bm(tower)
# the AXLE runs into the sails' boss on purpose (one shaft, the same axis: turning never changes it), so the tower's
# triangles wholly within AXLE_R studs of the axis are left out of the crossing test (the axle alone: the collar, the
# cheeks and the lintel all reach further out)
AXLE_R = 6.6


def off_axis(co):
    d = co - hub
    return (d - axis * d.dot(axis)).length


bmesh.ops.delete(tb, geom=[f for f in tb.faces if all(off_axis(v.co) < AXLE_R for v in f.verts)], context="FACES")
tree = BVHTree.FromBMesh(tb)
each = {o.name: BVHTree.FromBMesh(world_bm([o])) for o in tower}
sb = world_bm(sails)
base = [v.co.copy() for v in sb.verts]
some = list(sb.verts)[::3]
worst = (1e9, 0)
near = {n: 1e9 for n in each}
hits = 0
for deg in range(0, 360, 3):
    rot = Matrix.Translation(hub) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-hub)
    for v, co in zip(sb.verts, base):
        v.co = rot @ co
    sb.normal_update()
    over = BVHTree.FromBMesh(sb).overlap(tree)
    hits += len(over)
    if over:
        print("CROSSING at", deg, "degrees:", len(over), "triangle pairs", flush=True)
    d = min(tree.find_nearest(v.co)[3] for v in sb.verts)
    if d < worst[0]:
        worst = (d, deg)
    if deg % 15 == 0:
        for n, t in each.items():
            near[n] = min(near[n], min(t.find_nearest(v.co)[3] for v in some))
print(f"SAIL SCAN {os.path.basename(out)}: 120 steps of a turn, crossings {hits}, nearest the sails come to the tower {worst[0]:.2f} studs (at {worst[1]} degrees)", flush=True)
for n, d in sorted(near.items(), key=lambda kv: kv[1]):
    print(f"   nearest to {n}: {d:.2f} studs", flush=True)
json.dump({"crossings": hits, "nearest": round(worst[0], 3), "at_degrees": worst[1], "per_mesh": {n: round(d, 3) for n, d in near.items()}},
          open(os.path.join(out, "sail_scan.json"), "w", encoding="utf-8"), indent=1)

if pic:
    scene = bpy.context.scene
    side = axis.cross(Vector((0, 0, 1))).normalized()
    cam_d = bpy.data.cameras.new("ScanCam")
    cam = bpy.data.objects.new("ScanCam", cam_d)
    scene.collection.objects.link(cam)
    cam_d.lens = 60
    cam_d.clip_end = 5000
    eye = hub + axis * 330 + side * 150 - Vector((0, 0, 70))
    aim = hub - axis * 20 - Vector((0, 0, 40))
    cam.location = eye
    cam.rotation_euler = (aim - eye).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    painted = any(o.data.materials and o.data.materials[0] and o.data.materials[0].use_nodes for o in sails)
    scene.render.engine = "BLENDER_EEVEE" if painted else "BLENDER_WORKBENCH"
    if not painted:
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "OBJECT"
        scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 700, 900
    keep = set(sails) | set(tower)
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in keep:
            o.hide_render = True
    start = {o: o.matrix_world.copy() for o in sails}
    shots = []
    for deg in (0, 90, 180, 270):
        rot = Matrix.Translation(hub) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-hub)
        for o in sails:
            o.matrix_world = rot @ start[o]
        scene.render.filepath = os.path.join(out, f"sail_turn_{deg}.png")
        bpy.ops.render.render(write_still=True)
        shots.append(scene.render.filepath)
    import numpy as np

    rows = []
    for s in shots:
        im = bpy.data.images.load(s)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        rows.append(a)
    sheet = np.concatenate(rows, axis=1)
    o = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    o.pixels.foreach_set(sheet.ravel())
    o.filepath_raw = os.path.abspath(pic)
    o.file_format = "PNG"
    o.save()
    print("SAIL TURN PICTURE", pic, flush=True)
