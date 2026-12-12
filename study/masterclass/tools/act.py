"""An actor: upper body from strokes (flow.py), legs from footfalls. Used by every skill after Bloom.

rows(body(start, moves, end, falls)) -> the clip scenes.py plays.
Space: the root stands at the origin 3 studs over the floor and faces -z. x is the body's right.
falls = {1: [(x, z, frame it lands), ...], -1: [...]}  (1 = right). The first one is where the foot stands at the start.
The owner's leg rule is built in: the top of an R6 leg is the knee. A step takes the whole leg forward, up and over, with the
foot behind it, and a planted foot does not move.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow, pose_lab_copy as PL
R, SR, SL = PL.R, PL.SHOULDER_R, PL.SHOULDER_L
FLOOR = -3.0
NEUTRAL = dict(yaw=0, up=(0, 1, 0), pos=(0, 0, 0), R=(1.62, -1.3, -0.12), L=(-1.62, -1.3, -0.12), RE=SR, LE=SL, RF=(0.5, -3, 0), LF=(-0.5, -3, 0), face=(0, 4))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (x * 6 - 15) + 10)


def legs(torsos, heading, falls, end, air=None):
    """both legs on every frame. heading = which way the feet point, in degrees. air = {side: (from, to)} frames a leg hangs under the body"""
    out = {}
    for side in (1, -1):
        rows, mine = [], falls[side]
        for t in range(end + 1):
            g, h = torsos[t], np.radians(heading[t])
            fwd, rgt = np.array([-np.sin(h), 0, -np.cos(h)]), np.array([np.cos(h), 0, -np.sin(h)])
            hip = (g @ np.array([side * 0.5, -1, 0, 1]))[:3]
            k = max(i for i, f in enumerate(mine) if f[2] <= t)
            foot = np.array([mine[k][0], 0, mine[k][1]])
            rel = foot - np.array([hip[0], 0, hip[2]])
            d, lat = rel @ fwd, np.clip(rel @ rgt, -0.8, 0.8)
            d = max(d, -1.95)  # a foot left that far behind drags
            top = max(d + 0.14, min(0.0, d + 1.45))
            bend, rise, swing = top - d, 0.0, False
            if k + 1 < len(mine):
                x, z, land = mine[k + 1][:3]
                lift = mine[k + 1][3] if len(mine[k + 1]) > 3 else land - int(np.clip(0.46 * (land - mine[k][2]), 8, 17))
                if t >= lift:
                    swing = True
                    u = (t - lift) / max(land - lift, 1)
                    r2 = np.array([x, 0, z]) - np.array([hip[0], 0, hip[2]])
                    d2, lat2 = r2 @ fwd, np.clip(r2 @ rgt, -0.8, 0.8)
                    w, e = np.sin(np.pi * u), smooth(u)
                    m = np.sin(np.pi * u / 2) ** 2 * 0.4 + e * 0.6
                    top = min(top + (d2 + 0.14 - top) * m + 0.22 * w, 1.35)
                    lat = lat + (lat2 - lat) * m
                    bend = bend + (0.14 - bend) * e + 0.7 * w
                    rise = min(0.6, 0.25 + 0.12 * abs(d2 - d)) * w
            bend = min(bend, 1.55)
            stand = np.sqrt(4 - bend**2)
            y = max(min(hip[1] + 0.02, FLOOR + 2.03), FLOOR + stand) + rise  # a low hip slides the leg up into the body, never the foot into the floor
            T = np.array([hip[0], 0, hip[2]]) + fwd * top + rgt * lat
            T[1] = y
            up = fwd * bend + np.array([0, stand, 0])
            if air and side in air and air[side][0] <= t <= air[side][1]:
                a0, a1 = air[side]
                q = smooth((t - a0) / 6) * (1 - smooth((t - a1 + 6) / 6))
                T = T * (1 - q) + (hip + fwd * 0.15) * q
                up = up * (1 - q) + (fwd * 0.75 + np.array([0, 1.85, 0])) * q
            up = up / np.linalg.norm(up)
            x_ = rgt - up * (rgt @ up)
            x_ /= np.linalg.norm(x_)
            m_ = np.eye(4)
            m_[:3, 0], m_[:3, 1], m_[:3, 2], m_[:3, 3] = x_, up, np.cross(x_, up), T - up
            rows.append(m_)
        out["Right Leg" if side == 1 else "Left Leg"] = rows
    return out


def torsos(tr):
    return [flow.torso(float(np.ravel(tr["yaw"][i])[0]), tr["up"][i], tr["pos"][i]) for i in range(len(tr["pos"]))]


def within(tr, old, was):
    """a hand never goes further from its shoulder than it was designed to, so an arm doesn't leave the body. Hands are in root space"""
    now = torsos(tr)
    for k, S in (("R", SR), ("L", SL)):
        S4 = np.array([*np.array(S, float), 1])
        for i in range(len(now)):
            a, c = (was[i] @ S4)[:3], (now[i] @ S4)[:3]
            most, d = max(np.linalg.norm(old[k][i] - a), 2.0), tr[k][i] - c
            far = np.linalg.norm(d)
            if far > most:
                tr[k][i] = c + d * most / far


