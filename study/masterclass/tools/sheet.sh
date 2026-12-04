# sheet.sh <recording> <start s> <frames, comma separated> <columns> [slow 5]: stills of one recording at those frames of the scene (60 a second)
cd "$(dirname "$0")/.."; V=out/film/$1.mp4; K=${5:-5}; rm -f out/film/_s_*.jpg; i=0
for f in ${3//,/ }; do t=$(awk "BEGIN{printf \"%.3f\", $2+$f/60*$K}"); ffmpeg -v error -y -ss $t -i $V -map 0:v:0 -frames:v 1 -vf "crop=w=min(iw*0.98\,ih*0.91*16/9):h=ih*0.91:y=0,scale=480:-1,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:fontsize=20:text='$f':x=8:y=8" out/film/_s_$(printf %02d $i).jpg; i=$((i+1)); done
ffmpeg -v error -y -i out/film/_s_%02d.jpg -vf "tile=$4x$(( (i+$4-1)/$4 ))" -frames:v 1 out/film/$1.jpg; rm -f out/film/_s_*.jpg
