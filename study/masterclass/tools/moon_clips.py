"""bodies.json (the Moonburst bake) as r6 clips, so the one-body checks can read each body. --run runs them on both.

python study/masterclass/tools/moon_clips.py <bodies.json> [--out <clips.json>] [--from F --to F] [--run [--full]]

Writes one clip per body into <folder of bodies.json>/clips.json (or --out): id and name both MoonFighter / MoonTarget (some
checks pick a clip by id, some by name), a Linear key on every frame, and for each part the Motor6D Transform as
cf = [x, y, z, r00 .. r22] (position, then the rotation row by row), the layout gold/tools/r6_clips.py reads.
Each body stays in its own space: the root at the origin 3 studs over the floor, facing -z. The target is not turned round
to face the fighter as in the scene (twobody.py does that); a one-body check wants a body on its own.

Roblox: Part1 = Part0 * C0 * Transform * C1^-1, so Transform = C0^-1 * Part0^-1 * Part1 * C1, with Part0 the root (identity)
for the Torso's RootJoint and the Torso part for the other five. C0 and C1 are animations/build_clips.JOINTS (checked equal to
r6_clips.JOINTS, which the checks rebuild with). The proof: the written file is read back, the parts rebuilt from the
Transforms with that rule and through r6_clips.Clip.pose (what every check calls), worst difference against bodies.json < 0.001.

--run: knees.py, leg_timing.py and smooth.py (from the repo root), flowcheck.py and bodystats.py (from study/masterclass), each
on both bodies, each tool's verdict lines and one summary. A check that finds no clip, or judges no frame, is reported as
CANNOT, never as a pass. --full prints every line the tools print.
--from/--to cut both clips to a window of scene frames, starting at t = 0 (the tools' own frame numbers then count from the
window; the summary gives scene frames). flowcheck judges one strike a clip, the torso's fastest turn: on the whole scene that
was the catch, not the punch, so cut a window round the move to judge it.

The root never moves in this data: the Torso's Transform carries the whole run, the leap and (for the target) the flight. In a
game clip the HumanoidRootPart carries those and the clip only holds the body around it. --run says under each tool which of
its numbers that changes.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.dirname(HERE)  # study/masterclass
ROOT = os.path.dirname(os.path.dirname(MASTER))  # the repo
sys.path.insert(0, os.path.join(ROOT, "gold", "tools"))
sys.path.insert(0, HERE)
import r6_clips as R  # noqa: E402

PARTS = ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg")
BODIES = (("Fighter", "MoonFighter"), ("Target", "MoonTarget"))
LIMIT = 0.001


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def joints():
    """{part: (parent, C0, C1)} as 4x4s from build_clips.JOINTS, checked against the reader the checks use"""
    bc = load_module("ht_build_clips", os.path.join(ROOT, "animations", "build_clips.py"))
    out = {}
    for part in PARTS:
        c0r, c0p, c1r, c1p = bc.JOINTS[part]
        c0, c1 = np.eye(4), np.eye(4)
        c0[:3, :3], c0[:3, 3], c1[:3, :3], c1[:3, 3] = c0r, c0p, c1r, c1p
        _, r0, r1 = R.JOINTS[part]
        if not (np.allclose(c0, r0) and np.allclose(c1, r1)):
            sys.exit("build_clips.JOINTS and r6_clips.JOINTS disagree on %s: the checks would rebuild a different body" % part)
        out[part] = (None if part == "Torso" else "Torso", c0, c1)
    return out


def matrices(row):
    return {p: np.array(row[p], float).reshape(4, 4) for p in PARTS}


def to_clip(rows, name, fps, J):
    keys = []
    for f, row in enumerate(rows):
        P, poses = matrices(row), {}
        for part, (parent, c0, c1) in J.items():
            base = P[parent] if parent else np.eye(4)
            T = np.linalg.inv(c0) @ np.linalg.inv(base) @ P[part] @ c1
            poses[part] = {"cf": [round(float(v), 6) for v in (*T[:3, 3], *T[:3, :3].flatten())], "style": "Linear", "dir": "In"}
        keys.append({"t": f / fps, "poses": poses})
    return {"id": name, "name": name, "loop": False, "priority": "Action", "keys": keys}


def prove(path, d, J):
    """rebuild every part on every frame from what was written; the worst difference against bodies.json, two ways"""
    written = {c["id"]: c for c in json.load(open(path))}
    read = {c.id: c for c in R.load(path)[0]}
    fps, worst = d["fps"], 0.0
    for body, name in BODIES:
        own = reader = 0.0
        for f, row in enumerate(d[body]):
            want = matrices(row)
            built = {}
            for part, (parent, c0, c1) in J.items():
                cf = written[name]["keys"][f]["poses"][part]["cf"]
                T = np.eye(4)
                T[:3, 3], T[:3, :3] = cf[:3], np.array(cf[3:]).reshape(3, 3)
                built[part] = (built[parent] if parent else np.eye(4)) @ c0 @ T @ np.linalg.inv(c1)
            pose = read[name].pose(f / fps)
            for p in PARTS:
                own = max(own, float(np.abs(built[p] - want[p]).max()))
                reader = max(reader, float(np.abs(pose[p] - want[p]).max()))
        print("  %-11s %d frames: rebuilt with Part1 = Part0 * C0 * Transform * C1^-1, worst difference %.6f; through r6_clips.Clip.pose %.6f"
              % (name, len(d[body]), own, reader))
        worst = max(worst, own, reader)
    print("  %s  conversion: worst difference %.6f (must be under %g)" % ("PASS" if worst < LIMIT else "FAIL", worst, LIMIT))
    return worst < LIMIT


# ------------------------------------------------------------------ the checks
def nearest_event(d, f):
    """f is a clip frame; with --from the scene frame is f + the window's first frame"""
    f += d.get("offset", 0)
    ev = d.get("events", {})
    if not ev:
        return "scene frame %d" % f
    k = min(ev, key=lambda k: abs(ev[k] - f))
    return "scene frame %d, %s %d" % (f, k, ev[k])


