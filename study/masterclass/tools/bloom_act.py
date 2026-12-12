"""The two bodies of "Bloom". make() gives both clips at 60 fps as joint transforms, the form scenes.py plays.

The fighter: calm, has already won. One open palm on the chest, then an unhurried walk out between the petals as they come up.
The arms then DO what the flower does: they come in and cross as it shuts, hunch as it squeezes, and fly open as it blooms.
Legs follow the owner's rule: the top of an R6 leg is the knee, the whole leg slides forward for a step, and the foot is
always behind it. A planted foot never moves in the world.

Space: x right, y up, the body faces -z, the floor is y -3. The flower stands at the origin.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow, pose_lab_copy as PL
R = PL.R
TOUCH, WALK, STAND, RISE, SHUT, BLOOM, END = 18, 32, 130, 88, 138, 180, 330
FLOOR = -3.0
SR, SL = PL.SHOULDER_R, PL.SHOULDER_L


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (x * 6 - 15) + 10)


# ---------------------------------------------------------------- the way the fighter walks
POINTS = np.array([(1.0, 6.2), (1.0, 4.6), (1.0, 3.0), (3.5, 0.0), (5.1, -4.0), (6.2, -9.2), (6.6, -12.0)], float)


def _track():
    """the path as points a hair apart, with the distance walked to each (0 = where the palm lands)"""
    out = []
    for i in range(1, len(POINTS) - 2):
        a, b, c, d = POINTS[i - 1 : i + 3]
        for u in np.linspace(0, 1, 200, endpoint=False):
            out.append(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3))
    out = np.array(out + [POINTS[-2]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    return out, s - s[np.argmin(np.linalg.norm(out - POINTS[2], axis=1))]


TRACK, WAY = _track()


def spot(s):
    """(where, right, forward) on the path, s studs past the touch"""
    s = np.clip(s, WAY[0], WAY[-1])
    at = np.array([np.interp(s, WAY, TRACK[:, k]) for k in (0, 1)])
    a, b = (np.array([np.interp(np.clip(s + e, WAY[0], WAY[-1]), WAY, TRACK[:, k]) for k in (0, 1)]) for e in (-0.9, 0.9))
    f = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    return at, np.array([-f[1], f[0]]), f


def travelled(t):
    """steps in, stands while the palm is on the chest, walks off, comes to rest"""
    come = WAY[0] + 0.02
    if t < WALK:
        return come * (1 - smooth(t / TOUCH))
    n = STAND - WALK
    u = (t - WALK) / n
    ramp, full = 0.17, WAY[-1]  # speeds up and slows down over a sixth of the way each
    if u >= 1:
        return full
    v = 1 / (1 - ramp)
    if u < ramp:
        return full * v * u * u / (2 * ramp)
    if u > 1 - ramp:
        return full * (1 - v * (1 - u) ** 2 / (2 * ramp))
    return full * v * (u - ramp / 2)


def steps():
    """every place a foot is put down: (side, distance along the path, frame it lands)"""
    a, z = WAY[0], WAY[-1]
    L = (z - 2.1) / 3.6
    plan = [(1, a - 0.15), (-1, a + 0.15), (-1, 0.45), (1, 2.1), (-1, 2.1 + L), (1, 2.1 + 2 * L), (-1, 2.1 + 3 * L), (1, z - 0.28), (-1, z + 0.3)]
    S = np.array([travelled(t) for t in range(END + 1)])
    out = []
    for i, (side, at) in enumerate(plan):
        lead = 0.95 if at < z - 0.5 else 0.45
        land = 0 if i < 2 else int(np.argmax(S >= min(at - lead, z - 0.02) - 1e-6))
        if i == len(plan) - 1:
            land = out[-1][2] + 13  # the last foot only comes up beside the other
        out.append((side, at, land))
    return out, S


def legs(G, hip_y):
    """both legs on every frame. G = the body's frame in the world"""
    plan, S = steps()
    out = {1: [], -1: []}
    for side in (1, -1):
        mine = [(at, land) for s, at, land in plan if s == side]
        for t in range(END + 1):
            k = max(i for i, (_, land) in enumerate(mine) if land <= t)
            at, land = mine[k]
            here, right, _ = spot(min(at, WAY[-1]))
            if at > WAY[-1]:
                here = here + spot(WAY[-1])[2] * (at - WAY[-1])
            foot = here + right * side * 0.5
            g = G[t]
            fwd, rgt = -g[:3, 2], g[:3, 0]
            hip = (g @ np.array([side * 0.5, 0, 0, 1]))[:3]
            d = (foot[0] - hip[0]) * fwd[0] + (foot[1] - hip[2]) * fwd[2]  # how far the foot is ahead of the hip
            lift = None
            if k + 1 < len(mine):
                nxt = mine[k + 1][1]
                lift = nxt - int(np.clip(0.46 * (nxt - land), 11, 17))
            top = max(d + 0.14, min(0.0, d + 1.2))
            bend, rise = top - d, 0.0
            swing = lift is not None and t >= lift
            if swing:
                u = (t - lift) / max(mine[k + 1][1] - lift, 1)
                at2 = mine[k + 1][0]
                h2, r2, _ = spot(min(at2, WAY[-1]))
                if at2 > WAY[-1]:
                    h2 = h2 + spot(WAY[-1])[2] * (at2 - WAY[-1])
                f2 = h2 + r2 * side * 0.5
                d2 = (f2[0] - hip[0]) * fwd[0] + (f2[1] - hip[2]) * fwd[2]
                w, e = np.sin(np.pi * u), smooth(u)  # leaves the floor softly
                top = top + (d2 + 0.14 - top) * (np.sin(np.pi * u / 2) ** 2 * 0.4 + e * 0.6) + 0.25 * w
                top = min(top, 1.35)
                bend = bend + (0.14 - bend) * e + 0.75 * w
                rise = 0.62 * w
            bend = min(bend, 1.45)
            upright = np.sqrt(4 - bend**2)
            y_top = min(hip_y[t] + 0.02, FLOOR + 2.0 + 0.03) + rise
            if not swing and FLOOR + upright > y_top:
                y_top = FLOOR + upright
            T = np.array([hip[0] + fwd[0] * top, 0, hip[2] + fwd[2] * top])
            lat = (foot - np.array([hip[0], hip[2]])) @ np.array([rgt[0], rgt[2]]) if not swing else 0.0
            lat = np.clip(lat, -0.35, 0.35)
            T = T + rgt * lat
            T[1] = y_top
            up = fwd * bend + np.array([0, upright, 0])
            up = up / np.linalg.norm(up)
            x = rgt - up * (rgt @ up)
            x = x / np.linalg.norm(x)
            m = np.eye(4)
            m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, up, np.cross(x, up), T - up
            out[side].append(m)
    return out, plan


