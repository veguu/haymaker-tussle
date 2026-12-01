"""Art pass, piece 5: SWEEPS the Great Derrick's boom through its whole swing and reports what it crosses.

    blender -b out/suite/<build>/quarry[_dry].blend -P artpass/ap_boom_scan.py -- out/suite/<build> [<picture.png>]

Turns the DerrickBoom meshes about the mast (landmarks.json "derrick" mast, a vertical axis: what MapEnvironments
swings them about), 25 degrees each way in steps of 1 degree. Every triangle of the boom's meshes crossing a triangle
of anything that stands still is counted, by pair of meshes, apart for the PIVOT (boom triangles within PIVOT_R studs
of the mast's axis, placed by the nearer of the two triangles' middles: the heel in its cheeks, the head sheave on the mast head, where the boom has always grown out of
the mast) and for everything further out (the boom, its ropes, the load: these must cross nothing). Run it on the OLD
build too: a pair the old build already had at the pivot is not this piece's.
With a picture path: the swing's two ends and its middle seen from the arena's centre.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
out = os.path.abspath(args[0])
pic = args[1] if len(args) > 1 else None
SWING, PIVOT_R = 25, 40.0
lm = json.load(open(os.path.join(out, "landmarks.json"), encoding="utf-8"))["derrick"]
mast = Vector((lm["mast"][0], -lm["mast"][2], lm["mast"][1]))  # arena-local Roblox (x, y, z) -> Blender (x, -z, y)
Z = Vector((0.0, 0.0, 1.0))
boom = [o for o in bpy.data.objects if o.type == "MESH" and "_DerrickBoom_" in o.name]
still = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_") and "_DerrickBoom_" not in o.name and "_Floor_" not in o.name]
assert boom and still, "no derrick in this blend"


def world_bm(o):
    bm = bmesh.new()
    me = o.data.copy()
    me.transform(o.matrix_world)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    return bm


def axis_dist(co):
    d = co - mast
    return math.hypot(d.x, d.y)


# only what the boom can reach: within its longest reach of the mast (plus a margin)
reach = max(axis_dist(o.matrix_world @ Vector(c)) for o in boom for c in o.bound_box) + 20.0
trees = {}
for o in still:
    if min(axis_dist(o.matrix_world @ Vector(c)) for c in o.bound_box) > reach and "_Island_" not in o.name and "_Rim_" not in o.name:
        continue
    sbm = world_bm(o)
    trees[o.name] = (BVHTree.FromBMesh(sbm), [axis_dist(f.calc_center_median()) for f in sbm.faces])
    sbm.free()
pivot, far, nearest = {}, {}, {}
for o in boom:
    bm = world_bm(o)
    base = [v.co.copy() for v in bm.verts]
    for deg in range(-SWING, SWING + 1):
        rot = Matrix.Translation(mast) @ Matrix.Rotation(math.radians(deg), 4, Z) @ Matrix.Translation(-mast)
        for v, co in zip(bm.verts, base):
            v.co = rot @ co
        bm.normal_update()
        mine = BVHTree.FromBMesh(bm)
        outer = [v.co for v in bm.verts if axis_dist(v.co) > PIVOT_R]
        for name, (tree, sdist) in trees.items():
            for a, b in mine.overlap(tree):
                # where the two meet: the boom's own triangles are as long as the boom, so the nearer of the two
                # triangles' middles to the mast's axis places the crossing
                d = pivot if min(axis_dist(bm.faces[a].calc_center_median()), sdist[b]) < PIVOT_R else far
                k = f"{o.name} x {name}"
                d.setdefault(k, set()).add(deg)
            if outer and "_Derrick_" in name:
                dmin = min(tree.find_nearest(co)[3] for co in outer[::4])
                k = f"{o.name} to {name}"
                if dmin < nearest.get(k, (1e9, 0))[0]:
                    nearest[k] = (round(dmin, 2), deg)
    bm.free()
fmt = lambda d: {k: f"{len(v)} of {2 * SWING + 1} steps ({min(v)}..{max(v)} degrees)" for k, v in sorted(d.items())}  # noqa: E731
report = {"build": out, "mast": [round(c, 2) for c in mast], "reach": round(reach, 1), "still meshes tested": len(trees),
          "crossings AWAY from the pivot (must be none)": fmt(far), "crossings at the pivot": fmt(pivot),
          "nearest the outer boom comes to the derrick's still meshes": nearest}
json.dump(report, open(os.path.join(out, "boom_scan.json"), "w", encoding="utf-8"), indent=1)
print("BOOM SCAN " + json.dumps(report, indent=1), flush=True)

if pic:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 800, 720
    scene.render.image_settings.file_format = "PNG"
    e = bpy.data.objects.new("BoomSwing", None)
    scene.collection.objects.link(e)
    e.location = mast
    bpy.context.view_layer.update()
    for o in boom:
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_parent_inverse = e.matrix_world.inverted()
        o.matrix_world = mw
    cam_d = bpy.data.cameras.new("scan")
    cam_d.clip_end = 20000
    cam_d.sensor_fit = "VERTICAL"
    cam_d.angle_y = math.radians(28.0)
    cam = bpy.data.objects.new("scan", cam_d)
    scene.collection.objects.link(cam)
    eye, look = Vector((0.0, 0.0, 14.0)), Vector((mast.x - 150.0, mast.y - 40.0, mast.z + 150.0))
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    stem = os.path.splitext(pic)[0]
    for deg in (-SWING, 0, SWING):
        e.rotation_euler = (0.0, 0.0, math.radians(deg))
        scene.render.filepath = f"{stem}_{deg:+d}.png"
        bpy.ops.render.render(write_still=True)
