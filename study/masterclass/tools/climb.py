"""Knockout note climbs: one chosen take pitch-shifted to five steps (+0 +2 +3 +5 +7 semitones), each cut to 1.4 s,
played in a row so the owner hears the whole climb. Pitch by ffmpeg rubberband (length kept).
  python climb.py <out dir> <trimmed wav> ..."""
import os, subprocess, sys

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
STEPS = [0, 2, 3, 5, 7]
for src in sys.argv[2:]:
    name = os.path.basename(src)[:-4]
    parts = []
    for i, st in enumerate(STEPS):
        p = os.path.join(out, f"_{name}_{i}.wav")
        ratio = 2 ** (st / 12)
        af = f"rubberband=pitch={ratio:.6f}:transients=crisp,atrim=0:1.4,afade=t=out:st=1.2:d=0.2,apad=whole_dur=1.4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "48000", "-ac", "2", p], check=True)
        parts.append(p)
    lst = os.path.join(out, f"_{name}.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(out, f"climb_{name}.wav")], check=True)
    for p in parts + [lst]:
        os.remove(p)
    print("ok", name)
