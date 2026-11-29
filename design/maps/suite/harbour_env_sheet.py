"""MAP 3's ENVIRONMENT CHOICES as pictures (map3s-1, 2026-11-29; owner 2026-11-28: "When making enviornment remmeber to
give me choices"): the painted game build in light B from a fighter's eye, one render per option, each at full quality
and with the LOWEST quality mocked (every mesh past CULL studs from the camera hidden, as Roblox does below quality 4,
and the island backdrop shown). Headless on a SAVED build (never his live Blender). Never saves the blend.

    blender -b <painted build>/harbour.blend -P harbour_env_sheet.py -- --out=<folder> --backdrop=<backdrop.glb>
        [--sky=A,B,C,D] [--views=fighter,west] [--res=960]
        -> <out>/<view>_<letter>_q21.png, <view>_<letter>_q1.png

The sky is harbour_sky.py's OPTIONS (the same eased ramp on the view's height, never a split); light B as
harbour_views.py (a cool sun 32 degrees up, soft); the haze as harbour_look.py's fog (light B's density 0.0007 and
colour, capped at 0.8) on every material. A Blender preview: the game's light and grade lift colours (LESSONS), so
the game's own sheet follows once the map is in Studio.
"""
import ast
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[sys.argv.index("--") + 1:])
OUT = os.path.abspath(ARGS["out"])  # Blender writes a relative render path somewhere else: always absolute
os.makedirs(OUT, exist_ok=True)
RES = int(ARGS.get("res", 960))
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "harbour_sky.py"), encoding="utf-8").read()  # (Blender's Python has no PIL: read the table only)
_i = _src.index("OPTIONS = {")
OPTIONS = ast.literal_eval(_src[_i + len("OPTIONS = "):_src.index("\n}\n", _i) + 2])
LETTERS = ARGS.get("sky", "A,B,C,D").split(",")
CULL = 450.0  # studs: Roblox drops meshes past roughly 300-500 below quality 4 (life-3); the mock's line
FOG_DEN, FOG_RGB, FOG_CAP = 0.0007, (214, 220, 228), 0.8
# each letter's light: (sun energy, sky strength); A-D are light B's own. E-H (round 2, his "SLIGHTLY dark, but still
# able to see everybody") a little dimmer. The haze takes each letter's horizon colour (a touch darker), so it melts into it.
LIGHT = {"E": (2.8, 1.0), "F": (2.5, 0.95), "G": (2.7, 1.0), "H": (2.9, 1.0)}
VIEWS = {  # (eye, look, vertical fov): Blender world (x, -Roblox z, height)
    "fighter": (Vector((0.0, -167.0, 9.5)), Vector((0.0, 300.0, 78.0)), 70.0),  # harbour_look.py's fighter: to the lighthouse
    "west": (Vector((120.0, 20.0, 12.0)), Vector((-640.0, -20.0, 90.0)), 70.0),  # across the arena to the pines and the town
}


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c)


sc = bpy.context.scene
# --- light B --------------------------------------------------------------------------------------------------------
sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
if sun is None:
    sd = bpy.data.lights.new("Sun", "SUN")
    sun = bpy.data.objects.new("Sun", sd)
    sc.collection.objects.link(sun)
sun.data.color, sun.data.energy = (0.95, 0.97, 1.0), 3.2
sun.data.angle = math.radians(12.0)
sun.rotation_euler = (math.radians(90.0 - 32.0), 0.0, math.radians(230.0))
W = sc.world or bpy.data.worlds.new("World")
sc.world = W
W.use_nodes = True
nt = W.node_tree
ramp = next((nd for nd in nt.nodes if nd.bl_idname == "ShaderNodeValToRGB"), None)
if ramp is None:
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    bg.inputs["Strength"].default_value = 1.1  # LIGHTS["B"] sky_k
BG = next(nd for nd in nt.nodes if nd.type == "BACKGROUND")


