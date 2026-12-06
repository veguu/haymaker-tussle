"""burst_curve.py: measure how fast an impact effect in a VIDEO reaches its size. Measurement only, draws nothing.

For a short window of a video it compares every frame with the frame before the hit and counts the pixels that got
much brighter (the effect). It prints, frame by frame from the contact, the lit area and the reach (the radius that
holds 90 % of the lit pixels, measured from the effect's own centre on its biggest frame), each as a share of its
largest value. A burst reaches most of its reach in one or two frames; a swell takes many.

  python -I burst_curve.py <video> <start seconds> <seconds> [x y w h crop] [threshold 0-255, default 60]
"""
import subprocess
import sys

import numpy as np

video = sys.argv[1]
start = float(sys.argv[2])
length = float(sys.argv[3])
crop = [int(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else None
threshold = int(sys.argv[8]) if len(sys.argv) >= 9 else 60

probe = subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", video],
    capture_output=True, text=True, check=True,
).stdout.strip().split(",")
width, height = int(probe[0]), int(probe[1])
num, den = probe[2].split("/")
fps = float(num) / float(den)
filters = []
if crop:
    filters.append("crop=%d:%d:%d:%d" % (crop[2], crop[3], crop[0], crop[1]))
    width, height = crop[2], crop[3]
filters.append("format=gray")
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length), "-i", video, "-vf", ",".join(filters), "-f", "rawvideo", "-"],
    capture_output=True, check=True,
).stdout
count = len(raw) // (width * height)
frames = np.frombuffer(raw[: count * width * height], dtype=np.uint8).reshape(count, height, width).astype(np.int16)

base = frames[0]
lit = (frames - base) > threshold
area = lit.reshape(count, -1).sum(axis=1)
peak = int(area.argmax())
# contact = the first frame whose lit area is at least a tenth of the largest
contact = int(np.argmax(area >= max(area[peak] * 0.1, 30)))
ys, xs = np.nonzero(lit[peak])
cx, cy = xs.mean(), ys.mean()
reach = []
for i in range(count):
    fy, fx = np.nonzero(lit[i])
    if len(fx) < 10:
        reach.append(0.0)
        continue
    d = np.sqrt((fx - cx) ** 2 + (fy - cy) ** 2)
    reach.append(float(np.percentile(d, 90)))
top_reach = max(reach) or 1.0
top_area = float(area.max()) or 1.0
print("%s  %.0f fps  contact at %.3f s  biggest frame %+d after contact" % (video.replace("\\", "/").split("/")[-1], fps, start + contact / fps, peak - contact))
print("frame   ms   area%  reach%")
for i in range(max(contact - 1, 0), min(contact + 16, count)):
    print("%+4d  %4.0f   %4.0f   %4.0f" % (i - contact, (i - contact) * 1000.0 / fps, area[i] / top_area * 100, reach[i] / top_reach * 100))
