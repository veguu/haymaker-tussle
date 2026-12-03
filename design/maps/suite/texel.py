"""Texture pixels a stud, mesh by mesh: sqrt(uv area x px^2 / surface area). Prints the big ones."""
import sys

import bpy
import numpy as np

rows = []
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("Map_") or not o.data.uv_layers or not o.data.materials:
        continue
    me = o.data
    m = me.materials[0]
    img = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None) if m and m.node_tree else None
    if img is None:
        continue
    n = len(me.polygons)
    if len(me.loops) != 3 * n:
        continue
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    lv = np.empty(3 * n, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    s = np.array(o.matrix_world.to_3x3())
    q = (co.reshape(-1, 3) @ s.T)[lv].reshape(-1, 3, 3)
    uv = np.empty(6 * n)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    A = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2
    d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    U = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2
    c = np.mean(q.reshape(-1, 3), 0)
    rows.append((A, o.name, img.size[0], np.sqrt(U * img.size[0] ** 2 / max(A, 1e-6)), float(np.hypot(c[0], c[1]))))
rows.sort(reverse=True)
tot = sum(r[0] for r in rows)
print("TEXEL meshes %d, area-weighted mean %.2f px a stud, texture pixels %.0f M" % (len(rows), sum(r[0] * r[3] for r in rows) / tot, sum(r[2] ** 2 for r in rows) / 1e6))
for r in rows[: int(sys.argv[-1]) if sys.argv[-1].isdigit() else 12]:
    print("TEXEL %-44s %6.0f k studs2 %5d px  %.2f px a stud, %.0f out" % (r[1], r[0] / 1000, r[2], r[3], r[4]))
