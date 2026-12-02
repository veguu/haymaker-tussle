"""The weapon models of the rework's kits, made in Blender: the Samurai's katana, the Greataxe, the Archer's bow
(at rest, and a second model at full draw) and the Archer's arrow.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/kits/weapons.py -- katana|greataxe|greataxe_clean|bow|bow_drawn|arrow

Vault: 14 3D Modeling / Blender Mastery 4. Grey models; every colour is a material built in 3D in Blender and
baked to one 1024 image per piece (kit_model_tools.bake). Each stands UP its own length (z), bounding box
centred in X and Y, bottom at z = 0; sizes are real studs against the 5-stud R6 body (arm 1 x 2 x 1). The
cutting edge / the bow's back faces -Y.

v5 (2026-11-29): all three remade from the owner's brief, design/kits/three-weapon-art-brief.txt (Breakwater,
Kingfisher, Evening Reed); each builder's docstring says how. The v4 builders are kept in weapons_v4.py and the v4
models as out/export/*_v4.glb. Acceptance views: animations/hand/brief_views.py. The v4 notes, for the record:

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


def hexc(code):
    """A hex swatch (sRGB, as the brief gives them) as the linear colour Blender's nodes want."""
    def linear(value):
        value /= 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    code = code.lstrip("#")
    return tuple(linear(int(code[i:i + 2], 16)) for i in (0, 2, 4))


