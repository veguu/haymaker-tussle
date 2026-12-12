# Your own knockout: a class note and a class mark (plan v1, 2026-12-11, agreed with the owner's answers below; being built)

## The owner's answers (2026-12-11), which win over anything below

1. The eight instruments: "sure".
2. "rise for streaks, but should have a limit sorta like how valorant has a pentakill sound but nothing higher". So
   one step per knockout in a round, the fifth is the top, and nothing goes past it (Core/KillMark, MAX_STEP = 5).
3. The mark may take its class's colour in the fight HUD: "yes".
4. "i think the crit hit plays on the hit that sends them off, then the note plays when they actually die". So the
   note plays when the out is settled (the batch), which is built. Moving `crit_hit` to "the hit that sends them off"
   needs one more decision, because the server only knows a hit sent someone off once they cross the out line
   (see "When crit_hit plays" below). Until then `crit_hit` stays where it is.
5. "lets start small for now and see where that takes us". Round 1 is four classes (Brawler, Inferno, Frost,
   Trickster: the four most different instruments). It cost 384 credits, not the 2,900 I estimated: a v3 take with
   automatic length costs 8 credits here.

### When crit_hit plays (decided: "Predict at the hit", built)

The server cannot tell at the moment of a hit that it will send someone off: a launched fighter can still be saved
or hit again, which is why the knockout callout waits for the batch (hud-area1-plan.md 5.10). Two honest ways to
put `crit_hit` on "the hit that sends them off":

- **At the crossing.** Play it the instant the victim crosses the out line (RoundService already fires
  `RingOutFinisher` there), and the note when the batch settles, up to half a second later. Never wrong; it lands
  late on a long fall.
- **Predicted at the hit, like Smash's KO zoom.** The server checks each hit's launch and plays `crit_hit` on the hit
  if the launch will carry them out. On the frame of the hit, but sometimes wrong: a fighter who steers back gets a
  crit with no knockout, and a fighter who drifts out after a weak hit gets a knockout with no crit.

