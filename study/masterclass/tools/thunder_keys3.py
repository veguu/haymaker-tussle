"""Thunder Fall, rebuild ATTEMPT 3 (2026-12-06 evening): the fighter as KEYS FOR ECLIPSE ANIMATOR, written anew from the plan
("Attempt 3" and "The two references, approved and studied" in plans/03 Thunder Fall - retime.md), not from attempt 2's file.
  python tools/thunder_keys3.py  ->  out/ladder/thunder_keys3.luau   (Blender's python, from study/masterclass)
Attempt 2 failed because the dive was three clips handed on with no path through space: the flip clip ends with the arms up and back, the
slam clip starts with the fist on the floor, so the arm swung 6 studs in two frames and he seemed to hang, then arrive.
This attempt designs the paths FIRST and fits the clips to them:
  - the torso falls on one gravity arc from the hang (132) to contact (158);
  - Air Down's flip plays inside the fall, and one added whole-body pitch, growing smoothly from 136, turns him so that from about 148 his
    right arm points along his own fall: he arrives FIST FIRST, the fist the lowest part of him from about 152;
  - at contact the fist is planted and the body comes down behind it into Downslam's slam (158 to 164), then holds;
  - the stand is Downslam's rise slowed to fill 176 to 198 (it rises in 12 source frames, read by the reviewer as a snap);
  - the hang breathes: the held top pose of the jump gets one slow whole-body layer (chest turns about 7 degrees and tips about 3, the
    legs swing against it, the head counters), as Thor's hang is one pose kept alive by small chest turns. This layer is the only typed
    motion and stays an Eclipse layer-sized change.
Beats and sources: crouch 6..30 Downslam 0..25 (its chest stays upright, measured: no turn at all); launch 30..44 redcube 39..50; hang
44..132 redcube 50..58 plus the breath; flip 132..146 Air Down 11..39 (ends upright, arms overhead); 146..158 ONE hammer stroke: keyed only at its
two ends so Eclipse's single curve per joint swings the arm from overhead into the floor while he falls; slam 158..176 Downslam 33..45; stand 176..198 Downslam 45..63; settle
198..204 Downslam 63..75."""
import gzip, json, math, os, sys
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
UP, TOPF, GO, FLIPPED, HIT, LAND, RISE, STOOD, END = 30, 44, 132, 146, 158, 164, 176, 198, 204
TOP = 15.2          # torso height in the hang, rig space (the rig's root is 3 studs over the floor)
FIST_AT = np.array([0.6, -2.9, -9.8])   # where the fist meets the floor (rig space): 7 studs short of the target at -17
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
def lerp(a, b, u): return a + (b - a) * u

# ---- which clip frame plays on each output frame
def source(f):
    if f <= 26: return DOWN, 25 * ease((f - 6) / 20.)
    if f <= UP: return DOWN, 25 + (f - 26) * .25
    if f <= TOPF: return RED, lerp(39, 50, (f - UP) / (TOPF - UP))
    if f <= GO: return RED, lerp(50, 58, ease((f - TOPF) / (GO - TOPF)))
    if f <= FLIPPED: return AIR, lerp(11, 39, (f - GO) / (FLIPPED - GO))
    if f <= HIT: return (AIR, 39) if f < HIT else (DOWN, 33)
    if f <= LAND: return DOWN, 33
    if f <= RISE: return DOWN, lerp(33, 45, (f - LAND) / (RISE - LAND))
    if f <= STOOD: return DOWN, lerp(45, 63, ease((f - RISE) / (STOOD - RISE)))
    return DOWN, lerp(63, 75, (f - STOOD) / (END - STOOD))

def rot_about(axis, deg, centre):
    a = math.radians(deg); x, y, z = axis / np.linalg.norm(axis); c, s = math.cos(a), math.sin(a)
    m = np.eye(4); m[:3, :3] = [[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]]
    t = np.eye(4); t[:3, 3] = centre; ti = np.eye(4); ti[:3, 3] = -np.array(centre)
    return t @ m @ ti
def raw(f):
    c, s = source(f); return {p: m.copy() for p, m in c.pose(s / 60).items()}
def at(w, pos):
    d = np.array(pos) - w["Torso"][:3, 3]
    for p in w: w[p][:3, 3] += d
    return w
