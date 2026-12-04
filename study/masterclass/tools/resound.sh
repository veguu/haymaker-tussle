# resound.sh <film in films/, without .mp4> <sound in out/sfx, without .wav> <new film name>: the same film with a new soundtrack.
# A film from scenefilm.sh is the skill at real speed with sound (its length + 0.9 s), then slow and silent (2.8 times its length),
# so the sound plays for (duration - 0.9) / 3.8 + 0.9 seconds and the rest stays silent. The picture is copied untouched.
# The sound starts 20 ms in, because that is where scenefilm.sh's films have it (measured), so a re-sounded film lines up like the original.
cd "$(dirname "$0")/.."
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "films/$1.mp4")
T=$(awk "BEGIN{print ($D-0.9)/3.8+0.9}")
ffmpeg -v error -y -i "films/$1.mp4" -i "out/sfx/$2.wav" -filter_complex "[1:a]atrim=0:$T,adelay=20:all=1,apad=whole_dur=$D[a]" -map 0:v:0 -map "[a]" -c:v copy -c:a aac -b:a 192k -t "$D" -movflags +faststart "films/$3.mp4"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "films/$3.mp4"
