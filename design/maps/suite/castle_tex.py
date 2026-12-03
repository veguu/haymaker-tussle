"""MAP 4's SHARP PAINT, LAID ON (map4-6, 2026-12-02): every mesh of the painted map gets castle_sheets.py's repeating sheets at real
size instead of one baked picture stretched over it. Run by castle_bake.py's `sharp` (after loading the parts, before castle_push.py).

THE RULES IT KEEPS (Roblox docs, vault "UV Unwrapping"): one UV map, EVERY UV INSIDE 0 TO 1 (no wrapping is relied on), overlap allowed,
one material a mesh. So a face bigger than a sheet is CUT where the sheet repeats (clip()), and a piece that fits is slid (by whole
courses, so the rows still line up) until it lies inside one sheet. Pieces that MOVE (movers.json) are never cut, only squeezed, because
castle_life.py finds them by the middles of their faces.

THE SOFT SHADE the bake had (dark under cornices and in corners, lighter tops) is in the vertex colours ("Shade", multiplied over the
sheet). NOT PROVEN IN THE GAME YET: that a MeshPart's vertex colours multiply its TextureID (the kit's own measurement says they
tint; check with an EditableMesh before the upload). Without them the map is the same, a little flatter.
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import castle_sheets  # noqa: E402

SHEETS = castle_sheets.SHEETS
KEY = {k.split("_")[-1].capitalize(): k for k in SHEETS}  # Map_Castle_Wall_Honey_Keep -> "Honey" -> stone_honey
STEP = {"stone": 8.0, "statue": 16.0, "roof": 8.0}  # slide up a piece only by whole courses
STANDS = {"RoyalStand": 270.0, "GreatStand": 270.0, "OldStand": 270.0, "FallenStand": 270.0, "Arena": 181.0}  # swept round the middle: the radius their stones run along
MATS = {}


def material(key, folder):
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("M4_" + key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.95 if not key.startswith("metal") else 0.7
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(folder, key + ".png"), check_existing=True)
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Shade"
    x = nt.nodes.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs["Factor"].default_value = 1.0
    nt.links.new(t.outputs["Color"], x.inputs["A"])
    nt.links.new(a.outputs["Color"], x.inputs["B"])
    nt.links.new(x.outputs["Result"], b.inputs["Base Color"])
    MATS[key] = m
    return m


def parts_of(tri, nv):
    """Which loose part each triangle is in."""
    up = np.arange(nv)

    def f(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for a, b, c in tri:
        ra, rb, rc = f(a), f(b), f(c)
        up[rb] = ra
        up[rc] = f(ra)
    return np.array([f(a) for a, _b, _c in tri])


def clip(poly, k, at, keep_low):
    """A polygon of (position 3, s, t) rows cut at coordinate k = at; the low or the high side."""
    out = []
    n = len(poly)
    sg = 1.0 if keep_low else -1.0
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp, dq = sg * (at - p[k]), sg * (at - q[k])
        if dp >= -1e-6:
            out.append(p)
        if (dp > 1e-6 and dq < -1e-6) or (dp < -1e-6 and dq > 1e-6):
            out.append(p + (q - p) * (dp / (dp - dq)))
    return out


def coords(key, reg, P, N, part):
    """Studs across (s) and up (t) a surface, for every corner: P (n, 3, 3), N (n, 3)."""
    n = len(P)
    s, t = np.zeros((n, 3)), np.zeros((n, 3))
    flat = np.abs(N[:, 2]) > (0.94 if key in ("stone_slate", "stone_tile", "stone_shingle", "leaf_thatch") else 0.72)
    h = np.maximum(np.hypot(N[:, 0], N[:, 1]), 1e-6)
    ax, ay = -N[:, 1] / h, N[:, 0] / h  # level, along the face
    s[:] = P[..., 0] * ax[:, None] + P[..., 1] * ay[:, None]
    t[:] = P[..., 2] / np.maximum(h, 0.25)[:, None]  # up the slope: rows meet from face to face at one height
    if key in ("bark_timber", "bark_dark"):  # along each timber's own length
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
    if reg in STANDS:
        R = STANDS[reg]
        r = np.hypot(P[..., 0], P[..., 1])
        th = np.arctan2(P[..., 1], P[..., 0])
        c = P.mean(1)
        rad = np.abs(N[:, 0] * c[:, 0] + N[:, 1] * c[:, 1]) / np.maximum(np.hypot(c[:, 0], c[:, 1]), 1e-6)
        curved = (rad > 0.9 * h) & ~flat
        s = np.where(curved[:, None], th * R, s)
        top = flat
        s = np.where(top[:, None], th * R, s)
        t = np.where(top[:, None], r, t)
        return s, t
    s = np.where(flat[:, None], P[..., 0], s)
    t = np.where(flat[:, None], P[..., 1], t)
    return s, t


def seat_rows(P, N):
    """The seats' own sheet: a riser fills its lower half from foot to nose, a tread its upper half from nose to the next riser."""
    r, z = np.hypot(P[..., 0], P[..., 1]), P[..., 2]
    s = np.arctan2(P[..., 1], P[..., 0]) * 270.0
    flat = np.abs(N[:, 2]) > 0.6
    v = np.where(flat[:, None], r, z)
    # a riser or a tread is one quad high: its two triangles share the same lowest and highest row, so each can use its own
    lo, hi = v.min(1, keepdims=True), v.max(1, keepdims=True)
    q = (v - lo) / np.maximum(hi - lo, 1e-6)
    return s, np.where(flat[:, None], 0.5 + 0.5 * q, 0.5 * q)


