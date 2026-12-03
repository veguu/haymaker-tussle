"""Arena art pass, piece 2 (HANDOFF "artpass-2", 2026-11-30): MAP 1's POND EDGE, BEFORE AND AFTER (working copy).

    blender -b --factory-startup -P ap_pond.py -- <out folder> --near [--after A|B]

Runs meadow.py up to its build line and builds the floor, the pond and the floor flowers. BEFORE = pond() untouched.
AFTER = pond() with two spans swapped (the brief's section 5):
  - THE WATER: a darker centre and a pale shallow lip along the shore, the turquoise body between. Option A: the bands
    follow the shore smoothly. Option B: the bands are cut on the stud grid, like the sand shore.
    (In this mock the bands are one small image on the water; in the game they would be three flat-colour meshes on one
    plane that never overlap, as the floor's grass and dirt are, so he can retune a colour without an upload.)
  - THE LILY PADS: clustered at the margins beside the reed clumps (a big lit leaf, two middle ones, two small), each
    leaf round with a V notch, one leaf in two clusters turned a little; four blooms in all, two rose and two cream, on
    the big leaves; open water between the groups; clear of the wading spot. Hidden faces between a leaf's blocks are
    not built any more, so more leaves cost FEWER triangles.
Kept exactly: the shore's grid cut, the water's outline, the bowl, the collider, the reeds (the same random draws, so
every stalk is where it was), the pebbles, the block-and-stud look, nothing above 0.42 studs over the water.
Views: tour 23 (floor_detail), the approved pond sheet's two cameras (a fighter coming to the pond; wading, close), and
across the pond at another fighter's feet.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
_A = sys.argv[sys.argv.index("--") + 1 :]
BANDS = _A[_A.index("--after") + 1] if "--after" in _A else None
AP_PATH = os.path.join(SUITE, "meadow.py")
AP_SRC = open(AP_PATH, encoding="utf-8").read()
AP_SRC = AP_SRC[: AP_SRC.rindex("\nBUILDERS = ")]
__file__ = AP_PATH
exec(compile(AP_SRC, AP_PATH, "exec"))  # noqa: S102
__file__ = os.path.join(HERE, "ap_pond.py")

CREAM = (255, 244, 214)
POND_DECO.append(CREAM)  # palette cell 11 (and its plain twin 27): the only new colour
WATER_DEEP, WATER_LIP = (38, 122, 152), (126, 204, 208)  # on the sheet's scale, beside POND_WATER (64, 166, 186)


def _ap_water(obj):
    """The water's material: flat as built, or the three bands as an image laid flat over the pond."""
    if BANDS is None:
        obj.data.materials.append(flat_material(f"Map_{NAME}_Pond_Water_Flat", POND_WATER))
        return
    px, x0, x1, y0, y1 = 8, -28.0, 28.0, -21.0, 21.0
    X, Y = np.meshgrid((np.arange(int((x1 - x0) * px)) + 0.5) / px + x0, (np.arange(int((y1 - y0) * px)) + 0.5) / px + y0)
    if BANDS == "B":  # cut on the stud grid
        X, Y = np.floor(X) + 0.5, np.floor(Y) + 0.5
    rho = pond_rho(X, Y) / pond_water_rho()
    img = np.broadcast_to(P.rgb(*POND_WATER), rho.shape + (3,)).copy()
    img[rho < 0.56] = P.rgb(*WATER_DEEP)
    img[rho > 0.885] = P.rgb(*WATER_LIP)
    path = os.path.join(TEX, f"Map_{NAME}_Pond_Water_Bands.png")
    P.save_png(path, np.clip(img, 0, 1))
    uvl = obj.data.uv_layers.new(name="UVMap")
    for lp in obj.data.loops:
        co = obj.data.vertices[lp.vertex_index].co
        uvl.data[lp.index].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
    m = bpy.data.materials.new(f"Map_{NAME}_Pond_Water_Bands")
    m.use_nodes = True
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    obj.data.materials.append(m)


