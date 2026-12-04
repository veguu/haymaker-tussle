"""THE SNOWY MAP's NEW ISLANDS COME ALIVE (m1, 2026-12-03): the six islands of sharp-3 (the ship in the iceberg, the frost fair, the whale's
bones, the hot spring, the ski jump, the ice carvers' bear), modelled and animated for the owner to check moving in his Blender.

    blender -b ../out/suite/harbour_n4/sharp.blend -P ../../../work/m1/make_preview.py      (runs this file, saves the preview)

Runs on a `--game` build (harbour.py ... --next --game): there the pieces that turn or swing are already meshes of their own,
Map_Harbour_Life_<Material>_<Piece> (the wheel, its 12 cabins and the bear's hoist block since m1; the flags since map3s-1), and their
pivots are in landmarks.json "swings". This file hangs them on keyed empties and adds the small life the new islands offer. It reuses
harbour_life.py's kit (people, birds, puffs, keys) by running that file with no piece chosen. Never saves.

The owner's rule for a life list (map3-3): "why not just do all of it": every piece is built, each SUBTLE, and he cuts what he does not
like once he sees it move. His rules for this map's life (Arena Maps.md): steady and smooth, never snapping; no SpotLight for a moving light;
steam is a fixed field; what must be seen from the floor is dark, strongly coloured or LIT, never pale.
  1 the great wheel turns (a third of a turn in the 30 s loop: once round in 90 s)
  2 its 12 cabins hang upright and sway a little
  3 skaters on the fair's rink (a couple holding hands, a child with its arms out, one who spins)
  4 steam off the three hot pools and out of the bath-house's lantern tower
  5 the bear's hoist block swings slowly on its rope
  6 the 15 new flags flutter (the fair's tents, the ski jump's lines, the start house)
  7 the new islands' lanterns breathe (a slow swell of their light); the carvers' fire baskets flicker
  8 a ski jumper: down the in-run, a flight, a landing and a glide out, twice a loop
  9 three carvers on the bear's scaffold, mallet and chisel, chips of ice
 10 bathers in the hot pools
 11 gulls wheeling round the ship's masts
Every cycle repeats a whole number of times in the 30 s loop, so nothing pops. The wheel's third of a turn per loop brings every spoke,
lantern and cabin colour onto its own kind (12 spokes, cabins coloured in fours), so the loop closes.
"""
import json
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

HERE = globals().get("HERE") or os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(globals().get("LIFE_FROM") or os.path.join(HERE, "..", "out", "suite", "harbour_n4"))
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, 720, 24
if "Map3_islands (painted)" not in bpy.data.collections:  # harbour_life.py looks it up (for its own cut-outs, not used here)
    bpy.data.collections.new("Map3_islands (painted)")


def _run(path, **kw):
    g = {"__name__": "harbour_life_kit", "__file__": path, **kw}
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), g)  # noqa: S102
    return g


K = _run(os.path.join(HERE, "harbour_life.py"), LIFE_FROM=SRC, LIFE_ONLY="-")  # the kit, no piece of the old life built
mat, Blocks, obj, empty, anim, fngen, bake, visible = K["mat"], K["Blocks"], K["obj"], K["empty"], K["anim"], K["fngen"], K["bake"], K["visible"]
frames_every, sec, yaw_to, person, puff_keys, bird, circling, camera = (K[n] for n in ("frames_every", "sec", "yaw_to", "person", "puff_keys", "bird", "circling", "camera"))
look_from_arena, Isle, coll, halo_mat, ease = K["look_from_arena"], K["Isle"], K["coll"], K["halo_mat"], K["ease"]
PUFF, CUBE, BALL, INK = K["PUFF"], K["CUBE"], K["BALL"], K["INK"]
F0, LOOP, FPS, TAU, WIND = K["F0"], K["LOOP"], K["FPS"], K["TAU"], K["WIND"]
DATA = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))
LA = DATA["life"]
SW = {s["piece"]: s for s in DATA["swings"]}
NEW = ("Iceberg", "Fair", "Whale", "Spring", "Jump", "Bear")
REPORT = {}


def V(p):
    return Vector(p)