My pick was the crossing; the owner chose **"Predict at the hit"**. Built: `Core/KoPredict` (the carry of a launch
against the oval's edge, plus a 3-stud margin, one call per victim per second; `Config/KoCall`), asked by
`KnockbackService:Launch` for every launch of a standing fighter, bots included; Net `KoHit` to all;
`RingOutSoundController` plays `crit_hit` on it. Not covered: a skill that moves its victim without
`KnockbackService:Launch`, and walls or obstacles in the way (the oval is treated as open).

Then the owner, the same day: "please make a universal sound for the death too, when its truly confirmed", and at
once "however nvm, this will just be the ring out vfx, which will obviously have audio". So the confirmed out has no
sound from this plan: the ring-out finisher carries it. The batch now plays only the knocker's own note.



The owner, 2026-12-11, in three messages sent close together:

1. "i want the ring out sfx to depend on your kit, i want it to work sorta liek valorant kill banners where theres a
   nice melodic note and an onscreen effect to shwo that u killed someone, a mark unique to ur class".
2. "i think for making unique sounds liek this, its prob best to use the ai generation from eleven labs. gotta get
   better at CHOOSING the right sounds and prompting for them. cuz ik it has the potential but the results have been
   poor so far".
3. "actually hold up, i think the universal ring out sfx heard by everyone should be the same, but i want a special
   kill sound for the player locally".

The last message settles the shape:

- **The ring-out sound everyone hears stays as it is.** That is `crit_hit`, picked in round ringout3 (commit 3acf6c7).
  It plays flat for everyone, once per batch.
- **The new layer is for the knocker only.** When you are credited with a knockout, you alone hear a melodic note in
  your class's voice. You also see your class's mark on your screen. Nobody else hears or sees either.
- **"Kit" and "class" mean the same thing here.** Each kit has exactly one class (`Abilities.Kits[*].class`), and the
  class is what the game publishes on you (`HT_Class`). So the note and the mark follow your class. A kit added later
  takes its class's note and mark.
- **This is a separate piece from the ring-out finisher.** The finisher (`design/ringout_vfx_plan.md`, another session)
  is a scene in the world where the victim fell, seen by everyone. This plan is the private reward on the knocker's
  own screen and in their own ears. They must not clash: the finisher is in the world at the rim, and the mark is on
  your screen in the middle. The two never share a sound.

The owner's second message also sets the method: make the notes with ElevenLabs. It asks for something larger than
these eight sounds, a way of choosing and prompting that gets better from round to round. That method has its own
section below. It is the part of this plan that will outlive the piece.

Nothing is built. Every step is marked **Studio** or **no Studio**.

## What is there now, read from the code

**The universal call.**
- `RingOutSoundController` hears the `RingOut` remote and plays SoundBank `ring_out` flat, once per batch, through
  `Core/RingOutCall`.
- The remote is fired by `RoundService` to all clients when a batch settles. Its arguments are the victim's name,
  the attacker's name or nil, and the cause. Arguments 8 to 10 are the victim's seat, the attacker's seat (or nil)
  and the batch number (RoundService header).

**The knockout callout already exists, and the mark belongs in it.**
- HUD area 1 (`design/hud-area1-plan.md` section 5.10, agreed) built a personal knockout callout in
  `RoundHudController`. It shows "picture, KO, name", centred under the top piece. Only the credited player sees it,
  keyed to the attacker's seat, never the name. It is fired by the batch and nothing earlier. It holds for about
  3.3 s and fades over about a quarter second.
- That section also argues why the callout must not fire at the hit. A victim who recovers would have been called
  wrongly, and a callout that takes itself back is worse than one on time with the ring-out call. The note and the
  mark follow that ruling: they arrive with the batch, on the same frame as the callout and the universal call.
- So nothing new is needed from the server. The client already knows a credit is its own (attacker seat equals its
  own seat). It knows its own class (`HT_Class`). It knows how many knockouts it has this round (the `KOs` attribute
  on its seat in `HT_RoundState.Fighters`).
- **Unchecked:** whether `KOs` rises before or after `RingOut` fires. If it rises after, the client counts the
  credits itself from `RingOut` (reset when a round starts). Build step 1 reads `settleOuts` to settle it.

**Class pictures exist.**
- `Ui/Icons` holds a `class_<Class>` image for each class (`class_Inferno`, `class_Frost`, `class_Dragon` and so on)
  and a `portrait_<Class>`.
- I have not looked at what those pictures show at the size the mark needs. That is checked before the mark is
  drawn.

**The classes in play.** Brawler (the Boxer, and every bot), Tempest, Bruiser, Inferno, Frost, Trickster, Beast and
Dragon. Slayer, Sniper and Berserker are archived kits; an archived or unknown class falls back to Brawler's note and
mark.

**What the project knows about generated sound, from the owner's own marks** (`design/sound_verdicts.json`, and the
memory note on which sources work):

- **ElevenLabs has done badly.**
  - About 30 takes have been judged and 1 was good. Punches were "rejected" in four rounds.
  - Beam charges were "cheap and not quite impactful, too high pitched and too smooth".
  - A light burst was rejected. Eight of the game's current AI-made skill sounds were judged in the `game_kits`
    round, and most were rejected.
- **The three AI-made sounds the owner liked came from Adobe Firefly, not ElevenLabs.** These are `fire_launch`,
  `bruiser_quake` and `bruiser_tackle` in SoundBank, credited "Adobe Firefly".
- **Every ElevenLabs prompt on file has the same shape:** a long pile of adjectives, several of them pulling against
  each other. Examples:
  - "Hard punch to the chest, heavy deep body thump, muffled, close-mic, dry".
  - "Anime energy beam charging up, a rising whine that keeps building in pitch and loudness as power".
  - "Anime light power quickly charging then bursting in a bright shining explosion, sparkling and punchy with...".
- **What I read from that** (my reading, not proven): the words were vague ("anime", "powerful", "exaggerated"), each
  prompt asked for several events at once, and the impacts asked for exactly what the generator is weakest at.
