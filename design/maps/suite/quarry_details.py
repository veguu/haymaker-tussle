"""MAP 2's EXTRA DETAILS, mocked for the owner in his Blender (map2-16, 2026-11-27). From my numbered list of details
he picked these two for me (1, 2, 5 and 6 went to spicy: Project/REQUESTS.md R1):
  3 BUMPING A TUMBLEWEED: a fighter who runs or dashes into one knocks it off its path; it hops and keeps rolling with
    the wind, never stopping (tumbleweed_kit.crossing's bumps). Two demos at the same spot: the wicker ball (A) in a
    steady roll hit by a dash from the north, the branching one (D) in gusty bounds hit by a run from the south.
  7 TUFTS THAT BEND: small dry tufts in the floor's joints, in drifts over the whole floor like Map 1's flowers (150
    drifts of 9-20, off the sand; dry olive, straw and sage blades, 0.7-1.1 studs, taller than the joint moss so they can bend) lean
    away from a fighter's feet as they run past and spring back with a small overshoot, like Map 1's grass. In the
    mock a fighter runs through them on the east rim, then dashes back (only the tufts near them move).
Run on the open Quarry painted preview after quarry_life.py (live: exec with __file__; or headless). Never saves.
Collection Life/11_Details; cameras Look_11_Bump, Look_11_Tufts.
"""
import importlib
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(globals().get("__file__") or os.path.join(os.getcwd(), "x")))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tumbleweed_kit as TK  # noqa: E402

importlib.reload(TK)
sc = bpy.context.scene
TK.configure(sc)
F0, FPS, LOOP = TK.F0, TK.FPS, TK.LOOP
W = TK.W
LIFE = bpy.data.collections.get("Life") or sc.collection


def coll(name, parent):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


DC = coll("11_Details", LIFE)


def camera(name, eye, look, lens):
    cam = bpy.data.objects.get(name) or bpy.data.objects.new(name, bpy.data.cameras.new(name))
    if cam.name not in DC.objects:
        DC.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.clip_end = lens, 8000
    return cam


def boxes_mesh(name, parts):
    """A block model from (size, centre, material) boxes, its origin at its feet."""
    bm = bmesh.new()
    mats = []
    for size, c, m in parts:
        if m not in mats:
            mats.append(m)
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector((v.co.x * size[0] + c[0], v.co.y * size[1] + c[1], v.co.z * size[2] + c[2]))
        for f in {f for v in r["verts"] for f in v.link_faces}:
            f.material_index = mats.index(m)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def fighter(name, shirt):
    """A block fighter for the demos (5 studs, the previews' demo fighters)."""
    skin, ink, top = TK.mat("DT_Skin", (240, 200, 160)), TK.mat("DT_Ink", (30, 32, 46)), TK.mat(f"DT_Shirt{shirt}", shirt)
    me = boxes_mesh(name, (((0.95, 0.95, 2.0), (-0.5, 0, 1.0), ink), ((0.95, 0.95, 2.0), (0.5, 0, 1.0), ink),
                           ((2.0, 1.0, 2.0), (0, 0, 3.0), top), ((0.95, 0.95, 2.0), (-1.5, 0, 3.0), top),
                           ((0.95, 0.95, 2.0), (1.5, 0, 3.0), top), ((1.25, 1.25, 1.25), (0, 0, 4.65), skin)))
    o = bpy.data.objects.new(name, me)
    DC.objects.link(o)
    return o


def key_path(o, samples, lean=0.0):
    """samples = [(frame, (x, z), facing radians)] in arena-local Roblox axes; a little run bob and a forward lean.
    The block fighter's front is Blender -Y: facing = atan2(dx, dz) of the arena move; the lean tips it about X."""
    o.rotation_mode = "XYZ"
    last = None
    for fr, (x, z), yaw in samples:
        speed = 0.0 if last is None else (Vector((x, z)) - Vector(last)).length * FPS
        bob = 0.18 * abs(math.sin(fr * 0.9)) if speed > 1 else 0.0
        o.location = W(x, z, bob)
        o.rotation_euler = (lean * min(1.0, speed / 40.0), 0.0, yaw)
        o.keyframe_insert("location", frame=fr)
        o.keyframe_insert("rotation_euler", frame=fr)
        last = (x, z)


