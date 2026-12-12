# moon_sheet.sh <step>: tiles out/moon/sheet/f*.png (every <step>th frame, from moon_blender.py ... sheet <step>) into labelled sheets out/moon/sheet_<n>.jpg
cd "$(dirname "$0")/../out/moon"; S=${1:-6}; mkdir -p seq; i=0
for f in $(ls sheet | sort); do cp "sheet/$f" "seq/$(printf %03d $i).png"; i=$((i+1)); done
F="fontfile='C\:/Windows/Fonts/arialbd.ttf':fontcolor=black:fontsize=24"; n=0
while [ $((n*24)) -lt $i ]; do ffmpeg -v error -y -start_number $((n*24)) -i seq/%03d.png -vf "drawtext=$F:text='%{expr\:(n+$((n*24)))*$S}':x=8:y=8,tile=2x12" -frames:v 1 sheet_$n.jpg; n=$((n+1)); done; ls sheet_*.jpg
