"""THE SNOWY MAP's SHARP PAINT, LAID ON (sharp-3, 2026-12-02): castle_tex.py's method (read its docstring) with this map's own sheets
(harbour_sheets.py). castle_tex.py itself is not changed: its tables are swapped here.

    blender -b <dry .blend> -P harbour_tex.py -- <sheets folder> <out .blend> [--only=Town,Fair]

Works on any harbour.py build, `--dry` too (the sheets need no bake). Meshes named Map_Harbour_<Element>_<Material>_<Region>. The
fighting floor is left alone (its paint is approved). Which sheet a material gets can depend on the island: a house wall is boards,
the lighthouse's painted tower is coursed brick, the ice-breaker's hull is plate.
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_tex as CT  # noqa: E402
import harbour_sheets as HS  # noqa: E402

KEY = {  # material -> sheet
    "Top": "snow_top", "Path": "snow_path", "Icicle": "ice_icicle", "Granite": "rock_granite", "Deep": "rock_deep", "Soil": "soil",
    "Wall": "stone_wall", "Slate": "stone_slate", "Red": "board_red", "Teal": "board_teal", "Mustard": "board_mustard", "Navy": "paint_navy",
    "White": "paint_white", "Lit": "glass_lit", "Door": "wood_door", "Plank": "wood_plank", "Bark": "wood_bark", "Pine": "leaf_pine",
    "Sheet": "ice_sheet", "Dark": "ice_dark", "Fish": "paint_fish", "Log": "wood_log", "Tar": "wood_tar", "Brick": "brick_red",
    "Ochre": "board_ochre", "Carrot": "paint_carrot", "Berg": "ice_berg", "Sail": "paint_sail", "Bone": "paint_bone", "Spring": "ice_spring",
}
PLACE = {  # (material, island) -> sheet, where the island makes it another thing
    ("Red", "Lighthouse"): "brick_tower", ("White", "Lighthouse"): "brick_white", ("Red", "Breaker"): "plate_red", ("Navy", "Quay"): "board_navy", ("Navy", "Town"): "board_navy", ("Navy", "Camp"): "board_navy",
    ("Red", "Fair"): "paint_red", ("Teal", "Fair"): "paint_teal", ("Mustard", "Fair"): "paint_mustard", ("Mustard", "Breaker"): "paint_mustard", ("Mustard", "Iceberg"): "paint_mustard",
    ("Red", "FloeNW"): "paint_red", ("Teal", "Bear"): "paint_teal", ("Red", "Bear"): "paint_red", ("Red", "Snowmen"): "paint_red", ("Teal", "Snowmen"): "paint_teal", ("Mustard", "Snowmen"): "paint_mustard",
}
CT.SHEETS = HS.SHEETS
CT.STANDS = {}
ALONG = ("wood_bark", "wood_log", "wood_plank", "wood_door", "wood_tar")  # the grain follows each timber
ROUND = ("rock_granite", "rock_deep", "snow_top", "snow_path", "ice_berg", "ice_icicle", "ice_sheet", "ice_spring", "soil", "leaf_pine", "paint_bone")
BOARD = ("board_", "brick_", "stone_wall", "plate_")


def coords(key, reg, P, N, part):
    """Studs across (s) and up (t): castle_tex.py's rule, the timbers' own list, flat tops from above."""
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
    if key in ROUND:  # rounded bodies: the nearest of 16 headings, so a stone's neighbouring faces join up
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
    m.name = "M3_" + key
    if key == "glass_lit" and "--glow" in sys.argv:  # (in the game only the six new islands' lights are neon: harbour_sharp_game.py)
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        t = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.8
    return m


CT.material = material


def region(nm):
    q = nm.split(".")[0].split("_")
    r = q[4] if len(q) > 4 else ""
    return "Far" if r.startswith("Far") else r


SWING = ("Flag", "Hoist", "Cod", "Tipup", "Wheel", "WheelGlow", "Cabin", "BearBlock")  # harbour.py --game: its own meshes (m1, 2026-12-03: by name, so the
# fifteen new islands' flags Flag7 to Flag21 are cloth too; they had come out as boards), and the frost fair's wheel and cabins keep the fair's paint


def swing(isle):
    return isle.startswith(SWING) and isle.rstrip("0123456789") in SWING


class Keys(dict):
    """castle_tex.lay() asks KEY.get(material): the answer here also knows the island."""

    isle = ""

    def get(self, k, d=None):
        if swing(self.isle) and k in ("Red", "Teal", "Mustard", "Navy"):
            return "paint_" + k.lower()  # a flag, a hoist: cloth and iron, never boards
        return PLACE.get((k, self.isle)) or KEY.get(k, d)


CT.KEY = Keys()


# the far ring (1,088 studs out and more, under a screen pixel a stud): the same sheets twice as wide, so far fewer cuts
FAR = {k: (px, w * 2, h * 2) if k in ("snow_top", "rock_granite", "rock_deep", "soil", "leaf_pine") else (px, w, h) for k, (px, w, h) in HS.SHEETS.items()}


def lift(o, keep=0.62):
    """castle_tex's corner shade, lighter: the approved snowy map is brighter under its eaves than the castle (measured)."""
    ca = o.data.color_attributes.get("Shade")
    if ca is None:
        return
    v = np.empty(len(ca.data) * 4, np.float32)
    ca.data.foreach_get("color_srgb", v)
    v = v.reshape(-1, 4)
    v[:, :3] = 1.0 - (1.0 - v[:, :3]) * keep
    ca.data.foreach_set("color_srgb", v.reshape(-1))


def apply(objs, folder, records=()):
    """Every mesh but the floor, island by island (the shade looks for corners only inside its own island)."""
    by = {}
    for o in objs:
        if "_Floor_" in o.name or o.name.startswith("Map_Harbour_Arena"):
            continue
        by.setdefault(region(o.name), []).append(o)
    a = b = 0
    for r in sorted(by):
        CT.KEY.isle = r
        CT.SHEETS = FAR if r == "Far" else HS.SHEETS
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
    for o in obs:  # triangles only, and the mesh in world axes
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
