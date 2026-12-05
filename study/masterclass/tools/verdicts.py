"""The owner's verdicts on sounds, measured and listened to, so the next sound can be compared with what they already said.
The log is design/sound_verdicts.json (written by hand or with 'add'); this fills in the numbers and what the listening model hears.

  python tools/verdicts.py measure [all]          measure and listen to every logged file that has no numbers yet (all = again)
  python tools/verdicts.py show [verdict|theme]   the log as a table
  python tools/verdicts.py compare [theme]        liked and picked against rejected, number by number (single sounds only)
  python tools/verdicts.py near <file ...>        a new sound: the logged sounds it most resembles, their verdicts and the owner's words
  python tools/verdicts.py taste <file ...>       a score from the owner's own marks (0 bad, 1 good), for ORDERING candidates, not for judging them:
                                                  left-one-out on the 2026-12-04 sorting round it ranked a good sound above a bad one about 68 % of the time
  python tools/verdicts.py add <id> <verdict> <theme> <rung> "<what>" "<the owner's words>" [file ...]
  python tools/verdicts.py predict "<about>" "<what I expect>" "<why>"     written BEFORE the owner answers
  python tools/verdicts.py outcome <n> "<what the owner said>" <right|partly|wrong>
  python tools/verdicts.py score                  how often the predictions came true

Run with Blender's python, from anywhere."""
import datetime, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/tools/ear"))
import ladder

LOG = os.path.join(ROOT, "design", "sound_verdicts.json")
CACHE = os.path.join(HERE, "..", "out", "verdicts_heard.npz")
PHRASES = ["a punch", "a heavy body blow", "a slap", "a light tap", "a drum", "a deep boom", "an explosion", "a fire explosion", "a whoosh", "a wet splat",
           "ice or glass cracking", "scratching", "an electric zap", "a musical note", "a bell or chime", "a burp", "thunder", "water splashing"]
GOOD, BAD = ("liked", "picked", "kept"), ("rejected",)
SR = ladder.SR


def read():
    return json.load(open(LOG, encoding="utf-8"))


