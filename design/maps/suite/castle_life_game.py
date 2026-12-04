"""MAP 4's LIFE, the GAME build (map4s-2, 2026-12-02): the moving map he approved in his Blender (castle_life.py, castle_dragon_loop.py,
dragon_king.py), as data for Core/LifeTracks, and the king's dragon as meshes.

    blender -b ../out/suite/castle_r3_sharp/castle.blend -P castle_life_game.py -- ../out/suite/castle_game
        -> tracks.json            every moving part's OWN KEYS (castle_life_luau.py writes Config/CastleLife from it), each rig's sphere, its
                                  top speed and its largest movement; the ribbons' ends; the smoke, spark and bird places
           export/castle_dragon.glb   the dragon as TWO SKINNED meshes, DragonBody (35 pieces) and DragonWings (10), a bone a piece (every
                                  vertex rides on one bone, so it looks as the 45 rigid pieces do), no pictures in it. Measured 2026-12-02
                                  (work/map4s-2/bench*.luau): 45 moved parts cost 270 microseconds a frame, 45 bones and their part 55
           sheets/dragon_body.png, dragon_wing2.png   its two pictures (dragon_wing2: the wing's skin and the bones and gold its pieces
                                  share on ONE picture, so a wing piece stays one part; seen at 280 studs and more)
           dragon_skin.bin + .json the same two meshes for a play test's preview (work/map4s-2/lab.py)

THE 328 MAP PARTS ARE ALREADY IN THE PLACE (castle_game.py cut them with the same castle_life.py): nothing is uploaded for them. They
are matched by name, and each one's frame is checked against castle_game's life.json here (must print 0 off).

A NODE is what Config/HarbourLife's are (harbour_life_luau.py's docstring), with two things more:
  a channel's `l`   its own loop in frames, when it repeats inside the 576 (a flag's 48): its keys run 0..l
  a rig's `v`, `m`  the fastest any corner of it goes (studs a second) and the farthest it gets from its middle pose (studs): the game
                    moves it as often as its pixels need (Core/LifeTracks.pace); `f` = the sphere round its root when it travels far
CHANNELS ARE SINES WHERE THE MOTION IS ONE (flags, banners, sails: exact and smoother than keys), else keys thinned to TOL.
CHANGES OF SIZE (Blender scales ten ribbons, two flames, one pair of eyes; the parts' own axes are the world's, so only a height can
change): the RIBBONS are Beams from the turning garland to each dancer's hand (no part moves for them), the FLAMES and the EYES keep
their meshes and change their height.
Axes: arena-local Roblox x, y, z = Blender x, z, -y. Frame 1 of Blender = u 0.
"""
import json
import math
import os
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
SUITE = os.path.join(HERE, "..", "out", "suite")
LOOP, FPS, TAU = 576, 24, math.tau
M3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
PIECE = {"A flags": "Flags", "B crowd": "Crowd", "C joust": "Joust", "D village": "Village", "E castle": "Gate", "F stands": "Stands", "G yards": "Yards"}
SHELF = 3.0


def rb(v):
    return [round(float(v[0]), 4), round(float(v[2]), 4), round(float(-v[1]), 4)]


def cf(m):
    """A rigid Blender matrix -> a Roblox CFrame [x, y, z, R00 .. R22]."""
    m = np.array(m, float)
    r = M3 @ (m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)) @ M3.T
    return rb(m[:3, 3]) + [round(float(r[i][j]), 6) for i in range(3) for j in range(3)]


