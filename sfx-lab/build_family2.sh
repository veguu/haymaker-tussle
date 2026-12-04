#!/usr/bin/env bash
# Fist family 2 (2026-12-04): ONE-STEP fixes for the owner's notes on family 1 (pick round punch4, design/sound_verdicts.json).
# Each fix changes one thing, to be heard as a before/after pair.
#   n1_a  n1 was "too sharp"                         -> the swing-thud layer 2 dB quieter under the body punch
#   n2_a  n2 "seems a little muffled"                -> the swing-thud layer 2 dB louder
#   f3_t  f3 "a little too cut-off on the drop off"  -> 0.6 s long instead of 0.45, so its own ring is not cut
#   s2_a  s2 "the cutoff drops too quickly"          -> 3 dB less level into the clip and limiter (less ducking after the hit)
#   s2_b  the same note, the other reading           -> 0.85 s long instead of 0.6
#   s3    s1 was "still like an explosion" (and f1)  -> the skill punch from another take, the one called "heavy, like a last hit"
# f1 and s1 shared the biggest take (30.2 s), which is the explosion; it is not used again. Run from the project folder.
set -e
L="C:/Users/spicy/SFX Library/Sonniss GDC 2026"
CF="$L/344 Audio - Cinematic Fight Vol. 1/FGHTImpt_4 x Punch, Body 02_344 Audio_Cinematic Fight Vol 1.wav"
SW="$L/David Dumais Audio - Melee Weapons Sound Effects Pack 2/SWSH_SWING IMPACTS Quick Heavy Weapon Swing To Thud Impact Var 01_DDUMAIS_MWP2.wav"
O=sfx-lab/family2
mkdir -p "$O"

# mix <name> <length s> <layer>... ; layer = "src|start s|pitch|highpass Hz|lowpass Hz|gain dB|delay ms|fade-out start s"
mix() {
	local name=$1 len=$2
	shift 2
	local ins=() f="" lab="" i=0
	for spec in "$@"; do
		IFS='|' read -r src st pitch hp lp g dl fo <<<"$spec"
		ins+=(-ss "$st" -i "$src")
		f+="[$i]atrim=0:$len,asetpts=N/SR/TB,aresample=48000,asetrate=48000*$pitch,aresample=48000,aformat=channel_layouts=stereo,highpass=f=$hp,lowpass=f=$lp,volume=${g}dB,afade=t=in:d=0.002,afade=t=out:st=$fo:d=0.15,adelay=$dl:all=1[l$i];"
		lab+="[l$i]"
		i=$((i + 1))
	done
	ffmpeg -hide_banner -loglevel error -y "${ins[@]}" -filter_complex \
		"${f}${lab}amix=inputs=$i:normalize=0,asoftclip=type=tanh:param=1.2,alimiter=limit=0.89:attack=1:release=80,atrim=0:$len,afade=t=out:st=$(awk -v l=$len 'BEGIN{print l-0.12}'):d=0.12" \
		-ar 48000 "$O/$name.wav"
	echo "$name.wav"
}

mix n1_a 0.45 "$SW|3.190|0.95|150|16000|-4|0|0.3" "$CF|2.270|0.95|25|2500|-1|4|0.3"
mix n2_a 0.45 "$SW|27.225|0.95|150|16000|0|0|0.3" "$CF|1.230|0.96|25|2500|-1|4|0.3"
mix f3_t 0.6 "$SW|21.180|0.92|25|16000|0|0|0.42"
mix s2_a 0.6 "$SW|27.225|0.88|25|16000|-3|0|0.42" "$CF|1.230|0.9|25|2500|-4|4|0.42"
mix s2_b 0.85 "$SW|27.225|0.88|25|16000|0|0|0.65" "$CF|1.230|0.9|25|2500|-1|4|0.65"
mix s3 0.6 "$SW|45.180|0.88|25|16000|0|0|0.42" "$CF|3.275|0.9|25|2500|-1|4|0.42"