PADS_NEW = '''    _old = []  # pond()'s own draws, thrown away, so the reeds and pebbles after them fall exactly where they did
    while len(_old) < 11:
        x, y = rng.uniform(-22, 22), rng.uniform(-16, 16)
        if float(pond_rho(x, y)) < rho_w * 0.86 and math.dist((x, y), POND_WADE) > 4.5 and all(math.dist((x, y), p) > 3.2 for p in _old):
            _old.append((x, y))
    for _k in _old:
        rng.randrange(4)

    def rblock(name, rgb, cx, cy, lx, ly, cr, sr, z0, s, sz, sides=(True, True, True, True)):
        b, uvl = bags[name]
        k = POND_DECO.index(rgb)
        vs = []
        for dz in (0, 1):
            for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                px_, py_ = lx + dx * s, ly + dy * s
                vs.append(b.verts.new((cx + px_ * cr - py_ * sr, cy + px_ * sr + py_ * cr, z0 + dz * sz)))
        faces = [((0, 1, 5, 4), s, sz), ((1, 2, 6, 5), s, sz), ((2, 3, 7, 6), s, sz), ((3, 0, 4, 7), s, sz)]
        for f, wd, h in [fc for fc, on in zip(faces, sides) if on] + [((4, 5, 6, 7), s, s)]:
            cell = k if max(wd, h) <= 2.0 * min(wd, h) else 16 + k
            u0, v0 = (cell % 8 * 64 + 16) / 512.0, (cell // 8 * 64 + 16) / 256.0
            face = b.faces.new([vs[q] for q in f])
            for lp, uv in zip(face.loops, ((u0, v0), (u0 + 0.0625, v0), (u0 + 0.0625, v0 + 0.125), (u0, v0 + 0.125))):
                lp[uvl].uv = uv

    def pad(cx, cy, R, leaf, notch, rot=0.0):
        """A round leaf of blocks with a V notch; only the faces that can be seen are built."""
        cx, cy = round(cx / u) * u, round(cy / u) * u
        cr, sr = math.cos(rot), math.sin(rot)
        n = int(R) + 1
        cells = set()
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                d = math.hypot(a, b)
                if d > R + 0.01:
                    continue
                if d > 0.9 and abs((math.atan2(b, a) - notch + math.pi) % math.tau - math.pi) < 0.42:
                    continue
                cells.add((a, b))
        for a, b in cells:
            rblock("Deco", leaf, cx, cy, a * u, b * u, cr, sr, -w - 0.04, u, 0.1,
                   sides=((a, b - 1) not in cells, (a + 1, b) not in cells, (a, b + 1) not in cells, (a - 1, b) not in cells))
        pads.append((cx, cy))
        return cx, cy

    def bloom(cx, cy, petal):
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            rblock("Deco", petal, cx, cy, a * u * 0.8, b * u * 0.8, 1.0, 0.0, -w + 0.06, u * 0.8, 0.2 if (a, b) != (0, 0) else 0.3)
        rblock("Deco", POND_DECO[3], cx, cy, 0.0, 0.0, 1.0, 0.0, -w + 0.36, 0.16, 0.14)

    def spot(th, rr):
        wob = 1.0 + sum(a * math.sin(kk * th + ph) for kk, a, ph in POND["wobble"])
        return math.cos(th) * POND["semiX"] * rr * wob, math.sin(th) * POND["semiY"] * rr * wob

    pads = []
    # (angle round the pond, bloom, how many leaves round the big one): beside the reed clumps, clear of the wader
    for ci, (th, petal, extra) in enumerate(((3.22, POND_DECO[2], 4), (5.12, POND_DECO[11], 4), (2.02, POND_DECO[11], 4), (0.5, POND_DECO[2], 2))):
        ax, ay = spot(th, rho_w * 0.7)
        ax, ay = pad(ax, ay, 3.6, POND_DECO[1], th + 2.3)
        bloom(ax + 0.3, ay + 0.3, petal)
        rad, tan = (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
        # offsets in studs: (toward the bank, along the bank), then the leaf's size in blocks and its turn
        for q, (dr, dt, R, rot) in enumerate(((0.35, 2.0, 2.5, 0.0), (-0.45, -2.05, 2.5, 0.45 if ci in (0, 2) else 0.0), (-1.75, 0.55, 1.6, 0.0), (0.9, 3.45, 1.6, 0.0))[:extra]):
            x, y = ax + rad[0] * dr + tan[0] * dt, ay + rad[1] * dr + tan[1] * dt
            if float(pond_rho(x, y)) < rho_w * 0.9 and math.dist((x, y), POND_WADE) > 4.5:
                pad(x, y, R, POND_DECO[0] if q % 2 == 0 else POND_DECO[1], th + 2.3 + 1.3 * (q + 1), rot)
'''


