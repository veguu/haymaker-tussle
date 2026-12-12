"""The elemental kits' basic strings, keyed in Eclipse Animator (2026-12-03: "do the other kits m1s like this").

python gold/anim/eclipse_kits.py <kit> [hit number ...]     keys them in Studio (PLACE open, Eclipse's MCP plugin loaded)
python gold/anim/eclipse_kits.py <out.json>                 writes every finished clip for to_game.py

WHAT each kit throws comes from its own design (bruiser.py, frost.py ...): the limb, the pose it lands in, the frames. HOW it moves is
the Boxer's approved recipe: the chest throws the limb, which is fastest as it lands at full reach, presses on a little, lives through
a short hold and comes home smoothly. Each hit starts in the pose the one before is holding when the next press comes. A kick goes up
knee first. Standing legs are Core/Legs' in the game. `TUNE` is what a hit needs changed from the recipe.

NOT THE TEMPEST'S, THE INFERNO'S, THE BRUISER'S, THE FROST'S, THE TRICKSTER'S, THE BEAST'S OR THE DRAGON'S (study/masterclass/tools/inferno_boxer.luau): the Tempest's four are whole real clips (study/masterclass/tools/whole_clip.luau), and keying him here would overwrite them."""

import glob
import importlib
import json
import math
import os
import sys
import time

import numpy as np

DATA = "gold/anim/eclipse_kits.json"
PLACE = "M1s in Eclipse.rbxl"  # the local place it keys them in (study/masterclass)
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
PREFIX = dict(bruiser="Brz", trickster="Trk", inferno="Inf", frost="Frs", tempest="Tmp", beast="Bst", dragon="Drg")
TUNE: dict = json.load(open("gold/anim/eclipse_kits_tune.json")) if os.path.exists("gold/anim/eclipse_kits_tune.json") else {}

if sys.argv[1].endswith(".json"):
    clips = []
    for name, frames in json.load(open(DATA)).items():
        keys = [{"t": f / 60, "poses": {p: {"cf": v[i * 12 : i * 12 + 12], "style": "Linear", "dir": "In"} for i, p in enumerate(PARTS)}} for f, v in enumerate(frames)]
        clips.append({"id": name, "name": name, "loop": False, "keys": keys})
    json.dump(clips, open(sys.argv[1], "w"))
    sys.exit()

KIT = sys.argv[1]
os.environ["STANCE"] = f"gold/anim/stance_{KIT}.json"
sys.path[:0] = ["gold/anim", "gold/tools", "study/masterclass/tools", "tools"]
mod = importlib.import_module(KIT)
import flow  # noqa: E402
import sync_guard  # noqa: E402
import unspin  # noqa: E402

R, GAP = mod.m1.R, mod.m1.GAP
V = lambda *v: np.array(v, float)  # noqa: E731
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)  # noqa: E731
stance = R.load(os.environ["STANCE"])[0][0]
STANCE = {p: stance.transform(p, 0) for p in PARTS}


def world(part, base, t):
    _, c0, c1 = R.JOINTS[part]
    return base @ c0 @ t @ np.linalg.inv(c1)


def delta(part, base, w):
    _, c0, c1 = R.JOINTS[part]
    return np.linalg.inv(base @ c0) @ w @ c1


def limb(tip, way, right):
    """A limb's place from its end and the way it points; `right` is which way its side faces."""
    up = -unit(np.array(way, float))
    r = unit(right - up * (right @ up))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, up, np.cross(r, up), np.array(tip) + up
    return m


def turned(yaw):
    a = math.radians(yaw)
    return V(math.cos(a), 0, -math.sin(a))


def chest_of(m):
    return [math.degrees(math.atan2(m[0, 2], m[2, 2])), np.array(m[:3, 1]) / max(m[1, 1], 0.2), np.array(m[:3, 3])]


def between(a, b, k):
    return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]


