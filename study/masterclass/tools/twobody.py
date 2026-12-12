"""Two bodies against each other: every part of the fighter against every part of the target, on every frame, in scene space.

python study/masterclass/tools/twobody.py <bodies.json> [--from F --to F] [--fist-ok] [--step N]
python study/masterclass/tools/twobody.py --selftest            (the box maths against known answers and a brute-force search)

bodies.json is the Moonburst bake (moon_blender.py): each part a row-major 4x4 in Roblox axes (x right, y up, z back), relative
to its body's root, which stands 3 studs over the floor. In the scene the fighter's parts are at part + (0, 3, 0) and the
target's at diag(-1, 1, -1) @ part + (0, 3, -D): the target is keyed in its own space facing -z and turned round to face him.

Each part is a box the size act.SIZE gives (half sizes; the head is the visible 1.2 cube, not the 2x1x1 R6 part). For two boxes
it measures the exact signed gap: overlapping, the deepest overlap (how far one must move to come out of the other, +);
apart, the shortest distance between them (-). The overlap comes from the separating-axis test over the 15 axes of two boxes,
the distance from every corner against the other box and every edge against every edge.

Pass values, on every frame: every pair at least 0.1 studs apart, and the two head centres at least 1.3 apart. Exit code 1 on
any FAIL. --fist-ok: the fighter's Right Arm's lowest 0.25 studs (the fist face) against the target's Torso is reported on
its own line and not judged (the design has the fist pressing on light just in front of the chest). The rest of that arm is
still judged against the chest, so the fist can sink at most about 0.15 studs before the arm above it fails.

Started from the reviewer's moonmeasure.py (cross mode), whose placing of the two bodies is kept as it was. Its depth was the
deepest of a grid of points (through 92 % of one part, one way round) below the other part's nearest face, and a gap the largest
single-axis distance. That depth cannot pass half the other part's thinnest side (0.5 for a torso or an arm): a forearm lying
half buried across a chest reads 0.5 however far in it is. The overlap here is how far the part must move to come out (fourth
version, frame 224: the Right Arm reads 0.50 there and 0.76 here), and the gap the true distance.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act  # noqa: E402  act.SIZE: the half sizes of the visible parts, shared with the actor checks

PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
FLIP = np.diag([-1.0, 1, -1, 1])
APART = 0.1  # studs every pair must keep
HEADS = 1.3  # studs between the head centres
FIST = 0.25  # studs: the fist face, the lowest part of the Right Arm
SIGNS = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
EDGES = np.array([(a, b) for a in range(8) for b in range(a + 1, 8) if np.abs(SIGNS[a] - SIGNS[b]).sum() == 2])


def scene(d, f):
    """the two bodies' part matrices on frame f, in scene space (moonmeasure.py's F and T)"""
    fi, ta = {}, {}
    for p in PARTS:
        m = np.array(d["Fighter"][f][p], float).reshape(4, 4)
        m[1, 3] += 3
        fi[p] = m
        m = FLIP @ np.array(d["Target"][f][p], float).reshape(4, 4)
        m[1, 3] += 3
        m[2, 3] -= d["D"]
        ta[p] = m
    return fi, ta


def box(m, half, offset=(0.0, 0.0, 0.0)):
    """(centre, axes as columns, half sizes) of a box sitting at `offset` in the part"""
    return m[:3, 3] + m[:3, :3] @ np.asarray(offset, float), m[:3, :3], np.asarray(half, float)


def corners(b):
    c, r, h = b
    return c + (SIGNS * h) @ r.T


def to_box(points, b):
    """exact distance from each point to the box (0 inside)"""
    c, r, h = b
    q = (points - c) @ r
    return np.linalg.norm(np.maximum(np.abs(q) - h, 0), axis=1)


def segments(p1, q1, p2, q2):
    """shortest distance between segments p1-q1 and p2-q2, row by row (Ericson, Real-Time Collision Detection 5.1.9)"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    c, b = (d1 * r).sum(1), (d1 * d2).sum(1)
    den = a * e - b * b
    ok = den > 1e-12
    s = np.where(ok, np.clip((b * f - c * e) / np.where(ok, den, 1), 0, 1), 0.0)
    t = (b * s + f) / e
    tc = np.clip(t, 0, 1)
    s = np.where(t != tc, np.clip((tc * b - c) / a, 0, 1), s)
    return np.linalg.norm(p1 + d1 * s[:, None] - (p2 + d2 * tc[:, None]), axis=1)


