"""The Bruiser's stance, legs remade (2026-12-11). The owner, on the uppercut restart: "i dont want the leg to be planted so much
in front, looks like a step forward. legs should be more close. centered under the torso like a typical stance. can be a
little front or a little back but nothing too much"; asked whether that meant the stance itself, they picked "Change the
stance". Only the legs change: the torso, head and arms of BrzStance stay as they are.
  <blender python> study/masterclass/tools/bruiser_stance_v2.py [--write]      (repo root; needs lune)
The design is the legs as the GAME shows them (after client/LiveLegs runs Core/Legs.bend on the clip every frame). Each leg
is placed by its hip socket (in the chest) and how far its sole sits behind that socket, so the knee is in front and the
foot behind (the owner's rule). The clip's leg values are then searched so that the game's bend of them lands on the design
(gold/anim/legs_run.luau runs the game's own maths). Prints the old and new feet and, with --write, writes the clip into
gold/anim/stance_bruiser.json (frame 0) and prints the Euler values for BrzStance in AnimClipsKitStyles.luau."""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
import bruiser_up as U  # noqa: E402

LEGS = ("Right Leg", "Left Leg")
FLOOR = -3.0  # the root's floor: every leg's lowest corner stands on it (the old stance's corners were 0.08 to 0.13 under)
# per leg: the hip socket across and fore-aft in the chest (x right, z back), and the sole's place behind / out from the
# socket in the world (studs). Left is the front leg: a little in front of the hips; right a little behind.
DESIGN = {
    "Left Leg": dict(top=(-0.65, -0.42), behind=0.36, out=-0.03),
    "Right Leg": dict(top=(0.65, -0.15), behind=0.36, out=0.03),
}


def twelve(m):
    return [float(m[0, 3]), float(m[1, 3]), float(m[2, 3])] + [float(m[i, j]) for i in range(3) for j in range(3)]


def mat(n):
    m = np.eye(4)
    m[:3, 3] = n[:3]
    m[:3, :3] = np.array(n[3:]).reshape(3, 3)
    return m


def design_leg(lg):
    """the leg as it should stand, in root space"""
    d = DESIGN[lg]
    T = U.T0
    look = U.STANCE[lg][:3, 2]  # keep the old leg's toe direction (its back axis), flattened
    for _ in range(20):
        pass
    cy = -1.0
    for _ in range(30):  # find the socket height in the chest at which the leg reaches the floor on its corner
        top = U.pt(T, (d["top"][0], cy, d["top"][1]))
        sole_xz = np.array([top[0] + d["out"], top[2] + d["behind"]])
        h = float(np.hypot(sole_xz[0] - top[0], sole_xz[1] - top[2]))
        v = math.sqrt(4 - h * h)
        ax = np.array([top[0] - sole_xz[0], v, top[2] - sole_xz[1]]) / 2
        need = FLOOR + 0.5 * abs(ax[0]) + 0.5 * abs(ax[2]) + v  # world height the socket must have
        cy += need - top[1]
    y = ax / np.linalg.norm(ax)
    z = look - y * (look @ y)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = x, y, z
    m[:3, 3] = top - y  # the part's centre is 1 below its top
    return m, cy


def bend(T, legs):
    src, dst = os.path.join(U.HERE, "out", "bruiser", "stance2_in.json"), os.path.join(U.HERE, "out", "bruiser", "stance2_out.json")
    json.dump({"s": [[twelve(T), twelve(legs["Right Leg"]), twelve(legs["Left Leg"])]]}, open(src, "w"))
    subprocess.run(["lune", "run", "gold/anim/legs_run.luau", "bend", src, dst], cwd=ROOT, check=True, capture_output=True)
    r, l = json.load(open(dst))["s"][0]
    return {"Right Leg": mat(r), "Left Leg": mat(l)}


def angles(m):
    """a Transform as clip values: rx, ry, rz (CFrame.Angles order) and px, py, pz"""
    r = m[:3, :3]
    ry = math.asin(max(-1, min(1, r[0, 2])))
    rx = math.atan2(-r[1, 2], r[2, 2])
    rz = math.atan2(-r[0, 1], r[0, 0])
    return [round(math.degrees(a), 2) for a in (rx, ry, rz)] + [round(float(v), 2) for v in m[:3, 3]]


def describe(tag, legs):
    for lg in LEGS:
        m = legs[lg]
        top, sole = U.pt(m, (0, 1, 0)), U.pt(m, (0, -1, 0))
        low = min(U.pt(m, (a, -1, b))[1] for a in (-.5, .5) for b in (-.5, .5))
        print(f"  {tag:6s} {lg:9s} sole x {sole[0]:+.2f} z {sole[2]:+.2f} (hips z {U.pt(U.T0, (0, -1, 0))[2]:+.2f})  "
              f"socket in chest {np.round(U.pt(U.T0_INV, top), 2)}  foot behind knee {sole[2] - top[2]:+.2f}  lowest {low:+.2f}")


if __name__ == "__main__":
    T = U.T0
    want = {}
    for lg in LEGS:
        want[lg], cy = design_leg(lg)
    describe("old", {lg: U.STANCE[lg] for lg in LEGS})
    describe("design", want)
    clip = dict(want)
    for it in range(8):  # the clip's legs, corrected until the game's bend of them lands on the design
        got = bend(T, clip)
        err = max(float(np.abs(got[lg] - want[lg]).max()) for lg in LEGS)
        if err < 1e-3:
            break
        clip = {lg: want[lg] @ np.linalg.inv(got[lg]) @ clip[lg] for lg in LEGS}
    describe("game", got)
    print(f"  bend error {err:.4f} after {it} rounds")
    vals = {}
    for lg in LEGS:
        c0, c1 = U.REST[lg]
        jt = np.linalg.inv(c0) @ np.linalg.inv(T) @ clip[lg] @ c1
        vals[lg] = jt
        print(f'  BrzStance ["{lg}"] = {{ {", ".join(str(v) for v in angles(jt))} }}')
    if "--write" in sys.argv:
        p = os.path.join(ROOT, "gold", "anim", "stance_bruiser.json")
        data = json.load(open(p))
        for lg in LEGS:
            jt = vals[lg]
            data[0]["keys"][0]["poses"][lg]["cf"] = [round(float(v), 5) for v in list(jt[:3, 3]) + list(jt[:3, :3].flatten())]
        json.dump(data, open(p, "w"))
        json.dump({lg: twelve(got[lg]) for lg in LEGS}, open(os.path.join(U.HERE, "out", "bruiser", "stance_bent.json"), "w"), indent=1)
        print("  wrote gold/anim/stance_bruiser.json and out/bruiser/stance_bent.json")