def turn(deg):
    a = np.radians(deg)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = np.cos(a), np.sin(a), -np.sin(a), np.cos(a)
    return m


def joints(frames, name):
    out = {p: [] for p in R.JOINTS}
    for w in frames:
        for part, (parent, c0, c1) in R.JOINTS.items():
            b = w[parent] if parent else np.eye(4)
            T = np.linalg.inv(b @ c0) @ w[part] @ c1
            out[part].append([round(float(v), 3) for v in [*T[:3, 3], *T[:3, :3].flatten()]])
    return out


def body(start, moves, end):
    """the upper body from strokes (the timing measured from pro clips), in its own space"""
    tr = flow.run(start, moves, end, ["yaw", "up", "pos", "RE", "LE", "face"])
    T = [flow.torso(tr["yaw"][i], tr["up"][i], tr["pos"][i]) for i in range(end + 1)]
    hands = flow.run(start, moves, end, ["R", "L"])
    return tr, T, hands


NEUTRAL = dict(yaw=0, up=(0, 1, 0), pos=(0, 0, 0), R=(1.62, -1.3, -0.12), L=(-1.62, -1.3, -0.12), RE=SR, LE=SL, RF=(0.5, -3, 0), LF=(-0.5, -3, 0), face=(0, 4))
FIGHTER = [
    dict(at=12, s=1.5, pose=dict(yaw=-24, up=(0, 1, -0.07), pos=(0, -0.08, -0.12), L=(-0.95, 0.5, -2.98), R=(1.62, -1.2, 0.25), face=(10, 10))),
    dict(at=42, s=2.0, pose=dict(yaw=0, up=(0, 1, 0.02), pos=(0, 0, 0), L=(-1.6, -1.25, -0.15), R=(1.6, -1.25, -0.15), face=(0, 2))),
    # the arms spread low, as if taking hold of something wide
    dict(at=114, s=1.7, pose=dict(up=(0, 1, 0.05), R=(2.75, -0.05, -0.9), L=(-2.75, -0.2, -0.75), face=(0, 5)), lag=dict(L=3)),
    # in and across, with the petals
    dict(at=134, s=1.0, hard=1.1, pose=dict(yaw=7, up=(0, 1, -0.11), pos=(0, -0.2, -0.05), R=(-0.45, 0.62, -1.85), L=(0.5, -0.55, -1.75), RE=(1.35, 0.78, -1.1), LE=(-1.4, -0.4, -1.1), face=(0, 10)), via=dict(R=(2.0, 0.6, -2.15), L=(-2.0, 0.0, -2.0))),
    dict(at=173, s=0.8, pose=dict(yaw=10, up=(0, 1, -0.24), pos=(0, -0.42, 0.02), R=(-0.55, 0.28, -2.0), L=(0.65, -0.95, -1.8), RE=(1.3, 0.72, -1.15), LE=(-1.35, -0.5, -1.15), face=(4, 20))),
    # everything opens at once
    dict(at=181, s=0.62, hard=1.2, pose=dict(yaw=-4, up=(0, 1, 0.17), pos=(0, 0.1, -0.12), R=(2.95, 1.95, 0.05), L=(-2.95, 1.8, 0.15), RE=SR, LE=SL, face=(0, -18)), via=dict(R=(1.9, 0.9, -1.9), L=(-1.9, 0.7, -1.9)), lag=dict(face=1, pos=-1.5, R=0.5, L=1.2)),
    dict(at=222, s=2.8, pose=dict(yaw=-2, up=(0, 1, 0.03), pos=(0, 0, 0), L=(-2.2, -0.55, -0.5), R=(1.95, -0.95, -0.2), face=(0, -10)), lag=dict(R=-5)),
    # the hand that left the seed takes the last light back
    dict(at=258, s=2.4, pose=dict(yaw=-6, L=(-2.35, 0.0, -1.75), R=(1.62, -1.25, -0.1), face=(10, 10))),
    dict(at=302, s=1.3, pose=dict(yaw=-3, L=(-2.1, -0.25, -1.5), face=(8, 20))),
]


