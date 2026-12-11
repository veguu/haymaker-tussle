# Flashover: the burning fist, rebuilt as a flame instead of a ball

**Status:** a plan for the owner's review, 2026-12-11. Nothing is built. No game code, no Studio, no commit.
**Scope:** only the fire that burns on the attacker's right fist during Flashover (the Inferno's ultimate), from the
moment it lights until the boom puts it out. Everything else in Flashover stays as it is.
**Read with:** `study/vfx_places/beta_fire/PLAN.md` (today's two fire exercises and your verdicts),
`study/vfx_places/beta_dust/PLAN.md` (the erosion exercise), the code in `src/client/Fx/FlashoverFx.luau`.

---

## 1. What is wrong now, and how to tell

Today the fist fire is two emitters on one point just under the right hand. The first throws out 60 round "constant
flame" puffs a second (VFX Studio's 4 x 4 flipbook), each living about 0.22 to 0.34 seconds, growing from 1 stud to
2 studs and back to 0.6, rising at 2 to 4 studs a second with a strong upward pull. It is not tied to the hand, so its
puffs are left behind in the air when the fist moves. The second is the same texture at about half the size, 40 a
second, tied to the hand so it travels with it. Both use Brightness 2.4 and LightEmission 0.6 (LightEmission is how
much a particle adds light to what is behind it instead of painting over it; at 1 it is pure added light).

You can see the problem in three places. In the baseline sheet `design/kits/out/flashover/Flashover - as it is now
(frames).jpg` the frames at 0.125 to 0.375 seconds show a bright white-yellow ball with a soft yellow rim beside the
attacker, with no flame shape in it at all. In today's first exercise the ball was near-white at every setting. In the
second exercise, dimming it from 2.4 to 1.6 to 1.0 brought yellow and orange back into the body (you picked 1.0), but
it stayed the same round ball, and you said "honestly they all kinda look like weird blobs".

The cause is how the layer is built, not one wrong number. About 17 puffs are alive at any moment on the first layer
and about 11 on the second, all born on the same point, all round, all turning at random, all roughly the same size.
Overlapping round shapes average out into a circle, whatever the texture is. On top of that, LightEmission 0.6 means
every overlap adds light to the one behind it, so 28 stacked puffs climb to white in the middle. And the colour ramp
spends its first third at the hot yellow, so the part of each puff you see most is the palest part. Nothing in the
layer is tall, nothing peels away, and there is no darker tail for the eye to read the bright part against.

How to tell it is fixed is in section 10. In one line: in a real Flashover take filmed at real speed from the game
camera, the fist wears one leaning flame taller than it is wide, pale at the knuckles and red at the top, whose crown
keeps breaking into tongues and red scraps that leave it, and at no moment does it read as a ball.

## 2. What the reference actually shows (research, measured from the frames)

The move's reference is Benimaru in Fire Force, video `Ux5899n3pek` (the memory note names 2:13.5 to 2:18.5 for the
body), and the effects module also cites `tTUEM9KdxfQ`, the same Crimson Moon. I read the cached video at 8 frames a
second over 2:11.5 to 2:15.3 and at 24 frames a second over 2:14 to 2:15, and at 16 and 24 frames a second over 1:55.5
to 1:57.4. Sheets are in my scratch folder for this session; they are not in the repo.

**One correction to the brief before anything else.** The fire you see around the hand at 2:14.0 to 2:14.9 is not the
fist burning. It is the target's chest, cracked into flat glowing plates with hard edges: big pale-yellow shapes
outlined in orange and then a thin dark crimson line, which barely change for 0.6 seconds (the anime holds them still
on purpose) while sparse white-gold sparks drift over them, and then a blue-white flare comes through the hand at
2:14.9. In our game that job belongs to the chest glow and the "heat" cue, not to the fist. So "the reference reads as
tongues" is only true of a different moment in the same video, described next. I am telling you because it changes
which frames the fist fire should be matched to.