def carry_on(x, gain, w=0.27, z=0.3):
    """follow-through: what the body still does after a move stops. Only slowing down feeds it, so a blow lands exactly where it was put"""
    x = np.array(x, float).reshape(len(x), -1)
    v = np.gradient(x, axis=0)
    a = np.gradient(v, axis=0)
    slow = ((v * a).sum(1) < 0)[:, None]
    r, q, out = np.zeros(x.shape[1]), np.zeros(x.shape[1]), []
    for f in -a * slow * gain:
        q = q + f * 1.0 - 2 * z * w * q - w * w * r
        r = r + q
        out.append(r.copy())
    return np.array(out)


def alive(tr, end, lean):
    """what the pros' bodies do and mine did not (bodystats.py, 48 clips): lean into it, keep moving after a move, and never stand frozen"""
    t = np.arange(end + 1)
    old = {k: np.array(tr[k], float) for k in ("yaw", "up", "pos", "R", "L")}
    old["yaw"] = old["yaw"].reshape(-1, 1)
    n = {k: v.copy() for k, v in old.items()}
    u = old["up"] / np.maximum(old["up"][:, 1:2], 0.2)
    h = np.linalg.norm(u[:, [0, 2]], axis=1)
    more = np.minimum(h * lean, np.maximum(h, 0.85)) / np.maximum(h, 1e-6)
    n["up"] = np.stack([u[:, 0] * more, np.ones(end + 1), u[:, 2] * more], 1)
    n["up"] += np.clip(carry_on(n["up"], 0.5), -0.2, 0.2) * [1, 0, 1]
    n["yaw"][:, 0] += np.clip(carry_on(old["yaw"], 0.45)[:, 0], -14, 14) + 3.0 * np.sin(t * 0.071 + 1) * smooth(t / 20)
    n["pos"] += np.clip(carry_on(old["pos"], 0.45), -0.25, 0.25)
    n["pos"][:, 0] += 0.07 * np.sin(t * 0.047)
    n["pos"][:, 1] += 0.06 * np.sin(t * 0.118) - 0.06
    was, now = torsos(old), torsos(n)
    turn = np.radians(np.clip(carry_on(old["yaw"], 1.7)[:, 0], -40, 40))
    for k, phase in (("R", 0.0), ("L", 2.1)):  # a hand goes partly with the body, swings on after a stop, and is never quite still
        with_body = np.array([(now[i] @ np.linalg.inv(was[i]) @ [*old[k][i], 1])[:3] for i in range(end + 1)])
        b = 0.4 if k == "R" else 0.6
        n[k] = old[k] * (1 - b) + with_body * b + np.clip(carry_on(old[k], 0.8), -0.6, 0.6)
        r = n[k] - n["pos"]
        n[k] += np.stack([np.sin(turn) * r[:, 2], 0 * turn, -np.sin(turn) * r[:, 0]], 1) * 0.5
        n[k] += np.stack([0.06 * np.sin(t * 0.083 + phase), 0.09 * np.sin(t * 0.118 + phase - 0.7), 0.08 * np.sin(t * 0.064 + phase)], 1) * smooth(t / 20)[:, None]
    within(n, old, was)
    for k, v in n.items():
        tr[k] = v
    return tr


