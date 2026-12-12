#!/usr/bin/env bash
# Tile look sheets into one board (reading only): tools/tilesheet.sh <out.png> <cols> <tile width> <tile height> <img>...
# Each picture is scaled into its tile and labelled with the frame number found in its name (_fNNN).
set -e
out="$1"; cols="$2"; w="$3"; h="$4"; shift 4
FF="${FFMPEG:-ffmpeg}"
work="$(mktemp -d)"
i=0
for img in "$@"; do
  i=$((i + 1))
  label="$(basename "$img" | sed -n 's/.*_f0*\([0-9][0-9]*\).*/\1/p')"
  "$FF" -y -loglevel error -i "$img" -vf "scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2:white,drawtext=text='${label}':x=8:y=6:fontsize=22:fontcolor=red" "$work/$(printf %02d $i).png"
done
rows=$(( (i + cols - 1) / cols ))
"$FF" -y -loglevel error -framerate 1 -i "$work/%02d.png" -vf "tile=${cols}x${rows}" -frames:v 1 "$out"
echo "$out ($i tiles, ${cols}x${rows}); tiles left in $work"
