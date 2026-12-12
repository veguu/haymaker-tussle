"""A ladder between two takes of one held sound: seven blends from nearly all of the first to nearly all of the second, at one loudness.
  python tools/blend_ladder.py <label> <first.wav> <second.wav> <seconds> "<title>" "<what changes>"   ->  out/ladder/<label>_blend_<1..7>.wav and <label>_blend.json
Both takes are cut to their last <seconds> (a charge ends at its peak), so they finish together. Step 4 has them equally loud; each step moves the
balance by 6 dB. Made when one batch of beam charges came out "too high pitched and too smooth" and the next came out almost all low rumble: the target
(a Cero's charge: centre near 1000 Hz, 46 % of its energy under 300 Hz, level fluttering 25 %) lies between the two.
Then: python tools/ladder_page.py out/ladder/<label>_blend.json out/ladder/<label>.html.  Run from study/masterclass with Blender's python."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder, texture

SR = ladder.SR
label, fa, fb, secs, title, what = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6]


def tail(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    live = np.nonzero(np.abs(x).max(1) > 0.003 * np.abs(x).max())[0]; x = x[: live[-1] + 1][-int(secs * SR) :].copy()
    k = int(0.04 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; e = int(0.03 * SR); x[-e:] *= np.linspace(1, 0, e)[:, None]
    return x / 10 ** (ladder.loudness(x) / 20)                              # both at the same loudness before blending


a, b = tail(fa), tail(fb); n = min(len(a), len(b)); a, b = a[-n:], b[-n:]
os.makedirs("out/ladder", exist_ok=True); ys = []
for db in (-18, -12, -6, 0, 6, 12, 18):
    y = a * 10 ** (-db / 40) + b * 10 ** (db / 40); ys.append(y / 10 ** (ladder.loudness(y) / 20))
room = 0.89 / max(np.abs(y).max() for y in ys); rows = []
for i, (db, y) in enumerate(zip((-18, -12, -6, 0, 6, 12, 18), ys), 1):
    f = "out/ladder/%s_blend_%d.wav" % (label, i); ladder.save(f, y * room); t = texture.texture((y * room).mean(1))
    print(texture.line("%s %d (%+d dB)" % (label, i, db), t)); rows.append(dict(step=i, change_db=db, file=f, **{k: round(float(v), 1) for k, v in t.items()}))
json.dump(dict(ladders={label + ".blend": rows}, orig=0, titles={label + ".blend": [title, what]},
               intro="One sound in seven versions, all at the same loudness. Number 1 is almost all of one take, number 7 almost all of the other, and the steps between blend them. There is no 'original' here: choose the one that sounds best, and the range you would accept."),
          open("out/ladder/%s_blend.json" % label, "w"), indent=1)
