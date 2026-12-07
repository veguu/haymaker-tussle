"""The Bruiser's uppercut (BrzUp), attempt 17 (2026-12-07). Plan: design/kits/kit_moves_redo_plan.md 4.1.
Why 16 failed as a whole (the owner: "whats with the legs?"): the legs were worked out from the chest on every frame, so they never
acted. They were two stiff sticks on the stance's spots, with no bend into the load, no drive, no heel, and the front foot in front
of its knee half the time. So this one designs the LEGS per beat first, like every other part, and a rig in Blender carries them.

THE FEET stay planted (the owner, 2026-12-07: "Keep feet planted"). They are where the GAME shows the stance's feet: client/LiveLegs
bends every leg live (Core/Legs.bend) so the foot trails the knee, and study/masterclass/tools/bruiser_stance_bent.py measured that
(out/bruiser/stance_bent.json). Toes point straight ahead.

THE LEGS, beat by beat. An R6 leg is one block, so its top is the knee. A leg is bent by sliding its top forward of the foot and
tilting it so the foot trails. Each knee is keyed where the feet are, in the world, as (lead: studs ahead of its foot, inward:
studs toward the other leg), and the rig aims the leg from its planted foot at it. A leaning leg stands on its toe: the foot is
set down on its lowest corner, so the heel rises with the lean. The hips' HEIGHT then comes from the legs (drop is set so the
leg tops stay in the hips), not the other way round.
  0       the game's stance: both knees a little ahead of the feet.
  4, 7    THE LOAD. Both knees give, forward and down (the tops ride up into the hips: a deeper bend). The front (left) knee takes
          the weight over the front foot. The rear (right) knee folds in toward the front one as the hips turn away.
  9, 10   THE DRIVE. The legs push the body UP. The front leg straightens under the rise, but its knee stays ahead of its foot.
          The rear knee drives forward and in, and that tilt lifts the rear heel: the push comes off the ball of the foot.
  11      THE HIT. The tallest line: the front leg nearly straight, the rear leg up on its toe with its knee turned in.
  12-22   THE HOLD. The legs keep the height. The rear heel stays up and the knees breathe with the chest.
  28      THE WEIGHT DROPS FIRST. The rear heel comes down and both knees give again, under the stance height.
  34-44   The knees come back to the stance. The arm is still coming down (it arrives last).

THE BODY is written in body terms: turn (+ = right shoulder forward), lean (+ forward), bank (+ = right shoulder down), fwd and side
(the hips over the feet, studs), drop (the hips lower than the stance, studs; negative = taller), and the head (turn, nod) on the
neck. THE ARMS: the right fist is placed IN THE WORLD (the target's chin in front of him), the top of the arm in the chest's space.
The left hand stays in guard by the chin: small moves off the stance's own left arm, in the chest's space.

Learned from (examples, not copied): Boxing Zero's uppercut (qr-FfHXrIus, 60 fps: a short dip, a 2-frame strike, a long hold,
the body tall and up on the toes at the hit) and Something Something Battlegrounds (jURuDnqkyaM 10:11.8: he rises with the punch
and keeps the other hand home). The principles: the load folds and turns, eyes on the target; the legs drive the body UP and the
hips turn through; the fist comes up close to the body, fastest as it arrives; one tall line at the hit; the hold breathes; the
weight drops first and the arm comes down last.
The plan says the fist rises "about 0.3 more" in the hold. With the hit as the fastest frame (about a stud a frame) the fist
cannot stop within 0.3 without a dead stop, so it carries about 0.8 over the hit in the follow-through (12-14), slowing, and the
HOLD itself (14-22) moves under 0.4, as the plan's acceptance asks.
  <blender python> study/masterclass/tools/bruiser_up.py        (checks the key poses and prints them)"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F  # noqa: E402

R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)),
        "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)), "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
STANCE = R.load(os.path.join(HERE, "..", "..", "gold", "anim", "stance_bruiser.json"))[0][0].pose(0)


def twelve_to_m(n): m = np.eye(4); m[:3, 3] = n[:3]; m[:3, :3] = np.array(n[3:]).reshape(3, 3); return m
# the stance as the GAME shows it: the clip's torso and arms, the legs after Core/Legs.bend
BENT = json.load(open(os.path.join(HERE, "out", "bruiser", "stance_bent.json")))
for _leg in ("Right Leg", "Left Leg"):
    STANCE[_leg] = twelve_to_m(BENT[_leg])


def rx(d): a = math.radians(d); m = np.eye(4); m[1, 1] = m[2, 2] = math.cos(a); m[1, 2] = -math.sin(a); m[2, 1] = math.sin(a); return m
def ry(d): a = math.radians(d); m = np.eye(4); m[0, 0] = m[2, 2] = math.cos(a); m[0, 2] = math.sin(a); m[2, 0] = -math.sin(a); return m
def rz(d): a = math.radians(d); m = np.eye(4); m[0, 0] = m[1, 1] = math.cos(a); m[0, 1] = -math.sin(a); m[1, 0] = math.sin(a); return m
def tr(v): m = np.eye(4); m[:3, 3] = v; return m
def pt(m, p): return (m @ [*p, 1])[:3]


def joints(w):
    """world parts -> Motor6D Transforms (the game's clip values; a Blender bone's local pose)"""
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out


T0 = STANCE["Torso"]
T0_INV = np.linalg.inv(T0)
YAW0 = math.degrees(math.atan2(T0[0, 2], T0[2, 2]))       # -12
LEAN0 = math.degrees(math.atan2(-T0[2, 1], T0[1, 1]))     # 7.8
ARM0 = {a: T0_INV @ STANCE[a] for a in ("Right Arm", "Left Arm")}
HEAD0 = T0_INV @ STANCE["Head"]
SOLE = {leg: pt(STANCE[leg], (0, -1, 0)) for leg in ("Right Leg", "Left Leg")}     # the planted feet (world)
TOP0 = {leg: pt(T0_INV @ STANCE[leg], (0, 1, 0)) for leg in ("Right Leg", "Left Leg")}  # the stance's knees (chest space)
FLOORS = {leg: min(pt(STANCE[leg], (x, -1, z))[1] for x in (-.5, .5) for z in (-.5, .5)) for leg in SOLE}  # each foot's own floor
FLOOR = min(FLOORS.values())
HIP = {"Right Leg": np.array([0.5, -1.0, 0.0]), "Left Leg": np.array([-0.5, -1.0, 0.0])}  # R6's own leg tops (chest space)


def torso_of(turn, lean, bank, fwd, side, drop):
    """the chest in the world. The stance's own torso is turn=YAW0, lean=LEAN0, bank=fwd=side=drop=0."""
    return tr(T0[:3, 3] + np.array([side, -drop, -fwd])) @ ry(turn) @ rx(-lean) @ rz(-bank)


