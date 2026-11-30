"""The weapon models of the rework's kits, made in Blender: the Samurai's katana, the Greataxe, the Archer's bow
(at rest, and a second model at full draw) and the Archer's arrow.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/kits/weapons.py -- katana|greataxe|greataxe_clean|bow|bow_drawn|arrow

Vault: 14 3D Modeling / Blender Mastery 4. Grey models; every colour is a material built in 3D in Blender and
baked to one 1024 image per piece (kit_model_tools.bake). Each stands UP its own length (z), bounding box
centred in X and Y, bottom at z = 0; sizes are real studs against the 5-stud R6 body (arm 1 x 2 x 1). The
cutting edge / the bow's back faces -Y.

v4, the owner's notes of 2026-11-29 (vault: Skill - Designing Game Art From References):
  greataxe  "establish the curve first, then add wear": ONE clean blade, a broad continuous arc with fullness in
            its middle, a taller root at the socket (v3 read as a bow tie with whole sections missing); one small
            angled nick no deeper than the bevel, a shallower one on the other blade; depth across the face
            (thickest beside the socket, a change of angle over the cheek, then the bevel); a bevelled gunmetal socket
  bow       amber wood with a darker side, a NARROW forest-green wrap, dark bindings at the tips; an ARROW for the
            kit (straight shaft, small steel point, ivory fletching with a green accent)
  katana    reference design/kits/refs/15_katana.webp: black wrap over a pale underlayer leaving a row of ivory
            DIAMONDS; gold only at the fittings; a thin round guard with a dark face and a warm gold rim, one simple
            ring on its face; a fitted, tapered brass collar; a compact dark cap; an oval, slightly tapered handle
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_model_tools as tools  # noqa: E402

WHICH = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "katana"


# ---------------------------------------------------------------- shared
def cylinder(name, radius, depth, location, vertices=12, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location,
                                        rotation=rotation)
    ob = bpy.context.active_object
    ob.name = name
    return ob


def tube(name, a, b, radius, vertices=6):
    """A thin cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    ob = cylinder(name, radius, (b - a).length, (a + b) / 2, vertices)
    ob.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return ob


