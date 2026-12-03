"""Map 4 (the medieval map: castles, a colosseum as the arena): LOOK SHEET tiles, map4-1, 2026-12-01. A STAND-IN.

    blender -b --factory-startup -P castle_look.py -- --out=<folder> [--only=light|floor|landmark] [--res=75]

The owner's style (2026-12-01): "a kinda medival map, where theres castles, and a colloseum as the arena". My reading:
the circle of 180 is the colosseum's fighting floor; its stands are a BROKEN ring on their own islands (open sky
between them, so ring-outs stay); castle pieces on the islands beyond. Nothing medieval exists in the game, so what
he left open is judged on this quick stand-in (harbour_look.py's method: per-material distance fog, one eased sky
gradient, the studs over a painted floor image, blocky fighters). Rough boxes, NOT the look of the models.

Tiles: light A-D (fighter view, floor E); floor E-H (near the fighter, light A); landmark J-M (light A, floor E).
castle_look_sheet.py assembles the one sheet. Colours are Blender's: retuned in the game's light later (LESSONS).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector

ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
OUT = os.path.abspath(ARGS["out"])
os.makedirs(OUT, exist_ok=True)
RES = int(ARGS.get("res", 75))
HERE = os.path.dirname(os.path.abspath(__file__))
STUDS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))
R = 180.0
RNG = np.random.default_rng(4)
TAU = math.tau


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c)


# ---------------------------------------------------------------------------------------------------- materials + fog
def fog_group():
    ng = bpy.data.node_groups.new("HT_Fog", "ShaderNodeTree")
    ng.interface.new_socket(name="Shader", in_out="INPUT", socket_type="NodeSocketShader")
    ng.interface.new_socket(name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = ng.nodes
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    den = n.new("ShaderNodeValue")
    den.name = "Density"
    m1 = n.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    neg = n.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    m2 = n.new("ShaderNodeMath")
    m2.operation = "EXPONENT"
    m3 = n.new("ShaderNodeMath")
    m3.operation = "SUBTRACT"
    m3.inputs[0].default_value = 1.0
    m4 = n.new("ShaderNodeMath")
    m4.operation = "MULTIPLY"
    m4.inputs[1].default_value = 0.8
    em = n.new("ShaderNodeEmission")
    em.name = "FogColor"
    mix = n.new("ShaderNodeMixShader")
    L = ng.links
    L.new(cam.outputs["View Distance"], m1.inputs[0])
    L.new(den.outputs[0], m1.inputs[1])
    L.new(m1.outputs[0], neg.inputs[0])
    L.new(neg.outputs[0], m2.inputs[0])
    L.new(m2.outputs[0], m3.inputs[1])
    L.new(m3.outputs[0], m4.inputs[0])
    L.new(m4.outputs[0], mix.inputs[0])
    L.new(gi.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs[0])
    return ng


FOG = fog_group()
MATS = {}


def new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


def mat(name, rgb, rough=0.9, emit=None, emit_k=0.0, fog=True):
    key = (name, rgb, emit, emit_k)
    if key in MATS:
        return MATS[key]
    m = new_mat(name)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = lin(rgb) + (1.0,)
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = lin(emit) + (1.0,)
        p.inputs["Emission Strength"].default_value = emit_k
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    if fog:
        g = nt.nodes.new("ShaderNodeGroup")
        g.node_tree = FOG
        nt.links.new(p.outputs[0], g.inputs[0])
        nt.links.new(g.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(p.outputs[0], out.inputs["Surface"])
    MATS[key] = m
    return m


C = {
    "stone": (206, 190, 158), "stone_sh": (176, 160, 132), "stone_dk": (140, 126, 106), "rock": (118, 108, 100),
    "rock_dk": (84, 76, 74), "slate": (66, 84, 120), "tile": (168, 74, 56), "wood": (112, 80, 54),
    "wood_dk": (76, 54, 40), "iron": (58, 56, 60), "red": (176, 44, 40), "gold": (226, 178, 62),
    "blue": (48, 78, 150), "dark": (44, 38, 40), "grass": (104, 140, 84), "bell": (214, 164, 70),
    "dragon": (150, 44, 40), "dragon_dk": (96, 30, 34),
}
M = lambda k, rough=0.9: mat(k, C[k], rough)  # noqa: E731

# ----------------------------------------------------------------------------------------------------- mesh helpers
SC = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
GROUP = None  # the list new objects are also added to (a landmark's pieces)


def put(name, bm, m, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    me.materials.append(m)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if GROUP is not None:
        GROUP.append(o)
    return o


def box(name, size, loc, m, yaw=0.0, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    return put(name, bm, m, loc, rot or (0, 0, yaw))


def cyl(name, r1, r2, h, loc, m, seg=12, rot=(0, 0, 0), base=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    if base:
        for v in bm.verts:
            v.co.z += h / 2
    return put(name, bm, m, loc, rot)


def ico(name, r, loc, m, scale=(1, 1, 1), sub=2, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    return put(name, bm, m, loc, rot, scale)


def sector(name, r0, r1, z0, z1, a0, a1, m, seg=10):
    """A piece of a ring: between radii r0..r1, heights z0..z1, angles a0..a1 (radians), about the arena's centre."""
    bm = bmesh.new()
    rows = []
    for k in range(seg + 1):
        a = a0 + (a1 - a0) * k / seg
        c, s = math.cos(a), math.sin(a)
        rows.append([bm.verts.new((r * c, r * s, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for k in range(seg):
        p, q = rows[k], rows[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((p[i], p[j], q[j], q[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return put(name, bm, m)


def tri(name, pts, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    return put(name, bm, m, loc, rot)


def at(cx, cy, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def island(cx, cy, top, r, seed, green=True):
    rng = np.random.default_rng(seed)
    yaw = rng.random() * 6.28
    cyl("Isl_Band", r, r * 0.96, 12, (cx, cy, top - 12), M("rock"), seg=11, rot=(0, 0, yaw))
    cyl("Isl_Under", r * 0.96, r * 0.14, r * 1.0, (cx, cy, top - 12 - r * 0.5), M("rock_dk"), seg=9,
        rot=(math.pi, 0, yaw), base=False)
    for k in range(4):
        a = yaw + k * 1.6 + rng.random()
        ico("Isl_Lump", r * 0.28, (cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6, top - 12 - r * 0.22),
            M("rock"), scale=(1.0, 0.8, 1.2), sub=1, rot=(rng.random(), rng.random(), rng.random()))
    if green:
        cyl("Isl_Top", r * 1.01, r * 1.0, 1.5, (cx, cy, top - 1.2), M("grass"), seg=20)


def merlons(cx, cy, z, w, d, m, yaw=0.0, every=9.0, size=(5.0, 5.0, 6.0)):
    """Battlements round a w x d rectangle's top."""
    for side, n_len, fixed in ((0, w, -d / 2), (0, w, d / 2), (1, d, -w / 2), (1, d, w / 2)):
        n = max(2, int(n_len / every))
        for k in range(n + 1):
            t = -n_len / 2 + n_len * k / n
            lx, ly = (t, fixed) if side == 0 else (fixed, t)
            px, py = at(cx, cy, yaw, lx, ly)
            box("Merlon", size, (px, py, z + size[2] / 2), m, yaw)


def round_tower(x, y, z, r, h, roof=None, roof_h=None):
    cyl("Tower", r, r * 0.94, h, (x, y, z), M("stone"), seg=14)
    cyl("Tower_Crown", r * 1.14, r * 1.14, 9, (x, y, z + h), M("stone_sh"), seg=14)
    for k in range(8):
        a = k * TAU / 8
        box("Merlon", (r * 0.32, r * 0.32, 6), (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z + h + 12), M("stone"), a)
    if roof:
        cyl("Tower_Roof", r * 0.98, 0.3, roof_h or r * 2.2, (x, y, z + h + 9), M(roof), seg=14)
    for k in range(3):  # arrow slits toward the arena
        box("Slit", (2.2, 1.0, 9), (x, y - r * 0.97, z + h * (0.3 + 0.22 * k)), M("dark"))


def banner(x, y, z, h, col, yaw=0.0, w=9.0):
    box("Pole", (0.9, 0.9, h + 8), (x, y, z + (h + 8) / 2), M("wood_dk"))
    px, py = at(x, y, yaw, w / 2 + 0.6, 0)
    box("Banner", (w, 0.5, h), (px, py, z + 8 + h / 2), M(col), yaw)


# -------------------------------------------------------------------------------------------------- the floor paint
P = 2048
xs = (np.arange(P) + 0.5) / P * 2 * R - R
X, Y = np.meshgrid(xs, xs)  # [j (y), i (x)], row 0 = the south edge
RR = np.hypot(X, Y)
TH = np.arctan2(Y, X) % TAU
TAB = np.random.default_rng(11).random((512, 512))


def noise(cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((P // cell + 3, P // cell + 3))
    t = np.arange(P) / cell
    i0 = t.astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    fy, fx = f[:, None], f[None, :]
    a, b = g[np.ix_(i0, i0)], g[np.ix_(i0, i0 + 1)]
    c, d = g[np.ix_(i0 + 1, i0)], g[np.ix_(i0 + 1, i0 + 1)]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(cell, seed, octv=3):
    v, w, tot = 0.0, 1.0, 0.0
    for k in range(octv):
        v = v + w * noise(max(2, cell >> k), seed + k)
        tot += w
        w *= 0.5
    return v / tot


def grow(m, k):
    for _ in range(k):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def pick(val, palette):
    """Each block one of a few close colours (val in 0..1 per block)."""
    pal = np.array(palette, dtype=np.float32)
    return pal[np.minimum((val * len(palette)).astype(int), len(palette) - 1)]


def rings(w, arc, seed, jw=0.45):
    """Concentric rings of blocks: ring index, block index, a random value per block, the joints' mask."""
    k = (RR / w).astype(int)
    rmid = (k + 0.5) * w
    n = np.maximum(6, np.round(TAU * rmid / arc)).astype(int)
    off = np.random.default_rng(seed).random(64)[k % 64]
    u = (TH / TAU + off) * n
    j = np.floor(u).astype(int) % n
    fu = u - np.floor(u)
    joint = (np.minimum(RR - k * w, (k + 1) * w - RR) < jw) | (np.minimum(fu, 1 - fu) * (TAU * RR / n) < jw)
    return k, j, TAB[(k * 7 + seed) % 512, j % 512], joint


def ashlar(row_h, blk_w, seed, jw=0.4):
    row = np.floor(Y / row_h).astype(int)
    xo = X + (row % 2) * blk_w * 0.5
    col = np.floor(xo / blk_w).astype(int)
    joint = ((Y % row_h) < jw) | ((xo % blk_w) < jw)
    return TAB[(row * 5 + seed) % 512, col % 512], joint


def basket(seed, jw=0.4):
    """Bricks 4 x 8 studs laid in pairs, each pair turned against its neighbour."""
    cx, cy = np.floor(X / 8).astype(int), np.floor(Y / 8).astype(int)
    hz = (cx + cy) % 2 == 0
    b = np.where(hz, np.floor((Y % 8) / 4), np.floor((X % 8) / 4)).astype(int)
    joint = ((X % 8) < jw) | ((Y % 8) < jw) | np.where(hz, (Y % 4) < jw, (X % 4) < jw)
    return TAB[(cx * 3 + b + seed) % 512, (cy * 5 + b * 17) % 512], joint


def floor_image(kind):
    img = np.zeros((P, P, 3), dtype=np.float32)
    if kind == "E":  # THE SAND PIT: sand over old paving, timber trapdoors
        img[:] = (202, 170, 116)
        img[fbm(220, 1) > 0.56] = (186, 152, 102)  # trodden, damper sand
        stone = (fbm(300, 5) > 0.61) | (np.hypot(X - 12, Y + 100) + (fbm(90, 8) - 0.5) * 30 < 20)
        val, joint = ashlar(10, 16, 3)
        st = pick(val, [(226, 214, 190), (216, 204, 180), (232, 222, 200)])
        st[joint] = (158, 142, 118)
        lip = grow(stone, 4) & ~stone
        img[lip] = (168, 134, 88)  # the sand thins and darkens where it meets the stone
        img[stone] = st[stone]
        for hx, hy in ((-8, -84), (72, 38), (-92, 30), (22, 112), (-44, -8), (96, -70), (-110, -78)):
            dx, dy = np.abs(X - hx), np.abs(Y - hy)
            hatch = (dx < 9) & (dy < 9)
            wood = np.where(((X - hx) % 3.0 < 0.35)[..., None], (78, 56, 40), (120, 86, 58)).astype(np.float32)
            img[hatch] = wood[hatch]
            img[hatch & ((dx > 7.8) | (dy > 7.8) | (np.abs(dy) < 0.5))] = (58, 54, 58)
    elif kind == "F":  # THE COURTYARD: rings of honey limestone, two bands of red brick
        k, j, val, joint = rings(12, 17, 2)
        img = pick(val, [(216, 186, 136), (204, 174, 126), (224, 196, 148), (208, 182, 138)])
        img[joint] = (150, 122, 90)
        for rc in (90.0, 156.0):
            band = np.abs(RR - rc) < 3.0
            n = int(TAU * rc / 3.2)
            u = TH / TAU * n
            br = pick(TAB[np.floor(u).astype(int) % 512, int(rc) % 512], [(156, 82, 64), (144, 74, 60), (168, 92, 70)])
            br[(u - np.floor(u)) < 0.12] = (190, 172, 148)
            img[band] = br[band]
            img[(np.abs(RR - rc) > 2.6) & band] = (120, 108, 94)
    elif kind == "G":  # THE TILTYARD: red clay brick, pale stone kerbs, sand in the worn places
        val, joint = basket(4)
        img = pick(val, [(166, 94, 70), (154, 86, 66), (176, 102, 76), (160, 98, 78)])
        img[joint] = (112, 70, 58)
        k, j, v2, j2 = rings(6, 11, 6)
        kerb = (np.abs(RR - 111) < 3.0) | (RR > R - 6)
        ks = pick(v2, [(214, 202, 178), (204, 192, 168), (222, 210, 188)])
        ks[j2] = (150, 138, 120)
        img[kerb] = ks[kerb]
        sand = (fbm(260, 9) > 0.62) & ~kerb
        img[grow(sand, 3) & ~sand & ~kerb] = (132, 80, 62)
        img[sand] = (220, 196, 148)
    else:  # H THE ROYAL FLOOR: cream and rose-grey marble in rings, one ring of blue stone
        k, j, val, joint = rings(18, 24, 5, 0.35)
        cream = pick(val, [(228, 220, 206), (220, 212, 198), (234, 228, 214)])
        rose = pick(val, [(190, 172, 170), (182, 164, 164), (198, 180, 176)])
        img = np.where(((k + j) % 2 == 0)[..., None], cream, rose)
        vein = np.abs(fbm(60, 20) - 0.5) < 0.012
        img[vein] = img[vein] * 0.9
        img[joint] = (150, 140, 134)
        band = np.abs(RR - 90) < 3.2
        n = int(TAU * 90 / 9)
        u = TH / TAU * n
        bl = pick(TAB[np.floor(u).astype(int) % 512, 9], [(52, 78, 142), (46, 70, 130), (60, 88, 152)])
        bl[(u - np.floor(u)) < 0.05] = (150, 140, 134)
        img[band] = bl[band]
    img *= (1.0 + (fbm(14, 30, 2) - 0.5) * 0.07)[..., None]  # a restrained grain
    img[RR > R - 2] *= 0.86  # the ground's end reads
    rgba = np.ones((P, P, 4), dtype=np.float32)
    rgba[..., :3] = (np.clip(img, 0, 255) / 255.0) ** 2.2
    bpy.data.images["HT_FloorPaint"].pixels.foreach_set(rgba.ravel())


def arena():
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=160, radius=R)
    m = new_mat("Floor")
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / (2 * R), 1 / (2 * R), 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.interpolation, tx.extension = "Closest", "EXTEND"
    tx.image = bpy.data.images.new("HT_FloorPaint", P, P, float_buffer=True)
    simg = bpy.data.images.load(STUDS, check_existing=True)
    simg.colorspace_settings.name = "Non-Color"
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (1 / 8, 1 / 8, 1 / 8)
    st = nt.nodes.new("ShaderNodeTexImage")
    st.image, st.extension = simg, "REPEAT"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = 0.55 / (128.0 / 255.0)
    mul.inputs[2].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    L = nt.links
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], tx.inputs["Vector"])
    L.new(tc.outputs["Object"], mp2.inputs["Vector"])
    L.new(mp2.outputs["Vector"], st.inputs["Vector"])
    L.new(st.outputs["Color"], mul.inputs[0])
    L.new(tx.outputs["Color"], mix.inputs["A"])
    L.new(mul.outputs[0], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = FOG
    L.new(p.outputs[0], g.inputs[0])
    L.new(g.outputs[0], nt.nodes.get("Material Output").inputs["Surface"])
    put("Arena_Floor", bm, m)
    cyl("Arena_Rim", R + 1.5, R + 1.0, 14, (0, 0, -14.05), M("stone_sh"), seg=64)
    cyl("Arena_Kerb", R + 2.4, R + 2.2, 2.0, (0, 0, -2.2), M("stone"), seg=64)
    cyl("Arena_Under", R + 1.0, 34, 210, (0, 0, -14 - 105), M("rock_dk"), seg=14, rot=(math.pi, 0, 0.2), base=False)
    for k in range(24):  # the pit wall's buttresses under the kerb
        a = k * TAU / 24
        box("Buttress", (7, 5, 30), (math.cos(a) * (R + 2.5), math.sin(a) * (R + 2.5), -17), M("stone_dk"), a + math.pi / 2)


arena()

# ------------------------------------------------------------------------------------------------- the stand-in world
FLAME = mat("flame", (255, 150, 40), 0.6, (255, 140, 40), 6.0, fog=False)
TORCH_LIGHTS = []


def torch(x, y, z, big=1.0, light=False):
    cyl("Torch_Post", 0.9 * big, 0.9 * big, 12 * big, (x, y, z), M("iron"), seg=6)
    cyl("Torch_Bowl", 1.2 * big, 2.6 * big, 2.5 * big, (x, y, z + 12 * big), M("iron"), seg=8)
    ico("Torch_Flame", 2.4 * big, (x, y, z + 16.5 * big), FLAME, scale=(1, 1, 1.5), sub=1)
    if light:
        d = bpy.data.lights.new("TorchL", "POINT")
        d.color = lin((255, 150, 70))
        d.shadow_soft_size = 4
        o = bpy.data.objects.new("TorchL", d)
        o.location = (x, y, z + 20 * big)
        SC.collection.objects.link(o)
        TORCH_LIGHTS.append(d)


def stand(ac, hw, seed):
    """One stretch of the colosseum's seating on its own island: centre angle ac, half-width hw (degrees)."""
    a0, a1 = math.radians(ac - hw), math.radians(ac + hw)
    sector("Stand_Rock", 226, 348, -40, -22, a0 - 0.02, a1 + 0.02, M("rock"), seg=12)
    for k in range(5):
        a = a0 + (a1 - a0) * (k + 0.5) / 5
        cyl("Stand_Under", 46, 5, 90 + 40 * RNG.random(), (math.cos(a) * 288, math.sin(a) * 288, -40 - 50), M("rock_dk"), seg=7,
            rot=(math.pi, 0, RNG.random()), base=False)
    sector("Stand_Podium", 232, 238, -22, 9, a0, a1, M("stone_sh"), seg=12)  # the wall facing the pit
    for t in range(6):
        sector("Stand_Tier", 238 + t * 14, 252 + t * 14, -22, 5 + t * 11, a0, a1, M("stone" if t % 2 == 0 else "stone_sh"), seg=12)
    sector("Stand_Wall", 322, 336, -22, 96, a0, a1, M("stone"), seg=12)
    sector("Stand_Cornice", 320, 338, 96, 101, a0, a1, M("stone_sh"), seg=12)
    n = int(hw * 2 / 6)
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s = math.cos(a), math.sin(a)
        if 0 < k < n:  # arches in the top gallery, seen from the pit
            box("Arch", (1.0, 13, 20), (c * 321.4, s * 321.4, 78), M("dark"), a)
            cyl("Arch_Top", 6.5, 6.5, 1.0, (c * 321.4, s * 321.4, 88), M("dark"), seg=12, rot=(0, math.pi / 2, a), base=False)
        box("Merlon", (9, 6, 7), (c * 329, s * 329, 104.5), M("stone"), a)
        if k % 2 == 0:
            banner(c * 329, s * 329, 108, 24, ("red", "gold", "blue")[(k // 2 + seed) % 3], a + math.pi / 2)
    for k in range(3):  # stair doors through the seats
        a = a0 + (a1 - a0) * (k + 0.5) / 3
        box("Door", (1.0, 9, 12), (math.cos(a) * 265.4, math.sin(a) * 265.4, 22), M("dark"), a)
    for a in (a0 + 0.03, a1 - 0.03):
        torch(math.cos(a) * 235, math.sin(a) * 235, 9, 1.6, light=True)
    for k in range(1, 4):
        a = a0 + (a1 - a0) * k / 4
        torch(math.cos(a) * 235, math.sin(a) * 235, 9, 1.2)


# the stands: a broken ring. North stays open on the castle, south on the lobby's side; open sky between every two.
for i, (ac, hw) in enumerate(((28, 24), (152, 24), (-32, 22), (212, 22))):
    stand(ac, hw, i)

# the great castle, north
KX, KY, KZ = 150.0, 720.0, 40.0
island(KX, KY, KZ, 210, 2)
box("Keep", (110, 100, 170), (KX, KY, KZ + 85), M("stone"))
merlons(KX, KY, KZ + 170, 110, 100, M("stone"), every=12, size=(7, 7, 8))
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    round_tower(KX + sx * 62, KY + sy * 56, KZ, 24, 200, "slate", 70)
GT = (KX - 20, KY + 10)  # the great tower
round_tower(GT[0], GT[1], KZ, 30, 300, "slate", 95)
banner(GT[0], GT[1], KZ + 404, 26, "red", 0.3, 20)
for sx in (-1, 1):  # the curtain wall and its gate towers
    box("Curtain", (130, 14, 60), (KX + sx * 120, KY - 120, KZ + 30), M("stone_sh"))
    merlons(KX + sx * 120, KY - 120, KZ + 60, 130, 14, M("stone"), every=11)
    round_tower(KX + sx * 185, KY - 120, KZ, 20, 110, "tile", 50)
    round_tower(KX + sx * 30, KY - 122, KZ, 17, 95, "tile", 42)
box("Gate", (44, 10, 52), (KX, KY - 123, KZ + 26), M("dark"))
for bx in (-34, 34):
    banner(KX + bx, KY - 132, KZ + 60, 30, "gold" if bx < 0 else "red", 0.0, 12)
# outer towers and a village wall on far islands
for cx, cy, top, r, kind in ((-470, 520, 60, 80, "tile"), (520, 430, 30, 90, "slate"), (-640, 150, 90, 70, "slate"),
                             (650, -60, 70, 75, "tile"), (-330, 880, 110, 90, "slate"), (560, 900, 80, 100, "tile")):
    island(cx, cy, top, r, int(abs(cx) + cy))
    round_tower(cx, cy, top, r * 0.3, r * 1.9, kind, r * 0.75)
    box("Hall", (r * 0.8, r * 0.5, r * 0.5), (cx + r * 0.45, cy - r * 0.2, top + r * 0.25), M("stone_sh"), 0.4)
    banner(cx - r * 0.5, cy - r * 0.4, top, 22, "red", 0.5)
# the landmark's own island (north-west of the keep, in the open north gap)
LX, LY, LZ = -150.0, 600.0, 30.0
island(LX, LY, LZ, 100, 9)

CLOUD = mat("cloud", (250, 250, 250), 1.0, (255, 255, 255), 0.15)
for k in range(22):
    a = RNG.random() * TAU
    d = 1300 + RNG.random() * 1100
    s = 70 + RNG.random() * 90
    ico("Cloud", s, (math.cos(a) * d, abs(math.sin(a)) * d + 200, 420 + RNG.random() * 520), CLOUD,
        scale=(2.2, 1.2, 0.26), sub=2, rot=(0, 0, RNG.random() * 3))
for k in range(16):  # the cloud floor far below
    a = RNG.random() * TAU
    d = 300 + RNG.random() * 1300
    ico("Cloud_Low", 220, (math.cos(a) * d, math.sin(a) * d, -420 - RNG.random() * 200), CLOUD, scale=(1.8, 1.3, 0.3), sub=2)

# ------------------------------------------------------------------------------------------------- the four landmarks
LAND = {k: [] for k in "JKLM"}

GROUP = LAND["J"]  # J THE GREAT TREBUCHET: the arm swings over and throws, then winds back
W_, WD = M("wood"), M("wood_dk")
for sx in (-1, 1):
    for lean in (-1, 1):
        box("Treb_Leg", (16, 16, 215), (LX + sx * 34, LY + lean * 38, LZ + 98), W_, rot=(lean * 0.36, 0, 0))
    box("Treb_Sill", (16, 170, 12), (LX + sx * 34, LY, LZ + 5), WD)
box("Treb_Axle", (84, 7, 7), (LX, LY, LZ + 196), M("iron"))
ARM_T = 0.62  # radians up from level, the long end toward the arena (south)
arm_dir = Vector((0, -math.cos(ARM_T), math.sin(ARM_T)))
pivot = Vector((LX, LY, LZ + 196))
box("Treb_Arm", (15, 330, 18), pivot + arm_dir * 95, W_, rot=(-ARM_T, 0, 0))
cw = pivot - arm_dir * 70
box("Treb_Weight", (58, 58, 64), cw + Vector((0, 0, -44)), M("stone_dk"))
box("Treb_Hanger", (6, 6, 40), cw + Vector((0, 0, -12)), M("iron"))
tip = pivot + arm_dir * 260
box("Treb_Sling", (3.0, 3.0, 80), tip + Vector((0, -14, 38)), WD, rot=(0.35, 0, 0))
ico("Treb_Stone", 20, tip + Vector((0, -30, 80)), M("rock"), sub=1)
banner(LX + 34, LY + 38, LZ + 200, 26, "red", 0.2, 14)

GROUP = LAND["K"]  # K THE BELL TOWER: the great bell swings and tolls
box("Bell_Shaft", (62, 62, 300), (LX, LY, LZ + 150), M("stone"))
box("Bell_Belt", (68, 68, 8), (LX, LY, LZ + 150), M("stone_sh"))
box("Bell_Floor", (70, 70, 8), (LX, LY, LZ + 304), M("stone_sh"))
for sx in (-1, 1):
    for sy in (-1, 1):
        box("Bell_Pillar", (11, 11, 76), (LX + sx * 27, LY + sy * 27, LZ + 346), M("stone"))
box("Bell_Lintel", (70, 70, 9), (LX, LY, LZ + 388), M("stone_sh"))
cyl("Bell_Roof", 54, 0.3, 90, (LX, LY, LZ + 392), M("tile"), seg=4, rot=(0, 0, math.pi / 4))
box("Bell_Beam", (64, 5, 5), (LX, LY, LZ + 378), WD)
cyl("Bell", 27, 10, 44, (LX + 8, LY, LZ + 352), mat("bell", C["bell"], 0.35), seg=14, rot=(0, 0.42, 0), base=False)
ico("Bell_Clapper", 4.5, (LX + 20, LY, LZ + 330), M("iron"), sub=1)
for k in range(4):
    box("Slit", (3, 1.0, 14), (LX, LY - 31.2, LZ + 60 + k * 60), M("dark"))
merlons(LX, LY, LZ + 308, 70, 70, M("stone"), every=14, size=(6, 6, 7))

GROUP = LAND["L"]  # L THE DRAGON: it wheels round the great tower, lands on it, takes off again
DR, DK = M("dragon"), M("dragon_dk")
dc = Vector((GT[0] - 130, GT[1] - 280, KZ + 330))
yaw = 0.55
roll = 0.38


def dpt(lx, ly, lz):
    v = Vector((lx, ly, lz))
    v.rotate(Euler((0, roll, yaw)))
    return dc + v


ico("Dr_Body", 20, dc, DR, scale=(2.6, 1.0, 0.9), sub=2, rot=(0, roll, yaw))
cyl("Dr_Tail", 11, 0.6, 96, dpt(-88, 0, -2), DR, seg=7,
    rot=(0, -math.pi / 2, yaw), base=False)
cyl("Dr_Neck", 10, 6, 46, dpt(60, 0, 10), DR, seg=7, rot=(0, math.pi / 2 - 0.35, yaw), base=False)
box("Dr_Head", (26, 13, 12), dpt(92, 0, 20), DK, yaw)
for s in (-1, 1):
    box("Dr_Horn", (10, 2.5, 2.5), dpt(84, s * 5, 28), M("gold"), yaw)
    tri("Dr_Wing", [dpt(26, s * 12, 6), dpt(8, s * 118, 44), dpt(-52, s * 62, 16), dpt(-30, s * 12, 4)], DK)
    tri("Dr_Wing2", [dpt(8, s * 118, 44), dpt(-12, s * 150, 30), dpt(-52, s * 62, 16)], DR)

GROUP = LAND["M"]  # M THE GREAT FIRE: a giant bowl of flame on a tower; it flickers, flares and throws sparks
cyl("Fire_Tower", 36, 30, 250, (LX, LY, LZ), M("stone"), seg=14)
cyl("Fire_Crown", 40, 40, 10, (LX, LY, LZ + 250), M("stone_sh"), seg=14)
for k in range(10):
    a = k * TAU / 10
    box("Merlon", (9, 9, 9), (LX + math.cos(a) * 36, LY + math.sin(a) * 36, LZ + 264), M("stone"), a)
cyl("Fire_Bowl", 22, 52, 30, (LX, LY, LZ + 262), M("iron"), seg=14)
FIRE_Y = mat("fire_y", (255, 220, 110), 0.6, (255, 200, 80), 3.0, fog=False)
FIRE_O = mat("fire_o", (255, 130, 40), 0.6, (255, 110, 30), 2.2, fog=False)
for k, (dx, dy, r, h) in enumerate(((0, 0, 40, 2.0), (-16, 8, 26, 2.4), (18, -6, 24, 2.2), (4, 14, 20, 2.8), (-6, -14, 18, 2.6))):
    ico("Fire_Flame", r, (LX + dx, LY + dy, LZ + 300 + r * h * 0.45), FIRE_O if k else FIRE_Y, scale=(1, 1, h), sub=2)
ico("Fire_Core", 24, (LX, LY, LZ + 318), FIRE_Y, scale=(1, 1, 2.4), sub=2)
for k in range(26):
    ico("Fire_Spark", 2.2, (LX + RNG.uniform(-50, 50), LY + RNG.uniform(-50, 50), LZ + 380 + RNG.random() * 150), FIRE_Y, sub=1)
fd = bpy.data.lights.new("FireL", "POINT")
fd.color, fd.energy, fd.shadow_soft_size = lin((255, 150, 60)), 2.0e7, 30
fo = bpy.data.objects.new("FireL", fd)
fo.location = (LX, LY - 30, LZ + 360)
SC.collection.objects.link(fo)
LAND["M"].append(fo)
for k in range(3):
    box("Slit", (3, 1.0, 14), (LX, LY - 35.5, LZ + 60 + k * 60), M("dark"))
GROUP = None


def show_landmark(k):
    for key, objs in LAND.items():
        for o in objs:
            o.hide_render = key != k


def avatar(x, y, shirt, skin, pants, yaw=0.0):
    msh, msk, mpa = mat("shirt", shirt, 0.8), mat("skin", skin, 0.7), mat("pants", pants, 0.8)
    for side in (-0.5, 0.5):
        px, py = at(x, y, yaw, side, 0)
        box("Av_Leg", (0.95, 0.95, 2.0), (px, py, 1.0), mpa, yaw)
        px, py = at(x, y, yaw, side * 3.0, 0)
        box("Av_Arm", (0.95, 0.95, 2.0), (px, py, 3.0), msk, yaw)
    box("Av_Torso", (2.0, 1.0, 2.0), (x, y, 3.0), msh, yaw)
    box("Av_Head", (1.2, 1.2, 1.2), (x, y, 4.65), msk, yaw)


avatar(0.0, -150.0, (196, 40, 28), (234, 184, 146), (40, 48, 70))  # you, at the south spawn
avatar(-30.0, -60.0, (40, 92, 180), (124, 92, 70), (30, 30, 36), yaw=2.6)
avatar(46.0, -20.0, (236, 236, 232), (204, 142, 105), (70, 60, 50), yaw=3.6)
avatar(6.0, -103.0, (60, 150, 80), (255, 204, 153), (40, 40, 60), yaw=0.4)
avatar(-4.0, -99.0, (240, 180, 40), (160, 110, 80), (50, 50, 70), yaw=3.3)

# ------------------------------------------------------------------------------------------------------- light, sky
SUN_D = bpy.data.lights.new("Sun", "SUN")
SUN = bpy.data.objects.new("Sun", SUN_D)
SC.collection.objects.link(SUN)
W = bpy.data.worlds.new("Sky")
try:
    W.use_nodes = True
except Exception:
    pass
SC.world = W
wn = W.node_tree.nodes
for nd in list(wn):
    if nd.bl_idname != "ShaderNodeOutputWorld":
        wn.remove(nd)
wtc = wn.new("ShaderNodeTexCoord")
wsep = wn.new("ShaderNodeSeparateXYZ")
wramp = wn.new("ShaderNodeValToRGB")
wbg = wn.new("ShaderNodeBackground")
W.node_tree.links.new(wtc.outputs["Generated"], wsep.inputs[0])
W.node_tree.links.new(wsep.outputs["Z"], wramp.inputs["Fac"])
W.node_tree.links.new(wramp.outputs["Color"], wbg.inputs["Color"])
W.node_tree.links.new(wbg.outputs[0], wn["World Output"].inputs["Surface"])

LIGHTS = {
    "A": dict(name="Tournament day", sky=((214, 228, 238), (104, 162, 224), (36, 88, 184)), sky_k=1.0, sun=(46.0, -30.0),
              sun_rgb=(255, 244, 222), sun_k=2.5, fog=(196, 212, 232), den=0.0003, exp=0.0, torch=0.0, flame=2.0,
              cloud=(250, 250, 250), cloud_e=0.2),
    "B": dict(name="Golden evening", sky=((255, 206, 140), (238, 160, 140), (104, 120, 190)), sky_k=1.0, sun=(11.0, -78.0),
              sun_rgb=(255, 170, 100), sun_k=2.9, fog=(246, 196, 152), den=0.00036, exp=0.15, torch=2.0e5, flame=5.0,
              cloud=(255, 200, 160), cloud_e=0.25),
    "C": dict(name="Storm light", sky=((232, 216, 180), (116, 120, 146), (46, 50, 78)), sky_k=0.9, sun=(24.0, -42.0),
              sun_rgb=(255, 224, 164), sun_k=2.7, fog=(148, 150, 168), den=0.0005, exp=0.25, torch=1.5e5, flame=5.0,
              cloud=(70, 72, 92), cloud_e=0.0),
    "D": dict(name="Torchlit night", sky=((58, 70, 122), (24, 32, 80), (8, 10, 36)), sky_k=1.0, sun=(40.0, -20.0),
              sun_rgb=(140, 168, 255), sun_k=0.5, fog=(40, 50, 92), den=0.0004, exp=1.1, torch=1.4e5, flame=6.0,
              cloud=(40, 48, 84), cloud_e=0.05),
}


def set_light(k):
    L = LIGHTS[k]
    cr = wramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = 0.0
    cr.elements[0].color = lin(L["sky"][0]) + (1.0,)
    for pos, c in zip((0.22, 0.7), L["sky"][1:]):
        e = cr.elements.new(pos)
        e.color = lin(c) + (1.0,)
    wbg.inputs["Strength"].default_value = L["sky_k"]
    el, az = map(math.radians, L["sun"])
    SUN.rotation_euler = Euler((math.pi / 2 - el, 0.0, az), "XYZ")
    SUN_D.color, SUN_D.energy = lin(L["sun_rgb"]), L["sun_k"]
    SUN_D.angle = math.radians(10 if k == "C" else 1.5)
    FOG.nodes["Density"].outputs[0].default_value = L["den"]
    FOG.nodes["FogColor"].inputs["Color"].default_value = lin(L["fog"]) + (1.0,)
    for d in TORCH_LIGHTS:
        d.energy = L["torch"]
    FLAME.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = L["flame"]
    cp = CLOUD.node_tree.nodes["Principled BSDF"]
    cp.inputs["Base Color"].default_value = lin(L["cloud"]) + (1.0,)
    cp.inputs["Emission Color"].default_value = lin(L["cloud"]) + (1.0,)
    cp.inputs["Emission Strength"].default_value = L["cloud_e"]
    SC.view_settings.exposure = L["exp"]


CAMS = {
    "fighter": (Vector((0.0, -167.0, 9.5)), Vector((0.0, 300.0, 78.0)), 70.0),
    "near": (Vector((24.0, -134.0, 13.0)), Vector((0.0, -94.0, 0.5)), 62.0),
    "landmark": (Vector((0.0, -167.0, 9.5)), Vector((-20.0, 640.0, 250.0)), 52.0),
    "over": (Vector((0.0, -1.0, 470.0)), Vector((0.0, 0.0, 0.0)), 50.0),
}
cd = bpy.data.cameras.new("Cam")
cd.sensor_fit, cd.clip_start, cd.clip_end = "VERTICAL", 0.5, 30000
CAM = bpy.data.objects.new("Cam", cd)
SC.collection.objects.link(CAM)
SC.camera = CAM


def shoot(view, path):
    eye, look, fov = CAMS[view]
    CAM.location = eye
    CAM.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    cd.angle_y = math.radians(fov)
    SC.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path, flush=True)


SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"  # truer to the game than AgX, which washed the stone grey
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1280, 720, RES
SC.render.image_settings.file_format = "PNG"
try:
    SC.eevee.taa_render_samples = 32
    SC.eevee.use_shadows = True
except AttributeError:
    pass

only = ARGS.get("only", "")
if only in ("", "light"):
    floor_image("E")
    show_landmark("")
    for k in ARGS.get("lights", "ABCD"):
        set_light(k)
        shoot("fighter", os.path.join(OUT, f"light_{k}.png"))
if only in ("", "floor"):
    set_light(ARGS.get("floorlight", "A"))
    show_landmark("")
    for k in ARGS.get("floors", "EFGH"):
        floor_image(k)
        for view in ARGS.get("views", "near,over").split(","):
            shoot(view, os.path.join(OUT, f"floor_{k}_{view}.png"))
if only in ("", "landmark"):
    set_light(ARGS.get("landlight", "A"))
    floor_image("E")
    for k in ARGS.get("lands", "JKLM"):
        show_landmark(k)
        shoot("landmark", os.path.join(OUT, f"land_{k}.png"))
if "save" in ARGS:
    show_landmark("J")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "castle_look.blend"))
print("DONE", flush=True)
