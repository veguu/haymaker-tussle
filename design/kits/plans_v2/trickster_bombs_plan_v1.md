# Trickster Roll: the firecrackers become real bombs (plan v1, for the owner's review)

Written 2026-12-07 by Claude. Nothing is built. Combat numbers below are proposals; the owner sets them. Read from the
code on `combat-study` (after commit 1310010): `Config/CombatConfig.luau` (`Specials.FlipTrap`), `SpecialService.luau`
(`run.FlipTrap`, `around`, `detach`, `Cancel`), `CombatService:Strike`, `Fx/Kits/KitFx.luau` (`flipTrap`, `fireBlast`),
`Fx/Pack/PackFx.luau`, `Shared/Sfx.luau`, `Config/SoundBank.luau`, `tests/Balance.spec.luau`, `tests/QShape.spec.luau`,
`design/sound_moments.md`, `design/sound_map.md`, `design/kits/ringout_mobility_anims_v1.md` section 5 and the roll facts
another session wrote (`design/kits/plans_v2/research/roll_facts.md`). Rechecked 2026-12-11 against HEAD 9e88601: none
of the code or config files above changed after 1310010, so the facts below still hold.

The owner, 2026-12-07: "also i wanted to replace the firecrackers with real bombs yes".

## 0. The owner's answers (2026-12-11). Where a section below disagrees, this section wins.

The owner: "1. round bombs 2. three the same 3. 0.15 is fine 4. doesnt need much stun 5. heroes bg is fine".

- **Round bombs** with lit fuses (question 1).
- **Three the same** (question 2): three identical bombs, about 1.3 studs across (between the small and big sizes in
  section 2), and three identical blasts, each drawn to the full reach (fire about 13 studs across, smoke about 17). The
  third still throws, as today. My reading: the fuses still differ in length, because the burning fuse is the timer that
  shows which bomb goes next; the bombs themselves are the same.
- **Spacing 0.15 s** (question 3; my reading: answer 3 is the spacing, answer 4 the stun). PopSeconds 0.15, blasts at
  0.50, 0.65 and 0.80 s after the press (frames 30, 39 and 48). Fuses about 0.6, 0.8 and 1 stud long.
- **Stun stays small** (question 4): Hitstun 0.15 unchanged. At 0.15 s spacing it just covers the gap to the next bomb.
- **The reference is agreed** (question 5): the Heroes Battlegrounds explosion, `ZwobFglymJM` 18.8 to 20.4 s.
- Follow from these: Radius 8 for all three (question 5 of section 11 falls away); one sound role, `trick_bomb`, for all
  three with about 4 % pitch variation (no `trick_bomb_big`); LastLaunch 55 and LastUp 25 kept for the first test.
- The other questions take my suggestions: hand drop shown by the Roll clip, the floor below in the air, cover
  checked, a counter fizzles the rest, a quiet fuse hiss, the plain punch sound skipped under bomb hits, real explosion
  colours in the blast. **Still open: question 14**, uploading the bomb's mesh and texture (importing into Studio uploads
  them), which waits for the owner's word after the blockout.
- The pacing films (step 2 of section 8) are skipped: the owner picked the spacing.
- **Size and upload, 2026-12-11.** Of the 1.3-stud blockout the owner said "smaller", then "should be like palm sized": the  bomb is 0.8 studs across (an R6 hand is 1), collar, cord, fuses (0.38 to 0.62) and spacing (1.1) scaled with it. Of  that blockout: "Yes to both", signed off, and the finished model may be uploaded (question 14 answered). The detailed  pieces (`design/kits/trickster_bomb.py detail`): TricksterBomb, 648 triangles, and TricksterFuse, a straight cord 1 stud  tall that the game shortens from its tip (a hooked cord can't be shortened that way: the reviewer's point).

## 1. What exists now, and what is wrong with it