def fist(w): return (w["Right Arm"] @ [0, -1, 0, 1])[:3]
def shoulder(w): return (w["Right Arm"] @ [0, .5, 0, 1])[:3]
def fist_down(w):
    """Downslam's fist stops short of the floor on this body: turn the right arm about its shoulder until the fist reaches it"""
    arm = w["Right Arm"]; sh = shoulder(w); best = None
    for d in np.arange(-70, 70.5, .5):
        m = rot_about(np.array([1., 0, 0]), d, sh) @ arm; tip = (m @ [0, -1, 0, 1])[:3]
        score = abs(tip[1] - FIST_AT[1]) + (0 if tip[2] < sh[2] else 5)
        if best is None or score < best[0]: best = (score, m)
    w["Right Arm"] = best[1]; return w

# ---- the dive, path first: the torso falls on one gravity arc; the flip ends upright at 150; Downslam's drive (fist up, then down) plays
# over the last 8 frames while he still falls; the body tips forward by PITCH (growing from 148) so the fist touches before the feet.
# After contact the body turns back upright ABOUT THE PLANTED FIST, so the fist stays put while his weight comes down behind it.
def path(f, yc, zc):
    u = (f - GO) / (HIT - GO); return np.array([0., (TOP + .3) * (1 - u * u) + yc * u * u, zc * u ** 1.5])
def tip(f, pitch):
    if f < 148: return 0.
    if f <= HIT: return pitch * ease((f - 148) / (HIT - 148))
    return pitch * (1 - ease((f - HIT) / (LAND - HIT)))
def feet_y(w): return min((w[l] @ [0, -1, 0, 1])[1] for l in ("Right Leg", "Left Leg"))
def dive(f, pitch, yc, zc):
    w = raw(f)
    if f == HIT: w = fist_down(at(w, (0., 0., 0.)))
    w = at(w, path(f, yc, zc)); c = w["Torso"][:3, 3].copy()
    r = rot_about(np.array([1., 0, 0]), -tip(f, pitch), c)   # sign chosen so a positive pitch tips the head and fist forward and down
    return {q: r @ m for q, m in w.items()}
def contact(pitch):
    """where the torso must be at 158 so the corrected fist is on FIST_AT, and how far the feet are above the floor then"""
    yc, zc = -1.1, -8.2
    for _ in range(5):
        w = dive(HIT, pitch, yc, zc); off = fist(w) - w["Torso"][:3, 3]; yc, zc = (FIST_AT - off)[1], (FIST_AT - off)[2]
    w = dive(HIT, pitch, yc, zc); return yc, zc, feet_y(w) - FIST_AT[1]
for PITCH in range(0, 61, 2):
    yc, zc, gap = contact(PITCH)
    if gap >= .15: break
def breath(w, f):
    """the hang kept alive: one slow whole-body layer, faded in and out over 10 frames"""
    k = min(ease((f - TOPF) / 10), ease((GO - f) / 10))
    if k <= 0: return w
    t = (f - TOPF) / 60; ph = 2 * math.pi * t / 1.3; c = w["Torso"][:3, 3].copy()
    r = rot_about(np.array([0., 1, 0]), 7 * k * math.sin(ph), c) @ rot_about(np.array([1., 0, 0]), 3 * k * math.sin(ph + 1.2), c)
    w = {p: r @ m for p, m in w.items()}
    for leg, sg in (("Right Leg", 1), ("Left Leg", -1)):
        hip = (w[leg] @ [0, 1, 0, 1])[:3]; w[leg] = rot_about(np.array([1., 0, 0]), sg * 8 * k * math.sin(ph + .6), hip) @ w[leg]
    neck = (w["Head"] @ [0, -.5, 0, 1])[:3]; w["Head"] = rot_about(np.array([0., 1, 0]), -4 * k * math.sin(ph + .4), neck) @ w["Head"]
    return w

def pose(f):
    if GO <= f <= HIT: return dive(f, PITCH, yc, zc)
    w = raw(f); t = w["Torso"][:3, 3].copy()
    if f < GO:
        if f <= UP: y = t[1]
        elif f <= TOPF: u = (f - UP) / (TOPF - UP); y = TOP * (1 - (1 - u) ** 2.4)
        else: y = TOP + .3 * ease((f - TOPF) / (GO - TOPF))
        w = at(w, (0., y, 0.)); return breath(w, f)
    # after contact: the body stays where it landed (one offset, taken from the slam pose at contact), so the stand rises in place
    w = fist_down(at(w, (0., t[1], 0.))) if f <= STOOD else at(w, (0., t[1], 0.))
    for q in w: w[q][:3, 3] += ANCHOR
    r = rot_about(np.array([1., 0, 0]), -tip(f, PITCH), FIST_AT)
    return {q: r @ m for q, m in w.items()}