def soften(ob, degrees=35):
    """Smooth shading with a hard line wherever two faces meet at more than `degrees`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for made in bm.faces:
        made.smooth = True
    for edge in bm.edges:
        edge.smooth = len(edge.link_faces) == 2 and edge.calc_face_angle() < math.radians(degrees)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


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

    # Painting by layers: a colour AND how the surface shines (roughness, metallic), so one piece can carry bright
    # silver, quiet steel and dull wood. done() wires the colour to the bake and leaves the shine on a "PBR" node
    # for kit_model_tools.bake's second image (green = roughness, blue = metallic).
    def base(colour, rough, metal):
        kit.colour, kit.shine = colour, (1.0, rough, metal)

    def paint(mask, colour, rough, metal):
        kit.colour = mix(mask, kit.colour, colour)
        kit.shine = mix(mask, kit.shine, (1.0, rough, metal))

    def done():
        def socket(value):
            if not isinstance(value, tuple):
                return value
            node = nodes.new("ShaderNodeRGB")
            node.outputs[0].default_value = (*value, 1)
            return node.outputs[0]
        links.new(socket(kit.colour), emit.inputs["Color"])
        hold = nodes.new("NodeReroute")
        hold.name = "PBR"
        links.new(socket(kit.shine), hold.inputs[0])

    kit.base, kit.paint, kit.done = base, paint, done
    return kit


def plain(name, rgb):
    kit = look(name)
    kit.emit.inputs["Color"].default_value = (*rgb, 1)
    return kit.mat


def give(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- katana ("Evening Reed", the brief of 2026-11-29)
def katana_blade(base, length, mats):
    """One closed shell: a flat back, then on each side a darker plane down to a ridge and a brighter plane from the
    ridge to the cutting edge, the two at a real angle to each other (about 29 degrees). One gentle sweep the whole
    length; at the tip the cutting edge makes one turn up to the back's line. Every point carries `kat_t` (0 at the
    collar .. 1 at the point) and `kat_e` (0 on the edge, 1 on the ridge, 2 on the back) for the painted temper line."""
    tip = 0.30 / length
    stations = [(i / 20 * (1 - tip), 0.0) for i in range(21)] + [(1 - tip + tip * v, v) for v in (0.2, 0.4, 0.6, 0.78, 0.92, 0.985)]
    bm = bmesh.new()
    rows, t_values, e_values = [], [], []
    for t, v in stations:
        body_t = min(t, 1 - tip)
        wide = 0.19 - 0.05 * body_t / (1 - tip)
        slim = (0.75 + 0.25 * (1 - t)) * max(1 - v, 0.05)
        back_y = 0.26 * t * t + 0.09 * wide / 0.19
        edge_y = back_y - wide * (1 - v ** 1.7)
        ridge_y = back_y - 0.36 * wide * max(1 - v, 0.05)
        z = base + length * t
        rows.append([bm.verts.new((0.022 * slim, back_y, z)), bm.verts.new((0.036 * slim, ridge_y, z)),
                     bm.verts.new((0.0, edge_y, z)),
                     bm.verts.new((-0.036 * slim, ridge_y, z)), bm.verts.new((-0.022 * slim, back_y, z))])
        t_values += [t] * 5
        e_values += [2.0, 1.0, 0.0, 1.0, 2.0]
    group = {}
    planes = ((1, "dark+"), (2, "bright+"), (2, "bright-"), (1, "dark-"), (0, "back"))
    for lower, upper in zip(rows, rows[1:]):
        for n in range(5):
            m = (n + 1) % 5
            made = bm.faces.new((lower[n], lower[m], upper[m], upper[n]))
            made.material_index, made.smooth = planes[n][0], True
            group[made] = planes[n][1]
    for ring, index in ((list(reversed(rows[0])), 0), (rows[-1], 2)):
        made = bm.faces.new(ring)
        made.material_index, made.smooth = index, True
        group[made] = "cap%d" % index
    for edge in bm.edges:
        linked = edge.link_faces
        edge.smooth = len(linked) == 2 and group[linked[0]] == group[linked[1]]
    ob = mesh_object("Blade", bm)
    for name, values in (("kat_t", t_values), ("kat_e", e_values)):
        ob.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values)
    for mat in mats:
        ob.data.materials.append(mat)
    return ob


def katana():
    """4.9 studs. The handle is 1.34 so a 1-stud block hand (0.76 up the model) leaves wrap showing above and below it;
    the blade is 3.26, which keeps the point where the v4 sword's was from the hand."""
    cap_top, wrap_low, wrap_top, handle_top = 0.10, 0.20, 1.37, 1.44
    guard_z, collar_low, collar_top, base, length = 1.475, 1.505, 1.685, 1.64, 3.26
    half_x, half_y = 0.068, 0.105
    # ---- the steel
    back = look("KatanaBack")
    back.base(hexc("#4A5868"), 0.34, 0.70)
    back.done()
    dark = look("KatanaDark")
    dark.base(dark.ramp(dark.noise(40, 2, stretch=(1, 1, 0.04)), [(0.3, (*hexc("#5E6E80"), 1)), (0.7, (*hexc("#6A7A8C"), 1))]), 0.30, 0.70)
    dark.done()
    bright = look("KatanaBright")
    t, e = attribute(bright, "kat_t"), attribute(bright, "kat_e")
    swell = bright.m("MULTIPLY", bright.m("SINE", bright.m("MULTIPLY", t, 2 * math.pi * 4.5)), bright.m("MULTIPLY_ADD", t, -0.10, 0.12))
    line = bright.m("ADD", swell, 0.36)  # a handful of long, shallow swells that die away toward the point
    on_line = bright.m("MULTIPLY", bright.m("LESS_THAN", bright.m("ABSOLUTE", bright.m("SUBTRACT", e, line)), 0.045),
                       bright.m("LESS_THAN", t, 0.93))
    bright.base(hexc("#CDD7DE"), 0.15, 0.60)
    bright.paint(on_line, hexc("#A2AEB9"), 0.30, 0.60)  # fine, low-contrast mist grey, inside the edge, never on it
    bright.done()
    steel = [back.mat, dark.mat, bright.mat]

    # ---- the hilt: one look painted by place
    handle = tools.loft("Handle", oval_rings([(cap_top - 0.02, half_x * 0.94, half_y * 0.94), (0.45, half_x * 0.97, half_y * 0.97),
                                              (wrap_top, half_x, half_y), (wrap_top + 0.002, half_x + 0.012, half_y + 0.012),
                                              (handle_top + 0.01, half_x + 0.012, half_y + 0.012)], sides=14))
    cap = tools.rounded_box("Cap", (0.17, 0.245, 0.11), (0, 0, 0.055), bevel=0.045, segments=3)
    guard = tools.loft("Guard", [[(0.225 * r * math.cos(2 * math.pi * n / 22), 0.28 * r * math.sin(2 * math.pi * n / 22), guard_z + dz)
                                  for n in range(22)] for dz, r in ((-0.030, 0.93), (-0.014, 1.0), (0.014, 1.0), (0.030, 0.93))])

    def collar_ring(z, scale):
        return [(x * scale, y * scale, z) for x, y in ((0.046, 0.108), (0.056, 0.030), (0.022, -0.118), (-0.022, -0.118), (-0.056, 0.030), (-0.046, 0.108))]
    collar = tools.loft("Collar", [collar_ring(collar_low - 0.01, 1.16), collar_ring(collar_low + 0.028, 1.16),
                                   collar_ring(collar_low + 0.030, 1.0), collar_ring(collar_top, 0.90)])
    placeholder = bpy.data.materials.new("KatanaHiltHold")  # the hilt's look needs the model's final place: made below
    for part, degrees in ((handle, 50), (cap, 40), (guard, 40), (collar, 25)):
        soften(part, degrees)
        give(part, placeholder)
    blade = katana_blade(base, length, steel)
    ob = tools.join([handle, cap, guard, collar, blade], "Samurai_Katana")
    shift = tools.centre_on_floor(ob)

    k = look("KatanaHilt")
    x, y, z = (k.m("ADD", k.pos[axis], getattr(shift, axis.lower())) for axis in "XYZ")
    ax = k.m("ABSOLUTE", x)
    # the wrap, built from the layers a viewer should see: an ivory underlayer, then broad deep-indigo bands laid
    # round it from opposing directions; each crossing covers a corner of the underlayer and leaves a diamond
    k.base(k.ramp(k.noise(70, 2), [(0.3, (*hexc("#CDBF9F"), 1)), (0.7, (*hexc("#DDD1B6"), 1))]), 0.70, 0.0)
    s = k.m("DIVIDE", y, half_y)
    v = k.m("DIVIDE", k.m("SUBTRACT", z, wrap_low), (wrap_top - wrap_low) / 8.0)  # eight openings along the face

    def band(value):
        cell = k.m("DIVIDE", value, 2.0)
        from_even = k.m("SUBTRACT", 1.0, k.m("ABSOLUTE", k.m("MULTIPLY_ADD", k.m("FRACT", cell), 2.0, -1.0)))
        return from_even, k.m("FLOOR", k.m("ADD", cell, 0.5))

    width = 0.52
    (far_a, index_a), (far_b, index_b) = band(k.m("MULTIPLY_ADD", v, 2.0, s)), band(k.m("MULTIPLY_ADD", v, -2.0, s))
    in_a, in_b = k.m("LESS_THAN", far_a, width), k.m("LESS_THAN", far_b, width)
    a_on_top = k.m("GREATER_THAN", k.m("FRACT", k.m("DIVIDE", k.m("ADD", index_a, index_b), 2.0)), 0.25)  # over, under, over
    covered = k.m("MAXIMUM", k.m("MAXIMUM", in_a, in_b), k.m("GREATER_THAN", k.m("ABSOLUTE", s), 0.74))
    tone = k.mix(k.m("MAXIMUM", k.m("MULTIPLY", in_a, k.m("SUBTRACT", 1.0, in_b)), k.m("MULTIPLY", k.m("MULTIPLY", in_a, in_b), a_on_top)),
                 hexc("#1B2253"), hexc("#262F6E"))
    k.paint(covered, tone, 0.85, 0.0)
    both = k.m("MULTIPLY", in_a, in_b)
    under_a = k.m("MULTIPLY", k.m("MULTIPLY", both, a_on_top), k.between(far_a, width - 0.13, width))
    under_b = k.m("MULTIPLY", k.m("MULTIPLY", both, k.m("SUBTRACT", 1.0, a_on_top)), k.between(far_b, width - 0.13, width))
    k.paint(k.m("MAXIMUM", under_a, under_b), hexc("#0B0E2A"), 0.90, 0.0)  # the shade where one band passes over the other
    # one muted vermilion binding near the end cap: the Samurai's warm accent
    k.paint(k.between(z, cap_top + 0.022, cap_top + 0.092), hexc("#AB4839"), 0.70, 0.0)
    # the narrow upper collar and the rounded blue-black end cap, with one small reed cut on the cap
    k.paint(k.between(z, wrap_top, handle_top + 0.02), hexc("#2A221C"), 0.50, 0.70)
    k.paint(k.between(z, handle_top - 0.022, handle_top + 0.02), hexc("#A8843F"), 0.34, 1.0)
    k.paint(k.m("LESS_THAN", z, cap_top + 0.005), hexc("#121828"), 0.45, 0.40)
    rise = k.m("DIVIDE", k.m("SUBTRACT", z, 0.022), 0.066)
    reed = k.m("LESS_THAN", k.m("ABSOLUTE", k.m("SUBTRACT", y, k.m("MULTIPLY_ADD", rise, 0.060, -0.030))), k.m("MULTIPLY_ADD", rise, -0.016, 0.017))
    k.paint(k.m("MULTIPLY", k.m("MULTIPLY", reed, k.between(rise, 0.0, 1.0)), k.m("GREATER_THAN", ax, 0.06)), hexc("#BB9452"), 0.32, 1.0)
    # the guard: a quiet blackened-bronze face, a softly rounded antique-gold lip, and two tapered reed leaves that
    # sweep from the lower-left quadrant toward the upper edge: one a gold inlay, one an incised dark line
    in_guard = k.between(z, guard_z - 0.034, guard_z + 0.034)
    k.paint(in_guard, k.ramp(k.noise(18, 2), [(0.3, (*hexc("#3A2F26"), 1)), (0.7, (*hexc("#483A2E"), 1))]), 0.55, 0.60)
    rim = k.m("SQRT", k.m("ADD", k.m("POWER", k.m("DIVIDE", x, 0.225), 2.0), k.m("POWER", k.m("DIVIDE", y, 0.28), 2.0)))
    k.paint(k.m("MULTIPLY", in_guard, k.m("GREATER_THAN", rim, 0.885)), hexc("#BB9452"), 0.30, 1.0)
    flat_face = k.m("MULTIPLY", in_guard, k.m("LESS_THAN", rim, 0.86))
    for start_x, lean, curl, y_low, y_high, thick, colour, shine in (
            (-0.135, 0.040, 0.075, -0.170, 0.220, 0.020, "#BB9452", (0.32, 1.0)),
            (-0.180, 0.018, 0.062, -0.120, 0.130, 0.0100, "#050403", (0.80, 0.2)),
            # the incised leaf's lit lip: a thin dull-gold line along one side of the cut, so the dark line reads as
            # a groove on the dark bronze and not as nothing (review, 2026-11-29)
            (-0.166, 0.018, 0.062, -0.120, 0.130, 0.0045, "#8A6E3C", (0.40, 0.9))):
        up = k.m("DIVIDE", k.m("SUBTRACT", y, y_low), y_high - y_low)
        centre = k.m("ADD", k.m("MULTIPLY", up, lean), k.m("MULTIPLY_ADD", k.m("MULTIPLY", up, up), curl, start_x))
        half = k.m("MULTIPLY", k.m("POWER", k.m("MAXIMUM", k.m("SUBTRACT", 1.0, up), 0.0), 0.75), thick)
        leaf = k.m("MULTIPLY", k.between(up, 0.0, 1.0), k.m("LESS_THAN", k.m("ABSOLUTE", k.m("SUBTRACT", x, centre)), half))
        k.paint(k.m("MULTIPLY", flat_face, leaf), hexc(colour), *shine)
    # the blade collar: brass a little duller than the guard's lip, a fine brighter rim where it meets the guard
    in_collar = k.between(z, guard_z + 0.034, collar_top + 0.01)
    k.paint(in_collar, k.ramp(k.noise(30, 2, stretch=(1, 1, 0.1)), [(0.3, (*hexc("#8E6F36"), 1)), (0.7, (*hexc("#A07F40"), 1))]), 0.40, 1.0)
    k.paint(k.m("MULTIPLY", in_collar, k.m("LESS_THAN", z, collar_low + 0.029)), hexc("#C39F58"), 0.30, 1.0)
    k.done()
    for slot in ob.material_slots:
        if slot.material == placeholder:
            slot.material = k.mat
    print("KATANA the hand's point up the model:", 0.76, "shift", tuple(round(c, 3) for c in shift))
    tools.finish(ob, [k.mat] + steel, "samurai_katana", 1400, 5, roughness=0.3, metallic=0.75, split_materials=True,
                 arm_at=(0, 0.9, 0.3), look_at=(0, 0, 2.4), ortho=6.4, size=(360, 620))