def shown(o, f_on, f_off):
    for fr, hide in ((F0, True), (f_on, False), (f_off, True)):
        if F0 <= fr <= F0 + LOOP:
            o.hide_viewport = o.hide_render = hide
            o.keyframe_insert("hide_viewport", frame=fr)
            o.keyframe_insert("hide_render", frame=fr)


# --- 3 BUMPING A TUMBLEWEED ----------------------------------------------------------------------------------------
CX, CZ = 20.0, 40.0  # where the fighter meets it (arena-local)
BUMP = {}
TOUCH = TK.R + 1.0  # studs between the ball's centre and the fighter's at contact (half a body is about 1)
for k, (t_start, model, motion, from_side, speed, hop) in enumerate((
        (3.0, "A", 1, -1, 45.0, 12.0),   # a dash from the north (z less) into a steady roll
        (35.0, "D", 2, +1, 26.0, 9.0))):  # a run from the south into gusty bounds
    push = 0.7 * speed  # a light twig ball is batted away at most of the fighter's speed
    rng = random.Random(4400 + k)
    plain = TK.crossing(motion, CZ, 0.0, random.Random(4400 + k))
    i_hit = next(i for i, (pos, _, _) in enumerate(plain) if pos.x >= CX)
    t_hit = i_hit / FPS
    hit_z = -plain[i_hit][0].y  # Blender y -> arena z
    d = Vector((0.0, -from_side))  # the fighter's way: from the north (-1) means heading +z (south)
    frames = TK.crossing(motion, CZ, 0.0, rng, bumps=[(t_hit, (d.x * push + 3.0, d.y * push), hop)])
    f0 = F0 + int(round(t_start * FPS))
    seq = [(f0 + i, pos, q, sq) for i, (pos, q, sq) in enumerate(frames) if f0 + i < F0 + LOOP]
    carrier = bpy.data.objects.new(f"Detail_BumpCarry{k}", None)
    ball = bpy.data.objects.new(f"Detail_BumpWeed{k}_{model}", TK.make_mesh(model, f"Detail_TW_{model}{k}"))
    DC.objects.link(carrier)
    DC.objects.link(ball)
    ball.parent = carrier
    TK.keyed(carrier, ball, seq)
    shown(ball, seq[0][0], seq[-1][0] + 1)
    # the fighter: runs in from 50 studs away and touches it (TOUCH short of its centre) the moment it arrives, then
    # slows to a stop over 0.4 s; the ball, batted faster than the fighter slows, never overlaps it
    f_hit = f0 + i_hit
    run_in = 50.0 / speed
    samples = []
    yaw = math.atan2(d.x, d.y)  # face the run
    start = Vector((CX, hit_z)) - d * (50.0 + TOUCH)
    for i in range(int(run_in * FPS) + int(1.6 * FPS)):
        tt = i / FPS - run_in
        if tt <= 0:
            s_ = 50.0 + speed * tt
        else:
            u_ = min(tt, 0.4)
            s_ = 50.0 + speed * (u_ - u_ * u_ / 0.8)
        pos = start + d * s_
        samples.append((f_hit - int(run_in * FPS) + i, (pos.x, pos.y), yaw))
    f = fighter(f"Detail_BumpFighter{k}", (214, 64, 58) if k == 0 else (60, 120, 214))
    key_path(f, samples, lean=0.35)
    shown(f, samples[0][0], samples[-1][0] + 1)
    BUMP[k] = {"model": model, "motion": motion, "hit_s": round(t_start + t_hit, 2)}
camera("Look_11_Bump", W(CX - 32, CZ + 34, 7.0), W(CX + 6, CZ, 1.5), 28)


