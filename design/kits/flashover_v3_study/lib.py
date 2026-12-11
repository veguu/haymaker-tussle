"""Flashover attacker plan v3: shared maths for the pose study.
Attacker root space (= Ultimates rel "attacker"): x his right, y up (root at 0, floor -3), -z toward the target.
fk conventions (study/masterclass/tools/fk.py): Torso (turn + = right shoulder forward, lean forward, lean right, x, y, z of
its centre); arms (forward, out to own side, round, slide x y z in torso space); Head (turn + = to his left, nod down, tip)."""
import sys, os, json, itertools
import numpy as np
ROOT = r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle"
sys.path.insert(0, os.path.join(ROOT, "study", "masterclass", "tools"))
sys.path.insert(0, os.path.join(ROOT, "gold", "tools"))
sys.path.insert(0, os.path.join(ROOT, "gold", "anim"))
import fk, steps, flowcopy as FC  # noqa
R = fk.R
np.set_printoptions(precision=3, suppress=True)
FLOOR = -3.0
PARTS = fk.PARTS

# ---- the Inferno stance, InfStance key 0 (AnimClipsKitStyles.luau line 16), copied, as world parts and fk numbers
ST = {"Torso": (9.15, -4.05, -23.68, 0, 0, -0.1), "Head": (-4.52, 2.44, 21, 0, 0, 0),
      "Right Arm": (-11.94, 17.67, 157.89, 0.53, -0.61, -0.47), "Left Arm": (-11.17, -18.75, -151.26, -0.82, -0.58, -0.48),
      "Right Leg": (-14.36, 10.45, 2.74, 0.08, 0.26, -0.06), "Left Leg": (-5.18, 14.71, -34.08, 0.17, 0.11, -0.04)}
def _tf(v):
    m = np.eye(4); m[:3, :3] = fk.rx(v[0]) @ fk.ry(v[1]) @ fk.rz(v[2]); m[:3, 3] = v[3:6]; return m
def stance_world():
    w = {}
    for part, (parent, c0, _) in R.JOINTS.items():
        base = w[parent] if parent else np.eye(4)
        w[part] = base @ c0 @ _tf(ST[part]) @ R.INVERSE[part]
    return w
SW = stance_world()
SF = fk.read(SW)

def P(m, v): return (m @ np.array([*v, 1.0]))[:3]
def yawdeg(v): return float(np.degrees(np.arctan2(-v[0], -v[2])))   # + = to his left of straight ahead
def hand(w, side="Right Arm"): return P(w[side], (0, -1, 0))
def chest_yaw(w): f = -w["Torso"][:3, 2]; return yawdeg(f)

# ---- boxes: half sizes as the brief gives them (torso 2x2x1, head 1.2x1x1.2, limbs 1x2x1)
HALF = {"Torso": (1, 1, .5), "Head": (.6, .5, .6), "Right Arm": (.5, 1, .5), "Left Arm": (.5, 1, .5), "Right Leg": (.5, 1, .5), "Left Leg": (.5, 1, .5)}
def _grid(h, n=(7, 13, 7)):
    return np.array([[x, y, z, 1] for x in np.linspace(-h[0], h[0], n[0]) for y in np.linspace(-h[1], h[1], n[1]) for z in np.linspace(-h[2], h[2], n[2])]).T
GR = {p: _grid(h) for p, h in HALF.items()}
LOW = {p: GR[p][:, GR[p][1] < 0.1] for p in ("Right Arm", "Left Arm")}     # act.check's "fist end" (lower half of the arm)
HEM = {p: GR[p][:, GR[p][1] < 0.75] for p in ("Right Leg", "Left Leg")}    # a leg below its top quarter (the hip joint touches by design)
def headbox(w):
    """the Head part's box: fk's Head part centre is 0.5 over the neck; the brief's head is 1.2 x 1 x 1.2"""
    return w["Head"]
def depth(w, a, b, pts=None):
    """deepest point of a (its grid) inside box b, studs; negative = clear by that much (from a's surface grid)"""
    g = GR[a] if pts is None else pts
    q = np.linalg.inv(w[b]) @ w[a] @ g
    inside = np.min([HALF[b][i] - np.abs(q[i]) for i in range(3)], axis=0)
    return float(inside.max())
PAIRS = list(itertools.combinations(PARTS, 2))
def overlaps(w):
    o = {}
    for a, b in PAIRS:
        if {a, b} == {"Torso", "Head"}: continue                     # neck: touching by design
        if b in ("Right Arm", "Left Arm") and a == "Torso": a, b = b, a
        if a == "Torso" and b in ("Right Leg", "Left Leg"): a, b = b, a
        if b == "Torso" and a in ("Right Arm", "Left Arm"):
            o[a + "|Torso(low half)"] = depth(w, a, "Torso", LOW[a]); continue
        if b == "Torso" and a in ("Right Leg", "Left Leg"):
            o[a + "|Torso(below hip)"] = depth(w, a, "Torso", HEM[a]); continue
        o[a + "|" + b] = max(depth(w, a, b), depth(w, b, a))
    return o

# ---- the knee rule as knees.py measures it, and soles
CORN = [(x, -1, z) for x in (-.5, .5) for z in (-.5, .5)]
def knee(w, part):
    m = w[part]; top, sole = P(m, (0, 1, 0)), P(m, (0, -1, 0)); way = -m[:3, 2].copy(); way[1] = 0
    return float(np.dot(sole - top, way / max(np.linalg.norm(way), 1e-6)))
