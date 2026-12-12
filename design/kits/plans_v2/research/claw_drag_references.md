# Beast Claw Drag (`BstT`, its dragging loop and the caught fighter's half): reference study

Written 2026-12-07 for the rewrite of `design/kits/ringout_mobility_anims_v1.md` section 3. This is the REFERENCE half
of the research. The code half is the sister file `claw_drag_facts.md` in this folder (the run frame by frame, the
carry, the claws' reach, the pipeline). Code numbers are not repeated here except where a principle needs them.

The owner's agreed starting points for this piece (section 8 answers, 2026-12-07):
- BstT is keyed as a **pair**: the Beast and the caught fighter are keyed together;
- the carry gets its own **dragging loop** clip;
- otherwise there is one clip per move;
- both bodies are keyed quickly and shown side by side in one film (Q5): **all fours**, and the **low lunge with one
  claw raking a groove**.

The owner's newest rule (2026-12-07, universal): "focus 90% of our power on planning and the rest can do execution once
we have planned to perfection. our plans must be ambitious to the highest degree, no cut corners." The sister move's
lesson (Jet Dash J3, `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`): "animation
lacks oomph, reads like a leaning slide", and all the Q moves "feel the exact same as the shift dash". So every
reference below is read for three things:
- where its power comes from;
- what still reads from a camera behind the body at real speed;
- the principle to take.

References are examples to learn from, never poses to copy.

**Conventions.**
- Frames are at 60 a second. For each reference, frame 0 is a named moment in that video. Sources at 24, 25 or 30 fps
  were converted, so a number from them is good to about plus or minus 2 frames (plus or minus 2.5 for 24 and 25 fps).
- "Lean" is the torso's tip from upright, in degrees. "Top" is the highest point of the body, in studs above the floor.
- "Back width" is the body's width seen from behind; "side length" is its length seen from the side.
- Body numbers for R6 clips were measured with forward kinematics over the game's joints (`gold/tools/r6_clips.py`).
  Body numbers for videos are read by eye from frame sheets and are approximate.
- "Mine" marks my own reading or invention. Everything else is measured or seen.

---

## 0. The questions this study answers

1. What makes a low, claw-driven lunge read as **driven by the claws** rather than as a leaning slide, from the game's
   camera behind the body, at real speed?
2. For each of the two bodies to be keyed (all fours; low lunge with a claw groove), what does the reference evidence
   say about its shape, its rhythm and its weak points on an R6 rig with these claws?
3. What does a body look like when it is dragging someone at an even speed (the dragging loop)?
4. How does the caught fighter behave in good pair work: when it reacts, what it does, where it is seen?
5. How do the Claw Drag's silhouette and timing differ from the Sprint, the Shift dash and the Beast's own R move (the
   Maul), which already rakes and carries someone at the same 0.13-second beat?

How I will know each is answered: each has a principle in section 5 that names a measurable check (a height, a frame,
a place on the screen), and each principle names the references it comes from.

---

## 1. Sources and how they were read

**The owner's references first.** The vault's `63 VFX Creation/VFX Reference Library.md` ("Find by need" and
"References filed elsewhere") gave these rows that fit a low claw lunge that drags someone:
- "Dash FEEL": Jinwoo `Dbm6SBghSTk` and `IrHTT2IEKpE`, which holds the Ant King's claws-dug skid at 1:41-1:45;
- "Heavy brawler": Armstrong `TTxAlkD-xDI`, Raiden dragged along the floor at 3:09.6-3:11.4;
- "Dash pose": the low lunge `xMybWUghySg` and others, noted as "torso ~50 deg forward and LOW, front leg IN FRONT of the
  torso";
- Garou `zP6MFM_SamU` (travelling as a pair) and TSB Garou `55k1FFlAheI`;
- the twelfth batch, claws: Marani `oRNGQYBS8Rs`, an R6 claw model with a "long ground rake". The owner's words on it:
  "the claws shouldnt be in the center, they are from the fingers or knuckels", "curve inwards";
- Wolverine "Savage Claw" `2NYfQWb3mnY`, four slashes about 0.27 s apart.

**The project's clip bank.** These were measured with the scratch script `measure_game.py` (section 9):
- the game's own Sprint, BstStance, BstDash, the old BstT (the Pounce), BstHit1 and BstR;
- the toolbox clips found by `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's
  Inventory.md` under dash and low moves, including its open-source pro pairs "Shadow" (attacker and victim).

**Found myself.** I read these with the owner's YouTube helper (`yt.ps1 -Frames`) and with dense ffmpeg frame sheets
viewed as images:
- JJS "most accurate WOLVERINE moveset" `VXHENr67QZ8` (640x360, 30 fps);
- JJS "MVC2 Wolverine" `j4wa8t2bj0g` (854x480, 30 fps);
- cheetah super slow motion `B4nd9GF1dRg`, with Hudson, Corr and Wilson 2012, J Exp Biol 215:2425
  (doi:10.1242/jeb.066720);
- the Guinness record for the fastest 100 m on all fours, `F3h0AkNNP70` (Kenichi Ito, 15.71 s, 25 fps);
- a quadrobics rotary gallop, `RZlvWpeC208` (30 fps).

Section 4.16 lists what was searched and dropped.

**Vault notes used** (cited by path inside the vault):
- `63 VFX Creation/VFX Reference Library.md`;
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash";
- `08 Animation/03 Authoring/Animating Creatures and Monsters.md`, "Quadrupeds";
- `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's Inventory.md`;
- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, the last two sections;
- `56 Field Notes/Session Review - Beast claws, stance and claw string (2026-12-06).md`, the only session review about
  this kind of piece. It covers the claws' face and the stance verdicts.

---

## 2. The baselines: what the Claw Drag must not look like

Measured from the game's clip tables (forward kinematics, every frame). The sister file's sections 5.3-5.5 have the
full tables.

- **The Sprint** (`AnimClips.Sprint`, a 32-frame loop, a step every 16 clip frames):
  - lean 36 to 40, top 4.78 to 5.18;
  - back width only 2.69 to 2.93, because the arms are swept back behind the body (the shoulder keyed at about 160
    degrees, a trailing-arms run);
  - side length 4.40 to 5.57;
  - legs swinging about 72 degrees each way, head tipped back 28 degrees to look up the road;
  - no holds anywhere: an even cycle.
- **The Shift dash** has no clip of its own. It shows the Sprint (with M1 held, `DashLean` holds BstDash at frame 15).
  It is one smooth taper at about 250 studs a second on average: faster than every part of the Claw Drag (peak 148,
  average 47). **The Claw Drag cannot look stronger through speed. Its difference has to be rhythm and shape.**
- **BstDash** (what the Claw Drag plays now): lean 16 to 38, top 4.65 to 4.84, back width 3.33 to 4.28, side length
  3.61 to 5.91. That is the Sprint's outline with a punch in front. It is why the move reads as "the dash".
- **BstStance** (the start and end): lean 15 to 17, top 4.81 to 4.84, back width 3.80, side length 4.33. The hands are
  at a height of 2.97 to 3.12 and 1.67 to 2.54 in front, with the claws up in front of the chest.
- **The old BstT** (the Pounce, which the new clip replaces under the same name): lean 10 to 41, top 4.28 to 5.41.
- **BstR, the Maul's swing**: lean 17 to 34, top 4.39 to 4.84, back width 3.03 to **6.12**. That is wide slashing
  arms at chest height. The Maul's code plays alternating "Left" and "Right" claw swings every `RakeSeconds` = **0.13
  s**, the same beat as the Claw Drag's bites (`CombatConfig` Maul: 4 rakes, DragPush 52, Behind 3.5).

**What this means.** Every clip the Beast has today stands between 4.3 and 5.4 studs tall with the hands at or above
the hips. The Sprint and the Shift dash share one outline: an upright wedge about 5 studs tall, leaning 36 to 40, arms
trailing. The Maul already owns "claws swinging at chest height every 0.13 s while dragging someone". The Claw Drag's
own territory is therefore:
- **low**: a top a full stud or more under the Sprint's 4.8;
- **hands down**: claws at the floor, below the hips, not trailing behind and not slashing at the chest;
- **uneven rhythm**: three hard beats with floats between, then a held skid, not an even cycle.

---

## 3. The R6 Beast on its claws: the geometry, worked out (mine, to check in Blender)

The rig's joints (`gold/tools/r6_clips.py`):
- the shoulder pivot is 0.5 above the torso's centre, at the torso's side, and 1.5 above the end of the arm;
- the hip pivot is at the bottom of the torso, 2.0 above the sole;
- shoulder pivot to hip pivot, along the torso, is 1.5 studs.

The claws (`design/kits/beast_claws.py`, sister file 6.1):
- the middle blade's tip is 1.9 past the end of the arm, so about **3.45 studs from the shoulder pivot**;
- R6 has no wrist and no elbow. The arm and the claws are one rigid strut of 3.45 studs. The leg is a rigid strut of
  2.0.

**What that does to "all fours".** The front "legs" (arm plus claws) are 1.7 times as long as the hind legs.
- With the claw tips straight under the shoulders, the shoulders would stand 3.45 up and the hips at most 2.0: the
  body would tip **backwards**, like a creature on stilts. That reads as neither a cat nor a wolf.
- To bring the chest down level with the hips, each arm must reach **forward**:
  - torso level (lean 90), legs straight down: the torso's centre is at about 2.0, the shoulders at 2.0, and the claws
    meet the floor at about 55 degrees from vertical, **2.8 studs in front of the shoulder, 3.3 in front of the torso's
    centre**;
  - torso tipped head-down to lean 100 (the human record runner's shape, hips above shoulders): the shoulders are at
    about 1.75, and the arm is at about 60 degrees, 3.0 in front of the shoulder;
  - legs angled back 30 degrees so the feet trail (the owner's knee rule, below): the hips drop to about 1.73, and
    everything else drops with them.
- The resulting outline (mine, from these numbers):
  - **top about 2.5 to 3.1 studs** (the torso's back at about 2.5, the head at about 3.1 if it is turned up to look
    forward), against the Sprint's 4.8 to 5.2: **about half the height**;
  - **side length about 4.8 to 5.5** (rear sole to claw tips);
  - **back width about 4** (the arms sit outside the torso's 2 studs).
- The torso is keyed about 1.0 to 1.3 studs below the root. The pro victim clip Shadow2-1 keys its torso 2.7 studs
  down (section 4.10), so this is inside what pros do.

**What that does to the carry.** The caught fighter's root is held 3 to 3.5 studs ahead of the Beast's root (sister
file 6.4).
- On all fours, the claws strike the floor about 3.3 in front of the torso's centre: **inside the caught fighter's
  feet**.
- In the low lunge, the claws' floor reach ends at +2.0 to +2.4 (sister file 6.2): just behind the fighter's rear heel.
- So in the dragging loop the all-fours body cannot reach forward under its catch. It must:
  - rake to the **sides**, outside the fighter's width (claws beyond about 2 studs from the middle);
  - or shorten the reach, which lifts the shoulders out of all fours;
  - or have the caught fighter's half keyed to drape over the claws (section 5.6).
- This is the biggest geometric difference between the two bodies.

**What the owner's knee rule does to "all fours".** The rule: "please NEVER have the foot in front of the knee". The
top of an R6 leg is its knee. The owner allows exceptions only when "super stretched".
- A real gallop's "gathered" phase brings the hind feet forward under the belly. Every quadruped reference below does
  it.
- On a rigid R6 leg, a foot swung forward under the belly reads as a straight leg landing on its heel: exactly what the
  owner rejects.
- `LiveLegs` leaves the legs alone once the chest is past about 53 degrees (`Core/Legs.bend`, `share(torso.UpVector.Y,
  0.6, 0.85)`), so the game will not correct it either way. Whatever is keyed is what shows.
- **Principle (mine, from the rule and the references):** on R6 the gather is sold by sliding the **hips** forward over
  feet that stay behind them (move the whole leg, tilt it so the foot trails). It is never sold by swinging the feet
  forward.

---

## 4. The references, one by one

### 4.1 JJS Wolverine, the claw groove dash, from behind: `VXHENr67QZ8` 3:21.80-3:23.60

**Why it matters.** This is the closest thing found to the "low lunge with a claw raking a groove" body, and it is filmed
from a battlegrounds camera behind the player. It is a Roblox game the owner lists. It comes from a fan moveset
("Dudubibi", 640x360, 30 fps), so the bodies are small on screen: hand detail is not readable, but body shape and timing
are.

**Beat by beat** (frame 0 = 3:21.80):
- **Frames 0 to 6, the drop.** At frame 2 the body twists and drops. It is in a low crouch by about frame 6: 2 source
  frames, so about 4 frames at 60. The drop is near-instant.
- **Frames 4 to 12, the loaded hold.** A low crouch with the right hand down at the floor beside the body. The body is
  nearly still for about 8 frames.
- **Frames 14 to 28, the drag.** About 0.27 s of travel. The body stays low, and the hand is dragged along the floor
  beside the lead foot. Behind the hand a thick yellow streak (the groove) is drawn along the floor. Within a few frames
  it resolves into **three parallel scratch marks that stay on the floor for more than a second** (60+ frames).
- **Frame 30, the upward rake** into the target, with sparks.
- **Frames 34 to 46.** A spark burst; the victim is lifted over the attacker.
- **Frames 48 to 66, a hold of about 0.33 s.** The victim is held up, close.
- **Frames 68 to 84, the throw.** The victim flies off from frame 88.

**Where the oomph comes from.**
- The **contrast between a still, low, loaded body and a fast travel**: the 8-frame hold before the drag is what makes
  the drag read as released.
- The **groove**: the floor itself records the force, and the record stays after the body has gone.
- The **lift of the victim** over the attacker's head: the light body moves a lot, so the heavy one looks strong.

**What reads from behind at real speed.**
- The groove is the strongest read of all. A bright line grows from the hand back toward the camera, then three
  scratches stay.
- The body is a small, low shape. Its arm is barely visible, but the line it draws is unmissable.
- The victim rising above the attacker's silhouette is the second read.

**Principle.**
- From behind, a claw on the floor reads through **the mark it leaves growing toward the camera**, not through the hand.
- The body should be low and nearly still for a short loaded beat, then travel.
- The mark outlives the move by a second or more.

(The groove is an effect, not body keying. It belongs to the effects plan. It is listed because the body must put the
claw tip exactly where the groove is drawn, every frame of the drag.)

### 4.2 JJS Wolverine, the same move from the side: `VXHENr67QZ8` 3:26.70-3:28.47

**Beat by beat** (frame 0 = 3:26.70):
- **Frames 0 to 10, the drop.** A drop into a deep, near-horizontal lunge. The torso is close to level and the front
  knee well forward.
- **Frames 12 to 24, the travel.** The claw hand is low by the hip, trailing a yellow streak. The body is held low and
  does not bob.
- **Frame 26, contact**, with a burst. Frames 26 to 44 were not read frame by frame (the burst covers the bodies).
- **Frames 44 to 64, a glued pair, about 0.33 s.** The attacker's head is at the victim's chest. **The victim is
  folded forward over the attacker**, draped over its back and shoulders.
- **Frames 66 to 74, a downward rip.** The victim is thrown on frames 76 to 82.
- **Frames 84 to 106, the held recovery.** The attacker stays in its low crouch for about 0.37 s after the throw.

**Where the oomph comes from.**
- The depth of the lunge (the torso near level).
- The victim's fold over the attacker, which shows the impact through the light body.
- The held low crouch after the throw: a long heavy aftermath.

**What reads from the side.** The lunge's flat line is a completely different shape from a run, and the trailing claw
is visible. This camera is not the game's, but it shows how the pose is built.

**Principle.**
- The **victim is keyed to the attacker's body**, folded over it, not left standing a step ahead.
- The **recovery is held low** after the release rather than popping up.
- The travel itself is a held shape. The drama is in the release before it and the rip after it.

### 4.3 TSB Garou, the dash that carries its victim: `55k1FFlAheI` 0:04.50-0:05.00 (owner's reference)

1080p, 60 fps, the battlegrounds camera behind the player. This is the best-measured reference here.

**Beat by beat** (frame 0 = 0:04.50):
- **Frames 0 to 4:** a white start ring at the feet.
- **Frames 6 to 16:** the travel, about 10 to 11 frames, leaning, with the coat streaming back.
- **Frame 18:** contact.
- **Frames 20 to 30:** the pair glued and travelling together.
- **Frame 30:** a hit flash. Then M1s, with the victim kept about a body width ahead.

**Where the oomph comes from.**
- The near-instant start (a 4-frame ring, then full travel).
- The **glue**: from contact on, the two bodies move as one unit, with no gap opening and no catching up.

**What reads from behind.** **The victim's head and shoulders show above the attacker's head.** Two silhouettes
stacked, the caught one higher, read as "carried" at once.

**Principle.**
- In a carry, the two bodies are one moving shape.
- The caught body must show above or beside the carrier's silhouette from behind. With the Beast on all fours (top 2.5
  to 3.1) a standing victim shows entirely. With the low lunge (head at about 4.3, sister file section 7) the victim's
  head and shoulders show.
- In either case **the victim is the part of the picture the camera sees best**, so its half of the pair carries much of
  the read.

### 4.4 Marani's claw ground rake: `oRNGQYBS8Rs` 0:04.60-0:06.50 (owner's claw reference)

An R6 claw model (the owner's reference for where the claws grow from). 640x360, 30 fps.

**Beat by beat** (frame 0 = 0:04.70, the landing):
- **Frames -6 to -2:** falling.
- **Frame 0:** lands in a crouch, with a ground ring.
- **Frames 2 to 36, a loaded low crouch (about 0.57 s).** One claw rests **on the floor**, one knee near the floor.
  Still and readable.
- **Frames 38 to 40, the travel.** It happens in 1 or 2 source frames (2 to 4 at 60), a smear or near-teleport. A
  jagged white streak rakes the ground along the path.
- **Frames 42 to 72, the arrival, held about 0.5 s.** A low crouch with the claw arm extended forward. The streak fades
  over about 24 frames and leaves scratches on the floor.
- **Frame 86 on:** a second ground slash and a vertical wave (to about frame 108).

**Where the oomph comes from.** Entirely from contrast in time:
- about 34 frames of loaded stillness;
- 2 to 4 frames of travel;
- 30 frames of held arrival.

The body barely animates during the travel. The power is the jump between two still poses, and the mark on the floor
between them.

**What reads from behind.** The ground streak, and two low poses at two different places on the screen.

**Principle.** This is the vault's dash principle in its purest form: "a still readable load, a near-instant release, a
long heavy aftermath; effects at the ENDS of motion". With the claw **already on the floor during the load**, the claw
reads as the cause of the release.

For the Claw Drag:
- the 6-frame set-off is far shorter than Marani's 34, so the load can only be a pose reached by frame 3 to 4 and held
  for 2 frames;
- the claw should be on the floor by frame 5 (as the plan has it), not arrive with the push.

### 4.5 The Ant King's claws-dug skid: `IrHTT2IEKpE` 1:41.9-1:45.9 (owner's "Dash FEEL" reference)

Anime, 24 fps. It holds two moments.
- **1:42.08-1:42.33 (about 15 frames at 60), a brace.** Wide and low, the claws spread near the floor.
- **The skid** (frame 0 = 1:44.97):
  - before it, 1:44.34-1:44.80 (about 28 frames), the body is bounced upright with the legs scrambling;
  - **frames 0 to 55, the SKID (about 0.91 s), held.** The body is nearly horizontal and low, the head forward-down.
    **One clawed arm reaches FORWARD and is dug into the floor in front**, the legs folded under, the wings back. The
    pose holds with only small vibrations. A camera streak, flying rocks and a floor-level dust wake carry all the
    motion.

**Where the oomph comes from.** A held, braced shape that the world streams past: the effects move, the body holds.

**What reads from behind.** The low horizontal mass, the arm out in front, and dust thrown back toward the camera.

**Principle.**
- **A skid is a held braced shape, not an animation.**
- The claw goes **forward** to brake: the opposite of a bite, which lands forward and rakes **back**. That opposite
  direction is what tells "driving" from "braking" at a glance.
- The plan's skid (both claws planted in front, frames 29 to 45) matches this. The sister file 6.3 measured that a claw
  planted at the front of its reach on frame 29.4 stays within reach until about frame 38 to 42, or the whole skid with
  a 4.1 span. So the claws can stay dug for most of it.

### 4.6 Raiden dragged along the floor: `TTxAlkD-xDI` 3:09.6-3:11.45 (owner's "Heavy brawler" reference)

29.97 fps. Frame 0 = 3:09.6.
- **Frames 0 to 36:** flung.
- **Frames 41 to 111 (3:10.28-3:11.45):** he skids along the floor on his back and side. A hand and his sword scrape
  the floor, throwing blue sparks and a smoke trail.
- **Frame 96 on:** he rises into a crouch while the slide finishes.

**Where the oomph comes from.** The **resistance**: a body that scrapes along the floor shows how hard it was sent, and
the scraping contact points make the sparks and smoke.

**Principle.**
- A dragged or carried body keeps **a contact point scraping the floor** (feet, a hand) to show it is being forced along
  against its will.
- For the caught fighter's half: its feet (or toes) trail on the floor during the carry rather than hovering. That is
  the victim-side equivalent of the Beast's claw groove.

### 4.7 JJS "MVC2 Wolverine", the Berserker Barrage: `j4wa8t2bj0g` 1:37.90-1:41.00, and the side view 1:43.47-1:46.40

854x480, 30 fps, the camera behind. The move's own caption: "DASH FORWARD SLASHING RAPIDLY ... ENDING IN AN OVERHEAD
SMASH".

**Beat by beat** (frame 0 = 1:37.90):
- **Frame 0:** a twist start.
- **Frames 0 to 28:** about 0.47 s of running to the first slash.
- **Frames 28 to 180:** slashes alternating sides every 0.13 to 0.2 s (8 to 12 frames). Each one draws a long white
  line across the frame **at a new diagonal**.
- The victim is carried glued, about one body ahead, its head visible above the attacker's from behind. The attacker's
  elbows swing wide past the victim's silhouette. The victim flashes white on each hit.
- **Frames 160 to 180:** both arms rise overhead. **Frame 184:** the smash.
- **The side view:** a deep, wide squat, the torso hunched 45 to 60, the torso **twisting about 45 degrees each way**
  with each slash, the victim leaning back on each hit.

**Where the oomph comes from.**
- Each slash is a separate event because it draws a **new mark in a new place**, and the victim **reacts to every
  one** (flash, lean back).
- The torso's twist drives the arms.

**What reads from behind.** The wide elbows outside the victim's silhouette, the lines crossing, and the victim's head
above the attacker.

**Principle, for contrast.**
- This is the Maul's kind of move: claws at chest height, torso twisting, the victim struck each beat. The Claw Drag
  must not look like it.
- **The Maul's torso motion is twist (yaw); the Claw Drag's is pitch.** A spine that flexes and extends like a gallop
  is section 4.12's principle. The Claw Drag's claws work at the floor, the Maul's at the chest.
- Same 0.13 s beat, two different shapes: that is how both can exist in one kit.
- What to take from it for the Claw Drag:
  - beats 8 to 12 frames apart **can** be told apart at real speed when each leaves a fresh mark in a new place and the
    other body reacts to each;
  - the glued-pair framing.

### 4.8 JJS "MVC2 Wolverine", "lunge forward at the opponent claws first": `j4wa8t2bj0g` 1:25.9-1:27.5

At this resolution and a 5 fps sheet the body is not readable.
- 1:25.9-1:26.7: a white streak forward.
- 1:27.3-1:27.5: a floor ring swirling around the attacker.

**What it teaches:** in this fan moveset, the lunge reads through the effects, not the body. Low value for body keying.
Kept only as evidence that battlegrounds lunges lean on a floor-level ring at the arrival.

### 4.9 JJS Wolverine, "Annoying Runt": `VXHENr67QZ8` 1:14.5-1:16.4

A tackle that lands on top of the victim and pins it. It is not a drag. The only thing taken: a beast tackle in a
battlegrounds game ends **on top of** the victim, so stacked bodies are an accepted look in the genre.

### 4.10 The pro pair from the clip bank: Shadow1-1 (attacker, a low sweep) and Shadow2-1 (victim)

Open-source pro clips from the toolbox study (`08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the
Owner's Inventory.md`), measured with forward kinematics. They are R6, made to play together, and the only pro pair
in the bank that goes low with a hand on the floor.

**Shadow1-1, the attacker** (frame 0 = clip start):
- **Frames 0 to 12, the wind-up.** The lean grows to 27; the right hand draws back to -0.8.
- **Frames 14 to 20, the drop.** The lean goes from 32 to 60, and the torso's centre from 2.5 to 1.77: about 1.2 studs
  in 6 frames.
- **Frames 22 to 34, the right hand PLANTED on the floor.**
  - The hand is under the body (height -0.35 to 0.07). The lean is 71 to 73.
  - The torso's centre is at 1.46: sunk 1.54 studs. The top is only 3.74 to 3.85.
  - **The left arm is held high (3.2 to 3.5) as a counterweight**, and the right foot is swept forward 3.5 to 3.7.
- **Frame 44:** the planted hand has risen.
- **Frames 84 to 96:** a slam crouch, lean 105 to 120, top 3.6 to 3.8.

**Shadow2-1, the victim:**
- **Still until frame 18.** It reacts at frame 24, within about 2 frames of the sweep reaching it.
- **Frame 30:** lean 110.
- **Frames 24 to 36:** its torso's centre drops from 3.03 to 0.34, a keyed drop of about 2.7 studs in 12 frames.
- **Frame 60:** flat (top 1.2 to 1.3), feet thrown forward 3.4 to 4.7.

**Where the oomph comes from.**
- The attacker's 6-frame drop of 1.2 studs into a hand-planted pose that it then **holds** for 12 frames.
- The victim's instant, large reaction.

**What it gives the Claw Drag.**
- **The pros' lowest R6 pose with a hand on the floor:** lean about 72, torso sunk about 1.5, top about 3.8. That is
  the measured floor for "low" in a battlegrounds clip. The Sprint's top is 4.8 to 5.2, so this is a full stud lower.
- **A high off-arm as a counterweight** while the other hand is planted. The owner rejected a "counterweight" arm on
  the claw string (session review, point 7: the off hand belongs in guard), so this is evidence about what pros do, not
  a pose to use. In a floor-driven lunge, both arms work the floor instead.
- **The victim reacts within 2 frames of contact, and its keyed root moves a lot** (2.7 studs). Pros key the victim's
  torso offset freely to put it on the floor.

### 4.11 The bank's dash clips: toolbox "Dash" `98797418926363` and "dash move" `107153984171953`

- **"Dash":**
  - frames 0 to 20: reaches a 45-degree lean early and **holds** it (top about 4.9);
  - frames 24 to 28: a fast swap to the punch (lean 39, 48, 55; top 4.57).
  - This matches the toolbox study's finding: "dashes reach their pose early and hold it".
- **"dash move":** a flying lean of 67 to 68 with the feet lifted to 2.4 and the top about 4.5.
- **No clip in the bank goes on all fours.** I looked for one; the Pushups clip lies the whole rig down through the
  root, so the clip itself stays upright and teaches nothing.

**Principle.** Pros hit the travel pose early and hold it. The work is in the swap and the hold, not in a growing lean.
That is the exact opposite of the J3 mistake. Still, a held 45-degree lean is the Sprint's outline, so for the Claw
Drag the held shape has to be the low claw shape, not a lean.

### 4.12 Real: a cheetah at top speed, `B4nd9GF1dRg` (super slow motion), with Hudson, Corr and Wilson 2012

One stride, read from 50.0 to 63.7 s of footage (the slow-motion rate is not stated, so phases are given as shares of
the stride):
- **fore-limbs planted and pulling: about 24%.** Both front feet land one after the other, a short gap apart, and pull
  the body over them;
- **gathered flight: about 22%.** The legs are bunched under the body and the spine is curled;
- **hind stance and push: about 24%.** The hind feet land just behind where the front feet were and push;
- **extended flight: about 22%.** The spine is long and the fore-limbs reach forward for the next plant.

Hudson, Corr and Wilson (2012, J Exp Biol 215:2425; https://ui.adsabs.harvard.edu/abs/2012JExpB.215.2425H ; summary at
https://sciencedaily.com/releases/2012/06/120621070913.htm):
- the stride frequency rises from about 2.4 Hz at 9 m/s to about 3.2 Hz at 17 m/s;
- at top speed the **hind limbs carry about 70% of the body's weight**.

The vault's `08 Animation/03 Authoring/Animating Creatures and Monsters.md` agrees:
- "Gallop: four beats with a suspension phase; the spine flexes and extends strongly";
- "Hind legs push, front legs catch. Give hind contacts more compression and front contacts a braking shape";
- "The head ... stays steady in a gallop";
- "A 'knuckle' gait (arms reaching the ground) is a quadruped gait done by a biped rig: alternate arm and leg contacts".

**Where the oomph comes from, physically.**
- Two flights per stride, and a spine that alternately coils and stretches.
- The push comes mostly from the **hind** legs. The front legs catch the body and pull it over.

**How it maps onto the agreed shape (mine).**
- The Claw Drag bites every 0.13 s (7.8 frames). If each bite were a whole stride, the stride rate would be 7.7 Hz,
  more than twice a cheetah's top rate: a scramble, not a gallop.
- If each bite is one claw (alternating, as the plan has it), each claw comes round every 15.6 frames (3.85 Hz). That
  is close to a cheetah's 3.2 Hz top rate. **So the alternating claws are the believable mapping.**
- But a real gallop plants the two front feet close together and then flies. Evenly alternating single claws are a
  rotary or transverse gallop's front half without the hind half. Unless the legs are also seen driving on each bite,
  it reads as crawling with the arms.

**What reads from behind (from the footage).** The spine's coil and stretch shows as the hips rising and dropping
against the shoulders. The legs flicking out behind show as spikes in the outline.

**Principle.**
- Each surge must be sold by the **whole body at once**: the claw landing forward and raking back (catch and pull),
  **and** the legs extending behind (push), **and** the torso stretching from coiled to long. An arm alone is not
  enough.
- Between surges the body **coils** (the gathered flight). The bite frame is the stretched, extended shape. The float
  is the coil.

### 4.13 Real: a human on all fours at record speed, Kenichi Ito, `F3h0AkNNP70` 0:26.8-0:28.0

The Guinness record (15.71 s for 100 m, 2015; 25 fps, a close side-on tracking shot). This is the nearest real body to
an R6 on all fours: a human torso, arms and legs. Frame numbers below are converted to 60 fps, with frame 0 = 0:26.80.

**Beat by beat** (one stride repeats about every 27 frames: 11.25 source frames, 0.45 s, 2.2 Hz; about 6.4 m/s average
over the 100 m):
- **Frames 7 to 10, gathered.** The feet land just behind the hands. **The hips are the highest point**, the back
  rounded, the head low between the shoulders, looking forward and down.
- **Frame 12, the reach.** The hands leave and reach forward while the legs push.
- **Frames 14 to 22, extended.**
  - The hands plant far ahead of the head, one after the other, the **arms nearly straight**.
  - **One leg is kicked up behind to about hip height** (frames 19 to 22): the strongest silhouette beat of the stride.
  - The body is long, and the hips stay above the shoulders.
- **Frames 24 to 26, the swing-in.** The hind legs swing in under the body while the hands are under the shoulders.
- **Frames 31 to 36:** gathered again. **Frames 38 to 41:** reach. **Frames 43 to 50:** extended (the leg kicked high
  again). **Frames 53 to 55:** swing-in. **Frames 60 to 65:** gathered.

**Phase lengths at 60 fps:**
- gathered: 5 to 7 frames;
- reach and plant: about 10;
- extended, with the leg up behind: 8 to 10;
- swing-in: about 5.

**Where the oomph comes from.**
- The **long straight-armed reach**, landing well ahead of the head.
- The **leg kicked up behind** at the same moment.
- The body alternates between a short, tall, rounded shape and a long, low, stretched one.

**What reads from behind** (the record's head-on and behind shots at 0:44-0:48, read on a 2-second overview):
- the rear leg flicking up above the back;
- the shoulders rising and falling against the hips;
- the head staying low and fairly level.

**Principle.**
- A human-proportioned body on all fours keeps **its hips above its shoulders** and its head low and steady.
- Its biggest silhouette beat is the **leg kicked up behind** during the reach.
- Its push reads through the **straight arm planted far ahead**.
- On R6 with claws (section 3) the arms are long, so the reach is naturally far ahead (about 2.8 to 3.0 studs in front
  of the shoulder). This reference says that long reach is right.
- The R6 cannot round its back (the torso is a box) or bend its knees. The coil therefore has to come from the
  torso's pitch and height, and from the hips sliding over trailing feet (section 3).

### 4.14 Real: a quadrobics rotary gallop, `RZlvWpeC208` 0:01.0-0:03.0

30 fps, side-on, nine seconds long. The video's own caption gives the footfall order: left hand, right hand, right
foot, left foot (a rotary gallop).

**Beat by beat** (frame 0 = 0:01.00):
- gathered at frames 0 to 4, 24 to 32, 60 to 68 and 96 to 104: one stride about every 34 to 36 frames (0.57 to
  0.6 s);
- extended (hands planted far forward, both feet in the air behind, hips high) at frames 12 to 20, 36 to 56, 72 to 92
  and 108 to 116.

**Principle.** The same as 4.13, slower and more exaggerated: the stretched shape with **both feet up behind** is the
strongest pose, and it lasts longer than the gathered one. Both humans show that a person galloping keeps the hands
reaching straight-armed and the hips high.

### 4.15 From the library only, not re-read in this study

- **The owner's low-lunge dash row** (`xMybWUghySg` and the others in that row). The library's words: "torso ~50 deg
  forward and LOW, front leg IN FRONT of the torso". This is the owner's own dash note, and the plan's fallback body
  ("the low lunge from your dash notes") is built on it.
- **Wolverine "Savage Claw" `2NYfQWb3mnY`.** Four slashes about 0.27 s (16 frames) apart. The claw string's plan was
  built on it (session review, point 2). It is a slash string, not a lunge. It is listed for the rhythm: the owner's
  claw reference spaces its strikes twice as far apart as the Claw Drag's bites.

### 4.16 Searched and dropped

- **Type Soul, "Black Claw" `6QpD1JrEN4g`:** YouTube rate-limited the helper (HTTP 429). As the helper says, I did not
  work around it. Unread.
- **Deepwoken, Wraithclaw videos (`2F0l6teSN_g` and others)** and **Heroes Battlegrounds, Deadpool & Wolverine
  `6z4t5QcfHyk`:** found, not downloaded in this study. Unread.
- **A tiger leaping, `FwRV0emJByE`:** too far from the camera to read a body. Dropped.
- **TSB "Hunter's Grasp":** a grab and throw, not a drag. Not used.
- **Marvel Rivals, Wolverine's "Feral Leap"** (text only, from https://marvelrivals.fandom.com/wiki/Wolverine and
  https://mobalytics.gg/marvel-rivals/wolverine-guide): leap, grab the first enemy, slam. The design is close to ours
  (grab the first one met), but there was no footage. Not used.
- **KJ "Ravage":** not relevant.
- **No Blox Fruits** anywhere.

---

## 5. The principles, gathered

Each principle names its references and, where possible, the measurable check that shows it in a film.

### 5.1 Where the Claw Drag's oomph has to come from (ranked)

1. **A loaded low shape before the first push, with the claw already on the floor.**
   - Refs: Marani 4.4 (34 frames of load, claw on the floor), JJS 4.1 (8-frame low hold, hand down), Shadow1-1 4.10
     (6-frame drop, then hold), the vault's "still readable load, near-instant release".
   - Within the agreed 6-frame startup: the body drops to the low shape by frame 3 to 4 and holds there, and the claw
     tip touches the floor on frame 5, one frame before the surge.
   - Check: the drop is at least 0.8 studs of torso height in 3 to 4 frames, and the claw tip is at floor height on
     frame 5.
2. **The strongest pose sits ON each push frame (6, 13.8, 21.6), not at the end.**
   - Refs: the Jet Dash J3 lesson, the vault's "Dash" chart (a key about 2.7 frames after the push with the upper body
     45% past the travel pose), the cheetah's and Ito's extended phase.
   - On each bite the body is at its longest: claw raking back, legs driven out behind, torso stretched.
   - Check: the body's side length peaks within 3 frames after each bite frame. It is shortest in each float, about 2
     to 3 frames before the next bite.
3. **The whole body works in every bite.**
   - Refs: cheetah 4.12 (hind legs carry 70% and push), Ito 4.13 (the leg kicked up behind with the reach), the vault's
     "Hind legs push, front legs catch", and the owner's universal rule ("WHOLE BODY moves as one").
   - The claw pulls back AND a leg drives out behind AND the torso goes from coiled to long. A bite that is only an arm
     is a crawl.
4. **Rhythm against the Sprint and the dash: three hard beats and floats, then a held skid.**
   - Refs: the sister file section 7 (the speed jumps about 4 to 1 every 8 frames), the bank dashes 4.11 (pose early,
     then hold), the Ant King 4.5 (the skid held).
   - The body's own motion should mirror the speed: big change in the 3 frames after each bite, coil and settle in the
     5 frames of float. Then **one held braced shape** through the skid, with only small vibrations.
5. **The marks on the floor and the other body record the force.**
   - Refs: JJS 4.1 (scratches lasting a second), Marani 4.4 (a streak fading over 24 frames), MVC2 4.7 (each beat a new
     mark in a new place), Raiden 4.6 (a scraping contact), Garou 4.3 (the victim stacked above), Shadow2-1 4.10 (the
     victim's big, instant reaction).
   - For the body keying this means two things:
     - the claw tip must be exactly on the floor wherever a mark is to be drawn, and at **alternating, separate
       places** (left, then right) so each bite leaves a distinct mark;
     - the caught fighter's half must move **more** than the Beast. The vault's weight principle: the heavy body moves
       little and the light one a lot.
6. **A long, low, held aftermath.**
   - Refs: JJS 4.2 (crouch held 22 frames after the throw), Marani 4.4 (arrival held 30 frames), the Ant King 4.5.
   - The skid and recovery hold the low shape and rise late, not straight up out of the skid.
   - The sister file point 5 warns that `free` at frame 29 would fade the skid out. The aftermath only shows if `free`
     moves to about frame 36 or later.

### 5.2 The all-fours body (Q5's first body)

What the references say:
- **Outline.** About half the Sprint's height (top 2.5 to 3.1 against 4.8 to 5.2), 4.8 to 5.5 long, about 4 wide from
  behind (section 3). No other move in the game has this outline. That is its great strength against the "feels the
  same as the Shift dash" complaint.
- **Arms.** Long and nearly straight, reaching 2.8 to 3.0 studs ahead of the shoulder on every plant (Ito 4.13,
  quadrobics 4.14, and the R6 claw geometry in section 3 agree). The claws do not plant under the chest; they plant far
  ahead and rake back to under the chest.
- **Hips above shoulders, head low and level** (Ito, quadrobics, the vault's "head steady in a gallop"). The head may
  turn up to look forward, but it does not bob.
- **Legs.** On each bite one leg is driven out behind and up (Ito's leg at hip height). In the float the hips slide
  forward over trailing feet (the knee rule, section 3). Never feet swung forward under the belly.
- **Coil and stretch.** Bite frame long, float short (cheetah 4.12). The R6 torso is a box, so the coil is shown by
  the torso pitching nose-up a little and the hips rising, and the stretch by it pitching nose-down and the hips
  dropping.
- **From behind.** The claws are mostly hidden under and in front of the torso, so the bites will **not** read through
  the claws. They read through:
  - the shoulders rising and falling against the hips;
  - the kicked-up rear leg above the back;
  - the floor marks appearing at the sides of the body;
  - dust thrown back toward the camera.
  The arms sit outside the torso (R6), so the claws show at the sides if each plant is a little wide of the shoulder
  line.
- **Weak points.**
  - The forward reach ends about 3.3 ahead of the torso's centre: inside a carried fighter's feet (section 3). The
    dragging loop on all fours needs side rakes or a draped victim.
  - The arms are stilts. Without the forward reach the body tips backwards.
  - Getting up out of all fours into the stance in 13 recovery frames is a big change of height (top from about 3 to
    4.8). The JJS held recovery (4.2) suggests holding low and rising late, which may push past the endlag.
  - Unknown: whether it reads as "the Beast" or as a silly creature (the plan's own doubt). No battlegrounds reference
    found shows a humanoid R6 on all fours in a lunge; this is **my invention**, supported only by real footage. That
    is why the pair film exists.

### 5.3 The low lunge with a claw raking a groove (Q5's second body)

What the references say:
- **Outline.** The JJS groove dash (4.1, 4.2) and the pros' lowest R6 pose (Shadow1-1, 4.10: lean about 72, torso
  sunk about 1.5, top about 3.8). The owner's own dash note says "torso ~50 deg forward and LOW, front leg IN FRONT of
  the torso" (4.15).
  - At the plan's chest of 45 to 55 the top is the head at about 4.3 (sister file section 7). That is only half a stud
    under the Sprint, and the sister file warns that a 45 to 55 chest alone is "the Sprint leaned further".
  - **The references go lower:** JJS near level, Shadow1-1 at 72. Taken together, the lunge needs a chest of about 60
    to 72 and a sink of about 1.0 to 1.5 to sit a full stud under the Sprint.
  - Mine: the plan's 45 to 55 is not low enough to escape the Sprint's outline, by the references' measure.
- **The groove claw.** One claw trails low by the lead foot or hip, its tip on the floor for the whole travel, drawing
  the groove (JJS 4.1 from behind, 4.2 from the side).
  - With the claws' 3.45 reach, the tip reaches the floor without the body bending at all (sister file 6.1). So the
    arm can trail at about 40 to 45 degrees from vertical.
  - The tip lands about 2.0 to 2.4 behind the shoulder, beside the lead foot and outside it. From behind it is beside
    the body, where the camera sees it.
- **The other claw on each bite.** No reference found strikes down with the other claw on each bite while one drags.
  The plan's "the other claw striking down on each bite" is **my invention** (the plan's).
  - The MVC2 evidence (4.7) says beats 8 frames apart separate if each makes a fresh mark in a new place. A striking
    claw that hits the floor at a new spot each bite fits that.
  - If both bites and drag come from the same hand, they will blur.
- **Weak points.**
  - Only half a stud under the Sprint at the plan's chest (above).
  - The legs: a lunge on a rigid R6 leg with "front leg IN FRONT of the torso" means sliding the whole leg forward with
    the foot trailing (the knee rule). At chests under about 53, `LiveLegs` partly re-bends the keyed legs (sister file
    point 17), so the Blender preview may not be what the game shows.
  - Three surges in a held lunge risk reading as **one long slide with three bumps**. The JJS groove is a single
    16-frame drag, not three bites. The body must still change on each bite (5.1 point 2): a lurch of the chest
    forward and down, the rear leg driving, the striking claw hitting, and the groove claw kept on the floor.

### 5.4 The skid (both bodies)

- **A held braced shape** (Ant King 4.5), with the claws reaching **forward** and dug in (braking), the opposite of the
  bites' rake back. The body leans back against them a little.
- **Small vibrations only, no new poses.** The motion comes from the world (dust, marks), not from the body.
- **Plants that hold.** Claws planted at the front of their reach on frame 29.4 stay in reach until about frame 38 to
  42, or through the whole skid with a 4.1 span (sister file 6.3). Choose the sink and chest that keep them planted to
  the end, so nothing slides.
- **Chest rising late, not early.** The plan's chest goes from about 55 up to 30 during the skid. Rising early lifts the
  body out of the braced shape and puts the chest under 53, where `LiveLegs` starts editing the legs. The references
  hold low through the slide and rise after it (JJS 4.2, Marani 4.4).

### 5.5 The dragging loop (the carry)

What the code does (sister file sections 4 and 8): during a carry the shape's clock stops. Both bodies travel at a
steady 28 to 30 studs a second for about 0.75 to 0.85 s, with **no pulses**. The throw comes at the server's own time,
then the remaining bites resume.

What the references say about an even-speed carry:
- **The carrier's body is steady; the rhythm is in the strikes and in the victim.**
  - Garou 4.3: glued, the victim above.
  - MVC2 4.7: the carrier squats wide and steady, its arms swing, and the victim flashes and leans back on each hit.
  - JJS 4.2: the victim folded over the carrier.
- **A beat every 6 frames.** The plan's loop rakes one claw every 6 frames (12-frame loop). That is faster than the
  MVC2's 8 to 12 and far faster than the Sprint's footfall at this speed (every 19 to 27 frames, sister file section
  7). The sister file 6.3 measured that a planted claw can stay 6.9 to 8.7 frames at 28 studs/s, so 6-frame rakes fit
  without sliding. The references support a beat of 6 to 12 frames; 6 is at the busy end.
  - Mine: 8 would match the bites' own 7.8 spacing and the MVC2 evidence, and keep the loop from reading as a frantic
    scrabble. 6 frames is the plan's number, untested.
- **Where the claws rake.**
  - On all fours, forward rakes would go into the victim's feet (section 3). The rakes go to the sides, or the victim
    is draped over the claws.
  - In the low lunge, the groove claw keeps dragging and the other rakes at the floor just behind the victim's heels
    (reach ends at +2.0 to +2.4).
- **The victim keeps a contact point scraping** (Raiden 4.6), so its feet or toes are on the floor and the carry reads
  as forced.
- **The loop's trigger** must be a real carry signal, not "held behind" (sister file point 20). Otherwise the Beast paws
  the floor in place behind someone it never caught. That is a code item, recorded here because it changes what the
  loop is allowed to look like: **the loop must never be seen without a victim in front of it**.

### 5.6 The pair: the caught fighter's half

- **Reaction timing.** Still until contact, then reacting within 0 to 2 frames (Shadow2-1 4.10, Garou 4.3). The catch
  freeze (`HitLanded`, about 3.6 frames, sister file point 10) sits between contact and reaction. So the victim's clip
  should start its reaction on the first frame after the freeze, not after a blend.
- **A big keyed body offset is normal.** Shadow2-1 keys its torso 2.7 studs down in 12 frames. The victim's clip may
  move its torso well away from its root, which is how the pair can **look** glued even though the server holds the
  roots 3 to 3.5 apart.
- **Two looks the references offer** (the choice belongs to the plan, not to this study):
  - **upright, a step ahead, stacked above the carrier** from behind, jolted back on each rake, feet scraping (Garou
    4.3, MVC2 4.7, Raiden 4.6). This suits both bodies, and best the all-fours one, which is low enough that the whole
    victim shows above it;
  - **folded forward over the carrier**, draped over its back and shoulders (JJS 4.2). This suits the low lunge, whose
    head is at about the victim's chest. It hides the claws' forward reach problem on all fours too, because the victim
    is over the claws rather than in front of them. It needs the victim to face the Beast.
- **The victim moves more than the Beast.** Every reference that sells a carry does it through the light body: lifted,
  folded, flashing, leaning back. The Beast's own body is steady.
- **What the code must provide** (sister file 6.4 and point 15):
  - the victim's facing and offset are not controlled today;
  - its clip must beat HitSkid, the flinches and AirTumble. The route that exists is `SetCutscene` plus `SyncClip`, as
    `UltimateController` drives `line.targetClips` (lines 415 and 430).
  - Pair keying in Blender assumes a fixed relation; the code has to make that relation true.

### 5.7 How it differs from the Sprint, the Shift dash and the Maul

**Silhouette** (measured baselines in section 2):
- Sprint and Shift dash: an upright wedge, top 4.8 to 5.2, lean 36 to 40, arms swept back behind (back width under 3).
- Maul: top 4.4 to 4.8, arms slashing wide at chest height (back width up to 6.1), torso twisting.
- **Claw Drag on all fours:**
  - top about 2.5 to 3.1;
  - long and flat (4.8 to 5.5);
  - arms reaching **forward to the floor**, not back;
  - hands below the hips the whole time.
- **Claw Drag as a low lunge:**
  - top about 3.8 if keyed as low as the pros (lean 60 to 72, sink 1.0 to 1.5); only about 4.3 at the plan's 45 to 55;
  - one claw **down and trailing** on the floor, the other striking down;
  - hands below the hips.
- **The measurable rule (mine):** during the bites, both claw tips stay below about 1 stud of height except while
  swinging forward to the next plant. The Maul's are at the chest (3+). The Sprint's are at 3.8 to 5.0 on the Beast
  (claws up by the face).

**Timing:**
- The Sprint is an even cycle (a footfall every 10.7 frames at full speed).
- The Shift dash is one smooth taper.
- The Maul is an even 0.13-s slash cycle with the torso **twisting**.
- **The Claw Drag** is three hard beats on frames 6, 13.8 and 21.6, each followed by a coil:
  - its torso **pitches** (stretches and coils), it does not twist;
  - then one held braced shape for the skid;
  - then a held low recovery.
  - The body's largest change happens in the 3 frames after each bite frame.

### 5.8 What reads from the game's behind camera at real speed

From the behind shots (Garou 4.3, JJS 4.1, MVC2 4.7, the Guinness head-on and behind shots 4.13):
1. **The height of the outline.** A body half the height of a runner is noticed at once.
2. **Marks growing back toward the camera** from the claws: the strongest single read in the JJS groove.
3. **The victim's head above the carrier's.**
4. **Spikes in the outline:** a leg kicked up behind, an arm out to the side.
5. **Up-and-down of the shoulders against the hips**, once per bite.

What does **not** read from behind:
- the claws' own motion under the body;
- the exact angle of a hand;
- a lean change of a few degrees. That is the J3 trap: a lean that grows is invisible from behind.

So the keying should spend its effort on the outline's height, the claw tips' contact places, the legs behind, the
shoulders' bob, and the victim.

---

## 6. Conflicts and checks for the planner

1. **The plan's chest (45 to 55) for the low lunge is higher than every low reference.** JJS is near level, the pros'
   lowest is about 72, and the sister file measures the head at about 4.3 at chest 45 to 50: only half a stud under the
   Sprint. To escape the Sprint's outline by the references' measure, the lunge goes to about 60 to 72 with a sink of 1
   or more. Decide this before keying.
2. **All fours and the carry collide.** The all-fours claws plant about 3.3 ahead of the torso's centre, where the
   caught fighter stands (3 to 3.5 ahead). The dragging loop on all fours needs side rakes or a draped victim, and the
   collision check must include the victim's body on every frame.
3. **Alternating single claws versus a real gallop's paired front feet.** The alternating claws match a cheetah's
   rate per limb (3.85 Hz against 3.2). A gallop's push, though, is mostly the hind legs. The bites must be sold by the
   legs and torso together (5.1 point 3), or they read as crawling. Paired front plants on every bite would give
   7.7 Hz strides: a scramble. Keep alternating; drive with the legs.
4. **The Claw Drag and the Maul share the 0.13 s beat.** They stay distinct only if the Claw Drag's claws stay at the
   floor and its torso pitches rather than twists (5.7).
5. **The bites' spacing against the owner's claw references.** The Savage Claw reference spaces strikes 16 frames
   apart, the MVC2 barrage 8 to 12; the Claw Drag's bites are 7.8. They can separate only with a fresh mark per bite in
   a new place and a whole-body change per bite. If the film shows them blurring, the fix is the shape's `Every`
   (config, owner's call), as the plan already says.
6. **The knee rule on all fours.** Every real gallop gathers its feet forward under the belly. R6 cannot, under the
   owner's rule. The gather is done with the hips sliding forward over trailing feet (section 3). `LiveLegs` leaves
   legs alone past about 53 degrees of chest, so the keys must obey the rule themselves.
7. **The recovery from all fours.** Rising from a top of about 3 to the stance's 4.8 in 13 frames is a big move. The
   references hold the low shape after the release (JJS 4.2, 22 frames). Holding low past the endlag only shows if the
   player lets go (sister file point 7). This is to be judged in the pair film.
8. **The "air" version.** No reference was found for clawing through the air in a flat lunge. The plan's "the bites
   rake air" is invention, unsupported here.

---

## 7. What is research and what is my invention

**Research (seen or measured):**
- every frame timing in section 4;
- the baselines in section 2;
- the claws' reach and the carry gap (from the code and model, via the sister file);
- the R6 joint offsets;
- the cheetah's phases and the published stride rates;
- the human all-fours strides;
- the pro pair's numbers.

**My reading or invention:**
- the all-fours geometry numbers in section 3 (worked out by hand from the joint offsets and the claw length, not yet
  posed in Blender);
- the mapping of bites to limbs (4.12);
- "pitch, not twist" as the line between the Claw Drag and the Maul;
- the measurable rule "claw tips below about 1 stud";
- the suggestion that the lunge needs a chest of 60 to 72;
- the side rakes or the draped victim for the all-fours carry;
- an 8-frame loop beat as an alternative to the plan's 6;
- "the hips slide over trailing feet" as the R6 gather.

**The plan's own inventions that no reference here supports:**
- the all-fours body itself (no battlegrounds R6 example found);
- the other claw striking down on each bite while one drags;
- the bites raking air in the air version.

---

## 8. What I could not check

- **Type Soul's Black Claw** (rate-limited), **Deepwoken's Wraithclaw** and **Heroes Battlegrounds' Deadpool &
  Wolverine** (not downloaded). These are the three most likely places for a beast-style ground move in the owner's
  preferred games. None was seen.
- **The JJS and MVC2 fan movesets are low resolution** (360p and 480p at 30 fps). Hands, claws and finger detail are
  not readable; only body shape, timing and effects are. Their timings carry plus or minus 2 frames at 60.
- **The cheetah's slow-motion rate** is not stated, so only shares of the stride are given, with the absolute rates
  from the paper.
- **The human all-fours films** are 25 and 30 fps side shots. Their head-on and behind reads come from a 2-second
  overview, not a dense sheet.
- **Not re-read in this study:** the owner's low-lunge dash row videos and the Savage Claw video. Their words are
  quoted from the library.
- **Nothing was posed in Blender or seen in Studio.** The all-fours outline numbers in section 3 are hand calculations
  from the rig, to be checked by posing.
- Whether all fours reads as the Beast or as a silly creature can only be judged in the pair film, from the game
  camera, at real speed.

---

## 9. Files

The frame sheets and the measuring script are in the session scratchpad. A reboot or cleanup may clear them. Each can be
remade from its video with the helper and ffmpeg; the times are given above.

In `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\claw\`:
- `measure_game.py`, which measures the game's clips and toolbox clips as R6 outlines. Run it from the repo root with
  Blender's python `-I`;
- Garou: `garou_carry_20fps.jpg`, `garou_carry_zoom_a.jpg`, `garou_carry_zoom_b.jpg`;
- JJS Wolverine: `wolv_jjs_overview_a.jpg`, `wolv_jjs_overview_b.jpg`, `wolv_runt_10fps.jpg`, `wolv_claws_6fps.jpg`,
  `wolv_groove_a_30fps.jpg`, `wolv_groove_b_30fps.jpg`;
- MVC2 Wolverine: `mvc2_overview.jpg`, `mvc2_barrage_5fps.jpg`, `mvc2_barrage_behind_15fps.jpg`,
  `mvc2_barrage_side_15fps.jpg`, `mvc2_lunge_5fps.jpg`;
- Marani: `marani_rake_30fps.jpg`;
- cheetah and tiger: `cheetah_overview.jpg`, `cheetah_stride_3fps.jpg`, `tiger_overview.jpg`;
- Ant King: `antking_skid_12fps.jpg`, `antking_skid_24fps.jpg`;
- Raiden: `raiden_drag_12fps.jpg`;
- human all fours: `guinness_overview.jpg`, `guinness_run_5fps.jpg`, `guinness_stride_25fps.jpg`,
  `quad_gallop_15fps.jpg`.

The videos are in `%TEMP%\claude-yt\<videoId>\` (from the owner's helper).