# --- 7 TUFTS THAT BEND ------------------------------------------------------------------------------------------------
BLADE = [TK.mat("DT_Olive", (150, 140, 80)), TK.mat("DT_Straw", (196, 176, 110)), TK.mat("DT_Sage", (124, 132, 84))]


def tuft_mesh(name, r):
    bm = bmesh.new()
    n = r.randint(5, 7)
    for i in range(n):
        a = i / n * math.tau + r.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-out.y, out.x, 0))
        h = r.uniform(0.7, 1.1)
        tip = out * h * r.uniform(0.2, 0.45) + Vector((0, 0, h))
        w = r.uniform(0.06, 0.09)
        base = out * 0.08
        f = bm.faces.new([bm.verts.new(base - side * w), bm.verts.new(base + side * w), bm.verts.new(tip)])
        f.material_index = r.randrange(3)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in BLADE:
        me.materials.append(m)
    return me


joint = bpy.data.objects.get("Map_Quarry_Floor_Joint")
rng = random.Random(7707)
# SCATTERED LIKE MAP 1's FLOWERS (owner 2026-11-27, after "why are they only on one part of the map?": "scatter them
# like the flowers in map 1"; meadow.py floor_flowers): FLOWER_SPOTS = 150 drifts over the whole floor (out to 96% of
# the radius), 9 to 20 in each, spread 2 to 5 studs round its middle. My reading: each tuft still grows out of a CRACK,
# so it snaps to the nearest point of a joint strip within 1.5 studs or is left out; the joints never run into the
# sand, so the sand stays clear (as Map 1's flowers keep off the dirt).
from mathutils.kdtree import KDTree  # noqa: E402

cracks = []
if joint:  # points along every joint strip (about one a third of a square stud)
    mw = joint.matrix_world
    for p in joint.data.polygons:
        vs = [mw @ joint.data.vertices[i].co for i in p.vertices]
        for k in range(1, len(vs) - 1):
            a, b, cc = vs[0], vs[k], vs[k + 1]
            area = ((b - a).cross(cc - a)).length / 2
            for _ in range(int(area / 0.35) + (1 if rng.random() < (area / 0.35) % 1 else 0)):
                u, v = rng.random(), rng.random()
                if u + v > 1:
                    u, v = 1 - u, 1 - v
                cracks.append(a + (b - a) * u + (cc - a) * v)
kd = KDTree(len(cracks))
for i, c in enumerate(cracks):
    kd.insert(c, i)
kd.balance()
drift = random.Random(404)
kept, grid = [], {}
for _c in range(150):
    a, r = drift.uniform(0, math.tau), 180.0 * math.sqrt(drift.uniform(0.01, 0.92))
    cx, cy = math.cos(a) * r, math.sin(a) * r  # Blender x, y
    spread = drift.uniform(2.0, 5.0)
    for _f in range(drift.randint(18, 40)):  # about half land near a crack: 9 to 20 kept, Map 1's drift size
        gx, gy = cx + drift.gauss(0, spread), cy + drift.gauss(0, spread)
        if math.hypot(gx, gy) > 176.0:
            continue
        co, _, dist = kd.find(Vector((gx, gy, 0.0)))
        if co is None or dist > 1.5:
            continue
        x, z = co.x, -co.y  # arena-local
        gi, gj = int(math.floor(x / 0.6)), int(math.floor(z / 0.6))
        if any((x - qa) ** 2 + (z - qb) ** 2 < 0.6 ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for qa, qb in grid.get((gi + i, gj + j), ())):
            continue
        kept.append((x, z, co.z))
        grid.setdefault((gi, gj), []).append((x, z))
variants = [tuft_mesh(f"Detail_Tuft{i}", random.Random(800 + i)) for i in range(4)]
tufts = []
for i, (x, z, y) in enumerate(kept):
    o = bpy.data.objects.new(f"Detail_Tuft{i:03d}", variants[i % 4])
    DC.objects.link(o)
    o.location = W(x, z, y)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Quaternion((0, 0, 1), rng.uniform(0, math.tau))
    o.visible_shadow = False
    tufts.append((o, Vector((x, z)), o.rotation_quaternion.copy()))

