"""MAP 3's LIFE, the GAME build, piece 3a (map3s-3a, 2026-11-29): the swings (I), the ice fishers and tip-ups (G), the
windows and lamps (H), the roof snow (J), the dog sled (L) and every creature (E gulls, F seals, P penguins, Q foxes,
R owls, S puffins, T reindeer, U polar bears, V townsfolk), read from the APPROVED preview: a COPY of his working file
harbour_r1/harbour_layout_map3-6.blend (his "yeah its good" on the life, map3-4; "Yes, all good", map3-6), never saved:

    blender -b out/suite/harbour_life_game/harbour_life_approved.blend -P harbour_life_game.py -- out/suite/harbour_life_game

Unlike Maps 1 and 2 (each kind's motion rewritten by hand as a rule), every moving part's OWN KEYS go to the game as
data: his preview is keyframed (keys, sines, cycles and hide keys on a 30 s loop at 24 fps), so the game plays exactly
what he approved through one rule (Core/LifeTracks). Per channel: a constant, or keys (thinned to a tolerance, played
linearly as Blender plays them) plus Blender's own sine modifiers kept as sines; a hide channel as its switch frames.

    -> harbour_life.glb   the upload: one TEMPLATE mesh per distinct block model on a shelf off the map (cloned in
                          Studio, so identical ones are one instanced draw) and one still mesh per piece in place; one
                          palette image (flat colours, 16 px cells); the lamp glow boxes are a plain cube (Neon there)
       life.json          templates (centre, offset, size, neon/fade), statics, and every NODE: its piece, its rig, its
                          parent, its template, `pre` (a still parent's frame), its channels; each rig's bounding sphere
                          over the loop; the swing pivots matched to the map's Map_Harbour_Life_* meshes
       life_palette.png   the colours
       (the sheet of what is uploaded: harbour_life_sheet.py, from the GLB itself)
Then harbour_life_luau.py writes Config/HarbourLife (the tracks) and studio_harbour_life.py the place's HT_Life.

Axes: positions arena-local, Roblox (x, y, z) = Blender (x, z, -y), the arena's centre on its surface at 0 (the
map's pivot), as every other map build. A node's channels stay in Blender's terms (location, XYZ Euler, scale); the
game turns them (Core/LifeTracks.pose).
"""
import json
import math
import os
import sys
from collections import defaultdict

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
F0 = scene.frame_start
LOOP = scene.frame_end - scene.frame_start + 1  # 720 frames
FPS = scene.render.fps  # 24
assert LOOP == 720 and FPS == 24, (LOOP, FPS)
CELL, GRID = 16, 8  # 8 x 8 cells of 16 px: a 128 px palette
SHELF = Vector((-200.0, 2600.0, 0.0))  # templates in a row here (Blender), far off the map (Roblox z -2600), for the fit
M3 = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # Blender axes -> Roblox axes
TOL = {"location": 0.02, "rotation_euler": 0.004, "scale": 0.004, "alpha": 0.01}  # the thinning's largest error
LOOSE = {"location": 0.00025, "rotation_euler": 0.00001}  # per stud of the rig's distance from the arena's centre
PIECES = {  # collection under Life -> the game's piece name (3a only; A-D, K, M are 3b; W, the arena snowmen, 3c)
    "E_Gulls": "Gulls", "F_Seals": "Seals", "G_Fishers": "Fishers", "H_Windows": "Windows", "I_Swing": "Swings",
    "J_RoofSnow": "RoofSnow", "L_DogSled": "DogSled", "P_Penguins": "Penguins", "Q_Foxes": "Foxes", "R_Owls": "Owls",
    "S_Puffins": "Puffins", "T_Reindeer": "Reindeer", "U_PolarBears": "PolarBears", "V_Townsfolk": "Townsfolk",
}
SWING_FROM = os.path.join(os.path.dirname(OUT), "harbour_g1", "landmarks.json")  # the map's game build: its swing pieces
# m1 (2026-12-03): the NEW islands' life (harbour_life_next.py) is exported by this same file, run with these globals set
# (work/m1/life_game.py): its own pieces, the swings of the build it runs on (only the ones its pivots carry), and the nodes whose
# loop ENDS ON THE SAME PICTURE instead of where it started (the wheel turns a third of a turn a loop: 12 spokes, cabins in fours)
PIECES = globals().get("LIFE_PIECES") or PIECES
SWING_FROM = globals().get("LIFE_SWING_FROM") or SWING_FROM
CONTINUE = tuple(globals().get("LIFE_CONTINUE") or ())
NEXT = bool(globals().get("LIFE_PIECES"))
REPORT = defaultdict(list)


