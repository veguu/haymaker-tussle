"""R6 clip maths shared by the study tools: sample a dumped animation and place the six body parts.

Data comes from dump_anims.luau. Joint offsets are Roblox's standard R6 Motor6D C0 / C1. Space is Roblox's: X right,
Y up, the character faces -Z. The HumanoidRootPart sits at the origin, 3 studs above the floor.
"""

import gzip
import hashlib
import json

import numpy as np

SIZES = {
    "Torso": (2, 2, 1),
    "Head": (1.2, 1.2, 1.2),
    "Right Arm": (1, 2, 1),
    "Left Arm": (1, 2, 1),
    "Right Leg": (1, 2, 1),
    "Left Leg": (1, 2, 1),
}


def cf(x, y, z, *r):
    m = np.eye(4)
    m[:3, :3] = np.array(r, float).reshape(3, 3)
    m[:3, 3] = (x, y, z)
    return m


SPIN = (-1, 0, 0, 0, 0, 1, 0, 1, 0)
RIGHT = (0, 0, 1, 0, 1, 0, -1, 0, 0)
LEFT = (0, 0, -1, 0, 1, 0, 1, 0, 0)
JOINTS = {
    "Torso": (None, cf(0, 0, 0, *SPIN), cf(0, 0, 0, *SPIN)),
    "Head": ("Torso", cf(0, 1, 0, *SPIN), cf(0, -0.5, 0, *SPIN)),
    "Right Arm": ("Torso", cf(1, 0.5, 0, *RIGHT), cf(-0.5, 0.5, 0, *RIGHT)),
    "Left Arm": ("Torso", cf(-1, 0.5, 0, *LEFT), cf(0.5, 0.5, 0, *LEFT)),
    "Right Leg": ("Torso", cf(1, -1, 0, *RIGHT), cf(0.5, 1, 0, *RIGHT)),
    "Left Leg": ("Torso", cf(-1, -1, 0, *LEFT), cf(-0.5, 1, 0, *LEFT)),
}
INVERSE = {part: np.linalg.inv(c1) for part, (_, _, c1) in JOINTS.items()}


def to_quat(m):
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2
        q = [s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(m)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-9)) * 2
        q = [0.0] * 4
        q[0] = (m[k, j] - m[j, k]) / s
        q[1 + i] = s / 4
        q[1 + j] = (m[j, i] + m[i, j]) / s
        q[1 + k] = (m[k, i] + m[i, k]) / s
    q = np.array(q)
    return q / np.linalg.norm(q)


def to_matrix(q, p):
    w, x, y, z = q
    m = np.eye(4)
    m[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    m[:3, 3] = p
    return m


def slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + (b - a) * t
        return q / np.linalg.norm(q)
    angle = np.arccos(d)
    return (np.sin((1 - t) * angle) * a + np.sin(t * angle) * b) / np.sin(angle)


def ease(t, style, direction):
    """Linear, Constant and legacy Cubic: all these clips use. Legacy Cubic runs the other way round from TweenService."""
    if style == "Constant":
        return 0.0
    if style == "Cubic":
        if direction == "In":
            return 1 - (1 - t) ** 3
        if direction == "Out":
            return t**3
        return 4 * t**3 if t < 0.5 else 1 - (2 - 2 * t) ** 3 / 2
    return t


class Clip:
    def __init__(self, data):
        self.id = data["id"]
        self.name = data["name"]
        self.uploaded = (data.get("uploaded") or "")[:10]
        self.priority = data.get("priority")
        self.loop = data.get("loop")
        self.keys = data["keys"]
        self.length = self.keys[-1]["t"] if self.keys else 0.0
        self.tracks = {}
        self.parts = set()
        for key in self.keys:
            for part, pose in key["poses"].items():
                self.parts.add(part)
                c = pose["cf"]
                m = np.array(c[3:]).reshape(3, 3)
                track = self.tracks.setdefault(part, [])
                track.append((key["t"], np.array(c[:3]), to_quat(m), pose["style"], pose["dir"]))
        self.r6 = bool(self.parts & {"Left Arm", "Right Arm", "Torso"})
        text = json.dumps([[k["t"], {p: k["poses"][p]["cf"] for p in sorted(k["poses"])}] for k in self.keys])
        self.hash = hashlib.sha1(text.encode()).hexdigest()

    def transform(self, part, t):
        track = self.tracks.get(part)
        if not track:
            return np.eye(4)
        if t <= track[0][0]:
            return to_matrix(track[0][2], track[0][1])
        for a, b in zip(track, track[1:]):
            if a[0] <= t < b[0]:
                k = ease((t - a[0]) / (b[0] - a[0]), a[3], a[4])
                return to_matrix(slerp(a[2], b[2], k), a[1] + (b[1] - a[1]) * k)
        return to_matrix(track[-1][2], track[-1][1])

    def pose(self, t):
        world = {}
        for part, (parent, c0, _) in JOINTS.items():
            base = world[parent] if parent else np.eye(4)
            world[part] = base @ c0 @ self.transform(part, t) @ INVERSE[part]
        return world


def load(path):
    """Every clip, plus the same list with exact copies removed (each keeps its copies' ids)."""
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as file:
        clips = [Clip(d) for d in json.load(file)]
    seen = {}
    for clip in clips:
        first = seen.setdefault(clip.hash, clip)
        if first is clip:
            clip.copies = []
        else:
            first.copies.append(clip.id)
    return clips, list(seen.values())


TIP = {
    "Right Arm": np.array([0, -1, 0, 1.0]),
    "Left Arm": np.array([0, -1, 0, 1.0]),
    "Right Leg": np.array([0, -1, 0, 1.0]),
    "Left Leg": np.array([0, -1, 0, 1.0]),
}


def measure(clip, fps=60):
    """Timing of the main strike: the limb that moves FORWARD fastest (the arm pulling back is often faster still)."""
    count = max(int(round(clip.length * fps)), 1) + 1
    times = [min(i / fps, clip.length) for i in range(count)]
    poses = [clip.pose(t) for t in times]
    torso = [p["Torso"] for p in poses]
    yaw = np.degrees(np.unwrap([np.arctan2(m[0, 2], m[2, 2]) for m in torso]))
    lean = np.degrees(np.arccos(np.clip([m[1, 1] for m in torso], -1, 1)))
    best = None
    for limb, tip in TIP.items():
        path = np.array([(p[limb] @ tip)[:3] for p in poses])
        forward = -np.diff(path[:, 2]) * fps  # the character faces -Z
        i = int(np.argmax(forward))
        if best is None or forward[i] > best["speed"]:
            best = {"limb": limb, "speed": float(forward[i]), "from": i + 1, "path": path}
    path, i = best["path"], best["from"]
    while i + 1 < count and path[i + 1, 2] < path[i, 2] - 0.05:  # follow it out until it stops gaining reach
        i += 1
    step = np.linalg.norm(np.diff(path, axis=0), axis=1) * fps
    settle = i
    while settle < count - 1 and step[settle] > 8:  # follow-through
        settle += 1
    held = settle
    while held < count - 1 and step[held] <= 8:  # the pose the player reads
        held += 1
    return {
        "limb": best["limb"] if best["speed"] > 8 else "-",
        "contact": times[i],
        "hold": times[held] - times[settle],
        "speed": best["speed"],
        "twist": float(yaw.max() - yaw.min()),
        "lean": float(lean.max()),
    }
