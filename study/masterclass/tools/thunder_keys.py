"""Thunder Fall, rebuilt 2026-12-06 from the agreed plan (plans/03 Thunder Fall - retime.md, "Thrown away; rebuild plan"): the fighter as KEYS FOR ECLIPSE ANIMATOR.
Nothing is animated here: each beat is one real clip carried onto Thunder Fall's frames, keyed into Eclipse by a small apply call, edited and baked there.
  python tools/thunder_keys.py  ->  out/ladder/thunder_keys.luau   (run from study/masterclass with Blender's python)
Attempt 1 of the rebuild failed its review: the clips were joined through a neutral standing pose, so the release was four events (pose, snap to stand, a flip on
the spot, a pause, an upright drop that braked into the floor). This attempt: ONE motion from the hang to the floor. He tucks out of the held pose, the flip
happens WHILE he falls, his speed still rising at contact, and the arm comes down as he arrives.
Beats and their sources (the owner's answers: a strong held pose in the hang, a front flip into the dive):
  6..30    a planted crouch, eased, with a hold at the bottom   "Downslam_Downslam" (the owner's inventory, id 9873550162), its frames 0..26
  30..44   straight up                                          redcube's jump from where it is upright in the air (its frames 39..50)
  44..132  the hang: one strong pose, level                     redcube's top of the jump (its frames 50..58, both arms up)
  132..158 the dive: tuck, flip, arms overhead, strike          "Air Down" (the owner's inventory, id 9955210313), its frames 11..44, played while he falls
  158..200 the slam, its hold, getting up                       "Downslam_Downslam" from its frame 33
Typed here and nowhere else: how high (15.2 studs), how far forward the dive carries him (8.2 studs), when, and one correction that brings the fist to the floor."""
import gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)), "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)),
        "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolbox_anims")
tool = json.load(gzip.open(os.path.join(T, "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
find = lambda name: R.Clip(next(x for x in tool if str(x.get("name")) == name))
DOWN, AIR = find("Downslam_Downslam"), find("Air Down")
RED = R.Clip(next(x for x in json.load(open("out/clips.json", encoding="utf-8")) if x["id"] == "redcube.rbxl|dafadsf|Chewy_Good|4236"))
UP, TOPF, GO, HIT, END = 30, 44, 132, 158, 204
TOP, FAR = 15.2, -8.2
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
# (output frame, clip, source frame): between two rows of the same clip the source plays evenly; between two clips Eclipse's curve carries the body across
MAP = [(34, RED, 39), (37, RED, 42), (TOPF, RED, 50), (60, RED, 55), (GO, RED, 58), (140, AIR, 11), (154, AIR, 39), (156, AIR, 44), (HIT, DOWN, 33), (175, DOWN, 50), (200, DOWN, 75)]
def source(f):
    if f <= 26: return DOWN, 25 * ease((f - 6) / 20.)            # the crouch eases in and out instead of sinking at one speed
    if f <= UP: return DOWN, 25 + (f - 26) * .25                 # four frames at the bottom, still sinking a little
    for (a, c0, s0), (b, c1, s1) in zip(MAP, MAP[1:]):
        if a <= f <= b and c0 is c1: return c0, s0 + (s1 - s0) * (f - a) / (b - a)
    return next((c, s) for a, c, s in MAP if a == f)
YLAND = DOWN.pose(33 / 60)["Torso"][1, 3]
def place(f, y_clip):
    """where the torso is. On the floor the clip's own height is kept; the jump is straight up; the dive carries him forward and down with rising speed."""
    if f <= UP or f >= HIT: return y_clip, (0. if f <= UP else FAR)
    if f <= TOPF: u = (f - UP) / (TOPF - UP); return TOP * (1 - (1 - u) ** 2.4), 0.
    if f <= GO: return TOP + .3 * ease((f - TOPF) / (GO - TOPF)), 0.
    u = (f - GO) / (HIT - GO); return (TOP + .3) * (1 - u * u) + YLAND * u * u, FAR * u ** 1.5
def rotx(d): a = np.radians(d); m = np.eye(4); m[1, 1] = m[2, 2] = np.cos(a); m[1, 2] = -np.sin(a); m[2, 1] = np.sin(a); return m
def fist_down(w):
    """the reference's slam stops its fist above the floor on this body: turn the right arm about its shoulder until the fist reaches the floor"""
    arm = w["Right Arm"]; sh = (arm @ [0, .5, 0, 1])[:3]; best = None
    for d in np.arange(-70, 70.5, .5):
        t = np.eye(4); t[:3, 3] = sh; m = t @ rotx(d) @ np.linalg.inv(t) @ arm; tip = (m @ [0, -1, 0, 1])[:3]
        score = abs(tip[1] + 2.95) + (0 if tip[2] < sh[2] else 5)
        if best is None or score < best[0]: best = (score, m)
    return {**w, "Right Arm": best[1]}
def pose(f):
    c, s = source(f); w = {p: m.copy() for p, m in c.pose(s / 60).items()}; t = w["Torso"][:3, 3].copy()
    y, z = place(f, t[1]); n = np.array([0., y, z])
    for p in w: w[p][:3, 3] += n - t
    return fist_down(w) if HIT <= f <= 175 else w
STAND = {p: REST[p][0] @ np.linalg.inv(REST[p][1]) for p in PARTS}
def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
def moved(w, d): return {p: (lambda m: (m.__setitem__((slice(0, 3), 3), m[:3, 3] + d), m)[1])(m.copy()) for p, m in w.items()}
FRAMES = [6, 10, 14, 18, 22, 26, 30, 34, 37, 40, 44, 52, 60, 90, 120, 132, 140, 143, 146, 149, 152, 154, 156, 158, 162, 168, 175, 182, 190, 200]
keys = {p: [] for p in PARTS}
for f, w in [(0, moved(STAND, np.zeros(3)))] + [(f, pose(f)) for f in FRAMES] + [(END, moved(STAND, np.array([0, 0, FAR])))]:
    j = joints(w)
    for p in PARTS: keys[p].append((f, j[p]))
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])
os.makedirs("out/ladder", exist_ok=True)
with open("out/ladder/thunder_keys.luau", "w", encoding="utf-8", newline="\n") as o:
    o.write("return {\n")
    for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(m)) for f, m in keys[p])))
    o.write("}\n")
last = None
for f in (26, 30, 34, 44, 120, 132, 140, 146, 152, 154, 156, 158, 175):
    w = pose(f); t = w["Torso"]; up = t[:3, 1]; h = (w["Right Arm"] @ [0, -1, 0, 1])[:3]
    print("%3d torso y %6.2f z %6.2f lean %5.0f | right fist %5.1f %5.1f %5.1f | feet y %5.1f %5.1f" % (f, t[1, 3], t[2, 3], np.degrees(np.arctan2(-up[2], up[1])), *h, (w["Right Leg"] @ [0, -1, 0, 1])[1], (w["Left Leg"] @ [0, -1, 0, 1])[1]))
print("keys per part", len(keys["Torso"]), "| drop over the last two frames %.2f studs" % (pose(156)["Torso"][1, 3] - pose(158)["Torso"][1, 3]))
