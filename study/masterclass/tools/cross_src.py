"""Cross Burn (plan 02b): put REAL R6 poses on the master's q_rig bodies, from study clips, instead of typed numbers.

  blender -b out/crossburn/crossburn.blend --python-exit-code 1 --python tools/cross_src.py -- <recipe.json> [--save] [--proof F]

A pose comes from a clip that tools/moon_src.py can read (its CLIPS, plus any clip of out/clips.json or the toolbox bank
named in the recipe's "clips"), at a source frame (60 a second). It is placed in the scene (Roblox axes, the floor at
y 0, the fighter's root at x 0 z 0, the target's at z -D) at a spot and a heading (degrees right of facing -z), and the
rig's controls are set so its parts land where the clip's parts are: Body from the Torso, Head and the arms from their
parts, each Knee on its leg's top, each Foot on its sole. Nothing is computed into a pose: the pose is the clip's.

Recipe:
  {"clips": {"guard": "103985516704489", "ashina": "AshinaCross|SekiroGuy"},       optional extra sources by bank id
   "rigs": {"Target": {"clear": true,
             "keys": [{"f": 0, "src": "guard", "at": 12, "x": 0, "z": -14, "h": 180},
                      {"f": 40, "same": 0},                                     a hold: the pose of frame 0 again
                      {"f": 60, "src": "guard", "at": 30, "x": 0, "z": -14, "h": 180, "parts": ["Head", "Right Arm"]}],
             "plant": {"L": [[0, 120], [150, 570]], "R": [[0, 570]]}}}}            planted spans [land, last planted]
"parts" keys only those controls (the others keep the frame's pose from the keys before). "interp" sets every control key's interpolation (CONSTANT for blocking, BEZIER for the spline), and "sharp": [frames]
gives those keys VECTOR handles (snaps and impacts). "plant" spans are applied
after all keys with q_rig.land(floor 0) and q_rig.lift, so a planted sole is pinned where the clip put it.
--proof F: no recipe; re-keys frame F of every rig from its own evaluated parts and prints the worst difference.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "animations", "hand"))
import q_rig  # noqa: E402
import r6_rig  # noqa: E402

M = r6_rig.M
MI = M.inverted()
PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
CTRL = {"Body": "Torso", "Head": "Head", "Right Arm": "Right Arm", "Left Arm": "Left Arm"}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene


def upd():
    bpy.context.view_layer.update()


def scene_parts(rig):
    """every part's frame in scene Roblox axes (what qbake writes before making it root-relative)"""
    return {p: MI @ q_rig.part_world(rig, p) for p in PARTS}


def set_world(rig, bname, w):
    pb = rig.pose.bones[bname]
    old = pb.rotation_euler.copy()
    pb.matrix = rig.matrix_world.inverted() @ w
    upd()
    pb.rotation_euler = pb.matrix_basis.to_euler(pb.rotation_mode, old)
    upd()


def apply(rig, W, only=None):
    """W: part -> 4x4 Matrix in scene Roblox axes. Sets the controls; returns nothing (keys are made by the caller)."""
    want = lambda c: only is None or c in only  # noqa: E731
    cur = scene_parts(rig)
    # offsets measured on the rig as it stands (each is rigid: Body->Torso, the FK deform bones -> their parts)
    off = {c: (M @ cur[p]).inverted() @ q_rig.world(rig, c) for c, p in CTRL.items()}
    if want("Body"):
        set_world(rig, "Body", (M @ W["Torso"]) @ off["Body"])
    for s, side in q_rig.SIDES:
        leg = side + " Leg"
        if want("Knee." + s):
            kw = q_rig.world(rig, "Knee." + s).copy()
            kw.translation = (M @ W[leg] @ Matrix.Translation((0, 1, 0))).translation
            set_world(rig, "Knee." + s, kw)
        if want("Foot." + s):
            set_world(rig, "Foot." + s, M @ W[leg] @ Matrix.Translation((0, -1, 0)))
    for c in ("Head", "Right Arm", "Left Arm"):
        if want(c):
            set_world(rig, c, (M @ W[CTRL[c]]) @ off[c])


