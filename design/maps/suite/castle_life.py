"""MAP 4's LIFE (map4-5, 2026-12-02). The owner: "can make the stuff on the castles animate, like the flag, and everything else aswell".
MY READING: every flag and banner, and everything else on the map that could move; all of it, each subtle, he cuts what he does not like.

castle_map_in.py runs this file at its end (after the painted map is in). It reads movers.json (castle.py --dry writes it: which faces
belong to which flag, gate, person ...), takes those faces OUT of the painted meshes into objects of their own (same paint, same
UVs) and animates them. Nothing is baked again. Everything repeats a whole number of times in the dragon's 24 s lap (576 frames).

  A FLAGS       32 pennons and 3 great standards wave in hinged strips, each strip a little later than the last; 13 banners breathe
  B CROWD       everyone cheers, up and down, all the time (the owner, 2026-12-03: "make it so its like a cheering motion. Make it so they're
                all cheering"): the stands, the joust's gallery and rail, and the folk on every island; higher as the dragon passes (a wave)
  C JOUST       the two knights charge, pass before the king, turn, ride back; heralds raise their trumpets; the quintain spins; the king and
                the queen cheer in turn with the gallery (map4s-5)
  D MAYPOLE     ten dancers go round with their ribbons; the garland turns; the clock's hand; washing on its lines; sheep; folk
  E CASTLE      the gate opens as the dragon passes the north; the watch walk the wall; folk cross the king's bridge
  F STANDS      the sails breathe, the bunting swings, the beast gates rattle, the eyes blink, the fire bowls burn
  G ABBEY YARD  the bell swings, the hoist's stone sways, the trebuchet swing swings, the grindstone turns, an egg rocks
  H SMOKE, BIRDS  chimney and forge smoke, sparks; white doves round the spire, ravens round the nest
  (the dragon itself: castle_dragon_loop.py. Not moving: trees, tents, stone. Sound: in Studio.)

In the game every piece here is one or more rigid parts moved by one CFrame (Core/MapMotion), smoke and sparks are emitters; the count
of moving parts is printed (LIFE ...). A flag's strips bend at straight hinges, so two or three MeshParts a flag, no skinning.
"""
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = globals().get("HERE") or os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
OUTS = os.path.join(HERE, "..", "out", "suite")
REC = json.load(open(os.path.join(OUTS, "castle_r3_movers", "movers.json"), encoding="utf-8"))
MARKS = json.load(open(os.path.join(OUTS, "castle_r2_paint", "landmarks.json"), encoding="utf-8"))
ONLY = globals().get("LIFE_ONLY")


def _mod(name):
    g = {"__name__": name, "__file__": os.path.join(HERE, name + ".py")}
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)  # noqa: S102
    return g


