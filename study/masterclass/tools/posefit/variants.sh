#!/bin/bash
# variants.sh <base.json> <part> <index> <out.png> v1 v2 ... : solid renders of the base pose with one value changed, beside the reference
S="C:/Users/spicy/AppData/Local/Temp/claude/s/537494484287/scratchpad"; cd "$S"
P="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
base=$1; part=$2; idx=$3; out=$4; shift 4
i=0; ins="-i ref_crop.png"; for v in "$@"; do
  "$P" -c "import json; x=json.load(open('$base')); x['pose']['$part'][$idx]=float('$v'); json.dump(x, open('_v$i.json','w'))"
  ("/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python likeref.py -- "$S/_v$i.json" "$S/_v$i.json" "$S/_v$i.png" >/dev/null 2>&1 &)
  ins="$ins -i _v$i.png"; i=$((i+1)); done
n=$i; until [ $(ls _v*.png 2>/dev/null | wc -l) -ge $n ] && sleep 3; do sleep 2; done
labels=""; j=0; for v in "$@"; do labels="$labels[$((j+1))]drawtext=fontfile=arial.ttf:text='$part $idx = $v':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6[l$j];"; j=$((j+1)); done
cp -n "$TEMP/claude-yt/stance/devlo/arial.ttf" . 2>/dev/null
st="[0]"; j=0; for v in "$@"; do st="$st[l$j]"; j=$((j+1)); done
ffmpeg -y -v error $ins -filter_complex "${labels}${st}hstack=$((n+1)),scale=iw*0.75:ih*0.75" "$out"
rm -f _v*.png; echo "$out"
