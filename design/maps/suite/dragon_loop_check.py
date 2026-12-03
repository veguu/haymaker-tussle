"""What the dragon's swept shape touches along a loop over the layout (map4-3, 2026-12-02). Read only, saves nothing.

    blender -b ../out/suite/castle_r1/castle_layout.blend -P dragon_loop_check.py

hits(cx, cy, rx, ry, z, dz) lists the objects within the wings' arc (258 span) plus 12 studs of air; edit the list at the end. The
islands in that file are stand-ins: run it again on the painted ones.
"""
import math

import bpy
import numpy as np

TAU = math.tau
P, N = [], []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.hide_render or "ragon" in o.name or o.name.startswith(("Show", "Sky", "Dr_")):
        continue
    n = len(o.data.vertices)
    a = np.empty(n * 3, np.float64)
    o.data.vertices.foreach_get("co", a)
    m = np.array(o.matrix_world)
    a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    k = (a[:, 2] > 60) & (a[:, 2] < 500) & (np.abs(a[:, 0]) < 900) & (np.abs(a[:, 1]) < 900)
    P.append(a[k]), N.extend([o.name] * int(k.sum()))
P, N = np.concatenate(P), np.array(N)


def hits(cx, cy, rx, ry, z, dz, high=128.0):
    bad = np.zeros(len(P), bool)
    for u in np.arange(192) / 192:
        a = u * TAU + math.radians(high)
        c = np.array([cx + rx * math.cos(a), cy + ry * math.sin(a), z + dz * math.cos(u * TAU)])
        t = np.array([-rx * math.sin(a), ry * math.cos(a)])
        t /= np.linalg.norm(t)
        d = P - c
        al, sd = np.abs(d[:, :2] @ t), np.abs(d[:, 0] * -t[1] + d[:, 1] * t[0])
        # 12 studs of air round the swept shape: the body and legs near the middle, the wings' arc outside
        bad |= (al < 12) & (sd < 142) & (d[:, 2] > -30 - np.clip(sd - 20, 0, None) * 0.6) & (d[:, 2] < 30 + sd * 0.72)
    return sorted(set(N[bad]))


for lab, kw in (("as planned", {}), ("z+30", dict(z=215)), ("z+45", dict(z=230)), ("z+60", dict(z=245)), ("z+75", dict(z=260)),
                ("in 10%, z+30", dict(rx=378, ry=360, z=215)), ("in 10%, z+45", dict(rx=378, ry=360, z=230)), ("in 20%, z+30", dict(rx=336, ry=320, z=215)), ("in 20%, z+15", dict(rx=336, ry=320, z=200)),
                ("in 20%, as high", dict(rx=336, ry=320)), ("in 25%, as high", dict(rx=315, ry=300)), ("in 25%, z+20", dict(rx=315, ry=300, z=205)), ("in 25% centred, z+20", dict(cx=-10, cy=40, rx=315, ry=300, z=205)), ("THE FOUND ONE", dict(cx=-60, cy=60, rx=360, ry=342, z=245, dz=45))):
    q = dict(cx=-40.0, cy=60.0, rx=420.0, ry=400.0, z=185.0, dz=45.0)
    q.update(kw)
    h = hits(**q)
    print("LOOP", lab, len(h), h[:7], flush=True)