PUSH_, DRAG = _mod("castle_push"), _mod("castle_dragon_loop")
sc = bpy.context.scene
FPS, LOOP, F0, TAU = 24, 576, 1, math.tau
RNG = random.Random(4500)
COUNT = Counter()
ROOT = bpy.data.collections.get("Map4 life")
if ROOT:
    for o in list(ROOT.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(ROOT.children):
        bpy.data.collections.remove(ch)
    bpy.data.collections.remove(ROOT)
ROOT = bpy.data.collections.new("Map4 life")
sc.collection.children.link(ROOT)
COLS = {}


def coll(name):
    if name not in COLS:
        COLS[name] = bpy.data.collections.new("Life " + name)
        ROOT.children.link(COLS[name])
    return COLS[name]


# --- keys -----------------------------------------------------------------------------------------------------------------
def curves(o):
    act = o.animation_data.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def channel(o, path, idx, frames, vals, interp):
    getattr(o, path)[idx] = vals[0]
    o.keyframe_insert(path, index=idx, frame=frames[0])
    fc = next(c for c in curves(o) if c.data_path == path and c.array_index == idx)
    s = len(fc.keyframe_points)
    fc.keyframe_points.add(len(frames) - 1)
    for i in range(len(frames) - 1):
        fc.keyframe_points[s + i].co = (frames[i + 1], float(vals[i + 1]))
    for p in fc.keyframe_points:
        p.interpolation = interp
        if interp == "BEZIER":
            p.handle_left_type = p.handle_right_type = "AUTO"
    fc.update()
    fc.modifiers.new("CYCLES")


def play(o, fn, seconds=24.0, step=3, what="lr", interp="LINEAR"):
    """fn(t) -> the object's matrix in its parent (or the world); keyed over `seconds` (which divides 24) and repeated."""
    n = int(round(seconds * FPS))
    assert LOOP % n == 0, seconds
    fr = list(range(0, n + 1, step))
    if fr[-1] != n:
        fr.append(n)
    o.rotation_mode = "QUATERNION"
    L, Q, S, last = [], [], [], None
    for f in fr:
        p, q, s = fn((f % n) / FPS).decompose()
        if last is not None and last.dot(q) < 0:
            q = -q
        last = q
        L.append(p), Q.append(q), S.append(s)
    k = [F0 + f for f in fr]
    if "l" in what:
        for i in range(3):
            channel(o, "location", i, k, [v[i] for v in L], interp)
    else:
        o.location = L[0]
    if "r" in what:
        for i in range(4):
            channel(o, "rotation_quaternion", i, k, [v[i] for v in Q], interp)
    else:
        o.rotation_quaternion = Q[0]
    if "s" in what:
        for i in range(3):
            channel(o, "scale", i, k, [v[i] for v in S], interp)


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(a, ax):
    return Matrix.Rotation(a, 4, ax)


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def wrap(t, n=24.0):
    return (t + n / 2) % n - n / 2


# --- taking the pieces out of the painted meshes -------------------------------------------------------------------------------
def base_of(r):
    """The piece's own frame in the world (turned and placed, not scaled) and the size it was pushed to."""
    p, q, s = (PUSH_["matrix"](r["region"]) @ Matrix(r["m"])).decompose()
    return Matrix.Translation(p) @ q.to_matrix().to_4x4(), s.x


def take():
    """rec number -> (triangles (n, 3, 3) in the world, uvs (n, 3, 2), materials [n]); the faces leave their meshes."""
    by_mesh = defaultdict(list)
    for i, r in enumerate(REC):
        for nm, c in r["faces"].items():
            by_mesh[nm].append((i, c))
    got, lost = defaultdict(list), 0
    for nm, lst in by_mesh.items():
        o = next((q for q in bpy.data.objects if q.name == nm or q.name.startswith(nm + ".")), None)
        if o is None:
            lost += sum(len(c) for _i, c in lst)
            continue
        me = o.data
        n = len(me.polygons)
        assert len(me.loops) == 3 * n, nm
        cen = np.empty(n * 3)
        me.polygons.foreach_get("center", cen)
        inv = np.array(PUSH_["matrix"](PUSH_["region_of"](nm)).inverted())
        cen = cen.reshape(-1, 3) @ inv[:3, :3].T + inv[:3, 3]
        kd = KDTree(n)
        for k, c in enumerate(cen):
            kd.insert(c, k)
        kd.balance()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        lv = np.empty(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", lv)
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        sh = np.ones((len(me.loops), 4), np.float32)  # the sharp paint's soft shade (castle_tex.py), when the mesh has it
        if "Shade" in me.color_attributes:
            me.color_attributes["Shade"].data.foreach_get("color_srgb", q_ := np.empty(len(me.loops) * 4, np.float32))
            sh = q_.reshape(-1, 4)
        taken = np.zeros(n, bool)
        for i, cs in lst:
            ids = []
            for c in cs:
                hit = next((k for _p, k, d in kd.find_n(c, 6) if d < 0.03 and not taken[k]), None)
                if hit is None:
                    lost += 1
                    continue
                taken[hit] = True
                ids.append(hit)
            if ids:
                q = np.array(ids)[:, None] * 3 + np.arange(3)
                got[i].append((co[lv[q]], uv[q], me.materials[0], sh[q]))
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[k] for k in np.where(taken)[0]], context="FACES")
        bm.to_mesh(me)
        bm.free()
    print("LIFE pieces taken", len(got), "of", len(REC), "faces not found", lost, flush=True)
    return got


GOT = take()