- The takes were made with the older model. ElevenLabs now marks `eleven_text_to_sound_v2` deprecated and recommends
  `eleven_text_to_sound_v3` (docs below).

## What Valorant does, and what we take from it

**Research.** A helper read fan and editorial pages and Riot's own posts. The Valorant wiki refused automated
reading, so the default banner is only partly confirmed.

**Confirmed:**
- **The kill banner is the killer's own.** It is tied to the weapon's skin. Riot calls skin visuals and sounds "fully
  immersive in 1st-person only" (playvalorant.com, "The craft and fantasy of VALORANT weapon skins").
- **It sits at the bottom of the screen.** The assist banner appears "on the bottom of your screen", "accompanied by
  an audio cue" (patch 12.05 notes). The Champions 2024 banner sits at the bottom and lights a piece of its logo per
  kill.
- **It counts the kills in a round.** The default shows a skull with a light per kill, and a sixth kill adds a sixth
  light (thespike.gg).
- **The sound rises with each kill.**
  - Reaver's is a bell that "progressively increases in pitch with each kill".
  - Others build per kill into "a proper music crescendo with the fifth kill" (Sportskeeda, Esportfire). These are
    fan descriptions.
- **The fifth kill (an ace) gets its own bigger version** in the skins. A sixth sounds the same as the fifth.
- **Why it is musical.** Riot's art director: the banner audio is there to "feed into the positive emotions players
  feel when they score kills", and it stays "superficial, not literal" (Game Developer interview). Riot's audio team
  also says cosmetic sounds are "ducked by more important gameplay cues".
- **Not confirmed:** whether the default kill sound rises, how long the banner holds, and how it animates in and out.

**What I take from it.** The idea is a short musical reward that only you get, and that climbs as your round goes
well. Five things carry over:
- **Only the knocker** hears and sees it.
- **One note per knockout,** a step higher for each knockout you have this round.
- **A mark that fills one pip per knockout.**
- **A bigger fifth.**
- **Cosmetic, so it sits under gameplay sound and never covers a hit or a cue.**

**What I do not take:**
- Skins and purchase. Here the voice comes from your class, as the owner asked.
- The bottom of the screen. Our callout already has an agreed slot in the middle under the top piece, and the bottom
  of our screen holds the move bar.

## The note, part by part

**One instrument per class, so a player learns the class by ear.** Each class gets a real instrument whose sound
belongs to its element. These are my proposals; the owner may swap any:
- **Brawler (the Boxer, and every bot): the boxing ring bell.** A single bright "ding" of the bell that ends a round.
  It is the obvious sound of a knockout in a ring, and the game is a ring-out brawler.
- **Inferno: a short brass stab.** One bright trumpet-and-horn note, played hard and cut short. Warm and loud like the
  fire it makes.
- **Frost: a glass chime.** A celesta or struck crystal glass, clean and cold, with a long glassy ring.
- **Tempest: a breathy bamboo flute.** One short note with plenty of air in it.
- **Trickster: a toy glockenspiel or music-box note.** Light, plinky, a little mischievous.
- **Beast: a plucked kalimba.** A thumb-piano note, wooden and a little wild.
- **Bruiser: a tuned anvil strike.** A ringing metal note from a heavy hammer on steel. The weight of the class, still
  a note and not a thud.
- **Dragon: a bronze temple bell.** Deep and long, the most regal of the eight.

**The climb, one step per knockout in the round.**
- Your first knockout plays the root. Then the second, third and fourth steps of the major pentatonic: root, up 2
  semitones, up 4, up 7.
- The fifth knockout and every one after it play **the fifth step**: the octave above, from a separate take of the
  same instrument played fuller (a chord or a longer ring). It is our "ace".
- Pentatonic steps are chosen so that any two notes heard close together sound pleasant, in whatever order the
  knockouts come.
- The count restarts every round.
- **Several knockouts in one batch** (two knocked off together) play once, at the step you ended on, and fill that
  many pips. This is the same once-per-batch rule as the universal call.

