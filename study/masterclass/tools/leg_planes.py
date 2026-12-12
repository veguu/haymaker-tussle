"""Hip positions that keep the Bruiser's planted R6 legs in their own fore-aft planes (2026-12-11, uppercut attempt 21's
leg fix: the owner, on the film, "fix the legs, looks weird"; they splayed sideways up to 29 degrees and lunged 47).
  <blender python> study/masterclass/tools/leg_planes.py      (repo root)
A planted leg stands on its lowest corner (leg_room.py's legs ignore that; the rig's foot snap does it). For a chest pose
(turn, lean, bank) this searches the hip line's move (dx right, dip down, dz back) so that each leg's top stays within
`ride` studs below its socket (R6 legs may ride up into the torso; the pros' 25th percentile is 0.33) and never above it,
each leg leans at most a few degrees sideways, and its forward lean lands near the beat's target. Prints, per key pose,
the move and what each leg does (length error, sideways and forward lean in degrees). Root space: x right, y up, -z fwd."""
import math
import sys

import numpy as np

sys.path.insert(0, "study/masterclass/tools")
import leg_room as LR  # noqa: E402

U = LR.U


def leg(m, lg, slide=(0.0, 0.0)):
    """the leg standing on its lowest corner under its socket: (length error, sideways deg, forward deg)"""
    S = U.pt(m, U.TOP0[lg])
    s0 = U.SOLE[lg]
    x, z, y = s0[0] + slide[0], s0[2] + slide[1], s0[1]
    for _ in range(6):
        d = (S - np.array([x, y, z]))
        d /= np.linalg.norm(d)
        y = U.FLOORS[lg] + 0.5 * abs(d[2]) + 0.5 * abs(d[0])
    v = S - np.array([x, y, z])
    return (float(np.linalg.norm(v)) - 2, math.degrees(math.atan2(v[0], v[1])), math.degrees(math.atan2(-v[2], v[1])))


def search(turn, lean, bank, fwd_target, ride=0.2, rear_slide=(0.0, 0.0), dips=np.linspace(0.0, 0.3, 13), put=None):
    """put: keep the hip line within this many studs of the stance in x and z (plan v4: the uppercut stands still)"""
    best = None
    for dip in dips:
        for dx in (np.linspace(-put, put, 13) if put else np.linspace(-0.5, 0.6, 45)):
            for dz in (np.linspace(-put, put, 13) if put else np.linspace(-0.9, 0.3, 49)):
                m = LR.torso_at(dip, turn, lean, bank, (dx, dz))
                cost, out = 0.0, {}
                for lg, slide in (("Right Leg", rear_slide), ("Left Leg", (0.0, 0.0))):
                    e, side, fwd = leg(m, lg, slide)
                    cost += (max(e, 0) * 40) ** 2 + (max(-e - ride, 0) * 20) ** 2 + (max(-e, 0) * 2) ** 2
                    cost += (max(abs(side) - 4, 0) / 3) ** 2 + ((fwd - fwd_target[lg]) / 8) ** 2
                    out[lg[0]] = (round(e, 2), round(side), round(fwd))
                if best is None or cost < best[0]:
                    best = (cost, round(float(dx), 3), round(float(dip), 3), round(float(dz), 3), out)
    return best


# key poses: frame, turn, lean, bank, forward-lean targets (rear, front), rear foot slide
POSES = [
    (4, 7, 7, 0, {"Right Leg": 18, "Left Leg": 15}, (0, 0)),
    (8, 15, 15, 0, {"Right Leg": 22, "Left Leg": 20}, (0, 0)),
    (11, -25, -6, 0, {"Right Leg": 25, "Left Leg": 10}, (0, -0.3)),
    (15, -30, -10, 0, {"Right Leg": 22, "Left Leg": 8}, (0, -0.3)),
    (22, -28, -8, 0, {"Right Leg": 20, "Left Leg": 9}, (0, -0.3)),
    (30, -10, -2, 0, {"Right Leg": 15, "Left Leg": 10}, (0, -0.12)),
]

if __name__ == "__main__":
    print("stance:", {lg[0]: tuple(round(v, 2) for v in leg(LR.torso_at(0, 0, 0, 0, (0, 0)), lg)) for lg in ("Right Leg", "Left Leg")})
    for f, turn, lean, bank, tgt, slide in POSES:
        c, dx, dip, dz, out = search(turn, lean, bank, tgt, rear_slide=slide)
        print(f"f{f:2d} turn {turn:4d} lean {lean:3d}: dx {dx:5.2f} dip {dip:4.2f} dz {dz:5.2f} | (err, side, fwd) {out}  cost {c:.2f}")