def pieces(piece):
    """The map's own meshes of one moving piece (one a material)."""
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_Harbour_Life_") and o.name.split(".")[0].split("_")[4] == piece]


def hang(objs, mover, rest):
    """Parents the map's meshes to a keyed empty whose world matrix at rest is `rest`: they stay where they are until it moves."""
    inv = rest.inverted()
    for o in objs:
        o.parent = mover
        o.matrix_parent_inverse = inv
    return len(objs)


def pivot(name, C, M, parent=None, parent_rest=None):
    """A still frame at M and a keyed child at its origin (identity at rest): what moves turns about M's own axes. Under a moving
    parent the frame is placed by the parent's REST matrix (a new object's matrix_world is not up to date yet)."""
    fr = empty(name + "Frame", C)
    fr.matrix_world = M
    if parent is not None:
        fr.parent = parent
        fr.matrix_parent_inverse = Matrix()
        fr.matrix_basis = parent_rest.inverted() @ M
    mv = empty(name, C, parent=fr)
    return fr, mv


def rim_eye(target, out=168.0, up=7.0):
    """A fighter standing at the floor's edge, looking at `target`."""
    t = V(target)
    d = Vector((t.x, t.y, 0.0)).normalized()
    return d * out + Vector((0, 0, up))


# ===================================================================================================================== 1, 2
def piece_wheel():
    C = coll("N1_Wheel")
    Mw = Matrix(SW["Wheel"]["m"])
    n = 0
    for nm in ("Wheel", "WheelGlow"):  # the wheel, and its rim lanterns (neon in the game: a mesh of their own), turned alike
        _fr, rot = pivot(f"Life_{nm}", C, Mw)
        n += hang(pieces(nm), rot, Mw)
        anim(rot, "rotation_euler", 1, [F0, F0 + LOOP], [0.0, -TAU / 3])  # a third of a turn a loop, steady
    # each cabin its own node (the game's pivots carry one map mesh each, no moving parent): its pin goes round the axle with the
    # wheel and it hangs upright, so only its place changes; the keys run on to the loop's end (the same picture: cabins in fours)
    cab = 0
    fr_ = list(range(F0, F0 + LOOP + 1, 2))
    for k in range(SW["Wheel"]["spokes"]):
        Mc = Matrix(SW[f"Cabin{k}"]["m"])
        _f, pin = pivot(f"Life_Cabin{k}", C, Mc)
        p0 = (Mw.inverted() @ Mc).translation
        offs = [Matrix.Rotation(-TAU / 3 * (f - F0) / LOOP, 3, "Y") @ p0 - p0 for f in fr_]
        for i in range(3):
            anim(pin, "location", i, fr_, [o[i] for o in offs])
        fngen(pin, "rotation_euler", 1, 0.035, 8, (k % 4) * TAU / 4, base=0.0)  # a little sway (phases in fours: the loop closes)
        cab += hang(pieces(f"Cabin{k}"), pin, Mc)
    w = Mw.translation
    look_from_arena("Look_1_Wheel", w, 150, 10, 35)
    camera("Look_FromTheRim_Fair", rim_eye(w), w, 35)
    REPORT["1-2"] = f"the wheel ({n} meshes) turns a third of a turn a loop (90 s a turn, the rim 3.5 studs a second); 12 cabins ({cab} meshes) hang upright, swaying 2 degrees"


# ===================================================================================================================== 3
def skater(name, C, coat, hat, s=1.0):
    root, parts = person(name, C, coat, (52, 56, 70), hat, s=s)
    for sd in (-1, 1):  # blades under the boots
        b = Blocks()
        b.box(mat((206, 214, 226), rough=0.3), (0, 0.15 * s, -0.05 * s), (0.18 * s, 1.5 * s, 0.25 * s))
        b.make(f"{name}_Blade{'LR'[sd > 0]}", C, loc=(0, 0, -1.95 * s), parent=parts["leg" + "LR"[sd > 0]])
    return root, parts