# ------------------------------------------------------------------------------------------------------------- one channel
def rdp(v, tol):
    """The indices kept so that playing the values linearly is within tol everywhere."""
    keep = np.zeros(len(v), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(v) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        s = np.arange(a + 1, b)
        e = np.abs(v[s] - (v[a] + (v[b] - v[a]) * (s - a) / (b - a)))
        i = int(np.argmax(e))
        if e[i] > tol:
            keep[s[i]] = True
            stack += [(a, int(s[i])), (int(s[i]), b)]
    return np.nonzero(keep)[0]


STAT = defaultdict(int)


def encode(v, n, tol, slack=3.5):
    """v: n + 1 values (the last = the loop's end) -> a number, a sum of at most two sines, or keys."""
    v = np.asarray(v, float)
    if np.ptp(v) < tol * 0.5:
        STAT["still"] += 1
        return round(float(v[:-1].mean()), 5)
    if abs(v[-1] - v[0]) < 1e-6:
        x = v[:n]
        f = np.fft.rfft(x) / n
        order = [int(k) for k in np.argsort(-np.abs(f[1:]))[:2] + 1]
        u = np.arange(n)
        for ks in ([order[0]], order):
            y, s = np.full(n, f[0].real), []
            for k in ks:
                a, ph = 2 * abs(f[k]), math.atan2(f[k].imag, f[k].real) + math.pi / 2
                y = y + a * np.sin(TAU * k / n * u + ph)
                s.append([round(float(a), 5), round(TAU * k / n, 9), round(ph % TAU, 6)])
            if np.abs(y - x).max() < max(tol, min(slack * tol, 0.04 * np.ptp(x))):  # (keys every 3rd frame played linearly are up to 2% off their sine)
                STAT["sine"] += 1
                return {"b": round(float(f[0].real), 5), "s": s}
    ix = rdp(v, tol)
    STAT["keyed"] += 1
    STAT["keys"] += len(ix)
    out = {"k": [q for i in ix for q in (int(i), round(float(v[i]), 4))]}
    if n != LOOP:
        out["l"] = n
    return out


def channels(L, n, pre, far, loc_tol=0.02, rot_tol=0.004, slack=3.5, up=None):
    """Local matrices L[0..n-1] (rigid; scale apart) -> six channels relative to `pre`, the scale channels, the biggest error (studs, rad)."""
    inv = pre.inverted()
    P, E, S, last = [], [], [], None
    for m in L:
        p, q, s = (inv @ m).decompose()
        e = q.to_euler("XYZ", last) if last is not None else q.to_euler("XYZ")
        last = e
        P.append(p[:]), E.append(e[:]), S.append(s[:])
    P, E, S = np.array(P), np.array(E), np.array(S)
    E = np.unwrap(E, axis=0)
    # the loop's end: a place comes back; an angle that has gone round keeps going round
    ends = E[0] + np.round((2 * E[-1] - E[-2] - E[0]) / TAU) * TAU
    E, P, S = np.vstack([E, ends]), np.vstack([P, P[0]]), np.vstack([S, S[0]])
    lt, rt = loc_tol + 0.0002 * far, rot_tol + 0.000006 * far
    if up:  # the cheering: two sines as they are, whatever else lifts it (the dragon's wave) as keys under them
        H, hops, ph = up
        x = TAU * hops * np.arange(n + 1) / LOOP + ph
        P[:, 2] -= H * (0.6 - 0.5 * np.cos(x) - 0.1 * np.cos(2 * x))
    c = [encode(P[:, i], n, lt, slack) for i in range(3)] + [encode(E[:, i], n, rt, slack) for i in range(3)]
    if up:
        z = c[2] if isinstance(c[2], dict) else {"b": c[2]}
        if "k" in z:
            z["k"] = [round(q + 0.6 * H, 4) if i % 2 else q for i, q in enumerate(z["k"])]
        else:
            z["b"] = round(z["b"] + 0.6 * H, 5)
        w = TAU * hops / LOOP
        z["s"] = z.get("s", []) + [[round(0.5 * H, 5), round(w, 9), round((ph - math.pi / 2) % TAU, 6)], [round(0.1 * H, 5), round(2 * w, 9), round((2 * ph - math.pi / 2) % TAU, 6)]]
        c[2] = z
    return c, S


def value(c, u):
    """The game's own play of a channel (Core/LifeTracks.value), to check the data against Blender."""
    if not isinstance(c, dict):
        return c
    v = c.get("b", 0.0)
    if "k" in c:
        w = u % c["l"] if "l" in c else u
        v = float(np.interp(w, c["k"][0::2], c["k"][1::2]))
    for a, w, ph in c.get("s", ()):
        v += a * math.sin(w * u + ph)
    return v


def pose_of(nd, u):
    v = [value(c, u) for c in nd["c"]]
    return Matrix.Translation(v[:3]) @ Euler(v[3:6], "XYZ").to_matrix().to_4x4()


# ---------------------------------------------------------------------------------------------------- the map's moving parts
bpy.context.scene.frame_set(1)
lf = {"__name__": "castle_life", "__file__": os.path.join(HERE, "castle_life.py"), "HERE": HERE, "hazed": lambda m: None, "LIFE_ONLY": "ABCDEFG"}
exec(compile(open(lf["__file__"], encoding="utf-8").read(), lf["__file__"], "exec"), lf)  # noqa: S102
known = json.load(open(os.path.join(OUT, "life.json")))["parts"]
obj = {nm: bpy.data.objects[d["blender"]] for nm, d in known.items()}
name_of = {o.name: nm for nm, o in obj.items()}
W = {nm: [] for nm in obj}
for f in range(LOOP):
    bpy.context.scene.frame_set(f + 1)
    for nm, o in obj.items():
        W[nm].append(o.matrix_world.copy())
# the parts in the place stand where castle_game.py had them (its life.json): that is every node's w0, whatever the motion does now (the crowds'
# cheering, map4s-3, starts them elsewhere in the air and leaning)
CH = lf["CHEER"]


def stands_off(nm, d):
    m = W[nm][0]
    if known[nm]["blender"] in CH:  # (a part hangs from its node's frame by a fixed offset, so only where it stands must hold)
        return max(abs(m[i][3] - d["m"][i][3]) for i in (0, 1)) > 0.002
    return max(abs(a - b) for r, s in zip(d["m"], m) for a, b in zip(r, s)) > 0.002


off = [nm for nm, d in known.items() if stands_off(nm, d)]
print("FRAMES against castle_game's life.json: %d parts, %d off %s" % (len(known), len(off), off[:4]), flush=True)
assert not off


def cycle(o):
    """How many frames the object's own keys run before they repeat."""
    last = max((p.co[0] for c in lf["curves"](o) for p in c.keyframe_points), default=1 + LOOP)
    n = int(round(last)) - 1
    assert LOOP % n == 0, (o.name, n)
    return n


def piece_rec(o):
    tail = o.name.split("_")
    kind = tail[1]
    if kind in ("crowd", "gallery", "rail", "dancer", "royal"):
        return None
    i = int(tail[3])
    return lf["REC"][i]


NODES, RIGS, RIBBONS, CORNERS = [], {}, [], {}
for nm, o in obj.items():
    kind = o.name.split("_")[1]
    if kind == "ribbon":
        continue
    n = cycle(o)
    par = o.parent
    if par is None:
        L = W[nm][:n]
        r = piece_rec(o)
        if r is None:
            pre = Matrix()
        else:
            pre = lf["base_of"](r)[0]
            if kind in ("flag", "standard", "hang"):
                pre = pre.copy()
                pre.translation = L[0].translation
    else:
        pw = W[name_of[par.name]]
        L = [pw[f].inverted() @ W[nm][f] for f in range(n)]
        pre = Matrix.Translation(L[0].translation)
    far = W[nm][0].translation.length
    c, S = channels(L, n, pre, far, up=CH.get(o.name))
    nd = {"name": nm, "piece": PIECE[known[nm]["piece"]], "parent": name_of[par.name] if par else None, "template": "map", "pre": cf(pre), "c": c, "w0": cf(Matrix(known[nm]["m"])), "_pre": pre}
    if np.ptp(S, axis=0).max() > 0.02:
        assert kind in ("flame", "eyes"), (nm, "changes size")
        z = encode(S[:, 2] / S[0, 2], n, 0.02)
        nd["sc"] = [1, 1, z]
        W[nm] = [Matrix.LocRotScale(m.decompose()[0], m.decompose()[1], None) for m in W[nm]]
        nd["w0"] = cf(W[nm][0])
    NODES.append(nd)
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    lo, hi = co.reshape(-1, 3).min(0), co.reshape(-1, 3).max(0)
    CORNERS[nm] = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])

