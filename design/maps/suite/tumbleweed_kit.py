"""MAP 2's TUMBLEWEEDS, shared by the Blender previews (map2-15, 2026-11-27): the models and the motions the owner
picked from (`tumbleweed_options.py`, the sheet `out/suite/quarry_life/tumbleweed_options/tumbleweed_sheet.jpg`) and
the final life (`quarry_life.py` 10_Tumbleweeds calls `build_life`).

HIS PICK: "make it so it does 1-4 ALL randomly, also I like both A and D, so utilize both of them". So every tumbleweed
that comes is model A (the wicker ball) or D (the branching one), and rolls in one of the four motions (1 steady roll,
2 gusty bounds, 3 wander, 4 skip), each picked at random (my reading: one motion for its whole crossing). His rules
before that (Arena Maps.md, MAP 2's TUMBLEWEEDS): one or two at a time, each on its own random line at its own random
time (never a row, never in step), rolling the WHOLE way across (no stops), seen most of the time but small.

Models B (bramble) and C (twig cage) stay here for the options board only.
"""
import math
import random

import bmesh
import bpy
from mathutils import Quaternion, Vector

R = 1.6  # studs: the ball's radius (about 3.2 across; a fighter is about 5)
GRAV = 45.0  # studs/s/s: a light, floaty fall for a dry twig ball (Roblox's own 196 would pin it to the floor)
EDGE = 178.0  # the floor's radius (180) less a little
FPS = 24
F0 = 1
LOOP = 768


def configure(scene, loop=None):
    """Read the frame rate and start from the scene; the loop the crossings wrap round (frames)."""
    global FPS, F0, LOOP
    FPS, F0 = scene.render.fps, scene.frame_start
    LOOP = loop or (scene.frame_end - scene.frame_start + 1)


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lin(rgb)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = lin(rgb)
        b.inputs["Emission Strength"].default_value = emit
    m.use_backface_culling = False
    return m


def tones():
    return [mat("TW_Tan", (196, 160, 104)), mat("TW_Dark", (140, 104, 66)), mat("TW_Straw", (222, 194, 138)),
            mat("TW_Leaf", (176, 128, 70))]


# --- the models --------------------------------------------------------------------------------------------------------
ENDS = []  # the current model's twig ends: spurs and leaf flecks start on one, so nothing floats


def on_twig(r, outer=0.8):
    """A twig end out on the ball (at least `outer` of the radius from the middle)."""
    pts = [p for p in ENDS if p.length >= R * outer] or ENDS
    return r.choice(pts).copy()


def strut(bm, p0, p1, w, mi, sides=3):
    """A thin prism from p0 to p1 (a twig): 3 sides and 2 caps, 8 triangles."""
    d = p1 - p0
    if d.length < 1e-4:
        return
    ENDS.extend((p0.copy(), p1.copy()))
    a = d.normalized()
    n1 = a.cross(Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))).normalized()
    n2 = a.cross(n1)
    ring = [n1 * math.cos(k * math.tau / sides) * w + n2 * math.sin(k * math.tau / sides) * w for k in range(sides)]
    v0 = [bm.verts.new(p0 + o) for o in ring]
    v1 = [bm.verts.new(p1 + o) for o in ring]
    for k in range(sides):
        bm.faces.new([v0[k], v0[(k + 1) % sides], v1[(k + 1) % sides], v1[k]]).material_index = mi
    bm.faces.new(list(reversed(v0))).material_index = mi
    bm.faces.new(v1).material_index = mi


def basis(n):
    n = n.normalized()
    u = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
    return u, n.cross(u)


def rand_dir(r):
    while True:
        v = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if 0.05 < v.length <= 1:
            return v.normalized()


def model_a(bm, r):
    """A WICKER BALL: rings of short straight twigs, each its own tilt and wobble; a knot; spurs."""
    for i in range(12):
        u, v = basis(rand_dir(r))
        rr = R * r.uniform(0.84, 1.0)
        ph, n = r.uniform(0, math.tau), 10
        pts = [(u * math.cos(ph + k * math.tau / n) + v * math.sin(ph + k * math.tau / n)) * rr * (1 + 0.07 * math.sin(3 * k + i))
               for k in range(n)]
        for k in range(n):
            if r.random() < 0.08:
                continue  # a broken twig here and there
            strut(bm, pts[k], pts[(k + 1) % n], r.uniform(0.06, 0.085), r.choice((0, 0, 2, 1)))
    for i in range(10):
        p = on_twig(r)
        strut(bm, p, p * r.uniform(1.18, 1.38), 0.05, r.choice((0, 2)))
    for i in range(8):  # the knot: each twig joins two rings' insides through the middle
        a, b = on_twig(r), on_twig(r)
        strut(bm, a * 0.85, -b * 0.3, 0.09, 1)


