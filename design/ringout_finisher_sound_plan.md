# The ring-out finisher's sound (plan, 2026-12-11, waiting on the owner)

The owner, relayed by the practice-skills session: "please make a universal sound for the death too, when its truly
confirmed", then "however nvm, this will just be the ring out vfx, which will obviously have audio". So the sound that
tells everyone "that one is really out" is the finisher's own audio, played with the scene. This plan covers the two
scenes that exist: the plain light (every class until its own scene is made, and any ring-out nobody is credited
with) and the Dragon's "eaten by a dragon" scene. The other seven class scenes get their sound with their picture,
the same way.

## What happens now, read from the code

Here is the order of a ring-out today, in the code on `combat-study`:

1. **The hit.** When the server predicts at the hit that a launch will carry a standing fighter off the oval
   (`Core/KoPredict` inside `KnockbackService:Launch`), every client hears `crit_hit` on that frame. That is the
   owner's "shine with impact" pick from round ringout3 (SoundBank `ring_out`, 0.93 s, flat, volume 0.5).
2. **The crossing.** The body flies past the rim and falls. When it is 30 studs under the floor (the map's
   `EliminationDepth`), `RoundService` fires `RingOutFinisher` to everyone. The finisher starts on that frame: the
   flash on the body, then either the plain light or the class scene. How long after the hit this comes depends on
   the launch. A body that clears the rim at speed takes roughly one to two seconds. That figure is my estimate from
   the fall height and has not been measured in a round.
3. **The settle, about half a second after the crossing.** The knocker alone hears their class note (`Core/KillMark`,
   `RingOutSoundController`). Nobody else hears anything there.

So right now the finisher is silent. Since the batch's `crit_hit` was taken away, a confirmed out has no shared
sound at all. Someone on the far side of the arena sees a column of light or a dragon and hears nothing. That is the
gap this plan fills.

The two scenes' pictures, beat by beat (the Dragon from `Config/RingOutDragonTrack`, the light from
`Fx/RingOut/Common`):

- **Plain light, about 1.6 s.** A white-gold flash on the body at 0.0. A beam column stands from the crossing up to
  50 studs above the floor, its top jumping for 0.5 s as Smash's does and thinning out. A rim light fades over 0.4 s.
  Sparkles drift off for 0.6 s after the column, and by about 1.6 s nothing is left.
- **Dragon, 2.95 s:**
  - 0.0 to 0.55: a gold-green smoke burst under the body, with the head forming out of it.
  - 0.55: it rears back with its jaws wide, and at 0.67 it strikes upward.
  - 0.70: the jaws close on the body, with a flash.
  - 0.70 to 1.65: it climbs above the rim with the body in its mouth, smoke boiling off the back of its head.
  - 1.72: the gulp (the body is gone, a gold glow in the throat).
  - 2.05 to 2.55: it throws its head back and breathes the fire column. This is its light.
  - 2.55 to 2.95: it sinks back into smoke.

## The sound I would aim for

**One idea runs through it.** `crit_hit` already says "this hit is a KO" a second or two earlier. The finisher's
sound says "and it's done": the payoff, not a second warning. So it should not be another shine. Two shines a second
apart would read as one sound played twice. Earlier rounds showed the taste for this family: the owner wants bright
and energetic, "like super smash bros or like brawl halla", not dark booms (round ringout1's 37 dark booms got no
good mark). In Smash the KO is a blast with a column of light whooshing up out of it, and the crowd reacts. That is
the principle to learn from, not a sound to copy. The finisher should be the light going up: an upward burst of
energy with body under it, loudest at the flash and ringing out as the column fades. That is my reading of the
reference; which sound actually does it is for the owner's ear in a round.

**The plain light: one whole sound, about 1.2 to 1.6 s.**
- Its boom (the moment it first comes within about 4 dB of its loudest) sits on the crossing's flash, or a frame
  before it. It must not have a slow lead-in that starts late.
- It rises in brightness over the half second the column flickers, then rings out under the sparkles. It must be
  silent by 1.6 s, because a sound has to end when its picture ends.
- Character: bright with a real low body under it. The owner's beam pick for Dawn Cannon had 79 % of its energy in
  the lows with its centre near 640 Hz, and their picks have never been thin pings or pure tones. It should not
  crackle or scrape: most of its energy stays under 2 kHz, as with the dash sounds. It should not sound like a punch
  or a gun ("good for a gun game, not sounds for a battle").