# the ribbons' ends (frame 1): the top rides the turning garland, the foot each dancer's hand
gar = next(nm for nm, o in obj.items() if o.name.startswith("Life_garland"))
for nm, o in sorted(obj.items()):
    if not o.name.startswith("Life_ribbon"):
        continue
    k = o.name.split("_")[-1]
    m = W[nm][0]
    co = np.array([v.co[:] for v in o.data.vertices])
    top, foot = m @ Vector((0, 0, float(co[:, 2].min()))), m @ Vector((0, 0, float(co[:, 2].max())))
    sh = [n.image for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image][0]
    RIBBONS.append({"mesh": nm, "garland": gar, "dancer": next(q for q, d in known.items() if d["blender"] == "Life_dancer_" + k), "top": rb(top), "foot": rb(foot),
                    "width": round(float(np.ptp(co[:, 0]) + np.ptp(co[:, 1])) / 2, 2), "sheet": os.path.splitext(os.path.basename(sh.filepath.replace("\\", "/")) or sh.name)[0]})


# the data against Blender: every node played as the game plays it
by = {n["name"]: n for n in NODES}
worst = []
for u in range(0, LOOP, 7):
    done = {}

    def world(nd):
        if nd["name"] not in done:
            b = world(by[nd["parent"]]) if nd["parent"] else Matrix()
            done[nd["name"]] = b @ nd["_pre"] @ pose_of(nd, u)
        return done[nd["name"]]
    for nd in NODES:
        a, b = np.array(world(nd)), np.array(W[nd["name"]][u])
        c = CORNERS[nd["name"]]
        worst.append((float(np.abs((c @ a.T - c @ b.T)[:, :3]).max()), nd["name"], u))
