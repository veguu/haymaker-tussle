"""Map 3's ARENA SNOWMEN as hero props, their SMASH and the CARROT (map3-6, 2026-11-28). Exec in the owner's open Blender
(SHOWROOM): a stage far off the map (x 6000) with the three designs turning on a turntable, and a second stage beside it
playing FOUR ROUNDS a loop, each a snowman of a random design at a random spot, smashed by a fighter running through it,
the carrot flying a different way each round and landing point-down, standing up, wobbling. Never saves.

The owner: "i want the snowman models to look EXTRA BETTER compared to the models in the background islands", "make like
a destroyed vfx when the snowman gets ran out", "the carrot ... spinn ing a bit and landing directly on the ground stand
upwards, so it looks like kinda cartoony", "position of the snow man ALWAYS random, like in game where different rounds
take place", "the animation for the carrot falling and landing should always be different aswell".
Designs: A CLASSIC (top hat with a red band and holly, red/white striped scarf), B COSY (pompom beanie, chunky mustard and
red scarf with fringe, red mittens), C FISHER (a yellow sou'wester for the harbour, navy and white scarf). Every one:
smooth packed snowballs with packed-snow seams, coal eyes with a shine, a coal smile, rosy cheeks, a ridged carrot, coal
buttons, branchy stick arms with twig fingers, a snow mound with twigs at the foot. About 2.5k triangles each.
In the game (later): the same models (MeshParts), a client effect: no collision, a new random set every round, break
when a character comes within ~3 studs (chunks, powder, sparkles, ring, carrot: all short-lived parts and one emitter
burst), rebuild at a random snow cell later; phones fewer snowmen and fewer chunks.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

sc = bpy.context.scene
F0, LOOP, FPS = sc.frame_start, sc.frame_end - sc.frame_start + 1, sc.render.fps
TAU = math.tau
STAGE = Vector((6000.0, 0.0, 0.0))
SMASH = STAGE + Vector((0.0, 70.0, 0.0))
G = 62.0
H = 1.0  # the whole snowman's scale (about 6.6 studs to the top of a hat; a fighter is 5)


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


MATS = {}


def mat(name, rgb, rough=0.7, emit=0.0, alpha=False):
    key = "SM_" + name
    if key in MATS:
        return MATS[key]
    if bpy.data.materials.get(key):  # built by an earlier run (the showroom rebuilds them clean)
        MATS[key] = bpy.data.materials[key]
        return MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(rgb)
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = lin(rgb)
        p.inputs["Emission Strength"].default_value = emit
    if alpha:
        oi = m.node_tree.nodes.new("ShaderNodeObjectInfo")
        m.node_tree.links.new(oi.outputs["Alpha"], p.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
    MATS[key] = m
    return m


def snow_mat(fade=False):
    """Packed snow: white on top, a cool blue in the shade underneath (by the surface's facing), soft sheen. fade=True:
    its alpha follows the object's (only the chunks, which fade); solid snow stays opaque (blended surfaces sort badly)."""
    key = "SM_SnowFade" if fade else "SM_Snow"
    if key in MATS:
        return MATS[key]
    if bpy.data.materials.get(key):
        MATS[key] = bpy.data.materials[key]
        return MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.5
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeMapRange")
    rmp.inputs["From Min"].default_value, rmp.inputs["From Max"].default_value = -0.6, 0.7
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    sock = lambda nm: next(i for i in mix.inputs if i.name == nm and i.type == "RGBA")  # noqa: E731
    sock("A").default_value = lin((196, 212, 236))
    sock("B").default_value = lin((250, 252, 255))
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rmp.inputs["Value"])
    nt.links.new(rmp.outputs["Result"], mix.inputs["Factor"])
    nt.links.new([o for o in mix.outputs if o.type == "RGBA"][0], p.inputs["Base Color"])
    if fade:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(oi.outputs["Alpha"], p.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
    MATS[key] = m
    return m


# --- shapes ---------------------------------------------------------------------------------------------------------
def ico(bm, r, centre=(0, 0, 0), sub=2, jitter=0.0, seed=0, squash=1.0, mi=0, flat=None):
    rng = random.Random(seed)
    res = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in res["verts"]:
        d = v.co.normalized()
        k = 1.0 + jitter * (rng.random() * 2 - 1)
        v.co = Vector((d.x * r * k, d.y * r * k, d.z * r * k * squash))
        if flat is not None and v.co.z < flat:
            v.co.z = flat
        v.co += Vector(centre)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi
    return res["verts"]


def tube(bm, pts, radii, sides=6, mi=0):
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        r = radii[i]
        rings.append([bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * r) for t in (k / sides * TAU for k in range(sides))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            f = bm.faces.new((r0[k], r0[(k + 1) % sides], r1[(k + 1) % sides], r1[k]))
            f.material_index = mi
    for ring, flip in ((rings[0], True), (rings[-1], False)):
        f = bm.faces.new(list(reversed(ring)) if flip else ring)
        f.material_index = mi


def cyl(bm, r1, r2, h, z0=0.0, seg=16, mi=0, centre=(0, 0)):
    lo = [bm.verts.new((centre[0] + math.cos(k / seg * TAU) * r1, centre[1] + math.sin(k / seg * TAU) * r1, z0)) for k in range(seg)]
    hi = [bm.verts.new((centre[0] + math.cos(k / seg * TAU) * r2, centre[1] + math.sin(k / seg * TAU) * r2, z0 + h)) for k in range(seg)]
    for k in range(seg):
        bm.faces.new((lo[k], lo[(k + 1) % seg], hi[(k + 1) % seg], hi[k])).material_index = mi
    bm.faces.new(list(reversed(lo))).material_index = mi
    bm.faces.new(hi).material_index = mi


def make(name, bm, mats, col, smooth=True, loc=(0, 0, 0)):
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for poly in me.polygons:
        poly.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.location = loc
    return o


# --- the snowman --------------------------------------------------------------------------------------------------------
BALLS = (("base", 1.55, 1.35), ("mid", 1.15, 3.28), ("head", 0.86, 4.78))
DESIGNS = {
    "A": dict(hat="top", scarf=((196, 44, 44), (246, 246, 246)), mitts=None),
    "B": dict(hat="beanie", scarf=((222, 168, 52), (196, 50, 44)), mitts=(196, 50, 44)),
    "C": dict(hat="souwester", scarf=((44, 62, 104), (240, 240, 240)), mitts=None),
}


def build(design, name, col, seed=1):
    """-> {part: (object, its centre at the root (local, the snowman facing -y))}. Parts: base, mid, head (each with its
    details as children), carrot, hat, armL, armR, scarf, mound."""
    rng = random.Random(seed)
    D = DESIGNS[design]
    snow, coal = snow_mat(), mat("Coal", (34, 34, 40), rough=0.3)
    shine = mat("Shine", (255, 255, 255), emit=1.5)
    bark = mat("Bark", (100, 72, 50), rough=0.85)
    P = {}
    for nm, r, z in BALLS:
        bm = bmesh.new()
        ico(bm, r * H, sub=3, jitter=0.025, seed=seed * 7 + len(P), squash=0.95, flat=(-r * 0.78 * H if nm == "base" else None))
        if nm != "base":  # packed snow squeezed out at the join below it
            for k in range(11):
                a = k / 11 * TAU + rng.uniform(-0.1, 0.1)
                ico(bm, r * H * 0.2, (math.cos(a) * r * H * 0.66, math.sin(a) * r * H * 0.66, -r * H * 0.74), sub=1, jitter=0.15, seed=seed * 31 + k, squash=0.6)
        P[nm] = (make(f"{name}_{nm}", bm, [snow], col), Vector((0, 0, z * H)))
    hr, mr = BALLS[2][1] * H, BALLS[1][1] * H
    # the face (children of the head): coal eyes with a shine, a coal smile, rosy cheeks, brows
    bm = bmesh.new()
    for sx in (-1, 1):
        d = Vector((sx * 0.34, -0.88, 0.26)).normalized() * hr
        ico(bm, 0.12 * H, d, sub=1, jitter=0.1, seed=seed + sx, mi=0)
        ico(bm, 0.04 * H, d + Vector((-0.04 * sx, -0.09, 0.05)) * H, sub=1, mi=1)
        br = Vector((sx * 0.36, -0.82, 0.52)).normalized() * hr * 1.01
        tube(bm, [br + Vector((-sx * 0.12, 0, -0.03 * sx)) * H, br + Vector((sx * 0.12, 0, 0.04)) * H], [0.035 * H, 0.03 * H], sides=4, mi=0)
        ck = Vector((sx * 0.62, -0.72, -0.08)).normalized() * hr * 0.985
        ico(bm, 0.16 * H, ck, sub=2, squash=0.45, mi=2)
    for k in range(6):
        a = math.radians(-38 + k * 15.2)
        ico(bm, 0.06 * H, Vector((math.sin(a) * 0.5, -0.86, -0.34 - 0.13 * math.cos(a * 1.6))).normalized() * hr, sub=1, jitter=0.15, seed=seed + 40 + k, mi=0)
    face = make(f"{name}_Face", bm, [coal, shine, mat("Cheek", (242, 164, 168), rough=0.8)], col)
    face.parent = P["head"][0]
    # buttons on the middle ball
    bm = bmesh.new()
    for dz in (-0.42, 0.05, 0.5):
        ico(bm, 0.12 * H, Vector((0, -math.sqrt(max(0.1, 1.0 - dz * dz)), dz)) * mr, sub=1, jitter=0.12, seed=seed + 60 + int(dz * 10))
    make(f"{name}_Buttons", bm, [coal], col).parent = P["mid"][0]
    # the carrot: ridged, tapering to a point (local -y), its middle at its origin
    bm = bmesh.new()
    L_, segs = 1.05 * H, 7
    pts = [(0, L_ / 2 - L_ * i / segs, 0) for i in range(segs + 1)]
    radii = [0.15 * H * (1 - i / segs) ** 0.9 + 0.012 for i in range(segs + 1)]
    for i in range(segs):
        tube(bm, [pts[i], pts[i + 1]], [radii[i], radii[i + 1]], sides=7, mi=i % 2)
    tube(bm, [(0, L_ / 2, 0), (0, L_ / 2 + 0.12 * H, 0.05 * H)], [0.06 * H, 0.03 * H], sides=4, mi=2)
    carrot = make(f"{name}_Carrot", bm, [mat("Carrot", (238, 122, 36), rough=0.6), mat("CarrotRidge", (212, 98, 30), rough=0.6), mat("Leaf", (70, 140, 60))], col)
    P["carrot"] = (carrot, P["head"][1] + Vector((0, -hr - 0.42 * H, -0.02 * H)))
    # the hat
    bm = bmesh.new()
    hat = D["hat"]
    if hat == "top":
        cyl(bm, 0.98 * H, 0.98 * H, 0.07 * H, 0, 20, 0)
        cyl(bm, 0.6 * H, 0.64 * H, 0.95 * H, 0.05 * H, 20, 0)
        cyl(bm, 0.615 * H, 0.63 * H, 0.16 * H, 0.1 * H, 20, 1)
        for k, a in enumerate((0.35, 0.8)):  # holly: two leaves and three berries on the band
            tube(bm, [(math.cos(a) * 0.64 * H, -math.sin(a) * 0.64 * H, 0.2 * H), (math.cos(a + 0.35) * 0.66 * H, -math.sin(a + 0.35) * 0.66 * H, 0.32 * H)], [0.1 * H, 0.02 * H], sides=4, mi=2)
        for k in range(3):
            ico(bm, 0.06 * H, (math.cos(0.6 + k * 0.12) * 0.67 * H, -math.sin(0.6 + k * 0.12) * 0.67 * H, (0.22 + 0.05 * k) * H), sub=1, mi=3)
        hm = [mat("HatBlack", (30, 30, 36), rough=0.35), mat("HatBand", (196, 44, 44)), mat("Holly", (40, 120, 60)), mat("Berry", (210, 30, 40), rough=0.3)]
        hz = 0.68 * hr
    elif hat == "beanie":
        res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.86 * H)
        for v in res["verts"]:
            if v.co.z < 0:
                v.co.z *= 0.2
            v.co.z *= 0.9
        for f in bm.faces:
            f.material_index = 0 if int((f.calc_center_median().z / H) * 6) % 2 == 0 else 1
        cyl(bm, 0.9 * H, 0.9 * H, 0.26 * H, -0.12 * H, 20, 1)
        ico(bm, 0.3 * H, (0, 0, 0.9 * H), sub=2, jitter=0.12, seed=seed + 80, mi=1)
        hm = [mat("Beanie", (52, 90, 160)), mat("Wool", (246, 246, 246), rough=0.95)]
        hz = 0.52 * hr
    else:  # the fisher's sou'wester: a rounded crown, a wide brim longer at the back
        res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.78 * H)
        for v in res["verts"]:
            v.co.z = max(v.co.z, 0.0) * 0.85
        n = 24
        inner = [bm.verts.new((math.cos(k / n * TAU) * 0.74 * H, math.sin(k / n * TAU) * 0.74 * H, 0.02 * H)) for k in range(n)]
        outer = [bm.verts.new((math.cos(k / n * TAU) * (1.12 + 0.28 * max(0.0, math.sin(k / n * TAU))) * H, math.sin(k / n * TAU) * (1.12 + 0.28 * max(0.0, math.sin(k / n * TAU))) * H,
                               (-0.12 - 0.22 * max(0.0, math.sin(k / n * TAU))) * H)) for k in range(n)]
        for k in range(n):
            bm.faces.new((inner[k], outer[k], outer[(k + 1) % n], inner[(k + 1) % n]))
        hm = [mat("Souwester", (242, 198, 44), rough=0.45)]
        hz = 0.6 * hr
    P["hat"] = (make(f"{name}_Hat", bm, hm, col), P["head"][1] + Vector((0, 0, hz)))
    # the scarf: a knitted ring at the neck in two-colour stripes, its end hanging down the front with a fringe
    bm = bmesh.new()
    n = 22
    for k in range(n):
        a0, a1 = k / n * TAU, (k + 1) / n * TAU
        tube(bm, [(math.cos(a0) * 0.74 * H, math.sin(a0) * 0.74 * H, 0), (math.cos(a1) * 0.74 * H, math.sin(a1) * 0.74 * H, 0)], [0.2 * H, 0.2 * H], sides=6, mi=(k // 2) % 2)
    tail = [Vector((0.42, -0.68, -0.05)) * H, Vector((0.55, -1.02, -0.55)) * H, Vector((0.6, -1.12, -1.1)) * H]
    for i in range(2):
        tube(bm, [tail[i], tail[i + 1]], [0.17 * H, 0.17 * H], sides=6, mi=i % 2)
    for k in range(4):
        tube(bm, [tail[2] + Vector(((k - 1.5) * 0.08, 0, 0)) * H, tail[2] + Vector(((k - 1.5) * 0.09, -0.02, -0.28)) * H], [0.03 * H, 0.025 * H], sides=4, mi=1)
    P["scarf"] = (make(f"{name}_Scarf", bm, [mat(f"Scarf{design}a", D["scarf"][0], rough=0.95), mat(f"Scarf{design}b", D["scarf"][1], rough=0.95)], col), Vector((0, 0, 4.0 * H)))
    # the arms: branchy sticks with twig fingers (mittens on B)
    for sd, nm in ((-1, "armL"), (1, "armR")):
        bm = bmesh.new()
        s0, s1 = Vector((0, 0, 0)), Vector((sd * 1.45, -0.15, 0.75 + rng.uniform(-0.15, 0.25))) * H
        mid = s0.lerp(s1, 0.5) + Vector((0, 0, 0.12 * H))
        tube(bm, [s0, mid, s1], [0.075 * H, 0.06 * H, 0.04 * H], sides=6, mi=0)
        tube(bm, [mid, mid + Vector((sd * 0.25, -0.05, 0.4)) * H], [0.04 * H, 0.02 * H], sides=4, mi=0)
        if D["mitts"]:
            ico(bm, 0.2 * H, s1 + Vector((sd * 0.12, 0, 0.02)) * H, sub=2, squash=0.8, mi=1)
            ico(bm, 0.09 * H, s1 + Vector((sd * 0.05, -0.12, 0.17)) * H, sub=1, mi=1)
        else:
            for a in (-0.5, 0.1, 0.6):
                tube(bm, [s1, s1 + Vector((sd * math.cos(a) * 0.32, -0.05, math.sin(a) * 0.32 + 0.1)) * H], [0.03 * H, 0.012 * H], sides=4, mi=0)
        mm = [bark] + ([mat("Mitten", D["mitts"], rough=0.95)] if D["mitts"] else [])
        P[nm] = (make(f"{name}_{nm}", bm, mm, col), P["mid"][1] + Vector((sd * mr * 0.86, 0, 0.32 * H)))
    # the mound at the foot, with a few twigs
    bm = bmesh.new()
    ico(bm, 2.1 * H, (0, 0, 0), sub=3, jitter=0.06, seed=seed + 90, squash=0.16, flat=0.0)
    for k in range(3):
        a = rng.uniform(0, TAU)
        p0 = Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.12)) * H
        tube(bm, [p0, p0 + Vector((math.cos(a + 1.4) * 0.5, math.sin(a + 1.4) * 0.5, 0.02)) * H], [0.03 * H, 0.015 * H], sides=4, mi=1)
    P["mound"] = (make(f"{name}_Mound", bm, [snow, bark], col), Vector((0, 0, 0)))
    return P


