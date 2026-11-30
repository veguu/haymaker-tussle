"""Arena art pass, piece 1 (HANDOFF "artpass-1", 2026-11-30): ONE HERO PER MAP, BEFORE AND AFTER, on working copies.

    blender -b --factory-startup -P ap_heroes.py -- <out folder> --hero mill|derrick|lighthouse [--after] [--fast]

Nothing here changes an approved file. It runs the map's own generator up to (not including) its build line, then
builds ONE landmark: BEFORE = the generator's own function, untouched; AFTER = the `*_v2` function below (the mill and
the derrick) or the generator's function with a few lines swapped (the lighthouse: LH_PATCH). Both are painted by the
same baker at the same texture sizes and shot from the same cameras:
    <hero>_<before|after>_player.png   from the middle of the arena floor at head height, the game's field of view (70
                                       degrees), cropped round the landmark: every pixel is a 1080p screen pixel
    <hero>_<before|after>_close.png    the joint the brief names, close
    <hero>_<before|after>_whole.png    the whole model
and stats.json (triangles and texture pixels per mesh). No haze: the game's distance haze is NOT in these.

Once the owner approves a treatment, piece 2 moves it INTO the generator (meadow.py windmill(), quarry.py derrick(),
harbour.py lighthouse_isle()) and the painter's two additions (TINTS, DETAILS) into the suite, so a fresh build has it.

WHAT THE V2 PAINTER ADDS (bake_paint_v2, a copy of props_kit.bake_paint with two hooks; the lobby's painter is not
touched):
    TINTS    a box in a piece's own frame takes another palette entry: a dark iron plate or an ochre collar INSIDE an
             existing mesh, so the game gets NO new MeshPart and no new texture for it (the weapons bound an accent
             with a neutral the same way)
    DETAILS  a function of position paints what stays inside a face (a hem, a seam, wind-scour, a polished strip)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
_ARGS = sys.argv[sys.argv.index("--") + 1 :]
HERO = _ARGS[_ARGS.index("--hero") + 1]
AFTER = "--after" in _ARGS
_GEN, _CUT = {"mill": ("meadow.py", "\nBUILDERS = "), "derrick": ("quarry.py", "\npaint_floor = lambda"), "lighthouse": ("harbour.py", "\nBUILDERS = ")}[HERO]
AP_PATH = os.path.join(SUITE, _GEN)
AP_SRC = open(AP_PATH, encoding="utf-8").read()
AP_SRC = AP_SRC[: AP_SRC.rindex(_CUT)]
__file__ = AP_PATH  # the generators find base.py and their folders from their own path
exec(compile(AP_SRC, AP_PATH, "exec"))  # noqa: S102  (they use _src and _path themselves: hence the AP_ names)
__file__ = os.path.join(HERE, "ap_heroes.py")

import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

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


def tint(name_part, frame, lo, hi, key):
    TINTS.append((name_part, frame.inverted(), lo, hi, key))


def _local(inv, x, y, z):
    return (inv[0][0] * x + inv[0][1] * y + inv[0][2] * z + inv[0][3], inv[1][0] * x + inv[1][1] * y + inv[1][2] * z + inv[1][3],
            inv[2][0] * x + inv[2][1] * y + inv[2][2] * z + inv[2][3])


def bake_paint_v2(obj, px):
    """props_kit.bake_paint, with a palette per texel (TINTS) and painted details (DETAILS)."""
    key = obj["kit_key"]
    var, top, edge, facet, ao_k = K["feel_of"](key)
    S._select_only(obj)
    if not obj.data.materials:
        obj.data.materials.append(C.flat_material(f"{obj.name}_Flat", tuple(float(c) for c in PAL[key][0]), 0.95))
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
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
    base, light, dark = (P.fill(x.shape, c) for c in PAL[key])
    for part, inv, lo, hi, k2 in TINTS:
        if part in obj.name:
            lx, ly, lz = _local(inv, x, y, z)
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


# ====================================================================================== MEADOW: THE MILL
VIEW = {}  # what the cameras need: "focus" (a Blender point), "crop" (name part of the meshes the player crop frames)


def windmill_v2(x, z, face_x, face_z):
    """windmill() with: the sails as CLOTH held between ribs (a billow per bay, a firm warm hem on the leading edge, a
    furled roll where a sail is reefed); the hub as a JOINT (a stout axle through dark cheeks and a lintel, an ochre
    collar, a stepped stone corbel carrying it down into the wall, a dark boss with a gold cap where the four stocks
    cross); brackets under the gallery; a thick thatch eave with a dark soffit. Sail count, span, reef, axis, hub and
    every mesh name are windmill()'s. No new mesh: the dark and ochre pieces use keys the mill already has, or tints."""
    y = H(x, z)
    yaw = facing(x, z, face_x, face_z)
    m = Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(WINDMILL_SCALE, 4)
    n = 12
    HT = 108.0

    def r_at(h):
        return 22.0 - 9.0 * (h / HT) + 1.6 * math.sin(math.pi * h / HT)

    b = bmesh.new()
    ring_prism(b, [(25.0, -10.0), (25.0, 12.0), (23.8, 14.0)], n)
    vput("Windmill", "stone_wall", b, m)
    t = bmesh.new()
    ring_prism(t, [(r_at(h), h) for h in (14.0, 30.0, 46.0, 62.0, 78.0, 94.0, HT)], n)
    vput("Windmill", "plaster", t, m)
    for hb in (14.0, 70.0, HT - 2.0):
        bb = bmesh.new()
        annulus(bb, r_at(hb) - 0.5, r_at(hb) + 1.2, hb, hb + 2.4, n)
        vput("Windmill", "bark_timber", bb, m)
    gh = 40.0
    deck = bmesh.new()
    annulus(deck, r_at(gh) - 0.5, r_at(gh) + 7.5, gh - 1.4, gh + 0.8, n)
    vput("Windmill", "bark_timber", deck, m)
    rail = bmesh.new()
    annulus(rail, r_at(gh) + 6.6, r_at(gh) + 7.6, gh + 4.6, gh + 5.6, n)
    vput("Windmill", "bark_timber", rail, m)
    for k in range(n):
        a = (k + 0.5) / n * math.tau
        rr = r_at(gh) + 7.0
        vput("Windmill", "bark_timber", bbox((0.9, 0.9, 5.0), 0.2), m @ T(math.cos(a) * rr, math.sin(a) * rr, gh + 0.6))
        # NEW: a bracket under the deck at every post, so the gallery is carried, not stuck on
        c, s = math.cos(a), math.sin(a)
        bm_, mt = beam((c * (r_at(gh - 9.0) - 0.3), s * (r_at(gh - 9.0) - 0.3), gh - 9.0), (c * (r_at(gh) + 6.4), s * (r_at(gh) + 6.4), gh - 1.5), 1.2, 1.2)
        vput("Windmill", "bark_door", bm_, m @ mt)
    vput("Windmill", "bark_door", bbox((7.0, 2.0, 12.0), 0.4), m @ T(0, -24.6, 0))
    vput("Windmill", "cloth_teal", bbox((5.6, 1.4, 10.0), 0.3), m @ T(0, -25.0, 1.0))
    for h in (24.0, 56.0, 84.0):
        for a in (0.0, -0.9, 0.9):
            rr = r_at(h) - 0.2
            vput("Windmill", "bark_door", bbox((4.2, 1.6, 6.0), 0.3), m @ Matrix.Rotation(a, 4, "Z") @ T(0, -rr, h))
    # the cap: the thatch now has a THICK eave (3 studs of edge to read from the arena) over a dark soffit
    cap = bmesh.new()
    rt = r_at(HT)
    ring_prism(cap, [(rt + 3.0, HT - 1.0), (rt + 5.6, HT + 0.6), (rt + 5.2, HT + 4.2), (rt + 3.2, HT + 14.0), (rt * 0.55, HT + 23.0), (1.2, HT + 28.0)], n)
    vput("Windmill", "bark_thatch", cap, m)
    sof = bmesh.new()
    annulus(sof, rt + 0.4, rt + 4.8, HT - 2.2, HT - 0.9, n)
    vput("Windmill", "bark_door", sof, m)
    vput("Windmill", "cloth_gold", bbox((2.0, 2.0, 8.0), 0.3), m @ T(0, 0, HT + 27.0))
    # THE HUB JOINT. The axle (a stout turned shaft, mid timber) leaves the cap between two dark cheeks under a dark
    # lintel; an ochre collar fastens it; a stepped stone corbel carries the load down into the pale wall.
    hub = (0.0, -34.0, HT + 6.0)
    vput("Windmill", "bark_timber", turned([(3.7, 6.0), (3.7, 33.0)], 8, axis_y=True), m @ T(0, 0, HT + 6.0))
    for sx in (-1, 1):
        vput("Windmill", "bark_door", bbox((3.6, 12.5, 12.5), 0.5), m @ T(sx * 6.0, -20.5, HT - 0.6))
    vput("Windmill", "bark_door", bbox((17.2, 13.5, 3.0), 0.5), m @ T(0, -20.5, HT + 11.6))
    vput("Windmill", "cloth_gold", turned([(5.6, 27.6), (5.6, 30.0)], 8, axis_y=True), m @ T(0, 0, HT + 6.0))
    for wd, dp, zz, yy in ((15.6, 11.0, HT - 4.2, -19.6), (12.0, 7.6, HT - 8.0, -17.4), (8.4, 4.6, HT - 11.8, -15.6)):
        vput("Windmill", "stone_wall", bbox((wd, dp, 3.8), 0.4), m @ T(0, yy, zz))
    # the boss where the four stocks cross (it turns with the sails): timber key, tinted dark, a gold cap on its nose
    vput("WindmillSails", "bark_timber", turned([(6.4, 31.6), (6.9, 33.0), (6.9, 38.6), (5.4, 40.0)], 8, axis_y=True), m @ T(0, 0, hub[2]))
    vput("WindmillSails", "bark_timber", turned([(2.6, 40.0), (2.0, 42.2)], 8, axis_y=True), m @ T(0, 0, hub[2]))
    tint("WindmillSails_Timber", m @ T(*hub), (-7.2, -6.2, -7.2), (7.2, 2.6, 7.2), "bark_door")
    tint("WindmillSails_Timber", m @ T(*hub), (-2.8, -8.6, -2.8), (2.8, -5.9, 2.8), "cloth_gold")
    reef = (1.0, 0.6, 1.0, 0.5)
    BAY, Z0, Z1, BILLOW, TH = 10.6, 4.6, 17.6, 1.0, 0.5  # a SHALLOW belly: at 2.3 the ribs shaded the cloth and it read grey from the floor
    for k in range(4):
        a = math.radians(30 + 90 * k)
        r = Matrix.Translation((hub[0], hub[1] - 2.0, hub[2])) @ Matrix.Rotation(-a, 4, "Y")
        vput("WindmillSails", "bark_timber", bbox((90.0, 4.4, 4.4), 0.6), m @ r @ T(45.0 + 2.0, 0, -2.2))
        for off in (4.5, 18.0):
            vput("WindmillSails", "bark_timber", bbox((70.0, 2.4, 2.4), 0.4), m @ r @ T(55.0, 0, off - 1.2))
        for q in range(7):
            vput("WindmillSails", "bark_timber", bbox((2.2, 2.2, 17.0), 0.35), m @ r @ T(21.0 + q * 10.6, 0, 1.0))
        span = 66.0 * reef[k]
        # the cloth: a sheet behind the ribs, pulled flat AT each rib and bellying between them and across its width
        c = bmesh.new()
        xs = [21.0 + i * BAY / 2 for i in range(int(span / (BAY / 2)) + 1)]
        if xs[-1] < 21.0 + span - 0.5:
            xs.append(21.0 + span)
        vs = (0.0, 0.3, 0.7, 1.0)
        grid = {}
        for i, xx in enumerate(xs):
            for j, v in enumerate(vs):
                bay = abs(math.sin(math.pi * (xx - 21.0) / BAY))
                yy = 0.8 + BILLOW * math.sin(math.pi * v) ** 0.8 * (0.35 + 0.65 * bay)
                zz = Z0 + (Z1 - Z0) * v
                grid[i, j, 0] = c.verts.new((xx, yy - TH / 2, zz))
                grid[i, j, 1] = c.verts.new((xx, yy + TH / 2, zz))
        for i in range(len(xs) - 1):
            for j in range(len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i + 1, j, 0], grid[i + 1, j + 1, 0], grid[i, j + 1, 0]))
                c.faces.new((grid[i, j + 1, 1], grid[i + 1, j + 1, 1], grid[i + 1, j, 1], grid[i, j, 1]))
            for j in (0, len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i, j, 1], grid[i + 1, j, 1], grid[i + 1, j, 0]))
        for i in (0, len(xs) - 1):
            for j in range(len(vs) - 1):
                c.faces.new((grid[i, j, 0], grid[i, j + 1, 0], grid[i, j + 1, 1], grid[i, j, 1]))
        bmesh.ops.recalc_face_normals(c, faces=c.faces[:])
        vput("WindmillSails", "cloth_cream", c, m @ r)
        # the hem: a firm rolled edge along the leading side, warmer than the cloth
        vput("WindmillSails", "cloth_cream", bbox((span + 0.8, 1.5, 1.5), 0.3), m @ r @ T(21.0 + span / 2, 1.4, Z1 - 2.4))
        tint("WindmillSails_Cream", m @ r, (20.0, 0.4, Z1 - 2.6), (22.0 + span, 2.6, Z1 - 0.7), "ap_hem")
        if reef[k] < 1.0:  # a reefed sail: its spare cloth furled in a roll at the reef point, tied twice
            roll, mt = beam((21.0 + span + 1.6, 1.4, Z0 - 0.2), (21.0 + span + 1.6, 1.4, Z1 + 0.2), 3.2, 3.2, 0.9)
            vput("WindmillSails", "cloth_cream", roll, m @ r @ mt)
            for zt in (Z0 + 3.2, Z1 - 3.2):
                tint("WindmillSails_Cream", m @ r, (21.0 + span - 0.4, -0.6, zt - 0.5), (21.0 + span + 3.8, 3.6, zt + 0.5), "bark_door")
        SAILS.append(((m @ r).inverted(), span))
    inv = m.inverted()
    DETAILS.append(("Windmill_Plaster", lambda c, inv=inv, HT=HT: _eave_shadow(c, inv, HT)))
    DETAILS.append(("WindmillSails_Cream", _cloth_paint))
    hub_world = m @ Vector(hub)
    DATA["windmill"] = {
        "hub": [round(hub_world.x, 2), round(hub_world.z, 2), round(-hub_world.y, 2)],
        "axis": [round(math.sin(yaw), 4), 0.0, round(math.cos(yaw), 4)],
        "meshes": "Map_Meadow_WindmillSails_*",
    }