worst.sort(reverse=True)
print("PLAYED BACK against Blender, the worst corner (studs):", [(round(w, 2), n, u) for w, n, u in worst[:4]], "median", round(float(np.median([w[0] for w in worst])), 3), flush=True)


def rigs(nodes, W_, loops=LOOP, step=2):
    for nd in nodes:
        r = nd
        while r["parent"]:
            r = by[r["parent"]]
        nd["rig"] = r["name"]
    g = defaultdict(list)
    for nd in nodes:
        g[nd["rig"]].append(nd)
    for rig, ns in g.items():
        C = np.concatenate([np.stack([CORNERS[nd["name"]] @ np.array(W_[nd["name"]][f]).T for f in range(0, loops, step)])[..., :3] for nd in ns], 1)  # frames, corners, xyz
        lo, hi = C.reshape(-1, 3).min(0), C.reshape(-1, 3).max(0)
        mid = (lo + hi) / 2
        root = np.stack([np.array(W_[rig][f])[:3, 3] for f in range(0, loops, step)])
        sp = np.linalg.norm(np.diff(np.concatenate([C, C[:1]]), axis=0), axis=2) * FPS / step
        d = {"c": rb(mid), "r": round(float(np.linalg.norm(C.reshape(-1, 3) - mid, axis=1).max()), 1), "travels": bool(np.ptp(root, axis=0).max() > 6.0),
             "v": round(float(np.percentile(sp.max(1), 97)), 2), "m": round(float(np.linalg.norm(C - C.mean(0), axis=2).max()), 2)}
        if np.ptp(root, axis=0).max() > 60.0:
            d["f"] = round(float(np.linalg.norm(C - root[:, None], axis=2).max()), 1)
        RIGS[rig] = d


rigs(NODES, W)

# ------------------------------------------------------------------------------------------------------------------ the dragon
ARGS, sys.argv = sys.argv, sys.argv[:1]  # (dragon_king.py renders its own views when it finds "--")
import dragon_king as D  # noqa: E402

sys.argv = ARGS

DR = lf["DRAG"]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.new("dragon")
bpy.context.scene.collection.children.link(coll)
root, P = D.build(coll)
D.paint(os.path.join(OUT, "sheets"))