def gap(A, B):
    """signed: + = the deepest overlap of two boxes, - = the distance between them (studs)"""
    (ca, ra, ha), (cb, rb, hb) = A, B
    axes = np.array([*ra.T, *rb.T, *[np.cross(ra[:, i], rb[:, j]) for i in range(3) for j in range(3)]])
    n = np.linalg.norm(axes, axis=1)
    axes = axes[n > 1e-6] / n[n > 1e-6, None]
    sep = np.abs(axes @ (cb - ca)) - np.abs(axes @ ra) @ ha - np.abs(axes @ rb) @ hb
    if sep.max() <= 0:  # no axis separates them: they overlap, and the least overlap over the 15 axes is the depth
        return float(-sep.max())
    va, vb = corners(A), corners(B)
    ea, eb = EDGES[np.repeat(np.arange(12), 12)], EDGES[np.tile(np.arange(12), 12)]
    far = min(to_box(va, B).min(), to_box(vb, A).min(), segments(va[ea[:, 0]], va[ea[:, 1]], vb[eb[:, 0]], vb[eb[:, 1]]).min())
    return float(-max(far, sep.max()))  # the axis test is a lower bound of the distance; the corners and edges give it exactly


def runs(frames):
    """[3, 4, 5, 9] -> [(3, 5), (9, 9)]"""
    out = []
    for f in frames:
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return [tuple(r) for r in out]


def said(v):
    return "%.2f into each other" % v if v > 0 else "%.2f apart" % -v


def measure(d, first, last, fist_ok):
    hy = act.SIZE["Right Arm"][1]
    above = (act.SIZE["Right Arm"][0], hy - FIST / 2, act.SIZE["Right Arm"][2]), (0, FIST / 2, 0)
    fist = (act.SIZE["Right Arm"][0], FIST / 2, act.SIZE["Right Arm"][2]), (0, -(hy - FIST / 2), 0)
    rows = []
    for f in range(first, last + 1):
        fi, ta = scene(d, f)
        mine = {p: box(fi[p], act.SIZE[p]) for p in PARTS}
        theirs = {p: box(ta[p], act.SIZE[p]) for p in PARTS}
        pairs = []
        for p in PARTS:
            for q in PARTS:
                if fist_ok and p == "Right Arm" and q == "Torso":
                    pairs.append((gap(box(fi[p], *above), theirs[q]), "Right Arm above the fist", q))
                else:
                    pairs.append((gap(mine[p], theirs[q]), p, q))
        face = gap(box(fi["Right Arm"], *fist), theirs["Torso"]) if fist_ok else None
        heads = float(np.linalg.norm(fi["Head"][:3, 3] - ta["Head"][:3, 3]))
        rows.append((f, pairs, face, heads))
    return rows


def report(rows, step, fist_ok):
    print(" frames    closest pair (fighter / target)         gap    at |  heads apart    at" + (" | fist face / chest    at" if fist_ok else ""))
    for i in range(0, len(rows), step):
        block = rows[i : i + step]
        f, worst = max(((r[0], max(r[1])) for r in block), key=lambda x: x[1][0])
        hf, hd = min(((r[0], r[3]) for r in block), key=lambda x: x[1])
        line = " %3d-%-3d   %-38s %+6.2f  %4d |  %11.2f  %4d" % (block[0][0], block[-1][0], worst[1] + " / " + worst[2], worst[0], f, hd, hf)
        if fist_ok:
            ff, fv = max(((r[0], r[2]) for r in block), key=lambda x: x[1])
            line += " | %+17.2f  %4d" % (fv, ff)
        print(line)
    print("   (gap: + = into each other, - = apart, studs; the fighter's part first)")

    bad = [r[0] for r in rows if max(r[1])[0] > -APART]
    if bad:
        print("\npairs closer than %.2f, run by run (each pair's worst in the run, the frame it happens):" % APART)
        for a, b in runs(bad):
            worst = {}
            for f, pairs, _, _ in rows:
                if a <= f <= b:
                    for v, p, q in pairs:
                        if v > -APART and v > worst.get((p, q), (-9, 0))[0]:
                            worst[(p, q)] = (v, f)
            items = sorted(worst.items(), key=lambda x: -x[1][0])
            print("  frames %d-%d (%d):" % (a, b, b - a + 1), ", ".join("%s / %s %+.2f @%d" % (p, q, v, f) for (p, q), (v, f) in items))
    near = [r[0] for r in rows if r[3] < HEADS]
    if near:
        print("\nhead centres under %.2f apart on frames: %s" % (HEADS, ", ".join("%d-%d" % r if r[0] != r[1] else "%d" % r[0] for r in runs(near))))

    print()
    f, (v, p, q) = max(((r[0], max(r[1])) for r in rows), key=lambda x: x[1][0])
    hf, hd = min(((r[0], r[3]) for r in rows), key=lambda x: x[1])
    n = len(rows)
    print("closest any two parts come: %s / %s, %s, frame %d" % (p, q, said(v), f))
    print("%s  every pair at least %.2f apart on every frame: %d of %d frames fail; worst %s / %s %s at %d"
          % ("FAIL" if bad else "PASS", APART, len(bad), n, p, q, said(v), f))
    print("%s  head centres at least %.2f apart on every frame: %d of %d frames under; closest %.2f at %d"
          % ("FAIL" if near else "PASS", HEADS, len(near), n, hd, hf))
    if fist_ok:
        ff, fv = max(((r[0], r[2]) for r in rows), key=lambda x: x[1])
        touch = [r[0] for r in rows if r[2] > -APART]
        where = ", ".join("%d-%d" % r for r in runs(touch)) or "none"
        print("INFO  fist face (lowest %.2f of the Right Arm) on the target's chest, not judged: deepest %s at %d; within %.2f on frames %s"
              % (FIST, said(fv), ff, APART, where))
    return bool(bad or near)


