"""Measures the study's keys: builds every frame (curves per joint, legs from footprints) and prints the checks.
python measure.py [--repo]   (--repo also runs the repo's flowcheck / smooth / knees / act / bodystats on the clip)"""
import sys, os, json
import numpy as np
from lib import *
import study as S
from solve import face_err

HIDDEN = range(19, 37)                     # frames he is not drawn (vanish 18/60 -> 37/60)
BEATS = {0: "stance", 5: "ignite", 10: "fist in eyeline", 14: "head snapped", 18: "GO/vanish", 37: "reappear", 41: "coil tightest",
         43: "drive starts", 45: "drive", 46: "drive", 47: "HIT", 50: "landing push", 52: "settled", 60: "surge 1", 74: "press",
         88: "drive", 96: "surge 2", 100: "surge 2 peak", 101: "BOOM", 104: "rocked", 108: "rocked", 113: "gather", 117: "stroke",
         119: "RELEASE", 124: "follow", 131: "foot up", 137: "foot passing", 140: "foot swinging", 143: "WIDE cut", 149: "foot lands", 160: "hold", 176: "END of shots",
         208: "flight hold", 240: "flight hold", 254: "dip"}

def pad(v): v = tuple(float(x) for x in v); return v + (0.0,) * (6 - len(v))

def frames():
    K, PR, C0 = S.build()
    tr = {p: [(f, pad(v)) for f, v in sorted(K[p].items())] for p in ("Torso", "Head", "Right Arm", "Left Arm")}
    W = body(tr, PR, S.END, share=S.SHARE, lift_max=S.LIFT)
    return W, K, PR, C0

def ranges(ix):
    out = []; a = b = ix[0]
    for i in ix[1:]:
        if i == b + 1: b = i
        else: out.append((a, b)); a = b = i
    out.append((a, b)); return ", ".join("%d-%d" % r if r[0] != r[1] else str(r[0]) for r in out)

def target_face_z(f, C0):
    """the target's chest face (root space z): 0.03 beyond the tip at the hit, pushed back 0.12 by 52, held to 119"""
    return C0[2] - 0.03 - float(np.interp(f, [47, 48, 49, 50, 52], [0, 0.055, 0.09, 0.11, 0.12]))

