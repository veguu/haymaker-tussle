"""THE GRASS MAP's SHARP PAINT, LAID ON (M4, 2026-12-11): castle_tex.py's method (read its docstring) with this map's own sheets
(meadow_sheets.py), quarry_tex.py's way. castle_tex.py, harbour_tex.py and quarry_tex.py are not changed: their tables are swapped here.

    blender -b <dry .blend> -P meadow_tex.py -- <sheets folder> <out .blend> [--only=Barn,Kites]

Works on any meadow.py build, `--dry` and `--next` too (the sheets need no bake). Meshes named Map_Meadow_<Element>_<Material>_<Region>.
LEFT ALONE (they keep what the place has): the fighting floor with its flowers, pond and dirt paths (the approved cut floor, artpass-7),
the arena's turf lip and its soil (artpass-3: already 8 to 14 pixels a stud), and THE MILL with its sails (the landmark's approved
art-pass paint, artpass-2: in the game it is moved as it is, like the quarry's derrick).
TWO MATERIALS SHARED A NAME in this map's builds ("Sage": sage plaster walls and sage paint on shutters; Blender named the second
mesh ".001"): here each is told by its colour and the paint's meshes are named "..._Sagepaint_..." (no game code names them).
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_tex as CT  # noqa: E402
import meadow_sheets as MS  # noqa: E402

KEY = {  # material (the mesh name's fourth word) -> sheet
    "Rock": "stone_rock", "Deep": "stone_deep", "Stone": "stone_rock", "Grass": "leaf_land", "Soil": "soil",
    "Bark": "bark", "Tree": "leaf_tree", "Treedeep": "leaf_treedeep", "Treegold": "leaf_treegold", "Leaf": "leaf_hedge",
    "Timber": "bark_timber", "Walnut": "ap_walnut", "Door": "bark_door", "Thatch": "bark_thatch", "Moss": "bark_moss",
    "Slate": "stone_slate", "Wall": "stone_wall", "Plaster": "plaster", "Sand": "plaster_sand", "Sage": "plaster_sage",
    "Sagepaint": "paint_sage", "White": "plaster_white", "Barnred": "paint_barnred",
    "Coral": "cloth_coral", "Gold": "cloth_gold", "Teal": "cloth_teal", "Cream": "cloth_cream", "Red": "cloth_red", "Sky": "cloth_sky",
    "Violet": "cloth_violet",
    "Wheat": "crop_wheat", "Green": "crop_green", "Furrow": "crop_furrow", "Hay": "crop_hay", "Bales": "crop_hay",
    "Sunflower": "crop_sunflower", "Seed": "crop_seed", "Menhir": "stone_menhir", "Fall": "water_fall",
}
PLACE = {("Grass", "Far"): "leaf_far", ("Sage", "Crops"): "crop_sage"}  # (material, region or element) -> sheet
LEFT = ("Floor", "FloorFlowers", "Pond", "Path", "Lip", "Soil", "WindmillSails")  # elements that keep the place's paint (the mill's tower is
# painted here ONLY for its low-graphics copy, Map_Meadow_Backdrop_Mill: meadow_sharp_game.py; the real mill keeps its art-pass meshes)
CT.SHEETS = MS.SHEETS
CT.STANDS = {}
ALONG = ("bark", "bark_timber", "ap_walnut", "bark_door")  # the grain follows each timber
ROUND = ("stone_rock", "stone_deep", "stone_menhir", "leaf_land", "leaf_far", "leaf_tree", "leaf_treedeep", "leaf_treegold", "leaf_hedge",
         "soil", "crop_wheat", "crop_green", "crop_sage", "crop_furrow", "crop_hay", "crop_sunflower", "crop_seed")


def coords(key, reg, P, N, part):
    """quarry_tex.coords with this map's lists."""
    n = len(P)
    s, t = np.zeros((n, 3)), np.zeros((n, 3))
    if key in ALONG:
        for q in np.unique(part):
            m = part == q
            V = P[m].reshape(-1, 3)
            c = V.mean(0)
            _u, _w, vt = np.linalg.svd(V - c, full_matrices=False)
            L = vt[0]
            a = np.cross(N[m], L)
            ln = np.linalg.norm(a, axis=1)
            end = ln < 0.3
            a = np.where(end[:, None], vt[1], a / np.maximum(ln, 1e-6)[:, None])
            s[m] = ((P[m] - c) * a[:, None, :]).sum(-1)
            t[m] = np.where(end[:, None], ((P[m] - c) @ vt[2]), (P[m] - c) @ L)
        return s, t
    flat = np.abs(N[:, 2]) > (0.94 if key in ("stone_slate", "bark_thatch", "bark_moss") else 0.72)
    h = np.maximum(np.hypot(N[:, 0], N[:, 1]), 1e-6)
    ax, ay = -N[:, 1] / h, N[:, 0] / h
    if key in ROUND:
        a = np.round(np.arctan2(ay, ax) / (np.pi / 8)) * (np.pi / 8)
        ax, ay = np.cos(a), np.sin(a)
    s[:] = P[..., 0] * ax[:, None] + P[..., 1] * ay[:, None]
    t[:] = P[..., 2] / np.maximum(h, 0.25)[:, None]
    s = np.where(flat[:, None], P[..., 0], s)
    t = np.where(flat[:, None], P[..., 1], t)
    return s, t


