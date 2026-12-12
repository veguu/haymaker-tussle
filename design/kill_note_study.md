# Kill note study: what gives Valorant's kill banner sounds their impact

Written 2026-12-11 for the private "you knocked someone out" sound (one per class, climbing one step per
knockout in a round up to a 5th). The first round (ring bell, brass stab, glass chime, glockenspiel) was
judged "all of these significantly lack impact". The owner named eight Valorant skins as good impact:
Champions 2021, Reaver, Primordium, Prelude to Chaos, Araxys, Sovereign, Mystbloom, Elderflame.

## Source and method

All eight skins (plus Standard and Oni as controls) came from one video, so the loudness and processing
are the same for every skin: **"Every Valorant Kill Sound - All Skins + Free Download (2026)"** by Woxx,
https://www.youtube.com/watch?v=V3Dm0GkXEjg (12:36, uploaded 2026-04-21). It plays only kill sounds,
one chapter per skin, kills 1 to 5 about 1.6 to 2.1 s apart. Chapter starts used: Standard 0:00, Araxys
0:23, Champions 2021 1:57, Elderflame 4:06, Mystbloom 6:49, Prelude to Chaos 8:22, Primordium 8:54,
Reaver 10:12, Sovereign 11:34. The audio was fetched with yt-dlp into
`%TEMP%\claude-yt\V3Dm0GkXEjg\full.wav` (study material only, not in the project). The owner's helper
wrote `info.txt`. The transcript was refused by YouTube (HTTP 429), but this video has no speech anyway.

Measured with numpy (scripts in the session scratchpad, `kill_an.py` and `kill_an3.py`): kill onsets
from envelope rises, then for each kill the peak level, the time from onset to peak, ring time (from the
peak down to -30 dB), where the energy sits at the hit (±25 ms around the peak) and in the tail
(after +300 ms) across three bands (under 150 Hz, 150 Hz to 2 kHz, over 2 kHz), spectral flatness of
the hit (0 = pure tone, 1 = white noise), stereo width (side/mid RMS), the strongest pitch classes in
the body, and the pitch shift between kills (log-spectrum cross-correlation).

**How far to trust the numbers.** This is a YouTube re-upload (lossy, mixed by the uploader). Kills
overlap each other's tails, and the onset choice is mine, so the first kill in a chapter is cleanest.
Band "energy shares" are energy-weighted, so bass always looks bigger than it sounds: a 0.8 share
under 150 Hz means "a strong low layer is there", not "it sounds like only bass". The kill order (1 to
5) is assumed from the chapter, and it agrees with the rising pitch in every skin. I could not listen;
the instrument names below come from fan descriptions or are my reading of the spectra, and are marked.
Araxys's onsets were the least clear (a swelling layer blurs kill 2), so its row is the weakest.

## The shared skeleton (measured in all eight, and in Standard)

Before the skins one by one, the thing they all share, because it was the clearest result:

- **Every skin plays the same five pitches: E, F#, G, A, then back to E.** The cross-correlation gives
  +2, +1, +2 semitones for kills 1 to 4 in Standard, Champions 2021, Reaver, Prelude to Chaos,
  Sovereign, Mystbloom, Elderflame and Primordium (Araxys partly, its onsets were blurred). Kill 5 does
  not climb another step: it lands back on E (Champions 2021 measured -5.2 semitones from kill 4, i.e.
  A down to E), usually with a fuller chord. So the climb is a minor-scale run (1, 2, b3, 4) that resolves
  home on the fifth kill. This is Riot's house scale for all kill sounds, the skins only change the
  instrument (my reading; consistent in every chapter measured, not confirmed by a Riot source).
- **Kill 5 is a different, bigger event, not just the next step.** Its peak comes late (560 to 985 ms
  after onset in Champions 2021, Prelude, Primordium, Mystbloom, Elderflame, against 85 to 220 ms for
  kills 1 to 4), which means a lead-in or swell into the hit. It rings 2.2 to 3.9 s (kills 1 to 4: 0.7 to
  1.5 s). In Prelude to Chaos the fifth is a run of four hits 0.5 s apart.
- **Kills 1 to 4 are about equally loud.** Peaks stay within about 3 dB of each other; the climb is in
  pitch and (sometimes) layers, not volume. Kill 5 is often a few dB louder in RMS (Primordium -12.5 vs
  -15.8 dB, Elderflame -13.4 vs -18.4 dB) because it is longer and denser, not because its peak is higher.
- **Almost every kill has a second strike.** A repeat 255 to 425 ms after the hit, only 2 to 8 dB down
  (Standard, Champions, Reaver, Primordium, Prelude, Araxys, Sovereign, Mystbloom, Elderflame). It reads
  as a rhythmic "da-DUM" or a loud slap echo, not a faint reverb tail.