- One file, not layers.

**The Dragon: two sounds for its two events, and nothing between them.** The owner's rule is one complete sound per
event, never a sound per beat. The scene has two events a second apart, the bite and the fire, so it gets two
sounds:
- **The bite.** A dragon's roar that opens as it rears (0.4 to 0.55 s) and hits its boom on the jaws closing at 0.70.
  It rings out by about 1.6 s, while the dragon climbs with the body in its mouth. It must be dry: no crunch, no
  squelch, no wet chewing. The owner's rule bans gore and wet sources, and "eaten" invites exactly that. The jaw
  closing can be a hard clack or snap inside the roar, but not flesh. Exaggerated, anime and game style, not a
  real animal recording; the old `dragon_roar` was turned down for sounding "like ur breathing... we want it
  exaggerated".
- **The gulp is silent.** A gulp sound is either comic or wet, and the gold glow in the throat carries it. The short
  quiet between 1.6 and 2.05 s is also what makes the fire land.
- **The fire.** A burst of fire breath with its boom on 2.05, holding while the column pours, until 2.55. It tails
  out as the head sinks into smoke and is silent by 2.95. This is the Dragon's version of the light going up, so it
  is the scene's loudest moment. The owner already marked two fire sounds good in round pool1: "Fire Fury FireHit"
  and "FireBurst2", both from their own downloaded effects (`study/masterclass/out/sfx/ref_list.json`). Both go into
  the fire pool.

**How loud.** Everyone hears it the same, flat, like `ring_out`. The scene is far below or beside the rim, and a 3D
sound there would come out faint. Starting level: the plain light and the Dragon's fire at the same loudness as
`crit_hit` (volume about 0.5 after the take is levelled), and the bite 3 dB under the fire. These are starting
values, for the owner's ear in the play test.

**When several happen at once.** The finisher allows four scenes at a time (`RingOutFinisher.MAX_SCENES`). Two
plain lights within half a second of each other play one sound, for the same reason the old call played once per
batch: two stacked bursts read as one muddier one. Different class scenes each play their own sound; at three
seconds long they seldom line up. A ring-out past the cap gets the plain light, so it gets the plain light's sound
(once per half second).

**What else plays at the same moment.**
- The knocker's class note comes about 0.5 s after the crossing. For the Dragon it lands just as the jaws close; for
  the plain light it lands in the middle of the column. It is private, quiet and short, so it should sit inside the
  finisher rather than fight it. I will check this in the play test, and if it masks the bite, the note moves to the
  scene's end for that player (one value in the controller).
- If someone is hit while the scene plays, `crit_hit` can play over it. That is correct: it is a new KO.

## How the sounds are found (the owner's own method, which has worked best)

- **Plain-word searches across all creators, about 40 results deep per word,** dropping titles that name another game
  or show:
  - for the plain light: "light beam", "beam up", "holy light", "light burst", "energy pillar", "shine burst",
    "star ko", "ascend";
  - for the bite: "dragon roar", "monster roar", "dragon bite", "jaw snap", "chomp";
  - for the fire: "fire breath", "dragon fire", "fire burst", "flamethrower".
  - Then the creators the owner has liked: f0Iys, FooledPulse, GleonoffG, BWMixezz, Holtels. Once a creator has a
    good one, their other uploads are searched first.
- **Recording and judging.** Everything found is recorded in one Studio play test and cut (`tools/cut_lib.py`), then
  ranked per pool with the taste score (`verdicts.py taste`). The best 10 or so of each pool go on blind sorting pages
  at equal loudness, 6 s per sound so the tail is heard.
- **Each page asks about the moment, not the sound alone:**
  - plain light: "A knocked-out fighter has fallen off the arena, and a column of light shoots up where they went
    out: the out is confirmed, heard by everyone. Which sound?";
  - bite: "A spirit dragon rears out of smoke and snaps its jaws shut on the falling fighter. A roar with the snap at
    its peak, dry, about a second. Which sound?";
  - fire: "The dragon throws its head back and breathes a column of fire up into the sky for half a second, then
    sinks into smoke. Which sound?"