SAILS = []


def _eave_shadow(c, inv, HT):
    """The wall darkens and warms under the cap, so a cream sail passing in front of the tower still reads."""
    _lx, _ly, lz = _local(inv, c["x"], c["y"], c["z"])
    t = P.smoothstep(HT - 26.0, HT - 2.0, lz) * 0.36
    return P.mix(c["col"], np.array(srgb(198, 166, 126)), t)


def _cloth_paint(c):
    """Inside each cloth panel: a faint seam where it is lashed to each rib, and a warm shadow where it folds back
    toward the hub end and the trailing edge."""
    col = c["col"]
    warm = np.array(srgb(232, 204, 158))
    for inv, span in SAILS:
        lx, ly, lz = _local(inv, c["x"], c["y"], c["z"])
        on = (lx > 20.5) & (lx < 21.5 + span) & (lz > 4.0) & (lz < 14.9) & (ly > 0.0) & (ly < 5.0)
        bay = np.abs(np.sin(np.pi * (lx - 21.0) / 10.6))
        seam = (1.0 - P.smoothstep(0.0, 0.16, bay)) * 0.15
        fold = (1.0 - P.smoothstep(21.0, 30.0, lx)) * 0.26 + (1.0 - P.smoothstep(4.6, 7.4, lz)) * 0.16
        col = np.where(on[..., None], P.mix(P.mix(col, warm, np.clip(fold, 0, 0.4)), c["dark"] * np.array([1.1, 1.0, 0.9]), seam), col)
    return col


