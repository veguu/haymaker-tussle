# The four new mobility moves: animation plan (2026-12-07, for the owner's review)

Asked for: "Yes, write it". That was the answer to "Shall I write the animation plan for those four moves next?",
after the ring-out rework was built (commits c634a8d, c46a207, 4f87ea7 on `combat-study`). This plan covers the
bodies of the four Q moves that the rework made new: the Inferno's **Jet Dash**, the Beast's **Claw Drag**, the
Dragon's forward **Wingbeat** and the Trickster's low **Roll**. Nothing here is built until you agree it.

Effects and sounds for these moves are not in this plan. The rework plan says effects follow "once a kit's moves are
agreed in play", and a sound is fitted to the frames of the clip it plays on, so both wait for these clips. Until
then every one of the four keeps the shared dash gust (`PropelGust`) as its stand-in effect.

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
- All four moves go through one function, `runT` in `SpecialController.luau`. It calls
  `anim:PlaySwing(character, side, cfg.Startup)`, waits out the startup, then starts the run (`movement:Fly`).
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
  - It must sit at the startup exactly, which is very short:
    - Jet Dash: 0.08 s (5 frames at 60 a second);
    - Claw Drag: 0.1 s (6 frames);
    - Wingbeat: 0.1 s (6 frames);
    - Roll: 0.05 s (3 frames).
- **The run has no fixed length.** The run is distance over speed:
  - Jet Dash: 28 / 95, about 0.30 s;
  - Claw Drag: 25 / 80, about 0.31 s;
  - Wingbeat: 28 / 90, about 0.31 s;
  - Roll: 22 / 70, about 0.31 s.

  The run is cut short when a wall is in the way (`clip()`). For the Claw Drag it can run up to 0.7 s longer, because
  it waits behind whoever it is carrying (`CARRY_WAIT`).
  - A clip of fixed length can therefore not match every run. It would recover while the body is still travelling,
    or still be travelling after it stopped.
  - The game already solves this for the dash punch, the slam and the counter. Those clips carry a `hold` frame (a
    pose to wait in) and a `free` frame. `AnimController` holds the pose until the move's end and then plays on from
    it (`HoldSwing`, `WAITS`).
  - **These four need the same thing:** a `hold` section that is the travel pose, held for exactly as long as the run
    lasts, and a recovery played from the run's end. That is a small code change (section 6). It is not an
    animation choice, so it is mine to make.
- **The body always faces the way it travels.** Every frame of a run, `MovementController` turns the body to face its
  path (`align.CFrame = CFrame.lookAt(Vector3.zero, along)`). So a Jet Dash aimed backwards with S turns the Inferno
  round and dashes forwards that way.
  - Every clip is therefore made as a forward move, relative to the body.
  - This matters most for the Roll. With no key held it goes straight back. Today that means the Trickster spins
    round and rolls forwards away from where they were facing. They do not roll backwards facing the enemy.
    Question 1 is about this.