def rb(v):
    return [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]


def rbs(v):
    return [round(v.x, 3), round(v.z, 3), round(v.y, 3)]


def cf(m):
    """A Blender matrix (rigid) -> a Roblox CFrame [x, y, z, R00 .. R22]."""
    r = M3 @ m.to_3x3().normalized() @ M3.transposed()
    return rb(m.translation) + [round(r[i][j], 5) for i in range(3) for j in range(3)]


def fcurves_of(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def channel(o, path, idx):
    for c in fcurves_of(o):
        if c.data_path == path and c.array_index == idx:
            return c
    return None


# --- one channel -> a constant, or {k = keys, s = sines} ----------------------------------------------------------------
def rdp(us, vs, tol):
    """Ramer-Douglas-Peucker on a polyline (u, v): the indices kept so linear play is within tol everywhere."""
    keep = np.zeros(len(us), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(us) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        seg = np.arange(a + 1, b)
        t = (us[seg] - us[a]) / (us[b] - us[a])
        err = np.abs(vs[seg] - (vs[a] + (vs[b] - vs[a]) * t))
        i = int(np.argmax(err))
        if err[i] > tol:
            m = a + 1 + i
            keep[m] = True
            stack += [(a, m), (m, b)]
    return np.nonzero(keep)[0]


SNAP = {"location": 1.2, "rotation_euler": 0.3}  # a frame's change above this, alone among quiet frames, is a snap
EASE_FRAMES = 16  # a snap becomes an eased turn or slide over this many frames (0.67 s)
NO_EASE = ("Swings",)  # the tip-ups spring up in 3 frames on purpose


def desnap(base, kind, quiet):
    """Each isolated snap of a sampled channel (base: LOOP + 1 values, the last the loop's end) becomes an eased change
    over EASE_FRAMES, everything else kept: his preview turns walkers, bears, kids and foxes round in 2 frames and moves
    the polar cub 10 studs in one (the owner's ruling: motion steady and smooth, no snaps). A snap: at most 4 frames whose
    change stands out from the motion round it by more than SNAP, the frames either side steady; only that EXCESS is
    eased (a fox that bolts into a trot keeps its trot). quiet[f] is True where the node can be seen.
    Returns the new values and the snaps eased."""
    thr = SNAP[kind]
    D = base[LOOP] - base[0]
    ext = np.concatenate([base[:LOOP] - D, base[:LOOP], base[:LOOP] + D, [base[0] + 2 * D]])
    dv = np.diff(ext)  # dv[g] = ext[g + 1] - ext[g]
    med = np.array([np.median(dv[max(0, g - 8):g + 9]) for g in range(len(dv))])
    big = np.abs(dv - med) > thr
    delta = np.zeros(len(ext))
    eased = []
    g = LOOP
    while g < 2 * LOOP:
        if not big[g]:
            g += 1
            continue
        a = g
        while big[g + 1] and g + 1 - a < 6:
            g += 1
        b = g
        g += 1
        f0, f1 = a % LOOP, (b + 1) % LOOP
        if b - a + 1 > 4 or not (quiet[f0] and quiet[f1]):
            continue
        before, after = dv[a - 6:a], dv[b + 1:b + 7]
        mb, ma = float(np.median(before)), float(np.median(after))
        base_run = np.linspace(mb, ma, b - a + 3)[1:-1]
        excess = dv[a:b + 1] - base_run
        steady = max(np.abs(before - mb).max(), np.abs(after - ma).max())
        if steady > 0.4 * np.abs(excess).mean():
            continue  # not alone: a fast motion (a falling slab, a flutter), kept
        total = float(excess.sum())
        c = (a + b + 1) / 2.0
        lo, hi = int(math.floor(c - EASE_FRAMES / 2)), int(math.ceil(c + EASE_FRAMES / 2))
        for x in range(lo, hi + 1):
            step = 0.0 if x <= a else (total if x >= b + 1 else float(excess[:x - a].sum()))
            q = min(1.0, max(0.0, (x - (c - EASE_FRAMES / 2)) / EASE_FRAMES))
            delta[x] += total * q * q * (3 - 2 * q) - step
        eased.append((f0, round(total, 3)))
    out = base.copy()
    for f in range(LOOP):
        out[f] += delta[f] + delta[LOOP + f] + delta[2 * LOOP + f]
    out[LOOP] = out[0] + D
    return out, eased


def sines_of(fc):
    out = []
    for md in fc.modifiers:
        if md.type != "FNGENERATOR":
            continue
        assert md.function_type == "SIN" and md.use_additive and not md.use_restricted_range, (fc.data_path, md.name)
        assert abs(md.influence - 1.0) < 1e-6 or not md.use_influence
        # Blender: amp * sin(mult * frame + offset) + value_offset; the game's u = frame - F0
        out.append([md.amplitude, md.phase_multiplier, md.phase_offset + md.phase_multiplier * F0, md.value_offset])
    return out


def encode(o, path, idx, kind, wrap_turn, far=0.0, quiet=None, cont=False):
    """The channel (path, idx) of o as the game plays it, and the largest error against Blender's own evaluation.
    `far` (its rig's distance from the arena's centre) loosens the thinning: 0.02 studs is far below a pixel 400 studs
    off (LOOSE: about 0.015 degrees of view for a position, a quarter of a degree of turn per 400 studs)."""
    tol = max(TOL[kind], LOOSE.get(kind, 0.0) * far)
    fc = channel(o, path, idx)
    if fc is None:
        cur = getattr(o, path)
        return round(float(cur[idx]), 5), 0.0
    full = np.array([fc.evaluate(F0 + u) for u in range(LOOP)])
    sines = sines_of(fc)
    gens = [md for md in fc.modifiers if md.type == "FNGENERATOR"]
    for md in gens:
        md.mute = True
    base = np.array([fc.evaluate(F0 + u) for u in range(LOOP + 1)])
    for md in gens:
        md.mute = False
    # the loop's end: a position comes back to where it started; an angle that has turned whole turns keeps turning
    end = base[0]
    if wrap_turn:
        slope = base[LOOP - 1] + (base[LOOP - 1] - base[LOOP - 2])
        end = base[0] + round((slope - base[0]) / math.tau) * math.tau
    if cont:  # the loop ends on the same picture, not where it began: the last frame's step simply continues
        end = base[LOOP - 1] + (base[LOOP - 1] - base[LOOP - 2])
    base[LOOP] = end
    if quiet is not None and kind in SNAP:
        base, eased = desnap(base, kind, quiet)
        for f, total in eased:
            REPORT["snaps_eased"].append(f"{o.name} {path}[{idx}] at {f}: {total}")
        if eased:  # measured against the eased curve (the snap itself is changed on purpose)
            full = base[:LOOP].copy()
            for amp, mult, off, vo in sines:
                full = full + amp * np.sin(mult * np.arange(LOOP) + off) + vo
    us = np.arange(LOOP + 1, dtype=float)
    if np.ptp(base) < tol * 0.25:
        keys = None
        const = float(np.mean(base))
    else:
        idxs = rdp(us, base, tol)
        keys = [(int(i), float(base[i])) for i in idxs]
    # play it back exactly as the game will and measure
    if keys is None:
        back = np.full(LOOP, const)
    else:
        back = np.interp(np.arange(LOOP), [k[0] for k in keys], [k[1] for k in keys])
    uu = np.arange(LOOP, dtype=float)
    for amp, mult, off, vo in sines:
        back = back + amp * np.sin(mult * uu + off) + vo
    err = float(np.max(np.abs(back - full)))
    if keys is None and not sines:
        return round(const, 5), err
    enc = {}
    if keys is None:
        enc["b"] = round(const, 5)
    else:
        enc["k"] = [v for k in keys for v in (k[0], round(k[1], 4))]
    if sines:
        enc["s"] = [[round(a, 5), round(m, 7), round(off % math.tau, 5)] + ([round(vo, 5)] if vo else []) for a, m, off, vo in sines]
    return enc, err


def hide_of(o):
    """The frames (u) where o is switched hidden <-> shown, and whether it starts hidden; None when never hidden."""
    fc = channel(o, "hide_viewport", 0) or next((c for c in fcurves_of(o) if c.data_path == "hide_viewport"), None)
    if fc is None:
        return None if not o.hide_viewport else [1]
    vals = [fc.evaluate(F0 + u) >= 0.5 for u in range(LOOP)]
    flips = [u for u in range(1, LOOP) if vals[u] != vals[u - 1]]
    if not flips and not vals[0]:
        return None
    return [1 if vals[0] else 0] + flips


def animated(o):
    return bool(fcurves_of(o))


# --- the palette -------------------------------------------------------------------------------------------------------
COLOURS = []


def _emission(m):
    return next((n for n in m.node_tree.nodes if n.type == "EMISSION"), None) if m and m.use_nodes else None


def colour_of(m):
    p = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
    e = None if p else _emission(m)
    lin = p.inputs["Base Color"].default_value if p else (e.inputs["Color"].default_value if e else (0.8, 0.8, 0.8, 1))
    return tuple(int(round(255 * max(0.0, min(1.0, c)) ** (1 / 2.2))) for c in lin[:3])


def glow_of(m):
    p = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
    e = None if p else _emission(m)
    return float(p.inputs["Emission Strength"].default_value) if p else (float(e.inputs["Strength"].default_value) if e else 0.0)


def fades(m):
    return bool(m and m.use_nodes and any(n.type == "OBJECT_INFO" for n in m.node_tree.nodes))


def cell(rgb):
    if rgb not in COLOURS:
        COLOURS.append(rgb)
        assert len(COLOURS) <= GRID * GRID, "palette full"
    i = COLOURS.index(rgb)
    return ((i % GRID) + 0.5) / GRID, 1 - ((i // GRID) + 0.5) / GRID


PALETTE_MAT = bpy.data.materials.new("Life_Palette")
EXPORT, TRIS = [], {}


def mesh_faces(o, m):
    """(verts, uv) per face of o's mesh under matrix m, with the colour cell of its effective material."""
    me = o.data
    out = []
    for poly in me.polygons:
        mt = o.material_slots[poly.material_index].material if o.material_slots else None
        u, v = cell(colour_of(mt))
        out.append(([m @ me.vertices[i].co for i in poly.vertices], (u, v)))
    return out


def bake(name, faces):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for vs, (u, v) in faces:
        f = bm.faces.new([bm.verts.new(p) for p in vs])
        for lp in f.loops:
            lp[uv].uv = (u, v)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(PALETTE_MAT)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    EXPORT.append(ob)
    TRIS[name] = len(me.polygons)
    co = [v.co for v in me.vertices]
    lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    return (lo + hi) / 2, hi - lo


TEMPLATES, STATICS, BY_SHAPE = {}, {}, {}
_shelf = [0.0]


def shape_key(o, scale):
    me = o.data
    s = Matrix.Diagonal(Vector(scale)).to_3x3()
    vs = tuple(tuple(round(c, 3) for c in (s @ v.co)) for v in me.vertices)
    cells = tuple(cell(colour_of(o.material_slots[p.material_index].material if o.material_slots else None)) for p in me.polygons)
    return (vs, tuple(tuple(p.vertices) for p in me.polygons), cells)


def template_for(o, scale, piece):
    """The template of o's block model (its mesh in its own frame, times its still scale), shared by identical ones."""
    key = shape_key(o, scale)
    if key in BY_SHAPE:
        return BY_SHAPE[key]
    name = f"Life_{piece}_{len([t for t in TEMPLATES if t.startswith('Life_' + piece + '_')])}"
    size_hint = max((Matrix.Diagonal(Vector(scale)).to_3x3() @ v.co).length for v in o.data.vertices)
    at = SHELF + Vector((_shelf[0] + size_hint, 0, 0))
    _shelf[0] += 2 * size_hint + 3.0
    m = Matrix.Translation(at) @ Matrix.Diagonal(Vector(scale + (1.0,)))
    centre, size = bake(name, mesh_faces(o, m))
    mats = [s.material for s in o.material_slots if s.material]
    t = {"centre": rb(centre), "offset": rb(centre - at), "size": rbs(size), "from": o.name}
    if any(glow_of(mt) > 0 for mt in mats):
        t["neon"] = list(colour_of(mats[0]))
    if any(fades(mt) for mt in mats):
        t["fade"] = True
    TEMPLATES[name] = t
    BY_SHAPE[key] = name
    return name


# --- gather every 3a piece's nodes --------------------------------------------------------------------------------------
life = bpy.data.collections["Life"]
in_piece = {}
for cname, piece in PIECES.items():
    for o in bpy.data.collections[cname].all_objects:
        in_piece[o.name] = piece
# the swing meshes (Map_Harbour_Life_*) are children of I's and G's pivots: the game has its own copies in the map
for o in bpy.data.objects:
    if o.name.startswith("Map_Harbour_Life_") and o.parent and o.parent.name in in_piece:
        in_piece[o.name] = in_piece[o.parent.name]


def moves(o):
    while o is not None:
        if animated(o):
            return True
        o = o.parent
    return False


NODES, STILL, PRE = [], defaultdict(list), {}
scene.frame_set(F0)
ERR = defaultdict(float)
ORDER = sorted(in_piece, key=lambda n: (list(PIECES.values()).index(in_piece[n]), n))
for name in ORDER:
    o = bpy.data.objects[name]
    piece = in_piece[name]
    if o.name.startswith("Map_Harbour_Life_"):
        continue  # the game moves its own copy from the pivot's node
    assert o.rotation_mode == "XYZ", (name, o.rotation_mode)
    assert not o.constraints, name
    assert o.parent is None or o.parent_type == "OBJECT", name
    assert max(abs(c) for c in (*o.delta_location, *o.delta_rotation_euler)) < 1e-6, name
    if not moves(o):
        if o.type == "MESH" and not o.hide_render:
            STILL[piece].append(o)
        continue
    # the parent: a moving node, or a still frame folded into `pre`
    par = o.parent if (o.parent is not None and moves(o.parent)) else None
    pinv = o.matrix_parent_inverse.copy()
    if o.parent is not None and par is None:
        pre = o.parent.matrix_world @ pinv
    else:
        pre = pinv
    ploc, prot, psc = pre.decompose()
    assert max(abs(c - 1) for c in psc) < 1e-4, (name, "a scaled parent frame", tuple(psc))
    if par is not None:  # a moving parent's scale must be 1 (a breath of a few % is let through: kept still below)
        for i in range(3):
            c = channel(par, "scale", i)
            vals = [c.evaluate(F0 + u) for u in range(0, LOOP, 4)] if c else [par.scale[i]]
            assert max(abs(v - 1) for v in vals) < 0.04, (name, "a scaled moving parent", par.name)
    ch = []
    root = o
    while root.parent is not None and moves(root.parent):
        root = root.parent
    far = root.matrix_world.translation.length
    # where it can be seen (shown, and not faded out): snaps elsewhere are left alone
    hid0 = hide_of(o)
    shown = np.ones(LOOP, dtype=bool)
    if hid0:
        st = hid0[0] == 1
        for u in range(LOOP):
            shown[u] = not (st ^ (sum(1 for x in hid0[1:] if x <= u) % 2 == 1))
    ac = channel(o, "color", 3)
    if ac is not None:
        shown &= np.array([ac.evaluate(F0 + u) > 0.02 for u in range(LOOP)])
    # the tip-ups (G's pivots carrying the map's meshes) spring up in 3 frames on purpose: kept
    quiet = None if piece in NO_EASE or any(c.name.startswith("Map_Harbour_Life_") for c in o.children) else shown
    cont = bool(CONTINUE) and name.startswith(CONTINUE)
    if cont:
        quiet = None
    for path, kind, n in (("location", "location", 3), ("rotation_euler", "rotation_euler", 3)):
        for i in range(n):
            enc, err = encode(o, path, i, kind, wrap_turn=(kind == "rotation_euler"), far=far, quiet=quiet, cont=cont)
            ERR[kind] = max(ERR[kind], err / max(1.0, LOOSE.get(kind, 0) * far / TOL[kind]))
            ch.append(enc)
    node = {"name": name, "piece": piece, "parent": par.name if par else None, "pre": cf(pre), "c": ch}
    if cont:
        node["sym"] = True
    PRE[name] = pre
    # scale: still -> into the template; moving -> its own channels (Size in the game)
    scs = [channel(o, "scale", i) for i in range(3)]
    still_scale = tuple(float(c) for c in o.scale)
    if any(scs):
        enc = [encode(o, "scale", i, "scale", False) for i in range(3)]
        vals = [np.array([c.evaluate(F0 + u) for u in range(LOOP)]) if c else np.full(LOOP, o.scale[i]) for i, c in enumerate(scs)]
        if max(np.ptp(v) for v in vals) <= 0.06:  # a breath (seals 2.5%): too small to see, kept still
            still_scale = tuple(float(np.mean(v)) for v in vals)
            REPORT["scale_kept_still"].append(f"{name} {max(np.ptp(v) for v in vals):.3f}")
        else:
            node["sc"] = [e[0] for e in enc]
            ERR["scale"] = max(ERR["scale"], max(e[1] for e in enc))
            still_scale = (1.0, 1.0, 1.0)
    a = channel(o, "color", 3)
    if a is not None:
        enc, err = encode(o, "color", 3, "alpha", False)
        node["a"] = enc
        ERR["alpha"] = max(ERR["alpha"], err)
    for i in range(3):
        if channel(o, "color", i) is not None:
            REPORT["colour_rgb_channel_ignored"].append(f"{name}[{i}]")
    hid = hide_of(o)
    if hid:
        node["h"] = hid
    if o.type == "MESH":
        node["template"] = template_for(o, still_scale, piece)
        node["w0"] = cf(o.matrix_world)  # where Blender has it at frame 0 (studio_harbour_life.py's first placing)
    elif o.type != "EMPTY":
        REPORT["skipped_type"].append(f"{name} {o.type}")
        continue
    # the swing pivots: which of the map's meshes they carry
    kids = [c.name for c in o.children if c.name.startswith("Map_Harbour_Life_")]
    if kids:
        node["carries"] = kids
    NODES.append(node)

# rigs: every node's root; each rig's bounding sphere over the loop (its parts' world positions, every 6th frame)
by = {n["name"]: n for n in NODES}
for n in NODES:
    r = n
    while r["parent"]:
        r = by[r["parent"]]
    n["rig"] = r["name"]
RIGS = defaultdict(list)
for n in NODES:
    RIGS[n["rig"]].append(n)
spheres = {}
pts = defaultdict(list)
for f in range(F0, F0 + LOOP, 6):
    scene.frame_set(f)
    for rig, ns in RIGS.items():
        for n in ns:
            ob = bpy.data.objects[n["name"]]
            if n.get("h") is None or not ob.hide_viewport:
                pts[rig].append(ob.matrix_world.translation.copy())
scene.frame_set(F0)
for rig in RIGS:  # (a rig hidden at every sampled frame, the fox's dropped cod, still gets its sphere)
    ps = pts.get(rig)
    if not ps:
        ps = [bpy.data.objects[rig].matrix_world.translation.copy()]
    lo = Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps)))
    hi = Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps)))
    c = (lo + hi) / 2
    pad = max((TEMPLATES[n["template"]]["size"][0] ** 2 + TEMPLATES[n["template"]]["size"][1] ** 2 + TEMPLATES[n["template"]]["size"][2] ** 2) ** 0.5 / 2
              for n in RIGS[rig] if n.get("template")) if any(n.get("template") for n in RIGS[rig]) else 4.0
    if NEXT:
        for n in RIGS[rig]:
            for k in n.get("carries", ()):
                pad = max(pad, bpy.data.objects[k].dimensions.length / 2 + 1.0)
    spheres[rig] = {"c": rb(c), "r": round(max((p - c).length for p in ps) + pad, 2),
                    "travels": any(isinstance(ch, dict) and "k" in ch for ch in by[rig]["c"][:3]) or by[rig].get("h") is not None}

