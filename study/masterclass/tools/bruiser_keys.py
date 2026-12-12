"""The Bruiser's kit moves (design/kits/kit_moves_redo_plan.md, section 4, agreed 2026-12-06) as KEYS FOR ECLIPSE ANIMATOR.
Nothing is animated here: each move is ONE real clip carried onto the game's frames with a time map, keyed into Eclipse by
tools/flashover_apply.luau, foot-locked and eased there, and baked there.
  python tools/bruiser_keys.py <move>   ->  out/bruiser/<move>_keys.luau and out/bruiser/<move>_premap.json   (from study/masterclass)
The premap is the same keys as a plain clip, for a film BEFORE Studio (gold/anim/reel.py); it is not the piece.

BrzUp, the uppercut. Source: the quicker twin of "m1 (uppercut)" in the owner's inventory ("Imported Animation Clip",
  133421301201396), one of the two clips the 12-02 uppercut was built from. It coils for 11 frames (down 0.6, turned 48 degrees away,
  leaning 36 in, the fist sinking past the hip), drives for five (11..16: the fist up the middle at 1.5, 1.5, 1.4, 1.2, 0.9 studs a
  frame, at head height in front on its 15) and leans back under the fist.
  Time map (one clip, no gaps): its 0..11 on 0..6, its drive 11..15 on 6..11 (the game's hit, gold/anim/to_game.py TIMES["Up"]),
  its follow-through 15..16.2 on 11..13 (the fist slows over three frames, as the owner's approved uppercut does: 1.36, 1.06, 0.54),
  and its 16.2..17 slowed over 13..21 as the alive hold. No key between the stance's guard and the coil, so the drop from the guard
  (the source starts with its arms hanging) spreads over all six frames.
  Attempt 6 (thrown away): a key on 3 dropped the fist 2.7 studs from the guard in three frames (1.47 a frame) and the hold stopped
  it dead after the hit (1.03 then 0.16): 0.077.
  Attempt 7 (thrown away): 0.061 and the hit at 66% of the top speed: the source is fastest at its release (11..12), and its drive
  mapped evenly put that peak three frames before the hit. Now its release 11..12.6 plays over 6..9 and 12.6..15 over 9..11, so the
  drive gathers speed into the hit.
  Attempt 8 (thrown away): 0.068, peak 1.96 on 10. Why 6..8 all failed: its coil winds the fist 1.5 studs behind the hip, and undoing
  that inside five drive frames is violent however it is warped (the approved uppercut never takes the fist behind the hip).
  Now: its frames 7..11 are cut. They are a there-and-back loop: its 6 (fist low by the hip, chest ~20 degrees away) and its 12 (the
  fist back at the hip after the wind-back) are 0.4 studs apart. So: its coil 0..6 on 0..6, its drive 12..15 on 6..11.
  Attempts 1..5 (thrown away 2026-12-06) used its sister clip 133460444099385, whose coil holds for 16 frames with the fist behind
  the back and whose drive swings wide: squeezed into our frames it measured 0.133 and 0.137, and keyed around its gaps it put the
  fist's top speed in the frames before the hit (1.3 at frame 8, 0.9 at the hit) however its curves were set.
Changed from the source, and why (each a scale of its own travel, nothing invented):
  - after the strike its turn goes on to 95 degrees and it hops; the feet stay planted here (plan 4.1), so the turn past the strike
    is kept at a third and the torso never rises above the standing height.
  - the left hand: the source drops it behind the hip; the plan and the vault (uppercut lesson "the other hand stays at the chin")
    keep it in the Bruiser's own guard, so it is the stance's left arm on the torso throughout.
  - the lean back after the strike at 0.6 of the source's.
Typed here and nowhere else: WHEN (the output frames). The start and end are the Bruiser's stance (gold/anim/stance_bruiser.json).
The legs are written from the source but are foot-locked in Eclipse on the stance's feet (E.legs), so the feet never slide."""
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
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
tool = json.load(gzip.open(os.path.join(HERE, "..", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
tool = list(tool.values()) if isinstance(tool, dict) else tool
by_id = lambda i: R.Clip(next(x for x in tool if str(x.get("id")) == i))
STANCE = R.load(os.path.join(HERE, "..", "..", "gold", "anim", "stance_bruiser.json"))[0][0].pose(0)


def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out


def roty(d, about):
    a = np.radians(d); m = np.eye(4); m[0, 0] = m[2, 2] = np.cos(a); m[0, 2] = np.sin(a); m[2, 0] = -np.sin(a)
    t = np.eye(4); t[:3, 3] = about; return t @ m @ np.linalg.inv(t)


def rotx(d, about):
    a = np.radians(d); m = np.eye(4); m[1, 1] = m[2, 2] = np.cos(a); m[1, 2] = -np.sin(a); m[2, 1] = np.sin(a)
    t = np.eye(4); t[:3, 3] = about; return t @ m @ np.linalg.inv(t)


def yaw(w): t = w["Torso"]; return np.degrees(np.arctan2(t[0, 2], t[2, 2]))


def guard(w):
    """the stance's left arm, carried on this frame's torso"""
    rel = np.linalg.inv(STANCE["Torso"]) @ STANCE["Left Arm"]
    return {**w, "Left Arm": w["Torso"] @ rel}


def upper(w, m):
    """turn everything above the hips by m (the legs stay; Eclipse foot-locks them)"""
    return {p: (w[p] if "Leg" in p else m @ w[p]) for p in PARTS}


# ---------------- BrzUp ----------------
UP = by_id("133421301201396")
STRIKE_SRC, STRIKE = 15, 11
UP_MAP = [(6, 6), (9, 13.3), (STRIKE, STRIKE_SRC), (13, 16.2), (17, 16.6), (21, 17)]  # (output frame, source frame)
UP_END = 44  # back in the stance; the arm comes down last (its key lands 4 frames after the body's)


def up_pose(f):
    s = dict(UP_MAP)[f]
    w = {p: m.copy() for p, m in UP.pose(s / 60).items()}
    if s > STRIKE_SRC:  # the turn and the lean past the strike are kept at a third and 0.6
        at = w["Torso"][:3, 3].copy()
        ys = yaw(UP.pose(STRIKE_SRC / 60))
        w = upper(w, roty(-(yaw(w) - ys) * (2 / 3), at))
        t = w["Torso"]; lean = np.degrees(np.arctan2(-t[2, 1], t[1, 1]))
        if lean < 0: w = upper(w, rotx(lean * 0.4, at))
    rise = w["Torso"][1, 3] - min(w["Torso"][1, 3], -0.05)  # the feet stay down: never above the standing height
    for p in PARTS: w[p][1, 3] -= rise
    return guard(w)


MOVES = {"BrzUp": dict(keys=[(0, STANCE)] + [(f, up_pose(f)) for f, _ in UP_MAP] + [(UP_END - 4, None), (UP_END, STANCE)], strike=STRIKE, end=UP_END)}


def build(name):
    mv = MOVES[name]; rows = []
    for f, w in mv["keys"]:
        if w is None:  # the body is home, the right arm still on its way down: the stance with the last pose's right arm, half way
            last = mv["keys"][-3][1]; arm = np.linalg.inv(last["Torso"]) @ last["Right Arm"]; home = np.linalg.inv(STANCE["Torso"]) @ STANCE["Right Arm"]
            q = R.slerp(R.to_quat(arm[:3, :3]), R.to_quat(home[:3, :3]), 0.5); mid = R.to_matrix(q, (arm[:3, 3] + home[:3, 3]) / 2)
            w = {**STANCE, "Right Arm": STANCE["Torso"] @ mid}
        rows.append((f, w))
    return rows


def comp(m): return [float("%.4f" % v) for v in [*m[:3, 3], *m[:3, :3].flatten()]]


if __name__ == "__main__":
    name = sys.argv[1]
    rows = build(name)
    os.makedirs(os.path.join(HERE, "out", "bruiser"), exist_ok=True)
    with open(os.path.join(HERE, "out", "bruiser", name + "_keys.luau"), "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, ",".join("%.4f" % v for v in comp(joints(w)[p]))) for f, w in rows)))
        speed = MOVES[name].get("speed", {})  # E.key's {leave, arrive} speeds for the segment starting at that frame
        o.write(" SPEED={%s},\n" % ",".join("[%d]={%s,%s}" % (f, "nil" if a is None else a, "nil" if b is None else b) for f, (a, b) in speed.items()))
        o.write("}\n")
    clip = {"id": name, "name": name, "loop": False, "keys": [{"t": f / 60, "poses": {p: {"cf": comp(joints(w)[p]), "style": "Cubic", "dir": "InOut"} for p in PARTS}} for f, w in rows]}
    json.dump([clip], open(os.path.join(HERE, "out", "bruiser", name + "_premap.json"), "w"))
    for f, w in rows:
        t = w["Torso"]; h = (w["Right Arm"] @ [0, -1, 0, 1])[:3] - t[:3, 3]
        print("%3d torso y %5.2f yaw %6.1f lean %5.1f | right fist %5.2f %5.2f %5.2f" % (f, t[1, 3], yaw(w), np.degrees(np.arctan2(-t[2, 1], t[1, 1])), *h))
