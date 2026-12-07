# The four new mobility moves: animation plan (2026-12-07, for the owner's review)

Asked for: "Yes, write it". That was the answer to "Shall I write the animation plan for those four moves next?",
after the ring-out rework was built (commits c634a8d, c46a207, 4f87ea7 on `combat-study`). This plan covers the
bodies of the four Q moves that the rework made new: the Inferno's **Jet Dash**, the Beast's **Claw Drag**, the
Dragon's forward **Wingbeat** and the Trickster's low **Roll**. Nothing here is built until you agree it.

**Timings rewritten the same day ("ok rewrite the anim plan timings to the new shapes").** Since this plan was first
written, each Q move got its own way of travelling (`design/kits/ringout_q_feel_plan_v1.md`, built in commit c075b92,
rules in `src/shared/Core/QShape.luau`):
- the Jet Dash builds;
- the Claw Drag bounds in three bites, then skids;
- the Wingbeat beats once, then glides along an arc;
- the Roll is a short dive that dodges hits.

Every frame number below now comes from those shapes and from what I measured in play, not from the old even runs.
Three beats changed in kind, not just in timing:
- The Jet Dash no longer ends in a skid. It now ends by running on, faster than it started.
- The Claw Drag's stride cycle became three bites placed on the shape's own frames, plus a separate loop for carrying
  someone.
- The Roll has about half the frames it had, and its tuck must cover the dodge window.

Questions 1 to 5 are still open. Question 6 is new.

Effects and sounds for these moves are not in this plan. The rework plan says effects follow "once a kit's moves are
agreed in play", and a sound is fitted to the frames of the clip it plays on, so both wait for these clips. Since
c075b92 the Q moves no longer play the Shift dash's lines, streaks, gust or sound. Until their own effects exist,
each shows only a dust puff at the feet as it sets off. The camera's view also widens with each move's own speed
(`FovPerSpeed`): a push-in as the Jet Dash builds, a bump on each of the Claw Drag's bites, a little on the Wingbeat,
nothing on the Roll. The clips below are timed so their beats land on those camera beats.

## 0. What I checked in the project before writing this, and what changed since the rework plan

**The rework plan is out of date on one point.** Its "Animation" paragraph (`ringout_rework_plan_v1.md`, line 177
on) says every animation is keyed in Eclipse. That was true when it was written. Since your universal rule of
2026-12-06, Eclipse is dropped. Every one of these clips is posed and keyed in Blender, on the R6 rig
`animations/hand/r6_rig.blend`, using Blender's own tools:
- f-curves with their handles shaped by hand;
- IK with foot locking for planted feet (Child Of / IK constraints on the rig);
- an NLA layer for the off-hand or the head, so it can be tuned alone;
- motion paths on the fists, the feet and the torso, to see the arcs;
- onion skin while posing;
- a curve cleanup pass at the end.

The clips reach the game through the project's exporter, `animations/export_hand_clips.py`. It evaluates every
frame of each action between `ht_start` and `ht_end` and writes the clip modules. A clip whose name starts with a
kit's prefix goes to that kit's own module. No Studio window is used to make any of them. I have added one line to the
rework plan pointing here.

**How the game plays these clips today, read from the code.**
- All four moves go through one function, `runT` in `SpecialController.luau`.
  - It calls `anim:PlaySwing(character, side, cfg.Startup)` on the press.
  - It waits out the startup.
  - Then it starts the run (`movement:Fly`) with the move's shape.
- The stand-in clip names are:
  - Jet Dash and Claw Drag: the side `"DashPunch"`, which plays each kit's own dash punch (`InfDash`, `BstDash`).
  - Wingbeat and Roll: the side `"KitT"`, which already maps to `DrgT` and `TrkT`. Those are the old upward wingbeat
    and the old backflip.
- `KIT_SWINGS` in `AnimController.luau` already reserves `<prefix>T` for every kit, so the new clips take those
  names: **`InfT`, `BstT`, `DrgT`, `TrkT`**.
  - The old `DrgT` and `TrkT` are thrown away. They were made before 12-04 and are on the redo list anyway.
  - `InfT` and `BstT` do not exist yet.
  - The two Q moves that still borrow the dash punch switch to `"KitT"` once their clips exist: a one-word change
    each.
- **A swing clip's strike frame is set by the startup.** `PlaySwing` plays a non-M1 clip at
  `min(strike / windup, 1)` of its speed. So if the clip's strike marker sits later than the startup, the body sets
  off after the run has already begun. If it sits earlier, the clip is slowed down.
  - For these moves the "strike" is not a hit. It is **the frame the body sets off**.
  - It must sit at the startup exactly, which is very short. The startups are unchanged by the shapes:
    - Jet Dash: 0.08 s (5 frames at 60 a second);
    - Claw Drag: 0.1 s (6 frames);
    - Wingbeat: 0.1 s (6 frames);
    - Roll: 0.05 s (3 frames).
- **The run now has a known length and a known rhythm.** The old runs were one even speed, so the only thing a clip
  could do was hold a travel pose for however long the run lasted. Now the flight asks `QShape.pace` every frame, so
  the speed at every frame of every run is known in advance. These are the times from the set-off frame, with the
  speeds at the shape's edges and the play-measured distances:

  | Move | Travel time | Frames | Speed over the run | Measured in play |
  |---|---|---|---|---|
  | Jet Dash | 0.42 s | 25 | 50 rising evenly to 140 | about 40 studs, leaves at about 79 |
  | Claw Drag | 0.39 s of bites + 0.27 s of skid | 23 + 16 | three bites of 148 easing to 30, then 30 to 0 | peaks 148, 129, 136; about 30 studs |
  | Wingbeat | 0.70 s | 42 | 90 easing to 25, rising 4 studs and back | rose 3.8, landed about 0.67 s, about 31 studs |
  | Roll | 0.22 s | 13 | 135 falling evenly to 10 | about 16 studs |

  So **the travel can be keyed to the shape frame by frame**: the Jet Dash's lean grows as it builds, each claw bite
  lands on the frame its surge starts, and the Wingbeat's float sits on the top of its arc. That is the biggest change
  from the first version of this plan, where the travel was one held pose.