def model_b(bm, r):
    """A BRAMBLE: curly half-loops all over a slightly squashed ball, forked spurs, dry leaf flecks."""
    sq = Vector((1.1, 0.97, 0.9))
    for i in range(16):
        c = rand_dir(r) * R * 0.5
        u, v = basis(rand_dir(r))
        rr, n, ph = R * r.uniform(0.38, 0.6), 7, r.uniform(0, math.tau)
        sweep = r.uniform(3.6, 5.2)
        pts = []
        for k in range(n + 1):
            a = ph + sweep * k / n
            q = c + (u * math.cos(a) + v * math.sin(a)) * rr * (0.75 + 0.45 * k / n)  # a curl, not a ring
            q = q.normalized() * min(q.length, R * 1.02)
            pts.append(Vector((q.x * sq.x, q.y * sq.y, q.z * sq.z)))
        for k in range(n):
            strut(bm, pts[k], pts[k + 1], r.uniform(0.055, 0.08), r.choice((0, 0, 2, 1)))
    for i in range(16):
        p = on_twig(r)
        tip = p * r.uniform(1.2, 1.42)
        strut(bm, p, tip, 0.05, r.choice((0, 2)))
        if r.random() < 0.5:
            mid = p.lerp(tip, 0.55)
            strut(bm, mid, mid + (rand_dir(r) * 0.25 + p.normalized() * 0.2) * R * 0.6, 0.04, 2)
    for i in range(10):  # dry leaf flecks, on twigs
        p = on_twig(r)
        u, v = basis(p)
        s = R * r.uniform(0.12, 0.18)
        f = bm.faces.new([bm.verts.new(p + u * s), bm.verts.new(p + v * s * 0.6), bm.verts.new(p - u * s * 0.8)])
        f.material_index = 3