def stand_matrix(root, yaw, local, extra=Matrix()):
    return Matrix.Translation(root) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Translation(local) @ extra


CARROT_REST = Matrix.Rotation(0.12, 4, "X")  # its tip a touch down


def place_standing(P, root, yaw):
    for nm, (o, loc) in P.items():
        o.matrix_world = stand_matrix(root, yaw, loc, CARROT_REST if nm == "carrot" else Matrix())


# --- keys ---------------------------------------------------------------------------------------------------------------
def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def anim(o, path, idx, frames, vals, interp="LINEAR"):
    cur = getattr(o, path)
    cur[idx] = vals[0]
    o.keyframe_insert(path, index=idx, frame=frames[0])
    fc = next(c for c in fcurves_of(o) if c.data_path == path and c.array_index == idx)
    kp = fc.keyframe_points
    s = len(kp)
    kp.add(len(frames) - 1)
    for i in range(1, len(frames)):
        kp[s + i - 1].co = (frames[i], float(vals[i]))
    for p in kp:
        p.interpolation = interp
    fc.update()
    if not any(md.type == "CYCLES" for md in fc.modifiers):
        fc.modifiers.new("CYCLES")


def track(o, states, alpha=False):
    """states: [(frame, matrix_world or None (hidden), alpha)]: keys loc/rot/scale (+ alpha); hidden = scale 0."""
    fr = [s[0] for s in states]
    loc, rot, scl, al = [], [], [], []
    last_q = None
    for f, M, a in states:
        if M is None:
            t, q, s = (loc[-1] if loc else Vector()), (last_q or Quaternion()), Vector((0, 0, 0))
        else:
            t, q, s = M.decompose()
        if last_q is not None and last_q.dot(q) < 0:
            q = -q
        last_q = q
        loc.append(t)
        rot.append(q)
        scl.append(s)
        al.append(a)
    o.rotation_mode = "QUATERNION"
    for i in range(3):
        anim(o, "location", i, fr, [v[i] for v in loc])
        anim(o, "scale", i, fr, [v[i] for v in scl])
    for i in range(4):
        anim(o, "rotation_quaternion", i, fr, [q[i] for q in rot])
    if alpha:
        anim(o, "color", 3, fr, al)


