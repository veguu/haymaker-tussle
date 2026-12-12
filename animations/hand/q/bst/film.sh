#!/usr/bin/env bash
# Film a baked Claw Drag clip at real speed (behind + side) and cut its frame sheets: film.sh <Clip> <run|still|carry:S> [runoff]
cd "$(dirname "$0")/../../../.."
CLIP="$1"; SHAPE="$2"; EXTRA="$3"
OUT="design/kits/out/claw_drag"
FF="/c/Users/spicy/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-127043-g5a54fcf75e-win64-gpl/bin/ffmpeg.exe"
rm -rf "$OUT/$CLIP"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 \
  --python animations/hand/q/bst/bst_film.py -- "$OUT/$CLIP" film "$CLIP" "$SHAPE" $EXTRA 2>&1 | grep -E "rendered|rror"
N=$(ls "$OUT/$CLIP"/b_*.jpg | wc -l)
"$FF" -y -loglevel error -framerate 60 -i "$OUT/$CLIP/b_%04d.jpg" -framerate 60 -i "$OUT/$CLIP/s_%04d.jpg" -filter_complex hstack -pix_fmt yuv420p "$OUT/${CLIP}_film.mp4"
STEP=$(( (N - 20) / 24 + 1 ))
for t in s b; do
  "$FF" -y -loglevel error -i "$OUT/$CLIP/${t}_%04d.jpg" -vf "select='gte(n\,18)*not(mod(n-18\,$STEP))',scale=320:-1,tile=8x3" -frames:v 1 "$OUT/${CLIP}_sheet_$t.jpg"
done
echo "FILMED $CLIP $N frames"
