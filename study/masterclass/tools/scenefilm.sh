# scenefilm.sh <film name> <recording> <second it starts> <times slowed> <seconds long> <sound>: real speed with sound, then slow without
cd "$(dirname "$0")/.."; V=out/film/$2.mp4; F="fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7"; ST=$3
piece(){ ffmpeg -v error -y -i $V -i $4 -filter_complex "[0:v:0]trim=start=$ST,setpts=(PTS-STARTPTS)/$1,fps=60,crop=w=min(iw*0.98\,ih*0.91*16/9):h=ih*0.91:y=0,scale=1280:720:flags=lanczos,trim=duration=$6,tpad=stop_mode=clone:stop_duration=2,trim=duration=$2$3,format=yuv420p[v]" -map "[v]" -map 1:a -t $2 -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -video_track_timescale 60000 out/film/$5.mp4; }
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 40 out/sfx/quiet.wav
L=$5; T=$(awk "BEGIN{print $L+0.9}"); FO=$(awk "BEGIN{print $L-0.1}"); piece $4 $T ",fade=t=out:st=$FO:d=0.8" out/sfx/$6.wav sf_1 $L
K=$(awk "BEGIN{print $4/2.8}"); SL=$(awk "BEGIN{print $L*2.8}"); piece $K $SL ",drawtext=$F:fontsize=26:text='slow':x=24:y=h-48" out/sfx/quiet.wav sf_2 $SL
printf "file 'sf_1.mp4'\nfile 'sf_2.mp4'\n" > out/film/sf.txt; ffmpeg -v error -y -f concat -safe 0 -i out/film/sf.txt -c copy -movflags +faststart "films/$1.mp4"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "films/$1.mp4"
