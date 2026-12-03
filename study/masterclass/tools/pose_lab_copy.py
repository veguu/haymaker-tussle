"""Poses an R6 clip the way a body is dragged into place, and bakes it at 60 fps in the study's clip format.

A key is (frame, pose). Space is Roblox's: x right, y up from the HumanoidRootPart, the fighter faces -z; the floor is y -3.
  yaw   degrees the torso turns (+ = its right shoulder comes forward)
  up    where the top of the torso points (its lean), any length
  pos   the torso's middle
  R, L  where each fist is          RF, LF  where each foot's sole is
  RE, LE  where each elbow is, from the middle of the torso (SHOULDER_R / SHOULDER_L = the arm is straight)
  face  degrees the head turns, and how far the chin is down
Values between keys follow a smooth curve that never overshoots. "snap" keys are passed at full speed.

Smoothness (the owner, 2026-12-02: "the animation isnt really smooth"): the first clip stopped at every pose, with all its
parts arriving together. So each field has its own clock: "late" moves a key later for the parts that follow (frames, per
field), and everything away from the hit is rounded off so no pose is a stop.
"""

import json
import sys

import numpy as np

import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","gold","tools"))
import r6_clips as R  # noqa: E402

FIELDS = {"yaw": 1, "up": 3, "pos": 3, "R": 3, "L": 3, "RE": 3, "LE": 3, "RF": 3, "LF": 3, "face": 2}
SHOULDER_R, SHOULDER_L = (1.4, 0.6, 0), (-1.4, 0.6, 0)
DOWN = np.array([0, -1.0, 0])


def curve(times, values, t, fast):
    """Monotone cubic (Fritsch-Carlson); at a `fast` key the speed runs straight on instead of easing."""
    n = len(times)
    h = np.diff(times)
    d = np.diff(values) / h
    m = np.zeros(n)
    m[0], m[-1] = 0, 0
    for i in range(1, n - 1):
        if fast[i]:
            m[i] = d[i - 1] if abs(d[i - 1]) > abs(d[i]) else d[i]
        elif d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = int(np.clip(np.searchsorted(times, t, side="right") - 1, 0, n - 2))
    s = (t - times[i]) / h[i]
    return (
        (2 * s**3 - 3 * s**2 + 1) * values[i]
        + (s**3 - 2 * s**2 + s) * h[i] * m[i]
        + (-2 * s**3 + 3 * s**2) * values[i + 1]
        + (s**3 - s**2) * h[i] * m[i + 1]
    )


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def swing(a, b):
    """The shortest turn that takes direction a to direction b."""
    v, c = np.cross(a, b), float(np.dot(a, b))
    if c < -0.9999:
        return np.diag([1.0, -1.0, -1.0])
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def place(turn, at):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = turn, at
    return m


def world(p):
    yaw = np.radians(p["yaw"][0])
    up = unit(p["up"])
    back = np.array([np.sin(yaw), 0, np.cos(yaw)])
    back = unit(back - up * np.dot(back, up))
    torso = place(np.column_stack([np.cross(up, back), up, back]), p["pos"])
    at = lambda *v: (torso @ np.array([*v, 1.0]))[:3]  # noqa: E731
    turn, chin = np.radians(p["face"])
    ry = np.array([[np.cos(turn), 0, np.sin(turn)], [0, 1, 0], [-np.sin(turn), 0, np.cos(turn)]])
    rx = np.array([[1, 0, 0], [0, np.cos(-chin), -np.sin(-chin)], [0, np.sin(-chin), np.cos(-chin)]])
    head = ry @ rx
    tips = {  # each limb as where its end is, and the point its other end comes from
        "Right Arm": (p["R"], at(*p["RE"])),
        "Left Arm": (p["L"], at(*p["LE"])),
        "Right Leg": (p["RF"], at(0.5, -0.8, 0)),
        "Left Leg": (p["LF"], at(-0.5, -0.8, 0)),
    }
    return {"Torso": torso, "Head": place(head, at(0, 1, 0) + head @ np.array([0, 0.5, 0]))}, tips


STANCE = R.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","gold","anim","stance.json"))[0][0].pose(0)


def stance():
    """The game's own boxing stance as a key, so clips start and end in it."""
    torso = STANCE["Torso"]
    end = lambda part, y: (STANCE[part] @ np.array([0, y, 0, 1.0]))[:3]  # noqa: E731
    local = lambda v: (np.linalg.inv(torso) @ np.array([*v, 1.0]))[:3]  # noqa: E731
    head = STANCE["Head"]
    return dict(
        yaw=np.degrees(np.arctan2(torso[0, 2], torso[2, 2])), up=torso[:3, 1], pos=torso[:3, 3],
        R=end("Right Arm", -1), L=end("Left Arm", -1), RE=local(end("Right Arm", 1)), LE=local(end("Left Arm", 1)),
        RF=end("Right Leg", -1), LF=end("Left Leg", -1),
        face=(np.degrees(np.arctan2(head[0, 2], head[2, 2])), np.degrees(np.arctan2(head[1, 2], head[1, 1]))),
    )


