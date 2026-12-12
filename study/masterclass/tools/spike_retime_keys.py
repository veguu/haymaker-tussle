"""Cube Spike re-timed (plans/09 Cube Spike - retime.md): the fighter from the hit to the end, as KEYS FOR ECLIPSE ANIMATOR.
Nothing is animated here: this carries poses of real clips onto the fighter's frames and writes them as a Luau table that `spike_retime_apply.luau`
keys into the Eclipse project (the same thing as Eclipse's FILE > Import to Rig, with a mirror and a place). The clip is then edited and baked in Eclipse.
  python tools/spike_retime_keys.py   ->  out/spike_keys.luau  (run from study/masterclass with Blender's python)
Where the poses come from:
  84..124   the fall, the landing and the arm thrown up: the owner's redcube fighter, its frames 64..104, MIRRORED (our spike turns the chest left)
  124..170  its living hold (frames 104..150), sliding back with the slam
  176..216  the same arm-up and settle again for the burst (frames 84..124), sliding back with the blast
  240..345  the stand, the hand going out and the catch: this fighter's own keyed poses (old frames 150..195), moved to the new frames
The head is aimed at what the fighter is watching (the wall, the block, the burst, the little cube), never further than 75 degrees off the chest."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, eclipse
R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
SWAP = {"Torso": "Torso", "Head": "Head", "Right Arm": "Left Arm", "Left Arm": "Right Arm", "Right Leg": "Left Leg", "Left Leg": "Right Leg"}
def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)), "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)),
        "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
S = np.diag([-1., 1, 1, 1])
def mirror(w): return {SWAP[p]: S @ m @ S for p, m in w.items()}
def move(w, d): out = {p: m.copy() for p, m in w.items()}; [out[p].__setitem__((slice(0, 3), 3), out[p][:3, 3] + d) for p in out]; return out
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
out_ = lambda u: 1 - (1 - min(1., max(0., u))) ** 2.2

red = next(x for x in json.load(open("out/clips.json", encoding="utf-8")) if x["id"] == "redcube.rbxl|dafadsf|Chewy_Good|4236")
rc = R.Clip(red); RED = [mirror(rc.pose(t / 60)) for t in range(int(round(rc.length * 60)) + 1)]
OLD = eclipse.clip("out/Cube in Eclipse - before retime.rbxl", "Fighter")      # the fighter as it was before the re-time: the place itself now holds the new clip
# the place: redcube's frame 64 (the top of its fall) stands where our fighter hangs after the hit
HANG = OLD[75]["Torso"][:3, 3] + [0, -.12, -.3]
BASE = np.array([HANG[0] - RED[64]["Torso"][0, 3], 0., HANG[2] - RED[64]["Torso"][2, 3]])
UP = lambda f: np.array([0, .2 * ease((f - 90) / 8), 0])                                 # redcube's feet sit 0.1 to 0.3 studs under our floor
slide = lambda f: np.array([0, 0, 2.0 * out_((f - 113) / 19) + 2.6 * out_((f - 176) / 18)])           # thrown back by the slam, then by the burst
def watch(f):                                                                            # what the eyes are on, in the fighter's space
    if f < 100: return np.array([0, 13 - 7 * ease((f - 84) / 16), -19.])                 # the cube coming down
    if f < 216: return np.array([0, 6.5, -21.])                                          # the block, then the burst
    if f < 300: return np.array([-.6, 11., -15.])                                        # up into the sky, looking for the little cube
    return None                                                                          # then the eyes come down with it: the head keyed for the catch
def aim(w, f, most=75.):
    t = watch(f)
    if t is None: return w
    T = w["Torso"]; neck = (T @ [0, 1, 0, 1])[:3]; d = t - neck; d /= np.linalg.norm(d); fwd = -T[:3, 2]
    a = np.degrees(np.arccos(np.clip(d @ fwd, -1, 1)))
    if a > most: k = most / a; d = fwd * (1 - k) + d * k; d /= np.linalg.norm(d)
    x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, d); H = np.eye(4); H[:3, 0], H[:3, 1], H[:3, 2] = x, y, -d; H[:3, 3] = neck + y * .5
    w = dict(w); w["Head"] = H; return w
POSE = {}
def put(f, w): POSE[f] = aim(w, f)
# ---- the hang after the hit: this fighter's own follow-through, held up
w = move(OLD[78], HANG - OLD[78]["Torso"][:3, 3] + [0, -.05, -.05]); put(78, w)
# ---- the fall, the landing, the arm thrown up, the living hold (redcube 64..150 on frames 84..170)
for f in list(range(84, 106, 2)) + list(range(108, 126, 4)) + list(range(130, 172, 6)): put(f, move(RED[f - 20], BASE + UP(f) + slide(f)))
# ---- the burst: the arm goes up again and settles (redcube 84..124 on 176..216)
for f in [176, 179, 182, 186, 190, 196, 202, 209, 216]: put(f, move(RED[f - 92], BASE + UP(f) + slide(f)))
# ---- up on the feet, the wait, the hand, the catch: this fighter's own poses, where the slides have left them
END = BASE + slide(400); mid = (RED[124]["Torso"][:3, 3] + END) * [1, 0, 1]; home = lambda t: move(OLD[t], mid - OLD[t]["Torso"][:3, 3] * [1, 0, 1] + [0, 0, .5])
def lifted(w, up, tip):                                                                   # the chest rises and tips with a breath; arms and head ride on it, feet stay
    o = {p: m.copy() for p, m in w.items()}; T0 = w["Torso"]; T1 = T0 @ cf((0, up, 0), [1, 0, 0, 0, np.cos(tip), -np.sin(tip), 0, np.sin(tip), np.cos(tip)])
    for p in ("Torso", "Head", "Right Arm", "Left Arm"): o[p] = T1 @ np.linalg.inv(T0) @ w[p]
    return o
put(240, lifted(home(150), -.10, np.radians(5))); put(258, lifted(home(150), .04, np.radians(-3))); put(276, lifted(home(150), -.05, np.radians(1))); put(294, lifted(home(150), .03, np.radians(-4)))
put(308, lifted(home(162), .02, np.radians(-3))); put(318, home(165)); put(322, home(168)); put(332, home(178)); put(345, home(195))
FR = sorted(POSE)
def joint(p, w):
    c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
    return np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
def comps(m): return [round(float(v), 5) for v in (*m[:3, 3], *m[:3, :3].reshape(-1))]
def leg(w, p):
    L = w[p]; top = (L @ [0, 1, 0, 1])[:3]; foot = (L @ [0, -1, 0, 1])[:3]; f = -L[:3, 2]; yaw = np.degrees(np.arctan2(-f[0], -f[2]))
    return [round(float(v), 4) for v in (*top, *foot, yaw)]
# feet that stand must not creep: a foot within 0.12 studs of the floor keeps the place it first touched, until the body is carried away from it by a slide
lines = ["-- written by tools/spike_retime_keys.py: poses for Eclipse, frame by frame (joint transforms at rest = Motor6D.Transform; legs = top x y z, foot x y z, heading)", "return {", " frames={%s}," % ",".join(map(str, FR))]
row = lambda f, v: "{%d,{%s}}" % (f, ",".join(map(str, v)))
for p in PARTS:
    if "Leg" in p: continue
    lines.append(' ["%s"]={%s},' % (p, ",".join(row(f, comps(joint(p, POSE[f]))) for f in FR if not ("Arm" in p and f < 84))))
for p in ("Right Leg", "Left Leg"):
    lines.append(' ["%s"]={%s},' % (p, ",".join(row(f, leg(POSE[f], p)) for f in FR)))
lines.append("}"); import fk; fk.save([fk.still(POSE[f]) for f in FR], "out/w_new.npz")
open("out/spike_keys.luau", "w", encoding="utf-8").write("\n".join(lines)); np.savez("out/spike_new.npz", f=np.array(FR), m=np.array([[POSE[f][p] for p in PARTS] for f in FR]))
print(len(FR), "key frames", FR)
for f in (78, 84, 92, 100, 108, 112, 124, 148, 176, 190, 216, 240, 308, 318, 345):
    w = POSE[f]; T = w["Torso"]; fo = lambda p: (w[p] @ [0, -1, 0, 1])[:3]
    print("%3d torso (%5.2f %5.2f %6.2f) | Rfoot (%5.2f %5.2f %6.2f) Lfoot (%5.2f %5.2f %6.2f) | leg lengths %.2f %.2f | head up %4.0f deg" % (f, *T[:3, 3], *fo("Right Leg"), *fo("Left Leg"), np.linalg.norm((w["Right Leg"] @ [0, 1, 0, 1])[:3] - fo("Right Leg")), np.linalg.norm((w["Left Leg"] @ [0, 1, 0, 1])[:3] - fo("Left Leg")), np.degrees(np.arcsin(-w["Head"][1, 2]))))
# ---- the same table, small enough to hand to Studio through one call: per part a flat list  frame, x, y, z, turn vector (radians) ...
def rotvec(m):
    R_ = m[:3, :3]; a = np.arccos(np.clip((np.trace(R_) - 1) / 2, -1, 1))
    if a < 1e-6: return np.zeros(3)
    ax = np.array([R_[2, 1] - R_[1, 2], R_[0, 2] - R_[2, 0], R_[1, 0] - R_[0, 1]]) / (2 * np.sin(a)); return ax * a
small, total = [], 0.
for p in PARTS:
    if "Leg" in p:
        v = [x for f in FR for x in (f, *[round(q, 3) for q in leg(POSE[f], p)[:6]], round(leg(POSE[f], p)[6], 1))]
    else:
        v = [x for f in FR if not ("Arm" in p and f < 84) for x in (f, *[round(float(q), 3) for q in joint(p, POSE[f])[:3, 3]], *[round(float(q), 4) for q in rotvec(joint(p, POSE[f]))])]
    total += sum(v); small.append('["%s"]={%s}' % (p, ",".join(("%g" % x) for x in v)))
open("out/spike_keys_small.luau", "w", encoding="utf-8").write("{" + ",\n".join(small) + "}")
print("small table %d bytes, sum of all its numbers %.3f" % (os.path.getsize("out/spike_keys_small.luau"), total))
# ---- legs as whole placed parts (x, y, z of the middle and the turn vector), so the foot lock gets the leg's real direction and roll
legs2, sums = [], {}
for p in ("Right Leg", "Left Leg"):
    v = [x for f in FR for x in (f, *[round(float(q), 3) for q in POSE[f][p][:3, 3]], *[round(float(q), 4) for q in rotvec(POSE[f][p])])]
    sums[p] = sum(v); legs2.append('["%s"]={%s}' % (p, ",".join(("%g" % x) for x in v)))
open("out/spike_legs_small.luau", "w", encoding="utf-8").write("{" + ",\n".join(legs2) + "}")
for p in PARTS:
    if "Leg" not in p:
        v = [x for f in FR if not ("Arm" in p and f < 84) for x in (f, *[round(float(q), 3) for q in joint(p, POSE[f])[:3, 3]], *[round(float(q), 4) for q in rotvec(joint(p, POSE[f]))])]; sums[p] = sum(v)
print("sums", {k: round(v, 3) for k, v in sums.items()})
