"""THE FROZEN HARBOUR's LIFE (Map 3), modelled and animated for the owner to check in his live Blender (map3-4, 2026-11-28).

Run on his open map (`out/suite/harbour_r1/harbour_layout.blend` with the collection `Map3_islands (painted)` and the
roaming lamp rig `LampTurn`): exec this file with LIFE_FROM = a build folder whose landmarks.json has "life" and "isles"
(harbour.py from map3-4 on: `out/suite/harbour_r4_dry`) and, optionally, LIFE_ONLY = "ABC" to rebuild just those pieces.
Never saves.

The owner (2026-11-28): "why not just do all of it" on my lettered life list A-O, then, while it was being built, "you
should add like penguins on an island or create another island for them, give more ideas of like living things that can
exist on this map. if u have ideas add them" (P-V; the penguins' rookery island is in harbour.py). Every piece SUBTLE,
blocky and small like Map 1's and Map 2's life ("a bland model like everything else"), each in its own collection under
"Life" (toggle to compare) with Look_* cameras; he checks them moving and cuts what he does not like.
  A snow falling           B spindrift (floor streaks in gusts, puffs off the north cornices)
  C chimney smoke          D the lantern brightens as the beam faces the arena camera; glints on the ice under the patch
  E gulls                  F seals on the floes          G ice fishers jigging, a catch, two tip-up flags springing
  H windows off and on, street lamps flickering          I hoist crates swinging, cod swaying, flags fluttering
  J snow sliding off roofs K a sparkle down the frozen fall     L a dog sled round the bay      M breath in the cold
  (O sound: not in Blender; in Studio later.)
  P penguins on the rookery    Q arctic foxes    R snowy owls    S puffins on the cliff's ledges    T reindeer
  U a polar bear and cub on the ice-breaker's ice    V townsfolk (walkers, a snow shoveller, kids sledding)
Every cycle repeats a whole number of times in the scene's 30 s loop (the lamp's), so nothing pops when it restarts.
Pieces I and G move a few things that are IN the painted bake (hoist crates and ropes, cod, pennants, two tip-ups): their
faces are moved out of the merged bake meshes into their own objects (still painted), kept in `Map3_islands (painted)`
as `Map_Harbour_Life_*` and reused on a re-run, so a re-run never cuts twice.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

SRC = globals().get("LIFE_FROM") or os.path.dirname(bpy.data.filepath)
DATA = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))
LA, IS = DATA["life"], DATA["isles"]
ONLY = globals().get("LIFE_ONLY")
sc = bpy.context.scene
F0, LOOP, FPS = sc.frame_start, sc.frame_end - sc.frame_start + 1, sc.render.fps
TAU = math.tau
WIND = Vector((0.3, -1.0, 0.0)).normalized()  # from the north (the lighthouse) toward the lobby, a little east
PAINTED = bpy.data.collections["Map3_islands (painted)"]
REPORT = {}


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


MATS = {}


def mat(rgb, glow=0.0, alpha=False, rough=0.85):
    k = (rgb, glow, alpha, rough)
    if k in MATS:
        return MATS[k]
    name = f"Life_{rgb[0]}_{rgb[1]}_{rgb[2]}{'_g%g' % glow if glow else ''}{'_a' if alpha else ''}"
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = lin(rgb)
    p.inputs["Roughness"].default_value = rough
    if glow:
        p.inputs["Emission Color"].default_value = lin(rgb)
        p.inputs["Emission Strength"].default_value = glow
    if alpha:
        oi = m.node_tree.nodes.get("ObjInfo") or m.node_tree.nodes.new("ShaderNodeObjectInfo")
        oi.name = "ObjInfo"
        m.node_tree.links.new(oi.outputs["Alpha"], p.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            m.blend_method = "BLEND"
    MATS[k] = m
    return m


def halo_mat(rgb, glow):
    """A soft glowing ball: opaque toward its middle, clear at its rim (Layer Weight facing), times the object's alpha."""
    name = f"Life_Halo_{rgb[0]}_{rgb[1]}_{rgb[2]}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(rgb)
    em.inputs["Strength"].default_value = glow
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.5
    nt.links.new(inv.outputs[0], pw.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(oi.outputs["Alpha"], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        m.blend_method = "BLEND"
    return m


def life_root():
    c = bpy.data.collections.get("Life")
    if c is None:
        c = bpy.data.collections.new("Life")
        sc.collection.children.link(c)
    return c


def coll(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for c in list(old.children):
            bpy.data.collections.remove(c)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    life_root().children.link(c)
    return c


class Blocks:
    """A small block model: boxes with their own materials, made into one object (quarry_life.py's)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def box(self, m, c, size, taper=1.0, rot=None):
        if m not in self.mats:
            self.mats.append(m)
        mi = self.mats.index(m)
        sx, sy, sz = size
        R = Euler(rot).to_matrix() if rot else None
        vs = []
        for z in (-0.5, 0.5):
            t = taper if z > 0 else 1.0
            for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                v = Vector((x * sx * t, y * sy * t, z * sz))
                if R:
                    v = R @ v
                vs.append(self.bm.verts.new(Vector(c) + v))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            face = self.bm.faces.new([vs[i] for i in f])
            face.material_index = mi
        return self

    def make(self, name, col, loc=(0, 0, 0), parent=None):
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        col.objects.link(o)
        if parent:
            o.parent = parent
        o.location = loc
        o.visible_shadow = False
        return o


def obj(name, me, col, loc=(0, 0, 0), m=None, parent=None):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    if parent:
        o.parent = parent
    o.location = loc
    o.visible_shadow = False
    if m is not None and len(o.material_slots):
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = m
    return o


def empty(name, col, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.5
    col.objects.link(o)
    if parent:
        o.parent = parent
    o.location = loc
    return o


def shared_mesh(name, build):
    me = bpy.data.meshes.get(name)
    if me:
        return me
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat((255, 255, 255)))
    return me


PUFF = shared_mesh("Life_PuffMesh", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0))
CUBE = shared_mesh("Life_CubeMesh", lambda bm: bmesh.ops.create_cube(bm, size=1.0))
BALL = shared_mesh("Life_BallMesh", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0))


def _star(bm):
    for ax in ((1.0, 0.12, 0.12), (0.12, 1.0, 0.12), (0.12, 0.12, 1.0)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal(Vector(ax)).to_4x4())


STAR = shared_mesh("Life_StarMesh", _star)


# --- keys ---------------------------------------------------------------------------------------------------------------
def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def _fc(o, path, idx):
    for c in fcurves_of(o):
        if c.data_path == path and (idx is None or c.array_index == idx):
            return c
    return None


def anim(o, path, idx, frames, vals, interp="LINEAR", cyc=True):
    """Keys on one channel, written in one go (fast), with a Cycles modifier: the channel repeats every
    (last frame - first frame)."""
    cur = getattr(o, path)
    if idx is None:
        setattr(o, path, type(cur)(vals[0]))
        o.keyframe_insert(path, frame=frames[0])
    else:
        cur[idx] = vals[0]
        o.keyframe_insert(path, index=idx, frame=frames[0])
    fc = _fc(o, path, idx)
    n = len(frames) - 1
    if n > 0:
        kp = fc.keyframe_points
        s = len(kp)
        kp.add(n)
        for i in range(n):
            kp[s + i].co = (frames[i + 1], float(vals[i + 1]))
    for p in fc.keyframe_points:
        p.interpolation = interp
        if interp == "BEZIER":
            p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    if cyc and not any(md.type == "CYCLES" for md in fc.modifiers):
        fc.modifiers.new("CYCLES")
    return fc


def fngen(o, path, idx, amp, cycles, phase=0.0, base=None):
    """A sine on one channel (added on top of any keys there): `cycles` whole cycles per loop."""
    fc = _fc(o, path, idx)
    if fc is None:
        v = (getattr(o, path)[idx] if idx is not None else getattr(o, path)) if base is None else base
        fc = anim(o, path, idx, [F0], [v], cyc=False)
    md = fc.modifiers.new("FNGENERATOR")
    md.function_type = "SIN"
    md.amplitude = amp
    md.phase_multiplier = cycles * TAU / LOOP
    md.phase_offset = phase - cycles * TAU / LOOP * F0
    md.use_additive = True
    return fc


def frames_every(step):
    fr = list(range(F0, F0 + LOOP + 1, step))
    if fr[-1] != F0 + LOOP:
        fr.append(F0 + LOOP)
    return fr


def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        p = out[-1]
        while v - p > math.pi:
            v -= TAU
        while v - p < -math.pi:
            v += TAU
        out.append(v)
    return out


def bake(o, fn, step=2, rot=True):
    """fn(t in [0, 1)) -> (location, (rx, ry, rz)); keyed every `step` frames, the loop closing on itself."""
    fr = frames_every(step)
    L, R = [], []
    for f in fr:
        loc, r = fn(((f - F0) / LOOP) % 1.0)
        L.append(Vector(loc))
        R.append(r)
    for i in range(3):
        anim(o, "location", i, fr, [v[i] for v in L])
        if rot:
            anim(o, "rotation_euler", i, fr, unwrap([r[i] for r in R]))


def visible(o, spans):
    """Shown only inside the (start, end) spans of the loop, in seconds (hide keys, CONSTANT), with all its children (a
    parent's hide keys do not hide them)."""
    pts = [(F0, 1.0)]
    for a, b in spans:
        pts += [(F0 + round(a * FPS), 0.0), (F0 + round(b * FPS), 1.0)]
    pts.append((F0 + LOOP, pts[0][1]))
    pts.sort()
    fr, vals = [p[0] for p in pts], [p[1] for p in pts]
    for ob in [o] + list(o.children_recursive):
        if _fc(ob, "hide_viewport", None) is not None:
            continue
        for path in ("hide_viewport", "hide_render"):
            anim(ob, path, None, fr, vals, interp="CONSTANT")


def sec(t):
    return F0 + round(t * FPS)


def yaw_to(d):
    """The yaw that turns a model facing +y toward horizontal direction d."""
    return math.atan2(d.y, d.x) - math.pi / 2


def V(p):
    return Vector(p)


def rbx(x, z, y):  # a Roblox point (x, z across, y up) in Blender
    return Vector((x, -z, y))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def camera(name, eye, look, lens=50):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.5, 20000
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    CAMS.objects.link(o)
    o.location = Vector(eye)
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


def look_from_arena(name, target, dist, up, lens=50, side=0.0):
    """A camera between the arena and `target`, `dist` studs off it toward the arena, `up` above it."""
    t = Vector(target)
    h = Vector((-t.x, -t.y, 0.0)).normalized()
    s = Vector((-h.y, h.x, 0.0))
    return camera(name, t + h * dist + s * side + Vector((0, 0, up)), t, lens)


class Isle:
    """An island's own frame from landmarks.json (harbour.py's Isle): local -y faces the arena."""

    def __init__(self, name):
        d = IS[name]
        self.name, self.d = name, d
        self.M = Matrix(d["M"])
        self.Mi = self.M.inverted()
        self.rx, self.rz, self.top, self.hole, self.hill = d["rx"], d["rz"], d["top"], d["hole"], d["hill"] or 0.0
        self.s = sum(map(ord, name))
        self.c = self.M.translation.copy()

    def shape(self, a):
        s = self.s
        return 1.0 + 0.06 * math.sin(3 * a + s) + 0.035 * math.sin(5 * a + s * 0.7) + 0.02 * math.sin(9 * a + s * 1.3)

    def f(self, u, v):
        a = math.atan2(v / self.rz, u / self.rx)
        return math.hypot(u / self.rx, v / self.rz) / self.shape(a)

    def surf(self, u, v):
        f = self.f(u, v)
        if self.hole and f < self.hole:
            return self.top - 0.9
        return self.top + 0.8 * (1.0 - min(1.0, f)) + self.hill * math.exp(-((f / 0.5) ** 2))

    def ground(self, u, v, lift=0.0):
        return self.M @ Vector((u, v, self.surf(u, v) + lift))

    def local(self, p):
        q = self.Mi @ Vector((p[0], p[1], 0.0))
        return q.x, q.y

    def dirw(self, du, dv):
        return (self.M.to_3x3() @ Vector((du, dv, 0.0))).normalized()


INK, EYE = mat((28, 28, 34)), mat((250, 250, 240))
CAMS = None


# --- puffs: smoke, snow, breath -----------------------------------------------------------------------------------------
def puff_keys(o, p0, pm, p1, s0, s1, a, f0, P, hold=False):
    """A puff from p0 (size s0) through pm to p1 (size s1) over P frames from f0, fading in then out. hold=False: it repeats
    every P frames (Cycles); hold=True: once a loop (invisible the rest of the time)."""
    if hold:
        fr = [F0, f0, f0 + P // 2, f0 + P, F0 + LOOP]
        pos = [p0, p0, pm, p1, p1]
        sz = [s0, s0, (s0 + s1) / 2, s1, s1]
        afr = [F0, f0, f0 + max(2, P // 10), f0 + P * 6 // 10, f0 + P, F0 + LOOP]
        av = [0.0, 0.0, a, a * 0.6, 0.0, 0.0]
    else:
        fr = [f0, f0 + P // 2, f0 + P]
        pos = [p0, pm, p1]
        sz = [s0, (s0 * 0.4 + s1 * 0.6), s1]
        afr = [f0, f0 + max(2, P // 10), f0 + P * 6 // 10, f0 + P]
        av = [0.0, a, a * 0.6, 0.0]
    for i in range(3):
        anim(o, "location", i, fr, [p[i] for p in pos])
        anim(o, "scale", i, fr, sz)
    anim(o, "color", 3, afr, av)


GUSTS = [(1.5, 6.5, 1.0), (11.0, 14.5, 0.6), (19.0, 25.0, 0.9)]  # seconds into the loop, strength


# ===================================================================================================================== A
def piece_A():
    """Snow falling: ten layers of flakes, each a column of identical 60-stud slabs sliding down one slab per period, so
    the fall never pops; each layer sways on its own. (Game: one ParticleEmitter in a box round the camera, phones fewer.)"""
    C = coll("A_Snow")
    m = mat((248, 250, 255), glow=0.45)
    rng = random.Random(3601)
    HS, RAD = 60.0, 300.0
    n = 0
    for k, per in enumerate((360, 240, 180, 360, 240, 360, 240, 180, 360, 240)):
        bm = bmesh.new()
        for slab in range(-1, 3):
            r2 = random.Random(3610 + k)
            for i in range(150):
                rr, a = RAD * math.sqrt(r2.random()), r2.uniform(0, TAU)
                c = Vector((math.cos(a) * rr, math.sin(a) * rr, r2.uniform(0, HS) + slab * HS))
                s = r2.uniform(0.3, 0.52)
                rot = Euler((r2.uniform(0, 3), r2.uniform(0, 3), r2.uniform(0, 3))).to_matrix().to_4x4()
                bmesh.ops.create_cube(bm, size=s, matrix=Matrix.Translation(c) @ rot)
                n += 1
        me = bpy.data.meshes.new(f"Life_SnowLayer{k}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = obj(f"Life_SnowLayer{k}", me, C)
        anim(o, "location", 2, [F0, F0 + per], [0.0, -HS])
        fngen(o, "location", 0, rng.uniform(2.0, 4.5), rng.choice((2, 3, 4)), rng.uniform(0, TAU), base=0.0)
        fngen(o, "location", 1, rng.uniform(2.0, 4.5), rng.choice((2, 3, 5)), rng.uniform(0, TAU), base=0.0)
    camera("Look_A_Snow", (0.0, -160.0, 12.0), (0.0, 0.0, 22.0), 24)
    REPORT["A"] = f"{n} flakes in 10 layers (4 slabs each), falling 4-8 studs/s"


# ===================================================================================================================== B
def piece_B():
    """Spindrift: faint streaks of snow skimming the floor in the three gusts, and puffs blowing off the north islands'
    cornices in the gusts. (Game: a low ParticleEmitter over the floor bursting in gusts + a few puffs; phones fewer.)"""
    C = coll("B_Spindrift")
    rng = random.Random(3602)
    m = mat((246, 249, 255), glow=0.3, alpha=True)
    yaw = yaw_to(WIND)
    n = 0
    for i in range(120):
        g0, g1, st = GUSTS[i % 3]
        if rng.random() > st:
            continue
        L, W, H = rng.uniform(3.0, 8.0), rng.uniform(0.5, 1.2), rng.uniform(0.1, 0.24)
        speed = rng.uniform(16.0, 28.0) * (0.7 + 0.3 * st)
        dur = rng.uniform(1.6, 3.2)
        t0 = rng.uniform(g0, max(g0, g1 - dur * 0.6))
        start = Vector((rng.uniform(-170, 170), rng.uniform(-140, 200), rng.uniform(0.15, 1.5)))
        end = start + WIND * speed * dur
        o = obj(f"Life_Streak{i}", CUBE, C, start, m)
        o.scale = (W, L, H)
        o.rotation_euler = (0, 0, yaw)
        f0, f1 = sec(t0), min(sec(t0 + dur), F0 + LOOP - 1)
        for k in range(3):
            anim(o, "location", k, [F0, f0, f1, F0 + LOOP], [start[k], start[k], end[k], end[k]])
        a = rng.uniform(0.18, 0.38) * st
        anim(o, "color", 3, [F0, f0, f0 + 6, f1 - 8, f1, F0 + LOOP], [0, 0, a, a, 0, 0])
        n += 1
    # cornice puffs: the downwind lips of the islands north of the arena, in each gust
    mp = mat((244, 248, 255), glow=0.2, alpha=True)
    np_ = 0
    for name in ("Lighthouse", "Town", "Bay", "Cliff", "Breaker"):
        I = Isle(name)
        lips = [V(p) for p in IS[name]["lip"]]
        down = [p for p in lips if Vector((p.x - I.c.x, p.y - I.c.y, 0)).normalized().dot(WIND) > 0.45]
        for g, (g0, g1, st) in enumerate(GUSTS):
            for k in range(3 if st > 0.7 else 2):
                p = rng.choice(down)
                out = Vector((p.x - I.c.x, p.y - I.c.y, 0)).normalized()
                p0 = p + out * 1.5 + Vector((0, 0, 1.0))
                p1 = p0 + WIND * rng.uniform(12, 20) + Vector((0, 0, -rng.uniform(2, 6)))
                o = obj(f"Life_Cornice_{name}_{g}_{k}", PUFF, C, p0, mp)
                f0 = sec(rng.uniform(g0, g1 - 2.5))
                puff_keys(o, p0, (p0 + p1) / 2 + Vector((0, 0, 1.5)), p1, 1.2, rng.uniform(5.0, 8.0), 0.36 * st, f0, 60, hold=True)
                np_ += 1
    camera("Look_B_Spindrift", (70.0, -150.0, 5.0), (0.0, 30.0, 0.5), 28)
    look_from_arena("Look_B_Cornice", V(IS["Lighthouse"]["lip"][24]), 150, 30, 40)
    REPORT["B"] = f"{n} floor streaks in 3 gusts, {np_} cornice puffs"


# ===================================================================================================================== C
def piece_C():
    """Chimney smoke: every house chimney, the log cabin, the fishing huts' stovepipes, the smokehouse thicker."""
    C = coll("C_Smoke")
    rng = random.Random(3603)
    mh, ms = mat((206, 210, 218), alpha=True), mat((176, 176, 182), alpha=True)
    sh = DATA["smokehouse"]
    srcs = [(V(c["p"]), "house") for c in LA["chimney"]] + [(V(h["pipe"]), "hut") for h in LA["hut"]]
    srcs.append((rbx(sh["x"], sh["z"], sh["y"]), "smoke"))
    spec = {"house": (5, 144, 0.9, 3.8, 17.0, 9.0, 0.5, mh), "hut": (4, 120, 0.5, 2.3, 10.0, 6.0, 0.42, mh), "smoke": (7, 144, 1.6, 6.0, 24.0, 11.0, 0.58, ms)}
    n = 0
    for i, (p, kind) in enumerate(srcs):
        cnt, P, s0, s1, rise, drift, a, m = spec[kind]
        for k in range(cnt):
            f0 = F0 + int(k * P / cnt)
            curl = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 1.5
            p1 = p + WIND * drift + Vector((0, 0, rise)) + curl * 2
            pm = p + WIND * drift * 0.35 + Vector((0, 0, rise * 0.6)) + curl
            o = obj(f"Life_Smoke{i}_{k}", PUFF, C, p, m)
            o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
            puff_keys(o, p, pm, p1, s0, s1 * rng.uniform(0.85, 1.15), a, f0, P)
            n += 1
    town = Isle("Town")
    look_from_arena("Look_C_Smoke", town.c + Vector((0, 0, 110)), 230, 20, 45)
    REPORT["C"] = f"{len(srcs)} sources ({len(LA['chimney'])} chimneys, {len(LA['hut'])} stovepipes, the smokehouse), {n} puffs"


# ===================================================================================================================== D
def beam_at():
    lt, spot = bpy.data.objects["LampTurn"], bpy.data.objects["LH_Spot"]
    rest = lt.matrix_world.to_3x3().inverted() @ (spot.matrix_world.to_3x3() @ Vector((0, 0, -1)))
    fx, fz = _fc(lt, "rotation_euler", 0), _fc(lt, "rotation_euler", 2)
    ry, mode = lt.rotation_euler[1], lt.rotation_mode
    lamp = lt.matrix_world.translation.copy()

    def at(frame):
        e = Euler((fx.evaluate(frame), ry, fz.evaluate(frame)), mode)
        d = (e.to_matrix() @ rest).normalized()
        return lamp, d, lamp + d * (-lamp.z / d.z)
    return at, spot


def piece_D():
    """The lantern glows brighter as the beam turns toward the arena camera (the fighters), and the ice glints where the
    beam's patch crosses it (only on the ice cells of the floor's own picture)."""
    C = coll("D_LanternGlint")
    at, spot = beam_at()
    cam = bpy.data.objects["Fighter"].matrix_world.translation.copy()
    lamp = at(F0)[0]
    to_cam = (cam - lamp).normalized()
    fr = frames_every(3)
    g = np.array([at(f)[1].dot(to_cam) for f in fr])
    gn = ((g - g.min()) / max(1e-6, g.max() - g.min())) ** 3
    halo = obj("Life_LanternHalo", BALL, C, lamp, halo_mat((255, 226, 160), 6.0))
    halo.scale = (13.0, 13.0, 13.0)
    anim(halo, "color", 3, fr, list(0.12 + 0.75 * gn))
    for i in range(3):
        anim(halo, "scale", i, fr, list(12.0 + 4.0 * gn))
    # the glints: the floor picture's ice cells, under the patch
    # the floor's painted picture (node "Paint", linear): object coords x, y -> u = x / 360 + 0.5, v = y / 360 + 0.5
    af = bpy.data.objects["Arena_Floor"]
    nt = af.data.materials[0].node_tree
    img = nt.nodes["Paint"].image
    mp = nt.nodes["Mapping"]
    sx, lx = mp.inputs["Scale"].default_value[0], mp.inputs["Location"].default_value[0]
    W_, H_ = img.size
    px = np.empty(W_ * H_ * 4, np.float32)
    img.pixels.foreach_get(px)
    px = np.clip(px.reshape(H_, W_, 4)[..., :3], 0, 1) ** (1 / 2.2) * 255.0
    ice = (px[..., 2] - px[..., 0]) > 38.0  # the stream and the plate patches; the worn grey-blue snow stays under it
    afi = af.matrix_world.inverted()

    def is_ice(x, y):
        q = afi @ Vector((x, y, 0.0))
        u, v = q.x * sx + lx, q.y * sx + lx
        i, j = int(v * H_), int(u * W_)
        return 0 <= i < H_ and 0 <= j < W_ and bool(ice[i, j])
    r_patch = 0.6 * (lamp.z / math.cos(0.0)) * math.tan(spot.data.spot_size / 2)
    rng = random.Random(3604)
    m = mat((236, 248, 255), glow=6.0)
    made = 0
    slots = sorted(rng.uniform(0.3, 29.4) for _ in range(260))
    stars = [obj(f"Life_Glint{k}", STAR, C, (0, 0, -50), m) for k in range(40)]
    per_star = {k: [] for k in range(40)}
    for t in slots:
        f = sec(t)
        _, d, hit = at(f)
        rr = min(r_patch, 22.0)
        for _ in range(25):
            a, q = rng.uniform(0, TAU), rr * math.sqrt(rng.random())
            x, y = hit.x + math.cos(a) * q, hit.y + math.sin(a) * q
            if math.hypot(x, y) < 176 and is_ice(x, y):
                k = min(per_star, key=lambda s: (per_star[s][-1][0] if per_star[s] else -99))
                if per_star[k] and f - per_star[k][-1][0] < 20:
                    break
                per_star[k].append((f, Vector((x, y, 0.25))))
                made += 1
                break
    for k, ev in per_star.items():
        o = stars[k]
        fr, loc, sc_ = [F0], [Vector((0, 0, -50))], [0.0]
        for f, p in ev:
            fr += [f - 1, f, f + 5, f + 11]
            loc += [Vector((0, 0, -50)), p, p, p]
            sc_ += [0.0, 0.0, rng.uniform(1.0, 1.6), 0.0]
        fr.append(F0 + LOOP)
        loc.append(Vector((0, 0, -50)))
        sc_.append(0.0)
        order = sorted(range(len(fr)), key=lambda i: fr[i])
        fr = [fr[i] for i in order]
        loc = [loc[i] for i in order]
        sc_ = [sc_[i] for i in order]
        for i in range(3):
            anim(o, "location", i, fr, [p[i] for p in loc], interp="CONSTANT")
            anim(o, "scale", i, fr, sc_)
        fngen(o, "rotation_euler", 2, 0.6, 30, rng.uniform(0, TAU), base=0.0)
    camera("Look_D_Lantern", (0.0, -170.0, 10.0), (0.0, 640.0, 410.0), 70)
    camera("Look_D_Glint", (0.0, -175.0, 70.0), (0.0, 20.0, 0.0), 30)
    REPORT["D"] = f"halo alpha 0.12-0.87 with the beam's facing; {made} glints on ice cells ({ice.mean() * 100:.0f}% of the floor picture reads as ice), patch radius used {min(r_patch, 22):.0f}"


# ===================================================================================================================== E
def bird(name, col, body, wing, head, beak, s, tip=None):
    b = Blocks()
    b.box(body, (0, 0, 0), (0.9 * s, 2.4 * s, 0.8 * s), taper=0.8).box(head, (0, 1.4 * s, 0.25 * s), (0.75 * s, 0.8 * s, 0.7 * s))
    b.box(beak, (0, 1.95 * s, 0.2 * s), (0.25 * s, 0.5 * s, 0.2 * s)).box(body, (0, -1.6 * s, 0.05 * s), (0.9 * s, 1.0 * s, 0.14 * s))
    b.box(INK, (0.36 * s, 1.55 * s, 0.38 * s), (0.08 * s, 0.16 * s, 0.12 * s)).box(INK, (-0.36 * s, 1.55 * s, 0.38 * s), (0.08 * s, 0.16 * s, 0.12 * s))
    o = b.make(name, col)
    ws = []
    for sd in (-1, 1):
        wb = Blocks()
        wb.box(wing, (sd * 1.25 * s, 0.1 * s, 0), (2.5 * s, 1.2 * s, 0.14 * s)).box(tip or INK, (sd * 2.3 * s, 0.0, 0), (0.6 * s, 1.0 * s, 0.15 * s))
        ws.append(wb.make(f"{name}_Wing{'LR'[sd > 0]}", col, loc=(sd * 0.4 * s, 0, 0.15 * s), parent=o))
    return o, ws


def fold(ws):
    for i, w in enumerate(ws):
        w.rotation_euler = (0, 0, (1 if i else -1) * 1.35)
        w.scale = (0.55, 1.0, 1.0)


def circling(o, ws, centre, r, h, turns, dirn, ph, flap_share, rng, bank=0.35, wob=6.0):
    def fn(t):
        a = dirn * t * turns * TAU + ph
        p = centre + Vector((math.cos(a) * r, math.sin(a) * r * 0.85, h + wob * math.sin(a * 2)))
        return p, (0, -dirn * bank, a + (0.0 if dirn > 0 else math.pi))
    bake(o, fn, step=4)
    for i, w in enumerate(ws):
        fr = frames_every(2)
        vals = []
        for f in fr:
            q = (f - F0) / LOOP
            on = (q * 3 + ph) % 1.0 < flap_share
            vals.append((1 if i else -1) * (0.7 * math.sin(q * 60 * TAU) if on else 0.1))
        anim(w, "rotation_euler", 1, fr, vals)


def piece_E():
    """Gulls: wheeling round the lighthouse and over the frozen bay, mostly gliding; some perched on masts, a hoist beam and
    a rack, bobbing."""
    C = coll("E_Gulls")
    rng = random.Random(3605)
    body, wing, beak = mat((240, 242, 246)), mat((172, 180, 194)), mat((240, 196, 70))
    lamp = rbx(DATA["lamp"]["x"], DATA["lamp"]["z"], 0.0)
    n = 0
    for k in range(7):
        o, ws = bird(f"Life_Gull_L{k}", C, body, wing, body, beak, 1.5)
        circling(o, ws, lamp, rng.uniform(55, 110), rng.uniform(250, 380), rng.choice((1, 2)), rng.choice((-1, 1)), k / 7 * TAU, 0.22, rng)
        n += 1
    bay = Isle("Bay")
    for k in range(5):
        o, ws = bird(f"Life_Gull_B{k}", C, body, wing, body, beak, 1.5)
        circling(o, ws, bay.c, rng.uniform(40, 85), bay.top + rng.uniform(35, 80), rng.choice((1, 2)), rng.choice((-1, 1)), k / 5 * TAU, 0.3, rng)
        n += 1
    perches = [V(b["mast"]) + Vector((0, 0, 0.9)) for b in LA["boat"][:3]]
    hq = [h for h in LA["hoist"] if not h.get("crane")]
    if hq:
        perches.append(V(hq[0]["top"]) + Vector((0, 0, 1.4)))
    rk = LA["rack"][0]
    perches.append(Matrix(rk["m"]) @ Vector((rk["length"] * 0.2, 0.0, rk["hb"] + 1.2)))
    for k, p in enumerate(perches):
        o, ws = bird(f"Life_Gull_P{k}", C, body, wing, body, beak, 1.5)
        o.location = p + Vector((0, 0, 0.4))
        o.rotation_euler = (0, 0, rng.uniform(0, TAU))
        fold(ws)
        fngen(o, "rotation_euler", 0, 0.12, rng.choice((8, 10, 12)), rng.uniform(0, TAU), base=0.0)
        fr = [F0, sec(rng.uniform(3, 9)), sec(rng.uniform(10, 18)), sec(rng.uniform(19, 27)), F0 + LOOP]
        base = o.rotation_euler[2]
        anim(o, "rotation_euler", 2, fr, [base, base + 0.6, base - 0.5, base + 0.2, base], interp="BEZIER")
        n += 1
    look_from_arena("Look_E_GullsLighthouse", lamp + Vector((0, 0, 320)), 260, -40, 35)
    look_from_arena("Look_E_GullsBay", bay.c + Vector((0, 0, bay.top + 40)), 220, 30, 35)
    REPORT["E"] = f"{n} gulls (7 round the lighthouse, 5 over the bay, {len(perches)} perched)"


# ===================================================================================================================== F
def seal(name, col, rng):
    grey = mat(rng.choice(((126, 130, 140), (112, 116, 128), (140, 136, 132))))
    dark = mat((84, 88, 100))
    b = Blocks()
    b.box(grey, (0, 0.2, 0.75), (2.3, 3.2, 1.5), taper=0.82).box(grey, (0, -2.3, 0.55), (1.7, 2.0, 1.1), taper=0.8)
    b.box(grey, (0, -3.6, 0.32), (1.0, 1.2, 0.64))
    for k in range(3):
        b.box(dark, (rng.uniform(-0.5, 0.5), rng.uniform(-2.4, 1.2), 1.45 - abs(k - 1) * 0.15), (0.45, 0.6, 0.12))
    for sd in (-1, 1):
        b.box(grey, (sd * 1.3, 1.0, 0.18), (0.6, 1.1, 0.25), rot=(0, 0, sd * 0.4))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(grey, (0, 0.6, 0.0), (1.5, 1.4, 1.3), taper=0.9).box(grey, (0, 1.45, -0.15), (0.9, 0.6, 0.75))
    hb.box(INK, (0, 1.78, -0.05), (0.32, 0.12, 0.22)).box(INK, (0.42, 1.2, 0.3), (0.14, 0.2, 0.18)).box(INK, (-0.42, 1.2, 0.3), (0.14, 0.2, 0.18))
    head = hb.make(f"{name}_Head", col, loc=(0, 1.6, 1.0), parent=o)
    tb = Blocks()
    tb.box(grey, (0.45, -0.5, 0), (0.6, 1.0, 0.2), rot=(0, 0, 0.5)).box(grey, (-0.45, -0.5, 0), (0.6, 1.0, 0.2), rot=(0, 0, -0.5))
    tail = tb.make(f"{name}_Tail", col, loc=(0, -4.1, 0.32), parent=o)
    return o, head, tail


def piece_F():
    """Seals on the floes: lying on the ice, lifting their heads to look round now and then, tail flippers waving, one
    rolling onto its side and back."""
    C = coll("F_Seals")
    rng = random.Random(3606)
    n = 0
    plan = (("FloeNW", 2), ("FloeNE", 1), ("FloeSW", 1), ("FloeSE", 1))
    roller = 0
    for name, cnt in plan:
        I = Isle(name)
        used = []
        for k in range(cnt):
            for _ in range(40):
                a, r = rng.uniform(0, TAU), rng.uniform(12.0, 22.0)
                u, v = math.cos(a) * r, math.sin(a) * r
                if all(math.hypot(u - pu, v - pv) > 9 for pu, pv in used):
                    break
            used.append((u, v))
            o, head, tail = seal(f"Life_Seal_{name}{k}", C, rng)
            o.location = I.ground(u, v)
            o.rotation_euler = (0, 0, rng.uniform(0, TAU))
            t1 = rng.uniform(2, 12)
            t2 = rng.uniform(16, 25)
            hz = rng.choice((-1, 1)) * rng.uniform(0.3, 0.6)
            fr = [F0, sec(t1), sec(t1 + 0.6), sec(t1 + 1.8), sec(t1 + 2.6), sec(t1 + 3.4), sec(t2), sec(t2 + 0.6), sec(t2 + 2.4), sec(t2 + 3.0), F0 + LOOP]
            anim(head, "rotation_euler", 0, fr, [-0.2, -0.2, 0.55, 0.55, 0.5, -0.2, -0.2, 0.45, 0.45, -0.2, -0.2], interp="BEZIER")
            anim(head, "rotation_euler", 2, fr, [0, 0, 0, hz, -hz * 0.6, 0, 0, 0, -hz, 0, 0], interp="BEZIER")
            fngen(tail, "rotation_euler", 0, 0.22, rng.choice((6, 8, 10)), rng.uniform(0, TAU), base=0.0)
            fngen(o, "scale", 2, 0.025, 15, rng.uniform(0, TAU), base=1.0)
            if roller == 0:
                tr = rng.uniform(8, 20)
                anim(o, "rotation_euler", 1, [F0, sec(tr), sec(tr + 1.0), sec(tr + 4.0), sec(tr + 5.0), F0 + LOOP], [0, 0, 1.25, 1.25, 0, 0], interp="BEZIER")
                anim(o, "location", 2, [F0, sec(tr), sec(tr + 1.0), sec(tr + 4.0), sec(tr + 5.0), F0 + LOOP], [o.location.z] * 2 + [o.location.z + 0.6] * 2 + [o.location.z] * 2, interp="BEZIER")
                roller = 1
            n += 1
        look_from_arena(f"Look_F_Seals_{name}", I.ground(0, 0), 55, 14, 45)
    REPORT["F"] = f"{n} seals on four floes (one rolls over)"


# ===================================================================================================================== G, V: people
def person(name, col, coat, trousers, hat, skin=(236, 196, 160), s=1.0, seated=False, sled=False):
    """A block person (a 5-stud fighter's build at s=1) in winter clothes: a coat, a knit hat with a bobble, a scarf.
    Returns the root (feet at its origin; seated: hips at 2s) and its parts (arms and legs pivot at shoulder and hip)."""
    mc, mt, mh, ms = mat(coat), mat(trousers), mat(hat), mat(skin)
    b = Blocks()
    b.box(mc, (0, 0, 3.0 * s), (2.0 * s, 1.05 * s, 2.0 * s)).box(mh, (0, 0, 4.05 * s), (1.5 * s, 1.15 * s, 0.35 * s))
    b.box(ms, (0, 0, 4.65 * s), (1.2 * s, 1.2 * s, 1.2 * s)).box(mh, (0, 0, 5.35 * s), (1.3 * s, 1.3 * s, 0.55 * s), taper=0.8)
    b.box(mat((248, 248, 248)), (0, 0, 5.8 * s), (0.45 * s, 0.45 * s, 0.4 * s)).box(INK, (0.28 * s, 0.61 * s, 4.75 * s), (0.14 * s, 0.05 * s, 0.18 * s))
    b.box(INK, (-0.28 * s, 0.61 * s, 4.75 * s), (0.14 * s, 0.05 * s, 0.18 * s))
    root = b.make(name, col)
    parts = {}
    for sd in (-1, 1):
        ab = Blocks()
        ab.box(mc, (0, 0, -0.85 * s), (0.9 * s, 0.9 * s, 1.7 * s)).box(ms, (0, 0, -1.85 * s), (0.8 * s, 0.8 * s, 0.35 * s))
        parts["arm" + "LR"[sd > 0]] = ab.make(f"{name}_Arm{'LR'[sd > 0]}", col, loc=(sd * 1.48 * s, 0, 3.95 * s), parent=root)
        lb = Blocks()
        lb.box(mt, (0, 0, -0.8 * s), (0.92 * s, 0.92 * s, 1.6 * s)).box(INK, (0, 0.08 * s, -1.8 * s), (0.95 * s, 1.1 * s, 0.4 * s))
        parts["leg" + "LR"[sd > 0]] = lb.make(f"{name}_Leg{'LR'[sd > 0]}", col, loc=(sd * 0.5 * s, 0, 2.0 * s), parent=root)
    if seated:
        for k in ("legL", "legR"):
            parts[k].rotation_euler = (math.pi / 2, 0, 0)
    return root, parts


def walk_limbs(parts, cycles, amp=0.55, phase=0.0):
    for k, sgn in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
        fngen(parts[k], "rotation_euler", 0, amp * sgn * (0.8 if k.startswith("arm") else 1.0), cycles, phase, base=0.0)


def piece_G():
    """Ice fishers at the camp's huts, sitting on their stools jigging their rods; one pulls up a fish now and then; two
    tip-up flags spring up and are reset."""
    C = coll("G_Fishers")
    rng = random.Random(3607)
    coats = ((176, 52, 44), (52, 70, 110), (214, 166, 60), (52, 128, 132), (150, 96, 60), (70, 90, 70), (196, 120, 50), (110, 60, 90))
    huts = LA["hut"]
    catcher = min(range(len(huts)), key=lambda i: V(huts[i]["hole"]).length)
    n = 0
    for i, h in enumerate(huts):
        stool, hole = V(h["stool"]), V(h["hole"])
        d = Vector((hole.x - stool.x, hole.y - stool.y, 0)).normalized()
        root, parts = person(f"Life_Fisher{i}", C, coats[i % len(coats)], (60, 60, 70), coats[(i + 3) % len(coats)], s=0.8, seated=True)
        root.location = stool - Vector((0, 0, 2.0 * 0.8)) - d * 0.3
        root.rotation_euler = (0, 0, yaw_to(d))
        for k in ("armL", "armR"):
            parts[k].rotation_euler = (1.05, 0, 0)
            fngen(parts[k], "rotation_euler", 0, 0.13, 36, rng.uniform(0, TAU) if k == "armL" else 0.0, base=1.05)
        fngen(root, "rotation_euler", 1, 0.04, 6, rng.uniform(0, TAU), base=0.0)
        n += 1
        if i == catcher:
            fb = Blocks()
            fm = mat((176, 182, 190))
            fb.box(fm, (0, 0, 0), (0.5, 0.35, 1.8), taper=0.6).box(fm, (0, 0, -1.1), (0.6, 0.2, 0.5))
            fish = fb.make("Life_FisherCatch", C, loc=hole)
            ts = 17.0
            anim(fish, "location", 2, [F0, sec(ts), sec(ts + 1.0), sec(ts + 2.2), F0 + LOOP], [hole.z - 1.5, hole.z - 1.5, hole.z + 3.4, hole.z + 3.6, hole.z - 1.5], interp="BEZIER")
            fngen(fish, "rotation_euler", 1, 0.5, 120, 0.0, base=0.0)
            visible(fish, [(ts, ts + 2.4)])
            anim(parts["armR"], "rotation_euler", 1, [F0, sec(ts - 0.2), sec(ts + 0.8), sec(ts + 2.4), F0 + LOOP], [0, 0, -0.6, 0, 0], interp="BEZIER")
            look_from_arena("Look_G_Fishers", hole, 40, 10, 40)
    # two tip-ups that spring: the nearest two to the arena, cut out of the bake (stick + flag) and pivoted at the ice
    tips = sorted(LA["tipup"], key=lambda t: V(t["stick"]).length)[:2]
    pens = [p for p in LA["pennant"] if p["reg"] == "Camp"]
    for k, t in enumerate(tips):
        st = V(t["stick"])
        pen = min(pens, key=lambda p: (Matrix(p["m"]).translation - st).length)
        pm = Matrix(pen["m"])
        piv = empty(f"Life_TipupPivot{k}", C)
        piv.matrix_world = pm
        sk = split_out(f"Map_Harbour_Life_TipupStick{k}", ["Map_Harbour_Town_Bark_Camp"], lambda c, st=st: math.hypot(c.x - st.x, c.y - st.y) < 0.35 and st.z - 0.2 < c.z < st.z + 4.6, pm)
        fl = split_out(f"Map_Harbour_Life_TipupFlag{k}", [f"Map_Harbour_Town_{KEYNAME[pen['key']]}_Camp"], pennant_pred(pen), pm)
        for o in (sk, fl):
            if o:
                attach(o, piv)
        ts = 5.0 + k * 11.0
        tr = ts + 12.0
        fr = [F0, sec(ts), sec(ts) + 3, sec(ts) + 7, sec(ts) + 11, sec(ts) + 15, sec(tr), sec(tr + 1.0), F0 + LOOP]
        anim(piv, "rotation_euler", 0, fr, [1.45, 1.45, -0.3, 0.14, -0.06, 0.0, 0.0, 1.45, 1.45], interp="BEZIER")
    REPORT["G"] = f"{n} fishers jigging, a catch at 17 s, {len(tips)} tip-ups springing (5 s and 16 s)"


# ===================================================================================================================== splits
KEYNAME = {"paint_red": "Red", "paint_mustard": "Mustard", "paint_navy": "Navy", "paint_white": "White", "paint_teal": "Teal"}


def pennant_pred(pen):
    mi = Matrix(pen["m"]).inverted()
    h, k = pen["h"], pen["k"]

    def pred(c):
        q = mi @ c
        return -0.1 < q.x < 2.6 * k + 0.1 and abs(q.y) < 0.2 and h - 1.6 * k - 0.1 < q.z < h + 0.1
    return pred


def split_out(name, sources, pred, pivot):
    """Move the faces of the merged bake meshes `sources` whose centres pass `pred` into their own object (painted, its
    mesh in `pivot`'s frame), kept in the painted collection; reused if it already exists (a re-run never cuts twice)."""
    old = bpy.data.objects.get(name)
    if old:
        return old
    bms, parts = [], []
    mats = []
    out = bmesh.new()
    uv_out = out.loops.layers.uv.new("UVMap")
    piv_i = pivot.inverted()
    for sname in sources:
        src = bpy.data.objects.get(sname)
        if src is None:
            continue
        me = src.data
        bm = bmesh.new()
        bm.from_mesh(me)
        uv = bm.loops.layers.uv.active
        mw = src.matrix_world
        sel = [f for f in bm.faces if pred(mw @ f.calc_center_median())]
        if not sel:
            bm.free()
            continue
        for m in me.materials:
            if m not in mats:
                mats.append(m)
        vmap = {}
        for f in sel:
            vs = []
            for v in f.verts:
                if v not in vmap:
                    vmap[v] = out.verts.new(piv_i @ (mw @ v.co))
                vs.append(vmap[v])
            try:
                nf = out.faces.new(vs)
            except ValueError:
                continue
            nf.material_index = mats.index(me.materials[f.material_index])
            if uv:
                for lo, ln in zip(f.loops, nf.loops):
                    ln[uv_out].uv = lo[uv].uv
        bmesh.ops.delete(bm, geom=sel, context="FACES")
        bm.to_mesh(me)
        me.update()
        bm.free()
        parts.append((sname, len(sel)))
    if not parts:
        out.free()
        return None
    me2 = bpy.data.meshes.new(name)
    out.to_mesh(me2)
    out.free()
    for m in mats:
        me2.materials.append(m)
    o = bpy.data.objects.new(name, me2)
    PAINTED.objects.link(o)
    o.matrix_world = pivot
    o["cut_from"] = json.dumps(parts)
    return o


def attach(o, piv):
    o.parent = piv
    o.matrix_parent_inverse = Matrix()
    o.matrix_basis = Matrix()


def piece_I():
    """Hoisted crates swinging on their ropes (the warehouses' hoists and the jib crane), cod swaying on the rack nearest
    the arena, the flags fluttering (the lighthouse's flagpole, the floe's fishing flag, the camp's tip-ups)."""
    C = coll("I_Swing")
    rng = random.Random(3609)
    nh = 0
    for k, h in enumerate(LA["hoist"]):
        top = V(h["top"])
        cw, cd, ch = h["crate"]
        r = math.hypot(cw, cd) / 2 + 0.4
        lo = top.z - h["drop"] - ch - 0.6
        reg = h["reg"]
        srcs = [f"Map_Harbour_Town_{k_}_{reg}" for k_ in ("Bark", "Plank", "Top")]
        piv = empty(f"Life_HoistPivot{k}", C)
        piv.matrix_world = Matrix.Translation(top) @ Matrix.Rotation(h["yaw"], 4, "Z")
        o = split_out(f"Map_Harbour_Life_Hoist{k}", srcs, lambda c, top=top, r=r, lo=lo: math.hypot(c.x - top.x, c.y - top.y) < r and lo < c.z < top.z + 0.05, piv.matrix_world.copy())
        if o:
            attach(o, piv)
            nh += 1
        per = rng.choice((72, 90, 120))
        fngen(piv, "rotation_euler", 0, rng.uniform(0.06, 0.1), LOOP // per, rng.uniform(0, TAU), base=0.0)
        fngen(piv, "rotation_euler", 1, rng.uniform(0.03, 0.05), LOOP // per * 2 // 3 or 1, rng.uniform(0, TAU), base=0.0)
    # cod: up to 16 on the rack nearest the arena, at least 3 studs apart, each pair cut out with its own pivot on the bar
    rack = min(LA["rack"], key=lambda r_: Matrix(r_["m"]).translation.length)
    rm = Matrix(rack["m"])
    rmi = rm.inverted()
    near = [c for c in LA["cod"] if abs((rmi @ V(c["p"])).x) < rack["length"] / 2 + 1 and abs((rmi @ V(c["p"])).y) < 3]
    near.sort(key=lambda c: V(c["p"]).length)
    chosen = []
    for c in near:
        p = V(c["p"])
        if all((p - V(q["p"])).length > 3.0 for q in chosen):
            chosen.append(c)
        if len(chosen) >= 16:
            break
    nc = 0
    rot = rm.to_3x3().normalized().to_4x4()
    for k, c in enumerate(chosen):
        p = V(c["p"])
        fl = c["fl"]
        piv = empty(f"Life_CodPivot{k}", C)
        piv.matrix_world = Matrix.Translation(p) @ rot
        o = split_out(f"Map_Harbour_Life_Cod{k}", ["Map_Harbour_Town_Fish_Racks"], lambda q, p=p, fl=fl: math.hypot(q.x - p.x, q.y - p.y) < 1.3 and p.z - fl - 0.3 < q.z < p.z + 0.25, piv.matrix_world.copy())
        if o:
            attach(o, piv)
            nc += 1
        ph = rng.uniform(0, TAU)
        fngen(piv, "rotation_euler", 0, rng.uniform(0.1, 0.18), rng.choice((8, 10, 12)), ph, base=0.0)
        fngen(piv, "rotation_euler", 1, 0.06, 3, ph * 0.7, base=0.0)
    # flags
    nf = 0
    springing = set()
    for t in sorted(LA["tipup"], key=lambda t: V(t["stick"]).length)[:2]:
        springing.add(tuple(round(c, 1) for c in t["stick"]))
    for k, pen in enumerate(LA["pennant"]):
        pm = Matrix(pen["m"])
        if pen["reg"] == "Camp" and any((pm.translation - Vector(s)).length < 0.3 for s in springing):
            continue
        piv = empty(f"Life_FlagPivot{k}", C)
        piv.matrix_world = pm @ Matrix.Translation((0, 0, pen["h"] - 0.8 * pen["k"]))
        o = split_out(f"Map_Harbour_Life_Flag{k}", [f"Map_Harbour_Town_{KEYNAME[pen['key']]}_{pen['reg']}"], pennant_pred(pen), piv.matrix_world.copy())
        if o:
            attach(o, piv)
            nf += 1
        fngen(piv, "rotation_euler", 2, 0.32 if pen["h"] > 10 else 0.22, rng.choice((48, 60, 72)), rng.uniform(0, TAU), base=0.0)
        fngen(piv, "rotation_euler", 2, 0.12, rng.choice((7, 9)), rng.uniform(0, TAU))
    crane = next((h for h in LA["hoist"] if h.get("crane")), LA["hoist"][0])
    look_from_arena("Look_I_Hoists", V(crane["top"]) - Vector((0, 0, 10)), 70, 6, 40, side=25)
    look_from_arena("Look_I_Cod", rm.translation + Vector((0, 0, 12)), 45, 4, 40)
    REPORT["I"] = f"{nh} hoisted crates, {nc} cod pairs, {nf} flags cut out of the bake and moving"


# ===================================================================================================================== H
def piece_H():
    """A few windows going dark and lighting again; the street lamps flickering a little."""
    C = coll("H_Windows")
    rng = random.Random(3608)
    off = mat((50, 56, 74), rough=0.35)
    cand = []
    for w in LA["window"]:
        if w["reg"] not in ("Town", "Quay", "Bay"):
            continue
        p, nrm = V(w["p"]), V(w["n"])
        s = nrm.dot(Vector((-p.x, -p.y, 0)).normalized())
        if s > 0.65:
            cand.append((s, w))
    rng.shuffle(cand)
    picks = {"Town": 7, "Quay": 3, "Bay": 2}
    chosen = []
    for s, w in cand:
        if picks.get(w["reg"], 0) > 0:
            picks[w["reg"]] -= 1
            chosen.append(w)
    for k, w in enumerate(chosen):
        p, nrm = V(w["p"]), V(w["n"])
        b = Blocks()
        b.box(off, (0, 0, 0), (w["w"] + 0.06, 0.06, w["h"] + 0.06))
        o = b.make(f"Life_WindowOff{k}", C)
        o.matrix_world = Matrix.Translation(p) @ nrm.to_track_quat("-Y", "Z").to_matrix().to_4x4()
        a = rng.uniform(0, 26)
        spans = [(a, a + rng.uniform(4, 11))]
        if rng.random() < 0.4:
            b2 = (spans[0][1] + rng.uniform(3, 6)) % 30
            if b2 + 3 < 29.5:
                spans.append((b2, b2 + rng.uniform(2, 4)))
        spans = [(x, min(y, 29.6)) for x, y in spans]
        visible(o, spans)
    glow = mat((255, 214, 140), glow=3.0, alpha=True)
    for k, l in enumerate(LA["lamp"]):
        o = obj(f"Life_LampFlicker{k}", CUBE, C, V(l["p"]), glow)
        o.scale = (2.05, 2.05, 2.5)
        fr = frames_every(3)
        steady = rng.random() < 0.4
        v, vals = 0.3, []
        for f in fr[:-1]:
            v = 0.7 * v + 0.3 * (rng.uniform(0.15, 0.55) if not steady else 0.3)
            vals.append(v)
        vals.append(vals[0])
        anim(o, "color", 3, fr, vals)
    town = Isle("Town")
    look_from_arena("Look_H_Windows", town.c + Vector((0, 0, 100)), 200, 0, 55)
    REPORT["H"] = f"{len(chosen)} windows going dark and back, {len(LA['lamp'])} lamps flickering"


# ===================================================================================================================== J
def piece_J():
    """Now and then a slab of snow slides off a roof facing the arena and drops with a puff."""
    C = coll("J_RoofSnow")
    rng = random.Random(3610)
    snow = mat((242, 246, 252))
    mp = mat((244, 248, 255), alpha=True)
    roofs = []  # slopes not turned away from the arena (the town's gables face it, so most slopes are side-on), nearest first
    for r in LA["roof"]:
        if r["reg"] not in ("Town", "Quay", "Bay", "Racks"):
            continue
        m = Matrix(r["m"])
        for side in (-1, 1):
            out = m.to_3x3() @ Vector((side, 0, 0))
            to = Vector((-m.translation.x, -m.translation.y, 0)).normalized()
            s = Vector((out.x, out.y, 0)).normalized().dot(to)
            if s > -0.15:
                roofs.append((m.translation.length - 120.0 * s, r, side))
    roofs.sort(key=lambda x: x[0])
    seen, per_reg, pick = set(), {}, []
    for x in roofs:  # the four best, one slope per roof, at most two roofs per island
        if id(x[1]) in seen or per_reg.get(x[1]["reg"], 0) >= 2:
            continue
        seen.add(id(x[1]))
        per_reg[x[1]["reg"]] = per_reg.get(x[1]["reg"], 0) + 1
        pick.append(x)
        if len(pick) == 4:
            break
    roofs = pick
    for k, (s, r, side) in enumerate(roofs):
        m = Matrix(r["m"])
        w, d, top, rise, ol = r["w"], r["d"], r["top"], r["rise"], r["over_l"]
        pitch = math.atan2(rise, w / 2)
        run = math.hypot(w / 2 + ol, rise + ol * rise / (w / 2))
        y = rng.uniform(-d / 4, d / 4)
        nrm = Vector((side * math.sin(pitch), 0, math.cos(pitch)))

        def roof_pt(q):  # q studs down the slope from the ridge
            return Vector((side * math.cos(pitch) * q, y, top + rise - math.sin(pitch) * q)) + nrm * 2.6
        ground = m.translation.z
        t0 = 3.0 + k * 7.0
        slab = Blocks()
        slab.box(snow, (0, 0, 0), (3.4, 5.0, 0.9), taper=0.9)
        o = slab.make(f"Life_RoofSlab{k}", C)
        q0 = run * 0.35
        slide = 1.1

        def fn(t, m=m, q0=q0, run=run, pitch=pitch, side=side, t0=t0, ground=ground, roof_pt=roof_pt):
            ts = t * 30.0 - t0
            if ts < 0:
                lp, tumble = roof_pt(q0), 0.0
            elif ts < slide:
                q = q0 + (run - q0) * (ts / slide) ** 2
                lp, tumble = roof_pt(q), 0.0
            else:
                tf = ts - slide
                v0 = 2 * (run - q0) / slide
                e = roof_pt(run)
                lp = e + Vector((side * math.cos(pitch) * v0 * tf, 0, -math.sin(pitch) * v0 * tf - 0.5 * 60.0 * tf * tf))
                lp.z = max(lp.z, (m.inverted() @ Vector((0, 0, ground))).z + 0.4)
                tumble = min(1.4, tf * 3.0)
            wp = m @ lp
            e = (m.to_3x3() @ Euler((0, side * (pitch + tumble), 0)).to_matrix()).to_euler()
            return wp, tuple(e)
        bake(o, fn, step=1)
        fall_t = math.sqrt(2 * max(1.0, top + rise) / 60.0)
        visible(o, [(t0 - 0.05, t0 + slide + fall_t + 0.2)])
        land = m @ (roof_pt(run) + Vector((side * math.cos(pitch) * 2 * (run - q0) / slide * fall_t, 0, 0)))
        land.z = ground + 0.6
        for j in range(3):
            p0 = land + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0.5))
            po = obj(f"Life_RoofPuff{k}_{j}", PUFF, C, p0, mp)
            puff_keys(po, p0, p0 + Vector((0, 0, 1.8)), p0 + Vector((rng.uniform(-2, 2), rng.uniform(-2, 2), 2.6)), 0.8, rng.uniform(3.0, 4.2), 0.55,
                      sec(t0 + slide + fall_t), 36, hold=True)
    town = Isle("Town")
    look_from_arena("Look_J_RoofSnow", town.c + Vector((0, 0, 100)), 170, 10, 45)
    REPORT["J"] = f"{len(roofs)} roofs ({', '.join(r[1]['reg'] for r in roofs)}), one slide each per loop (3, 10, 17, 24 s)"


# ===================================================================================================================== K
def piece_K():
    """A slow sparkle running down the frozen waterfall's curtain (rays find its face)."""
    C = coll("K_FallSparkle")
    ff = DATA["frozen_fall"]
    top, pool = rbx(*ff["top"]), rbx(*ff["pool"])
    out = Vector((-top.x, -top.y, 0)).normalized()
    side = Vector((-out.y, out.x, 0))
    dg = bpy.context.evaluated_depsgraph_get()
    m = mat((236, 248, 255), glow=7.0)
    rng = random.Random(3611)
    paths = []
    hit_names = set()

    def ray(o_, d_):
        for _ in range(6):
            hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, d_)
            if not hit:
                return None
            if not ob.name.startswith("Life_"):
                hit_names.add(ob.name)
                return loc
            o_ = loc + d_ * 0.05
        return None
    for lat in (-6.0, -3.0, 0.0, 3.0, 6.0, -1.5, 1.5, 4.5):
        pts = []
        for i in range(24):
            q = top.lerp(pool, i / 23) + side * lat
            loc = ray(q + out * 40.0, -out)
            if loc is not None and (loc - q).length < 40:
                pts.append(loc + out * 0.35)
        if len(pts) >= 8:
            paths.append(pts)
    n = 0
    for k, pts in enumerate(paths):
        o = obj(f"Life_FallSparkle{k}", STAR, C, pts[0], m)
        P = 120
        f0 = F0 + int(k * P / max(1, len(paths)))
        fr = [f0 + round(i / (len(pts) - 1) * 80) for i in range(len(pts))] + [f0 + P]
        locs = pts + [pts[-1]]
        for i in range(3):
            anim(o, "location", i, fr, [p[i] for p in locs])
        s = rng.uniform(0.9, 1.3)
        for i in range(3):
            anim(o, "scale", i, [f0, f0 + 6, f0 + 74, f0 + 80, f0 + P], [0, s, s, 0, 0])
        fngen(o, "rotation_euler", 2, 0.8, 24, rng.uniform(0, TAU), base=0.0)
        n += 1
    look_from_arena("Look_K_FallSparkle", top.lerp(pool, 0.5), 110, 0, 45)
    REPORT["K"] = f"{n} sparkles down the fall's face, every 5 s; rays hit {sorted(hit_names)}"


# ===================================================================================================================== L
def dog(name, col, coat, light, rng):
    b = Blocks()
    b.box(coat, (0, 0, 1.55), (0.9, 2.3, 0.9)).box(light, (0, 0.1, 1.2), (0.8, 1.9, 0.3))
    b.box(coat, (0, 1.4, 2.05), (0.75, 0.8, 0.75)).box(light, (0, 1.95, 1.9), (0.42, 0.55, 0.4)).box(INK, (0, 2.24, 1.98), (0.2, 0.1, 0.16))
    b.box(coat, (0.24, 1.3, 2.55), (0.2, 0.2, 0.42), taper=0.3).box(coat, (-0.24, 1.3, 2.55), (0.2, 0.2, 0.42), taper=0.3)
    b.box(light, (0, -1.3, 2.05), (0.32, 0.6, 0.32), rot=(0.9, 0, 0))
    o = b.make(name, col)
    legs = []
    for x, y in ((0.3, 0.85), (-0.3, 0.85), (0.3, -0.85), (-0.3, -0.85)):
        lb = Blocks()
        lb.box(coat, (0, 0, -0.55), (0.28, 0.28, 1.1))
        legs.append(lb.make(f"{name}_Leg", col, loc=(x, y, 1.15), parent=o))
    return o, legs


def piece_L():
    """A dog sled on the frozen bay: four dogs in pairs, a sled and its driver, round an oval on the ice clear of the
    frozen-in boats, once a loop."""
    C = coll("L_DogSled")
    rng = random.Random(3612)
    bay = Isle("Bay")
    hulls = []  # each boat as a capsule in the bay's frame: its keel line (bow to stern, less the beam) and its half-beam
    for b in LA["boat"]:
        m_ = Matrix(b["m"])
        half_beam = (m_.to_3x3() @ Vector((0, b["B"] / 2, 0))).length
        e = b["L"] / 2 - b["B"] / 2
        hulls.append((bay.local(m_ @ Vector((-e, 0, 0))), bay.local(m_ @ Vector((e, 0, 0))), half_beam))

    def hull_gap(u, v):
        g = 1e9
        for (au, av), (bu, bv), r in hulls:
            du, dv = bu - au, bv - av
            q = max(0.0, min(1.0, ((u - au) * du + (v - av) * dv) / max(1e-9, du * du + dv * dv)))
            g = min(g, math.hypot(u - au - du * q, v - av - dv * q) - r)
        return g
    # the seven boats fill the bay's ice, so no oval clears them: a smooth WINDING loop (a wobbly ring, three waves on
    # its radius, squashed and turned) found by a seeded random search, at least 5 studs off every hull, on the ice
    H = [(np.array(a_), np.array(b_), r_) for a_, b_, r_ in hulls]

    def gaps(P):
        g = np.full(len(P), 1e9)
        for A_, B_, r_ in H:
            d_ = B_ - A_
            q = np.clip(((P - A_) @ d_) / (d_ @ d_), 0, 1)
            g = np.minimum(g, np.linalg.norm(P - A_ - np.outer(q, d_), axis=1) - r_)
        return g

    def f_np(u, v):
        a_ = np.arctan2(v / bay.rz, u / bay.rx)
        s_ = bay.s
        return np.hypot(u / bay.rx, v / bay.rz) / (1 + 0.06 * np.sin(3 * a_ + s_) + 0.035 * np.sin(5 * a_ + s_ * 0.7) + 0.02 * np.sin(9 * a_ + s_ * 1.3))
    nr = np.random.default_rng(5)
    th = np.linspace(0, TAU, 240, endpoint=False)
    best = None
    for _ in range(60000):
        c = nr.uniform([-60, -60], [60, 60])
        r0 = nr.uniform(20, 70)
        amp = nr.normal(0, 1, 3) * nr.uniform(0, 0.35) * r0
        ph = nr.uniform(0, TAU, 3)
        sx, rot = nr.uniform(0.6, 1.4), nr.uniform(0, math.pi)
        r = r0 + sum(amp[k] * np.cos((k + 2) * th + ph[k]) for k in range(3))
        if r.min() < 8:
            continue
        x, y = r * np.cos(th) * sx, r * np.sin(th) / sx
        u, v = c[0] + np.cos(rot) * x - np.sin(rot) * y, c[1] + np.sin(rot) * x + np.cos(rot) * y
        if (f_np(u, v) > bay.hole - 0.05).any():
            continue
        g = gaps(np.c_[u, v]).min()
        if g < 5:
            continue
        L_ = np.sum(np.hypot(np.diff(np.r_[u, u[0]]), np.diff(np.r_[v, v[0]])))
        score = min(g, 10) + L_ * 0.03
        if best is None or score > best[0]:
            best = (score, g, u, v)
    if best is None:
        REPORT["L"] = "no loop on the bay's ice keeps 5 studs off every hull: not built"
        return
    _, gmin, us, vs = best
    us, vs = np.r_[us, us[0]], np.r_[vs, vs[0]]
    cu, cv = float(us.mean()), float(vs.mean())
    a, b_ = float(np.ptp(us)) / 2, float(np.ptp(vs)) / 2
    seg = np.hypot(np.diff(us), np.diff(vs))
    cum = np.r_[0, np.cumsum(seg)]
    total = cum[-1]
    ice = bay.top - 0.9

    def at_s(s):
        s %= total
        i = int(np.searchsorted(cum, s) - 1)
        i = max(0, min(i, len(seg) - 1))
        f = (s - cum[i]) / max(1e-6, seg[i])
        u, v = us[i] + (us[i + 1] - us[i]) * f, vs[i] + (vs[i + 1] - vs[i]) * f
        p = bay.M @ Vector((u, v, ice))
        q = bay.M @ Vector((us[i + 1], vs[i + 1], ice))
        r0 = bay.M @ Vector((us[i], vs[i], ice))
        return p, yaw_to(q - r0)
    coats = ((112, 116, 128), (226, 228, 234), (150, 110, 80), (90, 92, 100))
    team = []
    for k, back in enumerate((0.0, 0.0, 4.6, 4.6)):
        o, legs = dog(f"Life_SledDog{k}", C, mat(coats[k]), mat((236, 236, 238)), rng)
        team.append((o, back, (k % 2 - 0.5) * 1.6, 0.0))
        for j, lg in enumerate(legs):
            fngen(lg, "rotation_euler", 0, 0.6 * (1 if j in (0, 3) else -1), 75, k * 0.4, base=0.0)
        fngen(o, "location", 2, 0.12, 150, k * 0.7)
    sb = Blocks()
    wood, red = mat((138, 108, 82)), mat((176, 52, 44))
    for sd in (-1, 1):
        sb.box(wood, (sd * 0.9, 0, 0.15), (0.2, 6.0, 0.25)).box(wood, (sd * 0.9, -2.6, 1.6), (0.18, 0.18, 2.8))
    sb.box(red, (0, 0.6, 0.85), (2.0, 3.6, 0.7)).box(wood, (0, -2.6, 3.0), (2.0, 0.2, 0.2))
    sled = sb.make("Life_Sled", C)
    team.append((sled, 11.0, 0.0, 0.0))
    musher, parts = person("Life_Musher", C, (52, 70, 110), (60, 60, 70), (176, 52, 44), s=0.9)
    team.append((musher, 14.0, 0.0, 0.3))
    for k in ("armL", "armR"):
        parts[k].rotation_euler = (1.2, 0, 0)
    speed = total / 30.0
    for o, back, lat, lift in team:
        def fn(t, back=back, lat=lat, lift=lift):
            p, yw = at_s(t * total - back)
            side = Vector((math.cos(yw), math.sin(yw), 0))
            return p + side * lat + Vector((0, 0, lift)), (0, 0, yw)
        bake(o, fn, step=2)
    line = mat((40, 40, 46))
    for k, (fa, fb_) in enumerate(((0.0, 4.6), (4.6, 11.0))):
        lb = Blocks()
        lb.box(line, (0, 0, 0), (0.12, 1.0, 0.12))
        ln = lb.make(f"Life_Gangline{k}", C)

        def fn(t, fa=fa, fb_=fb_):
            p1, _ = at_s(t * total - fa - 1.2)
            p2, _ = at_s(t * total - fb_ + (3.0 if fb_ > 10 else 1.2))
            mid = (p1 + p2) / 2 + Vector((0, 0, 1.3))
            return mid, (0, 0, yaw_to(p1 - p2))
        bake(ln, fn, step=2)
        anim(ln, "scale", 1, [F0], [max(1.0, (fb_ - fa) - 2.0)], cyc=False)
    camera("Look_L_DogSled", bay.M @ Vector((cu, cv - 150, ice + 110)), bay.M @ Vector((cu, cv, ice)), 30)
    REPORT["L"] = f"a winding loop {total:.0f} studs long ({2 * a:.0f} x {2 * b_:.0f}) on the ice, {gmin:.1f} studs off the nearest hull; {speed:.1f} studs/s"


# ===================================================================================================================== M
def piece_M():
    """Breath in the cold: a small faint puff in front of each fighter's face every 2.5 s."""
    C = coll("M_Breath")
    rng = random.Random(3613)
    m = mat((244, 247, 252), alpha=True)
    heads = [o for o in bpy.data.objects if o.name.startswith("Av_Head") and o.visible_get()]
    n = 0
    for i, h in enumerate(heads):
        p = h.matrix_world.translation
        fwd = h.matrix_world.to_3x3() @ Vector((0, 1, 0))
        fwd = Vector((fwd.x, fwd.y, 0)).normalized()
        ph = rng.randint(0, 59)
        for j in range(2):
            p0 = p + fwd * 0.75 + Vector((0, 0, -0.15))
            p1 = p0 + fwd * 1.8 + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0.7))
            o = obj(f"Life_Breath{i}_{j}", PUFF, C, p0, m)
            puff_keys(o, p0, p0.lerp(p1, 0.5), p1, 0.18, 0.75 + j * 0.15, 0.42, F0 + ph + j * 3, 60)
            n += 1
    h0 = heads[0].matrix_world.translation if heads else Vector((0, -150, 4.6))
    camera("Look_M_Breath", h0 + Vector((9.0, 11.0, 2.0)), h0 + Vector((0, 1.5, -0.5)), 45)
    REPORT["M"] = f"{len(heads)} fighters breathing, {n} puffs"


# ===================================================================================================================== P
def penguin(name, col, s=1.0, chick=False):
    blk, wht, org, yel = mat((34, 36, 46)), mat((240, 240, 236)), mat((240, 150, 60)), mat((250, 196, 80))
    if chick:
        blk = wht = mat((150, 152, 160))
    b = Blocks()
    b.box(blk, (0, 0, 1.25 * s), (1.5 * s, 1.3 * s, 2.5 * s), taper=0.78).box(wht, (0, 0.58 * s, 1.15 * s), (1.12 * s, 0.25 * s, 2.0 * s), taper=0.8)
    b.box(org, (0.35 * s, 0.25 * s, 0.08 * s), (0.45 * s, 0.7 * s, 0.16 * s)).box(org, (-0.35 * s, 0.25 * s, 0.08 * s), (0.45 * s, 0.7 * s, 0.16 * s))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(blk, (0, 0, 0.4 * s), (1.05 * s, 1.0 * s, 0.85 * s)).box(org if not chick else blk, (0, 0.7 * s, 0.35 * s), (0.22 * s, 0.6 * s, 0.2 * s), taper=0.6)
    if not chick:
        hb.box(yel, (0.5 * s, 0.1 * s, 0.25 * s), (0.1 * s, 0.4 * s, 0.32 * s)).box(yel, (-0.5 * s, 0.1 * s, 0.25 * s), (0.1 * s, 0.4 * s, 0.32 * s))
    else:
        hb.box(mat((240, 240, 236)), (0, 0.45 * s, 0.35 * s), (0.7 * s, 0.15 * s, 0.4 * s))
    hb.box(EYE, (0.32 * s, 0.48 * s, 0.55 * s), (0.12 * s, 0.06 * s, 0.12 * s)).box(EYE, (-0.32 * s, 0.48 * s, 0.55 * s), (0.12 * s, 0.06 * s, 0.12 * s))
    head = hb.make(f"{name}_Head", col, loc=(0, 0, 2.45 * s), parent=o)
    fl = []
    for sd in (-1, 1):
        fb = Blocks()
        fb.box(blk, (sd * 0.1 * s, 0, -0.7 * s), (0.18 * s, 0.55 * s, 1.4 * s), taper=0.7)
        fl.append(fb.make(f"{name}_Flipper{'LR'[sd > 0]}", col, loc=(sd * 0.78 * s, 0, 1.9 * s), parent=o))
    return o, head, fl


def piece_P():
    """Penguins on their rookery: a group standing on the shore (heads turning, flippers flapping, a pair bowing, two grey
    chicks), and four that waddle up the drift mound, belly-slide down across the ice into the open water, and pop back
    out to waddle round again."""
    C = coll("P_Penguins")
    rng = random.Random(3616)
    I = Isle("Rookery")
    rk = LA["rookery"][0]
    hole, mound = V(rk["hole"]), V(rk["mound"])
    hu, hv = I.local(hole)
    mu, mv = I.local(mound)
    S = 1.25
    n = 0
    # the group: on the shore on the arena side
    spots = []
    for _ in range(400):
        a = rng.uniform(math.pi * 1.15, math.pi * 1.85)
        u, v = I.rx * 0.74 * math.cos(a) + rng.uniform(-4, 4), I.rz * 0.74 * math.sin(a) + rng.uniform(-4, 4)
        if not (0.58 < I.f(u, v) < 0.9):
            continue
        if all(math.hypot(u - a_, v - b_) > 3.4 for a_, b_ in spots):
            spots.append((u, v))
        if len(spots) >= 9:
            break
    for k, (u, v) in enumerate(spots):
        chick = k >= 7
        o, head, fl = penguin(f"Life_Penguin_G{k}", C, S * (0.6 if chick else 1.0), chick)
        o.location = I.ground(u, v)
        face = (hole - o.location)
        o.rotation_euler = (0, 0, yaw_to(Vector((face.x, face.y, 0))) + rng.uniform(-1.2, 1.2))
        fr = [F0]
        vals = [0.0]
        t = rng.uniform(0.5, 3)
        while t < 28:
            fr += [sec(t), sec(t + 0.3)]
            vals += [vals[-1], rng.uniform(-1.0, 1.0)]
            t += rng.uniform(1.8, 4.5)
        fr.append(F0 + LOOP)
        vals.append(0.0)
        anim(head, "rotation_euler", 2, fr, vals, interp="BEZIER")
        tf = rng.uniform(2, 26)
        for i, f_ in enumerate(fl):
            sgn = 1 if i else -1
            anim(f_, "rotation_euler", 1, [F0, sec(tf), sec(tf) + 3, sec(tf) + 6, sec(tf) + 9, sec(tf) + 12, F0 + LOOP], [0, 0, sgn * 0.9, sgn * 0.2, sgn * 0.9, 0, 0])
        fngen(o, "rotation_euler", 1, 0.03, rng.choice((4, 5, 6)), rng.uniform(0, TAU), base=0.0)
        if k in (2, 3):
            tb = 9.0 + (k - 2) * 0.4
            anim(o, "rotation_euler", 0, [F0, sec(tb), sec(tb + 0.6), sec(tb + 1.4), sec(tb + 2.0), sec(tb + 11), sec(tb + 11.6), sec(tb + 12.4), sec(tb + 13), F0 + LOOP],
                 [0, 0, 0.5, 0.5, 0, 0, 0.5, 0.5, 0, 0], interp="BEZIER")
        n += 1
    # the tobogganers: a closed loop hole -> mound top (waddle) -> slide down and across into the hole -> under -> pop out

    def dome(u, v):
        d = math.hypot(u - mu, v - mv)
        return I.surf(u, v) + (5.4 * (1 - (d / 15.0) ** 2) if d < 15.0 else 0.0)
    edge = Vector((mu - hu, mv - hv)).normalized()
    side = Vector((-edge.y, edge.x))
    hr = rk["hole_r"]
    A = (hu + edge.x * (hr + 1.0), hv + edge.y * (hr + 1.0))
    B = (mu, mv)
    walk_pts = [A, (A[0] * 0.5 + B[0] * 0.5 + side.x * 7, A[1] * 0.5 + B[1] * 0.5 + side.y * 7), B]
    D1 = math.hypot(walk_pts[1][0] - A[0], walk_pts[1][1] - A[1]) + math.hypot(B[0] - walk_pts[1][0], B[1] - walk_pts[1][1])
    slide_end = (hu + edge.x * (hr * 0.2), hv + edge.y * (hr * 0.2))
    D2 = math.hypot(B[0] - slide_end[0], B[1] - slide_end[1])
    T_walk, T_turn, T_slide, T_dive, T_under, T_pop = 15.0, 1.2, D2 / 8.0, 0.5, 0.0, 1.0
    T_under = 30.0 - (T_walk + T_turn + T_slide + T_dive + T_pop)
    REPORT["P_loop"] = f"waddle {D1:.0f} studs in {T_walk:.0f} s, slide {D2:.0f} studs in {T_slide:.1f} s, under {T_under:.1f} s"

    def wpos(q):  # 0..1 along the waddle polyline
        L1 = math.hypot(walk_pts[1][0] - A[0], walk_pts[1][1] - A[1])
        s = q * D1
        if s < L1:
            f = s / L1
            return (A[0] + (walk_pts[1][0] - A[0]) * f, A[1] + (walk_pts[1][1] - A[1]) * f)
        f = (s - L1) / max(1e-6, D1 - L1)
        return (walk_pts[1][0] + (B[0] - walk_pts[1][0]) * f, walk_pts[1][1] + (B[1] - walk_pts[1][1]) * f)

    def state(t):
        t = t * 30.0
        if t < T_walk:
            q = t / T_walk
            u, v = wpos(q)
            u2, v2 = wpos(min(1.0, q + 0.01))
            d = I.dirw(u2 - u, v2 - v)
            roll = 0.16 * math.sin(t * 2.6 * TAU)
            return I.M @ Vector((u, v, dome(u, v))) + Vector((0, 0, 0.12 * abs(math.sin(t * 2.6 * TAU)))), (0, roll, yaw_to(d)), 1
        t -= T_walk
        down = I.dirw(slide_end[0] - B[0], slide_end[1] - B[1])
        if t < T_turn:
            return I.M @ Vector((B[0], B[1], dome(*B))), (-1.4 * ease(t / T_turn), 0, yaw_to(down)), 1
        t -= T_turn
        if t < T_slide:
            q = (t / T_slide) ** 1.2
            u, v = B[0] + (slide_end[0] - B[0]) * q, B[1] + (slide_end[1] - B[1]) * q
            return I.M @ Vector((u, v, dome(u, v) + 0.6)), (-1.5, 0.08 * math.sin(t * 8), yaw_to(down)), 1
        t -= T_slide
        if t < T_dive:
            q = t / T_dive
            return I.M @ Vector((slide_end[0], slide_end[1], I.top - 0.9 + 0.6 - 4.5 * q)), (-1.5 - 0.3 * q, 0, yaw_to(down)), 1
        t -= T_dive
        if t < T_under:
            return I.M @ Vector((hu, hv, I.top - 6.0)), (0, 0, yaw_to(I.dirw(edge.x, edge.y))), 0
        t -= T_under
        q = t / T_pop
        u, v = hu + (A[0] - hu) * q, hv + (A[1] - hv) * q
        z = I.top - 0.9 - 2.0 + 2.0 * q + 3.0 * math.sin(q * math.pi)
        return I.M @ Vector((u, v, z)), (0.3 * (1 - q), 0, yaw_to(I.dirw(edge.x, edge.y))), 1
    for k in range(4):
        o, head, fl = penguin(f"Life_Penguin_T{k}", C, S)
        off = k * 7.5 / 30.0
        bake(o, lambda t, off=off: state((t + off) % 1.0)[:2], step=2)
        hid = []
        t_under0 = (T_walk + T_turn + T_slide + T_dive) / 30.0
        a = ((t_under0 - off) % 1.0) * 30.0
        b = a + T_under
        hid = [(a, min(b, 29.99))] if b <= 30 else [(a, 29.99), (0.0, b - 30.0)]
        pts = [(F0, 0.0)]
        for x, y in hid:
            pts += [(sec(x), 1.0), (sec(y), 0.0)]
        pts.append((F0 + LOOP, 0.0))
        pts.sort()
        for ob in [o] + list(o.children):  # a parent's hide keys do not hide its children
            for path in ("hide_viewport", "hide_render"):
                anim(ob, path, None, [p[0] for p in pts], [p[1] for p in pts], interp="CONSTANT")
        for i, f_ in enumerate(fl):
            fngen(f_, "rotation_euler", 1, (1 if i else -1) * 0.25, 78, 0.0, base=(1 if i else -1) * 0.35)
        n += 1
    h = Vector((-I.c.x, -I.c.y, 0)).normalized()
    camera("Look_P_Penguins", I.c + h * 125 + Vector((0, 0, 38)), I.c + h * 18 + Vector((0, 0, I.top)), 45)
    REPORT["P"] = f"{n} penguins (7 adults + 2 chicks standing, 4 tobogganing); " + REPORT["P_loop"]


# ===================================================================================================================== Q
def fox(name, col, coat, light):
    b = Blocks()
    b.box(coat, (0, 0, 1.15), (0.85, 2.1, 0.8)).box(light, (0, 0.2, 0.85), (0.7, 1.6, 0.25))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(coat, (0, 0.2, 0.0), (0.75, 0.7, 0.65)).box(light, (0, 0.75, -0.12), (0.35, 0.55, 0.32), taper=0.7).box(INK, (0, 1.05, -0.08), (0.15, 0.08, 0.14))
    hb.box(coat, (0.24, 0.1, 0.45), (0.22, 0.14, 0.45), taper=0.2).box(coat, (-0.24, 0.1, 0.45), (0.22, 0.14, 0.45), taper=0.2)
    hb.box(INK, (0.2, 0.5, 0.12), (0.1, 0.06, 0.1)).box(INK, (-0.2, 0.5, 0.12), (0.1, 0.06, 0.1))
    head = hb.make(f"{name}_Head", col, loc=(0, 1.25, 1.55), parent=o)
    tb = Blocks()
    tb.box(coat, (0, -0.8, 0), (0.6, 1.6, 0.55), taper=0.6).box(light, (0, -1.7, 0), (0.35, 0.35, 0.35))
    tail = tb.make(f"{name}_Tail", col, loc=(0, -1.0, 1.35), parent=o)
    legs = []
    for x, y in ((0.26, 0.75), (-0.26, 0.75), (0.26, -0.75), (-0.26, -0.75)):
        lb = Blocks()
        lb.box(coat, (0, 0, -0.4), (0.22, 0.22, 0.8))
        legs.append(lb.make(f"{name}_Leg", col, loc=(x, y, 0.8), parent=o))
    return o, head, tail, legs


def piece_Q():
    """Arctic foxes: a blue-grey one slips out from behind the smokehouse, picks up a dropped cod under a rack and trots off
    with it; a white one mousing on the pine hill (ears up, a high pounce nose-first into the snow)."""
    C = coll("Q_Foxes")
    rng = random.Random(3617)
    racks = Isle("Racks")
    sh = DATA["smokehouse"]
    shp = rbx(sh["x"], sh["z"], 0.0)
    su, sv = racks.local(shp)
    rack = min(LA["rack"], key=lambda r_: Matrix(r_["m"]).translation.length)
    rmat = Matrix(rack["m"])
    ru, rv = racks.local(rmat @ Vector((rack["length"] * 0.25, -4.0, 0)))
    hide_u, hide_v = su + 14.0, sv + 16.0
    o, head, tail, legs = fox("Life_Fox_Racks", C, mat((112, 118, 132)), mat((196, 200, 210)))
    cm = mat((150, 132, 114))
    cod = Blocks()
    cod.box(cm, (0, 0, 0.25), (0.5, 3.6, 0.45), taper=0.6)
    on_snow = cod.make("Life_Fox_CodOnSnow", C, loc=racks.ground(ru, rv, 0.0))
    on_snow.rotation_euler = (0, 0, 0.4)
    visible(on_snow, [(0.0, 13.6)])
    cod = Blocks()
    cod.box(cm, (0, 0, 0), (3.6, 0.5, 0.45), taper=0.6)
    in_mouth = cod.make("Life_Fox_CodInMouth", C, loc=(0, 0.95, -0.2), parent=head)
    visible(in_mouth, [(13.6, 21.5)])
    pts = [(hide_u, hide_v), (su + 14.0, sv - 6.0), (ru + 2.0, rv - 1.0)]

    def lerp2(a, b, q):
        return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)

    def fn(t):
        t *= 30.0
        if t < 6:
            u, v = pts[0]
            d = (pts[1][0] - u, pts[1][1] - v)
        elif t < 12:
            q = (t - 6) / 6
            u, v = lerp2(pts[0], pts[1], q) if q < 0.5 else lerp2(pts[1], pts[2], (q - 0.5) * 2)
            d = (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) if q < 0.5 else (pts[2][0] - pts[1][0], pts[2][1] - pts[1][1])
        elif t < 15:
            u, v = pts[2]
            d = (ru - u, rv - v)
        elif t < 21:
            q = (t - 15) / 6
            u, v = lerp2(pts[2], pts[0], q)
            d = (pts[0][0] - pts[2][0], pts[0][1] - pts[2][1])
        else:
            u, v = pts[0]
            d = (pts[1][0] - u, pts[1][1] - v)
        return racks.ground(u, v), (0, 0, yaw_to(racks.dirw(*d)))
    bake(o, fn, step=2)
    visible(o, [(5.5, 21.5)])
    anim(head, "rotation_euler", 0, [F0, sec(12.2), sec(12.8), sec(13.6), sec(14.2), F0 + LOOP], [0, 0, -0.9, -0.9, 0, 0], interp="BEZIER")
    for j, lg in enumerate(legs):
        fngen(lg, "rotation_euler", 0, 0.5 * (1 if j in (0, 3) else -1), 90, 0.0, base=0.0)
    fngen(tail, "rotation_euler", 2, 0.25, 20, 0.0, base=0.0)
    look_from_arena("Look_Q_FoxRacks", racks.ground(ru, rv), 60, 12, 40)
    # the white fox mousing on the pine hill
    pines = Isle("Pines")
    tree = [pines.local(V(p["p"])) for p in LA["pine"] if p["reg"] == "Pines"]
    cab = pines.local(Matrix(LA["cabin"][0]["m"]).translation)
    spot = None
    for _ in range(2000):
        u, v = rng.uniform(-90, 90), rng.uniform(-110, -40)
        if 0.45 < pines.f(u, v) < 0.85 and min(math.hypot(u - a, v - b) for a, b in tree) > 10 and math.hypot(u - cab[0], v - cab[1]) > 25:
            spot = (u, v)
            break
    if spot:
        o2, head2, tail2, legs2 = fox("Life_Fox_Pines", C, mat((238, 238, 234)), mat((250, 250, 248)))
        ax = pines.dirw(1.0, 0.3)

        def fn2(t):
            t = (t * 30.0) % 15.0
            base = pines.ground(*spot)
            g = pines.surf(*spot)
            if t < 4:
                return base, (0, 0, yaw_to(ax))
            if t < 5.2:
                q = (t - 4) / 1.2
                p = base + ax * 5.0 * q + Vector((0, 0, 4.5 * math.sin(q * math.pi) - 1.2 * q))
                return p, (-0.6 - 0.9 * q, 0, yaw_to(ax))
            if t < 6.4:
                return base + ax * 5.0 + Vector((0, 0, -1.2)), (-1.5, 0, yaw_to(ax))
            if t < 7.0:
                q = (t - 6.4) / 0.6
                return base + ax * 5.0 + Vector((0, 0, -1.2 + 1.2 * q)), (-1.5 + 1.5 * q, 0, yaw_to(ax))
            q = (t - 7.0) / 8.0
            return base + ax * 5.0 * (1 - ease(q)), (0, 0, yaw_to(-ax) if q < 0.95 else yaw_to(ax))
        bake(o2, fn2, step=2)
        anim(head2, "rotation_euler", 1, [F0, sec(1.0), sec(1.4), sec(2.6), sec(3.0), sec(16.0), sec(16.4), sec(17.6), sec(18.0), F0 + LOOP], [0, 0, 0.45, 0.45, 0, 0, -0.45, -0.45, 0, 0], interp="BEZIER")
        fngen(tail2, "rotation_euler", 2, 0.2, 12, 0.0, base=0.0)
        look_from_arena("Look_Q_FoxPines", pines.ground(*spot), 55, 10, 40)
    REPORT["Q"] = "a blue-grey fox takes a cod at the racks (6-21 s); " + ("a white fox mousing on the pine hill, a pounce every 15 s" if spot else "no clear spot for the white fox")


# ===================================================================================================================== R
def owl(name, col, s=1.0):
    wht, spk, yel = mat((242, 242, 238)), mat((120, 116, 110)), mat((250, 210, 60))
    b = Blocks()
    b.box(wht, (0, 0, 0.9 * s), (1.4 * s, 1.2 * s, 1.8 * s), taper=0.85)
    for x, z in ((0.3, 1.2), (-0.35, 0.8), (0.1, 0.5)):
        b.box(spk, (x * s, -0.62 * s, z * s), (0.22 * s, 0.05 * s, 0.12 * s))
    b.box(mat((60, 56, 52)), (0.3 * s, 0.1 * s, 0.05 * s), (0.4 * s, 0.5 * s, 0.12 * s)).box(mat((60, 56, 52)), (-0.3 * s, 0.1 * s, 0.05 * s), (0.4 * s, 0.5 * s, 0.12 * s))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(wht, (0, 0, 0.45 * s), (1.2 * s, 1.1 * s, 0.9 * s)).box(yel, (0.28 * s, 0.56 * s, 0.55 * s), (0.26 * s, 0.05 * s, 0.22 * s)).box(yel, (-0.28 * s, 0.56 * s, 0.55 * s), (0.26 * s, 0.05 * s, 0.22 * s))
    hb.box(INK, (0.28 * s, 0.59 * s, 0.55 * s), (0.1 * s, 0.05 * s, 0.12 * s)).box(INK, (-0.28 * s, 0.59 * s, 0.55 * s), (0.1 * s, 0.05 * s, 0.12 * s)).box(INK, (0, 0.6 * s, 0.35 * s), (0.14 * s, 0.1 * s, 0.18 * s))
    head = hb.make(f"{name}_Head", col, loc=(0, 0, 1.8 * s), parent=o)
    ws = []
    for sd in (-1, 1):
        wb = Blocks()
        wb.box(wht, (sd * 1.3 * s, 0, 0), (2.6 * s, 1.2 * s, 0.15 * s)).box(spk, (sd * 2.2 * s, -0.2 * s, 0.05 * s), (0.5 * s, 0.4 * s, 0.1 * s))
        w = wb.make(f"{name}_Wing{'LR'[sd > 0]}", col, loc=(sd * 0.6 * s, 0, 1.2 * s), parent=o)
        ws.append(w)
    return o, head, ws


def head_turns(head, rng, span=1.3):
    fr, vals = [F0], [0.0]
    t = rng.uniform(1, 3)
    while t < 27.5:
        v = rng.uniform(-span, span)
        fr += [sec(t), sec(t + 0.35)]
        vals += [vals[-1], v]
        t += rng.uniform(2.0, 4.0)
    fr += [sec(29.3), F0 + LOOP]
    vals += [vals[-1], 0.0]
    anim(head, "rotation_euler", 2, fr, vals, interp="BEZIER")


def piece_R():
    """Snowy owls: one on the lighthouse's gallery rail, turning its head; one on the pine hill, gliding between two pine
    tops and back."""
    C = coll("R_Owls")
    rng = random.Random(3618)
    pr = LA["owl_perch"][0]
    o, head, ws = owl("Life_Owl_Lighthouse", C, 1.6)
    o.location = V(pr["p"])
    o.rotation_euler = (0, 0, yaw_to(Vector((-o.location.x, -o.location.y, 0))))
    for i, w in enumerate(ws):
        w.rotation_euler = (0, 0, (1 if i else -1) * 1.4)
        w.scale = (0.5, 1, 1)
    head_turns(head, rng)
    look_from_arena("Look_R_OwlLighthouse", V(pr["p"]), 30, 3, 50)
    pines = [V(p["p"]) for p in LA["pine"] if p["reg"] == "Pines"]
    pines.sort(key=lambda p: p.length)
    a = pines[0]
    b = min((p for p in pines[1:] if 25 < (p - a).length < 60), key=lambda p: p.length, default=pines[1])
    o2, head2, ws2 = owl("Life_Owl_Pines", C, 1.6)

    def fn(t):
        t *= 30.0
        if t < 11:
            return a + Vector((0, 0, 0.2)), (0, 0, yaw_to(Vector((-a.x, -a.y, 0))))
        if t < 14:
            q = ease((t - 11) / 3)
            return a.lerp(b, q) + Vector((0, 0, 0.2 + 6 * math.sin(q * math.pi))), (0, 0, yaw_to(b - a))
        if t < 26:
            return b + Vector((0, 0, 0.2)), (0, 0, yaw_to(Vector((-b.x, -b.y, 0))))
        if t < 29:
            q = ease((t - 26) / 3)
            return b.lerp(a, q) + Vector((0, 0, 0.2 + 6 * math.sin(q * math.pi))), (0, 0, yaw_to(a - b))
        return a + Vector((0, 0, 0.2)), (0, 0, yaw_to(Vector((-a.x, -a.y, 0))))
    bake(o2, fn, step=2)
    for i, w in enumerate(ws2):
        sgn = 1 if i else -1
        fr = [F0, sec(10.8), sec(11.2), sec(13.8), sec(14.2), sec(25.8), sec(26.2), sec(28.8), sec(29.2), F0 + LOOP]
        anim(w, "rotation_euler", 2, fr, [sgn * 1.4, sgn * 1.4, 0, 0, sgn * 1.4, sgn * 1.4, 0, 0, sgn * 1.4, sgn * 1.4], interp="BEZIER")
        anim(w, "scale", 0, fr, [0.5, 0.5, 1, 1, 0.5, 0.5, 1, 1, 0.5, 0.5], interp="BEZIER")
    head_turns(head2, rng)
    look_from_arena("Look_R_OwlPines", a.lerp(b, 0.5), 70, 6, 40)
    REPORT["R"] = "an owl on the lighthouse gallery, an owl gliding between two pine tops (11-14 s, 26-29 s)"


# ===================================================================================================================== S
def puffin(name, col, s=1.0):
    blk, wht, org, red = mat((30, 32, 40)), mat((240, 240, 236)), mat((240, 150, 60)), mat((210, 70, 50))
    b = Blocks()
    b.box(blk, (0, 0, 0.8 * s), (1.0 * s, 0.9 * s, 1.6 * s), taper=0.85).box(wht, (0, 0.4 * s, 0.75 * s), (0.75 * s, 0.2 * s, 1.2 * s))
    b.box(org, (0.22 * s, 0.15 * s, 0.05 * s), (0.3 * s, 0.5 * s, 0.1 * s)).box(org, (-0.22 * s, 0.15 * s, 0.05 * s), (0.3 * s, 0.5 * s, 0.1 * s))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(blk, (0, 0, 0.35 * s), (0.85 * s, 0.85 * s, 0.7 * s)).box(wht, (0, 0.3 * s, 0.32 * s), (0.86 * s, 0.3 * s, 0.45 * s))
    hb.box(red, (0, 0.6 * s, 0.32 * s), (0.22 * s, 0.4 * s, 0.4 * s), taper=0.5).box(org, (0, 0.48 * s, 0.32 * s), (0.24 * s, 0.12 * s, 0.42 * s))
    head = hb.make(f"{name}_Head", col, loc=(0, 0.05 * s, 1.6 * s), parent=o)
    ws = []
    for sd in (-1, 1):
        wb = Blocks()
        wb.box(blk, (sd * 0.6 * s, 0, 0), (1.2 * s, 0.7 * s, 0.12 * s))
        w = wb.make(f"{name}_Wing{'LR'[sd > 0]}", col, loc=(sd * 0.45 * s, 0, 1.1 * s), parent=o)
        w.rotation_euler = (0, sd * 1.4, 0)
        ws.append(w)
    return o, head, ws


def piece_S():
    """Puffins on the frozen cliff's ledges, bobbing their heads; now and then one flies a short loop off the cliff."""
    C = coll("S_Puffins")
    rng = random.Random(3619)
    n = 0
    flyer = None
    for k, ld in enumerate(LA["ledge"]):
        p, nrm, w = V(ld["p"]), V(ld["n"]), ld["w"]
        along = Vector((-nrm.y, nrm.x, 0))
        cnt = 3 if k < 2 else 2
        for j in range(cnt):
            o, head, ws = puffin(f"Life_Puffin{k}_{j}", C, 1.3)
            o.location = p + along * (w * (j / max(1, cnt - 1) - 0.5) * 0.7) + Vector((0, 0, 0.1))
            o.rotation_euler = (0, 0, yaw_to(nrm) + rng.uniform(-0.6, 0.6))
            fngen(head, "rotation_euler", 0, 0.18, rng.choice((10, 12, 15)), rng.uniform(0, TAU), base=0.0)
            if flyer is None and k == 1:
                flyer = (o, ws, o.location.copy(), nrm)
            else:
                fngen(o, "rotation_euler", 1, 0.05, rng.choice((5, 6)), rng.uniform(0, TAU), base=0.0)
            n += 1
    if flyer:
        o, ws, home, nrm = flyer
        side = Vector((-nrm.y, nrm.x, 0))
        yaw0 = o.rotation_euler[2]

        def fn(t):
            t = (t * 30.0) % 15.0
            if t < 9 or t > 15:
                return home, (0, 0, yaw0)
            q = (t - 9) / 6
            a = q * TAU
            c = home + nrm * 18.0
            p = c - nrm * 18.0 * math.cos(a) + side * 14.0 * math.sin(a) + Vector((0, 0, 6.0 * math.sin(q * math.pi)))
            d = nrm * 18.0 * math.sin(a) + side * 14.0 * math.cos(a)
            return p, (0, -0.4, yaw_to(d))
        bake(o, fn, step=2)
        for i, w in enumerate(ws):
            sgn = 1 if i else -1
            fr = frames_every(1)
            vals = []
            for f in fr:
                t = ((f - F0) / FPS) % 15.0
                vals.append(sgn * (1.4 if t < 9 or t > 14.95 else 0.6 * math.sin(t * 9 * TAU)))
            anim(w, "rotation_euler", 1, fr, vals)
    ff = DATA["frozen_fall"]
    look_from_arena("Look_S_Puffins", V(LA["ledge"][1]["p"]), 50, 8, 45)
    REPORT["S"] = f"{n} puffins on {len(LA['ledge'])} ledges, one flies a loop every 15 s"


# ===================================================================================================================== T
def reindeer(name, col, s=1.0):
    body, light, leg, ant = mat((128, 104, 84)), mat((220, 214, 200)), mat((72, 60, 52)), mat((176, 150, 116))
    b = Blocks()
    b.box(body, (0, 0, 2.6 * s), (1.5 * s, 3.6 * s, 1.5 * s)).box(light, (0, -1.75 * s, 2.7 * s), (1.3 * s, 0.3 * s, 1.1 * s))
    b.box(light, (0, 1.55 * s, 3.0 * s), (1.2 * s, 0.9 * s, 1.3 * s)).box(light, (0, -1.95 * s, 3.1 * s), (0.4 * s, 0.3 * s, 0.4 * s))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(body, (0, 0.5 * s, 0.6 * s), (0.7 * s, 0.9 * s, 1.5 * s), rot=(-0.5, 0, 0)).box(body, (0, 1.2 * s, 1.35 * s), (0.75 * s, 1.3 * s, 0.7 * s))
    hb.box(INK, (0, 1.88 * s, 1.35 * s), (0.4 * s, 0.1 * s, 0.3 * s))
    for sd in (-1, 1):
        hb.box(ant, (sd * 0.4 * s, 0.8 * s, 2.2 * s), (0.16 * s, 0.16 * s, 1.4 * s), rot=(0, sd * 0.4, 0))
        hb.box(ant, (sd * 0.75 * s, 0.75 * s, 2.9 * s), (0.14 * s, 0.14 * s, 0.9 * s), rot=(0.5, sd * 0.2, 0))
        hb.box(ant, (sd * 0.62 * s, 1.15 * s, 2.45 * s), (0.12 * s, 0.6 * s, 0.12 * s))
    head = hb.make(f"{name}_Head", col, loc=(0, 1.7 * s, 3.2 * s), parent=o)
    legs = []
    for x, y in ((0.5, 1.3), (-0.5, 1.3), (0.5, -1.3), (-0.5, -1.3)):
        lb = Blocks()
        lb.box(leg, (0, 0, -0.95 * s), (0.32 * s, 0.32 * s, 1.9 * s))
        legs.append(lb.make(f"{name}_Leg", col, loc=(x * s, y * s, 1.9 * s), parent=o))
    return o, head, legs


def piece_T():
    """Reindeer on the pine hill: grazing (heads down to the snow and up to look round), one pawing the snow, one walking
    a few steps and back."""
    C = coll("T_Reindeer")
    rng = random.Random(3620)
    pines = Isle("Pines")
    tree = [pines.local(V(p["p"])) for p in LA["pine"] if p["reg"] == "Pines"]
    cab = pines.local(Matrix(LA["cabin"][0]["m"]).translation)
    spots = []
    for _ in range(6000):
        u, v = rng.uniform(-110, 110), rng.uniform(-115, -10)
        if not (0.3 < pines.f(u, v) < 0.86):
            continue
        if min(math.hypot(u - a, v - b) for a, b in tree) < 11 or math.hypot(u - cab[0], v - cab[1]) < 28:
            continue
        if all(math.hypot(u - a, v - b) > 9 for a, b in spots) and (not spots or min(math.hypot(u - a, v - b) for a, b in spots) < 30):
            spots.append((u, v))
        if len(spots) >= 3:
            break
    for k, (u, v) in enumerate(spots):
        o, head, legs = reindeer(f"Life_Reindeer{k}", C, 1.05)
        yaw = rng.uniform(0, TAU)
        if k == 2:
            d = pines.dirw(math.cos(yaw), math.sin(yaw))

            def fn(t, u=u, v=v, d=d):
                t *= 30.0
                q = ease((t - 6) / 6) if t < 12 else (1.0 if t < 18 else 1 - ease((t - 18) / 6))
                lu, lv = pines.local(pines.ground(u, v) + d * 9.0 * q)
                face = d if (t < 15 or t > 27) else -d
                return pines.ground(lu, lv), (0, 0, yaw_to(face))
            bake(o, fn, step=2)
            for j, lg in enumerate(legs):
                fr = frames_every(2)
                vals = []
                for f in fr:
                    t = ((f - F0) / FPS)
                    moving = 6 < t < 12 or 18 < t < 24
                    vals.append(0.4 * math.sin(t * 2.2 * TAU + (0 if j in (0, 3) else math.pi)) if moving else 0.0)
                anim(lg, "rotation_euler", 0, fr, vals)
        else:
            o.location = pines.ground(u, v)
            o.rotation_euler = (0, 0, yaw)
        fr, vals = [F0], [0.0]
        t = rng.uniform(0.5, 2.0)
        down = True
        while t < 27.0:
            fr += [sec(t), sec(t + 0.8)]
            vals += [vals[-1], 1.1 if down else rng.uniform(-0.15, 0.1)]
            t += rng.uniform(3.0, 6.0) if down else rng.uniform(1.5, 3.0)
            down = not down
        fr += [sec(28.8), F0 + LOOP]
        vals += [vals[-1], 0.0]
        anim(head, "rotation_euler", 0, fr, vals, interp="BEZIER")
        if k == 1:
            fr = [F0] + [sec(8 + i * 0.35) for i in range(9)] + [F0 + LOOP]
            anim(legs[0], "rotation_euler", 0, fr, [0] + [(-0.7 if i % 2 else -0.1) for i in range(9)] + [0], interp="BEZIER")
    if spots:
        look_from_arena("Look_T_Reindeer", pines.ground(*spots[0]), 45, 70, 40)
    REPORT["T"] = f"{len(spots)} reindeer grazing on the pine hill"


# ===================================================================================================================== U
def bear(name, col, s=1.0):
    fur, dark = mat((236, 228, 204)), mat((30, 30, 34))
    b = Blocks()
    b.box(fur, (0, 0, 2.3 * s), (2.4 * s, 4.6 * s, 2.3 * s), taper=0.9).box(fur, (0, -2.0 * s, 2.5 * s), (2.3 * s, 1.0 * s, 2.0 * s))
    o = b.make(name, col)
    hb = Blocks()
    hb.box(fur, (0, 0.7 * s, 0), (1.6 * s, 1.6 * s, 1.3 * s)).box(fur, (0, 1.75 * s, -0.25 * s), (1.0 * s, 0.9 * s, 0.8 * s))
    hb.box(dark, (0, 2.2 * s, -0.12 * s), (0.4 * s, 0.1 * s, 0.3 * s)).box(dark, (0.4 * s, 1.35 * s, 0.35 * s), (0.15 * s, 0.1 * s, 0.15 * s)).box(dark, (-0.4 * s, 1.35 * s, 0.35 * s), (0.15 * s, 0.1 * s, 0.15 * s))
    hb.box(fur, (0.6 * s, 0.3 * s, 0.75 * s), (0.4 * s, 0.25 * s, 0.4 * s)).box(fur, (-0.6 * s, 0.3 * s, 0.75 * s), (0.4 * s, 0.25 * s, 0.4 * s))
    head = hb.make(f"{name}_Head", col, loc=(0, 2.1 * s, 2.7 * s), parent=o)
    legs = []
    for x, y in ((0.8, 1.5), (-0.8, 1.5), (0.8, -1.6), (-0.8, -1.6)):
        lb = Blocks()
        lb.box(fur, (0, 0, -0.75 * s), (0.75 * s, 0.85 * s, 1.5 * s))
        legs.append(lb.make(f"{name}_Leg", col, loc=(x * s, y * s, 1.4 * s), parent=o))
    return o, head, legs


def piece_U():
    """A polar bear and her cub on the ice round the old ice-breaker: she ambles a few steps, sniffs, turns back; the cub
    follows and tumbles over once."""
    C = coll("U_PolarBears")
    br = Isle("Breaker")
    ice = br.top - 0.9
    u0, v0 = -br.rx * 0.42, -br.rz * 0.48
    d = br.dirw(1.0, 0.15)
    dl = (d.x, d.y)
    p0 = br.M @ Vector((u0, v0, ice))

    def path(t):
        t *= 30.0
        if t < 6:
            q, face = ease(t / 6), d
        elif t < 12:
            q, face = 1.0, d
        elif t < 14:
            q, face = 1.0, d if t < 13 else -d
        elif t < 20:
            q, face = 1 - ease((t - 14) / 6), -d
        else:
            q, face = 0.0, -d if t < 28 else d
        return q, face, (6 < t < 12) or (t < 6) or (14 < t < 20)
    mom, mh, ml = bear("Life_PolarBear", C, 1.0)
    cub, ch, cl = bear("Life_PolarCub", C, 0.5)
    bake(mom, lambda t: (p0 + d * 12.0 * path(t)[0], (0, 0, yaw_to(path(t)[1]))), step=2)

    def cub_fn(t):
        q, face, _ = path((t - 1.2 / 30.0) % 1.0)
        side = Vector((-face.y, face.x, 0)) * 3.2
        p = p0 + d * 12.0 * q - face * 4.0 + side
        tt = t * 30.0
        roll = 0.0
        if 8.0 < tt < 9.6:
            roll = TAU * ease((tt - 8.0) / 1.6)
        return p, (0, roll, yaw_to(face))
    bake(cub, cub_fn, step=1)
    for legs, ph in ((ml, 0.0), (cl, 0.5)):
        for j, lg in enumerate(legs):
            fr = frames_every(2)
            vals = []
            for f in fr:
                t = (f - F0) / LOOP
                _, _, moving = path((t - (1.2 / 30 if ph else 0)) % 1.0)
                vals.append(0.35 * math.sin(t * 30 * 1.6 * TAU + (0 if j in (0, 3) else math.pi)) if moving else 0.0)
            anim(lg, "rotation_euler", 0, fr, vals)
    anim(mh, "rotation_euler", 0, [F0, sec(6.5), sec(7.3), sec(11), sec(11.8), F0 + LOOP], [0, 0, 0.55, 0.55, 0, 0], interp="BEZIER")
    camera("Look_U_PolarBears", p0 + (Vector((-p0.x, -p0.y, 0)).normalized() * 70) + Vector((0, 0, 30)), p0 + d * 6.0, 40)
    REPORT["U"] = "a polar bear and cub on the ice-breaker's ice (she walks 12 studs, sniffs, turns back; the cub tumbles at 8 s)"


# ===================================================================================================================== V
def piece_V():
    """Townsfolk: four walking the town's lanes and back, one shovelling snow by a door, two kids sledding down the pine
    hill and pulling the sled back up."""
    C = coll("V_Townsfolk")
    rng = random.Random(3621)
    coats = ((176, 52, 44), (52, 70, 110), (214, 166, 60), (52, 128, 132), (120, 90, 140), (90, 110, 80))
    lanes = [ln for ln in LA["lane"] if ln["reg"] == "Town"]
    n = 0
    for k in range(4):
        ln = lanes[k % len(lanes)]
        pts = [V(p) for p in ln["pts"]]
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        Lt = sum(seg)
        span = min(Lt, 70.0)
        s0 = rng.uniform(0, max(0.0, Lt - span))
        lat = rng.uniform(-ln["w"] * 0.3, ln["w"] * 0.3)

        def at_len(s, pts=pts, seg=seg):
            for i, L in enumerate(seg):
                if s <= L or i == len(seg) - 1:
                    f = min(1.0, s / max(1e-6, L))
                    return pts[i].lerp(pts[i + 1], f), (pts[i + 1] - pts[i]).normalized()
                s -= L
        root, parts = person(f"Life_Walker{k}", C, coats[k], (60, 60, 70), coats[(k + 2) % 6])
        off = rng.uniform(0, 1)

        def fn(t, s0=s0, span=span, off=off, lat=lat, at_len=at_len):
            q = (t + off) % 1.0
            fwd = q < 0.5
            x = (q / 0.5) if fwd else ((q - 0.5) / 0.5)
            s = s0 + span * (x if fwd else 1 - x)
            p, d = at_len(s)
            d = d if fwd else -d
            side = Vector((-d.y, d.x, 0))
            return p + side * lat + Vector((0, 0, -0.1)), (0, 0, yaw_to(d))
        bake(root, fn, step=2)
        walk_limbs(parts, round(span * 2 / 2.6))
        n += 1
    # the shoveller at a town door that faces the arena
    doors = [d for d in LA["door"] if d["reg"] == "Town"]
    door = max(doors, key=lambda d: V(d["n"]).dot(Vector((-d["p"][0], -d["p"][1], 0)).normalized()))
    dp, dn = V(door["p"]), V(door["n"])
    side = Vector((-dn.y, dn.x, 0))
    root, parts = person("Life_Shoveller", C, (176, 52, 44), (60, 60, 70), (52, 70, 110))
    root.location = dp + dn * 1.0
    root.rotation_euler = (0, 0, yaw_to(side))
    sb = Blocks()
    sb.box(mat((138, 108, 82)), (0, 0.0, -1.2), (0.18, 0.18, 2.6)).box(mat((150, 156, 166)), (0, 0.1, -2.6), (1.1, 0.8, 0.1))
    shovel = sb.make("Life_Shovel", C, loc=(0, 0, -1.6), parent=parts["armR"])
    shovel.rotation_euler = (0.2, 0, 0)
    fr, bend, arm = [F0], [0.0], [0.3]
    for c in range(3):
        t = 1.0 + c * 3.0
        fr += [sec(t), sec(t + 0.8), sec(t + 1.6), sec(t + 2.2)]
        bend += [0.0, 0.45, 0.2, 0.0]
        arm += [0.3, 0.9, -0.4, 0.3]
    fr += [F0 + LOOP // 2]
    bend += [0.0]
    arm += [0.3]
    fr2 = fr + [f + LOOP // 2 for f in fr[1:]]
    anim(root, "rotation_euler", 0, fr2, bend + bend[1:], interp="BEZIER")
    for k in ("armL", "armR"):
        anim(parts[k], "rotation_euler", 0, fr2, arm + arm[1:], interp="BEZIER")
    mp = mat((244, 248, 255), alpha=True)
    for h in range(2):
        for c in range(3):
            t = 1.0 + c * 3.0 + 1.6 + h * 15.0
            p0 = root.location + Vector((0, 0, 3.0)) + side * 1.5
            p1 = p0 + side * 4.0 + dn * 1.5 + Vector((0, 0, -2.8))
            po = obj(f"Life_ShovelSnow{h}_{c}", PUFF, C, p0, mp)
            puff_keys(po, p0, p0.lerp(p1, 0.5) + Vector((0, 0, 1.2)), p1, 0.5, 1.6, 0.7, sec(t), 18, hold=True)
    # kids sledding on the pine hill
    pines = Isle("Pines")
    tree = [pines.local(V(p["p"])) for p in LA["pine"] if p["reg"] == "Pines"]
    best = None
    for k in range(180):
        a = -math.pi / 2 + (k / 180 - 0.5) * 2.4
        ok = True
        for q in np.linspace(0.12, 0.62, 26):
            u, v = pines.rx * q * math.cos(a), pines.rz * q * math.sin(a)
            if min(math.hypot(u - x, v - y) for x, y in tree) < 7.0:
                ok = False
                break
        if ok:
            score = -abs(a + math.pi / 2)
            if best is None or score > best[0]:
                best = (score, a)
    made_sled = False
    if best:
        a = best[1]

        def hill(q):
            u, v = pines.rx * q * math.cos(a), pines.rz * q * math.sin(a)
            return pines.ground(u, v, 0.0)
        top_q, bot_q = 0.14, 0.6
        down = (hill(bot_q) - hill(top_q))
        dflat = Vector((down.x, down.y, 0)).normalized()
        sb = Blocks()
        red, wood = mat((190, 52, 44)), mat((138, 108, 82))
        sb.box(red, (0, 0, 0.45), (1.6, 3.6, 0.3)).box(wood, (0.7, 0, 0.15), (0.15, 3.8, 0.3)).box(wood, (-0.7, 0, 0.15), (0.15, 3.8, 0.3))
        sled = sb.make("Life_KidSled", C)
        kids = []
        for j in range(2):
            r_, pt = person(f"Life_Kid{j}", C, coats[(j + 4) % 6], (60, 60, 70), coats[j], s=0.62, seated=True)
            kids.append((r_, pt))

        def qpos(t):
            t *= 30.0
            if t < 4.5:
                return top_q + (bot_q - top_q) * (t / 4.5) ** 1.6, dflat, True
            if t < 6.5:
                return bot_q, dflat, True
            if t < 28.0:
                return bot_q - (bot_q - top_q) * ease((t - 6.5) / 21.5), -dflat, False
            return top_q, dflat, True

        def sled_fn(t):
            q, face, riding = qpos(t)
            p = hill(q)
            p2 = hill(min(0.99, q + 0.01))
            pitch = math.atan2(p2.z - p.z, (Vector((p2.x - p.x, p2.y - p.y, 0))).length)
            return p, (pitch if face.dot(dflat) > 0 else -pitch, 0, yaw_to(face))
        bake(sled, sled_fn, step=2)
        for j, (r_, pt) in enumerate(kids):
            def kid_fn(t, j=j):
                q, face, riding = qpos(t)
                if riding:
                    p = hill(q) + face * (0.7 - j * 1.6)
                    p.z = hill(q).z + 0.6 - 2.0 * 0.62  # hips on the sled's top
                    return p, (0, 0, yaw_to(face))
                side = Vector((-face.y, face.x, 0))
                p = hill(q) + face * (3.4 + j * 1.0) + side * (j - 0.5) * 1.6
                return p, (0, 0, yaw_to(face))
            bake(r_, kid_fn, step=2)
            for lg in ("legL", "legR"):
                fr = frames_every(2)
                vals = []
                for f in fr:
                    q, face, riding = qpos((f - F0) / LOOP % 1.0)
                    tt = (f - F0) / FPS
                    vals.append(math.pi / 2 if riding else 0.5 * math.sin(tt * 2.0 * TAU + (0 if lg == "legL" else math.pi)))
                anim(pt[lg], "rotation_euler", 0, fr, vals)
        made_sled = True
        look_from_arena("Look_V_Sledding", hill((top_q + bot_q) / 2), 95, 34, 40)
    mid = sum((V(p) for ln in lanes for p in ln["pts"]), Vector()) / sum(len(ln["pts"]) for ln in lanes)
    look_from_arena("Look_V_Town", mid, 120, 45, 40)
    look_from_arena("Look_V_Shoveller", dp, 30, 8, 45)
    REPORT["V"] = f"{n} walkers on the town lanes, a shoveller (3 throws, twice a loop)" + (", two kids sledding on the pine hill" if made_sled else ", no clear sledding run")


# ===================================================================================================================== W
def arena_snowman(name, col, rng, k=0.62):
    """A snowman for the arena (the island snowmen's build at ~6 studs; a fighter is 5), its pieces separate so it can
    break: three snowballs (eyes and carrot on the head, buttons, stick arms and the scarf on the middle) and the hat.
    Returns {piece: (object, local centre at the root, radius)}; the root faces local -y."""
    snow = mat((242, 246, 252), alpha=True)
    coal, carrot, bark = mat((40, 40, 46)), mat((232, 122, 44)), mat((96, 74, 60))
    scarf = mat(rng.choice(((190, 52, 44), (52, 128, 132), (214, 166, 60), (52, 70, 110))))
    P = {}
    for nm, r, z in (("base", 2.7, 2.1), ("mid", 2.0, 5.5), ("head", 1.4, 8.0)):
        o = obj(f"{name}_{nm}", BALL, col, (0, 0, 0), snow)
        P[nm] = (o, Vector((0, 0, z * k)), r * k)

    def detail(ball, nm, build):  # a Blocks child of a ball, laid out in studs round the ball's centre
        o_, _, r_ = P[ball]
        b = Blocks()
        build(b)
        c = b.make(f"{name}_{nm}", col, parent=o_)
        c.scale = (1 / r_, 1 / r_, 1 / r_)
        return c
    detail("head", "Face", lambda b: b.box(coal, (0.3 * k * 1.6, -1.22 * k, 0.2 * k), (0.36 * k, 0.3 * k, 0.36 * k))
           .box(coal, (-0.3 * k * 1.6, -1.22 * k, 0.2 * k), (0.36 * k, 0.3 * k, 0.36 * k))
           .box(carrot, (0, -1.2 * k - 0.85 * k, -0.05 * k), (0.5 * k, 0.5 * k, 1.8 * k), taper=0.15, rot=(math.pi / 2, 0, 0)))

    def mid_bits(b):
        for dz in (-0.6, 0.1, 0.8):
            b.box(coal, (0, -math.sqrt(max(0.1, 4.0 - dz * dz)) * k, dz * k), (0.42 * k, 0.34 * k, 0.42 * k))
        for sd in (-1, 1):
            b.box(bark, (sd * 2.9 * k, -0.15 * k, 1.3 * k), (2.8 * k, 0.28 * k, 0.28 * k), rot=(0, -sd * 0.55, 0))
            b.box(bark, (sd * 3.9 * k, -0.2 * k, 2.3 * k), (0.9 * k, 0.18 * k, 0.18 * k), rot=(0, -sd * 1.1, 0))
        for i in range(10):  # the scarf: a ring of blocks at the neck and its end hanging down the front
            a = i / 10 * TAU
            b.box(scarf, (math.cos(a) * 1.45 * k, math.sin(a) * 1.45 * k, 1.55 * k), (1.0 * k, 0.6 * k, 0.6 * k), rot=(0, 0, a + math.pi / 2))
        b.box(scarf, (0.8 * k, -1.75 * k, 0.4 * k), (0.75 * k, 0.3 * k, 2.3 * k), rot=(-0.12, 0.12, 0))
    detail("mid", "Bits", mid_bits)
    hb = Blocks()
    hat = rng.choice(("top", "bucket", "beanie", "pot"))
    if hat == "top":
        hb.box(coal, (0, 0, 0.1 * k), (3.0 * k, 3.0 * k, 0.22 * k)).box(coal, (0, 0, 1.2 * k), (1.9 * k, 1.9 * k, 2.1 * k)).box(scarf, (0, 0, 0.45 * k), (1.95 * k, 1.95 * k, 0.38 * k))
    elif hat == "bucket":
        hb.box(mat((52, 70, 110)), (0, 0, 0.8 * k), (2.4 * k, 2.4 * k, 1.6 * k), taper=0.8)
    elif hat == "beanie":
        hb.box(scarf, (0, 0, 0.7 * k), (2.6 * k, 2.6 * k, 1.3 * k), taper=0.45).box(mat((246, 246, 246)), (0, 0, 0.22 * k), (2.8 * k, 2.8 * k, 0.45 * k)).box(mat((246, 246, 246)), (0, 0, 1.55 * k), (0.8 * k, 0.8 * k, 0.8 * k))
    else:
        hb.box(mat((76, 82, 98)), (0, 0, 0.55 * k), (2.4 * k, 2.4 * k, 1.1 * k)).box(mat((76, 82, 98)), (1.8 * k, 0, 0.9 * k), (1.4 * k, 0.28 * k, 0.28 * k))
    ho = hb.make(f"{name}_Hat", col)
    P["hat"] = (ho, Vector((0, 0, (8.0 + 1.25) * k)), 1.0)
    return P


def piece_W():
    """Snowmen ON THE ARENA (owner 2026-11-28: "add the SNOWMAN on the arena ... scattered and random ... if players run
    towards them itll just break the snowman"): a few at random spots on the snow (never on the ice), no collision. Two
    run-throughs a loop: a fighter runs into one (A at 9 s, B at 24 s) and it BREAKS (the balls fly and slump into the
    snow and fade, the hat spins off, a puff); a new one builds itself at the other spot (B at 15 s, A again at 27 s).
    (Game: a client effect; a new random set each round; break when a character comes within ~3 studs; rebuild at a
    random snow cell some seconds later; a few small parts tweened + a puff burst; phones fewer snowmen.)"""
    C = coll("W_ArenaSnowmen")
    rng = random.Random(3623)
    suite = os.path.dirname(os.path.abspath(globals().get("__file__") or ""))
    sys.path.insert(0, suite)
    import harbour_floor as HF
    L = HF.layout()
    okm = (L["snow"] | L["trod"]) & ~HF.grow(L["stream"] | L["plate"], 3) & (HF.DIST > 0.15) & (HF.DIST < 0.85)
    js, is_ = np.nonzero(okm)
    xy = np.stack((-HF.R + is_ * 2 + 1.0, -HF.R + js * 2 + 1.0), 1)
    cam = bpy.data.objects["Fighter"].matrix_world.translation.copy()
    seen = xy[(xy[:, 1] > -125) & (xy[:, 1] < 30) & (np.abs(xy[:, 0]) < 95)]
    spots = [Vector((*seen[rng.randrange(len(seen))], 0.0))]
    while len(spots) < 2:
        q = Vector((*seen[rng.randrange(len(seen))], 0.0))
        if (q - spots[0]).length > 45:
            spots.append(q)
    tries = 0
    while len(spots) < 6 and tries < 5000:
        tries += 1
        q = Vector((*xy[rng.randrange(len(xy))], 0.0))
        if all((q - s).length > 40 for s in spots):
            spots.append(q)

    def yaw_for(p):
        d = Vector((cam.x - p.x, cam.y - p.y, 0)).normalized()
        return math.atan2(d.x, -d.y) + rng.uniform(-0.5, 0.5)
    for k, p in enumerate(spots[2:]):  # the standing ones
        P = arena_snowman(f"Life_ArenaSnowman_S{k}", C, rng)
        yw = yaw_for(p)
        R = Matrix.Rotation(yw, 3, "Z")
        for nm, (o, loc, r) in P.items():
            o.location = p + R @ loc
            o.rotation_euler = (0, 0, yw)
            if nm != "hat":
                o.scale = (r, r, r)
    G, FR = 70.0, frames_every(1)
    msnow = mat((242, 246, 252), alpha=True)
    for k, (spot, t_build, t_break) in enumerate(((spots[0], 27.0, 9.0), (spots[1], 15.0, 24.0))):
        P = arena_snowman(f"Life_ArenaSnowman_{'AB'[k]}", C, rng)
        yw = yaw_for(spot)
        R = Matrix.Rotation(yw, 3, "Z")
        d_cam = Vector((spot.x - cam.x, spot.y - cam.y, 0)).normalized()
        run = (Vector((d_cam.y, -d_cam.x, 0)) * (1 if k == 0 else -1) - d_cam * 0.3).normalized()
        sims = {}
        for nm, (o, loc, r) in P.items():
            p0 = spot + R @ loc
            out = Vector((p0.x - spot.x, p0.y - spot.y, 0))
            out = out.normalized() if out.length > 0.1 else Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
            up = {"base": 3.0, "mid": 7.0, "head": 11.0, "hat": 15.0}[nm]
            v = run * rng.uniform(7, 12) + out * rng.uniform(2, 5) + Vector((0, 0, up * rng.uniform(0.85, 1.15)))
            ax = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
            zg = r * 0.35 if nm != "hat" else 0.25
            tl = (v.z + math.sqrt(v.z * v.z + 2 * G * max(0.0, p0.z - zg))) / G
            sims[nm] = (o, p0, v, ax, rng.uniform(5, 10), tl, zg, r)
        for nm, (o, p0, v, ax, w, tl, zg, r) in sims.items():
            L_, Rr, S, A = [], [], [], []
            for f in FR:
                t = ((f - F0) / FPS) % 30.0
                sb, sk = (t - t_build) % 30.0, (t - t_break) % 30.0
                base_scale = r if nm != "hat" else 1.0
                q = Euler((0, 0, yw))
                alpha, sc_ = 1.0, (base_scale,) * 3
                pos = p0.copy()
                if sk < sb:  # broken (or gone)
                    if sk < 3.4:
                        tf = min(sk, tl)
                        pos = p0 + v * tf + Vector((0, 0, -0.5 * G * tf * tf))
                        if sk > tl:  # landed: slide to a stop
                            tau = min(sk - tl, 0.35)
                            vh = Vector((v.x, v.y, 0))
                            pos = pos + vh * (tau - tau * tau / 0.7)
                            pos.z = zg
                        rq = Euler((0, 0, yw)).to_quaternion() @ Quaternion(ax, w * min(sk, tl))
                        q = rq.to_euler()
                        if nm != "hat" and sk > tl:
                            sq = min(1.0, (sk - tl) / 0.15)
                            sc_ = (base_scale * (1 + 0.35 * sq), base_scale * (1 + 0.35 * sq), base_scale * (1 - 0.6 * sq))
                        alpha = 1.0 - ease((sk - 2.0) / 1.2)
                        if nm == "hat" and sk > 3.2:
                            sc_ = (0.0, 0.0, 0.0)
                    else:
                        sc_ = (0.0, 0.0, 0.0)
                else:  # built (or building)
                    if sb < 1.5:
                        win = {"base": (0.0, 0.45), "mid": (0.35, 0.8), "head": (0.7, 1.15), "hat": (1.05, 1.5)}[nm]
                        g = ease((sb - win[0]) / (win[1] - win[0]))
                        sc_ = (base_scale * g,) * 3 if nm != "hat" else ((1.0,) * 3 if g > 0 else (0.0,) * 3)
                        if nm == "hat":
                            pos = p0 + Vector((0, 0, 3.0 * (1 - g)))
                L_.append(pos)
                Rr.append(tuple(q))
                S.append(sc_)
                A.append(alpha)
            for i in range(3):
                anim(o, "location", i, FR, [p[i] for p in L_])
                anim(o, "rotation_euler", i, FR, unwrap([r_[i] for r_ in Rr]))
                anim(o, "scale", i, FR, [s_[i] for s_ in S])
            if nm != "hat":
                anim(o, "color", 3, FR, A)
        for j in range(6):  # the puff where it bursts, and a smaller one where it builds
            p0 = spot + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(1.0, 4.0)))
            po = obj(f"Life_ArenaSnowman_{'AB'[k]}_Puff{j}", PUFF, C, p0, msnow)
            puff_keys(po, p0, p0 + run * 2 + Vector((0, 0, 1.5)), p0 + run * rng.uniform(3, 6) + Vector((rng.uniform(-2, 2), rng.uniform(-2, 2), 2.0)), 0.8, rng.uniform(2.5, 4.0), 0.6, sec(t_break), 30, hold=True)
        for j in range(3):
            p0 = spot + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0.6))
            po = obj(f"Life_ArenaSnowman_{'AB'[k]}_Build{j}", PUFF, C, p0, msnow)
            puff_keys(po, p0, p0 + Vector((0, 0, 1.0)), p0 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 1.8)), 0.6, 2.0, 0.45, sec(t_build), 26, hold=True)
        root, parts = person(f"Life_ArenaSnowman_{'AB'[k]}_Runner", C, ((190, 52, 44), (52, 128, 132))[k], (60, 60, 70), ((52, 70, 110), (214, 166, 60))[k])
        t0, t1 = t_break - 40 / 24.0, t_break + 35 / 24.0

        def rfn(t, t0=t0, t1=t1, spot=spot, run=run, tb=t_break):
            tt = min(max(t * 30.0, t0), t1)
            return spot + run * 24.0 * (tt - tb), (0, 0, yaw_to(run))
        bake(root, rfn, step=1)
        visible(root, [(t0, t1)])
        walk_limbs(parts, 144, amp=0.8)
        side = Vector((-run.y, run.x, 0))
        camera(f"Look_W_Snowman{'AB'[k]}", spot + side * 26 * (1 if (side.dot(Vector((cam.x - spot.x, cam.y - spot.y, 0))) > 0) else -1) + Vector((0, 0, 7)), spot + Vector((0, 0, 3)), 40)
    camera("Look_W_ArenaSnowmen", (0.0, -215.0, 70.0), (0.0, 0.0, 0.0), 32)
    REPORT["W"] = (f"{len(spots)} snowmen on the arena's snow ({len(spots) - 2} standing; A breaks at 9 s and comes back at 27 s, "
                   f"B builds at 15 s and breaks at 24 s), spots {[(round(s.x), round(s.y)) for s in spots]}")


# ===================================================================================================================== run
PIECES = {"A": piece_A, "B": piece_B, "C": piece_C, "D": piece_D, "E": piece_E, "F": piece_F, "G": piece_G, "H": piece_H, "I": piece_I,
          "J": piece_J, "K": piece_K, "L": piece_L, "M": piece_M, "P": piece_P, "Q": piece_Q, "R": piece_R, "S": piece_S, "T": piece_T,
          "U": piece_U, "V": piece_V}  # W (the first arena snowmen) is superseded by snowman_kit.py ARENA (map3-6, his showroom pick)
CAMS = bpy.data.collections.get("Life_Cameras")
if CAMS is None:
    CAMS = bpy.data.collections.new("Life_Cameras")
    sc.collection.children.link(CAMS)
ERR = {}
for key, fn in PIECES.items():
    if ONLY and key not in ONLY:
        continue
    try:
        fn()
    except Exception as e:  # one piece failing must not stop the rest
        import traceback
        ERR[key] = traceback.format_exc()[-1500:]
result = {"report": REPORT, "errors": ERR}
