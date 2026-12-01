"""THE ART PASS'S PAINTER AND TWO SHAPES, for the suite's map generators (HANDOFF "artpass-1", "artpass-2", 2026-11-30).

A generator runs this file into its own namespace AFTER base.py (it needs K, S, P, C, PAL, srgb, bbox, bpy, bmesh,
Matrix, Vector):

    exec(compile(open(<suite>/art_paint.py).read(), <path>, "exec"))

and sends a mesh to `bake_paint_art` when `art_wants(obj)` says a TINT or a DETAIL names it; every other mesh keeps
the baker it had. props_kit.bake_paint is the LOBBY's too and is NOT changed: bake_paint_art is a copy of it with two
hooks, so a mesh with no tint and no detail would paint the same either way.

    TINTS    a box in a piece's own frame takes another palette entry: a dark iron plate, an ochre collar, a warm hem
             INSIDE an existing mesh, so the game gets NO new MeshPart and no new texture for it (the weapons bound an
             accent with a neutral the same way). `tint(part of the mesh name, frame, lo, hi, palette key)`
    DETAILS  a function of position paints what stays inside a face (a seam, a fold, an eave's shadow, wind-scour).
             `DETAILS.append((part of the mesh name, fn(ctx) -> colour array))`, ctx = col, x, y, z, N, key, light,
             dark, base (world positions, the mesh's own normals)
    PAINT_AS a mesh is baked from ANOTHER palette entry, its key, name and feel kept (artpass-4: the houses' frame
             in walnut while the shared bark_timber stays the mill's and the lobby's oak).
             `PAINT_AS.append((part of the mesh name, palette key))`
    beam(p0, p1, w, h)        a squared timber between two points -> (bmesh, matrix)
    turned(rings, n, axis_y)  a lathe-turned shape
"""
import math  # noqa: F401

# palettes used ONLY as tints inside existing meshes (no new mesh, no new key in the game)
PAL.update(
    {
        "ap_iron": (srgb(62, 60, 70), srgb(118, 118, 132), srgb(30, 28, 38)),
        "ap_hem": (srgb(226, 196, 142), srgb(244, 222, 176), srgb(160, 128, 98)),
        "ap_polish": (srgb(232, 206, 160), srgb(250, 234, 200), srgb(170, 140, 104)),
    }
)

TINTS = []  # (part of the mesh name, inverse frame, lo, hi, palette key)
DETAILS = []  # (part of the mesh name, fn(ctx) -> colour array)
KEEP_UV = []  # parts of mesh names that bring their own texture layout (artpass-3: the rim's long bands): no unwrap
PAINT_AS = []  # (part of the mesh name, palette key): baked from that palette (artpass-4: the houses' walnut frame)


def tint(name_part, frame, lo, hi, key):
    TINTS.append((name_part, frame.inverted(), lo, hi, key))


def art_local(inv, x, y, z):
    return (inv[0][0] * x + inv[0][1] * y + inv[0][2] * z + inv[0][3], inv[1][0] * x + inv[1][1] * y + inv[1][2] * z + inv[1][3],
            inv[2][0] * x + inv[2][1] * y + inv[2][2] * z + inv[2][3])