# the swing pivots onto the map's game meshes (harbour_g1 landmarks `swings`: one mesh per piece, its rest pivot `m`)
swings = json.load(open(SWING_FROM, encoding="utf-8"))["swings"]
SWING_OF = {}
for n in NODES:
    if not n.get("carries"):
        continue
    ob = bpy.data.objects[n["name"]]
    # the pivot at rest (the map's pose): its location and yaw, its other turns at 0 (the swings' sines sit about 0; the
    # tip-ups' keys go from lying (1.45) to upright (0), and the map has them upright)
    def at_rest(c, i):  # a constant; a sine's middle; keys (the tip-ups' x) -> 0
        if not isinstance(c, dict):
            return c
        if "b" in c:
            return c["b"]
        if n.get("sym"):  # a continuing node: where it is at frame 0 (the map's pose)
            return c["k"][1]
        assert i in (3, 4), (n["name"], "a swing pivot with keys on channel", i)
        return 0.0
    vals = [at_rest(c, i) for i, c in enumerate(n["c"])]
    assert n["parent"] is None, (n["name"], "a swing pivot under a moving parent")
    rest = PRE[n["name"]] @ Matrix.Translation(Vector(vals[:3])) @ Euler(vals[3:6], "XYZ").to_matrix().to_4x4()
    pieces_carried = {k.split(".")[0].split("_")[-1] for k in n["carries"]}
    named = [s for s in swings if s["piece"] in pieces_carried] if NEXT else []
    assert not NEXT or len(named) == 1, (n["name"], pieces_carried)
    best = named[0] if named else min(swings, key=lambda s: (Matrix(s["m"]).translation - rest.translation).length)
    d = (Matrix(best["m"]).translation - rest.translation).length
    # the flags: harbour_life.py's first flutter sine was given base 0, which put each flag pivot's heading to 0 in the
    # preview (6 of 7 fluttered about the wrong heading); the game keeps the map's own heading under the same sines
    bm = Matrix(best["m"])
    m_yaw = math.atan2(bm[1][0], bm[0][0])
    r_yaw = math.atan2(rest[1][0], rest[0][0]) if NEXT else vals[5]  # (m1: the new pivots hold their turn in a still frame, `pre`)
    if abs(((m_yaw - r_yaw + math.pi) % math.tau) - math.pi) > 1e-3:
        assert best["kind"] == "flag", (n["name"], best["kind"], "a heading off the map's")
        rz = n["c"][5]
        if isinstance(rz, dict):
            rz["b"] = round(m_yaw, 5)
        else:
            n["c"][5] = round(m_yaw, 5)
        REPORT["flag_heading_from_map"].append(f"{n['name']} {math.degrees(vals[5]):.1f} -> {math.degrees(m_yaw):.1f} deg")
        vals[5] = m_yaw
        rest = PRE[n["name"]] @ Matrix.Translation(Vector(vals[:3])) @ Euler(vals[3:6], "XYZ").to_matrix().to_4x4()
    rot = (Matrix(best["m"]).to_3x3() - rest.to_3x3())
    n["swing"] = best["mesh"]
    n["rest"] = cf(rest)
    SWING_OF[best["mesh"]] = n["name"]
    REPORT["swing_match"].append(f"{n['name']} -> {best['mesh']} {d:.3f} studs, rot diff {max(abs(x) for r in rot for x in r):.4f}")