# ---------------------------------------------------------------- greataxe ("Breakwater", the brief of 2026-11-29)
def axe_blade(name, sign, zc, nick, mats):
    """One sea-worn crescent as ONE closed shell (design/kits/three-weapon-art-brief.txt, 01).

    The outline, in the head's own (y out from the socket, z up): a root inside the socket, an upper shoulder that
    sweeps out in a shallow concave curve to the upper horn, the cutting arc (half an ellipse, many short segments)
    out through the middle and back in to a slightly longer lower horn, the lower shoulder back to the root.

    The face is a height field over that outline, the same on both sides: thin on the outline, up a crisp bevel
    to the bevel line (the outline moved inward: wide and silver along the arc, narrowing to each horn, narrow and
    gunmetal along the shoulders), then a shallow convex cheek, thickest beside the socket. Bevel and cheek are
    neighbouring faces of the one shell; the colour change is a material boundary on it. `nick`: (angle on the arc,
    depth) points that replace the arc between their first and last angle: the outline itself is cut, the bevel
    line is not moved, so the bevel follows the notch's lips and the notch has a small closed wall."""
    K, M = 8, 3
    root_y, ell_y, ry, rz_up, rz_low = 0.20, 0.50, 1.26, 1.45, 1.60
    top_angle, low_angle = 50.0, -52.0

    def arc(theta):
        a = math.radians(theta)
        return (ell_y + ry * math.cos(a), (rz_up if theta >= 0 else rz_low) * math.sin(a))

    def bezier(a, c, b, t):
        return tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in range(2))

    def smoothstep(low, high, value):
        t = min(1.0, max(0.0, (value - low) / (high - low)))
        return t * t * (3 - 2 * t)

    chain = []  # root-top -> upper horn -> arc -> lower horn -> root-bottom
    for k in range(K + 1):
        chain.append(dict(base=bezier((root_y, 0.50), (1.00, 0.50), arc(top_angle), k / K), kind="top", k=k,
                          width=0.05 - 0.015 * (k / K) ** 3, slope=0.6 if k < K else 0.5, depth=0.0, nick=0))
    cut = sorted(nick, reverse=True)
    angles = [(float(t), 0.0, 0) for t in range(46, -49, -4) if not (cut and cut[-1][0] <= t <= cut[0][0])]
    angles += [(t, d, 1) for t, d in cut]
    for theta, depth, in_nick in sorted(angles, reverse=True):
        s = (top_angle - theta) / (top_angle - low_angle)
        chain.append(dict(base=arc(theta), kind="arc", k=K, width=0.035 + 0.115 * math.sin(math.pi * s) ** 0.6,
                          slope=0.39, depth=depth, nick=in_nick))
    for k in range(K, -1, -1):
        chain.append(dict(base=bezier((root_y, -0.54), (1.00, -0.56), arc(low_angle), k / K), kind="low", k=k,
                          width=0.05 - 0.015 * (k / K) ** 3, slope=0.6 if k < K else 0.5, depth=0.0, nick=0))
    count = len(chain)
    for i, point in enumerate(chain):
        here = Vector(point["base"])
        before = (here - Vector(chain[i - 1]["base"])).normalized() if i > 0 else None
        after = (Vector(chain[i + 1]["base"]) - here).normalized() if i < count - 1 else None
        along = (before + after) if before and after else (before or after)
        miter = min(2.0, 2.0 / along.length) if before and after else 1.0
        along = along.normalized()
        inward = Vector((along.y, -along.x))  # (y, z) points; the chain runs clockwise, so this points into the blade
        edge = 0.012 + 0.068 * (1 - smoothstep(0.22, 0.50, here.x))  # the root is full: it carries the blade
        point["out"] = here + inward * point["depth"]
        point["out_h"] = edge + point["slope"] * point["depth"]
        point["in"] = here + inward * point["width"] * miter
        point["in_h"] = edge + point["slope"] * point["width"]
    spine = []
    for k in range(K + 1):
        a, b = chain[k]["in"], chain[count - 1 - k]["in"]
        middle = (a + b) / 2
        spine.append((middle, 0.155 - 0.06 * smoothstep(0.2, 1.27, middle.x)))

    bm = bmesh.new()
    group = {}

    def vert(side, yz, h):
        return bm.verts.new((side * h, yz.x * sign, zc + yz.y))

    def face(verts, material, name_):
        made = bm.faces.new(verts)
        made.material_index = material
        made.smooth = True
        group[made] = name_
        return made

    sheets = {}
    for side in (1, -1):
        outs = [vert(side, p["out"], p["out_h"]) for p in chain]
        ins = [vert(side, p["in"], p["in_h"]) for p in chain]
        targets = [vert(side, yz, h) for yz, h in spine]
        rings = []
        for p in chain:
            goal, goal_h = spine[p["k"]]
            row = []
            for j in range(1, M + 1):
                r = j / (M + 1)
                row.append(vert(side, p["in"].lerp(goal, r), p["in_h"] + (goal_h - p["in_h"]) * math.sin(r * math.pi / 2)))
            rings.append(row)
        sheets[side] = (outs, ins, rings, targets)
        flat = []
        for i in range(count - 1):
            a, b = chain[i], chain[i + 1]
            shoulder = a["kind"] == b["kind"] != "arc"
            notch = a["nick"] and b["nick"]
            made = face((outs[i], outs[i + 1], ins[i + 1], ins[i]), 2 if shoulder else 1,
                        ("shoulder" if shoulder else "notch%d" % i if notch else "bevel", side, a["kind"] if shoulder else ""))
            flat.append(made)
            rows = [[ins[i]] + rings[i], [ins[i + 1]] + rings[i + 1]]
            for j in range(M):
                flat.append(face((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]), 0, ("cheek", side)))
            ta, tb = targets[a["k"]], targets[b["k"]]
            last = (rows[0][M], rows[1][M], tb, ta) if ta is not tb else (rows[0][M], rows[1][M], ta)
            flat.append(face(last, 0, ("cheek", side)))
        # no face may fold over in the head's own plane: that is what flickers and shows as a sliver
        areas = []
        for made in flat:
            pts = [(v.co.y, v.co.z) for v in made.verts]
            areas.append(sum(pts[n][0] * pts[(n + 1) % len(pts)][1] - pts[(n + 1) % len(pts)][0] * pts[n][1] for n in range(len(pts))) / 2)
        positive = sum(1 for a in areas if a > 0)
        assert positive in (0, len(areas)) and min(abs(a) for a in areas) > 1e-6, (name, "a folded or empty face", positive, len(areas))
    # the rim: the thin edge all round the outline, the notch's wall, and the root's closing wall inside the socket
    def boundary(side):
        outs, ins, rings, targets = sheets[side]
        last = count - 1
        loop = [(outs[i], chain[i]) for i in range(count)]
        loop += [(ins[last], None)] + [(v, None) for v in rings[last]] + [(targets[0], None)]
        loop += [(v, None) for v in reversed(rings[0])] + [(ins[0], None)]
        return loop
    front, back = boundary(1), boundary(-1)
    for n in range(len(front)):
        m = (n + 1) % len(front)
        a, b = front[n][1], front[m][1]
        if a and b and a["nick"] and b["nick"]:
            material, kind = 3, ("wall%d" % n,)
        elif a and b and not (a["kind"] == b["kind"] != "arc"):
            material, kind = 1, ("edge",)
        else:
            material, kind = 2, ("back",)
        face((front[m][0], front[n][0], back[n][0], back[m][0]), material, kind)
    for edge_ in bm.edges:
        linked = edge_.link_faces
        edge_.smooth = len(linked) == 2 and group[linked[0]] == group[linked[1]]
    ob = mesh_object(name, bm)
    for mat in mats:
        ob.data.materials.append(mat)
    return ob


