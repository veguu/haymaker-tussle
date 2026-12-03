# mixcheck.sh <skill> <seconds>: build the sound of one skill and print how busy, loud and different it is
cd "$(dirname "$0")/.."; export PYTHONIOENCODING=utf-8; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
"$PY" tools/sounds.py $1 && ffmpeg -v error -y -i out/sfx/$1.wav -ac 1 -ar 44100 out/sfx/m1.wav && "$PY" tools/cues.py out/sfx/m1.wav 0 $2
ffmpeg -hide_banner -nostats -i out/sfx/$1.wav -af ebur128=framelog=quiet:peak=sample -f null - 2>&1 | awk '/I:/{i=$2} /Peak:/{p=$2} END{print i,"LUFS, peak",p}'
