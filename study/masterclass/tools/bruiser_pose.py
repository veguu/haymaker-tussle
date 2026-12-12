"""The Bruiser's kit moves, POSED (owner 2026-12-06: references are examples to learn from, not shapes to copy; "learn r6
principles so that we can make our own just from looking at a video"). Plan: design/kits/kit_moves_redo_plan.md section 4.
  python tools/bruiser_pose.py <move>   ->  out/bruiser/<move>_keys.luau (for tools/bruiser_eclipse.py) and <move>_premap.json
                                            (run from study/masterclass with Blender's python)
Each key is written in body terms: where the chest is, how it turns and leans, where each fist goes (the arm is turned about its
shoulder until its fist reaches that point), where the head looks. The feet are planted on the Bruiser's stance spots and each
leg is a rigid stick from its foot to the hip, so the plan can be checked before keying: a hip more than 2 studs from its foot
would tear the leg out of the hip (what the foot lock did to the copied build), so `check` refuses it.

BrzUp, the uppercut. Learned from (examples, not copied): the Boxing Zero uppercut (qr-FfHXrIus 1:05.95, 60 fps side view,
study/vfx_tutorials/qr-FfHXrIus), Something Something Battlegrounds (jURuDnqkyaM 10:11.8, study/refs/kit_moves/bruiser), and
measurements of the toolbox's two "m1 (uppercut)" clips and the owner's approved 12-02 uppercut (its speed into the hit).
What they share, used here:
  1. the load is a fold and a turn: the rear hand drops, the chest turns toward the punching side and folds over the front knee,
     the head goes down, still sinking a little;
  2. the release starts in the legs: they straighten, the hips turn, the chest goes from folded to upright, and the fist comes up
     the middle close to the body, fastest as it arrives;
  3. at the hit the body is one tall line, foot, hip, shoulder, fist;
  4. the hold stretches and drifts, never frozen;
  5. the other hand stays tucked at the face in the coil and pulls in to the chest at the release;
  6. the recovery is the slowest part: the arm comes down last and the weight sinks back into the guard.
Ours (the plan, 4.1): the heaviest man, feet planted, the hit on frame 11 (gold/anim/to_game.py TIMES["Up"]), the fist at the
target's chin on the hit and about 0.3 higher in the hold, the chest about 30 degrees away in the load and 30 through at the hit.
Directions: x right, y up, -z toward the target. A positive turn brings the right shoulder forward."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)),
        "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)), "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
STAND = {p: REST[p][0] @ np.linalg.inv(REST[p][1]) for p in PARTS}  # every part at rest, the torso at the origin
STANCE = R.load(os.path.join(HERE, "..", "..", "gold", "anim", "stance_bruiser.json"))[0][0].pose(0)
FEET = {"Right Leg": np.array([1.10, -3.0, 0.60]), "Left Leg": np.array([-1.00, -3.0, -0.70])}  # the stance's (bruiser_eclipse.FEET)
FOOT_HEADING = -12.0


def rx(d): a = math.radians(d); m = np.eye(4); m[1, 1] = m[2, 2] = math.cos(a); m[1, 2] = -math.sin(a); m[2, 1] = math.sin(a); return m
def ry(d): a = math.radians(d); m = np.eye(4); m[0, 0] = m[2, 2] = math.cos(a); m[0, 2] = math.sin(a); m[2, 0] = -math.sin(a); return m
def rz(d): a = math.radians(d); m = np.eye(4); m[0, 0] = m[1, 1] = math.cos(a); m[0, 1] = -math.sin(a); m[1, 0] = math.sin(a); return m
def tr(v): m = np.eye(4); m[:3, 3] = v; return m
def tip(m): return (m @ [0, -1, 0, 1])[:3]


def arm(side, torso, fist, elbow, prev=None):
    """The house style (gold/anim/stance_bruiser.json): an R6 arm works as a FOREARM, its top (the "elbow") slid off the shoulder
    down by the chest, its end the fist. So an arm is placed by its fist and its elbow (torso space): the 2-stud segment from the
    fist toward the elbow. Its twist is the smallest turn from the stance's arm (no spin). Returns the arm and how far its top
    slides off the shoulder (the stance slides about 0.95)."""
    part = "Right Arm" if side > 0 else "Left Arm"
    fist, elbow = np.array(fist, float), np.array(elbow, float)
    up = elbow - fist; up /= np.linalg.norm(up)
    base = np.linalg.inv(STANCE["Torso"]) @ STANCE[part] if prev is None else prev
    y0 = base[:3, 1]
    v = np.cross(y0, up); s_, c = np.linalg.norm(v), y0 @ up
    if s_ < 1e-9: rot = np.eye(3)
    else:
        k = v / s_; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        rot = np.eye(3) + s_ * K + (1 - c) * (K @ K)
    m = np.eye(4); m[:3, :3] = rot @ base[:3, :3]; m[:3, 3] = fist + up  # the tip is 1 below the centre
    top = fist + 2 * up
    slide = np.linalg.norm(top - np.array([side * 1.5, 0.5, 0]))
    return torso @ m, slide


def leg(part, torso, yaw):
    """a rigid leg from its planted foot up toward the hip; returns the leg and how far its top misses the hip"""
    side = 1 if part == "Right Leg" else -1
    hip = (torso @ [side * 0.5, -1, 0, 1])[:3]
    foot = FEET[part]
    up = hip - foot; dist = np.linalg.norm(up); up = up / dist
    h = math.radians(FOOT_HEADING + 0.45 * (yaw - FOOT_HEADING))  # the foot pivots with the hips, as E.legs does
    fwd = np.array([-math.sin(h), 0, -math.cos(h)])
    z = -(fwd - up * (fwd @ up)); z /= np.linalg.norm(z); x = np.cross(up, z)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = foot + up
    return m, dist


def body(yaw, lean, sink, fwd=0.0, tip_=0.0, R=None, L=None, RE=None, LE=None, look=(0, 0), prev=None):
    """yaw: chest turn (+ = right shoulder forward); lean: forward (+) or back (-); sink: torso height (0 = standing tall);
    fwd: torso moved toward the target; tip_: right shoulder down (+); R, L: fists, RE, LE: elbows, in torso space; look: head"""
    torso = tr((0, sink, -fwd)) @ ry(yaw) @ rx(-lean) @ rz(-tip_)
    w = {"Torso": torso}
    w["Head"] = torso @ tr((0, 1, 0)) @ ry(look[0]) @ rx(-look[1]) @ tr((0, -1, 0)) @ STAND["Head"]
    miss = {}
    rel = lambda part: None if prev is None else np.linalg.inv(prev["Torso"]) @ prev[part]  # the twist carries on from the last key
    w["Right Arm"], miss["R"] = arm(1, torso, R, RE, rel("Right Arm"))
    w["Left Arm"], miss["L"] = arm(-1, torso, L, LE, rel("Left Arm"))
    for p in ("Right Leg", "Left Leg"): w[p], miss[p] = leg(p, torso, yaw)
    w["_miss"] = miss
    return w


GRID = np.array([[x, y, z, 1] for x in (-0.35, 0, 0.35) for y in (-0.8, -0.4, 0, 0.3) for z in (-0.35, 0, 0.35)]).T


def through(w):
    """the arms inside the torso (gold/anim/smooth.py's test, so the plan fails where the bake would)"""
    out = []
    for part in ("Right Arm", "Left Arm"):
        at = (np.linalg.inv(w["Torso"]) @ w[part] @ GRID)[:3]
        if ((np.abs(at[0]) < 0.85) & (np.abs(at[1]) < 0.85) & (np.abs(at[2]) < 0.4)).sum() > 2: out.append(part[0])
    return "".join(out)


def in_torso(w, part): return (np.linalg.inv(w["Torso"]) @ w[part] @ [0, -1, 0, 1])[:3]


# the stance's own fists, in torso space (the start and end of every move)
GUARD_R, GUARD_L = in_torso(STANCE, "Right Arm"), in_torso(STANCE, "Left Arm")
GUARD_LE = (np.linalg.inv(STANCE["Torso"]) @ STANCE["Left Arm"] @ [0, 1, 0, 1])[:3]

# ---------------- BrzUp ----------------
# frame: (yaw, lean, sink, fwd, tip, right fist, left fist, look)
UP = {
    # (attempt 11. R, L: the fists; RE, LE: where the top of each arm goes, all in torso space.)
    # 4: the drop starts in the knees and the chest; the right hand sinks down the front, the left tucks in to the face
    4: dict(yaw=-24, lean=16, sink=-0.44, fwd=0.08, tip_=5, R=(1.45, -0.45, -0.95), RE=(1.55, 0.6, 0.35),
            L=(-0.4, 1.3, -1.45), LE=(-1.25, -0.3, -0.45), look=(14, 12)),
    # 7: the coil: turned away, folded over the front knee, the right fist low by the hip (never behind it), head down
    7: dict(yaw=-33, lean=31, sink=-0.66, fwd=0.16, tip_=9, R=(1.45, -0.95, -0.45), RE=(1.6, 0.95, 0.1),
            L=(-0.2, 1.45, -1.25), LE=(-1.2, -0.25, -0.3), look=(20, 16)),
    # 9: the legs drive and the hips turn through; the fist comes forward and up out of the low hook of the J (one curve from
    # the coil to the hit, no corner), the forearm tilting up
    9: dict(yaw=-4, lean=13, sink=-0.52, fwd=0.12, tip_=3, R=(1.02, -0.55, -0.72), RE=(1.6, 0.9, -0.02),
            L=(-0.55, 0.85, -1.3), LE=(-1.3, -0.5, -0.3), look=(4, 6)),
    # 11: THE HIT (attempt 13). one tall line, the chest still turning through it (18 of its 33 degrees; the rest carries the
    # fist on); the forearm stands up in front of the right shoulder, the fist at the target's chin; the left hand at the chest
    11: dict(yaw=18, lean=-3, sink=-0.56, fwd=0.05, tip_=-3, R=(0.85, 1.3, -1.45), RE=(1.3, -0.4, -0.45),
             L=(-0.95, 0.15, -1.05), LE=(-1.5, 0.3, 0.6), look=(-12, -5)),
    # 14: the follow-through, one path on from the hit: the chest keeps turning (to 30) and leaning back, the body finishes its
    # rise, and the fist carries on up and on along its arc (attempt 14: about 1.9 studs in three frames, as the approved
    # uppercut's follow-through travels) to finish high above the head's front
    14: dict(yaw=30, lean=-11, sink=-0.54, fwd=0.03, tip_=-6, R=(0.7, 2.65, -1.7), RE=(1.1, 0.7, -0.75),
             L=(-1.0, 0.05, -0.95), LE=(-1.5, 0.25, 0.6), look=(-21, -9)),
    # 23: the hold drifts ONE way, slowly: the chest turns a little more, the fist goes a little higher and back, and the weight
    # sinks under it
    23: dict(yaw=33, lean=-13, sink=-0.60, fwd=0.0, tip_=-7, R=(0.74, 2.8, -1.5), RE=(1.1, 0.83, -0.7),
             L=(-0.98, 0.2, -1.05), LE=(-1.5, 0.3, 0.6), look=(-21, -7)),
    # 31: the recovery: the weight sinks back first (below the stance), the chest unwinds; the arm is still high
    31: dict(yaw=8, lean=6, sink=-0.50, fwd=0.03, tip_=-1, R=(0.95, 1.45, -1.45), RE=(1.3, -0.35, -0.5),
             L=(-0.95, 0.75, -1.55), LE=(-1.45, 0.2, 0.3), look=(-6, 2)),
    # 38: nearly home; the body is there before the arm
    38: dict(yaw=-8, lean=8, sink=-0.30, fwd=0.0, tip_=0, R=(1.0, 1.2, -1.65), RE=(1.38, -0.32, -0.45), L=None, LE=None, look=(8, 4)),
}
def between(a, b, u):
    """a breakdown key on the way from key a to key b, u of the way along (every value mixed straight across)"""
    return {k: (None if a[k] is None else (tuple(x + (y - x) * u for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u)) for k in a}


# 12: the follow-through's breakdown: 55% of the way to 14 one frame after the hit, so the fist slows over three frames
# (about 1.05, 0.55, 0.3 studs) as the approved uppercut's does, instead of braking on one curve
UP[12] = between(UP[11], UP[14], 0.55)
# 10: the drive's breakdown: a rigid arm swung from hanging (9) to standing (11) points straight forward half way, so the fist
# would poke out past the target and then turn up (an L). Here the elbow drops and the fist rises close under the hit point
# (a J). The arm's top slides about 1.4 off the shoulder for this one fast frame (vault: R6 parts may slide when it looks
# more real); BREAKDOWNS may slide to 1.5.
UP[10] = dict(between(UP[9], UP[11], 0.5), R=(0.95, 0.42, -1.22), RE=(1.45, -0.57, -0.33))
BREAKDOWNS = {10, 12}
UP = dict(sorted(UP.items()))
UP_END = 44
UP_SPEED = {9: (None, 1.5), 11: ('"carry"', None)}  # the drive arrives fast at the hit and leaves it as fast (E.key's speeds)


def stance_key():
    return {**STANCE, "_miss": {}}


def up_keys():
    keys = [(0, stance_key())]
    for f, k in UP.items():
        k = dict(k)
        if k["L"] is None: k["L"], k["LE"] = tuple(GUARD_L), tuple(GUARD_LE)
        keys.append((f, body(**k, prev=keys[-1][1])))
    keys.append((UP_END, stance_key()))
    return keys


def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out


def comp(m): return [float("%.4f" % v) for v in [*m[:3, 3], *m[:3, :3].flatten()]]


MOVES = {"BrzUp": (up_keys, UP_SPEED)}

if __name__ == "__main__":
    name = sys.argv[1]
    make, speed = MOVES[name]
    keys = make()
    bad = []
    print("frame | torso y  yaw  lean | right fist (world)      | elbow slide R L | leg hip-foot R L | arm in body")
    for f, w in keys:
        t = w["Torso"]; h = tip(w["Right Arm"])
        m = w["_miss"]
        dr = np.linalg.norm((t @ [0.5, -1, 0, 1])[:3] - FEET["Right Leg"]); dl = np.linalg.norm((t @ [-0.5, -1, 0, 1])[:3] - FEET["Left Leg"])
        inb = through(w)
        print("%3d   | %5.2f %5.0f %5.0f | %5.2f %5.2f %5.2f | %.2f %.2f | %.2f %.2f | " % (f, t[1, 3], math.degrees(math.atan2(t[0, 2], t[2, 2])), math.degrees(math.atan2(-t[2, 1], t[1, 1])), *h, m.get("R", 0), m.get("L", 0), dr, dl) + inb)
        if max(dr, dl) > 2.0 or max(m.get("R", 0), m.get("L", 0)) > (1.5 if f in BREAKDOWNS else 1.15) or inb: bad.append(f)
    if bad: sys.exit("REFUSED: a leg would leave its hip, or an elbow slides further off its shoulder than the stance's (1.15), or an arm is inside the body, at frames %s" % bad)
    os.makedirs(os.path.join(HERE, "out", "bruiser"), exist_ok=True)
    with open(os.path.join(HERE, "out", "bruiser", name + "_keys.luau"), "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, ",".join("%.4f" % v for v in comp(joints(w)[p]))) for f, w in keys)))
        o.write(" SPEED={%s},\n" % ",".join("[%d]={%s,%s}" % (f, "nil" if a is None else a, "nil" if b is None else b) for f, (a, b) in speed.items()))
        o.write("}\n")
    clip = {"id": name, "name": name, "loop": False, "keys": [{"t": f / 60, "poses": {p: {"cf": comp(joints(w)[p]), "style": "Cubic", "dir": "InOut"} for p in PARTS}} for f, w in keys]}
    json.dump([clip], open(os.path.join(HERE, "out", "bruiser", name + "_premap.json"), "w"))
    print("written", len(keys), "keys")