def oval_rings(stations, sides=10):
    return [[(rx * math.cos(2 * math.pi * n / sides), ry * math.sin(2 * math.pi * n / sides), z) for n in range(sides)]
            for z, rx, ry in stations]


def greataxe(clean=False):
    """Breakwater, 5.9 studs: the head 3.52 wide and 2.37 high (about 1.5 : 1), on a dark honey haft with a
    petrol-blue leather grip. The held hand is 1.7 up the haft (animations/hand/axe_cuts.py)."""
    zc = 4.80
    # ---- the blades' looks: storm-blue cheeks with the one engraved wave beside the socket, silver bevel
    c = look("AxeCheek")
    out = c.m("ABSOLUTE", c.pos["Y"])
    u = c.m("MINIMUM", c.m("MAXIMUM", c.m("DIVIDE", c.m("SUBTRACT", out, 0.34), 0.66), 0.0), 1.0)
    crest = c.m("MULTIPLY", c.m("SINE", c.m("MULTIPLY", c.m("POWER", u, 1.5), math.pi)), c.m("MULTIPLY_ADD", u, -0.25, 1.0))
    line_z = c.m("ADD", c.m("MULTIPLY", crest, 0.36), zc - 0.20)
    off = c.m("SUBTRACT", c.pos["Z"], line_z)
    thick = c.m("MULTIPLY", c.m("POWER", c.m("SUBTRACT", 1.0, u), 0.7), 0.026)
    inside = c.m("MULTIPLY", c.m("GREATER_THAN", u, 0.001), c.m("LESS_THAN", u, 0.985))
    groove = c.m("MULTIPLY", inside, c.m("LESS_THAN", c.m("ABSOLUTE", off), thick))
    lip = c.m("MULTIPLY", inside, c.between(c.m("ADD", off, c.m("MULTIPLY", thick, 1.9)), -0.0001, c.m("MULTIPLY", thick, 0.9)))
    c.base(c.ramp(c.noise(1.6, 2), [(0.32, (*hexc("#2E4457"), 1)), (0.68, (*hexc("#3A556C"), 1))]), 0.36, 0.55)
    c.paint(lip, hexc("#587590"), 0.32, 0.95)
    c.paint(groove, hexc("#18232F"), 0.60, 0.70)
    c.done()
    s = look("AxeSilver")
    s.base(s.ramp(s.noise(5, 2), [(0.3, (*hexc("#A8BFCA"), 1)), (0.7, (*hexc("#BDD2DB"), 1))]), 0.20, 0.85)
    s.done()
    g = look("AxeGunmetal")
    g.base(hexc("#55697A"), 0.42, 0.95)
    g.done()
    w = look("AxeNotch")
    w.base(hexc("#8398A4"), 0.34, 1.0)
    w.done()
    blades = [c.mat, s.mat, g.mat, w.mat]

    # ---- everything else: one look painted by place
    k = look("AxeMain")
    x, y, z = k.pos["X"], k.pos["Y"], k.pos["Z"]
    ax, ay = k.m("ABSOLUTE", x), k.m("ABSOLUTE", y)
    radius = k.m("SQRT", k.m("ADD", k.m("MULTIPLY", x, x), k.m("MULTIPLY", y, y)))
    grain = k.noise(7, 3, stretch=(1, 1, 0.045))
    wood = k.ramp(grain, [(0.30, (*hexc("#74472C"), 1)), (0.70, (*hexc("#8A5838"), 1))])
    warm = k.ramp(grain, [(0.30, (*hexc("#8C5A33"), 1)), (0.70, (*hexc("#A26B3E"), 1))])
    k.base(k.mix(k.m("GREATER_THAN", k.normal["X"], 0.35), wood, warm), 0.68, 0.0)  # one warmer face
    # the leather grip, with one diagonal overlap near either end
    turn = k.nodes.new("ShaderNodeMath")
    turn.operation = "ARCTAN2"
    k.links.new(y, turn.inputs[0])
    k.links.new(x, turn.inputs[1])
    slant = k.m("ADD", z, k.m("MULTIPLY", turn.outputs[0], 0.05))
    leather = k.ramp(k.noise(26, 2), [(0.3, (*hexc("#1B4252"), 1)), (0.7, (*hexc("#24566A"), 1))])
    on_grip = k.between(z, 0.42, 2.28)
    k.paint(on_grip, leather, 0.80, 0.0)
    for at in (0.74, 1.98):
        k.paint(k.m("MULTIPLY", on_grip, k.between(slant, at, at + 0.035)), hexc("#0F2A36"), 0.85, 0.0)
        k.paint(k.m("MULTIPLY", on_grip, k.between(slant, at + 0.035, at + 0.06)), hexc("#33708A"), 0.70, 0.0)
    # the butt cap: gunmetal with a copper band
    k.paint(k.m("LESS_THAN", z, 0.235), hexc("#33455A"), 0.45, 0.90)
    k.paint(k.between(z, 0.105, 0.165), hexc("#B76C43"), 0.32, 1.0)
    # the housing: gunmetal-blue, a dark navy recess on each broad face, a copper lower lip with brighter corners
    in_house = k.m("MULTIPLY", k.between(z, zc - 0.70, zc + 0.645), k.m("GREATER_THAN", k.m("MAXIMUM", ax, ay), 0.118))
    k.paint(in_house, hexc("#3A4E63"), 0.45, 0.90)
    recess = k.m("MULTIPLY", k.m("GREATER_THAN", ax, 0.185), k.m("MULTIPLY", k.m("LESS_THAN", ay, 0.175), k.between(z, zc - 0.47, zc + 0.47)))
    k.paint(k.m("MULTIPLY", in_house, recess), hexc("#253342"), 0.55, 0.80)
    lower = k.m("MULTIPLY", in_house, k.m("LESS_THAN", z, zc - 0.525))
    k.paint(lower, hexc("#9C5B39"), 0.40, 1.0)
    k.paint(k.m("MULTIPLY", lower, k.m("MULTIPLY", k.m("GREATER_THAN", ax, 0.195), k.m("GREATER_THAN", ay, 0.25))), hexc("#D0814F"), 0.26, 1.0)
    # two domed copper rivets a side, each with a thin dark contact line at its base
    for dz in (-0.29, 0.29):
        rise = k.m("SUBTRACT", z, zc + dz)
        from_rivet = k.m("SQRT", k.m("ADD", k.m("MULTIPLY", y, y), k.m("MULTIPLY", rise, rise)))
        k.paint(k.m("MULTIPLY", recess, k.m("LESS_THAN", from_rivet, 0.110)), hexc("#111922"), 0.70, 0.5)
        k.paint(k.m("MULTIPLY", k.m("GREATER_THAN", ax, 0.2035), k.m("LESS_THAN", from_rivet, 0.10)), hexc("#A9643F"), 0.34, 1.0)
        k.paint(k.m("MULTIPLY", k.m("GREATER_THAN", ax, 0.228), k.m("LESS_THAN", from_rivet, 0.05)), hexc("#C98052"), 0.26, 1.0)
    # the end grain where the wood comes through the top of the housing
    rings_ = k.m("FRACT", k.m("MULTIPLY", k.m("ADD", radius, k.m("MULTIPLY", k.noise(9, 2), 0.02)), 34.0))
    end_grain = k.mix(k.m("GREATER_THAN", rings_, 0.62), hexc("#B98B5C"), hexc("#8E6238"))
    k.paint(k.m("MULTIPLY", k.m("GREATER_THAN", z, zc + 0.648), k.m("LESS_THAN", radius, 0.118)), end_grain, 0.75, 0.0)
    k.done()
    main = k.mat

    parts = [tools.loft("Haft", oval_rings([(0.12, 0.085, 0.100), (0.50, 0.085, 0.104), (2.30, 0.085, 0.104), (2.75, 0.092, 0.098),
                                            (zc - 0.75, 0.102, 0.102), (zc - 0.55, 0.108, 0.108), (zc + 0.70, 0.108, 0.108)]))]
    parts.append(tools.loft("Wrap", oval_rings([(0.42, 0.090, 0.108), (0.45, 0.098, 0.117), (2.25, 0.098, 0.117), (2.28, 0.090, 0.108)])))
    parts.append(tools.rounded_box("Butt", (0.27, 0.30, 0.23), (0, 0, 0.115), bevel=0.075, segments=2))
    parts.append(tools.rounded_box("Housing", (0.40, 0.52, 1.20), (0, 0, zc), bevel=0.06, segments=2))
    parts.append(tools.rounded_box("LowerLip", (0.45, 0.57, 0.12), (0, 0, zc - 0.60), bevel=0.04, segments=2))
    parts.append(tools.rounded_box("UpperLip", (0.44, 0.56, 0.08), (0, 0, zc + 0.60), bevel=0.03, segments=1))
    for side in (-1, 1):
        for dz in (-0.29, 0.29):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=5, radius=0.09, location=(side * 0.20, 0, zc + dz))
            rivet = bpy.context.active_object
            rivet.scale = (0.48, 1, 1)
            parts.append(rivet)
    for part in parts:
        give(part, main)
        soften(part, 40)
    # exactly two nicks on the whole head: an oblique one a third of the way down the left arc (a shallow entry, a
    # shorter exit, under half the bevel deep), and a smaller flat-bottomed one low on the right arc
    left = [] if clean else [(20.5, 0.0), (14.6, 0.066), (12.6, 0.0)]
    right = [] if clean else [(-23.0, 0.0), (-24.4, 0.040), (-26.4, 0.046), (-27.6, 0.0)]
    parts.append(axe_blade("BladeLeft", -1, zc, left, blades))
    parts.append(axe_blade("BladeRight", 1, zc, right, blades))
    ob = tools.join(parts, "Greataxe_Axe")
    shift = tools.centre_on_floor(ob)
    assert shift.length < 0.02, ("the looks are painted by place: the model must not move", tuple(shift))
    tools.finish(ob, [main] + blades, "greataxe_axe_clean" if clean else "greataxe_axe", 3200, 12, roughness=0.42,
                 metallic=0.45, split_materials=True, arm_at=(0, 2.2, 0.3), look_at=(0, 0, 3.6), ortho=8.6, size=(420, 640))


