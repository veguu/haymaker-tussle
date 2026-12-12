#!/usr/bin/env bash
# Run one q_edit pass on the Moonburst master and print the readout compactly (study/masterclass/tools/q.sh "<edits>" [q_edit options]).
cd "$(dirname "$0")/.."
export FFMPEG="/c/Users/spicy/AppData/Local/Microsoft/WinGet/Packages/yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-N-127043-g5a54fcf75e-win64-gpl/bin/ffmpeg.exe"
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b out/moon5/moonburst5.blend --python-exit-code 1 \
  --python ../../animations/hand/q_edit.py -- "$@" 2>&1 | grep -E "READOUT|FLAG|LOOK|NOTE|rror|Traceback|line [0-9]" | "$PY" -c "
import sys, json
for line in sys.stdin:
    if line.startswith('READOUT'):
        d = json.JSONDecoder().raw_decode(line[8:].strip())[0]
        print('frame', d['frame'], 'between', d.get('between'))
        for k in ('Fighter', 'Target'):
            w = d[k]['where']; L = d[k]['legs']
            print(' ', k, 'hips', w['hips'], 'torso', w['torso_heading_pitch'], 'head', w['head_heading_pitch'], 'deepest', d[k]['deepest'])
            print('    soles', w['sole_L'], w['sole_R'], 'hands R', w['hand_R'], 'L', w['hand_L'])
            print('    legs', {s: (v['plant'], v['socket'], v['knee_lead'], v['sole_low'], v['knee_slide']) for s, v in L.items()}, 'arms', d[k]['arm_slide'])
    else:
        print(line.rstrip())
"
