"""Re-time a slowed HT_UltReplay take to real speed using the per-frame cutscene clock log.

usage: retime.py <take_raw.mp4> <log.txt> <out_dir> <name> [cut_wall_override]
Writes <out_dir>/<name>_frames/fNNNN.png, <name>_map.json (frame -> cutscene time) and <name>_REALSPEED.mp4.
"""
import json
import os
import subprocess
import sys

import numpy as np

src, logf, out, name = sys.argv[1:5]
W, H = 396, 144

pts = [
    float(x.strip(","))
    for x in subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=pts_time", "-of", "csv=p=0", src],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    if x.strip(",")
]
pts = [float(str(p).strip(",")) for p in pts]
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", src, "-map", "0:v:0", "-fps_mode", "passthrough", "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
    capture_output=True, check=True,
).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
n = min(len(frames), len(pts))
diff = [0.0] + [float(np.abs(frames[i] - frames[i - 1]).mean()) for i in range(1, n)]

log = [tuple(map(float, e.split(":")[:2])) for e in open(logf).read().split()]
lw = np.array([a for a, _ in log])
la = np.array([b for _, b in log])

# the camera cut into the cutscene: biggest frame change in the first 6 s of the video
cands = [i for i in range(1, n) if pts[i] < 6.0]
cut = max(cands, key=lambda i: diff[i])
if len(sys.argv) > 5:
    cut = int(sys.argv[5])
offset = pts[cut] - lw[0]  # video time = wall + offset; first logged replay frame = the cut
at = [float(np.interp(pts[i] - offset, lw, la, left=-1.0, right=la[-1] + (pts[i] - offset - lw[-1]) * 0.1)) for i in range(n)]
print(f"{name}: {n} frames, cut at frame {cut} (pts {pts[cut]:.3f}, diff {diff[cut]:.1f}), offset {offset:.3f}")

fdir = os.path.join(out, f"{name}_frames")
os.makedirs(fdir, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-fps_mode", "passthrough", os.path.join(fdir, "f%04d.png")], check=True)
json.dump({"cut": cut, "offset": offset, "frames": [{"i": i, "pts": pts[i], "at": at[i]} for i in range(n)]},
          open(os.path.join(out, f"{name}_map.json"), "w"), indent=0)

# real-speed: each frame from the cut on is held for the cutscene time until the next one
keep = [i for i in range(cut, n) if at[i] >= 0]
lines = []
for k, i in enumerate(keep):
    nxt = at[keep[k + 1]] if k + 1 < len(keep) else at[i] + 0.1
    dur = max(nxt - at[i], 0.001)
    lines.append(f"file '{os.path.join(fdir, f'f{i + 1:04d}.png').replace(os.sep, '/')}'\nduration {dur:.4f}")
lines.append(f"file '{os.path.join(fdir, f'f{keep[-1] + 1:04d}.png').replace(os.sep, '/')}'")
cl = os.path.join(out, f"{name}_concat.txt")
open(cl, "w").write("\n".join(lines) + "\n")
mp4 = os.path.join(out, f"{name}_REALSPEED.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", cl, "-vf", "fps=30,format=yuv420p",
                "-c:v", "libx264", "-crf", "18", mp4], check=True)
span = at[keep[-1]] - at[keep[0]]
print(f"  kept {len(keep)} frames over {span:.3f} s of cutscene = {len(keep) / max(span, 1e-6):.0f} new images per cutscene-second")
fire = [i for i in keep if 0.0 <= at[i] <= 1.07]
print(f"  fist window 0-1.07: {len(fire)} frames = {len(fire) / 1.07:.0f} per second")
gaps = sorted(at[keep[k + 1]] - at[keep[k]] for k in range(len(keep) - 1))
print(f"  worst cutscene gaps: {[round(g, 3) for g in gaps[-4:]]}")