def set_sky(letter):
    stops = OPTIONS[letter]
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = lin(stops[0][1]) + (1.0,)
    for pos, c in stops[1:]:
        e = cr.elements.new(pos)
        e.color = lin(c) + (1.0,)
    sun.data.energy, BG.inputs["Strength"].default_value = LIGHT.get(letter, (3.2, 1.1))
    hz = stops[0][1] if letter in LIGHT else FOG_RGB
    FOG.nodes["FogColor"].inputs["Color"].default_value = lin(tuple(int(c * (0.96 if letter in LIGHT else 1.0)) for c in hz)) + (1.0,)


# --- the haze on every material (harbour_look.py fog_group: mix to the fog colour by 1 - exp(-den * distance), capped) -
def fog_group():
    ng = bpy.data.node_groups.new("EnvFog", "ShaderNodeTree")
    ng.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    ng.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = ng.nodes
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    m1 = n.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m1.inputs[1].default_value = -FOG_DEN
    ex = n.new("ShaderNodeMath")
    ex.operation = "EXPONENT"
    inv = n.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    cap = n.new("ShaderNodeMath")
    cap.operation = "MULTIPLY"
    cap.inputs[1].default_value = FOG_CAP
    em = n.new("ShaderNodeEmission")
    em.name = "FogColor"
    em.inputs["Color"].default_value = lin(FOG_RGB) + (1.0,)
    mix = n.new("ShaderNodeMixShader")
    L = ng.links
    L.new(cam.outputs["View Distance"], m1.inputs[0])
    L.new(m1.outputs[0], ex.inputs[0])
    L.new(ex.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], cap.inputs[0])
    L.new(cap.outputs[0], mix.inputs[0])
    L.new(gi.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs[0])
    return ng


FOG = fog_group()


def fog_materials():
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("env_fog"):
            continue
        mt = m.node_tree
        outn = next((nd for nd in mt.nodes if nd.type == "OUTPUT_MATERIAL"), None)
        if outn is None or not outn.inputs["Surface"].links:
            continue
        src = outn.inputs["Surface"].links[0].from_socket
        g = mt.nodes.new("ShaderNodeGroup")
        g.node_tree = FOG
        mt.links.new(src, g.inputs[0])
        mt.links.new(g.outputs[0], outn.inputs["Surface"])
        m["env_fog"] = True


# --- the backdrop (quality 1) -----------------------------------------------------------------------------------------
backdrop = []
if ARGS.get("backdrop"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ARGS["backdrop"])
    backdrop = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in [o for o in bpy.data.objects if o not in before and o.type != "MESH"]:
        if not o.children:
            bpy.data.objects.remove(o, do_unlink=True)
# --- blocky fighters on the arena (--fighters), to judge how well players read against the floor and the sky ---------
FIGHTERS = [((-9.0, -142.0), 0.3, (196, 40, 28)), ((11.0, -128.0), -0.4, (13, 105, 172)), ((-30.0, -95.0), 0.8, (40, 127, 71)),
            ((24.0, -70.0), -1.2, (245, 205, 48)), ((-4.0, -30.0), 2.6, (107, 50, 124)), ((52.0, 10.0), 1.9, (218, 133, 65))]


def fighter(xy, yaw, shirt):
    skin, pants = (234, 184, 146), (39, 70, 110)
    parts = [((0.0, 0.0, 1.0), (2.0, 1.0, 2.0), pants), ((0.0, 0.0, 3.0), (2.0, 1.0, 2.0), shirt),  # legs, torso
             ((-1.5, 0.0, 3.0), (1.0, 1.0, 2.0), shirt), ((1.5, 0.0, 3.0), (1.0, 1.0, 2.0), shirt),  # arms
             ((0.0, 0.0, 4.6), (1.2, 1.2, 1.2), skin)]  # head
    for (px, py, pz), (sx, sy, sz), rgb in parts:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        o = bpy.context.active_object
        o.scale = (sx, sy, sz)
        c, s_ = math.cos(yaw), math.sin(yaw)
        o.location = (xy[0] + px * c - py * s_, xy[1] + px * s_ + py * c, pz)
        o.rotation_euler = (0.0, 0.0, yaw)
        m = bpy.data.materials.new("Fighter")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin(rgb) + (1.0,)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
        o.data.materials.append(m)