# ---------------------------------------------------------------- bow ("Kingfisher", the brief of 2026-11-29)
GRIP_TO_STRING_HAND = 2.057  # the draw the BowShot clips were keyed to: the drawing hand's reach from the grip


def attribute(k, name):
    node = k.nodes.new("ShaderNodeAttribute")
    node.attribute_name = name
    return node.outputs["Fac"]


def bow(drawn=False):
    """4.8 studs, ONE lofted shell from tip to tip: a small calm grip, then each limb sweeping back toward the
    archer in a long taper (width and depth both thin all the way, like a brush lifting) and turning forward a
    little in its last short stretch. The back of the bow faces -Y (toward the target). `drawn`: the limbs flexed
    modestly toward the archer and the string's two halves meeting at the drawing hand's point.

    The wood is painted along the limb, not by place in space (so the rest and the drawn model match): every point
    carries `bow_pos` (studs along the bow from the middle of the grip, + up) and `bow_across` (-1 belly .. +1 back)."""
    centre, grip_half, reach, steps = 2.4, 0.40, 1.98, 14
    flex = 1.0 if drawn else 0.0

    def limb_point(t, sign):
        y = 0.95 * t * t - 4.0 * max(0.0, t - 0.72) ** 2 + flex * 0.40 * t * t
        return Vector((y, centre + sign * (grip_half + reach * t * (1.0 - 0.09 * flex * t))))

    line = [limb_point(i / steps, -1) for i in range(steps, 0, -1)]
    line += [Vector((0.0, centre + g)) for g in (-0.40, -0.20, 0.0, 0.20, 0.40)]
    line += [limb_point(i / steps, 1) for i in range(1, steps + 1)]
    middle = steps + 2
    travelled = [0.0]
    for a, b in zip(line, line[1:]):
        travelled.append(travelled[-1] + (b - a).length)
    along = [d - travelled[middle] for d in travelled]
    half = max(along[-1], -along[0])
    rings, pos_values, across_values = [], [], []
    for i, point in enumerate(line):
        tangent = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        back = Vector((-tangent.y, tangent.x))  # (y, z): at the upright grip this is -Y, the bow's back
        q = abs(along[i]) / half
        wide, deep = 0.100 - 0.055 * q ** 1.2, 0.115 - 0.095 * q ** 0.8
        cut = 0.3 * min(wide, deep)
        ring = []
        for x, n in ((wide - cut, deep), (wide, deep - cut), (wide, cut - deep), (wide - cut, -deep),
                     (cut - wide, -deep), (-wide, cut - deep), (-wide, deep - cut), (cut - wide, deep)):
            ring.append((x, point.x + back.x * n, point.y + back.y * n))
            pos_values.append(along[i])
            across_values.append(n / deep)
        rings.append(ring)
    body = tools.loft("BowBody", rings)
    for name, values in (("bow_pos", pos_values), ("bow_across", across_values)):
        layer = body.data.attributes.new(name, "FLOAT", "POINT")
        layer.data.foreach_set("value", values)
    soften(body, 50)

    # ---- the wood, the peacock grip and the kingfisher feather
    k = look("BowLook")
    pos, across = attribute(k, "bow_pos"), attribute(k, "bow_across")
    far, off = k.m("ABSOLUTE", pos), k.m("ABSOLUTE", across)
    on_side = k.m("LESS_THAN", off, 0.72)  # the two faces seen from the side; the rest is back, belly and their corners
    shade = k.m("MINIMUM", k.m("MAXIMUM", k.m("DIVIDE", k.m("SUBTRACT", -0.05, across), 0.6), 0.0), 1.0)
    side = k.mix(shade, hexc("#AD6C32"), hexc("#704729"))  # amber, falling to the darker brown toward the belly
    for index, lane in enumerate((-0.30, 0.18, 0.50)):  # a few long, irregular grain lines that follow the limb
        wander = k.nodes.new("ShaderNodeTexNoise")
        wander.noise_dimensions = "1D"
        wander.inputs["Scale"].default_value = 1.3
        wander.inputs["Detail"].default_value = 1.0
        k.links.new(k.m("ADD", pos, 7.3 * index), wander.inputs["W"])
        path = k.m("ADD", k.m("MULTIPLY", k.m("SUBTRACT", wander.outputs["Fac"], 0.5), 0.55), lane)
        side = k.mix(k.m("LESS_THAN", k.m("ABSOLUTE", k.m("SUBTRACT", across, path)), 0.055), side, hexc("#8A5226"))
    k.base(k.mix(on_side, hexc("#D6A15D"), side), 0.40, 0.0)  # warm honey on the exposed faces, a soft oiled shine
    # the feather, worked into the upper limb just above the hand: a slim turquoise spine that tapers toward the
    # tip, three angled barbs on its back side; the spine alone on the limb's back
    u = k.m("DIVIDE", k.m("SUBTRACT", pos, 0.80), 0.62)
    in_feather = k.between(u, 0.0, 1.0)
    spine = k.m("LESS_THAN", k.m("ABSOLUTE", k.m("ADD", across, 0.10)), k.m("MULTIPLY_ADD", u, -0.11, 0.18))
    k.paint(k.m("MULTIPLY", k.m("MULTIPLY", in_feather, on_side), spine), hexc("#29A9BE"), 0.35, 0.0)
    for start in (0.14, 0.36, 0.58):
        slant = k.m("SUBTRACT", k.m("SUBTRACT", u, start), k.m("MULTIPLY", across, 0.20))
        barb = k.m("MULTIPLY", k.between(slant, 0.0, 0.075), k.between(across, -0.10, 0.66))
        k.paint(k.m("MULTIPLY", on_side, barb), hexc("#29A9BE"), 0.35, 0.0)
    on_back = k.m("MULTIPLY", k.m("GREATER_THAN", across, 0.95), k.m("LESS_THAN", k.m("ABSOLUTE", k.pos["X"]), 0.022))
    k.paint(k.m("MULTIPLY", k.between(u, 0.0, 0.85), on_back), hexc("#29A9BE"), 0.35, 0.0)
    # the same turquoise once more: a narrow binding on the lower limb
    k.paint(k.between(pos, -0.93, -0.85), hexc("#29A9BE"), 0.45, 0.0)
    # the grip: deep peacock teal, the darkest part of the bow, with a narrow ochre binding near each end
    teal = k.ramp(k.noise(30, 2), [(0.3, (*hexc("#135257"), 1)), (0.7, (*hexc("#1B6B70"), 1))])
    k.paint(k.m("LESS_THAN", far, 0.64), teal, 0.80, 0.0)
    k.paint(k.between(far, 0.535, 0.585), hexc("#C9973F"), 0.55, 0.0)
    # plain dark bindings close to the wood where the string meets each tip
    k.paint(k.m("GREATER_THAN", far, half - 0.13), hexc("#241710"), 0.70, 0.0)
    k.done()
    give(body, k.mat)
    s = look("BowString")
    s.base(hexc("#8E877C"), 0.90, 0.0)  # a subdued warm grey
    s.done()

    parts = [body]
    tips = (line[0], line[-1])
    hand_y = GRIP_TO_STRING_HAND  # the grip's own line is y = 0
    if drawn:
        for tip in tips:
            parts.append(give(tube("String", (0, tip.x, tip.y), (0, hand_y, centre), 0.018), s.mat))
    else:
        parts.append(give(tube("String", (0, tips[0].x, tips[0].y), (0, tips[1].x, tips[1].y), 0.018), s.mat))
    ob = tools.join(parts, "Archer_BowDrawn" if drawn else "Archer_Bow")
    shift = tools.centre_on_floor(ob)
    print("BOW grip in the model (y, z):", round(-shift.y, 3), round(centre - shift.z, 3),
          "string's hand point (y):", round((hand_y if drawn else tips[0].x) - shift.y, 3))
    tools.finish(ob, [k.mat, s.mat], "archer_bow_drawn" if drawn else "archer_bow", 1100, 3 if drawn else 2,
                 roughness=0.5, metallic=0.0, split_materials=True,
                 arm_at=(0, 1.6, 1.4), look_at=(0, 0.3, 2.4), ortho=6.4, size=(360, 620))


