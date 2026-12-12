#!/usr/bin/env bash
# Films the four Trickster Roll bakes at real speed (behind + side) with a frame sheet each (animations/hand/q/trk/film_all.sh [Clip...]).
cd "$(dirname "$0")/../../../.."
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
FF="/c/Users/spicy/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-127043-g5a54fcf75e-win64-gpl/bin/ffmpeg.exe"
O=design/kits/out/roll
for c in ${@:-TrkT TrkTStop TrkTBack TrkTBackRun}; do
  rm -rf $O/$c
  "$B" -b --factory-startup --python-exit-code 1 --python animations/hand/q/trk/trk_film.py -- $c $O/$c 2>&1 | grep -E "rendered|rror"
  "$FF" -y -loglevel error -framerate 60 -i $O/$c/b_%04d.jpg -framerate 60 -i $O/$c/s_%04d.jpg -filter_complex hstack -pix_fmt yuv420p $O/${c}_film.mp4
  for v in s b; do
    "$FF" -y -loglevel error -i $O/$c/${v}_%04d.jpg -vf "select='between(n\,14\,80)*not(mod(n-14\,2))',scale=240:-1,tile=9x4" -frames:v 1 $O/${c}_sheet_$v.jpg
  done
  echo "filmed $c"
done
