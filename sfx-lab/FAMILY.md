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
| family1/s2.wav | skill punch | yes alone: "the cutoff drops too quickly, like high to low" = the bright part vanishes and only the low thump is left (confirmed). Less limiting and a longer tail: both "same". In Star Crusher's mix it LOST to the old generated punch, and lost again 3 dB louder |
| family2/s3.wav | skill punch | better than s1; not judged alone |
| family1/f1.wav, s1.wav | - | almost: "a muffled explosion". Both use the take at 30.2 s: do not use that take |
| family3/s5.wav | skill punch | WON in Star Crusher's mix against the old generated punch. Only the body goes down 12 %; the crack keeps the M1's 5 % (build_family3.sh). This is the skill punch recipe |
| family3/s4.wav | - | not judged; the same recipe on the dark take, came out as dark as s2 |

The swing take at 27.2 s is the dark one: n2 ("a little muffled"), s2 and s4 all use it (1.3 to 1.5 % of their energy over 2 kHz; the picks have 2.2 to 2.6).

## In the practice skills (`study/masterclass/tools/sounds.py`, version 8)

- Ink Rise: n3, 3 dB louder than the generated punch it replaced. Blind pairs: n3 beat the old punch, +3 beat that, and +6 lost:
  "too loud, could be fine for a huge hit but not a regular one". So +3 is a regular skill punch and +6 is the level of a huge hit.
- Star Crusher: s5 at the old punch's loudness. Blind pairs: the old mix beat s2 (dark, "the bright part vanishes"), n4 and n1 (the sharp
  M1s); s5 beat the old mix. A skill punch needs the deep body AND a bright crack. My own theory (long lows pile up before the next
  sound, so short sharp punches fit) was wrong in every row: when the owner gives a reason, test that reason first.
- A replacement goes in at the old punch's LOUDNESS, not its peak (a family punch is about 7 dB louder at the same peak), and is placed
  by where it starts. `python tools/sounds.py <skill> <dB up> <family file>` builds a trial mix.
- The other skills' main hits are generated and were playing with their lows cut at 60 to 300 Hz; `python tools/sounds.py <skill> 0 lows`
  builds the mix with the cut off (pair round mix3 asks which the owner prefers).

Nothing here is uploaded to Roblox or in the game.
