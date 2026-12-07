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

### 4.1 Uppercut (BrzUp)

**What's wrong now.** The 12-03 clip was typed and keyed by script. It is thrown away under the date rule. It
measures smooth (0.032), but nobody performed it.

**Intended result.**
- **Load.** It strikes at 0.18 s of server time, about 11 frames, played at the class's windup. In those frames the
  body drops: the knees bend about 20 degrees deeper than the stance, the right shoulder dips, the chest turns about 30
  degrees away from the target, and the right fist sinks to hip height.
- **Strike.** From frame 9 to 11 the legs drive up and the hip turns through. The fist rises in a short arc close to
  the body (an uppercut, not a swing), and reaches chin height in front of the target on the strike frame. The torso
  is now turned 30 degrees the other way and leaning back about 10 degrees.
- **Hold.** An alive hold of about 10 frames: the fist rises about 0.3 studs more and settles. The left hand stays in
  guard by the chin.
- **Recovery.** Over about 18 frames the heels come down and the weight drops back into the stance. The arm comes
  down last.

The feet stay planted, foot-locked in Eclipse, with the rear heel lifting at the drive.

**Reference.** T11 Boxing Zero (`qr-FfHXrIus`) for the uppercut's timing: a 6-frame wind-up, a 14-frame coil, a
2-frame strike and a 14-frame hold at 60 fps. Our startup is shorter than that, so its coil is compressed into our 11
frames. TSB Garou's uppercut (`55k1FFlAheI`, 0:23 to 0:28) for the body from the game camera. **Updated 2026-12-06 after your answers:** Garou's footage was unreadable
(a top-down camera, an all-black body). The beats come from Something Something Battlegrounds (`jURuDnqkyaM`,
10:11.8, sheet `study/refs/kit_moves/bruiser/uppercut_jURuDnqkyaM_611.8s.jpg`, its planted frames 0 to 4). The body
comes from the real clip "m1 (uppercut)" (133460444099385), carried onto our frames by `study/masterclass/tools/bruiser_keys.py`.
The Boxer string is not used.

**Effect.** The uppercut hit (`SkillFx.uppercutHit`, 11-15) and the swing trail (`SwingTrailFx`) are redone. Every
kit's uppercut uses them, so they are built once here, from ONE pro original: a vertical burst for the hit, and a short
rising arc for the swing. The launch trail (12-06) and the floor burst stay.

**Sound.** One heavy upward swing-and-hit sound, chosen in the Bruiser's sorting round.

**Unsure.** Whether a heavyweight uppercut should leave the floor at all. My reading of the acting sentence says no:
the target leaves the floor, he doesn't.

**Acceptance.**
- From behind, the fist is never hidden by the body at the strike.
- From the side, the fist path is a tight arc, not a circle.
- The strike frame is the fastest frame.
- The hold moves, but less than 0.4 studs.
- The roughness and knee checks pass.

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