# its path over the arena: castle_dragon_loop.py's frame(u), which is T(p) Rz(yaw) Ry(-climb) Rx(-bank): six channels as they are
F = [DR["frame"](f / LOOP) for f in range(LOOP)]
yaw = np.unwrap([m.to_euler("XYZ").z for m in F])
rootc = [encode(list(v) + [v[0]], LOOP, 0.002) for v in (np.array([m.translation[i] for m in F]) for i in range(3))]
eul = np.array([m.to_euler("XYZ")[:] for m in F])
rootc += [encode(list(eul[:, i]) + [eul[0, i]], LOOP, 0.0004) for i in range(2)]
rootc.append({"k": [0, round(float(yaw[0]), 6), LOOP, round(float(yaw[0] + TAU), 6)]} if np.abs(yaw - (yaw[0] + TAU * np.arange(LOOP) / LOOP)).max() < 0.002 else encode(list(yaw) + [yaw[0] + TAU], LOOP, 0.0004))
dn = [{"name": "Dragon", "piece": "Dragon", "parent": None, "template": None, "pre": cf(Matrix()), "c": rootc, "w0": cf(F[0]), "_pre": Matrix()}]
Wd = {"Dragon": F}
N8 = D.LOOP  # 192 frames, three a lap
quat = []
for f in range(N8):
    quat.append(D.pose(P, f))
CORNERS["Dragon"] = np.array([[0, 0, 0, 1.0]])
for nm, o in P.items():
    rest = Vector(o["rest"])
    L = []
    for R, z in quat:
        L.append(Matrix.Translation(rest + (Vector((0, 0, z)) if nm == "Body" else Vector())) @ R[nm].to_matrix().to_4x4())
    pn = o.parent.name.split("_", 1)[1] if "_" in o.parent.name else "Dragon"
    c, _S = channels(L, N8, Matrix.Translation(rest), 0.0, 0.03, 0.003, 1.0)
    full = "Dragon_" + nm
    pw = Wd["Dragon" if pn == "Dragon" else "Dragon_" + pn]
    Wd[full] = [pw[f] @ L[f % N8] for f in range(LOOP)]
    co = np.array([v.co[:] for v in o.data.vertices])
    lo, hi = co.min(0), co.max(0)
    CORNERS[full] = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    dn.append({"name": full, "piece": "Dragon", "parent": "Dragon" if pn == "Dragon" else "Dragon_" + pn, "template": full, "pre": cf(Matrix.Translation(rest)), "c": c, "w0": cf(Wd[full][0]), "_pre": Matrix.Translation(rest)})
for nd in dn:
    by[nd["name"]] = nd
rigs(dn, Wd)
worst = []
for u in range(0, LOOP, 5):
    done = {}
    for nd in dn:
        b = done[nd["parent"]] if nd["parent"] else Matrix()
        done[nd["name"]] = b @ nd["_pre"] @ pose_of(nd, u)
        a, q = np.array(done[nd["name"]]), np.array(Wd[nd["name"]][u])
        c = CORNERS[nd["name"]]
        worst.append((float(np.abs((c @ a.T - c @ q.T)[:, :3]).max()), nd["name"], u))
worst.sort(reverse=True)
print("THE DRAGON PLAYED BACK, the worst corner (studs):", [(round(w, 2), n, u) for w, n, u in worst[:3]], flush=True)

# its two pictures: the wing pieces' skin and what they use of the body's picture on ONE picture
SIZE = 1024
TOP = 768  # the skin squeezed to 768 high (it was 1024), the bones, gold, horn and claw under it


def px(path):
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[::-1]  # rows from the top


