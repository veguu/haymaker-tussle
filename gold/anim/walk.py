"""The Boxer's basic punches with stepping feet under them (Core/Legs, the game's own maths), for filming.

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



def flat(m):
    return [*m[:3, 3].tolist(), *m[:3, :3].flatten().tolist()]


def walk(clip, forward, punches, name, folder):
    c, keys, gaps = R.Clip(clip), [], []
    poses = [c.pose(min(i / 60, c.length)) for i in range(len(forward))]
    job = dict(torso=[flat(p["Torso"]) for p in poses], forward=forward, punches=punches)
    json.dump(job, open(folder + "/job.json", "w"))
    run = ["lune", "run", "gold/anim/legs_run.luau", "walk", folder + "/job.json", folder + "/legs.json"]
    print(subprocess.run(run, capture_output=True, text=True, check=True).stdout.strip())
    for i, (w, legs) in enumerate(zip(poses, json.load(open(folder + "/legs.json")))):
        seen = PL.place(np.array(legs[2][3:]).reshape(3, 3), legs[2][:3]) @ np.linalg.inv(w["Torso"])
        for part in w:  # the body where it is seen
            w[part] = seen @ w[part]
        for part, v in zip(("Right Leg", "Left Leg"), legs):
            w[part] = PL.place(np.array(v[3:]).reshape(3, 3), v[:3])
            top = np.linalg.inv(w["Torso"]) @ w[part] @ [0, 1, 0, 1]
            gaps.append(np.linalg.norm(np.maximum(np.abs(top[:3]) - [1, 1, 0.5], 0)))  # from the torso's surface
        out = {}
        for part, (parent, c0, c1) in R.JOINTS.items():
            base = w[parent] if parent else np.eye(4)
            out[part] = {"cf": flat(np.linalg.inv(base @ c0) @ w[part] @ c1), "style": "Linear", "dir": "In"}
        keys.append({"t": i / 60, "poses": out, "name": "Keyframe"})
    print(f"top of the leg from the torso: up to {max(gaps):.2f} studs (frame {int(np.argmax(gaps)) // 2}), middle {np.median(gaps):.2f}")
    return {"id": name, "name": name, "loop": False, "keys": keys}


if __name__ == "__main__":
    folder = sys.argv[1]
    s = m1.string(m1.make(), [m1.GAP] * 3)
    forward, at = [], 0.0
    for i in range(len(s["keys"])):  # the game's own travel: 26 studs/s at whoever is in front, 3.5 studs a punch in a chain
        n = min(i // 19, 3)
        frame = i - 19 * n
        at += min(26 / 60, max((3.5 if n else 0.8) - (max(frame - 1, 0) * 26 / 60), 0)) if frame >= 1 else 0
        forward.append(at)
    json.dump([walk(s, forward, [0, 19, 38, 57], "Walk", folder)], open(folder + "/m1_walk.json", "w"))
    json.dump(forward, open(folder + "/fwd.json", "w"))
