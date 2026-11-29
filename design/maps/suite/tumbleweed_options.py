"""MAP 2's TUMBLEWEED OPTIONS for the owner to pick (map2-15, 2026-11-27; he picked "1-4 ALL randomly" and "both A and
D": the final life is tumbleweed_kit.build_life, from quarry_life.py; this board stays as the record). His words on the first version (three in a
row on the gust timings, resting in the calm): "the tumble weed feels synchronized, like why is there 3 in a row. it
should only be like 1-2 in random positions of the map and should appear randomly too, make it subtle but noticable
most of the time"; "it shouildnt just stop midway through its rolling, keep it consistent"; "improve the models
aswell. Send me a lsit of models + animations i can choose from". Ruling in ../../../Arena Maps.md.

Run on an open Quarry painted preview (quarry_painted_preview_v3.blend), live (exec) or headless:
    blender -b <preview> -P tumbleweed_options.py -- <out folder> [--sheet]
It hides 10_Tumbleweeds (the rejected version, kept), adds Life/11_TumbleweedOptions, makes the scene loop 32 s (twice
the preview's 16: every other life cycle still repeats a whole number of times) and never saves the preview.

MODELS (letters), each about 3.2 studs across (a fighter is about 5), dry tan twigs in three tones:
  A WICKER BALL   12 rings of short straight twigs round the ball, each ring its own tilt and wobble, a dark knot
                  inside, a few spurs: round and airy, the classic tumbleweed.
  B BRAMBLE       curly half-loops of different sizes all over a slightly squashed ball, forked spurs, a few dry leaf
                  flecks: messier and more alive.
  C TWIG CAGE     a chunky geodesic cage of thick twigs (some missing, some bent) round a dark solid core: the
                  game's chunky low-poly look, reads clearly from afar.
  D BRANCHING     how a real tumbleweed grows: a short dark stem in the middle, 10 branches out from it, each
                  splitting at the shell into forks that run along the ball's surface and split again: round, open.
MOTIONS (numbers), all ROLLING THE WHOLE WAY (never a stop), blown in over the west rim (the wind's side, the blown
sand's way) on a random line at a random time, off the east edge into the sky; spin always matches the distance rolled:
  1 STEADY ROLL   an even roll at about 17 studs/s, tiny bumps over the flag joints, a slight wobble.
  2 GUSTY BOUNDS  rolls and bounds in hops that grow when the wind pushes (12 to 26 studs/s), never settling.
  3 WANDER        a slower roll (11 to 21 studs/s) that curves left and right with the wind, a hop now and then.
  4 SKIP          light and quick (about 27 studs/s): long low skips with a soft squash on each touch.
THE SHOW: Look_TW_Models (the four models on a slow turntable, labelled), Look_TW_1 .. Look_TW_4 (each motion's lane
from the side at a fighter's distance; the crossings come at random times, one or two at once, every model in turn),
Look_TW_All (the whole arena from high). --sheet (headless) renders models_sheet.png and a stroboscopic still of each
motion (motion_<n>.png) into the out folder.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(globals().get("__file__") or os.path.join(os.getcwd(), "x"))))
import importlib  # noqa: E402

import tumbleweed_kit as K  # noqa: E402  (the models and motions, shared with quarry_life.py)

importlib.reload(K)
from tumbleweed_kit import GRAV, EDGE, R, W, crossing, keyed, mat, visible  # noqa: E402,F401

sc = bpy.context.scene
F0, FPS = sc.frame_start, sc.render.fps
BASE_LOOP = 384  # the preview's own loop (16 s)
LOOP = 2 * BASE_LOOP
sc.frame_end = F0 + LOOP - 1
K.configure(sc, LOOP)




LABEL = mat("TW_Label", (255, 255, 255), emit=1.5)


def coll(name, parent):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


LIFE = bpy.data.collections.get("Life") or sc.collection
OLD = bpy.data.collections.get("10_Tumbleweeds")
if OLD:
    OLD.hide_viewport = OLD.hide_render = True
TWC = coll("11_TumbleweedOptions", LIFE)


# --- the models (tumbleweed_kit) -----------------------------------------------------------------------------
MESHES = {k: K.make_mesh(k) for k in "ABCD"}
TRIS = {k: sum(len(p.vertices) - 2 for p in me.polygons) for k, me in MESHES.items()}



def label(text, loc, size, rot):
    cu = bpy.data.curves.new(f"TW_Label_{text}", "FONT")
    cu.body, cu.size, cu.align_x = text, size, "CENTER"
    o = bpy.data.objects.new(f"TW_Label_{text[:12]}", cu)
    o.data.materials.append(LABEL)
    o.location, o.rotation_euler = loc, rot
    TWC.objects.link(o)
    return o


def camera(name, eye, look, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        TWC.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.clip_end = lens, 8000
    return cam


TT = 560.0  # the turntable floats this high, over the derrick's head (458): only the sky behind it
# --- the turntable of models -----------------------------------------------------------------------------------------
for i, k in enumerate("ABCD"):
    o = bpy.data.objects.new(f"TW_Model_{k}", MESHES[k])
    TWC.objects.link(o)
    o.location = W(-10.5 + 7 * i, 150, TT)
    o.rotation_mode = "XYZ"
    for fr, a in ((F0, 0.0), (F0 + LOOP, 2 * math.tau)):
        o.rotation_euler = (0.25, 0.0, a)
        o.keyframe_insert("rotation_euler", frame=fr)
    label(f"{k}", W(-10.5 + 7 * i, 150, TT + 3.4), 1.6, (math.radians(90), 0, 0))
    label(f"{TRIS[k]} tris", W(-10.5 + 7 * i, 150, TT - 3.3), 0.55, (math.radians(90), 0, 0))
camera("Look_TW_Models", W(0, 172, TT - 1.5), W(0, 150, TT + 1.2), 30)  # looking up a little: the sky behind


# --- the motions (tumbleweed_kit.crossing) ------------------------------------------------------------------
LANES = {1: -105.0, 2: -35.0, 3: 35.0, 4: 105.0}
NAMES = {1: "1 STEADY ROLL", 2: "2 GUSTY BOUNDS", 3: "3 WANDER", 4: "4 SKIP"}
made = 0
RUNS = {}


for motion, lane in LANES.items():
    rng = random.Random(5300 + motion)
    # random start times over the loop: one or two crossing at once, never in step with another lane
    starts, t = [], rng.uniform(0, 6)
    while t < LOOP / FPS:
        starts.append(t)
        t += rng.uniform(7.0, 15.0)
    for c, t0 in enumerate(starts):
        line = lane + rng.uniform(-14, 14)
        frames = crossing(motion, line, rng.uniform(-0.18, 0.18), rng)
        model = "ABCD"[(c + motion) % 4]
        f_start = F0 + int(round(t0 * FPS))
        seq = [(f_start + i, pos, q, sq) for i, (pos, q, sq) in enumerate(frames)]
        # the part past the loop's end wraps to its start on a twin, so nothing pops when the loop restarts
        for part, sub in ((0, [s for s in seq if s[0] < F0 + LOOP]), (1, [(s[0] - LOOP,) + s[1:] for s in seq if s[0] >= F0 + LOOP])):
            if len(sub) < 2:
                continue
            tag = f"{motion}_{c}{'b' if part else ''}"
            carrier = bpy.data.objects.new(f"TW_Carry{tag}", None)
            carrier.empty_display_size = 0.5
            o = bpy.data.objects.new(f"TW_Run{tag}_{model}", MESHES[model])
            TWC.objects.link(carrier)
            TWC.objects.link(o)
            o.parent = carrier
            keyed(carrier, o, sub)
            visible(o, sub[0][0], sub[-1][0] + 1)
            RUNS.setdefault(motion, []).append((o, [s[0] for s in sub if abs(s[1].x) < 40]))
            made += 1
    chord = math.sqrt(EDGE ** 2 - lane ** 2)
    label(NAMES[motion], W(-chord + 30, lane + 22, 10), 4.0, (math.radians(70), 0, 0))
    camera(f"Look_TW_{motion}", W(-10, lane + 52, 7), W(0, lane, 1.5), 22)
camera("Look_TW_All", W(-60, 360, 230), W(0, 0, 0), 30)
sc.camera = bpy.data.objects["Look_TW_Models"]

result = {"tris": TRIS, "runs": made, "loop": LOOP}
print("TUMBLEWEED OPTIONS", result, flush=True)

# --- the sheet (headless) ----------------------------------------------------------------------------------------------
if "--sheet" in sys.argv:
    OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    os.makedirs(OUT, exist_ok=True)
    for c in LIFE.children:  # only the options move in the stills
        if c is not TWC:
            c.hide_render = True
    ALL_RUNS = [o for v in RUNS.values() for o, _ in v]
    SAVED = {x: x.animation_data.action for x in ALL_RUNS}
    for o in bpy.data.objects:  # everything else holds still (the swinging boom would ghost) and the labels go
        if o.animation_data and o.parent not in [x.parent for x in ALL_RUNS] and o not in ALL_RUNS and not o.name.startswith("TW_"):
            o.animation_data.action = None
        if o.name.startswith("TW_Label"):
            o.hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 700
    sc.camera = bpy.data.objects["Look_TW_Models"]
    sc.frame_set(F0 + 40)
    sc.render.filepath = os.path.join(OUT, "models_sheet.png")
    bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y = 1200, 520
    for motion in LANES:
        sc.camera = bpy.data.objects[f"Look_TW_{motion}"]
        runs = [o for o, _ in RUNS[motion]]
        # the first run that passes the camera (within 40 studs of the lane's middle): every 8th frame
        best = next(((o, fr) for o, fr in RUNS[motion] if len(fr) > 20), None)
        if not best:
            continue
        o, fr = best
        for x in ALL_RUNS:  # only this run shows (the others' keyed visibility would override a plain hide)
            x.animation_data.action = SAVED[x] if x is o else None
            x.hide_render = x is not o
        for j, f in enumerate(fr[::8]):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f"strobe_{motion}_{j:02d}.png")
            bpy.ops.render.render(write_still=True)
    print("SHEET DONE", flush=True)