## Skin by skin

**Champions 2021.** Peaks at 90 to 115 ms with 53 to 68 % of the hit energy under 150 Hz, then a tail
that turns mid-heavy (52 to 69 % in 150 Hz to 2 kHz). The body is two notes a fifth apart on every kill:
E+B, F#+C#, G+D, A+E+C#, then E+B on kill 5. So it is a power chord (root and fifth), with a low layer
sounding the root an octave or two down (82 Hz E2, 100 Hz G2, 110 Hz A2). Hit flatness 0.04 to 0.11: the
attack is tonal, not a noise click. Width about 0.45. A strong repeat 275 to 395 ms later at only -2 to
-4 dB. Kill 5 peaks at 715 ms (a swell into it) and rings 3.7 s; its high band peaks at 605 ms, i.e. a
bright layer arrives with the swell. Fans call it "peak kill sound" but name no instrument (unconfirmed).
My reading of the spectrum: a big low-tuned synth/brass power chord with a sub drop under it.

**Reaver.** The one built on full major triads: E+G#+B, F#+A#+C#, G+B+D, A+C#+E (parallel major chords
climbing the same E F# G A run). Strongest pitch is high (656 to 1562 Hz, E5 to G6) with a deep layer at
63 to 77 Hz underneath; hit low share 25 to 73 %. Very tonal hit (flatness 0.02 to 0.04), narrow-ish
(width 0.30 to 0.34 for kills 1 to 4, 0.50 on kill 5). Rings 0.8 to 1.0 s, kill 5 2.2 s with a repeat at
+525 ms. Fans: "a deep, resonant thud or rumble with metallic or mechanical hints, sinister and ominous"
(esportfire). My reading: a metallic bell/choir-like chord on top of a sub thud.

**Primordium.** The heaviest of the eight. Peaks -3 to -4 dB (loudest set), RMS -14.7 to -15.8 dB, hit
low share 43 to 81 %, rising across the kills (0.43, 0.65, 0.63, 0.78, 0.81). Dense, cluster-like body
(many pitch classes at once on kills 1 and 4, e.g. A+C#+F#+E+D+C+G), which reads as an inharmonic
metallic/organic mass rather than a clean chord. Each kill is a pair of hits about 0.4 to 0.5 s apart
(the second about 7 dB down). Kill 5: three swelling onsets over 1.5 s into a final G-rooted chord, RMS
up 3 dB, ring 3.4 s. No fan description found (unconfirmed).

**Prelude to Chaos.** The most bass-weighted: 83 to 98 % of hit energy under 150 Hz, tail also 84 to
93 % low. The body is a root plus fifth (E, F#+C#, G+D, A+E) and the body centroid is high (about 3 kHz),
which fits a distorted guitar: a low power chord with gritty upper harmonics. Fans agree: "a metallic
guitar riff on each kill that builds into a musical crescendo by the fifth kill" (esportfire), "distorted
electric guitar". Repeat at +255 to +285 ms, -2 to -6 dB. Kill 5 is four hits 0.5 s apart (peak at
560 ms), ring 3.0 s, with the high band growing in the tail (14 %).

**Araxys.** Narrow (width 0.16 to 0.36, the narrowest set) and mostly single pitches (E, G, A) with a low
layer (hit low share 53 to 79 %). Has the slow swell character: kill 2 and kill 5 peak 1.2 to 1.7 s
after onset, i.e. a riser leading into the hit. Kill 5 body has seven pitch classes, a cluster. Fans:
"otherworldly ... feelings of dread" (dotesports via search). Onsets were hard to split, weakest data.

**Sovereign.** Steady and clean: kills 1 to 4 within 2 dB, hit low share 64 to 80 %, body bright
(centroid about 3 to 3.6 kHz, the brightest bodies in the set together with Prelude), strongest upper
partials at E5/F#6/G5/A4 with a 63 to 84 Hz layer under each. Width 0.48 to 0.75 rising with the kills.
Short ring (0.75 to 0.9 s) for 1 to 4, kill 5 1.65 s. My reading: bright metal/bell partials over a sub
thump, regal and short. No fan description found (unconfirmed).

**Mystbloom.** The widest stereo image (0.66 to 0.96) and a sweet, bright upper layer (E5 659 Hz, F#5
740 Hz, G5 784 Hz, A5 890 Hz carry the melody an octave and more up), with a 69 to 81 Hz low layer. Hit
low share 30 to 60 %, so less sub-dominated than the others. Repeat +270 to +300 ms at only -2 to -3 dB
(the strongest echo). Kill 5 peaks at 880 ms, rings 3.3 s, five pitch classes. My reading: a chime or
bell melody over a soft low bloom, spread wide.

**Elderflame.** The outlier: mid-heavy hits (only 12 to 34 % under 150 Hz, 62 to 79 % in 150 Hz to
2 kHz), slow attacks (peak 195 to 355 ms after onset, so the sound "rolls in"), wide (0.63 to 0.80),
quieter peaks (-10 dB) but long rings (1.1 to 1.2 s). Kill 5 peaks at 985 ms with RMS 5 dB up: a big
swell. Riot's dev post says the dragon sounds were built from animal recordings (walrus and alligator,
per theloadout.com), and fans call it "weighty". My reading: a growl/roar-like, breathy mid layer with
pitch, not a struck instrument. It shows impact can also come from body and a swell, not only sub.