- **When the run does not match its shape.** Three cases are left, and each needs a small code change (section 6):
  - A run cut short by a wall (`clip()`), or blocked, ends early. The clip must jump to its arrival.
  - The Claw Drag's shape clock stops while the Beast waits a step behind someone it is carrying. In play on
    2026-12-07, the Beast spent the whole carry like that, moving at about 28 studs a second with its clock stopped.
    So the bites cannot play during a carry. The carry needs its own loop.
  - The Wingbeat from the air never reaches a floor at its end. It falls instead. Measured from the top of a jump: it
    lifted 5 studs more, hung near the top for about 0.6 s, went 36 studs forward and then fell. That needs a falling
    ending as well as the landing one.

  Each flight already ends with a reason ("arrived", "blocked", "landed"), so the code knows which case it is in.
- **The body always faces the way it travels.** Every frame of a run, `MovementController` turns the body to face its
  path. Since c075b92 that includes steering: A and D turn the Jet Dash by up to 90 degrees a second (measured about
  35 degrees over one dash) and the Wingbeat by up to 45 a second.
  - Every clip is therefore made as a forward move, relative to the body. A turn comes from the code turning the
    whole body, not from the clip.
  - This matters most for the Roll. With no key held it goes straight back. Today that means the Trickster spins
    round and rolls forwards away from where they were facing. They do not roll backwards facing the enemy.
    Question 1 is about this.
- **The legs.** On the ground the game steps the legs itself for some swings (`LiveLegs`, the `STEPPING` list).
  - None of the Q clips is on that list, so their keyed legs should show for the whole move.
  - I could not confirm from the code alone what happens to the legs during a run at up to 148 studs a second. I will
    check it in the one Studio visit before trusting the keyed legs. If the game overrides them, that becomes a
    question for you, not something I work around.

**The kits' bodies these moves start from.** Each kit fights in one martial art (commit 4ca6e11,
`design/kits/pose_kit_styles.luau`). Every Q clip starts from the kit's stance and ends back in it.
- **Inferno, kickboxing:** "pressure". Its stance leans 10 degrees, turned 24, sunk 0.1.
- **Beast, Lethwei, bare-knuckle:** "crowd them". It now wears claws (`BeastClaws` on both arms). Its stance is the
  lowest in the game: lean 17, sunk 0.28. The claws session moved it to about 14 degrees with the feet staggered 0.4
  (Session Review "Beast claws, stance and claw string").
- **Dragon, Muay Thai:** "tall and heavy". It stands almost upright: lean 1, sunk only 0.02.
  - **The Dragon has no wing model.** Its wings exist only as feather effects in the ultimate (`DragonFx`, ASCEND).
  - So a "wingbeat" body has nothing on its back to beat. Question 2 is about this.
- **Trickster, Jeet Kune Do:** "hands low, hit on the way in". It stands side-on (turned 54 degrees) and slightly
  leaning back (-2).

## 1. The method, the same for all four

