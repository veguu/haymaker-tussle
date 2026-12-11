# Sound moments: how the game actually plays every sound

Written 2026-12-07 by Claude, read from the code on `combat-study` (after commit 7b8305f): `src/shared/Sfx.luau`,
`src/client/Controllers/FxController.luau`, `src/client/Fx/Kits/KitFx.luau`, `src/client/Fx/UltimateFx.luau`,
`src/client/Fx/FlashoverFx.luau`, `src/client/Controllers/FootstepController.luau`, `SpecialController.luau`,
`CombatController.luau`, the server's `SpecialService.luau` and `CombatService.luau`, and the numbers in
`Config/CombatConfig.luau` and `Config/GameConfig.luau`. Nothing here was heard or measured in play. Each timing is
read from the code, so it holds only until the code changes.

Why this exists. The Beast claw rounds failed because I searched from a role's NAME ("a claw hit") without reading that
Maul plays the role as four rakes 0.13 s apart. The owner heard 36 single strikes and marked every one bad for a
barrage. This sheet is the step that was missing: for every sound, what the game does with it. That means how many
times it plays, how far apart, at what pitch, what plays at the same moment, and which move it belongs to.
**Before any sorting round, read the role's entry here and write the round's question from it**, never from the role's
name. The sound map (`design/sound_map.md`) says which sounds the owner liked. This sheet says what each one has to do.

How a sound plays (`Sfx.play`). Every call names a ROLE from `Config/SoundBank`, never an id. A role with several takes
plays them at random, never the same twice in a row. Most calls add a small random pitch change: 8 % either way
for most sounds and 3 % for the M1 hits. Many calls also set their own `pitch`, which changes speed and pitch
together (0.7 is 30 % slower and deeper), their own `volume`, which multiplies the take's volume, and a `cut`, which
fades the sound out after that many seconds. **The owner hears picks at pitch 1, but the game often plays them at
another pitch.** The heavy woosh the owner picked plays at 0.88 under every punch, at 0.8 for the fireball's tell
and at 0.7 for the Quake. A sound attached to a body is heard in 3D and fades with distance. Swings are not
played at all beyond 130 studs from the camera, and other sounds not beyond 260. A sound attached to nothing is flat:
it is heard at the same level everywhere.

## What reading the code turned up (read these first)