def coll(name, parent=None):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for c in list(old.children):
            bpy.data.collections.remove(c)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c


def camera(name, eye, look, lens, col):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.2, 20000
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    o.location = Vector(eye)
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


def stage(name, centre, r, col):
    """A level snowy floor, its top exactly at the ground (z 0), so whatever lands on it sits on it."""
    bm = bmesh.new()
    cyl(bm, r, r, 0.6, -0.6, 48, 0)
    o = make(name, bm, [snow_mat()], col, smooth=False, loc=centre)
    return o


# --- the showroom: the three designs on a turntable ------------------------------------------------------------------
def showroom(col, cams):
    stage("SM_Stage_Show", STAGE, 26.0, col)
    for k, d in enumerate("ABC"):
        P = build(d, f"SM_Show_{d}", col, seed=11 + k)
        root = bpy.data.objects.new(f"SM_Show_{d}_Turn", None)
        col.objects.link(root)
        root.location = STAGE + Vector(((k - 1) * 7.5, 0, 0))
        for nm, (o, loc) in P.items():
            o.parent = root
            o.matrix_parent_inverse = Matrix()
            o.matrix_basis = Matrix.Translation(loc) @ (CARROT_REST if nm == "carrot" else Matrix())
        root.rotation_mode = "XYZ"
        root.rotation_euler = (0, 0, 0)
        root.keyframe_insert("rotation_euler", index=2, frame=F0)
        root.rotation_euler[2] = TAU
        root.keyframe_insert("rotation_euler", index=2, frame=F0 + LOOP)
        for fc in fcurves_of(root):
            for p in fc.keyframe_points:
                p.interpolation = "LINEAR"
            fc.modifiers.new("CYCLES")
    camera("Look_Snowman_Show", STAGE + Vector((0, -27, 5.0)), STAGE + Vector((0, 0, 3.0)), 38, cams)
    for k, d in enumerate("ABC"):  # a close camera on each design
        camera(f"Look_Snowman_Show_{d}", STAGE + Vector(((k - 1) * 7.5, -10.5, 4.4)), STAGE + Vector(((k - 1) * 7.5, 0, 3.3)), 40, cams)


