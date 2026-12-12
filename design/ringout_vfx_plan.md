# The ring-out light (plan, 2026-12-11, waiting for the owner's review)

The owner, 2026-12-11: "ringout should also have its own vfx like super smash where u can see light in the air where
they fall". Smash Bros is the example of the idea, not something to copy: a burst of light at the place a fighter
leaves the stage, seen by everyone. It belongs with the ring-out sound (`design/sound_ringout_plan.md`), whose
latest brief is "more like a SHINE sound with impact, like super smash". The two are one moment, so this plan
times the light to the sound: a bright shine with a hard start.

Nothing here is built yet. Every step is marked **Studio** or **no Studio**; the no-Studio steps come first and the
Studio steps are one short visit at the end.

## What is there now, read from the code

When someone goes out today, nothing marks the spot. The server (`src/server/Services/RoundService.luau`) checks
every fighter on each Heartbeat (`checkOuts`). A fighter is out once their root is more than 30 studs below the arena
(`Arena.EliminationDepth`, so below Y 70 on the arena whose floor sits at `CenterY` 100) or more than 60 studs past
the live map's oval (`Arena.PlayAreaMargin`), using `Round.isOut` on `ActiveArena.get()`. At that moment `noteOut`
writes down the victim's name, the time and, already, **the root's position** (`out.pos`; nil only for someone who
left, reset or died, because they have no root to read). Outs then wait half a second
(`Arena.EliminationBatchSeconds = 0.5`) so that people knocked off together settle together. `settleOuts` then fires
the `RingOut` remote to every client with `(victimName, creditedName?, "knocked" | "fell" | "left")`, and sends the
victim to the lobby. The position the server wrote down is used only for the round-end camera (`lastOutAt`); it is
never sent to the clients.

On the client, `src/client/Controllers/RingOutSoundController.luau` listens to that remote and plays the `ring_out`
sound flat, once per batch and never for "left", through the pure rule `src/shared/Core/RingOutCall.luau`. The
admin preview (`src/server/Services/HudPreviewService.luau`, lines 92-94) also fires a `RingOut` with only a name,
a credit and a cause. The `RingOut` remote is made by RoundService itself rather than declared in `src/shared/Net.luau`;
that is how it was before this plan and this plan does not change it.

So what a player sees now: the victim slides off the edge at speed (knockback is the upright bumper-car slide), drops
below the rim out of sight, and between about half a second and a second later (the 30-stud drop, plus up to half a
second of batching) is counted out and vanishes to the lobby. Unless you were watching them fall, you don't know
anyone went out, or where.

## What the reference does (research, measured)

There is no ring-out or Smash reference in the vault's `63 VFX Creation/VFX Reference Library.md` (searched for
"smash", "ring out", "KO", "blast", "pillar"); the nearest filed things are the GPO Pika "star-flash explosions"
(`Id2g8uuzRNE`, filed for the glint sound) and the shine-type textures in the game's library. So I found the
reference myself:

* **"Super Smash Bros Ultimate Blast Zone Green screen"**, YouTube `NEEb2ellrkU` (3 s, 1280x720, 50 fps): one blast
  KO through the bottom blast line, cut out on green. I read it frame by frame at 25 fps
  (sheets in my scratchpad, not kept in the repo).
* **"Smash Ultimate Kill Screen And Blast Effect At The Same Time Glitch"**, `9h5tHc5QE6E` (10 s): the same blast in
  a real match, to see it against a stage and a camera.
