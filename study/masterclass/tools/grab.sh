# grab.sh <name> <from s> <sheet fps> <columns>x<rows> [crop]: copy Studio's newest recording to out/film/<name>.mp4 and make a contact sheet
cd "$(dirname "$0")/.."
V=$(ls -t "$LOCALAPPDATA"/Roblox/tmp-capture-storage/mcp/*/wob*.mp4 2>/dev/null | head -1)
[ -n "$V" ] || V=$(ls -t "$(cygpath "$LOCALAPPDATA")"/Roblox/tmp-capture-storage/mcp/*/wob*.mp4 | head -1)
cp "$V" "out/film/$1.mp4"
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,duration -of csv "out/film/$1.mp4"
ffmpeg -v error -y -ss "$2" -i "out/film/$1.mp4" -map 0:v:0 -vf "crop=${5:-996:560:294:0},scale=520:-1,fps=$3,tile=$4" -frames:v 1 "out/film/$1.jpg"
