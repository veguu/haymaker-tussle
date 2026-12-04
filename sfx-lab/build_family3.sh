#!/usr/bin/env bash
# Fist family 3 (2026-12-04): skill punches that keep their bright part. The owner on s2: "the cutoff drops too quickly, like high
# to low", confirmed to mean the bright part vanishes and only the low thump is left; in Star Crusher's mix s2 lost to the old
# generated punch. s2 pitched BOTH layers down 12 %, which darkens the crack too (1.3 % of its energy over 2 kHz; the picks have
# 2.2 to 2.6). Here only the body punch goes down 12 %; the swing-thud keeps the M1's 5 %, so the crack stays bright over a deep body.
#   s4  the takes of s2 (swing 27.2 s, body 1.2 s)
#   s5  the takes of n3, which the owner called "heavy, like a last hit" (swing 45.2 s, body 3.3 s)
# Run from the project folder.
set -e
L="C:/Users/spicy/SFX Library/Sonniss GDC 2026"
CF="$L/344 Audio - Cinematic Fight Vol. 1/FGHTImpt_4 x Punch, Body 02_344 Audio_Cinematic Fight Vol 1.wav"
SW="$L/David Dumais Audio - Melee Weapons Sound Effects Pack 2/SWSH_SWING IMPACTS Quick Heavy Weapon Swing To Thud Impact Var 01_DDUMAIS_MWP2.wav"
O=sfx-lab/family3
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

mix s4 0.6 "$SW|27.225|0.95|150|16000|-2|0|0.42" "$CF|1.230|0.88|25|2500|-1|4|0.42"
mix s5 0.6 "$SW|45.180|0.95|150|16000|-2|0|0.42" "$CF|3.275|0.88|25|2500|-1|4|0.42"
