"""How a held or building sound is made: its shape and its texture, as numbers.  python tools/texture.py <file ...>
Made after the owner called four generated beam charges "cheap ... too high pitched and too smooth unlike an actual gathering of powerful energy" (2026-12-04).
  rise        level of the last third against the first third, dB (a charge holds or grows; a burst falls 20 dB or more)
  brighter    how far the centre of the sound climbs from the first third to the last, Hz
  held        seconds within 10 dB of the loudest moment
  centre      where the energy sits, Hz (the Cero's charge: about 1100; the rejected charges: 2700 to 3700)
  lows        share of the energy under 300 Hz, % (weight)
  rough       how much the level flutters 20 to 150 times a second, % of the level (0 = a smooth whine; crackle and growl are rough)
  tone        how far the strongest single pitch stands out of the rest, dB (high = one clean note)
Run with Blender's python."""
import subprocess, sys
import numpy as np

SR = 48000


def load(path, a=None, d=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + (["-t", str(d)] if d else []) + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).astype(float)
    live = np.nonzero(np.abs(x) > 0.003 * np.abs(x).max())[0]
    return x[live[0] : live[-1] + 1]


def texture(x):
    k = SR // 20; n = len(x) // k
    e = np.array([np.sqrt((x[i * k : (i + 1) * k] ** 2).mean()) + 1e-9 for i in range(n)]); c = []
    for i in range(n):
        S = np.abs(np.fft.rfft(x[i * k : (i + 1) * k])) ** 2; f = np.fft.rfftfreq(k, 1 / SR); c.append((f * S).sum() / (S.sum() + 1e-20))
    c = np.array(c); t = max(1, n // 3)
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    m = SR // 1000; env = np.sqrt((x[: len(x) // m * m] ** 2).reshape(-1, m).mean(1))            # level every 1 ms
    E = np.abs(np.fft.rfft(env - env.mean())); fe = np.fft.rfftfreq(len(env), 0.001)
    rough = 100 * np.sqrt((E[(fe >= 20) & (fe < 150)] ** 2).sum() * 2) / len(env) / (env.mean() + 1e-12)
    band = (f > 150) & (f < 12000); w = max(3, int(30 / (f[1] - f[0]))); sm = np.convolve(S, np.ones(w) / w, "same")
    return dict(rise=20 * np.log10(e[-t:].mean() / e[:t].mean()), brighter=c[-t:].mean() - c[:t].mean(), held=(e > e.max() * 10 ** -0.5).sum() / 20, secs=len(x) / SR,
                centre=(f * S).sum() / S.sum(), lows=100 * S[f < 300].sum() / S.sum(), rough=rough, tone=10 * np.log10(sm[band].max() / np.median(sm[band])))


def line(name, t):
    return "%-22s rise %+6.1f  brighter %+6.0f  held %4.2f of %4.2f s | centre %5.0f Hz  lows %3.0f%%  rough %4.1f%%  tone %4.1f dB" % (name[:22], t["rise"], t["brighter"], t["held"], t["secs"], t["centre"], t["lows"], t["rough"], t["tone"])


if __name__ == "__main__":
    import os
    for a in sys.argv[1:]:
        print(line(os.path.basename(a)[:-4], texture(load(a))))