# --- the smash: four rounds a loop, each its own design, spot and carrot ---------------------------------------------
def life_of(col, cams, rd, design, spot, yaw, r0, RL, t_build, t_hit, t_end, run, rng, prefix="SM_R", cam_prefix="Look_Snowman_Round"):
    """One snowman's life in frames r0..r0+RL: built at t_build, standing, then (t_hit) smashed by a fighter running
    through it along `run` (chunks, powder, sparkles, ring, coal, the hat/arms/scarf thrown, the carrot landing point-
    down at a random tilt), or (t_hit None) sinking away before t_end. Names start with `prefix`."""
    snow, coal = snow_mat(), mat("Coal", (34, 34, 40), rough=0.3)
    star = mat("Sparkle", (236, 248, 255), emit=8.0)
    puff_m = mat("Powder", (246, 249, 255), emit=0.3, alpha=True)
    FR = list(range(F0, F0 + LOOP + 1))
    P = build(design, f"{prefix}{rd}", col, seed=100 + rd + (0 if prefix == "SM_R" else 37))
    smash = t_hit is not None
    if not smash:
        t_hit = t_end + 10 ** 6
    def standing(f, nm, loc):
        M = stand_matrix(spot, yaw, loc, CARROT_REST if nm == "carrot" else Matrix())
        if not smash and f >= t_end - 14:  # not hit this round: it sinks away before the round ends
            t_, q_, s_ = M.decompose()
            return Matrix.LocRotScale(t_ - Vector((0, 0, 1.5 * (1 - (t_end - f) / 14))), q_, s_ * max(0.02, (t_end - f) / 14))
        if f < t_build + 36:  # building: the balls grow one after another, the rest pops on
            win = {"mound": (0, 8), "base": (4, 16), "mid": (12, 24), "head": (20, 30), "armL": (26, 32), "armR": (26, 32),
                   "scarf": (28, 34), "carrot": (30, 35), "hat": (31, 36)}[nm]
            g = min(1.0, max(0.0, (f - t_build - win[0]) / (win[1] - win[0])))
            g = g * g * (3 - 2 * g)
            if g <= 0:
                return None
            if nm == "hat":
                return Matrix.Translation((0, 0, 2.5 * (1 - g))) @ M
            t, q, s = M.decompose()
            return Matrix.LocRotScale(t, q, s * max(0.02, g))
        return M

    def flight(p0, v, spin_axis, spin, land_z, f, q0=Quaternion(), land_q=None, bounce=True):
        """Thrown at t_hit from p0 with v; lands at land_z, (a small bounce), slides to a stop."""
        t = (f - t_hit) / FPS
        tl = (v.z + math.sqrt(v.z * v.z + 2 * G * max(0.0, p0.z - land_z))) / G
        if t <= tl:
            p = p0 + v * t + Vector((0, 0, -0.5 * G * t * t))
            if land_q is not None:
                q = q0.slerp(land_q, t / tl) if spin == 0 else q0 @ Quaternion(spin_axis, spin * t / tl)
            else:
                q = q0 @ Quaternion(spin_axis, spin * t / tl)
            return p, q, False
        pl = p0 + v * tl + Vector((0, 0, -0.5 * G * tl * tl))
        pl.z = land_z
        tau = min(t - tl, 0.35)
        vh = Vector((v.x, v.y, 0)) * 0.6
        p = pl + vh * (tau - tau * tau / 0.7)
        q = (q0 @ Quaternion(spin_axis, spin)) if land_q is None else land_q
        return p, q, True
    # the whole snowman: built, standing, then thrown apart at the hit
    for nm, (o, loc) in P.items():
        states = []
        M0 = stand_matrix(spot, yaw, loc, CARROT_REST if nm == "carrot" else Matrix())
        p0, q0, s0 = M0.decompose()
        out = Vector((p0.x - spot.x, p0.y - spot.y, 0))
        out = out.normalized() if out.length > 0.2 else Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
        if nm == "carrot":  # spins up, a different flight every round, lands point-down STANDING UP and wobbles
            v = run * rng.uniform(3, 7) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * rng.uniform(1, 4) + Vector((0, 0, rng.uniform(11, 16)))
            flips = rng.choice((1, 2, 3)) * TAU + rng.uniform(-0.2, 0.2)
            axis = Vector((-v.y, v.x, 0)).normalized()
            sink = 0.25 * H
            land_z = 1.05 * H / 2 - sink
            up_q = Quaternion((1, 0, 0), math.pi / 2)  # the tip (local -y) straight down...
            # ...then RESTING AT A RANDOM TILT (owner: "carrots should always tilt in random position aswell tho when its in
            # the ground"): a random lean, 10-32 degrees, toward a random side
            tilt_q = Quaternion(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized(), rng.uniform(0.18, 0.56))
            up_q = tilt_q @ up_q
            wob_axis = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
            wob = (rng.uniform(0.25, 0.5), rng.uniform(13, 20), rng.uniform(2.5, 4.0))
            tl = (v.z + math.sqrt(v.z * v.z + 2 * G * max(0.0, p0.z - land_z))) / G
        for f in FR:
            if f < r0 or f >= r0 + RL or f >= t_end:
                states.append((f, None, 1.0))
            elif f < t_hit:
                states.append((f, standing(f, nm, loc), 1.0))
            elif nm in ("base", "mid", "head"):
                states.append((f, None, 1.0))  # shattered: the chunks take over
            elif nm == "mound":
                t = (f - t_hit) / FPS
                states.append((f, Matrix.LocRotScale(p0, q0, s0 * (1.0 - 0.5 * min(1.0, t / 0.3))), 1.0))
            elif nm == "carrot":
                t = (f - t_hit) / FPS
                if t <= tl:
                    p = p0 + v * t + Vector((0, 0, -0.5 * G * t * t))
                    q = (q0 @ Quaternion(axis, flips * (t / tl))).slerp(up_q, (t / tl) ** 3)
                else:
                    pl = p0 + v * tl + Vector((0, 0, -0.5 * G * tl * tl))
                    tip = Vector((pl.x, pl.y, -sink))  # stuck in the snow: it wobbles about its tip
                    tt = t - tl
                    ang = wob[0] * math.exp(-wob[2] * tt) * math.sin(wob[1] * tt)
                    qw = Quaternion(wob_axis, ang)
                    q = qw @ up_q
                    p = tip + (qw @ tilt_q) @ Vector((0, 0, 1.05 * H / 2))
                states.append((f, Matrix.LocRotScale(p, q, s0), 1.0))
            else:  # hat, arms, scarf: thrown, tumbling, landing
                upv = {"hat": 15.0, "armL": 9.0, "armR": 9.0, "scarf": 7.0}[nm]
                rs = random.Random(rd * 100 + sum(map(ord, nm)))
                v_ = run * rs.uniform(4, 8) + out * rs.uniform(2, 5) + Vector((0, 0, upv * rs.uniform(0.8, 1.15)))
                ax = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.3, 0.3))).normalized()
                lz = {"hat": 0.3, "armL": 0.1, "armR": 0.1, "scarf": 0.1}[nm]
                land_q = None
                if nm == "hat":
                    land_q = Quaternion((0, 0, 1), rs.uniform(0, TAU)) @ Quaternion((1, 0, 0), rs.choice((0.0, math.pi)) + rs.uniform(-0.25, 0.25))
                p, q, landed = flight(p0, v_, ax, rs.uniform(6, 12), lz, f, q0, None, True)
                if land_q is not None and landed:
                    q = land_q
                sc_ = s0.copy()
                if nm == "scarf" and landed:
                    sc_ = Vector((s0.x * 1.1, s0.y * 1.1, s0.z * 0.4))
                states.append((f, Matrix.LocRotScale(p, q, sc_), 1.0))
        track(o, states)
    if not smash:
        return P
    # the chunks: each ball bursts into packed-snow chunks that fly, land, slide and fade
    for nm, r, z in BALLS:
        c0 = spot + Vector((0, 0, z * H))
        for k in range(9 if nm == "base" else 7):
            rs = random.Random(rd * 1000 + k + int(z * 10))
            bm = bmesh.new()
            cr = r * H * rs.uniform(0.32, 0.5)
            ico(bm, cr, sub=1, jitter=0.22, seed=rd * 50 + k)
            ch = make(f"{prefix}{rd}_Chunk_{nm}{k}", bm, [snow_mat(fade=True)], col, smooth=False)
            off = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.6, 0.8))) * r * H * 0.5
            v = run * rs.uniform(5, 11) + Vector((off.x, off.y, 0)).normalized() * rs.uniform(3, 7) + Vector((0, 0, rs.uniform(4, 11)))
            ax = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))).normalized()
            states = []
            for f in FR:
                if f < t_hit or f >= t_end or f < r0 or f >= r0 + RL:
                    states.append((f, None, 1.0))
                    continue
                p, q, landed = flight(c0 + off, v, ax, rs.uniform(5, 11), cr * 0.55, f)
                t = (f - t_hit) / FPS
                melt = min(1.0, max(0.0, (t - 2.2) / 1.0))
                s = Vector((1, 1, 1)) * (1.0 - 0.6 * melt)
                if landed:
                    s.z *= 0.75
                states.append((f, Matrix.LocRotScale(p, q, s), 1.0 - melt))
            track(ch, states, alpha=True)
    # the VFX: a powder burst, sparkles, a ring of snow on the ground, coal bits
    for k in range(10):
        rs = random.Random(rd * 77 + k)
        bm = bmesh.new()
        ico(bm, 1.0, sub=2, jitter=0.1, seed=k)
        pf = make(f"{prefix}{rd}_Powder{k}", bm, [puff_m], col)
        pf.visible_shadow = False
        c = spot + Vector((rs.uniform(-0.8, 0.8), rs.uniform(-0.8, 0.8), rs.uniform(1.0, 4.5) * H))
        d = (run * 0.6 + Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0.2, 1.0)))).normalized()
        states = []
        for f in FR:
            t = (f - t_hit) / FPS
            if f < t_hit or t > 1.0 or f < r0 or f >= r0 + RL:
                states.append((f, None, 0.0))
                continue
            e = 1 - (1 - t) ** 3
            states.append((f, Matrix.LocRotScale(c + d * 4.5 * e, Quaternion(), Vector((1, 1, 1)) * (0.35 + 1.5 * e)), 0.42 * (1 - t) ** 1.5))
        track(pf, states, alpha=True)
    for k in range(10):
        rs = random.Random(rd * 91 + k)
        bm = bmesh.new()
        for ax in ((1, 0.12, 0.12), (0.12, 1, 0.12), (0.12, 0.12, 1)):
            bmesh.ops.create_cube(bm, size=0.5, matrix=Matrix.Diagonal(Vector(ax)).to_4x4())
        sp = make(f"{prefix}{rd}_Sparkle{k}", bm, [star], col, smooth=False)
        sp.visible_shadow = False
        c = spot + Vector((0, 0, rs.uniform(1.5, 4.5) * H))
        d = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0.0, 1.0))).normalized()
        states = []
        for f in FR:
            t = (f - t_hit) / FPS
            if f < t_hit or t > 0.75 or f < r0 or f >= r0 + RL:
                states.append((f, None, 1.0))
                continue
            twk = abs(math.sin(t * 22 + k))
            states.append((f, Matrix.LocRotScale(c + d * 6.0 * (1 - (1 - t / 0.75) ** 2), Quaternion((0, 0, 1), t * 9), Vector((1, 1, 1)) * (0.4 + 0.8 * twk) * (1 - t / 0.75)), 1.0))
        track(sp, states)
    bm = bmesh.new()
    n = 28
    inner = [bm.verts.new((math.cos(k / n * TAU) * 0.8, math.sin(k / n * TAU) * 0.8, 0.06)) for k in range(n)]
    outer = [bm.verts.new((math.cos(k / n * TAU), math.sin(k / n * TAU), 0.06)) for k in range(n)]
    for k in range(n):
        bm.faces.new((inner[k], outer[k], outer[(k + 1) % n], inner[(k + 1) % n]))
    ring = make(f"{prefix}{rd}_Ring", bm, [puff_m], col, smooth=False)
    ring.visible_shadow = False
    states = []
    for f in FR:
        t = (f - t_hit) / FPS
        if f < t_hit or t > 0.6 or f < r0 or f >= r0 + RL:
            states.append((f, None, 0.0))
            continue
        states.append((f, Matrix.LocRotScale(spot, Quaternion(), Vector((1, 1, 1)) * (1.0 + 6.0 * (1 - (1 - t / 0.6) ** 2))), 0.8 * (1 - t / 0.6)))
    track(ring, states, alpha=True)
    for k in range(6):  # coal bits (eyes, smile, buttons) scattered
        rs = random.Random(rd * 13 + k)
        bm = bmesh.new()
        ico(bm, 0.11 * H, sub=1, jitter=0.15, seed=k)
        cb = make(f"{prefix}{rd}_Coal{k}", bm, [coal], col, smooth=False)
        c0 = spot + Vector((0, 0, rs.uniform(3.0, 5.0) * H))
        v = run * rs.uniform(4, 9) + Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), 0)) * 4 + Vector((0, 0, rs.uniform(6, 11)))
        states = []
        for f in FR:
            if f < t_hit or f >= t_end or f < r0 or f >= r0 + RL:
                states.append((f, None, 1.0))
                continue
            p, q, _ = flight(c0, v, Vector((1, 0, 0)), 8.0, 0.08, f)
            states.append((f, Matrix.LocRotScale(p, q, Vector((1, 1, 1))), 1.0))
        track(cb, states)
    side = Vector((-run.y, run.x, 0))
    camera(f"{cam_prefix}{rd + 1}", spot + side * 15 + run * 3 + Vector((0, 0, 4.0)), spot + run * 3 + Vector((0, 0, 1.8)), 30, cams)
    # the fighter who runs through it
    runner = bpy.data.objects.new(f"{prefix}{rd}_Runner", None)
    col.objects.link(runner)
    for size, off, rgb in (((0.95, 0.95, 2.0), (-0.5, 0, 1.0), (40, 44, 60)), ((0.95, 0.95, 2.0), (0.5, 0, 1.0), (40, 44, 60)),
                           ((2.0, 1.0, 2.0), (0, 0, 3.0), ((190, 52, 44), (52, 128, 132), (214, 166, 60), (52, 70, 110))[rd % 4]),
                           ((0.95, 0.95, 2.0), (-1.5, 0, 3.0), (236, 196, 160)), ((0.95, 0.95, 2.0), (1.5, 0, 3.0), (236, 196, 160)),
                           ((1.25, 1.25, 1.25), (0, 0, 4.65), (236, 196, 160))):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(off) @ Matrix.Diagonal(Vector(size)).to_4x4())
        pc = make(f"{prefix}{rd}_RunnerPart", bm, [mat(f"Fighter{rgb}", rgb)], col, smooth=False)
        pc.parent = runner
    yaw_r = math.atan2(run.y, run.x) - math.pi / 2
    states = []
    for f in FR:
        t = (f - t_hit) / FPS
        if t < -1.6 or t > 1.3 or f < r0 or f >= r0 + RL:
            states.append((f, None, 1.0))
            continue
        p = spot + run * 26.0 * t + Vector((0, 0, 0.25 * abs(math.sin(t * 16))))
        states.append((f, Matrix.LocRotScale(p, Quaternion((0, 0, 1), yaw_r), Vector((1, 1, 1))), 1.0))
    track(runner, states)


