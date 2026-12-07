"""Does a body wobble?  python tools/wobble.py "<place>.rbxl" <rig> [<rig> ...]   (or a Blender bake .json in place of the place)

Wobble is a part swinging back and forth in small amounts when it should travel or hold: each reversal of a part's
direction that comes after a short, small swing. Measured per part on the tip of the part (hand, foot, head top,
torso centre), the limbs in the torso's space (so a body that travels does not hide them), the torso in the world.
Reported: small reversals a second for each part, the worst stretches, and the same measure over the pro clips in
out/clips.json (the 254 studied toolbox clips), so "too much" means "more than the pros".
Made 2026-12-07 after the owner called Cross Burn's Eclipse bodies "super wobbly"."""
import json
import os
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F  # noqa: E402

R = F.R
TIP = {"Torso": (0, 0, 0), "Head": (0, .5, 0), "Right Arm": (0, -1, 0), "Left Arm": (0, -1, 0), "Right Leg": (0, -1, 0), "Left Leg": (0, -1, 0)}
SMALL = (.04, .6)   # a swing between two reversals counts as a wobble when it is this long, in studs
SHORT = 14          # ... and lasts at most this many frames (60 a second)


def tips(frames):
    out = {}
    for p, v in TIP.items():
        if p == "Torso":
            out[p] = np.array([w[p][:3, 3] for w in frames])
        else:
            out[p] = np.array([(np.linalg.inv(w["Torso"]) @ w[p] @ [*v, 1])[:3] for w in frames])
    return out


def wobbles(x):
    """frames where a part reverses after a short, small swing (any axis)"""
    hits = []
    for a in range(3):
        s = x[:, a]
        d = np.diff(s)
        ext = [i for i in range(1, len(d)) if d[i - 1] * d[i] < 0 and abs(d[i - 1]) + abs(d[i]) > 1e-4]
        for i, j in zip(ext, ext[1:]):
            amp = abs(s[j] - s[i])
            if SMALL[0] <= amp <= SMALL[1] and j - i <= SHORT:
                hits.append(j)
    return sorted(set(hits))


def report(frames, name):
    T = tips(frames)
    secs = len(frames) / 60
    print("== %s (%d frames)" % (name, len(frames)))
    total = 0
    for p, x in T.items():
        h = wobbles(x)
        total += len(h)
        groups, start, last = [], None, None
        for f in h:
            if start is None or f - last > 20:
                if start is not None:
                    groups.append((start, last))
                start = f
            last = f
        if start is not None:
            groups.append((start, last))
        busy = sorted(groups, key=lambda g: -sum(1 for f in h if g[0] <= f <= g[1]))[:3]
        print("  %-9s %5.1f small reversals a second; busiest stretches %s" % (p, len(h) / secs, ", ".join("%d-%d" % g for g in busy)))
    return total / secs


def pros():
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "clips.json")))
    rates = {p: [] for p in TIP}
    for d in D:
        try:
            c = R.Clip(d)
            n = int(c.length * 60)
            if n < 30:
                continue
            W = [c.pose(i / 60) for i in range(n + 1)]
            T = tips(W)
        except Exception:
            continue
        for p, x in T.items():
            rates[p].append(len(wobbles(x)) / (len(W) / 60))
    print("pros (%d clips): small reversals a second, middle half and worst tenth" % len(rates["Torso"]))
    for p, r in rates.items():
        print("  %-9s %4.1f to %4.1f, worst tenth above %4.1f" % (p, np.percentile(r, 25), np.percentile(r, 75), np.percentile(r, 90)))


if __name__ == "__main__":
    place, rigs = sys.argv[1], sys.argv[2:]
    if place.endswith(".json"):
        import blendclip
        load = blendclip.clip
    else:
        import eclipse
        load = eclipse.clip
    for rig in rigs:
        report(load(place, rig), rig)
    pros()