def movers(nm, REC):
    c = [p for r in REC for p in r["faces"].get(nm, ())]
    if not c:
        return None
    kd = KDTree(len(c))
    for i, p in enumerate(c):
        kd.insert(p, i)
    kd.balance()
    return kd


RAYS = []
for _i in range(14):
    _z = 0.22 + 0.76 * ((_i * 0.618) % 1.0)
    _a = _i * 2.39996
    _q = math.sqrt(1 - _z * _z)
    RAYS.append((math.cos(_a) * _q, math.sin(_a) * _q, _z))


def shade(P, N, bvh, seen, reach=26.0):
    """Open sky round a corner, 0 (shut in) to 1, remembered by place and direction."""
    out = np.ones((len(P), 3))
    for i in range(len(P)):
        n = Vector(N[i])
        c = P[i].mean(0)
        u = n.orthogonal().normalized()
        w = n.cross(u)
        for j in range(3):
            k = (tuple(np.round(P[i, j] * 2).astype(int)), tuple(np.round(N[i] * 4).astype(int)))
            v = seen.get(k)
            if v is None:
                o = Vector(P[i, j] * 0.985 + c * 0.015) + n * 0.35
                hit = 0.0
                for x, y, z in RAYS:
                    d = bvh.ray_cast(o, u * x + w * y + n * z, reach)[3]
                    if d is not None:
                        hit += 1.0 - d / reach * 0.6
                v = 1.0 - hit / len(RAYS)
                seen[k] = v
            out[i, j] = v
    return out


