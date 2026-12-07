"""The Bruiser's uppercut (BrzUp), REBUILD after the reviewer's restart of attempt 15 (2026-12-07). Plan: design/kits/
kit_moves_redo_plan.md 4.1. Why 15 failed as a whole: an arm moved over a body that stayed crouched; the body sank into the hit,
and rigid legs pinned to the floor pushed the feet under it. So this one is built body first.

THE BODY. Every pose is written in body terms: turn (+ = right shoulder forward), lean (+ forward), bank (+ = right shoulder
down), fwd and side (hips over the feet, studs), drop (the hips lower than the stance, studs; negative = taller), and the head
(turn, nod) relative to the chest. The feet never move: each leg is a rigid 2-stud block from its top to its sole, the sole
centre on the stance's own spot at the stance's own height, and the leg's top slides up or down inside the hip to whatever the
hips' height asks. That slide is how the Bruiser's stance already shows bent knees (its leg tops sit 0.2-0.24 above the hips),
so a deeper load is a bigger slide and the rise at the hit a smaller one. Nothing can be under the floor or float.

THE ARMS. The right fist is placed IN THE WORLD (the target's chin is in front of him at about chin height), with the top of the
arm (where an R6 arm's top goes: the "elbow") in the chest's space. The left hand stays in guard by the chin (plan 4.1): small
moves off the stance's own left arm, in the chest's space.

Learned from (examples, not copied): Boxing Zero's uppercut (qr-FfHXrIus, 60 fps: a short dip, a 2-frame strike, a long hold,
the body vertical and up on its toes at the hit) and Something Something Battlegrounds (jURuDnqkyaM 10:11.8: the attacker
rises with the punch, the other hand stays home). The principles: the load folds and turns, eyes on the target; the legs drive
the body UP and the hips turn through; the fist comes up close to the body, fastest as it arrives; one tall line at the hit;
the hold breathes; the weight drops first and the arm comes down last.
  python tools/bruiser_up.py        (from study/masterclass, Blender's python): checks the key poses and prints them."""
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


# ---- what the stance gives every pose
T0 = STANCE["Torso"]
T0_INV = np.linalg.inv(T0)
YAW0 = math.degrees(math.atan2(T0[0, 2], T0[2, 2]))       # -12
LEAN0 = math.degrees(math.atan2(-T0[2, 1], T0[1, 1]))     # 7.8
LEG = {}
for leg in ("Right Leg", "Left Leg"):
    m = STANCE[leg]
    LEG[leg] = dict(top=pt(T0_INV @ m, (0, 1, 0)),           # the leg's top in the chest's space (x, z kept; y slides)
                    sole=pt(m, (0, -1, 0)),                  # the sole centre in the world: never moves
                    side=m[:3, 0].copy())                    # the leg's own right side: the foot's roll, kept
ARM0 = {a: T0_INV @ STANCE[a] for a in ("Right Arm", "Left Arm")}
HEAD0 = T0_INV @ STANCE["Head"]


def torso_of(turn, lean, bank, fwd, side, drop):
    """the chest in the world. The stance's own torso is turn=YAW0, lean=LEAN0, bank=fwd=side=drop=0."""
    base = T0[:3, 3]
    return tr(base + np.array([side, -drop, -fwd])) @ ry(turn) @ rx(-lean) @ rz(-bank)


def leg_for(torso, leg):
    """the rigid leg from its fixed sole up to the hip: its top keeps the stance's x, z in the chest and slides in y.
    Returns the leg and how far its top has slid from the stance's (+ = up into the hip, a deeper bend)."""
    L = LEG[leg]
    top0 = pt(torso, L["top"])
    d2 = (top0[0] - L["sole"][0]) ** 2 + (top0[2] - L["sole"][2]) ** 2
    reach = math.sqrt(max(4.0 - d2, 0.0))
    top = np.array([top0[0], L["sole"][1] + reach, top0[2]])
    up = (top - L["sole"]) / 2.0
    up /= np.linalg.norm(up)
    x = L["side"] - up * (L["side"] @ up); x /= np.linalg.norm(x)
    z = np.cross(x, up)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = top - up
    slid = pt(np.linalg.inv(torso), top)[1] - L["top"][1]
    return m, slid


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


