# What the words did: a log of generated-sound prompts against the owner's marks

Started 2026-12-11 for the knockout notes (design/kill_mark_plan.md). The owner, the same day: "gotta get better at
CHOOSING the right sounds and prompting for them. cuz ik it has the potential but the results have been poor so far".

Every generated round goes here: the exact prompts, the settings, what changed from one prompt to the next (one word
at a time), and after the owner sorts, how each changed word did, with counts. The next round's prompts are written
from this file. Every take is also logged one by one in `design/sound_verdicts.json`.

## What was known before this log

- About 30 ElevenLabs takes judged before 2026-12-11; 1 good. Their prompts were long piles of adjectives, several
  pulling against each other ("Hard punch to the chest, heavy deep body thump, muffled, close-mic, dry"), with vague
  words ("anime", "powerful", "exaggerated") and often two events at once. They used the older model (v2).
- The three AI sounds the owner liked in the game (fire_launch, bruiser_quake, bruiser_tackle) came from Adobe
  Firefly, not ElevenLabs.
- ElevenLabs' own guide for `eleven_text_to_sound_v3` (read through the connector): short, one sentence or a
  fragment; name the sound concretely; add texture, pitch or transient; name the space if relevant; no visual or
  cinematic words; one sound per generation; the default length is usually right.

## Round kill1 (2026-12-11): your own knockout note, four classes

Model `eleven_text_to_sound_v3`, prompt influence 0.3 (the default), length automatic, 4 takes per prompt, 8 credits
a take, 384 credits in all. Leading silence trimmed, cut to 3 s with a 0.3 s fade, nothing else done to them.
Takes in `study/masterclass/out/sfx/kill1/` (raw) and `kill1t/` (trimmed); sort page `out/picks/kill1.html`.

For each class, prompt a is the base; b changes only the space; c changes one word of the sound itself.

| take | prompt |
|---|---|
| bell_a | Boxing ring bell, single strike, bright metallic ding ringing out, close-mic |
| bell_b | Boxing ring bell, single strike, bright metallic ding ringing out, in a large arena |
| bell_c | Boxing ring bell, single soft strike, warm metallic ding ringing out, close-mic |
| brass_a | Single short brass stab, trumpet and french horn, played hard, bright, close-mic |
| brass_b | Single short brass stab, trumpet and french horn, played hard, bright, in a large hall |
| brass_c | Single short brass stab, trumpet and french horn, played softly, warm, close-mic |
| chime_a | Single crystal glass chime, one clear high note, long shimmering ring, close-mic |
| chime_b | Single crystal glass chime, one clear high note, long shimmering ring, in a large hall |
| chime_c | Single celesta note, one clear high note, long shimmering ring, close-mic |
| glock_a | Single toy glockenspiel note, bright plinky metallic tone, short ring, close-mic |
| glock_b | Single toy glockenspiel note, bright plinky metallic tone, short ring, in a large hall |
| glock_c | Single music box note, bright plinky metallic tone, short ring, close-mic |

**Measured before the owner heard them** (my numbers, not judgements):
- Every prompt gave a single strongly pitched sound. None clipped and none was silent.
- The bell takes all sit near C#7, about 2,200 Hz, with a ring of about 1.3 to 1.7 s.
- The brass takes wander in pitch from 83 to 703 Hz, and several have a low fundamental: the least steady of the four.
- My onset counter heard more than one hit in nine takes: brass_a2, brass_c3, chime_b2, chime_b3, chime_b4, chime_c3,
  glock_b2, glock_b3, glock_b4. Most of them are "large hall" takes, so it may be echo rather than a second note.
  The counter has not been checked against the owner's ears, so nothing was cut on it.

**Owner's marks (2026-12-11):** 7 good, 14 ok, 27 bad of 48. Their words: "all of these significantly lack
impact, pls look at valorant kill banners like champs 21, reaver, primordium, prelude, araxys, sovereign, mystbloom,
elderflame, etc for good impact".

| prompt | marks (take 1 to 4) | good |
|---|---|---|
| bell_a (close) | b g b o | 1 |
| bell_b (large arena) | o g o o | 1 |
| bell_c (soft strike, warm) | b o o o | 0 |
| brass_a (played hard, close) | b o g g | 2 |
| brass_b (played hard, large hall) | b g g g | 3 |
| brass_c (played softly, warm) | b o b b | 0 |
| chime_a (glass chime, close) | o b b b | 0 |
| chime_b (glass chime, large hall) | o o o o | 0 |
| chime_c (celesta) | b b b b | 0 |
| glock_a / glock_b / glock_c | all bad | 0 |

**What the words did:**
- "in a large hall" or "large arena" helped every instrument it was tried on: brass 3 good against 2 close; bell 1 good
  and 3 ok against 1 good and 2 bad; chime 4 ok against 1 ok and 3 bad. Room and size read as impact.
- "played hard" beat "played softly, warm": brass 5 good against 0; bell "single strike" 2 good against "soft strike,
  warm" 0.
- Small, clean, high tones failed outright. Glockenspiel, music box and celesta were 12 of 12 bad, whatever the room.
- My prediction ("close-mic chimes and glockenspiel win, hall twins lose") was wrong on every count. The dry taste
  from hit and whoosh rounds does not carry over to this kind of sound.
- My onset counter's "more than one hit" flag did not predict the marks: the flagged brass_c3 was bad, but chime_b2,
  b3 and b4 were ok.


## Round kill2 (2026-12-12): prompts from the Valorant kill-banner study

Sixteen prompts, each naming a low impact, a chord, a double hit and a big space (`design/kill_note_study.md`); four
for each class, the fourth being a bigger fifth-kill version. Owner's marks: 10 good, 21 ok, 9 bad, 33 unmarked of 64;
"lots of these have like no oomph".

- **brass2** ("Heavy orchestral brass hit with a timpani strike under it, fifth chord, quick second brass stab, big hall
  reverb") was 4 of 4 good, one marked "i like". The best prompt of both rounds.
- brass1 (low brass power chord, sub boom, concert hall) 2 good; bell2 (brass boxing bell, low boom drum, stadium
  echo) 2 good; bell3 1; ice1 (ice cracking, bass thump, glass chord, cave) 1; toy2 (giant music box chord, low boing,
  kick drum) 1.
- **Every fifth-kill prompt failed** ("Rising ... into ..., long tail"): the brass one "toooo long". A swell or build
  plus a long tail reads as too long for this moment.
- Named timpani or a drum under the tone worked better than "sub bass punch" or "deep boom" alone.

Next: climbs (`study/masterclass/tools/climb.py`): each good take pitch-shifted +0, +2, +3, +5, +7, on page climb1.