def build(name, start):
    h, strokes, home, end = mod.MOVES[name]
    tune = TUNE.get(name, {})
    main = max(i for i, s in enumerate(strokes) if s["at"] < h)
    pose = {}
    for s in strokes[: main + 1]:
        pose = {**pose, **s["pose"]}
    kick = next((f for f in ("LF", "RF") if f in strokes[main]["pose"] and strokes[main]["pose"][f][1] > -2), None)
    hand = None if kick else min("RL", key=lambda k: pose[k][2])
    body = [pose["yaw"], V(*pose["up"]), V(*pose["pos"])]  # as designed: the free hands are placed on it
    if kick:  # a leg is 2 studs: the hips drive in behind it, so it stays on them
        s = 1 if kick == "RF" else -1
        foot, hip = V(*pose[kick]), (flow.torso(pose["yaw"], pose["up"], pose["pos"]) @ [0.5 * s, -1, 0, 1])[:3]
        out, over = unit(foot - hip), max(np.linalg.norm(foot - hip) - 2.2, 0)
        pose = {**pose, "pos": V(*pose["pos"]) + out * V(1, 0.3, 1) * over * 0.8, kick: foot - out * over * 0.15}
    far = [pose["yaw"], V(*pose["up"]), V(*pose["pos"])]
    far[2][2] += tune.get("lead", 0)
    rest = chest_of(world("Torso", np.eye(4), STANCE["Torso"]))
    now = chest_of(world("Torso", np.eye(4), start["Torso"]))

    # the chest: sinks into it, whips round, is still turning as the hit lands, then rides it out
    C = {}
    if main:
        s = strokes[main - 1]
        f = max(round(h * 0.42), round(s["at"] + 1.5))
        now = [s["pose"]["yaw"], V(*s["pose"]["up"]), V(*s["pose"]["pos"])]
        C[f] = now
    else:
        C[max(2, round(h * 0.3))] = between(now, far, -0.06)
    last = max(C)
    for f, k in ((h - 4, 0.30), (h - 1, 0.74), (h + 3, 0.96)):
        if f >= last + 2:
            C[f] = between(now, far, k)
    held = [far[0] * 1.03, far[1], far[2] * V(1, 1, 0.72)]
    post = strokes[main + 1] if main + 1 < len(strokes) else None
    if post:
        C[round(post["at"] + 3)] = [post["pose"]["yaw"], V(*post["pose"]["up"]), V(*post["pose"]["pos"])]
    else:
        C[h + (7 if kick else 11)] = held
    back = home + 5
    C[back] = between(held if not post else C[max(C)], rest, 0.66)
    frames = sorted(C)
    W = {f: flow.torso(*C[f]) for f in frames}
    W[0], W[end] = world("Torso", np.eye(4), start["Torso"]), world("Torso", np.eye(4), STANCE["Torso"])
    order = sorted(W)

    def chest(f):  # close enough between keys, for placing the other parts
        a = max(x for x in order if x <= f)
        b = min((x for x in order if x >= f), default=a)
        k = 0 if a == b else (f - a) / (b - a)
        return R.to_matrix(R.slerp(R.to_quat(W[a][:3, :3]), R.to_quat(W[b][:3, :3]), k), W[a][:3, 3] * (1 - k) + W[b][:3, 3] * k)

    K = {p: {0: start[p], end: STANCE[p]} for p in PARTS}
    for f in frames:
        K["Torso"][f] = delta("Torso", np.eye(4), W[f])

    # the face stays on them
    nod = pose.get("face", (0, 0))[1]
    for f, n in ((max(3, h - 5), 0), (h - 1, 0.4), (h + 4, 1), (h + 12, 0.6), (back + 2, 0)):
        t, (yaw, _, _) = chest(f), chest_of(chest(f))
        a, b = math.radians(yaw * 0.2), math.radians(-nod * n)
        m = t.copy()
        m[:3, :3] = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        d = delta("Head", t, m)
        d[:3, 3] = 0
        K["Head"][f] = d

    def arm(side, f, tip, way):
        t = chest(f)
        K[("Right" if side == "R" else "Left") + " Arm"][f] = delta(("Right" if side == "R" else "Left") + " Arm", t, limb(tip, way, turned(chest_of(t)[0] * 0.5)))

    def guard(side, f, from_pose, body):
        """A hand held on the body: it goes where the chest goes."""
        part = ("Right" if side == "R" else "Left") + " Arm"
        inv = np.linalg.inv(flow.torso(*body))
        tip, elbow = (inv @ [*from_pose[side], 1])[:3], V(*from_pose[side + "E"]) if side + "E" in from_pose else V(1.4 if side == "R" else -1.4, 0.3, 0)
        K[part][f] = delta(part, np.eye(4), limb(tip, tip - elbow, V(1, 0, 0)))

    landing = flow.torso(pose["yaw"], pose["up"], pose["pos"])
    for side in "RL":
        s = 1 if side == "R" else -1
        if side != hand:
            if main and side in strokes[main - 1]["pose"]:
                q = strokes[main - 1]["pose"]
                guard(side, max(round(h * 0.42) + 1, round(strokes[main - 1]["at"] + 2)), {**pose, **q}, now)
            guard(side, h + (0 if kick else 2), pose, body)
            K[("Right" if side == "R" else "Left") + " Arm"][home] = K[("Right" if side == "R" else "Left") + " Arm"][h + (0 if kick else 2)]
            continue
        fist, via = V(*pose[side]) - V(0, 0, tune.get("reach", 0)), strokes[main].get("via", {}).get(side)
        t = flow.torso(*body)
        way = unit(fist - (t @ [*pose[side + "E"], 1])[:3])
        hook = tune.get("hook", bool(via) and abs(via[0]) > 2)
        if main and side in strokes[main - 1]["pose"]:
            f = max(round(h * 0.42), round(strokes[main - 1]["at"] + 1.5))
            guard(side, f, {**pose, **strokes[main - 1]["pose"]}, now)
            if "wind" in tune:  # its own wind-up: the hand and the elbow end, on the body
                part, (tip, elbow) = ("Right" if side == "R" else "Left") + " Arm", tune["wind"]
                K[part][f] = delta(part, np.eye(4), limb(tip, V(*tip) - V(*elbow), V(1, 0, 0)))
        if hook:
            p = V(*via) * 0.62 + fist * 0.38
            p[0], p[1] = max(abs(p[0]), 1.5) * s, via[1] * 0.5 + fist[1] * 0.5
            shoulder = (chest(h - 3) @ [1.3 * s, 0.5, 0, 1])[:3]
            p = shoulder + unit(p - shoulder) * max(np.linalg.norm(p - shoulder), 2.1)  # any nearer and the arm is inside the chest
            arm(side, h - 3, p, p - shoulder)
            arm(side, h, fist * V(0.25, 1, 1) + V(0, 0, 0.12), unit(way + V(-0.1 * s, 0, 0)))
            arm(side, h + 3, fist, way)
            arm(side, h + 10, fist + V(0, -0.08, 0.2), way)
        else:
            low = 0.45 + 0.3 * (fist[1] - 0.3)
            arm(side, h - 3, V(1.38 * s, low, -1.25), V(-0.25 * s, -0.08 + 0.25 * min(fist[1] - low, 0), -1))
            level = V(-0.22 * s, (fist[1] - low) * 0.25 - 0.03, -1)
            arm(side, h, V(0.48 * s, fist[1], fist[2] + 0.42), level)
            arm(side, h + 3, V(0.2 * s, fist[1], fist[2] + 0.08), level)
            arm(side, h + (13 if h > 13 else 10), V(0.18 * s, fist[1] - 0.08, fist[2] + 0.26), level)
        arm(side, home + 3, V(1.38 * s, 0.62, -2.1), V(-0.1 * s, 0.2, -1))

    # a kick: the knee comes up in front first, the foot whips out, folds back and comes down in front
    for leg, s in (("Right Leg", 1), ("Left Leg", -1)):
        x = V(1, 0, 0)
        if kick and leg[0] == kick[0]:
            foot = V(*pose[kick])
            early = strokes[main - 1]["pose"].get(kick, (0.6 * s, -2.1, -0.4)) if main else (0.6 * s, -2.1, -0.4)
            hip = (landing @ [0.5 * s, -1, 0, 1])[:3]
            out = unit(foot - hip)
            c = max(3, round(h * tune.get("chamber", 0.5)))
            knee = lambda cx, cy, cz, bend: (V(cx, cy, cz), V(0, -math.cos(math.radians(bend)), math.sin(math.radians(bend))))  # noqa: E731
            lift = min(max(early[1], -2.25), -1.7)
            stops = [(c, *knee(min(abs(early[0]), 0.9) * s, lift, -0.45, 50)), (h, foot - out * 0.15, out)]
            if name == list(mod.MOVES)[-1]:
                stops += [(h + 3, foot, out), (h + 7, foot - out * 0.1, out), (h + 13, *knee(0.5 * s, lift, -0.6, 48)), (h + 20, *knee(0.5 * s, -2.95, -0.45, 14))]
            else:  # down again by the time the next press can come
                room = GAP - h
                stops[-1] = (h, foot, out)
                stops += [(h + max(round(room * 0.68), 5), *knee(0.5 * s, lift, -0.9, 40)), (GAP + 1, *knee(0.5 * s, -2.95, -0.75, 14))]
            for f, tip, way in stops:
                if f < end - 3:
                    K[leg][f] = delta(leg, chest(f), limb(tip, way, x))
        else:  # (only seen where the game doesn't step for him)
            at = world(leg, W[0] if False else world("Torso", np.eye(4), STANCE["Torso"]), STANCE[leg])
            foot = (at @ [0, -1, 0, 1])[:3]
            for f in frames:
                K[leg][f] = delta(leg, chest(f), limb(V(0.5 * s, -2.95, foot[2]), V(0, -0.97, 0.25), x))
    return K, h, end


