"""THE OLD QUARRY's LIFE, modelled and animated for the owner to check in his live Blender (map2-10, 2026-11-26).
Run after quarry_preview.py (studs, the derrick's swing, the golden light) and quarry_falls.py, on an open Quarry
build (headless or live): exec this file with LIFE_FROM = a build folder whose landmarks.json has "loose".

The life (owner 2026-11-26: "Yes, life models", on my list for the abandoned quarry): every piece blocky and small
like Map 1's life ("a bland model like everything else"), each in its own collection under "Life" (toggle to compare)
with a Look_* camera:
  (1 LIZARDS were here: removed, owner 2026-11-26 "this map doesn't need lizard ngl, remove it".)
  2 CHALK DUST puffs: a ring where a fighter lands, a trail where one is knocked sliding.
  3 MOSS TUFTS and tiny flowers in the floor's joints near the rim (static, ankle-low, under 0.42 studs).
  4 JACKDAWS wheeling round the derrick's mast head, two perched on the boom bobbing; a KESTREL hovering over the
    tumbled yard, now and then dropping and climbing back.
  5 OLD ROPES swinging from the derrick's boom (they swing with it) and torn canvas banners on poles, waving.
  6 The mossy cut blocks DRIFTING: each bobbing and turning slowly on its own (the build's merged ones are hidden).
  7 DRAGONFLIES darting and hovering over the flooded pit and the cliff lake.
  8 LEAVES blowing across the arena in gusts.
  9 BLOWN SAND: faint orange grains in gusts with calm between, at every height across the arena.
  10 TUMBLEWEEDS (his correction of the hay bales; his pick map2-15): one or two at a time on random lines at random
     times, the wicker ball (A) or the branching one (D), each in one of four motions at random, rolling the whole way
     (tumbleweed_kit.py). In the game: an effect, not a prop. The scene loops 64 s for them.
Every cycle repeats a whole number of times in the scene's loop, so nothing pops when it restarts. Never saves.
"""
import json
import math
import os
import random

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

SRC = globals().get("LIFE_FROM") or os.path.dirname(bpy.data.filepath)
DATA = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))
sc = bpy.context.scene
F0, LOOP, FPS = sc.frame_start, sc.frame_end - sc.frame_start + 1, sc.render.fps
SEC = FPS
rng = random.Random(2610)


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


MATS = {}