**The lit hand, 1:56.2 to 1:59 (the moment that matters for this plan).** Benimaru walks forward with his right hand
raised and on fire, the same character and the same video you chose, so this stays inside your one reference. Read at
24 frames a second, the flame is this:

- **One mass, not many.** A single teardrop-shaped flame sits on the hand. Its base wraps the hand and is about 1.3
  times the hand's width. It is roughly three hand-lengths long. It leans up and away from the arm, about 20 to 30
  degrees off vertical, like a flame on a torch being carried.
- **Colour from root to tip.** The bottom half, where it touches the hand, is a near-white pale yellow. Above that
  comes a band of strong yellow, then orange making up most of the outer body, then red at the crown and along the
  outer edge. The hottest part is at the root, not the middle; the red is at the top and outside. There is no black
  smoke on this flame at all.
- **Edges.** The outline is ragged and soft-edged, not drawn with a line, but the shape is clear: the orange and red
  edge is narrow, so the silhouette reads crisply against the dark night.
- **How it moves.** The drawing changes on almost every 24-frame step (about 12 new shapes a second, the anime
  "boil"), but the mass stays where it is. What moves is the crown. Every 0.3 to 0.4 seconds the top tears: a tongue
  stretches up, pinches off, and two to four small red scraps detach and drift up for 3 to 5 frames (about 0.15 to 0.2
  seconds) before they vanish. Then the crown grows back. At 1:56.9 to 1:57.1 one big split happens, the top folds over
  into a hook and peels away, and the body re-forms underneath within about 0.2 seconds.
- **Size against the body.** In the wider frames at 1:55.5 to 1:59 the flame is about as long as Benimaru's head to
  waist, about 0.35 to 0.4 of his height.

**A second look, for construction only (not a look to copy):** the owner's V16 fire punch (`_AER_To-6oQ`, 1.6 to 2.4
seconds, read at 12 frames a second) puts a fist-sized flame on a wound-up fist against a pale grey world. What it
teaches is how fire stays readable on a light background: its colour is a saturated orange with red-brown edges and
dark specks, never white. That is useful because our arena is a bright day and Benimaru's is a dark night.

## 3. What else the design rests on

- **The artist's own fire, already in the project.** `src/client/Fx/Pack/FirePillar.rbxm` (the "FlameSpell" original
  the Inferno's leap already plays). I read its emitters with Lune. Its flame layer ("Fire9", texture id
  16845480590) is built very differently from ours: each flame faces the camera but **stays upright** (Roblox's
  "facing camera, world up" orientation), it is **never rotated** (rotation 0, no spin), it **starts at nothing and grows**
  to full size over its life, it **stretches taller as it grows** (its squash goes from 0 to 1, so it ends about twice
  as tall as wide), it lives 0.2 to 0.4 seconds, and its colour is pale lilac-white only for the first 14 per cent of
  its life, then gold, then orange by 19 per cent, then cools all the way to a dark brown-red (63250f) at the end. It
  uses LightEmission 0, so overlaps paint over each other instead of adding up to white. The same file's "Upwards
  flame pillar" (70418763522849) is built the same way. This is where my starting construction comes from: edit the
  artist's original, as your note "VFX: edit originals, never flat stickers" asks, instead of tuning our blob again.
- **The vault.** `63 VFX Creation/Pro VFX Files Compared - What 22 Opened Effects Have in Common.md`: fire in pro files
  lives 0.35 to 0.6 seconds, is always a flipbook, and uses no added glow. `63 VFX Creation/How Roblox VFX Is Built -
  From 18 Tutorials.md`: fire needs internal contrast, "plain white fire is flat"; the order of life is flame shorter
  than embers; coloured layers that must not go white use LightEmission 0 (tutorial T16's fire). `63 VFX
  Creation/Pro VFX Curves and Construction - Read From the Artists' Own Nodes.md`: "a shared body" (many fire layers in
  one pillar share one motion so they read as one flame), and fire goes light tint, saturated, very dark over its life.
  `63 VFX Creation/Particle Detail, Warp and Alpha Erosion - Roblox Studio Beta (2026-12).md` for the beta (section 6).
  `56 Field Notes/Repeat Mistakes Checklist.md`, lines on brightness by eye, size measured in character heights, added
  light vanishing on pale backgrounds, and effects that burn through bodies they were not built for. I found no
  Session Review in `56 Field Notes` about fire, flames, the Inferno or Flashover, so there was no review checklist to
  follow.
