"""Do a clip's legs keep time like the owner's animations? Run it on every new clip that moves its legs.

python gold/anim/leg_timing.py <clips.json> [name]      prints the bank's punches and walks, then yours

together     do both legs speed up at the same moment (the bank's punches: 0.96 of 1)
like torso   do they follow the torso's own curve (0.97), and lag: how many frames apart
still        share of frames a moving leg stands stock still; jerk: its biggest change of speed in a frame
Legs that take turns instead look "like a robot shifting between legs" (the owner, 2026-12-03)."""

import sys

import numpy as np

sys.path.insert(0, "gold/tools")
import r6_clips as R  # noqa: E402

BANK = "study/toolbox_anims/anims.json.gz"
HITS = ("punch", "m1", "attack", "slash", "hit", "swing", "slice")


def stats(clip):
    n = int(round(clip.length * 60)) + 1
    poses = [clip.pose(min(i / 60, clip.length)) for i in range(n)]
    if n < 10:
        return None
    torso = np.array([p["Torso"] for p in poses])
    turn = np.abs(np.diff(np.unwrap(np.arctan2(torso[:, 0, 2], torso[:, 2, 2])))) * 60
    speeds = []
    for leg in ("Right Leg", "Left Leg"):  # the foot and the knee, from the torso
        ends = np.array([np.concatenate([(p[leg] @ [0, y, 0, 1])[:3] - p["Torso"][:3, 3] for y in (-1, 1)]) for p in poses])
        speeds.append(np.linalg.norm(np.diff(ends, axis=0), axis=1) * 60)
    a, b = sorted(speeds, key=lambda s: -s.sum())
    if a.max() < 6:
        return None
    out = {
        "still": np.mean([np.mean(s < 0.06 * s.max()) for s in (a, b) if s.max() > 3]),
        "together": np.corrcoef(a, b)[0, 1] if b.max() > 3 else np.nan,
        "jerk": np.percentile(np.abs(np.diff(a)), 95) / a.max(),
    }
    if turn.max() > 3 and n > 13:

        def match(lag):
            x, y = turn[max(0, -lag) : n - 1 - max(0, lag)], a[max(0, lag) : n - 1 - max(0, -lag)]
            return np.corrcoef(x, y)[0, 1]

        out["lag"] = max(range(-6, 7), key=match)
        out["like torso"] = match(out["lag"])
    return out


def table(title, clips):
    rows = [s for s in map(stats, clips) if s]
    keys = ("together", "like torso", "lag", "still", "jerk")
    print(f"{title:28} {len(rows):3} clips  ", "  ".join(f"{k} {np.nanmedian([r.get(k, np.nan) for r in rows] or [np.nan]):.2f}" for k in keys))


if __name__ == "__main__":
    bank = [c for c in R.load(BANK)[1] if c.r6 and "Right Leg" in c.parts and c.length <= 1.3]
    table("the bank's punches", [c for c in bank if not c.loop and any(k in (c.name or "").lower() for k in HITS)])
    table("the bank's walks", [c for c in bank if c.loop and any(k in c.name.lower() for k in ("walk", "run", "sprint"))])
    for clip in R.load(sys.argv[1])[0]:
        if len(sys.argv) < 3 or clip.name in sys.argv[2:]:
            table(clip.name, [clip])
