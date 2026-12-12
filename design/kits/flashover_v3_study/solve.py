"""Joint-turn searches used ONLY at key frames (an animator nudging channel values until the part sits right): never per frame."""
import numpy as np
from lib import *

def arm_for(torso, goal, side="Right Arm", fwd=(60, 140, 1.0), out=(-40, 60, 1.0), rnd=0., slide=(0, 0, 0), level=None, wt_level=0.0, prefer=None, wt_pref=0.0):
    """the arm's (forward, out) that puts its tip nearest `goal` (root space); level = wanted arm pitch in degrees"""
    best = None
    T = fk.place("Torso", torso)
    for a in np.arange(*fwd):
        for b in np.arange(*out):
            v = (a, b, rnd, *slide)
            w = T @ fk.place(side, v)
            tip = P(w, (0, -1, 0)); e = np.linalg.norm(tip - goal)
            if level is not None:
                d = -w[:3, 1]; e += wt_level * abs(np.degrees(np.arcsin(np.clip(d[1], -1, 1))) - level) / 10
            if prefer is not None: e += wt_pref * (abs(a - prefer[0]) + abs(b - prefer[1])) / 100
            if best is None or e < best[0]: best = (e, v, tip)
    # refine
    e, v, tip = best
    for step in (0.5, 0.2, 0.1):
        for _ in range(30):
            improved = False
            for da, db in ((step, 0), (-step, 0), (0, step), (0, -step)):
                v2 = (v[0] + da, v[1] + db, *v[2:]); w = T @ fk.place(side, v2); t2 = P(w, (0, -1, 0)); e2 = np.linalg.norm(t2 - goal)
                if level is not None:
                    d = -w[:3, 1]; e2 += wt_level * abs(np.degrees(np.arcsin(np.clip(d[1], -1, 1))) - level) / 10
                if prefer is not None: e2 += wt_pref * (abs(v2[0] - prefer[0]) + abs(v2[1] - prefer[1])) / 100
                if e2 < e - 1e-6: e, v, tip, improved = e2, v2, t2, True
            if not improved: break
    return tuple(round(float(x), 2) for x in v), tip, e

def head_for(torso, point, tip_deg=0.0, extra_nod=0.0):
    """the head turn and nod (against the chest) that point the face at `point`"""
    T = fk.place("Torso", torso); neck = P(T, (0, 1, 0)); centre = neck + T[:3, :3] @ np.array([0, .5, 0])
    d = np.array(point, float) - centre; dl = T[:3, :3].T @ d; dl /= np.linalg.norm(dl)
    a = np.degrees(np.arctan2(-dl[0], -dl[2])); b = np.degrees(np.arcsin(-dl[1]))
    return (round(float(a), 1), round(float(b + extra_nod), 1), tip_deg)

def face_err(w, point):
    hd = w["Head"]; f = -hd[:3, 2]; c = hd[:3, 3]; d = np.array(point) - c; d /= np.linalg.norm(d)
    yaw = (yawdeg(f) - yawdeg(d) + 180) % 360 - 180; tot = np.degrees(np.arccos(np.clip(f @ d, -1, 1)))
    return float(yaw), float(tot)

def arm_grid(torso, side="Right Arm", fwd=(60, 140, 0.5), out=(-40, 60, 0.5), rnd=0., slide=(0, 0, 0)):
    """every (forward, out) on a grid at once: tips (N,3) in root space, arm direction pitch (N,), the (a, b) pairs"""
    s = 1 if side[0] == "R" else -1; Pj, q = fk.PIV[side]; v = np.array([0, -1., 0]) - np.array(q, float)
    A, B = np.meshgrid(np.arange(*fwd), np.arange(*out), indexing="ij"); A = A.ravel(); B = B.ravel()
    ar, br, cr = np.radians(A), np.radians(s * B), np.radians(s * rnd)
    # ry(c) on v, then rz(b), then rx(a)
    x0, y0, z0 = v[0] * np.cos(cr) + v[2] * np.sin(cr), np.full_like(ar, v[1]), -v[0] * np.sin(cr) + v[2] * np.cos(cr)
    x1, y1, z1 = x0 * np.cos(br) - y0 * np.sin(br), x0 * np.sin(br) + y0 * np.cos(br), z0
    x2, y2, z2 = x1, y1 * np.cos(ar) - z1 * np.sin(ar), y1 * np.sin(ar) + z1 * np.cos(ar)
    loc = np.stack([x2, y2, z2], 1) + np.array(Pj, float) + np.array(slide, float)
    T = fk.place("Torso", torso); tips = (T[:3, :3] @ loc.T).T + T[:3, 3]
    # arm direction (its -Y) in torso space: rx(a) rz(b) (0,-1,0)
    d1 = np.stack([np.sin(br), -np.cos(br), np.zeros_like(br)], 1)
    d2 = np.stack([d1[:, 0], d1[:, 1] * np.cos(ar) - d1[:, 2] * np.sin(ar), d1[:, 1] * np.sin(ar) + d1[:, 2] * np.cos(ar)], 1)
    dw = (T[:3, :3] @ d2.T).T; pitch = np.degrees(np.arcsin(np.clip(dw[:, 1], -1, 1)))
    return tips, pitch, np.stack([A, B], 1), dw

def numbers_for(part, torso, world):
    """the joint numbers (turns + slide) that put `part` exactly at `world` (4x4, root space) on this torso"""
    T = fk.place("Torso", torso); m = np.linalg.inv(T) @ world; Pj, q = fk.PIV[part]
    s = m[:3, 3] + m[:3, :3] @ np.array(q, float) - np.array(Pj, float)
    return tuple(round(float(x), 2) for x in fk.angles(part, m[:3, :3])) + tuple(round(float(x), 3) for x in s)

def arm_aim(torso, point, side="Right Arm", slide=(0, 0, 0), fwd=(40, 200, 0.5), out=(-60, 80, 0.5), up=0.0):
    """(forward, out) that points the arm from its shoulder at `point` (raised by `up` degrees)"""
    T = fk.place("Torso", torso); sx = 1 if side[0] == "R" else -1; sh = P(T, (sx, .5, 0))
    d = np.array(point, float) - sh; d /= np.linalg.norm(d)
    if up:
        h = np.hypot(d[0], d[2]); el = np.arctan2(d[1], h) + np.radians(up); d = np.array([d[0] / h * np.cos(el), np.sin(el), d[2] / h * np.cos(el)])
    tips, pit, ab, dw = arm_grid(torso, side=side, fwd=fwd, out=out, slide=slide)
    i = int(np.argmax(dw @ d)); return (float(ab[i][0]), float(ab[i][1]), 0, *slide), float(np.degrees(np.arccos(np.clip(dw[i] @ d, -1, 1))))

def head_level(torso, point, nod=0.0):
    """head numbers (turn, nod, tip + slide) that aim the face at `point` with the eyes level in the world (no head roll),
    then nodded `nod` degrees (+ down) about the head's own right axis"""
    T = fk.place("Torso", torso); neck = P(T, (0, 1, 0)); c = neck + np.array([0, .5, 0])
    f = np.array(point, float) - c; f /= np.linalg.norm(f); z = -f; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    Rm = np.stack([x, y, z], 1)
    if nod:
        a = np.radians(nod); Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Rm = Rm @ Rx.T
    for _ in range(3):   # the head pivots at the neck: its centre is neck + R (0, .5, 0)
        m = np.eye(4); m[:3, :3] = Rm; m[:3, 3] = neck + Rm @ np.array([0, .5, 0])
    v = numbers_for("Head", torso, m); return v