def piece_skaters():
    C = coll("N3_Skaters")
    rng = random.Random(4103)
    rk = LA["rink"][0]
    c = V(rk["p"]) + Vector((0, 0, 0.13))  # the record is the ice's top; the blades reach 0.13 under the boots
    M = Isle("Fair").M
    ex, ey = M.col[0].xyz.normalized(), M.col[1].xyz.normalized()
    a0, b0 = rk["rx"], rk["rz"]

    def on(q, th):
        return c + ex * (a0 * q * math.cos(th)) + ey * (b0 * q * math.sin(th))

    def glide(q, laps, ph, lean=-0.13, pitch=-0.16, bob=0.12, strides=24):
        def fn(t):
            th = TAU * (laps * t + ph)
            p = on(q, th)
            d = ex * (-a0 * q * math.sin(th)) + ey * (b0 * q * math.cos(th))
            return p + Vector((0, 0, bob * math.sin(t * strides * TAU * 2))), (pitch, lean, yaw_to(d))
        return fn

    def stride(parts, n, amp=0.24, ph=0.0, arms=0.3):
        fngen(parts["legL"], "rotation_euler", 1, amp, n, ph, base=0.08)
        fngen(parts["legR"], "rotation_euler", 1, amp, n, ph + math.pi, base=-0.08)
        if arms:
            fngen(parts["armL"], "rotation_euler", 0, arms, n, ph, base=0.0)
            fngen(parts["armR"], "rotation_euler", 0, arms, n, ph + math.pi, base=0.0)

    # a lone skater and a slower one
    for k, (q, ph, coat, hat) in enumerate(((0.70, 0.0, (176, 52, 44), (240, 240, 236)), (0.56, 0.55, (52, 128, 132), (214, 166, 60)))):
        root, parts = skater(f"Life_Skater{k}", C, coat, hat)
        bake(root, glide(q, 1, ph), step=2)
        stride(parts, 24 - 4 * k, ph=rng.uniform(0, TAU))
    # the couple, hand in hand (the inner one on the left of the outer as they go round)
    ph = 0.3
    for k, (q, coat, hat, arm, ry) in enumerate(((0.80, (52, 70, 110), (176, 52, 44), "armR", -0.22), (0.91, (214, 166, 60), (52, 70, 110), "armL", 0.22))):
        root, parts = skater(f"Life_SkaterPair{k}", C, coat, hat)
        bake(root, glide(q, 1, ph, lean=-0.11), step=2)
        stride(parts, 20, ph=0.4, arms=0.0)
        parts[arm].rotation_euler = (0.15, ry, 0.0)
        other = "armL" if arm == "armR" else "armR"
        fngen(parts[other], "rotation_euler", 0, 0.25, 20, 0.4, base=0.0)
    # a child with its arms out, a little wobbly
    root, parts = skater("Life_SkaterChild", C, (110, 60, 90), (240, 196, 70), s=0.62)
    bake(root, glide(0.40, 1, 0.8, lean=-0.08, pitch=-0.05, bob=0.08), step=2)
    stride(parts, 15, amp=0.16, arms=0.0)
    parts["armL"].rotation_euler = (0.0, 1.05, 0.0)
    parts["armR"].rotation_euler = (0.0, -1.05, 0.0)
    fngen(parts["armL"], "rotation_euler", 1, 0.18, 9, 0.0)
    fngen(parts["armR"], "rotation_euler", 1, 0.18, 9, 1.3)
    fngen(root, "rotation_euler", 1, 0.07, 10, 0.5)
    # one in the middle: a slow circle, and a spin (four turns, eased) once a loop, arms pulled in for it
    root, parts = skater("Life_SkaterSpin", C, (240, 240, 236), (176, 52, 44))
    t0, t1 = 11.0 / 30.0, 14.0 / 30.0
    cc = c + ex * 4.0

    def spin(t):
        th = TAU * t
        p = cc + ex * (5.5 * math.cos(th)) + ey * (5.5 * math.sin(th))
        y = th + math.pi / 2 + 4 * TAU * ease((t - t0) / (t1 - t0))
        return p, (-0.06, -0.06, yaw_to(ex * math.cos(y) + ey * math.sin(y)))
    bake(root, spin, step=1)
    fr = [F0, sec(10.2), sec(11.0), sec(14.0), sec(14.8), F0 + LOOP]
    anim(parts["armL"], "rotation_euler", 1, fr, [0.85, 0.85, 0.15, 0.15, 0.85, 0.85], interp="BEZIER")
    anim(parts["armR"], "rotation_euler", 1, fr, [-0.85, -0.85, -0.15, -0.15, -0.85, -0.85], interp="BEZIER")
    fngen(parts["legL"], "rotation_euler", 1, 0.12, 6, 0.0, base=0.06)
    look_from_arena("Look_3_Skaters", c + Vector((0, 0, 2)), 70, 26, 35)
    REPORT["3"] = "6 skaters on the rink: two alone, a couple hand in hand, a child with its arms out, one who spins at 11 s; one lap a loop each (4 to 6 studs a second)"


