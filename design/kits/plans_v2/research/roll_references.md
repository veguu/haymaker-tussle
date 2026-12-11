# Trickster Roll (`TrkT` forward and its backward clip): reference study

Written 2026-12-07 as the reference step before the plan for the Trickster's Q, the Roll (`CombatConfig.Specials.FlipTrap`).
The owner has agreed that the backward roll is a second clip, one clip per direction, and that the move stays "short,
sharp and evasive". Nothing in the game was changed by this study. No Studio window was opened. The scratch work
(downloads, frame sheets, measuring scripts) is in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\`, and the downloaded videos are in
`%TEMP%\claude-yt\<video id>\`.

The code facts behind the timings below come from a sibling research file, `roll_facts.md` (same folder, written by
another step of this workflow). Where this study and that file overlap, that file is the source for what the code does,
and this one is the source for what the references do. Neither file was written to agree with the other in advance.

How to read the labels in this file:
- **[measured]** means read from key data with a script.
- **[observed]** means read by eye from dense frame sheets of footage. Sources at 30 fps are good to about plus or minus
  1-2 frames at 60. Sources at 25 fps are good to about plus or minus 2.
- **[my reading]** means a conclusion I drew. The planner may overrule it.

All frame numbers are at 60 fps. Frame 0 is the first visible change in the reference. For our own move, frame 0 is
the press, as in `roll_facts.md`. The references are examples to learn principles from. No pose, key or timing in here
is meant to be copied into a clip.

---

## 0. What the clips have to fit (from the code; details in `roll_facts.md` sections 1-2 and 4)

### The move's numbers

- **Startup:** 0.05 s. The body sets off on frame 3, which is where the clip's strike marker goes.
- **Speed:** a straight-line fall from 135 studs/s at set-off to 10 studs/s over 0.22 s. That covers 15.95 studs.
- **How the run steps at 60 fps:** each step uses the speed at its start, and the run ends 0.5 stud early. So the body
  is about:
  - 2.25 studs out at frame 4;
  - 6.3 at frame 6;
  - 9.7 at frame 8;
  - 12.4 at frame 10;
  - 14.6 at frame 12.
  - It **arrives at about frame 14**, not at frame 16 as a continuous curve would give. After that it coasts at about
    10 studs/s, dying away.
- **Dodge window on the server:** frames 5.1-14.1, counted from when the server gets the press. On the roller's own
  screen it therefore opens a little later than that.
- **Busy until frame 25** (0.42 s). The recovery is 9 frames.

So half the distance is gone by about frame 7. Everything after frame 10 is the body arriving.

### The two silhouettes the Roll must not look like

Measured in `roll_facts.md` 4.3:

- **The Sprint:** a held lean of 36-40 degrees forward, 4.8-5.2 studs tall, both fists forward, legs cycling in a loop
  of 25-32 frames.
- **The Shift dash:** has no clip of its own. It is the Sprint pose at full weight for 12-13 frames at very high speed,
  leaving at 75 studs/s.
- **The kit's own dash punch, `TrkDash`:** side-on, a 31-37 degree lean, 4.1-4.4 studs tall, the lead fist 4 studs out.
- **The old `TrkT`:** a full-height front flip about the waist. Its torso never goes lower than 3.0 studs, and nothing
  touches the floor from frame 8 to frame 20.
- **Lowest torso in the game so far:** no current clip puts the torso centre under 2.1 studs, or the whole body under
  about 4 studs tall.

### The Trickster stance

Measured in `roll_facts.md` 4.1. Both clips start and end in it.

- The chest is turned 54 degrees to the right, so the **left side leads**.
- The lead (left) hand is low and far forward, at about hip height and 2.4 studs out.
- The rear (right) hand is out to the right at chest height.
- The stance is 1.65 studs long.

### The owner's lesson that this study must answer

From the Jet Dash attempts. It comes from one piece, so it is evidence, not a rule. The vault note is
`56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, under "Related lesson" and "The
J5 rebuild failed review too".

- On J3 the owner said it "lacks oomph, reads like a leaning slide".
- Before that, about all the Q mobility moves, the owner said they "feel the exact same as the shift dash".
- What the note says went wrong:
  - the strongest pose came at the end of the speed build instead of at the push;
  - a punchy start was bolted onto a held outline;
  - so frames 10-31 still read as a slide.
