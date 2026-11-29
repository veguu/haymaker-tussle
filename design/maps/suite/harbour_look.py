"""Map 3 "The Frozen Harbour": LOOK SHEETS (light and floor), map3-1, 2026-11-28. A stand-in scene, NOT the layout.

    blender -b --factory-startup -P harbour_look.py -- --out=<folder> [--only=light|floor] [--res=50]

The owner turned the old kite steppe into a SNOWY map and picked the frozen harbour round "a huge lighthouse shining
the arena and showing its flash onto the arena" (Arena Maps, MAP 3 IS SNOWY). Nothing snowy exists in the game yet, so
the look is judged on this quick Blender stand-in: the circle of 180 with the studs (Map 1's preview method), a huge
banded lighthouse whose lamp throws a beam that lands on the arena (a cone mesh + a spot light: the game will fake the
pool with a moving patch, a SpotLight only reaches 60 studs), snowy islands with huts, frozen boats, sheds and pines,
clouds below, blocky fighters for scale and skin contrast. Haze is a per-material distance fog (Roblox's Atmosphere
density does that job; an EEVEE world volume would hide the sky). The sky is ONE eased gradient (never a split).

Renders: light A-D x (fighter, high) on floor A; floor A-D x (feet, fighter) under light A. harbour_look_sheet.py
assembles the sheets and measures the floor. Colours here are Blender's: they are measured and retuned against the
picture in Studio later (LESSONS: a colour approved in a Blender picture lifts in the game).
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
RES = int(ARGS.get("res", 100))
HERE = os.path.dirname(os.path.abspath(__file__))
STUDS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))
R = 180.0  # the circle (Map 1's)
RNG = np.random.default_rng(3)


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
    den.outputs[0].default_value = 0.0008
    m1 = n.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m2 = n.new("ShaderNodeMath")
    m2.operation = "EXPONENT"
    m3 = n.new("ShaderNodeMath")
    m3.operation = "SUBTRACT"
    m3.inputs[0].default_value = 1.0
    neg = n.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    cap = n.new("ShaderNodeValue")
    cap.name = "Cap"
    cap.outputs[0].default_value = 0.8
    m4 = n.new("ShaderNodeMath")
    m4.operation = "MULTIPLY"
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
    L.new(cap.outputs[0], m4.inputs[1])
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
    "snow": (232, 238, 246), "snow_sh": (206, 216, 230), "rock": (92, 100, 116), "rock_dk": (66, 72, 88),
    "ice": (150, 196, 220), "icicle": (196, 226, 240), "white": (236, 234, 228), "red": (190, 52, 44),
    "dark": (52, 50, 56), "stone": (150, 146, 140), "wood": (120, 90, 64), "wood_dk": (86, 64, 48),
    "pine": (40, 76, 66), "pine_dk": (30, 58, 52), "teal": (52, 128, 132), "mustard": (214, 166, 60),
    "navy": (52, 70, 110), "brick": (156, 76, 60), "ochre": (190, 140, 82), "fish": (176, 184, 192),
    "glass": (255, 236, 190), "window": (255, 200, 120),
}


# ----------------------------------------------------------------------------------------------------- mesh helpers
SC = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def put(name, bm, m, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    me.materials.append(m)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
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


def prism(name, w, d, h, loc, m, yaw=0.0):
    """A gable roof: w along x (ridge), d across, h tall, base at loc."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z)) for x, y, z in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0))]
    t = [bm.verts.new((-w / 2, 0, h)), bm.verts.new((w / 2, 0, h))]
    for f in ((a[0], a[1], t[1], t[0]), (a[2], a[3], t[0], t[1]), (a[0], t[0], a[3]), (a[1], a[2], t[1]), (a[3], a[2], a[1], a[0])):
        bm.faces.new(f)
    return put(name, bm, m, loc, (0, 0, yaw))


def at(cx, cy, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


# -------------------------------------------------------------------------------------------------------- the pieces
def island(cx, cy, top, r, seed, ice=False):
    rng = np.random.default_rng(seed)
    yaw = rng.random() * 6.28
    cyl("Isl_Band", r, r * 0.97, 10, (cx, cy, top - 10), mat("rock", C["rock"]), seg=11, rot=(0, 0, yaw))
    cyl("Isl_Under", r * 0.97, r * 0.16, r * 0.95, (cx, cy, top - 10), mat("rock_dk", C["rock_dk"]), seg=9,
        rot=(math.pi, 0, yaw), base=False).location.z = top - 10 - r * 0.475
    for k in range(4):
        a = yaw + k * 1.6 + rng.random()
        ico("Isl_Lump", r * 0.28, (cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62, top - 10 - r * 0.22),
            mat("rock", C["rock"]), scale=(1.0, 0.8, 1.2), sub=1, rot=(rng.random(), rng.random(), rng.random()))
    if ice:
        cyl("Isl_Ice", r * 1.0, r * 0.99, 2.0, (cx, cy, top - 1.5), mat("ice_top", C["ice"], 0.25), seg=20)
        for k in range(5):
            a = rng.random() * 6.28
            q = r * (0.35 + 0.55 * rng.random())
            ico("Isl_Drift", r * 0.16, (cx + math.cos(a) * q, cy + math.sin(a) * q, top), mat("snow", C["snow"]),
                scale=(1.6, 1.0, 0.18), sub=2, rot=(0, 0, rng.random() * 3))
    else:
        ico("Isl_Snow", r, (cx, cy, top - 2.5), mat("snow", C["snow"]), scale=(1.03, 1.03, 0.07), sub=3)
    for k in range(int(r / 9)):
        a = rng.random() * 6.28
        h = 6 + rng.random() * 16
        cyl("Icicle", 1.6 + rng.random() * 1.4, 0.05, h, (cx + math.cos(a) * r * 0.96, cy + math.sin(a) * r * 0.96, top - 10),
            mat("icicle", C["icicle"], 0.2), seg=5, rot=(math.pi, 0, 0))


def pine(x, y, z, s=1.0):
    cyl("Pine_Trunk", 0.9 * s, 0.7 * s, 5 * s, (x, y, z), mat("wood_dk", C["wood_dk"]), seg=6)
    for k, (r, h, dz) in enumerate(((7.5, 10, 3.5), (6.0, 9, 9), (4.4, 8, 14))):
        cyl("Pine", r * s, 0.3 * s, h * s, (x, y, z + dz * s), mat("pine", C["pine"] if k % 2 == 0 else C["pine_dk"]), seg=7)
        cyl("Pine_Snow", r * 0.62 * s, 0.25 * s, h * 0.42 * s, (x, y, z + (dz + h * 0.5) * s), mat("snow", C["snow"]), seg=7)


def house(x, y, z, w, d, h, wall, roof, yaw=0.0, chimney=True):
    box("House", (w, d, h), (x, y, z + h / 2), mat("wall", wall), yaw)
    box("House_Plinth", (w + 1.2, d + 1.2, 1.6), (x, y, z + 0.8), mat("stone", C["stone"]), yaw)
    prism("Roof", w + 2.2, d + 2.4, h * 0.55, (x, y, z + h), mat("roof", roof), yaw)
    prism("Roof_Snow", w + 2.0, d + 2.0, h * 0.55, (x, y, z + h + 0.7), mat("snow", C["snow"]), yaw)
    for side in (-1, 1):
        for k in range(max(1, int(w / 8))):
            lx = -w / 2 + (k + 0.5) * w / max(1, int(w / 8))
            px, py = at(x, y, yaw, lx, side * (d / 2 + 0.05))
            box("Window", (2.0, 0.3, 2.4), (px, py, z + h * 0.55), mat("window", C["window"], 0.5, C["window"], 6.0), yaw)
    if chimney:
        px, py = at(x, y, yaw, w * 0.3, d * 0.15)
        box("Chimney", (2.4, 2.4, h * 0.7), (px, py, z + h + h * 0.35), mat("brick", C["brick"]), yaw)


def boat(x, y, z, yaw, hull, tilt=0.07):
    rot = (tilt, -tilt * 0.6, yaw)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 28, v.co.y * 9, v.co.z * 6))
        if v.co.x > 0:
            v.co.y *= 0.25 if v.co.z > 0 else 0.1
            v.co.x *= 1.25
            v.co.z += 1.0
    put("Boat_Hull", bm, mat("hull", hull), (x, y, z), rot)
    bx, by = at(x, y, yaw, -5, 0)
    box("Boat_Cabin", (9, 6.5, 5.5), (bx, by, z + 5.6), mat("white", C["white"]), rot=rot)
    box("Boat_CabinSnow", (9.6, 7.0, 0.9), (bx, by, z + 8.6), mat("snow", C["snow"]), rot=rot)
    mx, my = at(x, y, yaw, 4, 0)
    cyl("Boat_Mast", 0.5, 0.35, 24, (mx, my, z + 2), mat("wood", C["wood"]), seg=6, rot=rot)


