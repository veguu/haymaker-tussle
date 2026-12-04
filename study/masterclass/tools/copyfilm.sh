# copyfilm.sh: the Studio recordings of fx_copies.py -> one film, each performance at real speed, then half speed
cd "$(dirname "$0")/.."; T="drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7:fontsize=34"; : > out/film/cf.txt; i=0
while IFS='|' read r s d crop name; do
 i=$((i+1)); n=$(printf %02d $i); L="crop=$crop,scale=1280:720:flags=lanczos,$T:text='ORIGINAL':x=w*0.31-text_w/2:y=22,$T:text='MINE':x=w*0.69-text_w/2:y=22,$T:text='$name':x=24:y=h-54"
 ffmpeg -nostdin -v error -y -ss $s -t $d -i out/film/c_$r.mp4 -map 0:v:0 -vf "setpts=(PTS-STARTPTS)/4,$L,fps=60,format=yuv420p" -c:v libx264 -crf 18 -video_track_timescale 30000 out/film/cf_${n}a.mp4
 ffmpeg -nostdin -v error -y -ss $s -t $d -i out/film/c_$r.mp4 -map 0:v:0 -vf "setpts=(PTS-STARTPTS)/2,$L,$T:text='half speed':x=w-text_w-24:y=h-54,fps=60,format=yuv420p" -c:v libx264 -crf 18 -video_track_timescale 30000 out/film/cf_${n}b.mp4
 printf "file 'cf_%sa.mp4'\nfile 'cf_%sb.mp4'\n" $n $n >> out/film/cf.txt
done <<'X'
ABC|1.18|4.9|980:551:302:5|Meteor Crash start
ABC|6.56|6.0|980:551:302:5|Ink swing
ABC|13.04|7.8|980:551:302:5|Ashina Cross
D|0.36|16.6|980:551:302:5|Red cube
E|0.34|26.1|980:551:302:5|Fancy slash
FG|0.34|14.1|980:551:302:5|Shadow Slave
FG|14.96|10.8|980:551:302:5|Sky jump
HL|0.38|11.6|980:551:302:5|TSBG finisher
HL|12.68|11.6|980:551:302:5|Red cube flip
IJK|0.38|7.5|980:551:302:5|Sword swing 1
IJK|8.36|7.5|980:551:302:5|Sword swing 2
IJK|16.36|6.2|980:551:302:5|Naginata heavy
X
ffmpeg -v error -y -f concat -safe 0 -i out/film/cf.txt -c copy "Animation rebuilds.mp4"; rm -f out/film/cf_*.mp4; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "Animation rebuilds.mp4"