def resize(a, h, w):
    ys, xs = (np.arange(h) + 0.5) * a.shape[0] / h - 0.5, (np.arange(w) + 0.5) * a.shape[1] / w - 0.5
    y0, x0 = np.clip(np.floor(ys).astype(int), 0, a.shape[0] - 1), np.clip(np.floor(xs).astype(int), 0, a.shape[1] - 1)
    y1, x1 = np.clip(y0 + 1, 0, a.shape[0] - 1), np.clip(x0 + 1, 0, a.shape[1] - 1)
    fy, fx = np.clip(ys - y0, 0, 1)[:, None, None], np.clip(xs - x0, 0, 1)[None, :, None]
    return (a[y0][:, x0] * (1 - fy) + a[y1][:, x0] * fy) * (1 - fx) + (a[y0][:, x1] * (1 - fy) + a[y1][:, x1] * fy) * fx


body, wing = px(os.path.join(OUT, "sheets", "dragon_body.png")), px(os.path.join(OUT, "sheets", "dragon_wing.png"))
both = np.ones((SIZE, SIZE, 4), np.float32)
both[:TOP] = resize(wing, TOP, SIZE)
CELLS, at = {}, 0
for r in ("bone", "horn", "claw", "gold", "fin", "gem"):
    _i, x0, y0, x1, y1 = D.REG[r]
    w = x1 - x0
    CELLS[r] = (x0, y0, x1, y1, at, TOP, at + w, SIZE)
    both[TOP:, at:at + w] = resize(body[y0:y1, x0:x1], SIZE - TOP, w)
    at += w
assert at <= SIZE, at
im = bpy.data.images.new("dragon_wing2", SIZE, SIZE, alpha=False)
im.pixels.foreach_set(both[::-1].ravel())
im.filepath_raw = os.path.join(OUT, "sheets", "dragon_wing2.png")
im.file_format = "PNG"
im.save()
os.remove(os.path.join(OUT, "sheets", "dragon_wing.png"))

# the pieces: each in its own frame, one picture each; then joined by picture, a bone a piece
TEMPL, rows = {}, {"dragon_body": [], "dragon_wing2": []}


def rest_of(full):
    """A piece's pivot at rest, from the Body's own frame (Blender)."""
    p = Vector()
    while full != "Dragon_Body":
        p += by[full]["_pre"].translation
        full = by[full]["parent"]
    return p


for nm, o in P.items():
    me, uv = o.data, o.data.uv_layers[0].data
    sheet = "dragon_body"
    if nm.startswith("Wing"):
        sheet = "dragon_wing2"
        for p in me.polygons:
            ls = list(p.loop_indices)
            if p.material_index == 1:
                for i in ls:
                    uv[i].uv = (uv[i].uv[0], 1 - (1 - uv[i].uv[1]) * TOP / SIZE)
                continue
            cx = sum(uv[i].uv[0] for i in ls) / len(ls) * SIZE
            cy = (1 - sum(uv[i].uv[1] for i in ls) / len(ls)) * SIZE
            r = next((c for c in CELLS.values() if c[0] <= cx <= c[2] and c[1] <= cy <= c[3]), None)
            assert r, (nm, cx, cy, "a wing piece uses another part of the body's picture")
            for i in ls:
                a, b = uv[i].uv[0] * SIZE, (1 - uv[i].uv[1]) * SIZE
                a = r[4] + min(1, max(0, (a - r[0]) / (r[2] - r[0]))) * (r[6] - r[4])
                b = r[5] + min(1, max(0, (b - r[1]) / (r[3] - r[1]))) * (r[7] - r[5])
                uv[i].uv = (a / SIZE, 1 - b / SIZE)
    o.parent = None
    full = "Dragon_" + nm
    o.name = full
    o.matrix_world = Matrix.Translation(rest_of(full))
    g = o.vertex_groups.new(name=full)
    g.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    me.calc_loop_triangles()
    TEMPL[full] = {"sheet": sheet, "tris": len(me.loop_triangles)}
    rows[sheet].append(o)