- **The legs.** On the ground the game steps the legs itself for some swings (`LiveLegs`, the `STEPPING` list).
  - None of the Q clips is on that list, so their keyed legs should show for the whole move.
  - I could not confirm from the code alone what happens to the legs during a run at 70 to 95 studs a second. I will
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
- The beats below come from three sources:
  - your dash notes (the library's dash row and Guide 2's "Dash" paragraph, both your words from 2026-11-27);
  - how the real movements work (a sprinter's start, a parkour or judo roll, a bird's or a swimmer's downstroke);
  - my own invention where nothing covers it.
- The Roblox footage for each move is still to be found and read. That is step 1 of each build, before any key.
- If the footage disagrees with a beat written here, I follow the footage and say so in the report.

**Every clip has the same five parts.** These are the start values that the code fixes, at 60 frames a second:
1. **Set-off (frames 0 to the startup).** The tell. Something moves on frame 1.
2. **The `strike` frame.** The body leaves. It sits exactly at the startup.
3. **Travel.** The pose the body flies in. It runs from the strike to a `hold` frame, then waits there while the run
   lasts. The hold pose is not frozen: it is a living pose, so every part keeps moving a little. That follows "whole
   body moves as one" and "alive hold".
4. **Arrival.** The few frames where the body brakes: a skid, a plant, the end of a roll.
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
5. A real-speed film from behind at the game camera's height, and one from the side.
6. Then the `piece-reviewer` agent, one move per run, given the film, the reference and this plan, never my opinion.

A clip that fails is thrown away and rebuilt from this plan and the reference, with one line on why. Nothing is
patched beyond one tiny change.

**Order.**
- **The Jet Dash first, as the example.** I show it to you finished, in the game at real speed, before the other
  three. It is the plainest of the four (a dash), so it proves the new Blender route, the hold wiring and the
  exporter markers on the easiest body.
- Then the Claw Drag, the Wingbeat and the Roll, without stopping, and one report at the end.
- Your rule asks for "one complete example first (animation, effects and sound together)" for a new kind of thing.
  Question 4 asks whether the example can be the body alone this time, since the effects remake for these moves has
  not been planned.

## 2. Inferno: Jet Dash (`InfT`)

**What is wrong now.** The Jet Dash plays the Inferno's dash punch (`InfDash`) as a stand-in.
- So the body throws a punch into the air at the start of a 28-stud dash that does not punch anyone the way a punch
  would. Its attack is a shove aside, not a hit along the path.
- The punch ends long before the run does. For most of the dash the Inferno slides in whatever pose the punch reached.
- You can tell by watching any Jet Dash from the side: the arm extends, then nothing moves while the body glides.

**What the move is.** From the rework plan: "Fire bursts from the hands behind the body and drives it about 28 studs
the way the keys point, low and fast, at about 95 studs a second". On the floor it runs along the floor. In the air it
is a flat push with no height. Every fighter within about 4 studs of the path is shoved aside, "so the dash clears a
way rather than carrying anyone".
- The body's job is to sell **being pushed from behind by its own hands**. It is not a run, because the legs are not
  what drives it.
- That is the difference from a plain dash. In your dash notes the legs push off. Here the hands fire and the legs
  are carried.

**The acting sentence (mine).** A kickboxer who throws both hands back like he is shoving off a wall behind him, and
is shot forward low with his guard tucked. He is pressure: he goes straight at you, not around.

**Beat by beat (start values, my invention built on your dash notes).**
- **Set-off, frames 0 to 5 (0.08 s).**
  - Frame 1: the chest dips forward about 15 degrees and the knees sink about 0.15 studs. That is your "compressed
    before the leap, like a runner bracing for a sprint", but much shorter, because the startup is only 5 frames.
  - At the same time both arms sweep down and back past the hips, elbows nearly straight, palms opening backwards.
    That is the "fire bursts from the hands behind the body".
  - By frame 5 both hands are behind the hips at about hip height, about 1 stud behind the body. The chest is at
    about 40 degrees.
  - The rear heel lifts on frame 3.
  - The head stays level and looks ahead the whole time. It is the one thing that does not dip, so the eyes read as
    aimed.
- **The strike frame, frame 5.** The body leaves. Nothing snaps: the set-off flows straight into the travel pose with
  the chest still going down.
- **Travel, frames 5 to about 14, then held.**
  - The chest tips on down to about 55 to 60 degrees forward. Your dash note: "the torso leans ~50 deg forward and
    LOW"; Guide 2: "torso tipped about 60 degrees".
  - The hands stay pushed out behind, arms straight and a little apart, like the exhaust of the push. They drift up
    to about the height of the small of the back as the chest goes down, so they stay level in the world.
  - The legs are **carried, not running**:
    - the front leg out in front of the torso, knee bent about 60 degrees, foot just off the floor. Your note: "legs
      in front of the torso, not under it";
    - the rear leg trailing long behind, nearly straight, toes down.
  - The living hold:
    - the hands shiver slightly, about 2 degrees, a few times a second, as if the burst is still pushing;
    - the trailing foot drifts about 0.1 studs up and down;
    - the head stays fixed forward.
- **Arrival, about 8 frames from the run's end.**
  - The front foot plants and skids. That is your "short skid on the lead leg", with the foot "still behind but just
    placed forward on the horizontal axis", never tipped forward.
  - The hands swing forward through the sides and come up into the kickboxing guard.
  - The chest rises from about 55 degrees to about 25.
- **Recovery, 12 frames (0.2 s).**
  - The rear leg comes through and lands at stance width.
  - The chest settles to the stance's 10 degrees.
  - The weight bobs once, about 0.05 studs down and up, and the Inferno is back in guard.

**In the air.** The same clip. The front leg's skid lands on nothing, so the arrival reads as the legs swinging under
the body to catch. I think that is acceptable for a flat push in the air. If you want a separate air version, that is
question 3.

**Preserve.** The Inferno's kickboxing guard as the start and end pose, its 0.08 s startup, and the 95-studs-a-second
run. Nothing in the move's numbers changes for the animation.

**Needs from the project.**
- The hold wiring (section 6), and `ht_hold_frame` / `ht_free_frame` in the exporter.
- `KIT_SWINGS` already names `InfT`. `play.Combust` switches from `"DashPunch"` to `"KitT"`.
- The fire effect from the hands is not in this plan. The body is posed so that effects can come out of the palms
  later: palms open and facing back.

**Reference.**
- On file:
  - the dash row of your library: `xMybWUghySg` side view at 5.5 to 6.9 s, `gLm-OO6AreY`, `d0PSbINz4Wg`, a small R6
    in Blender's viewport. These cover the low lean, the legs in front and the skid;
  - the Sonic boost run `lRAJ3kceuI4`, filed for its boost.
- To find: a Roblox move where a fighter is propelled by fire or blasts from the hands. TSB and Heroes Battlegrounds
  are the first places to look, then Type Soul.
- Real reference: a rocket or jet-pack push is not a human motion, so the "both hands shove back" beat is my
  invention.

**Unsure.**
- Whether hands-behind reads as "pushed by fire" before the effects exist. Without fire coming out of them, the hands
  may look like a "ninja run". I will judge that from the film.
- If it reads like a ninja run, the fallback is one hand back and the other in guard. I will show the pair if I
  cannot tell which is better.

**Acceptance check.** Watch three Jet Dashes at real speed from behind and the side: one on the floor forwards, one
aimed backwards with S, one from the top of a jump.
- The hands go back on the first frames, before the body moves.
- The body travels low with the chest well forward and the legs carried, not running.
- The front foot skids at the end without sliding through the floor.
- The Inferno is back in guard within 0.2 s of stopping.
- No frame shows the body still flying while the clip is already recovering, or the other way round.

## 3. Beast: Claw Drag (`BstT`)

**What is wrong now.** The Claw Drag plays the Beast's dash punch (`BstDash`). It is a punch thrown at the start of a
run whose whole point is that the **claws bite the floor and keep driving**. The punch is over in a fraction of the
run.
- When the Beast catches someone and carries them (up to about 1 s with the carry wait), it slides along in a frozen
  end pose, pushing a fighter with nothing.
- You can tell from any Claw Drag that catches a bot: the Beast's arms are still while the bot travels in front of it.

**What the move is.** From the rework plan: "The Beast lunges low the way the keys point, and the claws bite the
floor and keep driving the body forwards: about 25 studs at about 80 studs a second, ending in a skid of a few
studs." The first fighter it meets is raked and carried with the Beast to the end of the drag, then thrown about 35
studs.
- In the game today the carry keeps the Beast 3 studs behind its catch and can stretch the run by up to 0.7 s.
- So the travel pose has to work both empty and with someone in front of it.

**The acting sentence (mine).** An animal on all fours for a few strides. The claws are its front feet. It is Lethwei,
"crowd them": it runs through you, not at you.

**Beat by beat (start values; the all-fours beat is my invention, the low lunge is from your dash notes).**
- **Set-off, frames 0 to 6 (0.1 s).**
  - From the Beast's low stance, the body drops further: knees sink about 0.3 studs and the chest goes to about 45
    degrees.
  - The right arm reaches forward and down, so the claws are about 1.5 studs in front of the lead foot, near the
    floor.
  - The left arm draws back by the hip.
  - The rear heel is up from frame 2.
- **The strike frame, frame 6.** The claws meet the floor in front, and the body is pulled over them.
- **Travel: a claw stride, about 10 frames, looped in the hold.**
  - The hands take turns, like a big cat's front legs.
  - The right claws rake back along the floor under the chest while the left arm swings forward to bite next, then
    the other way.
  - The chest stays at about 55 degrees, low, the head up and looking forward between the arms.
  - The legs push in turn behind, the knees well bent and in front of the feet.
  - One full stride (both hands) is about 10 frames. That is about 13 studs at 80 studs a second, so two strides cover
    the empty drag, and the carry repeats them.
  - This is the one hold that is a **cycle**, not a pose, because the carry can last up to about a second. A held
    pose for that long would be dead.
- **With a catch.** The same stride. The catch is 3 studs ahead and is carried by the server, so the arms do not need
  to hold anyone. The claws raking past just under them sells "raked and carried". I am not planning a separate
  grabbing pose: the carry is the server's, and a grab pose that missed the body by a stud would look worse than none.
- **Arrival, about 8 frames.**
  - Both claws plant together in front and the body skids on them and the lead foot for a few studs. That is the
    rework plan's "ending in a skid".
  - The chest comes up to about 30 degrees, and the arms are dragged back to the Beast's hands-out guard.
  - The release throw happens here. The right arm finishes with a short outward rake, about 30 degrees across the
    body, so the throw has a body motion under it.
- **Recovery, 13 frames (0.22 s).** The Beast rises into its stance (lean about 14, feet staggered), and the claws
  settle by the face.

**In the air.** A flat lunge. The strides rake air. It still reads as clawing at something, but there is no floor to
bite. Question 3 covers whether that is acceptable.

**Preserve.**
- The claws: the keyed hands must keep the knuckle face the claws are mounted on pointing the way the claws point.
  The claws session found which face is up; I follow its notes.
- The Beast's new stance as start and end.
- The carry's 3 studs behind.

**Needs from the project.**
- The hold wiring, with a **looping** hold section. This is the one move that needs the loop.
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
- Real reference: a big cat's sprint, for the alternating front limbs. The all-fours idea is mine.

**Unsure.**
- Whether all fours reads as the Beast or as a different, silly creature in an R6 body. R6 arms are as long as its
  legs, which helps, but the torso is a box.
- If the film looks silly, the fallback is the low lunge from your dash notes with one claw dragging on the floor
  beside the lead foot, raking a groove. That is closer to the words "claws bite the floor" and less of a creature.
- This is the move where I most expect to show you a pair and ask.

**Acceptance check.** Watch a Claw Drag at real speed from the side twice, once empty and once catching a bot.
- The claws reach the floor on the first frames.
- The body is pulled over them.
- The strides keep moving for the whole run, however long the carry lasts, with no frozen stretch.
- The skid at the end has both claws and a foot planted, and they do not slide through the floor.
- The release rake lines up with the throw.
- The claws are never inside the floor or the body.

## 4. Dragon: forward Wingbeat (`DrgT`)

**What is wrong now.** The Wingbeat plays the old `DrgT`. That is the upward beat of the move before the rework,
which launched the Dragon 92 studs up. Now the move drives the Dragon 28 studs **forwards**, skimming low (at most
about 3 studs of rise), with a gust that shoves fighters in a short cone **behind** it.
- The old clip beats down to rise, so it points the wrong way.
- It is also on the redo list by date (made before 12-04).
- And the rework plan's own words: "a dragon running a dash with its wings still".

**What the move is.** One beat. It works from the floor or the air, and from the air it is the Dragon's way back to
the arena.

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
  - But it depends on an effect that is not planned yet, so the body alone would look like a hunch-and-dash until the
    effect exists.

My suggestion is (a), shaped so that (b)'s wings could be added on top later without remaking the body. The arms beat
from high and wide, so feather wings attached at the shoulder blades would beat in step with them. That is question 2.

**The acting sentence (mine, for (a)).** A tall, heavy fighter who opens his arms as wide as he can and pulls the air
down and behind him in one stroke. The beat throws him forward low like a swimmer off the wall.

**Beat by beat (start values for (a): butterfly and bird downstroke are real reference, the timing is mine).**
- **Set-off, frames 0 to 6 (0.1 s).**
  - The arms rise out to the sides and up, to about 30 degrees above level, elbows soft, palms down.
  - The chest lifts and arches back about 10 degrees: the breath in before the stroke.
  - The knees bend about 0.15 studs.
  - This is the tell: the Dragon opens up, which no other kit does on its Q.
- **The strike frame, frame 6.** The downstroke starts. The arms sweep down and back in about 6 frames, the fastest
  part of the clip.
  - At the same time the chest pitches forward from the arch to about 35 degrees, and both legs push off the floor
    together.
  - The arms finish behind the hips, straight, palms facing back.
  - That is the moment the gust behind is thrown, so the body motion and the shove happen together.
- **Travel, held.**
  - A glide: the chest at about 35 to 40 degrees, the arms trailing behind and slightly out (a swept-back wing shape).
  - The legs together and trailing, the knees slightly bent.
  - The head up.
  - The living hold: the arms drift slowly out and up again, about 15 degrees over the run, as if getting ready for
    a second beat that never comes. The body rises and settles about 0.2 studs: the rework allows about 3 studs of
    rise, and the run itself sets the height.
- **Arrival, about 8 frames.**
  - The legs swing under and land one after the other, a heavy two-step landing rather than a skid. The Dragon is the
    "tall and heavy" kit, so it lands with weight, not with a slide.
  - The arms come in from the swept-back shape to the Muay Thai guard: high hands, elbows in.
- **Recovery, 12 frames (0.2 s).** The Dragon straightens to its nearly upright stance. The weight drops onto the lead
  leg and back once.

**In the air.** The same clip works best in the air. It is the move's main use (getting back to the arena), and a
flying beat is what the arms-as-wings stroke is built for. On the floor the two-footed push-off makes it a low hop
forward. The 3-stud rise allows that.

**Preserve.** The Dragon's tall Muay Thai stance as start and end. The gust's timing: it happens on the downstroke, so
the code's gust and the clip's strike frame must stay on the same frame.

**Needs from the project.**
- The hold wiring.
- Nothing else for (a).
- (b) would need the feather effect from `DragonFx` shown on the back for this move: an effects-plan item, not built
  here.

**Reference.**
- On file: Heroes Battlegrounds Winged Assassin `uD8VGwMVEv8` (library line 124). I need to read it for how it shows
  wings on an R6 body.
- To find:
  - a Roblox wing-dash or wing-flap mobility move (TSB, Heroes Battlegrounds);
  - real slow-motion footage of a bird's take-off downstroke and a swimmer's butterfly start, for how the stroke
    drives forward.

**Unsure.**
- Whether (a) looks comic.
- How big the stroke should be before it does. Following your "don't jump to extremes", I start at a stroke about
  two-thirds as wide as a full T and judge it at full speed.
- Whether two-footed take-off from the floor looks right for a heavy kit, or whether a one-leg drive is better.

**Acceptance check.** Watch three Wingbeats at real speed from behind and the side: one from the floor, one from the
top of a jump, one after being launched.
- The arms open on the first frames.
- The downstroke is the fastest thing in the clip and lines up with the gust shoving a bot behind.
- The glide holds a swept-back shape that is still moving.
- The landing has weight.
- Watching only the silhouette with no effects, it reads as "a beat of wings" and not as a swimmer or a flail.

## 5. Trickster: Roll (`TrkT`)

**What is wrong now.** The Roll plays the old `TrkT`, a backflip from the move before the rework. Now the move is a
low dive roll of about 22 studs at about 70 studs a second, with no real height. The firecrackers stay at the
take-off point.
- A backflip has the body going over backwards and up. The run goes flat along the floor, so the body flips in place
  while sliding.
- You can tell from the side: the head goes back and up while the body moves along the floor.

**What the move is.** The way the keys point; with no key held, straight back from the facing. Because the body
always turns to face its run (section 0), "straight back" today means the Trickster spins round and rolls forwards
away. That is question 1.

**The acting sentence (mine).** A Jeet Kune Do fighter who drops out of reach the way a parkour runner rolls: dive,
tuck over the shoulder, come up already in the side-on stance. It is quick and economical. It is evasion, not a show.

**Beat by beat (start values: the shoulder roll is real reference, as parkour and judo roll it; the framing is
mine).**
- **Set-off, frames 0 to 3 (0.05 s).** The shortest startup of the four. In 3 frames:
  - the Trickster drops the chest forward about 30 degrees;
  - the lead hand reaches down towards the floor in front;
  - the knees bend about 0.2 studs.

  This is also the beat where the firecrackers are left behind, so the hands leave the take-off point visibly.
- **The strike frame, frame 3.** The dive: the legs push off and the body goes forward low, the chest nearly level.
- **The roll, about 18 frames (the whole run is about 0.31 s, so one turn).**
  - The roll goes **over one shoulder**, diagonally across the back from the lead shoulder to the opposite hip, as a
    parkour or judo forward roll does. It does not go straight over the head.
  - That is how real people roll on hard ground, and in an R6 body it also stops the head going through the floor.
  - The body tucks:
    - knees to the chest, about 110 degrees at the knee;
    - the chin tucked;
    - the arms wrapped near the body.
  - The rotation is keyed in four quarter-turns, about 90 degrees each, never more than about 120 degrees between two
    keys (Guide 4's rule, so it never turns the wrong way round).
  - The torso's height is keyed so the body's lowest point stays on the floor all the way round, never under it.
  - A single turn in 18 frames is very fast: about 20 degrees a frame. That is why it must be keyed with motion paths
    on, and checked frame by frame for the floor.
- **Hold.** A roll cannot be a held pose. If the run lasts longer than one turn (it cannot, at 22 studs and 70 a
  second, unless the start is clipped by a wall), the clip holds the last quarter (coming up onto the feet) rather
  than rolling twice. If the run is cut short by a wall, the clip jumps to its arrival. Section 6 covers both.
- **Arrival, about 6 frames.** The Trickster comes up onto the feet out of the tuck. One knee is still bent and the
  body is already turned side-on, in Jeet Kune Do's stance, hands low.
- **Recovery, 9 frames (0.15 s).** The body rises the last 0.1 studs and the hands settle low. The head arrives last,
  looking back at where it came from.

**In the air.** A roll in mid-air is a tucked somersault. It reads, but differently. Question 3.

**Preserve.** The Trickster's side-on, hands-low stance as start and end. The firecrackers at the take-off point (the
code's, unchanged).

**Needs from the project.**
- The hold wiring, with an "end early" jump for a clipped run.
- If you pick a true backwards roll (question 1), a small code change: `runT` would stop turning the body to face the
  run for this one move, and I would key a **backward** shoulder roll instead (the same roll reversed over the other
  shoulder). That is two keyed clips, forwards and backwards, chosen by whether a key is held.

**Reference.**
- On file: no roll in the library.
- To find:
  - Roblox rolls: Deepwoken's dodge roll is the obvious one, and Type Soul's and the battlegrounds games' roll
    dodges;
  - real parkour and judo forward rolls at 10+ frames a second, for the over-the-shoulder path.

**Unsure.**
- Whether a full roll reads in 0.31 s, or blurs.
- In many Roblox games a dodge roll is a half-roll, a dive and a tuck, rather than a full somersault, because a full
  turn is too fast to read. I will check the Roblox references for this before keying and follow them.

**Acceptance check.** Watch three Rolls at real speed from the side and from behind: one with W, one with no key,
one with A.
- The Trickster dives on frame 3.
- The roll goes over a shoulder, never through the floor or the head.
- It comes up side-on in stance within 0.15 s of the run ending.
- It never turns the wrong way round between two frames.
- The firecrackers are visibly left at the take-off point.

## 6. The code and tooling these clips need (no design in it; mine to do)

**In the exporter (`animations/export_hand_clips.py`).** Two more action properties beside the existing
`ht_strike_frame`: `ht_hold_frame` (where the travel pose or cycle starts) and `ht_free_frame` (where the arrival
starts). They are written into the clip as `hold` and `free`, the same names the dash punch, slam and counter clips
already carry through `gold/anim/to_game.py`. A third, `ht_hold_loop_end`, marks the end of a looping hold, for the
Claw Drag's stride.

**In `AnimController` and `SpecialController`.** A `"KitT"` entry in `WAITS`, the table of moves with a pose to wait
in.
- When `runT` starts the run, the clip is held at `hold`. For the Claw Drag it loops between `hold` and the loop end.
- When the run ends for any reason (arrived, blocked, landed, contact), the clip is played on from `free`, so the
  arrival and recovery always start when the body actually stops.
- A short helper on the flight's end, beside the existing `DashLean` / `DropDashLean`, does both.
- `play.Combust` and `play.BeastLeap` switch from `"DashPunch"` to `"KitT"`.

**Checks.** The four project checks (rojo build, `lune run test`, selene, stylua). The rule that decides which part
of the clip shows (held, released, ended early) is pure enough to go in `Core/` with a spec, so it is tested before
Studio.

## 7. The steps, with Studio and no Studio marked

1. **No Studio.** For each move: find and read the references at 10+ frames a second, and write their beats down
   next to this plan's beats.
2. **No Studio.** The exporter markers and the hold wiring (section 6), with their spec and the four checks.
3. **No Studio.** Key the Jet Dash in Blender on `r6_rig.blend`. Run the motion checks. Make a real-speed film from
   Blender's camera at the game camera's height, behind and side.
4. **Studio, one visit**, through `studio.ps1` (the game place, or the owner's open window if it is free to use):
   - export, upload and sync;
   - Play;
   - film the Jet Dash's three runs at real speed;
   - check what the game does to the legs during a run (section 0).

   The `piece-reviewer` runs on the film. I send you the Jet Dash and close the window.
5. **No Studio.** After your word on the example: key the Claw Drag, the Wingbeat and the Roll in turn. Each gets the
   motion checks and a Blender film, and is thrown away and rebuilt from the plan if it fails.
6. **Studio, one visit.** Upload and sync all three, Play, film each at real speed, and run the `piece-reviewer`
   once per move. Close the window.
7. Commit and push to `combat-study` along the way. Upload the finished clips without asking, per your rule for
   Haymaker. One report at the end: what was made, what was thrown away and why, and what the reviewer could not
   check.

## 8. Questions for you

1. **The Roll with no key held.** The game turns every run to face its path, so today "straight back" means the
   Trickster turns round and rolls forwards away from the enemy. Should it instead roll **backwards** while still
   facing the enemy? My suggestion is backwards: it is an escape that keeps the eyes on the threat, and it is
   what a Jeet Kune Do fighter would do. It costs a second clip and a small code change.
2. **The Wingbeat with no wings.** (a) The arms are the wings: a big butterfly-style stroke, body only, ready for
   feathers later. Or (b) a heavier hunch under effect wings, which needs the wing effect first. My suggestion: (a).
3. **The air versions.** One clip each for the floor and the air, accepting that a skid or a claw bite lands on
   nothing in the air? Or should any of them get a separate air clip? My suggestion: one clip each now, and an air
   clip only for a move that looks wrong in the film.
4. **The example.** Your rule asks for one complete example (animation, effects and sound together) before the rest
   of a new kind of thing. Can the Jet Dash example be the body alone, with the stand-in gust, since the effects for
   these moves wait on the clips? My suggestion: yes, then effects and sound for all four get their own plan once
   you have seen the bodies in play.
5. **The Claw Drag on all fours.** All fours (my invention, the most beast-like) or the low lunge with one claw
   raking a groove (closer to the words "the claws bite the floor")? My suggestion: let me key both quickly and show
   you the pair in one film, then build the one you pick.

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
- **The shared dash gust stays as the stand-in effect.** It is not removed until each move's own effect exists.