def selftest():
    """known answers, then random boxes against a brute-force search over their surfaces"""
    eye = np.eye(3)
    cube = (0.5, 0.5, 0.5)
    rz = np.array([[np.cos(np.pi / 4), -np.sin(np.pi / 4), 0], [np.sin(np.pi / 4), np.cos(np.pi / 4), 0], [0, 0, 1]])
    cases = [
        ("apart 0.3 on x", (np.zeros(3), eye, cube), (np.array([1.3, 0, 0]), eye, cube), -0.3),
        ("into each other 0.2 on x", (np.zeros(3), eye, cube), (np.array([0.8, 0, 0]), eye, cube), 0.2),
        ("corner to corner, 0.3 and 0.4 apart", (np.zeros(3), eye, cube), (np.array([1.3, 1.4, 0]), eye, cube), -0.5),
        ("a corner turned 45 degrees into a face", (np.zeros(3), eye, cube), (np.array([1.0, 0, 0]), rz, cube), 0.5 - (1 - 0.5 * np.sqrt(2))),
    ]
    ok = True
    for name, a, b, want in cases:
        got = gap((a[0], a[1], np.array(a[2])), (b[0], b[1], np.array(b[2])))
        good = abs(got - want) < 1e-9
        ok &= good
        print("%s  %-40s want %+.4f got %+.4f" % ("ok  " if good else "BAD ", name, want, got))
    rng = np.random.default_rng(7)
    grid = np.linspace(-1, 1, 41)
    face = np.array([[u, v] for u in grid for v in grid])

    def surface(b):
        c, r, h = b
        pts = []
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for s in (-1, 1):
                p = np.zeros((len(face), 3))
                p[:, ax] = s
                p[:, o] = face
                pts.append(p)
        return c + (np.vstack(pts) * h) @ r.T

    def turn():
        q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        return q * np.sign(np.linalg.det(q))

    sizes = list(act.SIZE.values())
    worst, tried = 0.0, 0
    while tried < 150:
        a = (np.zeros(3), turn(), np.array(sizes[rng.integers(6)], float))
        b = (rng.normal(size=3) * 1.6, turn(), np.array(sizes[rng.integers(6)], float))
        g = gap(a, b)
        if g > 0:
            continue
        tried += 1
        brute = min(to_box(surface(a), b).min(), to_box(surface(b), a).min())
        worst = max(worst, abs(brute + g))
        if -g > brute + 1e-9:
            ok = False
            print("BAD  random pair: exact %.4f is further than a surface point %.4f" % (-g, brute))
    good = worst < 0.04
    ok &= good
    print("%s  150 random apart pairs: exact distance against a 41x41 surface search, worst difference %.4f (grid step 0.05)" % ("ok  " if good else "BAD ", worst))
    print("selftest", "PASS" if ok else "FAIL")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("bodies", nargs="?")
    ap.add_argument("--from", dest="first", type=int)
    ap.add_argument("--to", dest="last", type=int)
    ap.add_argument("--fist-ok", action="store_true")
    ap.add_argument("--step", type=int, default=10, help="frames a report line covers (10)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.bodies:
        ap.error("give bodies.json")
    d = json.load(open(a.bodies))
    n = min(len(d["Fighter"]), len(d["Target"]))
    first = 0 if a.first is None else a.first
    last = n - 1 if a.last is None else a.last
    if not 0 <= first <= last < n:
        ap.error("frames %d to %d: the file has 0 to %d" % (first, last, n - 1))
    print("twobody  %s  frames %d-%d  D %.1f%s" % (a.bodies, first, last, d["D"], "  --fist-ok" if a.fist_ok else ""))
    print("events:", ", ".join("%s %d" % kv for kv in sorted(d.get("events", {}).items(), key=lambda kv: kv[1])))
    failed = report(measure(d, first, last, a.fist_ok), max(1, a.step), a.fist_ok)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