def body(start, moves, end, falls, turn=0.5, heading=None, air=None, breath=0.03, root=None, lean=None, wide=1.35, still=False):
    """every part on every frame, as matrices. root = a function of the frame that carries the whole body (a throw, a fall)"""
    lean = (1.7 if start else 1.0) if lean is None else lean
    start = {**NEUTRAL, **start}
    tr = flow.tracks(start, moves, end)
    keep = None
    if not still:
        drawn = build(tr, end, falls, turn, heading, air, breath, None)
        keep = {a: np.array([np.linalg.norm((np.linalg.inv(w["Torso"]) @ w[a] @ [0, 1, 0, 1])[:3] - [x * 1.5, 0.9, 0]) for w in drawn]) for a, x in (("Right Arm", 1), ("Left Arm", -1))}
        plan = {k: np.array(tr[k], float) for k in ("R", "L")}
        start_ = torsos({k: np.array(tr[k], float) for k in ("yaw", "up", "pos")})
        tr = alive(tr, end, lean)
        falls = {s: [(f[0] * wide, *f[1:]) for f in v] for s, v in falls.items()}
        k = np.exp(-((np.arange(-9, 10) / 3.6) ** 2))
        even = lambda v: np.convolve(np.pad(v, 9, mode="edge"), k / k.sum(), "valid")  # noqa: E731
        for _ in range(2):  # the hips go where the legs are: over the front foot, and down into a wide stance
            first = build(tr, end, falls, turn, heading, air, breath, None)
            high, fx_, fz_ = np.zeros(end + 1), np.zeros(end + 1), np.zeros(end + 1)
            for i, w in enumerate(first):
                for sd, part in ((1, "Right Leg"), (-1, "Left Leg")):
                    if air and sd in air and air[sd][0] - 2 <= i <= air[sd][1]:
                        continue
                    hip, top = (w["Torso"] @ [sd * 0.5, -1, 0, 1])[:3], (w[part] @ [0, 1, 0, 1])[:3]
                    high[i] = max(high[i], hip[1] - top[1] - 0.1)
                    g = (top - hip)[[0, 2]]
                    far = np.linalg.norm(g)
                    if far > 0.45:
                        fx_[i] += g[0] * (1 - 0.45 / far) * 0.8
                        fz_[i] += g[1] * (1 - 0.45 / far) * 0.8
            shift = np.stack([even(fx_), -np.minimum(even(high), 0.9), even(fz_)], 1)
            tr["pos"] = tr["pos"] + shift
            tr["R"], tr["L"] = tr["R"] + shift * 0.85, tr["L"] + shift * 0.85
        within(tr, plan, start_)
    return build(tr, end, falls, turn, heading, air, breath, root, keep)


def build(tr, end, falls, turn, heading, air, breath, root, keep=None):
    tr = {k: np.array(v, float).copy() for k, v in tr.items()}
    b = np.array([breath * np.sin(t * 0.075) + breath * 0.4 * np.sin(t * 0.19) for t in range(end + 1)])
    for k in ("pos", "R", "L"):
        tr[k] = np.array(tr[k], float)
        tr[k][:, 1] += b
    worlds, limbs = zip(*[PL.world({f: np.atleast_1d(v[i]) for f, v in tr.items()}) for i in range(end + 1)])
    frames = [dict(w) for w in worlds]
    for part in ("Right Arm", "Left Arm"):
        for i, m in enumerate(PL.carry(part, [tips[part] for tips in limbs])):
            sd = 1 if part[0] == "R" else -1  # the arm stays on its shoulder: never further away than the pose itself had it
            T = frames[i]["Torso"]
            off = (np.linalg.inv(T) @ m @ [0, 1, 0, 1])[:3] - np.array([sd * 1.5, 0.9, 0])
            far = np.linalg.norm(off)
            most = (max(0.4, keep[part][i]) if sd == 1 else min(max(0.4, keep[part][i]), 0.55)) if keep else 9.0
            if far > most:
                m = m.copy()
                m[:3, 3] -= T[:3, :3] @ (off / far * (far - most))
            frames[i][part] = m
    yaw = np.array([float(np.atleast_1d(v)[0]) for v in tr["yaw"]])
    k = np.exp(-((np.arange(-6, 7) / 2.6) ** 2))
    head = np.convolve(np.pad(yaw * turn, 6, mode="edge"), k / k.sum(), "valid") if heading is None else np.array(heading, float)
    for part, rows in legs([w["Torso"] for w in frames], head, falls, end, air).items():
        for i, m in enumerate(rows):
            frames[i][part] = m
    if root:
        for i in range(end + 1):
            g = root(i)
            if g is not None:
                frames[i] = {p: g @ m for p, m in frames[i].items()}
    return frames