**Controls.** Standard (the default kill sound) has the same skeleton: 83 to 92 % low at the hit,
repeat at +255 to +335 ms, kill 5 ring 3.9 s. Oni (not on the owner's list) matched the pattern too.

## What gives them impact

These are the ingredients that every or nearly every owner-picked skin has, and that our first round of
single clean notes lacked. In order of how clearly the data shows them:

1. **A low layer under the tone, struck at the same instant.** Seven of eight have most of their hit
   energy under 150 Hz, in a layer around 60 to 110 Hz that sounds the root of the chord (E2 82 Hz up to
   A2 110 Hz, climbing with the kills). It is pitched, not a click: hit flatness stays at 0.02 to 0.17.
   A glockenspiel or celesta has almost nothing below 500 Hz, which is the most likely single reason our
   round read as weak (my inference, consistent with the measurements and with "brass in a large hall"
   doing best: brass has a real low body).
2. **A chord, not a note.** Root plus fifth (Champions 2021, Prelude to Chaos), full major triads
   (Reaver) or dense metallic clusters (Primordium, Araxys's fifth). None of the eight is a single sine-like
   note on kills 1 to 4.
3. **A second strike.** A repeat 255 to 425 ms after the hit, only 2 to 8 dB down. It doubles the
   punch and gives a rhythm ("da-DUM").
4. **Short, solid rings for kills 1 to 4.** 0.7 to 1.5 s to -30 dB, with the energy front-loaded (peak
   within 85 to 220 ms). Long enough to feel heavy, short enough to stack.
5. **The fifth is an event.** A swell or lead-in of 0.5 to 1 s into the hit, a fuller chord on the home
   note, 2 to 4 s of ring, often several hits (Prelude: four; Primordium: three swells).
6. **The climb is pitch, not loudness.** Kills 1 to 4 are equal in level; the scale is 1, 2, b3, 4 (E F#
   G A) and kill 5 resolves home to 1 (E).
7. **Width.** Side/mid 0.3 to 0.96: every one is a stereo sound, from narrow (Araxys) to very wide
   (Mystbloom). Our single dry notes were likely narrow (not measured).
8. **Bright detail is small.** Only 1 to 10 % of hit energy is over 2 kHz. The impact is low and mid
   mass, not a sharp click. (A whoosh lead-in only shows clearly on the fifth kills.)

## Prompt ideas (ElevenLabs sound effects)

Notes for using these. ElevenLabs will not reliably hit five exact pitches, so a suggestion (mine, not
tested): generate one strong kill 1 per class, make kills 2 to 4 by pitch-shifting it +2, +3, +5
semitones (the E F# G A run), and generate kill 5 separately as the bigger "home" event, keeping the
class's material. Keep each prompt short and concrete: the struck object, the low layer, the chord, the
second hit, the space. Each prompt below is for kill 1 to 4 unless it says fifth. Our round's evidence:
brass "in a large hall" did best (3 of 4 good) and every small clean tone (glockenspiel, music box,
celesta) was bad, so every prompt names a low layer and a big space.

**Brawler (boxing ring bell)**
1. "Boxing ring bell struck hard once with a deep sub bass punch under it, two quick strikes, heavy metal ring, large arena reverb"
2. "Heavy brass boxing bell hit layered with a low boom drum, power chord tone, short metallic ring, stadium echo"
3. "Huge fight bell clang over a deep cinematic impact thud, double hit, ringing low and wide, arena"
4. Fifth: "Rising whoosh into a massive boxing bell triple ring with a deep cinematic boom and crowd-sized arena echo, long ring out"

**Inferno (brass)**
1. "Low brass power chord stab, trombones and tubas, with a deep sub boom, short and punchy, large concert hall"
2. "Heavy orchestral brass hit with a timpani strike under it, fifth chord, quick second brass stab, big hall reverb"
3. "Fiery low brass blast with a bass drum impact and a short fire whoosh, two hits, wide cinematic hall"
4. Fifth: "Brass swell rising into a huge orchestral brass and timpani chord hit, deep boom, long ringing hall tail"

**Frost (glass and ice)**
1. "Large sheet of thick ice cracking with a deep bass thump under it, crystal glass chord ringing, wide cold cave reverb"
2. "Heavy ice block shattering with a low sub impact and a ringing glass chord, two hits, large icy cavern"
3. "Deep frozen impact boom layered with bright crystal bell chord, short shimmer tail, wide stereo cave"
4. Fifth: "Ice cracking build up into a massive glacier impact with a deep boom and a ringing crystal choir chord, long icy reverb tail"

**Trickster (toy, plinky)**
1. "Big toy piano chord slammed hard with a deep cartoon bass thump under it, springy double hit, large room"
2. "Giant music box chord struck with a low boing and a punchy kick drum, two quick hits, wide reverb"
3. "Toy xylophone power chord with a heavy sub bass impact and a short slide whistle up, playful but punchy, big hall"
4. Fifth: "Rising slide whistle into a huge toy piano and xylophone chord hit with a deep boom and a springy echo, long tail"

Trickster is the riskiest class: the round's worst results were exactly toy-like small tones. If these
still read thin, the toy material should be only the top layer over a clearly heavy low hit (as Mystbloom
puts a bright chime melody over a low bloom).

## What is unconfirmed

- Instrument identities for Champions 2021, Primordium, Sovereign, Mystbloom and Araxys (no fan or Riot
  description found; my readings from the spectra).
- That E F# G A then E is Riot's rule for all kill sounds (consistent in every chapter measured; no Riot
  source found).
- Araxys's per-kill numbers (onsets blurred by a swelling layer).
- Whether the uploader's mix changed the low end (all skins share it, so the comparisons hold, but the
  absolute band shares may not match the game).
- Whether pitch-shifting one ElevenLabs take sounds better than five separate takes (not tried).

## Sources

- Kill sound audio: https://www.youtube.com/watch?v=V3Dm0GkXEjg (Woxx, chaptered per skin)
- Fan descriptions: https://esportfire.com/article/these-valorant-skins-have-the-best-kill-sound
  (Reaver, Prelude to Chaos, Elderflame, Oni); https://www.sportskeeda.com/valorant/5-valorant-skins-best-kill-sounds
  (search snippets only, page refused fetch); Araxys "otherworldly ... dread" from a dotesports snippet
  via web search (page not opened).
- Elderflame sound sources: https://playvalorant.com/en-us/news/dev/breathing-life-into-elderflame/ and
  https://www.theloadout.com/valorant/elderflame-skins-sounds (walrus and alligator recordings; from
  search snippets, pages not opened).
