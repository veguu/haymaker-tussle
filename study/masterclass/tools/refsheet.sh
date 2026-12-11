#!/usr/bin/env bash
# One reference sheet from a downloaded video at chosen times (reading frames only; nothing is drawn).
#   tools/refsheet.sh <videoId> "<t1 t2 ...seconds>" <out.jpg> [cols] [tile width]
# The video is the one the owner's YouTube helper saved (%TEMP%/claude-yt/<id>/video_lowres.mp4).
set -e
id="$1"; times="$2"; out="$3"; cols="${4:-6}"; w="${5:-320}"; h="${6:-$((w * 9 / 16))}"
FF="${FFMPEG:-ffmpeg}"
src="$TEMP/claude-yt/$id/video_lowres.mp4"
tmp="$(mktemp -d)"
i=0
for t in $times; do
  i=$((i + 1))
  "$FF" -y -loglevel error -ss "$t" -i "$src" -frames:v 1 \
    -vf "scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2" "$tmp/$(printf %02d $i).png"
done
rows=$(( (i + cols - 1) / cols ))
"$FF" -y -loglevel error -framerate 1 -i "$tmp/%02d.png" -vf "tile=${cols}x${rows}" -frames:v 1 "$out"
rm -rf "$tmp"
echo "$out ($i frames: $times)"
