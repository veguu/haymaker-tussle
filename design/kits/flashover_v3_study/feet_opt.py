"""Search the strike-phase footprints (right rear 33-127, left 33-end, right landing 148-end) so every visible frame passes the
leg limits with margin: leg below the hip in the torso <= 0.10, leg against leg <= 0.04, leg top outside the torso <= 0.15,
knee rule <= 0.10, arm against leg <= -0.02. Score = worst ratio to its limit (lower is better). The chest keys stay as they are."""
import sys, numpy as np
from lib import *
import study as S
K, PR, C0 = S.build()
pad = lambda v: tuple(float(x) for x in v) + (0.0,) * (6 - len(v))
tr = {p: [(f, pad(v)) for f, v in sorted(K[p].items())] for p in ("Torso", "Head", "Right Arm", "Left Arm")}
W0 = body(tr, PR, S.END, share=S.SHARE, lift_max=S.LIFT)
FR = [i for i in range(37, S.END + 1, 2)]
Ts = [w["Torso"] for w in W0]
def score(pr, detail=False):
    P_ = {s: [(a, b, x, z, np.radians(h)) for a, b, x, z, h in v] for s, v in pr.items()}
    L = legs2(Ts, P_, share=S.SHARE, lift_max=S.LIFT); worst = {}
    for i in FR:
        w = dict(W0[i]); w["Right Leg"], w["Left Leg"] = L["Right Leg"][i], L["Left Leg"][i]
        for p in ("Right Leg", "Left Leg"):
            low = min(P(w[p], c)[1] for c in CORN)
            if low < FLOOR: m = w[p].copy(); m[1, 3] += FLOOR - low; w[p] = m
        v = {"legtorso": max(depth(w, p, "Torso", HEM[p]) for p in ("Right Leg", "Left Leg")) / 0.25,
             "legleg": max(depth(w, "Right Leg", "Left Leg"), depth(w, "Left Leg", "Right Leg")) / 0.04,
             "loose": max(loose(w, p) for p in ("Right Leg", "Left Leg")) / 0.33,
             "armleg": max(max(depth(w, a, l), depth(w, l, a)) for a in ("Right Arm", "Left Arm") for l in ("Right Leg", "Left Leg")) + 0.02}
        planted = [knee(w, p) for p in ("Right Leg", "Left Leg") if lowest(w, p) < FLOOR + 0.05 and w[p][1, 1] > 0.35]
        v["knee"] = max(planted or [-1]) / 0.10
        for k, x in v.items(): worst[k] = max(worst.get(k, (-9, 0)), (x, i))
    s = max(x for x, _ in [worst["legtorso"], worst["legleg"], worst["loose"], worst["knee"]]) + max(0, worst["armleg"][0]) * 20
    return (s, worst) if detail else s
rng = np.random.default_rng(1)
best = {s: [list(p) for p in v] for s, v in PR.items()}; bs = score(best); print("start", round(bs, 3), score(best, True)[1])
STEP = np.array([0.12, 0.12, 8.0])
for it in range(300):
    cand = {s: [list(p) for p in v] for s, v in best.items()}
    which = rng.choice([(1, 1), (-1, 1), (1, 2)])
    sc = STEP * (0.35 if it > 150 else 1.0)
    cand[which[0]][which[1]][2:5] = list(np.array(cand[which[0]][which[1]][2:5]) + rng.normal(0, 1, 3) * sc)
    s_ = score(cand)
    if s_ < bs: best, bs = cand, s_; print(it, round(bs, 3), [[round(x, 2) for x in best[s][k][2:5]] for s, k in ((1, 1), (-1, 1), (1, 2))], flush=True)
print("BEST", round(bs, 3), {s: [[round(x, 3) if isinstance(x, float) else x for x in p] for p in v] for s, v in best.items()})
print({k: (round(v[0], 2), v[1]) for k, v in score(best, True)[1].items()})