CT.coords = coords
_mat = CT.material


def material(key, folder):
    m = _mat(key, folder)
    m.name = "M1_" + key
    return m


CT.material = material


def element(nm):
    q = nm.split(".")[0].split("_")
    return q[2] if len(q) > 2 else ""


def region(nm):
    q = nm.split(".")[0].split("_")
    r = q[4] if len(q) > 4 else ""
    return "Far" if r.startswith("Far") else r


class Keys(dict):
    """castle_tex.lay() asks KEY.get(material): the answer here also knows the region and the element."""

    isle = ""
    elem = ""

    def get(self, k, d=None):
        return PLACE.get((k, self.isle)) or PLACE.get((k, self.elem)) or KEY.get(k, d)


CT.KEY = Keys()
FAR = {k: (px, w * 2, h * 2) if k in ("stone_rock", "stone_deep", "leaf_far", "leaf_land") else (px, w, h) for k, (px, w, h) in MS.SHEETS.items()}


def name_by_colour(objs):
    """The sage paint's meshes get their own word (see the docstring): told from the sage plaster by the build's flat colour."""
    paint = np.array([110, 156, 128]) / 255.0
    plast = np.array([214, 226, 200]) / 255.0
    n = 0
    for o in objs:
        q = o.name.split(".")[0].split("_")
        if len(q) > 3 and q[3] == "Sage" and q[2] in ("Village", "FarHouse", "Farm", "Barn"):
            c = np.array(o.color[:3])
            if np.abs(c - paint).sum() < np.abs(c - plast).sum():
                q[3] = "Sagepaint"
                o.name = "_".join(q)
                n += 1
            elif "." in o.name:
                o.name = "_".join(q)
    return n


def lift(o, keep=0.7):
    """castle_tex's corner shade, a little lighter (a sunny map; quarry_tex's number until the colours are matched in the game)."""
    ca = o.data.color_attributes.get("Shade")
    if ca is None:
        return
    v = np.empty(len(ca.data) * 4, np.float32)
    ca.data.foreach_get("color_srgb", v)
    v = v.reshape(-1, 4)
    v[:, :3] = 1.0 - (1.0 - v[:, :3]) * keep
    ca.data.foreach_set("color_srgb", v.reshape(-1))


def apply(objs, folder, records=()):
    """Every mesh this pass paints, region by region and element by element (the shade looks for corners inside its own group)."""
    by = {}
    for o in objs:
        if element(o.name) in LEFT:
            continue
        by.setdefault((region(o.name), element(o.name) if element(o.name) == "Crops" else ""), []).append(o)
    a = b = 0
    for r, el in sorted(by):
        CT.KEY.isle, CT.KEY.elem = r, el
        CT.SHEETS = FAR if r == "Far" else MS.SHEETS
        x, y = CT.apply(by[(r, el)], r, folder, records)
        for o in by[(r, el)]:
            lift(o)
        a, b = a + x, b + y
    return a, b


if __name__ == "__main__" and "--" in sys.argv:
    q = sys.argv[sys.argv.index("--") + 1:]
    only = next((x[7:].split(",") for x in q if x.startswith("--only=")), None)
    folder, out = os.path.abspath(q[0]), os.path.abspath(q[1])
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_") and (not only or region(o.name) in only)]
    print("SAGE PAINT MESHES NAMED", name_by_colour(obs), flush=True)
    missing = sorted({o.name.split(".")[0].split("_")[3] for o in obs if element(o.name) not in LEFT and len(o.name.split("_")) > 3} - set(KEY))
    if missing:
        print("NO SHEET FOR", missing, flush=True)
    for o in obs:  # triangles only
        if any(len(p.vertices) != 3 for p in o.data.polygons):
            import bmesh

            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
            bm.to_mesh(o.data)
            bm.free()
    a, b = apply(obs, folder)
    print("SHARP TOTAL", a, "->", b, "(+%.0f%%)" % (100.0 * (b - a) / max(1, a)), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