def fighter():
    tr, T, hands = body(NEUTRAL, FIGHTER, END)
    plan, S = steps()
    lands = [(side, land) for side, _, land in plan if land > 0]
    G, frames = [], []
    for t in range(END + 1):
        at, _, f = spot(S[t])
        head = np.degrees(np.arctan2(f[0], -f[1])) * smooth((t - WALK + 4) / 16) * (1 - smooth((t - STAND + 26) / 30))
        head += -9 * (1 - smooth((t - WALK) / 18))  # turned a little to the opponent while touching
        g = turn(-head)
        g[0, 3], g[2, 3] = at
        G.append(g)
    walking = np.array([smooth((t - WALK) / 12) * (1 - smooth((t - 100) / 16)) for t in range(END + 1)])
    drop = np.array([sum(-0.15 * np.exp(-(((t - l - 2) / 3.6) ** 2)) for _, l in lands) for t in range(END + 1)])
    # which foot is forward, as a slow swing between +1 (right) and -1
    marks = [(0, 0.0)] + [(l, float(s)) for s, l in lands] + [(END, lands[-1][0] * 1.0)]
    sway = np.array([np.interp(t, [m[0] for m in marks], [m[1] for m in marks]) for t in range(END + 1)])
    k = np.exp(-((np.arange(-8, 9) / 3.5) ** 2))
    sway = np.convolve(np.pad(sway, 8, mode="edge"), k / k.sum(), "valid")
    tips = {"Right Arm": [], "Left Arm": []}
    hip_y = []
    for t in range(END + 1):
        g, w = G[t], walking[t]
        breath = 0.03 * np.sin(t * 0.075) + 0.012 * np.sin(t * 0.19)
        yaw = tr["yaw"][t] + w * 8 * sway[t]
        up = tr["up"][t] + np.array([0.035 * sway[t] * w, 0, 0])
        local = flow.torso(yaw, up, tr["pos"][t] + np.array([0.05 * sway[t] * w, drop[t] + breath, 0]))
        torso = g @ local
        hip_y.append((torso @ np.array([0, -1, 0, 1]))[1])
        face, chin = tr["face"][t]
        h = g[:3, :3] @ turn(face)[:3, :3]
        c = np.radians(-chin)
        h = h @ np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]])
        head = np.eye(4)
        head[:3, :3] = h
        head[:3, 3] = (torso @ np.array([0, 1, 0, 1]))[:3] + h @ np.array([0, 0.5, 0])
        for part, key, side in (("Right Arm", "R", 1), ("Left Arm", "L", -1)):
            p = np.array(hands[key][t], float)
            p = p + np.array([0, 0.12 * abs(sway[t]), 0.62 * sway[t] * side]) * w  # each arm swings against its own leg
            tip = (g @ np.array([*(p + np.array([0, drop[t] + breath, 0])), 1]))[:3]
            tips[part].append((tip, (torso @ np.array([*tr[key + "E"][t], 1]))[:3]))
        frames.append({"Torso": torso, "Head": head})
    for part, pairs in tips.items():
        for i, m in enumerate(PL.carry(part, pairs)):
            frames[i][part] = m
    L, plan = legs(G, hip_y)
    for i in range(END + 1):
        frames[i]["Right Leg"], frames[i]["Left Leg"] = L[1][i], L[-1][i]
    return frames, plan


