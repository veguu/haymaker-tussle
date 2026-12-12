"""Flashover target InfUltHit, plan v6 (design/kits/flashover_plan_v6.md section 3), from R6 references only
(design/kits/flashover_r6_refs/refs_v6.md: v6-3 and v6-1 for the fold, v6-2 for the blown-back launch).
Owner 2026-12-11: "nothing EXTRA but it needs to have visible movement and feelable impact"; "Yes, use your picks".
Snap, hold, snap, hold: upright -> folded around the hand (47-53, the heavy-hit rung) -> held -> blown back into the "<"
(101-106) -> held, a last stretch as the throw carries it (119-127) -> held through the flight.
All six parts as fk joint turns in the target's own root space (it faces -Z toward the attacker). While the feet are planted
(0-101) the legs are solved from footprints at each key frame (steps.leg), then keyed as joint turns."""
from lib import *  # noqa: F403

END = 254
HIT, DRIVEN, BOOM, BLOWN_AT, THROW, STRETCHED = 47, 53, 101, 106, 119, 127

UP = (19, 0, 0, 0, 0, 0)                 # the chest turned 19 so his arm meets it square (pair check, v5)
FOLD = (19, 30, 0, 0, -0.22, 0.30)       # caved around the hand: 30 forward, hips back and down
BLOWN = (0, -35, 0, 0, 0.30, 0.10)       # the "<": tipped back 35, lifted 0.3 off the floor
STRETCH = (0, -42, 0, 0, 0.30, 0.10)     # carried by the throw: a little more open, then held

TORSO = {0: UP, HIT: UP, DRIVEN: FOLD, BOOM: FOLD, BLOWN_AT: BLOWN, THROW: BLOWN, STRETCHED: STRETCH, END: STRETCH}
PRINTS = {1: (0.55, 0.05), -1: (-0.55, -0.05)}     # feet (x, z) while planted, hip width
PLANTED = (0, HIT, DRIVEN, BOOM)


def _leg(side, torso):
    T = fk.place("Torso", torso)
    x, z = PRINTS[side]
    m = steps.leg(T, side, (x, z), 0.0, FLOOR).copy()
    low = min(P(m, c)[1] for c in CORN)
    if low < FLOOR: m[1, 3] += FLOOR - low
    return numbers_for_leg("Right Leg" if side == 1 else "Left Leg", torso, m)


def numbers_for_leg(part, torso, world):
    T = fk.place("Torso", torso); m = np.linalg.inv(T) @ world; Pj, q = fk.PIV[part]
    s = m[:3, 3] + m[:3, :3] @ np.array(q, float) - np.array(Pj, float)
    return tuple(float(x) for x in fk.angles(part, m[:3, :3])) + tuple(float(x) for x in s)


K = {
    "Torso": TORSO,
    "Head": {0: (0, 0, 0), HIT: (0, 0, 0), DRIVEN: (0, 12, 0), BOOM: (0, 12, 0), BLOWN_AT: (0, -25, 0), THROW: (0, -25, 0),
             STRETCHED: (0, -28, 0), END: (0, -28, 0)},
    # flung forward toward him around the blow, then trailing toward him in the launch
    "Right Arm": {0: (0, 5, 0), HIT: (0, 5, 0), DRIVEN: (55, 14, 0), BOOM: (55, 14, 0), BLOWN_AT: (70, 18, 0),
                  THROW: (70, 18, 0), STRETCHED: (80, 22, 0), END: (80, 22, 0)},
    "Left Arm": {0: (0, 5, 0), HIT: (0, 5, 0), DRIVEN: (55, 14, 0), BOOM: (55, 14, 0), BLOWN_AT: (70, 18, 0),
                 THROW: (70, 18, 0), STRETCHED: (80, 22, 0), END: (80, 22, 0)},
    # planted, then swung forward under the opened body (the "<")
    "Right Leg": {f: _leg(1, TORSO[f]) for f in PLANTED} | {BLOWN_AT: (55, 4, 0), THROW: (55, 4, 0), STRETCHED: (65, 6, 0), END: (65, 6, 0)},
    "Left Leg": {f: _leg(-1, TORSO[f]) for f in PLANTED} | {BLOWN_AT: (55, 4, 0), THROW: (55, 4, 0), STRETCHED: (65, 6, 0), END: (65, 6, 0)},
}


def pose_at(f):
    """fk numbers of every part at frame f, linear between keys (for measuring only; Blender's curves do the clip)"""
    out = {}
    for p, keys in K.items():
        ks = sorted(keys)
        if f in keys:
            out[p] = tuple(keys[f]) + (0.0,) * (6 - len(keys[f]))
            continue
        a = max(k for k in ks if k < f); b = min(k for k in ks if k > f); u = (f - a) / (b - a)
        va = np.array(tuple(keys[a]) + (0.0,) * (6 - len(keys[a]))); vb = np.array(tuple(keys[b]) + (0.0,) * (6 - len(keys[b])))
        out[p] = tuple(va * (1 - u) + vb * u)
    return out


def chest_point(f):
    """the point on its chest face where his palm lands (target root space): 0.3 up the front face"""
    return P(fk.world(pose_at(f))["Torso"], (0, 0.30, -0.5))


if __name__ == "__main__":
    for f in (0, 47, 50, 53, 101, 106, 119, 127, 254):
        w = fk.world(pose_at(f))
        o = {k: round(v, 3) for k, v in overlaps(w).items() if v > -0.02}
        print(f, "chest point", np.round(chest_point(f), 3), "lowest %.3f" % min(lowest(w, p) for p in ("Right Leg", "Left Leg")), o)
