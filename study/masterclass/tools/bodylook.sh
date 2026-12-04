# bodylook.sh <skill>: checks and a wall of its body from the front right and from the side -> out/w.jpg
cd "$(dirname "$0")/.."; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
"$PY" tools/bodies.py $1 || exit 1; N=$("$PY" -c "import numpy as np;print(len(np.load('out/w.npz')['m']))"); C=$(( (N+1)/2 ))
for v in "r34 1" "270 2"; do set -- $v; "$BL" -b --factory-startup --python tools/posewall.py -- out/w$2.jpg out/w.npz "$(seq -s, 0 $((N-1)))" $1 $C 2>&1 | grep -A5 Traceback; done
ffmpeg -nostdin -v error -y -i out/w1.jpg -i out/w2.jpg -filter_complex vstack=2 out/w.jpg
