"""Takes out the turning nobody meant (the owner, 2026-12-03: "i noticed a few easing problems, like rotating limbs").

A limb between two keys takes the shortest turn, which also rolls it about its own length; and a head keyed on a chest that is eased
differently twitches. Given a baked clip (a list of frames, 6 parts x 12 numbers), `clean` gives it back with each limb only SWINGING
between its poses, any roll left over spread evenly over the whole clip, and the head turning smoothly in the world. The first and last
frames stay exactly as they were, and so does where every limb points."""

import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

PARTS = ["Torso", "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg"]


def world(frame):
    out = {}
    for i, part in enumerate(PARTS):
        m, v = np.eye(4), frame[i * 12 : i * 12 + 12]
        m[:3, 3], m[:3, :3] = v[:3], np.array(v[3:]).reshape(3, 3)
        parent, c0, c1 = R.JOINTS[part]
        out[part] = (out[parent] if parent else np.eye(4)) @ c0 @ m @ np.linalg.inv(c1)
    return out


def about(axis, angle):
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def swung(a, b):
    """The turn that takes direction a to b and nothing more."""
    axis, dot = np.cross(a, b), float(np.clip(a @ b, -1, 1))
    size = np.linalg.norm(axis)
    return np.eye(3) if size < 1e-7 else about(axis / size, np.arctan2(size, dot))


def unrolled(turns):
    """The same directions, with only the roll that gets it from the first frame's to the last's."""
    plain = [turns[0]]
    for a, b in zip(turns, turns[1:]):
        plain.append(swung(a[:, 1], b[:, 1]) @ plain[-1])
    roll = []
    for p, t in zip(plain, turns):
        d = t @ p.T
        roll.append(np.arctan2(np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]) @ t[:, 1], np.trace(d) - 1))
    left = (np.unwrap(roll)[-1] + np.pi) % (2 * np.pi) - np.pi
    n = len(turns) - 1
    return [about(p[:, 1], left * u * u * (3 - 2 * u)) @ p for p, u in zip(plain, np.arange(n + 1) / n)]


def steadied(turns, width=3.0):
    """Smoothed in the world, with both ends kept."""
    q = [R.to_quat(t) for t in turns]
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    q, n, out = np.array(q), len(q), []
    for i in range(n):
        j = np.arange(n)
        w = np.exp(-0.5 * ((j - i) / max(min(width, i / 2, (n - 1 - i) / 2), 1e-3)) ** 2)
        m = (w[:, None] * q).sum(0)
        out.append(R.to_matrix(m / np.linalg.norm(m), np.zeros(3))[:3, :3])
    return out


def clean(frames):
    poses = [world(f) for f in frames]
    chest = [p["Torso"] for p in poses]
    for part in PARTS[2:]:
        on_chest = "Arm" in part  # an arm hangs on the chest; a leg stands on, or is kicked from, the ground
        base = [np.linalg.inv(c)[:3, :3] if on_chest else np.eye(3) for c in chest]
        for p, b, t in zip(poses, base, unrolled([b @ p[part][:3, :3] for b, p in zip(base, poses)])):
            p[part][:3, :3] = b.T @ t
    for p, t in zip(poses, steadied([p["Head"][:3, :3] for p in poses])):
        p["Head"][:3, :3] = t
    out = []
    for frame, p in zip(frames, poses):
        row = []
        for i, part in enumerate(PARTS):
            parent, c0, c1 = R.JOINTS[part]
            m = np.linalg.inv((p[parent] if parent else np.eye(4)) @ c0) @ p[part] @ c1
            if part == "Head":
                m[:3, 3] = frame[i * 12 : i * 12 + 3]  # on its neck
            row += [round(float(v), 4) for v in (*m[:3, 3], *m[:3, :3].flatten())]
        out.append(row)
    out[0], out[-1] = list(frames[0]), list(frames[-1])
    return out
