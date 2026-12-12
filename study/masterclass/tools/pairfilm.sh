# pairfilm.sh <name> <original clip> <start> <my clip> <start> <times slowed> <seconds shown> <title>: original and mine side by side, real speed, then slow
cd "$(dirname "$0")/.."
F="fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7"
make(){ # out, speed-up, seconds, extra text
ffmpeg -v error -y -i "out/film/$O.mp4" -i "out/film/$M.mp4" -filter_complex "
[0:v:0]trim=start=$OS,setpts=(PTS-STARTPTS)/$2,fps=30,crop=924:520:330:0,scale=960:540:flags=lanczos,drawtext=$F:fontsize=30:text='$T':x=20:y=16[a];
[1:v:0]trim=start=$MS,setpts=(PTS-STARTPTS)/$2,fps=30,crop=924:520:330:0,scale=960:540:flags=lanczos,drawtext=$F:fontsize=30:text='MINE':x=20:y=16[b];
[a][b]hstack,trim=duration=$3,setpts=PTS-STARTPTS$4,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -crf 18 -video_track_timescale 30000 "out/film/$1.mp4"; }
N=$1 O=$2 OS=$3 M=$4 MS=$5 K=$6 D=$7 T=$8
make "${N}_1" "$K" "$D" ""
SK=$(awk "BEGIN{print $K/3}"); SD=$(awk "BEGIN{print $D*3}")
make "${N}_2" "$SK" "$SD" ",drawtext=$F:fontsize=24:text='slow':x=20:y=h-40"
