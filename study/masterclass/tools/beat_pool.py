"""Candidates for each beat of a move from the designed sound packs on this PC (the Sonniss library, already indexed by the listening model).
  python tools/beat_pool.py <folder in out/sfx> <how many per beat>   ->  out/sfx/<folder>/<beat>_<n>.wav and out/sfx/<folder>/sources.json
Why this source: by 2026-12-04 the owner had marked good 31 % of the sounds built from these recordings and 24 % of the sounds inside their downloaded
effect files, against 5 % of Roblox's own library and none of about 30 generated takes.
For each beat it ranks every indexed sound by how well the listening model matches the beat's words, nudged by the taste score trained on the owner's marks
(`verdicts.py taste`), keeps only designed packs (no ambiences, crowds, voices, vehicles) and sounds short enough for the beat, and cuts the best ones out.
The words come from the agreed beat plans (memory sfx-fit-the-move-first). Run from study/masterclass with Blender's python."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser("~/.claude/tools/ear"))
import ear, verdicts as V

BEATS = [  # key, heading|what is on screen, the words, longest useful length in seconds
    ("gather", "Dawn Cannon, the gather|Gold light is pulled into a small star at the hip for about 0.9 s. It should build the whole way and stop dead.", ["magical energy charging up with a rising shimmer", "a power-up rising tone building"], 2.5),
    ("beam", "Dawn Cannon, the beam|A thick white-gold beam opens at once, pushes for about 0.8 s and is gone. One sound.", ["a powerful energy beam firing and holding", "a big laser blast"], 2.5),
    ("toss", "Cube Spike, the toss|A one-stud glowing cube is flicked off the palm. Small and light, a quarter second.", ["a small bright magical blip", "a light flick with a ping"], 0.9),
    ("spike", "Cube Spike, the spike|An open-hand smack on a cube of pure energy. Hard, bright and very short.", ["a hard sharp energy impact", "a bright magical hit"], 1.0),
    ("fall", "Cube Spike, the fall|The cube grows from head-sized to a wall in a third of a second, falling. A rush that swells into the slam.", ["a fast whoosh rising and swelling", "an energy rush building up"], 1.5),
    ("slam", "Cube Spike, the slam|A house-sized block of energy lands flat. The heaviest sound of the move, then cut dead.", ["a huge heavy impact with a hard front and a deep boom", "a massive energy slam"], 2.0),
    ("burst", "Cube Spike, the burst|It turns white-hot and bursts into weightless glowing cubes for half a second.", ["a bright magical burst with glittering sparkles", "an energy explosion shattering into pieces"], 2.0),
    ("catch", "Cube Spike, the catch|The little cube lands back on the palm with a small sparkle.", ["a soft small chime sparkle", "a tiny bell ding"], 1.2),
]
SKIP = ("walla", "ambien", "crowd", "voice", "clock", "car", "dinosaur", "public space", "flip flop", "announcer", "detective", "police", "loop", "historical", "cinema experience", "storm", "nature")

folder, each = sys.argv[1], int(sys.argv[2])
os.makedirs("out/sfx/" + folder, exist_ok=True)
lib = np.load(os.path.expanduser("~/.claude/tools/ear/library.npz"), allow_pickle=True)
F, T, X = [str(f) for f in lib["f"]], lib["t"], lib["v"]
d = V.read(); vec = V.cache(); sc = {"liked": 1.0, "picked": 1.0, "kept": 1.0, "mixed": 0.5, "rejected": 0.0}
known = [(f, sc[e["verdict"]]) for e in d["entries"] if e["kind"] == "single" and e["verdict"] in sc for f in e["files"] if f in vec]
K = np.array([vec[f] for f, _ in known]); y = np.array([v for _, v in known]); mu = K.mean(0); A = K - mu; w = A.T @ np.linalg.solve(A @ A.T + np.eye(len(A)), y - y.mean())
taste = (X - mu) @ w + y.mean()
ok = np.array([not any(s in os.path.basename(os.path.dirname(f)).lower() for s in SKIP) for f in F])
used, out, args = set(), {}, []
for key, head, words, longest in BEATS:
    W = ear.words(*words); s = (X @ W.T).max(1) + 0.15 * taste; n = 0; args.append("@" + head)
    for i in np.argsort(-s):
        a, b = float(T[i][0]), float(T[i][1])
        if not ok[i] or b - a > longest or b - a < 0.08 or (F[i], round(a, 1)) in used: continue
        used.add((F[i], round(a, 1))); n += 1; name = "%s_%d" % (key, n); dst = "out/sfx/%s/%s.wav" % (folder, name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % max(0, a - 0.01), "-t", "%.3f" % (b - a + 0.05), "-i", F[i], "-ac", "2", "-ar", "48000", dst])
        out[name] = dict(pack=os.path.basename(os.path.dirname(F[i])), file=os.path.basename(F[i]), start=round(a, 3), seconds=round(b - a, 2), words=round(float((X[i] @ W.T).max()), 2), taste=round(float(taste[i]), 2))
        args.append(dst); print("%-10s %.2f s  words %.2f  taste %+.2f  %s / %s" % (name, b - a, out[name]["words"], out[name]["taste"], out[name]["pack"][:34], out[name]["file"][:50]))
        if n == each: break
json.dump(out, open("out/sfx/%s/sources.json" % folder, "w"), indent=1)
open("out/sfx/%s/page_args.json" % folder, "w").write(json.dumps(args))
