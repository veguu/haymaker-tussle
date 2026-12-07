"""The Bruiser's uppercut (BrzUp), attempt 19 (2026-12-07). Plan: design/kits/kit_moves_redo_plan.md 4.1.
Why 18 failed as a whole: a solver worked the body out (hips from the legs), so the legs never turned, the rear foot never
pivoted, the load stayed shallow and every part turned around on one frame. Attempts 16-18 all died of a solver.
So this file has NO SOLVER. Every part of every key pose is placed directly, by eye, against the references and a render of the
pose (tools/bruiser_pose_preview.py draws each key from behind and from the side), then keyed in Blender
(tools/bruiser_up_blender.py: one curve per channel; the legs by a foot control and a knee control per leg).

How a pose is written (every value chosen by looking, none worked out):
  hips   (dx, dy, dz): where the chest sits, from the stance's (studs; dy - = lower, dz - = forward)
  turn, lean, bank: the chest's angles (degrees; turn + = right shoulder forward, lean + = forward, bank + = right shoulder down)
  head   (turn, nod) on the neck
  fist   the right fist in the world, with `elbow` the top of the right arm in the chest's space; or `right` = a small nudge of the
         stance's right arm ((fist offset), (top offset)) in the chest's space
  left   the same nudge for the left arm (its glove stays in guard by the chin, plan 4.1)
  legs   per leg: foot (dx, dz, yaw, lift) = the foot moved from its stance spot, turned on its BALL (yaw degrees, + = heel out)
         and lifted off the floor; lean = how far the leg's top (the knee: an R6 leg is one block) leans ahead of the foot along
         the foot's heading. Legs lean only forward and back (the owner, 2026-12-07: "i dont want the legs to go sideways it looks
         weird"), never with the foot in front of the knee. The foot stands on its lowest corner: a leaning leg is up on its toe.
The checks (check()) only MEASURE: the knee ahead of the foot, how far each leg's top sits from its hip, arms against the body and
the legs, the arms off their shoulders. They change nothing.

Learned from (examples, not copied): Boxing Zero's uppercut (qr-FfHXrIus, 60 fps): a deep folded load, low and turned away, knees
well bent, then an explosive rise in about 2 frames into one tall upright column, held. Something Something Battlegrounds
(jURuDnqkyaM 10:11.8, game camera): a small dip and turn, the arm swung up from low, the other hand home.
  <blender python> study/masterclass/tools/bruiser_up.py        (prints the measures of every key)"""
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
# the stance as the GAME shows it: the clip's torso and arms, the legs after Core/Legs.bend (tools/bruiser_stance_bent.py)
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
SOLE = {leg: pt(STANCE[leg], (0, -1, 0)) for leg in ("Right Leg", "Left Leg")}     # the stance's feet (world)
TOP0 = {leg: pt(T0_INV @ STANCE[leg], (0, 1, 0)) for leg in ("Right Leg", "Left Leg")}  # the stance's hip sockets (chest)
FLOORS = {leg: min(pt(STANCE[leg], (x, -1, z))[1] for x in (-.5, .5) for z in (-.5, .5)) for leg in SOLE}
LEAD0 = {leg: float(SOLE[leg][2] - pt(STANCE[leg], (0, 1, 0))[2]) for leg in SOLE}   # 0.46 and 0.36