def pond_v2_source():
    a = AP_SRC.index("\ndef pond():")
    b = AP_SRC.index("\ndef _ring_tris(", a)
    fn = AP_SRC[a:b]
    s0 = fn.index("    pads = []\n    while len(pads) < 11:")
    s1 = fn.index("    # TALL reeds in clumps at the waterline")
    fn = fn[:s0] + PADS_NEW + fn[s1:]
    old = '    obj.data.materials.append(flat_material(f"Map_{NAME}_Pond_Water_Flat", POND_WATER))\n'
    assert fn.count(old) == 1, "meadow.py pond() changed"
    return fn.replace(old, "    _ap_water(obj)\n").replace("def pond():", "def pond_v2():")


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def main():
    C.reset()
    C.sky_and_sun(225, 38)
    os.makedirs(TEX, exist_ok=True)
    surface()
    if BANDS:
        exec(compile(pond_v2_source(), AP_PATH, "exec"), globals())  # noqa: S102
        pond_v2()  # noqa: F821
    else:
        pond()
    floor_flowers()
    flush(NAME)
    for part, rgb in (("Grass", GRASS), ("Dirt", DIRT), ("PondShore", POND_SAND), ("PondBed", POND_WET)):
        obj = bpy.data.objects[f"Map_{NAME}_Floor_{part}"]
        obj.data.materials.clear()
        obj.data.materials.append(_stud_material(obj.name + "_Studs", rgb))
    water = bpy.data.objects[f"Map_{NAME}_Pond_Water"]
    bsdf = water.data.materials[0].node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Alpha"].default_value = 1.0 - POND_WATER_CLEAR
    bsdf.inputs["Roughness"].default_value = 0.35
    # fighters for scale: one wading (the sheet's), one coming to the pond, a DARK one on the far bank with a bright
    # effect in its hands (the brief: test a bright effect and a dark avatar against the floor)
    _fighter(*POND_WADE, (52, 96, 214), 2.4, z=-float(pond_bed(*POND_WADE)))
    _fighter(-12.0, -31.0, (238, 96, 92), 0.3)
    _fighter(3.0, 24.0, (34, 34, 44), 3.3)
    fx = flat_material("fx", (255, 236, 150))
    fx.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.85, 0.4, 1.0)
    fx.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=2, radius=0.9)
    me = bpy.data.meshes.new("fx")
    b.to_mesh(me)
    b.free()
    me.materials.append(fx)
    o = bpy.data.objects.new("PreviewFx", me)
    preview_collection().objects.link(o)
    o.location = (5.4, 22.6, 3.1)
    stats = {o.name: tris(o) for o in bpy.data.objects if o.name.startswith(f"Map_{NAME}_Pond_") or "_Floor_Pond" in o.name}
    stats["pads"] = DATA["pond"]["pads"]
    tag = "before" if BANDS is None else "after" + BANDS
    json.dump(stats, open(os.path.join(OUT, f"pond_{tag}_stats.json"), "w", encoding="utf-8"), indent=1)
    import addon_utils

    addon_utils.enable("cycles", default_set=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 40
    try:
        scene.cycles.use_denoising = True
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    views = {
        "detail": ((25.0, -25.0, 38.0), (0.0, 0.0, 0.0), None),  # the tour's 23 floor_detail, the game's 70 degrees
        "fight": ((6.0, -46.0, 9.5), (0.0, 4.0, -0.5), 24),  # the approved pond sheet's cameras
        "wade": ((-6.0, -21.0, 4.8), (4.0, 3.0, -0.4), 26),
        "across": ((-3.0, -33.0, 3.4), (3.0, 24.0, 1.2), 30),  # across the water at the far fighter's feet
    }
    for name, (eye, look, lens) in views.items():
        cam = C.camera(name, eye, look, lens or 28)
        if lens is None:
            cam.data.sensor_fit = "VERTICAL"
            cam.data.angle_y = math.radians(70.0)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, f"pond_{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"pond_{tag}.blend"))
    print("AP POND DONE", tag, stats, flush=True)


main()
