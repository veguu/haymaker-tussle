# 2. Cross Burn, the brutal rebuild (plan, 2026-12-11, for the owner's review)

Your words on take 16: "ok the anims are super wobbly for some reason. also i think the vfx is too bright and flowery looking, i want it to be more brootal and bloody fitting for a finishing move. also more vfxx for extra impact."

This plan rebuilds Cross Burn from nothing. It does not reuse take 16's keys, its effect file or its camera track. It keeps the story and the two things you approved:

- the story: run through the other fighter, stand with your back turned, and then the X goes off behind you;
- the X drawn as two clean strokes, both at once, crossed on the middle of the torso.

The rest is new:

- bodies keyed in Blender on a rig whose feet cannot wobble;
- the timing taken from the pacing study;
- a look built on dark blood and black ink instead of pink fire and petals;
- many more effect layers. Each one has a stated reason and one reference.

**Practice only.** Blood is practice only. The game's design says "cartoon punching with no blood or damage numbers" (`design/game.json`, overview). Nothing from this piece goes into the game unless you say so.

**Sources.** Everything below was checked against the project: take 16's files and frames, the reviewer's verdict, the pacing study, the blood references, the Blender R6 method, the Moonburst fifth plan and the vault. Where a number is a starting value still to be confirmed on the blocked poses, it says so. The Flashover plan failed because its numbers were never computed from built poses, so this plan marks which numbers are measured and which are starting values.

---

## 1. What is wrong with take 16, and how to tell

### The wobble

You saw it at once. `tools/wobble.py` (written for this) counts how many times a second each part makes a small reversal: a back-and-forth of 0.04 to 0.6 studs inside 14 frames. It compares each part with the 152 pro clips.

| Part | Take 16 | Pros: the middle half | Pros: the worst tenth starts at |
|---|---|---|---|
| Target, legs | 9.6 and 10.8 | 0 to 1.2 | 3.0 to 4.1 |
| Fighter, legs | 2.8 and 3.6 | 0 to 1.2 | 3.0 to 4.1 |
| Target, torso and head | 1.6 each | torso 0 to 0.7, head 0 to 1.4 | |

The target's legs reverse three times more often than the worst pro clips.

**The cause is the method, not one bad key.**

- The bodies were a handful of held poses typed into Eclipse.
- Every held stretch got small "alive" keys a few frames apart, nudging the hips up and down and side to side.
- The feet were not locked to the floor. Each nudge of the hips moved the legs both ways, and the legs swung back and forth under a torso that was meant to stand still.
- The Moonburst fourth version proves that moving to Blender alone does not fix this. It was keyed in Blender with a foot solver and a shake laid on every frame, and its fighter's torso, right arm and left leg were still over the pros' worst tenth.

What fixes it is how the keys are made: feet pinned by a constraint, hips keyed only at named poses, life added as slow movement in one direction at a time, and a wobble count under the pros' middle half before any film. Section 4 covers all of this.

### The other body faults, from the reviewer

- **The mirrored T.** From frame 82 to 97 both arms point straight out, mirror images within 0.02, arriving on the same frame. It reads as the rig's T-pose. In the Rashomon draw the spread is uneven and the left arm lags.
- **A skid that cannot stand.** From 97 to 128 both soles are planted 1.15 to 1.96 studs behind the torso along the dash, so the weight sits ahead of both feet for half a second. A body braking a slide has its feet ahead of its hips and leans back.
- **A one-frame leg pop at 80.**
- **Stops.** `smooth.py` finds 5 stops on the fighter and 7 on the target, three dead frames just before the release (76 to 78), and every part under the lowest speed band through the hold.
- **Hands that hardly travel.** The hands travel 2.3 and 2.7 studs against the pros' 4.96 to 10.57.
- **Limbs through each other** in six places, and the fighter's head and arm through the target's chest at 84 to 86. Nobody measured that, because `bodycheck.py` pairs only one body's own parts.
- **The target's guard from behind.** It reads as one arm sticking out sideways.

### Bright and flowery

Read from the take 16 frame sheet (`out/review/cross_r16/frames_by_scene_frame.jpg`), the look is built from soft, glowing, saturated shapes:

- pink and violet flame petals on the forearms through the hold, and again at the dash (the download's fire points);
- big white spiral rings and a wind tunnel around the dash, which hang in the sky for a second (frames 79 to 156);
- yellow-orange fire blobs drifting above the target;
- an X of orange-yellow beams with fire petals bursting off it;
- a dense grey ground cloud after the throw;
- all of it under a bright blue sky with white clouds, on a white dummy.

Nothing in that list is dark or heavy. Every layer glows, and the strongest colours are pink, violet and yellow. The brutal references are the opposite. Their only saturated colour is a dark matte red, set in a grey or near-black frame, and white is used only for the cut itself (study/refs/finisher_blood/README.md, "Ingredients that recur").

### Not enough impact

The pacing study measured the problem (vault: `63 VFX Creation/Pacing of Blows`).

| | Take 16 | Measured range |
|---|---|---|
| Release | 3 frames | 1 to 3 frames. This was already right. |
| Load | 1.32 s | 1.85 to 8.2 s for a blow that matters; 3.6 to 5.8 s for Armstrong's finisher |
| Stillness before the X | 1.2 s | the sink-in range is 0.9 to 7.3 s |
| Aftermath | 2.07 s | at least 2.5 s, and a finisher's chain of consequences runs 3 to 7 s |

Beyond the timing, the burst was one event: fire and a throw. The references build a chain:

1. a cold, clean cut;
2. a held stillness;
3. a contrast frame;
4. the body opening;
5. blood hanging and then falling;
6. a mark that says "dead";
7. the body going last.

Take 16 had the cut and the stillness, then skipped to fire.

### The film was not real speed

The take held 174 frames in 30 seconds of a scene slowed five times, which is 10 to 12 new images a second around the X. Whole beats froze. This plan counts the frames before anything is sent (section 9).

---

## 2. What stays

- **The story.** As you described the original: "They ran through the other fighter, stood with their back turned, and then a burning X blew up behind them." The word "burning" stays too, as the last beat (the X chars and smoulders).
- **The fighter's body.** It is still your Rashomon draw (GPO, `rBG5rr6oBKE` and `8YagvNMND9I`, the draw at 4:56):
  - a deep coiled crouch with both hands low at the left hip;
  - both arms snapping open as the body rises and squares;
  - a flat dash through;
  - standing behind the target with the arms spread, then bringing them in.

  Open hands stand in for the blades, as you agreed.
- **The X.** Two clean strokes, both at once, crossed on the middle of the torso, drawn with the download's beams as in the version you approved:
  - 0.72 of the download's size;
  - set back behind the body so the body sits in front of the crossing;
  - turned to face the camera.

  Its colour and what comes off it change. Its shape and timing do not.
- **The camera's idea.** It opens from the side with both bodies in profile, and after the pass the fighter is big in the foreground with the target smaller behind. That is take 16's framing, which worked. Its moves are re-keyed in Blender.
- **Your two Cross Burn sounds** are the first candidates for their events (section 7).
- **The scene spot** at (700, 500), which is on the floor and clear of other scenes.

---

## 3. The references, one for each part

Your rule is one reference per effect. Each part below names its single reference.

| Part | Its one reference | Whose |
|---|---|---|
| The fighter's body | The Rashomon draw | yours |
| The X shape and timing | The Ashina Cross download, as you approved it | yours |
| The timing of the whole move | The pacing study: Boros, Igris, Armstrong, plus the nine heavy hits | your videos |
| The cut card | TSB Atomic Samurai, "Split Second Counter" (`6uGGuoH9T8A`, 17:24 to 17:31) | newer TSB |
| The load's embers, the impact frames before the burst, the blood, and the floor's slow cooling | TSB KJ "Five Seasons" (same video, 29:41 to 29:46 and 29:52 to 30:01) | newer TSB |
| The target's end | TSB Atomic Samurai again, or Sekiro Isshin (see question 2) | newer TSB / mine |

**The TSB references.** Atomic Samurai and KJ come from a TSB video dated 2026-03. Your rules count newer TSB for effects, so they are the kind of reference you approve. I found that video myself, so you have not seen these two moments yet. I am sending the sheets with this plan.

**Seen but not built from.**
- **Jujutsu Kaisen's Dismantle.** A white X card, then the body opening late in dark crimson, with cracks on the wall behind.
- **Sekiro.** Long stillnesses, and blood that sinks into grass.
- **Brutal Battlegrounds.** Floor splats that stay.

I used them to understand the principles that all the references share: cut first and blood late, stillness before the burst, and the body reacting last. Under your rule they are not references for this build. They are listed so you can tell me if you would rather one of them led.

**Real footage, for the motion only.** The iaido blood-shake (chiburi) is a real sword practice: after the cut, the blade is snapped down and out to throw the blood off. Beat 15 uses it for the fighter's hand, which is my own addition (section 12).

---

## 4. How the bodies are made, so they cannot wobble

The method is the project's written Blender method for R6 clips (`design/kits/plans_v2/method_blender_r6.md`, 2026-12-07), used as written. It is not repeated here. What follows is what Cross Burn needs from it, plus the rules that target the wobble directly.

### The file

One master `.blend` holds everything on one 60 frames-a-second timeline: `study/masterclass/out/crossburn/crossburn.blend`. In it:

- two R6 rigs, Fighter and Target;
- the camera;
- the props: the chest wound, the floor X and, if you pick it, the target's loose parts;
- the reference stills on a reference camera.

The `.blend` is the only source of the motion. If it were deleted, the animation would be gone; no script can rebuild it. Scripts only:
- build the rigs and props with nothing posed;
- apply one edit at a time, each chosen while looking at the pose beside the reference;
- read, check, bake and film.

### The rig

The rig is the method's section 3:
- `r6_rig.build_rig()` (the game's Motor6D maths, proved by `build_rig.py`);
- a `Travel` bone carrying the whole rig along its path;
- a `Body` control that turns at the hip line;
- forward kinematics for the head and arms;
- foot locking for the legs.

Each foot has a **Foot** control, a **Knee** control (the top of the leg, which may slide forward up to 1.3 studs and never up into the torso), and a **plant** switch. With `plant` at 1, the sole is pinned to its spot in the world by a constraint and stays there to the thousandth of a stud while the body moves over it. Every lift-off and landing is the method's three-step edit (`lift` and `land`), so a switch can never pop the leg. That pop was exactly take 16's fault at frame 80.

If `animations/hand/q_rig.py` exists when the build starts (the mobility plans need it too), I use it unchanged. If not, I write it from the method's section 3 and its probe results, prove it with the method's proofs, and tell the session that owns the mobility plans, so the rig is written only once.

### The seven rules against wobble

These are mine, from the diagnosis above. Each is checked by number.

1. **A standing foot is always planted.** On every frame a foot carries weight, its `plant` is 1. No foot is ever "standing but carried", which is what let the legs swing in take 16. Each foot is planted on every frame except its own step, lift or slide frames, which the beats below list.
2. **The hips move only between named poses.** `Body` and `Travel` are keyed only at the beats' named poses (the crouch, the coil, each surge, the push-off, the skid's stop, the rise, the jolt). In a held stretch, two keys on `Body` are never closer than 15 frames apart. The curves between them are Bezier with Auto Clamped handles, shaped by hand only where the spacing chart shows a hitch. No key exists just to wiggle.
3. **Life goes one way at a time.**
   - Breathing is one slow rise and fall of the chest over 1.2 to 1.6 seconds, keyed only at its top and bottom: 2 to 4 degrees of chest pitch and 0.03 to 0.05 studs of rise.
   - Weight shifts and sinks drift in one direction for 30 frames or more before they turn.
   - All of it sits on the method's NLA life layer, keyed by hand. Muting that layer must leave the move complete (the method's mute test).
4. **No noise, no pulses, no shake layers.** A tremble of effort, if wanted at all, is at most two deliberate pulses, each a key pose of its own. Take 16's patched target and Moonburst's every-frame shake are what this replaces.
5. **The two arms are never twins.** On every frame the arms differ by at least 8 degrees at the shoulder, and their keys are at least 2 frames apart, with the arm that trails lagging. Take 16's mirrored T fails this by construction.
6. **Weight over the support.** On every frame both feet are planted, the hips' ground point lies between the two soles or within 0.3 studs of the line joining them. The skid is the one designed exception: braking, the feet are ahead of the hips, and the torso leans back 15 to 25 degrees to stay balanced.
7. **The target is rebuilt, not patched.** It gets a fresh rig, its own beats and its own keys. Nothing comes from take 16.

### Order of work

The order follows the method: camera first, then blocking, then splining.

1. **Camera first.** The camera's shots are blocked before any body is splined, on stand-in key poses (the framings are in the beats of section 5).
   - Stills from the blocked camera, rendered in Blender at frames 0, 160, 174, 184, 300, 344 and 560, are sent to you so you can pick the angles, as the checklist asks.
   - This is practice, so if you don't answer I go on with my picks.
2. **Blocking.** The key poses of each beat are set on Constant interpolation and rendered as a key-pose board:
   - from the camera and from the side;
   - beside the Rashomon frames for the fighter, and beside the chosen reference for the target's end.

   I list the differences, fix them, and only then spline.
3. **Splining.**
   - The arms' and head's keys are offset 2 to 4 frames behind the chest (the chest throws the arm), with one curve per joint.
   - Motion paths of the hands, the head and the torso are rendered for every beat. Onion skin is checked over the release, the skid and the target's end.
   - Curves are cleaned at the end with the method's section 11 tools.
4. **The numbers that are starting values below** (distances, heights, angles) are confirmed on the blocked poses with `fk.world` before splining. Any that change are written back into this plan.

### The props

- **The chest wound.** It sits on the target's torso through a Child Of constraint. Its width and transparency are keyed on the timeline: a hairline after the cut, opening at the burst, charring after.
- **The floor X.** Two crossing crack strips on the floor, centred under the target's start. Their length and their three layers (crack, blood flood, ember edge) are keyed on the timeline.
- **The target's six loose parts.** Only if you pick that ending (question 2). Each is posed exactly where its bone is on the break frame, using Blender's visual transform so nothing moves, then keyed falling pose by pose under gravity, with one bounce.

Every prop's position, size and transparency are baked with the bodies.

### Effect cues, the camera's look and the export

- **Cues are timeline markers.** Every effect fires from a marker on Blender's timeline, named after the effect (`cut`, `cracks`, `drip1`, `fists`, `frames`, `burst`, `flood`, `burn`, `flick`), placed while watching the bodies. The effect script reads the markers. No frame numbers are typed in it, as there were in take 16's `fx_crossburn.py`.
- **The camera's look is keyed on the camera.** Colour grade, contrast, tint, blur and vignette are custom properties on the Blender camera, keyed with curves on the same timeline. Take 16 typed this track as numbers, which the reviewer flagged.
- **Export.** Every frame of the bodies, the props, the camera (position and lens), the look and the markers is baked to `out/crossburn/bodies.json`. The effect script and the scene player read it.

---

## 5. The move, beat by beat (60 frames a second; about 9.5 seconds)

Frame numbers are starting values. The beats' lengths come from the pacing study's starting values for a finisher:
- a load of 2 to 4 seconds that is still, readable and alive;
- a release of 1 to 3 frames;
- a held stillness of 1 to 2.5 seconds or more;
- a burst bigger than a body for 1 to 4 frames;
- a chain of consequences with quiet gaps, held 2.5 seconds or more.

