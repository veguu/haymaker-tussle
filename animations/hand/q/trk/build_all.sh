#!/usr/bin/env bash
# Rebuilds the four Trickster Roll masters from their recipes, bakes them and runs the checks (animations/hand/q/trk/build_all.sh [Clip...]).
cd "$(dirname "$0")/../../../.."
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
D=animations/hand/q/trk
declare -A END=([TrkT]=38 [TrkTStop]=54 [TrkTBack]=50 [TrkTBackRun]=38)
# feet held to the stance heading after the roll (trk_feet.py FROM BLEND): the R6 steps turned the legs about their length
declare -A FEET=([TrkTStop]="28 6" [TrkTBack]="18 3")
CLIPS="${@:-TrkT TrkTStop TrkTBack TrkTBackRun}"
for c in $CLIPS; do
  echo "== $c"
  "$B" -b --factory-startup --python-exit-code 1 --python $D/trk_setup.py -- $c ${END[$c]} 2>&1 | grep -E "rror|Trace" || true
  "$B" -b $D/$c.blend --python-exit-code 1 --python $D/trk_src.py -- "$(pwd)/$D/${c}_recipe.json" 2>&1 | grep -E "under the floor|pin at|sole at|rror|Trace" || true
  if [ -n "${FEET[$c]}" ]; then "$B" -b $D/$c.blend --python-exit-code 1 --python $D/trk_feet.py -- ${FEET[$c]} 2>&1 | grep -E "FEET|rror" || true; fi
  if [ -f $D/${c}_fix.txt ]; then "$B" -b $D/$c.blend --python-exit-code 1 --python animations/hand/q_edit.py -- "$(cat $D/${c}_fix.txt)" 2>&1 | grep -E "rror|Trace" || true; fi
  "$B" -b $D/$c.blend --python-exit-code 1 --python $D/trk_euler.py 2>&1 | grep -E "EULER|rror" || true
  "$B" -b $D/$c.blend --python-exit-code 1 --python $D/trk_bake.py 2>&1 | grep -E "BAKED|rror" || true
  "$PY" $D/trk_floor.py $c
  "$PY" gold/anim/smooth.py animations/hand/out/${c}_check.json $c 2>&1 | tail -3
  "$PY" gold/anim/knees.py animations/hand/out/${c}_check.json $c 2>&1 | tail -2
done