- Reaver dev post (audio built last, on top of the slow, deliberate animations; snippet only):
  https://playvalorant.com/en-us/news/dev/true-to-form-the-story-of-reaver/

## Reaver's fifth kill, measured (2026-12-12, for the owner's "bell drop")

The owner, round kill3: "i want something more dramatic like the valorant ace sound. the baba badum thing. dont just
copy it though, probably the besst reference for this is the reaver ace sound which is like a bell drop which i really
like." Measured from the same video (Reaver chapter 10:12, fifth kill at about 10:18), mono, 20 ms steps:

- A short pickup hit, then 0.2 s later the main hit, the loudest moment of all five kills (-8 dB, against -13 to -17
  for kills 1 to 4), its top at about 1950 Hz.
- A second strong hit 0.6 s after the main one (-13.6 dB).
- Through these hits the strongest high pitch FALLS: 1950, 1560, 1310, 660 Hz, then 300 to 440 Hz by 1.4 s. That is the
  "drop": bell strikes stepping down, not one bell sliding.
- The low layer stays at 43 to 75 Hz the whole time; the sound stays above -23 dB for 2 s, against the steps' 1 s.

So "baba badum": three to four struck hits in about 0.8 s, the pitch stepping down, the main hit the loudest, over a
deep low layer, ringing about 2 s.

## Reaver's whole sequence: how the fifth follows the first four (2026-12-12)

The owner, after round ace1: "the last sound obviously must match the previous sounds as it follows. pls analyze the
entire sequence". Round ace1's fifths were new bell prompts that shared nothing with the class note. Measured (chroma
and a 24-band spectral shape per hit, Reaver chapter):

- Kills 1 to 4: E, F#, G, A, each a major chord on that root; their spectral shapes correlate 0.66 to 0.84 with each
  other (one instrument).
