# pace_sheets.sh <video> <start s> <seconds> <out prefix> [columns 10] [rows 6]
# Every frame of a stretch of video at its own frame rate, tiled into sheets; each still is labelled with its frame
# number inside the stretch and its time in the whole video. Made for counting wind-up, release and aftermath frames.
V=$1; S=$2; D=$3; O=$4; C=${5:-10}; R=${6:-6}
mkdir -p "$(dirname "$O")"; rm -f "${O}"_*.jpg
ffmpeg -v error -y -ss "$S" -t "$D" -i "$V" -an -fps_mode passthrough -vf "scale=256:-2,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=yellow:borderw=2:fontsize=15:text='%{n}  %{pts\:hms\:$S}':x=4:y=4,tile=${C}x${R}:padding=2" "${O}_%02d.jpg"
ls "${O}"_*.jpg | wc -l