def arrow():
    """3.4 studs, standing on its nock with the point up: a slender chestnut shaft, a compact leaf-shaped steel point
    (two broad facets a side), a short dark nock and three tapered feathers, two warm ivory and one kingfisher blue
    with one short dark mark. The point's flat and the blue feather lie in the Y-Z plane: the side the bow is seen from."""
    def flat(name, rgb, rough, metal):
        kit = look(name)
        kit.base(rgb, rough, metal)
        kit.done()
        return kit.mat

    shaft = give(soften(cylinder("Shaft", 0.028, 3.04, (0, 0, 1.56), vertices=8), 50), flat("ArrowShaft", hexc("#6E3B22"), 0.55, 0.0))
    leaf = [(3.04, 0.026, 0.026), (3.12, 0.086, 0.024), (3.20, 0.078, 0.019), (3.40, 0.006, 0.004)]
    point = give(tools.loft("Point", [[(0, wide, z), (deep, 0, z), (0, -wide, z), (-deep, 0, z)] for z, wide, deep in leaf]),
                 flat("ArrowSteel", hexc("#A3B0B8"), 0.24, 0.90))
    nock = give(cylinder("Nock", 0.036, 0.09, (0, 0, 0.045), vertices=8), flat("ArrowNock", hexc("#1E1612"), 0.70, 0.0))
    ivory = flat("ArrowIvory", hexc("#E3D8BC"), 0.75, 0.0)
    b = look("ArrowBlue")
    b.base(hexc("#29A9BE"), 0.60, 0.0)
    b.paint(b.between(b.pos["Z"], 0.215, 0.280), hexc("#12333C"), 0.70, 0.0)
    b.done()
    feathers = []
    for index in range(3):
        # each rises gently off the shaft from the front and rounds back into it at the nock end
        feather = profile_solid("Feather", [(0.020, 0.12), (0.120, 0.165), (0.165, 0.26), (0.150, 0.40), (0.020, 0.84)], 0.014)
        feather.rotation_euler = (0, 0, math.radians(120 * index))
        feathers.append(give(feather, b.mat if index == 0 else ivory))
    ob = tools.join([shaft, point, nock] + feathers, "Archer_Arrow")
    shift = tools.centre_on_floor(ob)
    assert abs(shift.z) < 1e-4, shift
    print("ARROW shaft axis in the model (x, y):", round(-shift.x, 4), round(-shift.y, 4))
    tools.finish(ob, list({slot.material.name: slot.material for slot in ob.material_slots}.values()), "archer_arrow", 300, 6,
                 roughness=0.6, metallic=0.0, split_materials=True,
                 arm_at=(0, 0.9, 1.0), look_at=(0, 0, 1.7), ortho=4.4, size=(300, 620))


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
{"katana": katana, "greataxe": greataxe, "greataxe_clean": lambda: greataxe(clean=True), "bow": bow,
 "bow_drawn": lambda: bow(drawn=True), "arrow": arrow}[WHICH]()
