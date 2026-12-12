"""Flashover target InfUltHit, plan v1 (design/kits/flashover_target_plan_v1.md), from R6 references only.
Owner picks 2026-12-11: a small snap of the head and jolt of the arms at the landing, then still; the blown-back "<" in flight.
All six parts as fk joint turns (lib / fk conventions; the target's own root space, it faces -Z toward the attacker).
The torso never moves 0-119: the chest face stays where the attacker's hand lands (GAP 3.015). Legs hang from a still torso,
so they stand planted with no foot rig. Held poses are identical (still)."""
from lib import *  # noqa: F403

END = 254
HIT, THROW = 47, 119

UP = (19, 0, 0, 0, 0, 0)
BACK = (19, -25, 0, 0, 0, 0)                     # thrown: the torso tipped back 25 (hips forward)

K = {
    "Torso": {0: UP, 46: UP, THROW: UP, 125: BACK, END: BACK},
    "Head": {0: (0, 0, 0), HIT: (0, 0, 0), 50: (0, -10, 0), 55: (0, -8, 0), THROW: (0, -8, 0), 125: (0, -15, 0), END: (0, -15, 0)},
    # arms hang a few degrees out; jolted forward at the landing, settle; trail toward him in the throw (world ~40 forward)
    "Right Arm": {0: (0, 5, 0), HIT: (0, 5, 0), 52: (15, 6, 0), 55: (8, 5, 0), THROW: (8, 5, 0), 125: (15, 12, 0), END: (15, 12, 0)},
    "Left Arm": {0: (0, 5, 0), HIT: (0, 5, 0), 52: (15, 6, 0), 55: (8, 5, 0), THROW: (8, 5, 0), 125: (15, 12, 0), END: (15, 12, 0)},
    # legs stand hip-width; in the throw they swing toward him (world ~40 forward with the torso's 25)
    "Right Leg": {0: (0, 0, 0), THROW: (0, 0, 0), 125: (15, 4, 0), END: (15, 4, 0)},
    "Left Leg": {0: (0, 0, 0), THROW: (0, 0, 0), 125: (15, 4, 0), END: (15, 4, 0)},
}


def pose_at(f):
    """fk numbers of every part at frame f, linear between keys (for measuring only; Blender's curves do the clip)"""
    out = {}
    for p, keys in K.items():
        ks = sorted(keys)
        if f in keys:
            out[p] = keys[f]
            continue
        a = max(k for k in ks if k < f); b = min(k for k in ks if k > f); u = (f - a) / (b - a)
        out[p] = tuple(np.array(keys[a]) * (1 - u) + np.array(keys[b]) * u)
    return out


if __name__ == "__main__":
    for f in (0, 47, 52, 119, 125, 254):
        w = fk.world(pose_at(f))
        o = {k: v for k, v in overlaps(w).items() if v > -0.02}
        print(f, "torso front z %.3f" % P(w["Torso"], (0, 0, -0.5))[2], "lowest %.3f" % min(lowest(w, p) for p in ("Right Leg", "Left Leg")), o)
