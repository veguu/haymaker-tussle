# Ring-out finishers: one scene per class, and the light (plan v2, 2026-12-11, waiting for the owner's review)

## What the owner asked for

The owner, 2026-12-11, in four messages:

1. "ringout should also have its own vfx like super smash where u can see light in the air where they fall".
2. After the first draft (v1, commit 6cb171f, a single column of light for everyone): "note that each ring out vfx
   should be different according to each class".
3. "or i mean like the class of the pusher not the one getting pushed".
4. "like a dragon player would show the victim getting eaten or something by a dragon or something for that ringout
   anim".

So this is no longer one effect. It is a **ring-out finisher**: a short scene, two to three seconds long, played
where the victim went out, in the theme of **the class of whoever knocked them off**. A Dragon's ring-out shows a
dragon eating the victim. Someone who fell off on their own, with nobody credited, gets the plain light from v1,
which stays in this plan as the "no class" finisher. The Smash idea survives in every one of them: it happens at the
exact place the fighter left, it rises from there into everyone's view, and it ends in a column of light that can be
seen from anywhere on the arena.

It belongs with the ring-out sound (`design/sound_ringout_plan.md`), which another session is choosing; its latest
brief is "more like a SHINE sound with impact, like super smash". The finisher and the sound start on the same
frame (see "When it starts", which proposes moving both).

The Dragon's scene is the owner's own idea. **The other seven are my proposals** for the owner to accept, change or
replace: the owner plans the moves and their look, and nothing of mine goes in without their word.

Nothing is built. Every step below is marked **Studio** or **no Studio**; all no-Studio work comes first.

## What is there now, read from the code

When someone goes out today, nothing marks the spot. The server (`src/server/Services/RoundService.luau`) checks
every fighter on each Heartbeat (`checkOuts`). A fighter is out once their root is more than 30 studs below the arena
(`Arena.EliminationDepth`, so below Y 70 on the arena whose floor sits at `CenterY` 100) or more than 60 studs past
the live map's oval (`Arena.PlayAreaMargin`), by `Round.isOut` on `ActiveArena.get()`. At that moment `noteOut` writes
down the victim's name, the time and, already, **the root's position** (`out.pos`, nil only for someone who left,
reset or died). Outs then wait half a second (`Arena.EliminationBatchSeconds = 0.5`) so that people knocked off
together settle together. `settleOuts` then works out the credit (`Round.credit`: whoever last hit them, if within
`Round.CreditSeconds` 4 of going out), fires the `RingOut` remote to every client with
`(victimName, creditedName?, "knocked" | "fell" | "left")`, pays the pusher's coins through `lastHitters[model]` (the
pusher's Model, written by `NoteHit`), and sends the victim to the lobby. The position is used only by the round-end
camera (`lastOutAt`); it is never sent to clients.

On the client, `src/client/Controllers/RingOutSoundController.luau` plays the `ring_out` sound flat, once per batch,
never for "left", through the pure rule `src/shared/Core/RingOutCall.luau`. The admin HUD preview
(`src/server/Services/HudPreviewService.luau`, lines 92-94) also fires `RingOut`, with only a name, a credit and a
cause. The `RingOut` remote is made by RoundService itself rather than declared in `src/shared/Net.luau`; this plan
leaves that as it is.

**Classes.** A player's class is the `HT_Class` attribute, which `MoveService.wearClass` keeps equal to the class of
the kit they wear (`Config/Abilities`). The eight active kits give eight classes: **Brawler** (the Boxer kit),
**Inferno**, **Frost**, **Tempest**, **Trickster**, **Beast**, **Dragon** and **Bruiser**. Samurai (class Slayer)
and Archer (class Sniper) are archived weapon kits that no one can wear, and Berserker has no kit. Fill bots have no
`HT_Class`; the bot plan has them on the Boxer until they get kits, so a bot counts as a Brawler. Each class already
has its own palette and textures for its hits in `src/client/Fx/Kits/KitM1Sets.luau`, and the finishers draw on
those so a class's ring-out matches its punches.

