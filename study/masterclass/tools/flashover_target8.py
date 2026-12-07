"""Flashover re-stage, the TARGET as keys (build 8: target 7 was thrown away by the reviewer; it kept HeavyHitAnim's own travel, so
the body left the fist and then drove through it, its sunk rigid legs went into the floor, and the throw used AirTumble instead of
the plan's pick) for Eclipse Animator (design/kits/flashover_restage_plan.md). Nothing is animated here:
each beat of the body is a real clip carried onto Flashover's frames with a time map.
  python tools/flashover_target7.py  ->  out/flashover/target8_keys.luau   (run from study/masterclass)
Sources, one per beat (the target's performance is three things that happen to it, each from the clip made for that thing):
  0..47     the game's own fighting "Stance" (Config/AnimClips.luau, looped at its own speed): what a player stands in when hit.
  47..119   "HeavyHitAnim" (Combat_System place), the plan's agreed hit-and-held source: knocked back 0.57 studs by its frame 6 in four
            frames, then its settle (frames 6..21) slowed through the sink-in so the body is still coming back onto the fist at the
            boom; 101..119 the last of the settle. Its step back (frames 24 on) is not used: the target does not travel until the
            release. The owner's blue-punch reference agrees with this reaction: the victim stays upright, arms out, head back, and
            does not fold over the fist.
  119..176  the game's own flight, "AirTumble" (Config/AnimClips.luau, looped), which the game plays once the cutscene hands the body
            back; the owner's 2026-12-06 triage keeps it ("All smooth, with no complaint on record"). The release is a snap into it
            over 3 frames (the second burst), then it plays at its own speed, so the cutscene's last frame is the game's next.
The root's throw is keyed on the target's Master Control (THROW below): at full speed on the release frame, decelerating, rising to
the apex the game's flight takes over from (the current rule's hand-off point, 13 back and 4.2 up: Core/UltimateFlashover)."""
import json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F
R = F.R
HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]
GO, ARRIVE, COCKED, HIT, BOOM, RELEASE, WIDE, END = 18, 33, 43, 47, 101, 119, 143, 176
LAG = {"Head": 2, "Right Arm": 3, "Left Arm": 4}   # frames each part trails the torso through the knock
TAKE = 5                     # frames the knock takes to carry the idle's pose into the hit's
SNAP = 8                     # frames from the held pose into the flight at the release
THROW_BACK, THROW_UP = 13., 4.2

def game_clip(name):
    """a clip from src/shared/Config/AnimClips.luau as an R.Clip: each part {rx, ry, rz (degrees), x, y, z} is
    CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), as Core's AnimSequence builds it"""
    text = open(os.path.join(HERE, "..", "..", "..", "src", "shared", "Config", "AnimClips.luau"), encoding="utf-8").read()
    body = text[text.index("\t%s = {" % name):]
    body = body[:body.index("\n\t},\n")]
    keys = []
    for t, pose in re.findall(r"\{ t = ([\d.]+), pose = \{(.*?)\} \}", body):
        poses = {}
        for part, nums in re.findall(r'\["([A-Za-z ]+)"\] = \{([^}]*)\}', pose):
            rx, ry, rz, x, y, z = [float(v) for v in nums.split(",")]
            a, b, c = np.radians([rx, ry, rz])
            Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
            Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
            Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
            m = Rx @ Ry @ Rz
            poses[part] = {"cf": [x, y, z, *m.flatten()], "style": "Linear", "dir": "In"}
        keys.append({"t": float(t), "poses": poses})
    return R.Clip({"id": name, "name": name, "keys": keys})

