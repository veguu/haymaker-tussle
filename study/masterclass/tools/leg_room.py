"""What the Bruiser's R6 legs allow the body to do (2026-12-07, written for the uppercut's plan v3).
  <blender python> study/masterclass/tools/leg_room.py            (repo root)  a grid of loads, both feet planted
  <blender python> study/masterclass/tools/leg_room.py --poses    the uppercut plan's key poses, feet as the plan moves them
An R6 leg is one rigid 2-stud block. If its top stays in its hip socket (where the stance has it, carried by the torso) and
its sole stays where it is planted, socket and sole must stay exactly 2 studs apart. A body pose that brings them closer
pushes the leg up into the torso; one that takes them further apart opens a gap at the hip or lifts the foot.
For a body pose (a dip, a turn away, a forward lean about the hip line, a bank) this searches the pelvis shift that keeps
both legs whole, and prints what is left per leg: 'err' (studs: below 0 the leg sinks into the torso, above 0 it leaves
its socket) and 'ahead' (how far the hip sits in front of the foot: the game's Core/Legs.bend wants 0.35 or more, and
attempt 20's legs broke this). A pose may have two pelvis shifts that work; `near` picks the one closest to a guess.
Space is Roblox's root space: x right, y up, -z forward."""
import itertools
import sys

import numpy as np

sys.path.insert(0, "study/masterclass/tools")
import bruiser_up as U  # noqa: E402


def torso_at(dip, turn, lean, bank, shift):
    """the torso turned `turn` degrees further away than the stance (negative: toward the target), leaned `lean` further
    forward about its hip line, banked `bank` (right shoulder down), its hip line moved by `shift` (x, z) and `dip` down."""
    hip_line = U.pt(U.T0, (0, -1, 0))
    m = U.ry(U.YAW0 - turn) @ U.rx(-(U.LEAN0 + lean)) @ U.rz(-bank)
    m[:3, 3] = hip_line - (m[:3, :3] @ np.array([0, -1, 0])) + np.array([shift[0], -dip, shift[1]])
    return m


def legs(m, rear=(0.0, 0.0), heel=0.0, front=(0.0, 0.0), fheel=0.0):
    """per leg (err, ahead). rear / front: that foot moved on the floor (dx, dz); heel / fheel: its sole's centre raised
    (a heel up on the toe)."""
    out = {}
    for leg in ("Right Leg", "Left Leg"):
        top = U.pt(m, U.TOP0[leg])
        move, up = (rear, heel) if leg == "Right Leg" else (front, fheel)
        sole = U.SOLE[leg] + np.array([move[0], up, move[1]])
        out[leg] = (float(np.linalg.norm(top - sole)) - 2.0, float(sole[2] - top[2]))
    return out


def solve(dip, turn, lean, bank, rear=(0.0, 0.0), heel=0.0, front=(0.0, 0.0), fheel=0.0, near=None):
    best = None
    for sx in np.linspace(-0.8, 0.8, 33):
        for sz in np.linspace(-1.3, 0.4, 35):
            r = legs(torso_at(dip, turn, lean, bank, (sx, sz)), rear, heel, front, fheel)
            cost = sum(abs(e) for e, _ in r.values()) + sum(max(0.35 - a, 0) * 0.5 for _, a in r.values())
            if near is not None:
                cost += 0.1 * float(np.hypot(sx - near[0], sz - near[1]))
            if best is None or cost < best[0]:
                best = (cost, sx, sz, r)
    return best


def row(cost, sx, sz, r):
    (eR, aR), (eL, aL) = r["Right Leg"], r["Left Leg"]
    whole = abs(eR) <= 0.08 and abs(eL) <= 0.08 and aR >= 0.3 and aL >= 0.3
    return f"{sx:5.2f} {sz:5.2f} | {eR:5.2f} {aR:4.2f} | {eL:5.2f} {aL:4.2f}" + ("" if whole else "  x")


# the uppercut plan v3's key poses: name, dip, turn, lean, bank, rear foot (dx, dz), heel, front foot, front heel, near
PLAN = [
    ("load 8: dip .2, 15 away, lean +15", 0.2, 15, 15, 0, (0, 0), 0, (0, 0), 0, (0.3, -0.7)),
    ("load 8 with a 5-degree bank", 0.2, 15, 15, 5, (0, 0), 0, (0, 0), 0, (0.3, -0.7)),
    ("drive 10: dip .1, 5 toward, lean +5, rear fwd .15 heel .1", 0.1, -5, 5, 0, (0, -0.15), 0.1, (0, 0), 0, (0.45, -0.55)),
    ("contact 11: dip .05, 25 toward, lean -6, rear fwd .3 heel .2, front heel .08", 0.05, -25, -6, 0, (0, -0.3), 0.2,
     (0, 0), 0.08, (0.45, -0.5)),
    ("contact 11 with the rear foot planted, heel .15", 0.05, -25, -6, 0, (0, 0), 0.15, (0, 0), 0.08, (0.45, -0.5)),
    ("overhead 15: dip .05, 30 toward, lean -10, rear fwd .3 heel .2, front heel .1", 0.05, -30, -10, 0, (0, -0.3), 0.2,
     (0, 0), 0.1, (0.3, -0.5)),
    ("hold 22: dip .08, 28 toward, lean -8, rear fwd .3 heel .15, front heel .05", 0.08, -28, -8, 0, (0, -0.3), 0.15,
     (0, 0), 0.05, (0.3, -0.5)),
    ("recovery 32: dip .06, 8 toward, lean 0, rear fwd .12 heel .03", 0.06, -8, 0, 0, (0, -0.12), 0.03, (0, 0), 0, (0.15, -0.3)),
]

if __name__ == "__main__":
    print("stance check:", {k: (round(e, 3), round(a, 2)) for k, (e, a) in legs(torso_at(0, 0, 0, 0, (0, 0))).items()})
    print("pose | pelvis shift x z | R err ahead | L err ahead   (x: a leg not whole)")
    if "--poses" in sys.argv:
        for name, *args, near in PLAN:
            print(f"{name:82s} | " + row(*solve(*args, near=near)))
    else:
        for dip, turn, lean, bank in itertools.product((0.0, 0.1, 0.2, 0.3), (0, 15, 30, 40), (0, 15, 30), (0, 12)):
            print(f"dip {dip:3.1f} turn {turn:3d} lean {lean:3d} bank {bank:3d} | " + row(*solve(dip, turn, lean, bank, near=(0.3, -0.6))))