def key_controls(rig, f, only=None):
    for c in q_rig.CONTROLS:
        if c == "Travel" or (only is not None and c not in only):
            continue
        q_rig.key_bone(rig, c, f)


def worst(a, b):
    return max(max(abs(a[p][i][j] - b[p][i][j]) for i in range(3) for j in range(4)) for p in PARTS)


def to_matrix(m):
    return Matrix([list(map(float, row)) for row in np.asarray(m, float)[:4]])


def place(x, z, h, p=0.0, y=0.0):
    # p: tip the source pose forward by p degrees about its root (for arms taken from an upright clip onto a leaning body)
    return (Matrix.Translation((x, 3.0 + y, z)) @ Matrix.Rotation(math.radians(-h), 4, "Y")
            @ Matrix.Rotation(math.radians(-p), 4, "X"))


def load_sources(extra):
    import moon_src as S
    import flowprint as F
    import gzip
    if extra:
        bank = json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8"))
        tool = json.load(gzip.open(os.path.join(REPO, "study", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
        for name, ref in extra.items():
            hit = [c for c in bank if ref in c["id"]] + [c for c in tool if str(c.get("id")) == ref]
            if not hit:
                raise SystemExit("cross_src: no clip matches %r" % ref)
            S.CLIPS[name] = F.R.Clip(hit[0])
    return S


def proof(f):
    for rig in [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("q_rig")]:
        sc.frame_set(f)
        upd()
        before = scene_parts(rig)
        for s, _ in q_rig.SIDES:
            rig.pose.bones["Foot." + s]["plant"] = 0.0  # carried, so the Foot itself is what is set (not saved)
        apply(rig, before)
        print("cross_src proof %s f%d: worst difference %.6f" % (rig.name, f, worst(before, scene_parts(rig))))


def run(recipe):
    S = load_sources(recipe.get("clips"))
    for rname, spec in recipe["rigs"].items():
        rig = bpy.data.objects[rname]
        if spec.get("clear"):
            cb = q_rig.channelbag(rig)
            for fc in list(cb.fcurves):
                cb.fcurves.remove(fc)
            for pb in rig.pose.bones:
                pb.matrix_basis = Matrix.Identity(4)
            for s, _ in q_rig.SIDES:
                pb = rig.pose.bones["Foot." + s]
                pb["plant"] = 0.0
                pb.keyframe_insert('["plant"]', frame=sc.frame_start)
            q_rig.constant_switches(rig)
        done = {}
        for k in sorted(spec["keys"], key=lambda k: k["f"]):
            f = k["f"]
            sc.frame_set(f)
            upd()
            if "same" in k:
                W = done[k["same"]]
            else:
                pl = place(k.get("x", 0.0), k.get("z", 0.0), k.get("h", 0.0), k.get("p", 0.0), k.get("y", 0.0))
                src = S.world(k["src"], k["at"])
                W = {p: pl @ to_matrix(src[p]) for p in PARTS}
            only = set(k["parts"]) if "parts" in k else None
            apply(rig, W, only)
            key_controls(rig, f, only)
            done[f] = scene_parts(rig)
            err = worst(W, done[f]) if only is None else 0.0
            print("cross_src %s f%d %s: parts off the source by %.3f" % (rname, f, k.get("src", "same"), err))
        for s, spans in spec.get("plant", {}).items():
            for a, b in spans:
                q_rig.land(rig, s, a, floor=0.0)
                if b < sc.frame_end:
                    q_rig.lift(rig, s, b)
        if spec.get("interp"):
            for fc in q_rig.channelbag(rig).fcurves:
                if "plant" not in fc.data_path:
                    for kp in fc.keyframe_points:
                        kp.interpolation = spec["interp"]
                        if int(round(kp.co.x)) in spec.get("sharp", []):
                            kp.handle_left_type = kp.handle_right_type = "VECTOR"
                    fc.update()
    if "--save" in argv:
        bpy.ops.wm.save_mainfile()
        print("cross_src: saved", bpy.data.filepath)


if "--proof" in argv:
    proof(int(argv[argv.index("--proof") + 1]))
else:
    run(json.load(open(argv[0], encoding="utf-8")))