def thrown(hit, way, up=8.0, fall=110.0, spin=-92.0, slide=1.0):
    """root for someone knocked away from frame `hit`: way = (x, z) studs covered, up = studs risen. They land on their back"""
    v = np.sqrt(2 * fall * up)
    drop = 2.4  # standing on the feet -> lying on the back
    land = (v + np.sqrt(v * v + 2 * fall * drop)) / fall * 60

    def g(t):
        if t < hit:
            return None
        s = min(t - hit, land)
        y = v * s / 60 - fall * (s / 60) ** 2 / 2
        k = s / land
        far = k if t - hit < land else 1 + 0.12 * slide * (1 - np.exp(-(t - hit - land) / 8))
        a = np.radians(spin) * smooth(k**0.9) 
        m = np.eye(4)
        c, s_ = np.cos(a), np.sin(a)
        m[:3, :3] = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
        m[:3, 3] = (way[0] * far, y, way[1] * far)
        return m

    g.land = hit + land
    return g


def rows(frames):
    out = {p: [] for p in R.JOINTS}
    for w in frames:
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            T = np.linalg.inv(base @ c0) @ w[part] @ c1
            out[part].append([round(float(v), 3) for v in [*T[:3, 3], *T[:3, :3].flatten()]])
    return out


SIZE = {"Torso": (1, 1, 0.5), "Left Arm": (0.5, 1, 0.5), "Right Arm": (0.5, 1, 0.5), "Head": (0.6, 0.6, 0.6), "Right Leg": (0.5, 1, 0.5), "Left Leg": (0.5, 1, 0.5)}


def check(frames, name="actor"):
    """the standing rules, in one line each: heels, sliding feet, loose legs, limbs through each other"""
    heel = slide = loose = 0
    last = {}
    for w in frames:
        for p in ("Right Leg", "Left Leg"):
            m = w[p]
            top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
            f = -m[:3, 2].copy()
            f[1] = 0
            if m[1, 1] > 0.35:
                heel = max(heel, (sole - top) @ (f / max(np.linalg.norm(f), 1e-6)))
            if sole[1] < -2.97 and p in last and last[p][1] < -2.97:
                slide = max(slide, np.linalg.norm((sole - last[p])[[0, 2]]))
            last[p] = sole
            q = (np.linalg.inv(w["Torso"]) @ [*top, 1])[:3]
            loose = max(loose, np.linalg.norm(np.maximum(np.abs(q) - [1, 1, 0.5], 0)))
    print("%s: foot past the knee %.2f | planted foot slides %.3f a frame | leg top from torso %.2f" % (name, heel, slide, loose))
    g = np.array([[x, y, z, 1] for x in np.linspace(-0.46, 0.46, 5) for y in np.linspace(-0.96, 0.96, 11) for z in np.linspace(-0.46, 0.46, 5)]).T
    for a, b, most in (("Left Arm", "Right Arm", 0.12), ("Left Arm", "Head", 0.15), ("Right Arm", "Head", 0.15), ("Left Arm", "Right Leg", 0.15), ("Right Arm", "Right Leg", 0.15), ("Left Arm", "Left Leg", 0.15), ("Right Arm", "Left Leg", 0.15)):
        d = np.array([np.min([SIZE[b][i] - abs((np.linalg.inv(w[b]) @ w[a] @ g)[i]) for i in range(3)], axis=0).max() for w in frames])
        if d.max() > most:
            bad = np.where(d > most)[0]
            print("   %s inside %s: %.2f deep, frames %d to %d" % (a, b, d.max(), bad.min(), bad.max()))
    # elbows: the lower half of an arm must not sit inside the body
    low = g[:, g[1] < 0.1]
    for a in ("Left Arm", "Right Arm"):
        d = np.array([np.min([SIZE["Torso"][i] - abs((np.linalg.inv(w["Torso"]) @ w[a] @ low)[i]) for i in range(3)], axis=0).max() for w in frames])
        if d.max() > 0.2:
            bad = np.where(d > 0.2)[0]
            print("   %s's fist end inside the body: %.2f deep, frames %d to %d" % (a, d.max(), bad.min(), bad.max()))