What a player sees today: the victim slides off the edge (knockback is the upright bumper-car slide), drops below
the rim out of sight, and half a second to a second later is counted out and vanishes to the lobby. Unless you were
watching them fall, you don't know anyone went out, where, or who did it.

## References and what they teach (research)

There is nothing on ring-outs, Smash or kill effects in the vault's `63 VFX Creation/VFX Reference Library.md`
(searched for "smash", "ring out", "KO", "blast", "pillar", "kill effect"). I found these myself:

**The Smash Ultimate blast KO**, for the light. "Super Smash Bros Ultimate Blast Zone Green screen", YouTube
`NEEb2ellrkU` (one bottom blast cut out on green, 50 fps), read frame by frame at 25 fps; "Smash Ultimate Kill Screen
And Blast Effect At The Same Time Glitch", `9h5tHc5QE6E`, the same blast in a match; SmashWiki,
[Blast line](https://www.ssbwiki.com/blast_line) and [KO](https://www.ssbwiki.com/KO) (every fighter's blast is the same,
in their player-slot colour, pointing the way they were sent; corner KOs tilt it only to be easier to see). Beat by
beat at 25 fps: frame 0 a short wide tongue of light at the bottom edge; frame 1 already at full height, a flame-shaped
column with a flat white body and a thin coloured edge, ragged at the tip; frames 1 to 11 (to 0.48 s) its height
**jumps every frame in no order** (tall, middle, short, tall, tall, short...), with thin vertical lines flicking up
beside it; frames 12 to 15 it narrows to a sliver; to about 0.96 s only small four-point sparkles drift up; then
nothing. No smoke, ring or debris. The principle: **start at the exit point and point back at the stage, full size in
one or two frames, white body with a coloured edge, flicker instead of tween, half a second bright and a second in
all, end in sparkles.**

**Roblox BedWars kill effects**, for the scenes. "*UPDATED* All Kill Effect SHOWCASE Roblox Bedwars", YouTube
`K4TNS3WCfRI` (35 s), read at 2 fps; the longer rankings "ALL Kill Effects Ranked from Worst to Best (Roblox BedWars)"
`Q8WDQphk7-c` and "All Kit Contract Kill Effects" `lzTWdNTQFL4` are next to study in full before each scene is built.
What the showcase shows: the victim's body stays where they died while the effect happens to it (the body is shut in a
coffin, turned into a snowman, wrapped in a gift box, lifted by a green UFO beam, spun away by wind); each lasts about
1.5 to 3 seconds; each is one clear idea a stranger can name ("a UFO took him"); and each is themed on the killer's
cosmetic, which is exactly the owner's "class of the pusher". What does not carry over: BedWars plays them on the
floor in front of the killer. Ours happen under the rim, below the floor, so every scene must **rise into view**.

What is my own reasoning and not from a reference: the height everything reaches (below), the two-part shape of
every finisher (scene, then the class's light), the use of a copy of the victim's body, and all seven class scenes
except the Dragon's.

## The shape every finisher shares

Every finisher, plain or class, has the same skeleton, so they read as one family and cost the same:

1. **The catch (0 to 0.1 s).** On the frame the fighter crosses the out line, a one-frame flash marks the spot and
   the victim's body stops there: the client hides the real body and puts a **copy of it** at the crossing point,
   posed as it was, so the scene has someone to act on (as BedWars keeps the body). The real body carries on to the
   lobby unseen.
2. **The scene (0.1 to about 2 s).** The class's idea happens to the copy, and it **rises**: the copy and whatever
   takes it climb from the crossing point (Y about 70, under the rim) to about 40 to 50 studs above the arena floor,
   where everyone on the arena sees it. A scene that stayed under the rim would be seen only by someone leaning over
   the edge.
3. **The light (the last 0.5 s, about 0.5 s long, then about 0.5 s of sparkles).** The scene ends in a column of
   light in the class's colours, built like the Smash blast (instant, flickering, white body with a coloured edge,
   sparkles), standing up from the crossing point to about 50 studs above the floor and leaning about 15 degrees in
   toward the arena's centre. This is the "light in the air where they fall" from the owner's first message, and it
   is what a player who was looking elsewhere catches in the corner of their eye.