def write(d):
    json.dump(d, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def low_tone(x):
    """How pitched the lows are: 0 = pure noise, strongly negative = one clear note (a drum). Rough."""
    m = x.mean(1); n = 2048; win = np.hanning(n); f = np.fft.rfftfreq(n, 1 / SR); k = (f >= 40) & (f < 400)
    got, weight = [], []
    for i in range(0, max(1, len(m) - n), 512):
        p = np.abs(np.fft.rfft(m[i : i + n] * win))[k] ** 2 + 1e-18
        got.append(10 * np.log10(np.exp(np.log(p).mean()) / p.mean())); weight.append(p.sum())
    return float(np.average(got, weights=weight)) if got else 0.0


def numbers(x):
    b = ladder.bands(x); s = ladder.shape(x)
    X, f, n = ladder.spectrum(x); p = (np.abs(X) ** 2).sum(1)
    rms = np.sqrt((x ** 2).mean())
    return dict(sub=round(float(b[0]), 1), body=round(float(b[1]), 1), lowmid=round(float(b[2]), 1), mid=round(float(b[3]), 1), high=round(float(b[4]), 1),
                sub_minus_body=round(float(b[0] - b[1]), 1), body_minus_mid=round(float(b[1] - b[3]), 1), over_2k_pct=round(float(100 * p[f >= 2000].sum() / p.sum()), 1),
                low_tone=round(low_tone(x), 1), crest=round(float(20 * np.log10(np.abs(x).max() / (rms + 1e-12))), 1), **s)


def heard_all(paths):
    """what the listening model makes of each file: its direction, and the three phrases it fits best"""
    import ear
    W = ear.words(*PHRASES); out = {}
    for p in paths:
        v = ear.hear(ear.load(os.path.join(ROOT, p))); s = W @ v; o = np.argsort(-s)[:3]
        out[p] = (v, ["%s %.2f" % (PHRASES[i], s[i]) for i in o])
    return out


def cache():
    return dict(np.load(CACHE)) if os.path.exists(CACHE) else {}


def measure(again=False):
    d = read(); vec = cache()
    todo = [f for e in d["entries"] for f in e["files"] if again or f not in e.get("numbers", {}) or f not in vec]
    missing = [f for f in todo if not os.path.exists(os.path.join(ROOT, f))]
    todo = [f for f in todo if f not in missing]
    h = heard_all(todo)
    for e in d["entries"]:
        for f in e["files"]:
            if f in h:
                e.setdefault("numbers", {})[f] = numbers(ladder.load(os.path.join(ROOT, f)))
                e.setdefault("heard", {})[f] = h[f][1]; vec[f] = h[f][0]
    write(d); np.savez(CACHE, **vec)
    print("measured", len(todo), "files;", "missing: " + ", ".join(missing) if missing else "none missing")


def rows(d, want=None):
    for e in d["entries"]:
        if want and want not in (e["verdict"], e["theme"], e["rung"]):
            continue
        yield e


def show(want=None):
    d = read()
    for e in rows(d, want):
        print("\n%-9s %s  %s / %s  [%s]%s" % (e["verdict"].upper(), e["date"], e["theme"], e["rung"], e["id"], "" if e["sure"] else "  (files not certain)"))
        print("   " + e["what"])
        if e.get("words"): print('   owner: "%s"' % e["words"])
        for f in e["files"]:
            n = e.get("numbers", {}).get(f)
            if n:
                print("   %-28s sub %5.1f body %5.1f mid %5.1f high %5.1f | sub-body %+5.1f | lows last %4d ms | attack %3d ms | %4.2f s | over 2k %2.0f%% | low tone %5.1f | hears: %s"
                      % (os.path.basename(f)[:28], n["sub"], n["body"], n["mid"], n["high"], n["sub_minus_body"], n["lows_last_ms"], n["attack_ms"], n["seconds"], n["over_2k_pct"], n["low_tone"], "; ".join(e["heard"][f])))


def compare(theme=None):
    d = read(); keys = ["sub", "body", "lowmid", "mid", "high", "sub_minus_body", "body_minus_mid", "over_2k_pct", "low_tone", "crest", "seconds", "attack_ms", "lows_peak_after_ms", "lows_last_ms"]
    sides = {"good": [], "bad": []}
    for e in d["entries"]:
        if e["kind"] != "single" or (theme and e["theme"] != theme): continue
        side = "good" if e["verdict"] in GOOD else "bad" if e["verdict"] in BAD else None
        if side: sides[side] += list(e.get("numbers", {}).values())
    print("single sounds%s: %d liked or picked, %d rejected\n%-20s %22s %22s" % (" (" + theme + ")" if theme else "", len(sides["good"]), len(sides["bad"]), "", "liked: low / mid / high", "rejected: low / mid / high"))
    for k in keys:
        g = np.array([n[k] for n in sides["good"]]); b = np.array([n[k] for n in sides["bad"]])
        q = lambda a: "%7.1f %7.1f %7.1f" % tuple(np.percentile(a, [10, 50, 90])) if len(a) else "-"
        apart = "  <-- apart" if len(g) and len(b) and (np.percentile(g, 10) > np.percentile(b, 75) or np.percentile(g, 90) < np.percentile(b, 25)) else ""
        print("%-20s %22s %22s%s" % (k, q(g), q(b), apart))


def near(paths):
    d = read(); vec = cache(); import ear
    known = [(f, e) for e in d["entries"] for f in e["files"] if f in vec]
    V = np.array([vec[f] for f, _ in known]); W = ear.words(*PHRASES)
    for p in paths:
        v = ear.hear(ear.load(p)); n = numbers(ladder.load(p)); s = V @ v; h = W @ v
        print("\n== %s\n   sub %.1f body %.1f mid %.1f high %.1f | sub-body %+.1f | lows last %d ms | attack %d ms | %.2f s | hears: %s"
              % (p, n["sub"], n["body"], n["mid"], n["high"], n["sub_minus_body"], n["lows_last_ms"], n["attack_ms"], n["seconds"], "; ".join("%s %.2f" % (PHRASES[i], h[i]) for i in np.argsort(-h)[:3])))
        for i in np.argsort(-s)[:6]:
            f, e = known[i]
            print('   %.2f  %-9s %-28s %s' % (s[i], e["verdict"], os.path.basename(f)[:28], ('"' + e["words"][:90] + '"') if e.get("words") else e["what"][:90]))


if __name__ == "__main__":
    mode, a = (sys.argv[1] if len(sys.argv) > 1 else "show"), sys.argv[2:]
    today = datetime.date.today().isoformat()
    if mode == "measure": measure(bool(a))
    if mode == "show": show(a[0] if a else None)
    if mode == "compare": compare(a[0] if a else None)
    if mode == "near": near(a)
    if mode == "taste":
        import ear
        d = read(); vec = cache(); score = {"liked": 1.0, "picked": 1.0, "kept": 1.0, "mixed": 0.5, "rejected": 0.0}
        known = [(f, score[e["verdict"]], e) for e in d["entries"] if e["kind"] == "single" and e["verdict"] in score for f in e["files"] if f in vec]
        X = np.array([vec[f] for f, _, _ in known]); y = np.array([v for _, v, _ in known]); mu = X.mean(0); A = X - mu
        w = A.T @ np.linalg.solve(A @ A.T + np.eye(len(A)), y - y.mean()); mine = A @ w + y.mean()
        print("trained on %d marked sounds (%d good, %d ok, %d bad)" % (len(y), (y == 1).sum(), (y == 0.5).sum(), (y == 0).sum()))
        out = []
        for p in a:
            v = ear.hear(ear.load(p)); s = float((v - mu) @ w + y.mean()); sim = X @ v
            g = max((i for i in range(len(y)) if y[i] == 1), key=lambda i: sim[i]); b = max((i for i in range(len(y)) if y[i] == 0), key=lambda i: sim[i])
            out.append((s, "%5.2f (above %3.0f %% of the marked sounds)  %-26s nearest good: %s %.2f | nearest bad: %s %.2f" % (s, 100 * (mine < s).mean(), os.path.basename(p)[:26], os.path.basename(known[g][0])[:-4][:26], sim[g], os.path.basename(known[b][0])[:-4][:26], sim[b])))
        for s, line in sorted(out, reverse=True): print(line)
    if mode == "add":
        d = read(); d["entries"].append(dict(id=a[0], date=today, verdict=a[1], theme=a[2], rung=a[3], kind="single" if a[6:] else "words only", sure=True, what=a[4], words=a[5] or None, reading=[], files=a[6:], source="chat " + today))
        write(d); measure()
    if mode == "predict":
        d = read(); d["predictions"].append(dict(n=len(d["predictions"]) + 1, date=today, about=a[0], expect=a[1], why=a[2], outcome=None, right=None)); write(d); print("prediction", len(d["predictions"]))
    if mode == "outcome":
        d = read(); p = d["predictions"][int(a[0]) - 1]; p["outcome"], p["right"] = a[1], a[2]; write(d)
    if mode == "score":
        d = read(); done = [p for p in d["predictions"] if p["right"]]
        for p in d["predictions"]: print("%2d %-7s %s -> expected: %s%s" % (p["n"], p["right"] or "open", p["about"], p["expect"], (" | owner: " + p["outcome"]) if p["outcome"] else ""))
        if done: print("\n%d of %d right, %d partly" % (sum(p["right"] == "right" for p in done), len(done), sum(p["right"] == "partly" for p in done)))