- **Your notes, read as notes.** "Pro brightness clips here" (pro Brightness 10 to 25 is a white ball in this game; set
  brightness by eye; drawn shapes worked at LightEmission about 0.35 to 0.45 and Brightness 1.6 to 2.4). "VFX: edit
  originals, never flat stickers" (LightEmission 0 on everything was rejected as flat sticker art, so the fix for the
  white ball must not swing to dead flat colour). "One reference at a time" (Benimaru's lit hand is the only look
  reference; FirePillar and V16 are how-to sources). "Do not jump to extremes" (move a third to half of the way).
  Your Brightness pick of 1.0 today is evidence for this fire only.

**Which parts are research and which are mine.** From the reference: one leaning mass, hot root and red crown,
tongues and red scraps peeling off every 0.3 to 0.4 seconds, no smoke, size about 0.35 to 0.4 of the body. From the
artist's file: upright, unrotated, grow-in, stretch-tall flames, a short hot start and a long cooling ramp, low added
light. From the training: the blob is the construction, dimming alone does not fix it. **My invention:** splitting the
fire into four jobs (root, body, tongues, scraps), how the fire behaves on the dash and when the fist is buried, all
the starting numbers, and the beta experiments.

## 4. The intended result, part by part

### The whole picture

The right fist wears one flame. Seen in the first shot (over the victim's shoulder, a narrow 30-degree lens, the
attacker 4 studs away), it is a tall, slightly leaning tongue of fire about 2.4 studs from the knuckles to the tip and
about 1.2 studs wide at its widest, which is a little under half a character's height, matching Benimaru's 0.35 to
0.4. It is pale gold where it touches the hand, orange through its body, red at the top and the outside edge, and its
crown never sits still: it stretches, tears, and throws small red scraps upward that are gone in a fifth of a second.
It should feel alive and heavy, a fist that is properly burning, not a light bulb in the hand.