def eased(K):
    """One speed per key, shared by both sides, so nothing stops where it only passes through."""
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


APPLY = """
local H = game:GetService("HttpService") local b = game:GetService("CoreGui").EclipseAnimatorMCP
local d = H:JSONDecode(DATA)
local function J(c, a) local r = b:Invoke(c, a or {}) if type(r) == "string" then r = H:JSONDecode(r) end if not r.ok then error(c .. ": " .. tostring(r.error)) end return r.result end
local name = d.name .. "Rig" local o = workspace:FindFirstChild(name) if o then o:Destroy() end
local rig = game:GetService("Players"):CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
rig.Name = name rig.Parent = workspace rig.HumanoidRootPart.Anchored = true rig:PivotTo(CFrame.new(d.x, 53, d.z))
J("animation.new_project", {name = d.name .. " Eclipse", replaceUnsaved = true}) J("animation.add_rig", {path = {name}})
J("animation.timeline_settings", {fps = 60, endFrame = d["end"], recording = false})
local id = {} for _, t in J("animation.tracks").tracks do id[t.part.name] = t.track end
local keys = {}
for _, k in d.keys do keys[#keys + 1] = {track = id[k[1]], frame = k[2], space = "RestDelta", value = {kind = "CFrame", components = k[3]}, easing = {style = "Bezier", direction = "InOut", bezier = k[4]}} end
J("animation.set_keys", {keys = keys, label = "punch"})
local S0 = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0) local C0 = {Torso = S0, Head = CFrame.new(0, 1, 0) * S0}
local h, ks = d.hit, {}
for p, list in {Torso = {{0, 0}, {h, 0}, {h + 4, 3}, {h + 10, -1}, {h + 17, 0}}, Head = {{0, 0}, {h + 1, 0}, {h + 5, -4}, {h + 12, 1}, {h + 19, 0}}} do
	local fr, by = {}, {} for _, q in list do fr[#fr + 1] = q[1] end
	for _, v in J("animation.sample", {tracks = {id[p]}, frames = fr}).samples do by[v.frame] = C0[p]:Inverse() * CFrame.new(unpack(v.value.components)) end
	for _, q in list do ks[#ks + 1] = {track = id[p], frame = q[1], space = "RestDelta", value = {kind = "CFrame", components = {(by[q[1]] * CFrame.Angles(math.rad(q[2] * d.settle), 0, 0)):GetComponents()}}, easing = {style = "Sine", direction = "InOut"}} end
end
J("animation.edit_layer", {action = "add", name = "Settle", mode = "Additive"}) J("animation.set_keys", {keys = ks}) J("animation.edit_layer", {action = "select", id = "base"})
J("export.bake_animation", {rig = name}) J("animation.save_local")
local S = rig.AnimSaves:GetChildren() local seq = S[#S] local out = {}
for _, k in seq:GetKeyframes() do local row = {} for _, p in k:GetDescendants() do if p:IsA("Pose") and p.Name ~= "HumanoidRootPart" then
	local c = {p.CFrame:GetComponents()} for i, v in c do c[i] = math.round(v * 1e4) / 1e4 end row[p.Name] = c end end
	out[tostring(math.round(k.Time * 60))] = row end
return "BAKE" .. H:JSONEncode(out)
"""

