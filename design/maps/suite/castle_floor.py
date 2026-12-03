"""MAP 4's FLOOR, CUT: THE COURTYARD (the owner's pick F, 2026-12-02: "rings of honey stone, two bands of red brick").
A SAMPLE for the played view (map4-2): the shapes are real, the colours are Blender's and get chosen on the floor in
the game's light later (LESSONS: a Blender colour does not carry into the game as the same number).

The three maps' method (meadow_floor.py, harbour_floor_cut.py): EVERY MATERIAL BOUNDARY IS GEOMETRY. The floor is cut
into pieces on one plane, each its own mesh with one flat colour, studs over everything:

  Floor_StoneA   honey limestone flags: the calm main material (big flags in rings, 12 to 15 studs deep, 13 to 24 long)
  Floor_StoneB   the same stone a step cooler and darker; Floor_StoneC a step warmer (neighbours share a palette and
                 differ in temperature and value, as Quarry's flags do)
  Floor_StoneWorn  flags worn pale and smooth WHERE FIGHTERS TREAD: the fight middle and the spawn ring, in stretches
  Floor_Joint    the sand-packed joints (a notch darker than the stone) and the sand showing in a few chipped corners;
                 chips only on worn flags (a chip has a reason)
  Floor_BrickA, Floor_BrickB   THE ONE ACCENT, ONE ROLE: two bands of red brick, soldier course. The outer band IS the
                 spawn ring (0.9 of the radius: every fighter starts on the red line), the inner one half-way in
  Floor_Kerb     the dark kerb stones that hold each brick band, and the edge course round the floor's end

THE MIDDLE: the king's crown seen from above (castle_emblem.py), the owner's pick for this map; without EMBLEM it is five plain slabs. Rings and brick are this map's own pattern (Map 1
turf and dirt paths, Map 2 irregular flags and sand, Map 3 snow and ice).

    import castle_floor; castle_floor.pieces()      # {piece: [polygon, ...]}, polygons as [(x, y), ...] counter-clockwise
    castle_floor.build()                            # in Blender: the meshes, in collection "Map4_floor (cut sample)"
    castle_floor.cameras()                          # in Blender: a fighter with a sword on the floor and three cameras

Axes here are Blender's (x east, y north, the castle is +y). For the game: Roblox x = x, z = -y.
In this sample the joints are one disc 0.03 under the flags; the game build cuts them as their own pieces on the plane.
"""
import math
import os
import random

R = 180.0
TAU = math.tau
JOINT = 0.7  # studs between flags
RINGS_IN = [0.0, 12.0, 24.0, 36.0, 48.0, 60.0, 72.0, 84.0]  # the flags inside the inner brick band
BAND_IN = (84.0, 90.0)
RINGS_OUT = [90.0, 103.8, 117.6, 131.4, 145.2, 159.0]
BAND_OUT = (159.0, 165.0)  # its middle is the spawn ring, 0.9 x 180
LAST = (165.0, 175.6)
EDGE = (176.2, 180.0)
C = {  # Blender look values (the game's are chosen on the floor, in its light)
    "StoneA": (200, 172, 124), "StoneB": (180, 154, 116), "StoneC": (204, 164, 108), "StoneWorn": (216, 194, 152),
    "Joint": (140, 112, 82),
    "BrickA": (160, 84, 66), "BrickB": (142, 72, 58), "Kerb": (128, 112, 96), "Gold": (206, 160, 82), "Blue": (78, 98, 136), "Steel": (160, 166, 172),
}


# where the fighting scuffs the middle: three lobes OFF the centre, so the wear never makes a pale bullseye in the rings
SCUFFS = ((-34.0, 20.0, 30.0), (36.0, -16.0, 32.0), (2.0, -52.0, 26.0))


def wear(x, y):
    """Where fighters tread, 0..1 and more: the fight middle and the spawn ring, broken up by a slow field."""
    r = math.hypot(x, y)
    slow = math.sin(x * 0.031 + 1.3) * math.sin(y * 0.027 + 0.4) + 0.6 * math.sin((x + y) * 0.019 + 2.2)
    mid = sum(math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (rad * rad)) for cx, cy, rad in SCUFFS)
    return 0.5 * min(1.0, mid) + 0.5 * math.exp(-((r - 162.0) / 13.0) ** 2) + 0.34 * slow


