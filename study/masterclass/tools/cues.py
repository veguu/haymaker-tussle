"""How much is going on in a soundtrack, and can you tell its sounds apart?  python tools/cues.py <file.wav> [from s] [to s]
Prints each sound's start, level and colour, then: sounds a second, share of quiet time, and how different neighbours are."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear

EDGES = [40, 120, 250, 500, 1000, 2000, 4000, 9000]


def study(x, sr, show=True):
    n, hop = 2048, 441
    win = np.hanning(n)
    S = np.array([np.abs(np.fft.rfft(x[i : i + n] * win)) ** 2 for i in range(0, len(x) - n, hop)])
    F = np.fft.rfftfreq(n, 1 / sr)
    B = np.array([S[:, (F >= a) & (F < b)].sum(1) for a, b in zip(EDGES, EDGES[1:])]).T + 1e-12
    level = 10 * np.log10(B.sum(1))
    level -= np.percentile(level, 99.5)  # 0 = the loudest moments
    L = 10 * np.log10(B / B.sum(1).max() + 1e-6)
    flux = np.maximum(0, L[4:] - L[:-4]).mean(1)  # how much louder than 40 ms ago, over every band
    found = []
    for i in range(5, len(flux) - 5):
        if flux[i] == flux[i - 5 : i + 6].max() and flux[i] > 5 and level[min(i + 8, len(level) - 1)] > -32:
            if not found or i - found[-1] > 12:
                found.append(i)
    shapes = []
    for i in found:
        a, b = i + 4, min(i + 24, len(B))
        p = B[a:b].mean(0)
        p = p / p.sum()
        shapes.append(np.sqrt(p))
        if show:
            m = (x[i * hop : i * hop + int(0.25 * sr)] if i * hop < len(x) else x[-100:])
            sp = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2 + 1e-15
            f = np.fft.rfftfreq(len(m), 1 / sr)
            k = (f > 150) & (f < 8000)
            print("  %5.2f s  %4d dB  noise %.2f  %s" % (i * hop / sr, level[a:b].max(), np.exp(np.log(sp[k]).mean()) / sp[k].mean(), " ".join("%2d" % (100 * v) for v in p)))
    apart = [float(np.linalg.norm(a - b)) for a, b in zip(shapes, shapes[1:])]
    sec = len(x) / sr
    print("  %d sounds in %.1f s = %.1f a second | quiet (20 dB under the peak) %d%% of the time | neighbours differ by %.2f (0 same, 1.4 nothing alike)" % (len(found), sec, len(found) / sec, 100 * np.mean(level < -20), np.median(apart) if apart else 0))


if __name__ == "__main__":
    a = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    b = float(sys.argv[3]) if len(sys.argv) > 3 else None
    x, sr = hear.load(sys.argv[1], a, b)
    print(os.path.basename(sys.argv[1]), "(bands: <120, 250, 500, 1k, 2k, 4k, 9k, in %)")
    study(x, sr, "-q" not in sys.argv)
