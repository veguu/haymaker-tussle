"""Calibration ladders on TIME, beside ladder.py's tone dials (body, sub): how hard a sound starts, how long it rings, how long a whoosh lasts.
Written 2026-12-06 for the sound study's next question: what, in numbers, are the owner's repeated notes "no impact" (said 5 times)
and "too sharp and short, like a fist swing" (said 4 times about whooshes for a body movement)?
  python tools/ladder_time.py <label=name> <dial> [<label=name> <dial> ...]     dials: attack, tail, stretch, bright
  attack  = step 4 is the sound as it is; higher steps sharpen the start (a transient shaper: a fast follower over a slow one, raised to
            a power); lower steps soften it the same way. A sound that already swells
            in (the fire hit rises over about 90 ms) changes little on the soft side; a swell by fade was tried and dropped because it
            also removed the low thump at the start, so it changed two things at once.
  bright  = a high shelf at 2.5 kHz, -9 to +9 dB in 3 dB steps (dull to bright), step 4 as it is. The tail is left alone.
  tail    = after the loudest moment, the level is pushed down (shorter, drier) or the quiet end lifted (longer ring), step 4 as it is.
  stretch = the length, pitch kept (ffmpeg atempo), from 0.7 to 2.2 times as long; step 4 as it is.
Every step is matched on the loudness of its loudest 0.4 s (ladder.loud_hit), so only the dial changes. Writes out/ladder/<label>_<dial>_<1..7>.wav
and out/ladder/<out>.json for ladder_page.py. Run with Blender's python from study/masterclass."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder as L

SR = L.SR
ATTACK = [-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75]       # power on fast/slow follower ratio
TAIL = [1.2, 0.7, 0.35, 0, -0.3, -0.6, -0.9]             # power on level-after-peak: >0 cuts the tail, <0 lifts it
STRETCH = [0.6, 0.75, 0.87, 1.0, 1.3, 1.7, 2.2]


def follow(x, attack_ms, release_ms):
    m = np.abs(x).max(1); a = np.exp(-1 / (attack_ms / 1000 * SR)); r = np.exp(-1 / (release_ms / 1000 * SR)); e = np.empty_like(m); v = 0.0
    for i, s in enumerate(m):
        v = (a if s > v else r) * v + (1 - (a if s > v else r)) * s; e[i] = v
    return e + 1e-6


def attack(x, k):
    if k == 0: return x.copy()
    fast, slow = follow(x, 0.5, 40), follow(x, 25, 40)
    g = np.clip((fast / slow) ** k, 10 ** (-18 / 20), 10 ** (18 / 20))
    g = np.convolve(g, np.ones(48) / 48, "same")              # 1 ms smoothing so the gain itself does not click
    if START_ONLY:                                             # only the first 0.1 s after the onset, eased out by 0.2 s: on Impact19 the
        on = int((np.abs(x).max(1) > 0.02 * np.abs(x).max()).argmax())   # whole-sound shaper also lifted the later debris (length 0.36 -> 0.93 s)
        w = np.zeros(len(x)); a, b = on + int(0.1 * SR), on + int(0.2 * SR); w[:a] = 1
        if b > a: w[a:b] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, len(w[a:b])))
        g = 1 + (g - 1) * w
    return x * g[:, None]


START_ONLY = os.environ.get("START_ONLY") == "1"               # round 3 on; round 2 (the fire hit) was built without it


def tail(x, k):
    if k == 0: return x.copy()
    e = follow(x, 1, 30); top = int(e.argmax()); rel = np.clip(e / e[top], 1e-4, 1)
    g = np.ones_like(e); g[top:] = np.clip(rel[top:] ** k, 10 ** (-40 / 20), 10 ** (18 / 20))
    y = x * g[:, None]
    if k < 0:                                                  # a lifted end must still finish: fade the last 15 %
        n = len(y); f = int(n * 0.15); y[n - f :] *= np.linspace(1, 0, f)[:, None]
    return y


def stretch(path, r):
    if r == 1.0: return L.load(path)
    t = 1 / r; chain = []
    while t < 0.5: chain.append("atempo=0.5"); t /= 0.5
    chain.append("atempo=%.4f" % t)
    c = ["ffmpeg", "-v", "error", "-i", path, "-af", ",".join(chain), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)


def length_ms(x):
    e, dt = L.envelope(x); top = int(e.argmax()); live = np.nonzero(e > e[top] * 10 ** (-30 / 20))[0]
    return round((live[-1] - live[0]) * dt * 1000)


if __name__ == "__main__":
    out = sys.argv[1]; book = {}
    for label_name, dial in zip(sys.argv[2::2], sys.argv[3::2]):
        label, name = label_name.split("="); f = name if os.path.exists(name) else "out/sfx/%s.wav" % name; x = L.load(f)
        if dial == "attack": ys = [attack(x, k) for k in ATTACK]; ch = ATTACK
        elif dial == "tail": ys = [tail(x, k) for k in TAIL]; ch = TAIL
        elif dial == "bright":
            ch = [-9, -6, -3, 0, 3, 6, 9]; ys = []
            for db in ch:
                X, fr, n = L.spectrum(x); ys.append(np.fft.irfft(X * L.shelf(fr, 2500, db, high=True)[:, None], n, axis=0)[: len(x)])
        else: ys = [stretch(f, r) for r in STRETCH]; ch = STRETCH
        target = L.loud_hit(x); ys = [y * 10 ** ((target - L.loud_hit(y)) / 20) for y in ys]
        room = 0.89 / max(np.abs(y).max() for y in ys); rows = []
        for i, (c, y) in enumerate(zip(ch, ys), 1):
            y = y * room; p = "out/ladder/%s_%s_%d.wav" % (label, dial, i); L.save(p, y); h = L.hardness(y); s = L.shape(y)
            row = dict(step=i, change=c, file=p, length_ms=length_ms(y), **h, lows_last_ms=s["lows_last_ms"]); rows.append(row)
            print(label, dial, i, row)
        book["%s.%s" % (label, dial)] = rows
    json.dump(dict(ladders=book, orig=4), open("out/ladder/%s.json" % out, "w"), indent=1)
    print("wrote out/ladder/%s.json" % out)