def mesh_of(name, idx, base, keep=None):
    """One mesh of the pieces `idx`, in the frame `base`; `keep` = (axis, lo, hi) keeps only that strip of it (cut straight)."""
    inv = np.array(base.inverted())
    V, U, MI, mats, SH = [], [], [], [], []
    for i in idx:
        for tri, uv, m, sh in GOT.get(i, ()):
            if m not in mats:
                mats.append(m)
            V.append(tri.reshape(-1, 3) @ inv[:3, :3].T + inv[:3, 3])
            U.append(uv.reshape(-1, 2))
            SH.append(sh.reshape(-1, 4))
            MI += [mats.index(m)] * len(tri)
    if not V:
        return None
    V, U = np.concatenate(V), np.concatenate(U)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(V) // 3)])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.reshape(-1).astype(np.float32))
    me.color_attributes.new("Shade", "BYTE_COLOR", "CORNER").data.foreach_set("color_srgb", np.concatenate(SH).reshape(-1).astype(np.float32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", MI)
    if keep:
        ax, lo, hi = keep
        bm = bmesh.new()
        bm.from_mesh(me)
        no = Vector((0, 0, 0))
        no[ax] = 1.0
        for at, sgn in ((lo, -1.0), (hi, 1.0)):
            if at is not None:
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * at, plane_no=no * sgn, clear_outer=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
    me.update()
    return me if len(me.polygons) else None


def thing(name, me, where, parent=None):
    o = bpy.data.objects.new("Life_" + name, me)
    coll(where).objects.link(o)
    o.parent = parent
    COUNT[where] += 1
    return o


def pieces(kind, **kw):
    return [(i, r) for i, r in enumerate(REC) if r["kind"] == kind and i in GOT and all(r.get(k) == v for k, v in kw.items())]


def whole(i, r, where, fn, seconds=24.0, step=3, what="lr", extra=()):
    """The piece as one rigid part: world = its frame @ fn(t)."""
    B, k = base_of(r)
    me = mesh_of("L_%s_%d" % (r["kind"], i), [i] + list(extra), B)
    if me is None:
        return None
    o = thing("%s_%s_%d" % (r["kind"], r["region"], i), me, where)
    play(o, lambda t: B @ fn(t, k), seconds, step, what)
    return o


def strips(i, r, where, ax, cuts, bend, seconds, step=3):
    """The piece cut straight into hinged strips along `ax` (0: out from a pole, 2: down from a bar); bend(strip, t) -> its own
    turn about its own hinge. Every strip hangs on the one before it."""
    B, k = base_of(r)
    sg = 1.0 if ax == 0 else -1.0
    e = [None] + [c * k * sg for c in cuts] + [None]
    prev, off = None, 0.0
    for s in range(len(cuts) + 1):
        a, b = e[s], e[s + 1]
        lap = None if b is None else b + sg * 0.22 * k  # a strip reaches a little under the next one
        me = mesh_of("L_%s_%d_%d" % (r["kind"], i, s), [i], B, (ax, *((a, lap) if sg > 0 else (lap, a))))
        if me is None:
            break
        h = a or 0.0  # this strip's hinge
        me.transform(T(*(-h if q == ax else 0.0 for q in range(3))))
        o = thing("%s_%s_%d_%d" % (r["kind"], r["region"], i, s), me, where, prev)
        d = T(*((h - off) if q == ax else 0.0 for q in range(3)))
        play(o, (lambda t, s=s, d=d, P=(B if prev is None else Matrix()): P @ d @ bend(s, t)), seconds, step, "r")
        prev, off = o, h


# --- A. FLAGS, STANDARDS, BANNERS -------------------------------------------------------------------------------------------------
def droop(r, a):
    """A flag's tip dipping: a turn about its own middle height, not about the pole's foot."""
    z = (r["z0"] + r["z1"]) / 2 * base_of(r)[1]
    return T(0, 0, z) @ R(a, "Y") @ T(0, 0, -z)


def flags():
    for i, r in pieces("flag"):
        far = r["region"].startswith("Far") or r["region"] in ("Bridge", "Forest")
        cuts = (0.5,) if far else (0.34, 0.68)
        ph, big = RNG.uniform(0, TAU), r["L"] > 12.0
        sec = 3.0 if big else 2.0
        strips(i, r, "A flags", 0, [c * r["L"] for c in cuts],
               lambda s, t, ph=ph, sec=sec, r=r: R((0.17, 0.26, 0.32)[s] * math.sin(TAU * t / sec - s * 1.0 + ph), "Z") @ droop(r, 0.03 + 0.03 * math.sin(TAU * t / sec + ph)), sec)
    for i, r in pieces("standard"):
        n = 5 if r["L"] > 50 else 4
        ph = RNG.uniform(0, TAU)
        strips(i, r, "A flags", 0, [r["L"] * q / n for q in range(1, n)],
               lambda s, t, ph=ph, r=r: R((0.12, 0.2, 0.25, 0.28, 0.3)[s] * math.sin(TAU * t / 3.0 - s * 0.95 + ph), "Z") @ droop(r, 0.015 + 0.015 * math.sin(TAU * t / 3.0 + ph)), 3.0)
    for i, r in pieces("hang"):
        ph, free = RNG.uniform(0, TAU), r["free"]
        A = 0.085 if free else 0.05  # against a wall a banner only lifts outward (-y), never into the stone
        strips(i, r, "A flags", 2, [r["drop"] * 0.34, r["drop"] * 0.67],
               lambda s, t, ph=ph, A=A, free=free: R((A * math.sin(TAU * t / 4.0 - s * 0.9 + ph)) if free else -A * (0.5 + 0.5 * math.sin(TAU * t / 4.0 - s * 0.9 + ph)), "X"), 4.0)


# --- B. THE CROWD: up as the dragon passes ----------------------------------------------------------------------------------------------
def dragon_time(az):
    """When (s) the dragon passes the bearing az (degrees) on its lap."""
    best = min(range(288), key=lambda f: abs((math.degrees(math.atan2(DRAG["path"](f / 288).y, DRAG["path"](f / 288).x)) - az + 180) % 360 - 180))
    return best / 288 * 24.0


CHEER = {}  # object -> (height, hops in the 24 s loop, phase): castle_life_game.py sends the cheering as two sines
RNG2 = random.Random(4600)  # (its own: the other pieces' phases stay as they were approved)
RNG3 = random.Random(4700)  # the king and the queen's own (map4s-5), for the same reason
ROYAL = set()  # their record numbers once they move (the still pieces at the end leave them out)


def cheer(t, H, n, ph):
    """Hopping on the spot, `n` hops in the 24 s loop: quick off the ground, a moment in the air. 0 on the ground, H at the top."""
    x = TAU * n * t / 24.0 + ph
    return H * (0.6 - 0.5 * math.cos(x) - 0.1 * math.cos(2 * x))


def cheers(o, H, n, ph):
    CHEER[o.name] = (H, n, ph)
    return lambda t: cheer(t, H, n, ph)


def hop(t, at, H, ph, idle=0.45):
    """Three big hops round `at`, small cheers otherwise."""
    d = wrap(t - at)
    if abs(d) < 1.8:
        return H * abs(math.sin(math.pi * (d + 1.8) / 1.2)) * (0.65 + 0.35 * math.cos(math.pi * d / 1.8))
    return idle * max(0.0, math.sin(TAU * t / 3.0 + ph)) ** 2


def crowd():
    P = defaultdict(list)
    for i, r in pieces("crowd"):
        B, k = base_of(r)
        az = math.degrees(math.atan2(B.translation.y, B.translation.x)) % 360
        P[r["region"]].append((az, i, k))
    for reg, lst in P.items():
        lo, hi = min(a for a, _i, _k in lst), max(a for a, _i, _k in lst) + 0.01
        n = {"RoyalStand": 8, "GreatStand": 8, "OldStand": 7}.get(reg, 3)
        for b in range(n):
            g = [(a, i, k) for a, i, k in lst if lo + (hi - lo) * b / n <= a < lo + (hi - lo) * (b + 1) / n]
            at = dragon_time((lo + (hi - lo) * (b + 0.5) / n) % 360) if g else 0
            for half in (0, 1):
                ids = [i for q, (_a, i, _k) in enumerate(g) if q % 2 == half]
                me = mesh_of("L_crowd_%s_%d%d" % (reg, b, half), ids, Matrix()) if ids else None
                if me:
                    o = thing("crowd_%s_%d_%s" % (reg, b, "ab"[half]), me, "B crowd")
                    k, ph = g[0][2], RNG.uniform(0, TAU)
                    if half == 0:  # the two halves of a block go up in turn
                        beat, ph2 = RNG2.randint(20, 27), RNG2.uniform(0, TAU)
                    up = cheers(o, k * 3.2, beat, ph2 + half * math.pi)  # about 5 studs here (these people are drawn 1.6 times up): 8 pixels from the floor; to 7.7 as the dragon passes
                    play(o, lambda t, at=at + half * 0.3, k=k, ph=ph, up=up: T(0, 0, up(t) + k * hop(t, at, 1.5, ph, 0.0)), 24.0, 1, "l")


# --- C. THE JOUST -----------------------------------------------------------------------------------------------------------------------
def joust_x(t):
    """Where the left knight is along the lists, and how far he has turned: wait, charge, turn, ride back, turn, wait."""
    if t < 1.5:
        return -88.0, 0.0, 0.25
    if t < 6.0:
        q = (t - 1.5) / 4.5
        return -88.0 + 176.0 * (q * q * (3 - 2 * q) * 0.5 + q * 0.5), 0.0, 1.0
    if t < 8.0:
        return 88.0, math.pi * ss(6.0, 8.0, t), 0.3
    if t < 18.0:
        return 88.0 - 176.0 * ss(8.0, 18.0, t), math.pi, 0.6
    if t < 20.0:
        return -88.0, math.pi + math.pi * ss(18.0, 20.0, t), 0.3
    return -88.0, TAU, 0.25


def joust():
    for i, r in pieces("knight"):
        sd, u = r["side"], r["u"]

        def fn(t, _k, sd=sd, u=u):
            x, yaw, gallop = joust_x(t)
            bob = abs(math.sin(TAU * t * 1.5)) * 1.5 * gallop
            return T(sd * x - u, 0, bob) @ R(yaw, "Z") @ R(sd * 0.05 * gallop * math.sin(TAU * t * 1.5), "Y")
        whole(i, r, "C joust", fn, 24.0, 2)
    for i, r in pieces("herald"):
        whole(i, r, "C joust", lambda t, _k: R(-0.3 * max(ss(0.0, 0.8, t) * (1 - ss(3.2, 4.0, t)), ss(20.5, 21.3, t) * (1 - ss(23.0, 23.9, t))), "X"), 24.0, 3, "r")
    for i, r in pieces("quintain"):
        whole(i, r, "C joust", lambda t, _k: R(3 * TAU * ss(9.0, 17.0, t) + 0.05 * math.sin(TAU * t / 4.0), "Z"), 24.0, 2, "r")
    seat, stand = ([i for i, r in pieces("person") if r["seat"] == s and r["s"] < 2.3] for s in (1, 0))
    for nm, ids, H in (("gallery", seat, 1.7), ("rail", stand, 1.5)):
        for h in (0, 1, 2):
            me = mesh_of("L_%s_%d" % (nm, h), ids[h::3], Matrix())
            if me:
                o = thing("%s_%d" % (nm, h), me, "C joust")
                ph = RNG.uniform(0, TAU)
                up = cheers(o, 2.4, RNG2.randint(20, 27), h * TAU / 3)  # the thirds in turn
                play(o, lambda t, h=h, H=H, ph=ph, up=up: T(0, 0, up(t) + hop(t, 4.4 + h * 0.2, H * 0.6, ph, 0.0)), 24.0, 1, "l")
    # the king and the queen cheer too (map4s-5, 2026-12-03, the owner's pick): the gallery's cheer and its hop as the knights pass the box,
    # the king first, the queen half a beat after him. RNG3 is their own, so no phase he approved moves
    beat, ph = RNG3.randint(20, 27), RNG3.uniform(0, TAU)
    for q, (i, r) in enumerate(sorted(((i, r) for i, r in pieces("person") if r["seat"] == 1 and r["s"] >= 2.3), key=lambda x: -x[1]["s"])):
        me = mesh_of("L_royal_%d" % i, [i], Matrix())
        if me:
            o = thing("royal_%s" % ("king", "queen")[q], me, "C joust")
            ROYAL.add(i)
            up = cheers(o, 2.4, beat, ph + q * math.pi)
            play(o, lambda t, q=q, up=up: T(0, 0, up(t) + hop(t, 4.4 + q * 0.2, 1.7 * 0.6, 0.0, 0.0)), 24.0, 1, "l")


# --- D. THE MAYPOLE, THE VILLAGE, THE FOLK -----------------------------------------------------------------------------------------------------
def maypole():
    rib = pieces("ribbon")
    if not rib:
        return
    Bp, _k = base_of(rib[0][1])  # the pole's own frame
    turf = [o for o in bpy.data.objects if o.name.startswith("Map_Castle_Island_Turf_Village")]
    bvh = BVHTree.FromPolygons([v.co[:] for v in turf[0].data.vertices], [p.vertices[:] for p in turf[0].data.polygons])
    G = [bvh.ray_cast(Bp @ Vector((math.cos(q / 96 * TAU) * 31.0, math.sin(q / 96 * TAU) * 25.0, 140.0)), Vector((0, 0, -1)))[0] for q in range(96)]

    def foot(a):
        q = (a / TAU * 96) % 96
        f = int(q)
        return G[f].lerp(G[(f + 1) % 96], q - f)

    def ang(k, t):
        return k / 10 * TAU + 0.16 - TAU * t / 24.0

    def bounce(k, t):
        return 1.1 * abs(math.sin(TAU * t / 1.0 + k))

    def hand(k, t):
        return Bp.inverted() @ (foot(ang(k, t)) + Vector((0, 0, 8.6 + bounce(k, t))))

    def along(a, b):
        z = (b - a).normalized()
        x = z.cross(Vector((0, 0, 1))).normalized()
        y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))

    for i, r in rib:
        e0, e1, k = Vector(r["e0"]), Vector(r["e1"]), r["k"]
        F_ = along(e0, e1)
        me = mesh_of("L_ribbon_%d" % k, [i], Bp @ F_)
        o = thing("ribbon_%d" % k, me, "D village")
        L0 = (e1 - e0).length

        def fn(t, k=k, z=e0.z, L0=L0):
            a = ang(k, t)
            p, q = Vector((math.cos(a) * 8.6, math.sin(a) * 8.0, z)), hand(k, t)
            return Bp @ along(p, q) @ Matrix.Diagonal((1, 1, (q - p).length / L0, 1))
        play(o, fn, 24.0, 3, "lrs")
    for i, r in pieces("dancer"):
        B, k = base_of(r)
        me = mesh_of("L_dancer_%d" % r["k"], [i], B)
        o = thing("dancer_%d" % r["k"], me, "D village")

        def fd(t, k=r["k"]):
            a = ang(k, t)
            head = math.atan2(Bp[1][0], Bp[0][0])
            return Matrix.Translation(foot(a) + Vector((0, 0, bounce(k, t)))) @ R(head + a, "Z")  # skipping round, faces along the ring
        play(o, fd, 24.0, 3)
    for i, r in pieces("garland"):
        whole(i, r, "D village", lambda t, _k: R(-TAU * t / 24.0, "Z"), 24.0, 12, "r")
    for i, r in pieces("clock", hand=1):
        whole(i, r, "D village", lambda t, _k: R(TAU * t / 24.0, "Y"), 24.0, 12, "r")
    for i, r in pieces("wash"):
        whole(i, r, "D village", lambda t, _k, p=r["k"] * 0.5: R(-0.14 + 0.22 * math.sin(TAU * t / 3.0 - p), "X"), 3.0, 3, "r")
    for q, (i, r) in enumerate(pieces("sheep")):
        whole(i, r, "D village", lambda t, _k, q=q: R(0.22 * ss(0.2, 0.7, 0.5 + 0.5 * math.sin(TAU * t / 8.0 + q * 1.7)), "X"), 8.0, 6, "r")
    for i, r in pieces("folk"):
        if r.get("swing"):
            continue
        ph, sec = RNG.uniform(0, TAU), RNG.choice((6.0, 8.0, 12.0))
        n, ph2, k = round(sec / RNG2.uniform(0.9, 1.15)) * int(24 / sec), RNG2.uniform(0, TAU), base_of(r)[1]

        def ff(t, _k, ph=ph, sec=sec, n=n, ph2=ph2, k=k):  # hopping, a lean with each hop, looking about
            return T(0, 0, cheer(t, 2.6 * k, n, ph2)) @ R(0.45 * math.sin(TAU * t / sec + ph), "Z") @ R(0.1 * math.sin(TAU * n * t / 24.0 + ph2), "Y")
        o = whole(i, r, "D village", ff, sec, 1)
        if o:
            CHEER[o.name] = (2.6 * k, n, ph2)


