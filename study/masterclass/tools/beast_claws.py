"""The Beast's basic string as claw cuts (plan: study/masterclass/plans/11 Beast claw string.md, agreed 2026-12-05).

python study/masterclass/tools/beast_claws.py <hit number ...>    keys them in Eclipse (M1s in Eclipse.rbxl) and writes the bakes

A claw cuts THROUGH: the hand comes from one side of the target and leaves on the other, and the strike frame is the middle of
the swing (Wolverine's Savage Claw, Marvel Rivals; knife fighting's forehand and backhand angles). The pose helpers only place
each key (hand path, chest turn, lean); the keys, their Bezier easing and the Settle layer live in Eclipse.
Directions are world: x right, y up, -z towards the target. Each arm is placed by the way it points from its shoulder."""

import json
import math
import os
import sys
import time

import numpy as np

os.environ["STANCE"] = "gold/anim/stance_beast.json"
sys.path[:0] = ["gold/anim", "gold/tools", "study/masterclass/tools", "tools"]
import flow  # noqa: E402
import r6_clips as R  # noqa: E402
import sync_guard  # noqa: E402
import unspin  # noqa: E402

S = "C:/Users/spicy/AppData/Local/Temp/claude/s/537494484287/scratchpad/"
PLACE = "M1s in Eclipse.rbxl"
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
V = lambda *v: np.array(v, float)  # noqa: E731
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)  # noqa: E731
stance = R.load(os.environ["STANCE"])[0][0]
STANCE = {p: stance.transform(p, 0) for p in PARTS}
GAP = 17  # a press every 17 frames (Beast Windup 0.9)


def world(part, base, t):
    _, c0, c1 = R.JOINTS[part]
    return base @ c0 @ t @ np.linalg.inv(c1)


def delta(part, base, w):
    _, c0, c1 = R.JOINTS[part]
    return np.linalg.inv(base @ c0) @ w @ c1


def limb(tip, way, right):
    up = -unit(np.array(way, float))
    r = unit(right - up * (right @ up))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, up, np.cross(r, up), np.array(tip) + up
    return m


REST = world("Torso", np.eye(4), STANCE["Torso"])
REST_YAW = math.degrees(math.atan2(REST[0, 2], REST[2, 2]))  # -20: the lead (left) shoulder forward
# Where the feet stand: about shoulder width, the left a little ahead, the legs near straight under the hips (Wolverine's
# guard). The Lethwei stance's long split (rear foot almost a stud behind the hip) left the back leg slanting backward
# under the raised torso: "the leg going back looks kinda weird" (2026-12-05).
FEET = {"Right Leg": V(0.75, -3.0, 0.4), "Left Leg": V(-0.75, -3.0, -0.45)}


def pivoted(leg, t):
    """The leg turned with the hips: its foot pivots round under the hip by half the chest's turn (3/4 crossed the feet), at the stance's own
    distance from it, on the floor. Held where it stood while the hips turned 110 degrees, the back leg was dragged out
    behind ("the leg going back looks kinda weird", 2026-12-05). The game steps the legs itself (Core/Legs)."""
    s = 1 if leg == "Right Leg" else -1
    hip0 = (REST @ [0.5 * s, -1, 0, 1])[:3]
    hip = (t @ [0.5 * s, -1, 0, 1])[:3]
    turn = math.radians(0.5 * (math.degrees(math.atan2(t[0, 2], t[2, 2])) - REST_YAW))
    off = FEET[leg] - hip0
    off = V(off[0] * math.cos(turn) + off[2] * math.sin(turn), off[1], -off[0] * math.sin(turn) + off[2] * math.cos(turn))
    foot = V(hip[0] + off[0], FEET[leg][1], hip[2] + off[2])
    return limb(foot, unit(foot - hip), unit(t[:3, 0]))


