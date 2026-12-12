"""THE QUARRY's SHARP PAINT, LAID ON (M3, 2026-12-09): castle_tex.py's method (read its docstring) with this map's own sheets
(quarry_sheets.py), harbour_tex.py's way. castle_tex.py and harbour_tex.py are not changed: their tables are swapped here.

    blender -b <dry .blend> -P quarry_tex.py -- <sheets folder> <out .blend> [--only=Giant,Tree]

Works on any quarry.py build, `--dry` and `--next` too (the sheets need no bake). Meshes named Map_Quarry_<Element>_<Material>_<Region>.
The fighting floor is left alone (its paint is his A, the metal plates, M3), and so is the Great Derrick (its art-pass paint, approved).
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_tex as CT  # noqa: E402
import quarry_sheets as QS  # noqa: E402

KEY = {  # material (the key's last word, capitalised) -> sheet
    "Rock": "stone_rock", "Deep": "stone_deep", "Top": "stone_top", "Blue": "stone_blue", "Cut": "stone_cut", "Wall": "stone_wall",
    "Slate": "stone_slate", "Plaster": "plaster", "Lime": "plaster_lime", "Honey": "stone_honey", "Rose": "stone_rose", "Tan": "stone_tan",
    "Umber": "stone_umber", "Chalk": "stone_chalk", "Carved": "stone_carved", "Carvedrose": "stone_carvedrose", "Mossolive": "leaf_mossolive", "Mossgold": "leaf_mossgold", "Mossdark": "leaf_mossdark",
    "Olive": "leaf_olive", "Ivy": "leaf_ivy", "Canopy": "leaf_canopy", "Cypress": "leaf_cypress", "Land": "leaf_land", "Wild": "leaf_wild",
    "Crane": "bark_crane", "Plank": "bark_plank", "Timber": "bark_timber", "Door": "bark_door", "Birch": "bark_birch", "Oak": "bark_oak",
    "Rope": "cloth_rope", "Canvas": "cloth_canvas", "Red": "cloth_red", "Ochre": "cloth_ochre", "Faded": "paint_faded", "Kiln": "brick_kiln",
    "Soil": "soil", "Lake": "water_lake", "Stream": "water_stream", "Fall": "water_fall", "Mist": "water_mist", "Pond": "water_lake",
    "Lantern": "glow_lantern", "Crystal": "glow_crystal", "Amethyst": "glow_amethyst",
}
PLACE = {("Birch", "Trees"): "bark_birch"}  # (material, element-or-island) -> sheet, where it makes it another thing (none needed yet)
CT.SHEETS = QS.SHEETS
CT.STANDS = {}
ALONG = ("bark_crane", "bark_plank", "bark_timber", "bark_door", "bark_birch", "bark_oak", "cloth_rope")  # the grain follows each timber
ROUND = ("stone_rock", "stone_deep", "stone_top", "stone_blue", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark", "leaf_olive", "leaf_ivy",
         "leaf_canopy", "leaf_cypress", "leaf_land", "leaf_wild", "soil")


def coords(key, reg, P, N, part):
    """harbour_tex.coords with this map's lists."""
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
    flat = np.abs(N[:, 2]) > (0.94 if key == "stone_slate" else 0.72)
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
    m.name = "Q3_" + key
    if key.startswith("glow_") or key.startswith("water_"):  # lit things glow in the preview as they will (neon) in the game
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        t = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.9 if key.startswith("glow_") else 0.25
    return m


CT.material = material


def region(nm):
    q = nm.split(".")[0].split("_")
    r = q[4] if len(q) > 4 else ""
    return "Far" if r.startswith("Far") else r


class Keys(dict):
    """castle_tex.lay() asks KEY.get(material): the answer here also knows the island."""

    isle = ""

    def get(self, k, d=None):
        return PLACE.get((k, self.isle)) or KEY.get(k, d)


CT.KEY = Keys()
FAR = {k: (px, w * 2, h * 2) if k in ("stone_rock", "stone_deep", "stone_top", "leaf_mossolive", "leaf_mossgold", "leaf_mossdark") else (px, w, h) for k, (px, w, h) in QS.SHEETS.items()}


def lift(o, keep=0.7):
    """castle_tex's corner shade, a little lighter (the old quarry is a sunny map; tuned with the colour match)."""
    ca = o.data.color_attributes.get("Shade")
    if ca is None:
        return
    v = np.empty(len(ca.data) * 4, np.float32)
    ca.data.foreach_get("color_srgb", v)
    v = v.reshape(-1, 4)
    v[:, :3] = 1.0 - (1.0 - v[:, :3]) * keep
    ca.data.foreach_set("color_srgb", v.reshape(-1))


def apply(objs, folder, records=()):
    """Every mesh but the floor, region by region (the shade looks for corners only inside its own region)."""
    by = {}
    for o in objs:
        if "_Floor_" in o.name or region(o.name) == "Derrick":  # the floor is his A; the Great Derrick keeps its approved art-pass paint
            continue  # (iron and polish tints in its own pictures, artpass-5): in the game it is moved and turned as it is
        by.setdefault(region(o.name), []).append(o)
    a = b = 0
    for r in sorted(by):
        CT.KEY.isle = r
        CT.SHEETS = FAR if r == "Far" else QS.SHEETS
        x, y = CT.apply(by[r], r, folder, records)
        for o in by[r]:
            lift(o)
        a, b = a + x, b + y
    return a, b


if __name__ == "__main__" and "--" in sys.argv:
    q = sys.argv[sys.argv.index("--") + 1:]
    only = next((x[7:].split(",") for x in q if x.startswith("--only=")), None)
    folder, out = os.path.abspath(q[0]), os.path.abspath(q[1])
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Map_") and (not only or region(o.name) in only)]
    missing = sorted({o.name.split(".")[0].split("_")[3] for o in obs if "_Floor_" not in o.name and len(o.name.split("_")) > 3} - set(KEY))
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
