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


def leg_planted(leg, lead, inward):
    """what the Blender rig does: the leg stands on its planted foot, its top (the knee) `lead` studs ahead of the sole and
    `inward` studs toward the other leg, toes straight ahead; then the foot is set down so its lowest corner is on the floor
    (a leaning leg stands on its toe, its heel up). Returns the leg."""
    sole = SOLE[leg]
    dx = -inward if leg == "Right Leg" else inward
    flat = np.array([dx, 0.0, -lead])
    up = flat + np.array([0, math.sqrt(max(4.0 - flat @ flat, 0.01)), 0]); up /= np.linalg.norm(up)
    x = np.array([1.0, 0, 0]); x = x - up * (x @ up); x /= np.linalg.norm(x)
    z = np.cross(x, up)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = sole + up
    low = min(pt(m, (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
    m[1, 3] += FLOORS[leg] - low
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


def solve_body(p, start=None):
    """LEGS FIRST. The feet are planted and each leg is a rigid 2-stud block whose top is its hip socket (the stance's own,
    moved by the key's `ride`: + = the top rides up into the hip, - = the leg reaches out of it toward R6's rest). Keyed: the
    chest's turn, lean and bank, and the FRONT knee: how far it leads its foot (`front`, studs; the depth of the bend).
    Solved: where the hips are (forward, sideways and how HIGH) and what the rear leg does, so that both leg tops sit exactly
    in their sockets (the legs never slide in the hips). A deeper front knee lowers the hips; straightening it raises them."""
    rot = ry(p["turn"]) @ rx(-p["lean"]) @ rz(-p["bank"])
    k = p.get("home", 0.0)   # 0 = the game-bent stance's sockets, 1 = R6's own hips (the stance's left top floats a stud forward)
    sock = {leg: (1 - k) * TOP0[leg] + k * HIP[leg] + np.array([0, p["ride"][i], 0]) for i, leg in enumerate(("Right Leg", "Left Leg"))}
    ll = p["front"]

    def resid(v):
        x, y, z, lr, ir, il = v
        t = tr((x, y, z)) @ rot
        out = []
        for leg, lead, inward in (("Right Leg", lr, ir), ("Left Leg", ll, il)):
            out += list(pt(leg_planted(leg, lead, inward), (0, 1, 0)) - pt(t, sock[leg]))
        return np.array(out)

    v = np.array(start if start is not None else [T0[0, 3], T0[1, 3], T0[2, 3], 0.46, 0.0, 0.0], float)
    for _ in range(300):
        r = resid(v)
        if np.abs(r).max() < 1e-7: break
        J = np.zeros((6, 6))
        for k in range(6):
            d = np.zeros(6); d[k] = 1e-5; J[:, k] = (resid(v + d) - r) / 1e-5
        step = np.linalg.lstsq(J, r, rcond=None)[0]
        v = v - step * min(1.0, 0.1 / max(np.abs(step).max(), 1e-9))
    x, y, z, lr, ir, il = v
    return tr((x, y, z)) @ rot, {"Right Leg": (lr, ir), "Left Leg": (ll, il)}, float(np.abs(resid(v)).max())


def pose(p):
    torso, legs, miss = solve_body(p)
    w = {"Torso": torso, "Head": head_for(torso, *p["head"])}
    w["Right Arm"], offR = arm_for(torso, 1, p["fist"], p["elbow"]) if p.get("fist") is not None else arm_for(torso, 1, nudge=((0, 0, 0), (0, 0, 0)))
    w["Left Arm"], offL = arm_for(torso, -1, nudge=p.get("left", ((0, 0, 0), (0, 0, 0))))
    m = dict(offR=offR, offL=offL, miss=miss, fwd=float(T0[2, 3] - torso[2, 3]), side=float(torso[0, 3] - T0[0, 3]), rise=float(torso[1, 3] - T0[1, 3]))
    for leg in SOLE:
        w[leg] = leg_planted(leg, *legs[leg])
        m["lead" + leg[0]], m["in" + leg[0]] = legs[leg]
        m["tilt" + leg[0]] = math.degrees(math.acos(min(1.0, w[leg][1, 1])))
        m["heel" + leg[0]] = float(w[leg][1, 3] - SOLE[leg][1] - 1)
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
def K(r, l): return {"Right Leg": r, "Left Leg": l}
KS = K((0.463, 0.0), (0.355, 0.0))   # the game's stance: the knees 0.46 and 0.36 ahead of the feet, straight above them
STANCE_P = dict(turn=YAW0, lean=LEAN0, bank=0, fwd=0, side=0, drop=0, head=(0, 0), fist=None, knee=KS)
HIT = 11
UP = {
    0: STANCE_P,
    # 4: the drop starts. Knees give forward, the chest folds and turns away, the right hand starts down the front, the left
    # tucks tighter; the eyes stay on the target (the head turns back against the chest)
    4: dict(turn=-26, lean=20, bank=4, fwd=0.05, side=0.04, drop=0.16, head=(18, 8),
            fist=(1.45, -0.55, -0.95), elbow=(1.5, 0.45, 0.05), left=((0.2, 0.08, 0.25), (0.05, 0.0, 0.1)),
            knee=K((0.4, 0.1), (0.5, 0.15))),
    # 7: THE LOAD. Folded over the bent front knee, turned about 30 away, the right shoulder dipped, the fist at hip height beside
    # the hip; the rear knee folded in toward the front one
    7: dict(turn=-42, lean=38, bank=9, fwd=0.12, side=0.08, drop=0.29, head=(40, 16),
            fist=(1.25, -1.3, -0.2), elbow=(1.55, 0.55, 0.15), left=((0.35, 0.15, 0.4), (0.08, 0.02, 0.15)),
            knee=K((0.35, 0.35), (0.6, 0.35))),
    # 9: THE DRIVE. The legs push the hips up and turn them through; the rear knee drives forward and in (its heel rises)
    9: dict(turn=-14, lean=16, bank=3, fwd=0.18, side=0.03, drop=0.2, head=(2, 8),
            fist=(1.12, -0.7, -0.85), elbow=(1.5, 0.75, 0.0), left=((0.35, 0.12, 0.35), (0.08, 0.02, 0.12)),
            knee=K((0.6, 0.15), (0.5, 0.0))),
    # 10: the drive's breakdown: the fist rises close under the hit point (a J, not an L: the elbow stays low)
    10: dict(turn=4, lean=4, bank=-1, fwd=0.22, side=0.02, drop=0.12, head=(-15, 3),
             fist=(0.98, -0.12, -1.38), elbow=(1.45, -0.25, -0.4), left=((0.4, 0.1, 0.3), (0.08, 0.0, 0.1)),
             knee=K((0.85, 0.05), (0.42, -0.15))),
    # 11: THE HIT. One tall line from the rear toe up through the fist: up on the rear toe, the front leg nearly straight, the chest
    # turned about 30 the other way and leaning back; the fist at the target's chin in front of the right shoulder; the left glove
    # at the cheek
    11: dict(turn=18, lean=-10, bank=-6, fwd=0.26, side=0.0, drop=0.1, head=(-36, -6),
             fist=(0.7, 0.85, -1.6), elbow=(1.4, 0.05, -0.5), left=((0.45, 0.12, 0.3), (0.1, 0.0, 0.1)),
             knee=K((1.0, 0.1), (0.35, -0.3))),
    # 12, 14: the follow-through, slowing: the fist carries on up about half a stud, the chest keeps turning and leaning back a little
    12: dict(turn=21, lean=-12, bank=-7, fwd=0.26, side=0.0, drop=0.1, head=(-39, -10),
             fist=(0.64, 1.38, -1.55), elbow=(1.32, -0.1, -0.5), left=((0.45, 0.12, 0.3), (0.1, 0.0, 0.1)),
             knee=K((1.02, 0.1), (0.33, -0.32))),
    14: dict(turn=22, lean=-12, bank=-7, fwd=0.25, side=0.0, drop=0.1, head=(-40, -12),
             fist=(0.58, 1.68, -1.48), elbow=(1.27, 0.05, -0.5), left=((0.44, 0.12, 0.3), (0.1, 0.0, 0.1)),
             knee=K((1.02, 0.1), (0.32, -0.33))),
    # 18, 22: the hold breathes: the fist lifts a touch and settles, the knees soften as the weight starts down
    18: dict(turn=22, lean=-11, bank=-7, fwd=0.24, side=0.0, drop=0.11, head=(-40, -12),
             fist=(0.57, 1.76, -1.46), elbow=(1.25, 0.1, -0.5), left=((0.42, 0.14, 0.3), (0.1, 0.0, 0.1)),
             knee=K((1.0, 0.1), (0.31, -0.33))),
    22: dict(turn=20, lean=-9, bank=-5, fwd=0.2, side=0.0, drop=0.13, head=(-37, -10),
             fist=(0.6, 1.66, -1.48), elbow=(1.27, 0.02, -0.5), left=((0.4, 0.12, 0.28), (0.1, 0.0, 0.1)),
             knee=K((0.96, 0.08), (0.3, -0.32))),
    # 28: THE WEIGHT DROPS FIRST: the rear heel comes down, both knees give (under the stance height), the chest unwinds; the arm
    # is still up
    28: dict(turn=10, lean=6, bank=-1, fwd=0.1, side=0.0, drop=0.24, head=(-25, -1),
             fist=(0.85, 1.4, -1.6), elbow=(1.32, -0.25, -0.5), left=((0.25, 0.06, 0.18), (0.06, 0.0, 0.06)),
             knee=K((0.8, 0.02), (0.3, -0.22))),
    # 34: the body is nearly home; now the arm comes down
    34: dict(turn=-6, lean=8, bank=0, fwd=0.02, side=0.0, drop=0.06, head=(-5, 4),
             fist=(1.15, 0.9, -1.72), elbow=(1.38, -0.38, -0.48), left=((0.08, 0.02, 0.06), (0.02, 0.0, 0.02)),
             knee=K((0.56, 0.0), (0.33, -0.08))),
    # 40: the arm arrives in its guard last; the body settles
    40: dict(turn=-11, lean=8, bank=0, fwd=0.0, side=0.0, drop=0.02, head=(-1, 1), fist=None,
             knee=K((0.48, 0.0), (0.35, 0.0))),
    44: STANCE_P,
}
END = 44
BREAKDOWNS = {10, 12}   # fast frames: an arm's top may slide further off its shoulder (vault: R6 parts may slide)


def check(keys):
    bad = []
    print("frame | turn lean drop | right fist (world)    | arm off R L | knee in hip R L (up / slid) | sole up R L | in body")
    for f, p in sorted(keys.items()):
        w, m = pose(p)
        fist = pt(w["Right Arm"], (0, -1, 0))
        inb = inside(w)
        print("%3d   | %4.0f %4.0f %5.2f | %5.2f %5.2f %5.2f | %.2f %.2f | %5.2f %.2f  %5.2f %.2f | %.2f %.2f | %s" % (
            f, p["turn"], p["lean"], p["drop"], *fist, m["offR"], m["offL"], m["upR"], m["gapR"], m["upL"], m["gapL"],
            m["heelR"], m["heelL"], inb))
        # a leg's top may ride UP into the hip (a deeper knee bend) by up to 0.5, or hang 0.15 below it; sideways and back and
        # forth it may slide 0.42 (the game's own stance slides its front leg's top a full stud: Core/Legs.bend)
        slid = max(math.sqrt(max(m["gap" + s] ** 2 - m["up" + s] ** 2, 0)) for s in "RL")
        if inb or max(m["offR"], m["offL"]) > (1.5 if f in BREAKDOWNS else 1.2) or slid > 0.42                 or not all(-0.15 <= m["up" + s] <= 0.5 for s in "RL"):
            bad.append(f)
    return bad


MOVES = {"BrzUp": dict(keys=UP, end=END, strike=HIT)}

if __name__ == "__main__":
    bad = check(UP)
    if bad:
        sys.exit("REFUSED at %s: an arm inside the body or too far off its shoulder, a foot not behind its knee, or a leg's top "
                 "too far off its knee point" % bad)
    print("ok")