def lowest(w, part): return min(P(w[part], c)[1] for c in CORN)
def loose(w, part):
    q = (np.linalg.inv(w['Torso']) @ w[part] @ np.array([0, 1, 0, 1]))[:3]; return float(np.linalg.norm(np.maximum(np.abs(q) - [1, 1, .5], 0)))
def hip(w, side): return P(w["Torso"], (side * .5, -1, 0))
def sole(w, part): return P(w[part], (0, -1, 0))

# ---- curves: one continuous curve per joint (flowcopy.joint), legs from footprints (steps.legs) as strike.make does,
# but WITHOUT make()'s automatic hip drop: the torso height is keyed, and a leg that cannot reach is reported.
def legs2(Ts, prints, floor=-3., share=.5, lift_max=.7):
    """steps.legs, line for line, with the swing foot's lift capped at lift_max (the plan's foot-rig arc height)"""
    SM, yaw, leg = steps.SM, steps.yaw, steps.leg; out = {}
    for side, n in ((1, "Right Leg"), (-1, "Left Leg")):
        Pp = prints[side]; rows = []
        for t, T in enumerate(Ts):
            k = max([i for i, p in enumerate(Pp) if p[0] <= t] or [0]); a = Pp[k]
            turn = lambda p, q: p[4] + share * ((yaw(Ts[min(t, p[1])]) - yaw(Ts[min(max(p[0], 0), len(Ts) - 1)]) + np.pi) % (2 * np.pi) - np.pi)
            if t <= a[1] or k + 1 >= len(Pp): rows.append(leg(T, side, (a[2], a[3]), turn(a, t), floor)); continue
            b = Pp[k + 1]; u = (t - a[1]) / max(b[0] - a[1], 1); s = SM(u); w = np.sin(np.pi * u); far = np.hypot(b[2] - a[2], b[3] - a[3])
            h = turn(a, t); dh = (b[4] - h + np.pi) % (2 * np.pi) - np.pi
            rows.append(leg(T, side, (a[2] + (b[2] - a[2]) * s, a[3] + (b[3] - a[3]) * s), h + dh * s, floor, lift=w * min(lift_max, .15 + .2 * far), knee=.45 * w))
        out[n] = rows
    return out
def body(tr, prints, end, share=.5, lift_max=.7):
    J = {p: FC.joint([(f, v, p) for f, v in tr[p]], end) for p in PARTS[:4]}; W = []
    for t in range(end + 1):
        w = {}
        for p in PARTS[:4]:
            M = R.to_matrix(J[p][t][0], (0, 0, 0))[:3, :3]; a, b = fk.PIV[p]; m = np.eye(4); m[:3, :3] = M
            m[:3, 3] = np.array(a, float) + J[p][t][1] - M @ np.array(b, float); w[p] = m if p == "Torso" else w["Torso"] @ m
        W.append(w)
    P_ = {s: [(a, b, x, z, np.radians(h)) for a, b, x, z, h in v] for s, v in prints.items()}
    L = legs2([w["Torso"] for w in W], P_, share=share, lift_max=lift_max)
    for i, w in enumerate(W):
        for p in ("Right Leg", "Left Leg"):
            m = L[p][i].copy(); low = min(P(m, c)[1] for c in CORN)
            if low < FLOOR: m[1, 3] += FLOOR - low          # the foot rig stands the sole ON the floor: no corner below it
            w[p] = m
    return W
def pose_world(nums, legs=None):
    w = fk.world(nums)
    if legs:
        for p, m in legs.items(): w[p] = m
    return w

# ---- a clip json the repo's checks read (r6_clips.Clip): every frame a key, Linear
def to_clip(W, name):
    keys = []
    for i, w in enumerate(W):
        poses = {}
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            T = np.linalg.inv(base @ c0) @ w[part] @ c1
            poses[part] = {"cf": [*map(float, T[:3, 3]), *map(float, T[:3, :3].reshape(-1))], "style": "Linear", "dir": "In"}
        keys.append({"t": i / 60, "poses": poses})
    return {"id": name, "name": name, "file": "v3", "owner": "Attacker", "priority": 2, "loop": False, "keys": keys}

# ---- simple camera: screen position (-1..1 inside the frame) of a point
def screen(cam, look, p, fov, aspect=16 / 9):
    cam, look, p = map(np.asarray, (cam, look, p))
    f = look - cam; f = f / np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    q = p - cam; dep = q @ f
    if dep <= 0.05: return None
    half = dep * np.tan(np.radians(fov) / 2)
    return float(q @ r / half / aspect), float(q @ u / half), float(dep)
def ray_box(o, d, m, half):
    Rm = m[:3, :3]; c = m[:3, 3]; lo = Rm.T @ (o - c); ld = Rm.T @ d; t0, t1 = 1e-4, 0.999
    for k in range(3):
        if abs(ld[k]) < 1e-9:
            if abs(lo[k]) > half[k]: return None
            continue
        a = (-half[k] - lo[k]) / ld[k]; b = (half[k] - lo[k]) / ld[k]
        if a > b: a, b = b, a
        t0 = max(t0, a); t1 = min(t1, b)
        if t0 > t1: return None
    return t0