4. **Gone by about 3 s at the most.** Nothing stays.

Why 50 studs above the floor: the arena's radius is 97, so a fighter on the far side is about 200 studs away; 50 studs
there is about 14 degrees of their view, about a quarter of the screen's height. Seen, not screen-filling. It is my
number, to be checked in the first film.

**Direction.** Out through the bottom (the usual case), the light stands up and leans 15 degrees inward, and the scene
rises straight up. Out past the side (someone launched far out while still high, which uppercuts and slams can do),
the light leans 45 degrees inward, aimed back over the arena as Smash tilts its corner blasts, and the scene plays
where they are with no rise. The arena's centre comes from `ActiveArena.get()`, which the client already reads in
`MovementController`.

**Many at once.** Each victim gets their own finisher at their own spot, so three knocked off together are three
scenes around the rim. At most four play at a time; a fifth at the same moment gets only the light.

**Who sees it.** Everyone, in the world (not on the screen): the fighters on the arena and the eliminated players
watching from the lobby. The victim is in the lobby by then.

**Size and cost.** Each scene is one small model (a few MeshParts made in Blender), one keyed animation, the copy of
the victim (an R6 body, six parts plus accessories) and a handful of emitters. FxKit's phone share of particles
applies as everywhere.

## The plain finisher (fell on their own, or a class with no finisher yet)

The v1 light alone, no scene: the one-frame flash at the crossing point, then the column (white body, a warm gold edge,
flickering for half a second), then sparkles, gone in about a second. No copy of the victim. It also plays for an
unknown or archived class, so a future kit shows something until its own finisher is made.

