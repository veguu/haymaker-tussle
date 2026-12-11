# Kit moves redo: the plan (2026-12-06, for the owner's review)

Asked for: "Kit moves first", after the decision to redo every animation, effect and sound made before 12-04 except the
Boxer's M1 string (`design/triage-2026-12-06.md`). Nothing here is built until you agree the plan.

**AGREED 2026-12-06, with the owner's answers** (these override anything below that disagrees):
1. Review: "the second". The method here is agreed. The other kits are mine to plan. The owner sees each kit's
   finished example and its sound round.
2. Counter reference: "just find one from a roblox game, deepwoken gpo and type soul are good ones. and obviously all
   battlegrounds".
3. Charge reference: "i think deepwoken had something like that, called shoulder bash".
4. The Beast's moves are claws: "yeah".
5. **Not the Boxer string as a base:** "dont use the boxer string to base the new anims. im sure that the references in
   the fodler, or just roblox game references are far better. the boxer anims are good enough for now but ill probbaly
   imrpove them once everything else is up to par". So section 2's source list is now: (1) the references on file,
   (2) Roblox game references (Deepwoken, GPO, Type Soul, every battlegrounds game), (3) the studied clips. The Boxer
   string is never a source.

Read before writing: the two kit blueprints (`elemental_kits_blueprint_v1.md`, `elemental_redo_blueprint_v2.md`), the
move numbers in `Config/CombatConfig.luau` and `Config/Abilities.luau`, the vault's `56 Field Notes/Session Review -
Beast claws, stance and claw string (2026-12-06).md` (its checklist is followed below), `63 VFX Creation/VFX Reference
Library.md`, and the memories on Eclipse, typed poses, whole-body motion and one reference at a time.

## 1. What "kit moves" covers

Every kit has the same six moves besides its M1 string. Four are shared moves played with the kit's own body: the
**uppercut** (Up), the **slam** out of a jump (Slam), the **counter** thrown from a block (Ctr) and the **dash punch**
(Dash). Two are the kit's own: its **R** attack and its **T** mobility move. Across the eight kits that is 48
animations:
- Boxer: BoxUppercut, BoxSlam, BoxHook (its counter), BoxDash, BoxGut (Gut Punch) and the Barrage loop.
  BoxCharged is not redone: the charged M1 is being removed (`design/no-charge-plan.md`; the owner, 2026-12-06: "also
  were removing charges so dw about that stuff").
- The seven elemental kits: their Up, Slam, Ctr, Dash, R and T.
- Not included: Inferno's InfUlt and InfUltHit. They are Flashover's bodies, which another session is re-staging.

Each move comes with its effects and its sound, redone by the same date rule. A move's animation, effect and sound are
built together, because a sound is fitted to the frames of the clip it plays on (memory "SFX: fit the move first"). An
effect is timed to the same frames. Where a move's effect was made on 12-04 or later (the Bruiser's Quake and Charge,
the dash shockwave, the floor bursts, the clash), it stays, and the new animation is built to fit under it.

## 2. The method, the same for every move

> **2026-12-07:** Eclipse was dropped on 12-06, so every clip is now keyed in Blender with its rig (f-curves, IK legs,
> motion paths, NLA layers). Moves are our own performances built from principles and measured pro data, not pro
> clips re-timed (your 12-06 word). And every move's key poses are checked against what R6 legs allow
> (`study/masterclass/tools/leg_room.py`) and what the game's live leg code does (`legs_in_game.py`) before any keying.
> Section 4.1 (plan v3) shows the method in full.

**Start from one real clip, never from typed poses.** Every move begins from ONE real animation that already does
the same kind of thing: an uppercut, a ground pound, a shoulder charge. Its poses are carried onto our beats with a
time map, its travel is scaled, and the result is keyed into Eclipse and edited there. That is the method that made the
approved Boxer punches and the Beast claws. Typing poses as numbers made Thunder Fall "super janky", and it made every
12-03 clip that is now being thrown away. Where no clip of that kind is on file, I say so and ask you for a reference
for that beat instead of acting it out in numbers.

**Where the clips come from, in this order:**
1. A reference you sent for that kind of move (the library's "Heavy punch ANIMATION" row; TSB Garou's combos
   `55k1FFlAheI` for the uppercut, the downslam and the dash-in; redcube for jumps and landings).
2. ~~The Boxer string~~ (struck by your answer 5, "dont use the boxer string to base the new anims"). Instead: footage
   of Roblox games (Deepwoken, GPO, Type Soul, any battlegrounds game) for the beats, and the real clips in your
   toolbox inventory (`study/toolbox_anims`, 254 clips) for the body: "m1 (uppercut)", "m1 (downslam)",
   "Downslam_Downslam", "DashM1" and the others found by name.
3. The 168 studied clips in `study/masterclass/out/clips.json`. They are mostly weapons, so they only help a fist move
   for its body and legs.

**Keyed in Eclipse, using its tools.** Bezier easing on every key, foot locking on planted feet, a layer for the
off-hand guard so it can be tuned alone, the onion skin while posing, and a cleanup pass. Every move follows the
"whole body moves as one" rule: in every beat every part does something, and watching is a body action too.

**Built to the game's real timing.** The server decides when a hit lands, so each clip's strike frame is fixed by the
code before any posing. Examples:
- The uppercut strikes at 0.18 s (`Uppercut.Windup`).
- The dash punch at 0.04 s after contact (`DashPunch.Windup`).
- The counter catches from 0.05 s and its swing must read as an instant answer.
- The Quake pounds at 0.4 s (`Quake.Startup`).
- The Charge runs 0.6 s at 75 studs/s after a 0.12 s startup.

Before each clip I write its beat list as frame numbers from these values. The clip is keyed to that list.

**Checked as motion, before you see it.** For each clip, in order:
1. `gold/anim/knees.py` and `leg_timing.py`.
2. Roughness inside the pros' 0.03 to 0.06. A strike frame may spike, but the whole clip may not.
3. `smooth.py` for stops between poses.
4. Then a real-speed film from the game camera and the side, with `gold/anim/reel.py` or the Beast's `film_push.py`.
5. Then the `piece-reviewer` agent, one move per run. It gets the film, the reference and this plan, never my opinion
   of the work.

A clip that fails is thrown away and rebuilt from the plan and the reference, with one line on why. Nothing is patched.

**Effects** are copied from a pro original and edited, never built from empty emitters (memory "VFX: edit originals").
They come from ONE reference each, and every effect is white-shockwave-safe (shockwaves stay white).

**Sounds** are one whole, dry sound per event. They are found by name, measured, and put to you as a blind sorting
round per kit (your `sort` lines) before any goes in. That round is the one point where I need your ears. Everything else
I judge myself and report once.

**Studio budget.** The plans, the time maps, the beat lists, the sound search and the measuring all happen without
Studio. Studio is needed for keying in Eclipse, uploading, and one play test per kit. Those are done in one visit per
kit, through the window helper, and the window is closed after.

**Parallel sessions.** Once you agree the plan and the first kit's example, the other kits can run in two or three
sessions at once, one kit each. Each kit's files are its own (`KitMoves/<Kit>Moves.luau`, its effects module, its
SoundBank entries), and one session owns the shared upload of ids, so nobody overwrites anyone.

## 3. The order

1. **The Bruiser first, as the complete example** (section 4). Two reasons. Its R and T effects are new and stay, so
   the example tests the hardest part, which is a new body under existing effects. And its string is kept, so its
   moves have a fixed body to match. You see one move finished (animation, effect and sound) before the rest of the kit.
2. Then the rest of the Bruiser, without stopping.
3. Then the other kits, two or three at once: Boxer, Inferno, Frost, Dragon, Trickster, Tempest, Beast. The Beast goes
   last so its moves can be built for the claws and the new stance. The Beast review says its other moves "were built
   for the old Lethwei stance".

Each kit's plan section is written in this same depth before that kit is built. It goes to you as one review per
kit, unless you say the method agreed here is enough and its routine choices are mine.

## 4. The Bruiser's six moves in full

**The body all six share.** The Bruiser is the heaviest class in the game: windup 1.3 and cooldown 1.25 times the
Brawler's, stagger 1.35. Its string, kept, is the Boxer's approved hook, right jab, hook and straight in the Bruiser's
own order and stance (12-05). So the starting pose of every move is that stance, and every move ends back in it.

The acting sentence (mine, to be checked against the string's film): a big man who commits his whole weight to
everything. His feet leave the floor only when something throws him. He is slow to start and impossible to stop once
going. Every move should read heavier than the same move on any other kit: deeper knee bends, a longer load, a shorter
and harder release, and a recovery where the weight visibly settles before he is upright again.

### 4.1 Uppercut (BrzUp): plan v3, rewritten 2026-12-07 before attempt 21

This section replaces the earlier 4.1. Where it differs from section 2, this section wins:
- Every key is made in Blender (Eclipse was dropped on 12-06).
- The body is our own performance, built from principles and measured pro data (your 12-06 word), not a pro clip re-timed.

#### Why it was rewritten

Two builds of this move were thrown away:
- Attempt 19, on the reviewer's RESTART.
- Attempt 20, stopped by me before it reached you.

Both failed for reasons that were already in the plan, not in the keying. So under the planning-first rule the plan is rewritten before any more keys. Below is what the old plan missed. Each point was checked in the code or measured.

1. **It asked for bent knees with planted feet.**
   - An R6 leg is one rigid 2-stud block.
   - If the body dips with both feet planted and both legs still in their hip sockets, the hips have to move forward. For a 0.2-stud dip that is about 0.7 studs forward, measured with the new `study/masterclass/tools/leg_room.py`.
   - Attempt 20 dipped 0.65 and moved the hips back 0.35. Its legs came 0.5 to 0.87 studs out of their sockets, and its right arm ran into the rear leg.
2. **It did not know the game re-poses every leg of every clip, live, each frame.**
   - `src/client/LiveLegs.luau:257` calls `Core/Legs.bend`.
   - That code keeps each foot where the clip put it, turns the leg to point straight ahead, and pushes the top of the leg at least 0.35 studs in front of its foot.
   - In attempt 20 it slid the front foot 0.6 studs during the load.
   - It also turned the rear foot's 41-degree pivot, which you asked for, back to 0 degrees. I measured this with `legs_in_game.py`, which now has a yaw column.
3. **It stopped the punch at chin height with nothing after it.** Both references carry the fist on up overhead.
   - It also did not know that a landed hit freezes the attacker's pose for 0.08 to 0.12 seconds, with a small shake.
   - The source is `AnimController:HitLanded`: `HitStopMin` 0.05 to `HitStopMax` 0.09, plus `UppercutHitStopExtra` 0.03.
   - So on every hit the contact frame is on screen for 5 to 7 frames. It is the frame players see most.
4. **It did not say when the clip can be cut short.**
   - The player may act again about 0.45 seconds after the press (`Core/Endlag`).
   - That is the windup, plus the 0.05 active window, plus the 0.22 recovery in `CombatConfig.Timing.Uppercut`.
   - In clip frames that is about frame 27 after a miss, and about frame 21 after a hit, because the freeze holds the clip back.
   - Any new swing then stops this clip within 2 frames (`SWING_FADE` 0.033).
   - So the follow-through has to read by frame 21. The recovery is seen only when the player waits.
5. **It gave poses but no order between the parts, and no tool for the fist's path.**
   - Attempt 19's fist path had a dog-leg.
   - Attempt 20's fist slowed down at frame 9, two frames before the hit.
6. **It asked for a real rise above the stance.** With the front foot planted and the legs whole, the hips cannot go above the stance at all. At the contact pose they sit 0.05 below it (measured). The rise has to come from climbing out of the dip.

**What it had right: the timing.**
- The Bruiser's uppercut lands 0.182 seconds after the press, which is frame 11 at 60 fps.
  - `CombatConfig.applyOverrides` sets `Uppercut.Windup` to 0.14, the value of `Timing.Uppercut.Startup`.
  - The Bruiser's `Windup` multiplier is 1.3, and 0.14 × 1.3 = 0.182.
- The clip plays at full speed because its strike frame matches the windup. `AnimController:PlaySwing` sets the speed to strike ÷ windup, capped at 1.
- The old plan quoted the un-overridden 0.18 s, but that came to the same frame.

#### What the game does with this move

**How it starts.**
- Space during a standing punch's startup turns that punch into the uppercut (`MoveController`, `run.uppercut`).
- The HUD's skill button throws it straight from the stance (`CombatController:ThrowUppercut`).
- So the clip starts either from the stance, or from the first few frames of a Bruiser punch blended into it over 2 frames.

**Other numbers from the code.**
- **Launch:** the target goes up more than away. `CombatConfig.Uppercut.Power` is 1, which gives a launch of about 67, times the Bruiser's `Launch` 1.15. The follow-through going overhead is the picture of that launch.
- **Range:** hits count out to 7 studs (`Punch.Range`), so the fist never actually touches a far target. Contact has to read as the fist driving up through the space in front of the chin, as it does in every Roblox battlegrounds game.
- **Cooldown:** 2.5 seconds. That makes it a big, rare move that can afford one bold, readable shape.

#### What the references and the research say

**The beats: Something Something Battlegrounds** (`jURuDnqkyaM`, 10:11.8, sheet `study/refs/kit_moves/bruiser/uppercut_jURuDnqkyaM_611.8s.jpg`, frames 0 to 4).
- The camera sits behind, like ours.
- The body turns its back a little toward the camera, and the right fist drops low and out to the right of the hips.
- The fist then comes up through the middle, with the arm going vertical.
- The target pops straight up.
- From frame 5 on, the player jumps after the target. That part is not ours.

**The body and the timing: the pros' two R6 clips.**
- "m1 (uppercut)" (133460444099385, 1.0 s) and its shorter twin (133421301201396, 0.8 s), measured frame by frame with `study/masterclass/tools/uppercut_study.py`.
- The twin's timing is almost exactly ours: a load from frame 0 to 11, the fist passing in front of the chin at about frame 14, overhead by 16, held until 26, then a recovery to 48. Scaled by 11 ÷ 14 it lands on our frames.
- **The load:**
  - The torso drops 0.6.
  - It turns about 50 degrees away from the target and leans about 44 degrees forward.
  - The fist hangs out to the side and behind the hip.
- **The strike:**
  - The fist travels 3.6 studs up in 4 to 5 frames: forward first, then up, then back over the shoulder.
  - That makes a J seen from the side.
  - It moves about 1 to 1.2 studs a frame at its fastest.
- **The finish:**
  - The torso keeps turning to 60 to 95 degrees toward the target.
  - It leans back 9 to 16 degrees.
  - The fist stays overhead.
- **The pros' legs:**
  - They are fixed to the torso with no IK, so their feet slide up to 2.6 studs.
  - That is the flaw this plan will not copy.
  - It is also why their load can be so big.

**Timing check: T11 Boxing Zero** (`qr-FfHXrIus`). A short wind-up, a long coil, a 2-frame strike and a long hold. Ours is the compressed version.

**Research: how a real rear uppercut works** (standard boxing coaching).
- The weight drops by bending the knees forward over the toes. The rear shoulder dips. The hips turn a little away.
- Then the rear leg drives, the hips turn through toward the target, and the fist rises in a tight scoop close to the body.
- The rear heel comes up and the rear foot pivots on its ball. The lead leg straightens and braces.
- The off hand stays at the chin.
- The body ends up taller and turned, with the fist high.

**My invention**, fitted to R6 and to the Bruiser:
- The exact numbers below.
- The order in which the parts arrive.
- The alive hold.

#### What R6 legs allow, measured

I measured how the legs limit the load and the punch with `study/masterclass/tools/leg_room.py`, which is new and committed with this plan.

**How the tool works.** It takes a body pose (a dip, a turn, a forward lean and a sideways bank) and searches for the hip position that keeps both legs whole: each leg in its socket, each foot where the stance planted it. It then reports, for each leg:
- how far it would sink into the torso, or gap away from it;
- how far its top (the "knee") sits in front of its foot.

**The findings:**
- **The load.** The deepest load that keeps both feet planted and both legs whole has these limits:
  - It dips about 0.2.
  - It turns 15 degrees further away than the stance, so the chest faces 27 degrees away instead of 12.
  - It leans 15 degrees further forward, from 8 to 23 degrees.
  - It needs almost no sideways bank. A bank of 5 degrees or more pushes the rear leg up into the body, unless the hips also slide 0.6 to the left.
  - The hips must travel 0.7 forward and 0.25 to the right to get there.
  - From the side, the legs then lean forward like a skier's shins. That is the only way an R6 body shows bent knees.
- **The contact.** The hips come back up to 0.05 below the stance, turned 25 degrees toward the target (the chest faces 13 degrees past square), nearly upright. This needs:
  - the rear foot to slide 0.3 forward on its toe, with its heel 0.2 up;
  - the front heel to lift 0.08.
- **Without that slide** the front leg leaves its socket by 0.16 to 0.24. So your "rear foot slides forward a little at the drive" turns out to be what makes the punch possible, not only a nice touch.
- **The hips never rise above the stance** while the front foot is planted. The vault already recorded this at attempt 17, and v2 still promised a rise.

These numbers are targets to aim at while posing by eye, never keys. Nothing in this build is solved per frame. Attempt 18's lesson: a solver makes the body obey its constraint, not the reference.

#### How it is built (Blender, no Studio)

The live Blender scene from attempt 20 is thrown away. It is rebuilt from `bruiser_up20_setup.py` with these upgrades. Each one answers a failure above.

1. **A hip control.** The torso is posed from an empty at its hip line, not from its centre. Lean and turn then happen about the hips, as in `leg_room.py`. The pelvis's place is keyed on its own: dip, forward and side.
2. **Legs held in their sockets.** Each leg's top control is attached to its socket, carried by the hip control. The foot control plants the sole.
   - A readout on screen, refreshed every frame, shows per leg:
     - the sink or gap (the socket-to-sole distance minus 2);
     - how far the knee sits ahead of the foot (0.35 or more wanted);
     - whether the foot has slid.
   - A pose is not keyed until both legs read within 0.08.
3. **The fist's path as its own control.**
   - A fist-tip empty rides the end of the right arm.
   - Motion paths are drawn for the fist tip, the head and both hips, so a dog-leg or a stall is seen while posing.
   - The arm aims at a fist target (a Damped Track constraint). Its roll is a separate channel, so it can never spin within a frame.
4. **The off hand on its own NLA layer.**
   - The base layer is the guard that rides with the chest.
   - The layer above holds only the small counter-moves. Each can be tuned alone.
5. **Onion sheets.**
   - Blender 5 has no armature ghosting. So the film tool lays frames 6 to 15 over each other at about 35 percent from both cameras, and shows the spacing of the drive in one picture.
   - Motion paths do the same job while posing.
6. **Films that show the game.**
   - Every film and check is run on the clip with the game's live leg code applied (`legs_in_game.py <bake> BrzUp <out>`), so what I judge is what play shows.
   - If you choose "the uppercut keeps its own legs" (question 1), the film uses the keyed legs instead, and the game is changed to match.

#### The performance, beat by beat (60 fps, frames 0 to 44, contact on 11)

**How the numbers below are written.**
- All positions are in the character's root space: x to the right, y up, -z forward toward the target.
- The stance in these numbers:
  - right fist (the guard) at (1.37, 0.63, -1.64);
  - left fist at (-0.5, 0.56, -2.26);
  - head centre at (0.03, 1.25, -0.18);
  - rear (right) foot at (0.73, floor, 0.6);
  - front (left) foot at (-0.73, floor, -0.7);
  - chest turned 12 degrees away and leaned 8 degrees forward.
- A same-size target in front has its chin at about y 0.8 and its nose at about 1.1.
- Every number is a starting value. It is set by eye from the game camera and then checked against the acceptance list.

**The acting sentence.** A heavy man drops his weight forward over his knees, as if ducking under a jab. Then he drives the whole body up through the target's chin and keeps going, so the punch throws the man upward. He watches him go, and only then lets his own weight settle.

**Beat 0, frames 0 to 2: the entry.**
- Frame 0 is the stance exactly as the string's clips have it, so a throw from the skill button starts clean.
- When the uppercut comes out of a punch's startup, the game blends the last frames of that punch in over 2 frames. So nothing big happens before frame 2.
- These frames are the very start of the drop:
  - the hips 0.04 down and 0.1 forward;
  - the chest starting its turn away;
  - the right fist not yet moving.
- The hips lead everything that follows.

**Beat 1, frames 2 to 8: the load (0.1 seconds).**
- **The hips:**
  - They drop 0.2 below the stance and travel 0.7 forward and 0.25 to the right.
  - They start slowly and speed up in the middle, like weight falling.
  - They arrive softly: the last 2 frames move less than 0.03.
  - Their lowest point, and their turnaround, is frame 7.
- **The chest:**
  - It turns from 12 to 27 degrees away. The right shoulder goes back, and from the game camera the back turns a little toward us.
  - It leans from 8 to 23 degrees forward, about the hips.
  - It banks at most 3 degrees, right shoulder down. The legs do not allow more.
  - Its turnaround is frame 8, one frame after the hips. The chest follows the hips.
- **The head:**
  - It keeps its eyes on the target the whole time: it turns 15 degrees back against the chest's turn, and tilts up 10 degrees against the lean.
  - A fighter never looks at the floor in a load.
  - It drops about 0.45 with the body.
- **The right fist:**
  - It leaves the guard on frame 2, one frame after the hips start.
  - It drops in a curve down and back to the outside of the right hip, at about (1.8, -0.85, +0.3) on frame 8.
  - The arm swings about 30 degrees back past hanging, and about 20 degrees out to the side.
  - Measured: hanging straight down it would sit inside the right leg. So it must clear that leg by at least 0.15 studs on every frame.
  - The arm rolls so the knuckles face forward and down and the palm faces the body, ready to scoop. The roll is spread over the six frames, never more than 8 degrees in one frame.
  - The bottom of the scoop is a rounded U across frames 7 to 9. It is not a corner: the fist never drops below 0.15 studs a frame there.
- **The left glove:**
  - It stays in front of the face, between the chin and the target.
  - The chest's turn and lean would carry it away, so the left arm turns against them.
  - It tucks about 0.1 closer to the face.
- **The legs:**
  - Both feet stay flat and planted, with the rear heel down: the load sits on it.
  - Both legs stay whole, within 0.08 of their sockets.
  - Their tops come forward over the toes: the front leg's top about 1.2 in front of its foot, the rear leg's about 1.0.
  - Both are past the game's 0.35 and inside its knee limit, so the game's leg code leaves them alone.
- **From the game camera:** the body sinks forward and a little to the right, and the right fist drops out to the right of the hips, clearly apart from the body. The head stays up on the target. (SSB frames 1 and 2.)

**Beat 2, frames 8 to 11: the drive (0.05 seconds, the fastest part).**
- **The hips:**
  - They climb from 0.2 to 0.05 below the stance, 0.2 to the right and 0.2 back.
  - They turn 40 degrees toward the target.
  - The turn is the motor: the left hip swings back as the front leg braces, and the right hip drives forward over the sliding rear foot.
- **The chest:**
  - It turns from 27 degrees away to 13 degrees past square toward the target.
  - It straightens from 23 degrees forward to 2.
  - It drops its bank to zero.
- **The rear foot:**
  - Its heel comes up from frame 9.
  - The foot slides 0.3 forward on its toe by frame 11, turning on its ball by about 35 degrees (if you keep the pivot: question 1).
  - Its leg tilts forward with it, top 1.0 ahead.
- **The front leg:**
  - It braces nearly straight, its top 0.4 in front of its foot.
  - Its heel lifts 0.08 on frame 11. The toe never moves.
- **The right fist:**
  - It travels from the hip in a J: forward and low past the belly, then up into contact.
  - Its speed per frame rises from about 0.6 to 0.95 to 1.3 studs (36, 57 and 78 studs a second). It is fastest into the contact frame and never slows before it.
  - The arm slides about 0.3 forward along its own length over frames 9 to 11, for reach.
- **The head:** it rises with the body and stays level on the target, with a 5-degree nod into the punch on frame 11.
- **The left glove:** as the right fist rises, the left glove pulls 0.15 in toward the chin and a little down. This is the counter-move of the shoulders turning.

**Beat 3, frame 11: the contact pose, held 5 to 7 frames on every hit.** This frame must look like a finished punch when it is frozen.
- **The fist:** at (0.8, 1.0, -1.95), just under the target's chin. The arm points 40 to 45 degrees up and in, the right shoulder forward.
- **The chest:** turned 13 degrees past square toward the target and nearly upright.
- **The hips:** 0.05 below the stance.
- **The feet:** the rear heel up 0.2, with the rear foot 0.3 forward on its toe; the front heel up 0.08.
- **The left glove** at the chin, and **the head** level on the target.
- **From the game camera:** the whole fist shows to the right of the head, with at least 0.3 studs of clear screen between them. The arm is one clean diagonal.
- **From the side:** the rear toe, the hips and the fist line up in one long diagonal. That is the drive line.

**Beat 4, frames 11 to 15: the follow-through.**
- **The fist:** it keeps going up and a little back, over the shoulder, to overhead at about (1.1, 2.0, -1.15) by frame 15. That is about level with the top of his own head.
  - It slows down: about 0.55, 0.35, 0.2 and 0.12 studs per frame.
  - The arm goes from 45 degrees to nearly vertical.
  - It slides about 0.25 up along its length, so the fist clears the head. That is the R6 way of reaching.
- **The chest:** it turns 5 degrees further, to 18 degrees past square, and leans back 4 degrees.
- **The hips** stay put and **the rear heel** stays up.
- **The head** tips back 10 degrees to watch the target fly up, at the same moment the game launches them.
- This is the picture of the launch. It has to read by frame 15: after a hit, that is game frame 21, the earliest moment the player can act again.

**Beat 5, frames 15 to 22: the alive hold.**
- The fist drifts up about 0.12 and settles back about 0.1. That is under 0.25 in all, well inside the old 0.4 limit.
- The hips sink 0.03, and the chest's lean comes back 2 degrees.
- The head keeps watching up.
- Nothing stops: every part moves at least 0.01 studs a frame, and none more than 0.05.
- The rear heel starts down on frame 20.

**Beat 6, frames 21 to 38: the recovery.** His weight comes down and back first. His arm arrives last.
- **The hips** lead: they start home on frame 21 and are back over the stance by 33. The rear foot drags back home on its toe (0.3, frames 22 to 32) as its heel comes down, and the front heel is down by 26.
- **The chest:**
  - It starts on frame 23 and turns back from 18 degrees past square to the stance's 12 degrees away by 36.
  - It leans back to the stance's 8 degrees forward, with a 2-degree overshoot forward on 37 that settles.
- **The head** comes down to level by 30 and turns with the chest.
- **The right arm:**
  - It starts down on frame 22, slowly at first, forward and down in front of the body.
  - It is at head height by 27 (so a cut there does not snap a raised arm into the next punch), at guard height by 33, and in the guard on 38.
- **The left glove** stays at the chin throughout.

**Beat 7, frames 38 to 44: the settle.**
- The hips make a 0.02 dip and come back, as he breathes into the stance.
- The guard settles by 0.03.
- Frame 44 is the stance exactly, and frames 40 to 44 each move less than 0.03.

#### Part order and spacing

**Which part leads (drive and recovery):** the hips lead, then the chest, then the arm.

| Part | Leaves | Turns around | Arrives |
| --- | --- | --- | --- |
| Hips | 0 | 7 | 33 |
| Chest | 1 | 8 | 36 |
| Right fist | 2 | 8 to 9 (rounded) | Overhead 15, guard 38 |
| Head | Holds the target | — | 30 |

**Why this order matters.** A punch where everything turns around on the same frame reads as a puppet. One where the hips lead reads as a body.

**Curves:**
- Auto Clamped handles by default.
- On the fist's drive keys, handles are set so speed only ever rises into frame 11.
- No Auto handle on the hit key: in attempt 20 it made the fist overshoot and dip 2 studs.
- Each part is keyed on its own frames, not all parts on the same keys. This was attempt 19's lesson.
- One breakdown on frame 13 shapes the follow-through.

#### What must stay as it is

- The strike on frame 11.
- The stance on frames 0 and 44.
- The clip name `BrzUp` and its entry in `KitMoves/BruiserMoves.luau`, which is written by `gold/anim/to_game.py`, never by hand.
- The launch, the cooldown and the hit-stop numbers.

#### Effect and sound

Unchanged from v2. They are planned and built after the body passes:
- the uppercut hit and the rising swing arc, from ONE pro original;
- one heavy upward swing-and-hit sound, from the Bruiser's sorting round.

The hit-stop frame (11) is where the hit effect lands.

#### Unsure

- Whether 27 degrees of turn-away reads as a load from the game camera. The pros use about 50. It is checked on the first film against SSB frames 1 and 2.
- Whether the contact frame reads as an uppercut rather than a rising jab. An R6 arm cannot bend, so at contact it is a straight diagonal.
- How the 2-frame blend out of a punch's startup looks. That can only be judged in play.

#### Acceptance: what I check before you see it, and how

1. **Speed (`fspeed.py`).** The fist is fastest on the frame into contact (10 to 11), at 70 studs a second or more. Frames 8-9, 9-10 and 10-11 each go faster than the one before. The fist never slows between frames 2 and 11.
2. **Contact pose.** On frame 11, from the game camera, the fist shows whole, at least 0.3 studs clear of the head. The arm is 35 to 50 degrees above level, and the fist is within 0.25 of (0.8, 1.0, -1.95).
3. **Overhead.** By frame 15 the fist is at or above y 1.9 and in front of the head (z -0.9 or less).
4. **Fist path, from the side.** Frames 6 to 15 make one J with no dog-leg: its direction never turns more than 35 degrees from one frame to the next. The exception is the rounded bottom on frames 7 to 9, where the speed stays at 0.15 a frame or more.
5. **Hold (`smooth.py`).** Frames 15 to 22 move the fist less than 0.25 in all, and no part stops there.
6. **Legs.**
   - On every frame, each leg is within 0.08 of its socket (`bodystats` leg gap).
   - The front toe never slides more than 0.03.
   - The rear foot moves only on frames 9 to 11 (forward 0.3) and 22 to 32 (back home).
   - The feet's lowest corners are on the floor within 0.03 (`limbs.py`), and `knees.py` passes.
   - With the game's leg code applied (`legs_in_game.py`), no sole moves more than 0.05 and no leg top more than 0.08.
7. **No limb inside another.** Arm-in-leg depth is 0 on every frame, and no arm is inside the chest (`limbs.py`).
8. **The left glove** stays within 0.3 of its stance place, measured relative to the head, on every frame.
9. **Smoothness.**
   - Roughness is within the pros' 0.03 to 0.06 per peak (`rough.py`).
   - No kinks outside frames 9 to 11.
   - `bodystats` is inside the pros' ranges.
10. **The end.** Frame 44 matches the stance within 0.01, and frames 40 to 44 each move less than 0.03.
11. **Films.**
    - A real-speed film from the game camera and the side.
    - The onion sheet of frames 6 to 15.
    - A side-by-side with SSB frames 0 to 4 and with the pro twin at the matching times.
    - Then the piece goes to you, and to the piece-reviewer (with the film, the references and this plan) in the background.

#### Studio plan

- **No Studio:** the rig, the keys, every check, the films and the review.
- **Studio, one visit, through the window helper:**
  - The upload, if the exporter needs a window.
  - One play test against a dummy: thrown from the stance and from a punch's startup, both a hit and a miss, from the game camera.
  - If question 1 is answered (a), check that the rear foot's pivot shows in play.
  - Then the window is closed.

#### Questions for you

**Answered 2026-12-07.** All three recommended options, and "Build it":
- 1 (a): keep own legs. Done in `AnimController`'s `OWN_LEGS` (commit e2e51ce).
- 2 (a): chin, then overhead.
- 3 (a): mostly planted.

1. **The rear foot's pivot in play.** The game's live leg code turns every foot back to straight, so the pivot you picked shows as 0 degrees in play. Two options:
   - **(a) Recommended:** the uppercut keeps its own legs in play. Kicks already do this. It is a small change in `LiveLegs` and `to_game.py`, and only clips that ask for it are affected. The leg rig and `knees.py` now hold the knee rule themselves.
   - **(b)** Drop the pivot. The rear heel still lifts and the foot still slides.
2. **The contact frame.** It is frozen for 5 to 7 frames on every hit.
   - **(a) Recommended:** just under the target's chin with the arm at 45 degrees, then up to overhead in the follow-through. This is the real punch, and it shows the launch after.
   - **(b)** Already overhead at contact, as the pros time it.
3. **How much the feet may move.**
   - **(a) Recommended:** both feet planted, apart from the rear foot's forward slide and drag home. This gives a smaller wind-up (27 degrees away) and an upright finish.
   - **(b)** The feet move like the pros' (up to 0.4 each). This gives a bigger wind-up (about 45 degrees) and a 10-degree lean back at the finish.

#### My suggestions

- **Check moves with `leg_room.py` before keying.** Run every kit move's key poses through it before any keying, the way this plan was. It shows in seconds whether a pose needs the feet to move.
- **Use the new leg rig for kit skills.** If question 1 goes to (a), later kit skills built with this leg rig can use the same "keeps its own legs" flag. The game's leg code can stay as the safety net for older clips.

### 4.2 Slam (BrzSlam)

**What's wrong now.** The same: a 12-03 typed clip.

**Mechanics.** The slam is thrown from a jump. The server steers the dive and decides the landing strength: light,
medium or heavy by closing speed, with a heavy slam's centre breaking guards. So this clip is the dive pose and the
impact, not a jump.

**Intended result.**
- **At the click in the air.** Both fists come up above the head together, the back arching about 15 degrees, the knees
  tucking.
- **The dive.** The body folds forward over the fists as it falls: a held, tense pose that can last as long as the fall
  does. It must be a loop-safe hold, not a timed beat, because the fall's length varies.
- **The landing.** A double hammer-fist into the floor at the landing frame. The knees bend deep (about 60 degrees),
  one knee nearly to the floor, and the fists stop dead on the floor.
- **After.** A held crouch of about 12 frames, then a heavy rise over about 20 frames.

**Reference.** TSB Garou's downslam (`55k1FFlAheI`, 0:33 to 0:36) for the body, and redcube's landing for how the
weight arrives.

**Effect.** The slam's floor effects stay as they are: the floor bursts (12-05) and the Quake-style smoke the owner
picked. The slam's ground crack sound, ground_break, is redone.

**Sound.** One heavy floor slam, sized by the landing's strength (one sound at three volumes, not three layers).

**Unsure.**
- Whether the dive pose should differ by strength. I'd keep one pose and let the effect and sound carry the size.
- The landing frame comes from the server's landing, so the clip must be split into a dive part and a landing part,
  or held. I'll read how `AnimController` plays BrzSlam today before keying, and fit to that.

**Acceptance.** The fists reach the floor on the landing frame, without passing through it. The crouch looks like it
carries weight, not like a freeze.

### 4.3 Counter (BrzCtr)

**Mechanics.** Blocking, then M1 within the catch window. The attacker gets one short shove and 0.3 s of hitstun. The
clip plays from the guard.

**Intended result.**
- The guard opens with the left forearm knocking the incoming hit aside (about 4 frames, an outward sweep at face
  height).
- At the same moment the body turns in, and a short right body shot drives into the attacker's middle. It strikes
  within about 6 frames, because a counter must read as instant.
- A heavy shove follows through: the chest leans in about 15 degrees and the lead foot steps about 0.5 studs.
- Then a 10-frame hold and a settling recovery back into the guard (not the stance, because the counter came out of a
  block).

**Reference.** I don't have a counter or parry clip for fists on file. The studied "Parrying" clips are sword parries.
I'll use the Boxer's approved hook for the punch half, and ask you for a reference for the deflection half (section
5, question 2).

**Effect.** The clash and repel effects (12-05) stay. **Sound:** one block-and-hit "thock", in the sorting round.

**Acceptance.** The deflecting arm visibly meets the line of the incoming hit before the punch lands.

### 4.4 Dash punch (BrzDash)

**Mechanics.** The punch fires 0.04 s after contact during a dash, keeping about 10 studs/s of glide, and its launch
grows with dash speed.

**Intended result.**
- **During the dash.** The body is already leaning about 25 degrees forward, the right fist cocked at the shoulder,
  and the left arm out front as a ram. This is a pose held through the dash, so it reads before the punch.
- **At contact.** A 2-frame straight right with the whole bodyweight behind it: the shoulder rolls in and the rear foot
  drags.
- **After.** A 10-frame hold with the body still gliding, then the feet catch up and he plants. Heavy: the plant takes
  about 6 frames longer than a light kit's.

**Reference.** TSB Garou's dash-into-punch (`55k1FFlAheI`, 0:04.5 to 0:07). The P1 cross punch from the library's
"Heavy punch ANIMATION" row supplies the straight itself.

**Effect.** The dash shockwave and after-images stay (12-05 and 12-06). The hit uses the Bruiser's M1 hit set (kept),
one notch larger.

**Sound.** The heavy hit from the M1 round, if one fits. Otherwise one new heavy punch.

**Acceptance.** The punch reads as the end of the dash, not a stop then a punch. Check that no frame has the body
upright between the dash pose and the strike.

### 4.5 R: Quake (BrzR)

**Mechanics.** Armored from the pound. The pound lands at 0.4 s (`Quake.Startup`), the ring spreads 16 studs in 0.4 s,
and the recovery is 0.4 s.

**Effect (kept, 12-05).** It was built from `jLa_4IxpUxc` alone, with the smoke you picked. The animation must land its
fists exactly where and when that effect starts.

**Intended result.**
- **Load (24 frames).** He rises onto his toes and both fists go up over the head, joined. The chest arches back and the
  head looks down at the floor ahead. That is the tell: the whole room should see it coming.
- **The pound (2 frames).** Both fists drive down to the floor in front of the feet. The knees drop into a deep
  squat, about 70 degrees.
- **After.** A 10-frame hold with the fists on the floor, the shoulders shaking once with the impact. Then he rises
  over the 0.4 s recovery, weight first, arms last.

**Reference.** TSB Garou's downslam for the body (the same clip as the slam, but standing). The Quake's own reference
video shows only the effect, not a body. The slam and the Quake would share a pose family but not a clip: the slam
lands from the air, the Quake from standing.

**Sound.** One ground-quake sound, in the sorting round. Your 12-06 mark on the current one ("good") puts it in that
round as one blind candidate among the others.

**Acceptance.**
- The fists touch the floor on the exact frame the ring starts (checked in play by frame capture).
- The rise is slower than the pound by at least 4 to 1.

### 4.6 T: Charge (BrzT)

**What's wrong now.** The current clip is a typed pose from 12-02 that was never remade.

**Mechanics.** A 0.12 s startup, then a 0.6 s run at 75 studs/s. It is armored for 0.75 s, carries the first fighter
it meets, and has a 0.26 s recovery.

**Effect (kept, 12-05/06).** It was built from `xMybWUghySg`: the wind lines and after-images. The dash shockwave
stays.

**Intended result.**
- **Startup (7 frames).** A drop into a sprinter's crouch: the right shoulder forward, the chin tucked, the left arm
  folding across the chest.
- **The run.** A LOOPING charge stride under the 0.6 s burst: the shoulder stays forward and low, with big heavy steps
  (the feet hit the floor hard, about 3 a second at this speed). The free arm pumps, the head stays down.
- **Carrying.** When it carries someone, the same stride, with the shoulder pushed further forward.
- **The end.** A 2-frame shove forward with both arms (the dump), then a 0.26 s skid to a stop, weight back.

This is two clips: the stride loop, and the dump-and-stop. That's how the current code plays a held move and its end.
I'll confirm in `AnimController` before keying.

**Reference.** I don't have an R6 shoulder-charge clip on file, so the run is the first beat I'd ask you to name a
reference for (question 3). Without one, I'd carry the sprint's legs from the game's own run, which is approved
movement, and only lower and turn the upper body.

**Sound.** One heavy charge whoosh plus the existing footsteps. Your 12-06 note on the current tackle sound ("a weird
extra sound after inital hit") goes into the search brief.

**Acceptance.**
- From behind, the shoulder leads for the whole run.
- The legs stride, never glide.
- The stop shows weight going back.

## 5. Questions for you

1. **Review per kit, or once?** Should each kit's moves come to you as a plan like section 4 before building? Or is
   this method enough, so the other kits are mine to plan and you see only each kit's finished example and its sound
   round? (The second is faster. Your earlier rule says designs wait for your review, so I'm asking.)
2. **Counter reference.** Do you have a fight clip (R6 or anime) where a fighter knocks a punch aside with one arm
   and hits back with the other in the same motion? Nothing on file shows that with fists.
3. **Shoulder charge reference.** Any game you like whose shoulder charge or tackle run you'd want the Bruiser's to
   look like?
4. **The Beast's moves.** Should they be designed for the claws (slashes with momentum, like its string), or as punches?
   I'd say claws, to match the string.

## 6. My suggestions

- Do the shared uppercut hit and swing trail ONCE in the Bruiser's pass, since every kit's uppercut uses them. Then each
  kit adds only a colour detail to them, the way the dash shockwave stays white and kits add their own sparks.
- One sound round per kit, not one per move: about six sounds, five blind candidates each, one sitting.
- Keep the six-move list identical across kits in code, so a kit missing a clip still plays the Boxer's
  (today's fallback). The redo can then land kit by kit with no broken moves in between.

## 7. What this plan is based on, and what is invented

- **Research:** the game's real move numbers (read from the config today), the reference rows named in each move, and
  the Beast session review's checklist.
- **My invention, to be checked against references before keying:** the acting sentence, the frame counts inside
  each beat (starting values, not measured), and the poses' angles.
- **What I can't check here:** how any of it feels in your hands at real speed in a live server. Studio plays at about
  7 fps on this PC, so the final feel check is your play test.
