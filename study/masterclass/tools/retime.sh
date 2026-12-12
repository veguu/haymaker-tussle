# retime.sh <film in films/, without .mp4> <sound in out/sfx, without .wav> <new film name> <from:to:times ...>
# A PACING TEST, not a finished film: the same footage with some stretches slowed, so a new timing of a move can be judged with its sound
# before anybody re-animates it. Each piece is "first frame:last frame:how many times longer" at 60 frames a second, in order and without gaps,
# e.g.  0:75:1 75:100:1.5 100:118:3.5 118:148:2 148:192:1 . Slowed pieces are blended between frames. The last frame is held 0.9 s.
# HOLD=2 in the environment holds the last frame 2 s instead (for a sound that rings on). The sound starts 20 ms in, like every other film here. The picture carries the words "pacing test".
# Every piece is cut to EXACTLY its length in frames (2026-12-05): the blending filter silently drops the end of each piece it slows (57 frames for
# 63), so the picture ran 4, then 10, then 13 frames ahead of the frames the sounds were placed on, and the owner heard the last one as "a little delayed".
# The script prints the frame each piece starts on: place sounds from those numbers, and look at a frame sheet of one late event before trusting them.
cd "$(dirname "$0")/.."
SRC="films/$1.mp4"; SND="out/sfx/$2.wav"; OUT="films/$3.mp4"; shift 3
F="fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=white:borderw=3:bordercolor=black@0.7"
G=""; L=""; N=0; CUM=0; AT=0
for P in "$@"; do
  IFS=':' read -r A B K <<<"$P"
  S=$(awk "BEGIN{print $A/60}"); E=$(awk "BEGIN{print $B/60}"); CUM=$(awk "BEGIN{print $CUM+($B-$A)*$K}"); END=$(awk "BEGIN{print int($CUM+0.5)}"); LEN=$((END-AT))
  echo "source frames $A to $B, $K times longer: film frames $AT to $END"
  if [ "$K" = "1" ]; then X="fps=60"; else X="minterpolate=fps=60:mi_mode=blend"; fi
  G="$G[0:v]trim=start=$S:end=$E,setpts=$K*(PTS-STARTPTS),tpad=stop_mode=clone:stop_duration=0.5,$X,trim=end_frame=$LEN,setpts=PTS-STARTPTS[v$N];"; L="$L[v$N]"; N=$((N+1)); AT=$END
done
D=$(awk "BEGIN{print $AT/60+${HOLD:-0.9}}")
ffmpeg -v error -y -i "$SRC" -i "$SND" -filter_complex "${G}${L}concat=n=$N:v=1:a=0,tpad=stop_mode=clone:stop_duration=${HOLD:-0.9},drawtext=$F:fontsize=22:text='pacing test, slowed footage':x=24:y=h-44,format=yuv420p[v];[1:a]atrim=0:$D,adelay=20:all=1,apad=whole_dur=$D[a]" -map "[v]" -map "[a]" -t "$D" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -select_streams v -of csv=p=0 "$OUT"
