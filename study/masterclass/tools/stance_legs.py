"""How stances stand on their legs, for the stance-legs redesign (design/kits/stance_legs_plan_v1.md, step B).
For every stance-like clip in the toolbox banks (names with idle, stance, guard or ready) and the clips given on the
command line, over the whole loop:
  hips    the torso's height against standing (0 = the legs straight under it; minus = sunk)
  lean    the torso's forward lean; turn = how far the chest turns from the root's forward
  per leg:
    A     degrees the leg leans OUT to its own side, seen from behind (+ = foot further out than its top: a wide A)
    fwd   degrees the leg's top leans forward of its foot, seen from the side
    ride  how far the leg's top sits ABOVE its socket in the torso (the R6 trick for a bent knee; + = into the torso)
    out   how far the leg's top sits out from the torso's middle, sideways (the socket is at 0.5)
  feet    soles apart side to side and fore and aft, in the root's frame
  move    over the loop: the range of the hips' height and of each leg's A and fwd
  <blender python> study/masterclass/tools/stance_legs.py [clips.json:id ...]      (from the repo root)"""
import gzip
import json
import math
import re
import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

BANKS = ["study/toolbox_anims/anims.json.gz", "study/toolbox_anims/old_anims.json", "study/toolbox_anims/os_anims.json",
         "study/masterclass/out/clips.json"]
WANT = re.compile(r"idle|stance|guard|ready", re.I)
SKIP = re.compile(r"sword|katana|blade|gun|bow|greatsword|hammer|naginata|dagger|jump|walk|run|w_", re.I)


def load(path):
    return json.load(gzip.open(path) if path.endswith(".gz") else open(path))


def measure(c):
    n = max(int(round(c.length * 60)), 1)
    rows = []
    for i in range(n + 1):
        P = c.pose(i / 60)
        T = P["Torso"]
        Ti = np.linalg.inv(T)
        # measured in the frame the feet face (the legs point straight ahead), so clips exported facing +z or -z agree
        fw = -(P["Left Leg"][:3, 2] + P["Right Leg"][:3, 2])
        fw[1] = 0
        fw /= max(np.linalg.norm(fw), 1e-6)
        rt = np.cross(fw, [0, 1, 0])  # the body's right
        tl = -T[:3, 2]
        r = {"hips": T[1, 3], "lean": math.degrees(math.asin(np.clip(np.dot(tl, [0, -1, 0]) * -1, -1, 1))) * -1,
             "turn": math.degrees(math.atan2(np.dot(tl, rt), np.dot(tl, fw)))}
        r["lean"] = math.degrees(math.asin(np.clip(-np.dot(T[:3, 1], fw) * -1, -1, 1)))
        soles = {}
        for leg, side in (("Left Leg", -1), ("Right Leg", 1)):
            m = P[leg]
            top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
            d = top - sole
            r[leg + " A"] = math.degrees(math.atan2(-np.dot(d, rt) * side, d[1]))  # foot further out than the top: +
            r[leg + " fwd"] = math.degrees(math.atan2(np.dot(d, fw), d[1]))  # top ahead of the foot: +
            t_in = (Ti @ np.append(top, 1))[:3]
            r[leg + " ride"] = t_in[1] + 1.0
            r[leg + " out"] = abs(t_in[0])
            soles[leg] = sole
        gap = soles["Right Leg"] - soles["Left Leg"]
        r["apart"] = float(np.dot(gap, rt))  # + = the right foot on the right
        r["stagger"] = float(np.dot(-gap, fw))  # + = the left foot ahead
        rows.append(r)
    mean = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    rng = {k: float(np.ptp([r[k] for r in rows])) for k in rows[0]}
    return mean, rng


def line(name, mean, rng):
    L, Rr = "Left Leg", "Right Leg"
    return ("%-34s hips %5.2f lean %4.0f turn %4.0f | L A %4.0f fwd %4.0f ride %5.2f out %4.2f | R A %4.0f fwd %4.0f "
            "ride %5.2f out %4.2f | feet apart %4.2f stagger %4.2f | move hips %4.2f L %3.0f/%3.0f R %3.0f/%3.0f" % (
                name[:34], mean["hips"], mean["lean"], mean["turn"], mean[L + " A"], mean[L + " fwd"], mean[L + " ride"],
                mean[L + " out"], mean[Rr + " A"], mean[Rr + " fwd"], mean[Rr + " ride"], mean[Rr + " out"], mean["apart"],
                mean["stagger"], rng["hips"], rng[L + " A"], rng[L + " fwd"], rng[Rr + " A"], rng[Rr + " fwd"]))


seen = set()
print("== toolbox and pro stance-like clips")
for b in BANKS:
    for d in load(b):
        name = d.get("name") or ""
        if not WANT.search(name) or SKIP.search(name):
            continue
        try:
            c = R.Clip(d)
            mean, rng = measure(c)
        except Exception as e:  # noqa: BLE001
            print("skip", name, e)
            continue
        key = (name, round(mean["hips"], 3), round(mean["apart"], 3))
        if key in seen:
            continue
        seen.add(key)
        print(line(name + " " + str(d.get("id"))[-6:], mean, rng))
print("== ours")
for spec in sys.argv[1:]:
    path, cid = spec.rsplit(":", 1)
    d = next(x for x in load(path) if x["id"] == cid or x.get("name") == cid)
    print(line(cid + " " + path.split("/")[-1][:14], *measure(R.Clip(d))))