def hut(x, y, z, col, yaw):
    box("Hut", (7, 6, 6), (x, y, z + 3), mat("hut", col), yaw)
    box("Hut_Roof", (8.4, 7.4, 0.8), (x, y, z + 6.6), mat("snow", C["snow"]), rot=(0.18, 0, yaw))
    px, py = at(x, y, yaw, 2, 1.5)
    cyl("Hut_Pipe", 0.4, 0.4, 3, (px, py, z + 6.6), mat("dark", C["dark"]), seg=6)
    hx, hy = at(x, y, yaw, 0, -6)
    cyl("Ice_Hole", 1.8, 1.8, 0.3, (hx, hy, z - 0.1), mat("hole", (30, 52, 70), 0.1), seg=10)


def warehouse(x, y, z, col, yaw):
    w, d, h = 52, 22, 18
    box("Shed", (w, d, h), (x, y, z + h / 2), mat("shed", col), yaw)
    prism("Shed_Roof", w + 2, d + 2.4, 8, (x, y, z + h), mat("snow", C["snow"]), yaw)
    px, py = at(x, y, yaw, -8, d / 2 + 0.1)
    box("Shed_Door", (10, 0.4, 12), (px, py, z + 6), mat("wood_dk", C["wood_dk"]), yaw)
    px, py = at(x, y, yaw, 12, d / 2 + 0.1)
    box("Window", (3, 0.3, 3), (px, py, z + 11), mat("window", C["window"], 0.5, C["window"], 6.0), yaw)


def rack(x, y, z, yaw):
    for side in (-1, 1):
        px, py = at(x, y, yaw, side * 8, 0)
        cyl("Rack_Post", 0.5, 0.5, 10, (px, py, z), mat("wood", C["wood"]), seg=5)
    box("Rack_Bar", (17, 0.8, 0.8), (x, y, z + 10), mat("wood", C["wood"]), yaw)
    box("Rack_Snow", (17, 1.2, 0.5), (x, y, z + 10.6), mat("snow", C["snow"]), yaw)
    for k in range(6):
        px, py = at(x, y, yaw, -6.5 + k * 2.6, 0)
        box("Fish", (0.9, 0.3, 3.6), (px, py, z + 7.8), mat("fish", C["fish"], 0.4), yaw)


def lighthouse(x, y, z):
    """Huge: about 370 studs from its island to the lamp (Map 1's windmill reads at a similar size)."""
    cyl("LH_Plinth", 44, 40, 16, (x, y, z), mat("stone", C["stone"]), seg=16)
    cyl("LH_PlinthSnow", 44.5, 41, 1.0, (x, y, z + 16), mat("snow", C["snow"]), seg=16)
    h, r0, r1, n = 340.0, 30.0, 18.0, 7
    for k in range(n):
        ra = r0 + (r1 - r0) * k / n
        rb = r0 + (r1 - r0) * (k + 1) / n
        cyl("LH_Band", ra, rb, h / n, (x, y, z + 16 + k * h / n), mat("lh", C["red"] if k % 2 else C["white"]), seg=20)
        for wv in range(2):
            a = 1.2 + wv * math.pi
            rr = (ra + rb) / 2 + 0.2
            box("LH_Window", (0.5, 3.0, 5.0), (x + math.cos(a) * rr * 0.99, y + math.sin(a) * rr * 0.99, z + 16 + (k + 0.5) * h / n),
                mat("dark", C["dark"]), a)
    top = z + 16 + h
    cyl("LH_Gallery", 27, 27, 4, (x, y, top), mat("dark", C["dark"]), seg=20)
    cyl("LH_GallerySnow", 27.3, 27.3, 0.8, (x, y, top + 4), mat("snow", C["snow"]), seg=20)
    for k in range(20):
        a = k * math.tau / 20
        box("LH_Rail", (0.5, 0.5, 5), (x + math.cos(a) * 26, y + math.sin(a) * 26, top + 6.5), mat("dark", C["dark"]))
    cyl("LH_RailTop", 26.4, 26.4, 0.6, (x, y, top + 9), mat("dark", C["dark"]), seg=20)
    cyl("LH_Lantern", 14, 14, 24, (x, y, top + 4), mat("glass", C["glass"], 0.3, C["glass"], 14.0, fog=False), seg=16).visible_shadow = False
    for k in range(8):
        a = k * math.tau / 8
        box("LH_Mullion", (1.0, 1.0, 24), (x + math.cos(a) * 14.2, y + math.sin(a) * 14.2, top + 16), mat("dark", C["dark"])).visible_shadow = False
    cyl("LH_Dome", 17, 3, 16, (x, y, top + 28), mat("lh", C["red"]), seg=16)
    ico("LH_Ball", 3.2, (x, y, top + 46), mat("dark", C["dark"]), sub=1)
    cyl("LH_Vane", 0.5, 0.5, 14, (x, y, top + 46), mat("dark", C["dark"]), seg=5)
    house(x + 46, y - 10, z + 0, 26, 18, 13, (226, 214, 190), C["red"], yaw=0.4)
    return Vector((x, y, top + 16))


def beam_mat(name, k):
    m = new_mat(name)
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.bl_idname != "ShaderNodeOutputMaterial":
            nt.nodes.remove(nd)
    out = nt.nodes.get("Material Output")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.name = "Len"
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.name = "Gain"
    gain.inputs[1].default_value = k
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin((255, 240, 205)) + (1.0,)
    em.inputs["Strength"].default_value = 3.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links
    L.new(tc.outputs["Object"], sep.inputs[0])
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    L.new(lw.outputs["Facing"], inv.inputs[1])
    L.new(inv.outputs[0], pw.inputs[0])
    L.new(mr.outputs[0], mul.inputs[0])
    L.new(pw.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], gain.inputs[0])
    L.new(gain.outputs[0], mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m.use_backface_culling = True
    return m


def beam(lamp, target, length=None, r_end=30.0, k=0.5):
    d = target - lamp
    L = length or d.length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=28, radius1=r_end, radius2=7.0, depth=L)
    m = beam_mat("Beam", k)
    o = put("LH_Beam", bm, m)
    o.visible_shadow = False
    mr = m.node_tree.nodes["Len"]
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -L / 2, L / 2
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.05, 1.0
    q = Vector((0, 0, 1)).rotation_difference(-d.normalized())
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    o.location = lamp + d.normalized() * (L / 2)
    return o


def avatar(x, y, shirt, skin, pants, yaw=0.0):
    msh, msk, mpa = mat("shirt", shirt, 0.8), mat("skin", skin, 0.7), mat("pants", pants, 0.8)
    for side in (-0.5, 0.5):
        px, py = at(x, y, yaw, side, 0)
        box("Av_Leg", (0.95, 0.95, 2.0), (px, py, 1.0), mpa, yaw)
        px, py = at(x, y, yaw, side * 3.0, 0)
        box("Av_Arm", (0.95, 0.95, 2.0), (px, py, 3.0), msk, yaw)
    box("Av_Torso", (2.0, 1.0, 2.0), (x, y, 3.0), msh, yaw)
    box("Av_Head", (1.2, 1.2, 1.2), (x, y, 4.65), msk, yaw)