def _arc(r, a0, a1, step=2.4):
    n = max(1, math.ceil(abs(a1 - a0) * r / step))
    return [(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def _xy(pts):
    return [(r * math.cos(a), r * math.sin(a)) for r, a in pts]


def flag(r0, r1, a0, a1, chip=None):
    """One flag between two radii and two angles. chip = (corner 0 | 1, depth): an outer corner broken off."""
    outer = _arc(r1, a0, a1)
    if chip:
        corner, d = chip
        da = d / r1
        if corner == 0:
            outer = [(r1 - d, a0)] + [p for p in outer if p[1] > a0 + da * 0.999]
            outer.insert(1, (r1, a0 + da))
        else:
            outer = [p for p in outer if p[1] < a1 - da * 0.999] + [(r1, a1 - da), (r1 - d, a1)]
    inner = _arc(r0, a1, a0) if r0 > 0.01 else [(0.0, 0.0)]
    return _xy(outer + inner)


def middle(i, r):
    """The five stones of the middle, laid ACROSS it as plain slabs (map4s-1: cut as five slices they read as a cartwheel from a fighter's
    eye, and no map has a centre medallion). Slab i of the disc of radius r, in a frame turned 25 degrees; joints JOINT wide."""
    g = JOINT / 2
    cuts = [((-99, -4.6), (-99, 99)), ((-4.6, 3.4), (-99, 1.6)), ((-4.6, 3.4), (1.6, 99)), ((3.4, 99), (-99, -2.4)), ((3.4, 99), (-2.4, 99))]
    (v0, v1), (u0, u1) = cuts[i]
    poly = [(math.cos(k / 36 * TAU) * r, math.sin(k / 36 * TAU) * r) for k in range(36)]
    for ax, at, sg in ((1, v0 + g, 1), (1, v1 - g, -1), (0, u0 + g, 1), (0, u1 - g, -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = sg * (a[ax] - at), sg * (b[ax] - at)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poly = out
    c, n = math.cos(math.radians(25)), math.sin(math.radians(25))
    return [(x * c - y * n, x * n + y * c) for x, y in poly]


def pieces(seed=41):
    rng = random.Random(seed)
    out = {k: [] for k in ("StoneA", "StoneB", "StoneC", "StoneWorn", "BrickA", "BrickB", "Kerb")}
    chips = 0

    def ring(r0, r1, lo=13.0, hi=24.0, tone=None):
        nonlocal chips
        ra, rb = r0 + JOINT / 2, r1 - JOINT / 2
        rm = (ra + rb) / 2
        if r0 < 0.01:
            ra = 0.0
            cuts = sorted(rng.random() for _ in range(5))
            lens = [(cuts[(i + 1) % 5] - cuts[i]) % 1.0 for i in range(5)]
            lens = [0.14 + 0.3 * v for v in lens]
        else:
            lens = []
            while sum(lens) < TAU * rm:
                lens.append(rng.uniform(lo, hi))
        k = TAU / sum(lens)
        a = rng.random() * TAU
        for nth, ln in enumerate(lens):
            a0, a1 = a, a + ln * k
            a = a1
            g = (JOINT / 2) / max(rm, 4.0)
            am = (a0 + a1) / 2
            w = wear(rm * math.cos(am), rm * math.sin(am)) + rng.uniform(-0.25, 0.25)
            t = rng.random()  # worn only in patches (never a whole ring or a pale disc: no medallion, no target)
            key = tone or ("StoneWorn" if w > 0.55 else ("StoneA" if t < 0.5 else "StoneB" if t < 0.8 else "StoneC"))
            chip = None
            if key == "StoneWorn" and r0 > 20 and rng.random() < 0.16:
                chip = (rng.randrange(2), rng.uniform(1.6, 2.8))
                chips += 1
            out[key].append(middle(nth, rb) if r0 < 0.01 else flag(ra, rb, a0 + g, a1 - g, chip))

    def band(r0, r1):
        for ka, kb in ((r0, r0 + 0.85), (r1 - 0.85, r1)):  # the kerbs: long stones with a hair of joint between
            n = max(8, round(TAU * ka / 9.0))
            off = rng.random()
            for i in range(n):
                a0, a1 = (i + off) * TAU / n, (i + 1 + off) * TAU / n
                g = 0.12 / ka
                out["Kerb"].append(flag(ka + 0.05, kb - 0.05, a0 + g, a1 - g))
        ba, bb = r0 + 1.1, r1 - 1.1
        n = round(TAU * (ba + bb) / 2 / 2.9)
        for i in range(n):  # the bricks, soldier course
            a0, a1 = i * TAU / n, (i + 1) * TAU / n
            g = 0.15 / ba
            out["BrickA" if rng.random() < 0.6 else "BrickB"].append(flag(ba, bb, a0 + g, a1 - g))

    for i in range(len(RINGS_IN) - 1):
        ring(RINGS_IN[i], RINGS_IN[i + 1])
    band(*BAND_IN)
    for i in range(len(RINGS_OUT) - 1):
        ring(RINGS_OUT[i], RINGS_OUT[i + 1])
    band(*BAND_OUT)
    ring(*LAST)
    ring(EDGE[0] - JOINT / 2, EDGE[1] + JOINT / 2, 18.0, 28.0, tone="Kerb")  # the edge course: the floor's end reads
    pieces.chips = chips
    return out


EMBLEM = "crown"  # THE CENTREPIECE, his pick B (2026-12-02, Map 4 sheets/19): castle_emblem.py DESIGNS, inside the first three rings; None = five plain slabs


def ordered(emblem=None):
    """Every piece of the floor as (key, polygon), in order: a later one lies over the earlier (the centrepiece's inlays)."""
    emblem = emblem or EMBLEM
    out = []
    for key, polys in pieces().items():
        for q in polys:
            if not emblem or max(math.hypot(*p) for p in q) > 36.2:
                out.append((key, q))
    if emblem:
        import castle_emblem

        out += castle_emblem.DESIGNS[emblem]()
    return out


def arc_step(r, a0, a1, step=None):
    """_arc with a longer step (half the triangles): 5 studs at the rim (0.02 off the circle), shorter on the small inner rings."""
    n = max(1, math.ceil(abs(a1 - a0) * r / min(5.0, 1.1 + r * 0.045)))
    return [(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def cut(emblem=None):
    """THE GAME's FLOOR (Blender's Python): every piece on ONE plane, sharing its outlines: {key: [three corners, ...]}, the joints too."""
    global _arc
    from collections import defaultdict

    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt

    _arc = arc_step
    P2, faces, keys = [], [], []

    def poly(pts, key):
        i0 = len(P2)
        P2.extend(Vector(p) for p in pts)
        faces.append(list(range(i0, i0 + len(pts))))
        keys.append(key)

    poly([(math.cos(i / 240 * TAU) * R, math.sin(i / 240 * TAU) * R) for i in range(240)], "Joint")
    for key, q in ordered(emblem):
        if key == "Kerb" and max(math.hypot(*p) for p in q) > R - 0.2:  # the edge course: its outer end runs to the rim itself
            q = [(x * (R - 0.02) / math.hypot(x, y), y * (R - 0.02) / math.hypot(x, y)) if math.hypot(x, y) > R - 0.2 else (x, y) for x, y in q]
        area = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
        poly(q if area > 0 else q[::-1], key)
    V, _E, F, _ov, _oe, of = delaunay_2d_cdt(P2, [], faces, 1, 1e-4, True)
    floor = defaultdict(list)
    for f, orig in zip(F, of):
        if not orig:
            continue
        t = [V[i] for i in f]
        area = (t[1].x - t[0].x) * (t[2].y - t[0].y) - (t[1].y - t[0].y) * (t[2].x - t[0].x)
        if abs(area) < 1e-5:
            continue
        if area < 0:
            t.reverse()
        floor[keys[max(orig)]].append([(v.x, v.y, 0.0) for v in t])
    return floor


def counts(p=None):
    p = p or pieces()
    return {k: (len(v), sum(len(q) - 2 for q in v)) for k, v in p.items()}  # piece -> (polygons, triangles)


# ------------------------------------------------------------------------------------------------- Blender
COLLECTION = "Map4_floor (cut sample)"
HERE = os.path.dirname(os.path.abspath(__file__))
STUDS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))


def _lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


def _material(bpy, key, rough):
    name = "Map4_Floor_" + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = rough
    L = nt.links
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")  # the game's stud overlay: one stud a square (the previews' way)
    mp.inputs["Scale"].default_value = (1 / 8, 1 / 8, 1 / 8)
    st = nt.nodes.new("ShaderNodeTexImage")
    st.image = bpy.data.images.load(STUDS, check_existing=True)
    st.image.colorspace_settings.name = "Non-Color"
    st.extension = "REPEAT"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = 0.55 / (128.0 / 255.0)
    mul.inputs[2].default_value = 0.45
    grain = nt.nodes.new("ShaderNodeTexNoise")  # a restrained grain inside each piece (the game: a fine tile a material)
    grain.inputs["Scale"].default_value = 0.9 if key.startswith("Stone") else 2.4
    grain.inputs["Detail"].default_value = 3.0
    gm = nt.nodes.new("ShaderNodeMapRange")
    gm.inputs["To Min"].default_value, gm.inputs["To Max"].default_value = 0.93, 1.07
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type, base.blend_type = "RGBA", "MULTIPLY"
    base.inputs["Factor"].default_value = 1.0
    base.inputs["A"].default_value = _lin(C[key])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], st.inputs["Vector"])
    L.new(st.outputs["Color"], mul.inputs[0])
    L.new(tc.outputs["Object"], grain.inputs["Vector"])
    L.new(grain.outputs[0], gm.inputs["Value"])
    L.new(gm.outputs["Result"], base.inputs["B"])
    L.new(base.outputs["Result"], mix.inputs["A"])
    L.new(mul.outputs[0], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    fog = bpy.data.node_groups.get("HT_Fog")
    if fog:
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = fog
        L.new(p.outputs[0], g.inputs[0])
        L.new(g.outputs[0], out.inputs["Surface"])
    else:
        L.new(p.outputs[0], out.inputs["Surface"])
    return m


def build(hide=("Arena_Floor",)):
    """The cut floor into the open scene; the look's painted disc (Arena_Floor) is hidden, not removed."""
    import bmesh
    import bpy

    sc = bpy.context.scene
    old = bpy.data.collections.get(COLLECTION)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(COLLECTION)
    sc.collection.children.link(col)
    p = pieces()
    rough = {"StoneWorn": 0.6, "BrickA": 0.8, "BrickB": 0.8}
    made = {}
    for key, polys in p.items():
        bm = bmesh.new()
        for poly in polys:
            vs = [bm.verts.new((x, y, 0.0)) for x, y in poly]
            bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        me = bpy.data.meshes.new("Floor_" + key)
        bm.to_mesh(me)
        made[key] = len(bm.faces)
        bm.free()
        o = bpy.data.objects.new("Floor_" + key, me)
        col.objects.link(o)
        me.materials.append(_material(bpy, key, rough.get(key, 0.85)))
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=160, radius=R)
    me = bpy.data.meshes.new("Floor_Joint")
    bm.to_mesh(me)
    made["Joint"] = 158
    bm.free()
    o = bpy.data.objects.new("Floor_Joint", me)
    o.location = (0, 0, -0.03)
    col.objects.link(o)
    me.materials.append(_material(bpy, "Joint", 0.95))
    hidden = []
    for n in hide:
        h = bpy.data.objects.get(n)
        if h:
            h.hide_render = True
            h.hide_set(True)
            hidden.append(n)
    sc["map4_2_hidden_standins"] = ",".join(hidden)
    return {"triangles": made, "total": sum(made.values()), "chips": pieces.chips, "hidden": hidden}


def cameras():
    """A fighter with a sword on the floor and the three ways the floor is judged (the game camera's own frame:
    12 studs behind, 7.7 up, 13.5 degrees down, field of view 70)."""
    import bmesh
    import bpy
    from mathutils import Vector

    sc = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION)

    def mat(name, rgb, rough=0.8):
        m = bpy.data.materials.get(name)
        if m:
            return m
        m = bpy.data.materials.new(name)
        try:
            m.use_nodes = True
        except Exception:
            pass
        p = m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value = _lin(rgb)
        p.inputs["Roughness"].default_value = rough
        return m

    def box(name, size, loc, m, yaw):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        col.objects.link(o)
        me.materials.append(m)
        o.location, o.rotation_euler = loc, (0, 0, yaw)
        return o

    def fighter(x, y, yaw, shirt):
        c, s = math.cos(yaw), math.sin(yaw)

        def at(lx, ly):
            return x + lx * c - ly * s, y + lx * s + ly * c

        sk, pa, sh = mat("F_skin", (234, 184, 146)), mat("F_pants", (40, 48, 70)), mat("F_shirt_%d" % shirt[0], shirt)
        for side in (-0.5, 0.5):
            box("F_Leg", (0.95, 0.95, 2.0), at(side, 0) + (1.0,), pa, yaw)
            box("F_Arm", (0.95, 0.95, 2.0), at(side * 3.0, 0) + (3.0,), sk, yaw)
        box("F_Torso", (2.0, 1.0, 2.0), (x, y, 3.0), sh, yaw)
        box("F_Head", (1.2, 1.2, 1.2), (x, y, 4.65), sk, yaw)
        o = box("F_Sword", (0.22, 0.5, 4.2), at(1.5, 0.9) + (3.6,), mat("F_steel", (200, 204, 212), 0.3), yaw)
        o.rotation_euler = (-0.9, 0, yaw)
        box("F_Hilt", (1.1, 0.3, 0.3), at(1.5, 0.3) + (2.3,), mat("F_gold", (226, 178, 62), 0.4), yaw)

    def camera(name, eye, look, fov=70.0):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        d = bpy.data.cameras.new(name)
        d.sensor_fit, d.clip_start, d.clip_end = "VERTICAL", 0.3, 30000
        d.angle_y = math.radians(fov)
        o = bpy.data.objects.new(name, d)
        col.objects.link(o)
        o.location = eye
        o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        return o

    def behind(name, x, y, heading, shirt):
        fighter(x, y, heading - math.pi / 2, shirt)
        hx, hy = math.cos(heading), math.sin(heading)
        eye = Vector((x - hx * 12.0, y - hy * 12.0, 7.7))
        look = eye + Vector((hx * math.cos(0.236), hy * math.cos(0.236), -math.sin(0.236))) * 50.0
        camera(name, eye, look)

    behind("Look_Floor_Centre", -8.0, -44.0, math.radians(58), (196, 40, 28))  # an exchange near the middle
    a = math.radians(250)
    behind("Look_Floor_Spawn", math.cos(a) * 162, math.sin(a) * 162, a + math.pi, (40, 92, 180))  # on the red line
    fighter(66.0, -52.0, 2.2, (60, 150, 80))
    camera("Look_Floor_Boot", (78.0, -64.0, 2.6), (40.0, -30.0, 0.0), 60.0)  # boot height, across the inner band
    camera("Look_Floor_Over", (0.0, -1.0, 470.0), (0.0, 0.0, 0.0), 50.0)  # straight down: rings and roads check only
    return ["Look_Floor_Centre", "Look_Floor_Spawn", "Look_Floor_Boot", "Look_Floor_Over"]


if __name__ == "__main__":
    p = pieces()
    n = counts(p)
    print({k: v for k, v in n.items()}, "triangles", sum(v[1] for v in n.values()), "chips", pieces.chips)