if NEXT:
    assert len(SWING_OF) == sum(1 for n in NODES if n.get("carries")), "two pivots on one mesh"
else:
    assert len(SWING_OF) == len(swings), (len(SWING_OF), len(swings), sorted(set(s["mesh"] for s in swings) - set(SWING_OF)))

# the still pieces: one mesh per piece, in place
for piece, objs in STILL.items():
    faces = []
    for o in objs:
        faces += mesh_faces(o, o.matrix_world)
    centre, size = bake(f"Life_{piece}_Still", faces)
    STATICS[f"Life_{piece}_Still"] = {"centre": rb(centre), "size": rbs(size), "from": [o.name for o in objs]}

# --- the palette image, the GLB, the data, the sheet -------------------------------------------------------------------
size = CELL * GRID
img = bpy.data.images.new("life_palette", size, size, alpha=False)
px = [0.0] * (size * size * 4)
for i, rgb in enumerate(COLOURS):
    cx, cy = i % GRID, GRID - 1 - i // GRID
    for y in range(cy * CELL, (cy + 1) * CELL):
        for x in range(cx * CELL, (cx + 1) * CELL):
            k = (y * size + x) * 4
            px[k:k + 4] = [rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, 1.0]
img.pixels = px
img.filepath_raw = os.path.join(OUT, "life_palette.png")
img.file_format = "PNG"
img.save()
PALETTE_MAT.use_nodes = True
nt = PALETTE_MAT.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9

