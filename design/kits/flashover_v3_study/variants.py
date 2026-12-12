"""Try drive variants: chest turn keys 37-47, coil arm out, drive arm out/slide, the guard; print the flow numbers that matter."""
import sys, os, json, importlib, numpy as np
from lib import *
import study as S, measure as M
sys.path[:0] = [os.path.join(ROOT, p) for p in ("gold/tools", "gold/anim", "study/masterclass/tools")]
here = os.getcwd(); os.chdir(ROOT)
import r6_clips as RC, flowcheck as FL, smooth as SM
os.chdir(here)
BASE = {f: S.TORSO[f] for f in S.TORSO}
def run(name, turns=None, coil=None, arm=None, guard=None):
    S.TORSO.clear(); S.TORSO.update(BASE)
    if turns:
        for f, t in turns.items():
            v = list(S.TORSO.get(f, S.interp_torso(BASE, f))); v[0] = t; S.TORSO[f] = tuple(v)
    S.DRIVE_ARM_COIL.clear(); S.DRIVE_ARM_COIL.update(coil or {34: 25, 37: 25, 40: 26, 42: 26})
    S.DRIVE_ARM.clear(); S.DRIVE_ARM.update(arm or {44: (18, -0.08), 45: (4, -0.19), 46: (-10, -0.29)})
    S.GUARD.clear(); S.GUARD.update(guard or {44: (68, 10, 0), 47: (86, 6, 0), 50: (88, 6, 0)})
    W, K, PR, C0 = M.frames()
    c = RC.Clip(to_clip(W[37:], "v"))
    v = FL.check(c); tips = np.array([hand(w) for w in W]); hs = np.r_[0, np.linalg.norm(np.diff(tips, axis=0), axis=1)]
    yaw = np.unwrap([np.radians(chest_yaw(w)) for w in W]); yr = np.r_[0, np.degrees(np.diff(yaw))]
    pk = 40 + int(np.argmax(hs[40:48]))
    print("%-10s flow %s | hand %s | chest %s | hand peak %d, at 47 %.2f of it | C0 %.2f ahead" % (name, [round(x, 2) for x in v],
          " ".join("%.2f" % x for x in hs[41:50]), " ".join("%.0f" % x for x in yr[40:51]), pk, hs[47] / hs[pk], -C0[2]))
    return W
if __name__ == "__main__":
    T1 = {37: -66, 39: -67, 40: -68, 41: -69.5, 42: -68, 43: -62.5, 44: -54.5, 45: -43.5, 46: -28.5, 47: -9.5}
    run("base")
    T2 = {37: -66, 39: -67, 40: -67.5, 41: -66, 42: -60.5, 43: -52.5, 44: -41.5, 45: -26.5, 46: -7.5, 47: 12}
    run("ramp7", T2)
    run("ramp7w", T2, coil={34: 38, 37: 38, 40: 40, 42: 40}, arm={44: (32, -0.08), 45: (18, -0.19), 46: (0, -0.29)})
    run("ramp7w+g", T2, coil={34: 38, 37: 38, 40: 40, 42: 40}, arm={44: (32, -0.08), 45: (18, -0.19), 46: (0, -0.29)}, guard={44: (60, 10, 0), 47: (72, 8, 0), 49: (88, 6, 0), 51: (90, 6, 0)})
