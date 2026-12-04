# The fist family (started 2026-12-04)

Punches are BUILT from recordings, the way the owner's November picks were. They are not generated: on 2026-12-03
three pick rounds gave 22 generated takes no yes ("a snap", "a thud instead of a punch impact", "impactful but
doesnt sound anything like a punch"), and the four November picks a yes every time ("heavy", "impactful").
Every verdict, with the owner's words and the measurements: `design/sound_verdicts.json`.

## The recipe

Two recordings from the Sonniss GDC 2026 bundle (`C:\Users\spicy\SFX Library`; licence: commercial use in games, no
attribution, no AI training):

- a weapon swing-to-thud (David Dumais, Melee Weapons 2, "Quick Heavy Weapon Swing To Thud Impact Var 01"): 21 takes,
  3 s apart, thuds at 0.20, 3.21, 6.21 ... 60.22 s;
- four recorded body punches (344 Audio, Cinematic Fight 1, "4 x Punch, Body 02"), thuds near 0.3, 1.2, 2.2 and 3.3 s.

An M1 hit is a swing-thud (lows cut under 150 Hz, 2 dB down) on a body punch (highs cut over 2.5 kHz), both pitched
down 5 %, 0.45 s. A finisher is one swing-thud alone, pitched down 8 %. A skill punch is the M1 recipe pitched down
12 %, 0.6 s. All go through a soft clip and a limiter. Scripts: `build_round6.sh` (November), `build_family1.sh`,
`build_family2.sh` (one-step fixes).

## What a punch measures like (the picks and every yes so far)

Sub-led (under 90 Hz louder than 90-300 Hz by 1 to 7 dB), 2 to 3 % of the energy over 2 kHz, the loudest 0.15 s only
9 to 10 dB under its peak, within 10 dB of the loudest moment for 67 to 111 ms. Tools: `study/masterclass/tools/ladder.py`
(`hardness`), `verdicts.py near <file>`.

## Where each one stands

| File | Rung | The owner |
|---|---|---|
| final/m1_hit_1-3.wav | M1 hit | picked 2026-11-16; "impactful" 2026-12-03 |
| final/m1_finish.wav | finisher | picked; "heavy" |
| final/heavy_hit.wav | heavy hit | picked |
| family1/n4.wav | M1 hit | yes: "impactful. its a little sharp rather than heavy ... not bad at all" |
| family1/n2.wav | M1 hit | yes: "impactful but seems a little muffled" (2 dB more of the swing layer: "same") |
| family2/n1_a.wav | M1 hit | better than n1, which was almost: "too sharp" |
| family1/n3.wav | finisher | yes: "sounds heavy, like a last hit or something" |
| family2/f3_t.wav | finisher | better than f3, which was yes: "a little too cut-off on the drop off point" |
| family1/f2.wav | finisher | better than f1; not judged alone |
| family1/s2.wav | skill punch | yes: "the cutoff drops too quickly, like high to low" (less limiting and a longer tail: both "same"; the note is not understood yet) |
| family2/s3.wav | skill punch | better than s1; not judged alone |
| family1/f1.wav, s1.wav | - | almost: "a muffled explosion". Both use the take at 30.2 s: do not use that take |

## Not done

Nothing here is uploaded to Roblox or in the game. In the practice skills, Star Crusher uses s2 and Ink Rise uses n3
(`study/masterclass/tools/sounds.py`), at the peak where they are exactly as loud as the generated punches they replaced.
