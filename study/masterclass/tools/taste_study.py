"""What separates the sounds the owner marked good from the ones marked bad, and can it be predicted?
  python tools/taste_study.py            (run from study/masterclass with Blender's python)
Reads design/sound_verdicts.json (every sound of the sorting rounds with its measurements) and out/verdicts_heard.npz (the listening model's vector per file).
Part 1: per measurement, how well it alone ranks good above bad (0.5 = useless, 1 = perfect), overall and inside each family of sounds.
Part 2: each round is predicted from the OTHER rounds only, by four predictors; reported as what a filter would have done to that round's page.
Written 2026-12-06 after 20 predictions made by title and creator scored 0 right, 13 partly, 7 wrong."""
import collections, json, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verdicts as V

FAMILY = {"slam": "impact", "smash": "impact", "burst": "impact", "land": "impact", "hit": "impact", "spike": "impact", "catch": "impact", "boom": "impact", "explosion": "impact",
          "leap": "whoosh", "toss": "whoosh", "fall": "whoosh", "whoosh": "whoosh", "swing": "whoosh", "dash": "whoosh",
          "cloud": "charge", "charge": "charge", "settle": "charge", "gather": "charge", "beam": "charge",
          "bolt": "zap", "spark": "zap", "zap": "zap"}
KEYS = ["sub", "body", "lowmid", "mid", "high", "sub_minus_body", "body_minus_mid", "over_2k_pct", "low_tone", "crest", "seconds", "attack_ms", "lows_peak_after_ms", "lows_last_ms"]
d = V.read(); vec = V.cache(); rows = []
for e in d["entries"]:
    if not e["id"].startswith("sort-") or not e["files"]: continue
    f = e["files"][0]; n = e.get("numbers", {}).get(f)
    if not n or f not in vec: continue
    kind = os.path.basename(f).split("_")[0].lower(); m = re.search(r"\(([^()]*) by ([^()]*)\)", e["what"])
    rows.append(dict(round=e["id"].split("-")[1], y={"liked": 1., "mixed": .5, "rejected": 0.}[e["verdict"]], x=np.array([float(n.get(k, 0) or 0) for k in KEYS]), v=vec[f], kind=kind,
                     fam=FAMILY.get(kind, "other"), maker=(m.group(2).strip() if m else "?"), words=e.get("words") or "", file=f))
print("%d sorted sounds with measurements (of %d)" % (len(rows), sum(e["id"].startswith("sort-") for e in d["entries"])))
print("families:", dict(collections.Counter(r["fam"] for r in rows)), "| kinds not placed:", sorted({r["kind"] for r in rows if r["fam"] == "other"})[:30])


def auc(score, y):
    """chance that a good one is ranked above a bad one (oks left out)"""
    g = [s for s, t in zip(score, y) if t == 1]; b = [s for s, t in zip(score, y) if t == 0]
    if not g or not b: return float("nan")
    return float(np.mean([(1. if a > c else .5 if a == c else 0.) for a in g for c in b]))


print("\n== Part 1: one measurement at a time (0.50 = says nothing; over 0.65 or under 0.35 = worth using). Median of good / of bad")
groups = [("all", rows)] + [(fam, [r for r in rows if r["fam"] == fam]) for fam in ("impact", "whoosh", "charge", "zap", "other")]
print("%-20s" % "" + "".join("%-26s" % ("%s (%dg %db)" % (n, sum(r["y"] == 1 for r in rs), sum(r["y"] == 0 for r in rs))) for n, rs in groups))
for i, k in enumerate(KEYS):
    line = "%-20s" % k
    for n, rs in groups:
        g = [r["x"][i] for r in rs if r["y"] == 1]; b = [r["x"][i] for r in rs if r["y"] == 0]
        a = auc([r["x"][i] for r in rs], [r["y"] for r in rs])
        line += "%-26s" % ("%.2f%s %6.1f /%6.1f" % (a, "*" if a == a and abs(a - .5) >= .15 else " ", np.median(g) if g else 0, np.median(b) if b else 0))
    print(line)


def ridge(A, y, lam):
    mu, sd = A.mean(0), A.std(0) + 1e-9; Z = (A - mu) / sd; w = Z.T @ np.linalg.solve(Z @ Z.T + lam * np.eye(len(Z)), y - y.mean())
    return lambda B: ((B - mu) / sd) @ w + y.mean()


def predictors(train):
    y = np.array([r["y"] for r in train]); out = {}
    out["measurements"] = (lambda f: lambda rs: f(np.array([r["x"] for r in rs])))(ridge(np.array([r["x"] for r in train]), y, 30.))
    out["listening model"] = (lambda f: lambda rs: f(np.array([r["v"] for r in rs])))(ridge(np.array([r["v"] for r in train]), y, 30.))
    both = lambda rs: np.hstack([np.array([r["x"] for r in rs]) / 10., np.array([r["v"] for r in rs]) * 8.])
    out["both together"] = (lambda f: lambda rs: f(both(rs)))(ridge(both(train), y, 30.))
    mk = collections.defaultdict(list)
    for r in train: mk[r["maker"]].append(r["y"])
    base = y.mean(); out["maker's record"] = lambda rs: np.array([(sum(mk[r["maker"]]) + base * 3) / (len(mk[r["maker"]]) + 3) if r["maker"] != "?" else base for r in rs])
    # in-family version of the measurement predictor: trained only on the same family when it has 25 or more examples
    fams = {}
    for fam in set(r["fam"] for r in train):
        tr = [r for r in train if r["fam"] == fam]
        if len(tr) >= 25: fams[fam] = ridge(np.hstack([np.array([r["x"] for r in tr]) / 10., np.array([r["v"] for r in tr]) * 8.]), np.array([r["y"] for r in tr]), 30.)
    out["both, same family"] = lambda rs: np.array([float(fams[r["fam"]](both([r]))[0]) if r["fam"] in fams else float(out["both together"]([r])[0]) for r in rs])
    return out