# One cut: the chest (yaw, lean forward in degrees, sink, step in) and each arm's direction from its shoulder, by frame; a 4th
# number slides the arm that far out of the shoulder along its way (R6: aesthetics over anatomy) to cut deep.
# No arm keys after the follow-through: each hand flows from it straight into the stance in one eased move (keys that
# held it there read as a stall and a second move: "the pull back animation at the end doesnt look smooth").
# REMADE 2026-12-05 after "the swings look weak and shallow, not much momentum ... pls remake, dont bother trying to fix".
# From the owner's R6 claw reference (Marani oRNGQYBS8Rs, the combo at 2.0-3.6 s): the cutting arm goes straight and far back
# (overhead or wide), the hips whip round about 100 degrees, the body lunges in, the arm slides out to cut deep and the turn
# overshoots past the target. The other hand stays in the Beast's guard (thrown out behind, it read "weird" on the kicks). Hit 4 is one big right-hand
# overhead cut with a heavier lunge (the owner: "just make it a regular one handed one but give it more power").
CUTS = {
    "BstHit1": dict(  # left hand, falling: straight up and back over the shoulder, whipped down through the chest
        hit=10, end=44,
        chest={3: (0, 12, -0.26, 0.05), 6: (30, 8, -0.24, 0.08), 8: (5, 20, -0.4, -0.2), 10: (-48, 28, -0.52, -0.45),
               13: (-72, 29, -0.55, -0.55), 17: (-78, 27, -0.54, -0.55), 24: (-62, 22, -0.45, -0.42)},
        arm={"L": {3: (-0.5, 0.7, -0.5), 6: (-0.3, 0.9, 0.3), 8: (-0.3, 0.7, -0.65), 10: (0.25, 0.18, -0.95, 0.35),
                   12: (0.75, -0.3, -0.58, 0.3), 15: (0.88, -0.45, 0.15, 0.1)},
        },
        rest={"R": (8, 17)},
    ),
    "BstHit2": dict(  # right hand, rising: hit 1 left the right shoulder far back; it coils deeper, low behind the hip, rips up across
        hit=10, end=46,
        chest={3: (-84, 24, -0.6, -0.45), 6: (-88, 26, -0.62, -0.4), 8: (-50, 24, -0.55, -0.5), 10: (20, 20, -0.46, -0.6),
               13: (50, 16, -0.4, -0.62), 17: (58, 14, -0.38, -0.62), 24: (44, 16, -0.38, -0.5)},
        arm={"R": {3: (0.5, -0.7, 0.4), 6: (0.35, -0.75, 0.55), 8: (0.55, -0.35, -0.75), 10: (-0.15, 0.22, -0.96, 0.35),
                   12: (-0.65, 0.62, -0.45, 0.25), 15: (-0.7, 0.7, 0.1, 0.05)},
        },
        rest={"L": (6, 17)},
    ),
    "BstHit3": dict(  # left hand, flat across: wide back at shoulder height, whipped across the chest and out past the right side
        hit=10, end=46,
        chest={3: (62, 18, -0.42, -0.55), 6: (66, 16, -0.4, -0.5), 8: (30, 22, -0.48, -0.55), 10: (-40, 28, -0.55, -0.62),
               13: (-70, 28, -0.56, -0.64), 17: (-76, 26, -0.55, -0.64), 24: (-60, 22, -0.46, -0.5)},
        arm={"L": {3: (-0.7, 0.45, -0.45), 6: (-0.85, 0.35, 0.35), 8: (-0.6, 0.2, -0.75), 10: (0.2, 0.16, -0.96, 0.35),
                   12: (0.8, -0.1, -0.55, 0.3), 15: (0.92, -0.15, 0.3, 0.1)},
        },
        rest={"R": (6, 17)},
    ),
    "BstHit4": dict(  # right hand, the power cut: rises and coils, lead hand out, then one big overhead cut down through the chest
        hit=14, end=58,
        chest={4: (-82, 14, -0.42, -0.5), 8: (-92, 4, -0.28, -0.35), 11: (-60, 14, -0.4, -0.5), 14: (25, 34, -0.68, -0.6),
               17: (52, 36, -0.72, -0.66), 21: (60, 34, -0.7, -0.66), 38: (20, 24, -0.45, -0.4)},
        arm={"R": {4: (0.45, 0.6, 0.5), 8: (0.25, 0.85, 0.45), 11: (0.3, 0.8, -0.45), 14: (-0.2, 0.26, -0.94, 0.45),
                   16: (-0.6, -0.35, -0.7, 0.35), 19: (-0.72, -0.62, -0.1, 0.1)},
        },
        rest={"L": (6, 14, 24)},
    ),
}