* SmashWiki, [Blast line](https://www.ssbwiki.com/blast_line) and [KO](https://www.ssbwiki.com/KO): every fighter has
  the same KO blast, a large colourful burst that extends in the direction the fighter was sent, in the colour of
  their player slot; corner KOs point it diagonally only so it is easier to see.

What the bottom blast does, beat by beat at 25 fps (40 ms a frame), from the green-screen clip:

1. **Frame 0 (0.00 s).** A short, wide tongue of light appears at the bottom edge, about a third of its full height.
2. **Frame 1 (0.04 s).** It is at full height already: a tall flame-shaped column from the bottom of the screen to
   about 15 % from the top, roughly an eighth of the screen wide. Its body is flat pure white; its edge is a thin band
   of the player's colour (red in this clip), with a few darker coloured streaks inside the edge. The tip is ragged,
   like a flame, not a smooth point.
3. **Frames 1 to 11 (0.04-0.48 s).** It does not grow or shrink smoothly. Its height jumps every frame, in an
   irregular order: tall, middle, short, tall, tall, short, middle, tallest, middle, middle, tall. Thin straight
   vertical lines flick up beside it on some frames. This frame-by-frame flicker is what makes it read as energy and
   not as a solid object.
4. **Frames 12 to 15 (0.48-0.64 s).** The column narrows to a sliver a quarter of its width and gets shorter.
5. **Frames 15 to 23 (0.64-0.96 s).** Only small white four-point sparkles and specks are left, drifting up and a
   little outward from where the column stood, fewer each frame.
6. **About 1.0 s.** Gone. There is no smoke, no ring and no debris.

The principle to learn, in my words: **the light starts at the exact place the fighter left the play area and points
back toward the stage, so its length crosses into everyone's view even when the fighter is off-screen; it is at full
size in one or two frames; it is a white body with a coloured edge; it flickers in height frame by frame instead of
tweening; the bright part lasts about half a second and the whole thing about a second; it ends in a few rising
sparkles, never in smoke.** The sound and the light start on the same frame in the match clip.

What does **not** carry over: Smash's camera always frames every fighter, so its blast only needs to reach the
screen's edge. Haymaker's camera is behind one fighter on a wide oval arena, and the fall point is under the rim,
below the floor. So the height of our column is set by what a player across the arena can see, not by Smash. That
part is my own reasoning, below.

## Where it goes: decided from the code

**The server sends the position; the client places the light.** `RingOut` gains a fourth argument, the `out.pos` the
server already writes down (a Vector3, nil for "left"). It is added at the end, so the sound controller and the HUD,
which read only the first three, are not affected.

I considered letting the client find the victim's body itself and use its last position, and I'm against it, for three
reasons read from the code. The remote carries a display name (`nameOf(model)`), not the model, and two fighters can
share one (fill bots), so a name can match the wrong body. `settleOuts` fires the remote and then calls
`SendToLobby` in the same step, so by the time the client handles the event the body may already have moved to the
lobby. And the body has kept falling for up to half a second since it crossed the line, about 50 to 100 studs lower,
so its last position is not where it went out. The server's `out.pos` is the true crossing point, recorded on the
frame the rule fired. It costs twelve bytes per out.

The HUD preview fires no position, so the light just doesn't play there, which is right for a HUD preview.

**Which way it points.** Like Smash, it points back toward the stage:

* Out through the bottom (the usual case: `pos.Y` at or below `CenterY - EliminationDepth`): the column stands
  **straight up**, leaning **15 degrees inward** toward the arena's centre, so its top rises over the rim instead of
  standing in the open air beside it. The centre comes from `ActiveArena.get()` (shared, already read by the client's
  `MovementController`).
* Out past the side (`pos.Y` above that line: someone launched far out while still high, which uppercuts and slams
  can do): the column leans **45 degrees inward** from upright, aimed back over the arena, the way Smash tilts its
  corner blasts.

This choice is a pure rule, `src/shared/Core/RingOutLight.luau`: given the cause, the position and the arena, it
returns the light's base CFrame, or nil (for "left", for no position, or for a position that isn't a number). It gets a
spec, `tests/RingOutLight.spec.luau`: up for a bottom out, leaning inward and the right way for each side of the oval,
45 degrees for a side out, nil for "left" and nil for no position.

**When it plays.** With the sound, on the same event: when the server settles the batch, not when the body crosses the
line. The light and the sound are one moment, and this keeps them on the same frame with no second remote. The cost is
that the light can come up to half a second after the crossing. Since the body is under the rim by then and the light
appears where it crossed, I expect this to read fine; the alternative is question 2.

**How many.** Unlike the sound, the light plays **once per victim**, because each fall has its own place: three
knocked off at once is three columns around the rim, which is the moment. At most four at a time (four pooled rigs);
a fifth in the same batch reuses the oldest.

**Who sees it.** Everyone, the victim included, wherever they are: fighters on the arena and the eliminated players
watching from the lobby. It is a 3D effect in the world, not on the screen.

## What it looks like, part by part

One reference, the Smash bottom blast, built as our own effect. White core, one warm gold edge for everyone (question
1), bigger than Smash in height because of the camera, over in one second. Sizes use FxKit's measures: H is one
character height, 5 studs, and a particle draws twice its Size across (measured in play earlier, `FxKit.luau`).

