"""The owner's approved sounds on one page: every sound marked good (liked, picked or kept) in design/sound_verdicts.json, grouped by the kind of moment it was
judged for, with the owner's own words, its source and a play button. Nothing is ranked or judged here.
  python tools/sound_bank.py   ->  out/ladder/bank.html and out/bank.json   (run from study/masterclass with Blender's python)
Made 2026-12-06 after the taste study: a mark means "fits this moment", so the bank is filed by moment, and a new move's candidates start from it."""
import base64, collections, html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verdicts as V

FAMILY = [("Impacts: slams, bursts, landings, hits", ("slam", "smash", "burst", "land", "hit", "spike", "catch", "boom", "explosion", "impact", "fist", "heavy", "m1", "fire")),
          ("Whooshes: leaps, tosses, falls, swings", ("leap", "toss", "fall", "whoosh", "swing", "dash", "claw", "slash")),
          ("Charges and held energy", ("cloud", "charge", "settle", "gather", "beam", "energy", "magic", "light")),
          ("Electric: bolts and sparks", ("bolt", "spark", "zap", "lightning", "thunder")),
          ("Water and splashes", ("water", "splash", "splat", "wave")),
          ("Everything else", ())]
d = V.read(); groups = collections.OrderedDict((n, []) for n, _ in FAMILY); seen = set()
for e in d["entries"]:
    if e["verdict"] not in V.GOOD or not e.get("files"): continue
    for f in e["files"]:
        p = os.path.join(V.ROOT, f)
        if f in seen or not os.path.exists(p): continue
        seen.add(f); base = os.path.basename(f).lower(); kind = base.split("_")[0]; theme = str(e.get("theme", "")).lower()
        fam = next((n for n, keys in FAMILY if any(k == kind or k in theme.split() or k == theme for k in keys)), None) or next((n for n, keys in FAMILY if any(k in base or k in theme for k in keys)), FAMILY[-1][0])
        m = re.search(r"Roblox audio id (\d+) \(([^()]*)\)", e["what"]); n = e.get("numbers", {}).get(f, {})
        groups[fam].append(dict(file=f, date=e["date"], verdict=e["verdict"], what=e["what"], words=e.get("words") or "", rid=m.group(1) if m else "", name=m.group(2) if m else "", seconds=n.get("seconds"), id=e["id"]))
os.makedirs("out/ladder", exist_ok=True); parts = []; total = 0
for fam, items in groups.items():
    if not items: continue
    parts.append("<h2>%s <span>%d</span></h2>" % (html.escape(fam), len(items)))
    for it in sorted(items, key=lambda q: (q["date"], q["id"]), reverse=True):
        mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(V.ROOT, it["file"]), "-ac", "2", "-b:a", "96k", "-f", "mp3", "-"], capture_output=True).stdout
        total += 1
        title = it["name"] or os.path.basename(it["file"])[:-4]
        judged = re.sub(r"^Sorting round \w+, sound \d+: Roblox audio id \d+ \([^()]*\),? ?", "", it["what"])
        parts.append('<div class="s"><button onclick="p(this)">play</button><audio preload="none" src="data:audio/mpeg;base64,%s"></audio><div><b>%s</b>%s<br><i>%s</i><br><small>%s%s &middot; %s &middot; %s</small></div></div>'
                     % (base64.b64encode(mp3).decode(), html.escape(title), (" &middot; %.1f s" % it["seconds"]) if it["seconds"] else "", html.escape(it["words"] or "good"), html.escape(judged[:170]),
                        "", ("Roblox id " + it["rid"]) if it["rid"] else html.escape(it["file"]), it["date"]))
page = """<!doctype html><meta charset="utf-8"><title>Approved sounds</title><style>
body{font:15px/1.45 system-ui,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;background:#16161a;color:#e8e8ec}
h1{font-size:22px}h2{font-size:17px;margin:28px 0 8px;border-bottom:1px solid #333;padding-bottom:4px}h2 span{color:#888;font-weight:400}
.s{display:flex;gap:12px;align-items:flex-start;padding:8px 0;border-bottom:1px solid #24242a}button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid #555;background:#26262e;color:inherit;cursor:pointer;min-width:64px}
button.on{background:#5a3cc8;border-color:#7a5cf0}i{color:#c8b8ff}small{color:#8a8a94}</style>
<h1>Approved sounds: %d</h1><p>Every sound you marked good, filed by the kind of moment you judged it for, newest first. Your own words are in violet. Nothing here is ranked.</p>
%s<script>let cur=null;function p(b){const a=b.nextElementSibling;if(cur&&cur!==a){cur.pause();cur.currentTime=0;cur.previousElementSibling.classList.remove('on')}
if(a.paused){a.currentTime=0;a.play();b.classList.add('on');cur=a;a.onended=()=>b.classList.remove('on')}else{a.pause();b.classList.remove('on')}}</script>""" % (total, "\n".join(parts))
open("out/ladder/bank.html", "w", encoding="utf-8").write(page)
json.dump({fam: [{k: v for k, v in it.items()} for it in items] for fam, items in groups.items() if items}, open("out/bank.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("bank:", total, "sounds |", ", ".join("%s %d" % (fam.split(":")[0], len(items)) for fam, items in groups.items() if items), "| %.1f MB" % (len(page) / 1e6))
