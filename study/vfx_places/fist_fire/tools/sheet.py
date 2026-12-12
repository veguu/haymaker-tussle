"""Still sheet from a re-timed take: one still every STEP s of cutscene time, labelled with time and beat.

usage: sheet.py <dir> <name> <out.png> [step] [t_end] [cols] [width]
"""
import json
import os
import subprocess
import sys

d, name, outp = sys.argv[1:4]
step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
t_end = float(sys.argv[5]) if len(sys.argv) > 5 else 1.15
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 6
width = int(sys.argv[7]) if len(sys.argv) > 7 else 640
m = json.load(open(os.path.join(d, f"{name}_map.json")))
fr = [f for f in m["frames"] if f["i"] >= m["cut"] and f["at"] >= 0]


def beat(t):
    if t < 0.12:
        return "catch"
    if t < 0.30:
        return "over-shoulder burn"
    if t < 0.52:
        return "dash"
    if t < 0.82:
        return "punch - low lick"
    if t < 1.07:
        return "punch - heat"
    return "boom - fist out"


tmp = os.path.join(d, f"_{name}_sheet")
os.makedirs(tmp, exist_ok=True)
font = "C\\:/Windows/Fonts/arialbd.ttf"
paths = []
k = 0
t = 0.0
while t <= t_end + 1e-6:
    best = min(fr, key=lambda f: abs(f["at"] - t))
    src = os.path.join(d, f"{name}_frames", f"f{best['i'] + 1:04d}.png")
    label = f"{t:.2f} s  {beat(t)}  (frame at {best['at']:.3f})"
    dst = os.path.join(tmp, f"s{k:03d}.png")
    vf = (f"scale={width}:-2,drawbox=x=0:y=0:w=iw:h=30:color=black@0.65:t=fill,"
          f"drawtext=fontfile='{font}':text='{label}':x=8:y=7:fontsize=18:fontcolor=yellow")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, dst], check=True)
    paths.append(dst)
    k += 1
    t = round(t + step, 4)
rows = (len(paths) + cols - 1) // cols
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "s%03d.png"),
                "-vf", f"tile={cols}x{rows}:padding=4:color=white", "-frames:v", "1", outp], check=True)
print(outp, len(paths), "stills")