_w = fist_down(at(DOWN.pose(33 / 60), (0., DOWN.pose(33 / 60)["Torso"][1, 3], 0.)))
ANCHOR = FIST_AT - fist(_w)

STAND = {p: REST[p][0] @ np.linalg.inv(REST[p][1]) for p in PARTS}
def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
FRAMES = [0, 6, 10, 14, 18, 22, 26, 30, 34, 37, 40, 44, 52, 60, 70, 80, 90, 100, 110, 120, 132, 136, 140, 143, 146, 158, 161, 164, 170, 176, 180, 184, 188, 192, 196, 198, 201, 204]
keys = {p: [] for p in PARTS}
for f in FRAMES:
    j = joints(pose(f))
    for p in PARTS: keys[p].append((f, j[p]))
# ---- the hammer stroke goes OVER THE FRONT: Air Down leaves the arm up and BEHIND, so the shortest turn to the floor would swing it down behind
# and through the body (measured: the fist 0.5 studs inside him from 153 to 156). Two extra Right Arm keys, set relative to the chest, carry
# it over the top: overhead and a little forward at 150, straight forward at 154, then into the floor at 158.
def arm_at(angle):
    """the right arm's joint with the arm swung `angle` degrees from hanging, forward and up (0 down, 90 forward, 180 overhead)"""
    w = {q: m.copy() for q, m in STAND.items()}; sh = np.array([1., .5, 0])
    for sgn in (1, -1):
        r = rot_about(np.array([1., 0, 0]), sgn * angle, sh); m = r @ w["Right Arm"]
        if angle < 1 or (m @ [0, -1, 0, 1])[2] < -.1 or angle > 179: break
    w["Right Arm"] = m; return joints(w)["Right Arm"]
def arm_angle(w):
    t = np.linalg.inv(w["Torso"]); d = (t @ np.append(fist(w), 1))[:3] - (t @ np.append(shoulder(w), 1))[:3]
    return math.degrees(math.atan2(-d[2], -d[1])) % 360
print("right arm from the chest: at 146 %.0f deg, at 158 %.0f deg (0 down, 90 forward, 180 up, 270 back)" % (arm_angle(pose(146)), arm_angle(pose(158))))
keys["Right Arm"] = sorted(keys["Right Arm"] + [(150, arm_at(168)), (154, arm_at(100))], key=lambda k: k[0])
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])
os.makedirs("out/ladder", exist_ok=True)
with open("out/ladder/thunder_keys3.luau", "w", encoding="utf-8", newline="\n") as o:
    o.write("return {\n")
    for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(m)) for f, m in keys[p])))
    o.write("}\n")

# ---- checks printed for the plan: the paths, the fist leading, no jump bigger than the frames before it
print("contact: torso at y %.2f z %.2f (rig), fist planted at %s, forward tip %d deg, feet %.2f over the floor at contact" % (yc, zc, FIST_AT, PITCH, contact(PITCH)[2]))
print("frame | torso y z | fist y z | fist lowest part? | total pitch (clip+extra) | fist moved this frame")
prev = None
for f in [130, 132, 136, 140, 143, 146, 158, 160, 162, 164]:
    w = pose(f); t = w["Torso"][:3, 3]; h = fist(w)
    low = min((w[p] @ [0, -1 if "Leg" in p or "Arm" in p else 0, 0, 1])[1] for p in PARTS)
    up = w["Torso"][:3, 1]; pitch = math.degrees(math.atan2(-up[2], up[1]))
    step = 0 if prev is None else np.linalg.norm(h - prev); prev = h
    print("%3d | %6.2f %6.2f | %6.2f %6.2f | %s | %6.0f | %.2f" % (f, t[1], t[2], h[1], h[2], "yes" if h[1] <= low + .05 else " - ", pitch, step))
for f in (0, 26, 30, 44, 88, 132, 164, 176, 186, 198, 204):
    w = pose(f); print("%3d torso y %.2f z %.2f" % (f, w["Torso"][1, 3], w["Torso"][2, 3]))
print("keys per part", len(keys["Torso"]))
