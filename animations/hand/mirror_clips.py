"""Left-handed clips from finished right-handed ones: src/shared/Config/AnimClipsHandMirror.luau.

  "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" animations/hand/mirror_clips.py

Run AFTER animations/export_hand_clips.py (it reads that script's animations/hand/out/<Clip>.dense.json).
mirror_jab.py's method (owner, 2026-11-26: "ok now could you mirror that"), for any clip that starts and ends
on Guard: every PART is mirrored in root space and the joints solved back; the torso, head and legs play the
mirrored MOTION on top of the real Guard (so the first and last frame are exactly Guard), the arms are the
plain mirror, eased in from Guard and back out over BLEND seconds.
"""
import importlib.util
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("bc", os.path.join(os.path.dirname(HERE), "build_clips.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)
TARGET = os.path.join(HERE, "..", "..", "src", "shared", "Config", "AnimClipsHandMirror.luau")
PAIRS = (("JabRight", "JabLeft"), ("BoxHook", "BoxHookLeft"))
SWAP = {"Right Arm": "Left Arm", "Left Arm": "Right Arm", "Right Leg": "Left Leg", "Left Leg": "Right Leg"}
ORDER = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
S = ((-1, 0, 0), (0, 1, 0), (0, 0, 1))
BLEND = 0.05


def cf(v):
    return (bc.angles(v[0], v[1], v[2]), (v[3], v[4], v[5]))


def values(c):
    return bc.to_euler(c[0]) + tuple(c[1])


def mirrored(pose):
    parts = bc.part_transforms(pose)
    world = {}
    for name, (rot, pos) in parts.items():
        world[SWAP.get(name, name)] = (bc.mat_mul(bc.mat_mul(S, rot), S), bc.mat_vec(S, pos))
    root = (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0))
    out = {}
    for name in pose:
        c0r, c0p, c1r, c1p = bc.JOINTS[name]
        parent = root if name == "Torso" else world["Torso"]
        t = bc.combine(bc.combine(bc.inverse((c0r, c0p)), bc.inverse(parent)), bc.combine(world[name], (c1r, c1p)))
        out[name] = values(t)
    return out


def lerp_values(a, b, w):
    out = []
    for k in range(6):
        d = b[k] - a[k]
        if k < 3:
            d = (d + 180) % 360 - 180
        out.append(a[k] + d * w)
    return tuple(out)


def mirror_clip(clip):
    frames = [(f["t"], {n: tuple(v) for n, v in f["pose"].items()}) for f in clip["frames"]]
    guard = frames[0][1]
    m0 = mirrored(guard)
    end = frames[-1][0]

    def weight(t):
        w = max(min(t / BLEND, (end - t) / BLEND, 1.0), 0.0)
        return w * w * (3 - 2 * w)

    out = []
    for t, pose in frames:
        m = mirrored(pose)
        new = {}
        for joint in ORDER:
            if joint not in guard:
                continue
            if "Arm" in joint:
                new[joint] = lerp_values(guard[joint], m[joint], weight(t))
            else:
                delta = bc.combine(cf(m[joint]), bc.inverse(cf(m0[joint])))
                new[joint] = values(bc.combine(delta, cf(guard[joint])))
        out.append((t, new))
    for i in range(1, len(out)):
        for joint, v in out[i][1].items():
            prev = out[i - 1][1][joint]
            out[i][1][joint] = tuple((v[k] + 360 * round((prev[k] - v[k]) / 360)) if k < 3 else v[k] for k in range(6))
    ok = all(math.isclose(a, b, abs_tol=1e-3) for n in guard for a, b in zip(out[0][1][n], guard[n]))
    result = dict(clip)
    result["frames"] = [{"t": t, "pose": pose} for t, pose in out]
    return result, ok


clips = {}
for source, name in PAIRS:
    with open(os.path.join(HERE, "out", source + ".dense.json"), encoding="utf-8") as handle:
        clips[name], ok = mirror_clip(json.load(handle))
    print(f"MIRROR {source} -> {name}: {len(clips[name]['frames'])} frames, first frame is Guard: {ok}")
text = bc.to_luau(clips).replace(
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: animations/build_clips.py",
    "-- GENERATED FILE - DO NOT EDIT BY HAND. Source: animations/hand/mirror_clips.py, from the hand-keyed\n"
    "-- right-handed clips of Config/AnimClipsHand: their motion MIRRORED, played on top of the same Guard.",
)
assert len(text) < bc.MAX_SCRIPT_CHARS, f"AnimClipsHandMirror is {len(text)} characters"
with open(os.path.normpath(TARGET), "w", encoding="utf-8", newline="\n") as handle:
    handle.write(text)
print("WROTE", os.path.normpath(TARGET), len(text), "characters")