def about(axis, angle):
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def carry(part, tips):
    """A limb through time, turning only as far as its direction does. Working its turn out afresh on every frame made the
    arms spin round their own length (the owner: "the arm spins"). What is left over at the end is undone bit by bit."""
    ways = [unit(tip - top) for tip, top in tips]
    turns = [swing(STANCE[part][:3, :3] @ DOWN, ways[0]) @ STANCE[part][:3, :3]]
    for a, b in zip(ways, ways[1:]):
        turns.append(swing(a, b) @ turns[-1])
    home = swing(STANCE[part][:3, :3] @ DOWN, ways[-1]) @ STANCE[part][:3, :3]
    off = home @ turns[-1].T
    left = np.arctan2(np.array([off[2, 1] - off[1, 2], off[0, 2] - off[2, 0], off[1, 0] - off[0, 1]]) @ ways[-1], np.trace(off) - 1)
    moved = np.cumsum([0] + [np.arccos(np.clip(a @ b, -1, 1)) + 0.1 for a, b in zip(ways, ways[1:])])
    share = moved / moved[-1]
    return [place(about(w, left * s) @ t, tip - w) for w, t, s, (tip, _) in zip(ways, turns, share, tips)]


def settle(frames, ease=14):
    """Ends exactly on the game's stance: what the fields can't express fades in over the last and first frames."""
    n = len(frames) - 1
    for part in R.SIZES:
        for at, near in ((0, range(0, ease)), (n, range(n - ease, n + 1))):
            fix = np.linalg.inv(frames[at][part]) @ STANCE[part]
            if np.abs(fix - np.eye(4)).max() < 1e-6:
                continue
            q, home = R.to_quat(fix[:3, :3]), fix[:3, 3].copy()
            changed = {}
            for f in near:
                k = 1 - abs(f - at) / ease
                k = k * k * (3 - 2 * k)
                changed[f] = frames[f][part] @ R.to_matrix(R.slerp(np.array([1.0, 0, 0, 0]), q, k), home * k)
            for f, m in changed.items():
                frames[f][part] = m


def soften(track, hit, width):
    """Rounds a curve off with a moving bell `width` frames wide, narrowing to nothing at the hit, so the strike stays sharp."""
    n = len(track)
    out = track.copy()
    frames = np.arange(n)
    for f in range(n):
        w = width * min(1.0, abs(f - hit) / 10.0) if hit is not None else width
        if w < 0.3:
            continue
        bell = np.exp(-0.5 * ((frames - f) / w) ** 2)
        reach = min(f, n - 1 - f)  # keep the first and last pose exactly
        bell[np.abs(frames - f) > reach] = 0
        out[f] = (bell[:, None] * track).sum(0) / bell.sum()
    return out


def bake(name, keys, hit=None, smooth=2.0):
    full, last = [], {}
    for _, pose in keys:  # a key only says what changes
        last = {**last, **{f: np.atleast_1d(np.array(v, float)) for f, v in pose.items() if f not in ("snap", "late")}}
        full.append(last)
    end = int(keys[-1][0])
    tracks = {}
    for f, n in FIELDS.items():
        # only the keys that set this field, each at its own time
        own = [i for i, (_, pose) in enumerate(keys) if f in pose or i in (0, len(keys) - 1)]
        times = np.array([keys[i][0] + keys[i][1].get("late", {}).get(f, 0) for i in own], float)
        fast = [keys[i][1].get("snap", False) for i in own]
        values = np.array([full[i][f] for i in own])
        track = np.array([[curve(times, values[:, c], min(t, times[-1]), fast) for c in range(n)] for t in range(end + 1)])
        tracks[f] = soften(track, hit, smooth)
    bodies, limbs = zip(*[world({f: track[frame] for f, track in tracks.items()}) for frame in range(end + 1)])
    frames = [dict(b) for b in bodies]
    for part in limbs[0]:
        for f, m in enumerate(carry(part, [tips[part] for tips in limbs])):
            frames[f][part] = m
    settle(frames)
    out = []
    for frame, w in enumerate(frames):
        poses = {}
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            t = np.linalg.inv(base @ c0) @ w[part] @ c1
            poses[part] = {"cf": [*t[:3, 3].tolist(), *t[:3, :3].flatten().tolist()], "style": "Linear", "dir": "In"}
        out.append({"t": frame / 60, "poses": poses, "name": "Keyframe"})
    return {"id": name, "name": name, "loop": False, "keys": out}


def save(path, *clips):
    json.dump(list(clips), open(path, "w"))