def lay(o, reg, REC, folder, bvh, seen):
    """One mesh: sheets laid on, big faces cut, shade painted. Returns (triangles before, after) or None when it keeps its bake."""
    nm = o.name.split(".")[0]
    q = nm.split("_")
    key = KEY.get(q[3]) if len(q) > 3 else None
    if key is None:
        return None
    px, W, H = SHEETS[key]
    me = o.data
    nf = len(me.polygons)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = np.empty(3 * nf, np.int64)
    me.loops.foreach_get("vertex_index", tri)
    tri = tri.reshape(-1, 3)
    P = co[tri]
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ln = np.linalg.norm(N, axis=1)
    ok = ln > 1e-9
    P, tri, N = P[ok], tri[ok], N[ok] / ln[ok][:, None]
    part = parts_of(tri, len(co))
    if key == "stone_seat":
        s, t = seat_rows(P, N)
        t = t * H * 0.998 + H * 0.001
    else:
        s, t = coords(key, reg, P, N, part)
    kd = movers(nm, REC)
    moves = np.zeros(len(P), bool)
    if kd is not None:
        for i, c in enumerate(P.mean(1)):
            moves[i] = kd.find(Vector(c))[2] < 0.03
    st = 16.0 if key == "stone_statue" else 8.0 if key.startswith("stone_") and key not in ("stone_crag", "stone_deep", "stone_soot") or key == "leaf_thatch" else 0.0
    # slide (or, for what moves, squeeze) every piece's every side into one sheet; what is too big is cut
    side = np.round(N * 3).astype(int)
    grp = {}
    for i in range(len(P)):
        grp.setdefault((part[i], moves[i], *side[i]), []).append(i)
    cut = np.zeros(len(P), bool)
    for g in grp.values():
        g = np.array(g)
        for c, S, step in ((s, W, 0.0), (t, H, st)):
            if key == "stone_seat" and c is t:
                continue
            lo, hi = c[g].min(), c[g].max()
            L = hi - lo
            if moves[g[0]] and L > S * 0.998:
                c[g] = (c[g] - lo) / L * S * 0.998 + S * 0.001
                continue
            room = S - L
            r = lo % S
            if r + L <= S:
                c[g] -= math.floor(lo / S) * S
            elif room > step + 0.01:
                base = lo % step if step else 0.0
                at = base + (math.floor((room - base) / step) * step if step else room * 0.5)
                if 0.0 <= at <= room:
                    c[g] += at - lo
                else:
                    cut[g] = True
            elif moves[g[0]]:
                c[g] = (c[g] - lo) / max(L, 1e-6) * min(L, S * 0.998) + S * 0.001
            else:
                cut[g] = True
    OP, OS, ON = [P[~cut]], [np.stack([s[~cut], t[~cut]], -1)], [N[~cut]]
    for i in np.where(cut)[0]:
        polys = [[np.array([*P[i, j], s[i, j], t[i, j]]) for j in range(3)]]
        for k, S in ((3, W), (4, H)):
            nxt = []
            for pl in polys:
                a, b = min(v[k] for v in pl), max(v[k] for v in pl)
                at = math.floor(a / S + 1e-6) * S
                while at < b - 1e-6:
                    q = clip(clip(pl, k, at, False), k, at + S, True)
                    if len(q) >= 3:
                        q = [v.copy() for v in q]
                        for v in q:
                            v[k] -= at
                        nxt.append(q)
                    at += S
            polys = nxt
        for pl in polys:
            for j in range(1, len(pl) - 1):
                tr = np.array([pl[0], pl[j], pl[j + 1]])
                if np.linalg.norm(np.cross(tr[1, :3] - tr[0, :3], tr[2, :3] - tr[0, :3])) > 1e-5:
                    OP.append(tr[None, :, :3]), OS.append(tr[None, :, 3:]), ON.append(N[i][None])
    P2, S2, N2 = np.concatenate(OP), np.concatenate(OS), np.concatenate(ON)
    uv = np.clip(S2 / np.array([W, H]), 0.0, 1.0)
    # the shade: shut-in corners darker and a little violet, undersides darker, tops a touch warmer
    A = shade(P2, N2, bvh, seen)
    A = np.clip((A - 0.25) / 0.72, 0, 1)
    k = 0.74 + 0.28 * A  # (0.5 + 0.5 A made the whole map darker and greyer than the look the owner approved)
    k = k * (1.0 - 0.1 * np.clip(-N2[:, 2], 0, 1))[:, None]
    if key.startswith(("skin", "cloth")):
        k = 0.6 * k + 0.4
    rgb = np.stack([k, k ** 1.06, k ** 0.94], -1)
    if key.startswith("leaf_oak") or key in ("leaf_ivy", "leaf_yew"):
        rgb *= (0.86 + 0.2 * np.clip(N2[:, 2] * 0.5 + 0.5, 0, 1))[:, None, None]
    n2 = len(P2)
    m2 = bpy.data.meshes.new(nm)
    flat = np.round(P2.reshape(-1, 3), 4)
    uq, inv = np.unique(flat, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    F = inv.reshape(-1, 3)
    good = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])  # corners that fell together, and doubles: a mesh with them hangs bmesh
    _u, first = np.unique(np.sort(F, axis=1), axis=0, return_index=True)
    one = np.zeros(len(F), bool)
    one[first] = True
    good &= one
    F, uv, rgb = F[good], uv[good], rgb[good]
    n2 = len(F)
    m2.from_pydata([tuple(v) for v in uq], [], [tuple(int(x) for x in f) for f in F])
    if len(m2.polygons) != n2 or m2.validate():
        raise RuntimeError("a broken mesh: " + nm)
    m2.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.reshape(-1).astype(np.float32))
    ca = m2.color_attributes.new("Shade", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color_srgb", np.concatenate([rgb.reshape(-1, 3), np.ones((n2 * 3, 1))], 1).clip(0, 1).reshape(-1).astype(np.float32))
    m2.materials.append(material(key, folder))
    old = o.data
    o.data = m2
    if old.users == 0:
        bpy.data.meshes.remove(old)
    m2.name = nm
    return nf, n2


def apply(objs, reg, folder, REC):
    """All meshes of one part (before they are pushed out). reg is their region when they share one, else read from each name."""
    bvh_v, bvh_f, n = [], [], 0
    for o in objs:
        bvh_v += [v.co[:] for v in o.data.vertices]
        bvh_f += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
        n = len(bvh_v)
    bvh = BVHTree.FromPolygons(bvh_v, bvh_f)
    seen, a, b = {}, 0, 0
    for o in objs:
        r = o.name.split(".")[0].split("_")
        got = lay(o, r[4] if len(r) > 4 else reg, REC, folder, bvh, seen)
        if got:
            a, b = a + got[0], b + got[1]
    print("SHARP", reg, "triangles", a, "->", b, flush=True)
    return a, b


def records():
    return json.load(open(os.path.join(HERE, "..", "out", "suite", "castle_r3_movers", "movers.json"), encoding="utf-8"))
