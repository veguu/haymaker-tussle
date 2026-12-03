"""What a sound is made of, as numbers.  python tools/hear.py <file.wav> [from s] [to s] ...
Prints loudness over time, how soft each start is, where the energy sits, how much is tone and how much is noise, and the notes."""
import sys, wave
import numpy as np

NAMES = "C C# D D# E F F# G G# A A# B".split()


def load(path, a=0.0, b=None):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768
    return x[int(a * sr) : int(b * sr) if b else None], sr


def note(f):
    m = int(round(69 + 12 * np.log2(f / 440)))
    return NAMES[m % 12] + str(m // 12 - 1)


def spectra(x, sr, n=4096, hop=1024):
    win = np.hanning(n)
    return np.array([np.abs(np.fft.rfft(x[i : i + n] * win)) ** 2 for i in range(0, max(1, len(x) - n), hop)]), np.fft.rfftfreq(n, 1 / sr)


def report(x, sr):
    S, F = spectra(x, sr)
    P = S.mean(0) + 1e-15
    tot = P.sum()
    share = lambda lo, hi: 100 * P[(F >= lo) & (F < hi)].sum() / tot  # noqa: E731
    step = int(sr * 0.05)
    env = np.array([np.sqrt((x[i : i + step] ** 2).mean()) for i in range(0, len(x) - step, step)])
    peak = int(env.argmax())
    start = next((i for i in range(peak, -1, -1) if env[i] < 0.1 * env.max()), 0)
    fall = next((i for i in range(peak, len(env)) if env[i] < 0.1 * env.max()), len(env))
    mid = (F > 150) & (F < 8000)
    # flatness: 0 = pure notes, 1 = pure noise. Taken frame by frame where it is loud
    loud = S[S.sum(1) > 0.05 * S.sum(1).max()][:, mid] + 1e-15
    flat = float(np.median(np.exp(np.log(loud).mean(1)) / loud.mean(1)))
    print("  peak %.2f  rises in %.2f s  falls in %.2f s  noise %.3f (0 notes, 1 noise)" % (abs(x).max(), (peak - start) * 0.05, (fall - peak) * 0.05, flat))
    print("  <150 %2d%%  150-500 %2d%%  500-2k %2d%%  2-5k %2d%%  >5k %2d%%" % (share(0, 150), share(150, 500), share(500, 2000), share(2000, 5000), share(5000, 22000)))
    Q = P.copy()
    Q[(F < 160) | (F > 4000)] = 0
    found = []
    while len(found) < 8 and Q.max() > 0.02 * P[mid].max():
        k = int(Q.argmax())
        found.append((note(F[k]), round(100 * Q[k] / P[mid].max())))
        Q[(F > F[k] * 0.96) & (F < F[k] * 1.04)] = 0
    print("  notes:", " ".join("%s(%d)" % v for v in found))
    print("  loudness:", "".join("%d" % min(9, int(9.99 * v / (env.max() + 1e-9))) for v in env))


if __name__ == "__main__":
    path = sys.argv[1]
    cuts = [float(v) for v in sys.argv[2:]] or [0, None]
    for a, b in zip(cuts[::2], cuts[1::2]):
        x, sr = load(path, a, b)
        print("%s  %.2f to %.2f s" % (path.replace("\\", "/").split("/")[-1], a, b or len(x) / sr))
        report(x, sr)