**Where things stand.**
- The target stands 9.5 studs in front of the fighter, facing him.
- The fighter's path passes 3.6 studs beside the target's centre, on the side that leaves the target on the right of the frame after the pass.
- With the fighter's near arm trailing back (beat 5), that leaves at least 0.5 studs of clear air between the two bodies as they pass. This is checked on the blocked pose.

### Beat 1. Settle (0 to 20, a third of a second)

**The fighter** stands in a relaxed fighting stance, square to the target, and lets out a breath: the chest sinks 0.04 studs, the shoulders drop, and the head stays level with the eyes on the target. Both feet are planted.

**The target** is in its guard:
- both fists up in front of the face, elbows in and down;
- the forearms about 0.4 studs apart, so from behind and from the side they read as two forearms beside the head, not as one arm out to the side as in take 16;
- the weight a little on the rear foot.

**The camera** is the opening side view. Both bodies are in profile, the target on the left facing right and the fighter on the right facing left, as in take 16:
- about 16 studs to the side of the midpoint between them;
- 3 studs up (chest height);
- a 30-degree vertical field of view.

These are starting values.

**The look.** It begins in a dimmed, overcast world (section 8), already greyer than take 16.

**Sound.** Silence, then the low tension sound begins at 20.

### Beat 2. Into the crouch (20 to 56, 0.6 s)

This is the Rashomon crouch: 0 to 27 in the reference, which lasts 0.45 s there. It is slower here because a finisher's load is longer.

