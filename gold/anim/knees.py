"""Finds legs that stand on their heels: the foot in front of the top of the leg.

python gold/anim/knees.py <clips.json> [name ...]     (or a folder of exported .rbxm files)

The owner's rule (2026-12-03, said "many many times"): the top of an R6 leg is the KNEE. A step moves the whole leg forward
and bends the foot back behind it. Never the foot in front. The studied toolbox idles, stances and blocks: 0 % in front.
Kicks, jumps and falls are the exceptions, so only legs whose foot is near the floor under an upright body count."""

import glob
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

ALLOWED = 0.12  # studs: a nearly straight leg


def ahead(world, part):
    """How far the sole is in front of the top of the leg, along the way the leg faces (None: not standing on it)."""
    m, torso = world[part], world["Torso"]
    if torso[1, 1] < 0.75 or m[1, 1] < 0.35:
        return None
    top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
    if sole[1] > -2.6:
        return None
    way = -m[:3, 2].copy()
    way[1] = 0
    return float(np.dot(sole - top, way / max(np.linalg.norm(way), 1e-6)))


def report(clip):
    """(share of standing-leg frames on the heel, the furthest the foot gets in front, when)"""
    found = []
    for t in np.arange(0, clip.length + 1e-6, 1 / 60):
        world = clip.pose(t)
        for part in ("Right Leg", "Left Leg"):
            a = ahead(world, part)
            if a is not None:
                found.append((a, t))
    if not found:
        return 0.0, 0.0, 0.0
    worst = max(found)
    return float(np.mean([a > ALLOWED for a, _ in found])), worst[0], worst[1]


if __name__ == "__main__":
    where, names = sys.argv[1], sys.argv[2:]
    if os.path.isdir(where):
        clips = []
        out = os.path.join(tempfile.mkdtemp(), "clip.json")
        for f in sorted(glob.glob(where + "/*.rbxm")):
            subprocess.run(["lune", "run", "gold/tools/dump_anims.luau", f, out], capture_output=True, check=True)
            for c in json.load(open(out)):
                clips.append(R.Clip({**c, "name": os.path.basename(f)[:-5]}))
    else:
        clips = R.load(where)[0]
    bad = 0
    for clip in clips:
        if (names and clip.name not in names) or not ({"Right Leg", "Left Leg"} & clip.parts):
            continue
        share, far, when = report(clip)
        if far > ALLOWED:
            bad += 1
            print(f"{clip.name:16} on the heel {share:4.0%} of the time, foot up to {far:.2f} in front (at {when:.2f} s of {clip.length:.2f})")
    print(f"{bad} clips stand on their heels")
    sys.exit(1 if bad else 0)
