"""Flashover re-stage build 7, a rebuild of build 6 with the impact carried through (design/kits/flashover_restage_plan.md, "Build 6 plan: teleport and gut punch"): the attacker as
KEYS FOR ECLIPSE ANIMATOR. Nothing is animated here: the body is ONE real clip carried onto Flashover's frames with a time map.
  python tools/flashover_keys7.py  ->  out/flashover/attacker7_keys.luau   (run from study/masterclass)
Source: the toolbox clip "Punch2" (107095354160034), a left straight whose front foot really lifts and lands about 1.3 studs forward
while the torso whips through 120 degrees; contact on its frame 8. MIRRORED here to the right hand (the owner's blue-punch reference,
Sorcerer Battlegrounds Yuji `YSf3yNcJFyA`, drives the right fist into the stomach).
Typed here and nowhere else: WHEN (the time map) and ONE whole-body tilt: the body leans LEAN degrees further forward about the
planted front foot from the punch on, which brings the fist from chest height (2.98) down to the stomach. The tilt is a third of the
way to the reference's bent-over look (the owner's "do not jump to extremes"). The legs are foot-locked in Eclipse afterwards
(the tilt lifts the rear foot), the root travel is keyed there on the Master Control track, and the body is hidden by the camera
pipeline's vanish switch from GO until it reappears."""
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
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "toolbox_anims")
tool = json.load(gzip.open(os.path.join(T, "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
SRC = R.Clip(next(x for x in tool if str(x.get("id")) == "107095354160034"))

GO, ARRIVE, COCKED, HIT, BOOM, RELEASE, WIDE, END = 18, 33, 43, 47, 101, 119, 143, 176
APPEAR = 42                                     # the body is seen again from here (hidden GO..APPEAR)
CONTACT = 8.                                    # Punch2's contact frame
LEAN = float(os.environ.get("LEAN", 8))         # extra forward lean at the punch, degrees (with DROP, the fist lands at about 2.3 above the floor)
DROP = float(os.environ.get("DROP", .25))   # the whole body sinks this much: a low fighter (the blue punch), and a leaning body's rear hip
                                            # must be under 2 studs (an R6 leg) for that foot to reach the floor
PRESS = float(os.environ.get("PRESS", .25))   # build 7: the lean carries on this share of LEAN through the impact (8 -> 10 degrees)
PRESS2 = .1                                     # and this share more by the boom (10 -> 10.8)
CARRY = float(os.environ.get("CARRY", 1.))     # source frames the clip carries on after the contact
CARRYF = float(os.environ.get("CARRYF", 6))    # over this many frames (leaves the contact at a third of the whip speed)

M = np.diag([-1., 1, 1, 1])
SWAP = {"Right Arm": "Left Arm", "Left Arm": "Right Arm", "Right Leg": "Left Leg", "Left Leg": "Right Leg"}
def mirrored(f):
    w = SRC.pose(min(f, SRC.length * 60) / 60)
    return {SWAP.get(p, p): M @ m @ M for p, m in w.items()}

def src(f):
    """source frame of Punch2 for output frame f"""
    if f <= GO: return 0.
    if f <= APPEAR: return 3. * (f - GO) / (APPEAR - GO)              # hidden: only so the body is coiled where it reappears
    if f <= HIT: return 3. + (CONTACT - 3.) * (f - APPEAR) / (HIT - APPEAR)   # the whip and step at the clip's own speed
    # build 7: the impact slows the body over CARRYF frames instead of stopping it on the contact frame (build 6 went from the clip's
    # full speed to 0.007 source frames a frame there: flowcheck's "dead stop"). It leaves the contact at a third of the whip's speed
    # and eases out, the clip's own press-through (the fist twists in a little as the hips keep turning). The fist stays buried.
    if f <= HIT + CARRYF: return CONTACT + CARRY * (1 - (1 - (f - HIT) / CARRYF) ** 2)
    if f <= BOOM: return CONTACT + CARRY + .2 * (1 - (1 - (f - HIT - CARRYF) / (BOOM - HIT - CARRYF)) ** 2)
    if f <= RELEASE: return CONTACT + CARRY + .2 + .6 * (f - BOOM) / (RELEASE - BOOM)
    # the arm carries through as the target leaves, and the body settles still turned into the blow. Not back to the clip's neutral
    # stand (its frame 18): with both feet locked, that turn put the rear foot 0.27 in front of its hip (the clip shuffles it).
    if f <= WIDE: return CONTACT + CARRY + .8 + (3.5 - CARRY - .8) * (f - RELEASE) / (WIDE - RELEASE)
    return CONTACT + 3.5 + .8 * (1 - (1 - (f - WIDE) / (END - WIDE)) ** 2)

def lean_at(f):
    """how much of LEAN is applied: none in the stance, all of it from the contact, eased back half after the release"""
    s = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
    if f <= APPEAR: return 0.
    # build 7: the lean speeds up INTO the contact (ease in, fastest on the hit), not a smoothstep that arrives at rest on it
    if f <= HIT: return ((f - APPEAR) / (HIT - APPEAR)) ** 2
    # then the weight carries on through the target with the impact (eased out over the carry), and keeps driving slowly to the boom
    if f <= HIT + CARRYF: return 1. + PRESS * (1 - (1 - (f - HIT) / CARRYF) ** 2)
    if f <= BOOM: return 1. + PRESS + PRESS2 * (1 - (1 - (f - HIT - CARRYF) / (BOOM - HIT - CARRYF)) ** 2)
    top = 1. + PRESS + PRESS2
    if f <= RELEASE: return top
    return top - (top - .5) * s((f - RELEASE) / (END - RELEASE))

PIVOT = (mirrored(CONTACT)["Right Leg"] @ [0, -1, 0, 1])[:3]        # the planted front foot at contact, root space
def tilt(deg):
    a = np.radians(deg); X = np.eye(4); X[1:3, 1:3] = [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]
    T1, T2 = np.eye(4), np.eye(4); T1[:3, 3] = PIVOT; T2[:3, 3] = -PIVOT
    return T1 @ X @ T2

FLOOR = -3.   # root space: the HumanoidRootPart is 3 studs above the floor
def plant(w, leg, height=0.):
    """swing the leg about the top of the leg (forward/back, about the torso's right axis) until the foot is on the floor:
    the foot lock. A leg that cannot reach the floor (hip over 2 studs up) keeps the clip's angle."""
    # swing about the level axis across the line from the top of the leg to the foot: the foot only moves straight out from (or in
    # toward) the hip, never sideways. (Swinging about the torso's right axis dragged the foot 1.4 studs sideways in the whip.)
    m = w[leg]; top = (m @ [0, 1, 0, 1])[:3]; foot = (m @ [0, -1, 0, 1])[:3]
    d = foot - top; d[1] = 0
    ax = np.cross([0, 1, 0], d) if np.linalg.norm(d) > .05 else w["Torso"][:3, 0].copy()
    ax = ax / np.linalg.norm(ax)
    def at(phi):
        c, s = np.cos(phi), np.sin(phi); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        Rm = np.eye(3) + s * K + (1 - c) * K @ K; X = np.eye(4); X[:3, :3] = Rm; X[:3, 3] = top - Rm @ top
        return X @ m
    h = lambda phi: (at(phi) @ [0, -1, 0, 1])[1] - FLOOR - height
    if abs(h(0)) < .02: return m
    best = None
    for lo, hi in ((0, .9), (0, -.9)):         # search both swing directions, keep the smaller swing
        if h(lo) * h(hi) > 0: continue
        for _ in range(40):
            mid = (lo + hi) / 2
            if h(lo) * h(mid) <= 0: hi = mid
            else: lo = mid
        if best is None or abs(mid) < abs(best): best = mid
    return m if best is None else at(best)

def lock(m, target, heading):
    """the foot lock: the foot end sits on TARGET, pointing along HEADING (a planted foot does not twist), and the leg points from it
    to where the top of the leg is. If the hip is not exactly a leg (2 studs) away, the leg slides at the hip by the difference
    (R6 parts may slide when that looks more real)."""
    top = (m @ [0, 1, 0, 1])[:3]; u = top - target; u = u / np.linalg.norm(u)
    fw = heading - (heading @ u) * u; fw = fw / np.linalg.norm(fw)
    o = np.eye(4); o[:3, 1] = u; o[:3, 2] = -fw; o[:3, 0] = np.cross(u, -fw); o[:3, 3] = target + u * 1.
    return o
def heading_of(m):
    h = -m[:3, 2].copy(); h[1] = 0; return h / np.linalg.norm(h)

def carried(f):
    w = mirrored(src(f)); X = tilt(LEAN * lean_at(f)); X[1, 3] -= DROP
    return {p: X @ m for p, m in w.items()}
def foot(m): return (m @ [0, -1, 0, 1])[:3]
# where each foot is pinned, and from when: both in the stance; the rear (left) foot from the reappearing frame, through the step;
# the front (right) foot from the contact, where the clip's own step lands. Between GO and APPEAR the body is hidden.
def pin(leg, a, b):
    m = plant(carried(a), leg); t = foot(m); t[1] = FLOOR; return (leg, a, b, t, heading_of(m))
PINS = [pin("Right Leg", 0, GO), pin("Left Leg", 0, GO), pin("Left Leg", APPEAR, END), pin("Right Leg", HIT, END)]

def clearance(f, leg):
    """how high the clip's own foot is off its floor at output frame f (Punch2's floor is its root's -3, where its feet stand at the end)"""
    return max(0., 3 + foot(mirrored(src(f))[leg])[1])
def world(f):
    w = carried(f)
    # build 7: the stepping (front) foot keeps the clip's own height above the floor until it lands. The crouch (DROP) lowers the
    # body; applied to an airborne foot it put the foot on the floor a frame early and it skidded 0.55 studs into the plant.
    if APPEAR <= f < HIT: w["Right Leg"] = plant(w, "Right Leg", clearance(f, "Right Leg"))
    for leg, a, b, target, heading in PINS:
        if a <= f <= b: w[leg] = lock(w[leg], target, heading)
    return w

def hip_gap(w, leg):
    """how far the top of the leg has slid off its place under the torso"""
    side = 1 if leg[0] == "R" else -1
    return np.linalg.norm((w[leg] @ [0, 1, 0, 1])[:3] - (w["Torso"] @ [side * .5, -1, 0, 1])[:3])

def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])

FRAMES = [0, GO, 30, APPEAR, 43, 44, 45, 46, HIT, 49, 51, 53, 60, 75, 90, BOOM, 110, RELEASE, 125, 131, 137, WIDE, 160, END]
if __name__ == "__main__":
    keys = {p: [] for p in PARTS}
    for f in FRAMES:
        j = joints(world(f))
        for p in PARTS: keys[p].append((f, j[p]))
    os.makedirs("out/flashover", exist_ok=True)
    with open("out/flashover/attacker7_keys.luau", "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(m)) for f, m in keys[p])))
        o.write("}\n")
    print("attacker7 keys per part", len(FRAMES), "| front foot pivot", np.round(PIVOT, 2))
    for f in FRAMES:
        w = world(f); t = w["Torso"]; fist = (w["Right Arm"] @ [0, -1, 0, 1])[:3]; rf = (w["Right Leg"] @ [0, -1, 0, 1])[:3]; lf = (w["Left Leg"] @ [0, -1, 0, 1])[:3]
        print("  f%3d src %5.2f lean %4.1f | fist above floor %5.2f ahead %5.2f x %5.2f | R foot y %5.2f z %5.2f | L foot y %5.2f z %5.2f" % (
            f, src(f), np.degrees(np.arcsin(-t[2, 1])), 3 + fist[1], -fist[2], fist[0], 3 + rf[1], rf[2], 3 + lf[1], lf[2]))