if __name__ == "__main__":
    if KIT == "tempest":
        sys.exit("the Tempest's string is whole real clips now: study/masterclass/tools/whole_clip.luau")
    if KIT == "dragon":
        sys.exit("the Dragon's string is the Boxer's four approved punches now: study/masterclass/tools/dragon_boxer.luau")
    if KIT == "beast":
        sys.exit("the Beast's string is claw cuts and its stance Wolverine's guard now: study/masterclass/tools/beast_claws.py")
    if KIT == "trickster":
        sys.exit("the Trickster's string is the Boxer's four approved punches now: study/masterclass/tools/trickster_boxer.luau")
    if KIT == "frost":
        sys.exit("the Frost's string is the Boxer's approved punches and a real round kick now: study/masterclass/tools/frost_boxer.luau")
    if KIT == "bruiser":
        sys.exit("the Bruiser's string is the Boxer's approved punches in its own order now: study/masterclass/tools/bruiser_boxer.luau")
    if KIT == "inferno":
        sys.exit("the Inferno's string is the Boxer's approved punches and a plain kick now: study/masterclass/tools/inferno_boxer.luau")
    names = list(mod.MOVES)
    wanted = [int(n) for n in sys.argv[2:]] or [1, 2, 3, 4]
    data = json.load(open(DATA)) if os.path.exists(DATA) else {}
    start = STANCE
    for n, name in enumerate(names, 1):
        K, hit, end = build(name, start)
        if n in wanted:
            K_json = json.dumps(dict(name=name, x=600 + 12 * n, z=540 + 14 * list(PREFIX).index(KIT), end=end, hit=hit, settle=TUNE.get(name, {}).get("settle", 1.3 if n == 4 else 0.9), keys=eased(K)))
            for attempt in range(12):  # Studio's connection drops now and then
                try:
                    studio = sync_guard.Studio()
                    place = next(s for s in json.loads(studio.tool("list_roblox_studios", {}))["studios"] if s.get("file") == PLACE)
                    got = studio.tool("execute_luau", {"code": APPLY.replace("DATA)", "[==[" + K_json + "]==])", 1), "datamodel_type": "Edit", "studio_id": place["id"]})
                    break
                except (sync_guard.CannotCheck, StopIteration) as e:
                    got = str(e)
                    time.sleep(4)
                finally:
                    studio.close()
            if "BAKE" not in got:
                sys.exit(name + ": " + got[:600])
            got = got[got.index("BAKE") + 4 :].strip().strip('"').replace('\\"', '"')
            rows = json.JSONDecoder().raw_decode(got)[0]
            data[name] = unspin.clean([[v for p in PARTS for v in rows[str(f)][p]] for f in range(end + 1)])
            print(name, "frames", len(data[name]))
            json.dump(data, open(DATA, "w"), separators=(",", ":"))
        row = data[name][GAP] if name in data else None
        start = {}
        for i, p in enumerate(PARTS):
            m, v = np.eye(4), row[i * 12 : i * 12 + 12]
            m[:3, 3], m[:3, :3] = v[:3], np.array(v[3:]).reshape(3, 3)
            start[p] = m