The Trickster's Q, `FlipTrap` ("Roll"), is a low dive roll of about 16 studs in 0.22 s (Startup 0.05, From 135 to To 10)
that dodges every hit from 0.085 s for 0.15 s. At the press the server keeps the spot where the body was (`cast.from`).
After the startup the trap is detached (a hit on the Trickster no longer ends it; only a counter on one of its hits
does), waits Fuse 0.45 s, then pops Pops 3 times PopSeconds 0.08 s apart, at 0.50, 0.58 and 0.66 s after the press.
Each pop hits everyone within Radius 8 studs flat and Tall 5 up or down of the spot: the first two stun 0.15 s and
stagger 5, the last throws them away from the spot at LastLaunch 55 with LastUp 25 (stun 0.3, stagger 12). By the
balance formula (`KitThrow.carry`) that throw carries about 34 studs; `tests/Balance.spec.luau` holds every mobility
move's throw at 55 studs or less.

On screen (`KitFx.flipTrap`): at the press a few hot sparkles and a falling "fuse" spark on the floor under the root,
then three pops (a white flash, a sparkle burst, a gold star, a small smoke ring, confetti), the first two jittered up
to 2 studs, the last bigger. One sound, `trick_pops` (a 1.8 s Firefly crackle, marked "ok"), plays once at the first pop
**attached to nothing**, so it is heard at full level across the whole map.

What is wrong, read from the code:
- Three pops 0.16 s from first to last read as one crackle, not as bombs, and a bomb's boom is longer than 0.08 s.
- Sparkles and confetti read as a party popper, not a bomb.
- Nothing is there before it goes off: no object, so a chaser cannot see the trap.
- The sound is flat across the map (finding 5 of `design/sound_moments.md`).
- **New finding:** once the trap is detached, a counter that defuses it (`SpecialService:Cancel` marks released casts
  cancelled) sends nothing to the clients: `SpecialEnded` only fires for a cast still in `casts`. So every client still
  shows the remaining pops. With pops 0.08 s apart nobody could notice. With bombs 0.2 s apart, two bombs would visibly
  blow up and hit nobody.
- **New finding:** the trap's hits do not check for cover (the Barrage and the Feint call `covered`; `run.FlipTrap`
  does not), so a wall between the spot and a fighter does not shield them.
- Every special hit also plays the plain `m1_hit` on the victim (finding 2 of the sound sheet), so each bomb that lands
  would sound as a boom plus a punch.

## 2. What a bomb is here