def pose(p):
    torso = torso_of(p["turn"], p["lean"], p["bank"], p["fwd"], p["side"], p["drop"])
    w = {"Torso": torso, "Head": head_for(torso, *p["head"])}
    w["Right Arm"], offR = arm_for(torso, 1, p["fist"], p["elbow"]) if p.get("fist") is not None else arm_for(torso, 1, nudge=((0, 0, 0), (0, 0, 0)))
    w["Left Arm"], offL = arm_for(torso, -1, nudge=p.get("left", ((0, 0, 0), (0, 0, 0))))
    slides = {}
    for leg in LEG:
        w[leg], slides[leg] = leg_for(torso, leg)
    return w, dict(offR=offR, offL=offL, **{"slide" + leg[0]: s for leg, s in slides.items()})


GRID = np.array([[x, y, z, 1] for x in (-0.35, 0, 0.35) for y in (-0.8, -0.4, 0, 0.3) for z in (-0.35, 0, 0.35)]).T


def inside(w):
    """an arm inside the chest (gold/anim/smooth.py's own test)"""
    out = ""
    for part in ("Right Arm", "Left Arm"):
        at = (np.linalg.inv(w["Torso"]) @ w[part] @ GRID)[:3]
        if ((np.abs(at[0]) < 0.85) & (np.abs(at[1]) < 0.85) & (np.abs(at[2]) < 0.4)).sum() > 2: out += part[0]
    return out