**1. DONE 2026-12-07 (the owner: "Yes, one swing"): each swing now plays ONE sound (`Core/SwingSound`), heavy for the string's last punch, momentum punches, the air shot, the uppercut, the dash punch, held releases and a clash win, light otherwise, and each body has one swing voice (a new swing fades the last over 0.06 s). 2026-12-11: the light sound is the owner's pick Whoosh_low2 (71073404989645) at pitch 1, from two blind rounds in a four-punch string at the game's 0.37 s pace and a pitch round; the string's last punch (and a momentum punch) plays it at pitch 0.85, a little louder, because the heavy woosh there was "better for a special heavy punch, not fitting for an m1 string its too much". The heavy woosh stays on the air shot, uppercut, dash punch, held releases and a clash win. What was found:** Every punch plays TWO whooshes at once, and one of them is the heavy woosh. `FxController:Swing` runs on every
M1 of the string, the air shot, the held punch's release, the swing of a won clash and the kit swings. Each time it
plays `swing_heavy` (the owner's pick from round swing_pick, "heavy woosh", 1.96 s long) at pitch 0.88 and volume 0.5,
and `punch_swing` ("Punch Swing Special", 0.42 s, never judged) at pitch 0.85 and volume 0.55, together. The owner
picked the heavy woosh for "a heavy punch being thrown". In the game it plays under every light jab. A four-hit
string throws its punches about 0.2 to 0.45 s apart, by class: Timing.Light is 0.12 s to start and 0.18 s to recover,
the finisher 0.22 and 0.36, and each class scales them by 0.7 to 1.5. At pitch 0.88 the heavy woosh lasts about
2.2 s, so three or four copies overlap by the end of a string. That breaks the owner's rule of one whole sound per
event, never stacked layers. It is the same mistake as the claw: the round asked about the moment the role's
name suggested, not the moment the game plays. My proposal: the punch swing gets ONE sound. Hits 1 to 3 get a light,
short swing, which needs its own round asked as "a quick punch thrown, one of four in a string a third of a second
apart". Only the launching fourth hit, the held release and the air shot get the heavy woosh. This needs the
owner's word, because it changes how a pick plays.

**2. Every special's hit also plays the ordinary punch hit.** Every special lands through the server's
`CombatService:Strike`, which sends the same hit confirmation a punch sends (`SpecialService` calls it from 15 of the
16 live specials; only the Gale Step does not hit). The client then plays `m1_hit` on the body, or `m1_finish` plus the `launch` whoosh when the throw's
strength is 100 or more. That sound comes on top of the kit's own sound. Beast's Maul plays the jedah flurry once,
then each of its four rakes that lands adds an `m1_hit`. The Boxer's Barrage adds up to six, one per beat 0.125 s
apart. Dragon Breath adds one per tick, up to eight, 0.1 s apart, under the roar, then the last gout's throw. Most
specials throw at a strength under 100: Quake 80, Feint 85 and Jet Dash 45, for example. So a big kit throw usually
lands with the plain small M1 hit, not the finisher. Whether that stacking sounds right is the main thing to listen
for in the play test of the swaps.

**3. Twenty-two roles are never played in the game as it stands.** I counted them as "never judged", but most of
them cannot be heard at all:
- The eight menu sounds (`ui_press`, `ui_open`, `ui_close`, `ui_page`, `ui_equip`, `ui_buy`, `ui_deny`, `ui_hover`).
  Their callers went with the old UI (commit d15d6ed, "Remove the old UI"). The new HUD (`Ui/InterimHud`,
  `InterimHudController`) plays no sound.
- The round flow: the countdown `cd_3`, `cd_2`, `cd_1` and `round_go`; the last-players calls `last_5` to `last_2`;
  `skill_ready`; `ult_ready`; and `ring_out`. **A ring-out, the game's main event, makes no sound.**
  `Config/VoiceLines` holds the owner's five recorded lines ("Ultimate ready!" and the last-players calls), but every
  id is empty, so nothing is spoken either.
- `fire_launch`, which the sound map lists as settled. It belonged to the Inferno's Blastoff, which the ring-out
  rework replaced with the Jet Dash (commit c634a8d).
- `ground_break` and `boom_mid`. Every call left for them is in the archived kits' code paths in FxController:
  `KitMove`, `KitSwing`, `KitCast` and `KitLanded`, for Blastoff, Frostbite, Pounce, Charge, Flip, Ascend, Meteor,
  Glacier, Frenzy, Breath, Slam and Backfist. No active kit gives those skill ids (`Config/Abilities`, "THE ARCHIVE"),
  so no key reaches them. The same is true of the `Blink` and `Cyclone` sounds.

**4. Moments with no sound at all.** These are not bad sounds but missing ones:
- The Inferno's Jet Dash (T, `Combust`) and the Beast's Claw Drag (T, `BeastLeap`). The ring-out rework took their old
  effects away "until their own are made" (KitFx). For the one doing the move there is only the dust puff, which is
  silent by design (the Q moves were not to use the Shift dash's sound). For onlookers the stand-in dash gust needs a
  `Distance` in the move's numbers, which neither has. Only their hits make a sound.
- The Boxer's Barrage (R) on a miss. It has no sound of its own. Its six beats only play the punch clip, and only
  the beats that land make a sound.
- The Trickster's Feint (R) while the afterimage taunts, for 0.3 s. It is silent unless somebody attacks into it.
- Heavy landings and slams. `FxController:GroundBlast`, the floor blast after a high fall or an air slam, has no sound
  in it. Only the camera kicks.
- The Frost Ice Wall's spikes breaking 1.5 s after they rise. Nothing in the Frost effects plays a sound.

**5. Two placement faults.** `trick_pops` played attached to nothing, so the Trickster's trap was heard at full level
across the whole map, wherever it went off. Fixed 2026-12-11 with the bombs: `trick_bomb` plays at each bomb. `bruiser_tackle`, the
shoulder's thud, plays when the shoulder drives off, hit or miss. The code says no contact cue reaches the client, so
a missed Tackle still thuds.

## The owner's answers of 2026-12-07

**The Trickster's firecrackers become real bombs.** The trap now pops three times, 0.08 s apart: at 0.50, 0.58 and
0.66 s after the press (Startup 0.05, Fuse 0.45, PopSeconds 0.08, in `Combat.Specials.FlipTrap`). The last pop throws.
Three blasts 0.16 s from first to last are a crackle, not three bombs, and a bomb's boom lasts longer than 0.08 s.
So the sound has to follow the design: one bomb, or three bombs far enough apart to hear each one. The spacing is a
combat number, so that is the owner's choice; my suggestion is to start at 0.2 to 0.25 s apart, the last one
biggest. The look changes too (sparks and confetti become bombs), which makes this a design piece of its own, planned
with the owner before it is built. The sound round waits for that plan. After that it is searched as "small bombs
going off in a quick chain", or "one bomb exploding" if it becomes one bomb.

**The menu and round sounds: "its your call but generally yes for all".** My reading: the countdown gets BOTH a voice
and sounds, and hovering a button gets a sound. Soft or punchy is my call. This is the latest word, so it wins over
the 2026-11-16 rule in `Config/VoiceLines` (a voice for two things only, "Ultimate ready!" and the last-players
calls): the countdown gets a voice as well. My call on the style is a split. Menus are soft and physical (card, paper,
cloth, a wooden tap), because ten of the menu sounds the owner judged were "too retro" and all of them were synth
blips. The fight's own calls (the countdown ticks, "fight", the ring-out, the last-players stings) are punchy. The
hover is the quietest and shortest of all, under 0.1 s, because it plays most often. Two practical points come
before the round. First, these sounds play nowhere now, so they have to be wired into the new HUD, which another
session is building (commit 3e4292c, "HUD area 1, third attempt"). That has to be agreed with that work, not dropped
into its files. Second, the five spoken lines are the owner's own voice. A countdown voice in the same voice means
four more lines from the owner ("three", "two", "one", "fight"). The other choice is a voice from a library, which
would not match the others.

## The moments, one by one (only what the live game plays)

### Punches

**The swing of a punch** (`punch_swing` + `swing_heavy`). See finding 1: since 2026-12-07 one sound per swing, since
2026-12-11 Whoosh_low2 for the string (pitch 1, the last punch 0.85); the rest of this entry is how it was found. It plays the moment the punch starts, on every
M1, the air shot, the release of a held punch and the winner's swing in a clash. The two sounds play together, at
pitch 0.85 and 0.88 and volume 0.55 and 0.5. The heavy woosh peaks 0.09 s after the press, which at pitch 0.88 is about
0.1 s, slightly before the fist lands (0.12 to 0.22 s, scaled by class). It is not played beyond 130 studs. For a
round: a light swing, one of four in a string about a third of a second apart, heard over the hit that follows it.

**A punch landing** (`m1_hit`). There are three takes of 0.45 s ("HT M1 Hit 1-3", the owner's own picks from the punch
rounds), with a 3 % pitch change, on the body that was hit. The puncher hears it at the instant their fist meets the
body on their own screen. Everyone else hears it when the server confirms the hit, and it is never played twice. It
plays for every M1 that lands, at most four in a string, and (finding 2) for every hit of every kit special whose
throw is under strength 100. It is settled. The round question for anything replacing it would be "a light punch
landing, up to six times a second".

**A launching hit** (`m1_finish` + `launch`). This plays when a hit's strength is 100 or more, which means the fourth
hit of a string and any special that throws that hard. It is the owner's pick, victim impact (1.27 s), with the
`launch` whoosh ("Whoosh_8", 1.52 s) started at the same instant, so the body flies with a whoosh, and a smoke trail.
The whoosh has never been judged. The round would be "a body thrown hard away through the air, starting on the
punch".

### Guard, clash and bodies meeting

**A punch blocked** and **a punch repelled by a clash** (`punch_crack` + `punch_hit`). These two moments sound the
same. Four takes of "Punch Some Crack And Thud" (1.6 to 1.8 s) play at volume 0.8, together with
`punch_hit` ("Heavy_punch_impact_#3", 1.0 s) at 0.55, on the one who blocked. It is never judged and is two layers.
The moment is "a fist stopped dead by a guard". It is not a hit, so it should not sound like flesh.

**A clash pulse** (`bump`). Each punch of a barrage clash meeting in the middle plays `bump` ("Soccer Ball Kicks On
Surfaces 4", 0.71 s) at pitch about 1. How often a pulse comes is set by the clash; I did not read its rate. It is
never judged. The moment is "two fists meeting, fast and repeated".

**Two bodies bumping** (`punch_hit` + `bump` + sometimes `boom_low`). When two fighters run into each other, three
sounds play at once: `punch_hit` at pitch 0.75 (volume 0.35 to 0.7 with the knock), `bump` at volume 3, and, when the
knock is 60 or more, `boom_low` ("BOOM-Deep Boom 06", 3.3 s, faded out after 0.6 s). This is the bumper-car moment of
the game. It is never judged and is three layers. The round is "two bodies colliding at speed, a solid shove, not a
punch", in a small and a big version, because the size scales with the knock.

### Movement

**The Shift dash** (`dash` + `propel`). Three takes of "Doppler Whooshes Crackly Airy Bursts" (about 2.3 s, faded out
after 0.5 s) play at pitch 1.15 for a tap dash, down to 0.95 for a full charge, and louder the more it was charged
(volume 0.8 to 1.05). Under it, `propel` ("momentum dash whoosh", 0.87 s) plays at volume 0.4. It can happen at most
once every 3 s (PropelCooldown). The same pair is the stand-in for the Boxer's Gut Punch run. It is never judged and
is two layers. The round is "a burst of speed from standing, a short sharp gust", heard at both ends of the charge.

**Charging the dash** (`dash_charge`). This one is held: it plays while Shift is held and stops on release. It
starts at pitch 0.5 and speeds up to 0.95 as the charge builds. Only the one charging hears it. Its takes are
the same Doppler whooshes as `dash`, so the charge and the release are the same recording. It is never judged. The
round needs a sound that can hold or loop and rise: "power building before a dash, up to about a second".

**Footsteps** (`step_grass`, `step_snow`, `step_stone`, `step_sand`, `step_wood`, `step_plain`). One step plays per
footfall, by the floor's surface, louder with speed (volume 0.75 to 1.1), for nearby bodies only. There are three to
five takes per surface, each 0.4 to 0.7 s. They are never judged. They are the most frequent sound in the game, so
they should be quiet, short and dry.

**A heavy landing or an air slam landing.** There is no sound (finding 4). There is a floor blast and a camera kick,
and that is the moment a ground thud would fill.

### The kits (in the shop's order; R is the special, T the mobility move)

**Boxer, Barrage (R).** It has no sound of its own. After 0.2 s, six punches go 0.125 s apart (0.75 s), each playing
only its clip, and each that lands plays `m1_hit`. The last throws. Whether the Barrage wants one flurry sound over
the six beats, like the ultimate's `ult_barrage`, is a design question for the owner. If yes, the round is "six fast
punches in 0.75 s, one sound".

**Boxer, Gut Punch (T).** The dash pair plays as he runs in (up to 37 studs at 75 a second, at most 0.5 s), then the
punch lands with `m1_hit` or `m1_finish`. It has no sound of its own.

**Tempest, Gale Step (T).** `dash` plays at pitch 1.3 at the press. 0.24 s later, where he arrives, `wind_pop` plays
(the owner's pick, the speed woosh cloth, 1.25 s). It is settled. The pitch-1.3 dash before it has never been heard
with it.

**Tempest, Twister (R).** `dash` plays at pitch 0.7 at the press. At 0.25 s the tornado forms and `wind_twister`
("cyclone howl", 1.6 s, faded at 1.4 s) plays, attached to the tornado, which travels 22 studs a second for 1.2 s. As
it finishes and throws, `launch` plays at 0.8. `wind_twister` was marked bad ("no impact, sounds like a spinning twist
thing rather than a strong tornado"). **The moment is one long sound that travels**: a tornado forming with a hit and
roaring for about 1.2 s, then breaking. A short whoosh will not fill it. Search words: "tornado", "whirlwind",
"wind storm".

**Bruiser, Tackle (T).** `dash` plays at pitch 0.7 at the press. At 0.12 s, as the shoulder drives off,
`bruiser_tackle` (1.2 s) plays, hit or miss (finding 5). He runs 75 studs a second for 0.6 s. It was marked good,
with "a weird extra sound after the initial hit". It is a drive-off, not a contact, so the thud on a miss is a
fault to fix in code, not in the sound.

**Bruiser, Quake (R).** `swing_heavy` plays at pitch 0.7 at the press, as the wind-up. At 0.4 s, at the slam,
`bruiser_quake` (1.4 s) plays. It is settled. Its throws play `m1_hit` (strength 80).

**Inferno, Jet Dash (T, `Combust`).** It is silent (finding 4). It builds from 50 to 140 studs a second over 0.42 s
and shoves whoever it meets. Its moment is "a jet of fire firing up and roaring for under half a second". That role
does not exist yet; `fire_launch` is the old Blastoff's sound and is not wired.

**Inferno, Fireball (R).** `swing_heavy` plays at pitch 0.8 at the press, during the 0.22 s tell. The ball flies 85
studs a second, up to 40 studs (0.47 s at most), and bursts with `fire_blast` (the owner's pick, Explosion3, 2.28 s)
where it hits. It is settled. Nothing plays while the ball flies. A travelling fire hiss would be new.

**Frost, Frost Dash (T).** `ice_freeze` ("Air Fingers Short Swooshing Bursts Sucking 2", 2.43 s) plays at the press;
the slide runs 110 studs a second for 0.36 s. Whoever it catches is frozen for 1 s. On the freeze, `ice_shatter`
plays at pitch 1.3 (faded at 0.8 s) together with `punch_crack` at 1.6. When the ice breaks, `ice_shatter` plays at
1.05 with `punch_crack` at 1.3. The hit sound comes on top. It is never judged. These are three moments with three
questions: "an icy slide setting off", "a body freezing solid", "ice around a body shattering".

**Frost, Ice Wall (R).** `ice_whoosh` ("Wood Swish Ruler Whoosh", two takes of 0.6 to 0.7 s) plays at pitch 0.8 at
the press. At 0.3 s, at the stomp, ONE `ice_wall` (1.45 s) plays for the whole run of spikes. The spikes stand
1.5 s and break in silence. `ice_wall` was marked bad ("no impact"). The moment is "a stomp that bursts a wall of ice
out of the floor", one sound with a hard start. Search words: "ice", "ice break", "ice burst", "earth wall".

**Trickster, Flip Trap (T).** `dash` plays at pitch 1.6 at the press, for the dive roll (0.22 s). Since 2026-12-11
three bombs go off at 0.50, 0.65 and 0.80 s, each with `trick_bomb` played in 3D at that bomb (pitch varied 4 %), each
fading the last one's tail over 0.08 s; a stand-in recording until the round. The bomb hits play no `m1_hit` on the
victim (the blast is the hit). A quiet fuse hiss is agreed, not yet sourced.

**Trickster, Feint (R).** It is silent while the afterimage taunts (0.12 s plus 0.3 s). If somebody attacks into it,
`trick_whoosh` (combat_weapon_whoosh4, the owner's pick, 0.46 s) plays as he blinks behind them, and 0.08 s later
the punish lands with `m1_hit` (strength 85). It is settled.

**Beast, Claw Drag (T, `BeastLeap`).** It is silent (finding 4). There are three surges 0.13 s apart, peaking at 148
studs a second, and it carries whoever it catches. Its moment is "three bounding bites forward". No role exists for it.

**Beast, Maul (R).** After 0.12 s the Beast lunges (60 studs a second for 0.55 s) and rakes four times, 0.13 s apart.
`beast_rake` (the owner's pick, jedah flurry, 2.03 s, loud for 0.8 s) plays ONCE at the first rake. Each rake that
lands adds `m1_hit` (finding 2). It is settled. Whether the flurry's strikes line up with the four rakes is for the
play test.

**Dragon, Wingbeat (T).** `dragon_wing` (1.05 s) plays at 0.1 s, as the wings beat; the move runs 0.7 s. It was
marked bad. It is one big wing stroke that throws the Dragon forward. Search words: "wing flap", "wings", "big wing".

**Dragon, Dragon Breath (R).** It is silent through the 0.35 s wind-up at the mouth. Then `dragon_roar` (1.6 s, faded
at 0.8 s) plays as the fire pours for 0.8 s. Up to eight ticks 0.1 s apart each play `m1_hit` on whoever is in the
cone, and the last gout throws. Every body the fire coils around also gets `fire_blast` 0.31 s after the coil starts.
The roar was marked bad ("sounds like ur breathing... we want it exaggerated"). The moment is "a dragon's roar with
fire pouring out, 0.8 s, then cut". It has to carry over a stack of small hits.

### Ultimates

**Haymaker Rush** (every kit except the Inferno, `Core/Ultimates`). `ult_bed` ("Hollow Rumble 2", a 77 s drone) swells
in under the scene from the start. At 1.14 s the first blow plays `m1_finish`. At 1.70 s `ult_barrage` plays once
over the 16-punch flurry. It is still a `SoundCandidates` role, option A playing until it is picked. At 3.84 s the
uppercut plays `m1_finish`. At 5.55 s every sound is cut to silence. At 5.70 s the haymaker plays the front 0.4 s of
`ult_haymaker` ("HT Heavy Hit", 2.6 s). At 6.15 s the whole of it plays as the target is thrown. The owner's swap of
`m1_finish` changed both blows of the ultimate too. That needs checking in the ultimate's own timing, not only in a
string.

**Flashover** (the Inferno's ultimate). `m1_finish` plays at the contact. `ult_release` (a `SoundCandidates` role)
starts with it, skipped ahead so that its boom lands on the boom cue. The owner's swap of `m1_finish` changed this
contact too.

## What this changes in the order of rounds

1. **Before any new search, the play test of the five swaps** (`m1_finish`, `swing_heavy`, `wind_pop`, `beast_rake`,
   `fire_blast`), on film at real speed with sound. Listen for the stacking in findings 1 and 2: the swing under
   every jab, and the hits under the Maul flurry. The `m1_finish` swap also has to be heard in both ultimates.
2. **The punch swing settled as one sound**: a light swing round for hits 1 to 3, if the owner agrees to finding 1.
3. **The missing moments**, each one round with the question written above: the ring-out (the game's main event,
   which needs wiring), the heavy landing, the Jet Dash, the Claw Drag. The block and bump moments are judged blind
   for the first time.
4. **The bad ones with a clear moment now**: `wind_twister`, `dragon_roar`, `ice_wall`, `dragon_wing`.
5. **The menu and round set**, in my style split above, after the HUD work agrees where the sounds are wired, and
   with the owner's answer on who voices the countdown.
6. **The Trickster's bombs**, after their design plan.

Unwired roles stay in `SoundBank` until the owner says to drop them. The archived kits' sounds go with their code if
those kits are ever deleted.
