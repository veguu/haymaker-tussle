#!/usr/bin/env bash
# Fist family 1 (2026-12-04): new punches built EXACTLY the way the owner's November picks were (build_round6.sh),
# from takes of the same two recordings that were not used then. Three pick rounds on 2026-12-03 showed that
# generated punches never pass ("a snap", "a thud", "impactful but doesnt sound anything like a punch") and that
# the four November picks always do ("heavy", "impactful"). Log: design/sound_verdicts.json.
#   n1..n4  M1 hits: a weapon swing-to-thud on a recorded body punch, both pitched down 5 % (the m1_hit recipe)
#   f1..f3  finishers: one heavy swing-to-thud alone, pitched down 8 % (the m1_finish recipe)
#   s1, s2  a NEW rung, the punch inside a skill: the finisher's thud pitched down 12 % on a body punch, 0.6 s
# The swing recording holds 21 takes, 3 s apart (thuds at 0.20, 3.21, 6.21 ... 60.22 s); November used 12, 36,
# 39, 48 and 60. Each layer starts 0.02 s before its thud. Dry recordings only. Run from the project folder.
set -e
L="C:/Users/spicy/SFX Library/Sonniss GDC 2026"
CF="$L/344 Audio - Cinematic Fight Vol. 1/FGHTImpt_4 x Punch, Body 02_344 Audio_Cinematic Fight Vol 1.wav"
SW="$L/David Dumais Audio - Melee Weapons Sound Effects Pack 2/SWSH_SWING IMPACTS Quick Heavy Weapon Swing To Thud Impact Var 01_DDUMAIS_MWP2.wav"
O=sfx-lab/family1
mkdir -p "$O"

# mix <name> <length s> <layer>... ; layer = "src|start s|pitch|highpass Hz|lowpass Hz|gain dB|delay ms|fade-out start s"
# (the same chain as build_round6.sh: tanh soft clip 1.2, limiter at 0.89)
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

# --- M1 hits: four unused swing-thuds, each on one of the four body punches
mix n1 0.45 "$SW|3.190|0.95|150|16000|-2|0|0.3" "$CF|2.270|0.95|25|2500|-1|4|0.3"
mix n2 0.45 "$SW|27.225|0.95|150|16000|-2|0|0.3" "$CF|1.230|0.96|25|2500|-1|4|0.3"
mix n3 0.45 "$SW|45.180|0.95|150|16000|-2|0|0.3" "$CF|3.275|0.95|25|2500|-1|4|0.3"
mix n4 0.45 "$SW|15.200|0.95|150|16000|-2|0|0.3" "$CF|0.285|0.97|25|2500|-1|4|0.3"
# --- finishers: one heavy swing-thud alone, pitched down 8 %
mix f1 0.45 "$SW|30.195|0.92|25|16000|0|0|0.3"
mix f2 0.45 "$SW|0.180|0.92|25|16000|0|0|0.3"
mix f3 0.45 "$SW|21.180|0.92|25|16000|0|0|0.3"
# --- the punch inside a skill (new rung): the biggest thuds pitched down 12 %, on a body punch, a little longer
mix s1 0.6 "$SW|30.195|0.88|25|16000|0|0|0.42" "$CF|2.270|0.9|25|2500|-1|4|0.42"
mix s2 0.6 "$SW|27.225|0.88|25|16000|0|0|0.42" "$CF|1.230|0.9|25|2500|-1|4|0.42"
