"""Moonburst rebuild (plans/08 Moonburst - rebuild.md): the study clips the Blender keys take their poses from. Nothing is animated here.
Each source is a real clip read as every part's place relative to its root (Roblox axes, the root 3 studs over the floor). `moon_blender.py`
picks poses from them at chosen times, places them on Moonburst's frames, adds the holds and strain, and keys them on the rig in Blender.
Sources (memory learn-r6-principles-not-copy-clips: study material for poses, re-timed and re-placed, not copied as performances):
  ink      the owner's InkSwing download (the throw's coil, whip and follow-through; the owner called it one of the best)
  stance   the game's fighting Stance        sprint  the game's Sprint      brake  the game's Brake      skid  the game's HitSkid
  tumble   the game's AirTumble              land    the game's Land        hurt   HeavyHitAnim (Combat_System place)
  block    toolbox "Blocking" 103985516704489 (a held two-arm guard)"""
import gzip, json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flowprint as F  # noqa: E402

R = F.R
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def game_clip(name):
    """a clip from src/shared/Config/AnimClips.luau: each part {rx, ry, rz (degrees), x, y, z} is CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)"""
    text = open(os.path.join(HERE, "..", "..", "..", "src", "shared", "Config", "AnimClips.luau"), encoding="utf-8").read()
    body = text[text.index("\t%s = {" % name):]
    body = body[: body.index("\n\t},\n")]
    keys = []
    for t, pose in re.findall(r"\{ t = ([\d.]+), pose = \{(.*?)\} \}", body):
        poses = {}
        for part, nums in re.findall(r'\["([A-Za-z ]+)"\] = \{([^}]*)\}', pose):
            rx, ry, rz, x, y, z = [float(v) for v in nums.split(",")]
            a, b, c = np.radians([rx, ry, rz])
            Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
            Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
            Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
            poses[part] = {"cf": [x, y, z, *(Rx @ Ry @ Rz).flatten()], "style": "Linear", "dir": "In"}
        keys.append({"t": float(t), "poses": poses})
    return R.Clip({"id": name, "name": name, "keys": keys})