**How the steps are made.**
- One base take per class is generated in ElevenLabs. Steps 2 to 4 are pitch-shifted copies of that take, so all five
  are one instrument.
- The shift keeps the length. This is done offline with ffmpeg's `asetrate` and `atempo` together, which stock ffmpeg
  has.
- Generating each step separately would give four slightly different instruments, which breaks the climb.
- The fifth step is its own take, because "fuller" is a different performance, not a higher one.

**Length and loudness.**
- **Length:** the hit of the note is at once, with no slow attack. The ring tail runs to about 0.8 to 1.2 s, so it
  sits with the 3.3 s callout and does not outlast it.
- **Loudness:** on the same level as `crit_hit` at first, and the owner sets it in play.
- **Mix:** flat (2D) like the universal call. In a later plan the HUD's sound beats would duck it under gameplay
  sounds, as Riot does. For now it plays alongside them.

**With the universal call.**
- The knocker hears both: `crit_hit` (everyone's call) and their own note. That is my reading of "the universal ring
  out sfx heard by everyone should be the same".
- The note starts 0.08 s after `crit_hit`, so the shine's hit lands first and the note rings out of it, rather than
  the two smearing into one onset. 0.08 s is my starting value.
- I will measure whether `crit_hit` has a pitch. If it does, every class's root is tuned to sit in the same key, so
  the two never clash. If it is unpitched, there is nothing to tune to.

## The mark, part by part

**Where.** It joins the knockout callout of HUD area 1, in that callout's agreed slot. It does not get a new banner
of its own:
- The class mark stands immediately left of the victim's picture, at 1.4 times the picture's height (62 px on the
  1920 stage, never under 34).
- Under the mark, a row of five small pips. One pip fills for each knockout this round. The fifth fills the whole
  mark with a bright edge.
- The callout's width cap (30 % of a wide screen, half the safe width on a phone) is kept. The mark's room comes out
  of that cap, and the callout's fitting rule (shrink, then cut a player's name) runs with it included.
- The HUD's layout proof (`design/hud/area1_check.py`) is rerun with the mark in it before anything is drawn.

**What it shows.**
- **The class's emblem.** For the first build, the existing `class_<Class>` picture.
- If those pictures do not read at 62 px, I will tell the owner and propose emblems made for it. They would be
  modelled and lit in Blender, then rendered as white-on-transparent images, so they take colour and outline like
  the rest of the HUD. That is a later step and needs the owner's word.

**How it moves.** It moves with the callout and adds only a stamp:
- **Stamp in:** the mark arrives at 1.35 times its size and lands to full size in 0.12 s with a slight settle, on the
  same frame as the note.
- **Pip:** the new pip pops 0.1 s later.
- **Hold and fade:** it holds and fades with the callout.
- **The fifth knockout:** the stamp is bigger (1.6 times) and the mark's edge stays bright for the whole hold.
- Every class shares one motion. The class shows in the emblem and the note, not in eight different animations.
  Giving each class its own motion is possible later, but it is a second piece.

**Colour.**
- The HUD plan says "no kit colours" in the fight HUD.
- The owner's later word allows kit colours in the menus, and says to ask before changing the fight HUD.
- So by default the mark is white with the HUD's ink stroke, like every word on the world. Whether it may take its
  class colour is question 3 below.

## Making the notes with ElevenLabs, and getting better at it

This is the method the owner asked for: "gotta get better at CHOOSING the right sounds and prompting for them". It is
written for these notes and is meant to be reused for every generated sound after them.

**What the generator is good at, from its own documentation**
(elevenlabs.io/docs/capabilities/sound-effects and the API reference):
- **Model.** `eleven_text_to_sound_v3` is the recommended model; v2 is deprecated and removed on 1 March 2027.
- **Musical sounds.** v3 "handles prompts with music or vocals better" and is "less likely to clip on high-frequency
  sounds such as chimes and whistles". Chimes and bells are exactly these notes.
- **It makes musical pieces.** "Drum loops, bass lines, and melodic samples can be generated". Its own examples
  include "Vintage brass stabs in F minor" and "90s hip-hop drum loop, 90 BPM".