# --- E. THE CASTLE AND THE BRIDGE ---------------------------------------------------------------------------------------------------------------
def castle():
    at = dragon_time(90.0)
    for i, r in pieces("gate", castle=1):
        def fn(t, _k):
            d = wrap(t - at)
            return T(0, 0, 16.0 * ss(-4.0, -1.6, d) * (1 - ss(3.4, 4.4, d)) + (0.5 * abs(math.sin((d - 4.4) * 14)) * max(0.0, 1 - (d - 4.4) / 0.6) if 4.4 < d < 5.0 else 0.0))
        whole(i, r, "E castle", fn, 24.0, 2, "l")
    for q, (i, r) in enumerate(pieces("watch")):
        d = Vector((r["dx"], r["dy"], 0)).normalized()
        reach, off = (15.0 if r["region"] == "Bridge" else 17.0), q * 2.3

        def fw(t, k, d=d, reach=reach, off=off):
            u = ((t + off) % 12.0) / 12.0  # there in 5 s, a turn, back in 5 s, a turn
            s = ss(0.0, 0.42, u) - ss(0.5, 0.92, u)
            yaw = math.pi * (ss(0.42, 0.5, u) + ss(0.92, 1.0, u))
            walk = 1.0 if 0.02 < u < 0.4 or 0.52 < u < 0.9 else 0.0
            return T(*(d * reach * (2 * s - 1) / k * k)) @ T(0, 0, 0.35 * walk * abs(math.sin(TAU * t * 1.0))) @ R(math.atan2(d.y, d.x) + math.pi / 2 + yaw, "Z")
        whole(i, r, "E castle", fw, 12.0, 3)