def build_mill():
    (windmill_v2 if AFTER else windmill)(MILL[0], MILL[1], 0.0, 0.0)
    for (element, key, region), bm in VILLAGE.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        add(element, key.split("_")[-1].capitalize(), key, bm, region=region)
    VILLAGE.clear()
    hx, hy, hz = DATA["windmill"]["hub"]
    hub = Vector((hx, -hz, hy))
    out = (Vector((0, 0, hub.z)) - hub).normalized()  # toward the arena
    side = out.cross(Vector((0, 0, 1)))
    VIEW.update(focus=hub, crop="Windmill", close=(hub + out * 150.0 + side * 80.0 + Vector((0, 0, -34.0)), hub + Vector((0, 0, -6.0)), 58),
                whole=(hub + out * 560.0 + side * 150.0 + Vector((0, 0, -60.0)), hub + Vector((0, 0, -70.0)), 40))


# ====================================================================================== QUARRY: THE GREAT DERRICK
def derrick_v2(x, z, boom_x, boom_z, old=False):
    """derrick() with: a stepped stone footing and a timber shoe the mast stands in; two knee braces at the foot; dark
    iron cheek plates and a pale pin where the boom's heel pivots; a sheave in iron cheeks at the mast head and at the
    boom's tip, the ropes leaving them at a tangent; the hoist rope led down the BACK of the mast, through a foot block
    to a drum on the treadwheel's axle, with its windings; a paler boom (the moving part) banded in iron against the
    darker mast; a pale strip where rope has polished wood. The boom's pivot, length, droop, load, ropes' ends, the
    treadwheel, sheer-legs, anchors and every mesh name are derrick()'s. Iron is a tint inside existing meshes."""
    y = H(x, z)
    yaw = facing(x, z, boom_x, boom_z)
    m = at(x, z, y, yaw) @ Matrix.Scale(1.3, 4)
    r = "Derrick"
    place("Derrick", "stone_chalk", bbox((60.0, 60.0, 8.0), 0.6), m @ T(0, 0, -2.0), r)
    place("Derrick", "stone_chalk", bbox((40.0, 40.0, 4.0), 0.6), m @ T(0, 0, 6.0), r)  # NEW: a second course, stepped in
    place("Derrick", "bark_plank", bbox((34.0, 34.0, 9.0), 0.7), m @ T(0, 0, 10.0), r)  # NEW: the shoe the mast stands in
    place("Derrick", "bark_crane", bbox((28.0, 28.0, 290.0), 0.8, (0.5, 0.5)), m @ T(0, 0, 2.0), r)
    for sx in (-1, 1):
        place("Derrick", "bark_crane", rod(m @ Vector((sx * 62.0, 26.0, 0.0)), m @ Vector((sx * 6.0, 4.0, 210.0)), 7.0, 6), region=r)
        place("Derrick", "stone_rose", bbox((22.0, 22.0, 12.0), 0.6), m @ T(sx * 62.0, 26.0, -4.0), r)
        for hb in (60.0, 130.0):
            f = hb / 210.0
            place("Derrick", "bark_plank", rod(m @ Vector((sx * (62.0 - 56.0 * f), 26.0 - 22.0 * f, hb)), m @ Vector((0.0, 0.0, hb)), 3.0, 5), region=r)
        # NEW: a knee brace each side, from the footing up into the mast (clear of the boom's 25-degree swing)
        kb, mt = beam((sx * 17.0, 1.0, 9.5), (sx * 9.5, 1.0, 50.0), 7.0, 7.0, 0.5)
        place("Derrick", "bark_plank", kb, m @ mt, r)
    for hc, sc in ((60.0, 1.0), (150.0, 0.8), (240.0, 0.62)):
        place("Derrick", "bark_plank", bbox((24.0 * sc, 24.0 * sc, 5.0), 0.4), m @ T(0, 0, hc), r)
    head = Vector((0.0, 0.0, 292.0))
    place("Derrick", "bark_crane", bbox((15.0, 15.0, 9.0), 0.6), m @ T(0, 0, 288.0), r)
    place("Derrick", "cloth_canvas", bbox((3.0, 30.0, 18.0), 0.3), m @ T(0, 0, 296.0), r)  # a pennant on the mast head
    # NEW: the head sheave in two iron cheeks on the FRONT of the mast head. It is the boom's (it swivels with the
    # boom), so the topping rope stays in its groove through the whole swing.
    SH = Vector((0.0, -12.0, 286.0))
    place("DerrickBoom", "bark_crane", turned([(6.4, -1.3), (5.2, -0.5), (5.2, 0.5), (6.4, 1.3)], 10), m @ T(*SH) @ Ry(math.pi / 2), r)
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((1.6, 12.5, 15.0), 0.3), m @ T(sx * 3.2, -13.0, 278.5), r)
    tint("DerrickBoom_Crane", m, (-4.2, -19.6, 278.0), (4.2, -5.0, 294.0), "ap_iron")
    el = math.radians(20.0 if old else 34.0)
    L = 270.0
    foot = Vector((0.0, -13.0, 18.0))
    tip = foot + Vector((0.0, -L * math.cos(el), L * math.sin(el)))
    bf = m @ T(*foot) @ Rx(math.pi / 2 - el)  # the boom's own frame: z along it
    place("DerrickBoom", "bark_crane", bbox((20.0, 20.0, L), 0.6, (0.5, 0.5)), bf, r)  # a touch more taper toward the load
    tint("DerrickBoom_Crane", bf, (-10.4, -10.4, 8.0), (10.4, 10.4, L + 1.0), "bark_plank")  # the boom reads paler than the mast
    for zb in (34.0, 120.0, 206.0):  # iron bands (paint only)
        tint("DerrickBoom_Crane", bf, (-10.4, -10.4, zb), (10.4, 10.4, zb + 4.0), "ap_iron")
    # NEW: the heel's iron cheek plates and the pin through them
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((2.2, 21.0, 32.0), 0.4), bf @ T(sx * 11.3, 0.0, 0.0), r)
    place("DerrickBoom", "bark_crane", turned([(3.0, -14.6), (3.0, 14.6)], 8), bf @ T(0, 0, 16.0) @ Ry(math.pi / 2), r)
    tint("DerrickBoom_Crane", bf, (-12.6, -12.8, -0.5), (12.6, 12.8, 32.5), "ap_iron")
    tint("DerrickBoom_Crane", bf, (-15.0, -3.4, 12.6), (15.0, 3.4, 19.4), "ap_polish")  # the pin's worn ends
    place("Derrick", "bark_plank", bbox((26.0, 12.0, 10.0), 0.6), m @ T(0, -13.0, 10.0), r)  # the bolster, now seated on the stone
    # the topping rope: from the head sheave's forward groove to the boom's tip
    place("DerrickBoom", "cloth_rope", rod(m @ (SH + Vector((0.0, -3.5, 5.0))), m @ tip, 1.4, 6), region=r)
    for sx in (-1, 1):
        anchor = Vector((sx * 70.0, 100.0, 4.0))
        if not (old and sx > 0):
            place("Derrick", "cloth_rope", rod(m @ head, m @ anchor, 1.4, 6), region=r)
        place("Derrick", "stone_rose", bbox((18.0, 18.0, 14.0), 0.6), m @ T(*(anchor - Vector((0, 0, 8.0)))), r)
    hook = tip + Vector((0.0, 0.0, -70.0))
    # NEW: the tip sheave in iron cheeks, set back by its radius so the hoist rope drops from its groove at a tangent
    TS = tip + Vector((0.0, 5.4, -1.0))
    place("DerrickBoom", "bark_crane", turned([(5.4, -1.2), (4.3, -0.4), (4.3, 0.4), (5.4, 1.2)], 10), m @ T(*TS) @ Ry(math.pi / 2), r)
    for sx in (-1, 1):
        place("DerrickBoom", "bark_crane", bbox((1.5, 13.0, 14.0), 0.3), m @ T(TS.x + sx * 2.9, TS.y, TS.z - 7.0), r)
    tint("DerrickBoom_Crane", m @ T(*TS), (-4.0, -6.8, -7.2), (4.0, 6.8, 7.2), "ap_iron")
    place("DerrickBoom", "cloth_rope", rod(m @ tip, m @ hook, 1.6, 6), region=r)
    load_top = hook.z - 10.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            place("DerrickBoom", "cloth_rope", rod(m @ hook, m @ Vector((hook.x + sx * 36.0, hook.y + sy * 25.0, load_top)), 1.2, 5), region=r)
    place("DerrickBoom", "stone_honey", bbox((78.0, 56.0, 52.0), 0.8), m @ T(hook.x, hook.y, load_top - 52.0), r)
    place("DerrickBoom", "stone_rose", bbox((78.6, 56.6, 11.0), 0.5), m @ T(hook.x, hook.y, load_top - 34.0), r)
    for q in range(4):
        p = foot + (tip - foot) * (0.25 + q * 0.2)
        place("DerrickBoom", "glow_lantern", bbox((3.4, 3.4, 4.6), 0.4), m @ T(p.x, p.y, p.z - 12.0), r)
        place("DerrickBoom", "cloth_rope", rod(m @ p, m @ Vector((p.x, p.y, p.z - 7.4)), 0.3, 4), region=r)
    # the treadwheel (derrick()'s), now on an AXLE that carries a rope DRUM; the hoist rope comes down the back of the
    # mast from the head sheave, through a block at the mast's foot, onto the drum
    WX, WY, WZ = 48.0, -30.0, 40.0
    place("Derrick", "bark_plank", hoop(38.0, 3.6, sides=6, n=28), m @ T(WX, WY, WZ) @ Rz(math.pi / 2), r)
    for k in range(6):
        a = k / 6 * math.pi
        place("Derrick", "bark_crane", rod(m @ Vector((WX, WY + math.cos(a) * 38, WZ + math.sin(a) * 38)), m @ Vector((WX, WY - math.cos(a) * 38, WZ - math.sin(a) * 38)), 1.2, 4), region=r)
    for sy in (-1, 1):
        place("Derrick", "bark_crane", bbox((6.0, 6.0, 42.0), 0.3), m @ T(WX, WY + sy * 8.0, 0.0), r)
    place("Derrick", "bark_crane", turned([(2.6, -16.0), (2.6, 8.0)], 8), m @ T(WX, WY, WZ) @ Ry(math.pi / 2), r)  # the axle
    place("Derrick", "bark_plank", turned([(8.6, -14.0), (7.0, -12.8), (7.0, -4.2), (8.6, -3.0)], 10), m @ T(WX, WY, WZ) @ Ry(math.pi / 2), r)  # the drum
    for dx in (-11.6, -9.4, -7.2, -5.0):  # the windings
        place("Derrick", "cloth_rope", hoop(7.7, 1.3, sides=4, n=10), m @ T(WX + dx, WY, WZ) @ Rz(math.pi / 2), r)
    FB = Vector((17.5, 16.0, 24.0))  # the foot block at the mast's back corner, on the shoe
    place("Derrick", "bark_crane", bbox((8.0, 6.0, 10.0), 0.5), m @ T(FB.x - 1.0, FB.y, FB.z - 5.0), r)
    tint("Derrick_Crane", m, (12.2, 12.6, 18.6), (20.8, 19.4, 29.4), "ap_iron")
    place("Derrick", "cloth_rope", rod(m @ Vector((0.0, 9.5, 296.5)), m @ (FB + Vector((0.0, 0.0, 4.0))), 1.3, 5), region=r)
    place("Derrick", "cloth_rope", rod(m @ (FB + Vector((0.0, 0.0, 1.0))), m @ Vector((WX - 8.0, WY + 7.4, WZ + 1.0)), 1.3, 5), region=r)
    tint("Derrick_Crane", m, (-2.6, 6.9, 286.0), (2.6, 8.2, 297.6), "ap_polish")  # where the rope has polished the mast head
    place("Derrick", "bark_plank", bbox((24.0, 20.0, 16.0), 0.4), m @ T(-44.0, 34.0, 0.0), r)
    place("Derrick", "cloth_canvas", bbox((30.0, 26.0, 2.4), 0.6), m @ T(-44.0, 34.0, 16.0) @ Rx(0.15), r)
    if old:
        for k in range(7):
            hk = 6.0 + k * 15.0
            if hk < 10.0:
                continue  # the lowest ivy box would sit inside the new footing
            wk = 28.0 * (1.0 - 0.5 * hk / 290.0) + 1.6
            place("Derrick", "leaf_ivy", bbox((wk, wk, 6.0 + 4.0 * (k % 3)), 0.4), m @ T(0, 0, hk), r)
        for sx in (-1, 1):
            place("Derrick", "leaf_ivy", rod(m @ Vector((sx * 62.0, 26.0, 0.0)), m @ Vector((sx * 40.0, 18.0, 80.0)), 8.0, 6), region=r)
        place("Derrick", "bark_plank", lump(9.0, random.Random(5), squash=0.45, jitter=0.25, subdiv=1), m @ T(0, 0, 300.0), r)
    mast = m @ Vector((0.0, 0.0, 0.0))
    DATA["derrick"] = {"meshes": "Map_Quarry_DerrickBoom_*", "pivot": [round((m @ foot).x, 2), round((m @ foot).z, 2), round(-(m @ foot).y, 2)],
                       "mast": [round(mast.x, 2), round(mast.z, 2), round(-mast.y, 2)]}


