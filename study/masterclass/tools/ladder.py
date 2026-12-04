"""Calibration ladders: seven versions of one sound that change ONE thing in even steps, the original in the middle.
  python tools/ladder.py measure <name ...>          where a sound's energy sits (five bands), how fast it starts, how long its lows last
  python tools/ladder.py build   <label=name ...>    out/ladder/<label>_<dial>_<1..7>.wav + out/ladder/ladder.json
Dials: body = a broad EQ bell round 165 Hz (about 90 to 300 Hz, the thud); sub = a low shelf under 75 Hz (the boom).
Every step is brought back to the loudness of the original, so only the balance changes, never how loud it is.
Names are files in out/sfx (ref/Roblox_Fire_Fury_FireHit, st/gen_s_punch1). Run with Blender's python from study/masterclass."""
import json, os, subprocess, sys, wave
import numpy as np

SR = 48000
EDGES = [20, 90, 300, 1000, 3000, 20000]
BANDS = ["sub <90", "body 90-300", "lowmid 300-1k", "mid 1-3k", "high >3k"]
STEPS = [-9, -6, -3, 0, 3, 6, 9]


def load(name):
    f = name if os.path.exists(name) else "out/sfx/%s.wav" % name
    c = ["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    loud = np.abs(x).max(1)
    on = int((loud > 0.02 * loud.max()).argmax())
    live = np.nonzero(loud > 0.001 * loud.max())[0]
    return x[max(0, on - 96) : live[-1] + 1]


def spectrum(x, pad=SR):
    n = len(x) + pad
    return np.fft.rfft(x, n, axis=0), np.fft.rfftfreq(n, 1 / SR), n


def z(f):
    return np.exp(-1j * 2 * np.pi * f / SR)


def biquad(b, a, f):
    q = z(f)
    return (b[0] + b[1] * q + b[2] * q * q) / (a[0] + a[1] * q + a[2] * q * q)


def bell(f, f0, db, Q):
    A = 10 ** (db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * Q); c = np.cos(w)
    return biquad([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A], f)


def shelf(f, f0, db, high=False):
    A = 10 ** (db / 40); w = 2 * np.pi * f0 / SR; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt(2); r = 2 * np.sqrt(A) * al
    s = -1 if high else 1
    b = [A * ((A + 1) - s * (A - 1) * c + r), s * 2 * A * ((A - 1) - s * (A + 1) * c), A * ((A + 1) - s * (A - 1) * c - r)]
    a = [(A + 1) + s * (A - 1) * c + r, -s * 2 * ((A - 1) + s * (A + 1) * c), (A + 1) + s * (A - 1) * c - r]
    return biquad(b, a, f)


def highpass(f, f0, Q):
    w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * Q); c = np.cos(w)
    return biquad([(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al], f)


def loudness(x):
    """How loud it sounds, roughly as the broadcast standard hears it (lows count less, the presence range a little more). dB"""
    X, f, n = spectrum(x)
    k = np.abs(shelf(f, 1681, 4, high=True) * highpass(f + 1e-9, 38, 0.5)) ** 2
    return 10 * np.log10((np.abs(X) ** 2 * k[:, None]).sum() / n / len(x) + 1e-20)


def bands(x):
    X, f, n = spectrum(x)
    p = (np.abs(X) ** 2).sum(1)
    e = np.array([p[(f >= a) & (f < b)].sum() for a, b in zip(EDGES, EDGES[1:])]) + 1e-20
    return 10 * np.log10(e / e.sum())


def envelope(x, lo=0, hi=0, ms=5):
    X, f, n = spectrum(x)
    g = np.ones_like(f)
    if lo: g[f < lo] = 0
    if hi: g[f >= hi] = 0
    y = np.fft.irfft(X * g[:, None], n, axis=0)[: len(x)]
    k = int(ms / 1000 * SR)
    m = len(y) // k
    return np.sqrt((y[: m * k] ** 2).reshape(m, k, 2).mean((1, 2))), ms / 1000


def shape(x):
    e, dt = envelope(x)
    top = int(e.argmax())
    start = int((e > 0.1 * e[top]).argmax())
    low, _ = envelope(x, hi=300)
    lt = int(low.argmax())
    gone = np.nonzero(low[lt:] < 0.1 * low[lt])[0]
    return dict(seconds=round(len(x) / SR, 2), attack_ms=round((top - start) * dt * 1000), lows_peak_after_ms=round((lt - top) * dt * 1000),
                lows_last_ms=round((gone[0] if len(gone) else len(low) - lt) * dt * 1000))


def apply(x, dial, db):
    X, f, n = spectrum(x)
    H = bell(f, 165, db, 0.8) if dial == "body" else shelf(f, 75, db)
    return np.fft.irfft(X * H[:, None], n, axis=0)[: len(x) + SR // 4]


def save(path, x):
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()


def show(name, x):
    b = bands(x); s = shape(x)
    print("%-34s" % name, "  ".join("%s %5.1f" % (n.split()[0], v) for n, v in zip(BANDS, b)), " | body-mid %+5.1f  sub-body %+5.1f |" % (b[1] - b[3], b[0] - b[1]), s)
    return b, s


if __name__ == "__main__":
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "measure":
        for a in args:
            show(os.path.basename(a), load(a))
    if mode == "build":
        os.makedirs("out/ladder", exist_ok=True)
        book = {}
        for a in args:
            label, name = a.split("=")
            x = load(name); base = loudness(x)
            made = {}
            for dial in ("body", "sub"):
                made[dial] = []
                for db in STEPS:
                    y = apply(x, dial, db)
                    made[dial].append(y * 10 ** ((base - loudness(y)) / 20))
            room = 0.89 / max(np.abs(y).max() for ys in made.values() for y in ys)   # one gain for the sound, so no step clips and step 4 is the same file in both ladders
            for dial, ys in made.items():
                rows = []
                for i, (db, y) in enumerate(zip(STEPS, ys), 1):
                    y = y * room
                    f = "out/ladder/%s_%s_%d.wav" % (label, dial, i); save(f, y)
                    b, s = show("%s %s %d (%+d dB)" % (label, dial, i, db), y)
                    rows.append(dict(step=i, change_db=db, file=f, loudness=round(loudness(y), 1), peak=round(float(np.abs(y).max()), 2),
                                     bands=[round(float(v), 1) for v in b], body_minus_mid=round(float(b[1] - b[3]), 1), sub_minus_body=round(float(b[0] - b[1]), 1), **s))
                book["%s.%s" % (label, dial)] = rows
        json.dump(dict(bands=BANDS, ladders=book), open("out/ladder/ladder.json", "w"), indent=1)