_bank = json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8"))
HURT = R.Clip(next(x for x in _bank if x["name"] == "HeavyHitAnim"))
_tool0 = json.load(__import__("gzip").open(os.path.join(HERE, "..", "..", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
_tool0 = list(_tool0.values()) if isinstance(_tool0, dict) else _tool0
# the owner's own idle ("My New Fixed Idle"): breathing life (the dummy idle tried first stood still to 0.0004 a frame) and its first
# frame the closest of every idle to the hit's first frame (0.47), so it is phased to be on that frame at the hit
IDLE = R.Clip(next(x for x in _tool0 if str(x.get("id")) == "114955251361563"))
import gzip
_tool = json.load(gzip.open(os.path.join(HERE, "..", "..", "toolbox_anims", "anims.json.gz"), "rt", encoding="utf-8"))
_tool = list(_tool.values()) if isinstance(_tool, dict) else _tool
FLY = R.Clip(next(x for x in _tool if str(x.get("id")) == "80112977402910"))     # the owner's "aerial backdash"
HURT0 = HURT.pose(0)
def fly_src(f):
    """aerial backdash's leaned-back frames (6 to 12: 43 down to 33 degrees back) as one held pose with a slow sway: the plan's
    starting point for the JoJo flight, to be set against the JoJo sheet in Eclipse"""
    u = (f - RELEASE - SNAP) / (END - RELEASE - SNAP)
    return 6. + 6. * (.5 - .5 * np.cos(np.pi * 2 * max(0., u)))

def looped(clip, f):
    return clip.pose((f / 60) % clip.length)

def hurt_src(f):
    """source frame of HeavyHitAnim for output frame f (47..119)"""
    if f <= HIT + 4: return 6. * (f - HIT) / 4.                                   # knocked back in four frames
    if f <= BOOM: return 6. + 15. * (f - HIT - 4) / (BOOM - HIT - 4)              # back onto the fist at one slow speed
    return 21. + 2. * (f - BOOM) / (RELEASE - BOOM)                               # the last of the settle

def quat(m):
    w = np.sqrt(max(0., 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = np.copysign(np.sqrt(max(0., 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2, m[2, 1] - m[1, 2])
    y = np.copysign(np.sqrt(max(0., 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2, m[0, 2] - m[2, 0])
    z = np.copysign(np.sqrt(max(0., 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2, m[1, 0] - m[0, 1])
    return np.array([w, x, y, z])
def qmat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def blend(a, b, u):
    """part by part, in joint space so every limb stays on its socket"""
    ja, jb = joints(a), joints(b); out = {}
    for p in PARTS:
        qa, qb = quat(ja[p][:3, :3]), quat(jb[p][:3, :3])
        if qa @ qb < 0: qb = -qb
        m = np.eye(4); m[:3, :3] = qmat(qa * (1 - u) + qb * u); m[:3, 3] = ja[p][:3, 3] * (1 - u) + jb[p][:3, 3] * u; out[p] = m
    return world_of(out)

def foot(m): return (m @ [0, -1, 0, 1])[:3]
def heading_of(m):
    h = -m[:3, 2].copy(); h[1] = 0; return h / np.linalg.norm(h)
def lock(m, target, heading):
    """the foot lock (as tools/flashover_keys7.py): the foot end on TARGET pointing along HEADING, the leg aimed from it to the top of
    the leg; a hip not exactly 2 studs away slides the leg at the hip by the difference"""
    top = (m @ [0, 1, 0, 1])[:3]; u = top - target; u = u / np.linalg.norm(u)
    fw = heading - (heading @ u) * u; fw = fw / np.linalg.norm(fw)
    o = np.eye(4); o[:3, 1] = u; o[:3, 2] = -fw; o[:3, 0] = np.cross(u, -fw); o[:3, 3] = target + u * 1.
    return o
# HeavyHitAnim's feet start shuffling back from its frame 3; the plan keeps both feet where they stand until the release, so they are
# pinned where the stance leaves them on the frame before the hit
_last = HURT0
PINS = [(leg, *(lambda m: (np.array([foot(m)[0], -3., foot(m)[2]]), heading_of(m)))(_last[leg])) for leg in ("Right Leg", "Left Leg")]
CORNERS = [np.array([x * .5, -1., z * .5, 1.]) for x in (-1, 1) for z in (-1, 1)]
def on_floor(hip, target, heading):
    """the foot lock, then lifted so the LOWEST corner of the sole (not its centre) is on the floor: a tilted rigid leg otherwise
    pushes its leading corner into the floor"""
    m = lock(hip, target, heading)
    low = min((m @ c)[1] for c in CORNERS)
    return lock(hip, target + np.array([0., -3. - low, 0.]), heading)
def hip_gap(w, leg):
    side = 1 if leg[0] == "R" else -1
    return np.linalg.norm((w[leg] @ [0, 1, 0, 1])[:3] - (w["Torso"] @ [side * .5, -1, 0, 1])[:3])

import itertools
_G = np.linspace(-1, 1, 7)
def depth(a, sa, b, sb, lower=False):
    """deepest sample of box a (size sa) inside box b (size sb), studs; 0 if none. lower: only a's lower half (an arm's forearm and
    hand; its shoulder corner always tucks into the torso when an R6 arm turns, unseen)"""
    inv = np.linalg.inv(b); h = np.array(sb) / 2; ha = np.array(sa) / 2; best = 0.
    for x, y, z in itertools.product(_G, _G[_G <= 0] if lower else _G, _G):
        q = (inv @ (a @ [x * ha[0], y * ha[1], z * ha[2], 1]))[:3]; d = h - np.abs(q)
        if (d > 0).all(): best = max(best, d.min())
    return best
def swing_out(w, arm, deg):
    """turn the arm outward about the torso's forward axis at the shoulder"""
    side = 1 if arm[0] == "R" else -1; t = w["Torso"]; piv = (t @ [side * 1., .5, 0, 1])[:3]
    a = np.radians(side * deg); c, s_ = np.cos(a), np.sin(a); rz = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    rot = t[:3, :3] @ rz @ t[:3, :3].T; m = w[arm].copy(); m[:3, :3] = rot @ m[:3, :3]; m[:3, 3] = rot @ (m[:3, 3] - piv) + piv
    return m
def _need(w, arm):
    for deg in range(0, 41):
        if depth(swing_out(w, arm, deg), (1, 2, 1), w["Torso"], (2, 2, 1), True) < .02: return deg
    return 40
_CLEAR = {}
def clearance(arm):
    """HeavyHitAnim's arms cut 0.3 into the torso as they fly out: the smallest outward turn that brings each frame under 0.08 (the
    corner overlap a turned R6 shoulder always has), widened over
    4 frames and averaged over 9 so the turn eases in and out instead of popping"""
    if arm not in _CLEAR:
        raw = np.array([_need(_raw(f), arm) for f in range(0, END + 1)], float)
        wide = np.array([raw[max(0, i - 4):i + 5].max() for i in range(len(raw))])
        _CLEAR[arm] = np.array([wide[max(0, i - 4):i + 5].mean() for i in range(len(wide))])
    return _CLEAR[arm]
def world(f):
    w = dict(_raw(f))
    for arm in ("Right Arm", "Left Arm"):
        deg = clearance(arm)[int(f)]
        if deg > 0: w[arm] = swing_out(w, arm, deg)
    return w
def _idle(f):
    """the idle, set where the hit's first frame stands (torso on the same spot) with its feet on the same two pins"""
    w = looped(IDLE, f - HIT); d = HURT0["Torso"][:3, 3] - IDLE.pose(0)["Torso"][:3, 3]; sh = np.eye(4); sh[:3, 3] = d
    w = {p: sh @ m for p, m in w.items()}
    for leg, target, heading in PINS:
        side = 1 if leg[0] == "R" else -1; hip = np.eye(4); hip[:3, 3] = (w["Torso"] @ [side * .5, -1, 0, 1])[:3]
        hip[:3, 3] -= hip[:3, :3] @ [0, 1, 0]; w[leg] = on_floor(hip, target, heading)
    return w
def _raw(f):
    """the target's parts in its own root space (faces -z, root 3 over the floor); the throw's root travel is separate (throw())"""
    if f < HIT: return _idle(f)                           # phased so the idle is on its own first frame at the hit (closest to the hit's)
    if f <= RELEASE:
        w = dict(HURT.pose(hurt_src(f) / 60))
        # the head and arms follow the torso a beat late (one block peaking on the contact frame read stiff): each is read from the
        # clip LAG frames earlier, set on the torso where it is now
        tn = w["Torso"]
        for part, lag in LAG.items():
            if f - lag >= HIT:
                b = HURT.pose(hurt_src(f - lag) / 60); w[part] = tn @ np.linalg.inv(b["Torso"]) @ b[part]
            else:
                b = _idle(HIT); w[part] = tn @ np.linalg.inv(b["Torso"]) @ b[part]
        # the body stays ON the fist: the clip's own travel (back 0.57, then 0.75 forward through the fist) is taken out and only its
        # acting is kept (the tip back, the head snap, the arms flying out and settling)
        d = w["Torso"][:3, 3] - HURT0["Torso"][:3, 3]; sh = np.eye(4); sh[:3, 3] = -d
        w = {p: sh @ m for p, m in w.items()}
        if f < HIT + TAKE:
            # the idle's pose differs from the hit's first frame by up to 1.6 studs at the hands: the knock carries the change
            # instead of one frame popping it (the idle, carried on from its pose at the contact, gives way to the hit over 4 frames)
            u = (f - HIT + 1) / TAKE; u = 1 - (1 - u) ** 2
            w = blend(_idle(HIT), w, u)
        for leg, target, heading in PINS:
            side = 1 if leg[0] == "R" else -1; hip = np.eye(4); hip[:3, 3] = (w["Torso"] @ [side * .5, -1, 0, 1])[:3]
            hip[:3, 3] -= hip[:3, :3] @ [0, 1, 0]; w[leg] = on_floor(hip, target, heading)
        return w
    flight = FLY.pose(fly_src(f) / 60)
    if f < RELEASE + SNAP:
        u = (f - RELEASE) / SNAP; u = u * u * (3 - 2 * u)                           # out of the hold into the flight (3 frames snapped 1.1 a frame)
        return blend(_raw(RELEASE), flight, u)
    return flight

def throw(f):
    """root travel of the throw, in the target's root space (+z is backwards, away from the fist): full speed on the release frame,
    slowing as it goes back; rising and slowing like a thrown body, at its apex on the last frame"""
    if f <= RELEASE: return np.zeros(3)
    u = (f - RELEASE) / (END - RELEASE)
    return np.array([0., THROW_UP * (1 - (1 - u) ** 2), THROW_BACK * (1 - (1 - u) ** 1.6)])

def cf(pos, rows): m = np.eye(4); m[:3, :3] = np.array(rows, float).reshape(3, 3); m[:3, 3] = pos; return m
P6 = [-1, 0, 0, 0, 0, 1, 0, 1, 0]; RS = [0, 0, 1, 0, 1, 0, -1, 0, 0]; LS = [0, 0, -1, 0, 1, 0, 1, 0, 0]
REST = {"Torso": (cf((0, 0, 0), P6), cf((0, 0, 0), P6)), "Head": (cf((0, 1, 0), P6), cf((0, -.5, 0), P6)), "Right Arm": (cf((1, .5, 0), RS), cf((-.5, .5, 0), RS)),
        "Left Arm": (cf((-1, .5, 0), LS), cf((.5, .5, 0), LS)), "Right Leg": (cf((1, -1, 0), RS), cf((.5, 1, 0), RS)), "Left Leg": (cf((-1, -1, 0), LS), cf((-.5, 1, 0), LS))}
def joints(w):
    out = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        out[p] = np.linalg.inv(c0) @ np.linalg.inv(parent) @ w[p] @ c1
    return out
def world_of(j):
    w = {}
    for p in PARTS:
        c0, c1 = REST[p]; parent = np.eye(4) if p == "Torso" else w["Torso"]
        w[p] = parent @ c0 @ j[p] @ np.linalg.inv(c1)
    return w
def comp(m): return ",".join("%.4f" % v for v in [*m[:3, 3], *m[:3, :3].flatten()])

# keys: the idle every 6-7, every frame of the knock, the settle every 6, the snap, the flight's sway every 6
FRAMES = sorted(set([0, 8, 15, 21, 27, 33, 39, 45, HIT - 1, HIT, 48, 49, 50, 51, 53, 56, 60, 66, 72, 78, 84, 90, 96, BOOM, 110, RELEASE,
                     121, 123, 125, RELEASE + SNAP] + list(range(RELEASE + SNAP + 6, END, 6)) + [END]))
if __name__ == "__main__":
    os.makedirs("out/flashover", exist_ok=True)
    with open("out/flashover/target8_keys.luau", "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(joints(world(f))[p])) for f in FRAMES)))
        o.write(' ["MasterControl"]={%s},\n' % ",".join("{%d,{%.4f,%.4f,%.4f}}" % (f, *throw(f)) for f in FRAMES if f >= RELEASE - 1))
        o.write("}\n")
    print("target8 keys per part", len(FRAMES), FRAMES)
