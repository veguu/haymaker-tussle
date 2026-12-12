"""Quick body checks before a film: run in a minute, read the frames to fix.  python tools/bodycheck.py "<place>.rbxl" <rig> [<rig> ...] [--from F --to F]

Reads each rig's baked Eclipse clip (tools/eclipse.py) and reports, per rig:
  limbs    every pair of parts inside each other deeper than a limit (arm-arm, arm-leg, leg-leg, arm-head, arm-torso), with the frames
  floor    a sole (the bottom centre of a leg) below the floor
  jumps    a part that leaps away from its neighbouring frames and back: what an old key left on Eclipse's timeline does
  frozen   stretches of 30+ frames where nothing moves faster than a breath (the fastest part under 0.3 studs a second)
Made after Cross Burn (2026-12-06), where these were measured by hand four times: a thrown body snapped to standing mid-flight
from stale keys, crossed arms sat inside each other and the thighs, and an aftermath stood frozen. The pairs are measured as in
act.check (a grid of points through one part tested against the other's box); the shoulder and hip joints, which touch by design,
are skipped (arm-torso and leg-torso are not paired)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act  # noqa: E402
import eclipse  # noqa: E402
import blendclip  # noqa: E402  (bodies keyed in Blender: give the .json the Blender script baked instead of a place)

SIZE = act.SIZE
PAIRS = [("Right Arm", "Left Arm", .12), ("Right Arm", "Head", .15), ("Left Arm", "Head", .15), ("Right Arm", "Right Leg", .15),
         ("Right Arm", "Left Leg", .15), ("Left Arm", "Left Leg", .15), ("Left Arm", "Right Leg", .15), ("Right Leg", "Left Leg", .12)]
GRID = np.array([[x, y, z, 1] for x in np.linspace(-.46, .46, 5) for y in np.linspace(-.96, .96, 11) for z in np.linspace(-.46, .46, 5)]).T
FLOOR = -3.0     # the soles of planted feet sit 3 studs below the root
FPS = 60


def depth(w, a, b):
    """how deep part a reaches into part b's box (negative: apart)"""
    q = np.linalg.inv(w[b]) @ w[a] @ GRID
    return float(np.min([SIZE[b][i] - np.abs(q[i]) for i in range(3)], axis=0).max())


def runs(frames):
    """consecutive frame numbers as 'a-b' pieces"""
    out, start, last = [], None, None
    for f in frames:
        if start is None:
            start = last = f
        elif f == last + 1:
            last = f
        else:
            out.append((start, last))
            start = last = f
    if start is not None:
        out.append((start, last))
    return ", ".join("%d" % a if a == b else "%d-%d" % (a, b) for a, b in out)


def check(frames, name, lo, hi):
    print("== %s (frames %d-%d)" % (name, lo, hi))
    bad = 0
    for a, b, most in PAIRS:
        d = np.array([depth(frames[t], a, b) for t in range(lo, hi + 1)])
        over = [lo + i for i in np.where(d > most)[0]]
        if over:
            bad += 1
            print("  limbs   %s in %s: %.2f deep at %d; frames %s" % (a, b, d.max(), lo + int(d.argmax()), runs(over)))
    soles = {p: np.array([(frames[t][p] @ [0, -1, 0, 1])[1] - FLOOR for t in range(lo, hi + 1)]) for p in ("Right Leg", "Left Leg")}
    for p, s in soles.items():
        under = [lo + i for i in np.where(s < -.08)[0]]
        if under:
            bad += 1
            print("  floor   %s sole %.2f under the floor at %d; frames %s" % (p, -s.min(), lo + int(s.argmin()), runs(under)))
    for p in frames[lo]:
        pos = np.array([frames[t][p][:3, 3] for t in range(lo, hi + 1)])
        mid = (pos[:-2] + pos[2:]) / 2
        off = np.linalg.norm(pos[1:-1] - mid, axis=1)
        step = np.maximum(np.linalg.norm(pos[1:-1] - pos[:-2], axis=1), np.linalg.norm(pos[2:] - pos[1:-1], axis=1))
        spikes = [lo + 1 + i for i in np.where((off > .45) & (off > .7 * step))[0]]
        if spikes:
            bad += 1
            print("  jumps   %s leaves its path and comes back at frames %s (an old key left on the timeline?)" % (p, runs(spikes)))
    speed = np.array([max(np.linalg.norm(frames[t + 1][p][:3, 3] - frames[t][p][:3, 3]) for p in frames[t]) * FPS for t in range(lo, hi)])
    still = [lo + i for i in np.where(speed < .3)[0]]
    long_still = []
    for piece in runs(still).split(", ") if still else []:
        a, _, b = piece.partition("-")
        a, b = int(a), int(b or a)
        if b - a + 1 >= 30:
            long_still.append("%d-%d" % (a, b))
    if long_still:
        bad += 1
        print("  frozen  nothing moves faster than 0.3 studs/s over frames %s" % ", ".join(long_still))
    print("  %s" % ("clean" if not bad else "%d kind(s) of fault above" % bad))
    return bad


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    place, rigs, lo, hi = argv[0], [], 0, None
    i = 1
    while i < len(argv):
        if argv[i] == "--from":
            lo = int(argv[i + 1]); i += 2
        elif argv[i] == "--to":
            hi = int(argv[i + 1]); i += 2
        else:
            rigs.append(argv[i]); i += 1
    total = 0
    for rig in rigs:
        frames = (blendclip.clip if str(sys.argv[1]).endswith('.json') else eclipse.clip)(place, rig)
        total += check(frames, rig, lo, min(hi if hi is not None else len(frames) - 1, len(frames) - 1))
    return total


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