def soft_mat(rgb, name):
    """A puff with no rim: white light-catching body, clear toward its edge (Layer Weight facing), times the object's alpha."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    df = nt.nodes.new("ShaderNodeBsdfPrincipled")
    df.inputs["Base Color"].default_value = tuple((v / 255.0) ** 2.2 for v in rgb) + (1.0,)
    df.inputs["Roughness"].default_value = 1.0
    df.inputs["Emission Color"].default_value = tuple((v / 255.0) ** 2.2 for v in rgb) + (1.0,)
    df.inputs["Emission Strength"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.8
    nt.links.new(inv.outputs[0], pw.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(oi.outputs["Alpha"], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(df.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        m.blend_method = "BLEND"
    return m


# ===================================================================================================================== 4
def piece_steam():
    C = coll("N4_Steam")
    rng = random.Random(4104)
    M = Isle("Spring").M
    ex, ey = M.col[0].xyz.normalized(), M.col[1].xyz.normalized()
    m_pool, m_tower = soft_mat((248, 250, 253), "Life_SteamSoft"), soft_mat((240, 244, 250), "Life_SteamSoftTower")
    n = 0
    for i, st in enumerate(LA["steam"]):
        p, rx, rz = V(st["p"]), st["rx"], st["rz"]
        pool = rx > 8
        cnt = 12 if pool else 6
        for k in range(cnt):
            P = rng.choice((96, 120, 144)) if pool else 120
            f0 = F0 + int(k * P / cnt) + rng.randrange(0, 12)
            if pool:
                a, r = rng.uniform(0, TAU), math.sqrt(rng.uniform(0.04, 0.7))
                p0 = p + ex * (math.cos(a) * rx * r) + ey * (math.sin(a) * rz * r) + Vector((0, 0, -0.5))
                rise, drift, s0, s1, al = rng.uniform(10, 15), rng.uniform(4, 7), rng.uniform(1.4, 2.0), rng.uniform(5.5, 7.5), 0.55
            else:
                p0 = p + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1, 1), 0))
                rise, drift, s0, s1, al = rng.uniform(17, 22), rng.uniform(6, 9), 1.6, rng.uniform(6.0, 7.5), 0.7
            curl = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 1.4
            p1 = p0 + WIND * drift + Vector((0, 0, rise)) + curl * 2
            pm = p0 + WIND * drift * 0.3 + Vector((0, 0, rise * 0.55)) + curl
            o = obj(f"Life_Steam{i}_{k}", BALL, C, p0, m_pool if pool else m_tower)
            o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
            puff_keys(o, p0, pm, p1, s0, s1, al, f0, P)
            n += 1
    sp = Isle("Spring")
    look_from_arena("Look_4_Steam", sp.c + Vector((0, 0, sp.top + 25)), 140, 25, 35)
    camera("Look_FromTheRim_Spring", rim_eye(sp.c), sp.c + Vector((0, 0, sp.top + 30)), 35)
    REPORT["4"] = f"steam off 3 pools and the bath-house's lantern tower: {n} puffs (each 4 to 6 s, thin: alpha 0.3, the tower's 0.42)"


# ===================================================================================================================== 5
def piece_block():
    C = coll("N5_Block")
    Mb = Matrix(SW["BearBlock"]["m"])
    _f, mv = pivot("Life_BearBlock", C, Mb)
    n = hang(pieces("BearBlock"), mv, Mb)
    fngen(mv, "rotation_euler", 0, 0.065, 4, 0.0, base=0.0)
    fngen(mv, "rotation_euler", 1, 0.04, 3, 1.1, base=0.0)
    look_from_arena("Look_5_HoistBlock", Mb.translation - Vector((0, 0, 30)), 110, 0, 35)
    REPORT["5"] = f"the bear's hoist block ({n} meshes) swings on its 44-stud rope: 3.7 degrees each way, 7.5 s, a slower sway across"


# ===================================================================================================================== 6
def piece_flags():
    C = coll("N6_Flags")
    rng = random.Random(4106)
    n = 0
    for s in DATA["swings"]:
        if s["kind"] != "flag" or int(s["piece"][4:]) < 7:
            continue
        M = Matrix(s["m"])
        _f, mv = pivot(f"Life_{s['piece']}", C, M)
        if hang(pieces(s["piece"]), mv, M):
            n += 1
        fngen(mv, "rotation_euler", 2, 0.32 if s.get("tall") else 0.22, rng.choice((48, 60, 72)), rng.uniform(0, TAU), base=0.0)
        fngen(mv, "rotation_euler", 2, 0.12, rng.choice((7, 9)), rng.uniform(0, TAU))
    jp = Isle("Jump")
    look_from_arena("Look_6_FlagsJump", jp.c + Vector((0, 0, jp.top + 40)), 190, 10, 35)
    camera("Look_FromTheRim_Jump", rim_eye(jp.c), jp.c + Vector((0, 0, jp.top + 60)), 35)
    REPORT["6"] = f"{n} new flags flutter (the old flags' own beat: quick flutter, a slow swing)"


# ===================================================================================================================== 7
def piece_lanterns():
    C = coll("N7_Lanterns")
    rng = random.Random(4107)
    warm, fire = halo_mat((255, 206, 128), 1.6), halo_mat((255, 150, 60), 2.4)
    n = 0
    for k, l in enumerate(x for x in LA["lamp"] if x.get("reg") in NEW):
        o = obj(f"Life_LanternGlow{k}", BALL, C, V(l["p"]), warm)
        o.scale = (2.7, 2.7, 3.0)
        o.color[3] = 0.25
        fngen(o, "color", 3, 0.15, rng.choice((4, 5, 6)), rng.uniform(0, TAU), base=0.25)
        n += 1
    bear = Isle("Bear")
    for k, (u, v) in enumerate(((-38.0, -34.0), (26.0, -36.0), (-64.0, 8.0))):
        o = obj(f"Life_FireGlow{k}", BALL, C, bear.M @ Vector((u, v, bear.surf(u, v) + 8.8)), fire)
        o.scale = (4.8, 4.8, 5.6)
        fr = frames_every(3)
        v_, vals = 0.5, []
        for _f in fr[:-1]:
            v_ = 0.6 * v_ + 0.4 * rng.uniform(0.3, 0.8)
            vals.append(v_)
        vals.append(vals[0])
        anim(o, "color", 3, fr, vals)
    wh = Isle("Whale")
    look_from_arena("Look_7_LanternsWhale", wh.c + Vector((0, 0, wh.top + 20)), 120, 15, 35)
    camera("Look_FromTheRim_Whale", rim_eye(wh.c), wh.c + Vector((0, 0, wh.top + 25)), 35)
    REPORT["7"] = f"{n} lanterns on the new islands breathe (a swell every 5 to 7.5 s), 3 fire baskets flicker"


# ===================================================================================================================== 8
def piece_jumper():
    C = coll("N8_Jumper")
    I = Isle("Jump")
    g, v0 = I.surf(0.0, 20.0), -14.0
    run = [(74.0, 142.4), (58.0, 112.0), (38.0, 80.0), (20.0, 60.0), (6.0, 53.0), (-4.0, 52.0)]  # from the start house door (its walls end at u 76)
    prof = [(-6.0, 44.0), (-20.0, 38.0), (-40.0, 22.0), (-62.0, 8.0), (-84.0, 1.5)]
    pin = [Vector((u, v0, g + h + 0.55)) for u, h in run]
    L = [0.0]
    for a, b in zip(pin, pin[1:]):
        L.append(L[-1] + (b - a).length)

    def along(s):
        s = min(max(s, 0.0), L[-1])
        for i in range(len(pin) - 1):
            if s <= L[i + 1]:
                return pin[i].lerp(pin[i + 1], (s - L[i]) / max(1e-6, L[i + 1] - L[i]))
        return pin[-1]

    def hill(u):
        if u >= prof[0][0]:
            h = prof[0][1]
        elif u <= prof[-1][0]:
            return I.surf(u, v0) + 0.1
        else:
            for (ua, ha), (ub, hb) in zip(prof, prof[1:]):
                if ub <= u <= ua:
                    h = ha + (hb - ha) * (u - ua) / (ub - ua)
                    break
        return I.surf(u, v0) + h - 0.45

    u_land, u_end = -46.0, -95.0
    z0, z1 = pin[-1].z, hill(u_land)
    T_IN, T_FLY, T_OUT = (1.5, 6.5), (6.5, 7.9), (7.9, 11.0)

    def local(t):
        """(point, pitch, pose) in the island's frame, t in seconds of a 15 s jump."""
        if t < T_IN[1]:
            q = max(0.0, (t - T_IN[0]) / (T_IN[1] - T_IN[0]))
            s = L[-1] * q ** 1.7
            p, p2 = along(s), along(s + 1.0)
            return p, math.atan2(p2.z - p.z, max(1e-6, (p.xy - p2.xy).length)), 0
        if t < T_FLY[1]:
            q = (t - T_FLY[0]) / (T_FLY[1] - T_FLY[0])
            u = -4.0 + (u_land + 4.0) * q
            return Vector((u, v0, z0 + (z1 - z0) * q * q)), -0.35 * q, 1
        q = min(1.0, (t - T_OUT[0]) / (T_OUT[1] - T_OUT[0]))
        u = u_land + (u_end - u_land) * (1 - (1 - q) ** 2)
        return Vector((u, v0, hill(u))), math.atan2(hill(u - 1.0) - hill(u), 1.0) * 0.6, 2

    root, parts = person("Life_SkiJumper", C, (176, 52, 44), (52, 56, 70), (240, 240, 236), s=0.9)
    skis = []
    for sd in (-1, 1):
        b = Blocks()
        b.box(mat((52, 70, 110)), (0, 1.2, 0), (0.42, 6.4, 0.2))
        skis.append(b.make(f"Life_SkiJumper_Ski{'LR'[sd > 0]}", C, loc=(sd * 0.45, 0, 0.05), parent=root))
    fwd = I.M.to_3x3() @ Vector((-1.0, 0.0, 0.0))
    yaw = yaw_to(fwd)

    def fn(t):
        tt = (t * 30.0) % 15.0
        p, pitch, _pose = local(tt)
        crouch = -0.55 if tt < T_IN[1] else (-0.95 if tt < T_FLY[1] else -0.25 * (1 - min(1.0, (tt - T_OUT[0]) / 2.0)))
        return I.M @ p, (0.4 * pitch + 0.7 * crouch, 0.0, yaw)  # the slope tips the skis, the body keeps most of its crouch
    bake(root, fn, step=1)
    # pitch along the slope goes into the skis (the body keeps its crouch), V in the air, arms back in the air, up at the end
    fr = [F0 + round(x * FPS) for x in (0.0, 6.4, 6.7, 7.8, 8.0, 15.0, 21.4, 21.7, 22.8, 23.0, 30.0)]
    for i, ski in enumerate(skis):
        sd = -1 if i == 0 else 1
        anim(ski, "rotation_euler", 2, fr, [0, 0, sd * 0.28, sd * 0.28, 0, 0, 0, sd * 0.28, sd * 0.28, 0, 0], interp="BEZIER")
    arm_fr = [F0 + round(x * FPS) for x in (0.0, 6.4, 6.7, 7.8, 8.2, 11.2, 11.6, 12.3, 15.0, 21.4, 21.7, 22.8, 23.2, 26.2, 26.6, 27.3, 30.0)]
    up = [-0.4, -0.4, -0.9, -0.9, -0.2, -0.2, 2.8, 2.8, -0.4, -0.4, -0.9, -0.9, -0.2, -0.2, 2.8, 2.8, -0.4]
    for k in ("armL", "armR"):
        anim(parts[k], "rotation_euler", 0, arm_fr, up, interp="BEZIER")
    _hide_spans(root, [(0.0, 1.5), (12.5, 16.5), (27.5, 30.0)])
    look_from_arena("Look_8_SkiJumper", I.M @ Vector((10.0, v0, g + 60.0)), 230, 10, 30)
    camera("Look_8_SkiJumperClose", I.M @ Vector((-6.0, v0 - 130.0, g + 70.0)), I.M @ Vector((-6.0, v0, g + 55.0)), 26)
    REPORT["8"] = f"a ski jumper twice a loop: the in-run ({L[-1]:.0f} studs, 5 s, to about 45 studs a second), a 1.4 s flight, a glide out, arms up"