**References first, then my own keys.** This follows your latest word on how we make animations ("rather than copying
specific anims its better to just learn r6 principles so that we can make our own just from looking at a video").
1. Each move gets a video reference of that kind of movement. Your library comes first, then Roblox game footage
   (Deepwoken, GPO, Type Soul, the battlegrounds games), then real footage for how the movement works.
2. I read the reference beat by beat at 10+ frames a second and write its beats down.
3. I pose and key our own clip in Blender from those beats, following the vault's written R6 principles:
   - `08 Animation/03 Authoring`: "How a Pro R6 Body Moves", "Pro Motion Measured", "Combat Animation Craft",
     Roblox Animation Guides 2 and 4;
   - the measured ranges: roughness 0.03 to 0.06, and the body stats from `study/masterclass/tools/bodystats.py`.

   Downloaded clips are only measured for those principles, never copied. Nothing is based on the Boxer string.

**What is on file and what is still to find.** Which parts of each design come from where is said per move. In short:
- The beats below come from four sources:
  - your dash notes (the library's dash row and Guide 2's "Dash" paragraph, both your words from 2026-11-27);
  - how the real movements work (a sprinter's start, a parkour or judo roll, a bird's or a swimmer's downstroke);
  - the shapes' own speeds, which now fix where each beat falls;
  - my own invention where nothing covers it.
- The Roblox footage for each move is still to be found and read. That is step 1 of each build, before any key.
- If the footage disagrees with a beat written here, I follow the footage and say so in the report. If it disagrees
  with a shape's timing, the shape wins in the game, so I say so and ask.

**Every clip has the same five parts.** These are the start values that the code fixes, at 60 frames a second:
1. **Set-off (frames 0 to the startup).** The tell. Something moves on frame 1.
2. **The `strike` frame.** The body leaves. It sits exactly at the startup.
3. **Travel.** Keyed to the move's shape, frame for frame, from the strike to the end of the shape. It is not a held
   pose any more. Where the code can stop the shape's clock (the Claw Drag's carry), a living loop plays instead, so
   every part keeps moving. That follows "whole body moves as one" and "alive hold".
4. **Arrival.** The few frames where the body comes out of the travel: a run-on, a skid, a landing, the end of a roll.
   It starts at a `free` marker, so a run that ends early (a wall) can jump straight to it.
5. **Recovery.** Back into the kit's stance over the move's `Recovery` time (0.15 to 0.22 s, 9 to 13 frames). The
   weight visibly settles.

**Checked as motion before you see it.** For each clip, in order:
1. `gold/anim/knees.py` and `leg_timing.py`: knee in front, foot behind, no crossed feet, no feet through the floor.
2. Roughness inside 0.03 to 0.06. A set-off may spike, the whole clip may not.
3. `smooth.py`: no stops between poses.
4. The quick checks:
   - limbs through each other;
   - feet under the floor or sliding;
   - dead tails;
   - the R6 "possible pose" rule: one real body, never halves of two poses;
   - no turn of more than about 120 degrees between two keys, which matters for the Roll.
5. **New: the beats against the shape.** I plot the shape's speed (`QShape.pace`) under the clip's key frames and
   check that every push in the body sits on a rise in speed, and every float on a fall. A bite keyed two frames after
   its surge reads as the body being dragged by something invisible.
6. A real-speed film from behind at the game camera's height, and one from the side.
7. Then the `piece-reviewer` agent, one move per run, given the film, the reference and this plan, never my opinion.

A clip that fails is thrown away and rebuilt from this plan and the reference, with one line on why. Nothing is
patched beyond one tiny change.

**Order.**
- **The Jet Dash first, as the example.** I show it to you finished, in the game at real speed, before the other
  three. It is the plainest of the four (a dash), so it proves the new Blender route, the markers and the wiring on
  the easiest body.
- Then the Claw Drag, the Wingbeat and the Roll, without stopping, and one report at the end.
- Your rule asks for "one complete example first (animation, effects and sound together)" for a new kind of thing.
  Question 4 asks whether the example can be the body alone this time, since the effects remake for these moves has
  not been planned.

## 2. Inferno: Jet Dash (`InfT`)

**What is wrong now.** The Jet Dash plays the Inferno's dash punch (`InfDash`) as a stand-in.
- So the body throws a punch into the air at the start of a 40-stud jet that does not punch anyone the way a punch
  would. Its attack is a shove aside, not a hit along the path.
- The punch ends long before the jet does. For most of the 0.42 s the Inferno slides in whatever pose the punch
  reached, while the speed under it nearly triples.
- You can tell by watching any Jet Dash from the side: the arm extends, then nothing moves while the body speeds up.

**What the move is now.** From the rework plan: "Fire bursts from the hands behind the body and drives it the way the
keys point". From the Q-shape plan, agreed and built: it **builds**. It sets off at 50 studs a second, slower than a
Shift dash, and accelerates evenly to 140 over 0.42 s, about 40 studs. A and D steer it while it burns. It leaves the
body running at about 1.6 times running speed (measured 79 studs a second), "the one Q where you arrive faster than
you left". Every fighter within 4 studs of the path is shoved aside, harder the faster the jet is going.
- The body's job is to sell **being pushed from behind by its own hands, harder and harder**. It is not a run,
  because the legs are not what drives it.
- That is the difference from a plain dash. In your dash notes the legs push off. Here the hands fire and the legs
  are carried.

**The acting sentence (mine).** A kickboxer who throws both hands back like he is shoving off a wall behind him, and
is shot forward low with his guard tucked, the push still growing under him. He is pressure: he goes straight at you,
not around.

**Beat by beat (start values; the frames come from the shape, the poses are my invention built on your dash
notes).**
- **Set-off, frames 0 to 5 (0.08 s).**
  - Frame 1: the chest dips forward about 15 degrees and the knees sink about 0.15 studs. That is your "compressed
    before the leap, like a runner bracing for a sprint", but much shorter, because the startup is only 5 frames.
  - At the same time both arms sweep down and back past the hips, elbows nearly straight, palms opening backwards.
    That is the "fire bursts from the hands behind the body".
  - By frame 5 both hands are behind the hips at about hip height, about 1 stud behind the body. The chest is at
    about 30 degrees, less than in the first version: the jet sets off gently now, so the body should not already be
    at full lean.
  - The rear heel lifts on frame 3.
  - The head stays level and looks ahead the whole time. It is the one thing that does not dip, so the eyes read as
    aimed.
- **The strike frame, frame 5.** The body leaves at 50 studs a second. That is gentle. Nothing snaps: the set-off flows
  straight into the travel with the chest still going down.
- **Travel, frames 5 to 30 (the 0.42 s build), keyed to the build, not held.** The speed rises evenly: about 70 at
  frame 11, 95 at frame 17, 117 at frame 24 and 140 at frame 30. The body covers about 6 studs by frame 11, 14 by
  frame 17, 27 by frame 24 and 40 by frame 30. The pose builds with it:
  - The chest tips from about 30 degrees at frame 5 to about 55 by frame 24 and about 60 at frame 30. Your dash note:
    "the torso leans ~50 deg forward and LOW"; Guide 2: "torso tipped about 60 degrees". The last third is the most
    tipped, where the speed is highest.
  - The hands stay pushed out behind, arms straight and a little apart, like the exhaust of the push. They drift up
    to about the height of the small of the back as the chest goes down, so they stay level in the world. They spread
    a little wider as the speed builds, as if the burst grows.
  - The legs are **carried, not running**:
    - frames 5 to about 14: the rear foot is still trailing off the floor where it pushed. This is the one moment the
      legs did anything;
    - from about frame 14: the front leg out in front of the torso, knee bent about 60 degrees, foot just off the
      floor. Your note: "legs in front of the torso, not under it";
    - the rear leg trailing long behind, nearly straight, toes down, and straightening further as the speed grows.
  - The living part grows with the speed: the hands shiver about 1 degree at first and about 3 by frame 30, a few
    times a second, as if the burst is pushing harder. The trailing foot drifts about 0.1 studs up and down. The head
    stays fixed forward.
  - The camera pushes in over the same frames (`FovPerSpeed` 0.06), so the lean and the push-in should peak together
    at frame 30.
- **Frames 30 to 33.** The flight lasts 0.05 s longer than its shape, at the end speed. The travel pose carries on.
- **Arrival, `free` at frame 30, 12 frames.** **Changed: no skid.** The jet leaves you running at about 80 studs a
  second, so a skid would fight the movement. The arrival hands the body over to a run:
  - the hands swing forward through the sides, the lead hand up into the kickboxing guard first, the rear hand
    following two frames later;
  - the carried front leg reaches down and takes the first running stride, then the rear leg comes through for the
    second;
  - the chest rises from about 60 degrees to about 25, a sprinter's lean, not the stance's 10.
- **Recovery, 12 frames (0.2 s), frames 42 to 54.** The body is still running fast, so the recovery is the
  sprinter's lean easing to the running lean while the guard settles. The game's own run takes over at the end of the
  clip. How fast the 80 studs a second eases back to a run I will measure in the Studio visit and match the strides to
  it.

**In the air.** The same clip. The plan says the jet ignores gravity while it burns, then gravity takes over. So the
arrival's two strides land on nothing and read as the legs swinging under the body to catch. I think that is
acceptable for a flat push in the air. If you want a separate air version, that is question 3.

**Steering.** A and D turn the whole body (code), up to 90 degrees a second. The clip does not bank into the turn.
A bank would be a small code lean, like the dash's `DashLean`; that is my suggestion in section 9, not part of this
clip.

**Preserve.** The Inferno's kickboxing guard as the start and end pose, its 0.08 s startup, and the build from 50 to
140 over 0.42 s. Nothing in the move's numbers changes for the animation.

**Needs from the project.**
- The `free` marker and the early-end jump (section 6).
- `KIT_SWINGS` already names `InfT`. `play.Combust` switches from `"DashPunch"` to `"KitT"`.
- The fire effect from the hands is not in this plan. The body is posed so that effects can come out of the palms
  later: palms open and facing back.

**Reference.**
- On file:
  - the dash row of your library: `xMybWUghySg` side view at 5.5 to 6.9 s, `gLm-OO6AreY`, `d0PSbINz4Wg`, a small R6
    in Blender's viewport. These cover the low lean and the legs in front;
  - the Sonic boost run `lRAJ3kceuI4`, filed for its boost. It is now the closest on file to "arrive faster than you
    left", so I read its exit into the run first.
- To find: a Roblox move where a fighter is propelled by fire or blasts from the hands. TSB and Heroes Battlegrounds
  are the first places to look, then Type Soul.
- Real reference: a rocket or jet-pack push is not a human motion, so the "both hands shove back" beat is my
  invention. For the exit into the run: a sprinter coming out of the drive phase, real footage.

**Reference study, done before keying (2026-12-07).** What each reference showed, read from 15 fps sheets:
- `xMybWUghySg` side view, 5.2 to 7.2 s: a brace of about 2 frames, then a low lean of about 50 degrees with the front
  leg out in front and the rear leg trailing; the travel pose is held with a slight bob, not run; it ends by rising onto
  one leg. Confirms the carried legs and the low lean.
- `Dbm6SBghSTk` (Jinwoo's flight): the body near horizontal and the arms swept back along the body, close to it. The
  arms read as streamlined, not as a shove.
- `HOuCj7gQB-c` (Bakugo's "Explosive Speed", 13.6 to 16 s): his arms are behind him and the blasts from the palms drive
  him (the series' wiki says the same). The far shot shows him low over the ground, legs tucked under and trailing,
  arms out behind and a little apart. This is the closest real match to "pushed from behind by its own hands"; it is
  anime footage, so it shows the idea, not R6 joint values.
- No Roblox fire-propelled dash was found in a search; the beats stay my invention built on these three.
What changes in the beats from this: the hands go **behind and a little apart, elbows nearly straight, palms back**
(Bakugo), not swept tight along the body (Jinwoo), so the palms can carry fire later; the front knee is tucked a little
more under the chest than "out in front" in the frames before the arrival, like Bakugo's tuck, because it reads as
carried rather than striding.

**The rebuild after the owner's verdict on J3 (J5, 2026-12-07).** J3 and J4 grew one lean over the whole build, so
nothing visibly drove the body: it tipped and glided. J5's beats: a coil of 3 frames (the chest dips and squares up,
the hips sink about 0.17, both hands loaded forward and low); the blast on the set-off frame (the hands whip back past
the hips, the rear foot still pushing on the floor, the front knee driving up); the body thrown to a 67 degree tip by
frame 9, past its 55 degree flight pose, the hands reaching their furthest back a frame before the chest and the head
two frames after it; the flight held as one shape (hands back and apart like swept wings, the front knee tucked, the
rear leg trailing) with two thrusts as the speed builds, the second bigger (the hands give forward a little and shove
back in 2 frames, the chest surges a frame later, the rear leg kicks two frames later), and a small judder of the hands
all through; at the flight's end the jets cut, the hands swing down and forward and the legs scissor into a sprint
stride that matches the Sprint clip's own pose at frame 38, where the game fades into the run. A run cut short plays a
stop from 38: the lead foot lands on its stance spot, the chest rocks back past upright, and the body settles into the
stance.

**Unsure.**
- Whether hands-behind reads as "pushed by fire" before the effects exist. Without fire coming out of them, the hands
  may look like a "ninja run". I will judge that from the film.
- If it reads like a ninja run, the fallback is one hand back and the other in guard. I will show the pair if I
  cannot tell which is better.
- Whether the change of lean over the build is visible at real speed (25 frames), or whether only the start and end
  read. If only the ends read, the lean still has to be keyed smoothly between them, so nothing is lost.

**Acceptance check.** Watch three Jet Dashes at real speed from behind and the side: one on the floor forwards, one
aimed backwards with S, and one from the top of a jump. Watch a fourth with D held.
- The hands go back on the first frames, before the body moves.
- ~~The body sets off gently and visibly tips further forward as it speeds up. The most tipped frame is at the end of
  the build, not the start.~~ Overruled by the owner after the J3 film (2026-12-07): "animation lacks oomph, reads like a
  leaning slide". Now: the body is thrown into the flight on the set-off frames, past its flight pose, and settles back
  (vault, `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash": the early push past the travel pose
  reads as momentum, not a slide). It must never read as the Sprint (a 36-40 degree lean, fists forward) leaned further.
- The legs are carried, not running, until the arrival's strides.
- It leaves into a run, with the first stride landing on the floor and not sliding.
- With D held, the body turns with its path and the clip does not fight the turn.
- No frame shows the body still flying while the clip is already recovering, or the other way round.

## 3. Beast: Claw Drag (`BstT`)

**What is wrong now.** The Claw Drag plays the Beast's dash punch (`BstDash`). It is a punch thrown at the start of a
run whose whole point is that the **claws bite the floor and keep driving**, now in three bites you can feel.
- The punch is over before the second bite. The second and third surges happen with a still body.
- When the Beast catches someone and carries them, it slides along in a frozen end pose, pushing a fighter with
  nothing.
- You can tell from any Claw Drag that catches a bot: the Beast's arms are still while the bot travels in front of it.

**What the move is now.** From the rework plan: "The Beast lunges low the way the keys point, and the claws bite the
floor and keep driving the body forwards ... ending in a skid of a few studs." From the Q-shape plan, agreed and
built: **three surges**, one per claw bite.
- Each bite starts at 148 studs a second and eases off to 30 before the next, 0.13 s (about 8 frames) apart.
- Each bite covers about 9 studs. More than half of that comes in the bite's first third (3 frames). The rest is a
  float.
- After the third bite the speed bleeds from 30 to nothing over 0.27 s, about 4 studs. That is the skid.
- In all about 31 studs. In play the peaks measured 148, 129 and 136, and the drag about 30 studs.
- The first fighter it meets is raked and carried, then thrown. Since c075b92 the catch is kept a step ahead of the
  Beast at the Beast's own speed (measured: carried the whole drag, 51 studs with the throw).
- The camera bumps on each bite (`FovPerSpeed` 0.04).

**The acting sentence (mine).** An animal on all fours for three strides. The claws are its front feet. It is Lethwei,
"crowd them": it runs through you, not at you.

**Beat by beat (start values; the three bites' frames come from the shape, the all-fours body is my invention, the
low lunge is from your dash notes).**
- **Set-off, frames 0 to 6 (0.1 s).**
  - From the Beast's low stance, the body drops further: knees sink about 0.3 studs and the chest goes to about 45
    degrees.
  - The right arm reaches forward and down, so the claws are about 1.5 studs in front of the lead foot, near the
    floor. They touch the floor on frame 5, one frame before the first surge, so the push reads as caused by them.
  - The left arm draws back by the hip.
  - The rear heel is up from frame 2.
- **The strike frame, frame 6: bite 1 (right claws).** The first surge starts at 148. The body is pulled over the
  right claws.
  - Frames 6 to 9, the hard part of the bite: the right claws rake back along the floor under the chest. The legs
    drive behind, the knees well bent and in front of the feet. The chest stays at about 55 degrees, the head up and
    looking forward.
  - Frames 9 to 13, the float: the speed eases towards 30. The body sails, the right arm trails back off the floor,
    and the left arm swings forward to bite.
- **Frame 14: bite 2 (left claws).** The left claws touch on frame 13 and the second surge starts on frame 14. The
  same pattern, mirrored: rake back on frames 14 to 17, float on 17 to 21, the right arm reaching forward.
- **Frame 22: bite 3 (right claws).** The right claws touch on frame 21 and the third surge starts on frame 22. Rake
  back on 22 to 25, float on 25 to 29. This time the left arm comes forward low, ready to plant, not to bite.
- **Skid, `free` at frame 29, 16 frames to frame 45.**
  - Both claws plant together in front on frames 29 to 31, and the body skids on them and the lead foot for about 4
    studs. That is the rework plan's "ending in a skid".
  - The chest comes up from about 55 degrees to about 30, and the arms are dragged back to the Beast's hands-out
    guard.
  - The release throw (when there is a catch) happens here. The right arm finishes with a short outward rake, about
    30 degrees across the body, so the throw has a body motion under it.
- **Recovery, 13 frames (0.22 s), frames 45 to 58.** The Beast rises into its stance (lean about 14, feet staggered),
  and the claws settle by the face.

**The carry loop.** While the Beast is carrying someone, the code stops the shape's clock: it waits a step behind its
catch for the carry to show, and in play it spent the whole carry like that, moving at about 28 studs a second. The
three bites cannot play then: they would freeze with the body still moving. So the clip has one more section, a
**dragging loop** of 12 frames (0.2 s), played whenever the run waits behind its catch:
- the claws rake in turn, one hand every 6 frames, low along the floor, shorter strokes than a bite;
- the chest stays low at about 50 degrees;
- the legs take short driving steps.

At 28 studs a second each rake covers about 3 studs, so the claws do not slide along the floor faster than the body
moves. When the wait ends, the clip goes back to the bite it was in. After the carry, the skid and the throw follow
as above. The catch is carried by the server, so the arms do not need to hold anyone. The claws raking just under it
sell "raked and carried". I am not planning a separate grabbing pose: a grab pose that missed the body by a stud would
look worse than none. Question 6 asks whether you want the bites to play through a carry instead, which is a code
change to the carry, not to the clip.

**In the air.** A flat lunge. The bites rake air. It still reads as clawing at something, but there is no floor to
bite. Question 3 covers whether that is acceptable.

**Preserve.**
- The claws: the keyed hands must keep the knuckle face the claws are mounted on pointing the way the claws point.
  The claws session found which face is up; I follow its notes.
- The Beast's new stance as start and end.
- The shape: bites on frames 6, 14 and 22 and the skid from frame 29. If a reference suggests other spacing, the
  shape's numbers change with it (a config change), never the clip on its own.

**Needs from the project.**
- The `free` marker, the early-end jump, and the **carry loop** markers with the code that plays the loop while the
  run waits behind its catch (section 6).
- `play.BeastLeap` switches from `"DashPunch"` to `"KitT"`.
- The claws on the rig in Blender, to judge the hands. The claws session made them in Blender:
  `design/kits/out/export/beast_claws.glb`.

**Reference.**
- On file:
  - TSB Garou's dash that carries its victim, `55k1FFlAheI` at 0:04.5 to 0:07, with sheets in
    `study/refs/combat_games/sheets/`;
  - your dash row for the low lunge;
  - the claws session's R6 claw footage.
- To find: a Roblox move where a clawed or beast character runs on all fours or rakes the floor (Deepwoken's beast
  forms, Type Soul's Hollows, any battlegrounds Wolverine-like kit).
- Real reference: a big cat's gallop, for how each front-limb strike is a push followed by a float. That is the same
  rhythm as the surges. The all-fours idea is mine.

**Unsure.**
- Whether all fours reads as the Beast or as a different, silly creature in an R6 body. R6 arms are as long as its
  legs, which helps, but the torso is a box.
- If the film looks silly, the fallback is the low lunge from your dash notes with one claw dragging a groove beside
  the lead foot, the other claw striking down on each bite. That is closer to the words "claws bite the floor" and
  less of a creature.
- Whether 8 frames per bite is enough to read three separate bites at real speed. The camera bump helps. If they blur
  into one, the fix is in the shape (a longer `Every`), which I would ask you about, not in the clip.
- This is the move where I most expect to show you a pair and ask.

**Acceptance check.** Watch a Claw Drag at real speed from the side twice, once empty and once catching a bot.
- The claws reach the floor on the first frames.
- Empty: three bites you can count, each claw touching on the frame its push starts, the body floating between them.
- With a catch: the claws keep raking for the whole carry, with no frozen stretch, and do not slide faster than the
  body moves.
- The skid at the end has both claws and a foot planted, and they do not slide through the floor.
- The release rake lines up with the throw, within about 0.1 s.
- The claws are never inside the floor or the body.

## 4. Dragon: forward Wingbeat (`DrgT`)

**What is wrong now.** The Wingbeat plays the old `DrgT`. That is the upward beat of the move before the rework,
which launched the Dragon 92 studs up. Now the move throws the Dragon forwards and a little up, then glides.
- The old clip beats down to rise, so it points the wrong way.
- It is also on the redo list by date (made before 12-04).
- And the rework plan's own words: "a dragon running a dash with its wings still".

**What the move is now.** From the Q-shape plan, agreed and built: **one beat, then a glide**.
- The beat throws the Dragon forward at 90 studs a second and up along an arc to 4 studs high (you agreed 4 over the
  rework's 3).
- It then glides under a third of gravity for 0.7 s. The forward speed fades smoothly to 25, losing most of it
  early: half the distance is covered in the first 0.25 s.
- About 32 studs in all, along a long shallow arc. A and D steer it gently.
- From the floor, in play: it rose 3.8 studs and landed about 0.67 s after setting off, about 31 studs on.
- From the air it resets the fall. In play, pressed near the top of a jump, it lifted 5 studs more, hung near the
  top for about 0.6 s, went 36 studs forward and then fell.
- The gust shoves fighters in a short cone behind the take-off point. The server throws it at the end of the startup,
  as soon as it sees the body leave, between about frame 6 and frame 18.

**The open problem: there are no wings on the body.** The Dragon's wings are effects in its ultimate only. So "one
wingbeat" can be sold in one of two ways:
- **(a) The arms are the wings.** Both arms sweep from out to the sides, high and wide, down and back past the hips
  in one big beat. It is a swimmer's butterfly stroke or a bird's downstroke turned to push forward. The gust behind
  comes from where the arms finish.
  - It is the body alone, and it needs nothing new.
  - The risk: a Muay Thai fighter flapping his arms can look comic.
- **(b) The wings are effects and the body bears them.** The body does a shorter, heavier beat: the shoulders and
  back hunch forward as if huge wings are pulling, and the arms stay closer to the guard. The feather wings from the
  ultimate appear on the back for this one beat.
  - It reads more like a dragon.
  - But it depends on an effect that is not planned yet, so the body alone would look like a hunch-and-hop until the
    effect exists.

My suggestion is (a), shaped so that (b)'s wings could be added on top later without remaking the body. The arms beat
from high and wide, so feather wings attached at the shoulder blades would beat in step with them. That is question 2.
The glide makes (a) stronger than before: a long held swept-back shape now has 0.7 s to read, where the old even run
gave it 0.3.

**The acting sentence (mine, for (a)).** A tall, heavy fighter who opens his arms as wide as he can and pulls the air
down and behind him in one stroke. The beat throws him forward and up like a swimmer off the wall, and he hangs there
for a moment before he comes down.

**Beat by beat (start values for (a); the arc's frames come from the shape, butterfly and bird downstroke are real
reference, the poses are mine).**
- **Set-off, frames 0 to 6 (0.1 s).**
  - The arms rise out to the sides and up, to about 30 degrees above level, elbows soft, palms down.
  - The chest lifts and arches back about 10 degrees: the breath in before the stroke.
  - The knees bend about 0.15 studs.
  - This is the tell: the Dragon opens up, which no other kit does on its Q.
- **The strike frame, frame 6: the downstroke.** The arms sweep down and back from frame 6 to frame 12, the fastest
  part of the clip.
  - At the same time the chest pitches forward from the arch to about 30 degrees, and both legs push off the floor
    together. The body leaves at 90 forward and about 23 upward.
  - The arms finish behind the hips on frame 12, straight, palms facing back.
  - That is the moment the gust behind is thrown (frames 6 to 18 on the server), so the body motion and the shove
    happen together.
- **The rise, frames 12 to 20.** The body is still climbing and fast: about 73 studs a second forward at frame 12,
  58 at frame 18. The swept-back shape forms:
  - the chest settles to about 35 degrees;
  - the arms trailing behind and slightly out (a swept-back wing shape);
  - the legs together and trailing, the knees slightly bent;
  - the head up.
- **The float, frames 20 to 34.** The top of the arc is at frame 27 (4 studs), and the body is within half a stud of
  it from frame 20 to frame 34. The speed is down to about 41 at the top. This is where the move "hangs":
  - the arms drift slowly out and up again, about 15 degrees in all, as if getting ready for a second beat that never
    comes;
  - the chest eases from 35 degrees towards 25, so the body flattens as it slows;
  - the legs drift a little apart.
- **The descent, frames 34 to 46.** The body comes down the far side of the arc, at about 30 studs a second forward.
  The arms close in a little, the legs start to come under the body. On the floor the feet reach the ground at about
  frame 46 (measured 0.67 s after setting off).
- **Arrival on the floor, `free` at the landing, about 6 frames.**
  - The legs land one after the other, a heavy two-step landing rather than a skid. The Dragon is the "tall and heavy"
    kit, so it lands with weight, not with a slide.
  - The arms come in from the swept-back shape to the Muay Thai guard: high hands, elbows in.
- **Recovery, 12 frames (0.2 s), about frames 52 to 64.** The Dragon straightens to its nearly upright stance. The
  weight drops onto the lead leg and back once.

**In the air: a second ending.** From the air the same clip plays up to the descent, but there is no floor at its
end. The flight ends at frame 48 and the body falls. The two-step landing would land on nothing, so the clip needs a
**falling ending** too: from frame 46, the arms come in to the guard, the legs tuck slightly under the body, and the
game's own fall and landing take over. The code already knows whether the flight ended "landed" or not, so it picks
the ending (section 6). The air is the move's main use (getting back to the arena), so this ending matters more than
the floor's.

**Preserve.** The Dragon's tall Muay Thai stance as start and end. The gust's timing: it happens on the downstroke, so
the code's gust and the clip's strike frame must stay on the same frame. The arc: the float sits on frames 20 to 34
and the top on 27, from the shape's `Rise` 4 and `GravityShare` 0.33.

**Needs from the project.**
- The `free` marker, the early-end jump, and the **falling ending** with its marker (section 6).
- Nothing else for (a).
- (b) would need the feather effect from `DragonFx` shown on the back for this move: an effects-plan item, not built
  here.

**Reference.**
- On file: Heroes Battlegrounds Winged Assassin `uD8VGwMVEv8` (library line 124). I need to read it for how it shows
  wings on an R6 body.
- To find:
  - a Roblox wing-dash or wing-flap mobility move (TSB, Heroes Battlegrounds);
  - real slow-motion footage of a bird's take-off downstroke and a swimmer's butterfly start, for how the stroke
    drives forward;
  - real footage of a big bird gliding after one beat, for the float.

**Unsure.**
- Whether (a) looks comic.
- How big the stroke should be before it does. Following your "don't jump to extremes", I start at a stroke about
  two-thirds as wide as a full T and judge it at full speed.
- Whether a two-footed take-off from the floor looks right for a heavy kit, or whether a one-leg drive is better.

**Acceptance check.** Watch three Wingbeats at real speed from behind and the side: one from the floor, one from the
top of a jump, one after being launched.
- The arms open on the first frames.
- The downstroke is the fastest thing in the clip and lines up with the gust shoving a bot behind.
- The body visibly hangs at the top of the arc, with the arms still moving, and does not freeze.
- On the floor the landing has weight. From the air it ends in the falling pose, with no landing step in mid-air.
- Watching only the silhouette with no effects, it reads as "a beat of wings and a glide" and not as a swimmer or a
  flail.

## 5. Trickster: Roll (`TrkT`)

**What is wrong now.** The Roll plays the old `TrkT`, a backflip from the move before the rework. Now the move is a
short dive along the floor, with no real height. The firecrackers stay at the take-off point.
- A backflip has the body going over backwards and up. The run goes flat along the floor, so the body flips in place
  while sliding.
- You can tell from the side: the head goes back and up while the body moves along the floor.

**What the move is now.** From the Q-shape plan, agreed and built: **short, sharp and evasive**.
- It sets off at 135 studs a second and slows evenly to 10 over 0.22 s, about 16 studs (measured about 16).
- It is front-loaded: half the distance is covered in the first 0.07 s (4 frames), about 70 % by 0.11 s.
- It ends nearly stopped, in the ready stance, so the Trickster can punch straight out of it.
- **It dodges every hit** from 0.085 s after the press for 0.15 s, frames 5 to 14 of the clip (you picked the real
  dodge). The dodge is in the server code; I have not yet seen a punch miss it in play.
- The way the keys point; with no key held, straight back from the facing. Because the body always turns to face its
  run (section 0), "straight back" today means the Trickster spins round and rolls forwards away. That is question 1.

**The acting sentence (mine).** A Jeet Kune Do fighter who drops out of reach the way a parkour runner rolls: dive,
tuck over the shoulder, come up already in the side-on stance. It is quick and economical. It is evasion, not a show.

**Beat by beat (start values; the frames come from the shape and the dodge window, the shoulder roll is real
reference as parkour and judo roll it, the framing is mine).**
- **Set-off, frames 0 to 3 (0.05 s).** The shortest startup of the four. In 3 frames:
  - the Trickster drops the chest forward about 30 degrees;
  - the lead hand reaches down towards the floor in front;
  - the knees bend about 0.2 studs.

  This is also the beat where the firecrackers are left behind, so the hands leave the take-off point visibly.
- **The strike frame, frame 3: the dive.** The legs push off and the body goes forward low, the chest nearly level.
  This is the fast part: about 8 of the 16 studs go by frame 7.
- **Into the tuck, frames 5 to 7.** The lead hand meets the floor on frame 5, the first frame of the dodge. The body
  must already read as going down and away on that frame.
- **The tuck, frames 5 to 14: the whole dodge window.** The body is as small and low as it gets for exactly these
  frames, so what the player sees and what the server decides agree: the dodge looks like a dodge.
  - The roll goes **over one shoulder**, diagonally across the back from the lead shoulder to the opposite hip, as a
    parkour or judo forward roll does. It does not go straight over the head.
  - That is how real people roll on hard ground, and in an R6 body it also stops the head going through the floor.
  - The body tucks: knees to the chest, about 110 degrees at the knee; the chin tucked; the arms wrapped near the
    body.
  - The speed is falling fast through the tuck (about 97 at frame 7, 69 at frame 10, 40 at frame 13), so the roll
    visibly slows as it turns.
- **How much of a turn.** **Changed: half the frames there were.** The first version gave the roll 18 frames for one
  full turn. The shape gives it 13 frames of travel, 9 of them in the tuck. A full 360-degree roll in 9 frames is 40
  degrees a frame. With keys every 3 frames that is 120 degrees between keys, at the very limit of Guide 4's rule, and
  likely too fast to read.
  - So my start value is a **dive-and-tuck half roll**: the dive onto the lead shoulder, about 180 degrees of turn
    across the back on frames 5 to 13 (about 20 degrees a frame, keys every 3 frames at 60 degrees apart), and coming
    up sideways onto the feet rather than over the top.
  - This is what the first version already suspected many Roblox dodge rolls do. The Roblox references decide it
    before any key is set. If they show a full roll at this speed reading clearly, I key the full roll and say so.
- **Arrival, `free` at frame 13, to frame 16.** The Trickster comes up onto the feet out of the tuck as the speed
  drops to 10. One knee is still bent and the body is already turned side-on, in Jeet Kune Do's stance, hands low.
  The flight ends at frame 16 (plus its 3 extra frames at 10 studs a second): the body is all but stopped.
- **Recovery, 9 frames (0.15 s), frames 16 to 25.** The body rises the last 0.1 studs and the hands settle low. The
  head arrives last, looking back at where it came from.

**In the air.** A roll in mid-air is a tucked somersault. It reads, but differently. Question 3.

**Preserve.** The Trickster's side-on, hands-low stance as start and end. The firecrackers at the take-off point (the
code's, unchanged). The tuck covering frames 5 to 14, the dodge window.

**Needs from the project.**
- The `free` marker and the early-end jump for a clipped run.
- If you pick a true backwards roll (question 1), a small code change: `runT` would stop turning the body to face the
  run for this one move, and I would key a **backward** shoulder roll instead (the same roll reversed over the other
  shoulder). That is two keyed clips, forwards and backwards, chosen by whether a key is held.

**Reference.**
- On file: no roll in the library.
- To find:
  - Roblox rolls: Deepwoken's dodge roll is the obvious one, and Type Soul's and the battlegrounds games' roll
    dodges. I count the frames each takes and how much of a turn it shows;
  - real parkour and judo forward rolls at 10+ frames a second, for the over-the-shoulder path.

**Unsure.**
- Whether even a half roll reads in 9 frames, or blurs. If it blurs, the fallback is a dive and a sideways tuck with
  almost no turn, the body low and small, which still sells the dodge.
- Whether "an M1 straight out of it, no wait" holds. The clip ends in a ready stance, but the move's 0.15 s recovery
  is the game's rule, not the clip's. I will check it in the Studio visit and tell you what I see, not change it.

**Acceptance check.** Watch three Rolls at real speed from the side and from behind: one with W, one with no key,
one with A. Then roll through a bot's punch.
- The Trickster dives on frame 3 and covers most of the ground at once.
- The body is tucked and low for the whole dodge window, frames 5 to 14, and a punch thrown into it then misses.
- The roll goes over a shoulder, never through the floor or the head.
- It comes up side-on in stance as the body stops, within 0.15 s of the run ending.
- It never turns the wrong way round between two frames.
- The firecrackers are visibly left at the take-off point.

## 6. The code and tooling these clips need (no design in it; mine to do)

The shapes make this smaller than in the first version. The travel no longer waits for an unknown length, so most of
each clip simply plays at real speed. What is left is for the cases where the run does not follow its shape.

**In the exporter (`animations/export_hand_clips.py`).** More action properties beside the existing
`ht_strike_frame`, written into the clip under the names `gold/anim/to_game.py` already uses where they exist:
- `ht_free_frame` → `free`: where the arrival starts (all four);
- `ht_loop_start` and `ht_loop_end` → the Claw Drag's carry loop;
- `ht_fall_frame` → the Wingbeat's falling ending.

**In `AnimController` and `SpecialController`.** A `"KitT"` entry in `WAITS`, the table of moves with a pose to wait
in, used now only for the cases below:
- **The run ends early** (blocked, or cut short by a wall): the clip jumps to `free`, so the arrival and recovery
  start when the body actually stops.
- **The Claw Drag waits behind its catch** (the shape's clock stopped): the clip plays the carry loop; when the wait
  ends it goes back to the bite it left.
- **The Wingbeat ends without landing**: the clip plays from `fall` instead of from the landing.
- A short helper on the flight's end, beside the existing `DashLean` / `DropDashLean`, does all three. It reads the
  flight's end reason, which the flight already has.
- `play.Combust` and `play.BeastLeap` switch from `"DashPunch"` to `"KitT"`.

**Checks.** The four project checks (rojo build, `lune run test`, selene, stylua). The rule that decides which part
of the clip shows (playing, looped, ended early, falling) is pure enough to go in `Core/` with a spec, so it is
tested before Studio. A second spec ties the clips to the shapes: the frame numbers in this plan are computed from
`QShape` in the spec, so if a shape's numbers are tuned in play, the spec says which clip's beats are now off.

## 7. The steps, with Studio and no Studio marked

1. **No Studio.** For each move: find and read the references at 10+ frames a second, and write their beats down
   next to this plan's beats.
2. **No Studio.** The exporter markers and the wiring (section 6), with their specs and the four checks.
3. **No Studio.** Key the Jet Dash in Blender on `r6_rig.blend`, with the shape's speed curve drawn under the
   timeline. Run the motion checks, including the beats against the shape. Make a real-speed film from Blender's
   camera at the game camera's height, behind and side.
4. **Studio, one visit**, through `studio.ps1` (the game place, or the owner's open window if it is free to use):
   - export, upload and sync;
   - Play, with the kit equipped through `AbilityEquip` (not the `HT_Kit` attribute, which changes only the client);
   - film the Jet Dash's runs at real speed;
   - measure how its exit speed eases back to a run, for the arrival strides;
   - check what the game does to the legs during a run (section 0).

   The `piece-reviewer` runs on the film. I send you the Jet Dash and close the window.
5. **No Studio.** After your word on the example: key the Claw Drag, the Wingbeat and the Roll in turn. Each gets the
   motion checks and a Blender film, and is thrown away and rebuilt from the plan if it fails.
6. **Studio, one visit.** Upload and sync all three. Play, film each at real speed (the Claw Drag empty and with a
   catch, the Wingbeat from the floor and from the air, the Roll through a punch), and run the `piece-reviewer` once
   per move. Close the window.
7. Commit and push to `combat-study` along the way. Upload the finished clips without asking, per your rule for
   Haymaker. One report at the end: what was made, what was thrown away and why, and what the reviewer could not
   check.

## 8. Questions for you

**Answered 2026-12-07: "go with your suggestions, start the jet dash".** So:
1. The Roll with no key held rolls **backwards**, still facing the enemy: a second clip and a small code change.
2. The Wingbeat is **(a)**: the arms are the wings, body only, posed so feathers can be added later.
3. **One clip each** for the floor and the air. An air clip only for a move that looks wrong in the film. The
   Wingbeat keeps its falling ending.
4. **The Jet Dash example is the body alone**, with only the dust puff. Effects and sound for all four get their own
   plan after the bodies are seen in play.
5. **Both Claw Drag bodies are keyed quickly** (all fours, and the low lunge with a claw raking a groove) and shown as a
   pair in one film. The one picked is built.
6. **The carry gets the dragging loop.** The carry change only if the drag feels too even with someone in it.

The questions as they were asked:

1. **The Roll with no key held.** The game turns every run to face its path, so today "straight back" means the
   Trickster turns round and rolls forwards away from the enemy. Should it instead roll **backwards** while still
   facing the enemy? My suggestion is backwards: it is an escape that keeps the eyes on the threat, and it is
   what a Jeet Kune Do fighter would do. It costs a second clip and a small code change.
2. **The Wingbeat with no wings.** (a) The arms are the wings: a big butterfly-style stroke, body only, ready for
   feathers later. Or (b) a heavier hunch under effect wings, which needs the wing effect first. My suggestion: (a).
3. **The air versions.** One clip each for the floor and the air, accepting that a stride or a claw bite lands on
   nothing in the air? Or should any of them get a separate air clip? My suggestion: one clip each now, and an air
   clip only for a move that looks wrong in the film. The Wingbeat's falling ending (section 4) is not an extra clip,
   just a second end to the same one.
4. **The example.** Your rule asks for one complete example (animation, effects and sound together) before the rest
   of a new kind of thing. Can the Jet Dash example be the body alone, with only the dust puff, since the effects for
   these moves wait on the clips? My suggestion: yes, then effects and sound for all four get their own plan once
   you have seen the bodies in play.
5. **The Claw Drag on all fours.** All fours (my invention, the most beast-like) or the low lunge with one claw
   raking a groove (closer to the words "the claws bite the floor")? My suggestion: let me key both quickly and show
   you the pair in one film, then build the one you pick.
6. **New: the Claw Drag while carrying.** Today the Beast's three bites stop during a carry: the code waits behind
   the catch, and the server runs the catch about 13 studs ahead of the Beast. So the plan gives the carry its own
   dragging loop. The other way is to change the carry so the Beast keeps biting through it and the catch is shoved
   on each bite. That is a code change, not an animation one, and it needs a play test. My suggestion: the loop now,
   and the carry change only if the drag feels too even with someone in it.

## 9. My own suggestions beyond the brief

- **The Jet Dash's palms and the Wingbeat's arm ends are posed as the places effects come from.** Palms open and facing
  back, arms finishing behind the hips. When the effects plan comes, the fire and the gust can be attached without
  re-posing the bodies.
- **Each clip's set-off is its kit's tell.** Each kit's Q should be recognisable from its first frames alone, before
  any effect:
  - the Inferno's hands go back;
  - the Beast's claws go down;
  - the Dragon opens up;
  - the Trickster dips.

  I will put the four set-offs side by side in one sheet and check that no two look alike.
- **The beats line up with the camera.** The view already pushes in with the Jet Dash's build and bumps on each claw
  bite. Keying the body's biggest moments on the same frames makes the move feel like one thing. The check is in
  section 1, step 5.
- **A bank into the Jet Dash's turns.** When A or D steers the jet, the body could lean into the turn by a few
  degrees, set by the code from the turn rate, as the dash already leans (`DashLean`). It is code, not keys, so it
  does not change the clip. I would add it only after you have seen the jet steer in play.