def model_c(bm, r):
    """A TWIG CAGE: a chunky geodesic of thick twigs (some missing, some bent) round a dark core."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=R * 0.95)  # (Blender's 1 is the bare icosahedron)
    for v in tmp.verts:
        v.co = v.co * r.uniform(0.92, 1.06) + rand_dir(r) * R * 0.05
    for e in tmp.edges:
        if r.random() < 0.22:
            continue
        a, b = e.verts[0].co.copy(), e.verts[1].co.copy()
        if r.random() < 0.3:  # a bent twig
            m = (a + b) / 2
            m = m * r.uniform(0.9, 1.1) + rand_dir(r) * R * 0.05
            strut(bm, a, m, 0.085, r.choice((0, 0, 2)))
            strut(bm, m, b, 0.085, r.choice((0, 0, 2)))
        else:
            strut(bm, a, b, 0.085, r.choice((0, 0, 2)))
    tmp.free()
    core = bmesh.new()
    bmesh.ops.create_icosphere(core, subdivisions=1, radius=R * 0.42)
    for v in core.verts:
        v.co = v.co * r.uniform(0.85, 1.12)
    vm = {v: bm.verts.new(v.co) for v in core.verts}
    for f in core.faces:
        bm.faces.new([vm[v] for v in f.verts]).material_index = 1
    core.free()
    for i in range(8):
        p = on_twig(r)
        strut(bm, p, p * r.uniform(1.15, 1.32), 0.06, 0)


def model_d(bm, r):
    """A BRANCHING BUSH, the way a real tumbleweed grows: a short dark stem in the middle, 10 main branches out from it
    (spread evenly), each splitting in two at the shell and the forks running ALONG the ball's surface, splitting
    again, the tips thinner: a round, open ball of branches."""
    def walk(p, t, w, segs, mi):
        """Twigs along the shell from p heading t (tangent), turning a little each step; returns the end and heading."""
        for _ in range(segs):
            q = (p + t * R * 0.32).normalized() * R * r.uniform(0.88, 1.0)
            strut(bm, p, q, w, mi)
            n = q.normalized()
            t = (t + rand_dir(r) * 0.3)
            t = (t - n * t.dot(n)).normalized()
            p = q
        return p, t

    stem = rand_dir(r) * R * 0.25
    strut(bm, -stem, stem, 0.13, 1)
    n = 10
    for i in range(n):  # main branches spread evenly round the ball (a Fibonacci sphere, jittered)
        zz = 1 - 2 * (i + 0.5) / n
        a = i * math.pi * (3 - math.sqrt(5))
        d = Vector((math.cos(a) * math.sqrt(1 - zz * zz), math.sin(a) * math.sqrt(1 - zz * zz), zz))
        d = (d + rand_dir(r) * 0.15).normalized()
        p = stem * r.uniform(-1, 1)
        for k in range(3):  # out from the middle to the shell
            q = p.lerp(d * R * 0.9, (k + 1) / 3) + rand_dir(r) * R * 0.05
            strut(bm, p, q, 0.1, 1 if k == 0 else 0)
            p = q
        u, v = basis(d)
        for s_ in (-1, 1):  # two forks along the shell, each splitting again
            t = (u * s_ + v * r.uniform(-0.6, 0.6)).normalized()
            e, t2 = walk(p, t, 0.075, 3, 0)
            for s2 in (-1, 1):
                n2 = e.normalized()
                side = n2.cross(t2) * s2
                walk(e, (t2 + side * 0.9).normalized(), 0.055, 2, r.choice((0, 2)))




MODELS = {"A": model_a, "B": model_b, "C": model_c, "D": model_d}


def make_mesh(k, name=None):
    """Model k (A-D) as a mesh, the same every time (its own seed)."""
    bm = bmesh.new()
    ENDS.clear()
    MODELS[k](bm, random.Random(7100 + ord(k)))
    bm.normal_update()
    me = bpy.data.meshes.new(name or f"TW_{k}")
    bm.to_mesh(me)
    bm.free()
    for m in tones():
        me.materials.append(m)
    return me


def W(x, z, y):
    """Arena-local Roblox (x, z, height) -> Blender."""
    return Vector((x, -z, y))



# --- the motions -------------------------------------------------------------------------------------------------------
def crossing(motion, line_z, heading, rng, bumps=()):
    """One crossing, frame by frame from its start: [(position, quaternion, scale z)], arena-local Roblox x/z.
    Blown in over the west rim in a short arc, rolling the whole way (no stop), off the east edge and down.
    `bumps` = [(seconds in, (push x, push z) studs/s, hop studs/s)]: a fighter running into it (owner's pick 3,
    2026-11-27): the push is added to its roll and fades over about a second, it hops, and it keeps rolling with the
    wind, spinning the way it actually moves."""
    chord = math.sqrt(max(0.0, EDGE ** 2 - line_z ** 2))
    h = Vector((math.cos(heading), math.sin(heading)))
    p = Vector((-chord - 6.0, line_z)) - h * 0.0
    y, vz = R + 5.0, 2.0  # in from the air, over the rim
    q = Quaternion()
    t, dt = 0.0, 1.0 / FPS
    out = []
    ph1, ph2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
    hop_at = rng.uniform(1.5, 3.5)
    ground_t = 0.0
    squash = 1.0
    T_skip, H_skip = rng.uniform(0.85, 1.15), rng.uniform(2.4, 3.2)
    pending = sorted(bumps)
    extra = Vector((0.0, 0.0))
    while True:
        while pending and t >= pending[0][0]:
            _, push, hop = pending.pop(0)
            extra += Vector(push)
            vz, y = max(vz, hop), max(y, R + 0.05)
        if motion == 1:
            v = 17.0 + 0.8 * math.sin(t * 1.3 + ph1)
            hd = heading
        elif motion == 2:
            g = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(math.tau * t / 6.0 + ph1))
            v = 12.0 + 14.0 * (g - 0.55) / 0.45
            hd = heading
        elif motion == 3:
            v = 16.0 + 4.0 * math.sin(math.tau * t / 5.3 + ph1) + 1.5 * math.sin(math.tau * t / 2.1 + ph2)
            hd = heading + 0.32 * math.sin(math.tau * t / 8.0 + ph2)
        else:
            v = 27.0 + 1.0 * math.sin(t * 2.0 + ph1)
            hd = heading + 0.06 * math.sin(math.tau * t / 3.0 + ph2)
        h = Vector((math.cos(hd), math.sin(hd)))
        on_floor = p.length < EDGE + R * 0.5
        ground = R if on_floor else -1e9
        # vertical: ballistic in the air, a launch on touching the floor (per motion)
        vz -= GRAV * dt if motion != 4 else (8 * H_skip / T_skip ** 2) * dt
        y += vz * dt
        squash += (1.0 - squash) * min(1.0, dt * 14)
        if y <= ground:
            y = ground
            ground_t += dt
            if motion == 1:
                vz = 0.0
                s_ = (p + h * v * dt).x
                y = R + 0.28 * abs(math.sin(math.pi * s_ / 5.0))  # little bumps over the joints
            elif motion == 2:
                if ground_t > 0.12:
                    vz, ground_t = 5.0 + 9.0 * (v - 12.0) / 14.0, 0.0
                else:
                    vz = 0.0
            elif motion == 3:
                vz = 0.0
                y = R + 0.35 * abs(math.sin(math.pi * p.length / 4.0 + ph1))
                if t > hop_at:
                    vz, hop_at = 9.0, t + rng.uniform(2.5, 4.5)
            else:
                if ground_t > 0.06:
                    vz, ground_t = 4 * H_skip / T_skip, 0.0
                    T_skip, H_skip = rng.uniform(0.85, 1.15), rng.uniform(2.4, 3.2)
                else:
                    if ground_t <= dt:
                        squash = 0.8
                    vz = 0.0
        vel = h * v + extra
        extra *= math.exp(-dt / 1.1)
        step = vel * dt
        p += step
        hv = vel.normalized() if vel.length > 1e-6 else h
        axis = Vector((0, 0, 1)).cross(Vector((hv.x, -hv.y, 0)))  # Blender's up x heading (z flipped to -y)
        if axis.length > 1e-6:
            q = Quaternion(axis.normalized(), step.length / R) @ q
        out.append((W(p.x, p.y, y - R * (1.0 - squash)), q.copy(), squash))  # a squash keeps the ball on the floor
        t += dt
        if y < -80 or t > 60:
            break
    return out




def curves_of(o):
    act = o.animation_data.action
    return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves] if getattr(act, "layers", None) else list(act.fcurves)


def keyed(carrier, ball, frames):
    """Per-frame keys from frames = [(frame, pos, quat, squash)], fast path: the carrier (an empty) moves and squashes
    upright in the world, the ball only turns inside it."""
    ball.rotation_mode = "QUATERNION"
    carrier.location = frames[0][1]
    ball.rotation_quaternion = frames[0][2]
    carrier.keyframe_insert("location", frame=frames[0][0])
    carrier.keyframe_insert("scale", frame=frames[0][0])
    ball.keyframe_insert("rotation_quaternion", frame=frames[0][0])
    for fc in curves_of(carrier) + curves_of(ball):
        vals = []
        for fr, pos, quat, sq in frames:
            if fc.data_path == "location":
                val = pos[fc.array_index]
            elif fc.data_path == "rotation_quaternion":
                val = quat[fc.array_index]
            else:
                val = (sq if fc.array_index == 2 else 1.0 + (1.0 - sq) * 0.5)
            vals += [fr, val]
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        fc.keyframe_points.foreach_set("co", vals)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(frames))  # LINEAR
        fc.update()


def visible(o, f_on, f_off):
    for fr, hide in ((F0, True), (f_on, False), (f_off, True)):
        if F0 <= fr <= F0 + LOOP:
            o.hide_viewport = o.hide_render = hide
            o.keyframe_insert("hide_viewport", frame=fr)
            o.keyframe_insert("hide_render", frame=fr)




def build_life(col, rng_seed=2711, models="AD", motions=(1, 2, 3, 4), most=2, gap=(5.0, 13.0), lines=(-150.0, 150.0)):
    """MAP 2's TUMBLEWEEDS for the preview, in collection `col`, over the loop (configure() first): crossings at random
    times `gap` seconds apart, each on a random line across the floor (arena z in `lines`, the wind's way +x with a
    little spread), a random model and a random motion (from a shuffled bag); never more than `most` at once (a crossing that would make
    three waits for the next free moment). The part of a crossing past the loop's end wraps to its start on a twin.
    Returns stats: crossings, the share of the loop with at least one in view, the most at once."""
    rng = random.Random(rng_seed)
    meshes = {k: make_mesh(k, f"TW_Life_{k}") for k in models}
    L = LOOP / FPS
    plans = []  # (start s, frames)

    def busy(t0, dur):
        """How many crossings are under way at the worst moment of [t0, t0 + dur] (round the loop)."""
        worst = 0
        for k in range(int(dur * 2) + 1):
            t = (t0 + k * 0.5) % L
            n = sum(1 for s, fr, *_ in plans if (t - s) % L <= len(fr) / FPS)
            worst = max(worst, n)
        return worst

    bag = []  # the motions come out of a shuffled bag: random order, and all four turn up in every few crossings

    def next_motion():
        if not bag:
            bag.extend(rng.sample(list(motions), len(motions)))
        return bag.pop()

    t = rng.uniform(0.0, 3.0)
    while t < L:
        motion, model = next_motion(), rng.choice(models)
        frames = crossing(motion, rng.uniform(*lines), rng.uniform(-0.2, 0.2), rng)
        dur = len(frames) / FPS
        tries = 0
        while busy(t, dur) >= most and tries < 40:
            t += 0.5
            tries += 1
        if t >= L or tries >= 40:
            break
        plans.append((t, frames, motion, model))
        t += rng.uniform(*gap)
    made = []
    for c, (t0, frames, motion, model) in enumerate(plans):
        f_start = F0 + int(round(t0 * FPS))
        seq = [(f_start + i, pos, q, sq) for i, (pos, q, sq) in enumerate(frames)]
        for part, sub in ((0, [s for s in seq if s[0] < F0 + LOOP]), (1, [(s[0] - LOOP,) + s[1:] for s in seq if s[0] >= F0 + LOOP])):
            if len(sub) < 2:
                continue
            tag = f"{c:02d}{'b' if part else ''}_{model}{motion}"
            carrier = bpy.data.objects.new(f"Life_TumbleCarry{tag}", None)
            carrier.empty_display_size = 0.5
            o = bpy.data.objects.new(f"Life_Tumbleweed{tag}", meshes[model])
            col.objects.link(carrier)
            col.objects.link(o)
            o.parent = carrier
            o.visible_shadow = True
            keyed(carrier, o, sub)
            visible(o, sub[0][0], sub[-1][0] + 1)
            made.append(o)
    # what a player sees: the share of the loop with one or more on the floor, and the most at once
    on_floor = []
    for f in range(LOOP):
        t = f / FPS
        n = 0
        for s, fr, _, _ in plans:
            k = int(((t - s) % L) * FPS)
            if k < len(fr) and fr[k][0].z > 0:
                n += 1
        on_floor.append(n)
    return {"crossings": len(plans), "objects": len(made), "seen_share": round(sum(1 for n in on_floor if n) / LOOP, 2),
            "most_at_once": max(on_floor), "motions": sorted({p[2] for p in plans}), "models": sorted({p[3] for p in plans}),
            "mix": [f"{p[3]}{p[2]}" for p in plans]}


def repeat_base_loop(objects, base):
    """Make every keyed channel of these objects repeat every `base` frames (a CYCLES modifier over exactly F0 ..
    F0 + base, keys added at both ends where missing), so the tumbleweeds' longer loop (32 s, so the random crossings
    don't come back every 16 s) never freezes the 16 s life (leaves, blown sand, dust stopped half-way without it,
    found 2026-11-27). Returns how many channels it changed."""
    n = 0
    for o in objects:
        if not (o.animation_data and o.animation_data.action):
            continue
        for fc in curves_of(o):
            if any(m.type == "CYCLES" for m in fc.modifiers) or not len(fc.keyframe_points):
                continue
            if max(kp.co[0] for kp in fc.keyframe_points) > F0 + base + 1e-3:
                continue  # already keyed past the base loop: leave it
            for fr in (F0, F0 + base):
                if not any(abs(kp.co[0] - fr) < 1e-3 for kp in fc.keyframe_points):
                    fc.keyframe_points.insert(fr, fc.evaluate(fr), options={"FAST"})
            fc.modifiers.new("CYCLES")
            fc.update()
            n += 1
    return n