**The fighter.** Each part starts on its own frame, from the ground up: feet and hips first, the chest 2 frames later, the arms 3 to 5 frames after the chest, and the head last.
- The weight drops about 0.6 studs. The right foot lifts, slides back about 0.8 studs and plants (lift at 22, land at 34, using the plant switch's three-step edit). The front knee comes forward over the front foot but never past it.
- The chest turns away from the target about 35 degrees, so the left shoulder leads.
- Both hands travel down and across to the left hip, the right hand over the left as if gripping two hilts. The right hand travels about 2.5 studs and the left about 1.5. The elbows stay bent and the forearms are about a stud apart in depth, so they do not merge.
- The head counter-turns to keep the eyes level and on the target.

**The target** sees the fighter drop. Its guard tightens: the fists rise about 0.15 studs and the chin tucks. Its weight settles back. Its feet stay planted.

**The camera** begins a slow push-in that runs to 160: it moves about 1.5 studs closer, and the field of view narrows from 30 to 26 degrees. The move is eased in and out with no visible start.

**The look.** Saturation starts draining, from 0 toward -0.3 at 160. The screen edges begin to darken: a vignette from 0 to 0.35 opacity at 160.

### Beat 3. The held draw (56 to 160, 1.73 s)

This is the hold you asked for in the first remake: the power is ready and is not let go easily. In take 16 it was a held pose with small nudges. Here the body keeps loading in two surges, with slow life between them.

**The fighter.**
- 56 to 80: the body settles into the crouch, sinking 0.05 studs further, with a slow breath in on the life layer.
- **Surge 1, 80 to 100.** The body sinks another 0.15 studs. The rear foot digs in: it lifts on 82, slides 0.2 studs further back and plants on 88. The chest winds 6 degrees further. Both forearms turn in about 5 degrees as the grip tightens. The head lowers 2 degrees, with the eyes still on the target.
- 100 to 125: held under load. The breath goes out slowly on the life layer.
- **Surge 2, 125 to 145.** The body sinks 0.1 more and winds 4 more. The front knee pushes 0.1 forward, still behind the toe. The shoulders rise 0.03 and settle.
- 145 to 160: the breath is held. This is the stillest stretch of the move, but never a stop: the chest is still sinking 0.02 studs over these 15 frames.

**The target** reads the threat, in its own time and on its own frames.
- Around 100 it shifts its weight onto the rear foot, a slow drift of the hips back 0.15 studs over 25 frames.
- At 118 its rear foot lifts, steps back 0.35 studs and plants at 130: a small, careful retreat.
- The guard creeps up 0.1 studs over the whole beat. The head tucks a little more.
- No part reverses direction twice inside 15 frames.

**Effects.** Thin, dark-red embers begin rising off both forearms from 110 and grow to the end of the beat, following KJ's charging fist ("yellow embers come off the fist... the screen edges darken"). Ours are dark orange-red, not yellow, so they stay in the blood palette. They are a few specks a second, not flames (section 6, layer A).

**Sound.** The low tension sound rises.

### Beat 4. The last coil (160 to 170, a sixth of a second)

This beat fixes take 16's three dead frames before the release. The body never stops before it fires; it makes one last small counter-movement.
- The hips sink 0.05 studs.
- Both hands press 0.1 studs deeper into the hip.
- The chest winds 2 more degrees.
- The head drops 1 degree.

Every part is still moving when the release begins.

### Beat 5. The release and the dash (170 to 176, a tenth of a second)

This is the Rashomon draw (30 to 36 in the reference) and its flat dash (39 to 45), run together.

**The fighter.**
- 170: the rear foot drives (lift on 170 after the snap) and the body rises and squares to the path.
- The arms snap open from the hip:
  - **The right arm (the far arm from the target as it passes)** sweeps across the front and out wide, ending high on its side: about 25 degrees above level and angled back, with the elbow soft (5 to 15 degrees of bend). It reaches full spread on 174.
  - **The left arm (the near arm)** lags 2 frames (172 to 176). It opens lower and trails back at least 60 degrees from straight out, so its reach toward the target is under 2.4 studs from the fighter's centre as he passes. This is the uneven, lagging spread the reviewer asked for, and it keeps the near arm out of the target.
  - Each hand follows through past its arm's stop by 1 to 2 frames (the wrist leads, then the hand whips).
  - Each hand travels at least 5 studs in the body's own frame from the hip to the end of its arc, which puts it inside the pros' 4.96 to 10.57.
- 171 to 176: the flat dash.
  - The body pitches forward about 60 degrees and both feet are carried. At about 13 studs in 6 frames, the method's speed table says no foot can stay planted.
  - The legs trail, and the knees bend a little.
  - The body passes the target on 174.
  - The `Travel` curve accelerates out of the coil. It is fastest on 173 to 174 and starts to slow at 176, so the path keeps building and decaying speed and never moves at constant speed.

**The target** has no reaction yet. It flinches 2 to 4 frames after the pass, under the card (beat 6).

**Effects** (section 6, layers B and C):
- one small white air ring at the push-off (white, as every shockwave is);
- a ground crack and a little grit thrown back from the rear foot;
- thin white speed lines along the dash;
- three dark afterimages of the fighter's own body.

**Sound.** One heavy fast whoosh, cut dead on 176 (section 7).

### Beat 6. The cut card (176 to 183, 8 frames, 0.13 s)

The cut is shown as a graphic, not as limbs. This comes from Atomic Samurai's finisher: the screen goes white, the bodies are black silhouettes, and straight black slash lines criss-cross the frame. The vault's impact-frame note gives the rules:
- two tones only;
- the polarity flips every frame or two;
- the shapes aim at the hit point;
- the sequence lasts 3 to 6 frames at 30 a second, so 6 to 12 frames at 60.

| Frames | Ground | Silhouettes and shapes |
|---|---|---|
| 176 and 177 | white | Both bodies are solid black silhouettes. Two bold black strokes cross in an X on the target's chest, at the angles the X will have at the burst. Four thin black lines run along the dash direction. |
| 178 and 179 | black | The same shapes, flipped to white. |
| 180 to 183 | white | Black again. The two strokes thin to hairlines over these four frames. |

**Why a card here.** It gives the release no screen time, which is what every measured reference does. It also says "the cut has happened" in the coldest, cleanest way, before any blood.

**It also hides the camera move.** The camera jumps from the side view to the foreground framing behind the card, so the change of view needs no visible whip. It works as a cut through a graphic, a common anime device. Take 16 swung the camera here and its speed jumped from 0.14 to 1.03 studs a frame, which the reviewer flagged.

**Sound.** The whoosh is cut dead on 176. The card is silent: sudden silence is its sound.

### Beat 7. The skid (184 to 212, about half a second)

The scene comes back with the fighter already sliding, low, past the target and toward the camera.

**The camera** now stands in front of the fighter's stopping point:
- low, about 2.6 studs up;
- about 9 studs from where the fighter stops;
- a 45-degree vertical field of view;
- set off to the side so the fighter fills the left third of the frame and the target the right third, with the target's chest visible past the fighter's right side.

All starting values. At that distance the fighter fills about two thirds of the frame height and the target, 5.5 studs further back, about two fifths.

**The fighter brakes like a body that weighs something.**
- Both feet are ahead of the hips in the direction of travel, sliding on the floor with the heels down. Each foot's control is keyed along the floor as it slides; these are the skid's listed sliding frames.
- The hips are low, about 0.7 studs below standing.
- The torso leans back against the slide, 20 degrees at the start easing to 10.
- He slides about 2.5 studs, fast at first and slowing on an eased curve, and stops on 212 with both feet planted on that frame.
- The arms swing forward a little against the braking (the far, high arm comes down 15 degrees, the near arm comes forward from its trail), overshoot slightly, and begin to settle. They stay uneven.
- The head stays level and the eyes look ahead, past the camera. He never looks back.

**The target** is seen mid-flinch.
- The flinch began under the card at 178: the shoulders hunch, the head ducks 0.1 studs, the guard snaps 0.1 tighter, and the torso twists 10 degrees, pushed by the wind of the pass.
- It eases out of the flinch by 196.
- On the target's chest there is now a hairline X. It is dark on the mid-grey body, with a faint lighter edge.

**Effects.**
- Two dark scuff lines on the floor where the soles slide.
- A low, thin, see-through dust wisp trailing off the heels along the floor. It is fully gone by 240, which matters for the first filming seam.
- From 186 to 205, thin black cracks shoot out across the floor from under the target's feet in an X, each arm about 3.5 studs long, and then lie still (section 6, layer F).

**Sound.** A dry floor scrape that slows with the slide and ends on the stop.

### Beat 8. The stillness (212 to 322, 1.8 s)

This is the held stillness every reference has before the burst. In this one the camera barely moves, and the two bodies make the only small movements.

**The fighter** never turns around.
- 212 to 280: he rises slowly out of the skid. The hips rise 0.7 studs on an eased curve over 68 frames, and the torso comes upright from its lean.
- The arms come down to his sides over the same time, the high arm later than the other, and stay uneven: the right hand ends a little forward of the left.
- 280 to 322: standing. One slow breath in on the life layer.
- His face is toward the camera, calm.
- Both feet stay planted all through.

**The target** comes round to the fighter's back.
- 196 to 210: it turns its head over its shoulder toward where the fighter went.
- 205 to 250: it turns its body to follow, in two steps, one foot after the other, each foot following its own hip. Neither leg crosses the other. One step lifts at 205 and lands at 222, the other lifts at 228 and lands at 248.
- It ends facing the fighter's back, so its chest and the hairline X face the camera.
- 255 to 285: the head tips down about 25 degrees to look at its chest. The shoulders curl in a little and the guard sinks to chest height, loose.
- 280 to 318: its right hand drifts up toward the chest and stops just below the X's lower edge, so it never covers the X from the camera. The hand never reaches the wound.

**Effects.**
- From 268, three drops of dark blood bead on the X lines and run slowly down the chest, one at a time, then fall. The last one is gone by 326.
- The floor cracks lie still.
- Nothing else moves on screen.

**The camera** creeps in about 0.4 studs over the whole beat, almost unseen.

**The look.** Saturation holds at -0.3 and the vignette at 0.4. The world is grey; the only red is the beading blood.

**Sound.**
- The target's two footsteps, soft.
- Under everything, a faint high ring fades in from 230. It is very quiet, the ringing after a blow, so the stillness is never digital silence.

### Beat 9. The fist (322 to 330)

**The fighter closes his hands.**
- The right fist closes from 322 to 326.
- The left closes from 324 to 328.
- The whole arm pulls with each: the shoulders tense up 0.03 studs, the forearms turn inward about 10 degrees, and the elbows bend 5 degrees more.
- It is a small movement, and the only one he makes toward the kill.

**The target, at 326 to 332,** catches its breath as if it felt something: the chest lifts 0.05 studs and the head lifts 4 degrees.

**Sound.** One dry snap on 326. Take 16 was missing it.

### Beat 10. The impact frames (332 to 335, 4 frames)

From KJ's Five Seasons, in two steps:

1. **332 and 333.** The scene goes black, and both bodies show as solid white silhouettes. White shard lines aim at the X on the target's chest. These are KJ's "black with white shards" frames.
2. **334 and 335.** The ground turns a flat dark red and the bodies are solid black. These are KJ's red-and-black two-tone frames.

How it is made is in section 6, layer G.

**Why two sequences in one move.** The cold card at the cut (white and black) and the hot frames at the burst (black, then red) make an arc from a clean cut to blood. Your saved note on impact frames asks for a short sequence of two-tone frames, never a flash. Both follow that.

### Beat 11. The burst (336 to 344)

The X opens and the blood comes out.

**On 336:**
- Both strokes of the X burst at once, as you approved. Each starts as a thin white-hot line for 2 frames: the last moment of the clean cut.
- Then each stroke fills with dark crimson and widens to about 0.6 studs across over 4 frames: the wound opening along the cut.
- Out of both strokes, all along their length but mostly at the four tips, dark red and black ink tendrils are thrown out along the X's diagonals. They reach full size by 344, in 8 frames (0.13 s).

**What the tendrils look like:**
- They extend the X outward, so the blood draws a bigger X in the air.
- Jagged and branching, with loose drops at their ends.
- The upper two are longer: about 3 to 4 studs each, three quarters of a body height.
- Mixed with KJ's black ink spots.
- A dense dark core sits at the crossing.

They throw out along the X's diagonals and partly backward, away from the fighter, so no blood comes within a stud of him on any frame.

**The camera.** One hard shake: the camera jolts 0.25 studs and 1.5 degrees over 2 frames, then settles over 10. On 336 alone it also takes one blurred still, the single motion-blur still the references use at a burst. It also eases back about 0.4 studs over 6 frames.

**The look.** Saturation comes back to -0.1 for the burst. The red must stay saturated, so the greyness now comes from the set, not from the grade (section 8).

**The target.** A small jolt only (336 to 342): the chest is pushed back 0.3 studs and the head tips back about 10 degrees, with the feet still planted. The references all agree the body reacts last. The big reaction is beat 14.

**The fighter** does not flinch.
- On 338 the burst's pressure reaches him: a slight settle of the shoulders and a 3-degree tilt of the head.
- That is all. Weight is a difference in movement: in the pacing study the striker's head moves 0.02 to 0.1 body heights and the victim's 0.15 to 0.35.

**Sound.** The loudest sound of the move, peaking on 336 (section 7).

### Beat 12. The hang (344 to 376, about half a second)

**The blood hangs**, KJ's "held moment" and the anime way:
- the tendrils slow almost to a stop in the air;
- the drops at their tips stretch;
- the core darkens.

**The target** stands with the X opened across its chest, swaying back very slowly: one drift backward of 0.1 studs over the whole beat, with the arms sinking. It is alive, but nothing reverses.

**The fighter** lets out one long breath.

**Sound.** The burst's tail, and nothing new.

### Beat 13. The fall, the flood and the burn (376 to 470)

**The blood falls** (376 to 410).
- The tendrils break into drops, which fall with gravity, faster as they go.
- Where they land on the floor they become flat dark splats that grow for a few frames and stop.
- Most land along the floor X's arms.

**The floor X floods** (350 to 420).
- The black cracks fill with dark red, spreading outward from the centre along each arm.
- It becomes the mark that says "dead": an X written on the floor in blood, the in-world answer to TSB's ink X.

**The X burns** (380 to 470). This is the "burn" in the name: thin, late and dark, as in every reference.
- The chest wound chars black at its middle, with a thin dark-orange ember edge that glows faintly.
- The floor X's edges get the same faint ember line.
- A few small embers and ash flakes rise from both and drift up.
- Thin, see-through smoke wisps curl off the chest. They are barely visible and sit behind everything. No cloud.

**Sound.** A low, quiet crackle under the burn, kept soft and mostly under 2 kHz so it never scratches.

### Beat 14. The target's end (about 380 to 470)

This is written for my recommendation; question 2 asks you to choose.

**Recommended: it comes apart.** This is TSB Atomic Samurai's ending, where the body falls as block pieces about half a second after the X. Here it is 0.8 s, after the hang. In R6 it is also the body Roblox players know dying.
- 384: the head drops free first, falling forward and down.
- 388: both arms fall away from the shoulders, the near one first.
- 392: the torso, with the charred X still on it, topples backward.
- The legs fold and fall last.
- Each piece is a prop keyed by hand on its own falling curve: accelerating, one bounce on landing (the bounce about a quarter of the drop height), a slide of 0.2 to 0.6 studs, and a small roll.
- They land between 398 and 420, mostly inside the floor X, and settle by 450.
- After 450 they lie still. They are not alive: a dead part that moves reads as a twitch. This is a deliberate exception to "nothing frozen", and the check lists it.

**The alternative: it collapses.** This is Isshin's fall in Sekiro, 2.2 seconds after the spray.
- 400: the knees buckle and the hips drop.
- 425: the knees hit the floor, with the legs rotating back under the body as R6 shows kneeling.
- 430 to 452: the torso pitches forward and falls face down across the middle of the floor X. The arms do not catch it.
- 452 to 500: one slow settle (an arm slides out 0.2 studs, the head rolls 10 degrees), then still. The same exception applies.

**Effects** (either way):
- a faint dust wisp where each piece or the body lands;
- under the torso, a small hard-edged dark pool that spreads for a second and stops.

**Sound.** One dull thud for the landing. In the collapse, two: the knees at 425 and the body at 452. Take 16 had no landing sound.

### Beat 15. The blood-shake (470 to 490)

This is my own addition (question 4 lets you drop it).

After the target is down, the fighter shakes the blood off his right hand the way a swordsman does after a cut:
- 470 to 478: the arm comes up a little.
- 478 to 482: it snaps down and out to his side. The chest leads it by 2 frames, and the hand whips last.
- 482 to 490: it hangs there, then comes back.

A thin line of 8 to 12 dark drops leaves the hand on 480, flies in an arc and lands in a line on the floor between 484 and 490, with small splats. It is the last blood of the move.

**Sound.** One dry flick, like cloth snapping.

### Beat 16. The end (490 to 570)

**The fighter** stands with his arms relaxed at his sides. On the life layer: one last slow breath out, and his head lifts 2 degrees. Both feet stay planted.

**Effects.** The embers thin out. The floor X's ember edge fades over the last second.

**The camera** pushes in about 1 stud over these 80 frames, and the lens closes from 45 to 42 degrees.

**It ends on the picture:** the fighter large on the left with his back to it all, and behind him on the right the target in pieces (or face down) in a bloody X on the floor, smoke curling off the chest.

**Sound.** The crackle fades. It ends just after the last ember.

### The whole timeline (supports the beats above)

| Frames | Beat | Camera | Sound |
|---|---|---|---|
| 0 to 20 | settle | side view | |
| 20 to 56 | into the crouch | side, pushing in | tension sound from 20 |
| 56 to 160 | held draw, surges at 80 and 125 | side, pushing in | tension rising |
| 160 to 170 | last coil | | |
| 170 to 176 | release and dash, pass on 174 | side | heavy whoosh, cut on 176 |
| 176 to 183 | cut card | hidden jump to the front | silence |
| 184 to 212 | skid; floor cracks 186 to 205 | front, low | scrape |
| 212 to 322 | stillness: rise, turn, look, drips | front, creeping | footsteps, faint ring |
| 322 to 330 | fists close | | snap on 326 |
| 332 to 335 | impact frames | | |
| 336 to 344 | burst | shake, blur still, eases back | the burst |
| 344 to 376 | hang | | tail |
| 376 to 470 | fall, flood, burn; the target's end | | thuds, crackle |
| 470 to 490 | blood-shake | | flick |
| 490 to 570 | end | slow push-in | crackle fading |

**Against the pacing study:**

| | Measured range | This plan | Take 16 |
|---|---|---|---|
| Load (20 to 170) | 2 to 4 s starting value | 2.5 s | 1.32 s |
| Release | 1 to 3 frames | 6 frames, all motion, then the card | 3 frames |
| Stillness from the cut to the burst (176 to 336) | 1 to 2.5 s or more | 2.67 s | 1.2 s |
| Burst | 1 to 4 frames | 4 contrast frames, then the burst | |
| Chain of consequences after the burst (336 to 570) | 3 to 7 s, at least 2.5 | 3.9 s | 2.07 s |

---

## 6. The effects, layer by layer

Every layer starts from a pro original or a library effect and is edited, never built from empty emitters. Every texture comes from the library or VFX Studio's catalogue. Blood textures I already found in the catalogue are named by id below. Layers whose textures are still "search" are searched across the whole plugin when they are built. Nothing is drawn or computed by script.

**Light, the same across all blood layers.**
- Blood layers are matte: LightEmission 0, Brightness 1, LightInfluence about 0.6, so the scene's light shades them and they never glow.
- Only three things give off light: the white-hot line on the burst's first 2 frames, the embers, and the ember edges.
- Every texture is checked on mid grey and on dark before use (the checklist's line about textures that vanish on pale bodies).

**Removed from take 16:**
- the download's Dash group (spiral rings, wind tunnel, running mesh, eight wind beams);
- all pink, violet and yellow fire (the forearm fire, the six fire points and their Galaxy Burst specks);
- the fire blobs;
- the dense grey ground cloud;
- the white streaks that hung in the sky;
- the brown chest smudge.

Nothing white is alive on screen after frame 190 except the burst's first 2 frames.

### A. The load's embers (110 to 170)

**Reason:** the load's aura flares at the end of the load, as the pacing study measured.
**Reference:** KJ's charging fist.
**Source:** the library's ember or spark texture (search "ember" and "spark" across the whole plugin).

- A few emitters on each forearm, 6 to 14 specks a second, growing from 110 to 166.
- Size 0.08 to 0.15 studs, a life of 0.4 to 0.7 s, rising at 1 to 2 studs a second with a little drift.
- Colour: dark orange-red (0.6, 0.12, 0.04) going to near black.
- LightEmission 0.4: small, a little light, never a flame.
- Stops emitting at 170. The last speck dies by 210.

### B. The push-off (170 to 179)

**Reason:** the weight of the push-off shown in the floor.

- **One white air ring** at the rear foot, standing up toward the dash. It is the project's own dash shockwave (`AirFx.boom`), white as every shockwave is. It is sized for the push-off, not for the whole dash, and fades in 8 frames.
- **A small ground crack and a spray of grit** thrown back from the rear foot. These come from the library's ground-crack and debris textures (search), in the floor's own grey. The crack fades over a second.

### C. The dash (171 to 176)

**Reason:** the release gets only a streak that is the body.

- **Thin white speed lines** along the path: the library's speed-line or static-streak texture. They are gone by 186.
- **Three afterimages** of the fighter's own body, left behind at the last three frames' poses. They are copies of the keyed body, not drawings, tinted near black, at 0.5, 0.7 and 0.85 transparency, and each fades in 4 frames.

### D. The skid (184 to 240)

**Reason:** the floor shows the braking.

- Two **scuff decals** follow the soles, dark grey, fading over 2 seconds.
- A **low dust wisp** off the heels:
  - realistic smoke layers (the library's `MxSmokeRollA` and `MxSmokeRollB`, per your note that dust is a foggy wisp, never cartoon puffs);
  - transparency 0.85 to 0.92, flat along the floor, each puff's middle high enough above the floor that no straight line shows where the sprite meets it;
  - last puff dies by 240.

### E. The chest wound (184 to 570)

A keyed prop on the target's torso (section 4). It has the two layers the approved mark had: a dark mark, with a lighter line as added light.

1. **The hairline** (184 to 336). Two strokes crossing at the X's angles, near black (0.1, 0.02, 0.02), 0.04 studs wide, with a faint lighter edge. On the target's new mid-grey body it reads at a glance. On the white dummy of take 16 it could not.
2. **The opened wound** (336 to 380). It widens to 0.6 studs in 4 frames, dark crimson (0.35, 0.02, 0.03) with a near-black middle.
3. **The char** (380 on). The middle turns black and the edge gets a thin dark-orange ember line (LightEmission 0.6) that glows and fades slowly by 570.

**Texture:** the download's own floor-slash mark, made small: the same texture pair the approved mark used.

### F. The floor X (186 to 570)

**Reason:** the death mark: an X written in blood on the floor. This is my own invention. It takes the principle of the references' death marks (TSB's ink X and its red kanji) and makes it in the world instead of as a card. Its slow cooling follows KJ's crater, which glows with embers and cools to a brown-black scorch.

Two crossing strips lie flat on the floor, centred under where the target stood, each arm about 3.5 studs long. Each strip has three stacked layers, all keyed in Blender:
1. **Cracks** (186 to 205). Black hairline cracks that run out from the centre. The texture is a crack from VFX Studio (search "crack" and "ground crack" across the whole plugin; several are in the catalogue).
2. **Flood** (350 to 420). The same crack shape in dark crimson, filling outward from the centre.
3. **Ember edge** (420 to 570). A faint dark-orange line along the cracks, LightEmission 0.5, fading over the last second.

### G. The impact frames (332 to 335) and the cut card (176 to 183)

**Reasons:** the cut said coldly, and the burst said hotly.
**References:** Atomic Samurai for the card, KJ for the impact frames.

How each part is made in Roblox, following the vault's impact-frame note:
- **The two-tone scene:** a ColorCorrection with Saturation -1 and very high Contrast. For the red frames, a dark red tint, which turns white into red and leaves black black.
- **The silhouettes:** a Highlight on each actor, filled solid black or white with no outline, so the bodies read as flat silhouettes.
- **The drawn shapes:** ImageLabels on a full-screen ScreenGui, placed at the target's chest on screen:
  - the strokes and lines are library line and streak textures (static streaks, speed lines);
  - the shards are the library's shard or crack-burst texture (search);
  - their colours swap with each polarity flip.
- **Timing:** each frame is set by the scene's frame count, not by a wait, so each lasts exactly its frames.

The scene player needs these three things added (section 11).

### H. The X strokes (336 to 380)

**Reason:** the shape you approved, now made of blood.
**Reference and source:** the download's beams, as approved: two strokes, both at once, 0.72 size, set back behind the target, turned to the camera.

The edits:
- **Frames 336 and 337:** a thin white-hot line, the only white of the burst.
- **From 338:** the beam's colour goes to dark crimson (0.4, 0.02, 0.03) with near-black edges. LightEmission 0, so it reads matte and wet-dark, not as fire.
- **Width:** the beam widens from a line to about 0.6 studs across the target, then thins as the blood leaves it. It is gone by 380, leaving the wound and the floor X.
- The fire petals that burst off the beams in take 16 are removed.

### I. The blood (336 to 420)

**Reason:** the body opening.
**Reference:** KJ.
**Source:** the pro "Blood" hit effect in your `Combat_System_Test_Place (1).rbxl` (a part with four emitters, dumped in `study/refs/finisher_blood/pro_blood_effect_dump.txt`), copied and edited.

What changes from the pro original:
- **Direction.** It throws blood in all directions at 5 to 14 studs a second. Ours is placed as four emitter groups at the X's four tips plus one at the crossing. Each tip group throws along its diagonal with a 15 to 25 degree spread, angled partly backward, away from the fighter.
- **Speed and hang.** The upper two groups launch faster, 25 to 35 studs a second, against 15 to 25 for the lower two. High Drag (6 to 9) slows them almost to a stop by 344, and gravity of -25 to -35 pulls the drops down from about 376. That is "fast out, slow away": full size in 0.13 s, then about half a second of hang, then the fall.
- **Colour.** Dark crimson (0.42, 0.02, 0.03) darkening to black-red (0.16, 0, 0.01) over life. The original's bright red (0.67 to 0.42) is too light.
- **Light.** Matte: LightEmission 0, Brightness 1.
- **Edges.** Hard. No soft mist, because the style is the stylised one (question 1).

The emitters and their textures, all from the catalogue:

| Emitter | Texture (id) | What it does |
|---|---|---|
| Tendrils | `new_blood_1` (120305267842656, a 4x4 flipbook of a jagged spurt that drips) | The main branching streams along the diagonals, 2.5 to 4 studs long. Its flipbook plays the spurt into drips by itself. |
| Arc sprays | `SpriteSheetBlood01` (124828774029460, 8x8, white so it takes our colour) | Curling arcs off the strokes' length, 1.5 to 2.5 studs. |
| Core | `blooddd` (18230541777, a radial burst) | One dense dark burst at the crossing, about 3 studs, on 336 to 344 only. |
| Drops | `droplets` (13273851924, a teardrop) | 30 to 60 drops at the tendrils' tips, 0.12 to 0.3 studs, stretched along their velocity, falling under gravity from 376. |
| Ink spots | the pro original's own droplet (134531274), tinted near black | KJ's black ink mixed into the red, about one in four of the drops. |

### J. The floor splats (378 to 570)

**Reason:** the drops landing.

Flat emitters on the floor plane, oriented to lie flat on it, fired from the markers as the drops arrive:
- mostly along the floor X's arms, within 3.5 studs of the centre;
- 0.6 to 1.6 studs across;
- textures: `blood_explosion_ground` (18763190680, a 2x2 splat that grows) and `poison_splatter` (128099270478317, a 4x4 set of splats that grow), recoloured to the same dark crimson;
- they stay to the end.

Splats that stay on the floor are the realistic kind of blood that could raise a game's rating. This is practice, so they are fine here, and they are the first thing to cut if the piece ever goes toward the game.

### K. The drips (268 to 326)

**Reason:** the stillness has a fuse.

Three single teardrop drops (13273851924):
- fired from their own markers at about 268, 290 and 308, from points on the hairline;
- each runs down the chest at about 0.5 studs a second for half a second, then falls;
- 0.1 to 0.15 studs, dark crimson, matte;
- the last is gone by 326.

### L. The burn (380 to 570)

**Reason:** the "burn" of Cross Burn, thin and late.
**Reference:** KJ's crater, with red embers that glow and cool.
**Source:** the download's own burning flakes (from its Up group), with the colours changed.

- 4 to 8 flakes a second off the wound and the floor X.
- Black flakes with dark-orange edges, 0.1 to 0.25 studs, rising slowly and tumbling.
- A thin smoke wisp off the chest: the realistic smoke layers again, dark grey, transparency 0.9, curling up behind the target. Barely visible.

### M. The landing dust (398 to 460)

Faint wisps where each piece or the body lands. Realistic smoke, transparency 0.9, low and flat, gone in a second.

### N. The blood-shake line (480 to 492)

8 to 12 teardrop drops fired from the right hand on the flick's marker, along the hand's arc. They land as small splats (layer J's textures, 0.2 to 0.4 studs) in a line on the floor.

---

## 7. Sound

These are your saved sound rules for this game (dry, single sounds, nothing stacked), applied to this move:
- One whole, designed sound per event. No stacks, and nothing piling up.
- Dry: no gore, splat, squelch or wet sources. Your rule is about punch and impact sounds. Blood makes the burst the place it is most tempting to break, so question 3 asks once.
- Dash and swing sounds soft, mostly under 2 kHz.
- Each sound's loudest moment sits on its event frame and ends when its picture ends.
- No digital silence while anything moves, except the card's deliberate silence.
- The burst is the loudest sound.

| Frame | Event | What it should be |
|---|---|---|
| 20 to 170 | The load | One low, dark tension swell, rising to the release and cut dead on 170. Not magical or shimmery. |
| 88 | The rear foot digs in | A short, quiet grit scrape. |
| 170 | Push-off and pass | One heavy, fast whoosh: the project's own heavy whoosh first (the one you chose this week for the string's last punch and the moves). Cut dead on 176. |
| 176 to 183 | The card | Silence. |
| 184 to 212 | Skid | One dry floor scrape that slows. |
| 222 and 248 | The target's two steps landing | Soft footsteps. |
| 230 to 336 | Under the stillness | A very quiet high ring, fading in. |
| 326 | Fists | One dry snap. |
| 336 | The burst | The loudest. Candidate A is your Cross Burn fire hit, the one you called the best. Candidate B is a heavy dry cut-impact. Candidate C is a deep dry thud-tear. You pick from a short A/B/C film, as you did for Moonburst's slice. |
| 380 to 570 | The burn | A low, quiet crackle, mostly under 2 kHz. |
| 398 to 420, or 425 and 452 | The landing | One dull thud (two in the collapse). |
| 480 | The blood-shake | One dry flick. |

**Where the sounds come from.**
- First, the project's own bank and the moments in `design/sound_moments.md`.
- Then Roblox's library, searched with plain words across all creators, 30 or more results deep ("heavy whoosh", "floor scrape", "dark rise", "bone crack", "body fall", "cloth flick", "ember crackle"). Recorded in Studio visit 1 and ranked with `verdicts.py taste`.
- Your notes on what works: Sonniss-built sounds land best, then downloads, then Roblox uploads. I pick by fit to the frames. The CLAP model names sounds; it does not judge them.

**When.** The sound is fitted after the bodies' timing has passed its checks, so the pacing is settled first.

---

## 8. Light and colour of the scene

**Why the set changes.** The references make the blood the only saturated colour in a grey frame. A colour grade cannot do that on its own: lowering saturation lowers the blood's too. So the greyness has to come from the set:

- **The sky.** Overcast instead of blue with white clouds. The scene sets its own Atmosphere and sky while it plays and restores them after:
  - Atmosphere density 0.35;
  - grey colour and decay;
  - a low, late sun;
  - a cool, dim ambient.

  These are starting values, set by eye in Studio visit 1.
- **The target.** A mid-grey dummy, about 0.42 with a slight cool tint. The Moonburst fifth plan found the same thing: on the near-white dummy every mark vanished and every glow washed it to cream.
- **The fighter** keeps his own avatar colours.
- **The grade.** Saturation -0.3 through the load and the stillness, back to -0.1 from the burst so the red keeps its colour, and a vignette from 0.35 to 0.45 through the load and the stillness. It is keyed on the camera (section 4).

**Acceptance on stills of frames 344, 400 and 560:**
- among the clearly coloured pixels (saturation over 0.4), at least 90 percent are red (hue within 20 degrees of red), excluding the fighter's own avatar;
- no pink, violet or yellow shape anywhere;
- the embers' orange covers under 1 percent of the frame.

---

## 9. Filming

**The capture limits.** This PC renders the play test at 9 to 13 frames a second, and the recorder stops at 30 seconds. At 9.5 seconds long, the move is filmed slowed in three takes and joined.

**The seams.** Particles are random on every run, so a seam is only invisible where no particle is alive. Both seams are placed where nothing random is on screen:

| Take | Frames | Speed | Seconds recorded | Seam and why it is clean |
|---|---|---|---|---|
| 1 | 0 to 250 | 0.15 | about 28 | Joined at 246, in the stillness. The skid dust dies by 240; the cracks and the wound are keyed props; the card ended at 183. |
| 2 | 240 to 340 | 0.10 | about 17 | Joined at 333, inside the impact frames, where the screen is a two-tone graphic. The last drip dies by 326. Slower, for the fist and the impact frames. |
| 3 | 328 to 570 | 0.14 | about 29 | The burst and everything after. If the ending grows past about 572, a camera cut is added near the end and a fourth take covers it. |

**What is checked before joining.**
- **Images per second, per take.** Every take must give at least 45 new images per scene-second over every second, and at least 30 in its busiest second (the burst). A take that falls short is filmed again slower. Take 16 gave 10 to 12 around the X.
- **The joined film:** under 5 percent repeated frames, and stills at the two seams (frames 244 to 248 and 331 to 335) that show no jump.

**How a take is filmed.** The scene player runs at full speed until 30 frames before the take, then slows to the take's speed. Everything that fired before is dead by then, which the check confirms. Each recording is copied out of the shared capture folder as soon as it stops.

**The cut.** The joined film is cut with `tools/scenefilm.sh` at real speed (60 frames a second) from the game camera. You cannot judge slowed takes.

**Extra films:**
- a side-by-side of the draw and dash beside the Rashomon frames;
- the burst beside KJ;
- the target's end beside its reference;
- the A/B/C film for the burst sound.

---

## 10. Checks before any film (all no Studio unless marked)

Every check runs on the bake. A check that reports 0 clips or 0 frames is a failure, never a pass.

**Each body:**

| Check | Tool | Pass |
|---|---|---|
| Rig proofs | the method's proofs | all pass |
| Wobble | `tools/wobble.py` | every part inside the pros' middle half: torso 0.7, head 1.4, right arm 3.2, left arm 3.0, legs 1.2 small reversals a second. Take 16's target legs were 9.6 and 10.8. If a designed beat (the jolt, the fist, the flick, the end) pushes a part over, the report names the beat and its count, and nothing may pass the worst tenth. |
| Knee in front, foot behind | `gold/anim/knees.py` | 0 frames over 0.12 studs |
| Legs keep time | `gold/anim/leg_timing.py` | inside the bank's values |
| No stops, no kinks | `gold/anim/smooth.py` | 0 stops between beats (take 16 had 5 and 7); the pieces or body after 450 to 500 are the listed exception |
| Flow | `tools/flowcheck.py` | fewer than 3 misses |
| Body numbers | `tools/bodystats.py` | inside the pros' range; each hand's travel in the release at least 5 studs |
| Limbs, floor, jumps | `tools/bodycheck.py` | no pair deeper than its limit, no sole under the floor, no stale-key jump, no frozen stretch except the listed one |
| Roughness | `flowcopy.jerk` | 0.03 to 0.06 |
| Leg tops never in the torso | method's socket check | every frame |
| Plant switches | method's switch check | no sole or leg top moves more at a switch than the move's own step plus 0.05 studs |
| Feet skating | method's skate check | none, except the skid's listed sliding frames (184 to 212) |
| Arms never twins | new, small | at every frame the arms differ by at least 8 degrees, and no two arm keys share a frame in the release |
| Weight over the support | new, small | hips' ground point within 0.3 studs of the line between planted soles, except the skid |

**Between the bodies and the camera:**

| Check | Pass |
|---|---|
| Two-body test (`tools/twobody.py`, which the Moonburst plan also needs: whoever writes it first, the other uses it) | at least 0.1 studs of clear air between any part of one body and any part of the other, on every frame including the pass under the card |
| Blood clear of the fighter | no blood emitter's reach comes within 1 stud of the fighter |
| The X can be seen | the chest X at least three quarters unhidden from the camera from 240 to 380, measured in Blender |
| The fighter's face | toward the camera from 212 on |
| Camera speed | no frame-to-frame speed change over 2.5 times, except the shake (336 to 346) and the hidden jump inside the card |
| White in the sky | nothing white alive after 190 except the burst's first 2 frames |
| Dust | no wisp under 0.85 transparency; no cloud covering more than a tenth of the frame |

**Sound:**
- the snap on 326 and the landing thuds present;
- the burst the loudest;
- no digital silence while anything moves, except the card.

**The film:** the frame counts in section 9.

**Side by side.** Each part is set against its reference on 10 frames-a-second sheets or denser, whole length, and the differences are listed: the draw, the dash and the arm spread against Rashomon; the card against Atomic Samurai; the impact frames and the burst against KJ; the end against its reference.

Only when all of this passes is the film sent to you. Then the `piece-reviewer` runs on it in the background, with the film, the sheets, this plan and the references, and none of my opinions.

---

## 11. Studio and no-Studio steps, in order

**No Studio:**

1. **The rig.** `q_rig.py` and its proofs, if not already written for the mobility moves.
2. **The setup script** that builds the master `.blend` with nothing posed: two rigs, the camera, the props, the reference camera with the Rashomon and TSB stills, and the markers' names.
3. **The tools both this plan and Moonburst need:**
   - the converter from the bake to the clip format the body checks read;
   - `tools/twobody.py`;
   - the two small new checks (twin arms, weight over the support).
4. **Keying in Blender.** Camera blocking, then the key-pose boards beside the references, then splining, then the life layer, then cleanup.
5. **The body checks.** Fix and re-run until all pass.
6. **The scene player** (`show/Scenes.client.luau`) gets:
   - props baked from Blender, with size and transparency;
   - Highlight cues for silhouettes;
   - the full-screen card layer, with images placed at a world point's screen position and frame-exact timing;
   - per-scene Atmosphere and sky, restored after;
   - the look track read from the bake;
   - a start-frame option for takes (full speed up to 30 frames before, then the take's speed).
7. **`tools/fx_crossburn.py`,** rewritten:
   - it reads the bake and its markers, with no frame constants;
   - it copies and edits the pro Blood effect and the download's beams and flakes as above;
   - it places every layer.
8. **The scene place,** built from the files as before.
9. **A joining tool** for takes at exact frames, with the frame-count report. If Moonburst's session has written one, I use theirs.

**Studio visit 1** (one window through `studio.ps1`, closed straight after, about 30 to 45 minutes):
- record the sound candidates;
- a texture board: every chosen texture on mid grey and on dark, matte, in real emitters (your note: particle looks are judged in Studio, not in Blender);
- set the overcast sky by eye;
- stills of the burst at Speed 0.02, to check the blood's look before filming.

**No Studio:** mix the sound and adjust the effects from the stills.

**Studio visit 2** (one window, closed after): film the three takes and check the frame counts before closing. Then cut, join and check, all without Studio.

---

## 12. Research and invention

**From research or measurement:**
- the timing (the pacing study of your videos and the nine heavy hits);
- the order cut, stillness, contrast frames, burst, hang, fall, mark, body last (all eight blood references agree);
- the blood's colour, hard edges and "fast out, slow away" (KJ, measured from the sheets);
- the card and the end in pieces (Atomic Samurai);
- the impact frames' construction (the vault note, read from three compilations);
- the draw and dash (your Rashomon frames);
- the skid's balance (a braking body: feet ahead, leaning back);
- the blood-shake motion (the iaido practice, chiburi);
- the striker moving little and the victim a lot (Armstrong, measured).

**My own invention:**
- the floor X of cracks that floods with blood and cools with embers;
- putting a blood-shake on an open hand;
- the cold card at the cut set against hot frames at the burst;
- hiding the camera's change of side inside the card;
- the overcast set;
- the drips as a fuse in the stillness;
- three dark afterimages in the dash.

---

## 13. What I am unsure of

- **The card.** Whether 8 frames hides too much of the dash. The fallback is 4 frames (176 to 179), with the camera's jump moved to its middle.
- **R6 pieces or a kneel.** Either ending may look stiff on R6 blocks. The pros' clips have few falls to measure against. I will block the end first and compare it with its reference before splining anything else.
- **Capture rate.** With many blood emitters alive, the PC may render well under 9 frames a second at the burst. Take 3's speed may need to drop to 0.1, which would mean a fourth take.
- **The blood textures at film size.** Hard-edged flipbooks can turn to mush at a distance. The visit-1 stills decide, and a texture that fails is swapped for the next from the same search.
- **The scene player's new features.** Highlights and the card overlay have not been used in these films before. They are built and tested on a small scene before the real one.
- **The shared rig.** Writing `q_rig.py` and its proofs is the biggest single step before any key. It is shared with the mobility moves, so it is written once.
- **What I cannot judge:** real-speed feel except from the joined film, and sound by ear.

---

## 14. Questions for you

**Answered 2026-12-11.** The owner picked all four recommendations, so the plan stands as written:
- stylised blood;
- the target comes apart;
- the burst's sound stays dry;
- the blood-shake stays.

This is practice, so I can start without answers. The no-Studio work that does not depend on them (the rig, the tools, the fighter's keys) can begin straight away. Where these questions are open, the plan uses my picks.

1. **The blood's style.** Stylised: hard-edged dark crimson and black ink, as in TSB's KJ (my pick, because it suits R6 blocks and the X, and it is the kind of blood Roblox counts as unrealistic). Or realistic: soft dark mist and fine spray that sinks, as in Sekiro's Isshin. Sheets of both are sent with this plan.
2. **The target's end.** It comes apart into its six parts that fall and scatter in the bloody X, as in TSB's Atomic Samurai finisher (my pick: the most brutal, and the body Roblox players know dying). Or it collapses to its knees and falls face down onto the X, as Isshin does. The old version threw it.
3. **The burst's sound.** Keep your dry-sounds rule even with blood on screen (my pick and the default). Or allow one wet layer for this practice piece only.
4. **The blood-shake** (beat 15) is my own addition. Keep it or drop it?

---

## 15. Rules I am going against, one line each

- **"Nothing frozen" / "alive holds":** the dead target lies still from about 450 to 500 on. A dead body that moves reads as a twitch, so the checks list it as the one exception.
- **The Repeat Mistakes Checklist's "keyed in Eclipse" and "started from one real clip":** both lines are out of date. The newer rules (Blender for all creating; learn R6 principles and animate from the video reference) win, as the Blender method also notes.
- **"References are the owner's own":** the two TSB moments were found by me, though they are the kind your rules count. The other references I found (Jujutsu Kaisen, Sekiro, Brutal Battlegrounds) were used for understanding only, under your newer rule that I find references myself.