- **After the picks.** Each is placed with its boom on its frame (`tools/sounds.py` `boom()` / `heavy_at()`, its shape
  printed first, its tail measured against the end of the picture). It is then wired, filmed at real speed in a play
  test from the edge and from across the arena, and sent to the owner.

## Wiring (after the picks)

New SoundBank roles:
- `ringout_light`, played by `Fx/RingOut/Plain` on its flash, and by the controller when a scene is past the cap;
- `ringout_dragon_bite` and `ringout_dragon_fire`, played by `Fx/RingOut/Dragon` on its own clock, at the bite's
  start and at `beats.fireStart`, from the boom offsets measured above.

All of them are flat, in pcall like the rest of the finisher, so a sound that fails never stops the scene. The
half-second guard for plain lights lives in the controller. `RingOutSoundController` is not touched (the practice-skills
session's request).

## Studio and order

- **No Studio:** the searches (the Studio MCP's asset search works without a play test), the candidate list, the
  frame sheets of `design/ringout/out/films/dragon_close_take4.mp4` labelled by frame for the placement, and the
  sorting pages' text.
- **Studio, one visit of about 15 minutes:** recording the candidates in a test place built with Rojo.
- **No Studio:** cutting, ranking and the sorting pages, then waiting for the owner's marks.
- **Studio, a second short visit:** the wired film.

## How to judge it

In a play test, knock a bot off the edge with an ordinary class, then with a Dragon.
- `crit_hit` should be heard at the hit, and a different, bigger "it's done" sound as the light goes up. Nobody
  should think the second is an echo of the first.
- With the Dragon, the roar should peak exactly as the jaws shut, then quiet. The fire should be the loudest moment
  and stop with the column.
- Nothing should still be sounding after the picture is gone.
- Knock two off at once with ordinary classes: one light sound, not two.
- From across the arena you should still hear it, because it is flat.

## Questions for the owner

1. **Does every class's finisher share one signature sound, or does each class sound entirely its own?**
   - My pick: entirely its own, as the pictures are. The hit's `crit_hit` is already the shared signal that a KO
     happened, and a shared sting stacked inside each scene would be a layer per scene. The cost: someone who has
     never seen a class's scene must learn that its sound means "out".
   - The other choice: a short shared "confirmed" sting at each scene's light moment, with the class sound around it.
2. **The Dragon in two sounds, bite and fire, with the gulp silent (my pick); or one long designed sound over the
   whole 2.95 s?** A sound that long and that shaped is unlikely to exist in the library, so the second choice would
   probably mean generating or building one.
3. **Level:** should the finisher be as loud as `crit_hit` (my pick, since it is the confirmation), or a step under it
   so the hit stays the loudest moment of a KO?

## The owner's answers (2026-12-11)

"Yes, all your picks":
- each class's scene sounds entirely its own, with no shared sting;
- the Dragon gets two sounds, the bite and the fire, with the gulp silent;
- the finisher is as loud as `crit_hit`.

Then: "make sure to find references for the kind of sfx we want before we find our own or make our own". So a reference round comes before any search.

## References (found 2026-12-11, measured; audio kept locally in `study/refs/ringout_sound/`, not committed)

**The light.**
- Smash Bros (3DS/Wii U, Ultimate) "Blast KO sound", `F-dNZAFzHuo`, 3.4 s:
  - shape: full level at once, loudest 0.1 to 0.3 s, then about 1 dB down per 0.1 s; -20 dB at 1.8 s, gone at 2.8 s;
  - colour: 76 % lows, centre 440 Hz, almost nothing over 2 kHz, rough 31 %.
  - So the real Smash blast KO is a big, warm, low-weighted boom with a long, even tail. Measured, it is not a sparkle.
- Smash Ultimate "Star KO", `ZtArf3lmkVs`:
  - a low whoosh (70 to 93 % lows) for 1.2 s, then a separate twinkle at 1.5 s that is entirely over 2 kHz (centre 5 kHz).
  - That twinkle is where the "starry" in the owner's word comes from.
- Smash Ultimate "Final KO", `0fyY5AfQtt0`, 4.6 s:
  - held near full level for 2.8 s; bright in its first second (up to 70 % over 2 kHz), then mid (centre 1.2 to 1.8 kHz).

**The bite.**
- Overwatch, Hanzo's spirit-dragon ultimate "with and without dragon", `rytnYuhTYU0`. The dragon part runs from 2.7 s:
  - a growl rising over 0.5 s into a long, deep roar held about 5 s (centre 80 to 200 Hz, over 90 % lows).
  - The same spirit-dragon idea as our scene, but far longer than our 1 s bite.
  - A second upload of the same, `6wxoggz6AkE`, was saved, but its title lookup hit YouTube's bot check; not retried.
- "Dragon Fire Breath and Roar Sound Effect", `KyrpjXy9z6w`, first 1.6 s: a deep roar (94 % lows, centre 140 Hz, rough 50 %).

**The fire.**
- `KyrpjXy9z6w` from 1.4 s: the breath, held about 2.5 s, as deep as the roar.
- Looked at and dropped: Charizard's Smash clips (`MBCoI3hUDnE`, 114 s of mostly voice, no timestamps).

What the measurements say against the owner's past marks: the owner's good marks have had their loudest band under 90 Hz for hits, but sounds near 94 % lows with no top were called "muffled". The dragon references sit right there. So the bite and fire pools need roars with a top to them, not just rumble. That is my reading, for the owner's ear.

**Reference round `ringout_refs1`** (`study/masterclass/out/picks/ringout_refs1.html`). These six clips are grouped by moment, and the owner marks the KIND of sound wanted for each. The search words and the candidate pools follow from the marks.

**Round `ringout_refs1` answered** (`sort "ringout_refs1 1=b 2=g(muffled but good impact) 3=g(low quality sounding and i dont like the voice over part but the feel is good) 4=b 5=b 6=b(so quiet) | on=headphones"`):

- **The light: good kind.** Smash's Blast KO ("muffled but good impact") and Final KO (the feel; not the quality, not the voice-over).
- **The light: bad kind.** The Star KO's twinkle. So the light is a big impact at full level from its first instant, with a long, even tail of 2.8 to 4 s. It is clean, has no voice and no twinkle, and less muffled than the Blast KO.
  - This clashes with my plan's 1.2 to 1.6 s, set to end with the picture. Both liked references ring 2.8 to 4 s, so the reference wins: a tail of up to about 3 s, ringing under the sparkles and after them. My reading, to be checked in the film.
- **The dragon: all three were bad** (the Hanzo dragon, a realistic roar, a realistic breath "so quiet"). The deep, realistic beast kind is out.

**Round `ringout_refs2`** (fire only). YouTube began asking for sign-in on most videos, so only one anime clip came down (Fairy Tail's Fire Dragon's Roar, `BBLB809yZzA`, bright, centre 1.5 kHz). The Shenron (Dragon Ball) roar `devfrcWaiVw` and summon `kS5ESX0C0dA` are to be retried later, not worked around. The rest of the round is fire sounds from the owner's own downloaded effects, two of them already marked good alone (FireHit, FireBurst2). Bite references are still missing.

**Round `ringout_refs2` answered** (`sort "ringout_refs2 1=g 2=g 3=b 4=b 5=g 6=b | on=headphones"`):
- **Good:** FireBurst (a flame whoosh held about 0.85 s, centre about 970 Hz, half lows), burn_final (a low flame burst dying over 1.3 s, centre 300 Hz) and FireBurst2 (a bright flame burst, centre 1.7 kHz).
- **Bad:**
  - FireHit, an impact with fire (rough, 91 % lows);
  - the anime fire-dragon roar (a voice roar);
  - fireburn, a crackle centred near 9.5 kHz.
- So the Dragon's fire is a whoosh-burst of flame, mid to low. It is not a hit, not a roar with a voice, and not a high crackle.
- With round 1, every roar, real or anime, has been bad. So the bite may not be a roar at all.

**Round `ringout_refs3`** asks what KIND the jaws closing is. Six sounds the owner has marked before, one of each kind:
- a grab (Fire Fury GrabSound);
- a hard hit (Mugen Hard Hit);
- a combat impact (Impact19, good in pool1);
- the catch "Grab" ("best" in round catch1);
- GleonoffG's Shockwave Impact (round ringout1's best "ok");
- a ground slam.

It is published as an in-app page.
