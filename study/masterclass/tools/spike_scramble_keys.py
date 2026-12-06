"""Cube Spike, the catch as a scramble (owner, 2026-12-05: "they shouldnt already have the arm up waiting, they should have to physically go and reach for it when it
comes close ... as if they are catching a stray baseball"). Key POSES for Eclipse on frames 300 to 405, written as small tables with checksums.
The fighter stands with the arms down and only watches (the keys before 300). 306: sees it will pass wide, sinks. 312: pushes off the right foot, the left foot
leaves the floor. 316: the left foot lands far out to the side and back, the body is thrown after it, the arm shoots up. 318: full stretch, the catch.
322: the weight runs on, the body dips, the right foot comes after. 330: gathered. 345 to 405: standing where the scramble left them, the cube held up.
  python tools/spike_scramble_keys.py   (run from study/masterclass with Blender's python)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spike_retime_keys as K
W0 = K.home(150); c0 = W0["Torso"][:3, 3].copy(); foot = lambda w, p: (w[p] @ [0, -1, 0, 1])[:3]
R0, L0 = foot(W0, "Right Leg"), foot(W0, "Left Leg"); GO = np.array([-1.8, 0, .75])              # where the scramble takes them: to their left and a step back
P = c0 + [-3.3, 3.5, 1.5]                                                                 # where the cube would have gone by: wide to the left, over head height, behind
def rz(a): c, s = np.cos(a), np.sin(a); m = np.eye(4); m[:2, :2] = [[c, -s], [s, c]]; return m
def tr(v): m = np.eye(4); m[:3, 3] = v; return m
def limb(top, tip, fwd):
    y = top - tip; y /= np.linalg.norm(y); x = np.cross(y, -np.array(fwd, float)); x /= np.linalg.norm(x); z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, y, z; m[:3, 3] = top - y; return m
def pose(d, lean, reach, out, rf, lf, look, src=None):
    """d = how far the chest has gone, lean = tipped to its left (degrees), reach = the left arm from hanging (0) to stretched at the cube (1), out = the right arm flung out"""
    T = tr(c0 + d) @ rz(np.radians(lean)) @ tr(-c0) @ W0["Torso"]; carry = T @ np.linalg.inv(W0["Torso"]); w = {"Torso": T}
    src = src or W0; sT = tr(d) @ src["Torso"] if src is not W0 else None
    ra = carry @ W0["Right Arm"]; sh = (T @ [1.5, 1, 0, 1])[:3]; hand = (ra @ [0, -1, 0, 1])[:3]; w["Right Arm"] = limb(sh, hand + np.array([1.6, 1.0, .5]) * out, -T[:3, 2])
    sl = (T @ [-1.5, 1, 0, 1])[:3]; down = (carry @ W0["Left Arm"] @ [0, -1, 0, 1])[:3]; aim = sl + (P - sl) / np.linalg.norm(P - sl) * 2; tip = down * (1 - reach) + aim * reach; tip = sl + (tip - sl) / np.linalg.norm(tip - sl) * 2
    w["Left Arm"] = limb(sl, tip, -T[:3, 2] if reach < .5 else [0, 0, -1])
    for p, s, f in (("Right Leg", 1, rf), ("Left Leg", -1, lf)):
        hip = (T @ [s * .5, -1, 0, 1])[:3]; f = np.array(f, float); v = hip - f; w[p] = limb(f + v / np.linalg.norm(v) * 2, f, [0, 0, -1])
    t = np.array(look); neck = (T @ [0, 1, 0, 1])[:3]; dd = t - neck; dd /= np.linalg.norm(dd); fw = -T[:3, 2]; a = np.degrees(np.arccos(np.clip(dd @ fw, -1, 1)))
    if a > 78: k = 78 / a; dd = fw * (1 - k) + dd * k; dd /= np.linalg.norm(dd)
    x = np.cross(dd, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, dd); H = np.eye(4); H[:3, 0], H[:3, 1], H[:3, 2] = x, y, -dd; H[:3, 3] = neck + y * .5; w["Head"] = H; return w
up = lambda v, h: np.array(v) + [0, h, 0]; SKY = c0 + [-2.2, 12, -4.]
POSE = {300: pose([0, 0, 0], 0, 0, 0, R0, L0, SKY),
        306: pose([.12, -.22, -.05], -4, 0, .1, R0, L0, (SKY + P) / 2),
        312: pose([-.55, .05, .25], 9, .38, .55, R0, up(L0 + GO * .5, .55), P),
        316: pose([-1.55, .28, .68], 22, .9, .9, up(R0 + [-.15, 0, .05], .12), L0 + GO, P),
        318: pose([-1.95, .36, .82], 26, 1., 1., up(R0 + GO * .3, .5), L0 + GO, P),
        322: pose([-2.2, -.2, .9], 14, .8, .55, R0 + GO * .95, L0 + GO, P - [0, 1., 0]),
        330: pose([-1.95, -.32, .8], 4, .5, .15, R0 + GO, L0 + GO, P - [-.6, 2.4, 0])}
hold = lambda t, up_, tip: K.move(K.lifted(K.home(t), up_, np.radians(tip)), GO)
for f, w in ((345, hold(195, 0, 0)), (374, hold(178, .03, -3)), (405, hold(195, 0, 0))): POSE[f] = w
FR = sorted(POSE); PARTS = K.PARTS; rows = {}; legs = {}
for p in ("Torso", "Head", "Right Arm", "Left Arm"):
    rows[p] = [x for f in FR for x in (f, *[round(float(q), 3) for q in K.joint(p, POSE[f])[:3, 3]], *[round(float(q), 4) for q in K.rotvec(K.joint(p, POSE[f]))])]
for p in ("Right Leg", "Left Leg"):
    legs[p] = [x for f in FR for x in (f, *[round(float(q), 3) for q in POSE[f][p][:3, 3]], *[round(float(q), 4) for q in K.rotvec(POSE[f][p])])]
import fk; fk.save([fk.still(POSE[f]) for f in FR], "out/w_scramble.npz")
print("FRAMES", FR)
for name, tab in (("SK", rows), ("SL", legs)):
    for p, v in tab.items(): print('%s["%s"]={%s}  -- sum %.4f' % (name, p, ",".join("%g" % x for x in v), sum(v)))
for f in FR:
    w = POSE[f]; print("%3d torso (%5.2f %5.2f %5.2f) left hand (%5.2f %5.2f %5.2f) feet R (%5.2f %5.2f %5.2f) L (%5.2f %5.2f %5.2f)" % (f, *w["Torso"][:3, 3], *foot(w, "Left Arm"), *foot(w, "Right Leg"), *foot(w, "Left Leg")))