for o in bpy.context.view_layer.objects:
    o.select_set(o in EXPORT)
glb = os.path.join(OUT, "harbour_life.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
    export_image_format="AUTO", export_skins=False, export_animations=False,
)
keys = sum(len(c["k"]) // 2 for n in NODES for c in n["c"] + n.get("sc", []) + ([n["a"]] if "a" in n else []) if isinstance(c, dict) and "k" in c)
data = {
    "fps": FPS, "loop": LOOP, "templates": TEMPLATES, "statics": STATICS, "palette": COLOURS, "triangles": TRIS,
    "nodes": NODES, "rigs": spheres, "errors": {k: round(v, 5) for k, v in ERR.items()}, "keys": keys,
    "report": REPORT,
}
json.dump(data, open(os.path.join(OUT, "life.json"), "w", encoding="utf-8", newline="\n"), indent=1)

per = defaultdict(int)
for n in NODES:
    per[n["piece"]] += 1
print("HARBOUR LIFE GAME", glb, round(os.path.getsize(glb) / 1e6, 3), "MB", len(EXPORT), "meshes", sum(TRIS.values()),
      "triangles", len(COLOURS), "colours,", len(NODES), "nodes,", len(spheres), "rigs,", keys, "keys", flush=True)
print("  errors", dict(ERR), flush=True)
print("  nodes per piece", dict(per), flush=True)
for k, v in REPORT.items():
    print("  ", k, len(v), v[:6], flush=True)