def bake_paint_art(obj, px):
    """props_kit.bake_paint, with a palette per texel (TINTS) and painted details (DETAILS)."""
    key = obj["kit_key"]
    var, top, edge, facet, ao_k = K["feel_of"](key)
    S._select_only(obj)
    if not obj.data.materials:
        obj.data.materials.append(C.flat_material(f"{obj.name}_Flat", tuple(float(c) for c in PAL[key][0]), 0.95))
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    if not any(part in obj.name for part in KEEP_UV):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
        bpy.ops.object.mode_set(mode="OBJECT")
    K["facet_mask"](obj)
    imgs = {k: bpy.data.images.new(f"bake_{k}", px, px, float_buffer=True) for k in ("Position", "Normal", "AO", "Pointiness", "Mask")}
    K["_bake_mask"](obj, imgs["Mask"])
    S._bake_into(obj, imgs["Position"], "EMIT", "Position")
    S._bake_into(obj, imgs["Normal"], "EMIT", "Normal")
    S._bake_into(obj, imgs["Pointiness"], "EMIT", "Pointiness")
    S._bake_into(obj, imgs["AO"], "AO")
    Pw = (S._pixels(imgs["Position"])[..., :3].astype(np.float64) - 0.5) * 4000.0
    Nw = S._pixels(imgs["Normal"])[..., :3].astype(np.float64) * 2.0 - 1.0
    pt = (S._pixels(imgs["Pointiness"])[..., 0].astype(np.float64) - 0.5) * 2.0
    ao = np.clip(S._pixels(imgs["AO"])[..., 0].astype(np.float64), 0, 1)
    mask = S._pixels(imgs["Mask"])[..., :2].astype(np.float64)
    for img in imgs.values():
        bpy.data.images.remove(img)
    x, y, z = Pw[..., 0], Pw[..., 1], Pw[..., 2]
    base, light, dark = (P.fill(x.shape, c) for c in PAL[next((k2 for part, k2 in PAINT_AS if part in obj.name), key)])
    for part, inv, lo, hi, k2 in TINTS:
        if part in obj.name:
            lx, ly, lz = art_local(inv, x, y, z)
            inside = (lx >= lo[0]) & (lx <= hi[0]) & (ly >= lo[1]) & (ly <= hi[1]) & (lz >= lo[2]) & (lz <= hi[2])
            base[inside], light[inside], dark[inside] = PAL[k2]
    seed = sum(map(ord, obj["kit_asset"])) % 997
    n = P.fbm3(x * 0.09, y * 0.09, z * 0.09, seed, 2) - 0.5
    col = base * (1 + 2 * var * n)[..., None]
    up = np.clip(Nw[..., 2], -1, 1)
    col = P.mix(col, light, top * np.clip(up, 0, 1))
    col = P.mix(col, dark, 0.35 * np.clip(-up, 0, 1))
    col = col * (1 + 2 * facet * (mask[..., 1] - 0.5))[..., None]
    col = P.mix(col, light, edge * np.clip(mask[..., 0], 0, 1))
    concave = P.smoothstep(0.495, 0.42, pt)
    col = P.mix(col, dark, 0.35 * concave)
    for part, fn in DETAILS:
        if part in obj.name:
            col = fn(dict(col=col, x=x, y=y, z=z, N=Nw, key=key, light=light, dark=dark, base=base))
    occl = (1.0 - ao)[..., None]
    col = col * (1.0 - ao_k * occl * (1.0 - np.array([0.55, 0.52, 0.75])))
    col = np.clip(col, 0, 1)
    maps = {"colour": S.PT.save_png(os.path.join(K["TEX"], f"{obj.name}_Color.png"), col)}
    old = obj.data.materials[0]
    obj.data.materials[0] = S.image_material(f"{obj.name}_Painted", maps, roughness=0.95)
    if old and old.users == 0:
        bpy.data.materials.remove(old)


def beam(p0, p1, w, h, bevel=0.0):
    """A squared timber between two points (local), w x h in section."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    return bbox((w, h, d.length), bevel), Matrix.Translation(p0) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


def turned(rings, n, axis_y=False):
    """A turned shape (rings = [(radius, height)]); axis_y lays it along -y (a shaft toward the arena)."""
    b = bmesh.new()
    loops = [[b.verts.new((math.cos((i + 0.5) / n * math.tau) * r, math.sin((i + 0.5) / n * math.tau) * r, h)) for i in range(n)] for r, h in rings]
    b.faces.new(list(reversed(loops[0])))
    b.faces.new(loops[-1])
    for lo, hi in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            b.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    if axis_y:
        bmesh.ops.transform(b, matrix=Matrix.Rotation(math.pi / 2, 4, "X"), verts=b.verts[:])
    return b


def art_wants(obj):
    """True when a tint, a detail or a palette swap names this mesh (so only those leave the map's usual baker)."""
    return any(part in obj.name for part, *_rest in TINTS) or any(part in obj.name for part, _fn in DETAILS) or any(part in obj.name for part, _k in PAINT_AS)
