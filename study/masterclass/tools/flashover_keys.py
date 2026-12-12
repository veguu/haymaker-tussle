"""Flashover re-stage (design/kits/flashover_restage_plan.md): the two bodies as KEYS FOR ECLIPSE ANIMATOR.
Nothing is animated here: each body is ONE real clip carried onto Flashover's frames with a time map, to be keyed into Eclipse,
edited there (foot lock, life in the hold, the throw) and baked there.
  python tools/flashover_keys.py  ->  out/flashover/attacker_keys.luau, out/flashover/target_keys.luau   (from study/masterclass)
Sources (measured with tools/flashover_sources.py):
  attacker  the owner's "DashM1" (115849418704295): lies forward with the fist behind (its frames 0..6), coils deepest at 10,
            the arm is out by 16 and stays out to 40.
  target    "HeavyHitAnim" (Combat_System place): pushed back 0.57 studs by its frame 6, comes back onto the blow and settles by 21.
            Its step back (frames 24 on) is not used: the target does not travel until the release.
Typed here and nowhere else: WHEN (the frame numbers below, starting values from the plan). Both clips stay in place, about
their own root: where the roots travel is keyed in Eclipse on the rigs, not here.
Not covered by any clip: the target thrown (after RELEASE). The file stops at the last held pose."""
import gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)),
        "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)), "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
STAND = {p: REST[p][0] @ np.linalg.inv(REST[p][1]) for p in PARTS}
# The light (frames 0..18) holds DashM1's own first frame. Tried and dropped (2026-12-06): both Inferno stances. The game's
# InfStance (Config/AnimClipsKitStyles) stands on its lead heel 0.85 studs in front of the knee and its blend into the dash
# puts the right arm through the body; ClassIdleClips' Inferno (never played in the game) has the left foot 0.48 in front.
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolbox_anims")
tool = json.load(gzip.open(os.path.join(T, "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
DASH = R.Clip(next(x for x in tool if str(x.get("name")) == "DashM1"))
HURT = R.Clip(next(x for x in json.load(open("out/clips.json", encoding="utf-8")) if x["name"] == "HeavyHitAnim"))

# the beats, in frames at 60 a second from the press
GO, ARRIVE, COCKED, HIT, BOOM, RELEASE, WIDE, END = 18, 33, 43, 47, 101, 119, 143, 176
settle = lambda u: 1 - (1 - min(1., max(0., u))) ** 2   # quick at first, slowest at the end: the coil is deepest on its last frame

# Rebuild 4 (2026-12-06, the owner picked "B: re-key guard arm"). Option A (DashM1 + Punch1) was dropped before keying:
# Punch1 moves only its torso and right arm. DashM1 moves all six parts, so it carries the whole body again: the punch lands
# on its frame 15 (full reach, the last frame before its guard forearm is deep in the chest) and the body holds 15. Only the
# GUARD ARM is re-keyed: it follows the clip to the punch's start (its frame 10, clean), then over the four frames of the
# punch swings back to hang beside the body, BACK degrees behind the hip (the counter-pull as the chest throws the fist),
# and stays there. The arm's own rest pose turned back is the one typed pose here; its life is keyed in Eclipse.
CONTACT, BACK = 15., -20.
SWING = float(os.environ.get("SWING", 37))   # the guard arm starts down at this frame
def dash_src(f):
    if f <= GO: return 0.
    if f <= ARRIVE: return 6. * (f - GO) / (ARRIVE - GO)                  # lies into the dash
    if f <= COCKED: return 6. + 4. * settle((f - ARRIVE) / (COCKED - ARRIVE))  # the fist held back, still winding
    if f <= HIT: return 10. + (CONTACT - 10.) * (f - COCKED) / (HIT - COCKED)  # the punch: five source frames in four
    return CONTACT                                                        # buried: the body holds the contact frame
def quat(m):
    w = np.sqrt(max(1e-12, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    return np.array([w, (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w)])
def mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def mix(a, b, u):
    qa, qb = quat(a[:3, :3]), quat(b[:3, :3])
    if qa @ qb < 0: qb = -qb
    m = np.eye(4); m[:3, :3] = mat(qa * (1 - u) + qb * u); m[:3, 3] = a[:3, 3] * (1 - u) + b[:3, 3] * u; return m
def turned(back, out):
    """the left arm's rest turned about the shoulder in torso space: BACK degrees behind the hip, OUT degrees to the side"""
    c0 = REST["Left Arm"][0]; p = c0[:3, 3]; a, b = np.radians(back), np.radians(-out)
    X = np.eye(4); X[:3, :3] = [[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]
    Z = np.eye(4); Z[:3, :3] = [[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]]
    T1, T2 = np.eye(4), np.eye(4); T1[:3, 3] = p; T2[:3, 3] = -p
    return np.linalg.inv(c0) @ T1 @ X @ Z @ T2 @ c0
def guard(): return turned(BACK, 0)
OUTWARD = float(os.environ.get("OUTWARD", 45))   # how far out to the side the guard arm passes on its way down, clear of the thigh
def world(j):
    w = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        w[p] = parent @ c0 @ j[p] @ np.linalg.inv(c1)
    return w
class Joined:
    """Flashover's attacker by OUTPUT frame: pose(f / 60)"""
    def pose(self, t):
        f = t * 60; w = DASH.pose(dash_src(f) / 60)
        if f <= SWING: return w
        u = min(1., (f - SWING) / (HIT - SWING)); u = u * u * (3 - 2 * u)
        j = joints(w); a = j["Left Arm"]
        j["Left Arm"] = mix(mix(a, turned(BACK / 2, OUTWARD), min(1., u * 2)), guard(), max(0., u * 2 - 1)); return world(j)
def attacker(f): return f

def target(f):
    """source frame of HeavyHitAnim for output frame f"""
    if f <= HIT: return 0.
    if f <= HIT + 4: return 6. * (f - HIT) / 4.                          # knocked back in four frames
    return 6. + 15. * min(1., (f - HIT - 4) / (BOOM - HIT - 4))                 # comes back onto the fist at one slow speed, so it is still arriving at the boom

def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])

def write(name, clip, source, frames, first_stand):
    keys = {p: [] for p in PARTS}
    rows = ([(0, STAND)] if first_stand else []) + [(f, clip.pose(source(f) / 60)) for f in frames]
    for f, w in rows:
        j = joints(w)
        for p in PARTS: keys[p].append((f, j[p]))
    os.makedirs("out/flashover", exist_ok=True)
    with open("out/flashover/%s_keys.luau" % name, "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(m)) for f, m in keys[p])))
        o.write("}\n")
    print(name, "keys per part", len(rows))
    for f, w in rows:
        t = w["Torso"]; fist = (w["Right Arm"] @ [0, -1, 0, 1])[:3]
        print("  f%3d src %5.1f torso y %5.2f z %5.2f yaw %6.1f | right fist %5.2f %5.2f %5.2f" % (f, source(f), t[1, 3], t[2, 3], np.degrees(np.arctan2(t[0, 2], t[2, 2])), *fist))

write("attacker", Joined(), attacker, [0, GO, 21, 24, 27, 30, ARRIVE, 35, 37, 39, 41, COCKED, 44, 45, 46, HIT, END], False)
write("target", HURT, target, [0, HIT, 48, 49, 50, 51, 55, 60, 68, 76, 84, 92, BOOM, RELEASE], False)
