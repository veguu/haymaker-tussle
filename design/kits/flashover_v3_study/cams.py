"""Review cameras in HIS ROOT SPACE (x his right, y up with the floor at -3, -z toward the target) and what each sees.
The game's shots (Core/UltimateFlashover.luau) are in the anchor's axes; his root space has the same axes, moved by the gap,
so a "pair" offset becomes mid + offset with mid = (0, 0, -GAP/2), and an "attacker" shot is his space as it is.
python cams.py"""
import json
import numpy as np
from lib import *
import measure as M

W, K, PR, C0 = M.frames()
GAP = -(C0[2] - 0.03) + 0.5; MID = np.array([0, 0, -GAP / 2])
CORNERS = {p: [(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] for p, h in HALF.items()}
def target_chest(f): return np.array([0, CY, -GAP - float(np.interp(f, [47, 52], [0, 0.12]))])
CY = 0.30

def proj(cam, look, fov, p): return screen(cam, look, p, fov)
def onscreen(s, m=0.0): return s is not None and abs(s[0]) <= 1 - m and abs(s[1]) <= 1 - m
def part_box(w, cam, look, fov, part):
    pts = [proj(cam, look, fov, P(w[part], c)) for c in CORNERS[part]]
    if any(q is None for q in pts): return None
    a = np.array([q[:2] for q in pts]); return a.min(0), a.max(0)
def occluded(w, cam, point, parts):
    d = point - cam; n = np.linalg.norm(d); d = d / n
    for p in parts:
        t = ray_box(cam, d * n, w[p], HALF[p])
        if t is not None: return p
    return None
def px(cam, look, fov, a, b):
    sa, sb = proj(cam, look, fov, a), proj(cam, look, fov, b)
    if sa is None or sb is None: return np.nan
    return float(np.hypot((sa[0] - sb[0]) * 160, (sa[1] - sb[1]) * 90))

SHOTS = {
    "shot 1 (0-18), past the victim's shoulder, the game's numbers, him 7 studs off": dict(cam=np.array([3.6, 0.5, -4.4 - 7.0]) + np.array([0, 0, 0]), look=np.array([0, 0.1, 0]), fov=30, frames=range(0, 19)),
    "shot 2A (37-101), the game's HIT pair camera": dict(cam=MID + np.array([7.6, 0.4, 1.9]), look=MID + np.array([0, 0.15, -0.3]), fov=50, frames=range(37, 102)),
    "shot 2B (37-101), over his right shoulder, high and back": dict(cam=np.array([2.6, 2.3, 3.6]), look=np.array([0.2, 0.3, -1.2]), fov=50, frames=range(37, 102)),
    "shot 2C (37-101), over his right shoulder, close (the shot list's words)": dict(cam=np.array([1.9, 1.9, 1.7]), look=np.array([0.0, 0.3, -2.0]), fov=50, frames=range(37, 102)),
    "shot 3 (101-119), square side, the game's BOOM camera": dict(cam=MID + np.array([11, -0.6, 0]), look=MID + np.array([0, 0.3, 0]), fov=46, frames=range(101, 120)),
    "shot 5 (143-176), low behind his side, the game's THROW camera": dict(cam=np.array([5.6, -1.5, 7.2]), look=np.array([0.4, 3, -10]), fov=68, frames=range(143, 177)),
}
if __name__ == "__main__":
    print("GAP %.3f, pair midpoint z %.3f" % (GAP, MID[2]))
    for name, s in SHOTS.items():
        cam, look, fov = s["cam"], s["look"], s["fov"]; fr = list(s["frames"])
        print("\n==", name, "| cam", np.round(cam, 2), "look", np.round(look, 2), "fov", fov)
        whole = [f for f in fr if all(part_box(W[f], cam, look, fov, p) is not None and np.all(np.abs(np.r_[part_box(W[f], cam, look, fov, p)]) <= 1) for p in PARTS)]
        print("   his whole body inside the frame on %d of %d frames" % (len(whole), len(fr)))
        fist = [proj(cam, look, fov, hand(W[f])) for f in fr]
        ins = [f for f, q in zip(fr, fist) if onscreen(q, 0.05)]
        print("   fist inside the frame (5%% margin) on %d of %d frames; first/last missing: %s" % (len(ins), len(fr), [f for f in fr if f not in ins][:6]))
        occ = [(f, occluded(W[f], cam, hand(W[f]), ("Head", "Torso", "Left Arm"))) for f in fr]
        occ = [(f, p) for f, p in occ if p]
        print("   fist hidden behind his own body on %d frames %s" % (len(occ), occ[:6]))
        # the face toward the camera (shot 1: is the face seen?), the head's screen spot
        fs = [float(np.degrees(np.arccos(np.clip((-W[f]["Head"][:3, 2]) @ ((cam - W[f]["Head"][:3, 3]) / np.linalg.norm(cam - W[f]["Head"][:3, 3])), -1, 1)))) for f in fr]
        print("   face to camera angle (0 = looking into the lens, over 90 = the back of the head): %.0f..%.0f" % (min(fs), max(fs)))
        mv = []
        for f in fr[1:]:
            best = 0
            for p in PARTS:
                for c in CORNERS[p]:
                    best = max(best, px(cam, look, fov, P(W[f][p], c), P(W[f - 1][p], c)))
            mv.append(best)
        mv = np.array(mv); print("   fastest body corner on screen, px a frame at 320 wide: min %.2f (frame %d), median %.2f" % (np.nanmin(mv), fr[1:][int(np.nanargmin(mv))], np.nanmedian(mv)))
        if "shot 2" in name:
            for f in (37, 41, 44, 47, 60, 100):
                h = proj(cam, look, fov, hand(W[f])); hd = proj(cam, look, fov, W[f]["Head"][:3, 3]); tc = proj(cam, look, fov, target_chest(f))
                print("     %3d fist %s head %s target chest %s" % (f, None if h is None else tuple(round(x, 2) for x in h[:2]), None if hd is None else tuple(round(x, 2) for x in hd[:2]), None if tc is None else tuple(round(x, 2) for x in tc[:2])))
        if "shot 3" in name:
            for f in (101, 104, 108, 113, 119):
                la = part_box(W[f], cam, look, fov, "Left Arm"); to = part_box(W[f], cam, look, fov, "Torso"); ra = part_box(W[f], cam, look, fov, "Right Arm")
                gap_x = max(to[0][0] - la[1][0], la[0][0] - to[1][0]); gap_y = max(to[0][1] - la[1][1], la[0][1] - to[1][1])
                print("     %3d off arm box vs torso box on screen: apart by %+.2f across, %+.2f up/down (positive = clear); striking arm bottom %.2f, torso top %.2f" % (f, gap_x, gap_y, ra[0][1], to[1][1]))
