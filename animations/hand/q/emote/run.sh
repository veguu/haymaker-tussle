#!/usr/bin/env bash
# Fresh master and the emote's keys: animations/hand/q/emote/run.sh <Clip> <look frames>
cd "$(dirname "$0")"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
END=$("$PY" -c "import emote_keys as k; print(k.CLIPS['$1'][1])")
rm -f "$1.blend" "$1.blend1" "$1_journal.md"; rm -f versions/$1_v*.blend
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python-exit-code 1 --python emote_setup.py -- "$1" "$END" > /dev/null 2>&1 || echo SETUP FAILED
bash qe.sh "$1" "$("$PY" emote_keys.py "$1")" --look "$2" --views front,cam
