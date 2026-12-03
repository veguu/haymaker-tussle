"""How smoothly a clip moves. Prints each part's speed over time and counts the stops between one pose and the next.
python gold/anim/smooth.py <clips.json> <id> [...]"""

import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

BARS = " .:-=+*#%@"


def speeds(clip):
    n = int(round(clip.length * 60)) + 1
    poses = [clip.pose(i / 60) for i in range(n)]
    out = {}
    for part, size in R.SIZES.items():
        corners = np.array([[x * size[0] / 2, y * size[1] / 2, z * size[2] / 2, 1] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]).T
        at = np.array([(q[part] @ corners)[:3] for q in poses])
        out[part] = np.linalg.norm(np.diff(at, axis=0), axis=1).mean(axis=1) * 60
    return out


def kinks(clip):
    """Frames where a hand, foot or the head turns more than 50 degrees in one frame while really moving."""
    n = int(round(clip.length * 60)) + 1
    poses = [clip.pose(i / 60) for i in range(n)]
    found = {}
    for part in R.SIZES:
        tip = R.TIP.get(part, np.array([0, 0, 0, 1.0]))
        step = np.diff(np.array([(q[part] @ tip)[:3] for q in poses]), axis=0)
        size = np.linalg.norm(step, axis=1)
        for i in range(1, len(step)):
            if min(size[i], size[i - 1]) * 60 > 4:
                turn = np.degrees(np.arccos(np.clip(step[i] @ step[i - 1] / (size[i] * size[i - 1]), -1, 1)))
                if turn > 50:
                    found.setdefault(part, []).append(i)
    return found


def spins(clip):
    """The most each limb rolls round its own length in one frame. Good clips stay under about 17 degrees."""
    n = int(round(clip.length * 60)) + 1
    poses = [clip.pose(i / 60) for i in range(n)]
    out = {}
    for part in R.TIP:
        worst = (0, 0)
        for i, (a, b) in enumerate(zip(poses, poses[1:])):
            turn = b[part][:3, :3] @ a[part][:3, :3].T
            axis = np.array([turn[2, 1] - turn[1, 2], turn[0, 2] - turn[2, 0], turn[1, 0] - turn[0, 1]]) / 2
            size = np.linalg.norm(axis)
            if size > 1e-9:
                along = a[part][:3, 1] + b[part][:3, 1]
                roll = np.degrees(np.arctan2(size, (np.trace(turn) - 1) / 2)) * abs(axis / size @ along / np.linalg.norm(along))
                worst = max(worst, (round(float(roll)), i))
        out[part] = f"{worst[0]} at {worst[1]}"
    return out


def through(clip):
    """Frames where an arm is inside the torso, past where the two normally meet at the shoulder."""
    n = int(round(clip.length * 60)) + 1
    grid = np.array([[x, y, z, 1] for x in (-0.35, 0, 0.35) for y in (-0.8, -0.4, 0, 0.3) for z in (-0.35, 0, 0.35)]).T
    found = {}
    for i in range(n):
        q = clip.pose(i / 60)
        for part in ("Right Arm", "Left Arm"):
            at = (np.linalg.inv(q["Torso"]) @ q[part] @ grid)[:3]
            inside = (np.abs(at[0]) < 0.85) & (np.abs(at[1]) < 0.85) & (np.abs(at[2]) < 0.4)
            if inside.sum() > 2:
                found.setdefault(part, []).append(i)
    return {part: " ".join(str(i) for i in f) for part, f in found.items()}


def report(clip):
    v = speeds(clip)
    total = sum(v.values()) / len(v)
    print(f"\n{clip.name} {clip.length:.2f} s")
    for part, speed in v.items():
        print(f"  {part:10s}", "".join(BARS[int(min(9, np.sqrt(s / 60) * 9))] for s in speed))
    # a stop: the whole body slows to under half of the slower peak on either side, then speeds up again
    stops = []
    for i in range(1, len(total) - 1):
        if total[i] <= total[i - 1] and total[i] < total[i + 1]:
            left, right = total[:i].max(initial=0), total[i + 1 :].max(initial=0)
            near = min(total[max(0, i - 12) : i].max(), total[i + 1 : i + 13].max())
            if near > 3 and total[i] < 0.5 * near:
                stops.append(i)
    together = np.mean([np.std([np.argmax(s[a:b]) for s in v.values()]) for a, b in zip([0, *stops], [*stops, len(total)]) if b - a > 3])
    jerk = np.abs(np.diff(total, 2)).mean()
    print(f"  stops between poses: {len(stops)} at {stops};  parts peak {together:.1f} frames apart;  roughness {jerk:.2f}")
    print("  kinks:", kinks(clip) or "none", "  most spin in a frame:", spins(clip))
    print("  arm through the body:", through(clip) or "never")


if __name__ == "__main__":
    clips = R.load(sys.argv[1])[0]
    for clip_id in sys.argv[2:]:
        report(next(c for c in clips if c.id == clip_id))