# --- F. THE STANDS' OWN PIECES -------------------------------------------------------------------------------------------------------------------
def stands():
    for i, r in pieces("sail"):
        whole(i, r, "F stands", lambda t, _k, p=r["k"] * 0.7: R(0.02 * math.sin(TAU * t / 4.0 - p) + 0.008 * math.sin(TAU * t / 2.0 - p), "X"), 4.0, 4, "r")
    for i, r in pieces("bunt"):
        whole(i, r, "F stands", lambda t, _k, p=r["k"] * 0.55: R(0.36 * math.sin(TAU * t / 2.0 - p), "X"), 2.0, 3, "r")
    for q, (i, r) in enumerate(g for g in pieces("gate") if not g[1].get("castle")):
        big = 1.0 if r["eyes"] else 0.5

        def fr(t, k, q=q, big=big):
            d = (t - q * 1.7) % 8.0
            w = max(0.0, 1 - d / 1.3) if d < 1.3 else 0.0
            return T(0.35 * big * w * k * math.sin(d * 40), 0, 0.5 * big * w * k * abs(math.sin(d * 19)))
        whole(i, r, "F stands", fr, 8.0, 1, "l")
    for i, r in pieces("eyes"):
        def fe(t, k):
            d = t % 4.0
            lid = 1.0 if not 3.5 < d < 3.75 else 0.08
            return T(1.4 * k * (ss(8.0, 8.4, t) - ss(14.0, 14.4, t)), 0, 0) @ Matrix.Diagonal((1, 1, lid, 1))
        whole(i, r, "F stands", fe, 24.0, 2, "ls")
    for q, (i, r) in enumerate(pieces("flame")):
        whole(i, r, "F stands", lambda t, _k, q=q: R(0.5 * math.sin(TAU * t + q), "Z") @ Matrix.Diagonal((1 + 0.1 * math.sin(2 * TAU * t + q), 1 + 0.1 * math.cos(2 * TAU * t), 1.05 + 0.2 * math.sin(3 * TAU * t + q * 2), 1)), 1.0, 2, "rs")