**The base it is made from.** The owner's rule is to edit a pro original, not to fill empty emitters
(`56 Field Notes/Adapting a Pro Effect - Edit the Original, Do Not Rebuild It.md`). The closest original we already
have is the artist's fire pillar, `src/client/Fx/Pack/FirePillar.rbxm` ("flame spell os"). I read it with Lune: its
`Explosion` attachment holds an emitter named "Upwards flame pillar" (a 4x4 flipbook, VelocityParallel, Size 0 to 10,
0.3 s, Speed 55), "Upwards impact 5", "Fire9" and "LightningNew3" of the same build, a soft glow ("Blurred Spec 11",
the masterclass soft glow 284205403), and a `Particles` part of small sparkle dots and specks. That is exactly the
anatomy of the Smash blast (an upward flame-shaped column, side lines, a glow and rising specks), so I'd build from a
copy of it through `PackFx`, the same way Inferno's leap uses it, and edit it:

* keep "Upwards flame pillar" and "Upwards impact 5" as the column, "LightningNew3" as the thin side lines, the
  soft glow, and the small sparkle dots;
* drop every smoke, scorch, wind, ember and dark layer (Smash has none, and they would make it read as fire);
* recolour from orange to white with the gold edge;
* scale it up and stretch it tall (below);
* set its emit counts and lifetimes so it flickers (below).

Because Inferno's leap uses the same file, the risk is that it reads as Inferno's move. Three things keep them apart:
ours is white and gold, not orange with black smoke; it is several times taller; and it stands at the rim where
someone fell, not under a fighter. If the first film still reads as Inferno's pillar, I'd switch the column's
texture to one from the game's library (VFX Studio's `Images/SparkLong`, `VsLongStar`, stretched, which is a plain
white streak) and say so. That is question 4.

**Beat 1, the cue (frame 0, 0 s).** A one-frame white glint at the base, the start the sound's impact lands on: the
library's `VsRayStar` (VFX Studio "pureblast", a star of many thin uneven rays), Size about 2 H, gone in 3 frames at
60 fps. Smash has no separate cue, but FxKit's house style (a one-frame cue, then the main shape at full size) asks for
one and it gives the sound's hit something to land on. It is small enough that, if it's wrong, removing it changes
nothing else.

**Beat 2, the column (0 to 0.5 s).** It is at a third of its height on the first frame and full height by the third
(0.05 s), like Smash. Full height is about **16 H, 80 studs**, from the crossing point (Y about 70) to about Y 150,
which is 50 studs, ten character heights, above the arena floor. That number is mine, not Smash's: a fighter
standing on the far side of a 97-stud-radius arena, about 200 studs away, sees a 50-stud column above the rim at
about 14 degrees of their view, roughly a quarter of the screen's height, clearly seen without filling the screen.
Width at the base about **2.5 H, 12 studs**, tapering to a ragged tip. It is drawn as two stacked layers, the way the
Smash column is a white body inside a coloured band: a gold layer slightly wider and dimmer behind, a white layer
narrower and brighter in front, both with LightEmission 1. Brightness is set by eye in Studio, starting low,
because pro Brightness values of 10 to 18 come out as a white ball in this game (memory "pro brightness clips here").

The flicker is the important part. Instead of one particle that grows, each layer emits **8 to 10 overlapping column
particles** across the half second, each living a random 0.08 to 0.2 s at a random 60 to 110 % of the full height,
so the top edge jumps every few frames the way Smash's does, in no pattern. The tall shape comes from
Squash; the vault's beam tutorial (T18, TerKungTH `HJoVSZfK2Dw`) uses Squash between -3 and 3, and I haven't
checked whether that is Roblox's limit, so the first Studio step reads what Squash accepts. If it can't stretch far
enough, the column becomes a Beam between two attachments with the same texture and its width keyed to flicker,
which has no such limit.

**Beat 3, the side lines (0.03 to 0.45 s).** Three to five thin straight white lines flick up beside the column, a
little outside its edge, each shown for 2 to 4 frames: "LightningNew3" from the original, or the library's
`LibLensLine` (Yona Lines) if it reads too much like lightning.

**Beat 4, the shine on the rim (0 to 0.4 s).** The soft glow at the base, about 6 H across, and one PointLight there,
warm white, Range about 40, fading from Brightness 3 to 0 over 0.4 s, so the arena's edge and anyone standing near it
are lit from below for a moment. This is what makes it a "shine" up close and not just a sticker in the air. One
light per ring-out, removed when it ends.