SINK = 0.4  # the cuts' dips as written, scaled: the owner, 2026-12-05, "the torso is just too low" (legs sunk into it)


def torso(yaw, lean, sink, step, scale=SINK):
    """The chest turned `yaw`, leaning `lean` degrees towards the target, sunk (times `scale`) and stepped in."""
    a = math.radians(lean)
    return flow.torso(yaw, V(0.1 * math.cos(a), math.cos(a), -math.sin(a)), V(0, sink * scale, step))


def build(name, start):
    c = CUTS[name]
    h, end = c["hit"], c["end"]
    W = {0: world("Torso", np.eye(4), start["Torso"]), end: REST}
    for f, v in c["chest"].items():
        W[f] = torso(*v)
    order = sorted(W)

    def chest(f):
        a = max(x for x in order if x <= f)
        b = min((x for x in order if x >= f), default=a)
        k = 0 if a == b else (f - a) / (b - a)
        return R.to_matrix(R.slerp(R.to_quat(W[a][:3, :3]), R.to_quat(W[b][:3, :3]), k), W[a][:3, 3] * (1 - k) + W[b][:3, 3] * k)

    K = {p: {0: start[p], end: STANCE[p]} for p in PARTS}
    for f in order[1:-1]:
        K["Torso"][f] = delta("Torso", np.eye(4), W[f])
    # the face stays on the target: the head turns a quarter of the chest's turn, and dips into the cut
    for f in order[1:-1]:
        t = chest(f)
        yaw = math.degrees(math.atan2(t[0, 2], t[2, 2]))
        a, b = math.radians((yaw - REST_YAW) * 0.25 + REST_YAW), math.radians(-6 if h - 2 <= f <= h + 8 else 0)
        m = t.copy()
        m[:3, :3] = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        d = delta("Head", t, m)
        d[:3, 3] = 0
        K["Head"][f] = d
    # the cutting arm(s): placed by the way they point from the shoulder, 2.1 studs out
    for side, path in c["arm"].items():
        s, part = (1 if side == "R" else -1), ("Right" if side == "R" else "Left") + " Arm"
        for f, way in path.items():
            t = chest(f)
            shoulder = (t @ [1.3 * s, 0.5, 0, 1])[:3]
            d = unit(V(*way[:3]))
            tip = shoulder + d * (2.1 + (way[3] if len(way) > 3 else 0))
            K[part][f] = delta(part, t, limb(tip, d, unit(t[:3, 0])))
    # a hand back in the stance's guard on these frames (riding the chest)
    for side, frames in c.get("rest", {}).items():
        part = ("Right" if side == "R" else "Left") + " Arm"
        for f in frames:
            K[part][f] = STANCE[part]
    # the guard hand rides the chest, held up by the face (a point on the body)
    for side, (at, elbow) in c.get("guard", {}).items():
        part = ("Right" if side == "R" else "Left") + " Arm"
        elbow = V(*elbow)
        for f in order[1:-1]:
            K[part][f] = delta(part, np.eye(4), limb(V(*at), V(*at) - elbow, V(1, 0, 0)))
    # the feet stay where they stand while the hips turn and sink (the game steps them; this is for Eclipse and films)
    for leg in ("Right Leg", "Left Leg"):
        for f in order[1:-1]:
            t = chest(f)
            K[leg][f] = delta(leg, t, pivoted(leg, t))
    return K, h, end