def build_derrick():
    isle("Derrick", 560.0, -760.0, 165.0, 150.0, 50.0)  # the island's shelf (quarry.py island_set), for H()
    (derrick_v2 if AFTER else derrick)(560.0, -760.0, 160.0, -640.0, old=True)
    y = H(560.0, -760.0)
    m = at(560.0, -760.0, y, facing(560.0, -760.0, 160.0, -640.0)) @ Matrix.Scale(1.3, 4)
    foot = m @ Vector((0.0, -13.0, 18.0))
    out = (m.to_3x3() @ Vector((0, -1, 0))).normalized()
    side = (m.to_3x3() @ Vector((1, 0, 0))).normalized()
    VIEW.update(focus=m @ Vector((0, -60.0, 150.0)), crop="Derrick",
                close=(foot + out * 90.0 - side * 150.0 + Vector((0, 0, 60.0)), foot + Vector((0, 0, 22.0)), 36),
                whole=(m @ Vector((560.0, -330.0, 150.0)), m @ Vector((0, -110.0, 120.0)), 32))


# ====================================================================================== HARBOUR: THE LIGHTHOUSE
# lighthouse_isle() with a few lines swapped (each OLD text must be there exactly once, or the generator has changed):
LH_PATCH = [
    # the plinth: the lowest course is the broad one; the upper courses step in, and snow lies on the step
    ('    place(el, "stone_wall", cone(34.0, 18.0, 8, r2=31.0), m @ T(0, 0, -6.0) @ Rz(math.pi / 8), reg)\n',
     '    place(el, "stone_wall", cone(34.0, 7.5, 8, r2=33.7), m @ T(0, 0, -6.0) @ Rz(math.pi / 8), reg)\n'
     '    place(el, "stone_wall", cone(31.9, 10.5, 8, r2=31.0), m @ T(0, 0, 1.5) @ Rz(math.pi / 8), reg)\n'
     '    place(el, "snow_top", cone(33.75, 0.9, 8, r2=32.5), m @ T(0, 0, 1.5) @ Rz(math.pi / 8), reg)\n'),
    ("    ap = lambda zz: 0.924 * (34.0 - 3.0 * (zz + 6.0) / 18.0)  # noqa: E731  (the plinth's front face, apothem)\n",
     "    ap = lambda zz: 0.924 * ((31.9 - 0.9 * (zz - 1.5) / 10.5) if zz > 1.5 else 33.9)  # noqa: E731\n"),
    # the gallery: three stepped corbel courses (white, white, navy) carry the deck instead of one smooth cone
    ('    place(el, "paint_navy", cone(rr(gal) + 0.4, 6.0, 16, r2=R), m @ T(0, 0, gal - 8.6), reg)\n',
     '    for _i, _k in enumerate(("paint_white", "paint_white", "paint_navy")):\n'
     '        place(el, _k, disc(rr(gal) + 0.5 + (R - 1.2 - rr(gal) - 0.5) * (_i + 1) / 3.0, 2.0, 16), m @ T(0, 0, gal - 8.6 + 2.0 * _i), reg)\n'
     '    globals()["AP_LH"] = (m.copy(), z0, gal, nb)\n'),
    # the railing: 12 stout posts and a rail that hold at this distance (24 rods of 0.3 are under a pixel from the floor)
    ("    for k in range(24):\n        a = k / 24 * math.tau\n        place(el, \"paint_navy\", rod(Vector((math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 0.0)), Vector((math.cos(a) * (R - 0.6), math.sin(a) * (R - 0.6), 5.0)), 0.3, 4), m @ T(0, 0, gal), reg)\n"
     "    place(el, \"paint_navy\", hoop(R - 0.6, 0.35, sides=4, n=24), m @ T(0, 0, gal + 5.0) @ Rx(math.pi / 2), reg)\n",
     "    for k in range(12):\n        a = k / 12 * math.tau\n        place(el, \"paint_navy\", rod(Vector((math.cos(a) * (R - 0.7), math.sin(a) * (R - 0.7), 0.0)), Vector((math.cos(a) * (R - 0.7), math.sin(a) * (R - 0.7), 5.0)), 0.6, 4), m @ T(0, 0, gal), reg)\n"
     "    place(el, \"paint_navy\", hoop(R - 0.7, 0.6, sides=4, n=16), m @ T(0, 0, gal + 5.0) @ Rx(math.pi / 2), reg)\n"),
    # the lantern: a sill, 8 broad mullions, and a dark hood that overhangs the glass
    ("    for k in range(12):\n        a = (k + 0.5) / 12 * math.tau\n        place(el, \"paint_navy\", rod(Vector((math.cos(a) * (lr + 0.2), math.sin(a) * (lr + 0.2), 0.0)), Vector((math.cos(a) * (lr + 0.2), math.sin(a) * (lr + 0.2), lh)), 0.45, 4), m @ T(0, 0, lan0), reg)\n"
     "    place(el, \"paint_navy\", disc(lr + 1.3, 1.6, 12), m @ T(0, 0, lan0 + lh), reg)\n",
     "    for k in range(8):\n        a = (k + 0.5) / 8 * math.tau\n        place(el, \"paint_navy\", bbox((1.9, 1.2, lh), 0.0), m @ T(0, 0, lan0) @ Rz(a) @ T(0, -(lr + 0.1), 0), reg)\n"
     "    place(el, \"paint_navy\", disc(lr + 1.5, 2.2, 12), m @ T(0, 0, lan0 - 0.2), reg)\n"
     "    place(el, \"paint_navy\", cone(lr + 3.0, 3.0, 12, r2=lr + 1.4), m @ T(0, 0, lan0 + lh - 1.2), reg)\n"),
]