OPPONENT = [
    dict(at=25, s=1.3, pose=dict(yaw=5, up=(0, 1, 0.07), pos=(0, -0.03, 0.12), face=(0, 0))),
    dict(at=48, s=2.2, pose=dict(yaw=0, up=(0, 1, 0), pos=(0, 0, 0), face=(0, 34), R=(0.35, 0.15, -1.15), L=(-1.5, -1.1, -0.4))),
    dict(at=94, s=0.8, pose=dict(yaw=28, up=(0, 1, 0.09), pos=(0, -0.15, 0.05), face=(60, -8), R=(1.9, 0.2, -1.1), L=(-2.0, -0.1, -0.5))),
    dict(at=108, s=0.9, pose=dict(yaw=-34, face=(-70, -20), R=(1.9, 0.5, -0.6), L=(-1.7, 0.6, -1.2))),
    dict(at=124, s=1.0, pose=dict(yaw=0, up=(0, 1, -0.16), pos=(0, -0.5, 0), face=(0, 10), R=(0.9, 1.7, -0.95), L=(-0.9, 1.85, -0.8))),
]


def opponent():
    tr, T, hands = body(NEUTRAL, OPPONENT, END)
    frames, tips = [], {p: [] for p in ("Right Arm", "Left Arm", "Right Leg", "Left Leg")}
    g0, up0 = 150.0, 27.0  # thrown to about 27 studs, then falls and lies there
    v = np.sqrt(2 * g0 * up0)
    land = 2 * v / g0 * 60
    for t in range(END + 1):
        f = t - BLOOM
        if f < 0:
            G = np.eye(4)
            local = flow.torso(tr["yaw"][t], tr["up"][t], tr["pos"][t])
            R_, L_, face = np.array(hands["R"][t]), np.array(hands["L"][t]), tr["face"][t]
            feet = (np.array([0.55, -3, 0.4]), np.array([-0.55, -3, 0.2]))
        else:
            s = min(f, land) / 60
            y = v * s - g0 * s * s / 2
            done = f >= land
            spin = -92 if done else -92 + (-360) * (1 - smooth(min(f / land, 1) ** 0.75)) + 360 * 0
            spin = -92 - 360 * (1 - smooth(min(f / land, 1) ** 0.8)) if not done else -92
            a = np.radians(spin + 92 - 92)
            settle = -2.5 * smooth(min(f / land, 1) ** 3)
            bounce = 0.7 * abs(np.sin((f - land) * 0.2)) * np.exp(-(f - land) / 9) if done else 0
            G = np.eye(4)
            G[:3, :3] = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
            G[:3, 3] = (3.2 * min(f / land, 1), y + settle + bounce, 5.5 * min(f / land, 1))
            local = flow.torso(0, (0, 1, 0.1), (0, 0, 0))
            limp = smooth(min(f / land, 1))
            wave = np.sin(f * 0.23)
            R_ = np.array([1.9 + 0.5 * limp, 1.5 - 1.2 * limp + 0.25 * wave * (1 - limp), 0.2])
            L_ = np.array([-2.0 - 0.3 * limp, 1.2 - 1.6 * limp - 0.25 * wave * (1 - limp), 0.25])
            face = (12 * limp, -16)
            feet = (np.array([0.75, -2.85, -0.5 + 0.5 * limp]), np.array([-0.85, -2.9, 0.25 - 0.1 * limp]))
        torso = G @ local
        fy, chin = face
        c = np.radians(-chin)
        h = G[:3, :3] @ turn(fy)[:3, :3] @ np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]])
        head = np.eye(4)
        head[:3, :3], head[:3, 3] = h, (torso @ np.array([0, 1, 0, 1]))[:3] + h @ np.array([0, 0.5, 0])
        at = lambda p, M=G: (M @ np.array([*p, 1]))[:3]  # noqa: E731
        tips["Right Arm"].append((at(R_), (torso @ np.array([*SR, 1]))[:3]))
        tips["Left Arm"].append((at(L_), (torso @ np.array([*SL, 1]))[:3]))
        tips["Right Leg"].append((at(feet[0]), (torso @ np.array([0.5, -0.8, -0.12, 1]))[:3]))
        tips["Left Leg"].append((at(feet[1]), (torso @ np.array([-0.5, -0.8, -0.12, 1]))[:3]))
        frames.append({"Torso": torso, "Head": head})
    for part, pairs in tips.items():
        for i, m in enumerate(PL.carry(part, pairs)):
            frames[i][part] = m
    return frames


def make():
    a, _ = fighter()
    return joints(a, "fighter"), joints(opponent(), "opponent")


if __name__ == "__main__":
    frames, plan = fighter()
    print("steps (side, along, lands):", [(s, round(float(a), 1), l) for s, a, l in plan])
    worst, slide, gap, last = 0, 0, 0, {}
    for t, w in enumerate(frames):
        for p, side in (("Right Leg", 1), ("Left Leg", -1)):
            m = w[p]
            top, sole = (m @ [0, 1, 0, 1])[:3], (m @ [0, -1, 0, 1])[:3]
            f = -m[:3, 2]
            f[1] = 0
            ahead = (sole - top) @ (f / np.linalg.norm(f))
            worst = max(worst, ahead)
            if sole[1] < -2.97 and p in last and last[p][1] < -2.97:
                slide = max(slide, np.linalg.norm((sole - last[p])[[0, 2]]))
            last[p] = sole
            q = (np.linalg.inv(w["Torso"]) @ [*top, 1])[:3]
            gap = max(gap, np.linalg.norm(np.maximum(np.abs(q) - [1, 1, 0.5], 0)))
    print("foot ahead of knee at most %.2f | planted foot slides at most %.3f a frame | leg top from torso at most %.2f" % (worst, slide, gap))