- **Prompts.** Describe "the action, setting, atmosphere and performance" rather than a broad category. The wording
  matters. Counts ("hit 4 times") are "not always followed".
- **Settings.**
  - `prompt_influence` runs from 0 to 1, default 0.3. Higher is more literal and less varied.
  - Duration is automatic or set (the docs give 0.5 or 0.1 s as the minimum; they disagree). A set duration costs
  40 credits a second.
- So a melodic note may be the generator's home ground: an instrument, a way of playing it and a key are concrete
  words it knows. A punch described as "anime, powerful, exaggerated" is not.

**How the prompts are written.**
- **One sound per prompt.** Four parts in this order:
  - the instrument or source;
  - how it is played;
  - the pitch;
  - the space and recording.
- **Examples** (starting prompts, not final):
  - "Boxing ring bell, single strike, ringing out, note of C, close studio recording, dry".
  - "Bronze temple bell struck once with a soft mallet, long deep ring, note of C, studio recording".
  - "Single short brass stab, trumpet and french horn, played hard, note of C, dry studio".
- **Left out:**
  - "anime", "game sound effect", "epic", "powerful", "exaggerated", "cinematic";
  - any second event, any count;
  - adjectives that pull against each other.
- **The style tail.** Every prompt ends with the same recording words, so the eight read as one set. The 2026-12-03
  rule says each generated sound ends with the same style sentence.

**How the takes are chosen.**
- **Round 1 is a ladder, not a lottery.**
  - For each class, four prompts that differ in exactly one word. For example the bell: "single strike" against
    "struck twice softly"; "studio" against "large hall"; "soft mallet" against "hard mallet".
  - Three takes of each: two at prompt_influence 0.5 and one at 0.3.
  - That is 12 takes a class, 96 in all. A set length of 1.5 s, trimmed after, costs about 60 credits a take.
- **Pre-screen for plain faults only.** Before the page, I drop takes with:
  - a plain fault: clipping, silence, a second event, a voice, a melody instead of a note;
  - a pitch more than a semitone from the asked note (measured).
  I do not pre-rank by taste. The 2026-12-06 study showed my taste score does not carry from one kind of moment to
  another.
- **The owner sorts.** The rest go on the usual blind sort page: shuffled, matched loudness, one question per class:
  "is this the note you want to hear when YOU knock someone out as <class>?"
- **The learning loop.**
  - Every take is logged in `design/sound_verdicts.json` with its exact prompt, model, influence, duration and seed.
  - After each round I write into a new `design/sfx_prompt_log.md` what each changed word did to the owner's marks,
    with the counts. For example: "'soft mallet' 3 good of 6, 'hard mallet' 0 of 6".
  - The next round's prompts are written from that log, not from my ear's guesses. That is how the prompting gets
    better with evidence. It also covers the punches, beams and whooshes that will come back to the generator later.
- **Round 2** keeps the winning words per class and ladders the next unknown (register, tail length). It also makes
  the fifth-step "fuller" takes. Each class is done when it has one good take.

**The tools.**
- **The ElevenLabs connector in this app.** I read its model guide first, to confirm it offers v3 and the settings
  above. I have not checked that yet.
- **Downloads:** `study/masterclass/tools/fetch_gen.py`, as for the earlier takes.
- **Page and log:** the sort page and logging tools of the ring-out rounds.
- **Uploading to Roblox:** the project's usual way. The owner has already allowed sound uploads in this project.

## The code (all no Studio to write)

- **`src/shared/Core/KillMark.luau`** with `tests/KillMark.spec.luau`. The pure rules:
  - whether a `RingOut` credit is mine (attacker seat equals my seat, never the name);
  - which step to play (my knockouts this round, capped at 5);
  - which class voice (my class, archived or unknown falling back to Brawler);
  - how many pips to fill;
  - what a batch with several of my credits plays (once, at the last step).
- **`src/shared/Config/SoundBank.luau`:** `kill_<Class>_1` to `kill_<Class>_5` for the eight classes, 40 entries, each
  credited as generated.