- The note's advice:
  - every beat must change shape;
  - tuck a knee by rotating the leg at the hip and moving the hips, not by sliding the leg into the torso (that read
    as a limb through the body from other players' cameras).

---

## 1. Where I looked, and what came of each place

1. **The owner's VFX Reference Library**
   (`63 VFX Creation/VFX Reference Library.md`, the "Find by need" table and "References filed elsewhere"). I searched
   for roll, dodge, evade, tumble, flip, dive and the game names.
   - **No roll or dodge reference is filed there.**
   - The only nearby row is "Jump CROUCH". It is about showing a bent knee in R6 by moving the leg up into the hips.
     The J5 lesson above warns against exactly that from other players' cameras. Both are single-piece evidence; see
     section 7.6.
2. **Vault notes** (Grep first, then the matching lines only):
   - `08 Animation/03 Authoring/Spin and Whole-Body Rotation Moves.md`:
     - key a rotation on every frame;
     - the game must not also rotate the body;
     - a twist reads only with the limbs extended and apart, because a tucked blob does not read;
     - a turn that speeds up reads better than an even one;
     - a travelling clip needs its end offset handled.
   - `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash": early on, the upper body is pushed about
     45 % past the travel pose, then it settles about 18 % past upright. That overshoot is what reads as momentum.
   - `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's Inventory.md`, the "Rolls and
     flips" row: frontroll 9924289462, Backroll 9924280977, Backflip 125058504157908.
   - `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, as quoted above.
   - A Grep of `56 Field Notes` for roll found no Session Review about a roll or a dodge.
3. **The project's clip banks:**
   - `study/toolbox_anims/catalog.md`, "Dashes, rolls, runs and flips": roll? 0.70 s, Backroll 0.43, frontroll 0.57,
     leftroll 0.37, rightroll 0.40, Backflip 0.77, aerial backdash 0.65, Backdash 1.33.
   - All of them were measured with `measure_rolls.py` (the rig maths of `gold/tools/r6_clips.py`, sampled at 60 fps)
     and rendered from behind and from the side with `sheets_view.py` (a copy of `gold/tools/anim_sheets.py`).
   - `study/masterclass/out/clips.json` (168 pro clips) holds **no roll**.
4. **Roblox footage I found myself:**
   - Deepwoken roll and roll cancel (gdigqQcXOyg): **used**.
   - Deepwoken "perfect roll cancel" (VFY8-IoLmsE): **dropped**. The roll cannot be read in it; it shows parries.
   - An R6 dive roll made in Studio (YI1WSolYi_4): **used**.
   - An R6 side roll made in Studio (tMHlGgYLtqI): **used**.
   - The Arczi movement system (Bcwsu2qO1kU): **dropped**. It has no roll; its landing is only a crouch.
   - A TSB back dash (7EiNMif6Zpo): **dropped**. It is a dash with a streak, the body is upright, and it is too small
     and blurred to read the body.
   - Heroes Battlegrounds, Jujutsu Shenanigans and Type Soul: I found and studied **no roll footage** for them. As far as
     I could tell, the battlegrounds games use dashes, not rolls, which fits the TSB check, but that is not verified.
     Deepwoken is the Roblox game whose roll the v1 feel plan already names as the inspiration
     (`design/kits/ringout_q_feel_plan_v1.md`).
   - No Blox Fruits.
5. **Game mocap**, closest to our camera: the Vanilla Loop "Roll Dodge Dash Set" demo (q8tI3zUAJTM), shot from behind
   and above. **Used** for both directions.
6. **Real footage, for the physics:**
   - Endless Reference "Dive Roll" at real speed (WedVLbpG2ak), with its slow version (eEXZHiZo0j4);
   - a forward roll at real speed (4_j3lt4Jg0c);
   - Move With Mendoza's back shoulder roll (cxG9CGLhoPY; at tutorial pace, so its timing is not used);
   - Efficient Judo, ushiro ukemi (_g7rvsxTkz8).
7. **Craft analysis:** New Frame Plus, "Which Game Has the Best Dodge Animation?" (cdu5yLO9lkc), read from its
   transcript. It is paraphrased in section 6. Nothing is quoted.

---

## 2. The owner's toolbox rolls, measured (R6 key data)

General flaws, so none of these is a pose source:
- they are amateur uploads from 2022;
- every key is Linear, and the keys are sparse (4-8 frames apart);
- parts sink up to 0.5-0.96 stud under the floor;
- they are measured in clip space, with the root fixed (the game would move the body).

"Height" below is the body's whole outline from its lowest to its highest point. Standing height is 5.1.

### 2.1 frontroll (9924289462): 34 frames, a full 385-degree forward somersault, a pure pitch with no side tilt [measured]

- **f0-8, the lean-in.** The torso tips forward at an even 5 degrees a frame to 40 degrees, and drops 0.96.
  - Both arms swing forward to about 46 degrees, reaching ahead and down.
  - The legs split: the right leg goes 15 degrees forward and the left 30 back, as if the rear leg pushes.
  - Eight frames of slow lean before anything happens. **This is the slow anticipation a dodge must not have**
    (section 6).
- **f8-12, the dive.** It tips 40 to 80 degrees at 10 a frame. The right leg swings forward to 70 degrees (the tuck
  starts). The arms keep reaching, up to 83 degrees.
- **f12-20, over the top.** It tips 80 to 200 degrees at 14-16 a frame.
  - It is upside down (past 90 degrees) from f13 to f23.
  - The arms go overhead (95 to 170 degrees), as if posting the hands by the head.
  - The legs open out from the tuck to straight (+72 down to -5/-45), so **at f17-20 the outline grows again,
    to 3.85-4.96 tall, because the legs are pointing up.**
  - The head centre reaches the floor line at f19-20; the head goes half into the floor.
- **f20-24, the fastest part.** It tips 200 to 285 degrees at 21 degrees a frame, peaking at f22. The outline
  collapses to **2.80 tall at f22** (55 % of standing), the smallest of the clip. The arms come back down in front
  (to 35 degrees).
- **f24-30.** It comes up to 385 degrees and ends in a crouch, leaning 25 degrees forward with the torso sunk 1.3 studs.
  The right leg is far back (-55 to -85): a kneeling lunge.
- **The shape over time:** two dips with a peak between. The outline is 3.23 tall at f13, 3.85-4.96 at f17-20 with the
  legs up, then 2.80 at f22.
- **Speed of turn:** it speeds up through the roll (5, 10, 14-16, 21, then 17). The main 360 degrees takes 22 frames
  (f8-30).

### 2.2 roll? (9885943271): 42 frames, 329 degrees [measured]

- It starts already pitched 64 degrees with the arms forward.
- **It hangs at 1.5 degrees a frame through f6-12.**
- Its fastest turn is 13 degrees a frame around f19-24.
- The torso stays at standing height, with no torso translation; its smallest outline is 2.53 at f4.
- From the side it is a flip about the waist, not a roll along the floor, the same family as our old `TrkT`.

### 2.3 Backroll (9924280977): 26 frames, a 315-degree backward roll [measured]

- **The start pose:** it starts in frontroll's end crouch (pitched 25 degrees forward).
- **f0-6, the sit-back.** It tips back at 7.5 degrees a frame, from +25 to -20.
  - The right arm reaches forward (34 to 45 degrees), a counterweight.
  - The left arm swings back toward the floor (to -17), a posting hand.
- **f6-12, onto the back.** It tips back at 12.5 a frame, to -95. The arms sweep back past the head.
- **f12-18, over the top.** It tips back at 17.5 a frame.
  - The arms are overhead with the hands by the head (-110 to -175).
  - The outline grows to 4.4-4.96 tall at f14-17 as the legs swing up.
- **f18-22, the fastest part.** 25 degrees a frame. The body comes over the top and the arms come round in front
  (to 78-90).
- **f22-26, the landing.** It ends pitched 70 degrees forward, on its hands and knees, and holds while drifting
  0.56 back.
- **Speed of turn:** it speeds up all the way through (7.5, 12.5, 17.5, then 25). It is the fastest roll on file.

### 2.4 leftroll and rightroll (9924284859, 9924286912): not rolls [measured]

- Only a 5-10 degree side lean and an arm swing, then a hold after f12.
- The root does all the moving.
- Useful only as a warning: an R6 body that does not turn reads as a slide.

### 2.5 For contrast: Backflip, aerial backdash and Backdash [measured]

- **Backflip (125058504157908):** -360 degrees in 46 frames, fastest at 16.6 a frame (f29). A flip, not a roll.
- **aerial backdash (80112977402910):**
  - It tips back 43 degrees by f6 (7 a frame), then returns over 33 frames, with no turn.
  - This is the "lean back and glide" kind of evade. Our back roll must not look like this, and our Brake already does
    (see 7.8).
- **Backdash (109860685354124):** -720 degrees, a double flip in 1.33 s. Not relevant.

### 2.6 Rendered on the game's view [observed from my own renders]

Renders of frontroll, roll? and Backroll, from behind (`behind/rolls.jpg`, turn 0, tipped 15 degrees) and from the
side (`side/rolls.jpg`).

- **From behind, a straight somersault reads as:**
  - the outline shrinking;
  - then the legs and feet popping up above where the head was (frontroll f18-20);
  - then the outline coming back.
- It is symmetric, so nothing in the outline says "turning"; it reads as "down, legs flick up, up".
- From the side, the same clip reads clearly as a roll. **The game camera is behind, so the side view is the wrong
  judge.**
- From behind, roll? shows a V of arms and then the legs going up.

### 2.7 What to take as principle from the toolbox clips [my reading]

1. A roll that reads as a roll drops the torso 1.1-1.65 studs and turns along the floor. One that keeps the torso at
   standing height reads as a flip (roll?, old `TrkT`).
2. **The turn speeds up.** The fastest degrees come in the second half (frontroll 21 at f22, Backroll 25 at f20).
3. The outline dips twice, with the legs-up moment tall between the dips.
4. The arms go overhead or by the head while upside down, and back in front for the landing.
5. Their measured fastest turns (21-25 degrees a frame) are the ceiling of what is on file.

---

## 3. Roblox footage

### 3.1 Deepwoken roll (gdigqQcXOyg, DanVR "Deepwoken Academy"; the roll starts at 24.467 s, the first change after idle) [observed, 30 fps source, so plus or minus 1-2 frames]

The camera is in front and to the left of the character, three-quarters on. Which way the roll goes relative to the
body cannot be fixed exactly; it reads as a forward roll.

**Beat by beat:**

| Frames (60 fps) | Time in the video | What the body does |
|---|---|---|
| f0 | 24.467 | One arm is flung out to the side and up, palm outward. The body dips at once. A cyan sparkle trail starts. **No anticipation: the outline changes on the first frame.** |
| f2-4 | 24.50-24.533 | Tipped to about 90 degrees, head down toward the travel. Diving. |
| f6-8 | 24.567-24.60 | Flat at the floor, shoulder on the ground, legs up behind. |
| f10-14 | 24.633-24.70 | **Upside down, legs near vertical.** The clearest frame of the roll. |
| f16 | 24.733 | The legs fall over. |
| f18 | 24.767 | A low tucked ball. |
| f20-24 | 24.80-24.867 | Crouched, head coming up. |
| f24-46 | 24.867-25.23 | A low crouch held for about 0.35-0.4 s, rising only slowly at the end. |

- **The turn:** about 360 degrees in about 20 frames (f0-20), so about 18 degrees a frame on average, inside the
  toolbox clips' fastest turns.
- **Where the power comes from:**
  - the instant arm fling and dip on f0;
  - a dive that reaches flat in 6-8 frames;
  - the legs going straight up at f10-14;
  - then the abrupt arrival into a held low crouch.
- The roll itself is fast. The crouch is long, and that hold is what makes it read as weight stopping.

**What reads at real speed:**
- a flash of the arm;
- the body dropping out of its standing height;
- a moment of legs up;
- a crouch.
The tucked-ball frame (f18) is the least readable and lasts about one source frame.

**Principles to take:**
1. The outline must change on the press frame.
2. The legs-up moment is the "it rolled" frame and wants 4 or more frames.
3. The roll's own turn can be as short as about 20 frames.
4. The stop is held low; the body does not spring straight back up.

### 3.2 Deepwoken roll cancel (the same video, 50.50-50.83 s, front view) [observed]

- On the first frame, both hands are flung out to the sides and up.
- Then a crouch, then a spin back up into the stance within about 20 frames.
- **Principle:** a sharp two-arm fling is Deepwoken's way of saying "a movement action started", even when it is cut
  short.
- It also shows that their recovery can be cut, which fits our busy time of 25 frames being shorter than Deepwoken's
  full held crouch.

### 3.3 R6 dive roll made in Studio (YI1WSolYi_4, "Roll Animation (Roblox Studio)", The Long March; the roll starts at 2.60 s) [observed, 30 fps, front view, a small dark character]

- **Before it (2.2-2.57 s):** a run or jump with the arms out wide.
- f0-4: the body is flat and flying.
- f6-10: tips head down.
- f12-20: shoulder contact, legs up behind.
- f24-34: upside down, legs up.
- f36-46: a tucked ball coming over.
- f48-58: crouch, landing, rising.
- About 58 frames in all.

**What it shows:** an R6 body with no spine reads as a roll by:
- the whole torso turning;
- the legs going straight up;
- the arms out.
It is about three times too slow for us. At that pace the flat flying start and the tuck each last 10 frames and read
as floating.

**Principle:** R6 can read a roll, but only when the inverted, legs-up frame is clean. The slowness is the thing not
to copy.

### 3.4 R6 side roll made in Studio (tMHlGgYLtqI, "Left side roll", UnT1ck; starts at 4.517 s) [observed, 30 fps, front view, grey R6]

- f0-2: leaning.
- f4: tips sideways.
- f6-8: falling onto its side, one arm out.
- f10-14: on the floor.
- **f16-20: legs straight up, head on the floor.** The clearest frame.
- f22-28: the legs come over, one foot plants, arms wide, rising.
- f30-32: standing, one leg still out.
- About 30 frames.

**What it shows:** the v1 plan's fallback, "a dive and a sideways tuck", can read in R6 if it includes a legs-up frame.

**Principle:** whatever the axis, the legs-straight-up frame is what makes R6 read as "rolled over". The plain side
leans of the toolbox leftroll and rightroll do not.

### 3.5 Checked and dropped

- **TSB back dash (7EiNMif6Zpo):** an upright dash with a blue streak; the body is too small and blurred to read.
  What it does show is that TSB's evade is a dash, not a roll, the same family as our Shift dash.
- **Arczi Movement System (Bcwsu2qO1kU):** no roll. Its landing (20.5-20.9 s) is a plain crouch squat.
- **VFY8-IoLmsE:** the roll is not readable in it.

---

## 4. Game mocap from behind and above: Vanilla Loop "Roll Dodge Dash Set" (q8tI3zUAJTM) [observed, 30 fps]

This is a commercial mocap pack's demo, not Roblox. The camera sits behind and above the character, the closest of all
the sources to our game camera, so it is the main reference for **what reads from behind**.

### 4.1 Forward roll (starts at 13.42 s, after a push step at 13.38)

- f0-4: a dip, the head goes down, the arms reach forward and down.
- f6-8: hands down, hips over.
- f10: the legs come up in a V.
- f12-16: the legs are vertical, **a "candle"**.
- f18-20: the legs tip over to one side, over the shoulder: a diagonal, not a straight somersault.
- f22-26: down on the back and seat, legs splayed.
- f28-34: seated, rising, twisting.
- f36-44: crouch, rising to a low stance that faces the original way.
- About 36 frames from the dip to the crouch.

**From behind:**
- the head vanishes downward;
- the legs appear above it as a vertical stripe;
- the stripe topples to one side;
- the head comes back up.

The topple to the side is what tells the eye the body turned, rather than just ducked and kicked.

**Where its power comes from:**
- the push step just before;
- the legs going straight up fast (about 10 frames from the dip to the candle);
- the topple.

### 4.2 Back roll (starts at 28.383 s)

- f0: a blurred drop, sitting back.
- f2-4: low, tipping back toward the camera.
- f6: the legs rise.
- f8-10: the legs are straight up in a V.
- f12-18: the legs come over toward the camera, tucked.
- f20-24: lands on one knee, a hand out.
- f26-28: crouched, facing the same way as at the start, now nearer the camera.
- About 26 frames.

**From behind:**
- the body comes toward the camera;
- the legs swing up in the middle of the screen;
- the legs come over toward the viewer and fill more of the frame.

**What makes it different from the forward roll:**
- the first move is the hips dropping, not the head diving;
- the legs-up V arrives sooner (f8-10 against f12-16);
- it lands kneeling, still facing forward.

### 4.3 Principles to take [my reading]

1. From behind, the forward roll is read by the head vanishing and the legs appearing above it. The back roll is read
   by the body coming at the camera and the legs rising.
2. A diagonal roll over one shoulder reads as turning from behind. A straight somersault does not (compare 2.6).
3. The two directions differ in their first move: the head goes first forward, the hips go first backward.
4. Both directions keep their facing. The back roll ends looking the same way it started, which is what our no-key
   back roll needs: eyes on the enemy.

---

## 5. Real footage, for the physics

### 5.1 Dive roll at real speed (WedVLbpG2ak, Endless Reference; the load starts at 1.44 s; the slow version eEXZHiZo0j4 runs about 2x slower) [observed, 25 fps source, so plus or minus 2 frames; frames counted at 60 from 1.44 s]

- **f0-7, the load.** The arms swing back behind the hips and the knees bend.
- **f10-17.** The arms are thrown forward and the legs extend.
- **f19-26, the dive.** Near flat, the arms reach for the floor, the rear leg pushes. The feet leave at about f26
  (1.87 s).
- **f29-34.** The hands land and the legs are high behind.
- **f36-46.** The head tucks, a shoulder goes down, the legs go over bent. Upside down at about f41-48.
- **f48-55.** Over the back.
- **f58-67.** On the back, the legs coming down.
- **f70-79.** Seated, then crouching, one foot planted.
- **f82-103.** Rising.

**Where the power comes from:**
- the arm swing and the leg push send the body out flat;
- the roll then turns the travel into rotation: the hands take the weight, the head tucks, the hips go over;
- the long, low ending is the body bleeding off that speed on the floor.

Most of the ground is covered in the dive, before anything touches. That matches our run, which is fastest at the
set-off.

**Principles to take:**
1. The longest, flattest outline is the dive, and it comes at the push.
2. The hands touch first, then the shoulder, then the back, then the seat: a moving point of contact that rolls along
   the body.
3. The legs are bent while going over, and straight in the dive.
4. Its 0.44 s of load (f0-26) is a gymnast's run-up, not a dodge. **Do not take the load.**

### 5.2 Forward roll at real speed (4_j3lt4Jg0c; starts at 1.60 s) [observed, 25 fps]

- f0-17: a low lunge, the lead arm reaching.
- f19-31: the hands go down and the rear leg pushes.
- **f34-41.** The rear leg kicks up high, the head tucks, and the body goes over the shoulder. From the front this is
  a diagonal.
- **f41-50.** Upside down on the shoulder, the legs apart, one bent and one straight.
- f53-62: rolling along the back.
- f65-74: seated, one leg folding under.
- f77-94: crouched on one foot and one knee, a hand on the floor, rising.

**What it shows:**
- the lead arm reaching is how the roll is aimed;
- the rear leg's kick is what throws the hips over;
- the legs are apart while upside down, one bent and one straight. That outline is more readable than a closed tuck,
  and it is what the vault's Spin note asks for: limbs extended and separated.

**Principle:** the lead side reaches, the rear leg throws, and the legs are split while upside down.

**For the Trickster [my reading]:** the stance already has the left hand low and 2.4 studs forward. A forward roll
over the left shoulder starts from where the body already is.

### 5.3 Back shoulder roll (cxG9CGLhoPY, Move With Mendoza; tutorial pace, so only the order of events is used) [observed]

1. From a squat, the body sits back with the arms reaching forward (2.5-3.0 s).
2. On the back, the knees come to the chest and the arms go back by the head (3.17-3.5).
3. The legs go over with the head turned aside, over one shoulder, not over the neck (3.67-4.17).
4. The knees come down beside the head (4.33-5.0).
5. Kneeling on one knee and one foot, then rising (5.17-6.8).

**Principles to take:**
- the hips drop straight down first;
- the arms go forward, then back by the ears;
- the head turns aside;
- it lands kneeling.

### 5.4 Ushiro ukemi, the judo back breakfall (_g7rvsxTkz8, Efficient Judo; demo pace) [observed, 25 fps]

- 2.32-2.8 s: the arms go forward.
- 2.8-3.2: a deep squat, the arms crossed forward, the heels under the hips.
- 3.2-3.28: the hips land by the heels.
- 3.36-3.52: rolling back, the legs lift, the arms go forward and up.

**Principles to take:**
- the arms are held forward as a counterweight against the backward fall;
- the chin is tucked;
- the hips land close to the heels, so the radius is small.

**What it shows:** a backward roll is compact, the opposite of the long forward dive.

---

## 6. Craft principles: New Frame Plus, "Which Game Has the Best Dodge Animation?" (cdu5yLO9lkc), paraphrased

These are read from the transcript; the time ranges are given so the sections can be found. This is one analyst's
view, used as a checklist, not as an authority over the owner.

- **Ocarina of Time section (03:24-07:01).**
  - Dodges skip the usual anticipation and long follow-through; the character starts moving within a few frames.
  - For a dodge, function matters more than appeal.
  - Each direction should look distinct (the side hops are posed to stress their direction).
  - A dodge should fit the character's moveset: a flashy backflip is too much for a character who is not flashy.
- **Lords of the Fallen, 2014 (16:23-17:57).**
  - The animation must show the input at once.
  - The invulnerable stretch should line up with the visible evasion.
  - A lean-over delay before the safe frames is marked down hard.
- **Dark Souls and Elden Ring (12:01-15:07).**
  - Faster rolls feel better because control comes back sooner.
  - A heavy roll's thud gives it weight.
- **Sifu (51:24-52:47).** Small ducks and leans suit martial arts, but they lose clarity next to blocking.
- **Monster Hunter World (1:17:28-1:19:55).** Several ways out of the roll back into movement are a large part of
  why it rates highly.

**For our clips [my reading]:**
- the press must show on frame 1, before the set-off on frame 3;
- the most evasive-looking frames should sit inside the server's dodge window (f5-14);
- forward and backward must differ in their first beat;
- the end must hand back cleanly to the stance, and to the run if a key is held after the roll (the `free` marker).

The Trickster is a Jeet Kune Do kit, built to "hit on the way in" (`design/kits/pose_kit_styles.luau`). A roll is not
a JKD move, so how much flourish it carries is a fit question for the planner. Sifu's lesson cuts both ways:
- a small duck fits a martial artist but may not read as a dodge;
- the owner has already picked the real roll (`ringout_q_feel_plan_v1.md`), so the readability side wins.

---

## 7. Principles gathered, and what they mean for the two clips

### 7.1 Timing across the references (60 fps)

| Reference | First move to legs-up | Legs-up frames | Full turn done (crouch reached) | Rises by | Kind |
|---|---|---|---|---|---|
| Deepwoken roll | f10 | f10-14 | about f20 | about f46 (slow rise) | Roblox, forward |
| R6 dive roll (YI1WSolYi_4) | f24 | f24-34 | about f48 | about f58 | Roblox, forward, slow |
| R6 side roll (tMHlGgYLtqI) | f16 | f16-20 | about f28 | about f32 | Roblox, sideways |
| Vanilla Loop forward | f10 | f12-16 | about f36 | about f44 | mocap, forward |
| Vanilla Loop back | f8 | f8-10 | about f20 | about f28 | mocap, backward |
| toolbox frontroll | f17 | f17-20 | f30 | end | R6 keys, forward |
| toolbox Backroll | f14 | f14-17 | f22 | end | R6 keys, backward |
| Real dive roll (from take-off at f26) | f15 after take-off | about 7 | about f44 after take-off | about f77 after | real |
| Real forward roll (from the push at f19) | about f15 after the push | about 9 | about f46 after | about f75 after | real |
| **Our move** | press f0, set-off f3 | (to plan) | arrives f14 | busy ends f25 | |

**What the table says [my reading]:**
- The fastest references put the legs-up moment 8-10 frames after the first move and finish the turn by about f20.
  Our run arrives at f14 and busy ends at f25.
- So the Deepwoken and Vanilla Loop pace (legs up around f8-12, crouch around f18-20) fits our window nearly frame for
  frame.
- Every slower reference (the Studio R6 roll, the real rolls) shows what too slow looks like: floating, flat stretches.

### 7.2 A full roll, not a half roll

The v1 plan's start value is a half roll of about 180 degrees, and it says the references decide.

- **Every reference that reads as a roll turns a full turn:** Deepwoken about 360, the toolbox 315-385, the mocap and
  the real rolls 360. None shows a half roll.
- A half roll would leave the body upside down as the run arrives, with 11 frames to stand up. That would read as a
  fall, or as a bounce if it turned back.
- **Spread the 360 over the run and the landing.** Over about f3-19, that is about 22 degrees a frame on average,
  with the fastest frames near the top.
  - That is inside the measured range (Deepwoken about 18 on average; frontroll 21 and Backroll 25 at their fastest).
  - It is close to the old `TrkT` (19 a frame at its fastest), which turned fine but at full height.
- The warning in `roll_facts.md` 4.7 (40 degrees a frame) applies only if the whole 360 were squeezed into the 9-frame
  tuck of f5-14. The references never do that: they start turning on the dive and finish on the landing.

### 7.3 The outline dips twice, with a tall legs-up moment between [measured and observed]

- The frontroll's outline is 3.2 tall in the dive, about 4-5 with the legs up, then 2.8 in the tuck.
- Deepwoken, the Vanilla Loop and the real rolls all show the same order: flat dive, then a legs-up candle, then a low
  ball, then a crouch.
- **This disagrees with the v1 plan's "smallest and lowest for f5-14".** The clearest, most readable frame in every
  reference is the tall legs-up frame in the middle of the roll.
- The choice for the planner:
  - **keep a candle**, so the roll reads, as a short moment (about 3-5 frames, near f8-12); or
  - **keep the legs bent lower** (legs at about 50-70 degrees off the torso line, not straight up), lower but closer
    to a blob, which the Spin note says does not read.
- Because the owner picked the real dodge rather than "stay low", I lean to a short, legs-apart candle [my reading].

### 7.4 Over the lead shoulder, a diagonal [observed in Vanilla Loop, the real forward roll, the back shoulder roll; my reading for the Trickster]

- From behind, a diagonal roll makes the leg stripe topple to the side. That topple is the frame that says "turned".
  A straight somersault only says "down, legs up, up" (2.6).
- **Forward:** the Trickster's left side already leads, with the left hand low and out. Rolling over the left shoulder
  goes from the left shoulder to the right hip.
- **Backward:** the right foot and right side are behind. Sitting back over the right heel and rolling over the right
  shoulder, with the head turned to the left, keeps the left side leading and lands back in the stance.
- These sides are my reading. Which way the leg stripe leans in screen space for each side should be checked in the
  Blender render from behind, not assumed.

### 7.5 What touches the floor, and how high the body must be [derived from the R6 part sizes; my arithmetic]

- A real roll pivots on a contact point that moves along the body: hands, then shoulder, then back, then seat, then
  foot or knee.
- In clip space the root must rise and fall so that the lowest point touches the floor and never sinks. The toolbox
  clips sink up to 0.96 stud, and frontroll's head goes into the floor.
- **The torso alone** is 2 tall and 1 deep. Its lowest corner when tipped by an angle t is (|cos t| + 0.5 |sin t|)
  below its centre:
  - 1.0 standing;
  - 1.06 at 45 degrees;
  - 0.5 lying flat;
  - 1.06 at 135 degrees;
  - 1.0 upside down.
- **Upside down, the head decides.** The head sits 0.5 above the neck at the top of the torso and is 1 stud tall, so:
  - with the neck straight, the torso centre must be at least **2.0 studs** above the floor;
  - with the head pitched fully forward (chin tucked), it must be at least about **1.5**.
- A diagonal roll with a side tilt brings a shoulder corner down first, at about the same height. **Measure the lowest
  point on every frame** rather than trusting these round numbers.
- frontroll's torso at 1.35 is why its head sinks.

### 7.6 How R6 shows a tuck without a spine [my reading, from the measured clips and the vault]

R6 has one rigid torso, so the roll has to be carried by:
- the whole-body pitch;
- the legs rotating at the hips (frontroll's tuck is the legs at +70 to +72 degrees toward the chest, f11-14);
- the arms going overhead while upside down;
- the head pitching on the neck.

**On the bent knee there are two single-piece notes that disagree:**
- the library's "Jump CROUCH" row shows it by sliding the leg up into the hip;
- the J5 lesson says that slide (up to 1.4 studs there) read as a limb through the body.

For a roll, seen from behind and from other players' cameras, I would rotate at the hip and move the hips, keep any
slide small, and check every limb pair for overlap on every frame [my reading].

### 7.7 What makes the forward and the backward roll different [observed in mocap and real footage]

| | Forward | Backward |
|---|---|---|
| **First move** | The head and lead arm dive ahead; the outline gets **longer and flatter**. | The hips drop straight down toward the heels; the outline gets **shorter and rounder**. |
| **Arms** | Reach ahead to the floor, then overhead while upside down. | Thrown forward as a counterweight (against the travel), then back by the ears. |
| **Legs-up moment** | About 8-12 frames after the first move. | Sooner, about 6-10 (Vanilla Loop f8-10, Backroll f14-17 after a slow sit-back). |
| **Fastest turn** | The second half (frontroll f22). | Coming over the top (Backroll f18-22, 25 degrees a frame). |
| **Landing** | A crouch or kneeling lunge facing the run. | Kneeling on one knee and the other foot, **facing the same way as before**, toward the enemy. |
| **From behind** | The head vanishes, the legs rise ahead, the body moves away. | The body comes at the camera, the legs rise toward the viewer. |

### 7.8 How the Roll differs from the Sprint, the Shift dash, `TrkDash` and the Brake [measured, from `roll_facts.md` 4.3-4.6 against the references]

- **Tip:** the Sprint and the Shift dash hold 36-40 degrees, and `TrkDash` holds 31-37. The forward roll passes 90
  degrees within about 6 frames of the set-off and goes upside down. Nothing in the game today goes past 67 degrees
  (Jet Dash J5's peak).
- **Height:**
  - the Sprint and the Shift dash stay 4.8-5.2 tall, and `TrkDash` 4.1-4.4;
  - the roll's outline drops to about 2-3 studs in the dive and the tuck, rises briefly with the legs up, and lands in a
    crouch with the torso centre under 2.1, lower than any current clip.
- **Legs:** the Sprint cycles its legs. The roll has no stepping cycle: the legs push once, go up once and come down
  once.
- **Arms:** the Sprint has both fists forward and `TrkDash` one fist out. The roll's arms reach to the floor and then
  go overhead; they never hold a guard during the roll.
- **Rhythm:** the Sprint is a steady loop and the Shift dash is one held pose. The roll is one drop, one turn and one
  stop, and every 2-4 frames the outline changes. That is the answer to the J5 lesson: no beat holds its outline.
- **Against the Brake:**
  - the Brake leans back 24 degrees with the hips high and skids;
  - the back roll drops the hips at once with the arms forward and goes over.
  - The aerial backdash (2.5) is the Brake's family and is what the back roll must not become.

### 7.9 Where the oomph comes from: the sources the references share [my reading, each tied to a source]

1. **The press frame changes the outline** (Deepwoken's arm fling on f0; New Frame Plus on dodges with no wind-up).
   On our f0-2 the body should already be dropping and reaching. No 8-frame lean like frontroll's.
2. **The longest stretch comes at the push**, the set-off on f3-6 at 135 studs/s. This is the real dive roll's flat
   dive with the rear leg pushing, and the vault's Dash note (push past the travel pose early). Half the distance is
   gone by f7, so this is where the eye feels the speed.
3. **The legs whip over the top.** The turn speeds up into the second half (frontroll, Backroll; the Spin note: a turn
   that speeds up reads better). As the travel speed falls, the turning speed rises, so the energy visibly moves from
   travel into spin. A leaning slide never has this.
4. **The hard arrival into a low crouch, held briefly** (Deepwoken's held crouch; the Dash note's settle past
   upright; the heavy roll's thud). Our run arrives at f14. The crouch overshoots lower than the stance and then
   recovers by f25.
5. **The diagonal topple from behind** (Vanilla Loop), so that the turn is visible from the game camera.
6. **For the back roll:** the instant hip drop with the arms thrown forward, the fastest turn coming over the top
   toward the camera, and the kneeling landing facing the enemy.

### 7.10 A starting map of the beats onto our frames [my reading, for the planner to accept or change; not a key list]

**Forward** (set-off f3, the run's distance from `roll_facts.md` 2.2):
- **f0-3:** drop and reach. The left arm goes to the floor ahead, the head starts down, the rear leg loads. Visible on
  f1.
- **f3-6:** the dive. The longest outline, the rear leg pushing, about 6 studs covered. Tipped 60-100 degrees.
- **f6-11:** shoulder contact and the leg whip. The legs-apart candle at about f8-11, while the dodge window is open.
- **f11-15:** over and down. A short tuck, the legs falling. The turn is fastest here.
- **f14-19:** the landing. The run arrives at f14, and the body goes into a crouch below the stance as the coast at
  10 studs/s dies.
- **f19-25:** rise into the stance, or hand off at `free` to the run if a key is held.

**Backward** (no key, facing the enemy):
- **f0-3:** the hips drop toward the right heel, both arms are thrown forward and the chin tucks.
- **f3-7:** the seat and back take the floor, tipping back past 90 degrees.
- **f7-11:** the legs rise toward the camera, the hands go by the ears, the head turns aside.
- **f11-15:** the legs come over the right shoulder, the fastest turn.
- **f15-25:** a knee lands, kneeling and facing the enemy, then rising into the stance.

In both: the most evasive-looking frames (upside down, lowest) fall inside f5-14, the server's dodge window.

---

## 8. What this study changes or questions in the v1 plan (`design/kits/ringout_mobility_anims_v1.md` section 5)

1. **Half roll or full roll.** The references answer the plan's own question: a full roll, spread over the dive and the
   landing (7.2).
2. **"Smallest and lowest for f5-14."** The references show a tall legs-up moment in the middle; the planner must pick
   between the candle and a lower bent-leg outline (7.3).
3. **The arrival frames f13-16.** The stepped run arrives at f14 (`roll_facts.md` 2.2), so the landing beat should be
   keyed from f14, with the crouch absorbing the coast.
4. **The fallback "dive and sideways tuck".** The R6 side roll reference (3.4) shows a side roll can read in R6 if it
   has a legs-up frame. The toolbox side "rolls" (2.4) show that one without a turn does not. It stays a sound
   fallback only with a real turn.
5. **The old `TrkT`.** It turns about the waist at full height. Every reference that reads as a roll drops 1.1-1.65
   studs and touches the floor (2.7). The new clip should not keep the old one's height.
6. **The backward clip** needs the code to stop turning the body to face the run (`roll_facts.md` section 5). The
   references give no reason to fake a back roll by playing the forward clip with the body turned round: the mocap
   back roll ends facing the start direction, which is the point.

---

## 9. What I could not check

- **No footage of our own rig from the game camera.** How the roll reads from behind is judged from:
  - my renders of the toolbox clips (`behind/rolls.jpg`);
  - the Vanilla Loop demo's behind-and-above camera.
  Neither is our camera, distance or field of view. The plan should include a behind-camera film at real speed of
  the Blender bake before any judgement.
- **Precision of the footage.** All footage timings are by eye from 25-30 fps sources: plus or minus 1-2 frames at 60.
  Turn speeds from footage are averages, not peaks.
- **Deepwoken's direction.** The exact roll direction relative to the body is uncertain from its three-quarter view.
  How far the body travels during it could not be measured.
- **Other games.** No roll footage was studied for Heroes Battlegrounds, Jujutsu Shenanigans or Type Soul (section 1).
  The TSB clip was unreadable.
- **The back shoulder roll's transcript** was rate-limited (HTTP 429) and not retried. Only its visuals were used,
  and its pace is a tutorial's.
- **The shoulder sides.** Which shoulder each roll goes over for the Trickster, and which way the leg stripe leans
  on screen, is my reading. It must be checked in a behind render.
- **Floor heights.** The floor-clearance numbers in 7.5 are my arithmetic from the R6 part sizes, not a measured bake.
- **Not filed in the library.** None of the new references were filed in the VFX Reference Library, because this
  step was told not to edit other files. I suggest filing them under a new "Roll / dodge" need:
  - gdigqQcXOyg 24.467 s, 50.50 s;
  - q8tI3zUAJTM 13.42 s, 28.383 s;
  - YI1WSolYi_4 2.60 s;
  - tMHlGgYLtqI 4.517 s;
  - WedVLbpG2ak 1.44 s;
  - 4_j3lt4Jg0c 1.60 s;
  - cxG9CGLhoPY;
  - _g7rvsxTkz8;
  - cdu5yLO9lkc.

---

## 10. Sources, and how to regenerate the sheets

### Videos

All were fetched with
`powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\tools\yt.ps1" -Url https://www.youtube.com/watch?v=<id> -Frames -Every <s>`
into `%TEMP%\claude-yt\<id>\`.

| Id | What | Moment(s) used |
|---|---|---|
| gdigqQcXOyg | Deepwoken Academy (DanVR): roll and roll cancel | 24.40-25.25 s; 50.50-50.83 s |
| VFY8-IoLmsE | Deepwoken perfect roll cancel | dropped (roll not readable) |
| YI1WSolYi_4 | "Roll Animation (Roblox Studio)", R6 dive roll | 2.2-4.6 s |
| tMHlGgYLtqI | "Left side roll", R6 | 4.5-5.6 s |
| Bcwsu2qO1kU | Arczi Movement System | 20.5-20.9 s (landing only; no roll) |
| 7EiNMif6Zpo | TSB back dash | dropped (unreadable) |
| q8tI3zUAJTM | Vanilla Loop "Roll Dodge Dash Set" | 13.25-14.9 s (forward); 27.95-29.0 s (back) |
| WedVLbpG2ak / eEXZHiZo0j4 | Endless Reference "Dive Roll", real speed / slow | 1.20-3.16 s |
| 4_j3lt4Jg0c | Forward roll, real speed | 1.6-3.6 s |
| cxG9CGLhoPY | Back shoulder roll (Move With Mendoza) | 2.5-6.8 s |
| _g7rvsxTkz8 | Ushiro ukemi (Efficient Judo) | 2.3-3.6 s |
| cdu5yLO9lkc | New Frame Plus, dodge animation comparison | transcript; sections cited in 6 |

WedVLbpG2ak's video download failed inside the helper. It was fetched separately with
`yt-dlp -f 134 -o video_lowres.mp4` in its folder.

### Frame sheets

Made in the scratch folder with
`sh sheet.sh <video> <start s> <duration s> <fps> <columns> <out.jpg> [tile width]`. That is ffmpeg with fps, scale,
a time label taken from the source timestamp, and tile. Use `-fps_mode vfr`; this ffmpeg build does not know `-vsync`.

The sheets:
- `dw_roll1.jpg`, `dw_roll2.jpg`, `dw_zoom.jpg`, `dw2_roll.jpg`;
- `r6roll_dense.jpg`, `sideroll_dense.jpg`;
- `vl_dense_13.25.jpg`, `vl_dense_27.95.jpg`;
- `dive_rt_dense.jpg`, `fwdroll_dense.jpg`;
- `bsr_demo.jpg`, `ukemi_dense.jpg`;
- `tsb_bd.jpg`, `arczi_land_dense.jpg`.

### Toolbox clips

- **Numbers:** `measure_rolls.py`, run with Blender 5.2's python:
  `python -I measure_rolls.py <repo root> rolls_measured.json`. The table output is in `rolls_measured.txt`.
- **Renders:** `sheets_view.py`, a copy of `gold/tools/anim_sheets.py` with the view set from environment variables:
  - `TURN=0 TIP=15` for `behind/rolls.jpg`;
  - `TURN=90 TIP=0` for `side/rolls.jpg`.

### Vault notes used (paths inside the vault)

- `63 VFX Creation/VFX Reference Library.md`
- `08 Animation/03 Authoring/Spin and Whole-Body Rotation Moves.md`
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`
- `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's Inventory.md`
- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`

### Project files read

- `design/kits/ringout_mobility_anims_v1.md` (section 5)
- `design/kits/ringout_q_feel_plan_v1.md` (the Roll)
- `design/kits/plans_v2/research/roll_facts.md`
- `src/shared/Core/QShape.luau`
- `src/shared/Config/CombatConfig.luau` (`FlipTrap`)
- `src/shared/Config/AnimClips.luau`
- `src/client/Controllers/AnimController.luau`
- `design/kits/pose_kit_styles.luau` (the Trickster stance)
- `study/toolbox_anims/catalog.md`
- `study/masterclass/out/clips.json`
