# bloomfilm.sh <recording> <second it starts> <times slowed>: the Bloom film, real speed with sound (tools/bloom_sound.py), then slow
cd "$(dirname "$0")/.."; V=out/film/$1.mp4; S=out/sfx; F="fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7"
piece(){ ffmpeg -v error -y -i $V -i $4 -filter_complex "[0:v:0]trim=start=$ST,setpts=(PTS-STARTPTS)/$1,fps=60,crop=924:520:330:0,scale=1280:720:flags=lanczos,trim=duration=$6,tpad=stop_mode=clone:stop_duration=2,trim=duration=$2$3,format=yuv420p[v]" -map "[v]" -map 1:a -t $2 -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -video_track_timescale 60000 out/film/$5.mp4; }
ST=$2; ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 20 out/sfx/quiet.wav
piece $3 6.5 ",fade=t=out:st=5.5:d=0.9" out/sfx/mix.wav bl_1 5.35
SLOW=$(awk "BEGIN{print $3/2.8}"); piece $SLOW 15.1 ",drawtext=$F:fontsize=26:text='slow':x=24:y=h-48" out/sfx/quiet.wav bl_2 15
printf "file 'bl_1.mp4'\nfile 'bl_2.mp4'\n" > out/film/bl.txt; ffmpeg -v error -y -f concat -safe 0 -i out/film/bl.txt -c copy -movflags +faststart "Bloom.mp4"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 Bloom.mp4