- **`src/client/Controllers/RingOutSoundController.luau`** (my file):
  - it already hears `RingOut`;
  - it asks `KillMark` and plays my note 0.08 s after `ring_out`;
  - each call in `pcall`, so a failed note never touches the round or the universal call.
- **`src/client/Controllers/RoundHudController.luau`:** draws the mark and pips inside the existing callout, with the
  callout's own fitting. This is another session's agreed area (HUD area 1), so I change only the callout's drawing,
  and say so in the commit.
- **The four checks** before every commit.

## Order of work

1. **No Studio.**
   - Read `settleOuts` for when `KOs` rises.
   - Measure `crit_hit`'s pitch.
   - Read the ElevenLabs connector's model guide and the account's credits.
   - Check the class pictures at 62 px.
2. **No Studio.** Write `KillMark` and its spec, and the controller change behind a SoundBank entry that does not
   exist yet, so it plays nothing until the sounds land.
3. **No Studio.** Generation round 1 (96 takes): pre-screen, sort page, prediction logged, published to the owner.
4. **No Studio.** From the owner's marks:
   - the prompt log;
   - round 2 for the classes still without a good take, plus the fifth-step takes;
   - pitch steps cut, uploaded, SoundBank filled.
5. **No Studio.** The mark in the callout, and the layout proof rerun.
6. **Studio, one visit.**
   - A play test against fill bots as Brawler and as one other class.
   - Knock off five bots in a round and two at once.
   - Film at real speed from the game camera, with sound.
   - Save, stop Play, close.
7. **The owner judges** the film (note, climb, mark). Then committed and pushed on `combat-study`.

Each class is tried in the same Studio visit by switching kit. No second visit is needed for the other six unless
something is wrong.

## What I am unsure of

- **Whether pitch-shifting keeps the instrument natural.** Up 7 semitones with `asetrate` and `atempo` can sound
  thin; the owner hears it on the sort page. If it fails, steps 2 to 4 become their own takes, with the prompt's note
  name changed.
- **Whether the generator obeys a note name** ("note of C") closely enough. The pre-screen measures it, and round 1's
  ladder tells us.
- **Whether `class_<Class>` pictures read at 62 px.**
- **Whether a note on top of `crit_hit` is too much at once,** and whether 0.08 s apart reads as one moment or two.
- **The credits:** about 5,800 for round 1, which I check against the account before starting.

## How to judge it

- **In the real-speed film, from the knocker's camera:**
  - The bot goes off and everyone's shine-hit plays.
  - A beat later the class's note rings out of it.
  - The callout arrives with the class mark stamping in beside the picture, and one pip lights.
- **The climb:** the second knockout is plainly higher, and by the fourth it climbs like a scale. The fifth is fuller
  and the mark's edge stays bright.
- **Two at once:** one note, two pips.
- **Other players:** none of it is on another player's screen or in their sound; they hear only `crit_hit`.
- **Identity:** each class's note is recognisable by its instrument alone.
- **No harm to the fight:** nothing errors in the output, and the callout's text never cuts or jumps because of the
  mark.

## Questions for the owner

1. **The eight instruments:**
   - Brawler: ring bell
   - Inferno: brass stab
   - Frost: glass chime
   - Tempest: breathy flute
   - Trickster: toy glockenspiel
   - Beast: kalimba
   - Bruiser: tuned anvil
   - Dragon: temple bell

   Keep, or swap any?
2. **The climb.** Rise one step per knockout in the round like Valorant, capped at a fuller fifth, and restart each
   round? Or the same note every time?
3. **Colour.** May the mark take its class's colour in the fight HUD, or stay white with the ink stroke like the rest
   of the fight HUD?
4. **The knocker hears both** `crit_hit` and their note, the note 0.08 s behind (my pick)? Or the note replaces
   `crit_hit` for the knocker?
5. **Credits.** About 5,800 ElevenLabs credits for round 1 (96 takes). Go ahead, or a smaller first round (four
   classes, about 2,900)?