def smash_rounds(col, cams):
    stage("SM_Stage_Smash", SMASH, 34.0, col)
    snow, coal = snow_mat(), mat("Coal", (34, 34, 40), rough=0.3)
    star = mat("Sparkle", (236, 248, 255), emit=8.0)
    puff_m = mat("Powder", (246, 249, 255), emit=0.3, alpha=True)
    rounds = 4
    RL = LOOP // rounds
    rng = random.Random(4207)
    FR = list(range(F0, F0 + LOOP + 1))
    for rd in range(rounds):
        r0 = F0 + rd * RL
        design = rng.choice("ABC")
        spot = SMASH + Vector((rng.uniform(-16, 16), rng.uniform(-14, 10), 0))
        yaw = rng.uniform(-0.6, 0.6)
        run = Vector((rng.choice((-1, 1)), rng.uniform(-0.35, 0.35), 0)).normalized()
        life_of(col, cams, rd, design, spot, yaw, r0, RL, r0 + 8, r0 + 100, r0 + RL - 6, run, rng)
    camera("Look_Snowman_Smash", SMASH + Vector((0, -40, 14)), SMASH + Vector((0, -2, 1.5)), 30, cams)


# --- the ARENA: a new random set every round (map3-6) -----------------------------------------------------------------
def arena_rounds(col, cams, rounds=2, per_round=5, smashed=2):
    """On the arena (owner: "position of the snow man ALWAYS random, like in game where different rounds take place"): each
    round a NEW set of snowmen at random snow cells (never on or next to the ice), random designs, facing the arena camera
    more or less; two of them smashed by fighters running through at random moments (the carrot landing at its own random
    tilt); the rest sink away as the round ends; the next round a new set. The preview loops 2 rounds in 30 s; in the
    game every round is new."""
    here = os.path.dirname(os.path.abspath(globals().get("__file__") or ""))
    sys.path.insert(0, here)
    import harbour_floor as HF
    L = HF.layout()
    okm = (L["snow"] | L["trod"]) & ~HF.grow(L["stream"] | L["plate"], 3) & (HF.DIST > 0.15) & (HF.DIST < 0.86)
    js, is_ = np.nonzero(okm)
    xy = np.stack((-HF.R + is_ * 2 + 1.0, -HF.R + js * 2 + 1.0), 1)
    cam = bpy.data.objects["Fighter"].matrix_world.translation.copy()
    RL = LOOP // rounds
    rng = random.Random(5313)
    made = []
    for rd in range(rounds):
        r0 = F0 + rd * RL
        spots = []
        while len(spots) < per_round:
            q = Vector((*xy[rng.randrange(len(xy))], 0.0))
            if all((q - s_).length > 32 for s_ in spots):
                spots.append(q)
        near = sorted(range(per_round), key=lambda k: (spots[k] - Vector((cam.x, cam.y, 0))).length)[:smashed]
        for k, spot in enumerate(spots):
            idx = rd * per_round + k
            d = Vector((cam.x - spot.x, cam.y - spot.y, 0)).normalized()
            yaw = math.atan2(d.x, -d.y) + rng.uniform(-0.6, 0.6)
            t_build = r0 + 6 + rng.randint(0, 30)
            t_hit, run = None, Vector((1, 0, 0))
            if k in near:
                t_hit = r0 + rng.randint(90, RL - 110)
                side = Vector((-d.y, d.x, 0)) * rng.choice((-1, 1))
                run = (side - d * rng.uniform(-0.3, 0.3)).normalized()
            life_of(col, cams, idx, rng.choice("ABC"), spot, yaw, r0, RL, t_build, t_hit, r0 + RL - 4, run, rng,
                    prefix="Arena_SM_", cam_prefix="Look_W_Snowman")
            made.append((rd, round(spot.x), round(spot.y), t_hit is not None))
    camera("Look_W_ArenaSnowmen", (0.0, -215.0, 70.0), (0.0, 0.0, 0.0), 32, cams)
    return made


CAMS = bpy.data.collections.get("Life_Cameras") or sc.collection
if globals().get("ARENA"):
    life = bpy.data.collections.get("Life") or sc.collection
    for o in [o for o in bpy.data.objects if o.name.startswith("Look_W_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    COL = coll("W_ArenaSnowmen", life)
    made = arena_rounds(COL, CAMS)
    result = {"objects": len(COL.all_objects), "snowmen": made}
else:
    COL = coll("Snowman_Showroom (map3-6)")
    for m_ in [m_ for m_ in bpy.data.materials if m_.name.startswith("SM_")]:  # rebuilt clean on every run
        bpy.data.materials.remove(m_)
    for nm in [o.name for o in bpy.data.objects if o.name.startswith(("Look_Snowman_Show", "Look_Snowman_Smash", "Look_Snowman_Round"))]:
        o = bpy.data.objects.get(nm)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    showroom(COL, CAMS)
    if not globals().get("SHOWROOM_ONLY"):
        smash_rounds(COL, CAMS)
    tris = sum(len(o.data.polygons) for o in COL.all_objects if o.type == "MESH" and o.name.startswith("SM_Show_A"))
    result = {"objects": len(COL.all_objects), "design_A_faces": tris}