# --------------------------------------------------------------------------------------------------------- the arena
def noise(n, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((n // cell + 3, n // cell + 3))
    t = np.arange(n) / cell
    i0 = t.astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    a = g[np.ix_(i0, i0)]
    b = g[np.ix_(i0, i0 + 1)]
    c = g[np.ix_(i0 + 1, i0)]
    d = g[np.ix_(i0 + 1, i0 + 1)]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, cell, seed, oct=3):
    v, w, tot = 0.0, 1.0, 0.0
    for k in range(oct):
        v = v + w * noise(n, max(1, cell >> k), seed + k)
        tot += w
        w *= 0.5
    return v / tot


N, P = 180, 2048  # 2-stud cells across the circle; image pixels
SNOW_RGB, TROD_RGB = (204, 213, 226), (170, 178, 190)
ci = (np.arange(N) + 0.5) * 2 - R
CX, CY = np.meshgrid(ci, ci)  # [j (y), i (x)]
DIST = np.hypot(CX, CY) / R
UP = np.arange(P) * N // P


def up(a):
    return a[np.ix_(UP, UP)]


def joints(lab, width=2):
    jm = (lab != np.roll(lab, 1, axis=0)) | (lab != np.roll(lab, 1, axis=1))
    for _ in range(width - 1):
        jm = jm | np.roll(jm, 1, axis=0) | np.roll(jm, 1, axis=1)
    return jm


def drifts(seed, share=0.14):
    n = fbm(N, 9, seed, 3)
    score = n + 0.55 * np.clip((DIST - 0.72) / 0.28, 0, 1) ** 2 - 0.25 * (DIST < 0.5)
    thr = np.quantile(score[DIST <= 1], 1 - share)
    return score > thr


def snow_paint(img, mask_cells, seed):
    m = up(mask_cells)
    edge = up(mask_cells & ~(np.roll(mask_cells, 1, 0) & np.roll(mask_cells, -1, 0) & np.roll(mask_cells, 1, 1) & np.roll(mask_cells, -1, 1)))
    sh = fbm(P, 64, seed + 9, 2)[..., None]
    snow = np.array((226, 233, 242), float) * (0.96 + 0.06 * sh)
    img[m] = snow[m]
    img[edge] = img[edge] * 0.93
    return img


def voronoi_cells(every, seed):
    rng = np.random.default_rng(seed)
    g = np.arange(-R - every, R + every, every)
    sx, sy = np.meshgrid(g, g)
    sx = sx.ravel() + (rng.random(sx.size) - 0.5) * every * 0.9
    sy = sy.ravel() + (rng.random(sy.size) - 0.5) * every * 0.9
    d = (CX.ravel()[:, None] - sx[None, :]) ** 2 + (CY.ravel()[:, None] - sy[None, :]) ** 2
    return d.argmin(axis=1).reshape(N, N)


# ---- map3-1 round 3: all four of his liked floors (E ice windows, F ripples, G tracks, H frost crystals), each in its
# own place with its own reason so they never pile up (his "i don't wnat you to just combine all of it and it'll be a
# cluttered mess, i want to someone use all the ones i like")
def grow(m, k):
    for _ in range(k):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def snow_cells():
    n = fbm(N, 7, 51, 3)
    trod = ((DIST + (n - 0.5) * 0.35) < 0.42) | ((np.abs(DIST - 0.9) + (n - 0.5) * 0.12 < 0.05) & (n > 0.42))
    cells = np.broadcast_to(np.array(SNOW_RGB, float), (N, N, 3)).copy()
    cells[trod] = TROD_RGB
    return cells, trod


def blob(cx, cy, r, seed):
    return (np.hypot(CX - cx, CY - cy) + (fbm(N, 6, seed, 2) - 0.5) * r * 0.7) < r


def ice_on(cells, win, rng, fish):
    lab = voronoi_cells(12.0, 62)
    tones = np.array((140, 172, 190), float) + (rng.random((lab.max() + 1, 1)) - 0.5) * 16
    cells[win] = tones[lab][win]
    cells[grow(win, 1) & ~win] *= 0.9
    inner = ~grow(~win, 2)
    js, is_ = np.nonzero(inner)
    for k in rng.choice(len(js), size=min(fish, len(js)), replace=False):
        j, i = js[k], is_[k]
        L = int(rng.integers(2, 4))
        if rng.random() < 0.5:
            cells[j, i : i + L] = (92, 122, 148)
        else:
            cells[j : j + L, i] = (92, 122, 148)
    return lab


def ripples_on(cells, mask, th=20.0):
    th = math.radians(th)
    warp = (fbm(N, 13, 71, 3) - 0.5) * 16
    band = np.sin(2 * math.pi * (CX * math.cos(th) + CY * math.sin(th) + warp) / 11.0) + (fbm(N, 9, 72, 2) - 0.5) * 0.8
    cells[(band > 0.5) & mask] = (222, 230, 240)
    cells[(band < -0.5) & mask] = (170, 182, 200)


def lay(cells, pts, col, where=None):
    ij = np.floor((pts + R) / 2.0).astype(int)
    ij = ij[(ij[:, 0] >= 0) & (ij[:, 0] < N) & (ij[:, 1] >= 0) & (ij[:, 1] < N)]
    ok = DIST[ij[:, 1], ij[:, 0]] <= 0.99
    if where is not None:
        ok &= where[ij[:, 1], ij[:, 0]]
    cells[ij[ok, 1], ij[ok, 0]] = col


def path_pts(p0, p1, amp, fr, ph, step):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    t = np.arange(0, 1, step / L)
    nrm = np.array((-(p1 - p0)[1], (p1 - p0)[0])) / L
    pts = p0 + np.outer(t, p1 - p0) + np.outer(amp * np.sin(math.pi * fr * t + ph) * np.sin(math.pi * t), nrm)
    d = np.gradient(pts, axis=0)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    return pts, np.stack((-d[:, 1], d[:, 0]), axis=1)


def boots(cells, p0, p1, amp, where, seed):
    pts, nm = path_pts(p0, p1, amp, 1.0 + seed % 3 * 0.5, seed, 2.6)
    side = np.where(np.arange(len(pts)) % 2 == 0, 1.0, -1.0)[:, None]
    lay(cells, pts + nm * 0.9 * side, (146, 156, 174), where)


def sled(cells, p0, p1, amp, where, seed):
    pts, nm = path_pts(p0, p1, amp, 1.0, seed, 0.5)
    lay(cells, pts + nm * 2.0, (156, 166, 184), where)
    lay(cells, pts - nm * 2.0, (156, 166, 184), where)


def paws(cells, p0, p1, amp, where, seed):
    pts, _ = path_pts(p0, p1, amp, 3.0, seed, 1.9)
    lay(cells, pts, (176, 184, 198), where)


def rim(a):
    return (math.cos(a) * R * 1.03, math.sin(a) * R * 1.03)


def scatter(n, allow, rng, mind):
    js, is_ = np.nonzero(allow)
    out = []
    for k in rng.permutation(len(js)):
        c = np.array((CX[js[k], is_[k]], CY[js[k], is_[k]]))
        if all(np.hypot(*(c - q)) > mind for q in out):
            out.append(c)
            if len(out) >= n:
                break
    return out


def flakes(cells, centres, rr0, rr1, col, rng, where=None):
    for c in centres:
        rr = rr0 + rng.random() * (rr1 - rr0)
        a0 = rng.random() * math.pi / 3
        pts = [c]
        for k in range(6):
            a = a0 + k * math.pi / 3
            u = np.array((math.cos(a), math.sin(a)))
            w_ = np.array((-u[1], u[0])) * 0.9
            for s_ in np.arange(0, rr, 0.8):
                pts += [c + u * s_ + w_, c + u * s_ - w_]
            for sgn in (-1, 1):
                v = np.array((math.cos(a + sgn * math.pi / 3), math.sin(a + sgn * math.pi / 3)))
                for s_ in np.arange(0, rr * 0.4, 0.8):
                    pts.append(c + u * rr * 0.55 + v * s_)
        lay(cells, np.array(pts), col, where)


def composed(kind, rng):
    cells, trod = snow_cells()
    if kind == "I":  # the fishers' path: three swept ice windows, frost on the ice, tracks in to them, ripples windward
        W = ((0.0, 118.0, 30.0), (-112.0, -46.0, 27.0), (104.0, -66.0, 25.0))
        win = (blob(*W[0], 301) | blob(*W[1], 302) | blob(*W[2], 303)) & (DIST < 0.95)
        lab = ice_on(cells, win, rng, 18)
        open_snow = ~grow(win, 6) & ~trod & (DIST > 0.45)
        ripples_on(cells, open_snow & (fbm(N, 17, 74, 2) > 0.56))
        flakes(cells, scatter(14, ~grow(~win, 3), rng, 14), 4.5, 7.0, (228, 238, 248), rng, win)
        snow = ~win
        for (wx, wy, _), a, sd in zip(W, (1.75, 3.6, 5.6), (1, 2, 3)):
            boots(cells, rim(a), (wx, wy), 8, snow, sd)
        sled(cells, rim(1.25), W[0][:2], 14, snow, 4)
        paws(cells, W[1][:2], W[2][:2], 26, snow, 5)
        return cells, (lab, win)
    if kind == "J":  # four quarters: N (toward the lighthouse) ice, W ripples, S frost prints, E tracks; soft borders
        ang = np.arctan2(CY, CX) + (fbm(N, 12, 81, 2) - 0.5) * 0.9
        q_n = (ang > math.pi / 4) & (ang <= 3 * math.pi / 4)
        q_w = (ang > 3 * math.pi / 4) | (ang <= -3 * math.pi / 4)
        q_s = (ang > -3 * math.pi / 4) & (ang <= -math.pi / 4)
        q_e = ~(q_n | q_w | q_s)
        w = fbm(N, 10, 82, 3)
        win = q_n & (DIST > 0.35) & (DIST < 0.95) & (w > np.quantile(w[q_n & (DIST < 1)], 0.5))
        lab = ice_on(cells, win, rng, 16)
        ripples_on(cells, q_w & ~trod)
        flakes(cells, scatter(9, q_s & (DIST > 0.3) & (DIST < 0.86), rng, 30), 8.0, 12.0, (150, 186, 218), rng, q_s)
        for a0, a1, sd in ((-0.6, 0.5, 6), (-0.2, 0.75, 7), (0.6, -0.7, 8)):
            boots(cells, rim(a0), rim(a1), 22, q_e, sd)
        sled(cells, rim(-0.75), rim(0.7), 30, q_e, 9)
        paws(cells, rim(0.1), rim(-0.4), 18, q_e, 10)
        return cells, (lab, win)
    # K, the beam's path: the ice shows in the band its flash sweeps across the arena; frost on it, tracks across it,
    # ripples either side
    rho = np.hypot(CX - 0.0, CY - 640.0)
    sweep = float(np.hypot(-75.0, -655.0))
    win = (np.abs(rho - sweep) + (fbm(N, 8, 91, 2) - 0.5) * 12 < 17) & (DIST < 0.97)
    lab = ice_on(cells, win, rng, 14)
    ripples_on(cells, ~grow(win, 5) & ~trod & (fbm(N, 17, 92, 2) > 0.54))
    flakes(cells, scatter(10, ~grow(~win, 3), rng, 22), 4.5, 7.0, (228, 238, 248), rng, win)
    snow = ~win
    for a0, a1, sd in ((1.9, 4.6, 11), (0.9, 5.3, 12)):
        boots(cells, rim(a0), rim(a1), 20, snow, sd)
    sled(cells, rim(2.6), rim(5.9), 26, snow, 13)
    paws(cells, rim(3.3), rim(0.3), 30, snow, 14)
    return cells, (lab, win)


# ---- map3-1 round 4 (he rejected the zoned mixes; "i do like the idea of having a ice path in the middle. and when
# people walk on it, it should be slippery"): packed snow (his C) with ONE slippery ice path through the middle, the
# path's shape is the choice. The ends stop at 0.78 of the radius so the ice never runs a fighter straight off the edge.
# The ice is E's (plates, paler cracks, a few fish under it) with faint skate scratches, the cue that it is slick.
END = 0.78 * R


def near_line(pts, hw, seed):
    pts = np.asarray(pts, float)
    c = np.stack((CX.ravel(), CY.ravel()), 1)
    d = np.full(c.shape[0], 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        t = np.clip(((c - a) @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(c - (a + np.outer(t, ab)), axis=1))
    d = d.reshape(N, N) + (fbm(N, 5, seed, 2) - 0.5) * 6
    return d < hw


def path_shape(kind):
    t = np.linspace(0, 1, 120)
    y = -END + 2 * END * t
    if kind == "L":  # a straight frozen canal toward the lighthouse
        return near_line(np.stack((np.zeros_like(y), y), 1), 15.0, 401)
    if kind == "M":  # a winding frozen stream
        x = 46 * np.sin(math.pi * 1.5 * t + 0.3) * np.sin(math.pi * t) ** 0.4
        return near_line(np.stack((x, y), 1), 13.0 + 3 * np.sin(t * 7).mean(), 402)
    if kind == "N":  # the path splits round a snowbank in the middle and joins again
        stem_s = np.stack((np.zeros(30), np.linspace(-END, -48, 30)), 1)
        stem_n = np.stack((np.zeros(30), np.linspace(48, END, 30)), 1)
        a = np.linspace(-math.pi / 2, math.pi / 2, 40)
        arm_e = np.stack((48 * np.cos(a) * 0.9, 48 * np.sin(a)), 1)
        arm_w = arm_e * np.array((-1, 1))
        m = near_line(stem_s, 14.0, 403) | near_line(stem_n, 14.0, 404) | near_line(arm_e, 11.0, 405) | near_line(arm_w, 11.0, 406)
        return m & ~(np.hypot(CX, CY) < 26)
    # O: two narrower paths crossing at the centre in an X
    d = END * 0.71
    return near_line(((-d, -d), (d, d)), 11.0, 407) | near_line(((-d, d), (d, -d)), 11.0, 408)


def ice_path(kind, rng):
    cells, trod = snow_cells()
    win = path_shape(kind) & (DIST < 0.8)
    lab = ice_on(cells, win, rng, 10)
    return cells, (lab, win)


def skate_marks(img, win_px, rng, n=70):
    """Faint pale arcs on the ice, painted at pixel scale (like the ground map under the studs)."""
    px = P / (2 * R)
    for _ in range(n):
        c = (rng.random(2) - 0.5) * 2 * R * 0.8
        r = 8 + rng.random() * 30
        a0 = rng.random() * math.tau
        a = a0 + np.linspace(0, 0.6 + rng.random() * 1.2, 160)
        xs = ((c[0] + r * np.cos(a) + R) * px).astype(int)
        ys = ((c[1] + r * np.sin(a) + R) * px).astype(int)
        ok = (xs >= 0) & (xs < P) & (ys >= 0) & (ys < P)
        xs, ys = xs[ok], ys[ok]
        on = win_px[ys, xs]
        img[ys[on], xs[on]] = np.clip(img[ys[on], xs[on]] + 22, 0, 255)


# ---- map3-1 round 5: his pick M (the winding stream) with the ice redone, NOT plates with joint lines ("similar to
# the patterns of the quarrry map where its like connected blocks like the lines thing"): clear ice, deeper blue toward
# the stream's middle, a few fish. Then his "wheres the patterns again", shown as he asked ("show me it visually"):
# Q the studs stronger; R/S/T ONE snow pattern beside the stream each (ripples, tracks, frost crystals; never mixed);
# U/V/W a pattern IN the ice (bubbles, flow streaks, frost creeping from the banks).
def box_blur(a, r):
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
        a = (c[2 * r + 1 :] - c[: -2 * r - 1]) if ax == 0 else (c[:, 2 * r + 1 :] - c[:, : -2 * r - 1])
        a = a / (2 * r + 1)
    return a


def stamp(img, mask, cx, cy, r, fn):
    x0, x1 = max(0, int(cx - r)), min(P, int(cx + r) + 1)
    y0, y1 = max(0, int(cy - r)), min(P, int(cy + r) + 1)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & mask[y0:y1, x0:x1]
    sub = img[y0:y1, x0:x1]
    sub[m] = fn(sub[m])


def stream_line():
    t = np.linspace(0, 1, 400)
    x = 46 * np.sin(math.pi * 1.5 * t + 0.3) * np.sin(math.pi * t) ** 0.4
    pts = np.stack((x, -END + 2 * END * t), 1)
    d = np.gradient(pts, axis=0)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    return pts, np.stack((-d[:, 1], d[:, 0]), axis=1)


def stream_floor(kind, rng, soft):
    cells, trod = snow_cells()
    win = path_shape("M") & (DIST < 0.8)
    off = ~grow(win, 3)
    if kind == "R":
        ripples_on(cells, off & ~trod & (DIST > 0.3))
    elif kind == "S":
        away = ~grow(win, 1)
        for a0, a1, sd in ((0.4, 2.9, 21), (3.5, 5.9, 22), (1.2, 4.3, 23), (5.0, 2.0, 24)):
            boots(cells, rim(a0), rim(a1), 18, away, sd)
        sled(cells, rim(2.2), rim(5.4), 24, away, 25)
        paws(cells, rim(0.9), rim(3.9), 30, away, 26)
    elif kind == "T":
        flakes(cells, scatter(24, ~grow(win, 6) & (DIST > 0.25) & (DIST < 0.88), rng, 30), 8.0, 12.0, (150, 186, 218), rng, ~grow(win, 1))
    cells[grow(win, 1) & ~win] *= 0.93
    img = up(cells) * (0.95 + 0.07 * soft)
    wp = up(win)
    depth = np.clip((box_blur(box_blur(wp.astype(np.float32), 22), 22) - 0.5) * 2.2, 0, 1)
    depth = depth * depth * (3 - 2 * depth)
    edge, deep = np.array((178, 208, 222), float), np.array((96, 142, 172), float)
    ice = (edge + (deep - edge) * depth[..., None]) * (0.96 + 0.08 * fbm(P, 90, 501, 3)[..., None])
    img[wp] = ice[wp]
    px = P / (2 * R)
    deepm = wp & (depth > 0.45)
    ys, xs = np.nonzero(deepm[::8, ::8])
    for k in rng.choice(len(ys), size=min(9, len(ys)), replace=False):  # fish under the ice, soft dark ovals
        cy, cx = ys[k] * 8, xs[k] * 8
        for s_ in range(-6, 7):
            stamp(img, wp, cx + s_ * 1.2, cy + s_ * 0.4, 4.0 - abs(s_) * 0.45, lambda v: v * 0.9)
    if kind == "U":  # bubbles frozen in the ice: strings of small pale beads
        for k in rng.choice(len(ys), size=min(60, len(ys)), replace=False):
            cy, cx = ys[k] * 8.0, xs[k] * 8.0
            for b in range(int(rng.integers(4, 12))):
                cx += rng.normal(0, 4)
                cy += rng.normal(0, 6)
                r = 2 + rng.random() * 4
                stamp(img, wp, cx, cy, r, lambda v: np.clip(v * 0.7 + np.array((226, 238, 246)) * 0.3 + 18, 0, 255))
    elif kind == "V":  # flow streaks: pale broken bands following the stream
        pts, nm = stream_line()
        for o in rng.uniform(-10, 10, 10):
            on = np.sin(np.linspace(0, rng.uniform(14, 26), len(pts)) + rng.random() * 6) > 0.1
            for p, n, ok in zip(pts, nm, on):
                if ok:
                    q = (p + n * o + R) * px
                    stamp(img, wp, q[0], q[1], 3.5, lambda v: np.clip(v * 1.1 + 6, 0, 255))
    elif kind == "W":  # frost creeping in from the banks, feathery
        fr = (depth + (fbm(P, 30, 511, 3) - 0.5) * 0.7) < 0.42
        img[wp & fr] = (np.array((224, 236, 246), float) * (0.96 + 0.06 * fbm(P, 6, 512, 2)[..., None]))[wp & fr]
    return img


# ---- map3-1 round 6: his "I like W, and E ... but this time like the scattered parts shouldn't be the same as the one
# trail in the middle": the stream is M's clear ice with W's frost creeping in from the banks in every option; E's
# scattered swept patches come back looking DIFFERENT from the stream: 1 E as it was (plates, pale cracks, fish),
# 2 frosted puddles (milky, smaller), 3 ice-fishing holes (dark water, chipped rims), 4 dark old ice (grey-green, bubbles).
def stream_and_patches(kind, rng, soft):
    cells, trod = snow_cells()
    win = path_shape("M") & (DIST < 0.8)
    keep_off = ~grow(win, 4) & (DIST < 0.95)
    w = fbm(N, 11, 61, 3)
    if kind == "2":
        w = fbm(N, 6, 63, 2)
    patches = keep_off & (w > np.quantile(w[keep_off], 0.86 if kind != "2" else 0.9))
    lab = None
    if kind == "1":
        lab = voronoi_cells(12.0, 62)
        tones = np.array((140, 172, 190), float) + (rng.random((lab.max() + 1, 1)) - 0.5) * 16
        cells[patches] = tones[lab][patches]
        cells[grow(patches, 1) & ~patches & ~win] *= 0.9
        inner = ~grow(~patches, 2)
        js, is_ = np.nonzero(inner)
        for k in rng.choice(len(js), size=min(14, len(js)), replace=False):
            cells[js[k], is_[k] : is_[k] + 2] = (92, 122, 148)
    elif kind == "2":
        cells[patches] = (206, 222, 234)
        cells[grow(patches, 1) & ~patches & ~win] = (226, 236, 244)
    elif kind == "3":
        holes = scatter(11, keep_off & (DIST > 0.2) & (DIST < 0.88), rng, 34)
        patches = np.zeros_like(win)
        for c in holes:
            r = 3.5 + rng.random() * 1.8
            d = np.hypot(CX - c[0], CY - c[1])
            slush = (d + (fbm(N, 3, int(c[0] * 7) % 997, 1) - 0.5) * 3) < r + 4.5
            cells[slush & ~win] = (180, 190, 202)
            cells[(d < r + 2.0) & ~win] = (216, 230, 240)
            cells[(d < r) & ~win] = (40, 70, 92)
            patches |= d < r + 4.5
    else:
        cells[patches] = (116, 138, 138)
        cells[grow(patches, 1) & ~patches & ~win] *= 0.9
    cells[grow(win, 1) & ~win] *= 0.93
    img = up(cells) * (0.95 + 0.07 * soft)
    if kind == "1":
        jm = joints(up(lab), 2) & up(patches)
        img[jm] = np.clip(img[jm] + 24, 0, 255)
    if kind == "4":  # bubbles frozen in the old ice
        pp = up(patches)
        ys, xs = np.nonzero(pp[::8, ::8])
        for k in rng.choice(len(ys), size=min(90, len(ys)), replace=False):
            cy, cx = ys[k] * 8.0, xs[k] * 8.0
            for b in range(int(rng.integers(3, 9))):
                cx += rng.normal(0, 4)
                cy += rng.normal(0, 6)
                stamp(img, pp, cx, cy, 2 + rng.random() * 3.5, lambda v: np.clip(v * 0.6 + np.array((214, 226, 222)) * 0.4 + 10, 0, 255))
    wp = up(win)
    depth = np.clip((box_blur(box_blur(wp.astype(np.float32), 22), 22) - 0.5) * 2.2, 0, 1)
    depth = depth * depth * (3 - 2 * depth)
    edge, deep = np.array((178, 208, 222), float), np.array((96, 142, 172), float)
    ice = (edge + (deep - edge) * depth[..., None]) * (0.96 + 0.08 * fbm(P, 90, 501, 3)[..., None])
    img[wp] = ice[wp]
    ys, xs = np.nonzero((wp & (depth > 0.45))[::8, ::8])
    for k in rng.choice(len(ys), size=min(9, len(ys)), replace=False):
        cy, cx = ys[k] * 8, xs[k] * 8
        for s_ in range(-6, 7):
            stamp(img, wp, cx + s_ * 1.2, cy + s_ * 0.4, 4.0 - abs(s_) * 0.45, lambda v: v * 0.9)
    fr = (depth + (fbm(P, 30, 511, 3) - 0.5) * 0.7) < 0.42  # W: frost creeping in from the banks
    img[wp & fr] = (np.array((224, 236, 246), float) * (0.96 + 0.06 * fbm(P, 6, 512, 2)[..., None]))[wp & fr]
    return img


def floor_image(kind):
    rng = np.random.default_rng({"A": 11, "B": 12, "C": 13, "D": 14, "E": 15, "F": 16, "G": 17, "H": 18, "I": 19, "J": 20, "K": 21,
                                 "L": 22, "M": 23, "N": 24, "O": 25, "Q": 26, "R": 27, "S": 28, "T": 29, "U": 30, "V": 31,
                                 "W": 32, "1": 33, "2": 34, "3": 35, "4": 36}[kind])
    soft = fbm(P, 160, 5, 3)[..., None]
    studs = bpy.data.materials["Floor"].node_tree.nodes
    mad = next(nd for nd in studs if nd.bl_idname == "ShaderNodeMath" and nd.operation == "MULTIPLY_ADD")
    k_ = 0.75 if kind == "Q" else 0.55  # Q: the studs stronger
    mad.inputs[1].default_value, mad.inputs[2].default_value = k_ / (128.0 / 255.0), 1.0 - k_
    if kind in "1234":
        img = stream_and_patches(kind, rng, soft)
    elif kind in "QRSTUVW":
        img = stream_floor(kind, rng, soft)
    elif kind in "LMNO":
        cells, (lab, win) = ice_path(kind, rng)
        img = up(cells) * (0.95 + 0.07 * soft)
        jm = joints(up(lab), 2) & up(win)
        img[jm] = np.clip(img[jm] + 24, 0, 255)
        skate_marks(img, up(win), rng)
    elif kind == "A":  # harbour ice: plates of the frozen bay, cracks a little paler, snow drifts
        lab = voronoi_cells(14.0, 21)
        nlab = lab.max() + 1
        tones = np.array((140, 172, 190), float) + (rng.random((nlab, 1)) - 0.5) * 18
        kind_r = rng.random(nlab)
        tones[kind_r < 0.12] = np.array((170, 192, 206)) + (rng.random((int((kind_r < 0.12).sum()), 1)) - 0.5) * 10
        tones[(kind_r > 0.85)] -= (6, 2, -6)
        img = tones[up(lab)] * (0.94 + 0.12 * soft)
        jm = joints(up(lab), 2)
        img[jm] = np.clip(img[jm] + 26, 0, 255)
        img = snow_paint(img, drifts(31, 0.14), 31)
    elif kind == "B":  # snowy wharf boards: 4-stud planks along x, staggered ends, dark joints, snow drifts
        lab = np.zeros((N, N), int)
        for row in range(N // 2):
            ends = np.cumsum(rng.integers(6, 15, 40)) - rng.integers(0, 10)
            col = np.searchsorted(ends, np.arange(N), side="right")
            lab[row * 2 : row * 2 + 2, :] = row * 1000 + col[None, :]
        u, inv = np.unique(lab, return_inverse=True)
        lab = inv.reshape(N, N)
        nlab = lab.max() + 1
        base = np.array((156, 134, 110), float)
        tones = base + (rng.random((nlab, 1)) - 0.5) * 22
        kr = rng.random(nlab)
        tones[kr < 0.2] = np.array((146, 138, 128)) + (rng.random((int((kr < 0.2).sum()), 1)) - 0.5) * 12
        tones[kr > 0.93] = np.array((176, 148, 110))
        grain = fbm(P, 6, 41, 2)
        grain = np.repeat(grain[:, :1], P, axis=1) * 0.5 + grain * 0.5
        img = tones[up(lab)] * (0.92 + 0.1 * soft + 0.06 * grain[..., None])
        jm = joints(up(lab), 2)
        img[jm] = (112, 98, 84)
        img = snow_paint(img, drifts(32, 0.16), 32)
    elif kind == "C":  # packed snow: trodden grey-blue in the middle and round the spawn ring, slush spots
        n = fbm(N, 7, 51, 3)
        trod = ((DIST + (n - 0.5) * 0.35) < 0.42) | ((np.abs(DIST - 0.9) + (n - 0.5) * 0.12 < 0.05) & (n > 0.42))
        slush = trod & (fbm(N, 4, 52, 2) > 0.62) & (DIST < 0.4)
        pud = (fbm(N, 6, 53, 2) > 0.8) & ~trod
        img = np.array((204, 213, 226), float) * (0.95 + 0.07 * soft)
        img = np.broadcast_to(img, (P, P, 3)).copy()
        img[up(trod)] = (np.array((170, 178, 190), float) * (0.95 + 0.07 * soft))[up(trod)]
        img[up(slush)] = (146, 146, 152)
        img[up(pud)] = (138, 170, 192)
    elif kind in "IJK":
        cells, (lab, win) = composed(kind, rng)
        img = up(cells) * (0.95 + 0.07 * soft)
        jm = joints(up(lab), 2) & up(win)
        img[jm] = np.clip(img[jm] + 24, 0, 255)
    elif kind in "EFGH":  # map3-1 round 2: his pick C made more distinctive (all on packed snow, cut on the 2-stud grid)
        n = fbm(N, 7, 51, 3)
        trod = ((DIST + (n - 0.5) * 0.35) < 0.42) | ((np.abs(DIST - 0.9) + (n - 0.5) * 0.12 < 0.05) & (n > 0.42))
        cells = np.broadcast_to(np.array(SNOW_RGB, float), (N, N, 3)).copy()
        cells[trod] = TROD_RGB
        if kind == "E":  # snow over the bay: swept windows of harbour ice, fish frozen under some
            w = fbm(N, 11, 61, 3)
            win = (w > np.quantile(w[DIST <= 1], 0.78)) & (DIST < 0.97)
            lab = voronoi_cells(12.0, 62)
            tones = np.array((140, 172, 190), float) + (rng.random((lab.max() + 1, 1)) - 0.5) * 16
            cells[win] = tones[lab][win]
            near = win | np.roll(win, 1, 0) | np.roll(win, -1, 0) | np.roll(win, 1, 1) | np.roll(win, -1, 1)
            cells[near & ~win] *= 0.9
            inner = win & np.roll(win, 1, 0) & np.roll(win, -1, 0) & np.roll(win, 1, 1) & np.roll(win, -1, 1)
            js, is_ = np.nonzero(inner)
            for k in rng.choice(len(js), size=min(26, len(js)), replace=False):
                j, i = js[k], is_[k]
                L = int(rng.integers(2, 4))
                if rng.random() < 0.5:
                    cells[j, i : i + L] = (92, 122, 148)
                else:
                    cells[j : j + L, i] = (92, 122, 148)
            extra = ("ice", lab, win)
        elif kind == "F":  # wind-carved snow: ripples across the floor in the wind, flat where fighters wear it
            th = math.radians(20)
            warp = (fbm(N, 13, 71, 3) - 0.5) * 16
            band = np.sin(2 * math.pi * (CX * math.cos(th) + CY * math.sin(th) + warp) / 11.0) + (fbm(N, 9, 72, 2) - 0.5) * 0.8
            calm = (fbm(N, 15, 73, 2) < 0.3) | trod
            cells[(band > 0.5) & ~calm] = (222, 230, 240)
            cells[(band < -0.5) & ~calm] = (170, 182, 200)
            extra = None
        elif kind == "G":  # tracks and trails: sled runners, boot prints, paw prints crossing the harbour
            def lay(pts, col):
                ij = np.floor((pts + R) / 2.0).astype(int)
                ok = (ij[:, 0] >= 0) & (ij[:, 0] < N) & (ij[:, 1] >= 0) & (ij[:, 1] < N)
                ij = ij[ok]
                inside = DIST[ij[:, 1], ij[:, 0]] <= 0.99
                cells[ij[inside, 1], ij[inside, 0]] = col

            def path(seed, step):
                r2 = np.random.default_rng(seed)
                a = r2.random() * math.tau
                p0 = np.array((math.cos(a), math.sin(a))) * R * 1.05
                b = a + math.pi + (r2.random() - 0.5) * 1.6
                p1 = np.array((math.cos(b), math.sin(b))) * R * 1.05
                L = np.linalg.norm(p1 - p0)
                t = np.arange(0, 1, step / L)
                nrm = np.array((-(p1 - p0)[1], (p1 - p0)[0])) / L
                amp, fr, ph = 12 + r2.random() * 22, 0.6 + r2.random() * 1.2, r2.random() * 6
                pts = p0 + np.outer(t, p1 - p0) + np.outer(amp * np.sin(math.tau * fr * t + ph), nrm)
                d = np.gradient(pts, axis=0)
                d = d / np.linalg.norm(d, axis=1, keepdims=True)
                return pts, np.stack((-d[:, 1], d[:, 0]), axis=1)

            for k in range(4):
                pts, nm = path(80 + k, 0.5)
                lay(pts + nm * 2.0, (168, 178, 194))
                lay(pts - nm * 2.0, (168, 178, 194))
            for k in range(7):
                pts, nm = path(90 + k, 2.6)
                side = np.where(np.arange(len(pts)) % 2 == 0, 1.0, -1.0)[:, None]
                lay(pts + nm * 0.9 * side, (158, 168, 184))
            for k in range(3):
                pts, nm = path(99 + k, 1.9)
                lay(pts[::1], (176, 184, 198))
            extra = None
        else:  # snowflake prints: giant six-armed frost crystals scattered like Map 1's flowers
            centres = []
            while len(centres) < 30:
                c = (rng.random(2) - 0.5) * 2 * R * 0.95
                if np.hypot(*c) < R * 0.93 and np.hypot(*c) > R * 0.2 and all(np.hypot(*(c - q)) > 30 for q in centres):
                    centres.append(c)
            for c in centres:
                rr = 8.0 + rng.random() * 5.0
                a0 = rng.random() * math.pi / 3
                pts = [c]
                for k in range(6):
                    a = a0 + k * math.pi / 3
                    u = np.array((math.cos(a), math.sin(a)))
                    w_ = np.array((-u[1], u[0])) * 0.9
                    for s_ in np.arange(0, rr, 0.8):
                        pts += [c + u * s_ + w_, c + u * s_ - w_]
                    for sgn in (-1, 1):
                        v = np.array((math.cos(a + sgn * math.pi / 3), math.sin(a + sgn * math.pi / 3)))
                        for s_ in np.arange(0, rr * 0.4, 0.8):
                            pts.append(c + u * rr * 0.55 + v * s_)
                ij = np.floor((np.array(pts) + R) / 2.0).astype(int)
                ij = np.clip(ij, 0, N - 1)
                cells[ij[:, 1], ij[:, 0]] = (150, 186, 218)
            extra = None
        img = up(cells) * (0.95 + 0.07 * soft)
        if extra:
            jm = joints(up(extra[1]), 2) & up(extra[2])
            img[jm] = np.clip(img[jm] + 24, 0, 255)
    else:  # cobbled quay: 4 x 4 slate setts in running bond, frost in the joints, snow drifts
        lab = np.zeros((N, N), int)
        for row in range(N // 2):  # 4-stud rows of setts 4 or 6 studs long, ends never lined up
            ends = np.cumsum(rng.integers(2, 4, 100)) - rng.integers(0, 3)
            lab[row * 2 : row * 2 + 2, :] = row * 1000 + np.searchsorted(ends, np.arange(N), side="right")[None, :]
        u, inv = np.unique(lab, return_inverse=True)
        lab = inv.reshape(N, N)
        nlab = lab.max() + 1
        tones = np.array((124, 132, 144), float) + (rng.random((nlab, 1)) - 0.5) * 22
        kr = rng.random(nlab)
        tones[kr < 0.18] = np.array((140, 132, 126)) + (rng.random((int((kr < 0.18).sum()), 1)) - 0.5) * 12
        img = tones[up(lab)] * (0.93 + 0.1 * soft)
        jm = joints(up(lab), 2)
        img[jm] = (146, 154, 164)
        img = snow_paint(img, drifts(34, 0.16), 34)
    out = np.ones((P, P, 4), np.float32)
    out[..., :3] = (np.clip(img, 0, 255) / 255.0) ** 2.2
    im = bpy.data.images.get("HT_FloorPaint") or bpy.data.images.new("HT_FloorPaint", P, P, float_buffer=True)
    im.pixels.foreach_set(out.ravel())
    im.update()
    return im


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
    tx.name = "Paint"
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
    out = nt.nodes.get("Material Output")
    L.new(p.outputs[0], g.inputs[0])
    L.new(g.outputs[0], out.inputs["Surface"])
    put("Arena_Floor", bm, m)
    cyl("Arena_Rim", R + 1.5, R + 1.0, 12, (0, 0, -12.05), mat("rock", C["rock"]), seg=48)
    cyl("Arena_Lip", R + 2.2, R + 2.0, 1.6, (0, 0, -1.8), mat("snow", C["snow"]), seg=48)
    o = cyl("Arena_Under", R + 1.0, 34, 210, (0, 0, 0), mat("rock_dk", C["rock_dk"]), seg=14, rot=(math.pi, 0, 0.2), base=False)
    o.location.z = -12 - 105
    for k in range(36):
        a = k * math.tau / 36 + RNG.random() * 0.1
        cyl("Icicle", 1.8 + RNG.random() * 1.5, 0.05, 8 + RNG.random() * 18, (math.cos(a) * (R + 0.4), math.sin(a) * (R + 0.4), -12),
            mat("icicle", C["icicle"], 0.2), seg=5, rot=(math.pi, 0, 0))
    return tx


FLOOR_TEX = arena()

# ------------------------------------------------------------------------------------------------- the stand-in world
LAMP = lighthouse(0.0, 640.0, 46.0)
island(0.0, 640.0, 46.0, 96, 101)
for k in range(5):
    a = 0.5 + k * 1.1
    pine(math.cos(a) * 70, 640 + math.sin(a) * 70, 46, 1.1)

island(430, 440, 12, 150, 102, ice=True)  # the frozen bay: boats locked in, ice-fishing huts
boat(390, 470, 12, 0.6, C["teal"])
boat(470, 400, 12, -0.9, C["red"], tilt=-0.08)
boat(450, 520, 12, 2.4, C["mustard"])
for k, col in enumerate((C["red"], C["navy"], C["mustard"], C["teal"])):
    hut(370 + k * 34, 370 - (k % 2) * 30, 12, col, k * 0.7)

island(-440, 420, 70, 140, 103)  # the snowed-in town
for k, (dx, dy, w) in enumerate(((-50, -30, 30), (-10, -50, 24), (35, -25, 28), (-35, 25, 26), (15, 20, 30), (55, 30, 22))):
    house(-440 + dx, 420 + dy, 70, w, 18, 14 + (k % 3) * 3, ((214, 196, 170), (176, 196, 210), (220, 180, 150))[k % 3],
          (C["red"], C["navy"], C["teal"])[k % 3], yaw=0.3 + k * 0.4)
for k in range(5):
    pine(-440 + math.cos(k * 1.3) * 110, 420 + math.sin(k * 1.3) * 110, 70, 1.2)

island(580, -60, 60, 120, 104)  # warehouses on the quay
for k, col in enumerate((C["brick"], C["ochre"], C["navy"])):
    warehouse(560 + (k - 1) * 10, -60 + (k - 1) * 40, 60, col, 1.45)
island(-580, -40, 30, 112, 105)  # the pine wood
for k in range(16):
    a, q = RNG.random() * 6.28, 15 + RNG.random() * 85
    pine(-580 + math.cos(a) * q, -40 + math.sin(a) * q, 30, 0.9 + RNG.random() * 0.6)
island(-400, -390, 20, 92, 106)  # drying racks and the net shed
for k in range(4):
    rack(-430 + k * 22, -400 + (k % 2) * 18, 20, 0.5)
house(-360, -350, 20, 22, 16, 12, (186, 150, 120), C["navy"], yaw=0.8)
island(400, -410, 0, 80, 107, ice=True)
island(-250, 780, 110, 92, 108)  # cottages on a high rock
for k in range(3):
    house(-270 + k * 26, 770 + (k % 2) * 22, 110, 20, 14, 12, (200, 210, 220), (C["red"], C["teal"], C["navy"])[k], yaw=0.2 + k * 0.5)
pine(-210, 820, 110, 1.3)
island(270, 820, 24, 110, 109, ice=True)  # a jetty bay
boat(250, 800, 24, 1.9, C["red"])
boat(300, 850, 24, 0.4, C["teal"], tilt=0.1)
hut(220, 860, 24, C["mustard"], 0.9)
boat(400, -410, 0, 1.2, C["navy"])
hut(370, -440, 0, C["red"], 0.3)
for k in range(10):  # far islands
    a = k * math.tau / 10 + 0.3
    q = 1150 + (k % 3) * 160
    fx, fy = math.cos(a) * q, math.sin(a) * q
    if fy < -600:
        continue
    island(fx, fy, 40 + (k % 4) * 30, 120 + (k % 3) * 30, 200 + k)
    for t in range(6):
        pine(fx + math.cos(t * 1.1) * 70, fy + math.sin(t * 1.1) * 70, 40 + (k % 4) * 30, 1.5)
for k in range(16):  # clouds below
    a = RNG.random() * 6.28
    q = 500 + RNG.random() * 1300
    ico("Cloud", 120 + RNG.random() * 120, (math.cos(a) * q, math.sin(a) * q, -320 - RNG.random() * 260),
        mat("cloud", (246, 248, 252), 1.0), scale=(1.6, 1.0, 0.35), sub=2)

POOL = Vector((-75.0, -15.0, 0.0))  # the beam crosses the fighter's view on a diagonal
BEAM_A = beam(LAMP, POOL)
BEAM_B = beam(LAMP, LAMP + (LAMP - POOL).normalized() * Vector((1, 1, -1)) * 900, length=900)
BEAM_B.location = LAMP + ((LAMP - POOL).normalized() * Vector((1, 1, -1))).normalized() * 450
spot_d = bpy.data.lights.new("LH_Spot", "SPOT")
spot_d.spot_size, spot_d.spot_blend = math.radians(7.0), 0.6
spot_d.color = (1.0, 0.94, 0.8)
spot_d.energy = 2.0e7
try:
    spot_d.use_custom_distance, spot_d.cutoff_distance = True, 3000
except Exception:
    pass
spot = bpy.data.objects.new("LH_Spot", spot_d)
SC.collection.objects.link(spot)
spot.location = LAMP + (POOL - LAMP).normalized() * 45.0  # outside the gallery, which shades it
spot.rotation_mode = "QUATERNION"
spot.rotation_quaternion = (POOL - LAMP).to_track_quat("-Z", "Y")

avatar(0.0, -150.0, (196, 40, 28), (234, 184, 146), (40, 48, 70))  # you, at the south spawn
avatar(-30.0, -60.0, (40, 92, 180), (124, 92, 70), (30, 30, 36), yaw=2.6)
avatar(46.0, -20.0, (236, 236, 232), (204, 142, 105), (70, 60, 50), yaw=3.6)
avatar(6.0, -103.0, (60, 150, 80), (255, 204, 153), (40, 40, 60), yaw=0.4)
avatar(-4.0, -99.0, (240, 180, 40), (160, 110, 80), (50, 50, 70), yaw=3.3)

# snowfall (light B only): small octahedra round the fighter's view
bm = bmesh.new()
for k in range(1600):
    c = Vector((RNG.uniform(-90, 90), RNG.uniform(-170, 120), RNG.uniform(0.5, 70)))
    s = RNG.uniform(0.18, 0.32)
    vs = [bm.verts.new(c + Vector(v) * s) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for f in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
        bm.faces.new([vs[i] for i in f])
SNOW = put("Snowfall", bm, mat("flake", (250, 252, 255), 0.9, (250, 252, 255), 0.6, fog=False))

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

# THE SKY NEVER SPLITS: one EASE ramp, the horizon's colour carried on below it.
LIGHTS = {
    "A": dict(name="Blue hour", sky=((228, 196, 214), (128, 146, 202), (40, 60, 128)), sky_k=1.0, sun=(5.0, 250.0),
              sun_rgb=(196, 206, 255), sun_k=0.9, fog=(196, 184, 214), den=0.00028, beam=0.55, spot=2.0e7, exp=0.5, snow=False),
    "B": dict(name="Snowy grey afternoon", sky=((222, 226, 232), (196, 204, 216), (156, 170, 192)), sky_k=1.1, sun=(32.0, 230.0),
              sun_rgb=(244, 246, 255), sun_k=1.6, fog=(214, 220, 228), den=0.0007, beam=0.8, spot=3.2e7, exp=0.0, snow=True),
    "C": dict(name="Rose dusk", sky=((252, 196, 172), (206, 178, 206), (94, 120, 188)), sky_k=1.0, sun=(6.0, 255.0),
              sun_rgb=(255, 156, 132), sun_k=3.2, fog=(232, 190, 190), den=0.00028, beam=0.42, spot=1.5e7, exp=0.2, snow=False),
    "D": dict(name="Moonlit night", sky=((70, 88, 132), (34, 46, 92), (12, 18, 46)), sky_k=1.0, sun=(38.0, 215.0),
              sun_rgb=(150, 176, 255), sun_k=0.55, fog=(62, 76, 116), den=0.0004, beam=0.6, spot=2.4e7, exp=1.3, snow=False),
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
    SUN_D.angle = math.radians(12 if k == "B" else 1.5)
    FOG.nodes["Density"].outputs[0].default_value = L["den"]
    FOG.nodes["FogColor"].inputs["Color"].default_value = lin(L["fog"]) + (1.0,)
    for b in (BEAM_A, BEAM_B):
        b.active_material.node_tree.nodes["Gain"].inputs[1].default_value = L["beam"]
    spot_d.energy = L["spot"]
    SC.view_settings.exposure = L["exp"]
    SNOW.hide_render = not L["snow"]


CAMS = {
    "fighter": (Vector((0.0, -167.0, 9.5)), Vector((0.0, 300.0, 78.0)), 70.0),
    "high": (Vector((-380.0, -470.0, 300.0)), Vector((0.0, 140.0, 60.0)), 52.0),
    "feet": (Vector((16.0, -124.0, 10.0)), Vector((1.0, -103.0, 0.5)), 60.0),
    "over": (Vector((0.0, -300.0, 300.0)), Vector((0.0, -10.0, 0.0)), 56.0),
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
    den = FOG.nodes["Density"].outputs[0].default_value
    if view == "over":  # the floor's pattern from above: haze cut to a third (said on the sheet)
        FOG.nodes["Density"].outputs[0].default_value = den / 3
    bpy.ops.render.render(write_still=True)
    FOG.nodes["Density"].outputs[0].default_value = den
    print("RENDERED", path, flush=True)


SC.render.engine = "BLENDER_EEVEE"
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1280, 720, RES
SC.render.image_settings.file_format = "PNG"
try:
    SC.eevee.taa_render_samples = 32
    SC.eevee.use_shadows = True
except AttributeError:
    pass

only = ARGS.get("only", "")
if only in ("", "light"):
    floor_image("A")
    FLOOR_TEX.image = bpy.data.images["HT_FloorPaint"]
    for k in "ABCD":
        set_light(k)
        for view in ("fighter", "high"):
            shoot(view, os.path.join(OUT, f"light_{k}_{view}.png"))
if only in ("", "floor"):
    set_light(ARGS.get("floorlight", "A"))
    prefix = ARGS.get("prefix", "floor")
    for k in ARGS.get("floors", "ABCD"):
        floor_image(k)
        FLOOR_TEX.image = bpy.data.images["HT_FloorPaint"]
        for view in ARGS.get("views", "feet,fighter").split(","):
            shoot(view, os.path.join(OUT, f"{prefix}_{k}_{view}.png"))
if "save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "harbour_look.blend"))
print("DONE", flush=True)
