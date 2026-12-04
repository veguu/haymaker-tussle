# pairshow.sh <name> <title> [middle height] [width] [view]: original beside mine, real speed, then half speed   -> copies/film/<name>.mp4
cd "$(dirname "$0")/.."; mkdir -p copies/film; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; rm -rf out/pr_$1; "$BL" -b --factory-startup --python tools/pairbody.py -- out/pair_$1_a.npz out/pair_$1_b.npz out/pr_$1 ${5:-215} ${4:-11} ${3:-0} 2>&1 | grep -A4 Traceback
T="drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7:fontsize=30"
L="$T:text='ORIGINAL':x=20:y=16,$T:text='MINE':x=660:y=16,$T:text='$2':x=(w-text_w)/2:y=h-50"
ffmpeg -v error -y -framerate 60 -i out/pr_$1/%04d.jpg -vf "$L,format=yuv420p" -r 60 -crf 18 -video_track_timescale 30000 out/pr1_$1.mp4; ffmpeg -v error -y -framerate 30 -i out/pr_$1/%04d.jpg -vf "$L,$T:text='half speed':x=w-text_w-20:y=h-50,format=yuv420p" -r 60 -crf 18 -video_track_timescale 30000 out/pr2_$1.mp4
printf "file '$PWD/out/pr1_$1.mp4'\nfile '$PWD/out/pr2_$1.mp4'\n" | sed "s#/c/#C:/#" > out/pr_$1.txt; ffmpeg -v error -y -f concat -safe 0 -i out/pr_$1.txt -c copy copies/film/$1.mp4; rm -f out/pr1_$1.mp4 out/pr2_$1.mp4; ls copies/film/$1.mp4