if "fighters" in ARGS:
    for xy, yaw, shirt in FIGHTERS:
        fighter(xy, yaw, shirt)
# --- the floor as the game lays it (--ground): harbour_floor_preview.py's own layers on every floor mesh: the painted
# ground map, the snow grain 30% clear, the studs
if "ground" in ARGS:
    _fp = open(os.path.join(HERE, "harbour_floor_preview.py"), encoding="utf-8").read()
    _ns = {"bpy": bpy}
    exec(compile(_fp[_fp.index("def ground_layers"):_fp.index("gimg = bpy.data.images.load")], "harbour_floor_preview.py", "exec"), _ns)  # noqa: S102
    _g = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "harbour_ground"))
    _gi = bpy.data.images.load(os.path.join(_g, "ground_map.png"), check_existing=True)
    _si = bpy.data.images.load(os.path.join(_g, "snow_grain.png"), check_existing=True)
    _st = bpy.data.images.load(os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png")), check_existing=True)
    _st.colorspace_settings.name = "Non-Color"
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Map_Harbour_Floor_") and o.active_material:
            _ns["ground_layers"](o, _gi, _si)
            _ns["studs"](o, _st)
fog_materials()
MAGENTA = bpy.data.materials.new("BD_Magenta")
MAGENTA.use_nodes = True
_mn = MAGENTA.node_tree
for _n in list(_mn.nodes):
    if _n.type != "OUTPUT_MATERIAL":
        _mn.nodes.remove(_n)
_em = _mn.nodes.new("ShaderNodeEmission")
_em.inputs["Color"].default_value = (1.0, 0.0, 1.0, 1.0)
_mn.links.new(_em.outputs[0], next(n for n in _mn.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
for o in backdrop:
    o["bd_mat"] = o.active_material.name
real = [o for o in bpy.data.objects if o.type == "MESH" and o not in backdrop]


def centre(o):
    return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8


def nearest_dist(o, p):
    co = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(c[k] for c in co) for k in range(3)])
    hi = Vector([max(c[k] for c in co) for k in range(3)])
    q = Vector([min(max(p[k], lo[k]), hi[k]) for k in range(3)])
    return (q - p).length


sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RES, RES * 9 // 16, 100
try:
    sc.eevee.taa_render_samples = 32
except AttributeError:
    pass
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = 0.0
cd = bpy.data.cameras.new("EnvCam")
cd.clip_end = 30000
cd.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("EnvCam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
for view in ARGS.get("views", "fighter").split(","):
    eye, look, fov = VIEWS[view]
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    cd.angle_y = math.radians(fov)
    far = [o for o in real if not any(t in o.name for t in ("_Floor_", "_Rim_")) and nearest_dist(o, eye) > CULL]
    for letter in LETTERS:
        set_sky(letter)
        for q in (("q21", "q1", "check") if "check" in ARGS else ("q21", "q1")):
            low = q == "q1"
            for o in far:
                o.hide_render = low
            for o in backdrop:
                o.hide_render = not (low or q == "check")
                if q == "check":  # the show-through check: the backdrop in flat magenta over the full-quality paint
                    o.active_material = MAGENTA
                elif o.get("bd_mat"):
                    o.active_material = bpy.data.materials[o["bd_mat"]]
            sc.render.filepath = os.path.join(OUT, f"{view}_{letter}_{q}.png")
            bpy.ops.render.render(write_still=True)
            print("RENDERED", sc.render.filepath, "hidden", len(far) if low else 0, flush=True)
