#!/bin/sh
# The Trickster bombs' blind sound round (2026-12-11). Each candidate is played the way the game plays trick_bomb:
# three bangs 0.15 s apart (PopSeconds), each new one fading the last one out over 0.08 s (Sfx.fadeOut in KitFx),
# the third left to ring. Recorded as heard in Studio (Pro Sound Effects) or as found (Sonniss), never pitched.
# Run from this folder. Writes round/A.wav .. round/F.wav and round/KEY.txt (do not open the key before picking).
set -e
mkdir -p round
SONNISS="C:/Users/spicy/SFX Library/Sonniss GDC 2026/Epic Stock Media - Anime Game/EXPLDsgn_Explosion Small Blast Enemy Death Crunchy Boom Cartoon Noisy Crash Impact Delay 03_ESM_AG.wav"
ffmpeg -v error -y -t 1.03 -i "$SONNISS" -ac 2 -ar 48000 bang_sonniss_esm_small_blast_03.wav
# blind letters: the order was shuffled by hand, so the ear's ranking does not show in the letters
set -- \
  A bang_pse_9117982781.wav \
  B bang_pse_9114363528.wav \
  C bang_sonniss_esm_small_blast_03.wav \
  D bang_pse_9114086744.wav \
  E bang_pse_9117982785.wav \
  F bang_pse_9114363540.wav
: > round/KEY.txt
while [ $# -gt 0 ]; do
  L=$1; F=$2; shift 2
  ffmpeg -v error -y -i "$F" -i "$F" -i "$F" -filter_complex \
    "[0]atrim=0:0.23,afade=t=out:st=0.15:d=0.08[a];\
     [1]atrim=0:0.23,afade=t=out:st=0.15:d=0.08,adelay=150|150[b];\
     [2]atrim=0:1.8,afade=t=out:st=1.5:d=0.3,adelay=300|300[c];\
     [a][b][c]amix=inputs=3:normalize=0,apad=pad_dur=0.6" \
    -ar 48000 "round/$L.wav"
  echo "$L $F" >> round/KEY.txt
done
# all six in a row, a second apart, for one listen
ffmpeg -v error -y -i round/A.wav -i round/B.wav -i round/C.wav -i round/D.wav -i round/E.wav -i round/F.wav \
  -filter_complex "[0][1][2][3][4][5]concat=n=6:v=0:a=1" round/ALL_A_to_F.wav
echo done