def _scour(c):
    """The red bands: richest on the sheltered side and under the gallery, wind-scoured pale at the exposed edges."""
    m, z0, gal, nb = AP_LH
    lx, ly, lz = _local(m.inverted(), c["x"], c["y"], c["z"])
    band = (lz - z0) / ((gal - z0) / nb)
    f = band - np.floor(band)
    edge = np.maximum(1.0 - P.smoothstep(0.0, 0.2, f), P.smoothstep(0.84, 1.0, f))
    ang = np.arctan2(ly, lx)
    windward = np.clip(np.cos(ang - 2.5), 0, 1) ** 1.5  # the weather side (away from the arena, toward the open bay)
    n = P.fbm3(lx * 0.35, ly * 0.35, lz * 0.5, 7, 3)
    worn = np.clip(edge * windward * P.smoothstep(0.42, 0.62, n) * 1.2, 0, 0.75)
    col = P.mix(c["col"], np.array(srgb(226, 190, 176)), worn)
    rich = (1.0 - windward) * 0.14 + P.smoothstep(gal - 26.0, gal - 6.0, lz) * 0.12
    return col * (1.0 - rich[..., None] * np.array([0.25, 1.0, 1.0]))


def build_lighthouse():
    global lighthouse_isle
    if AFTER:
        import inspect  # noqa: F401
        a = AP_SRC.index("\ndef lighthouse_isle():")
        b = AP_SRC.index("\n# ---", a + 10)
        fn = AP_SRC[a:b]
        for old, new in LH_PATCH:
            assert fn.count(old) == 1, "harbour.py lighthouse_isle() changed: " + old[:70]
            fn = fn.replace(old, new)
        exec(compile(fn.replace("def lighthouse_isle():", "def lighthouse_isle_v2():"), AP_PATH, "exec"), globals())  # noqa: S102
        lighthouse_isle_v2()
        DETAILS.append(("Lighthouse", lambda c: _scour(c) if c["key"] == "paint_red" else c["col"]))
    else:
        lighthouse_isle()
    base = W(0.0, -640.0, 46.0)
    lamp = W(0.0, -640.0, LAMP_Y)
    VIEW.update(focus=Vector((lamp.x, lamp.y, 250.0)), crop="_Town_",
                close=(lamp + Vector((70.0, -120.0, -52.0)), lamp + Vector((0, 0, -8.0)), 50),
                whole=(base + Vector((330.0, -560.0, 200.0)), base + Vector((0, 0, 190.0)), 35))