It is made of four layers that share one motion (the vault's "shared body"), so they read as one flame and not as four
effects. Starting numbers are below; every one is set by eye in the Studio visit.

### Layer 1: the root (the existing second layer, kept in its role and re-tuned)

**Its role, which stays:** this is the layer tied to the hand, so whatever the fist does, the knuckles are always on
fire. Today it is the second emitter in the pair (`flames(1.1, 40, true)`); it keeps that job and that texture.

**What changes:** it becomes small, few and hot, the white-gold heart at the base of the flame instead of half of a
ball. About 18 a second instead of 40, each living 0.2 to 0.28 seconds, about 0.9 studs across at its biggest
(growing from 0.5 to 0.9, then shrinking to 0.6), sitting on the knuckles with almost no upward speed (0.5 to 1 stud a
second) so it hugs the hand. Colour: the hot pale gold (255, 236, 170) for the first 40 per cent of its life, then the
Inferno's orange (255, 140, 40). Brightness 1.0, LightEmission about 0.35: enough glow that it looks lit from inside,
not enough that a dozen overlaps climb to white. Rotation stays small (minus 15 to 15 degrees) so it does not churn.
Because it is small and sits under the body layer, the round puff shape no longer shows as a silhouette; it only
supplies the hot core the reference has at the root.

### Layer 2: the body (replaces the first layer; edited from the artist's flame)

This is the flame itself. Few, tall, upright, unrotated flames that grow out of the fist, stretch as they rise, and
cool from gold to dark red, overlapping so that four to six are alive at once and always merge into one leaning mass.

Starting values: about 10 a second (instead of 60), each living 0.45 to 0.6 seconds (pro fire range, and long enough
for the shape to be seen), born at the fist with a speed of 1.5 to 3 studs a second upward and a gentle upward pull of
about 4 (today's pull of 14 throws everything into a column), a little drag (about 2) so they slow at the top. Spread
about 12 degrees, so they lean together instead of fanning. Size: starts near 0.3 studs, reaches 1.4 at a third of its
life, holds around 1.4 to 1.5, and ends about 1.0; and it is stretched taller over life (squash rising so that by the
end each flame is about 1.6 times as tall as it is wide). Stacked four to six high along their rise, they make the
2.4-stud mass. Orientation: facing the camera but kept upright (as in the artist's file), rotation 0 to plus or minus
8 degrees, no spin. The lean comes from where the flames are born (just above and in front of the knuckles) and from
the fist's own angle, not from rotating the picture.

Colour over life, using the Inferno palette: the hot pale gold for the first 12 per cent, the Inferno's light orange
(255, 140, 40) by 25 per cent, its red (235, 60, 30) by 60 per cent, and its deep red (110, 25, 12) at the end. This
is the artist's ramp moved into our palette: hot only at birth, so the hot part is always at the bottom where new
flames are being born, and red at the top where the old ones are dying, which is exactly the reference's root-to-tip
order. Transparency: fully solid until 55 per cent of life, then a fade to gone by the end. Brightness 1.0 to start
(your pick today) and LightEmission about 0.2, much lower than now, because this is the layer that was going white.
It must still glow a little; if it looks like flat orange paper at 0.2, raise it to 0.3 rather than going back to 0.6.

**The texture** is the one open choice. First choice: the artist's own flame from FirePillar (Fire9), because the
whole construction above comes from that emitter and the texture was drawn for it. Second: "Upwards flame pillar" from
the same file. Third: our `FlameTongue` (the owner's library, "a flame with several tongues that narrows to a single
wisp and dies"). Control: today's "constant flame", stretched and upright, to prove whether the construction alone
fixes the blob. See section 5.

### Layer 3: the tongues that peel off the crown (new)

This is the reference's tearing crown. A slow, sparse layer whose particles are born at the top of the body (about
1.4 studs above the knuckles) and leave it. About 5 a second, each living 0.35 to 0.45 seconds, rising faster than the
body (3 to 5 studs a second, pull about 6), size about 0.7 growing to 1.0 studs, upright, rotation minus 12 to 12.
Texture: the owner's `FlameTongue`, which is exactly this: it starts as a cluster of tongues and thins frame by frame
into one wisp and dies. It has 11 drawn frames in a 16-frame grid, so the last third of each particle's life is an
empty frame; the fade must therefore finish by about 65 per cent of life so nothing pops off. Colour: orange at birth,
red by the middle, deep red at the end; Brightness 1.0, LightEmission about 0.2, the same as the body so the two layers
glow the same way.

Timing matters more than count here. Five a second at random gives a tear about every 0.2 seconds on average with
gaps and clumps, which is close to the reference's 0.3 to 0.4 rhythm. If it reads as too busy, 3 a second.

### Layer 4: the red scraps (new)

Two to four small red scraps leave the crown with each tear and live a fifth of a second. About 10 a second from the
top of the body, each 0.12 to 0.2 studs, living 0.18 to 0.3 seconds, rising 4 to 7 studs a second with a little
spread, coloured the Inferno's red going to deep red (not yellow: the reference's scraps are red). Texture: the
library's `GlowingEmbers` flipbook (a 4 x 4 of small glowing ember pieces, irregular, which the vault says reads better
than round dots) or `SmallEmberSpecs` as the fallback. These are the only layer allowed more glow (Brightness about 3,
LightEmission about 0.5), because they are tiny, and small bright points next to a darker crown are what make the fire
read as hot without turning the body white.

### Beat by beat on Flashover's own clock

Flashover's timeline (code, `src/shared/Core/UltimateFlashover.luau`): the fist lights at 0.00, the dash starts at
0.30, the punch lands at 0.52, the chest heats white-blue at 0.82, the boom at 1.07 puts the fist out.

- **0.00 to 0.12, it catches.** The root comes on at once. The body's first flames are born small and grow, so for
  about a tenth of a second the fire builds up out of the hand instead of popping on full-size. No tongues or scraps
  yet (they start at 0.12), so the first thing seen is the fist catching, then the crown starting to tear.
- **0.12 to 0.30, it burns.** The full flame as described, seen over the victim's shoulder. This is the shot where the
  flame must read best; it is the first and closest look at it.
- **0.30 to 0.52, the dash.** The fist covers the run-in to the chest in about a fifth of a second (the timeline ends it 4.05 studs root to root
  from the target; I did not measure where it starts, so the speed is to be read off the film). The root
  goes with the hand. The body's flames are left behind where they were born, so they become a short trail of fire
  behind the fist, which is right: a moving torch trails its flame. My addition: for the dash only, the body's rate rises
  from 10 to about 26 a second, so the trail is a continuous streak rather than three separate upright flames in a row
  (a row of candles is the failure to watch for). Tongues and scraps keep their rate. The trail dies on its own within
  half a second.
- **0.52, the punch lands.** The fist is buried in the chest. Here the reference hands the fire over: the chest
  becomes the fire (the glowing plates), and the fist's own flame is not seen. Our chest glow and embers start at the
  same moment. My addition: at the punch the fist fire drops to a low burn, the body to about 4 a second at 70 per
  cent size, tongues off, scraps kept, so a 2.4-stud flame is not standing up through the victim's chest and face for
  half a second (the checklist's "burns through a body it was not built for"). What remains is a lick of fire around
  the wrist that keeps the fist reading as the source.
- **0.82, the heat.** Unchanged by default. Question 3 asks whether the fist's root should also flare white-blue here,
  as Benimaru's hand does.
- **1.07, the boom.** As now: every fist emitter is switched off and the white world takes over. Particles already
  alive finish their short lives under the white cards, as today.

If the ultimate is cut short, the existing finish step already switches every fist emitter off; nothing changes there.

### Colour and light, in one place

Everything uses the Inferno palette already in the game (hot 255, 235/236, 150/170; light orange 255, 140, 40; red
235, 60, 30; deep red 110, 25, 12). No new colours. Brightness around 1.0 for root, body and tongues, about 3 for the
scraps; LightEmission about 0.35 for the root, 0.2 for body and tongues, 0.5 for the scraps. The rule I am following
is "hot and pale only where it is born, red and darker where it dies", so the eye always has a darker red to read the
bright part against, which is what keeps it from washing out on a bright day.

## 5. Textures

Only from the project's library or the artist originals in `src/client/Fx/Pack`, as you require.

- **Fire9, from `FirePillar.rbxm`** (id 16845480590): first choice for the body, because the construction is taken
  from its own emitter. I could not look at its picture: it is not stored in the repo as an image, and fetching the
  Roblox preview would be a download I did not do without your word. It is judged on the board in the Studio visit. It
  would need a one-line entry in the texture library (`src/shared/Config/VfxLibrary.luau`) so the game's rule
  "library textures only" still holds; it is an artist original already shipped in the game, not a new texture.
- **"Upwards flame pillar", same file** (id 70418763522849): second choice for the body, same reasoning.
- **`FlameTongue`** (owner's library, 4 x 4, 11 frames, id 139800898359414): chosen for the tongues, and third choice
  for the body. I looked at it on a dark ground: hard-edged tongues, several at first, thinning to one wisp. One thing
  to watch: its grey shading is lighter at the top, which once tinted makes the tip slightly brighter than the base,
  the reverse of real fire. On the tongue layer that is fine (they are the crown); on the body it might fight the
  hot-root look, which is why it is third there.
- **`flame_solid_white_8x8_58f`** (in the owner's texture folder and uploaded, id 100315788307211, but not yet in the
  library list): a flat, hard-edged white flame that grows in, flickers and burns out over 58 frames. A good toon-flame
  candidate for the body if the anime look is wanted harder-edged. Also needs a library entry. Fourth choice.
- **"Constant flame"** (today's texture): kept for the root, where a round hot heart is correct, and as the control on
  the body.
- **`GlowingEmbers`** for the scraps, `SmallEmberSpecs` as fallback.
- **Not chosen:** `VsFlameWisps` ("Flame Aura8", a single still picture: fire needs a flipbook), `PfFire50` (a flame
  that plays once, a burst), `UniqueFire` (an explosion that breaks apart), `VsFlameBurst` (a burst).

**If none of the four body candidates holds the shape on the board,** the texture request for you to find one: a
single upright flame tongue, white or pale grey on transparent alpha (not on black), soft edge on the outside with a
hard-ish inner shape, wider at the bottom and tearing into two or three tongues at the top, filling about 70 per cent
of each cell's height and 45 per cent of its width with the base near the bottom of the cell; a 4 x 4 flipbook of 16
drawn frames that loops cleanly (frame 16 flows into frame 1), each frame the same flame with the tongues licking and
one tearing away over the cycle; 1024 x 1024 (Roblox's size for flipbooks); used as the body of a burning fist, about
1.4 studs on screen, tinted gold to red, 4 to 6 alive at once.

## 6. Two versions: the published game, and the optional beta extras

**The published version is the design above, complete on its own.** Nothing in sections 4 and 5 uses the Studio beta,
so what you see in Studio is what players see.

**Beta extra 1, warp on the body.** Turn on Warp on the body layer only, at moderate strength: first 2, then 3 (today's
exercise said the default 1 did nothing visible on a blown-out fire, and your rule is to move a third to half of the way,
not jump to 5). No upward scrolling of the warp, because the upward-flowing version (stand C) looked bad to you on this
fire; if it is to move at all, a slow sideways drift. Why it might work now: the body is no longer white, so there is
colour and shape inside for the warp to bend, and the flames live 0.45 to 0.6 seconds instead of 0.3. Judged on its
own against the published version, same take, same camera.

**Beta extra 2, alpha erosion on the tongues' and body's ends.** Erosion makes a particle wear away from its soft edges
inward instead of fading evenly; you liked it on the dust puff ("reads better", "smoother"), which is evidence for that
puff only. Two cautions from the vault note. First, it works on soft textures; `FlameTongue` is hard-edged, so on the
tongues it may just shrink and pop, and the body (if it is the softer Fire9) is the better place to try it. Second,
and most important: **a published game ignores erosion**, so the normal transparency fade must stay in. If the beta
version held transparency solid and let erosion do the fade (as in the dust exercise), players would see flames that
never fade and blink off. So the beta extra adds erosion on top of the existing fade (erosion from 0 at 50 per cent of
life to 1 at the end), and is judged on its own.

**How the extras are wired, so they can never break anything:** they are set by the code at run time, each wrapped so
that if the property does not exist the line is skipped and the fire burns exactly as the published version. Every
curve they use ends at time 1 (the Rojo trap in the vault note). They stay off in the game until you say so.

## 7. What must be preserved

- The rest of Flashover: the dash dust, the punch's hit effect, the chest glow, embers and light, the heat cue's
  white-blue ring, the boom's white world, black shells and splitting rocks, the throw's blast, crater and comet. None
  of those lines change.
- **The comet tail uses the same flame recipe** as the fist today (the throw makes `flames(3.6, 90)` on the target).
  The new fist layers are built as their own recipe so the comet is untouched.
- The Inferno palette, unchanged and unextended.
- The root layer's role as the part tied to the hand, so the fist is always lit while it moves.
- Your Brightness 1.0 pick as the starting point.
- The switch-off at the boom and at a cut-short ultimate.
- The cutscene timing: no cue moves, no new cue is added.

## 8. What it needs from the project

In plain words, the code work (all in the Inferno's ultimate effects file unless noted):

- A new recipe for the fist fire's four layers, separate from the comet's.
- A way to make a flame face the camera but stay upright. The shared emitter builder does not offer that orientation
  today; the fist code sets it after building (one line per layer), or the builder gains it as an option.
- The dash cue raises the body's rate for the dash; the punch cue turns the fist down to its low burn. Both cues
  already exist and already reach the fist's emitters.
- One library entry each for any body texture picked from the artist's file or the owner's folder (section 5).
- The beta extras as a small, guarded block that is off by default.
- A Lune script that builds a texture-and-settings board place for the Studio visit, the same way today's
  `lune/beta_fire_board.luau` did: stands burning one at a time, camera on each, game-like daylight, the fist on a
  plain R6 arm so the size is judged against a real hand.
- The four checks before any commit: rojo build, `lune run test` (767 passed today, never fewer), selene, stylua.

Nothing here touches combat numbers, the timeline, any other kit, sounds or animation.

## 9. Build steps, Studio and no Studio

1. **No Studio.** You review this plan; I write in the answers.
2. **No Studio.** Write the four-layer recipe and the cue changes in code; the beta block off by default. Run the four
   checks.
3. **No Studio.** Build the board place with Lune: stand A today's fire (control); stands B to E the new fire with each
   body texture candidate (Fire9, flame pillar, `FlameTongue`, `flame_solid_white`); stand F the new construction on
   today's "constant flame" (does the construction alone fix the blob?); stands G and H the chosen one with warp 2 and
   warp 3; stand I with erosion. A script on the board sets the beta properties at run time and prints which took.
4. **No Studio.** Write the capture list for the visit: which stands, which camera, how long each, filmed slowed ten
   times and re-timed to real speed (the method from today's exercises; the Studio window only draws about 13 frames a
   second at real speed), the frame-count check, then a real Flashover take.
5. **Studio, one visit, about 30 to 40 minutes, through the window helper.** Open the board: film stands A to F, pick
   the body texture by eye (I pick; if two are close, you get the pair). Close the board. Open the game place: film two
   real Flashover takes at real speed from the game camera with the new fire, then the same with the beta extras on.
   Save and close the window.
6. **No Studio.** Side-by-side sheets: Benimaru 1:56.2 to 1:57.4 beside our first shot, every 0.1 seconds; the dash
   and the punch frames beside the old baseline. My own quick checks (section 10), then the films go to you and the
   reviewer agent runs in the background with the films, the reference sheets and this plan.

## 10. Acceptance check, exactly what to look at

Look at the real-speed Flashover film from the game camera, and the sheet with one frame every 0.1 seconds beside
Benimaru's lit hand.

- **Shape, 0.12 to 0.30.** In every frame the fire is taller than it is wide, roughly twice as tall, leaning, about
  half the hand-to-head distance high (about 2.4 studs). Not one frame reads as a ball or a round blob.
- **Colour.** Pale gold only at the knuckles; most of the body orange; red at the top and outside edge. No frame where
  the middle of the flame is white. It does not wash out against the sky or the pale floor.
- **Life in the crown.** Between 0.12 and 0.52 you can count at least one tongue tearing off the top and several red
  scraps rising and vanishing. The body itself does not jump around: the mass is steady, the top is alive.
- **Catching.** At 0.00 to 0.12 it grows out of the hand; it does not pop on at full size.
- **Dash.** At 0.30 to 0.52 a short continuous streak trails behind the fist; not a row of separate upright flames, not
  a long smear that outlives the dash.
- **Punch.** From 0.52 no tall flame stands up through the victim's chest or face; the fist still shows a lick of fire
  at the wrist.
- **The rest.** The chest glow, the heat ring, the white world, the throw and the comet look exactly as in the
  baseline film.
- **Beta.** The warp take reads as more alive than the published take, or it is dropped; the erosion take makes the
  tongues' ends burn away rather than blink, or it is dropped. Each judged alone.
- **Checks.** The four code checks pass with at least 767 tests.

## 11. What I am unsure of, and what I could not check

- I could not see the artist's Fire9 or flame-pillar pictures (not in the repo as images; no download without your
  word). The texture is decided on the board.
- I cannot see any of this in the game's lighting until the Studio visit. Every brightness and glow number is a
  starting value; the day sky and pale floor are the hard test.
- The body's 10 a second may still stack into a soft lump at the base if the texture is round; the fixes in order are
  fewer, taller, then a different texture, not more brightness.
- How the dash streak looks depends on how fast the fist really moves on screen in the close lens; 26 a second is a
  guess.
- Whether Roblox gives an animated hand's emitter any velocity to inherit is unclear for this cutscene, so I do not
  rely on it; the dash streak comes from the rate change.
- Phone cost of the beta (about double vertex data per particle) is unmeasured; the published version is cheaper than
  today (about 18 particles alive at once instead of about 28).
- The reference is hand-drawn anime at night; our fire is particles in daylight. Matching the shape and colour order is
  the goal, not matching every frame.
- The older stage plan `design/kits/flashover_restage_plan.md` describes a "cocked fist" beat (0.55 to 0.75) that the
  code does not have; I planned against the code's clock.

## 12. Questions for you

1. **The hand-over at the punch.** When the fist goes into the chest, should the fist fire drop to a low lick (my
   suggestion, as the reference does, so a tall flame does not stand through the victim's face), or keep burning full
   size until the boom?
2. **The dash streak.** Do you want the fire to trail behind the fist on the dash (my suggestion), or stay tight on the
   hand the whole way?
3. **The heat.** At 0.82 the chest turns white-blue. Benimaru's blue comes through his hand. Should the fist's root flare
   white-blue at that moment too (one small change), or leave the fist orange?
4. **Edge hardness.** Softer, like the anime's lit hand (my default, the artist's Fire9), or harder and toon-like (the
   flat white flame in your folder)? If you are not sure, I will show you the two stands side by side from the board.
5. **Seeing the artist's textures first.** May I fetch the Roblox preview pictures of the artist's fire textures (small
   images from Roblox's own thumbnail service, for these ids only) so I can pick before the Studio visit? If not, they
   are judged on the board, which is fine.

## 13. My own suggestions

- Do the construction change and the texture choice first and judge them without any beta feature; only then try warp
  and erosion. If the published version is right, the extras are polish, not a rescue.
- Keep stand F (new construction, old texture) in the board even though it is not the plan's pick. If it already stops
  reading as a blob, that is the clearest possible lesson about where the blob came from, and it belongs in the vault.
- If the body flame works, the same construction (upright, unrotated, hot only at birth, a peeling crown) is worth
  trying later on the comet tail and the Inferno's other fires. That is a suggestion for later, not part of this plan.

## 14. Owner's answers (2026-12-11)

The owner: "just follow the suggestions". So:
1. At the punch the fist fire drops to a low lick.
2. On the dash the fire trails behind the fist.
3. No suggestion was given for the white-blue flare; Claude's call: no flare, the fire stays in the Inferno palette (section 4).
4. Soft, anime-like edges.
5. Yes: fetch Roblox's preview pictures of the artist's fire textures before the Studio visit.
Plus the suggestions in section 13: judge the published version before any beta feature, keep a board stand with the new
construction on the old texture, and the comet tail is a later, separate try. The plan is agreed; build through it.