def run(cmd, cwd):
    """run a check; print the command as it ran (paths relative to where it ran), give back exit code, output, errors"""
    where = "" if cwd == ROOT else "(cd %s) " % os.path.relpath(cwd, ROOT).replace("\\", "/")
    print("  $ %spython %s" % (where, " ".join('"%s"' % x if " " in x else x for x in cmd[1:])))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=1800)
    return r.returncode, r.stdout, r.stderr


def rel(path, cwd):
    """the path as the tool is given it: relative when it lies under the folder the tool runs in"""
    try:
        r = os.path.relpath(path, cwd)
    except ValueError:  # another drive
        r = path
    return (path if r.startswith("..") else r).replace("\\", "/")


def show(lines, full, width=240):
    for line in lines:
        print("    " + (line if full or len(line) <= width else line[:width] + " ..."))


def trouble(code, err):
    tail = [x for x in err.strip().splitlines() if x.strip()][-3:]
    return "exit %d: %s" % (code, " | ".join(tail) if tail else "no error text")


def check_knees(out, d, full):
    knees = load_module("ht_knees", os.path.join(ROOT, "gold", "anim", "knees.py"))
    clips = {c.name: c for c in R.load(out)[0]}
    verdict = {}
    for _, name in BODIES:
        code, so, se = run([sys.executable, "gold/anim/knees.py", rel(out, ROOT), name], ROOT)
        show(so.strip().splitlines(), full)
        c, judged, total = clips.get(name), 0, 0
        if c is not None:  # what the tool can see: a leg is only judged with the torso upright and the foot near the floor
            for i in range(int(round(c.length * 60)) + 1):
                w = c.pose(i / 60)
                for leg in ("Right Leg", "Left Leg"):
                    total += 1
                    judged += knees.ahead(w, leg) is not None
        print("    (the tool judged %d of %d leg-frames: the rest had the torso or the leg tilted, or the foot over 0.4 off the floor)" % (judged, total))
        if code not in (0, 1):
            verdict[name] = "ERROR " + trouble(code, se)
        elif c is None or judged == 0:
            verdict[name] = "CANNOT: no standing leg-frame to judge" if c else "CANNOT: clip not found by name"
        elif code == 1:
            m = re.search(r"foot up to ([\d.]+) in front \(at ([\d.]+) s", so)
            verdict[name] = "FAIL foot %s in front (%s)" % (m.group(1), nearest_event(d, round(float(m.group(2)) * 60))) if m else "FAIL"
        else:
            verdict[name] = "PASS (%d leg-frames judged)" % judged
    print("    still root: no change. It measures the foot against the top of the same leg; the floor is the root's 3 studs,")
    print("    which is the real floor here. The leap and the target's flight are skipped by its own upright-and-low rule.")
    return verdict