def mesh_object(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def profile_solid(name, outline, thickness, edge_thin=None):
    """A flat shape cut from an outline in the Y-Z plane ((y, z) points), `thickness` thick in X."""
    bm = bmesh.new()
    front, back = [], []
    for y, z in outline:
        share = edge_thin(y, z) if edge_thin else 1.0
        front.append(bm.verts.new((thickness / 2 * share, y, z)))
        back.append(bm.verts.new((-thickness / 2 * share, y, z)))
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    count = len(outline)
    for i in range(count):
        j = (i + 1) % count
        bm.faces.new((front[j], front[i], back[i], back[j]))
    return mesh_object(name, bm)


def look(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    links.new(emit.outputs[0], out.inputs["Surface"])
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs[0])
    normal = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Normal"], normal.inputs[0])

    class Kit:
        pass

    kit = Kit()
    kit.mat, kit.nodes, kit.links, kit.emit, kit.coord, kit.pos, kit.normal = mat, nodes, links, emit, coord, sep.outputs, normal.outputs

    def m(operation, a, b=None, c=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for index, value in enumerate((a, b, c)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            else:
                links.new(value, node.inputs[index])
        return node.outputs[0]

    def mix(factor, a, b):
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        links.new(factor, node.inputs[0])
        for index, value in ((6, a), (7, b)):
            if isinstance(value, tuple):
                node.inputs[index].default_value = (*value, 1)
            else:
                links.new(value, node.inputs[index])
        return node.outputs[2]

    def between(value, low, high):
        return m("MULTIPLY", m("GREATER_THAN", value, low), m("LESS_THAN", value, high))

    def noise(scale, detail=3, stretch=None):
        node = nodes.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        if stretch:
            mapping = nodes.new("ShaderNodeMapping")
            mapping.inputs["Scale"].default_value = stretch
            links.new(coord.outputs["Object"], mapping.inputs["Vector"])
            links.new(mapping.outputs[0], node.inputs["Vector"])
        else:
            links.new(coord.outputs["Object"], node.inputs["Vector"])
        return node.outputs["Fac"]

    def ramp(value, stops, constant=False):
        node = tools.ramp(nodes, stops, constant=constant)
        links.new(value, node.inputs["Fac"])
        return node.outputs["Color"]

    kit.m, kit.mix, kit.between, kit.noise, kit.ramp = m, mix, between, noise, ramp
    return kit


def plain(name, rgb):
    kit = look(name)
    kit.emit.inputs["Color"].default_value = (*rgb, 1)
    return kit.mat


def give(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- katana
def katana():
    """4.74 studs: a wrapped, slightly tapered oval handle with a dark cap, a thin round guard (dark face, gold rim),
    a fitted brass collar, a 3.4 blade with a gentle curve, a ridge along it and a slanted tip."""
    base, length, steps = 1.34, 3.4, 18
    handle = cylinder("Handle", 0.085, 1.04, (0, 0, 0.61), vertices=12)
    for v in handle.data.vertices:
        taper = 0.93 + 0.07 * (v.co.z + 0.52) / 1.04  # a little slimmer toward the cap
        v.co.x *= 0.78 * taper
        v.co.y *= 1.20 * taper
    cap = tools.rounded_box("Cap", (0.155, 0.225, 0.10), (0, 0, 0.05), bevel=0.035, segments=2)
    guard = cylinder("Guard", 0.272, 0.07, (0, 0, 1.175), vertices=20)
    rim = cylinder("GuardRim", 0.305, 0.045, (0, 0, 1.175), vertices=20)
    collar = tools.rounded_box("Collar", (0.068, 0.215, 0.17), (0, 0, 1.295), bevel=0.012, segments=1)
    for v in collar.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.86
            v.co.y *= 0.90

    def bend(t):
        return 0.22 * t * t

    bm = bmesh.new()
    rows = []
    for i in range(steps + 1):
        t = i / steps
        thin = 1.0 if i < steps else 0.15
        spine_y, edge_y = 0.085 + bend(t), -0.10 + bend(t) + 0.02 * t
        spine_z, edge_z = base + length * t, base + length * 0.93 * t
        ridge_y, ridge_z = spine_y - 0.07, base + length * 0.975 * t
        rows.append([bm.verts.new((0.020 * thin, spine_y, spine_z)), bm.verts.new((0.028 * thin, ridge_y, ridge_z)),
                     bm.verts.new((0.0, edge_y, edge_z)),
                     bm.verts.new((-0.028 * thin, ridge_y, ridge_z)), bm.verts.new((-0.020 * thin, spine_y, spine_z))])
    for lower, upper in zip(rows, rows[1:]):
        for k in range(5):
            n = (k + 1) % 5
            bm.faces.new((lower[k], lower[n], upper[n], upper[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    blade = mesh_object("Blade", bm)
    ob = tools.join([handle, cap, guard, rim, collar, blade], "Samurai_Katana")
    shift = tools.centre_on_floor(ob)
    bpy.ops.object.shade_flat()

    k = look("KatanaLook")
    z = k.m("ADD", k.pos["Z"], shift.z)
    y = k.m("ADD", k.pos["Y"], shift.y)
    x = k.m("ADD", k.pos["X"], shift.x)
    t = k.m("MINIMUM", k.m("MAXIMUM", k.m("DIVIDE", k.m("SUBTRACT", z, base), length), 0.0), 1.0)
    edge_y = k.m("ADD", k.m("MULTIPLY_ADD", k.m("MULTIPLY", t, t), 0.22, -0.10), k.m("MULTIPLY", t, 0.02))
    from_edge = k.m("SUBTRACT", y, edge_y)
    wave = k.nodes.new("ShaderNodeTexWave")
    wave.wave_type, wave.bands_direction, wave.wave_profile = "BANDS", "Z", "SIN"
    wave.inputs["Scale"].default_value = 1.15
    wave.inputs["Distortion"].default_value = 1.4
    wave.inputs["Detail"].default_value = 0.0
    k.links.new(k.coord.outputs["Object"], wave.inputs["Vector"])
    wave_line = k.m("ADD", k.m("MULTIPLY", k.m("SUBTRACT", wave.outputs["Fac"], 0.5), k.m("MULTIPLY_ADD", t, -0.030, 0.036)), 0.050)
    steel = k.ramp(k.noise(60, 2, stretch=(1, 1, 0.05)), [(0.3, (0.085, 0.10, 0.145, 1)), (0.7, (0.11, 0.125, 0.175, 1))])
    blade_colour = k.mix(k.m("LESS_THAN", from_edge, 0.118), steel, (0.27, 0.29, 0.34))
    blade_colour = k.mix(k.m("LESS_THAN", from_edge, wave_line), blade_colour, (0.42, 0.44, 0.47))  # a subtle wave
    blade_colour = k.mix(k.m("LESS_THAN", from_edge, 0.011), blade_colour, (0.82, 0.84, 0.87))
    blade_colour = k.mix(k.m("GREATER_THAN", from_edge, 0.168), blade_colour, (0.045, 0.05, 0.075))
    # the wrap: black over a pale underlayer, a row of ivory diamonds down each broad face (refs/15_katana.webp)
    pitch, half_w, half_h = 0.173, 0.060, 0.070
    along = k.m("MULTIPLY", k.m("ABSOLUTE", k.m("SUBTRACT", k.m("FRACT", k.m("DIVIDE", k.m("SUBTRACT", z, 0.115), pitch)), 0.5)), pitch)
    diamond = k.m("LESS_THAN", k.m("ADD", k.m("DIVIDE", k.m("ABSOLUTE", y), half_w), k.m("DIVIDE", along, half_h)), 1.0)
    diamond = k.m("MULTIPLY", diamond, k.m("GREATER_THAN", k.m("ABSOLUTE", k.normal["X"]), 0.45))
    hilt = k.mix(diamond, (0.012, 0.012, 0.016), (0.78, 0.71, 0.52))
    hilt = k.mix(k.m("LESS_THAN", z, 0.10), hilt, (0.018, 0.018, 0.022))  # the cap
    # the guard: a dark face with one gold ring on it, a warm gold rim
    radius = k.m("SQRT", k.m("ADD", k.m("MULTIPLY", x, x), k.m("MULTIPLY", y, y)))
    on_face = k.m("GREATER_THAN", k.m("ABSOLUTE", k.normal["Z"]), 0.5)
    face = k.mix(k.m("MULTIPLY", k.between(radius, 0.165, 0.195), on_face), (0.030, 0.022, 0.014), (0.62, 0.42, 0.10))
    guard_colour = k.mix(k.m("GREATER_THAN", radius, 0.274), face, (0.78, 0.55, 0.14))
    brass = k.ramp(k.noise(40, 2, stretch=(1, 1, 0.1)), [(0.3, (0.27, 0.17, 0.045, 1)), (0.7, (0.36, 0.23, 0.065, 1))])
    hilt = k.mix(k.between(z, 1.13, 1.215), hilt, guard_colour)
    hilt = k.mix(k.between(z, 1.215, 1.385), hilt, brass)
    k.links.new(k.mix(k.m("GREATER_THAN", z, 1.385), hilt, blade_colour), k.emit.inputs["Color"])
    tools.finish(ob, k.mat, "samurai_katana", 1100, 6, roughness=0.22, metallic=0.75,
                 arm_at=(0, 0.9, 0.3), look_at=(0, 0, 2.3), ortho=6.2, size=(360, 620))


# ---------------------------------------------------------------- greataxe
def crescent(sign, zc, nicks):
    """One blade's outline, (y, z, is_root) points: a tall root at the socket, the top and bottom edges curving out
    to the tips, and ONE broad continuous arc between them, full in the middle. `nicks`: (angle, half-width in
    degrees, depth in studs), each a small angled bite out of that arc."""
    def curve(a, c, b, count):
        out = []
        for i in range(1, count + 1):
            s = i / (count + 1)
            out.append(tuple((1 - s) ** 2 * a[k] + 2 * s * (1 - s) * c[k] + s * s * b[k] for k in range(2)))
        return out

    def arc(angle, depth=0.0):
        a = math.radians(angle)
        return (-0.50 - (1.14 - depth) * math.cos(a), zc + (1.52 - depth * 1.2) * math.sin(a))

    root_top, tip_top = (-0.19, zc + 0.74), arc(60)
    points = [(*root_top, True, root_top)] + [(*p, False, p) for p in curve(root_top, (-0.66, zc + 0.80), tip_top, 3)]
    angle = 60.0
    for centre, half, depth in sorted(nicks, reverse=True):
        while angle > centre + half + 0.01:
            points.append((*arc(angle), False, arc(angle)))
            angle = max(angle - 5.0, centre + half)
        points.append((*arc(centre + half), False, arc(centre + half)))
        points.append((*arc(centre + half * 0.35, depth), False, arc(centre + half * 0.35)))  # off-centre: an angled nick
        points.append((*arc(centre - half), False, arc(centre - half)))
        angle = centre - half - 5.0
    while angle > -60.0:
        points.append((*arc(angle), False, arc(angle)))
        angle -= 5.0
    tip_low, root_low = arc(-60), (-0.19, zc - 0.74)
    points.append((*tip_low, False, tip_low))
    points += [(*p, False, p) for p in curve(tip_low, (-0.66, zc - 0.80), root_low, 3)] + [(*root_low, True, root_low)]
    return [(y * sign, z, root, (base[0] * sign, base[1])) for y, z, root, base in points]


def blade(name, outline, sign, zc, steel, silver):
    """A blade with depth across its face: thickest in a core beside the socket, a cheek that falls away from it at
    a shallow angle, then the cutting bevel down to a thin edge on the outline."""
    count = len(outline)
    clean = [(*point[3], point[2]) for point in outline]  # the un-nicked curve: the face is built from this
    area = sum(clean[i][0] * clean[(i + 1) % count][1] - clean[(i + 1) % count][0] * clean[i][1] for i in range(count))
    turn = 1.0 if area > 0 else -1.0
    cheek = []
    for i in range(count):
        (y0, z0, _), (y1, z1, root), (y2, z2, _) = clean[i - 1], clean[i], clean[(i + 1) % count]
        normals = []
        for (ay, az), (by, bz) in (((y0, z0), (y1, z1)), ((y1, z1), (y2, z2))):
            size = math.hypot(by - ay, bz - az) or 1.0
            normals.append((-(bz - az) / size * turn, (by - ay) / size * turn))
        ny, nz = normals[0][0] + normals[1][0], normals[0][1] + normals[1][1]
        size = math.hypot(ny, nz) or 1.0
        inset = 0.04 if root else 0.24
        cheek.append((y1 + ny / size * inset, z1 + nz / size * inset))
    middle = (-0.46 * sign, zc)
    core = [(middle[0] + (y - middle[0]) * 0.44, middle[1] + (z - middle[1]) * 0.44) for y, z, _ in clean]
    bm = bmesh.new()
    rows = {}
    for side in (1, -1):
        rows[("core", side)] = [bm.verts.new((0.145 * side, y, z)) for y, z in core]
        rows[("cheek", side)] = [bm.verts.new(((0.115 if outline[i][2] else 0.085) * side, y, z)) for i, (y, z) in enumerate(cheek)]
        rows[("rim", side)] = [bm.verts.new(((0.10 if root else 0.012) * side, y, z)) for y, z, root, _base in outline]
    faces = {0: [], 1: []}
    faces[0].append(bm.faces.new(rows[("core", 1)]))
    faces[0].append(bm.faces.new(list(reversed(rows[("core", -1)]))))
    for i in range(count):
        j = (i + 1) % count
        for side in (1, -1):
            a, b, c = rows[("core", side)], rows[("cheek", side)], rows[("rim", side)]
            order = (lambda q: q) if side == 1 else (lambda q: tuple(reversed(q)))
            faces[0].append(bm.faces.new(order((a[j], a[i], b[i], b[j]))))
            faces[1].append(bm.faces.new(order((b[j], b[i], c[i], c[j]))))
        faces[1].append(bm.faces.new((rows[("rim", 1)][j], rows[("rim", 1)][i], rows[("rim", -1)][i], rows[("rim", -1)][j])))
    for index, group in faces.items():
        for face in group:
            face.material_index = index
            face.smooth = index == 0  # the face rolls from the core into the cheek; the bevel stays a crisp plane
    ob = mesh_object(name, bm)
    ob.data.materials.append(steel)
    ob.data.materials.append(silver)
    return ob


def greataxe(clean=False):
    """5.9 studs, the head 3.3 wide (target design/kits/refs/6.png)."""
    zc = 4.55
    k = look("AxeMain")
    z = k.pos["Z"]  # the parts are built on the floor already: the lowest point is the butt at z = 0
    out_y, out_x = k.m("ABSOLUTE", k.pos["Y"]), k.m("ABSOLUTE", k.pos["X"])
    radius = k.m("SQRT", k.m("ADD", k.m("MULTIPLY", out_x, out_x), k.m("MULTIPLY", out_y, out_y)))
    wood = k.ramp(k.noise(10, 3, stretch=(1, 1, 0.05)), [(0.3, (0.36, 0.17, 0.06, 1)), (0.7, (0.44, 0.21, 0.075, 1))])
    shaft = k.mix(k.between(z, 0.55, 2.2), wood, (0.085, 0.040, 0.022))
    result = k.mix(k.m("GREATER_THAN", radius, 0.115), shaft, (0.052, 0.057, 0.070))  # gunmetal fittings
    is_rivet = k.m("MULTIPLY", k.m("GREATER_THAN", out_x, 0.196), k.m("LESS_THAN", out_y, 0.2))
    k.links.new(k.mix(is_rivet, result, (0.30, 0.32, 0.37)), k.emit.inputs["Color"])
    main = k.mat
    s = look("AxeSteel")  # the blade's face: a cooler, darker steel, a little uneven
    s.links.new(s.ramp(s.noise(3, 2), [(0.3, (0.050, 0.060, 0.098, 1)), (0.7, (0.066, 0.078, 0.120, 1))]), s.emit.inputs["Color"])
    steel, silver = s.mat, plain("AxeEdge", (0.46, 0.48, 0.52))

    parts = [cylinder("Shaft", 0.10, zc + 0.35, (0, 0, (zc + 0.55 + 0.2) / 2), vertices=10)]
    parts.append(tools.rounded_box("Butt", (0.30, 0.30, 0.30), (0, 0, 0.15), bevel=0.09, segments=2))
    parts.append(tools.rounded_box("Knob", (0.26, 0.26, 0.22), (0, 0, zc + 0.86), bevel=0.08, segments=2))
    for height in (0.78, 1.18, 1.58, 1.98):
        parts.append(cylinder("Band", 0.14, 0.17, (0, 0, height), vertices=12))
    parts.append(tools.rounded_box("Socket", (0.38, 0.50, 1.56), (0, 0, zc), bevel=0.13, segments=1))  # chamfered corners
    for x in (-0.19, 0.19):
        for dz in (-0.34, 0.34):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.075, location=(x, 0, zc + dz))
            rivet = bpy.context.active_object
            rivet.scale = (0.55, 1, 1)
            parts.append(rivet)
    for part in parts:
        give(part, main)
    # the wear: one small angled nick, no deeper than the bevel (0.24), and a shallower one on the other blade
    parts.append(blade("BladeA", crescent(-1, zc, [] if clean else [(-27, 4.5, 0.13)]), -1, zc, steel, silver))
    parts.append(blade("BladeB", crescent(1, zc, [] if clean else [(21, 3.5, 0.07)]), 1, zc, steel, silver))
    ob = tools.join(parts, "Greataxe_Axe")
    tools.centre_on_floor(ob)
    tools.finish(ob, [main, steel, silver], "greataxe_axe_clean" if clean else "greataxe_axe", 1700, 14, roughness=0.42,
                 metallic=0.45, arm_at=(0, 1.9, 0.3), look_at=(0, 0, 3.2), ortho=8.2, size=(420, 640))


# ---------------------------------------------------------------- bow
def bow(drawn=False):
    """4.8 studs: a slim grip with a narrow green wrap, two flat amber limbs that sweep back and flick forward at slim
    tips, a dark binding on each tip and a dark string. The back of the bow faces -Y (toward the target). `drawn`:
    the limbs flexed toward the archer and the string pulled back DRAW studs to the drawing hand."""
    centre, grip_half = 2.4, 0.40
    flex = 1.0 if drawn else 0.0
    draw = float(os.environ.get("BOW_DRAW", "1.45"))

    def limb_point(t, sign):
        y = 0.95 * t * t - 0.42 * max(0.0, t - 0.72) / 0.28 * (t - 0.72) * 3.0 + flex * 0.40 * t * t
        return y, centre + sign * (grip_half + 1.98 * t * (1.0 - 0.09 * flex * t))

    def limb(sign, name):
        steps, back, belly = 14, [], []
        for i in range(steps + 1):
            t = i / steps
            width = 0.17 - 0.125 * t
            y, z = limb_point(t, sign)
            back.append((y - width / 2, z))
            belly.append((y + width / 2, z))
        return profile_solid(name, back + list(reversed(belly)), 0.24, lambda y, z: 1.0 - 0.62 * min(1.0, abs(z - centre) / 2.4))

    (wood, set_wrap), dark = bow_wood(), plain("BowDark", (0.012, 0.010, 0.008))
    parts = [give(tools.rounded_box("Grip", (0.21, 0.25, grip_half * 2), (0, 0.02, centre), bevel=0.085, segments=3), wood)]
    for side in (-1, 1):
        parts.append(give(limb(side, "Limb"), wood))
    tips = [limb_point(1.0, side) for side in (-1, 1)]
    for y, z in tips:
        parts.append(give(tools.rounded_box("Binding", (0.085, 0.085, 0.11), (0, y, z - 0.06 * (1 if z > centre else -1)),
                                            bevel=0, segments=1), dark))
    rest_y = 0.95 - 0.42 * 0.28 * 3.0 + 0.03  # where the string sits with the bow at rest
    if drawn:
        for y, z in tips:
            parts.append(give(tube("String", (0, y + 0.03, z), (0, rest_y + draw, centre), 0.028), dark))
    else:
        (y0, z0), (y1, z1) = tips
        parts.append(give(tube("String", (0, y0 + 0.03, z0), (0, y1 + 0.03, z1), 0.028), dark))
    ob = tools.join(parts, "Archer_BowDrawn" if drawn else "Archer_Bow")
    shift = tools.centre_on_floor(ob)
    set_wrap(centre - shift.z)
    bpy.ops.object.shade_flat()
    print("BOW grip in the model (y, z):", round(0.02 - shift.y, 3), round(centre - shift.z, 3),
          "string's hand point (y):", round(rest_y + (draw if drawn else 0) - shift.y, 3))
    tools.finish(ob, [wood, dark], "archer_bow_drawn" if drawn else "archer_bow", 1100, 6 if not drawn else 7,
                 roughness=0.6, metallic=0.0, arm_at=(0, 1.6, 1.4), look_at=(0, 0.3, 2.4), ortho=6.4, size=(360, 620))


def bow_wood():
    """Warm amber on the broad faces, a darker brown on the limbs' sides, a narrow forest-green wrap on the grip."""
    k = look("BowLook")
    grain = k.noise(9, 2, stretch=(1, 1, 0.05))
    face = k.ramp(grain, [(0.3, (0.56, 0.27, 0.07, 1)), (0.7, (0.64, 0.32, 0.09, 1))])
    side = k.ramp(grain, [(0.3, (0.17, 0.075, 0.025, 1)), (0.7, (0.21, 0.095, 0.03, 1))])
    colour = k.mix(k.m("GREATER_THAN", k.m("ABSOLUTE", k.normal["X"]), 0.7), face, side)
    above = k.nodes.new("ShaderNodeMath")
    above.operation = "GREATER_THAN"
    below = k.nodes.new("ShaderNodeMath")
    below.operation = "LESS_THAN"
    k.links.new(k.pos["Z"], above.inputs[0])
    k.links.new(k.pos["Z"], below.inputs[0])
    k.links.new(k.mix(k.m("MULTIPLY", above.outputs[0], below.outputs[0]), colour, (0.022, 0.085, 0.044)), k.emit.inputs["Color"])

    def set_wrap(middle):
        above.inputs[1].default_value, below.inputs[1].default_value = middle - 0.27, middle + 0.27

    set_wrap(2.4)
    return k.mat, set_wrap


def arrow():
    """3.4 studs, standing on its nock with the point up: a straight pale shaft, a small steel point, three ivory
    feathers with a green band in front of them. Light and quick."""
    shaft = give(cylinder("Shaft", 0.03, 3.1, (0, 0, 1.60), vertices=8), plain("ArrowShaft", (0.60, 0.42, 0.20)))
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.07, radius2=0.0, depth=0.26, location=(0, 0, 3.27))
    point = give(bpy.context.active_object, plain("ArrowSteel", (0.42, 0.44, 0.48)))
    nock = give(cylinder("Nock", 0.036, 0.07, (0, 0, 0.035), vertices=8), plain("ArrowDark", (0.012, 0.010, 0.008)))
    band = give(cylinder("Band", 0.038, 0.07, (0, 0, 0.80), vertices=8), plain("ArrowGreen", (0.022, 0.085, 0.044)))
    ivory = plain("ArrowIvory", (0.82, 0.78, 0.66))
    feathers = []
    for index in range(3):
        angle = math.radians(90 + 120 * index)
        feather = profile_solid("Feather", [(0.03, 0.16), (0.17, 0.24), (0.17, 0.62), (0.03, 0.74)], 0.014)
        feather.rotation_euler = (0, 0, angle)
        feathers.append(give(feather, ivory))
    ob = tools.join([shaft, point, nock, band] + feathers, "Archer_Arrow")
    tools.centre_on_floor(ob)
    bpy.ops.object.shade_flat()
    tools.finish(ob, list({slot.material.name: slot.material for slot in ob.material_slots}.values()), "archer_arrow", 300, 7,
                 roughness=0.6, metallic=0.0, arm_at=(0, 0.9, 1.0), look_at=(0, 0, 1.7), ortho=4.4, size=(300, 620))


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
{"katana": katana, "greataxe": greataxe, "greataxe_clean": lambda: greataxe(clean=True), "bow": bow,
 "bow_drawn": lambda: bow(drawn=True), "arrow": arrow}[WHICH]()