# ====================================================================================== run, paint, shoot
def main():
    C.reset()
    C.sky_and_sun(225, 38)
    os.makedirs(TEX, exist_ok=True)
    {"mill": build_mill, "derrick": build_derrick, "lighthouse": build_lighthouse}[HERO]()
    flush(NAME)
    # the preview sun: from the arena's side of the landmark, 35 degrees round and 42 up, so the faces players see
    # are lit (in the game the sun of Maps 1 and 2 stands on the lobby's side too)
    toward = Vector((-VIEW["focus"].x, -VIEW["focus"].y, 0.0)).normalized()
    toward = Matrix.Rotation(math.radians(35.0), 3, "Z") @ toward
    sun_from = (toward * math.cos(math.radians(42.0)) + Vector((0, 0, math.sin(math.radians(42.0))))).normalized()
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.rotation_euler = sun_from.to_track_quat("Z", "Y").to_euler()
    import addon_utils

    addon_utils.enable("cycles", default_set=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.bake.target = "IMAGE_TEXTURES"
    if scene.world:
        scene.world.light_settings.distance = 3.0
    stats = {}
    for _asset, _key, obj in REGISTRY:
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        big = max(obj.dimensions)
        px = 128 if FAST else (256 if tris < 600 and big < 60 else (512 if tris < 4000 and big < 200 else 1024))
        co = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        if math.hypot(sum(c.x for c in co) / 8, sum(c.y for c in co) / 8) > FAR_TEX:
            px = min(px, 512)
        (bake_paint_v2 if AFTER else K["bake_paint"])(obj, px)
        stats[obj.name] = {"tris": tris, "px": px}
        print(f"PAINTED {obj.name}: {tris} tris, {px}px", flush=True)
    tag = "after" if AFTER else "before"
    json.dump(stats, open(os.path.join(OUT, f"{HERO}_{tag}_stats.json"), "w", encoding="utf-8"), indent=1)
    scene.cycles.samples = 48
    try:
        scene.cycles.use_denoising = True
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    # the player's view: the middle of the floor, head height, the game's 70-degree field of view, a 1080p frame,
    # cropped round the landmark
    cam = C.camera("Player", (0.0, 0.0, 5.5), tuple(VIEW["focus"]), 28)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(70.0)
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    bpy.context.view_layer.update()
    us, vs = [], []
    for _a, _k, obj in REGISTRY:
        if VIEW["crop"] in obj.name:
            for c in obj.bound_box:
                p = world_to_camera_view(scene, cam, obj.matrix_world @ Vector(c))
                us.append(p.x)
                vs.append(p.y)
    pad = 0.02
    scene.render.use_border = True
    scene.render.use_crop_to_border = True
    scene.render.border_min_x, scene.render.border_max_x = max(0.0, min(us) - pad), min(1.0, max(us) + pad)
    scene.render.border_min_y, scene.render.border_max_y = max(0.0, min(vs) - pad), min(1.0, max(vs) + pad)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, f"{HERO}_{tag}_player.png")
    bpy.ops.render.render(write_still=True)
    scene.render.use_border = False
    scene.render.use_crop_to_border = False
    for name, res in (("close", (1100, 900)), ("whole", (900, 1100))):
        eye, look, lens = VIEW[name]
        cam = C.camera(name, tuple(eye), tuple(look), lens)
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, f"{HERO}_{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{HERO}_{tag}.blend"))
    print("AP DONE", HERO, tag, "TRIANGLES", sum(s["tris"] for s in stats.values()), "MESHES", len(stats), flush=True)


main()