def _hide_spans(o, spans):
    """Hidden inside the spans (seconds), shown between them, with its children."""
    def hidden(t):
        return 1.0 if any(a <= t < b for a, b in spans) else 0.0
    marks = sorted({0.0} | {x for s_ in spans for x in s_ if x < LOOP / FPS})
    fr = [F0 + round(x * FPS) for x in marks] + [F0 + LOOP]
    vals = [hidden(x) for x in marks] + [hidden(0.0)]
    for ob in [o] + list(o.children_recursive):
        for path in ("hide_viewport", "hide_render"):
            anim(ob, path, None, fr, vals, interp="CONSTANT")


# ===================================================================================================================== 9
def piece_carvers():
    C = coll("N9_Carvers")
    rng = random.Random(4109)
    m = Matrix(SW["BearBlock"]["m"]) @ Matrix.Translation((-61.0, 13.5, -117.6))  # the bear's own frame (harbour_more.bear_isle)
    yaw = yaw_to(m.to_3x3() @ Vector((-1.0, 0.0, 0.0)))
    chip = mat((214, 236, 250), alpha=True)
    mallet, wood = mat((120, 84, 52)), mat((92, 64, 40))
    for k, (h, y, coat) in enumerate(((34.0, -8.0, (176, 52, 44)), (51.0, 7.0, (52, 70, 110)), (68.0, 12.0, (214, 166, 60)))):  # clear of the paw at its chest
        root, parts = person(f"Life_Carver{k}", C, coat, (60, 60, 70), (240, 240, 236))
        root.matrix_world = m @ Matrix.Translation((31.9, y, h + 0.9))
        root.rotation_euler = (0, 0, yaw)
        b = Blocks()
        b.box(wood, (0, 0, -2.4), (0.25, 0.25, 1.6)).box(mallet, (0, 0, -3.3), (1.1, 0.7, 0.7))
        b.make(f"Life_Carver{k}_Mallet", C, parent=parts["armR"])
        b = Blocks()
        b.box(mat((150, 156, 168), rough=0.3), (0, 0, -3.9), (0.2, 0.2, 3.8))  # a long chisel, on from the hand to the ice
        b.make(f"Life_Carver{k}_Chisel", C, parent=parts["armL"])
        parts["armL"].rotation_euler = (1.25, 0, -0.25)
        P = (30, 36, 40)[k]  # a strike every 1.25 to 1.67 s (each divides the 720-frame loop)
        f0 = F0 + rng.randrange(0, P)
        fr = [f0, f0 + P * 6 // 10, f0 + P * 8 // 10, f0 + P]
        anim(parts["armR"], "rotation_euler", 0, fr, [1.1, 2.6, 2.6, 1.1], interp="BEZIER")
        fngen(root, "rotation_euler", 1, 0.03, 6, rng.uniform(0, TAU), base=0.0)
        hit = m @ Vector((26.4, y - 0.6, h + 0.9 + 4.4))
        o = obj(f"Life_Carver{k}_Chips", PUFF, C, hit, chip)
        puff_keys(o, hit, hit + Vector((0, 0, 0.8)) + (m.to_3x3() @ Vector((0.8, 0, 0))), hit + Vector((0, 0, 1.4)) + (m.to_3x3() @ Vector((1.6, 0, 0))), 0.25, 0.9, 0.7, f0 + P * 8 // 10, P)
    camera("Look_9_Carvers", m @ Vector((88.0, -62.0, 64.0)), m @ Vector((28.0, 0.0, 52.0)), 35)
    camera("Look_FromTheRim_Bear", rim_eye(m.translation), m @ Vector((0.0, 0.0, 70.0)), 35)
    REPORT["9"] = "3 carvers on the bear's scaffold (floors 2, 3 and 4), mallet and chisel, a puff of ice chips at each strike"


# ===================================================================================================================== 10
def piece_bathers():
    C = coll("N10_Bathers")
    rng = random.Random(4110)
    I = Isle("Spring")
    pools = ((4.0, 10.0, 20.0, 26.0, 17.0), (-16.0, -22.0, 11.5, 22.0, 15.0), (18.0, -42.0, 4.5, 24.0, 13.0))
    seats = ((2, 1.95, (236, 196, 160), True), (2, 2.6, (226, 180, 146), False), (1, 2.2, (240, 206, 172), False), (1, 4.4, (214, 170, 136), True))
    for k, (pi, a, skin, towel) in enumerate(seats):
        u, v, h, ru, rv = pools[pi]
        y = I.surf(u, v)
        q = Vector((u + math.cos(a) * ru * 0.55, v + math.sin(a) * rv * 0.55, y + h - 1.6))  # well inside the ring of stones
        ctr = I.M @ Vector((u, v, y + h - 1.6))
        root, parts = person(f"Life_Bather{k}", C, skin, (52, 70, 110), (96, 64, 44), skin=skin, seated=True)
        p = I.M @ q - Vector((0, 0, 2.9))
        root.location = p
        root.rotation_euler = (0, 0, yaw_to(ctr - p))
        for arm in ("armL", "armR"):
            parts[arm].rotation_euler = (-0.5, 0, 0)
        if towel:
            b = Blocks()
            b.box(mat((246, 246, 246)), (0, 0, 6.05), (1.4, 1.4, 0.5))
            b.make(f"Life_Bather{k}_Towel", C, parent=root)
        fngen(root, "location", 2, 0.18, rng.choice((3, 4, 5)), rng.uniform(0, TAU))
        fngen(root, "rotation_euler", 2, 0.35, rng.choice((2, 3)), rng.uniform(0, TAU))
    look_from_arena("Look_10_Bathers", I.M @ Vector((10.0, -36.0, I.surf(10, -36) + 8.0)), 60, 18, 35)
    REPORT["10"] = "4 bathers in the two lower pools, bobbing, looking round, two with a towel on the head"


# ===================================================================================================================== 11
def piece_gulls():
    C = coll("N11_Gulls")
    rng = random.Random(4111)
    tops = sorted((V(l["p"]) for l in LA["lamp"] if l.get("reg") == "Iceberg"), key=lambda p: -p.z)[:3]
    c = sum(tops, Vector()) / 3.0
    body, wing, beak = mat((240, 242, 246)), mat((172, 180, 194)), mat((240, 196, 70))
    for k, (r, h, turns) in enumerate(((24.0, 4.0, 2), (33.0, 14.0, 2), (42.0, 24.0, 1))):
        o, ws = bird(f"Life_ShipGull{k}", C, body, wing, body, beak, 1.5)
        circling(o, ws, Vector((c.x, c.y, 0.0)), r, c.z + h, turns, (1, -1, 1)[k], k * 2.1, 0.26, rng)
    look_from_arena("Look_11_ShipGulls", c + Vector((0, 0, 4)), 170, 5, 35)
    camera("Look_FromTheRim_Iceberg", rim_eye(c), c - Vector((0, 0, 40)), 35)
    REPORT["11"] = "3 gulls wheel round the ship's masts (1 to 2 rounds a loop, mostly gliding)"


PIECES = {"1": piece_wheel, "3": piece_skaters, "4": piece_steam, "5": piece_block, "6": piece_flags, "7": piece_lanterns,
          "8": piece_jumper, "9": piece_carvers, "10": piece_bathers, "11": piece_gulls}
ERR = {}
for key, fn in PIECES.items():
    try:
        fn()
    except Exception:  # one piece failing must not stop the rest
        import traceback

        ERR[key] = traceback.format_exc()[-1500:]
sc.frame_set(F0)
result = {"report": REPORT, "errors": ERR}
