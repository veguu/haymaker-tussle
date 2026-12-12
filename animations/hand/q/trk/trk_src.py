"""Trickster Roll: put REAL R6 poses on a master's q_rig body from a recipe (the owner's 2026-12-11 rule: R6 references
only; the simplest way). A copy of study/masterclass/tools/cross_src.py's method for this folder, with two additions:
a pose can be set to a torso height or laid on the floor, and the rig's own frame 0 (the Trickster's stance) is a source.

  blender -b animations/hand/q/trk/<Clip>.blend --python-exit-code 1 --python animations/hand/q/trk/trk_src.py -- <recipe.json>

Recipe:
  {"clips": {"froll": "9924289462", "broll": "9924280977"},          toolbox ids (study/toolbox_anims) by name
   "keys": [{"f": 3, "src": "froll", "at": 9, "h": 0, "x": 0, "z": 0, "torso": 2.7},
            {"f": 6, "src": "froll", "at": 15, "floor": true},       lowest corner of the body exactly on the floor
            {"f": 26, "same": 21},                                   a hold: frame 21's pose again
            {"f": 54, "src": "stance"}],                             the rig's own frame 0
   "plant": {"L": [[0, 3]], "R": [[0, 0], [21, 54]]},                planted spans [land, last planted]
   "ease": {"21": "EASE_OUT"}}                                        optional easing per key frame (BEZIER keys)
Also: "bank" (degrees about the travel axis, so the roll goes over a shoulder), "dense": [a, b] (every frame between two
keys of the same clip keyed at the in-between time, bank and height), "raise": [{"f": 32, "L": 0.6}] (a stepping foot
lifted mid-step), "twist_from": 17 (from that frame a sole may be turned 180 about the vertical so the leg never spins
about its own length in one frame). After the plants a carried leg under the floor is lifted onto it, frame by frame.
Sources besides "clips": stance (the rig's frame 0), sprint, land, brake, skid, tumble (the game's own clips, moon_src).
Any pose is clamped so no corner of any part is under the floor. Saves the file."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "study", "masterclass", "tools"))
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
sys.path.insert(0, os.path.join(REPO, "gold", "tools"))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402
import r6_clips as R  # noqa: E402

M = r6_rig.M
MI = M.inverted()
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
CTRL = {"Body": "Torso", "Head": "Head", "Right Arm": "Right Arm", "Left Arm": "Left Arm"}
sc = bpy.context.scene
rig = bpy.data.objects["Fighter"]


def upd():
    bpy.context.view_layer.update()


def scene_parts():
    return {p: MI @ q_rig.part_world(rig, p) for p in PARTS}


def set_world(bname, w):
    pb = rig.pose.bones[bname]
    old = pb.rotation_euler.copy()
    pb.matrix = rig.matrix_world.inverted() @ w
    upd()
    pb.rotation_euler = pb.matrix_basis.to_euler(pb.rotation_mode, old)
    upd()


def apply(W, only=None):
    want = lambda c: only is None or c in only  # noqa: E731
    cur = scene_parts()
    off = {c: (M @ cur[p]).inverted() @ q_rig.world(rig, c) for c, p in CTRL.items()}
    if want("Body"):
        set_world("Body", (M @ W["Torso"]) @ off["Body"])
    for s, side in q_rig.SIDES:
        leg = side + " Leg"
        if want("Knee." + s):
            kw = q_rig.world(rig, "Knee." + s).copy()
            kw.translation = (M @ W[leg] @ Matrix.Translation((0, 1, 0))).translation
            set_world("Knee." + s, kw)
        if want("Foot." + s):
            set_world("Foot." + s, M @ W[leg] @ Matrix.Translation((0, -1, 0)))
    for c in ("Head", "Right Arm", "Left Arm"):
        if want(c):
            set_world(c, (M @ W[CTRL[c]]) @ off[c])


def key_controls(f, only=None):
    for c in q_rig.CONTROLS:
        if c == "Travel" or (only is not None and c not in only):
            continue
        q_rig.key_bone(rig, c, f)


def lowest(W):
    lo = 1e9
    for p, m in W.items():
        sx, sy, sz = R.SIZES[p]
        for a in (-1, 1):
            for b in (-1, 1):
                for d in (-1, 1):
                    v = m @ np.array([a * sx / 2, b * sy / 2, d * sz / 2, 1.0])
                    lo = min(lo, v[1])
    return lo


def fold(m, part, torso):
    """A limb whose box would go under the floor is swung up about its top (the R6 legs of these clips pass through the
    floor; here the limb folds up toward level instead, keeping its own heading), 2 degrees at a time, at most 60."""
    if lowest({part: m}) >= 0.0:
        return m
    top = m @ np.array([0.0, 1.0, 0.0, 1.0])
    down = (m @ np.array([0.0, -1.0, 0.0, 1.0]) - top)[:3]
    axis = np.cross(down, [0.0, 1.0, 0.0])
    if np.linalg.norm(axis) < 1e-3:
        axis = torso[:3, 0]
    axis = axis / np.linalg.norm(axis)
    for deg in range(2, 62, 2):
        a = math.radians(deg)
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        Rm = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
        T = np.eye(4)
        T[:3, :3] = Rm
        T[:3, 3] = top[:3] - Rm @ top[:3]
        n = T @ m
        if lowest({part: n}) >= 0.0:
            return n
    return n  # as far as 60 degrees; the whole pose is raised for the rest (a limb never flips over)


def place(x, z, h):
    a = math.radians(-h)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    m[:3, 3] = (x, 3.0, z)
    return m


def sources(extra):
    import moon_src as S
    import flowprint as F
    import gzip
    tool = json.load(gzip.open(os.path.join(REPO, "study", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
    tool = list(tool.values()) if isinstance(tool, dict) else tool
    for name, ref in (extra or {}).items():
        hit = [c for c in tool if str(c.get("id")) == ref]
        if not hit:
            raise SystemExit("trk_src: no toolbox clip %r" % ref)
        S.CLIPS[name] = F.R.Clip(hit[0])
    return S


recipe = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
if "dense" in recipe:  # every frame inside the span keyed from the same clip, its time, bank and height in between
    a0, b0 = recipe["dense"]
    ks = sorted(recipe["keys"], key=lambda k: k["f"])
    add = []
    for k1, k2 in zip(ks, ks[1:]):
        if k1.get("src") != k2.get("src") or "at" not in k1 or "at" not in k2 or k1["f"] < a0 or k2["f"] > b0:
            continue
        for f in range(k1["f"] + 1, k2["f"]):
            t = (f - k1["f"]) / (k2["f"] - k1["f"])
            n = {"f": f, "src": k1["src"], "at": k1["at"] + (k2["at"] - k1["at"]) * t,
                 "bank": k1.get("bank", 0.0) + (k2.get("bank", 0.0) - k1.get("bank", 0.0)) * t}
            if "torso" in k1 and "torso" in k2:
                n["torso"] = k1["torso"] + (k2["torso"] - k1["torso"]) * t
            else:
                n["floor"] = True
            add.append(n)
    recipe["keys"] += add
S = sources(recipe.get("clips"))
for s_ in "LR":  # carried while the poses are keyed (a pinned foot would bend every leg back to the stance's spot)
    pb_ = rig.pose.bones["Foot." + s_]
    pb_["plant"] = 0.0
    pb_.keyframe_insert('["plant"]', frame=0)
q_rig.constant_switches(rig)
sc.frame_set(0)
upd()
STANCE = {p: np.array(m) for p, m in scene_parts().items()}
done = {0: STANCE}
for k in sorted(recipe["keys"], key=lambda k: k["f"]):
    f = k["f"]
    sc.frame_set(f)
    upd()
    if "same" in k:
        W = done[k["same"]]
    elif k["src"] == "stance":
        W = STANCE
    else:
        pl = place(k.get("x", 0.0), k.get("z", 0.0), k.get("h", 0.0))
        if k.get("bank"):  # tipped onto a shoulder about the travel axis (the roll goes over the shoulder, not the head)
            b = math.radians(k["bank"])
            Bm = np.eye(4)
            Bm[0, 0], Bm[0, 1], Bm[1, 0], Bm[1, 1] = math.cos(b), -math.sin(b), math.sin(b), math.cos(b)
            pl = pl @ Bm
        src = S.world(k["src"], k["at"], loop=k.get("loop", False))
        W = {p: pl @ np.asarray(src[p], float) for p in PARTS}
        dy = 0.0
        core = {p: W[p] for p in ("Torso", "Head")}
        if "torso" in k:
            dy = k["torso"] - W["Torso"][1, 3]
        elif k.get("floor"):
            dy = -lowest(core)
        dy = max(dy, -lowest(core))
        for p in W:
            W[p] = W[p].copy()
            W[p][1, 3] += dy
        for p in ("Right Arm", "Left Arm", "Right Leg", "Left Leg"):
            W[p] = fold(W[p], p, W["Torso"])
        rest = lowest(W)
        if rest < 0.0:
            for p in W:
                W[p][1, 3] -= rest
    only = set(k["parts"]) if "parts" in k else None
    apply({p: Matrix(np.asarray(W[p]).tolist()) for p in PARTS}, only)
    key_controls(f, only)
    got = scene_parts()
    done[f] = {p: np.array(m) for p, m in got.items()}
    errs = {p: round(float(np.linalg.norm(np.asarray(W[p])[:3, 3] - np.array(got[p])[:3, 3])), 2) for p in PARTS}
    err = max(errs.values()) if only is None else 0.0
    if err > 0.1:
        print("   per part", errs)
    print("trk_src f%d %s: torso %.2f lowest %.2f off the source by %.3f" % (
        f, k.get("src", "same"), got["Torso"][1][3], lowest(done[f]), err))
for r in recipe.get("raise", []):  # a stepping foot lifted at the middle of its step: {"f": 32, "L": 0.55}
    sc.frame_set(r["f"])
    upd()
    for s in "LR":
        if s in r:
            w = q_rig.world(rig, "Foot." + s).copy()
            w.translation.z += r[s]
            set_world("Foot." + s, w)
            q_rig.key_bone(rig, "Foot." + s, r["f"])
            print("trk_src raise %s f%d by %.2f" % (s, r["f"], r[s]))
def turn_between(a, b):
    t = a.rotation_difference(b).angle
    return min(t, 2 * math.pi - t)


def twist_pass():
    """Every Foot and pin key, in time order, takes the turn (as is, or 180 about the vertical through it) nearest the
    sole the frame before: a turn of a sole about the vertical changes only the leg's twist, never where it stands."""
    for s in "LR":
        frames = sorted({round(k.co[0]) for fc in q_rig.channelbag(rig).fcurves
                         if fc.data_path.startswith('pose.bones["Foot.%s"]' % s) or fc.data_path.startswith('pose.bones["PIN-Foot.%s"]' % s)
                         for k in fc.keyframe_points})
        for f in frames:
            if f < recipe.get("twist_from", 1):  # the roll's own turns are left alone
                continue
            sc.frame_set(f - 1)
            upd()
            prev = q_rig.part_world(rig, dict(q_rig.SIDES)[s] + " Leg").to_quaternion()
            sc.frame_set(f)
            upd()
            here = q_rig.part_world(rig, dict(q_rig.SIDES)[s] + " Leg").to_quaternion()
            if turn_between(here, prev) < math.radians(100):
                continue
            for c in ("Foot." + s, "PIN-Foot." + s):
                w = q_rig.world(rig, c).copy()
                turn = Matrix.Translation(w.translation) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-w.translation)
                set_world(c, turn @ w)
                q_rig.key_bone(rig, c, f)
            sc.frame_set(f)
            upd()
            after = turn_between(q_rig.part_world(rig, dict(q_rig.SIDES)[s] + " Leg").to_quaternion(), prev)
            print("trk_src %s sole at f%d turned 180: leg turn %.0f -> %.0f" % (s, f, math.degrees(turn_between(here, prev)), math.degrees(after)))


