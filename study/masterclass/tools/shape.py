"""A sound moment by moment: level (dB under its loudest) and where its energy sits (centre Hz, share under 300 Hz) every 20 ms.  python shape.py <wav> [from s] [to s] ..."""
import subprocess, sys
import numpy as np
p = sys.argv[1]; a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.; b = float(sys.argv[3]) if len(sys.argv) > 3 else 99.
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
x = x[int(a * 48000): int(b * 48000)]; k = 960; n = len(x) // k
e = np.array([np.sqrt((x[i * k:(i + 1) * k] ** 2).mean()) for i in range(n)]) + 1e-9; top = e.max()
print(p.replace("\\", "/").split("/")[-1], "from %.2f s:" % a)
for i in range(n):
    d = 20 * np.log10(e[i] / top)
    if d < -45: continue
    w = x[max(0, i * k - 480): (i + 1) * k + 480]; s = np.abs(np.fft.rfft(w * np.hanning(len(w)))) ** 2; f = np.fft.rfftfreq(len(w), 1 / 48000)
    print("  %4.0f ms  frame %+5.1f  %4.0f dB  centre %5.0f Hz  lows %3.0f%%  %s" % (i * 20, i * 20 / 1000 * 60, d, (s * f).sum() / s.sum(), 100 * s[f < 300].sum() / s.sum(), "#" * int(max(0, 40 + d) / 2)))