def eased(K):
    """One speed per key, shared by both sides, so nothing stops where it only passes through (from eclipse_kits.py)."""
    out = []
    for part, keys in K.items():
        fr = sorted(keys)
        dist, way = [], []
        for a, b in zip(fr, fr[1:]):
            m = keys[b] @ np.linalg.inv(keys[a])
            angle = math.degrees(math.acos(max(-1, min(1, (np.trace(m[:3, :3]) - 1) / 2))))
            axis = unit(V(m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]))
            dist.append(max(angle + 30 * np.linalg.norm(keys[b][:3, 3] - keys[a][:3, 3]), 0.01))
            way.append(axis)
        speed = [0] * len(fr)
        for i in range(1, len(fr) - 1):
            u, w = dist[i - 1] / (fr[i] - fr[i - 1]), dist[i] / (fr[i + 1] - fr[i])
            speed[i] = 2 * u * w / (u + w) * max(0, way[i - 1] @ way[i])
        for i, f in enumerate(fr):
            e = [1 / 3, 0, 2 / 3, 1]
            if i < len(fr) - 1:
                n = fr[i + 1] - f
                e = [1 / 3, min(speed[i] * n / dist[i] / 3, 1), 2 / 3, 1 - min(speed[i + 1] * n / dist[i] / 3, 1)]
            m = keys[f]
            out.append([part, f, [round(float(v), 5) for v in (*m[:3, 3], *m[:3, :3].flatten())], [round(float(v), 4) for v in e]])
    return out


APPLY = open("gold/anim/eclipse_kits.py", encoding="utf-8").read().split('APPLY = """')[1].split('"""')[0]


def run(code):
    """One call into the Eclipse place; Studio's connection drops now and then, so it tries again."""
    got = ""
    for _ in range(15):
        studio = None
        try:
            studio = sync_guard.Studio()
            place = next(s for s in json.loads(studio.tool("list_roblox_studios", {}))["studios"] if s.get("file") == PLACE)
            got = studio.tool("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": place["id"]})
            if "not reachable" not in got:
                return got
        except (sync_guard.CannotCheck, StopIteration) as e:
            got = str(e)
        finally:
            if studio:
                studio.close()
        time.sleep(4)
    return got


def key(name, n, K, h, end):
    data = json.dumps(dict(name=name, x=1380, z=500 + 40 * n, end=end, hit=h, settle=0 if name.endswith("Stance") else 1.3 if n == 4 else 0.9, keys=eased(K)))
    # the keying runs in the background in Studio (a long call is dropped); its bake is collected after
    body = APPLY.replace("DATA)", "[==[" + data + "]==])", 1)
    got = ""
    for _attempt in range(4):  # a dropped call leaves nothing to collect: key it again
        run('_G.CLAWBAKE = nil task.spawn(function() local ok, r = pcall(function() ' + body + ' end) _G.CLAWBAKE = if ok then r else "ERR " .. tostring(r) end) return "started"')
        for _ in range(90):
            time.sleep(2)
            got = run('return _G.CLAWBAKE or "wait"')
            if "wait" not in got[:12]:
                break
        if "BAKE" in got:
            break
    if "BAKE" not in got:
        sys.exit(name + ": " + got[:600])
    got = got[got.index("BAKE") + 4 :].strip().strip('"').replace('\\"', '"')
    rows = json.JSONDecoder().raw_decode(got)[0]
    return unspin.clean([[v for p in PARTS for v in rows[str(f)][p]] for f in range(end + 1)])


# THE STANCE (remade 2026-12-05: "the stance looks super weird, the hands are like flat forward rather than like sideways as
# theyd normally be. please remake that with a specific reference in mind"). Reference: Wolverine's guard in Marvel Rivals
# (gameplay video 2NYfQWb3mnY, 48-64 s, from behind): hunched well forward, the fists held LOW and OUT beside the hips, the
# hands turned sideways (knuckles out, so the three claws stack upright, not lying flat), claws pointing at the target.
# The old Lethwei stance is kept in gold/anim/stance_beast_lethwei.json.
STANCE_POSE = dict(
    chest=(-15, 14, -0.05, 0.0),  # bladed a little (left foot forward), leaning in 14 degrees (26 was "too hunched"), near full height
    breath=(-15, 15, -0.07, 0.0),  # halfway through the 90-frame loop
    arms={"L": ((-0.45, -0.2, -0.87), (-0.95, 0.2, -0.2)), "R": ((0.5, -0.28, -0.82), (0.95, 0.2, -0.2))},  # (way, knuckles)
)