Built from the game's library, not from the fire pillar (which v1 proposed; the fire pillar now belongs to the
Inferno): the column from VFX Studio's `Images/SparkLong` (`VsLongStar`, a plain white streak) stretched tall, two
layers (a wider, dimmer gold one behind a narrower white one), each emitting eight to ten overlapping column particles
over the half second with random 0.08 to 0.2 s lives at 60 to 110 % of full height, so the top edge jumps like
Smash's; the flash from `VsRayStar` (VFX Studio "pureblast"); thin side lines from `LibLensLine`; a soft glow at the
base and one PointLight (warm white, range about 40, fading over 0.4 s) so the rim is lit for a moment; then 12 to 16
sparkles from `SparkleThin` drifting up. The tall shape needs Squash or, if Squash can't stretch a particle that far
(the vault's beam tutorial T18 uses Squash from -3 to 3; I haven't found Roblox's limit documented), a Beam with the
same texture. Brightness is set by eye in Studio, starting low (pro values of 10 to 18 come out as a white ball here).

## The class finishers

Each is described with its idea, its beats, what it is made of, and what keeps it from looking like another class.
Every model is made in Blender (Blender MCP), grey with colour from Blender-made textures, and every animation is keyed
in Blender and exported as a baked track through the project's exporter; no Roblox plugin creates anything. Effects
come from the game's VFX library and each class's own textures in `KitM1Sets`, and the owner's rule that a kit's hit
must be recognisable with the colour removed holds here too: each finisher has its own shapes, not a recolour.

### Dragon: the dragon eats them (the owner's idea)

The copy hangs at the crossing point for a beat, arms up, as if it had stopped falling. Then a dragon's head and long
neck surge up from below it in one curving strike, jaws wide: the jaws close on the copy at about 0.4 s and the head
keeps climbing with it, the copy's legs kicking out of the mouth, up past the rim to about 40 studs above the floor
by 1.0 s. There it throws its head back and swallows (the legs are gone at 1.3 s), holds a moment with its throat
glowing gold, then breathes a column of gold-and-green fire straight up (the class's light, 1.5 to 2.0 s) and
sinks back down out of sight as the fire becomes sparkles and embers. Gone by about 2.6 s.

Made of: a dragon head, jaw and neck in Blender (the jaw a separate bone so it can open and close; the neck a chain of
bones so it can curve like a snake striking, not a stiff pole), scaled so the open jaws are about two character heights
across; the Dragon palette (gold `hot`/`light`, green `mid`, deep green `dark`); its fire from the Dragon's own
`StylizedFireSlash` and the gold flame burst its hits use. The swallow is the readable moment, so the camera of anyone
across the arena must see the jaws close: the strike comes up on the arena's side of the copy, not behind it.

What I'm unsure of: how much of a dragon to show. A head and neck is the smallest that reads as "a dragon ate him";
wings opening behind it at the top would make it unmistakable but double the model work. My pick is head and neck
for the first build, with wings as a later add if the owner wants them.

**Study for the Dragon (2026-12-11, after the owner's "Yes, Dragon first").** One reference for the scene, as the owner's
rule asks: **"Roblox Studio - Dragon's Descent"**, YouTube `7p0BEtHAj_U` (9.8 s, 30 fps, a Roblox VFX showcase), read
at 4 and 10 fps. What it does, beat by beat: a burst of flat lilac smoke blooms out at about 1.8 s and fills a third of
the screen in 0.2 s, with black specks and one hot orange streak in it; a dragon's head forms out of the smoke over the
next 0.5 s (first a hot orange eye glow inside the cloud, then the toothed jaw, then the head); the head is a single
flat colour with thin dark ink lines drawn on it for its scales, whiskers and brow, a row of white zigzag teeth, and
two hot orange eyes that are the only other colour; smoke keeps boiling off its back and whiskers trail as thin curled
lines; it turns its head for about a second, rears up with its jaws wide open (about 6.2 s), and plunges down with
white wind crescents sweeping round it; the cloud it leaves fades over a second. What it teaches for ours: **the
dragon is a spirit made of light and smoke, not a solid animal**, so one mesh head with a flat colour and inked lines,
born out of a smoke burst and dissolving back into it, reads as a dragon; the eyes are what make it alive; and the
jaws-wide rear before the strike is the readable beat. For the strike itself: "Full speed snake strikes - then in slow
motion", `s9Eev3Ev1mU` (three vipers, high-speed footage): the neck goes from an S-curve to nearly straight in about
a tenth of a second, the jaws open wide during the lunge, not before it, and close at contact. Ours: the head forms from a
gold-green smoke burst under the copy, rears for 0.2 s with jaws wide, strikes up in about 0.12 s and closes on it,
then climbs. Colours from the Dragon palette: the head's body the class green (`mid`), inked in deep green
(`dark`), gold eyes and throat (`hot`, `light`), white teeth. Head and jaw only, with a short neck that trails into
smoke (the reference has no visible body either), so wings are not needed.

### Inferno: burnt to cinders (my proposal)

A fire pillar erupts up from below the copy at 0.1 s and carries it up inside the flames to about 40 studs above the
floor. The copy blackens to charcoal on the way up (its parts' colour tweened to near black), and at the top it
crumbles: its parts break into glowing embers that drift up and out. The pillar becomes the class's light: white-hot
core, orange edge. Gone by about 2.2 s. Made of the artist's fire pillar `Fx/Pack/FirePillar.rbxm` (already Inferno's,
for its leap), scaled several times taller, with its smoke kept short; the Inferno palette; embers from
`GlowingEmbers`. No new model, only the copy's crumble (parts unanchored with small outward velocities) and keyed
timing.

### Frost: frozen and shattered (my proposal)

Ice grows over the copy in two or three frames, sealing it in a block, and a spike of ice shoots up from below and
carries the block up above the rim. At the top the block cracks and shatters: the pieces split into smaller pieces
instead of shrinking (the ice break the owner approved worked that way), glinting, and fall away; the light is a pale
cyan column. Gone by about 2.4 s. Made of: an ice block and spike modelled in Blender with the Frost kit's baked frost
texture, and FrostFx's approved ice pieces and chunk timing (white-hot 0.2 s, then glowing ice).

### Tempest: carried off by the wind (my proposal)

A green tornado spins up from the spot, the copy caught in it, turning round the funnel and climbing, up past the rim
and on up into the sky until it is a speck that ends in a single star twinkle (the cartoon "blasted off" exit). The
tornado thins away beneath it and the light is a green-white column. Gone by about 2.8 s. Made of the Tempest's own
`Fx/Kits/Tornado.luau` (bands, rings and sweeps, already built for Twister), much taller and narrower; the copy's spin
is keyed, not computed.

### Trickster: shot off as a firework (my proposal)

A puff of magenta and violet smoke covers the copy; out of it a striped cartoon rocket with a fizzing fuse launches up,
the copy riding it, whistling up above the rim, and bursts into a star-shaped firework of confetti and sparkles that
spells the class's colours. The light is the firework's own fall of sparkles. Gone by about 2.5 s. Made of: the rocket
in Blender, in the look of the Trickster's bomb model (`HT_KitModels.TricksterBomb`, same paint); the Trickster's
`VsSparkles` and confetti.

### Beast: dragged under by a giant claw (my proposal)

Three glowing claw marks slash across the air where the copy hangs (the Beast's claw marks, huge), and a giant clawed
hand of rust-and-bone light reaches up from below, closes round the copy and drags it down out of sight. Where it went
down, the three marks stay hanging in the air for half a second and then fade upward into the class's light. Gone by
about 2.2 s. It is the only one that goes down instead of up, so the marks are what everyone sees above the rim. Made
of: the hand in Blender (it can reuse the shapes of the Beast's claws model); the Beast palette; the claw marks from
`Tex.Claw`.

### Bruiser: punched into the sky by the ground (my proposal)

A giant fist of rock erupts up from below the copy and uppercuts it: the copy flies straight up far above the arena
and ends in a star twinkle, while the rock fist cracks and crumbles into chunks and dust that fall back. The light is
a warm white column where the fist stood. Gone by about 2.3 s. Made of: the rock fist in Blender with a stone
texture; the Bruiser's rock chips and dust (`KitM1Sets` Bruiser), clouds that merge into one mass (no round puffs).

### Brawler (the Boxer, and every bot): the knockout bell (my proposal)

The basic kit stays basic. The copy is struck up out of the crossing by a big white punch-star burst, spins once as it
rises above the rim, and a ring bell's "ding" is shown as a burst of three bright four-point stars round it (the
cartoon knocked-out stars) before it fades; the light is the plain white-and-gold column. Gone by about 1.8 s. No new
model. Because every fill bot is a Brawler, this is the one players will see most, so it must not wear out: short,
clean, no gag.

## When it starts, and what the server sends

**When.** The scene must start **when the fighter crosses the out line**, not when the batch settles half a second
later: by then the body has fallen another 50 studs or more and the moment is gone. Everything the finisher needs is
known at the crossing: `noteOut` already has the position, and the credit (`Round.credit` with `lastHits[model]` and
the out's time) can be worked out right there, the same way `settleOuts` works it out later. So the server fires a new
moment at the crossing.

**What is sent.** A new RemoteEvent `RingOutFinisher` beside `RingOut` in `HT_RoundState`, fired to all clients from
`noteOut` for every out that is not "left", with: the victim's character Model (so the client can copy it), the
crossing position (Vector3), and the pusher's class (a string, or nil when nobody is credited). The pusher's class is
`HT_Class` on the pusher's player, read through `lastHitters[model]` and `Combatants.playerOf`; a bot pusher is
"Brawler". `RingOut` itself, the feed and the coins are not changed.

The client can't work these out itself: `RingOut` carries display names, which bots can share; and the real body has
moved on by the time anything arrives.

**The sound.** Since the finisher and the sound are one moment, the ring-out sound should start on this new event
too, not half a second later on the settle. That is a change in `RingOutSoundController` (another session's file), so
I'd hand it to the sound session as a note rather than edit it. The once-per-batch rule still works, because outs in
one batch cross within half a second of each other. Until then the sound comes up to half a second after the
finisher starts.

**The copy of the victim.** On receiving the event the client clones the victim's Model (setting `Archivable` on its own
copy first, which is client-side only), strips scripts, the Humanoid's state and anything physical, anchors it at the
crossing point in the pose it had, and makes the real body locally invisible (`LocalTransparencyModifier`) until it is
sent away. If the Model isn't on this client (nil because of streaming, or already gone), the finisher plays without
the copy (the creature still strikes, the light still rises). Whether the place has streaming on is not in
`default.project.json`; I'll read it from the place before building.

## The code (all no Studio to write)

- `src/server/Services/RoundService.luau`: make the `RingOutFinisher` remote in `KnitInit` beside `RingOut`, fire it
  from `noteOut` (not for "left"), and describe it in the module's header where the contract is written. About 15 lines.
- `src/shared/Core/RingOutFinisher.luau` with `tests/RingOutFinisher.spec.luau`: the pure rules. Which finisher plays
  (the class's, or "Plain" for no class, an unknown class or an archived one; nothing for "left"); where its base goes
  and which way the light leans (straight up leaning 15 degrees inward for a bottom out, 45 degrees for a side out,
  the right way on every side of the oval); whether a fifth at once gets only the light.
- `src/client/Controllers/RingOutFinisherController.luau`: listens to the new remote (hooking `HT_RoundState` when it
  appears, as the sound controller does), makes the copy, asks the rule which finisher and where, and plays it. Every
  call in `pcall`: a failed finisher never touches the round or the sound.
- `src/client/Fx/RingOut/`: one module per finisher (`Plain`, `Dragon`, `Inferno`, `Frost`, `Tempest`, `Trickster`,
  `Beast`, `Bruiser`, `Brawler`) with a shared `Common` (the catch flash, the class light with its palette, the copy
  helpers), so each class module holds only its own scene.
- The models and animations: Blender files under `design/ringout/`, exported through the project's exporter; models
  reach the game the way the kit models do (`Fx/KitModels`), and the tracks as data.
- The four checks (`rojo build`, `lune run test`, `selene src`, `stylua --check`) before every commit.

## Order of work

1. **No Studio.** The server moment, the pure rules with their spec, the controller, the plain finisher and the shared
   parts. Read the place's streaming setting with Lune.
2. **No Studio.** Study the BedWars kill-effect rankings (`Q8WDQphk7-c`, `lzTWdNTQFL4`) in full for the creature and
   grab ones, and find a reference for a snake-like strike (a real snake or eel strike, and a Roblox dragon
   attack) before keying the Dragon. Write what each teaches into the Dragon's section above.
3. **No Studio.** The Dragon in Blender: head, jaw and neck model, its texture, its strike-swallow-breathe animation
   with the copy's kicking legs keyed as one performance, exported.
4. **Studio, one visit.** The plain finisher and the Dragon in a play test against fill bots: the Dragon knocking a bot
   off, filmed at real speed from the game camera, from the knocker's view and from the far side of the arena; a bot
   that falls on its own (plain); two at once. Save, stop Play, close.
5. **The owner judges the Dragon and the plain light** as the one complete example (my rules: a new kind of thing gets
   one complete example first).
6. Then the other seven, as agreed, without stopping: each built no-Studio first, all filmed in one more visit, sent
   together. Committed and pushed on `combat-study` as each is done.

## What I'm unsure of

- Whether the place streams characters, so whether a client always has the victim's Model to copy.
- Whether Squash can stretch a particle seven times taller than wide (or the column becomes a Beam).
- Whether particles this tall thin out at 200 studs on lower graphics levels; the far-side film is the check.
- How a copy of a character with many accessories looks when cloned and anchored mid-pose; the first film shows it.
- How busy four finishers at once look in a 25-player round; the "fifth gets only the light" cap may need to be lower.

## How to judge it

In the real-speed films: from the knocker's view, the moment the bot goes over the edge, a flash marks the spot, a
dragon's head comes up out of the drop, closes its jaws on the bot and climbs into plain view above the rim, swallows,
and breathes a gold-and-green column of light into the sky; it is all gone in under three seconds. From the far side,
the dragon's head and the column are clearly seen above the far rim without covering the fight. A bot that falls by
itself gets only the white-and-gold light. Two bots knocked off by the Dragon at once give two dragons at two places.
Nothing is left behind, nothing errors in the output, and the fight around it never stutters.

## Questions for the owner

1. **The seven proposals.** Dragon: eaten (yours). Inferno: burnt to cinders in a fire pillar. Frost: frozen in a block
   and shattered. Tempest: carried off by a tornado to a twinkle in the sky. Trickster: shot off on a firework. Beast:
   dragged under by a giant claw, leaving three claw marks in the air. Bruiser: uppercut into the sky by a rock fist.
   Brawler: struck up with knocked-out stars, kept short because every bot is a Brawler. Which to keep, and which to
   change?
2. **When.** Start at the moment the fighter crosses the line (my pick, so the scene acts on them as they fall), with
   the ring-out sound moved there too?
3. **Length.** About two to three seconds each, all of it at the rim, while the fight goes on. Or shorter?
4. **The Dragon's size.** Head and neck only for the first build, wings later if you want them?
5. **Fell on their own.** The plain white-and-gold light, no scene?

## Build log (Dragon first)

**2026-12-11, the Dragon modelled and keyed (`design/ringout/dragon_finisher.py`, headless Blender 5.3).** A head and a
separate jaw, each one closed voxel-remeshed surface (decimated to about 7300 and 1600 triangles), swept horns, whiskers,
frills and a short mane as tubes and cones, white teeth, two gold eyes; skin baked from a Blender material (green, deep
green ink cells, a warm belly) to `DragonSkin.png`. Three fixes in place from its own stills: the first head was a bush of
spikes and thin pieces (rebuilt as one chunky closed surface with fewer, shorter spikes); the jaws closed under the copy
instead of round it (the snout now strikes up turned on its side, the jaw opening downward about its hinge, and the copy
rides 5.5 studs inside the mouth); at its first size it was about a fighter and a half long, which read as small beside
the reference's dragon, so it plays at 1.8 times (about 24 studs long). The constraint carrying the copy now ignores the
head's scale (it jumped 4 studs at the catch before).

**Uploaded on the owner's word ("Yes, upload and save", 2026-12-11), group 2970443, all approved:** DragonHead
70609014448358, DragonJaw 108017047262994, DragonEyes 94908909129421 (Models, from GLB), DragonSkin 73177217060609
(Image: the GLB carries no texture, the skin being an emission material, so it is set as each part's TextureID).

## Sound (owner, relayed 2026-12-11)

The finisher's own audio is the one sound everyone hears at a confirmed ring-out: "please make a universal sound for the death too, when its truly confirmed", then "however nvm, this will just be the ring out vfx, which will obviously have audio". Since 9ef4881, `crit_hit` plays at the hit (Core/KoPredict, Net KoHit). At the batch's settle, RingOutSoundController plays only the knocker's private class note. Don't edit RingOutSoundController for the finisher.

Still to do: a sound plan for each scene, beat by beat, agreed before building (Dragon: the burst, the jaws closing, the gulp, the fire breath; the plain light: one rising tone). Per the owner's rule against matching sounds to every hit, each scene gets one whole sound covering its beats, not a sound per beat. The finisher is built with no sound so far.
