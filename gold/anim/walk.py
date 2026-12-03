"""The Boxer's basic punches with stepping feet (foot_steps.luau) under them, for filming.

python gold/anim/walk.py <folder>      writes m1_walk.json and fwd.json (his travel per frame) there

The legs follow the owner's rule (2026-12-03): the top of an R6 leg is the KNEE. The whole leg moves forward and the foot
bends back behind it, so he stands on his toes and never on his heels. Checked by knees.py."""

import json
import subprocess
import sys

import numpy as np

sys.path[:0] = ["gold/anim", "gold/tools"]
import m1  # noqa: E402
import pose_lab as PL  # noqa: E402
import r6_clips as R  # noqa: E402

BEND = 0.3  # studs the foot stays behind the knee while he stands on it
LIFTED = 0.55  # and this much more in the middle of a step
REACH = 0.9  # how far in front of the middle of the torso a knee may go


def softmax(a, b, k=0.15):
    return (a + b + np.sqrt((a - b) ** 2 + k * k)) / 2


def leg(torso, side, x, z, up, step):
    """One leg. x, z: the middle of the foot when flat; up: its height; step: 0 planted, 1 the middle of a step."""
    yaw = np.arctan2(torso[0, 2], torso[2, 2])
    turn = np.clip(yaw * 0.3, -0.45, 0.45)  # the toes turn a little with the hips
    way = np.array([-np.sin(turn), 0, -np.cos(turn)])
    hip = (torso @ [0.5 * side, -1, 0, 1])[:3]
    middle = (torso @ [0, -1, 0, 1])[:3]
    foot = np.array([x, -3 + up, z])
    f = np.dot(foot - middle, way)  # everything along the way the toes point, from under the torso
    home = np.dot(hip - middle, way) * 0.5
    knee = min(softmax(f + BEND + LIFTED * step, home), softmax(f + 0.15, REACH))
    back = np.clip(knee - f, 0.12, 1.75)
    tilt = np.arcsin(back / 2)
    axis = np.array([way[0] * np.sin(tilt), np.cos(tilt), way[2] * np.sin(tilt)])  # up the leg
    toes = foot + way * 0.5  # the toes hold the floor, and the heel comes up as the leg bends
    front = np.cross(np.cross(axis, way), axis)
    front = PL.unit(front)
    sole = toes - front * 0.5
    right = np.cross(axis, -front)
    return PL.place(np.column_stack([right, axis, -front]), sole + axis)


def walk(clip, forward, punches, name, folder):
    json.dump(dict(forward=forward, punches=punches), open(folder + "/job.json", "w"))
    run = ["lune", "run", "gold/anim/foot_run.luau", folder + "/job.json", folder + "/feet.json"]
    print(subprocess.run(run, capture_output=True, text=True).stdout.strip())
    c, keys, gaps = R.Clip(clip), [], []
    for i, feet in enumerate(json.load(open(folder + "/feet.json"))):
        w = c.pose(min(i / 60, c.length))
        for part, side, (x, up, z, step) in (("Right Leg", 1, feet[:4]), ("Left Leg", -1, feet[4:])):
            w[part] = leg(w["Torso"], side, x, z, up, step)
            top = np.linalg.inv(w["Torso"]) @ w[part] @ [0, 1, 0, 1]
            gaps.append(np.linalg.norm(np.maximum(np.abs(top[:3]) - [1, 1, 0.5], 0)))  # from the torso's surface
        poses = {}
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            t = np.linalg.inv(base @ c0) @ w[part] @ c1
            poses[part] = {"cf": [*t[:3, 3].tolist(), *t[:3, :3].flatten().tolist()], "style": "Linear", "dir": "In"}
        keys.append({"t": i / 60, "poses": poses, "name": "Keyframe"})
    print(f"top of the leg from the torso: up to {max(gaps):.2f} studs (frame {int(np.argmax(gaps)) // 2}), middle {np.median(gaps):.2f}")
    return {"id": name, "name": name, "loop": False, "keys": keys}


if __name__ == "__main__":
    folder = sys.argv[1]
    s = m1.string(m1.make(), [m1.GAP] * 3)
    forward, at = [], 0.0
    for i in range(len(s["keys"])):  # the game's own travel: 20 studs/s toward the target, about 3.5 studs a punch
        n = min(i // 19, 3)
        frame = i - 19 * n
        at += (20 if n and 2 <= frame <= 12 else 12 if not n and 2 <= frame <= 6 else 0) / 60
        forward.append(at)
    json.dump([walk(s, forward, [[0, -1], [19, 1], [38, -1], [57, 1]], "Walk", folder)], open(folder + "/m1_walk.json", "w"))
    json.dump(forward, open(folder + "/fwd.json", "w"))