# ---------------- the uppercut's poses ----------------
STANCE_P = dict(turn=YAW0, lean=LEAN0, bank=0, fwd=0, side=0, drop=0, head=(0, 0), fist=None)
HIT = 11
UP = {
    0: STANCE_P,
    # (head = (turn, nod) on the neck: the eyes stay on the target, so the head turns back against the chest's turn)
    # 4: the drop starts: knees give, the chest begins to fold and turn away, the right hand starts down the front;
    # the left tucks in tighter at the chin; the eyes stay on the target (the head turns back against the chest)
    4: dict(turn=-24, lean=15, bank=4, fwd=0.04, side=0.04, drop=0.14, head=(12, 6),
            fist=(1.45, -0.55, -0.95), elbow=(1.5, 0.45, 0.05), left=((0.2, 0.08, 0.25), (0.05, 0.0, 0.1))),
    # 7: THE LOAD: folded over the front knee, turned about 30 away, the right shoulder dipped, the fist sunk to hip height
    # beside the hip (never behind it), chin tucked, eyes up at the target
    7: dict(turn=-41, lean=33, bank=9, fwd=0.10, side=0.08, drop=0.32, head=(29, 14),
            fist=(1.25, -1.35, -0.15), elbow=(1.55, 0.55, 0.15), left=((0.35, 0.15, 0.4), (0.08, 0.02, 0.15))),
    # 9: the legs drive: the hips come up and turn through, the chest starts to rise; the fist leaves the hip up the front
    9: dict(turn=-12, lean=17, bank=4, fwd=0.14, side=0.03, drop=0.16, head=(0, 9),
            fist=(1.12, -0.7, -0.85), elbow=(1.5, 0.75, 0.0), left=((0.35, 0.12, 0.35), (0.08, 0.02, 0.12))),
    # 10: the drive's breakdown: the fist rises close under the hit point (a J, not an L: the elbow stays low)
    10: dict(turn=3, lean=6, bank=-2, fwd=0.08, side=0.04, drop=0.04, head=(-15, 3),
             fist=(0.95, 0.02, -1.42), elbow=(1.45, -0.3, -0.4), left=((0.4, 0.1, 0.3), (0.08, 0.0, 0.1))),
    # 11: THE HIT. one tall line from the rear foot up through the fist: the body above its stance height, chest turned about
    # 30 the other way and leaning back; the fist at the target's chin, in front of the right shoulder (it shows from behind);
    # the left glove pressed to the cheek
    11: dict(turn=15, lean=-7, bank=-6, fwd=0.04, side=0.06, drop=-0.08, head=(-25, -6),
             fist=(0.7, 0.95, -1.6), elbow=(1.35, -0.2, -0.55), left=((0.45, 0.12, 0.3), (0.1, 0.0, 0.1))),
    # 12, 14: the follow-through, slowing: the fist carries on up about a stud, the chest keeps turning and leaning back a little
    12: dict(turn=18, lean=-9, bank=-7, fwd=0.04, side=0.06, drop=-0.05, head=(-29, -12),
             fist=(0.6, 1.5, -1.52), elbow=(1.25, -0.3, -0.5), left=((0.45, 0.12, 0.3), (0.1, 0.0, 0.1))),
    14: dict(turn=20, lean=-10, bank=-7, fwd=0.03, side=0.07, drop=-0.03, head=(-31, -13),
             fist=(0.56, 1.88, -1.42), elbow=(1.22, -0.12, -0.5), left=((0.44, 0.12, 0.3), (0.1, 0.0, 0.1))),
    # 18, 22: the hold breathes: the fist rises about 0.3 more and settles back a little, the weight starts to come down
    18: dict(turn=21, lean=-11, bank=-7, fwd=0.02, side=0.07, drop=-0.02, head=(-32, -13),
             fist=(0.55, 2.12, -1.36), elbow=(1.2, 0.02, -0.5), left=((0.42, 0.14, 0.3), (0.1, 0.0, 0.1))),
    22: dict(turn=19, lean=-9, bank=-6, fwd=0.02, side=0.05, drop=0.01, head=(-30, -11),
             fist=(0.58, 2.05, -1.4), elbow=(1.22, -0.02, -0.5), left=((0.4, 0.12, 0.28), (0.1, 0.0, 0.1))),
    # 28: the recovery: the weight drops FIRST (below the stance, the knees taking it), the chest unwinds; the arm is still up
    28: dict(turn=12, lean=4, bank=-1, fwd=0.06, side=0.0, drop=0.14, head=(-22, -2),
             fist=(0.85, 1.7, -1.6), elbow=(1.32, -0.25, -0.5), left=((0.25, 0.06, 0.18), (0.06, 0.0, 0.06))),
    # 34: the body is nearly home; now the arm comes down
    34: dict(turn=-6, lean=8, bank=0, fwd=0.02, side=0.0, drop=0.06, head=(-5, 4),
             fist=(1.15, 1.0, -1.72), elbow=(1.38, -0.38, -0.48), left=((0.08, 0.02, 0.06), (0.02, 0.0, 0.02))),
    # 40: the arm arrives in its guard last; the body settles
    40: dict(turn=-11, lean=8, bank=0, fwd=0.0, side=0.0, drop=0.02, head=(-1, 1), fist=None),
    44: STANCE_P,
}
END = 44
BREAKDOWNS = {10, 12}   # fast frames: an arm's top may slide further off its shoulder (vault: R6 parts may slide)


def check(keys):
    bad = []
    print("frame | turn lean drop | right fist (world)    | arm top off R L | leg slide R L | in body")
    for f, p in sorted(keys.items()):
        w, m = pose(p)
        fist = pt(w["Right Arm"], (0, -1, 0))
        inb = inside(w)
        print("%3d   | %4.0f %4.0f %5.2f | %5.2f %5.2f %5.2f | %.2f %.2f | %5.2f %5.2f | %s" % (
            f, p["turn"], p["lean"], p["drop"], *fist, m["offR"], m["offL"], m["slideR"], m["slideL"], inb))
        if inb or max(m["offR"], m["offL"]) > (1.5 if f in BREAKDOWNS else 1.2) or not (-0.24 <= m["slideR"] <= 0.5 and -0.24 <= m["slideL"] <= 0.5):
            bad.append(f)
    return bad


MOVES = {"BrzUp": dict(keys=UP, end=END, strike=HIT)}

if __name__ == "__main__":
    bad = check(UP)
    if bad:
        sys.exit("REFUSED at %s: an arm inside the body, an arm's top too far off its shoulder, or a leg slid out of range" % bad)
    print("ok")
