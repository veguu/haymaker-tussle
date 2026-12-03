"""Puts a painted Map 4 island into the owner's open layout file (castle_layout.blend) in place of its stand-ins (map4-3,
2026-12-02). Exec in his Blender; it never saves. Run again after a new bake: it replaces its own collection only.

The stand-ins are HIDDEN, not deleted: their names are in the scene property "map4_3_hidden_standins" (one a line).
The painted materials get the layout's own distance haze (the node group HT_Fog), so the island sits in the same air.
"""
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = globals().get("SRC", os.path.join(HERE, "..", "out", "suite", "castle_tilt_paint", "castle.blend"))
CN = "Map4 tiltyard (painted sample)"
CX, CY, RX, RY = 645.0, 10.0, 215.0, 190.0  # Blender x, y: the island's middle and the reach of its stand-ins
sc = bpy.context.scene
old = bpy.data.collections.get(CN)
if old:
    for o in list(old.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)
coll = bpy.data.collections.new(CN)
sc.collection.children.link(coll)
hid = []
for o in sc.collection.objects:
    if o.type != "MESH":
        continue
    c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
    if ((c.x - CX) / RX) ** 2 + ((c.y - CY) / RY) ** 2 < 1.0:
        o.hide_viewport = o.hide_render = True
        hid.append(o.name)
sc["map4_3_hidden_standins"] = "\n".join(hid)
with bpy.data.libraries.load(os.path.abspath(SRC)) as (a, b):
    b.objects = [n for n in a.objects if n.startswith("Map_Castle_")]
fog = bpy.data.node_groups.get("HT_Fog")
tris = 0
for o in b.objects:
    coll.objects.link(o)
    o.hide_viewport = o.hide_render = False
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    for m in o.data.materials:
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if fog is None or not out or not out.inputs["Surface"].links or any(n.type == "GROUP" and n.node_tree == fog for n in nt.nodes):
            continue
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = fog
        nt.links.new(out.inputs["Surface"].links[0].from_socket, g.inputs[0])
        nt.links.new(g.outputs[0], out.inputs["Surface"])
result = {"hidden": len(hid), "meshes": len(b.objects), "triangles": tris}