def leg_planted(leg, lead, inward=0.0, slide=0.0, across=0.0, lift=0.0):
    """what the Blender rig does: the leg stands on its foot, its top (the knee) `lead` studs ahead of the sole and `inward`
    studs toward the other leg (kept at 0: the owner, 2026-12-07, "i dont want the legs to go sideways it looks weird"); then
    the foot is set down so its lowest corner is on the floor (a leaning leg stands on its toe, its heel up). Toes straight
    ahead. The foot may slide (`slide` studs forward, `across` studs toward the other foot): the rear foot does at the
    drive, up on its ball. Returns the leg."""
    sign = 1 if leg == "Right Leg" else -1
    sole = SOLE[leg] + np.array([-sign * across, 0, -slide])
    flat = np.array([-sign * inward, 0.0, -lead])
    up = flat + np.array([0, math.sqrt(max(4.0 - flat @ flat, 0.01)), 0]); up /= np.linalg.norm(up)
    x = np.array([1.0, 0, 0]); x = x - up * (x @ up); x /= np.linalg.norm(x)
    z = np.cross(x, up)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = sole + up
    low = min(pt(m, (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
    m[1, 3] += FLOORS[leg] - low + lift   # `lift`: the foot off the floor (a step)
    return m


def arm_for(torso, side, fist_world=None, top_chest=None, nudge=None):
    """the right arm: its tip at fist_world, its top toward top_chest (chest space); or (nudge) the stance's arm moved by
    (fist offset, top offset) in the chest. Returns the arm and how far its top sits off the shoulder pivot."""
    part = "Right Arm" if side > 0 else "Left Arm"
    base = ARM0[part]
    inv = np.linalg.inv(torso)
    if nudge is not None:
        fist = pt(base, (0, -1, 0)) + np.array(nudge[0]); top = pt(base, (0, 1, 0)) + np.array(nudge[1])
    else:
        fist = pt(inv, fist_world); top = np.array(top_chest, float)
    up = top - fist; up /= np.linalg.norm(up)
    y0 = base[:3, 1]; v = np.cross(y0, up); s_, c = np.linalg.norm(v), y0 @ up
    rot = np.eye(3)
    if s_ > 1e-9:
        k = v / s_; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        rot = np.eye(3) + s_ * K + (1 - c) * (K @ K)
    m = np.eye(4); m[:3, :3] = rot @ base[:3, :3]; m[:3, 3] = fist + up
    off = np.linalg.norm((fist + 2 * up) - np.array([side * 1.5, 0.5, 0]))
    return torso @ m, off


def head_for(torso, turn, nod):
    pivot = (0, 1.0, 0)
    return torso @ tr(pivot) @ ry(turn) @ rx(-nod) @ tr(tuple(-v for v in pivot)) @ HEAD0


def solve_body(p):
    """LEGS FIRST, within what the pros do (tools/pro_legs.py on 48 pro punch clips: leg tops ride 0.3-1.3 into the torso and
    float 0.5-1.0 in front of or behind the hip; feet move). Each leg tilts ONLY forward and back (the owner: no sideways
    legs), its foot never in front of its knee. Keyed: the chest's turn, lean and bank, how far the hips sit forward and
    sideways (`fwd`, `side`), how far the front leg's top rides into the hip (`ride`, its knee bend), and the rear foot's
    slide forward on its ball (`rear`). Solved: the hips' HEIGHT, from the front leg (the deeper the front knee leans, the lower
    the hips), and each knee's lead (the hip socket's distance ahead of the foot). The rear leg reaches its socket as near as
    a 2-stud block can; how far it rides and floats is reported and checked."""
    rot = ry(p["turn"]) @ rx(-p["lean"]) @ rz(-p["bank"])
    slide, lift = p.get("rear", (0.0, 0.0))

    def legs_at(y):
        t = tr((T0[0, 3] + p["side"], y, T0[2, 3] - p["fwd"])) @ rot
        legs = {}
        for leg in ("Right Leg", "Left Leg"):
            sole = SOLE[leg] + np.array([0, 0, -(slide if leg == "Right Leg" else 0.0)])
            sock = pt(t, TOP0[leg])
            legs[leg] = (float(sole[2] - sock[2]), 0.0, slide if leg == "Right Leg" else 0.0, 0.0, lift if leg == "Right Leg" else 0.0)
        return t, legs

    def front_ride(y):
        t, legs = legs_at(y)
        top = pt(np.linalg.inv(t) @ leg_planted("Left Leg", *legs["Left Leg"]), (0, 1, 0))
        return top[1] - TOP0["Left Leg"][1]

    lo, hi = T0[1, 3] - 1.0, T0[1, 3] + 0.6       # the hips' height: bisect until the front leg's top rides `ride`
    for _ in range(60):
        mid = (lo + hi) / 2
        if front_ride(mid) > p["ride"]: lo = mid
        else: hi = mid
    t, legs = legs_at((lo + hi) / 2)
    return t, legs, 0.0


def pose(p):
    torso, legs, miss = solve_body(p)
    w = {"Torso": torso, "Head": head_for(torso, *p["head"])}
    w["Right Arm"], offR = arm_for(torso, 1, p["fist"], p["elbow"]) if p.get("fist") is not None else arm_for(torso, 1, nudge=p.get("right", ((0, 0, 0), (0, 0, 0))))
    w["Left Arm"], offL = arm_for(torso, -1, nudge=p.get("left", ((0, 0, 0), (0, 0, 0))))
    m = dict(offR=offR, offL=offL, miss=miss, fwd=float(T0[2, 3] - torso[2, 3]), side=float(torso[0, 3] - T0[0, 3]), rise=float(torso[1, 3] - T0[1, 3]))
    for leg in SOLE:
        w[leg] = leg_planted(leg, *legs[leg])
        m["lead" + leg[0]], m["in" + leg[0]] = legs[leg][:2]
        m["slide" + leg[0]], m["across" + leg[0]], m["lift" + leg[0]] = legs[leg][2:]
        top = pt(np.linalg.inv(torso) @ w[leg], (0, 1, 0)) - TOP0[leg]
        m["ride" + leg[0]], m["float" + leg[0]] = float(top[1]), float(math.hypot(top[0], top[2]))
        m["tilt" + leg[0]] = math.degrees(math.acos(min(1.0, w[leg][1, 1])))
        m["heel" + leg[0]] = float(max(pt(w[leg], (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5)) - FLOORS[leg])  # the sole's highest corner
    return w, m


def overlap(w):
    """the deepest any arm reaches into a leg or the other way round (studs): limbs never through each other"""
    g = np.array([[x, y, z, 1] for x in np.linspace(-.5, .5, 5) for y in np.linspace(-1, 1, 9) for z in np.linspace(-.5, .5, 5)]).T
    worst = 0.0
    for a in ("Right Arm", "Left Arm"):
        for b in ("Right Leg", "Left Leg"):
            for p_, q_ in ((a, b), (b, a)):
                at = (np.linalg.inv(w[q_]) @ w[p_] @ g)[:3]
                depth = np.min(np.stack([.5 - np.abs(at[0]), 1 - np.abs(at[1]), .5 - np.abs(at[2])]), axis=0)
                worst = max(worst, float(depth.max()))
    return worst


GRID = np.array([[x, y, z, 1] for x in (-0.35, 0, 0.35) for y in (-0.8, -0.4, 0, 0.3) for z in (-0.35, 0, 0.35)]).T


def inside(w):
    """an arm inside the chest (gold/anim/smooth.py's own test)"""
    out = ""
    for part in ("Right Arm", "Left Arm"):
        at = (np.linalg.inv(w["Torso"]) @ w[part] @ GRID)[:3]
        if ((np.abs(at[0]) < 0.85) & (np.abs(at[1]) < 0.85) & (np.abs(at[2]) < 0.4)).sum() > 2: out += part[0]
    return out


# ---------------- the uppercut's poses ----------------
STANCE_P = dict(turn=YAW0, lean=LEAN0, bank=0, fwd=0, side=0, ride=0.0, rear=(0.0, 0.0), head=(0, 0), fist=None)
HIT = 11
LEFT_GUARD = ((0.42, 0.12, 0.3), (0.1, 0.0, 0.1))    # the left glove pressed to the cheek
UP = {
    0: STANCE_P,
    # 4: the drop starts (a key the motion runs THROUGH): the front knee gives forward, the chest folds and turns away, the right
    # hand starts down the front, the left tucks in; the eyes stay on the target (the head turns back against the chest)
    4: dict(turn=-26, lean=20, bank=4, fwd=0.2, side=0.0, ride=0.1, rear=(0.0, 0.0), head=(18, 8),
            fist=(1.5, -0.45, -1.05), elbow=(1.5, 0.45, 0.0), left=((0.25, 0.28, 0.25), (-0.04, 0.0, 0.1))),
    # 7: THE LOAD: folded over the bent front knee, turned about 30 away, the right shoulder dipped, the fist at hip height out
    # in front of the hip (clear of the thigh); both feet down
    7: dict(turn=-38, lean=32, bank=9, fwd=0.45, side=0.0, ride=0.15, rear=(0.0, 0.0), head=(38, 15),
            fist=(1.55, -0.95, -0.85), elbow=(1.55, 0.5, 0.1), left=((0.35, 0.55, 0.4), (0.08, 0.02, 0.15))),
    # 9: THE DRIVE: the legs push up, the hips turn through, the rear foot starts forward on its ball (heel up); the fist
    # leaves the hip up the front, the forearm coming upright
    9: dict(turn=-14, lean=16, bank=3, fwd=0.35, side=0.0, ride=0.05, rear=(0.15, 0.0), head=(4, 8),
            fist=(1.25, -0.6, -1.15), elbow=(1.5, 0.25, -0.15), left=((0.38, 0.22, 0.33), (0.09, 0.01, 0.11))),
    # 10: the drive's breakdown: the fist rises close under the hit point
    10: dict(turn=4, lean=6, bank=-2, fwd=0.32, side=0.0, ride=-0.15, rear=(0.32, 0.0), head=(-18, 3),
             fist=(1.0, 0.05, -1.45), elbow=(1.45, -0.15, -0.4), left=LEFT_GUARD),
    # 11: THE HIT: one upright line from the rear toe through the fist, taller than the stance; the rear foot driven forward on
    # its ball, the front leg nearly straight (its knee still ahead); the fist at the target's chin in front of the right
    # shoulder; the left glove at the cheek
    11: dict(turn=18, lean=-3, bank=-5, fwd=0.3, side=0.0, ride=-0.33, rear=(0.45, 0.0), head=(-34, -6),
             fist=(0.7, 0.95, -1.6), elbow=(1.42, 0.15, -0.45), left=LEFT_GUARD),
    # 12: the fist slows hard on the chin (the plan: about 0.3 more), the chest carries on turning a little
    12: dict(turn=21, lean=-5, bank=-6, fwd=0.3, side=0.0, ride=-0.33, rear=(0.45, 0.0), head=(-37, -9),
             fist=(0.66, 1.15, -1.58), elbow=(1.37, 0.08, -0.5), left=LEFT_GUARD),
    # 18: THE HOLD BREATHES: the weight settles a touch into the front knee, the chest sways on, the fist lifts a touch
    18: dict(turn=28, lean=-1, bank=-3, fwd=0.33, side=0.0, ride=-0.2, rear=(0.45, 0.0), head=(-40, -13),
             fist=(0.58, 1.32, -1.5), elbow=(1.33, 0.12, -0.5), left=((0.44, 0.14, 0.32), (0.1, 0.0, 0.1))),
    # 22: still breathing: the chest comes back a little, the knees give as the weight starts down
    22: dict(turn=22, lean=0, bank=-3, fwd=0.32, side=0.0, ride=-0.12, rear=(0.45, 0.0), head=(-35, -9),
             fist=(0.62, 1.22, -1.53), elbow=(1.33, 0.08, -0.5), left=((0.4, 0.12, 0.28), (0.1, 0.0, 0.1))),
    # 28: THE WEIGHT DROPS FIRST: under the stance height, the chest unwinds, the rear foot lifts to come home (a step, not a
    # slide); the arm is still up
    28: dict(turn=8, lean=8, bank=-1, fwd=0.2, side=0.0, ride=0.12, rear=(0.25, 0.18), head=(-22, -1),
             fist=(0.85, 1.05, -1.6), elbow=(1.35, -0.1, -0.5), left=((0.25, 0.26, 0.18), (0.06, 0.0, 0.06))),
    # 33: the rear foot is down on its spot; the body is nearly home; now the arm comes down
    33: dict(turn=-6, lean=9, bank=0, fwd=0.06, side=0.0, ride=0.05, rear=(0.0, 0.0), head=(-6, 4),
             fist=(1.15, 0.85, -1.72), elbow=(1.4, -0.3, -0.45), left=((0.08, 0.12, 0.06), (0.02, 0.0, 0.02))),
    # 39: the arm arrives in its guard last, a touch past it; the body settles into the stance
    39: dict(turn=-13, lean=8, bank=0, fwd=0.0, side=0.0, ride=0.02, rear=(0.0, 0.0), head=(-1, 1),
             fist=None, right=((0.04, -0.06, -0.06), (0.02, 0.0, 0.0)), left=((0.02, 0.03, 0.02), (0.0, 0.0, 0.0))),
    44: STANCE_P,
}
END = 44
BREAKDOWNS = {10, 12}   # fast frames: an arm's top may slide further off its shoulder (vault: R6 parts may slide)


def check(keys):
    bad = []
    print("frame | turn lean rise | right fist (world)    | arm off R L | R: lead tilt ride float slide lift | L: lead tilt ride float | limbs | in body")
    for f, p in sorted(keys.items()):
        w, m = pose(p)
        fist = pt(w["Right Arm"], (0, -1, 0))
        inb, ov = inside(w), overlap(w)
        print("%3d   | %4.0f %4.0f %5.2f | %5.2f %5.2f %5.2f | %.2f %.2f | %5.2f %3.0f %5.2f %.2f %.2f %.2f | %5.2f %3.0f %5.2f %.2f | %.2f | %s" % (
            f, p["turn"], p["lean"], m["rise"], *fist, m["offR"], m["offL"], m["leadR"], m["tiltR"], m["rideR"], m["floatR"],
            m["slideR"], m["liftR"], m["leadL"], m["tiltL"], m["rideL"], m["floatL"], ov, inb))
        if inb or ov > 0.05 or max(m["offR"], m["offL"]) > (1.5 if f in BREAKDOWNS else 1.2) or min(m["leadR"], m["leadL"]) < 0.05 \
                or max(m["rideR"], m["rideL"]) > 0.5 or min(m["rideR"], m["rideL"]) < -0.45 or max(m["floatR"], m["floatL"]) > 0.6:
            bad.append(f)
    return bad


MOVES = {"BrzUp": dict(keys=UP, end=END, strike=HIT)}

if __name__ == "__main__":
    bad = check(UP)
    if bad:
        sys.exit("REFUSED at %s: an arm inside the body or a leg, an arm too far off its shoulder, a foot not behind its knee, "
                 "or a leg's top outside the pros' range in its hip" % bad)
    print("ok")
