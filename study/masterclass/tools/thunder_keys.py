"""Thunder Fall, remade 2026-12-06 (plans/03 Thunder Fall - retime.md): the fighter's whole performance as KEYS FOR ECLIPSE ANIMATOR.
Nothing is animated here. The first re-animation was about 120 poses typed as numbers; it measured two to four times rougher than the pros' clips
and the owner called it "super janky and not fitting". This carries ONE real performance, the owner's redcube rocket jump (load, launch, the top of
the jump with both hands up, the arm wound back, the fall, the landing and its living hold), onto Thunder Fall's beats by re-timing it, and makes
the jump 15 studs high instead of 7. The result is keyed into Eclipse by tools/thunder_apply.luau, edited and baked there.
  python tools/thunder_keys.py  ->  out/ladder/thunder_keys.luau   (run from study/masterclass with Blender's python)
Beats (output frames): wind-up 0..30, launch 30, top by 44, hang 44..96, bolt 96, the hold 100..156, a breath, fall 160..166, landing 166."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)), "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)),
        "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
red = next(x for x in json.load(open("out/clips.json", encoding="utf-8")) if x["id"] == "redcube.rbxl|dafadsf|Chewy_Good|4236")
rc = R.Clip(red)
# output frame -> source frame of the redcube clip. Between anchors the source plays at an even speed.
# Reworked 2026-12-06 (the Thor reference): up by 44, arms fully raised by 60 and held there while he hangs from the bolt (46..110), the arm wound back
# slowly while he holds the charged fist (110..150), fall 152..158, then the landing as the reference plays it.
MAP = [(10, 14), (22, 24), (28, 33), (30, 36), (44, 50), (110, 60), (150, 66), (152, 66.5), (158, 75.5), (250, 167.5)]
def src(f):
    for (a, s0), (b, s1) in zip(MAP, MAP[1:]):
        if f <= b: return s0 + (s1 - s0) * (f - a) / (b - a)
    return MAP[-1][1]
TOP = 15.2; S = (TOP - .3) / (7.07 - .3)          # how much higher than the reference's 7 studs
Z0 = rc.pose(14 / 60)["Torso"][:3, 3].copy()
def rotz(d): a = np.radians(d); m = np.eye(4); m[0, 0] = m[1, 1] = np.cos(a); m[0, 1] = -np.sin(a); m[1, 0] = np.sin(a); return m
def pose(f):
    """the reference's pose at this output frame, with its torso put where Thunder Fall needs it"""
    w = {p: m.copy() for p, m in rc.pose(src(f) / 60).items()}
    if 46 < f < 118:                                    # the whole body swings about the raised fist, 6 degrees at first, gone by 118
        d = 6 * np.sin((f - 46) * 2 * np.pi / 36) * (1 - (f - 46) / 72.); piv = (w["Right Arm"] @ [0, -1, 0, 1]); T_ = np.eye(4); T_[:3, 3] = piv[:3]; M_ = T_ @ rotz(d) @ np.linalg.inv(T_)
        w = {p: M_ @ m for p, m in w.items()}
    t = w["Torso"][:3, 3].copy(); n = t.copy()
    n[1] = t[1] if t[1] < .3 else .3 + (t[1] - .3) * S
    n[0] = 0.; n[2] = (t[2] - Z0[2]) * 1.2      # the owner, 2026-12-06: "the player is tooo close to the target so that it feels less impactful": he now travels 9 studs to a target 15 away (was 6 of 9.6)
    for p in w: w[p][:3, 3] += n - t
    return w
STAND = {p: REST[p][0] @ np.linalg.inv(REST[p][1]) for p in PARTS}                       # each part's place in a standing body, in the root's space
for p in PARTS[1:]: STAND[p] = REST["Torso"][0] @ np.linalg.inv(REST["Torso"][1]) @ STAND[p]
def joints(w):
    """a placed body -> each joint's own transform (what Eclipse keys as RestDelta)"""
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
def moved(w, d): return {p: (lambda m: (m.__setitem__((slice(0, 3), 3), m[:3, 3] + d), m)[1])(m.copy()) for p, m in w.items()}
FRAMES = [10, 14, 18, 22, 25, 28, 30, 32, 34, 36, 38, 41, 44, 48, 54, 60, 66, 72, 78, 84, 90, 96, 102, 110, 118, 126, 134, 142, 150, 152, 154, 156, 158, 160, 162, 164, 167, 170, 174, 178, 182, 188, 194, 202, 212, 222, 232, 242, 250]
keys = {p: [] for p in PARTS}
home = np.array([0, 0, 0.]); end = pose(250)["Torso"][:3, 3] * [1, 0, 1]
for f, w in [(0, moved(STAND, home))] + [(f, pose(f)) for f in FRAMES] + [(292, moved(STAND, end)), (320, moved(STAND, end))]:
    j = joints(w)
    for p in PARTS: keys[p].append((f, j[p]))
# the bolt (frame 96) drives the body down: one extra torso key, 0.5 studs lower and arched 10 degrees more, three frames after it
w = pose(49); a = np.radians(-10); rx = np.eye(4); rx[1, 1] = rx[2, 2] = np.cos(a); rx[1, 2] = -np.sin(a); rx[2, 1] = np.sin(a)
t = w["Torso"].copy(); t[:3, :3] = t[:3, :3] @ rx[:3, :3]; t[1, 3] -= .5; jw = {**w, "Torso": t}
keys["Torso"].append((49, joints(jw)["Torso"])); keys["Torso"].sort(key=lambda k: k[0])
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])
os.makedirs("out/ladder", exist_ok=True)
with open("out/ladder/thunder_keys.luau", "w", encoding="utf-8", newline="\n") as o:
    o.write("return {\n")
    for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(m)) for f, m in keys[p])))
    o.write("}\n")
W = [pose(f) for f in range(10, 251)]
print("keys per part", len(keys["Torso"]), "| top %.1f | lands at z %.2f | fist at the bolt" % (max(w["Torso"][1, 3] for w in W), W[148]["Torso"][2, 3]), np.round((W[36]["Right Arm"] @ [0, -1, 0, 1])[:3], 2))