**Beat 5, the narrowing (0.5 to 0.65 s).** The last column particles are a quarter as wide and shorter, as Smash's
column narrows to a sliver before it goes.

**Beat 6, the sparkles (0.5 to 1.0 s).** About 12 to 16 small white and pale-gold four-point sparkles drift up and a
little outward from along the column's lower two thirds, slowing as they rise (Drag), each 0.3 to 0.5 s, fewer
toward the end. From the original's sparkle dots, or the library's `SparkleThin` flipbook (sent textures, 4x4, 16
frames). They are the only thing left after 0.65 s, and by 1.0 s nothing is.

No smoke, no ring, no debris, no camera shake. Phones get FxKit's quality share of the particle counts, as every
other effect does.

## What it needs from the project

* `src/server/Services/RoundService.luau`, `settleOuts`: pass `out.pos` as the fourth argument to
  `ringOut:FireAllClients`, and say so in the module's header where the remote's contract is written. One line plus
  the comment. **No Studio.**
* `src/shared/Core/RingOutLight.luau` and `tests/RingOutLight.spec.luau`: the placement rule above. **No Studio.**
* `src/client/Fx/Pack/PackFx.luau`: a new entry, `RingOutShine`, built from `FirePillar` with the edits above. I'll
  read how the existing entries express drops, recolours and scales before writing it. **No Studio** to write,
  **Studio** to judge.
* `src/client/Controllers/RingOutFxController.luau`: a new controller beside the sound controller, listening to the
  same remote the same way (it hooks `HT_RoundState` when it appears), asking `RingOutLight` for the CFrame and
  playing the effect there. Separate from the sound so neither can break the other, and cosmetic only: wrapped in
  `pcall`, never touching the round.
* The four checks (`rojo build`, `lune run test`, `selene src`, `stylua --check`) before each commit.
* The place: nothing new. Before the play test, the build stamp check (memory "place can be ahead of Git").

## What I'm unsure of

* What the gold edge looks like against each map's sky; the first film shows it on the current map only.
* Whether Squash can stretch a particle 6 to 7 times taller than wide (checked in the first Studio minute).
* Whether particles this tall are culled or thinned at 200 studs on lower graphics levels. I haven't found it
  documented; the film from the far side of the arena is the check.
* How "Upwards flame pillar" looks recoloured white: its flipbook may carry shading that looks grey rather than white.
  If so, the column swaps to the library streak (question 4).

## The Studio visit (one, about 20 minutes)

Opened through `studio.ps1` only; the game place, Play against fill bots.

1. Check the build stamp; read Squash's accepted range on a test emitter.
2. Knock a bot off the edge and film at real speed from the game camera, from the knocker's view. Then from the far
   side of the arena (another bot knocked off while I stand opposite). Then two bots knocked off together. Then a
   self-fall ("fell"). Then one launched out past the side, if a move can do it in the test.
3. Save, stop Play, close the window.

## How to judge it

Watch the real-speed films. From the knocker's view, a column of white light with a gold edge goes up from below the
rim where the bot went over, on the same frame as the ring-out sound, flickers for about half a second, and leaves a
few sparkles; nothing is left after about a second. From the far side, it is clearly visible above the far rim without
covering the fight. Two bots out together give two columns at their two places and one sound. A self-fall looks the
same as a knock-off. It does not read as Inferno's fire pillar. No smoke, no square textures, no error in the output.

## Questions for the owner

1. **Colour.** Smash colours each blast with the player's slot colour. Haymaker has no player colours, and the game UI
   dropped kit colours. I'd use one warm gold edge for everyone. Or the victim's kit colour, or plain white?
2. **Timing.** I'd play it when the out is counted, with the ring-out sound (up to half a second after the body
   crosses the line, at the crossing point). The alternative is a second moment at the crossing itself, which would
   move the sound there too, since they are one moment. Keep it with the count?
3. **Height.** About 50 studs above the floor (ten character heights) so it is seen from the far side of the arena. If
   the first film shows it too tall or too short I'll change it in place.
4. **Base.** Built from the fire pillar the Inferno leap already uses (recoloured white and gold, smoke removed, much
   taller), with a plain white streak texture as the fallback if it still reads as fire. Fine?

My suggestion beyond the brief, not part of the plan unless you want it: the round-end camera already looks at the
last ring-out's position (`EndOutAt`); the final ring-out's column could hold a little longer (say 1.5 s instead of 1)
so the winner's moment opens on it.