_bank = json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8"))
_tool = json.load(gzip.open(os.path.join(HERE, "..", "..", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
_tool = list(_tool.values()) if isinstance(_tool, dict) else _tool
CLIPS = {
    "ink": R.Clip(next(x for x in _bank if x["id"].startswith("InkSwing"))),
    "hurt": R.Clip(next(x for x in _bank if x["name"] == "HeavyHitAnim")),
    "block": R.Clip(next(x for x in _tool if str(x.get("id")) == "103985516704489")),
    "red": R.Clip(next(x for x in _bank if x["id"].startswith("redcube.rbxl|dafadsf|Chewy_Good"))),   # the owner's redcube download: its jump (Moonburst's leap)
}
for _n, _g in (("stance", "Stance"), ("sprint", "Sprint"), ("brake", "Brake"), ("skid", "HitSkid"), ("tumble", "AirTumble"), ("land", "Land")):
    CLIPS[_n] = game_clip(_g)


def length(name):
    """frames at 60 a second"""
    return int(round(CLIPS[name].length * 60))


def world(name, frame, loop=False):
    """every part's place on a source frame (60 a second); `loop` wraps it"""
    c = CLIPS[name]
    t = frame / 60
    if loop and c.length > 0:
        t %= c.length
    w = c.pose(min(max(t, 0), c.length))
    return {p: np.array(w[p], float) for p in PARTS}


def yaw(deg):
    a = np.radians(deg)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = np.cos(a), np.sin(a), -np.sin(a), np.cos(a)
    return m


def place(w, turn=0.0, at=(0, 0, 0)):
    """the whole pose turned about the root (degrees, + turns the front from -z toward -x, the body's left) and moved"""
    m = yaw(turn)
    m[:3, 3] = at
    return {p: m @ v for p, v in w.items()}


def transforms(w):
    """every joint's Motor6D Transform (the rig's channels) from part places: T = (Part0 * C0)^-1 * Part1 * C1"""
    out = {}
    for part, (parent, c0, c1) in R.JOINTS.items():
        base = w[parent] if parent else np.eye(4)
        out[part] = np.linalg.inv(base @ c0) @ w[part] @ c1
    return out


def facing(w):
    """the chest's heading in degrees (0 = toward -z)"""
    f = -w["Torso"][:3, 2]
    return float(np.degrees(np.arctan2(-f[0], -f[2])))


# ---- pose edits (on part places, Roblox axes): the holds, strain and aims keyed on top of the study poses
def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def about(m, point):
    t = np.eye(4); t[:3, 3] = point; u = np.eye(4); u[:3, 3] = -np.asarray(point); return t @ m @ u


def copy(w): return {p: v.copy() for p, v in w.items()}


def upper(w, yaw=0.0, pitch=0.0):
    """turn the chest (and what hangs on it) about the hips' middle; the legs stay where they stand"""
    w = copy(w); T = w["Torso"]; hips = (T @ [0, -1, 0, 1])[:3]
    Q = np.eye(4); Q[:3, :3] = T[:3, :3] @ (rot("y", yaw) @ rot("x", pitch))[:3, :3] @ T[:3, :3].T
    m = about(Q, hips)
    for p in ("Torso", "Head", "Right Arm", "Left Arm"): w[p] = m @ w[p]
    return w


def limb(w, part, x=0.0, y=0.0, z=0.0):
    """turn an arm about its shoulder (or the head about the neck, a leg about its hip), in the torso's axes, degrees"""
    w = copy(w); parent, c0, _ = R.JOINTS[part]; J = w[parent] @ c0
    Q = np.eye(4); Q[:3, :3] = w["Torso"][:3, :3] @ (rot("x", x) @ rot("y", y) @ rot("z", z))[:3, :3] @ w["Torso"][:3, :3].T
    w[part] = about(Q, J[:3, 3]) @ w[part]; return w


def move(w, d):
    w = copy(w)
    for p in w: w[p][:3, 3] += d
    return w


def facing_to(w, heading):
    """the turn (for place) that sets the chest's heading"""
    t = heading - facing(w)
    return t if abs(facing(place(w, t)) - heading) % 360 < 1 or abs(facing(place(w, t)) - heading) % 360 > 359 else -t


def fist_on_line(w):
    """the turn (for place) that puts the right fist straight in front of the root (on the line to the other actor)"""
    for sign in (1, -1):
        p = (w["Right Arm"] @ [0, -1, 0, 1])[:3]; t = sign * math.degrees(math.atan2(p[0], -p[2]))
        q = (place(w, t)["Right Arm"] @ [0, -1, 0, 1])[:3]
        if abs(q[0]) < .05 and q[2] < 0: return t
    raise ValueError("no turn puts the fist in front")


def look(w, target, most=75.0):
    """the head turned (about the neck, around the chest's up) toward a point, never more than `most` off the chest"""
    T = w["Torso"]; neck = (T @ [0, 1, 0, 1])[:3]; d = np.asarray(target, float) - neck
    fl = -T[:3, 2]; up = T[:3, 1]; d = d - up * (d @ up); fl = fl - up * (fl @ up)
    a = math.degrees(math.atan2(np.cross(fl, d) @ up, fl @ d)); a = max(-most, min(most, a))
    return limb(w, "Head", y=a)



if __name__ == "__main__":
    for n in CLIPS:
        w0 = world(n, 0)
        fr = length(n)
        print("%-7s %4d frames  facing %5.0f  torso %s" % (n, fr, facing(w0), w0["Torso"][:3, 3].round(2)))


def sole(w, leg):
    """the bottom centre of a leg"""
    return (w[leg] @ [0, -1, 0, 1])[:3]


def pin(w, leg, at):
    """the whole body moved over the floor so this foot stands on `at` (x, z): a planted foot stays planted from key to key"""
    d = np.asarray(at, float) - sole(w, leg); d[1] = 0
    return move(w, d)


def lift(w, leg, h):
    """a stepping foot raised off the floor (the leg part lifted at its hip, R6's way of a bent knee)"""
    w = copy(w); w[leg] = w[leg].copy(); w[leg][1, 3] += h
    return w


def down(w):
    """the lowest of the two soles"""
    return min(("Right Leg", "Left Leg"), key=lambda p: sole(w, p)[1])


def fk(T):
    """part places from joint Transforms (the inverse of transforms): Part1 = Part0 * C0 * T * C1^-1"""
    w = {}
    for part in ("Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"):
        parent, c0, c1 = R.JOINTS[part]
        w[part] = (w[parent] if parent else np.eye(4)) @ c0 @ T[part] @ np.linalg.inv(c1)
    return w


def _slerp(a, b, u):
    qa, qb = R.to_quat(a), R.to_quat(b)
    if np.dot(qa, qb) < 0: qb = -qb
    q = qa * (1 - u) + qb * u; q /= np.linalg.norm(q)
    return R.to_matrix(q, np.zeros(3))[:3, :3]


def blend(wa, wb, u):
    """a pose between two key poses, every joint turned part of the way (the in-between a curve would give, but in joint space)"""
    A, B = transforms(wa), transforms(wb); T = {}
    for p in A:
        m = np.eye(4); m[:3, :3] = _slerp(A[p][:3, :3], B[p][:3, :3], u); m[:3, 3] = A[p][:3, 3] * (1 - u) + B[p][:3, 3] * u; T[p] = m
    return fk(T)