# --- G. THE BELL, THE HOIST, THE SWING, THE GRINDSTONE, THE EGG ------------------------------------------------------------------------------------------
def yards():
    for i, r in pieces("bell"):
        whole(i, r, "G yards", lambda t, _k: R(0.5 * math.sin(TAU * t / 2.0) * ss(1.0, 3.0, t) * (1 - ss(9.0, 13.0, t)), "X"), 24.0, 3, "r")
    for i, r in pieces("hoist"):
        whole(i, r, "G yards", lambda t, _k: R(0.09 * math.sin(TAU * t / 4.0), "Y") @ R(0.05 * math.cos(TAU * t / 4.0), "X"), 4.0, 4, "r")
    kids = [i for i, r in pieces("folk") if r.get("swing")]
    for i, r in pieces("swing"):
        whole(i, r, "G yards", lambda t, _k, sw=r["sw"]: R(sw - 0.1 - 0.27 * math.sin(TAU * t / 6.0), "Y"), 6.0, 4, "r", extra=kids)
    for i, r in pieces("wheel"):
        whole(i, r, "G yards", lambda t, _k: R(TAU * t / 3.0, "X"), 3.0, 6, "r")
    for q, (i, r) in enumerate(pieces("egg")):
        def fg(t, _k, q=q):
            d = (t - q * 2.6) % 8.0
            return R(0.11 * math.sin(d * TAU * 1.5) * max(0.0, 1 - d / 2.0) if d < 2.0 else 0.0, "Y")
        whole(i, r, "G yards", fg, 8.0, 2, "r")