def leg_posed(leg, foot, lean):
    """the leg as posed: its foot moved by (dx, dz), turned on its ball by yaw (heel out +), lifted; its top `lean` studs ahead
    of the foot straight ahead (no sideways lean, whatever the foot's turn); set down on its lowest corner (+ lift)."""
    dx, dz, yaw, lift = foot
    sign = 1 if leg == "Right Leg" else -1
    turn = ry(sign * yaw)[:3, :3]
    ball = SOLE[leg] + np.array([dx, 0, dz - 0.5])
    sole = ball + turn @ np.array([0, 0, 0.5])
    fwd, right = turn @ np.array([0, 0, -1.0]), turn @ np.array([1.0, 0, 0])
    # the top leans straight ahead (the root's forward), never sideways: the foot's turn shows only as the block turning
    up = np.array([0, math.sqrt(max(4.0 - lean * lean, 0.01)), -lean]); up /= np.linalg.norm(up)
    x = right - up * (right @ up); x /= np.linalg.norm(x)
    z = np.cross(x, up)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, up, z; m[:3, 3] = sole + up
    m[1, 3] += FLOORS[leg] + lift - min(pt(m, (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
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


ZERO = ((0, 0, 0), (0, 0, 0))


def pose(p):
    torso = tr(T0[:3, 3] + np.array(p["hips"])) @ ry(p["turn"]) @ rx(-p["lean"]) @ rz(-p["bank"])
    w = {"Torso": torso, "Head": head_for(torso, *p["head"])}
    if p.get("fist") is not None:
        w["Right Arm"], offR = arm_for(torso, 1, p["fist"], p["elbow"])
    else:
        w["Right Arm"], offR = arm_for(torso, 1, nudge=p.get("right", ZERO))
    if p.get("roll"):  # the forearm's turn about the arm's own length (degrees), set by eye so the arm never spins in a frame
        w["Right Arm"] = w["Right Arm"] @ ry(p["roll"])
    w["Left Arm"], offL = arm_for(torso, -1, nudge=p.get("left", ZERO))
    m = dict(offR=offR, offL=offL)
    for leg in SOLE:
        foot, lean = p["legs"][leg]
        w[leg] = leg_posed(leg, foot, lean)
        top = pt(np.linalg.inv(torso) @ w[leg], (0, 1, 0)) - TOP0[leg]
        m["up" + leg[0]], m["off" + leg[0] + "hip"] = float(top[1]), float(math.hypot(top[0], top[2]))
        m["tilt" + leg[0]] = math.degrees(math.acos(min(1.0, w[leg][1, 1])))
    return w, m


GRID = np.array([[x, y, z, 1] for x in (-0.35, 0, 0.35) for y in (-0.8, -0.4, 0, 0.3) for z in (-0.35, 0, 0.35)]).T


def inside(w):
    """an arm inside the chest (gold/anim/smooth.py's own test)"""
    out = ""
    for part in ("Right Arm", "Left Arm"):
        at = (np.linalg.inv(w["Torso"]) @ w[part] @ GRID)[:3]
        if ((np.abs(at[0]) < 0.85) & (np.abs(at[1]) < 0.85) & (np.abs(at[2]) < 0.4)).sum() > 2: out += part[0]
    return out


def overlap(w):
    """the deepest an arm reaches into a leg or a leg into an arm (studs)"""
    g = np.array([[x, y, z, 1] for x in np.linspace(-.5, .5, 5) for y in np.linspace(-1, 1, 9) for z in np.linspace(-.5, .5, 5)]).T
    worst = 0.0
    for a in ("Right Arm", "Left Arm"):
        for b in ("Right Leg", "Left Leg"):
            for p_, q_ in ((a, b), (b, a)):
                at = (np.linalg.inv(w[q_]) @ w[p_] @ g)[:3]
                depth = np.min(np.stack([.5 - np.abs(at[0]), 1 - np.abs(at[1]), .5 - np.abs(at[2])]), axis=0)
                worst = max(worst, float(depth.max()))
    return worst


# ---------------- the uppercut's key poses (placed by eye; see the preview sheets) ----------------
def L(rfoot, rlean, lfoot, llean): return {"Right Leg": (rfoot, rlean), "Left Leg": (lfoot, llean)}
HOME = (0.0, 0.0, 0.0, 0.0)
STANCE_P = dict(hips=(0, 0, 0), turn=YAW0, lean=LEAN0, bank=0, head=(0, 0), fist=None,
                legs=L(HOME, LEAD0["Right Leg"], HOME, LEAD0["Left Leg"]))
HIT = 11
GUARD = ((0.42, 0.12, 0.3), (0.1, 0.0, 0.1))
UP = {
    0: STANCE_P,
    # 4: the drop begins: knees give forward, the chest starts to fold and turn away, the right hand heads down the front, the
    # left tucks in; the eyes stay on the target
    4: dict(hips=(0.0, -0.16, -0.1), turn=-24, lean=18, bank=4, head=(16, 7),
            fist=(1.55, -0.75, -0.5), elbow=(1.5, 0.45, 0.0), left=((0.25, 0.55, 0.25), (-0.04, 0.0, 0.1)),
            legs=L(HOME, 0.62, HOME, 0.7)),
    # 7: THE LOAD (Boxing Zero's folded crouch, scaled to a quick move): low and folded over the bent front knee, turned away,
    # the right shoulder dipped; both knees well forward of the feet
    7: dict(hips=(0.0, -0.45, -0.3), turn=-47, lean=39, bank=10, head=(44, 14),
            fist=(2.1, -1.4, 0.25), elbow=(1.6, 0.5, 0.1), left=((0.3, 0.85, -0.35), (0.08, 0.02, 0.05)),
            legs=L(HOME, 0.95, HOME, 1.15)),
    # 8: the legs have started up while the arm is still finishing its drop (parts turn around on different frames)
    8: dict(hips=(0.0, -0.4, -0.3), turn=-40, lean=35, bank=8, head=(38, 12),
            fist=(2.2, -1.5, 0.35), elbow=(1.6, 0.55, 0.12), left=((0.3, 0.8, -0.25), (0.08, 0.02, 0.06)),
            legs=L((0.0, 0.0, 8, 0.0), 1.0, HOME, 1.05)),
    # 9: THE DRIVE: the legs push the hips up and turn them through; the rear heel turns out on the ball and the foot starts
    # forward; the fist leaves the hip up the front
    9: dict(hips=(0.0, -0.18, -0.3), turn=-12, lean=17, bank=3, head=(4, 8),
            fist=(1.75, -0.85, -0.25), elbow=(1.7, 0.3, -0.1), roll=-20, left=((0.38, 0.52, 0.23), (0.09, 0.01, 0.11)),
            legs=L((0.0, -0.12, 25, 0.0), 1.0, HOME, 0.8)),
    # 10: the breakdown: up through the stance height, the fist rising close under the chin
    10: dict(hips=(0.0, 0.08, -0.3), turn=5, lean=5, bank=-2, head=(-18, 3),
             fist=(1.25, -0.55, -1.2), elbow=(1.5, 0.5, -0.2), roll=-25, left=GUARD,
             legs=L((0.0, -0.28, 45, 0.0), 0.95, HOME, 0.45)),
    # 11: THE HIT: one tall upright column (the references): the rear foot driven forward and turned out on its ball, heel up,
    # the front leg nearly straight with its knee still just ahead; the fist at the target's chin, the left glove at the cheek
    11: dict(hips=(0.0, 0.2, -0.3), turn=18, lean=-5, bank=-5, head=(-34, -6),
             fist=(0.7, 0.95, -1.6), elbow=(1.42, 0.15, -0.45), left=GUARD,
             legs=L((0.0, -0.4, 60, 0.0), 0.95, HOME, 0.22)),
    # 12: the fist stops hard on the chin (plan: about 0.3 more), the body carries a touch higher and on round
    12: dict(hips=(0.0, 0.22, -0.3), turn=25, lean=-7, bank=-6, head=(-42, -9),
             fist=(0.66, 1.15, -1.58), elbow=(1.37, 0.08, -0.5), left=GUARD,
             legs=L((0.0, -0.4, 60, 0.0), 0.95, HOME, 0.2)),
    # 18: the hold breathes: the chest sways on round and back up, the weight eases into the front knee
    18: dict(hips=(0.0, 0.12, -0.3), turn=33, lean=-2, bank=-3, head=(-47, -12),
             fist=(0.58, 1.32, -1.5), elbow=(1.33, 0.12, -0.5), left=((0.44, 0.14, 0.32), (0.1, 0.0, 0.1)),
             legs=L((0.0, -0.4, 60, 0.0), 0.9, HOME, 0.3)),
    # 22: still alive: the chest comes back, the knees give as the weight starts down
    22: dict(hips=(0.0, 0.04, -0.28), turn=26, lean=1, bank=-3, head=(-40, -9),
             fist=(0.62, 1.22, -1.53), elbow=(1.33, 0.08, -0.5), left=((0.4, 0.12, 0.28), (0.1, 0.0, 0.1)),
             legs=L((0.0, -0.4, 55, 0.0), 0.85, HOME, 0.42)),
    # 28: THE WEIGHT DROPS FIRST: under the stance height, the chest unwinds; the rear foot lifts and comes home (a step), the
    # heel turning back in; the arm is still up
    28: dict(hips=(0.0, -0.16, -0.18), turn=8, lean=8, bank=-1, head=(-22, -1),
             fist=(0.85, 1.05, -1.6), elbow=(1.35, -0.1, -0.5), left=((0.25, 0.46, 0.18), (0.06, 0.0, 0.06)),
             legs=L((0.0, -0.2, 25, 0.18), 0.55, HOME, 0.65)),
    # 33: the rear foot is down on its spot; the body nearly home; now the arm comes down
    33: dict(hips=(0.0, -0.05, -0.05), turn=-6, lean=9, bank=0, head=(-6, 4),
             fist=(1.15, 0.85, -1.72), elbow=(1.4, -0.3, -0.45), left=((0.08, 0.12, 0.06), (0.02, 0.0, 0.02)),
             legs=L(HOME, 0.5, HOME, 0.45)),
    # 39: the arm arrives in its guard last, a touch past it; the body settles into the stance
    39: dict(hips=(0.0, -0.02, 0.0), turn=-13, lean=8, bank=0, head=(-1, 1), fist=None,
             right=((0.04, -0.06, -0.06), (0.02, 0.0, 0.0)), left=((0.02, 0.03, 0.02), (0.0, 0.0, 0.0)),
             legs=L(HOME, 0.48, HOME, 0.38)),
    44: STANCE_P,
}
END = 44
BREAKDOWNS = {10, 12}


def check(keys):
    print("frame | hips dy  turn lean | fist (world)         | arm off R L | R: tilt top-up top-off | L: tilt top-up top-off | limbs | body")
    for f, p in sorted(keys.items()):
        w, m = pose(p)
        fist = pt(w["Right Arm"], (0, -1, 0))
        print("%3d   | %5.2f %5.0f %4.0f | %5.2f %5.2f %5.2f | %.2f %.2f | %3.0f %5.2f %5.2f | %3.0f %5.2f %5.2f | %.2f | %s" % (
            f, p["hips"][1], p["turn"], p["lean"], *fist, m["offR"], m["offL"], m["tiltR"], m["upR"], m["offRhip"],
            m["tiltL"], m["upL"], m["offLhip"], overlap(w), inside(w)))


MOVES = {"BrzUp": dict(keys=UP, end=END, strike=HIT)}

if __name__ == "__main__":
    check(UP)