print("\n== Part 2: each round predicted from the other rounds only")
names = ["measurements", "listening model", "both together", "both, same family", "maker's record"]; tot = {n: collections.Counter() for n in names}; aucs = {n: [] for n in names}
for rd in sorted(set(r["round"] for r in rows), key=lambda q: [r["round"] for r in rows].index(q)):
    test = [r for r in rows if r["round"] == rd]; train = [r for r in rows if r["round"] != rd]; P = predictors(train); y = np.array([r["y"] for r in test])
    line = "%-9s %3d sounds, %2d good, %2d bad |" % (rd, len(test), (y == 1).sum(), (y == 0).sum())
    for n in names:
        s = P[n](test); a = auc(s, y); order = np.argsort(-s); half = order[: (len(test) + 1) // 2]
        kept_good = int((y[half] == 1).sum()); kept_bad = int((y[half] == 0).sum())
        tot[n].update(good=int((y == 1).sum()), bad=int((y == 0).sum()), kept_good=kept_good, kept_bad=kept_bad, shown=len(half), all=len(test)); aucs[n].append(a)
        line += " %s %.2f" % (n.split()[0][:7], a)
    print(line)
print("\nIf each sorting page had shown only the better-scored HALF of its sounds:")
for n in names:
    t = tot[n]
    print("  %-20s ranking %.2f | page: %3d sounds instead of %3d | good ones kept %2d of %2d (%2.0f %%) | bad ones removed %3d of %3d (%2.0f %%) | share good on the page %2.0f %% (was %2.0f %%)"
          % (n, np.nanmean(aucs[n]), t["shown"], t["all"], t["kept_good"], t["good"], 100 * t["kept_good"] / t["good"], t["bad"] - t["kept_bad"], t["bad"], 100 * (t["bad"] - t["kept_bad"]) / t["bad"], 100 * t["kept_good"] / t["shown"], 100 * t["good"] / t["all"]))

print("\n== Part 3: the owner's own words on sounds marked bad or ok")
words = collections.Counter()
for r in rows:
    if r["y"] < 1:
        for w in re.findall(r"\(([^)]*)\)", r["words"]):
            for key in ("short", "long", "high", "sharp", "soft", "loud", "quiet", "weak", "delay", "real", "low quality", "muffled", "impact", "hit", "fade", "cut", "weird", "alien", "laser", "light", "small", "big", "bass", "deep", "electric", "metal", "wet", "noise"):
                if key in w.lower(): words[key] += 1
print(dict(words.most_common(18)))

print("\n== Part 4: safe cuts. One measurement, one threshold, inside one family: drop what falls on the bad side, keeping at least 90 % of the good ones.")
print("   'held out' = the threshold was set from the other rounds and then applied to each round it had not seen (the honest number).")


def best_cut(rs, i):
    """(side, threshold, bad removed) that keeps >= 90 % of goods and removes the most bads"""
    g = np.array([r["x"][i] for r in rs if r["y"] == 1]); b = np.array([r["x"][i] for r in rs if r["y"] == 0])
    if len(g) < 5 or len(b) < 5: return None
    lo = np.percentile(g, 10); hi = np.percentile(g, 90); a = (b < lo).sum(); c = (b > hi).sum()
    return ("below", lo, a) if a >= c else ("above", hi, c)


for fam in ("impact", "whoosh", "other"):
    rs = [r for r in rows if r["fam"] == fam]; out = []
    for i, k in enumerate(KEYS):
        cut = best_cut(rs, i)
        if not cut: continue
        side, th, removed = cut; nb = sum(r["y"] == 0 for r in rs); ng = sum(r["y"] == 1 for r in rs)
        kg = kb = tg = tb = 0
        for rd in set(r["round"] for r in rs):
            tr = [r for r in rs if r["round"] != rd]; te = [r for r in rs if r["round"] == rd]; c2 = best_cut(tr, i)
            if not c2: continue
            drop = (lambda v: v < c2[1]) if c2[0] == "below" else (lambda v: v > c2[1])
            for r in te:
                if r["y"] == 1: tg += 1; kg += not drop(r["x"][i])
                if r["y"] == 0: tb += 1; kb += drop(r["x"][i])
        if tg and tb: out.append((kb / tb - (1 - kg / tg), "   %-8s drop %-18s %s %7.1f | all rounds: removes %2d of %2d bad | held out: keeps %2d of %2d good, removes %2d of %2d bad" % (fam, k, side, th, removed, nb, kg, tg, kb, tb)))
    for _, line in sorted(out, reverse=True)[:4]: print(line)
