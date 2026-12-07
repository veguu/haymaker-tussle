"""Cut the first take out of a library file that holds several (a 'x5' file, or a cloth foley run), as its own wav.
  python tools/first_take.py <out folder in out/sfx> <name>=<file> ...
A take ends where the level stays 45 dB under its loudest for 150 ms. Run from study/masterclass with Blender's python."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder as L

out = "out/sfx/" + sys.argv[1]; os.makedirs(out, exist_ok=True)
for a in sys.argv[2:]:
    name, f = a.split("=", 1); x = L.load(f); k = L.SR // 200                        # 5 ms windows
    e = np.sqrt((x[: len(x) // k * k] ** 2).reshape(-1, k, 2).mean((1, 2))); top = e.max(); quiet = e < top * 10 ** (-45 / 20)
    end = len(e)
    for i in range(int(np.argmax(e > top * 0.1)), len(e) - 30):
        if quiet[i : i + 30].all(): end = i; break
    y = x[: end * k]; L.save("%s/%s.wav" % (out, name), y); print(name, round(len(y) / L.SR, 2), "s of", round(len(x) / L.SR, 2))