def mat(rgb, glow=0.0, alpha_obj=False):
    k = (rgb, glow, alpha_obj)
    if k in MATS:
        return MATS[k]
    m = bpy.data.materials.new(f"Life_{rgb[0]}_{rgb[1]}_{rgb[2]}{'_a' if alpha_obj else ''}")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(rgb)
    p.inputs["Roughness"].default_value = 0.85
    if glow:
        p.inputs["Emission Color"].default_value = lin(rgb)
        p.inputs["Emission Strength"].default_value = glow
    if alpha_obj:
        oi = m.node_tree.nodes.new("ShaderNodeObjectInfo")
        m.node_tree.links.new(oi.outputs["Alpha"], p.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            m.blend_method = "BLEND"
    MATS[k] = m
    return m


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


class Blocks:
    """A small block model: boxes with their own materials, made into one object."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def box(self, m, c, size, taper=1.0):
        if m not in self.mats:
            self.mats.append(m)
        mi = self.mats.index(m)
        sx, sy, sz = size
        vs = []
        for z in (-0.5, 0.5):
            t = taper if z > 0 else 1.0
            for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                vs.append(self.bm.verts.new((c[0] + x * sx * t, c[1] + y * sy * t, c[2] + z * sz)))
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
        o.location = loc
        if parent:
            o.parent = parent
        o.visible_shadow = False
        return o


def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def cyclic(o, interp=None):
    for fc in fcurves_of(o):
        if interp:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
        if not fc.modifiers:
            fc.modifiers.new("CYCLES")


def show_between(o, f_on, f_off):
    """Visible only from f_on to f_off (so an actor never slides back into place where you can see it)."""
    for fr, hide in ((F0, True), (f_on, False), (f_off, True)):
        o.hide_viewport = o.hide_render = hide
        o.keyframe_insert("hide_viewport", frame=fr)
        o.keyframe_insert("hide_render", frame=fr)


def wave(o, path, index, amp, cycles, phase=0.0, base=0.0, step=2):
    """A sine on one channel, a whole number of cycles per loop."""
    for fr in range(F0, F0 + LOOP + 1, step):
        v = base + amp * math.sin((fr - F0) / LOOP * cycles * math.tau + phase)
        if index is None:
            setattr(o, path, v)
            o.keyframe_insert(path, frame=fr)
        else:
            getattr(o, path)[index] = v
            o.keyframe_insert(path, index=index, frame=fr)


def camera(name, eye, look, lens=35):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens, cd.clip_end = lens, 20000
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, cd)
    if o.name not in LIFE.objects:
        LIFE.objects.link(o)
    o.location = Vector(eye)
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


LIFE = coll("Life")
INK, EYE = mat((28, 28, 34)), mat((250, 250, 240))


def fighter(name, col, shirt):
    """A block fighter for the demos (5 studs, Map 1's preview fighters)."""
    b = Blocks()
    skin, ink, top = mat((240, 200, 160)), mat((30, 32, 46)), mat(shirt)
    for size, off, m in (((0.95, 0.95, 2.0), (-0.5, 0, 1.0), ink), ((0.95, 0.95, 2.0), (0.5, 0, 1.0), ink), ((2.0, 1.0, 2.0), (0, 0, 3.0), top),
                         ((0.95, 0.95, 2.0), (-1.5, 0, 3.0), top), ((0.95, 0.95, 2.0), (1.5, 0, 3.0), top), ((1.25, 1.25, 1.25), (0, 0, 4.65), skin)):
        b.box(m, off, size)
    return b.make(name, col)


# --- 2 CHALK DUST -----------------------------------------------------------------------------------------------------
DU = coll("2_Dust", LIFE)
CHALK = mat((232, 226, 212), glow=0.15, alpha_obj=True)


def puff(name, col, m, keys):
    """keys: (frame, location, scale, alpha)."""
    b = Blocks()
    b.box(m, (0, 0, 0), (1.0, 1.0, 0.8), taper=0.7)
    o = b.make(name, col)
    for fr, loc, s, al in keys:
        o.location, o.scale, o.color = loc, (s, s, s), (1, 1, 1, al)
        o.keyframe_insert("location", frame=fr)
        o.keyframe_insert("scale", frame=fr)
        o.keyframe_insert("color", index=3, frame=fr)
    cyclic(o)
    return o


LAND = Vector((60.0, -70.0, 0.0))
jumper = fighter("Life_Jumper", DU, (60, 110, 200))
t_up, t_land = F0 + int(8.4 * SEC), F0 + int(9.4 * SEC)
for fr, z in ((F0, 0.0), (t_up, 0.0), ((t_up + t_land) // 2, 13.0), (t_land, 0.0), (F0 + LOOP, 0.0)):
    jumper.location = LAND + Vector((0, 0, z))
    jumper.keyframe_insert("location", frame=fr)
cyclic(jumper)
for k in range(10):  # the landing ring
    a = k / 10 * math.tau
    d = Vector((math.cos(a), math.sin(a), 0.0))
    puff(f"Life_DustLand{k}", DU, CHALK, ((F0, LAND, 0.1, 0.0), (t_land - 1, LAND, 0.1, 0.0), (t_land, LAND + d * 1.0 + Vector((0, 0, 0.4)), 0.7, 0.85),
                                           (t_land + int(0.9 * SEC), LAND + d * 6.5 + Vector((0, 0, 1.6)), 2.2, 0.0), (F0 + LOOP, LAND, 0.1, 0.0)))
SLIDE0, SLIDE1 = Vector((-20.0, 70.0, 0.0)), Vector((-52.0, 88.0, 0.0))
slider = fighter("Life_Slider", DU, (240, 196, 60))
t_s0, t_s1 = F0 + 12 * SEC, F0 + int(12.9 * SEC)
sd = (SLIDE1 - SLIDE0).normalized()
slider.rotation_euler = (0, -0.35, math.atan2(-sd.x, sd.y))
for fr, p in ((F0, SLIDE0), (t_s0, SLIDE0), (t_s1, SLIDE1), (F0 + LOOP, SLIDE1)):
    slider.location = p
    slider.keyframe_insert("location", frame=fr)
show_between(slider, t_s0 - SEC, t_s1 + int(1.5 * SEC))
for k in range(9):  # the slide's trail
    f_k = t_s0 + int((t_s1 - t_s0) * k / 8)
    p = SLIDE0.lerp(SLIDE1, k / 8)
    puff(f"Life_DustSlide{k}", DU, CHALK, ((F0, p, 0.1, 0.0), (f_k - 1, p, 0.1, 0.0), (f_k, p + Vector((0, 0, 0.3)), 0.8, 0.8),
                                            (f_k + int(1.0 * SEC), p + Vector((0, 0, 2.0)) - sd * 2.0, 2.4, 0.0), (F0 + LOOP, p, 0.1, 0.0)))
camera("Look_2_Dust", Vector((10.0, 10.0, 9.0)), (LAND + SLIDE0) / 2, 30)

# --- 3 MOSS TUFTS AND TINY FLOWERS IN THE JOINTS (the floor's own flag pattern, quarry.py arena_floor) -----------
JT = coll("3_JointMoss", LIFE)


def _hash(a, b, s):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


def owner(ci, cj, L=4.5):
    gi, gj = np.floor(ci / L), np.floor(cj / L)
    best, bid = np.full(np.shape(ci), 1e9), np.zeros(np.shape(ci))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            a, b = gi + di, gj + dj
            sx = (a + 0.5 + (_hash(a, b, 1) - 0.5) * 0.7) * L
            sz = (b + 0.5 + (_hash(a, b, 2) - 0.5) * 0.7) * L
            d = np.hypot(ci + 0.5 - sx, cj + 0.5 - sz) / (0.85 + 0.33 * _hash(a, b, 3))
            m = d < best
            best, bid = np.where(m, d, best), np.where(m, a * 7919.0 + b, bid)
    return bid


MOSS = [mat((126, 132, 76)), mat((152, 146, 80)), mat((92, 100, 64))]
PETAL = [mat((250, 248, 236)), mat((250, 214, 92)), mat((206, 170, 220))]
CORE = mat((240, 180, 60))
tufts = Blocks()
spots = 0
for i in range(-90, 90):
    for j in range(-90, 90):
        x, y = i * 2.0, j * 2.0
        r = math.hypot(x, y)
        if r < 135.0 or r > 176.0:
            continue
        here, right, up = owner(np.array(float(i)), np.array(float(j))), owner(np.array(float(i + 1)), np.array(float(j))), owner(np.array(float(i)), np.array(float(j + 1)))
        for other, (ex, ey) in ((right, (x + 2.0, y + 1.0)), (up, (x + 1.0, y + 2.0))):
            if other != here and rng.random() < 0.10 * (r - 135.0) / 41.0 + 0.02:
                for q in range(rng.randint(1, 3)):  # a cushion of moss blocks along the joint
                    s = rng.uniform(0.35, 0.6)
                    jx, jy = (0.0, rng.uniform(-0.8, 0.8)) if ex != x + 1.0 else (rng.uniform(-0.8, 0.8), 0.0)
                    tufts.box(rng.choice(MOSS), (ex + jx, ey + jy, 0.07 + s * 0.35), (s, s, s * 0.7))
                if rng.random() < 0.3:  # a tiny flower: four petal blocks and a centre, under 0.42 studs
                    pm = rng.choice(PETAL)
                    for dx, dy in ((0.14, 0), (-0.14, 0), (0, 0.14), (0, -0.14)):
                        tufts.box(pm, (ex + dx, ey + dy, 0.34), (0.14, 0.14, 0.07))
                    tufts.box(CORE, (ex, ey, 0.36), (0.1, 0.1, 0.07))
                    tufts.box(MOSS[0], (ex, ey, 0.17), (0.07, 0.07, 0.3))
                spots += 1
tufts.make("Life_JointMoss", JT)
camera("Look_3_JointMoss", Vector((150.0, -20.0, 4.5)), Vector((165.0, 10.0, 0.0)), 35)

# --- 4 JACKDAWS round the derrick, a KESTREL over the tumbled yard --------------------------------------------------
BD = coll("4_Birds", LIFE)
swing = bpy.data.objects.get("DerrickSwing")
MAST = Vector((560.0, 760.0, 410.0))
JD_BODY, JD_NAPE = mat((56, 58, 66)), mat((150, 152, 162))


def bird(name, body, wing, head, beak, s, parent=None, loc=(0, 0, 0)):
    b = Blocks()
    b.box(body, (0, 0, 0), (0.9 * s, 2.4 * s, 0.8 * s), taper=0.8).box(head, (0, 1.4 * s, 0.25 * s), (0.75 * s, 0.8 * s, 0.7 * s))
    b.box(beak, (0, 1.95 * s, 0.2 * s), (0.25 * s, 0.4 * s, 0.2 * s)).box(body, (0, -1.6 * s, 0.05 * s), (0.9 * s, 1.0 * s, 0.14 * s))
    b.box(EYE, (0.36 * s, 1.55 * s, 0.38 * s), (0.08 * s, 0.18 * s, 0.14 * s)).box(EYE, (-0.36 * s, 1.55 * s, 0.38 * s), (0.08 * s, 0.18 * s, 0.14 * s))
    o = b.make(name, BD, loc=loc, parent=parent)
    ws = []
    for sd_ in (-1, 1):
        wb = Blocks()
        wb.box(wing, (sd_ * 1.25 * s, 0.1 * s, 0), (2.5 * s, 1.2 * s, 0.14 * s)).box(INK, (sd_ * 2.3 * s, 0.0, 0), (0.6 * s, 1.0 * s, 0.15 * s))
        ws.append(wb.make(f"{name}_Wing", BD, loc=(sd_ * 0.4 * s, 0, 0.15 * s), parent=o))
    return o, ws


for k in range(6):  # wheeling round the mast head, flapping then gliding
    o, ws = bird(f"Life_Jackdaw{k}", JD_BODY, JD_BODY, JD_NAPE, INK, 2.4)
    r, h, dirn = rng.uniform(55, 100), rng.uniform(-30, 25), rng.choice((-1, 1))
    ph = k / 6 * math.tau
    turns = rng.choice((2, 3))
    for fr in range(F0, F0 + LOOP + 1, 4):
        a = dirn * (fr - F0) / LOOP * turns * math.tau + ph
        o.location = MAST + Vector((math.cos(a) * r, math.sin(a) * r * 0.85, h + 6 * math.sin(a * 2)))
        o.rotation_euler = (0, -dirn * 0.35, a + (0.0 if dirn > 0 else math.pi))
        o.keyframe_insert("location", frame=fr)
        o.keyframe_insert("rotation_euler", frame=fr)
    cyclic(o)
    for i, w in enumerate(ws):
        for fr in range(F0, F0 + LOOP + 1, 2):
            q = (fr - F0) / LOOP
            flap = 0.7 * math.sin(q * 64 * math.tau) if (q * 4 + k * 0.3) % 1.0 < 0.6 else 0.12
            w.rotation_euler = (0, (1 if i else -1) * flap, 0)
            w.keyframe_insert("rotation_euler", index=1, frame=fr)
        cyclic(w)
def boom_line():
    """Points on the derrick's real boom (its mesh, as posed now): f 0 at the foot, 1 at the tip; top or underside.
    The perched birds and the ropes were placed from an estimate of the boom and floated beside it (map2-13)."""
    o = bpy.data.objects.get("Map_Quarry_DerrickBoom_Crane_Derrick")
    if o is None:
        return None
    bpy.context.view_layer.update()
    V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    c = V.mean(0)
    a = np.linalg.svd(V - c)[2][0]
    sv = (V - c) @ a
    if (c + a * sv.max())[2] < (c + a * sv.min())[2]:  # the tip is the high end
        a, sv = -a, -sv
    lo, hi = sv.min(), sv.max()
    up = np.array([0.0, 0.0, 1.0]) - a * a[2]  # the boom's own "up": square to its axis, in the vertical plane
    up = up / np.linalg.norm(up)
    hv = (V - c) @ up  # its thickness across that (the mesh has corners only at its two ends)

    def at(f, top=True):
        q = c + a * (lo + f * (hi - lo)) + up * (hv.max() if top else hv.min())
        return Vector((q[0], q[1], q[2])), Vector((a[0], a[1], 0.0)).normalized()
    return at


BOOM = boom_line()
if swing and BOOM:  # two perched ON the boom, swinging with it, bobbing their heads
    for k, f in enumerate((0.45, 0.62)):
        p, ax = BOOM(f, top=True)
        o, ws = bird(f"Life_JackdawPerch{k}", JD_BODY, JD_BODY, JD_NAPE, INK, 2.4)
        mw = Matrix.Translation(p + Vector((0, 0, 1.0))) @ Matrix.Rotation(math.atan2(-ax.x, ax.y) + (math.pi if k else 0.0), 4, "Z")
        o.parent = swing
        o.matrix_parent_inverse = swing.matrix_world.inverted()
        o.matrix_world = mw
        base = o.rotation_euler[0]
        wave(o, "rotation_euler", 0, 0.18, 10, phase=k, base=base)
        cyclic(o)
KES = Vector((-620.0, 500.0, 105.0))
kb, kw = bird("Life_Kestrel", mat((176, 104, 58)), mat((150, 88, 52)), mat((140, 146, 160)), mat((240, 196, 70)), 2.8)
for fr in range(F0, F0 + LOOP + 1, 2):
    q = (fr - F0) / LOOP * 2.0 % 1.0  # two dives a loop
    drop = 18.0 * math.sin((q - 0.6) / 0.25 * math.pi) if 0.6 < q < 0.85 else 0.0
    kb.location = KES + Vector((2.0 * math.sin((fr - F0) / LOOP * 4 * math.tau), 0, -drop))
    kb.rotation_euler = (0.35, 0, -0.6)
    kb.keyframe_insert("location", frame=fr)
kb.keyframe_insert("rotation_euler", frame=F0)
cyclic(kb)
for i, w in enumerate(kw):  # hovering: fast shallow beats
    wave(w, "rotation_euler", 1, (1 if i else -1) * 0.45, 96, step=1)
    cyclic(w)
camera("Look_4_Jackdaws", Vector((160.0, 120.0, 30.0)), MAST, 35)
camera("Look_4b_Kestrel", KES + Vector((90.0, -160.0, -20.0)), KES, 40)

# --- 5 OLD ROPES and TORN BANNERS -------------------------------------------------------------------------------
RP = coll("5_RopesBanners", LIFE)
ROPE = mat((214, 186, 132))
if swing and BOOM:  # ropes hanging from the boom's underside
    for k, f in enumerate((0.35, 0.52, 0.7)):
        p, _ax = BOOM(f, top=False)
        p = p + Vector((0, 0, 0.6))
        prev = None
        for s_ in range(4):
            rb = Blocks()
            rb.box(ROPE, (0, 0, -4.0), (0.9, 0.9, 8.0))
            seg = rb.make(f"Life_Rope{k}_{s_}", RP)
            if prev is None:
                seg.parent = swing
                seg.matrix_parent_inverse = swing.matrix_world.inverted()
                seg.matrix_world = Matrix.Translation(p)
            else:
                seg.parent, seg.location = prev, (0, 0, -8.0)
            wave(seg, "rotation_euler", 0, 0.16 + 0.04 * s_, 4, phase=k + s_ * 0.6)
            wave(seg, "rotation_euler", 1, 0.08, 3, phase=k * 2 + s_)
            cyclic(seg)
            prev = seg
            if s_ == 3:
                eb = Blocks()
                eb.box(ROPE, (0, 0, -1.0), (1.6, 1.6, 2.0))
                eb.make(f"Life_RopeKnot{k}", RP, loc=(0, 0, -8.0), parent=seg)


def banner(name, base, h, colours):
    """A pole with a torn banner of four strips, each flapping on its own beat."""
    b = Blocks()
    b.box(mat((128, 98, 74)), (0, 0, h / 2), (0.9, 0.9, h))
    pole = b.make(name, RP, loc=base)
    prev = None
    for k in range(4):
        sb = Blocks()
        w = 2.6 - k * 0.3
        sb.box(mat(colours[k % 2]), (w / 2, 0, -2.4 - (0.6 if k % 2 else 0)), (w, 0.16, 4.8 - (1.2 if k == 3 else 0.0)))
        seg = sb.make(f"{name}_Strip{k}", RP, loc=(0.4, 0, h - 0.5) if prev is None else (2.6 - (k - 1) * 0.3, 0, 0), parent=pole if prev is None else prev)
        wave(seg, "rotation_euler", 2, 0.35 + 0.08 * k, 6, phase=-k * 0.9)
        cyclic(seg)
        prev = seg
    return pole


banner("Life_BannerRaftE", Vector((480.0, -170.0, 36.0)), 18.0, ((196, 86, 70), (214, 168, 72)))
banner("Life_BannerDerrick", Vector((500.0, 668.0, 51.0)), 22.0, ((84, 150, 148), (234, 224, 202)))
camera("Look_5_Ropes", Vector((330.0, 520.0, 120.0)), Vector((380.0, 700.0, 120.0)), 35)

# --- 6 THE DRIFTING BLOCKS ------------------------------------------------------------------------------------------
DR = coll("6_DriftingBlocks", LIFE)
for o in bpy.data.objects:
    if "_Loose_" in o.name:
        o.hide_viewport = o.hide_render = True
BLOCK = {"stone_rock": mat((206, 172, 128)), "stone_cut": mat((222, 204, 170)), "stone_deep": mat((170, 128, 104))}
for k, L in enumerate(DATA.get("loose", [])):
    s = L["s"]
    b = Blocks()
    b.box(BLOCK.get(L["key"], BLOCK["stone_rock"]), (0, 0, s * 0.4), (s * 1.3, s, s * 0.8)).box(MOSS[0], (0, 0, s * 0.8 + 0.2), (s * 0.9, s * 0.7, 0.8))
    o = b.make(f"Life_Block{k}", DR, loc=(L["x"], -L["z"], L["h"]))
    o.rotation_euler = (L["tilt"], 0, L["yaw"])
    wave(o, "location", 2, rng.uniform(2.5, 5.0), rng.choice((1, 2)), phase=rng.uniform(0, 6.3), base=L["h"], step=6)
    turns = rng.choice((-1, 1)) * 0.25
    o.keyframe_insert("rotation_euler", index=2, frame=F0)
    o.rotation_euler[2] = L["yaw"] + turns * math.tau
    o.keyframe_insert("rotation_euler", index=2, frame=F0 + LOOP)
    wave(o, "rotation_euler", 0, 0.05, 1, phase=k, base=L["tilt"], step=8)
    cyclic(o)
    for fc in fcurves_of(o):
        if fc.data_path == "rotation_euler" and fc.array_index == 2:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.modifiers[0].mode_after = "REPEAT_OFFSET"
camera("Look_6_Blocks", Vector((60.0, 160.0, 20.0)), Vector((90.0, 650.0, 110.0)), 35)

# --- 7 DRAGONFLIES over the lakes -------------------------------------------------------------------------------------
DF = coll("7_Dragonflies", LIFE)
DF_BODY, DF_WING = mat((52, 168, 186), glow=0.2), mat((214, 236, 244), glow=0.3)
for k, (centre, rad, zw) in enumerate([((-150.0, 1205.0), 60.0, 118.1)] * 4 + [((1180.0, 560.0), 28.0, 98.2)] * 3):
    b = Blocks()
    sc_ = 1.6
    b.box(DF_BODY, (0, 0, 0), (0.35 * sc_, 1.0 * sc_, 0.35 * sc_)).box(DF_BODY, (0, -1.4 * sc_, 0), (0.18 * sc_, 1.9 * sc_, 0.18 * sc_))
    b.box(INK, (0, 0.65 * sc_, 0.05), (0.5 * sc_, 0.35 * sc_, 0.35 * sc_))
    o = b.make(f"Life_Dragonfly{k}", DF)
    for sd_ in (-1, 1):
        for fy in (0.25, -0.2):
            wb = Blocks()
            wb.box(DF_WING, (sd_ * 1.1 * sc_, 0, 0), (2.0 * sc_, 0.45 * sc_, 0.05))
            w = wb.make(f"Life_Dragonfly{k}_Wing", DF, loc=(0, fy * sc_, 0.15 * sc_), parent=o)
            wave(w, "rotation_euler", 1, sd_ * 0.35, 120, phase=fy * 3, step=1)
            cyclic(w)
    stops, fr, cx, cy = [], F0, centre[0], centre[1]
    p = Vector((cx + rng.uniform(-rad, rad) * 0.6, cy + rng.uniform(-rad, rad) * 0.5, zw + rng.uniform(1.5, 4.0)))
    first = p.copy()
    while fr < F0 + LOOP - SEC:
        o.location = p
        o.keyframe_insert("location", frame=fr)
        fr += int(rng.uniform(0.6, 1.5) * SEC)  # hover
        o.keyframe_insert("location", frame=fr)
        q = Vector((cx + rng.uniform(-rad, rad) * 0.6, cy + rng.uniform(-rad, rad) * 0.5, zw + rng.uniform(1.5, 5.0)))
        d = q - p
        o.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
        o.keyframe_insert("rotation_euler", index=2, frame=fr)
        fr += max(3, int(d.length / 40.0 * SEC))  # a quick dart
        p = q
    o.location = first
    o.keyframe_insert("location", frame=F0 + LOOP)
    cyclic(o)
camera("Look_7_Dragonflies", Vector((-150.0, 1110.0, 132.0)), Vector((-150.0, 1205.0, 119.0)), 35)

# --- 8 LEAVES IN GUSTS across the arena ---------------------------------------------------------------------------------
LV = coll("8_Leaves", LIFE)
LEAF = [mat((132, 140, 70)), mat((176, 156, 70)), mat((150, 118, 60))]
for k in range(28):
    b = Blocks()
    b.box(rng.choice(LEAF), (0, 0, 0), (0.7, 0.45, 0.06))
    o = b.make(f"Life_Leaf{k}", LV)
    gust = rng.choice((0, 1, 2)) * LOOP // 3 + SEC  # three gusts a loop
    t0 = F0 + gust + rng.randint(0, int(1.2 * SEC))
    y0 = rng.uniform(-140, 140)
    start = Vector((-175.0, y0, rng.uniform(1.0, 8.0)))
    end = Vector((rng.uniform(40.0, 175.0), y0 + rng.uniform(-30, 30), rng.uniform(0.5, 10.0)))
    dur = int(rng.uniform(2.5, 3.8) * SEC)
    for fr, p, al in ((F0, start, 0.0), (t0, start, 0.0), (t0 + dur, end, 0.0)):
        o.location = p
        o.keyframe_insert("location", frame=fr)
    mid = start.lerp(end, 0.5) + Vector((0, 0, rng.uniform(3, 9)))
    o.location = mid
    o.keyframe_insert("location", frame=t0 + dur // 2)
    wave(o, "rotation_euler", 0, 2.5, rng.choice((6, 8, 10)), phase=k, step=3)
    wave(o, "rotation_euler", 1, 1.8, rng.choice((5, 7)), phase=k * 2, step=3)
    show_between(o, t0, t0 + dur)
camera("Look_8_Leaves", Vector((-60.0, -180.0, 14.0)), Vector((40.0, 0.0, 3.0)), 30)

# --- 9 BLOWN SAND (owner 2026-11-26: "sand particles flying across the screen subtly", then "make the desert particle
# more subtle, it feels like its too consistent, make it so its also higher too ... it should be almost everywhere"):
# it comes in GUSTS with calm between (three a loop, the middle one weaker), the grains faint (they fade in and out),
# at every height from the floor up to about 45 studs (most low, some high), across the arena and past its rim; low
# grains skip, high ones drift and sway. (In the game: a ParticleEmitter field that bursts in gusts, phones fewer.)
BS = coll("9_BlownSand", LIFE)
GRAIN = [mat((230, 162, 96), glow=0.2, alpha_obj=True), mat((244, 204, 150), glow=0.25, alpha_obj=True), mat((206, 140, 84), glow=0.15, alpha_obj=True)]
GUSTS = [(0.4, 4.4, 1.0), (6.2, 9.2, 0.55), (10.8, 14.8, 0.9)]  # seconds into the loop, strength
grains = 0
for k in range(130):
    g0, g1, strength = rng.choice(GUSTS)
    if rng.random() > strength:
        continue
    b = Blocks()
    hgt = 0.3 + 45.0 * rng.random() ** 1.7
    size = 0.13 + 0.2 * min(1.0, hgt / 40.0)
    b.box(rng.choice(GRAIN), (0, 0, 0), (size, size, size))
    o = b.make(f"Life_Sand{k}", BS)
    t0 = F0 + int((g0 + rng.uniform(0.0, 1.0)) * SEC)
    t1 = min(F0 + LOOP - 2, F0 + int((g1 - rng.uniform(0.0, 0.8)) * SEC))
    speed = rng.uniform(26.0, 40.0) * (1.1 if hgt > 10 else 1.0)
    x0, y0 = rng.uniform(-230.0, 150.0), rng.uniform(-200.0, 200.0)
    dist = speed * (t1 - t0) / SEC
    peak = rng.uniform(0.35, 0.7)
    o.color = (1, 1, 1, 0.0)
    o.location = (x0, y0, hgt)
    o.keyframe_insert("color", index=3, frame=F0)
    o.keyframe_insert("color", index=3, frame=t0)
    steps = 6
    for i in range(steps + 1):
        u = i / steps
        fr = t0 + u * (t1 - t0)
        lift = (0.9 * abs(math.sin(u * 5 * math.pi)) if hgt < 3 else 2.5 * math.sin(u * math.pi * 2 + k))
        o.location = (x0 + dist * u, y0 + 6.0 * math.sin(u * math.pi + k), hgt + lift)
        o.rotation_euler = (u * 8.0, u * 6.0, 0)
        o.keyframe_insert("location", frame=fr)
        o.keyframe_insert("rotation_euler", frame=fr)
    for fr, al in ((t0 + 0.25 * (t1 - t0), peak), (t0 + 0.75 * (t1 - t0), peak), (t1, 0.0), (F0 + LOOP, 0.0)):
        o.color = (1, 1, 1, al)
        o.keyframe_insert("color", index=3, frame=fr)
    grains += 1

# --- 10 TUMBLEWEEDS (owner 2026-11-26 "add haybale rolling in the arena", 2026-11-27 "by haybale i meant tumble weed"
# and "tumbleweed also should be like a vfx thing"; then "it should only be like 1-2 in random positions of the map and
# should appear randomly too, make it subtle but noticable most of the time", "it shouildnt just stop midway through its
# rolling"; HIS PICK from the options sheet (map2-15): "make it so it does 1-4 ALL randomly, also I like both A and D"):
# tumbleweed_kit.build_life: one or two at a time, each on its own random line across the floor at its own random time,
# model A (wicker ball) or D (branching) and motion 1-4 (steady roll, gusty bounds, wander, skip) at random, rolling the
# whole way from the west rim and off the east edge into the sky. The scene loops 64 s (four times the 16 s preview) so
# the random crossings don't come back every 16 s and all four motions show; every 16 s channel above repeats (repeat_base_loop). In the game an
# EFFECT spawned on each player's screen (no collision, not part of the map model).
import importlib  # noqa: E402
import sys as _sys  # noqa: E402

_SUITE = os.path.dirname(os.path.abspath(globals()["__file__"])) if globals().get("__file__") else os.path.normpath(os.path.join(SRC, "..", "..", "..", "suite"))
if _SUITE not in _sys.path:
    _sys.path.insert(0, _SUITE)
import tumbleweed_kit as TK  # noqa: E402

importlib.reload(TK)
TW = coll("10_Tumbleweeds", LIFE)
TW_LOOP = 4 * LOOP  # 64 s: about five crossings, so every motion shows
sc.frame_end = F0 + TW_LOOP - 1
TK.configure(sc, TW_LOOP)
repeated = TK.repeat_base_loop([o for o in LIFE.all_objects if o.users_collection[0] is not TW], LOOP)
tw_stats = TK.build_life(TW)
weeds = tw_stats["crossings"]
camera("Look_10_Tumbleweeds", Vector((-30.0, -200.0, 12.0)), Vector((0.0, 0.0, 1.0)), 30)

result = {"joint_spots": spots, "jackdaws": 8, "kestrel": 1, "ropes": 3 if swing else 0, "banners": 2,
          "blocks": len(DATA.get("loose", [])), "dragonflies": 7, "leaves": 28, "sand_grains": grains, "tumbleweeds": weeds, "tumbleweed_stats": tw_stats, "repeated_channels": repeated, "loop_frames": TW_LOOP}