**My proposal: three round black bombs with lit fuses, dropped at the take-off point as the Trickster dives: two small
ones and one big one. The fuses burn down as you watch, and each bomb goes off when its spark reaches it; the big one,
with the longest fuse, goes last and throws.** This is my invention from what the move already is (a trap left in a
chaser's face) and from the classic readable bomb (round body, collar, fuse with a spark), which says "bomb" at any
distance. Grenades or dynamite sticks are the other choices (question 1).

**The object.** A sphere with a short metal collar on top and a cord fuse curling out of it. Small bombs about 1.1
studs across (a little under an R6 head), the big one about 1.7 studs, so the one that throws is visibly the one to
fear. The casing is the Trickster's deep plum ink (45, 15, 60), which reads as black but belongs to the kit; the collar is
the kit's gold accent (255, 210, 90), worn; the fuse is a dull twisted cord. The blast itself stays in real explosion
colours (section 4). Made in **Blender 5.2 through the Blender MCP**: a subdivided UV sphere, a spun collar, a bevelled
curve for the fuse, grey mesh, colour from textures baked in Blender from its materials (no vertex colours, no tints).
A grey blockout beside an R6 dummy, rendered from the game camera's height, is signed off before any detail.

**How they get there.** On the roll's set-off (frames 0 to 3, the 0.05 s startup) the hand on the side away from the roll
flicks open low by the hip and the three bombs drop out of it. They fall under gravity (from about 1 to 1.5 studs up they
land in about 0.12 s), bounce once about 0.3 studs, and sit still by about 0.3 s after the press, in a fixed little
pattern: the big bomb on the take-off point, the two small ones 1 stud to each side across the roll. The pattern is fixed
(no randomness), so every client draws them in the same place and the blasts come from where the bombs are. The drop is
drawn by the client as an anchored arc, not by physics: the bombs never collide with, block or push a fighter, never roll
off an edge, and look the same on every screen. The Roll's animation is being re-planned by another session
(`ringout_mobility_anims_v1.md` section 5 says "the hands leave the take-off point visibly"); that plan needs this one
line from here: a hand opens low near the floor at frames 1 to 3 (question 7).

**In the air.** The Roll may be done in mid-air. Real bombs fall, so the bombs drop to the floor below (a ray down up to
12 studs, the same as the client's `floorAt`) and go off there, not in the air where the body was. Over the void they keep
falling and go off where they are at their time. Server and client compute this with one pure rule (a new
`Core/BombDrop` with a spec): where a bomb is at time t from its drop point, its offset, the floor height and gravity.
This changes the trap in the air (today it goes off at the body's height); it follows from "real bombs" but it is the
owner's call (question 8).

**The tell.** From the moment they leave the hand, each fuse carries a bright gold-white spark that travels along the
cord to the casing at one shared speed, so the fuse length IS the timer: with the spacing proposed below, the fuses are
about 0.5, 0.75 and 1 stud long. A chaser sees three lit bombs about 0.45 s before the first goes off. The vault's
telegraph note says a fair escape from a radius-8 circle needs about 0.25 s to react plus the run out; with this game's
acceleration (42 studs/s from standing) that is about 0.9 s. The trap gives less on purpose: it punishes someone already
chasing at speed, who reaches the take-off point just as it blows. I propose no ground warning ring (it is not in the
reference, and the visible bombs and fuses are the warning).

## 3. How many and how far apart (the owner's numbers; these are proposals)

Three bombs, the first still at 0.50 s after the press (Fuse 0.45 unchanged), then **0.22 s apart** (PopSeconds 0.22,
inside the 0.2 to 0.25 suggested before): blasts at 0.50, 0.72 and 0.94 s, frames 30, 43 and 56 at 60 fps. At 0.22 s each
boom can be heard and each blast seen before the next, and the three still read as one chain. The Trickster is free at
0.42 s (0.27 s of run plus 0.15 s recovery), so it is already acting while its bombs go off behind it.

Spacing changes what the early bombs do. Today a 0.15 s stun with pops 0.08 s apart holds the victim through all three.
At 0.22 s apart a 0.15 s stun leaves 0.07 s free between bombs, enough to dash out before the throw. **I propose
Hitstun 0.25 for the two small bombs**, so a fighter caught by the first is held to the last: the trap was avoidable
before it blew (the bombs and fuses are in plain sight), and once caught it should finish. Keeping 0.15 is the other
choice: the chain then rewards a quick dash out (question 4).

Reach: the visible blast should match the hit area. I propose **Radius 6 for the small bombs and 8 for the big one**
(a new key, LastRadius), Tall 5 unchanged, with the small blasts drawn about 12 studs across and the big one about 16.
Keeping 8 for all is simpler but then a small blast hits from beyond its fire (question 5).

Throw: keep **LastLaunch 55, LastUp 25 (about 34 studs)** for the first play test. If a real bomb feels weak at that, the
next step is 65 and 30 (about 48 studs), still under the 55-stud mobility ceiling the tests hold (question 6). Stagger,
Gain and Cooldown 6 unchanged.

The blast centre stays one point for all three hits: the take-off point on the floor (raised 3 studs, a root's height,
so the Tall check works as today). The bombs' 1-stud offsets are drawing only. I propose the hits check cover from the
centre (question 9), and that a counter defuses the rest: the server sends `SpecialEnded` with a reason "defused" for a
released trap, and the remaining fuses go out with a small grey puff and the bombs fade (question 10).

**Pacing first.** The Cube Spike review's lesson ("Before any sound or effect polish, list each beat's length and ask
whether an eye can read it and a sound can play in it"): the spacing is settled before the look's timing is tuned and
before any sound round. If you want to see it rather than pick a number, one short Studio visit films the current pops
at 0.16, 0.22 and 0.28 s apart from the game camera at real speed, with a bot on the spot, and you pick.

## 4. The explosion look

**The one reference: Heroes Battlegrounds, Explosion Hero, `ZwobFglymJM` 18.80 to 20.40 s.** It is in the VFX Reference
Library (eighth batch, "Heroes Battlegrounds explosion combo"), a newer battlegrounds game you named as an effects source;
I found it, you have not judged it as a look (question 11). Sheets I cut from the local copy
(`study/refs/combat_games/video/ZwobFglymJM.mp4`) are in the shared notes folder:
`C:\Users\spicy\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_ba9f5447-6c80-4264-91fb-dd468721c0ee\trickster_bombs_refs\`
(12 fps 16.4 to 20.6 s, and a 30 fps close-up). They move into `study/refs/vfx_specials/trickster/` at the build.

What it does, beat by beat at 30 fps from 18.80 s: a tiny hot glint (0.00 to 0.07); one frame of a solid white-yellow
ball about a fifth the size of the later fire (0.10); a small hot orange ball with a pale rim and a thin dark-red rim
ring, a faint grey ring on the floor under it, held and slowly growing (0.13 to 0.30); the ball bursts into lumpy yellow
and orange flame lobes, mostly upward, black smoke appearing behind (0.33 to 0.40); the peak (0.40 to 0.57): a cluster of
lobes with a white-hot inside, black smoke billowing further out than the fire, curved dark-red brush arcs swirling
round it, embers thrown out; the fire thins and reddens while the smoke takes over and the victim is thrown (0.60 to
0.77); deep red remnants low, a grey haze that lingers past 1.2 s, the arcs thinning (0.80 on). At its peak the fire is
roughly three character heights across and the smoke about four (rough: the camera is high and moving).

**What I keep and what I change.** Keep the anatomy: the solid flash ball, the lumpy lobes with a hot inside, the black
smoke that outgrows and outlasts the fire, the dark-red arcs, the embers, the faint floor ring, the grey haze. Change one
thing on purpose: the reference holds a hot core for about 0.2 s before it blooms (the hero's charged shot). A bomb's
bang is instant, and the server's hit lands at the bang, so the bloom starts at once or the throw would read ahead of the
blast. Size: the big blast's fire about 13 studs across (about 2.6 heights) and its smoke about 17, about 85 % of the
reference, matching radius 8; the small ones about 9 and 12. No floor chunks: this blast throws embers, not debris.

Per bomb, times from its bang (starting values): the bomb vanishes under a one-frame solid flash ball (about 3 studs for
the big bomb, 2 for a small one, white-yellow, solid inside); a thin white floor ring runs out to the blast's width over
0.25 s (white, as every shockwave); the fire lobes bloom from 0.03 s, peak at about 0.2 s and break up and redden to deep
red by 0.5 s; black smoke from 0.08 s, biggest at about 0.4 s, thinning to grey haze by 1.2 s and gone by about 1.6 s,
its puffs started high enough that no sprite cuts a line into the floor; dark-red arcs swirl round it from 0.1 to 0.7 s;
embers fly out fast with heavy drag and a few fall; a dark scorch on the floor fades over about 2 s. Colours from the
reference: white-yellow core (255, 250, 220), yellow (255, 210, 80), orange (255, 130, 30), deep red (170, 40, 15) to
brown-black; smoke charcoal (40, 38, 42) thinning to grey (120, 118, 120); arcs (120, 20, 15). The three blasts overlap:
three separate bangs feeding one rolling fire and one merged cloud of smoke, which is what a chain of bombs looks like
and what the owner asked of smoke ("able to be combined").

**Not the Inferno.** Both real-fire explosion originals in the library already belong to the Inferno: its fireball burst
is `BlueExplosion` (the gold `big-explosion`, blueslash) recoloured to fire, and its leap is `flame_spell_os`. The bombs
must not look like a third Inferno move. They differ in shape, not colour: a solid flash ball, squat lumpy lobes, heavy
black smoke and dark arcs, against the fireball's rays, crescents and cream billow. Check: greyscale films side by side,
and you can tell them apart.

**Built how.** No original in the library is a bomb. I propose copying the emitter structure of `flame_spell_os`'s
`Move/Explosion`, `Move/Impact` and `Move/Scorch` (19 emitters, read with Lune: four 4x4 fire and smoke bursts emitted
once with ease-out size curves, a flash star with a black LightEmission -1 twin behind it, a black scorch of dark fire,
slashes and smoke) and swapping every drawing, so nothing is shared with the Inferno leap, then retiming and resizing it
to the reference. Drawings are searched across all 4805 VFX Studio pictures for each layer; nothing already used as a
burst or smoke by another piece (VsPuffExplosion is used six times, UniqueFire is the Inferno's). Unused candidates to
look at first: "realistic smoke that tears apart" (#335, 11989899750), `MxSmokeRollA` and `MxSmokeRollB`. Brightness set
by eye in this game, glow kept on the bright layers, a dark twin behind them; checked on the pale lobby floor and on a
dark one. Each bang may get a short orange light on the floor (the tutorials note's rule, not visible in the reference
under its smoke): built in from the start, kept only if it reads in Studio.

## 5. The sound

**One whole sound per bomb, in two roles: `trick_bomb` (the two small ones) and `trick_bomb_big` (the last).** Each bomb is
a separate event you can see, so each gets its own sound, played attached to that bomb's spot so it is heard in 3D and
fades with distance (not beyond 260 studs). The carrier part must outlive its sound. Each new bomb's sound fades the
previous one's tail at its own bang, so the booms never pile up (one voice per source), and the two small ones vary by
about 4 % in pitch so they are not identical. The big one plays at pitch 1, as you will have heard it in the round.
`trick_pops` goes. One sound for the whole chain is the other choice (question 12), but a recorded chain's spacing would
have to match the game's to the frame.

**The fuse.** A quiet fuse hiss on the bombs from the drop until the first bang is part of the tell. It is my
suggestion, not needed (question 12); a hiss is high-pitched, so it stays quiet and short.

**The round.** Searched in plain words, about 45 deep: "small bomb explosion", "bomb explosion", "cartoon bomb explosion",
"grenade explosion", "small explosion"; for the big one also "big bomb explosion"; for the fuse "fuse burning", "lit
fuse", "fuse hiss". The local library first (`ear.py find`, `pick.py`, no Studio), then Roblox's library played and
recorded in Studio if needed. `fire_blast` (Explosion3, the Inferno's) and its family are left out. Candidates are played
to you the way the game plays them, small, small, big, at the agreed spacing, and sorted blind for "three bombs going off
on the floor next to you, the last one bigger": the claw rounds failed because single sounds were judged for a barrage.
Used as recorded: pitching down turned other sounds into "a fire explosion".

**The plain hit under it.** Each bomb that lands also plays `m1_hit` on the victim today, so a caught fighter hears boom
plus punch three times. I suggest the trap's hits skip the plain hit sound (a per-special flag on the hit confirmation),
so each blast is one sound (question 13).

## 6. What stays

The dive roll: its shape (135 to 10 studs/s over 0.22 s, about 16 studs), its startup, its dodge window (0.085 s for 0.15
s), its recovery and Cooldown 6. The take-off point as the trap's place. The trap being on its own once laid (a hit on the
Trickster does not stop it; a counter defuses it). The first blast at 0.50 s. The ring-out purpose: the last blast throws
away from the spot, and that throw stays under the mobility ceiling the tests hold. The "dash" sound at the press is the
roll's own and stays.

## 7. What it needs from the project

Code (no Studio): `Core/BombDrop` with a spec (drop rule, bomb times, centre); `run.FlipTrap` reading the new numbers,
the floor-below centre, cover (if agreed) and a "defused" message; `KitFx.flipTrap` rewritten (bombs, drop arcs, fuse
sparks, blasts, scorch, sounds on the bomb carriers, defuse fizzle); new `SoundBank` roles; config comments and the
ability blurb ("Bombs go off where you set off"); `design/sound_moments.md` and `sound_map.md` updated. All four checks
pass. Art: the bomb model in Blender. Effects: a new pack entry built in Studio from the copied original. Uploads: the
sounds may go up without asking; importing the bomb's mesh and texture into Studio uploads them, which needs your word
(question 14).

## 8. Order of work (Studio or no Studio)

1. No Studio: you review this plan and answer the questions.
2. Studio, short and optional: pacing films at three spacings; you pick. Close the window.
3. No Studio: bomb blockout in Blender, rendered beside an R6 at game scale; your sign-off; then detail and baked textures.
4. No Studio: the code and specs, with stand-in blasts; the four checks.
5. No Studio: the blast's layer list from the reference, drawings searched on the catalogue sheets, shared textures
   checked by script; the local sound search and the round's playback files.
6. Studio, one visit: build the blast from the copied original and judge it from real emitters; film it beside the
   reference and, in greyscale, beside the Inferno blast; record Roblox library sounds if the local ones fall short; film
   the whole Roll and trap at real speed from the game camera and from a bystander; play-test hits on a bot (count,
   throw distance, defuse, cover). Save and close.
7. No Studio: the films to you, the `piece-reviewer` agent on the effect in the background, the blind sound round, the
   picks wired in and uploaded.

## 9. Acceptance checks

- **The bombs.** At real speed from behind the Trickster and from a bystander 15 studs off: three bombs leave the hand
  as it dives, land within 0.3 s, bounce once and sit still in the same pattern on every screen; the big one is plainly
  bigger; each fuse burns down and the spark shows which goes next; nobody is blocked or pushed by them; in the air they
  fall to the floor; over the void they fall away.
- **The timing.** In a 60 fps capture the flashes are on frames 30, 43 and 56 after the press (or the agreed spacing),
  each within a frame of the server's logged hit.
- **The look.** Side by side with the reference sheets: the differences listed and none left unexplained; the big
  blast's fire reaches about a dummy standing 8 studs away; no white blob on the pale floor; no smoke line on the floor;
  nothing random by accident; in greyscale it is not mistaken for the Inferno's fireball.
- **The sound.** Three separate booms, the last bigger, each starting on its flash; no hollow doubling; louder near,
  quieter at 60 studs, silent past 260; not heard flat across the map.
- **The play.** A bot on the spot is held by the small bombs (if Hitstun 0.25) and thrown about 34 studs away from the spot
  by the last; a bot 9 studs off is not hit by a small bomb; a counter on the first bomb visibly defuses the others on
  every client; a wall between blocks it (if agreed); `lune run test` passes with the count not lower, Balance's carry
  check included.
- **Unchanged.** The roll's distance, shape and dodge window (QShape specs pass); the Roll clip plays as before.

## 10. Unsure, and not checked

I have not seen the current trap in Studio; everything about it is read from code. The reference's size is a rough reading
from a high moving camera. Whether a 1.1-stud bomb reads from the game camera on every map is a Studio question. Whether
0.22 s reads as bombs rather than a crackle is the pacing test's question. The Roll clip is being re-planned elsewhere;
the hand release depends on it. How the Roblox library sounds were recorded in earlier rounds I took from the vault's
sound note, not from the round files.

## Vault notes used

`63 VFX Creation/VFX Reference Library.md` (eighth batch `ZwobFglymJM`; ninth batch originals; smoke taste);
`63 VFX Creation/Gold Set - Effects to Start From.md` ("size them for the move"; the big explosion is the Inferno's);
`63 VFX Creation/How Roblox VFX Is Built - From 18 Tutorials.md` (life ladder, three beats, dark twin, speed with drag,
the flash lights the floor); `63 VFX Creation/VFX Studio Texture Catalogue - All 4805 Pictures.md` (#335; no shared burst
or smoke); `07 Lighting VFX and Audio/Ice Ball Cast to Explosion - Approved Recipe.md` (flash small, the landing not
covered); `07 Lighting VFX and Audio/AoE Telegraphs - Readable Ground Warnings.md` (fair warning time);
`07 Lighting VFX and Audio/Choosing Sounds With an AI Ear and Roblox's Free Library.md` (local first, Studio records, use
as recorded); `56 Field Notes/Session Review - Cube Spike re-timed, its ending and catch (2026-12-06).md` (pacing before
sound); `56 Field Notes/Sound Design Pitfalls - Reused Ids Onsets and Layered Loops.md` (section 4, overlaps);
`56 Field Notes/Repeat Mistakes Checklist.md` (VFX, Models, Sound).

## 11. Questions for the owner (my suggestion first)

Needed before building: 1, 2, 3, 4, 11. The rest have a default I will follow unless you say otherwise.

1. **What kind of bomb?** Round black bombs with lit fuses (mine), grenades, or dynamite sticks?
2. **How many and what size?** Two small and one big (mine), three the same, or one big bomb?
3. **Spacing?** 0.22 s (mine); the pacing films can show 0.16, 0.22 and 0.28 first if you want to see them.
4. **Held to the last bomb?** Small bombs stun 0.25 so a caught fighter is held (mine), or keep 0.15 so a quick dash escapes?
5. **Reach?** Small bombs radius 6, the big one 8 (mine), or 8 for all?
6. **Throw?** Keep 55 and 25, about 34 studs, for the first test (mine); 65 and 30, about 48, if it feels weak.
7. **The drop?** Out of the hand away from the roll at the set-off, shown by the Roll clip (mine), or the bombs just
   appear at the feet?
8. **In the air?** The bombs fall to the floor below and go off there (mine), or they go off where the body was?
9. **Cover?** A wall between the bombs and a fighter shields them (mine)?
10. **A counter?** The remaining bombs fizzle out visibly (mine)?
11. **The reference?** The Explosion Hero blast `ZwobFglymJM` 18.8 to 20.4 s (sheets above) as the one reference?
12. **Sound shape?** One sound per bomb in two roles, small and big (mine), or one chain sound? And a quiet fuse hiss as a
    tell (mine: yes)?
13. **The plain punch sound under each bomb hit?** Skip it for the trap (mine), or keep it?
14. **Upload?** May the bomb's mesh and texture go up to Roblox once you have signed off the blockout?
15. **Colour in the blast?** Real explosion colours with the Trickster's colours only on the bombs (mine), or some gold and
    magenta sparks in the blast too?

## Studio visit, 2026-12-11 (first part)

- Uploaded to group 2970443, approved: TricksterBomb 131894934608775, TricksterFuse 113241231016096. In the place
  under `ReplicatedStorage.HT_KitModels` (`TricksterBomb_Node`, `TricksterFuse_Node`), unlinked from the package,
  anchored. Saved on the owner's word ("Yes, save"): place version 1113.
- Code written into the place with `tools/write_scripts.py` after `tools/sync_guard.py` (only files the guard cleared;
  MapEnvironments and UltimateController hold other sessions' unsaved work and were left alone). A first test showed
  the client failing to start: `Core.SwingSound` (committed, never put in the place) was missing. Added, and eight
  scripts older than git brought up to date.
- Play test on a frozen bot, set off 3 studs beside it: three own-hits on the bot at 0.62, 0.75, 0.88 s after the
  press (planned 0.50, 0.65, 0.80 plus network delay), launches 0, 0, 55; the third threw it about 23 studs. Film:
  `design/kits/out/trickster_bomb/first_play_test_real_speed.mp4` (set off near the arena's edge, so the roll left it).
- Not done: the Roblox library sound search, the real blast from the shortlist, a clean film in mid-arena, and
  judging the bombs' landing and fuses on screen (a client scan could not run in the background).

### Blast fix 1, 2026-12-11 (the owner's "Fix it" on v1; the reviewer had said restart)

- "Only the last blast shows" was not the code: a timer logged all three bangs' effect spots at 10.50, 10.64 and 10.76 s (0.12-0.14 s apart). The v1 film runs at about 7 fps and the first two bangs are small at first; the drawings had loaded (fetch status Success for all six).
- Fire: glow down (core brightness 2, light emission 0.6; lobes 1.5 and 0.2), colours start at gold instead of white-yellow, four lobes that rise (speed 4-8, lift 8), so it reads orange with dark-red edges instead of a lemon dome.
- Smoke: the dark smoke drawing (1144) read as black ink on every tint, so it is dropped (and out of VfxLibrary); the smoke is now the torn smoke drawing (335) tinted charcoal (70,66,68) to grey, from 0.25 transparency, raised 3.2 studs so no straight line runs along the floor; the haze comes earlier (0.25 s) and lasts 1.5 s.
- Arcs 6 to 13 studs, brighter red (190,40,20), so they curl round the fire. Embers bigger (1.1), 16 of them, longer life.
- Films: blast_fix1_side_real_speed.mp4 (a held side camera, 20 studs off) and blast_fix1_close.png.
- Still open: the fire is a rounder dome than the reference's lumpy, taller fire; no scorch; the white floor ring still barely reads on the white plaza (shockwaves stay white).
- Saved with blast fix 1 in it: place version 1118 (owner's "Yes, save").

### Blast fix 2, 2026-12-11 (the open items after fix 1)

- Scorch: VFX Studio 610 "crater-dissolve" (13452217224, 4x4, unused elsewhere), flat on the floor, near-black, 7.5 studs, dissolving over 2 s.
- Floor ring: a soft dark ring (30,26,26) just under the white shockwave so the reach reads on pale floors; the shockwave stays white.
- Fire: six lobes (spread 60, rise 10) and a crown of three smaller flames lifting off the top, so it reads lumpy and a little taller; still squat beside the Inferno.
- Sound: one Dirt Explosion 2 for all three bombs (commit a0f0583).
- Not filmed yet: the game window was taken by another test (kit Inferno) when I tried; synced to the place by Rojo.

## Fix 2 filmed, two more fixes (2026-12-11)

Filmed in the game at real speed on the snow map and the grass map, with the single Dirt Explosion 2 bang (the raw films were wiped by a Studio restart; the frame sheets are `blast_fix2_snow_close.png`, `blast_fix2_snow_sheet.png` and `blast_fix3_grass_close.png`). Two plain flaws were found and fixed in place. First, a square box showed around the fire for its first tenths of a second: the explosionfire drawing (983) has a solid dark background, and at LightEmission 0.6 it showed. The fire core is now fully additive (emit 1), and the grass film shows no box. Second, the scorch never showed on either floor: its ZOffset of -3 pushed the flat mark 3 studs away from the camera, under the floor. It is now 0.1. That fix is in the code but not filmed yet, because Studio hung starting Play. The grey dot in the middle of the smoke in the snow film is the game's aim dot at the centre of the screen, not part of the effect. The round HUD's bot portraits filled the whole screen during the test (23 ViewportFrames at full-screen size, HT_Round.Portraits); that is outside this piece and went to the backlog.

Filmed after both fixes on the white plaza (`blast_fix3_real_speed.mp4`, sheet `blast_fix3_sheet.png`): no box around the fire, and the dark cracked scorch now shows on the floor under the smoke. Studio's client hitched in that take: the last seconds repeat one frame, so the smoke's fade and the scorch's dissolve can't be judged from it. The first take after a fresh Play showed only black blobs, most likely drawings still loading; the retake was normal.