# --- H. SMOKE, SPARKS, BIRDS (in the game: emitters and the flock code) ------------------------------------------------------------------------------------
MATS = {}


def mat(rgb, glow=0.0):
    k = (rgb, glow)
    if k not in MATS:
        m = bpy.data.materials.new("Life_%d_%d_%d" % rgb)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        c = (*((v / 255.0) ** 2.2 for v in rgb), 1.0)
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = c, 0.95
        if glow:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, glow
        if "hazed" in globals() and callable(globals()["hazed"]):
            globals()["hazed"](m)
        MATS[k] = m
    return MATS[k]


def smoke_mat(rgb, strength):
    """Soft smoke for the preview: see-through, thinner toward its edge (in the game: an emitter's soft picture)."""
    name = "Life_smoke_%d_%d_%d" % rgb
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        lw, pw, ml, em, tr, mx, oo = (nt.nodes.new(t) for t in ("ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        lw.inputs["Blend"].default_value = 0.5
        pw.operation, pw.inputs[0].default_value = "SUBTRACT", 1.0
        nt.links.new(lw.outputs["Facing"], pw.inputs[1])
        ml.operation, ml.inputs[1].default_value = "MULTIPLY", strength
        nt.links.new(pw.outputs[0], ml.inputs[0])
        em.inputs["Color"].default_value = (*((v / 255.0) ** 2.2 for v in rgb), 1.0)
        nt.links.new(ml.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], oo.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    return m


def ball(name, r, rgb, glow=0.0, sub=1, soft=0.0):
    me = bpy.data.meshes.get(name)
    if me is None:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(smoke_mat(rgb, soft) if soft else mat(rgb, glow))
        if soft:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def bird_mesh(name, rgb, s):
    body, wing = bpy.data.meshes.new(name), bpy.data.meshes.new(name + "_wing")
    body.from_pydata([(p[0] * s, p[1] * s, p[2] * s) for p in ((1.0, 0, 0.05), (0, 0.22, 0.05), (0, -0.22, 0.05), (0, 0, 0.3), (0, 0, -0.14), (-1.3, 0, 0.05), (-1.6, 0.3, 0.05), (-1.6, -0.3, 0.05))], [],
                     [(0, 1, 3), (0, 3, 2), (0, 4, 1), (0, 2, 4), (5, 3, 1), (5, 2, 3), (5, 1, 4), (5, 4, 2), (5, 6, 7), (5, 7, 6)])
    wing.from_pydata([(p[0] * s, p[1] * s, p[2] * s) for p in ((0.45, 0, 0), (-0.5, 0, 0), (0.1, 1.0, 0.05), (-0.45, 0.9, 0.02), (-0.2, 1.9, 0.0))], [], [(0, 2, 3, 1), (2, 4, 3), (1, 3, 2, 0), (3, 4, 2)])
    for m in (body, wing):
        m.materials.append(mat(rgb))
    return body, wing


def flock(name, centre, n, r0, r1, h0, h1, rgb, s, sec, turn=1):
    body, wing = bird_mesh("L_" + name, rgb, s)
    for k in range(n):
        r, h, ph = RNG.uniform(r0, r1), RNG.uniform(h0, h1), RNG.uniform(0, TAU)
        o = thing("%s_%d" % (name, k), body, "H smoke and birds")

        def fn(t, r=r, h=h, ph=ph):
            a = turn * TAU * t / sec + ph
            p = centre + Vector((math.cos(a) * r, math.sin(a) * r * 0.8, h + 6.0 * math.sin(2 * TAU * t / sec + ph)))
            return Matrix.Translation(p) @ R(a + turn * math.pi / 2, "Z") @ R(-turn * 0.35, "X")
        play(o, fn, sec, 6)
        f = RNG.choice((0.5, 0.75, 1.0))
        for sd in (1, -1):
            w = thing("%s_%d_w" % (name, k), wing, "H smoke and birds", o)
            play(w, lambda t, sd=sd, f=f: Matrix.Diagonal((1, sd, 1, 1)) @ R(0.15 + 0.75 * math.sin(TAU * t / f), "X") if sd > 0 else R(math.pi, "Z") @ Matrix.Diagonal((-1, 1, 1, 1)) @ R(0.15 + 0.75 * math.sin(TAU * t / f), "X"),
                 f, 3, "rs" if sd < 0 else "r")


def air():
    wind = Vector((1.0, 0.35, 0)).normalized()
    for k, s in enumerate(MARKS["life"].get("smoke", [])):
        p, forge = Matrix(s["m"]).translation, "r" in s
        me = ball("L_puff_forge" if forge else "L_puff", 20.0 if forge else 7.4, (150, 142, 146) if forge else (236, 234, 234), 0.0, 3, 0.55 if forge else 0.42)
        n, sec, rise = (14, 8.0, 130.0) if forge else (10, 6.0, 36.0)
        for q in range(n):
            o = thing("smoke_%d_%d" % (k, q), me, "H smoke and birds")
            o.visible_shadow = False

            def fn(t, q=q, n=n, sec=sec, rise=rise, p=p, j=k):
                u = (t / sec + q / n + j * 0.137) % 1.0
                z = max(0.001, min(1.0, u * 7.0) * min(1.0, (1.0 - u) * 2.2) * (0.42 + 0.85 * u))
                return Matrix.Translation(p + Vector((0, 0, rise * u)) + wind * (rise * 0.75 * u * u)) @ Matrix.Diagonal((z, z, z * 0.85, 1))
            play(o, fn, sec, 4, "ls")
    sparks = [Matrix(s["m"]).translation for s in MARKS["life"].get("fire", [])] + [Matrix(s["m"]).translation for s in MARKS["life"].get("forge", [])]
    for k, p in enumerate(sparks):
        me = ball("L_spark", 0.8, (255, 176, 70), 2.5, 1)
        for q in range(6):
            o = thing("spark_%d_%d" % (k, q), me, "H smoke and birds")
            dx, dy = RNG.uniform(-5, 5), RNG.uniform(-5, 5)

            def fn(t, q=q, dx=dx, dy=dy, p=p):
                u = (t / 2.0 + q / 6) % 1.0
                z = max(0.001, math.sin(math.pi * u))
                return Matrix.Translation(p + Vector((dx * u, dy * u, 4 + 30 * u))) @ Matrix.Diagonal((z, z, z, 1))
            play(o, fn, 2.0, 4, "ls")
    ab, ro = PUSH_["matrix"]("Abbey") @ Vector((411, 490, 205)), PUSH_["matrix"]("Roost") @ Vector((-299, 375, 192))
    flock("dove", ab, 9, 78, 118, 120, 185, (250, 248, 242), 4.6, 12.0, 1)
    flock("raven", ro, 6, 60, 96, 24, 64, (46, 42, 52), 5.4, 12.0, -1)


for nm, fn in (("A", flags), ("B", crowd), ("C", joust), ("D", maypole), ("E", castle), ("F", stands), ("G", yards), ("H", air)):
    if not ONLY or nm in ONLY:
        fn()
left = [(r["kind"], r["region"]) for i, r in enumerate(REC) if i in GOT and i not in ROYAL and r["kind"] == "person" and r["s"] >= 2.3 or i in GOT and r["kind"] == "clock" and r["hand"] == 12]
for i, r in enumerate(REC):  # what was taken out and does not move (the hour hand; the king and queen when C is not built) goes back as it was
    if i in GOT and i not in ROYAL and ((r["kind"] == "person" and r["s"] >= 2.3) or (r["kind"] == "clock" and r["hand"] == 12)):
        me = mesh_of("L_still_%d" % i, [i], Matrix())
        o = bpy.data.objects.new("Life_still_%s_%d" % (r["kind"], i), me)
        coll("still").objects.link(o)
result_life = dict(COUNT)
print("LIFE moving parts", sum(COUNT.values()), result_life, flush=True)
