"""MAP 3's PARTICLES, the GAME build, piece 3b (map3s-3b, 2026-11-29): what the game needs from the APPROVED preview
(harbour_life.py pieces A, B, C, K, M; his "yeah its good" on the life, map3-4) that the game cannot work out for itself,
read from a COPY of his working file (the one 3a read; never saved):

    blender -b out/suite/harbour_life_game/harbour_life_approved.blend -P harbour_particles_game.py -- out/suite/harbour_particles

    -> particles.json
       smoke    C's 27 sources as harbour_life.py found them (18 chimneys incl. the cabin's, 8 hut stovepipes, the
                smokehouse), each with its kind (house, hut, smoke) and its puffs' numbers (size, rise, drift, alpha,
                period, count), checked against the preview's own Life_Smoke* objects
       cornice  B's 40 puffs off the downwind lips of the 5 north islands, EACH AS KEYED: island, gust, the second it
                starts in the 30 s loop, where it starts and ends, its end size and alpha (the game emits exactly these)
       streaks  B's floor streaks, summed (count, sizes, speeds, alpha): the game's box round the camera is tuned on it
       fall     K's 8 sparkles down the frozen fall: each one's path (its location keys), its times, its size, and when
                in the 5 s cycle it starts (the game moves a glint along exactly these)
       snow     A's numbers (flakes, size, fall speed, the cylinder they fill): the game's camera box keeps its density
       breath   M's numbers (puffs a breath, size, alpha, period)
Axes: arena-local Roblox (x, y, z) = Blender (x, z, -y), the arena's centre on its surface at 0 (the map's pivot), as
every map build; times in seconds (24 fps, the 30 s loop from frame_start).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
F0, LOOP, FPS = sc.frame_start, sc.frame_end - sc.frame_start + 1, sc.render.fps
HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "harbour_g1", "landmarks.json"))
DATA = json.load(open(LM, encoding="utf-8"))
LA, IS = DATA["life"], DATA["isles"]
WIND = Vector((0.3, -1.0, 0.0)).normalized()  # harbour_life.py's: from the north (the lighthouse) toward the lobby


def rb(v):
    return [round(v[0], 3), round(v[2], 3), round(-v[1], 3)]


def rbx(x, z, y):  # harbour_life.py's: a Roblox point (x, z across, y up) in Blender
    return Vector((x, -z, y))


def sec(f):
    return round((f - F0) / FPS, 4)


def fcurves_of(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def keys(o, path, idx):
    for c in fcurves_of(o):
        if c.data_path == path and c.array_index == idx:
            return [(p.co[0], p.co[1]) for p in c.keyframe_points]
    return []


def objs(prefix):
    return sorted((o for o in bpy.data.objects if o.name.startswith(prefix)), key=lambda o: o.name)


report = {"blend": os.path.basename(bpy.data.filepath), "F0": F0, "loop": LOOP, "fps": FPS}

# ---- C: the sources, as piece_C found them (its spec table copied: count a period, period frames, s0, s1, rise, drift, a)
SPEC = {"house": (5, 144, 0.9, 3.8, 17.0, 9.0, 0.5), "hut": (4, 120, 0.5, 2.3, 10.0, 6.0, 0.42),
        "smoke": (7, 144, 1.6, 6.0, 24.0, 11.0, 0.58)}
sh = DATA["smokehouse"]
srcs = [(Vector(c["p"]), "house", c.get("reg")) for c in LA["chimney"]] + \
       [(Vector(h["pipe"]), "hut", h.get("reg")) for h in LA["hut"]]
srcs.append((rbx(sh["x"], sh["z"], sh["y"]), "smoke", "Smokehouse"))
smoke_objs = objs("Life_Smoke")
worst = 0.0
for i, (p, kind, _) in enumerate(srcs):  # each source's first puff starts AT the source in the preview
    o = bpy.data.objects.get(f"Life_Smoke{i}_0")
    assert o, f"no Life_Smoke{i}_0 in the preview"
    k0 = [keys(o, "location", a) for a in range(3)]
    worst = max(worst, (Vector([k0[a][0][1] for a in range(3)]) - p).length)
assert worst < 0.01, f"the preview's smoke is not at landmarks.json's sources ({worst})"
smoke = []
for p, kind, reg in srcs:
    cnt, P, s0, s1, rise, drift, a = SPEC[kind]
    smoke.append({"at": rb(p), "kind": kind, "reg": reg})
report["smoke"] = {"sources": len(srcs), "puffs": len(smoke_objs), "worst": round(worst, 5),
                   "kinds": {k: {"per": v[0], "period": v[1] / FPS, "s0": v[2], "s1": v[3], "rise": v[4],
                                 "drift": v[5], "alpha": v[6]} for k, v in SPEC.items()}}

# ---- B: the cornice puffs, each as keyed (puff_keys hold=True: location F0, f0, f0+P/2, f0+P, end; alpha F0, f0, f0+P/10,
# f0+P*6/10, f0+P, end; scale with location)
cornice = []
for o in objs("Life_Cornice_"):
    _, _, isle, g, k = o.name.split("_")
    lx, ly, lz = (keys(o, "location", a) for a in range(3))
    sx = keys(o, "scale", 0)
    al = keys(o, "color", 3)
    f0, f1 = lx[1][0], lx[3][0]
    p0 = Vector((lx[1][1], ly[1][1], lz[1][1]))
    pm = Vector((lx[2][1], ly[2][1], lz[2][1]))
    p1 = Vector((lx[3][1], ly[3][1], lz[3][1]))
    cornice.append({"isle": isle, "gust": int(g), "k": int(k), "t": sec(f0), "life": round((f1 - f0) / FPS, 4),
                    "p0": rb(p0), "pm": rb(pm), "p1": rb(p1), "s0": round(sx[1][1], 3), "s1": round(sx[3][1], 3),
                    "alpha": round(max(v for _, v in al), 4),
                    "fade": [round((f - f0) / (f1 - f0), 4) for f, _ in al[1:5]]})
assert len(cornice) == 40, f"{len(cornice)} cornice puffs (the preview has 40)"

# ---- B: the floor streaks, summed (count, sizes, speeds)
st = objs("Life_Streak")
lens, speeds, alphas, heights = [], [], [], []
for o in st:
    lx, ly, lz = (keys(o, "location", a) for a in range(3))
    d = Vector((lx[2][1] - lx[1][1], ly[2][1] - ly[1][1], lz[2][1] - lz[1][1]))
    speeds.append(d.length / ((lx[2][0] - lx[1][0]) / FPS))
    lens.append(o.scale[1])
    heights.append(lz[1][1])
    alphas.append(max(v for _, v in keys(o, "color", 3)))
report["streaks"] = {"count": len(st), "length": [round(min(lens), 2), round(max(lens), 2)],
                     "speed": [round(min(speeds), 1), round(max(speeds), 1)],
                     "alpha": [round(min(alphas), 3), round(max(alphas), 3)],
                     "height": [round(min(heights), 2), round(max(heights), 2)]}

# ---- K: the sparkles' own keys
fall = []
for o in objs("Life_FallSparkle"):
    lx, ly, lz = (keys(o, "location", a) for a in range(3))
    sk = keys(o, "scale", 0)
    f0 = lx[0][0]
    n = len(lx) - 1  # the last key holds the end point until the cycle closes
    fall.append({"name": o.name, "start": sec(f0), "cycle": round((lx[-1][0] - f0) / FPS, 4),
                 "times": [round((lx[i][0] - f0) / FPS, 4) for i in range(n)],
                 "points": [rb((lx[i][1], ly[i][1], lz[i][1])) for i in range(n)],
                 "size": round(max(v for _, v in sk), 4),
                 "envelope": [[round((f - f0) / FPS, 4), round(v, 4)] for f, v in sk]})
assert len(fall) >= 6, f"only {len(fall)} sparkle paths"

# ---- A and M: their numbers
flakes = sum(len(o.data.vertices) // 8 for o in objs("Life_SnowLayer"))
report["snow"] = {"layers": len(objs("Life_SnowLayer")), "flakes": flakes, "radius": 300.0, "slab": 60.0,
                  "slabs": 4, "size": [0.3, 0.52], "fall": [60 / 15.0, 60 / 7.5],
                  "density": flakes / (math.pi * 300.0 ** 2 * 240.0)}
br = objs("Life_Breath")
report["breath"] = {"puffs": len(br), "per": 2, "period": 60 / FPS, "s0": 0.18, "s1": [0.75, 0.9], "alpha": 0.42,
                    "forward": [0.75, 1.8], "rise": 0.7}

out = {"report": report, "smoke": smoke, "cornice": cornice, "fall": fall}
p = os.path.join(OUT, "particles.json")
json.dump(out, open(p, "w", encoding="utf-8"), indent=1)
print("PARTICLES", json.dumps(report))
print("WROTE", p, os.path.getsize(p))
