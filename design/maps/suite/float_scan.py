"""Find pieces that float with nothing holding them (map2-13, 2026-11-26; the owner found "strings in midair, birds in
midair anchored to the crane ... Scan through the entire map to find any other major bugs like these").

    blender -b <map>.blend -P float_scan.py -- [--out=<json>]

Every mesh is split into its loose parts (connected faces); parts whose boxes touch (0.6 studs of slack) join one
group; a group that never reaches a big part (an island's top, core or rock, the floor, a mast: over 90 studs across)
is FLOATING and listed with where it is and which meshes it is in. Things meant to float are left out: the drifting
blocks, water and mist, and anything in the Life / Falls_Preview collections (checked by eye instead).
"""
import json
import sys
from collections import defaultdict

import bpy
import numpy as np

ARGS = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a) if "--" in sys.argv else {}
SKIP_NAMES = ("_Loose_", "_Water_", "Proxy", "DerrickSwing")
skip_cols = {c.name for c in bpy.data.collections if c.name in ("Life", "Falls_Preview", "CatchIsland_Preview")}
for c in list(bpy.data.collections):
    if c.name in skip_cols:
        skip_cols |= {ch.name for ch in c.children_recursive}
parts = []  # (mesh name, min xyz, max xyz)
for o in bpy.data.objects:
    if o.type != "MESH" or any(t in o.name for t in SKIP_NAMES) or not o.visible_get():
        continue
    if any(c.name in skip_cols for c in o.users_collection):
        continue
    me = o.data
    n = len(me.vertices)
    if n == 0:
        continue
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    M = np.array(o.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    parent = np.arange(n)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for p in me.polygons:
        vs = list(p.vertices)
        r0 = find(vs[0])
        for v in vs[1:]:
            r = find(v)
            if r != r0:
                parent[r] = r0
    roots = np.array([find(i) for i in range(n)])
    for r in np.unique(roots):
        pts = co[roots == r]
        parts.append((o.name, pts.min(0), pts.max(0)))
print("PARTS", len(parts), flush=True)
# join touching parts (a grid of 40-stud cells keeps it quick)
N = len(parts)
up = list(range(N))


def f(i):
    while up[i] != i:
        up[i] = up[up[i]]
        i = up[i]
    return i


grid = defaultdict(list)
CELL, SLACK = 40.0, 0.6
for i, (_n, lo, hi) in enumerate(parts):
    for gx in range(int(np.floor((lo[0] - SLACK) / CELL)), int(np.floor((hi[0] + SLACK) / CELL)) + 1):
        for gy in range(int(np.floor((lo[1] - SLACK) / CELL)), int(np.floor((hi[1] + SLACK) / CELL)) + 1):
            grid[(gx, gy)].append(i)
for cell in grid.values():
    for a_ in range(len(cell)):
        i = cell[a_]
        lo_i, hi_i = parts[i][1], parts[i][2]
        for b_ in range(a_ + 1, len(cell)):
            j = cell[b_]
            lo_j, hi_j = parts[j][1], parts[j][2]
            if np.all(lo_i - SLACK <= hi_j) and np.all(lo_j - SLACK <= hi_i):
                ri, rj = f(i), f(j)
                if ri != rj:
                    up[ri] = rj
groups = defaultdict(list)
for i in range(N):
    groups[f(i)].append(i)
floating = []
for g, members in groups.items():
    big = any(np.max(parts[i][2] - parts[i][1]) > 90.0 for i in members)
    if big:
        continue
    lo = np.min([parts[i][1] for i in members], 0)
    hi = np.max([parts[i][2] for i in members], 0)
    names = sorted({parts[i][0] for i in members})
    floating.append({"centre_blender": [round(float(v), 1) for v in (lo + hi) / 2], "size": [round(float(v), 1) for v in hi - lo],
                     "parts": len(members), "meshes": names[:6]})
floating.sort(key=lambda d: -max(d["size"]))
print("GROUPS", len(groups), "FLOATING", len(floating), flush=True)
for d in floating[:60]:
    print("FLOAT", json.dumps(d), flush=True)
if "out" in ARGS:
    json.dump(floating, open(ARGS["out"], "w"), indent=1)