SKINS, BONES, raw = [], [], bytearray()
arms = []
for skin, sheet in (("DragonBody", "dragon_body"), ("DragonWings", "dragon_wing2")):
    names = [o.name for o in rows[sheet]]
    bpy.ops.object.select_all(action="DESELECT")
    for o in rows[sheet]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rows[sheet][0]
    bpy.ops.object.join()
    o = rows[sheet][0]
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix()
    o.name = o.data.name = skin
    # the bones: one a piece of this mesh, at its pivot, unturned (a Blender bone along +y with no roll is an identity frame)
    arm = bpy.data.armatures.new(skin + "Rig")
    ao = bpy.data.objects.new(skin + "Rig", arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.ops.object.select_all(action="DESELECT")
    ao.select_set(True)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    for full in names:
        h = rest_of(full)
        b = arm.edit_bones.new(full)
        b.head, b.tail, b.roll = h, h + Vector((0, 2.0, 0)), 0.0
        par = by[full]["parent"]
        if par in names:
            b.parent = arm.edit_bones[par]
        BONES.append({"name": full, "parent": par if par in names else None, "skin": skin, "at": rb(h)})
    bpy.ops.object.mode_set(mode="OBJECT")
    o.parent = ao
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = ao
    arms.append(ao)
    me = o.data
    me.calc_loop_triangles()
    co = np.array([v.co[:] for v in me.vertices])
    lo, hi = co.min(0), co.max(0)
    gi = {g.index: g.name for g in o.vertex_groups}
    vb = np.array([names.index(gi[v.groups[0].group]) for v in me.vertices], np.uint32)
    assert all(len(v.groups) == 1 for v in me.vertices), skin
    T = np.array([t.vertices[:] for t in me.loop_triangles], np.uint32)
    LP = np.array([t.loops[:] for t in me.loop_triangles]).reshape(-1)
    uvd = me.uv_layers[0].data
    uvs = np.array([uvd[i].uv[:] for i in LP], np.float32)
    uvs[:, 1] = 1 - uvs[:, 1]
    nrm = np.array([me.corner_normals[i].vector[:] for i in LP], np.float32)
    SKINS.append({"name": skin, "sheet": sheet, "nv": len(co), "nt": len(T), "at": len(raw), "mid": rb((lo + hi) / 2), "bones": names})
    raw += np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1).astype("<f4").tobytes() + vb.astype("<u4").tobytes() + T.astype("<u4").tobytes()
    raw += uvs.astype("<f4").tobytes() + np.stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]], 1).astype("<f4").tobytes()
open(os.path.join(OUT, "dragon_skin.bin"), "wb").write(raw)
json.dump({"skins": SKINS, "bones": BONES}, open(os.path.join(OUT, "dragon_skin.json"), "w"))
for o in bpy.data.objects:
    o.select_set(o in arms or o.name in ("DragonBody", "DragonWings"))
path = os.path.join(OUT, "export", "castle_dragon.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_materials="NONE",
                          export_skins=True, export_def_bones=False, export_animations=False, export_vertex_color="NONE", export_rest_position_armature=True)

# ---------------------------------------------------------------------------------------------------- smoke, sparks, birds
MARKS, PUSH = lf["MARKS"]["life"], lf["PUSH_"]["matrix"]


def spots(key):
    return [{"at": rb(Matrix(s["m"]).translation), "big": "r" in s} for s in MARKS.get(key, [])]


AIR = {"smoke": spots("smoke"), "fire": spots("fire"), "forge": spots("forge"),
       "dove": rb(PUSH("Abbey") @ Vector((411, 490, 205))), "raven": rb(PUSH("Roost") @ Vector((-299, 375, 192)))}
for nd in NODES + dn:
    nd.pop("_pre")
json.dump({"fps": FPS, "loop": LOOP, "nodes": NODES + dn, "rigs": RIGS, "ribbons": RIBBONS, "skins": SKINS, "bones": BONES, "air": AIR}, open(os.path.join(OUT, "tracks.json"), "w"))
print("TRACKS %d nodes, %d rigs, channels %s; ribbons %d; dragon glb %.2f MB, %d triangles; tracks.json %d KB" % (
    len(NODES) + len(dn), len(RIGS), dict(STAT), len(RIBBONS), os.path.getsize(path) / 1e6, sum(t["tris"] for t in TEMPL.values()), os.path.getsize(os.path.join(OUT, "tracks.json")) // 1024), flush=True)
