# Flashover, re-staged: the same one punch, filmed and timed so it has weight

**Status:** a proposal for the owner's review, 2026-12-06. Nothing is built. This is stage 1 of the cutscene route
(a shot list in words). Stage 2 is stills for you to pick from, before any camera move exists.

**Read first:** the vault's `56 Field Notes/Session Review - Cutscene camera training, ladders and the anime
heavy-hit study (2026-12-06)`, `63 VFX Creation/Anime Heavy Hits - How the Camera Lets a Hit Sink In, Measured From
9 Hits`, the camera taste in `08 Animation/06 Pipelines and Tooling/Blender Mastery 2`, section 4, and the earlier
plan `design/kits/inferno_ultimate_plan.md`.

## What is not changing

The move is yours and stays as it is: ONE punch. A burning fist goes into the chest, it heats up, it goes off, and
they are gone. No combo, no kick, no new beat. Your earlier words about it still bind this plan: "i just want a
finishing move thats all", the punch must hit the torso and the victim must not crouch, and no crack textures on
anyone. The boom keeps its look: the world white and both bodies black. The effects stay the ones in
`src/client/Fx/FlashoverFx.luau` and the two sounds that matter stay the punch and the boom.

What changes is how long each part is held, where the camera stands, and where the bodies and camera are made.

## What is wrong now, and how I can tell

I have not watched the current Flashover play. Every Studio slot is taken by other sessions, so what follows comes
from reading its timeline (`src/shared/Core/UltimateFlashover.luau`), not from footage. If you want, the first
thing I do when a slot is free is film it at real speed so we both have the baseline.

**It was built to a length that was never a rule.** The file says "3.15 s from the press to the ring-out". I had
taken your remark about one ultimate being too long as a limit on all of them, and you have since removed it. The
punch lands at 0.52 seconds and the boom comes at 1.07, so the hit is given 0.55 seconds, and the heat only starts
0.3 seconds into that. In the ladders you picked about 0.9 seconds for a hit to sink in, on stand-ins with nothing
moving but a shake.

**The punch is filmed from the wrong distance.** At the hit the camera cuts to "one shot from the side, both
bodies whole". That is the size you chose for a light combo hit. For a heavy blow you chose the close view of the
fist and the chest it lands on. The move's own reference agrees with you: in the Benimaru clip the hand in the
chest fills the whole frame for 1.4 seconds (3.67 to 5.0), and I looked at it again frame by frame for this plan.

**The camera never follows the throw.** After the boom the camera goes behind the attacker and watches the target
leave. You picked the other release: a cut to a shot that travels beside the target, then the wide.

**The camera and the bodies are typed as numbers.** The nine camera shots are positions written into the file, and
the two body clips (`InfUlt`, `InfUltHit`) are poses written in `design/kits/pose_kit_styles.luau`. Your rules now
say cutscenes are keyed in an animator, Eclipse first.

**The target leaves the fist during the white.** The keys move the target 2.6 studs off the fist "slowly while the
world is white". In all nine anime hits I measured, the victim does not travel until the release, and then leaves
at full speed.

## The re-staged move, beat by beat

Times are starting values, counted from the press. The whole cutscene comes to about 2.9 seconds, then the same
1.3 seconds of flight as now: about 4.2 seconds against today's 3.15.

**1. The light (0.00 to 0.30). Kind of moment: one fighter alone.** As now. The fist catches fire. The camera
stands past the victim's shoulder and does not move; he is small and lit by his own hand. Nothing here is wrong on
paper, and it is quick on purpose: the time I am adding goes to the hit, not to the start.

**2. The dash (0.30 to 0.55). Kind of moment: travel.** As now. He comes straight at the lens from that same
standing camera, growing in the frame, the travel shown and never skipped.

**3. The cocked fist (0.55 to 0.75). New, and the one thing I am adding that you did not ask for.** He arrives, and
for a fifth of a second the burning fist is drawn back and held while the body is already committed. The camera
has cut to the close view and is still. This is the breath before the blow. In the anime hits the fist is held
cocked before every big punch (eight frames in the Serious Punch, forty-one in Luffy's), and on Thunder Fall you
said you wanted "more of a delay between the move finishing charging and the person attacking, to show that the
power is heavy". That was said of another move, so it is a suggestion here, not a rule: if you would rather he
punches straight out of the dash, this beat goes and the move is 2.7 seconds.

**4. The punch (0.75). Kind of moment: a heavy blow.** The fist goes into the middle of the chest in two or three
frames. The target is upright, feet on the floor, chest square to the fist, and the near arm is out of the way so
the fist is seen going in. The camera is the close view you picked: the fist and the chest fill the frame, seen
from just over head height and a little behind his shoulder, on a normal lens. Both heads may be partly out of the
top of the frame; the picture is the fist and the chest.

**5. The sink-in (0.75 to 1.65, about 0.9 seconds). The heart of the change.** The fist stays buried. The target
does not travel: the fist pushes the body back a hand's width as it lands, as now, and then both hold. What keeps
the picture alive is the move's own idea, the heat. It starts on contact, not 0.3 seconds later: the chest glows
orange around the fist, embers and small flames leak out and stream upward (you asked for the Inferno's hits to
show "flames, embers and such"), and over the last third it goes white-blue, the way the reference lights a
second time. The camera creeps in a few percent the whole time and the frame shakes hard on contact and dies
away. One shot, no cuts: the anime hits that sink in for under about a second and a half are all one shot.

**6. The boom (1.65 to 1.95, about 0.3 seconds).** As now in look: the world white, both bodies black, nothing
drawn over them. It is the flash that ends the sink-in, so it comes on the cut. The camera cuts to square on,
further back, both bodies whole, two clear black shapes. The change is in the bodies: the target is still on the
fist for the whole of the white. Nothing leaves yet.

**7. The release (1.95 to 2.35). Kind of moment: the knockback.** On the frame the white ends, the target is
already going at full speed, and the camera has cut to a shot that travels beside them: the target large in the
frame, on fire, the attacker shrinking behind. About 0.4 seconds. This is the release you picked.

**8. The wide (2.35 to 2.9), then the flight.** A cut to a wide shot in line with the throw, the attacker in
his follow-through with the fist still out, the target a comet leaving. The game's own ring-out flight takes over
from here, as it does now, and the player gets control back at the same moment.

## The shot list

| # | From | Kind of moment | What the shot is of | Where the camera stands | Size | What the camera does |
|---|---|---|---|---|---|---|
| 1 | 0.00 | One fighter alone, then travel | Him, past the victim's shoulder | In front of him, beside the victim | He is small, then grows | Stands still; he comes to it |
| 2 | 0.55 | Heavy blow | The fist and the chest | Just over head height, a little behind his shoulder | Fist and chest fill the frame | Still for the cocked fist, then a slow creep in through the sink-in |
| 3 | 1.65 | The boom | Both bodies, black on white | Square on from the side, further back | Both whole | Still |
| 4 | 1.95 | Knockback | The target, thrown | Beside the target, travelling with them | The target large | Travels with the target |
| 5 | 2.35 | Knockback, the wide | Him in the follow-through, the target leaving | Low behind his side, in line with the throw | Him whole, the target shrinking | Slow drift, then the flight camera |

Five shots and four cuts, against five shots and four cuts now. Each cut has a reason: onto the blow, onto the
boom, onto the release, out to the result.

## What it needs from the project (checked)

- **The timeline** is `src/shared/Core/UltimateFlashover.luau`, plain data played by `Core/Ultimates`, and the
  camera spec `tests/UltimateCamera.spec.luau` checks framing on phone, desktop and tablet. The close view breaks
  the spec's usual "both fighters whole" check on purpose; the file already has an `insert` mark for close shots,
  which shot 2 would use.
- **A keyed camera reaches the game as a baked track.** `src/shared/Config/CameraTracks.luau` and the player in
  `Ultimates.shot` already do this for Haymaker Rush's dash. Eclipse's own cutscene export does not work on this
  PC, so the camera is read out of Eclipse and written to that file, as it was for Cube Spike.
- **The bodies** are two whole-body clips, `InfUlt` and `InfUltHit`, uploaded as animations. Both need keying
  again in Eclipse, to the new times: his from the kit's own rear straight, with the cocked hold and a
  follow-through that stays out; theirs upright, folded a little onto the fist, held, then thrown. That means two
  new uploads, which you have said I may do without asking.
- **Effects** stay in `src/client/Fx/FlashoverFx.luau`, from the library. The cue times move, the heat starts on
  contact and lasts the whole sink-in, and embers are added to it from the library's fire pieces. No new textures.
- **Sound** is fitted after the timing is agreed, not before. The punch and the boom stay; with 0.9 seconds
  between them there is room for the heat to be heard building.
- **Code changes** (new times, the track, the test) are a self-contained job I would hand to Codex once the design
  is settled, and review before it joins the game.

## What I am unsure of

- **Whether 0.9 seconds is right once the heat is on screen.** You picked it on plain stand-ins. With the chest
  glowing and embers leaking it may want to be longer. I would show you two or three lengths at real speed.
- **The travelling shot in a real arena.** In the ladder the floor was empty. In the game the target is thrown
  toward the edge, and a camera beside them must not go through a wall or off the map.
- **The close view on a phone.** A fist and a chest filling a wide frame is one thing; on a tall phone screen the
  same shot shows more above and below. The stills will show all three screen shapes.
- **Whether the current one-punch version was ever judged by you.** I can find your words on the four-hit version
  but none on this one.

## How to judge it

1. Stills first: five shots, each with two or three real alternatives, on the three screen shapes. You pick.
2. Then one real-speed film beside the current Flashover, with a fresh-eyes review before you see it.
3. Say what happened in one sentence. It should be: "He punched fire into them, it built, and it blew them away."
4. The punch should be the biggest moment, and you should feel the wait before the boom.
5. Count the rounds of camera feedback after the first film.

## Questions

1. The cocked-fist hold before the punch (beat 3): keep it, or punch straight out of the dash?
2. About 4.2 seconds in all, against 3.15 now: is that fine?
3. During the white, the target stays on the fist and only leaves on the release. Agreed?
4. Both bodies keyed again in Eclipse and uploaded as new animations: agreed?
5. Do you want the current Flashover filmed first, as a baseline, when a Studio slot is free?

## Agreed, and the baseline (2026-12-06)

The owner answered "yes" to all five questions: keep the cocked-fist hold, about 4.2 seconds is fine, the target stays on
the fist through the white, both bodies are keyed again in Eclipse and uploaded, and the current Flashover is filmed first.

**Baseline filmed.** `design/kits/out/flashover/Flashover - as it is now (baseline).mp4` (real speed, three loops) and
`Flashover - as it is now (frames).jpg`. Made in the game place with the build stamp matching disk, using the game's own
Studio replay (`ReplicatedStorage.HT_UltReplay:Invoke(target, 0.3, nil, "Inferno")`) on a training-row dummy, recorded at
0.3 speed and sped back up. The player was set AFK and the bots frozen first, then moved to the dummy from the client.

**What the footage shows, now that I have seen it** (times in cutscene seconds):

- 0.00 to 0.55: past the victim's shoulder. The victim's back fills about a third of the frame; he is small behind it, his
  fist glowing, and grows as he comes. Reads as planned.
- 0.55 to 0.6: he arrives and punches. One drawn speed-line frame covers the contact.
- 0.6 to 1.07: the punch shot, from the side, both nearly whole. For almost half a second the picture hardly changes: his
  arm is straight out into the chest, his legs in a wide split, the target upright. One thin ring opens behind them and
  that is all that moves. This is the hold that should carry the weight, and it is the flattest part of the move.
- 1.07 to 1.32: the white world and the two black bodies. Clear and strong.
- 1.32 to 1.75: fire fills the frame from behind him.
- 1.75 on: he stands with his back to us while the target is a small burning dot shrinking into the distance, for about
  a second and a half. The camera never goes with the target.

So the footage agrees with the plan's reading of the timeline, and adds two things the numbers did not show: the punch pose
itself is stiff (a straight arm and a wide split, held like a statue), and the last second and a half is a man standing
still. Both are covered by keying the bodies again and by the travelling shot.

## Where the two bodies start from (2026-12-06, searched before any keying)

A body performance starts from one real clip, carried onto the new beats with a time map and then edited in Eclipse. I
searched the studied clips by what each body does (`study/masterclass/out/clips.json`, 168 clips, and the toolbox
catalogue `study/toolbox_anims/catalog.md`, 254 clips) before opening Eclipse.

**The attacker: the owner's own `DashM1` (115849418704295), 0.67 s.** It is the same act as Flashover's first three
quarters of a second: the body lies forward into a dash with the fist left behind, the right arm goes out at 0.25 s,
and then the arm is held out for 0.42 s, which is the follow-through that stays out. Its torso turns 149 degrees
through the punch, so the chest throws the arm. The time map: its lean-in plays over the dash (0.30 to 0.55); its
wound-back frames, where the fist is furthest behind, are stretched over the cocked hold (0.55 to 0.75), which is
safer than inventing a hold pose; its two or three frames of arm going out land on 0.75; and its held arm carries the
sink-in, the white and the wide, with small keyed life on top (the shoulder pressing in, the head dropping) so it is
not a statue. The light at the start (0.00 to 0.30) is the kit's own stance with the fist raised, which the game has.
The earlier idea in this plan, building from the Boxer's standing right straight, is dropped: that clip has no dash and
no held arm, and the footage showed the current pose's fault is exactly a straight arm on a body that never travelled
into it.

**The target, hit and held: `HeavyHitAnim` (Combat_System place), 1.17 s, 53 keys.** A real heavy-hit reaction: the
torso tips about 10 degrees and is pushed back 0.6 studs in its first five frames, the head snaps back 25 degrees and
then forward 20, the arms fly out and settle. Its first five frames land on the punch; its settle (frames 5 to 23),
slowed to about a fifth of its speed, is what moves through the sink-in, so the body is still arriving the whole
0.9 s instead of freezing. Its step back (the legs from frame 8 on) is NOT used: the target does not travel until the
release, so both feet stay where they are.

**The target, thrown: no clip found.** Neither list has a body being blown backwards off its feet: the nearest are
flinches of a third of a second and a "stun" of two keys. The current game throws the target with a typed pose. Rather
than act this beat out in numbers, I will first look at what the game's own ring-out flight does with the body after
the cutscene hands over (it may already be a pose the owner has seen and accepted), and if that does not cover it, ask
the owner for one reference of a body thrown by a blast.

## Prepared without Studio (2026-12-06, while all three Studio slots were taken)

- **The bodies as keys for Eclipse.** `study/masterclass/tools/flashover_keys.py` carries the two source clips onto the
  beats and writes `study/masterclass/out/flashover/attacker_keys.luau` and `target_keys.luau`. Beats in frames at 60 a
  second: he starts to lie into the dash at 18, arrives at 33, the fist is held back and still winding until 43 (the
  coil deepest on its last frame), the arm is out at 47 (0.78 s; six source frames played in four), the boom is at 101,
  the release at 119, the wide at 143, the end at 176. The target is knocked back 0.57 studs in four frames and then
  comes back onto the fist at one slow speed until the boom, so it is still arriving when the white comes. What the
  numbers show to watch for in Eclipse: his fist lands 0.5 studs below his own chest height (the clip dives), so it
  meets an upright target low on the chest and his root may want raising a little; and his arm draws back 0.6 studs
  over the long hold, which may need holding out. Neither has been seen moving yet. Nothing is keyed.
- **The camera's road into the game.** Codex job: `Core/CameraTrack` and `lune/camera_track`, which turn a camera read
  out of Eclipse (world space of the stage) into a baked track in the cutscene anchor's space, in a second generated
  file so the Blender-made `CameraTracks.luau` is never overwritten. The camera checker (`Core/CameraCheck`,
  `lune run lune/camera_check <file.json>`) is merged.
- **The heat and embers.** `FlashoverFx` already puts a `heat` emitter on the chest at the hit and turns it white-blue
  at the `heat` cue, so the sink-in needs its cue times moved and one ember layer added. The library already holds the
  ember pieces: `GlowingEmbers` (a 4 by 4 flipbook) and `SmallEmberSpecs`. Their look is picked from real emitters in
  play, not on paper.
- **The thrown body has no reference yet.** I cut the move's own reference (`tTUEM9KdxfQ`) at its release, 4.6 to 7.0 s
  (`design/kits/out/flashover/reference - release, 4.6 to 7.0 s at 15 fps.jpg`): after the hand in the chest it goes to
  blue rings and then a white screen with one small black shape held still. No body is ever shown being thrown. The
  current game's throw is a typed pose, and neither clip list has one. So this one beat needs a reference from the
  owner (a body blown backwards by a blast, from a Roblox game for preference); everything up to the release does not
  wait for it.

## The thrown body: references searched and one picked (2026-12-06)

The owner: "just search a bunch of refs whether roblox or anime and pick the most fitting one or just analyze all of
their info". Sheets are in `design/kits/out/flashover/thrown/`. These are references I found, not ones the owner sent.

**What I looked at.**

- *JoJo, Star Platinum sends DIO flying* (`IB0EXAeJWms`, 107.8 to 109.3 s). After the blow there is a hard cut to a
  shot that travels with him for 1.1 seconds. He is laid back about 30 degrees from flat, head leading and thrown back,
  back arched, both arms trailing down along the body toward the hips, the legs trailing behind in a split, one knee
  bent up and one leg long. It is ONE pose for the whole shot: only the legs scissor a little and the arms drift. He
  stays in the same place in the frame, about 70 % of its height, wrapped in a flame trail three times his own size,
  while the background is nothing but streaking lines. Then a hard cut to a still, wide street: he comes in as a comet
  with a tail, crosses the frame in four frames and ends in a dust burst.
- *One Piece, Luffy and Charlos* (`IX2EfnTc_Eg`, 77.6 to 78.6 s). The victim tumbles past the lens and is out of the
  frame in five frames; the shot stays on the puncher, who holds his follow-through, arm still out, for a full second
  while the cloud settles. The thrown body is never posed at all.
- *Heroes Battlegrounds, every finisher* (`8YLANmepaVo`): Detroit Smash (17 to 23 s), Azure Burst and Jet Burn (106 to
  118 s). In all three the victim's body cannot be read once it is thrown: it is inside the blast, or a speck, and the
  shots are of the shockwave dome, the dust trail torn along the floor, and the attacker. Roblox finishers sell the
  throw with the camera and the trail, not with the body.
- Downloaded but not gone through: a 34 minute Strongest Battlegrounds finisher test (`6uGGuoH9T8A`). The move's own
  Benimaru reference shows no thrown body (above).

**The pick: the JoJo flight, alone.** It is the only one that shows the body, it is a fire trail on a body thrown by
one punch, and its two shots are exactly the two the owner chose for the release (a shot travelling beside the target,
then the wide). What it gives this move:

- The release shot (1.95 to 2.35 s here) is one held, laid-back pose with trailing limbs and small life in it, not a
  tumble. The body does not need to act; it needs to be one clear shape inside a trail much bigger than itself.
- The camera keeps the target still in the frame and lets the background streak. That is the travelling shot.
- The wide after it wants a comet with a tail crossing fast, which is what the Roblox finishers also show. The body
  there is a few pixels, so it reuses the same pose.
- One difference, from where the blow lands and not from taste: DIO is hit in the head and goes head first. Flashover
  goes off in the chest, so the chest leads and the head, arms and legs trail back toward the attacker.

**Where the pose starts from.** The owner's `aerial backdash` clip (80112977402910) is a body leaning back in the air;
its leaned-back frames are the starting point, set against the JoJo sheet in Eclipse. If it does not reach that shape,
this is one held pose on the reacting fighter, copied from the sheet, with a slow scissor of the legs keyed on top.

**The attacker meanwhile** holds his follow-through with the fist out (the One Piece shot), which the `DashM1` hold
already gives.

## The attacker judged: thrown away twice, the source clip is the blocker (2026-12-06)

**Build 1** (the keys from the earlier session) was never filmed: the numbers already showed it wrong as a whole. Its hold
played `DashM1`'s own tail (its frames 16 to 40) over the 2.2 s sink-in, so the guard arm sat in the chest the whole time,
the fist slid 0.65 studs back out of the target and 0.58 down to the belly, the left foot slid 0.4, and frame 0 was a plain
stand. Thrown away.

**Build 2** landed the punch on `DashM1` frame 15 (full reach, 4.07) and held it, with small life keyed on top in
Eclipse (head drops 7 to 10 degrees through the sink-in, flinches at the boom, comes up to watch the throw; the guard
tightens 5 to 7 degrees; the punching arm presses 0.06 to 0.12 studs further in). Frame 0 holds `DashM1`'s own first frame:
both Inferno stances failed the knee rule (the game's `InfStance` stands on its lead heel 0.85 in front of the knee, and
its blend into the dash puts the right arm through the body; `ClassIdleClips`' Inferno, which the game never plays, 0.48).
Offline it passed knees and smooth. Keyed in Eclipse (all 144 old keys deleted first), baked, saved and read back with
`tools/eclipse.py`: roughness 0.020, but **the left forearm is inside the torso, 0.42 deep, from frame 45 to the end**.
Thrown away.

**Why no time map of `DashM1` can work.** Its guard forearm is inside the chest from its frame 12 to its last (0.20 to
0.45 deep), which is its whole contact and hold. Its clean frames (7 to 10) hold that arm raised with the hand 2 studs above
the shoulder line. So the decision that the attacker starts from `DashM1` now meets the rule that limbs never go through
each other. That is the owner's to decide.

The place holds build 2 (keyed and baked as "Flashover restage Baked"); it is not to be used. The target is not keyed: its
keys pass knees except 2 frames (a heel 0.22 in front at the knock) and need the foot lock and root travel, which wait for
the attacker's contact pose.

**Option A ("DashM1 + Punch1", picked by the owner) cannot work, found before keying (2026-12-06).** `Punch1`
(110706683661959) animates only the torso and the right arm: its head, left arm and both legs stay at rest, so the hold
would be a straight-legged body with a dead arm. It passed the strict check only because those parts never move; I had
offered it without checking that. A scan of both clip banks (whole-body clips only, a right straight held at reach, forearm
depth, heels) found no clean clip: the nearest is `punch3` (112178845159048, held 13 frames, forearms clear, but a heel
0.25 in front of the knee). Not keyed; back to the owner.

**Option B, build 4 (DashM1 with a re-keyed guard arm), failed the independent review: restart (2026-12-06).** Not keyed.
The guard arm was a typed overlay with its own timing (it dropped during the cocked hold, then swung again with the punch),
its end pose was set against the torso and on the leaning body lay flat along the back, frames 0 to 17 were frozen, and the
time map gave the punch no build-up and a dead stop (flowcheck STIFF; the source FLOWS). Rebuild route: import DashM1 in
Eclipse and retime its own keys (its keys at 10 and 15 are the coil and the contact), key the counter-pull inside the punch
on a layer, judge each edited pose from the film camera, foot lock and root travel in Eclipse, film exactly what is keyed.

### Counter-pull reference for the rebuild (written 2026-12-06, before keying)

The guard arm's pull is based on the owner's P1 "cross punch" (wesley, `X1SlPWUjW3k`, VFX Reference Library, the power-straight row), read from `study/combat/03-speed-and-hitbox/data/punch_refs/cross_side_30fps.jpg` and `cross_front_30fps.jpg`. What the sheets show:

- **Coil (0.13 to 0.40 s).** The torso turns away and the rear fist draws to the cheek. The off arm stays up in front of the face as a guard and does not drop.
- **Contact (0.43 to 0.50 s).** The rear arm whips out straight and level. At the same frame the off arm snaps back past the ribs, and its elbow ends behind the body line. Both arms move together, driven by the chest turn, so neither arm has timing of its own.
- **Hold (0.60 to 0.93 s).** In the side view the off arm is hidden behind the body. In the front view the off fist sits low at the hip. The head is tucked behind the punching shoulder.

How this maps onto Flashover's frames:

- The pull starts at the coil key (about 42) and peaks on the contact frame (47), on the same curve as the right arm.
- The arm swings past the hip, outside the thigh.
- It is judged in a screenshot from the film camera on the leaning body, not from numbers in torso space.

### Build 5 (keyed in Eclipse from DashM1's own import) failed the independent review: restart (2026-12-06)

Why it failed as a whole: DashM1's legs never step. Its dash is one leg tucked 1.4 studs up while the other hops, and its contact pose leans 42 to 70 degrees. The travel, the hold and the guard arm were added on top of that source frame, so the dash has no footwork and the hold reads as a statue.

How it was built:
- DashM1 was imported through FILE > Import to Rig and its own keys moved onto the beats.
- The root travelled 7.6 studs on the Master Control track.
- Foot lock from 42 (the front foot) and from 31 (the rear foot).
- A roll-settle about the arm line, head and shoulder life, and continuous Bezier easing.

What the reviewer found that is real:
- The dash has no steps (the right foot is off the floor from 0 to 46).
- The guard arm lies along the back on the leaning torso, and its big move lands a frame after contact, against P1.
- Frames 0 to 18, 101 to 119 and 143 to 176 are near-frozen.
- The fist meets about 2.6 studs up, against the chest's 3.0.
- The head stays down to the end.
- flowcheck rates it STIFF (the punch snaps from the hold and stops dead).
- The foot is past the knee at 39 to 46 (raised) and at 31 to 33 and 47 to 51 (near the floor).

What was MY pipeline's fault, not the animation's: `tools/fk.py` `still()` recentres the torso on every frame. The film and the npz the reviewer judged therefore showed no travel, and the planted feet appeared to skate. The bake does travel 8 studs, and both feet hold still from 62 to 176. Film travelling bodies from `eclipse.clip()` directly, not through `fk.still`.

Open decision for the owner before build 6: the reviewer's route (new keyed steps under DashM1's upper body) is two halves of different bodies, which the standing rule "one real body in motion, never halves of two poses" forbids. So the source itself must change (a real clip that steps into a punch), or DashM1's hop-dash must be accepted.

## Build 6 source search (2026-12-06, the owner picked "1: change source")

Punch: the toolbox clip "punch1" (114506863539612, 0.37 s) is the only clean stepping straight punch found. The body turns side-on
and the right fist goes straight out while the right foot lunges 1.49 studs. Strict check: heel 0.02, leg top 0.06, the fist inside
the body 0.25 only in its chamber (frames 0-8), flowcheck FLOWS, knees.py clean. Filmed with its travel (not fk.still): it reads
as one real body. Its guard arm stays up at the face, so the P1 counter-pull (guard snaps back past the ribs from 42, peak 47)
is still keyed in Eclipse on top.

Approach: no clean clip carries 12 studs in 15 frames (18-33) on real steps. Rejected: Running 133027959830755 (on its heel 63 %
of the time, heel 0.84), wd_RUn (heel 1.46), Dash 98797418926363 (leg top 0.96), Dash Forward 136261611954156 (heel 0.59),
"dash move" (heel 0.99), DashM1 (no stepping legs, build 5). The game's own kit dashes are on the redo list (made before 12-04).
The approach needs the owner's choice before keying.

Correction (same day, after the owner picked "A: shorter run-up"): punch1 does NOT step. Frame by frame neither foot leaves the
floor; the 1.49 was both feet sliding while the body spins 150 degrees (it starts with its back half-turned, yaw -65, and ends
side-on at 85). The scan measured feet against the torso. Re-scanned with a real lift-and-land test (foot up 0.2, lands 0.6
further forward) and a one-hand test over the toolbox, every pro bank in out/*.json and the game's own clips: nothing that
really steps into a one-hand forward reach passes the strict check (best are weapon swings, unequips, and the Boxer hook drafts
"now"/"new" with heel 0.56 and leg top 1.11). No run clip passes either (best walk_RUn heel 0.68). Build 6 waits on the owner.

## Build 6 plan: teleport and gut punch (proposal, 2026-12-06, waiting for the owner's agreement)

What changed and why. The owner first picked "A: shorter run-up", then, once no clip could step there cleanly, gave a new
reference: "theres a move from type soul with suzumebachi where they sorta tp and gut punch". The latest answer wins, so build 6
drops the run-up altogether. The attacker does not cross the gap on foot: they vanish and reappear already planted in front of the
target, and the blow lands in the stomach, not the chest. This removes the problem that sank builds 5 and 6, because a body that
appears planted needs no stepping clip at all. It keeps every beat the plan already has (GO 18, HIT 47, BOOM 101, RELEASE 119,
WIDE 143, END 176), so the target, the camera and the cue list carry on as before.

The reference, measured. Type Soul, the Suzumebachi Shikai showcase by Balboabtw (`PIiyWgQVqko`), its Z move from 26.4 s, read
frame by frame at the video's 30 fps. The user stands a few studs off for most of a second. Then, for about 0.2 s (six video
frames), the body is replaced by black horizontal speed streaks: the vanish. On the next frame the user is simply there, low and
close in front of the target, and one frame later a white spiky burst goes off at the target's stomach: the gut punch lands almost
the instant the body reappears, with no visible wind-up after the teleport. For about 0.3 s after that, thin white rings swirl
round both bodies while the fist stays buried. Then a second, larger white spike burst goes off and the target is launched,
landing by a wall about a quarter of a second later. The camera is far away and the video is 360p, so it shows the TIMING and the
EFFECTS clearly but not the body: the punching pose itself cannot be read from it. Everything about the body below is therefore my
reading of a gut punch in general (research, not the reference), and is marked as such.

How it maps onto Flashover, beat by beat (starting values, frames at 60 a second from the press). Frames 0 to 18 are unchanged:
the attacker's lit stance. At GO (18) the attacker begins to vanish. In the reference the vanish is a smear of black streaks, not a
fade; in our cutscene the body is hidden with the camera pipeline's existing `vanish` switch, and the streaks are a cue for the
effects pass (a library texture, never one I draw). The vanish lasts 12 frames (the reference's 0.2 s). Where the body is while
hidden does not matter, so the root simply moves from the start mark to the punch mark while hidden; nothing is seen travelling,
which is the flash step the owner already accepted as the one exception to "motion shown, never teleports" (2026-11-19). The
attacker reappears at about frame 41, already low, coiled, fist cocked at the hip, weight on the front foot, so the first frame we
see is a body caught mid-attack, not one getting ready. The fist drives forward and up into the stomach over the next 6 frames and
lands at HIT (47). That is longer than the reference's one frame because at 60 fps a 2-frame punch would not read in our camera;
it is still the shortest wind-up in the piece. From HIT to BOOM the fist stays buried (the reference's 0.3 s of swirling rings is
much shorter than our 54-frame hold; the hold length is an existing decision, so it stays, and the body keeps alive in it as the
plan already requires). At BOOM the second burst; at RELEASE the target is thrown, as before.

The punch itself (research and my design, for the owner to judge). A gut punch at close range is a short rising blow: the
attacker is bent forward with the knees deep, the front foot planted close to the target's feet, the rear heel up. The punching
fist starts at the hip, palm up, and travels forward and slightly upward into the stomach, with the elbow staying close to the
body and the arm ending bent, not straight (a straight arm would put the attacker too far away for a gut punch). The power comes
from the legs and hips rising into the blow: the body lifts a little as the fist lands, so the target is lifted, not just pushed.
The other arm stays up as a guard by the face through the coil and pulls back at contact (the P1 counter-pull already in this plan,
which stays). The head looks at the point of contact. The fist lands at about 2.3 studs above the floor (the target's stomach)
instead of the chest's 3.0. Knee in front, foot behind, both feet planted from the reappearing frame to RELEASE.

What it needs from the project. A real source clip for the body, which we do not have: no clip in the toolbox, the pro banks or
the game's own clips throws a clean one-hand gut punch (furnancehit is a two-hand overhead hammer with its legs locked together;
Punch2 107095354160034 is a chest-high straight; hammer_nimmy moves only its arms). The plan is to search the Roblox Creator Store
for body-blow or gut-punch animations during the Studio visit (search_asset, then insert, read and strict-check each with
act.check, knees.py and a frame print of the feet), and build from the best clean one in Eclipse: import, retime to the beats
above, foot lock, root travel while hidden, the counter-pull, and life in the hold. If the Store has nothing clean either, the body
must come from the owner (a clip id) or be keyed by hand in Eclipse against this plan, which goes against "a new body performance
starts from ONE real clip" and needs the owner's word.

Not in this piece. The black-streak vanish, the gut burst, the swirling rings and the second burst are effects work for the cue
pass after the bodies are agreed; they come from the VFX library or VFX Studio's textures. Sound is later still.

What I am unsure of. Whether the gut height should change the target's reaction (a stomach blow folds the target forward over the
fist rather than snapping the head back; the target's existing HeavyHitAnim source is a chest hit). Whether the attacker should
reappear at 41 (6 frames before the hit) or later. Which hand: the reference's hand cannot be read; the plan keeps the right.

Acceptance check. Watch the film at real speed from the game camera and from the side, with the travel left in. The attacker must
vanish at 18 and reappear at about 41 already low and coiled, with no frame of a standing pose in between; the fist must rise from
the hip into the stomach and land at 47 at about 2.3 studs; both feet must stay planted and still from 41 to 119 (no slide over
0.05 a frame), each knee in front of its foot; the guard arm must snap back at contact; the body must keep moving in the hold.
act.check, knees.py, smooth.py and flowcheck all clean, then the piece-reviewer's verdict.

Build 6 source, after the owner said "Yes, build it" (2026-12-06): the Creator Store search (search_asset: "gut punch animation",
"R6 combat animations keyframesequence", "R6 stomach punch" with the uppercut and fighting facets) returns models only (R15 punch
packs, morphs, statues), no R6 gut punch. Every bank on disk was already ruled out. The plan's fallback applies: the body needs a
clip id from the owner, or the owner's word to key it by hand in Eclipse. Nothing keyed; the place is unchanged.

### Build 6 body, as built (2026-12-06)

The owner sent the body reference: "the blue punch", Sorcerer Battlegrounds Yuji `YSf3yNcJFyA` at 20.2-22.2 s (filed in the VFX
Reference Library). Read frame by frame: a right-hand body blow, the attacker bent forward and low with the head down at the
target's chest, the fist in the stomach, the left arm low by the hip, legs wide; the fist lands quietly and the cyan flash fires about
0.3 s later. It is a video, not a clip, so the body is still ONE real clip carried onto the beats (tools/flashover_keys6.py):
Punch2 (107095354160034), whose front foot really lifts and lands about 1.3 forward while the torso whips 120 degrees into the
straight. Mirrored to the right hand. Carried with these choices, all in the script:
- Time map: the stance holds Punch2's coiled first frame to GO; hidden GO..42 (the vanish); 42..47 the whip and step at the clip's
  own speed, contact on 47; 47..101 the clip's press-through drawn out (source 8 to 8.4); then the arm carries through as the target
  leaves and the body settles still turned into the blow (source 12.3 at the end, not the clip's neutral stand).
- One whole-body change toward the reference, a third of the way (not the whole bent-over look): 8 degrees more forward lean about
  the planted front foot from the contact, growing to 10.4 through the hold so the weight keeps driving in (the hold is never a
  statue), and a constant 0.25 crouch. The fist lands at 2.30 above the floor (the stomach), pressing to 2.18 by the boom.
- Feet locked (the script's own lock, pinned point and heading, the leg aimed from the pin to the hip): both in the stance, the rear
  foot from the reappearing frame, the front foot from the contact. Checks on the carried poses: foot past the knee 0.00, planted
  slide 0.000, leg top from torso 0.08, hip slide at most 0.09.
- Head life on the hold (a nod on the carried head): drops onto the blow, flinches at the boom, comes up to watch the throw.
- Root travel on Eclipse's Master Control while hidden: 8.24 studs along -Z, so the fist (3.31 ahead of the root at contact)
  lands on the target's front at z 500.45.
Tried and dropped on the way: a 12-degree tilt with no crouch (the rear hip rose over 2 studs, so that foot could not reach the floor);
planting by swinging legs about the torso's right axis (it dragged the rear foot 1.4 sideways in the whip); following the clip back
to its neutral stand with the feet locked (the rear foot ended 0.27 in front of its hip).

### Builds 6 and 7 thrown away; the target built (2026-12-06)

Build 6 was keyed in Eclipse (project 199: every old Attacker key deleted, IK off, the carried Punch2 keys, Master Control travel of
8.24 along -Z keyed at frames 30 to 31 in LocalPose), baked (177 frames, 2.93 s) and saved. Read back, the fist landed at 2.30 above
the floor on z 500.45 and the feet were still, but flowcheck and smooth.py showed the whole body stopping dead on the contact frame,
and the stepping foot skidded 0.55 studs into its plant (the 0.25 crouch lowered the airborne foot onto the floor a frame early).
Why it failed as a whole: the time map stopped the body dead at the contact, and the crouch turned the clip's step into a skid.

Build 7 (`tools/flashover_keys7.py`) was rebuilt offline from the plan: the impact carries the body on for 6 frames, the lean speeds
up into the contact, and the stepping foot keeps the clip's own height until it lands. All offline checks were clean (knee 0.00,
slide 0.000, roughness 0.031). The piece-reviewer still said RESTART, and its reason is right. Punch2 is a chest-high straight: the
fist comes DOWN from head height (3.53 at frame 44) into the stomach, the body leans back during the whip, a visible wind-up shows
after the teleport, the front foot is in the air at reappearance (the plan wants both feet planted), and the hold from 54 to 101 is a
statue (0 to 2 changed pixels a frame). Why it failed as a whole: the source's path is the opposite of the plan's rising gut punch,
and no lean or crouch changes that. Not keyed.

The attacker therefore needs the plan's fallback: a clip id from the owner of a real rising body blow, or the owner's word to key
it by hand in Eclipse against this plan.

The target (`tools/flashover_target7.py`, offline, not keyed): the game's Stance to 46; HeavyHitAnim from 47 (knocked back 0.51 in
4 frames, its settle slowed through the sink-in) with both feet pinned and skidding back 0.4 with the knock, and a 0.2 buckle; the
game's own AirTumble from 119 after a 3-frame snap, with the root thrown 13 back and 4.2 up by 176 (the current rule's hand-off
point). Checks: knee 0.01, slide 0.000 outside the 4-frame skid, leg top 0.13, roughness 0.045. The fist sits 0.22 into the stomach
through the white. Faults inside the game's own kept clips, left as they are: Stance pushes the right fist 0.20 into the body, and
AirTumble puts the right arm 0.31 into the head.

### Target build 7 thrown away, build 8 built offline (2026-12-06)

The reviewer restarted target build 7. In one line, why it failed as a whole: it kept HeavyHitAnim's own root travel, so the body
left the fist (frames 48 to 74) and then drove 0.22 studs through it (101 to 119). Its sunk, rigid legs pushed their corners 0.32 into
the floor, the feet skidded although this plan keeps them still, and the throw used AirTumble instead of the pick above (the JoJo flight,
starting from the owner's `aerial backdash`). I had not read the thrown-body section before building.

Build 8 (`study/masterclass/tools/flashover_target8.py`, keys in `out/flashover/target8_keys.luau`) was rebuilt from the sources, not from
build 7:
- **Before the hit:** the owner's own idle "My New Fixed Idle" (114955251361563), timed so the hit lands on its first frame. Of every
  idle, that frame is the closest to the hit clip's first frame. The dummy idle tried first stood still (0.0004 studs a frame).
- **The hold (47 to 119):** HeavyHitAnim's acting with its torso travel taken out, so the torso stays where the contact puts it (drift
  0.000). The knock carries the idle's pose into the hit over 5 frames. The head and arms trail the torso by 2, 3 and 4 frames. Both feet
  stay on the hit clip's own spots, with the lowest corner on the floor. The arms turn out up to 13 degrees where the clip's forearms cut
  into the torso.
- **The throw (119 to 176):** the aerial backdash's leaned-back frames (6 to 12, 43 to 33 degrees back) as one held pose with a slow sway,
  entered over 8 frames, with the root thrown 13 back and 4.2 up. The legs trail in front, toward the attacker, as the pick describes.
  They read as "foot in front of the knee" to the standing-foot check, which does not apply to a body in the air.

**Stopped before review (2026-12-06, later the same day).** Two rules the owner gave today replace this piece's method:
- Eclipse is dropped and everything is created in Blender ("just use blender").
- New animation is our own, posed from a video reference using R6 principles. Downloaded clips are study material only ("rather than copying specific anims its better to just learn r6 principles so that we can make our own just from looking at a video").

Build 8 is three copied clips meant for Eclipse, so it was not sent for review. It stays only as a record of the measured problems:
- a carried hit keeps its own root travel unless that is taken out;
- the hit clip's pose differs from any idle by up to 1.6 studs;
- no clip on disk folds forward onto a gut blow: HeavyHitAnim, hurt_1 (9922603631) and every Hit1/Hit2/Hit3 tip back.

The beats, poses and acceptance checks above still stand. Both bodies (and the camera) are to be keyed by hand in Blender: the attacker from the blue punch (YSf3yNcJFyA) and the Type Soul teleport gut punch; the target folded a little onto the fist, held, then thrown in the JoJo flight (IB0EXAeJWms 107.8 to 109.3 s). They reach the game through the project's exporter.

### Attacker keyed by hand in Blender: stopped mid-build (2026-12-06, wrap-up before midnight)

`animations/hand/flashover_attacker.py` (punch_clip's method; saves `flashover_attacker.blend`, sheets in `animations/hand/out/`).
Blocked and splined, not yet reviewed:
- The stance runs 0 to 18, and the body is hidden 18 to 41. The feet switch at frame 30, which is hidden: that switch is all of the sole slide and twist the checks report.
- At 41 he reappears coiled with the fist at the hip. It drives up into the stomach and lands at 47 at 2.36 studs (the fastest frame is the contact, 0.96 studs a frame).
- The fist stays buried, within 0.1, through 119.
- After that the arm carries up, and he holds and watches the throw to 176.

Fixed on the way:
- The first split put the rear foot out of a leg's reach, so the leg lay flat and floated 0.95.
- The hip-tilt solver jumped between two answers on the wide stance, so the fist leapt 0.88 in single frames. The tilt now follows the previous frame.

Left to do, in order:
1. The rear foot lifts up to 0.19 in the follow-through (120 to 137) and 0.16 at the strike (44 to 46). Decide whether that heel lift is wanted, or bring the feet in.
2. The hold (51 to 121) and the last 38 frames keep the fist near-still by design. Check that the body's life (lean, head, off arm) reads on film.
3. Render the real-speed video (`-- video`). Run the piece-reviewer on it with the blue punch sheet (`%TEMP%\claude-yt\YSf3yNcJFyA\z\blue_body.jpg`) and this plan.
4. Key the target the same way: upright, folded a little onto the fist, held, then thrown in the JoJo flight.
5. Camera keyed in Blender, then the exporter.

Checks that do not apply to a cutscene clip: the game-camera visibility, and guard-pose ends.

## Attacker build 2 thrown away, build 3 keyed in Blender (2026-12-07)

Why build 2 failed as a whole (reviewer RESTART): it was typed pose sets with the legs solved frame by frame and clamped
handles on every key, so the body stopped dead at the contact, every hold was a statue, and the off arm went forward into
the belly instead of pulling back. Build 3 (`animations/hand/flashover_attacker.py`, tag A3) is keyed as an animator would
in Blender: key poses on bezier F-curves with Auto handles through the strike and the press (47 and 52), an additive NLA
"Life" layer on the torso and head through 52-119 and 128-176, and foot-control empties that the legs stand on (Copy
Transforms) and aim from (Damped Track to the torso's hip points). The punch stance puts the front foot at z 0.32 (just
behind its hip under the 18-23 degree lean) and the rear foot at (0.95, 1.0); the torso's height at each key is set so the
farther leg just reaches its hip. The fist rises from behind the hip at 41 and lands 2.40 up, 2.90 ahead at 47, then
carries on 0.25 into the press by 52. Quick checks: 0 sole errors over 0.03, no foot ahead of its leg top, no still of 6
frames, roughness 0.014. A first film went out with the Life strip placed at frame 0 (its keys played 52 frames early);
caught by a mute test before the reviewer finished, rebuilt with the strip at its own keys, and re-filmed.

**Build 3 thrown away (reviewer RESTART, 2026-12-07).** Why it failed as a whole: the poses were solved by script
(heights by bisection, feet snapped in a loop), never posed and judged from the film cameras. So the off arm still went
forward and then into the torso and thigh, the rear leg lay out at 50 degrees with the torso cutting into its top, and the
Auto handles on the contact looped the fist 0.6 over the stomach. Build 4 route: type every key's height and pose by hand,
render each key pose from both review cameras and judge it before filming; the off arm starts low by the hip (never a
guard) and keeps measured clearance outside the thigh; chest leads at 44, the arm lands at 47 on clamped handles and stays
within 0.1 through 119; the rear foot sits nearer (leg near the pros' range); the body lifts a little at contact; the legs
act (front toe pivot on the drive, the rear foot steps in on the recovery).

## The reference, restated by the owner (2026-12-07): Benimaru, `Ux5899n3pek`

After build 4 ("it looks super weird why is it wobbling and looking/aiming down") the owner: "remember that this is the
reference right https://www.youtube.com/watch?v=Ux5899n3pek". It is the full Benimaru vs Demon fight (Fire Force, 4K 60 fps);
the finisher is 2:13.5-2:18.5, the same Crimson Moon as `tTUEM9KdxfQ`. Read frame by frame at 10 fps
(`%TEMP%\claude-yt\Ux5899n3pek\hand.jpg`, `fin.jpg`): the arm comes in from the right STRAIGHT and LEVEL, the hand is driven
flat into the MIDDLE OF THE CHEST, and then everything HOLDS while the fire does the work (gold ring 2:14.1-2:14.8, blue second
ignition 2:14.9, white 2:15.9). Latest word wins over the blue punch: builds 1-4 aimed a rising/dug-down fist at the stomach,
and build 4's head nodded 55 degrees to the floor; the reference has neither. The attacker rebuild therefore drives a level
arm into the target's chest (about 3 studs up), the head and eyes on the target, the body still and set through the hold
(one slow weight settle, no sways). The target clip changes with it (struck at the chest, not folded over a gut blow).

**Attacker build 5 (2026-12-07), from Benimaru `Ux5899n3pek`.** Build 4 thrown away: it followed the wrong reference
(a dug-down fist at the stomach) and its sway layer and 55-degree head nod read as wobbling and looking at the floor.
Build 5: upright (lean 10 at the hit), the right shoulder drives and the arm lands LEVEL in the chest at 47 (3.08 up,
2.86 ahead), the off arm draws back to the hip with it, the eyes on the target's upper chest within 2 degrees sideways
through the hold. The hold has no sway layer: a shove when the gold ring opens (60) and a steady press to the boom (100,
lean 17, the hand 0.2 deeper), the boom jolts him back (104), the arm pushes through at 126, then lowers while the head
lifts to follow the throw. Heights typed by hand about 0.06 above the nearer leg's reach (the pros' leg-top gap).
Checks: no limb through another beyond 0.02, soles within 0.03, no still, rear leg top 0.26 into the hip over 35 frames.

**Attacker build 5 thrown away (reviewer RESTART).** Why it failed as a whole: its entry was still the gut punch's (the fist
cocked at the hip swinging up 1.2 studs in three frames into the chest; Benimaru's arm is level), and its feet and toe turns
put the thighs 0.15-0.25 inside each other on every frame (my overlap check had skipped the leg pair). Build 6: the arm is
level from the reappearance, drawn back with the shoulder (the torso turned away, the arm tucked) and driven straight in
by the turn and the reach; feet wider with small toe turns; every pair of parts checked on every frame, legs included.
Build 6 checks: the hand stays level (3.08-3.20 up) from 41 to 47 and drives 0.85 -> 2.86 ahead over frames 43-47 at about
0.6 studs a frame, landing at full speed (the contact key's arriving handle is Vector) and stopping in the chest. The feet
pivot with the hips (toe turn about 0.7 of the torso's turn), which cleared the thighs: leg against leg at most 0.04 on any
frame (0.12-0.26 in build 5). No limb through another beyond 0.02; soles within 0.03. The press 60-100 moves slowly (the
torso under 0.008 studs a frame from 65), kept as the reference's hold.

**Attacker build 6 thrown away (reviewer RESTART, 2026-12-07).** Why it failed as a whole: one pose table set every part on
the same frames, so the whole body started and stopped together (a 4-frame block snap at 44-48, the torso turning 65 degrees
in 4 frames, flowcheck STIFF), the chest could not throw the arm, the coiled arm lay across the jaw (0.06-0.10 into the head
at 41-46), and the press 64-100 was a statue (torso still share 0.39 against the pros' 0.13; the plan's "still and set" broke
the no-statue rule, and the rule wins). Build 7 route: every part keyed on ITS OWN frames. The torso winds on from the
reappearance (41-43, so the drive has a build-up), turns over 7 frames (43-50) and carries past the landing; the arm lags
the chest by about two frames and lands at 47; the off arm and the head land after it (48-52). Through the press the parts
take turns on staggered keys (torso, hand pushing 0.1 deeper, off arm clenching back, rear foot driving its toe round), so
something always moves at more than 0.5 studs a second and nothing sways. The film shows a floor and a stand-in target.

**Attacker build 7 thrown away (reviewer RESTART, 2026-12-07).** Why it failed as a whole: it was build 6's pose numbers
re-timed, not a rebuild from the plan, so it kept the coiled arm in the jaw (0.05-0.07, frames 41-47), a 60-degree torso turn
in 4 frames with the feet and head turning on the same frames, a torso still 56 % of the press, and legs 0.08 into each other.
Under the owner's planning-first rule (2026-12-07) no build 8 until the attacker plan is rewritten beat by beat, part by part,
with every check it must pass written down, and agreed by the owner.


## Attacker plan v2: written in full before build 8 (2026-12-07, for the owner's review)

Under the owner's planning-first rule ("focus 90% of our power on planning ... no cut corners") nothing more is keyed until this
plan is agreed. It replaces every earlier attacker section of this file. The target clip gets its own plan after this one,
because the target is placed and moved by what this plan decides.

### What the plan missed seven times, and how this plan closes each gap

Seven attacker builds were thrown away. Read together, the reviewer's verdicts point at five things the plan never said, not
at bad luck in the keying.

First, the arms were placed by their hands. Every build from 3 to 7 told the right arm "put the fist at this point in the
world" and let a helper turn the arm to reach it. That is the first mistake in the vault's own note on pro bodies
(`08 Animation/03 Authoring/How a Pro R6 Body Moves - Rebuilt From Downloads.md`, "Moving the hand and letting the body
follow"). Because the hand was fixed in the world, the arm swung against the chest instead of riding on it. It scooped up
from the hip in build 5. With a short reach it slid back into the jaw in builds 6 and 7. And the chest could never throw it,
because the chest and the arm were never joined. That note was on disk the whole time, with the measured median of 67 pro
strikes frame by frame, and none of the seven builds used it. This plan is built on it.

Second, the plan gave positions for the hand, not a motion for each part. It said where the fist lands and when, and left
the order in which the parts move to whatever the keys happened to do. So builds 6 and 7 moved as one block. This plan
writes the chain for every beat: which part starts, which part follows it and by how many frames, and which settles last.

Third, the plan never said which camera sees which beat. The shot list in this file (shot 2 close over his shoulder from
0.55 s, shot 3 a side view of both bodies as black shapes on white at the boom, shot 4 travelling with the target, shot 5
low behind him) decides what has to read and from where. Builds were judged from cameras that are not in the cutscene. This
plan designs each beat for the camera that shows it, and each acceptance check is made from that camera.

Fourth, the hold was designed against a rule instead of from the reference and from pro evidence. Build 6 pressed so slowly
it read as a statue, and build 7 added surges on top of the same numbers. This plan takes the hold from what the reference
does, what a pro finisher does (measured below), and the owner's taste for an alive hold, and says exactly how much moves.

Fifth, the rebuilds started from the failed files. Build 7 was build 6's numbers re-timed. This plan's starting values come
from the pro recipe and the reference. No number is carried over from builds 1 to 7.

### The method, decided (an override, stated once)

The checklist line "nothing typed as numbers" has failed every build, so it needs a ruling. Under the owner's
judgment-over-rules word, my ruling is this. A key pose written as joint turns and keyed onto Blender's F-curves is
keyframing, the same act as an animator typing a value into the channel box. What the art rule forbids is a body computed by
formula or streamed frame by frame, and nothing here does that. What actually failed was what the numbers described:
hand-placed arms, one shared timing, and no pro measurements behind them. So build 8 keys poses in Blender through a script.
The difference from builds 3 to 7 is how each pose is described.

- **Joint turns, part by part.** Every pose is the turn of each part at its own joint, in the conventions of
  `study/masterclass/tools/fk.py`:
  - the chest turns and leans at the hips;
  - each arm swings forward, out and round at its shoulder, relative to the chest;
  - the head turns and nods on the neck, relative to the chest.
- **No hand targets.** No arm is ever aimed at a point in the world. Where the hand ends up is a result of the joints.
- **Hand to Blender.** Each pose is turned into the joints' Transforms with `fk.world`, then `r6_rig.read_values`, and keyed
  with `key_values`. Jet Dash used this same route this week.
- **One curve per joint.** Each part's curve is its own continuous bezier through its own keys. Auto handles go where the
  motion runs through a key, Auto Clamped only at a real stop or turn, and a Vector arriving handle only on the hand's landing.
- **Number of keys.** About six keys a second per joint where the motion is changing (the vault's measure for rebuilding a
  pro performance), and fewer in the press.
- **The feet.** They are footprints (where each foot stands, how it is turned, when it lifts), and the legs follow through the
  existing foot rig (Copy Transforms plus Damped Track to the hips).
- **What scripts may do.** A script may only key these poses and read back what was keyed. It never makes a frame.

### What each camera sees (the shot list, matched to frames)

- **Frames 0 to 18, shot 1.** He is in his lit stance, seen from in front, beside the target. The whole body reads.
- **Frames 19 to 36, hidden.** He is gone in the vanish, and nothing of the body is seen.
- **Frames 37 to 101, shot 2.** The camera is "just over head height, a little behind his shoulder", and "fist and chest fill
  the frame": it holds still on the cocked fist, then creeps in slowly. From here the beat reads through:
  - his right shoulder and upper back;
  - the back and side of his head;
  - the whole right arm, the hand and the target's chest.

  The legs and the off arm are mostly out of frame. So the strike and the press must read through the shoulder, the arm and
  the head. Nothing may cross the line from the camera to the hand: his head must stay left of it and his shoulder under it.
- **Frames 101 to 119, shot 3.** Square-on from the side, further back, both bodies whole, black on white. Everything here
  is silhouette. The boom must read as a change of outline:
  - the level arm joining the two bodies;
  - the gap under the arm opening and closing;
  - his lean;
  - the off arm flung out.
- **Frames 119 to 143, shot 4.** The camera travels with the thrown target, so he is seen only at the start, from beside the
  target.
- **Frames 143 to 176, shot 5.** Low behind his side, in line with the throw: him whole in the follow-through, the target
  shrinking. The follow-through pose and the recovery read here, legs included.
- **After 176.** The game dips the screen to black before handing the camera back and swaps the bodies under the black
  (`UltimateController.luau`), so the last frame does not have to meet the idle exactly.

### Beat by beat

The timing stays as agreed: GO at 18, HIT at 47, BOOM at 101, RELEASE at 119, the wide at 143, END at 176, at 60 frames a
second. Below, "the pros" means the median of the 67 measured strikes in the vault note, laid out in `strike.py`'s `punch()`.
The numbers are starting values in the joint conventions above. For the chest turn, plus means the right shoulder comes
forward.

**The lit stance (0 to 18), seen in shot 1.**
- **Pose and start.** He holds the Inferno's own stance, its first frame exactly (`AnimClipsKitStyles` InfStance frame 0,
  read the way Jet Dash reads it), so the cutscene starts from the pose the player was in.
- **Frames 0 to 10, the fist lights.** He looks down at his right fist as it lights: the head nods about 8 degrees toward
  it, the chest turns about 4 degrees more toward the fist, and the fist lifts about 0.1 studs.
- **Frames 10 to 18, the loading.** He looks back up at the target and starts loading: the hips sink about 0.05, the chest
  turns about 8 degrees further away (the right shoulder going back), and the guard tightens.
- **Chain.** The head moves first in both halves; the chest follows two frames later and the arms three.
- **Legs.** If the stance itself puts the legs into each other (the reviewer measured 0.06 to 0.08 in builds 6 and 7, from
  my changed stance, not the game's), the build uses the game's stance numbers unchanged and only checks them.

**Hidden (19 to 36).**
- The body is not seen. The root moves from his start mark to the strike mark here (the timeline's DASH key).
- The body is keyed to the reappearing pose by frame 36, so the clip has nothing to catch up on.

**The reappearance and the throw (37 to 47), shot 2.** This is the change from every earlier build. He reappears ten frames
before the hit, not six. That is enough for the pros' build-up to be seen: they unwind slowly for about eight frames, then
fast for five. It also matches the shot list's "still for the cocked fist". The vanish still lasts the reference's 12 frames
from GO. He simply stays hidden a little less long, 18 frames instead of 22.

- **Frame 37, the reappearing pose.** He is already coiled and already beginning to unwind.
  - **Chest:** turned to -110 (between the pros' median wind-up of -103 and their outer quarter of -119, which the vault
    note gives for bigger moves), leaning forward 6, the hips 0.08 lower than the stance.
  - **Right arm:** level along the way the chest faces. That is forward about 85 from the chest, out about 35, turned round
    20 (the pros' 80, 37, 20 at the same moment). With the chest turned so far, that puts the hand out to his right, about
    3.3 studs up, a stud and a half wide of the target's chest. This is the reference's arm "coming in from the right". It
    points away from his head, so it cannot touch the jaw.
  - **Left arm:** up as a guard in front of the left side of his chest. It is forward about 60, so the hand is near the chin
    (the pros' other arm at this moment is about 55).
  - **Head:** turned about 70 degrees against the chest, so the face looks at the target's chest. This is the pros' rule:
    the head turns half as much as the chest, so the eyes stay near the target.
  - **Weight:** on the rear (right) foot. The rear heel is down; the front foot is planted under its hip.
- **Frames 37 to 42, the slow part.**
  - The chest unwinds from -110 to about -82. That is 28 degrees over 5 frames, slow enough to read as the cocked moment.
  - The arm stays fixed against the chest, rising toward 100 forward and closing toward 26 out, the pros' values.
  - The rear heel starts to lift at 39. The rear foot starts pivoting on its ball at 40, two frames ahead of the hips' fast
    part. The ground starts the turn, then the hips, then the chest, then the arm. This is how a cross is thrown (the kinetic
    chain, research). The vault note measures the legs turning with the body by about half, but not the order.
- **Frames 42 to 47, the fast part.**
  - The chest goes from -82 through about -50 at 44 and -20 at 46 to about +2 at 47. That is the pros' -76, -49, -21, +4,
    scaled to start from our deeper coil.
  - Its fastest frames are 44 to 45. The rear foot's fastest pivot is a frame earlier (43 to 44). The arm's fastest frame is
    46 to 47, so the hand arrives at full speed.
  - The lean goes from 6 to 14 over these frames, a little less than the pros' 16 because the reference stands tall.
  - The arm against the chest goes from 100 forward and 26 out to about 94 forward and 15 out at the hit (the pros' exact
    path). The hand's path is therefore an arc that sweeps in from his right and flattens straight into the chest. That is
    the reference's level arm, and also the pros' hand path, which is never a straight line (flowcheck wants a hand path at
    least 1.25 times the straight distance).
  - The left arm stays fixed against the chest (about 60 to 70 forward), so as the chest turns, the guard hand swings back
    past the ribs by itself. That is the counter-pull with no separate motion, which is how the pros do it (their other arm
    goes 40, 52, 60, 75, 77 against the chest through the strike).
  - The head turns against the chest from +70 to about +10, landing one frame after the hand. Its eyes stay on the chest of
    the target throughout.

**Contact (47 to 52).**
- **Where the hand lands.** The hand lands where the joints put it. Starting values put it about 3.3 studs up, near his
  centre line and about 2.8 studs ahead. The target's chest is placed there. The target is placed where the hand lands, not
  the other way round: the root marks in the timeline are free while he is hidden, so the attacker is never bent to reach a
  fixed spot. That bending is what pulled the arm out of line in the earlier builds.
- **The landing.** The hand stops dead, but the body does not. The chest carries on turning from +2 to about +12 by frame
  50, where the pros carry on to +15 at two frames after.
  - The arm is rigid and the hand is in the target's chest. So the shoulder coming forward 0.15 to 0.2 drives the hand that
    much deeper, and the target is pushed back by the same amount. The impact shows as the target giving way, not as the hand
    going into it.
  - The lean carries on from 14 to 16.
  - The head settles a frame after the chest; the guard hand a frame after the head.
  - Last, at 51 to 52, the rear foot finishes its pivot and its heel settles (still lifted, about 0.1).
- **Order of stopping.** Hand at 47, chest at 50, head at 51, guard and rear foot at 52. Nothing stops on the same frame as
  anything else.

**The press (52 to 101), shot 2 creeping in.**

*What the evidence says.*
- **The reference.** Benimaru's open hand is pressed flat into the chest. His arm and hand do not move for the whole of
  about 1.5 seconds while the fire works (`hand.jpg`, 2:14.0 to 2:15.4); everything that moves is effect.
- **A pro finisher.** The TSBG pro finisher (`Roblox_TSBG_Combat 1 finisher`, measured today) strikes and then holds every
  part dead still for a full second (frames 60 to 120, hands moving 0.07 studs a second).
- **The owner's taste.** From the jab test, the owner wants a hold that is alive, and "every part acts in every beat".

*My design.* A held strain. The hand stays in the chest, the arm stays straight and level, nothing sways. The body behind the
arm keeps driving in, so the shoulder, the back and the head (what shot 2 sees) are never frozen. It comes in two surges tied
to the fire, with a slow drive between.

- **First surge (53 to 60): the gold ring opens.**
  - He shoves. The lean goes from 16 to 19, the hips forward 0.1, the chest from +12 to +15.
  - The hand (and the target with it) goes 0.1 deeper.
  - The head nods into the push about 3 degrees, two frames after the chest.
  - The guard fist pulls tighter by about 5 degrees, a frame after the head.
- **The drive (60 to 88).**
  - The lean creeps from 19 to 21 and the hips sink 0.04.
  - The chest holds its turn within a degree, so the shoulder never slides off the arm's line.
  - Every frame some part visible from shot 2 moves at least 0.3 studs a second. Mostly that is the shoulder line and the
    head, which settles in small counter-moves to the chest, never back and forth on a rhythm (build 4's waves read as
    wobbling and stay banned).
- **Second surge (88 to 100): the blue second ignition building.**
  - This is the stronger push, and it accelerates. The lean goes from 21 to 24, the hips forward 0.12 and down 0.06.
  - The hand and target go 0.12 deeper.
  - The fastest frame is 99 to 100, so the boom lands at the peak of his push.
- **Totals.**
  - Over the whole press the hand goes about 0.3 studs deeper. The target gives way by exactly that much, which is a
    contract with the target plan.
  - The timeline's own drift (both roots sliding back together by 0.5 by BOOM) is separate. It moves the pair, not the
    contact.
- **The feet.** Planted throughout. The rear heel stays lifted, and the rear foot turns its toe in about 3 degrees more at
  each surge, so the legs show the drive too.

**The boom (101 to 112), shot 3: silhouettes from the side.** The blue ignition goes off in the target's chest and the blast
comes back up his arm. It is the one sudden thing in the hold.

- **101 to 104, the hit.**
  - The chest is shoved back: lean from 24 to about 12 in three frames, the turn from +15 back to +6 (the right shoulder
    knocked back), and the hips back 0.15.
  - The hand is blown out of the chest by about 0.25. In silhouette, a sliver of white opens between his hand and the
    target.
  - The head whips back about 10 degrees and lands two frames after the chest.
  - The guard arm is flung out, forward and up about 25 degrees, and lands three frames after the chest.
- **104 to 112, he resets.**
  - He drives back in: lean to 18, the turn to +12, the hand back in the chest by 110.
  - The head and the off arm return two and three frames behind.
- **From the side** the outline goes:
  - the level arm joining the bodies;
  - a white gap at the hand and the body rocked upright;
  - the arm joining again.

  Shot 3 shows exactly that change.
- **The feet.** Planted. The front heel may lift about 0.05 in the shove-back; the build checks it against the knee rule.

**The gather (112 to 119), still shot 3.**
- A short load before the release, so the release reads.
- The hips sink 0.05 and the chest winds back about 4 degrees (+12 to +8), with the hand held in the chest. The rear heel
  comes down onto the floor.
- It is slow at first and quickest at 117 to 118, leading straight into the release.

**The release and the follow-through (119 to 143), shots 4 and 5.**
- **The idea.** The follow-through the chest could not do at the hit, because the hand was pinned, happens now. The target
  is let go, and the turn that was held back is spent at once.
- **The chest.** From +8 to about +44 by 127. That is the pros' follow-through of +44 at seven frames after the hit, spent
  here instead.
- **The lean.** From 16 to 22.
- **The arm.** Fixed against the chest, it travels with it, so the hand sweeps on through where the chest was, about a stud
  forward and a little to his left. It rises about 10 degrees against the chest as the target is thrown up and away.
- **The rear foot.** It steps through with the throw, as the pros' rear foot does with their hit. It lifts at 120 (about 0.15
  up), swings in about 0.6 studs, and plants again at 130 under its hip, turned in. This is the only step in the clip, and
  it is the step that gives the follow-through its weight.
- **The guard arm.** Pulled back hard past the ribs as the chest turns. Again this comes from riding the chest, not from a
  separate swing.
- **The head.** Stays on the thrown target, lifting as it flies up and away, about 20 degrees by 140.
- **Order of stopping.** The chest peaks at 127. The hand peaks a frame later. The head keeps tracking the target until 143.

**The recovery (143 to 176), shot 5: him whole, from low behind his side.**
- **Coming down.** The chest comes back from +44 to about +22 by 160 (the pros' +22 at 18 frames after) and to +10 by 176.
  The lean goes from 22 to about 8.
- **The arms.** The punching arm comes down against the chest from about 95 to 45 forward. It eases out over the last 25
  frames so there is no dead tail. The guard arm drops to a low, loose guard.
- **The head.** Follows the target into the distance, then drops back to level.
- **The feet.** Stay where the step put them.
- **The end pose (176).** An upright "done" stance, not the fighting guard. The screen goes to black over it, and the game
  puts the idle back under the black.

### What must be kept

- **The beats:** GO 18, HIT 47, BOOM 101, RELEASE 119, the wide at 143, END 176. Effects, sound and the camera are cued to
  them.
- **The arm and the eyes:** the level arm coming in from his right; the hand flat in the middle of the chest through the
  press; eyes on the target.
- **No waves:** no sway or other repeating wobble.
- **The first frame:** exactly the Inferno stance.
- **The knee rule:** knee in front, foot behind, on every planted frame. The step at 119 to 130 is the only time a foot
  leaves the floor.

### What this needs from the project, all checked to exist

- The fk conventions and `fk.world`, `r6_rig.read_values` and `key_values`. The Jet Dash script already keys this way.
- The foot rig from build 6, which works.
- The Inferno stance from `AnimClipsKitStyles`.
- The review films from the cutscene's own shots. Their camera positions come from the shot list now. When the camera piece
  is keyed, its real cameras replace these.
- No Studio for this piece. The body is judged in Blender films from the three shot cameras plus a plain side view, and
  Studio comes only when the whole cutscene is played in the game.

### What I am unsure of (the questions, each with my recommendation)

1. **Reappearing at 37 instead of 41.** Ten frames before the hit instead of six. I recommend 37: it is the pros' build-up,
   and the shot list's "still for the cocked fist". The cost is that the body is hidden for 18 frames, not 22.
2. **The step-through at the release.** The pros step through at the hit. I recommend moving it to the release, where the
   held-back follow-through is spent. The other choice is no step at all, which keeps both feet planted to the end, but the
   follow-through then has nothing under it.
3. **Open hand or fist.** The reference presses an open palm, which an R6 arm cannot show. I recommend the effects show it
   (the flame shaped like a palm print, a cue for the effects pass), since the body cannot.
4. **Where the hand lands.** I recommend placing the target wherever the hand lands, about 3.3 up, rather than bending the
   attacker to a fixed point. The timeline's marks move with it.

### Acceptance checks (written before building; a value exactly on a limit counts as a fail)

**Chain and flow.**
- Measured frame by frame from the motion data, the order of first movement through the throw is: rear foot, then hips,
  then chest, then arm. The fastest frames go: rear foot 43 to 44, chest 44 to 45, arm 46 to 47, head 48, guard arm 49.
- No two parts peak on the same frame through the throw.
- flowcheck, with margins:
  - build-up 0.15 or more (the limit is 0.10);
  - torso turn 8 frames or more (the limit is 6);
  - parts peaking together 70% or less (the limit is 80);
  - no misses.
- smooth.py: "arm through the body: never", and no stops between poses on a visible frame.

**Contact.**
- Arm against head, arm against torso, leg against leg and arm against leg all stay under 0.02 on every visible frame. This
  is checked by box against box (the checker counts the leg pair too, and the head at its true size).
- The hand lands at frame 47, 3.2 to 3.4 studs up, and stops within one frame.

**The press.**
- Every frame from 52 to 101 has a part visible from shot 2 moving at 0.3 studs a second or more.
- The hand moves 0.25 to 0.35 studs deeper in total, and is never pulled back except by the boom.
- No repeating back-and-forth motion.

**The boom.** The silhouette from the side opens a gap at the hand at 103 to 105 and closes it by 110.

**Legs.**
- knees.py passes with no foot further than 0.10 in front of the top of its leg. That leaves room under its 0.12.
- Planted soles slide under 0.02 a frame and sit within 0.02 of the floor.

**Against the pros (bodystats).** The torso turn range, the lean and the feet apart all sit inside the pros' middle range.
Still share and hand travel are judged against the TSBG finisher, not against strike clips, because this is a held finisher.

**By eye, from each shot camera at real speed.**
- In shot 2, the hand in the chest is never hidden by his head or shoulder.
- In shot 3, the boom reads as a change of outline.
- In shot 5, the follow-through and the step read as one move.

**The review.** Only after all of that, the piece-reviewer, given the films, the motion data, the reference and this
section.

**Attacker plan v2 checked and failed (2026-12-07 to 12-11).** Seven independent checkers (pro data, geometry, cameras, the
reference, project facts, the reviewer's checklist, the owner's taste) found 121 problems, 17 of them blockers; every finding
with its evidence is in `design/kits/flashover_attacker_plan_check.md`. Why it failed as a whole: its numbers were written
from the pros' table and from intent, never computed. Built with fk.world, its own poses put the coiled fist 2.46 studs behind
his back at 37 (not "out to his right", and out of shot 2), the hand at 47 1.4-1.8 studs right of his centre line and only
1.5 ahead (not 2.8), and the face 40 degrees off the target. The game aims his root at the target's root every frame
(UltimateController.luau:464), so the target cannot be moved sideways to meet the hand. The pros do not strike in the
foot-hips-chest-arm order the plan claimed (every part peaks within a frame of the hand; the arm swings about 35 degrees
against the chest in the last five frames and slides 0.3-0.5 forward). Plan v3 must be written from computed poses: every
key built with fk.world and checked (hand position, overlaps, eye line, feet) before a number goes into the prose.