- Kill 5 has three hits 0.65 and 0.58 s apart, and every one is rooted on E, kill 1's note: the fifth goes HOME.
- Hit 1 is the brightest and loudest moment of the sequence (-6.4 dB against -8 to -11.5; centroid 2480 Hz against about
  1000); its shape does not match kill 1 (-0.13), so it is a bright accent on the same root.
- Hit 2 is in between (centroid 1430 Hz, 0.57 to kill 1). Hit 3 matches kill 1's sound (0.78, as close as kill 2 is) and
  is darker (centroid 830 Hz). The "drop" is brightness and register falling while the note stays home.

So the fifth is made of the class's own note, not a new sound: home note three times, bright and loud first, darker
last, then the full ring. Built that way in `study/masterclass/tools/ace_from_note.py` (round ace2).

## Seven skins' fifth kills (2026-12-12)

The owner: "lets analyze more than just reaver, the sample is probably too small. my picks would be champions 2021,
prime, champions 2024, sentinels of light, soveriegn, primordium". Same video and method as Reaver (every hit: root
note by chroma, peak, brightness, spectral likeness to kill 1). Script: scratchpad `seq.py` (not kept).

- Kills 1 to 4 climb +2, +1, +2 semitones in every skin (E F# G A, or G# A# B C# in Champions 2024), each a chord on
  that root, one instrument (likeness to kill 1 mostly 0.6 to 0.9). Our +0 +2 +3 +5 matches.
- The fifth, skin by skin:
  - Champions 2024: back to kill 1's note (G#), a fuller chord, struck twice 0.2 s apart, the loudest of the set
    (-4.8 dB against about -6), likeness to kill 1 0.82 and 0.88.
  - Prime: back to E, struck twice 0.83 s apart, the first brighter (3200 Hz) and the second darker (2260 Hz), then it
    fades darker still; fuller chord than kill 1.
  - Sovereign: back to E, struck three times about 0.3 s apart, then two falling notes (A, G) as it fades.
  - Reaver: back to E, three strikes 0.6 s apart, bright to dark (see above).
  - Sentinels of Light: back to E, once, the same sound as kill 1 (0.80), no louder.
  - Champions 2021: the exception, one more step UP to B (the fifth of E), brighter, single strike.
  - Primordium: the exception, a new dense chord (A# against A), struck twice 0.2 s apart.
- So the common fifth is: the same sound, home on kill 1's note, a fuller or brighter first strike, struck one to
  three times, about as loud as or a little louder than kills 1 to 4.

Why round ace2 sounded "weird and not very melodically pleasing" (the owner): its strikes were at different pitches
(an octave up, a fourth up, home) and each rang on under the next, so notes clashed, and the octave-up strike was a
pitch-shift artefact; none of the seven skins does that. Round ace3 keeps every strike on one note and each new strike
stops the last.

## Round ace3 and the "babam badum" (2026-12-12)

ace3 marks: only Frost, two quick home strikes, good ("8 is pretty good"); the rest ok or bad. The owner: "i think u forgot
the melodic chord progression aspect, like the baba badum thing", then "maybe its more of a babam badum". Measured more
finely (20 ms steps after each fifth starts): Reaver's fifth is two pairs about 0.6 s apart, each a grace hit 50 ms
before the strong one; Champions 2024 moves through G# B D, then E D B, then G# E, then B D F inside 0.8 s, a chord
progression rather than one chord repeated. Reading of chroma at this speed is rough (4096-sample window), so the exact
chords are not confirmed. Round ace4 builds the babam badum from the class note: grace (0.6 gain) then strong hit 0.12 s
later, the second pair at 0.6 s, as four progressions (V to home, same-note pairs, IV and V to home, climb to the octave).

Round ace4 marks: every Inferno version ok, Frost's falling ones (V to home, same pairs, IV V home) bad, Frost's climb
to the octave ok. The owner: "its more of a ba-bum ba-DUM": the first pair soft, the second carries the accent. Round
ace5: first pair at 0.45 and 0.7 gain, plain; second pair at 0.6 and 1.0, the last hit bright and ringing; three of four
progressions end high.

Round ace5 marks: Inferno V then home (grace +5, accent +7, grace +2, accent home, ba-bum soft, ba-DUM bright) good; the
other Inferno high endings ok or bad; every Frost version bad. The owner: "notes toooo high especially the first babum.
also the two babum badum are too far apart so they sound distinct when it should be one whole melody." Round ace6: the
second pair 0.3 s after the first (was 0.6), grace 0.1 s before each accent, and lower first pairs.
