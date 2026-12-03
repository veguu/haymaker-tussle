"""Arena art pass, piece 5: MAP 2's FLAGSTONES rendered BEFORE / A / B (the images of ap_flags.py on the floor's own
meshes, with the grain, the studs and the golden light of quarry_preview.py).

    blender -b --factory-startup -P ap_flags_render.py -- <out folder> --which before|A|B [--views a,b]

Runs quarry.py up to its build line and builds ONLY arena_floor() (the generator's own flags, sand, joints and edge:
the meshes that are in the game). Cameras: the tour's floor_detail and floor_low_across (the game's 70 degrees), a
fighter's own third-person view, and a close look straight down.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
_A = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(_A[0])
WHICH = _A[_A.index("--which") + 1]
VIEWS = _A[_A.index("--views") + 1].split(",") if "--views" in _A else None
AP_PATH = os.path.join(SUITE, "quarry.py")
AP_SRC = open(AP_PATH, encoding="utf-8").read().replace("\r\n", "\n")
AP_SRC = AP_SRC[: AP_SRC.rindex("\npaint_floor = lambda")]
sys.argv = [sys.argv[0], "--", OUT, "--dry", "--no-render"]
__file__ = AP_PATH
exec(compile(AP_SRC, AP_PATH, "exec"))  # noqa: S102
__file__ = os.path.join(HERE, "ap_flags_render.py")

GROUND = os.path.join(SUITE, "..", "out", "suite", "artpass5")
GRAIN = os.path.join(SUITE, "..", "out", "suite", "quarry_ground", "stone_grain.png")
STUDS = os.path.abspath(os.path.join(SUITE, "..", "..", "..", "..", "..", "Raise a Fairy", "Attachments", "Style", "stud-texture.png"))


def ground(path):
    gimg, simg = bpy.data.images.load(path), bpy.data.images.load(GRAIN)
    for o in bpy.data.objects:
        if not any(t in o.name for t in ("_Floor_Stone", "_Floor_Sand")) or not o.active_material:
            continue
        nt = o.active_material.node_tree
        p = nt.nodes["Principled BSDF"]
        N = nt.nodes.new
        tc = N("ShaderNodeTexCoord")
        mg, mt = N("ShaderNodeMapping"), N("ShaderNodeMapping")
        mg.inputs["Scale"].default_value = (1 / 368.0, 1 / 368.0, 1.0)
        mg.inputs["Location"].default_value = (0.5, 0.5, 0.0)
        mt.inputs["Scale"].default_value = (1 / 8.0, 1 / 8.0, 1.0)
        gi, ti = N("ShaderNodeTexImage"), N("ShaderNodeTexImage")
        gi.image, ti.image = gimg, simg
        gi.extension, ti.extension = "EXTEND", "REPEAT"
        nt.links.new(tc.outputs["Object"], mg.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], mt.inputs["Vector"])
        nt.links.new(mg.outputs["Vector"], gi.inputs["Vector"])
        nt.links.new(mt.outputs["Vector"], ti.inputs["Vector"])
        out = N("ShaderNodeVectorMath")
        out.name, out.operation = "HT_GroundOut", "SCALE"
        out.inputs["Scale"].default_value = 1.0
        if "_Floor_Sand" in o.name:  # the game lays no grain on the sand
            nt.links.new(gi.outputs["Color"], out.inputs[0])
        else:
            fac = N("ShaderNodeMath")
            fac.operation = "MULTIPLY"
            fac.inputs[1].default_value = 0.7
            nt.links.new(ti.outputs["Alpha"], fac.inputs[0])
            mx = N("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(fac.outputs[0], mx.inputs["Factor"])
            nt.links.new(gi.outputs["Color"], mx.inputs["A"])
            nt.links.new(ti.outputs["Color"], mx.inputs["B"])
            nt.links.new([o_ for o_ in mx.outputs if o_.type == "RGBA"][0], out.inputs[0])
        nt.links.new(out.outputs[0], p.inputs["Base Color"])


def studs():
    img = bpy.data.images.load(STUDS)
    img.colorspace_settings.name = "Non-Color"
    for o in bpy.data.objects:
        if "_Floor_" not in o.name or not o.active_material:
            continue
        nt = o.active_material.node_tree
        p = nt.nodes["Principled BSDF"]
        col = nt.nodes.get("HT_GroundOut")
        if col is None:
            col = nt.nodes.new("ShaderNodeRGB")
            col.outputs[0].default_value = tuple(p.inputs["Base Color"].default_value)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / 8, 1 / 8, 1 / 8)
        st = nt.nodes.new("ShaderNodeTexImage")
        st.image, st.extension = img, "REPEAT"
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY_ADD"
        mul.inputs[1].default_value = 0.55 / (128.0 / 255.0)
        mul.inputs[2].default_value = 0.45
        mixn = nt.nodes.new("ShaderNodeMix")
        mixn.data_type, mixn.blend_type = "RGBA", "MULTIPLY"
        mixn.inputs["Factor"].default_value = 1.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
        nt.links.new(st.outputs["Color"], mul.inputs[0])
        nt.links.new(col.outputs[0], [i for i in mixn.inputs if i.name == "A" and i.type == "RGBA"][0])
        nt.links.new(mul.outputs[0], [i for i in mixn.inputs if i.name == "B" and i.type == "RGBA"][0])
        nt.links.new([o_ for o_ in mixn.outputs if o_.type == "RGBA"][0], p.inputs["Base Color"])


def fighter(x, y, shirt, face):
    def m(rgb):
        mat = bpy.data.materials.new("fighter")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple((c / 255.0) ** 2.2 for c in rgb) + (1.0,)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
        return mat
    ink, skin, top = m((30, 32, 46)), m((240, 200, 160)), m(shirt)
    for size, off, mat in (((0.95, 0.95, 2.0), (-0.5, 0, 1.0), ink), ((0.95, 0.95, 2.0), (0.5, 0, 1.0), ink), ((2.0, 1.0, 2.0), (0, 0, 3.0), top),
                           ((0.95, 0.95, 2.0), (-1.5, 0, 3.0), top), ((0.95, 0.95, 2.0), (1.5, 0, 3.0), top), ((1.25, 1.25, 1.25), (0, 0, 4.65), skin)):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        me = bpy.data.meshes.new("fighter")
        b.to_mesh(me)
        b.free()
        me.materials.append(mat)
        o = bpy.data.objects.new("PreviewFighter", me)
        bpy.context.scene.collection.objects.link(o)
        v = Matrix.Rotation(face, 4, "Z") @ Vector(off)
        o.matrix_world = Matrix.Translation((x + v.x, y + v.y, v.z)) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Diagonal((*size, 1.0))


def main():
    C.reset()
    C.sky_and_sun(225, 38)
    arena_floor()
    # the render only: where two joint strips cross they lie in one plane and Cycles draws the overlap black; lift the
    # strips that run along y by a hair (the game draws the overlap as one colour)
    jm = bpy.data.objects[f"Map_{NAME}_Floor_Joint"].data
    lift = set()
    for poly in jm.polygons:
        xs = [jm.vertices[i].co.x for i in poly.vertices]
        ys = [jm.vertices[i].co.y for i in poly.vertices]
        if max(ys) - min(ys) > max(xs) - min(xs):
            lift.update(poly.vertices)
    for i in lift:
        jm.vertices[i].co.z += 0.004
    bpy.context.view_layer.update()
    ground(os.path.join(GROUND, f"ground_{WHICH}.png"))
    studs()
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.color, sun.data.energy = (1.0, 0.80, 0.58), 5.0  # quarry_preview.py golden()
    sun.rotation_euler = (math.radians(66.0), 0.0, sun.rotation_euler[2])
    fighter(-10.0, 30.0, (34, 34, 44), 0.5)       # a dark avatar on the stone
    fighter(-3.0, 41.0, (238, 96, 92), 2.6)       # on the sand
    fighter(8.0, 47.0, (250, 250, 240), 3.6)      # a bright one
    fighter(0.0, 120.0, (52, 96, 214), 3.1)       # far, for the low view
    import addon_utils

    addon_utils.enable("cycles", default_set=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    try:
        scene.cycles.use_denoising = True
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    views = {
        "detail": ((25.0, -25.0, 38.0), (0.0, 0.0, 0.0)),        # the tour's 23 floor_detail
        "low": ((0.0, -150.0, 6.0), (0.0, 150.0, 0.0)),          # the tour's 22 floor_low_across
        "player": ((-15.0, 14.0, 8.0), (-3.0, 42.0, 2.5)),       # behind a fighter's shoulder
        "close": ((-3.0, 37.5, 34.0), (-3.0, 40.0, 0.0)),        # straight down on the drift
    }
    os.makedirs(OUT, exist_ok=True)
    for name, (eye, look) in views.items():
        if VIEWS and name not in VIEWS:
            continue
        cam = C.camera(name, eye, look, 28)
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle_y = math.radians(70.0)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, f"flags_{WHICH}_{name}.png")
        bpy.ops.render.render(write_still=True)
    print("AP FLAGS DONE", WHICH, flush=True)


main()
