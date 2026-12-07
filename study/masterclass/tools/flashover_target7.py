"""Flashover re-stage, the TARGET as keys for Eclipse Animator (design/kits/flashover_restage_plan.md). Nothing is animated here:
each beat of the body is a real clip carried onto Flashover's frames with a time map.
  python tools/flashover_target7.py  ->  out/flashover/target7_keys.luau   (run from study/masterclass)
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
SNAP = 3                     # frames from the held pose into the flight at the release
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

STANCE = game_clip("Stance")
TUMBLE = game_clip("AirTumble")
HURT = R.Clip(next(x for x in json.load(open(os.path.join(HERE, "..", "out", "clips.json"), encoding="utf-8")) if x["name"] == "HeavyHitAnim"))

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
_last = looped(STANCE, HIT - 1)
PINS = [(leg, *(lambda m: (np.array([foot(m)[0], -3., foot(m)[2]]), heading_of(m)))(_last[leg])) for leg in ("Right Leg", "Left Leg")]
BUCKLE = float(os.environ.get("BUCKLE", .2))
SKID = float(os.environ.get("SKID", .4))      # the feet skid this much of the knock; all of it (0.51) overstretched the legs off the hips
KNOCK = HURT.pose(6 / 60)["Torso"][2, 3] - HURT.pose(0)["Torso"][2, 3]   # how far the knock pushes the body back (0.57)
def hip_gap(w, leg):
    side = 1 if leg[0] == "R" else -1
    return np.linalg.norm((w[leg] @ [0, 1, 0, 1])[:3] - (w["Torso"] @ [side * .5, -1, 0, 1])[:3])

def world(f):
    """the target's parts in its own root space (faces -z, root 3 over the floor); the throw's root travel is separate (throw())"""
    if f < HIT: return looped(STANCE, f)
    if f <= RELEASE:
        w = HURT.pose(hurt_src(f) / 60)
        # the gut punch buckles them: the body sinks BUCKLE as the knock lands and stays sunk through the sink-in (the game's stance
        # stands its feet 0.11 off the floor, so planted feet under an unsunk body overstretch the legs off the hips)
        sink = np.eye(4); u = min(1., (f - HIT) / 4.); sink[1, 3] = -BUCKLE * (1 - (1 - u) ** 2)
        w = {p: sink @ m for p, m in w.items()}
        # aimed at the torso's real hip: HeavyHitAnim's own legs slide 0.4 to 0.6 off the hips (it moves its hip joints)
        # the knock skids both feet back with the body (the owner's knockback: "bounced away and slide in the direction you were
        # knocked"), then they stay: kept still, the body knocked 0.57 back over them stood the front foot 0.32 past its knee
        skid = np.array([0., 0., SKID * min(1., (f - HIT) / 4.)])
        for leg, target, heading in PINS:
            side = 1 if leg[0] == "R" else -1; hip = np.eye(4); hip[:3, 3] = (w["Torso"] @ [side * .5, -1, 0, 1])[:3]
            hip[:3, 3] -= hip[:3, :3] @ [0, 1, 0]; w[leg] = lock(hip, target + skid, heading)
        return w
    flight = looped(TUMBLE, f - RELEASE)
    if f < RELEASE + SNAP:
        u = (f - RELEASE) / SNAP; u = 1 - (1 - u) ** 2                            # out of the hold fast, into the flight
        return blend(HURT.pose(hurt_src(RELEASE) / 60), flight, u)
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

# keys: the stance's own keys, then every frame of the knock, the settle every 6, the snap, the flight's own key times
FRAMES = sorted(set([0, 8, 15, 21, 27, 33, 39, 45, HIT - 1, HIT, 48, 49, 50, 51, 53, 56, 60, 66, 72, 78, 84, 90, 96, BOOM, 110, RELEASE,
                     120, 121, RELEASE + SNAP] + [RELEASE + int(round(k["t"] * 60)) for k in TUMBLE.keys if RELEASE + k["t"] * 60 <= END] + [END]))
if __name__ == "__main__":
    os.makedirs("out/flashover", exist_ok=True)
    with open("out/flashover/target7_keys.luau", "w", encoding="utf-8", newline="\n") as o:
        o.write("return {\n")
        for p in PARTS: o.write(' ["%s"]={%s},\n' % (p, ",".join("{%d,{%s}}" % (f, comp(joints(world(f))[p])) for f in FRAMES)))
        o.write(' ["MasterControl"]={%s},\n' % ",".join("{%d,{%.4f,%.4f,%.4f}}" % (f, *throw(f)) for f in FRAMES if f >= RELEASE - 1))
        o.write("}\n")
    print("target7 keys per part", len(FRAMES), FRAMES)
