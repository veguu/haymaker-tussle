"""Moonburst sounds: from the search (tools/moon_search.luau's JSON, saved to out/sfx/moon2/search.json) to the pool to record.
Per beat, up to N candidates: the owner's good creators first, then by search rank; real-life recordings (foley) left out by title,
and lengths that cannot fit the beat left out. Writes out/sfx/moon2/pool.lua (the Studio player's list) and pool.json.
  python tools/moon_pool.py [N]      (Blender's python, from study/masterclass)"""
import json, os, re, sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 18
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "sfx", "moon2")
rows = [r for r in json.load(open(os.path.join(HERE, "search.json"), encoding="utf-8")) if "id" in r]
FOLEY = re.compile(r"foley|field|record|real|ambien|footstep|door|car\b|water|rain|wind\b|bird|crowd|voice|scream|music|song|loop|beat|piano|guitar|ui\b|click|button|notification", re.I)
LEN = {"charge": (0.9, 4.5), "throw": (0.25, 2.0), "clash": (0.5, 3.0), "burst": (1.2, 7.0), "twinkle": (0.6, 4.0)}
pool, used = [], set()
for beat, (lo, hi) in LEN.items():
    c = [r for r in rows if r["beat"] == beat and not FOLEY.search(r.get("title") or "") and lo <= (r.get("dur") or 0) <= hi]
    c.sort(key=lambda r: (not r.get("good"), r["rank"], r["word"]))
    n = 0
    for r in c:
        if r["id"] in used: continue
        used.add(r["id"]); n += 1
        name = "%s_%s" % (beat, re.sub(r"[^a-z0-9]+", "_", (r.get("title") or "x").lower()).strip("_")[:28])
        pool.append({"name": name, "id": r["id"], "beat": beat, "title": r.get("title"), "artist": r.get("artist"), "dur": r.get("dur"), "word": r["word"], "rank": r["rank"], "good": r.get("good")})
        if n >= N: break
    print(beat, len(c), "fit,", n, "taken")
json.dump(pool, open(os.path.join(HERE, "pool.json"), "w", encoding="utf-8"), indent=1)
open(os.path.join(HERE, "pool.lua"), "w", encoding="utf-8").write("local P = {\n" + "".join('{"%s",%d},\n' % (p["name"], p["id"]) for p in pool) + "}\n")
print(len(pool), "in the pool")