def check_leg_timing(out, d, full):
    names = [n for _, n in BODIES]
    code, so, se = run([sys.executable, "gold/anim/leg_timing.py", rel(out, ROOT), *names], ROOT)
    show(so.strip().splitlines(), full)
    verdict = {}
    for n in names:
        m = re.search(r"^%s\s+(\d+) clips\s+(.*)$" % n, so, re.M)
        if code != 0:
            verdict[n] = "ERROR " + trouble(code, se)
        elif not m:
            verdict[n] = "CANNOT: the tool printed no line for it (name not found)"
        elif m.group(1) == "0":
            verdict[n] = "CANNOT: no leg moves faster than 6 studs/s, or under 10 frames (stats gave nothing)"
        else:
            verdict[n] = "INFO " + re.sub(r"\s+", " ", m.group(2))
    print("    no pass value: set each line against the bank's punches (the first line). The still root does not reach it: feet")
    print("    and knees are measured from the torso, the turn from the torso's own yaw. But the bank is clips of at most 1.3 s;")
    print("    these are %.1f s, and the whole scene holds several moves (throw, catch, run, leap, punch): one figure for all of them." % ((len(d["Fighter"]) - 1) / d["fps"]))
    return verdict


def check_smooth(out, d, full):
    names = [n for _, n in BODIES]
    code, so, se = run([sys.executable, "gold/anim/smooth.py", rel(out, ROOT), *names], ROOT)
    lines = so.strip().splitlines()
    show(lines if full else [x for x in lines if not re.match(r"^  (Torso|Head|Right Arm|Left Arm|Right Leg|Left Leg)\s", x)], full)
    if not full:
        print("    (the per-part speed bars are left out; --full prints them)")
    verdict = {}
    blocks = re.split(r"^(?=Moon\w+ [\d.]+ s$)", so, flags=re.M)
    for n in names:
        b = next((x for x in blocks if x.startswith(n + " ")), None)
        if code != 0:
            verdict[n] = "ERROR " + trouble(code, se)
        elif b is None:
            verdict[n] = "CANNOT: no report printed (id not found)"
        else:
            stops = re.search(r"stops between poses: (\d+)", b)
            rough = re.search(r"roughness ([\d.]+)", b)
            spin = {p: int(v) for p, v in re.findall(r"'([\w ]+)': '(\d+) at \d+'", b)}
            over = ", ".join("%s %d" % (p, v) for p, v in spin.items() if v > 17) or "none"
            arm = re.search(r"arm through the body: (.*)", b).group(1)
            through = "never" if arm.strip() == "never" else "; ".join("%s %d frames" % (p, len(f.split())) for p, f in re.findall(r"'([\w ]+)': '([\d ]+)'", arm))
            verdict[n] = "INFO stops %s, roughness %s, spin over 17 deg/frame: %s, arm through the body: %s" % (
                stops.group(1) if stops else "?", rough.group(1) if rough else "?", over, through)
    print("    still root: speeds and kinks are measured in root space, so the run and the leap are inside them. The bars and the")
    print("    'stops between poses' follow the body's travel (a stop is the run stopping, and a pose held while gliding is no")
    print("    stop); a kink is a hand or foot path turning 50 degrees in the scene, travel included. Spin and 'arm through the")
    print("    body' are unchanged (rotation only, and torso-relative).")
    return verdict


def strike_frame(c):
    """the frame flowcheck treats as the hit: the torso's fastest turn over the whole clip (speedcurve.rows)"""
    F = load_module("ht_flowprint", os.path.join(HERE, "flowprint.py"))
    sp = F.speeds(c)
    T = F.smooth(sp["Torso"])
    return int(np.argmax(T)), float(T.max())


def check_flowcheck(out, d, full):
    names = [n for _, n in BODIES]
    args = ["%s:%s" % (rel(out, MASTER), n) for n in names]
    code, so, se = run([sys.executable, "tools/flowcheck.py", *args], MASTER)
    show(so.strip().splitlines(), full)
    read = {c.id: c for c in R.load(out)[0]}
    verdict = {}
    for n in names:
        b = re.search(r"^== %s .*?(?=^== |\Z)" % n, so, re.M | re.S)
        if code != 0:
            verdict[n] = "ERROR " + trouble(code, se)
        elif not b:
            verdict[n] = "CANNOT: no report printed (id not found)"
        else:
            b = b.group(0)
            i, top = strike_frame(read[n])
            where = "the torso's fastest turn (its strike) at clip frame %d, %.1f deg/frame (%s)" % (i, top, nearest_event(d, i))
            if "no strike found" in b:
                verdict[n] = "CANNOT: no strike found (torso never turns 8 deg/frame); " + where
            else:
                m = re.search(r"-> (FLOWS|STIFF) \((\d+) missed\)", b)
                elbow = " + ELBOW FIRST" if "ELBOW FIRST" in b else ""
                verdict[n] = "%s (%s missed)%s, %s" % (m.group(1), m.group(2), elbow, where) if m else "? " + where
    print("    still root: the joint speeds are rotations of the Transforms, so the travel drops out of them. 'hand path / straight")
    print("    line' is the fastest hand's path in root space, so the body's travel is inside it. The strike it judges is the torso's")
    print("    fastest turn over the whole clip (frame in the summary), which need not be the punch.")
    return verdict