def knuckled(tip, way, knuckles):
    """An arm ending at `tip`, pointing along `way`, its knuckle face (-Z, where the claws are) turned toward `knuckles`."""
    up = -unit(V(*way))
    z = -unit(V(*knuckles))
    z = unit(z - up * (z @ up))
    r = unit(np.cross(up, z))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, up, np.cross(r, up), np.array(tip) + up
    return m


def build_stance():
    K = {p: {} for p in PARTS}
    for f, chest_v in ((0, STANCE_POSE["chest"]), (45, STANCE_POSE["breath"]), (90, STANCE_POSE["chest"])):
        t = torso(*chest_v, scale=1.0)
        K["Torso"][f] = delta("Torso", np.eye(4), t)
        a = math.radians(-15 * 0.3)
        m = t.copy()
        m[:3, :3] = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        d = delta("Head", t, m)
        d[:3, 3] = 0
        K["Head"][f] = d
        for side, (way, kn) in STANCE_POSE["arms"].items():
            s, part = (1 if side == "R" else -1), ("Right" if side == "R" else "Left") + " Arm"
            shoulder = (t @ [1.3 * s, 0.5, 0, 1])[:3]
            K[part][f] = delta(part, t, knuckled(shoulder + unit(V(*way)) * 2.1, way, kn))
        for leg, s in (("Right Leg", 1), ("Left Leg", -1)):
            hip = (t @ [0.5 * s, -1, 0, 1])[:3]
            K[leg][f] = delta(leg, t, limb(FEET[leg], unit(FEET[leg] - hip), unit(t[:3, 0])))
    return K


if __name__ == "__main__":
    if sys.argv[1:] == ["stance"]:  # key the stance in Eclipse, then write it as the Beast's stance (frame 0) and its loop
        frames = key("BstStance", 0, build_stance(), 45, 90)
        keys = [{"t": f / 60, "poses": {p: {"cf": v[i * 12 : i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]
        json.dump([{"id": "new", "name": "BstStance", "loop": True, "keys": keys}], open(S + "C0.json", "w"))
        json.dump([{"id": "BstStance", "name": "BstStance", "loop": True, "keys": [{**keys[0], "t": 0}]}], open(os.environ["STANCE"], "w"))
        sys.exit("BstStance keyed and baked: " + str(len(frames)) + " frames; gold/anim/stance_beast.json now holds its frame 0")
    wanted = [int(n) for n in sys.argv[1:]] or [1, 2, 3, 4]
    start = STANCE
    for n, name in enumerate(CUTS, 1):
        if n in wanted:
            K, h, end = build(name, start)
            frames = key(name, n, K, h, end)
        else:  # not re-keyed: the next hit still starts from this one's bake
            frames = [[v for p in PARTS for v in k["poses"][p]["cf"]] for k in json.load(open(S + "C%d.json" % n))[0]["keys"]]
        if n not in wanted:
            row = frames[GAP]
            start = {}
            for i, p in enumerate(PARTS):
                m, v = np.eye(4), row[i * 12 : i * 12 + 12]
                m[:3, 3], m[:3, :3] = v[:3], np.array(v[3:]).reshape(3, 3)
                start[p] = m
            continue
        clip = {"id": "new", "name": name, "loop": False, "keys": [{"t": f / 60, "poses": {p: {"cf": v[i * 12 : i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]}
        json.dump([clip], open(S + "C%d.json" % n, "w"))
        print(name, "frames", len(frames), "->", S + "C%d.json" % n)
        row = frames[GAP]
        start = {}
        for i, p in enumerate(PARTS):
            m, v = np.eye(4), row[i * 12 : i * 12 + 12]
            m[:3, 3], m[:3, :3] = v[:3], np.array(v[3:]).reshape(3, 3)
            start[p] = m