def planted(s, f):
    fc = next((c for c in q_rig.channelbag(rig).fcurves if c.data_path == 'pose.bones["Foot.%s"]["plant"]' % s), None)
    return fc is not None and fc.evaluate(f) > 0.5


for s, spans in recipe.get("plant", {}).items():
    for a, b in spans:
        if a > 0:
            q_rig.land(rig, s, a, floor=0.0)
            sc.frame_set(a)
            upd()
            side = dict(q_rig.SIDES)[s]
            lo = lowest({side + " Leg": np.array(scene_parts()[side + " Leg"])})
            if lo < -0.02:  # a slanted leg stands on its toe edge: the pin rises until its low corner is on the floor
                q_rig.land(rig, s, a, floor=-lo)
            # a sole laid flat from a leg pointing up can come out turned 180 about the vertical: the pin keeps the
            # turn nearest the carried foot of the frame before, or the leg spins about its own length in one frame
            sc.frame_set(a - 1)
            upd()
            prev = q_rig.world(rig, "Foot." + s).to_quaternion()
            sc.frame_set(a)
            upd()
            pin = q_rig.world(rig, "PIN-Foot." + s).copy()
            turn = Matrix.Translation(pin.translation) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation(-pin.translation)
            if (turn @ pin).to_quaternion().rotation_difference(prev).angle < pin.to_quaternion().rotation_difference(prev).angle - 0.3:
                for c in ("PIN-Foot." + s, "Foot." + s):
                    set_world(c, turn @ q_rig.world(rig, c))
                    q_rig.key_bone(rig, c, a)
                print("trk_src %s pin at f%d turned 180 to meet the carried foot" % (s, a))
        else:
            pb_ = rig.pose.bones["Foot." + s]
            pb_["plant"] = 1.0
            pb_.keyframe_insert('["plant"]', frame=0)
            q_rig.constant_switches(rig)
        if b < sc.frame_end:
            q_rig.lift(rig, s, b)
for _ in range(2):  # the floor: a carried foot whose leg would go under the floor is lifted onto it on that frame
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        upd()
        parts = scene_parts()
        for s, side in q_rig.SIDES:
            if planted(s, f):
                continue
            lo = lowest({side + " Leg": np.array(parts[side + " Leg"])})
            if lo < -0.02:
                w = q_rig.world(rig, "Foot." + s).copy()
                w.translation.z += -lo + 0.01
                set_world("Foot." + s, w)
                q_rig.key_bone(rig, "Foot." + s, f)
twist_pass()
under = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    upd()
    lo = lowest({p: np.array(m) for p, m in scene_parts().items()})
    if lo < -0.05:
        under.append((f, round(lo, 2)))
print("trk_src under the floor after the lift:", under)
for fs, easing in recipe.get("ease", {}).items():
    for fc in q_rig.channelbag(rig).fcurves:
        if "plant" in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            if round(kp.co[0]) == int(fs):
                kp.interpolation = "BEZIER" if easing == "AUTO" else "QUAD"
                if easing != "AUTO":
                    kp.easing = easing
bpy.ops.wm.save_mainfile()
print("trk_src: saved", bpy.data.filepath)
