"""M4 (2026-12-11), the grass map: THE TURNING PIECES DRAWN AT THE LOWEST GRAPHICS TOO (Map_Meadow_Ribbons, Map_Meadow_Wheel).

At the lowest graphics Roblox drops a far mesh unless its bounds reach the arena. A still mesh takes one anchor triangle under
the arena; a mesh that turns about an axis that never passes the arena cannot (the anchor would swing away: SYMPTOMS). So each
gets FOUR tiny anchor triangles on a square of half-side R round its turning axis, in the plane it turns in: the square's
inner circle (radius R = 700, more than the hub's distance to the far side of the floor) covers the arena at every angle of the
turn. Tried first on a play test's client with in-memory copies (work/m4f/anchor_try.luau): from the far side of the floor both
were drawn and turning at Level01; without the anchors both were gone there. The anchors are 0.05 studs, 990 studs from the
hub and never nearer than 280 studs to the floor: under a fifth of a pixel.

The two meshes are taken as uploaded (out/suite/meadow_sharp/export/meadow_3.glb: the place's own, same UVs, same shade), so
each new part's centre and size in its own plane are the old one's (the anchors sit evenly round the centre) and it takes the
old part's place and picture.

    blender -b --factory-startup -P suite/meadow_movers.py        (from design/maps)
        -> out/suite/meadow_movers/movers.glb, movers.json (centres, sizes, triangles; arena-local, Roblox axes)
"""
import json
import os

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.normpath(os.path.join(HERE, "..", "out", "suite"))
SRC = os.path.join(S, "meadow_sharp", "export", "meadow_3.glb")
OUT = os.path.join(S, "meadow_movers")
os.makedirs(OUT, exist_ok=True)
R, TINY = 700.0, 0.05
# name -> (hub, u, v) in Blender axes (Roblox x, y, z = Blender x, z, -y): the plane the piece turns in
PIECES = {
    "Map_Meadow_Ribbons": (None, Vector((1, 0, 0)), Vector((0, 1, 0))),  # round the pole: the flat plane
    "Map_Meadow_Wheel": (None, Vector((0, 0, 1)), Vector((-0.6428, -0.766, 0))),  # across its axle (0.766, 0, 0.6428 in Roblox)
}
man = json.load(open(os.path.join(S, "meadow_sharp", "manifest.json"), encoding="utf-8"))["meshes"]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
keep = {}
for ob in list(bpy.data.objects):
    if ob.type == "MESH" and ob.name in PIECES:
        keep[ob.name] = ob
    else:
        bpy.data.objects.remove(ob, do_unlink=True)
assert sorted(keep) == sorted(PIECES), sorted(keep)
bpy.context.view_layer.update()
report = {}
for name, ob in keep.items():
    _, u, v = PIECES[name]
    ws = [ob.matrix_world @ p.co for p in ob.data.vertices]
    lo = Vector((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws)))
    hi = Vector((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    mid = (lo + hi) / 2
    m = man[name]
    was = Vector((m["x"], -m["z"], m["y"]))  # the uploaded mesh's centre, Blender axes
    assert (mid - was).length < 0.05, (name, tuple(mid), tuple(was))
    inv = ob.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n0 = len(bm.faces)
    bm.faces.ensure_lookup_table()
    uv =bm.loops.layers.uv.active
    cols = [bm.loops.layers.float_color.get(a.name) or bm.loops.layers.color.get(a.name) for a in ob.data.color_attributes if a.domain == "CORNER"]
    some_uv = bm.faces[0].loops[0][uv].uv.copy() if uv else None
    for su, sv in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        at = mid + u * (R * su) + v * (R * sv)
        # the triangle points inward, so the four corners are the bounds exactly and the centre stays where it was
        f = bm.faces.new([bm.verts.new(inv @ p) for p in (at, at - u * (TINY * su), at - v * (TINY * sv))])
        for lp in f.loops:
            if uv:
                lp[uv].uv = some_uv
            for c in cols:
                if c is not None:
                    lp[c] = (1, 1, 1, 1)
    bm.to_mesh(ob.data)
    bm.free()
    ws = [ob.matrix_world @ p.co for p in ob.data.vertices]
    lo = Vector((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws)))
    hi = Vector((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    mid2, size = (lo + hi) / 2, hi - lo
    assert (mid2 - mid).length < 0.01, (name, "the anchors moved the centre", tuple(mid2 - mid))
    report[name] = {"x": round(mid2.x, 3), "y": round(mid2.z, 3), "z": round(-mid2.y, 3), "sx": round(size.x, 2), "sy": round(size.z, 2),
                    "sz": round(size.y, 2), "tris": len(ob.data.polygons), "tris_before": n0, "key": m["key"],
                    "colours": [a.name for a in ob.data.color_attributes]}
    assert len(ob.data.polygons) == n0 + 4, (name, n0, len(ob.data.polygons))
for ob in bpy.data.objects:
    ob.select_set(True)
colour = report["Map_Meadow_Wheel"]["colours"]
path = os.path.join(OUT, "movers.glb")
kw = dict(export_vertex_color="NAME", export_vertex_color_name=colour[0], export_all_vertex_colors=False) if colour else {}
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True,
                          export_tangents=False, export_materials="NONE", export_skins=False, export_animations=False, **kw)
json.dump({"meshes": report, "mb": round(os.path.getsize(path) / 1e6, 3), "R": R}, open(os.path.join(OUT, "movers.json"), "w", newline="\n"), indent=1)
print("MOVERS", path, round(os.path.getsize(path) / 1e6, 3), "MB", report)