def check_bodystats(out, d, full):
    code, so, se = run([sys.executable, "tools/bodystats.py", rel(out, MASTER)], MASTER)
    lines = so.strip().splitlines()
    show(lines, True)
    verdict = {}
    head = next((x for x in lines if "pros 25%" in x), "")
    cols = head.split("pros 25%  50%  75%")[-1].split() if head else []
    rows = [x for x in lines[2:] if re.search(r"\d", x)]
    for k, (_, n) in enumerate(BODIES):
        if code != 0:
            verdict[n] = "ERROR " + trouble(code, se)
        elif n[:8] not in cols:
            verdict[n] = "CANNOT: no column for it"
        else:
            j = cols.index(n[:8])
            out_rows = []
            for x in rows:
                vals = re.findall(r"-?[\d.]+!?", x[45:])
                if len(vals) >= 3 + len(cols) and vals[3 + j].endswith("!"):
                    out_rows.append(x[:44].strip())
            verdict[n] = "INFO %d of %d rows outside the pros' 10-90%%: %s" % (len(out_rows), len(rows), "; ".join(out_rows) or "none")
    print("    still root: 'torso sinks', 'torso rises', 'fastest move studs/s' and 'still share' read the torso's position in root")
    print("    space, so they hold the run and the leap; a pro clip's root carries those, so these rows are not comparable. 'torso")
    print("    lean' takes in the leap's tilt. The rest (leg gap, feet apart, head turn, shoulder slide, hand travel) is torso-")
    print("    relative or between the feet, and unchanged.")
    return verdict


def run_checks(out, d, full):
    summary = {}
    for title, fn in (("knees.py", check_knees), ("leg_timing.py", check_leg_timing), ("smooth.py", check_smooth),
                      ("flowcheck.py", check_flowcheck), ("bodystats.py", check_bodystats)):
        print("\n== %s" % title)
        try:
            summary[title] = fn(out, d, full)
        except Exception as e:  # a tool that falls over on this data is a finding, not a crash of the converter
            summary[title] = {n: "ERROR %s: %s" % (type(e).__name__, e) for _, n in BODIES}
    print("\n== summary")
    bad = False
    for title, v in summary.items():
        for _, n in BODIES:
            s = v.get(n, "CANNOT: not run")
            bad |= s.split()[0] in ("FAIL", "CANNOT", "CANNOT:", "ERROR")
            print("  %-14s %-12s %s" % (title, n, s))
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("bodies")
    ap.add_argument("--out", help="the clips file (default: clips.json beside bodies.json)")
    ap.add_argument("--from", dest="first", type=int, help="cut the clips to a window of scene frames (they start at t = 0)")
    ap.add_argument("--to", dest="last", type=int)
    ap.add_argument("--run", action="store_true", help="run the five checks on both bodies")
    ap.add_argument("--full", action="store_true", help="with --run: every line the tools print")
    a = ap.parse_args()
    src = os.path.abspath(a.bodies)
    out = os.path.abspath(a.out or os.path.join(os.path.dirname(src), "clips.json"))
    d = json.load(open(src))
    n = min(len(d["Fighter"]), len(d["Target"]))
    first = 0 if a.first is None else a.first
    last = n - 1 if a.last is None else a.last
    if not 0 <= first < last < n:
        ap.error("frames %d to %d: the file has 0 to %d" % (first, last, n - 1))
    d = {**d, "offset": first, **{body: d[body][first : last + 1] for body, _ in BODIES}}
    J = joints()
    clips = [to_clip(d[body], name, d["fps"], J) for body, name in BODIES]
    with open(out, "w") as fh:
        json.dump(clips, fh)
    print("moon_clips  %s -> %s" % (src, out))
    print("  %s, scene frames %d-%d (%d each) at %d fps (%.2f s), Transforms from build_clips.JOINTS"
          % (" and ".join(n for _, n in BODIES), first, last, len(clips[0]["keys"]), d["fps"], clips[0]["keys"][-1]["t"]))
    ok = prove(out, d, J)
    if not ok:
        sys.exit(2)
    if a.run:
        sys.exit(1 if run_checks(out, d, a.full) else 0)


if __name__ == "__main__":
    main()