def main(repo=False):
    W, K, PR, C0 = frames()
    gap = -(C0[2] - 0.03) + 0.5
    print("CONTACT tip (root space) x %+.3f, %.3f up, %.3f ahead; GAP (root to root) %.3f; the target chest centre at z %.3f" % (C0[0], C0[1] - FLOOR, -C0[2], gap, -gap))
    fist_at = lambda f: hand(W[f])
    look = lambda f: S.look_point(f, C0, lambda g: hand(W[min(g, S.END)]))
    print("\n== KEY FRAMES")
    worst = {}
    for f in sorted(BEATS):
        w = W[f]; t = hand(w); ov = overlaps(w); bad = {k: round(v, 2) for k, v in ov.items() if v > -0.05}
        ye, te = face_err(w, look(f)); lw = {p: round(lowest(w, p) - FLOOR, 3) for p in ("Right Leg", "Left Leg")}
        kn = {p[0]: round(knee(w, p), 2) for p in ("Right Leg", "Left Leg")}
        hp = {p[0]: round(float(np.linalg.norm((sole(w, p) - hip(w, 1 if p[0] == "R" else -1))[[0, 2]])), 2) for p in ("Right Leg", "Left Leg")}
        ch = chest_yaw(w)
        line = "%3d %-15s R tip %.2f up %+.2f ahead %+.2f side" % (f, BEATS[f], t[1] - FLOOR, -t[2], t[0])
        if f < 119: line += " | to chest face %+.2f" % (t[2] - target_face_z(f, C0))
        line += " | chest yaw %+.0f lean %.0f | face err %.0f (yaw %+.0f) | knee R %+.2f L %+.2f | foot-hip R %.2f L %.2f | loose R %.2f L %.2f | soles %+.3f %+.3f" % (
            ch, np.degrees(np.arccos(np.clip(w["Torso"][1, 1], -1, 1))), te, ye, kn["R"], kn["L"], hp["R"], hp["L"], loose(w, "Right Leg"), loose(w, "Left Leg"), lw["Right Leg"], lw["Left Leg"])
        print(line);
        if bad: print("      CLOSE/OVERLAP:", bad)
        for k, v in ov.items(): worst[k] = max(worst.get(k, (-9, 0)), (round(v, 2), f))
    print("\n== closest approach per pair, every visible frame")
    vis = [i for i in range(len(W)) if i not in HIDDEN]
    allov = {}
    for i in vis:
        for k, v in overlaps(W[i]).items():
            if v > allov.get(k, (-9, 0))[0]: allov[k] = (round(v, 3), i)
    for k, v in sorted(allov.items(), key=lambda kv: -kv[1][0]): print("   %-34s %+.3f at %d" % (k, *v))
    LIM = {"Torso(below hip)": 0.25, "Right Leg|Left Leg": 0.04, "Torso(low half)": 0.10, "Head|": -0.02, "Right Arm|Left Arm": -0.02, "Arm|Right Leg": -0.02, "Arm|Left Leg": -0.02}
    print("\n== frames over the limits (visible frames 5..END; 0..4 are the game's InfStance easing out)")
    for k in allov:
        lim = next((v for kk, v in LIM.items() if kk in k), None)
        if lim is None: continue
        over = [i for i in vis if i >= 5 and overlaps(W[i])[k] >= lim]
        if over: print("   %-32s limit %+.2f: %d frames, %s, worst %+.3f" % (k, lim, len(over), ranges(over), max(overlaps(W[i])[k] for i in over)))
    lo2 = [i for i in vis if i >= 5 and max(loose(W[i], p) for p in ("Right Leg", "Left Leg")) >= 0.33]
    if lo2: print("   %-32s limit 0.33: %d frames, %s" % ("leg top outside torso (loose)", len(lo2), ranges(lo2)))
    # ---- per frame: the hand, the chest, knees, soles
    tips = np.array([hand(w) for w in W]); tor = np.array([w["Torso"][:3, 3] for w in W])
    hs = np.r_[0, np.linalg.norm(np.diff(tips, axis=0), axis=1)]; ts = np.r_[0, np.linalg.norm(np.diff(tor, axis=0), axis=1)]
    yaw = np.unwrap(np.array([np.radians(chest_yaw(w)) for w in W])); yr = np.r_[0, np.degrees(np.abs(np.diff(yaw)))]
    print("\n== right hand speed (studs/frame) and chest turn (deg/frame), 37..60")
    for i in range(37, 56): print("   %3d hand %.3f  chest turn %5.1f  torso move %.3f  tip %.2f up %.2f ahead %+.2f side" % (i, hs[i], yr[i], ts[i], tips[i, 1] - FLOOR, -tips[i, 2], tips[i, 0]))
    pin = tips[52:120] - tips[52]; print("\n== hand pinned 52..119: max drift %.3f studs (at %d); 47..52 the push travels %.3f" % (np.linalg.norm(pin, axis=1).max(), 52 + int(np.argmax(np.linalg.norm(pin, axis=1))), np.linalg.norm(tips[52] - tips[47])))
    hold = tips[37:42]; print("   coil hold 37..41: hand moves %.3f max per frame" % hs[38:42].max())
    pk = 41 + int(np.argmax(hs[41:48])); print("   drive: hand peak %.3f at %d, chest turn peak %.1f at %d; at the contact the hand moves %.3f (= %.0f%% of its peak)" % (hs[pk], pk, yr[41:48].max(), 41 + int(np.argmax(yr[41:48])), hs[47], 100 * hs[47] / hs[pk]))
    still = (ts * 60 < 1) & (yr * 60 < 15); print("   torso still share (bodystats rule), all frames %.2f, visible %.2f, 52..119 %.2f" % (still.mean(), still[vis].mean(), still[52:120].mean()))
    kn = [(knee(W[i], p), i, p) for i in vis for p in ("Right Leg", "Left Leg") if lowest(W[i], p) < FLOOR + 0.05 and W[i][p][1, 1] > 0.35]
    print("   knee rule on planted frames: worst %+.3f at %d (%s); frames over 0.10: %d" % (*max(kn)[:2], max(kn)[2], sum(k > 0.10 for k, _, _ in kn)))
    lo = [(lowest(W[i], p) - FLOOR, i, p) for i in vis for p in ("Right Leg", "Left Leg")]
    print("   lowest corner: min %+.3f at %d %s; a planted foot is within 0.02 of the floor on %d of %d frames" % (*min(lo),
          sum(1 for i in vis if min(lowest(W[i], p) for p in ("Right Leg", "Left Leg")) - FLOOR < 0.02), len(vis)))
    sl = []
    for p in ("Right Leg", "Left Leg"):
        so = np.array([sole(w, p) for w in W])
        for i in vis[1:]:
            if so[i, 1] < -2.97 and so[i - 1, 1] < -2.97 and i - 1 not in HIDDEN: sl.append((float(np.linalg.norm((so[i] - so[i - 1])[[0, 2]])), i, p))
    lz = max((loose(W[i], p), i, p) for i in vis for p in ("Right Leg", "Left Leg")); print("   leg top outside the torso box (act's loose): worst %.3f at %d (%s)" % lz)
    print("   planted foot slide: worst %.3f per frame at %d (%s)" % max(sl))
    json.dump([to_clip(W, "InfUltV3")], open("v3_clip.json", "w"))
    vis_W = [W[i] for i in range(37, len(W))]; json.dump([to_clip(vis_W, "InfUltV3vis")], open("v3_vis.json", "w"))
    json.dump({p: {str(f): [round(float(x), 3) for x in v] for f, v in K[p].items()} for p in K}, open("v3_keys.json", "w"), indent=0)
    json.dump({"prints": PR, "C0": C0.tolist(), "gap": gap}, open("v3_meta.json", "w"))
    if repo: run_repo(W)
    return W, K, PR, C0

def run_repo(W):
    here = os.getcwd(); os.chdir(ROOT); sys.path[:0] = ["gold/tools", "gold/anim", "study/masterclass/tools"]
    import r6_clips as RC, flowcheck as FL, smooth as SM, knees as KN, act as AC, bodystats as BS
    for fn in ("v3_clip.json", "v3_vis.json"):
        d = json.load(open(os.path.join(here, fn)))[0]; c = RC.Clip(d)
        print("\n== repo checks on", fn, "%.2f s" % c.length)
        v = FL.check(c)
        for (n, lo, hi, why), x in zip(FL.RULES, v or []): print("   %-40s %7.2f  %s" % (n, x, "ok" if lo <= x <= hi else "FAIL (%s .. %s)" % (lo, hi)))
        e = FL.arms(c); print("   elbow first:", "%d frames %d..%d" % (len(e), e[0][0], e[-1][0]) if e else "none")
        SM.report(c)
        print("   knees.report (share on heel, worst, when):", KN.report(c))
        AC.check([c.pose(i / 60) for i in range(int(round(c.length * 60)) + 1)], fn)
        print("   bodystats:", [(n, round(x, 2)) for n, x in BS.stats(c)])
    os.chdir(here)

if __name__ == "__main__":
    main("--repo" in sys.argv)
