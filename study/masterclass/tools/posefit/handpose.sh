#!/bin/bash
# handpose.sh <pose.json> <out.png> : reference | solid render | 50/50 blend with wireframe, same fixed camera
S="C:/Users/spicy/AppData/Local/Temp/claude/s/537494484287/scratchpad"; cd "$S"
P="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python likeref.py -- "$S/$1" "$S/$1" "$S/_hp_r.png" >/dev/null 2>&1
"$P" overlay.py "$1" _hp_w >/dev/null 2>&1
ffmpeg -y -v error -i ref_crop.png -i _hp_r.png -i _hp_w_proof.png -filter_complex "[0]split[a][a2];[1]split[r][r2];[2]scale=384:540[w];[a2][r2]blend=all_mode=average[b];[a][r][b][w]hstack=4" "$2"
echo "$2"