# the fighter's way: a run along the rim (25 studs/s), then a dash back (45 studs/s), both through the strip
runs = []
for t_start, speed, a0, a1, rad in ((8.0, 25.0, -16.0, 14.0, 158.0), (40.0, 45.0, 14.0, -16.0, 151.0)):
    arc = math.radians(abs(a1 - a0)) * rad
    n = int(arc / speed * FPS)
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((F0 + int(t_start * FPS) + i, (rad * math.cos(a), rad * math.sin(a))))
    runs.append(pts)
feet = {}
for pts in runs:
    for fr, xz in pts:
        feet[fr] = Vector(xz)
for k, pts in enumerate(runs):
    f = fighter(f"Detail_TuftFighter{k}", (236, 168, 52) if k == 0 else (130, 80, 200))
    samples = []
    for i, (fr, xz) in enumerate(pts):
        nxt = pts[min(i + 1, len(pts) - 1)][1]
        prv = pts[max(i - 1, 0)][1]
        dv = Vector(nxt) - Vector(prv)
        samples.append((fr, xz, math.atan2(dv.x, dv.y)))
    key_path(f, samples, lean=0.25 if k == 0 else 0.4)
    shown(f, pts[0][0], pts[-1][0] + 1)

BEND, REACH = math.radians(50), 3.0  # Map 1's grass bends to 55 degrees at the feet
K_SPRING = 140.0
DAMP = 2 * math.sqrt(K_SPRING) * 0.38  # under-damped: a small overshoot as it springs back
keyed_tufts = 0
path_pts = list(feet.values())
for o, pos, rest in tufts:
    if min((pos - q).length for q in path_pts) > REACH + 0.5:
        continue  # never near a fighter's feet in this mock: it stays still
    lean, vel = Vector((0.0, 0.0)), Vector((0.0, 0.0))
    leans = []
    for fr in range(F0, F0 + LOOP):
        ft = feet.get(fr)
        target = Vector((0.0, 0.0))
        if ft is not None and (pos - ft).length < REACH:
            away = pos - ft
            u = 1.0 - away.length / REACH
            target = (away.normalized() if away.length > 0.05 else Vector((1.0, 0.0))) * BEND * (u * u * (3 - 2 * u))
        for _ in range(4):  # a damped spring toward the lean the feet push it to
            sub = 1.0 / FPS / 4
            vel += ((target - lean) * K_SPRING - vel * DAMP) * sub
            lean += vel * sub
        if target.length == 0 and lean.length < 0.004 and vel.length < 0.02:
            lean, vel = Vector((0.0, 0.0)), Vector((0.0, 0.0))
        leans.append(lean.copy())
    moving = [i for i, l in enumerate(leans) if l.length > 1e-4]
    if not moving:
        continue
    want = sorted({j for i in moving for j in (i - 1, i, i + 1) if 0 <= j < len(leans)})
    for i in want:
        l = leans[i]
        if l.length > 1e-6:
            axis = Vector((0, 0, 1)).cross(Vector((l.x, -l.y, 0)).normalized())  # lean away, Blender axes
            o.rotation_quaternion = Quaternion(axis, l.length) @ rest
        else:
            o.rotation_quaternion = rest
        o.keyframe_insert("rotation_quaternion", frame=F0 + i)
    keyed_tufts += 1
camera("Look_11_Tufts", W(141.0, 10.0, 6.5), W(158.0, -3.0, 0.4), 35)  # a game camera's height and distance
camera("Look_11_TuftScatter", W(-10.0, 75.0, 16.0), W(15.0, -10.0, 0.0), 28)  # the drifts across the floor

result = {"bump": BUMP, "tufts": len(tufts), "tufts_that_bend": keyed_tufts, "loop": LOOP}
print("DETAILS", result, flush=True)
