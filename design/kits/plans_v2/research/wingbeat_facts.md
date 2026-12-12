# Dragon: forward Wingbeat (`DrgT`): project facts for the rebuild plan (2026-12-07)

This file holds the facts for the plan of the new Wingbeat body clip, checked against the repository as it stands on
branch `combat-study` (head `aea06e0`, with other sessions' uncommitted work in the tree). Nothing here is a design
decision. Every number was read from the code or measured from the clip data, and each section says which.

**What the owner agreed** (`design/kits/ringout_mobility_anims_v1.md` section 8):
- question 2 = option (a): "the arms are the wings", one big beat with the arms, then a glide;
- question 3 = one clip each, and the Wingbeat keeps its falling ending.

**The owner's newest universal rule:** "focus 90% of our power on planning and the rest can do execution once we have
planned to perfection. our plans must be ambitious to the highest degree, no cut corners."

**The sister move's failure:** the Inferno's Jet Dash J3, "animation lacks oomph, reads like a leaning slide". J5 then
failed the independent review too (`design/kits/plans_v2/research/jet_dash_J5_review.md`).

**How the numbers were measured.**
- The clips were dumped from the game's own Config modules with Lune (`Clips` tables, every frame at 60 fps).
- They were run through R6 forward kinematics with Roblox's standard Motor6D C0/C1, the same as
  `gold/tools/r6_clips.py`.
- The flight was computed from `src/shared/Core/QShape.luau` with gravity 196.2 (the value the spec uses).
- The scratch scripts are in `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wb_facts\`
  (`dump_clips.luau`, `measure.py`, `summ.py`, `shape.py`, `tpose.py`, `legs2.py`).

**Body terms used throughout:**
- "up" = height above the floor in studs (the HumanoidRootPart stands at 3);
- "forward" = the way the body faces;
- "side" = + to the body's own right;
- "lean" = the chest tipped forward (+) or back (-) in degrees;
- an arm's "up" = degrees above (+) or below (-) level;
- an arm's "way" = where it points on the floor plane: 0 forward, +90 out to the body's right, -90 to its left,
  ±180 straight back.

---

## 1. The config entry (read: `src/shared/Config/CombatConfig.luau` lines 794-819)

The comment above the entry still opens with the move before the glide: "drives the Dragon Distance studs ... low
along the floor or flat in the air". It then describes the glide, citing `design/kits/ringout_q_feel_plan_v1.md` and
`Core/QShape`.

| Key | Value | What it does |
|---|---|---|
| Cooldown | 8 | seconds |
| Startup | 0.1 | 6 frames: the clip's strike must sit on frame 6 (section 4) |
| Shape | "glide" | QShape's glide: pace eases down, plus an arc |
| From / To | 90 / 25 | forward pace in studs/s at the set-off and at the end |
| Seconds | 0.7 | length of the shape |
| Rise | 4 | top of the arc, in studs above the set-off |
| GravityShare | 0.33 | the arc is drawn under a third of gravity |
| SteerDegrees | 45 | A and D turn the travel up to 45 degrees a second (at most about 31 degrees over the whole glide) |
| FovPerSpeed | 0.05 | FOV push per stud/s above 50 |
| Radius / Tall | 9 / 6 | the gust's reach round the take-off point |
| Recovery | 0.2 | endlag after the shape |
| Launch / Hitstun / Stagger / Gain | 40 / 0.2 / 8 / 6 | the gust's shove ("about 13 studs: a gust, not a throw") |

Notes on the entry:
- **Missing keys.** There is no `Depth`, `Distance` or `Speed` key. That matters for the effects bug in section 5,
  and it means `PropelGust` (sent only when `cfg.Distance and cfg.Speed`) never fires for this move.
- **The lock.** The move holds the fighter for Startup + QShape.seconds + Recovery = 0.1 + 0.7 + 0.2 = **1.0 s after
  the press (frame 60)**. This comes from `specialLead` and `Endlag`.
- **Class timing.** The Dragon's class profile has `Windup 1.15`. That scales basic punches only; specials are not
  scaled, so the Wingbeat's timing is exactly the table above.
- **Movement numbers, for comparison:** RunSpeed 50, Acceleration 45, CoastDeceleration 40, AirControl 0.25.

---

## 2. The flight, frame by frame (computed from QShape; the in-play figures are the plan's own measurements)

**Formulas** (`src/shared/Core/QShape.luau`):
- forward pace `To + (From - To) * (1 - t/Seconds)^2`;
- vertical speed `sqrt(2 * pull * Rise) - pull * t`, where pull = gravity × GravityShare = 64.75 studs/s²;
- so the body leaves at 22.76 studs/s upward;
- the top comes at t = 0.3515 s;
- the body is back at the set-off height at t = 0.703 s;
- `QShape.distance` = **32.67 studs**.

**Clip frame = 6 + 60 × flight time.** The flight's clock starts at the first step that moves after the startup, so in
play the body runs up to about one frame later than this table.

| Clip frame | Pace (studs/s) | Height above set-off | Travelled | Travel angle (+ climbing) | Notes |
|---|---|---|---|---|---|
| 6 | 90.0 | 0.00 | 0 | +14.2 | strike; set-off; FOV push +2.0 deg |
| 9 | 81.0 | 1.06 | | | |
| 12 | 72.8 | 1.95 | 8.1 | +12.6 | |
| 15 | 65.1 | 2.69 | | | |
| 18 | 58.2 | 3.26 | 14.6 | +9.6 | |
| 20 | 53.9 | 3.55 | | | within 0.5 of the top from here |
| 22 | 49.9 | 3.77 | | | pace drops to RunSpeed; FOV push back to 0 |
| 24 | 46.2 | 3.91 | | | |
| 27 | 41.2 | 4.00 | 22.0 | 0 | top of the arc |
| 30 | 36.9 | 3.92 | | | |
| 34 | 32.2 | 3.57 | | -13 | last frame within 0.5 of the top |
| 36 | 30.3 | 3.29 | | | |
| 40 | 27.4 | 2.50 | | -27 | |
| 42 | 26.3 | 2.00 | | | |
| 44 | 25.6 | 1.43 | | | |
| 46 | 25.1 | 0.78 | 31.8 | -39 | floor: lands about here |
| 47 | 25.0 | 0.44 | | | "arrived" by distance, about here |
| 48 | 25.0 | 0.07 | | -42 | back at the set-off height |
| 51 | | | | | the time cap (Seconds + FlightExtra 0.05 = 0.75 s) |

**What the numbers mean for the body:**
- Half the distance (16.3 studs) is covered at about 0.23 s, frame 20.
- The steepest change of pace is at the set-off: -3 studs/s per frame at frames 6-9, only -0.5 per frame by 40.
- The path climbs at 14 degrees and comes down at up to 42.
- **The code never pitches the body.** The movement sets `align.CFrame = lookAt(flat travel)` and leaves
  `rootJoint.C0` at its base, so the root only turns left and right (yaw). Every bit of tilt the viewer sees has to
  come from the clip.

### How the flight ends
Read in `src/client/Controllers/MovementController.luau` around lines 1495-1530. The checks run in this order:

1. **"landed".** The arc is coming down (vertical speed < 0, which means after frame 27), the Humanoid is grounded,
   and at least 0.05 s of flight has passed.
2. **"arrived".** The body has travelled within 0.5 of the distance (32.17 studs, about frame 46.8 in a straight
   line), or the flight time has reached 0.75 s (frame 51). With A or D steering, "travelled" is the walked path
   length.
3. **"contact".** Only when the run's spec has `stopWhen`. The Wingbeat's `runT` spec does not (only the Claw Drag's
   run sets one), so the Wingbeat never ends "contact".
4. **"blocked".** After more than 3 steps and 0.1 s, the speed has fallen under 0.2 × the last pace before 90% of the
   distance (a wall).
5. **"stunned" and "knocked"**, from outside the flight:
   - stunned, Frozen or an Ultimate gives "stunned";
   - a new flight, a jump or a launch gives "knocked".

**The distance is shortened at walls.** `SpecialController` clips it with `DashPath` before the run starts. A run
aimed at a wall therefore usually ends "arrived" early, not "blocked".

**When the flight ends** (not "ground", which the Wingbeat never is, because `ground = onFloor and not glides`):
- the velocity becomes `along × exitSpeed`, where exitSpeed = min(pace at 0.7 s, 25) = **25**;
- the vertical velocity becomes `min(vy, 0) × 0.2`;
- the jump's GravityScale is 1, so after the flight the body falls under plain gravity.

### The three cases

**From the floor.**
- The plan measured "landed" at about 0.67 s after the set-off, about 31 studs on, and a rise of 3.8. That is clip
  frame 46.
- In theory "arrived" by distance comes at 0.680 s (frame 46.8, height 0.5).
- Either way the flight ends at clip frame 46-47, with a forward speed of 25.
- The vertical speed at touchdown is about 21-23 studs/s down. The Land clip needs 34 (`LandMinFallSpeed`), so **the
  game's own Land clip does not play after a floor Wingbeat**.

**From the air.**
- "arrived" comes at about frame 47, by distance, or at 51 if steering made the path longer.
- The body is then about 0.5 above its set-off height, and the vertical speed drops from -21.3 to -4.3.
- It then falls under full gravity from -4.3 studs/s. Counted from the end of the flight:

| Fall time | Frames | Studs fallen |
|---|---|---|
| 0.20 s | 12 | 5 |
| 0.30 s | 18 | 10 |
| 0.43 s | 26 | 20 |
| 0.62 s | 37 | 40 |

- The fall passes 34 studs/s down (the Land trigger) after 0.152 s, about 9 frames. So any landing more than about
  2.5 studs below the flight's end plays the Land clip (section 6).
- The plan's in-play figures (pressed near the top of a jump: "lifted 5 studs more, hung near the top for about
  0.6 s, went 36 studs forward and then fell") fit this. The extra stud and the extra 3 studs most likely come from
  the jump's own motion during the 0.1 s startup and from the exit speed after the flight. That is my reading; I did
  not check it in play.

**Into a wall.** The run ends "arrived" at the shortened distance, so the clip plays on (section 3). If the body
stops against something solid mid-path, the run ends "blocked" and the clip jumps to `free`.

### The other pieces that run with the flight (read in `SpecialController.runT`, lines 486-539)
- **At the end of the startup:**
  - `fx:DashPuff`: one dust puff at the feet, if on the floor;
  - `fx:MoveFov`: the FOV widens by clamp((pace - 50) × 0.05, 0, 12), which is 2.0 degrees at the set-off and 0 by
    frame 22.
- **The aim** comes from the keys held, or the facing if none. The body always faces the way it travels.
- **The server** (`src/server/Services/SpecialService.luau`, `run.Wingbeat`, lines 1419-1452):
  - it holds Startup;
  - it then waits until it sees the body 2 studs from the take-off point, with a deadline 0.12 + 0.1 s after the
    startup;
  - it then shoves everyone within Radius 9 and Tall 6 of the take-off point who is behind or beside it
    (offset · travel ≤ 1).
  - So **the gust lands between about frame 7-8, when the server sees the body leave, and frame 19, the deadline**.
    The plan says "frame 6 to frame 18", one frame short at the end.

---

## 3. What the clip does when the flight ends, and the fades (read: `src/shared/Core/QClip.luau`, `AnimController`)

**`QClip.onRunEnd(clip, reason, at)`** is called only on the Wingbeat player's own client, through `spec.onEnd` →
`AnimController:QRunEnded`:

| Reason | What the clip does |
|---|---|
| "stunned", "knocked" | stop |
| "arrived" | keep playing |
| any reason, when the clip has no `free` marker | keep playing |
| "landed", "contact", "blocked", before `free` | **jump** the clip's time to `free` |
| "landed", "contact", "blocked", at or after `free` | keep playing |

**There is no `fall` marker anywhere.** No falling-ending branch exists in QClip, AnimController or the exporter
(`animations/hand/blender_moves.py`). The plan's section 6 proposal (`ht_fall_frame` → `fall`, a `"KitT"` WAITS entry,
a helper, a spec tying clips to shapes) is not built. `WAITS` has no T entry. `FREE_AFTER[prefix.."T"]` is filled from
the clip's `free` (AnimController line 181).

**FREE_AFTER: the hand-off that decides what shows after `free`** (AnimController lines 833-847, every frame).
- When the strike clip's `TimePosition >= free` and the body's flat speed is at least `RunVariantSpeed` (18), the clip
  is stopped with a **0.2 s fade** (FREE_FADE, 12 frames).
- At the end of every Wingbeat flight the flat speed is 25, on the floor and in the air. During the flight it is
  never under 25.
- **So whatever is keyed after `free` shows only during a 12-frame fade-out, every time.** The J5 review (finding 2)
  found that the clip keeps PLAYING during that fade, so the frames after `free` are seen, fading.

**The other fades and offsets:**
- A clip that reaches its end fades out over `SwingEndFade` 0.09 s (5.4 frames) before its last frame.
- The clip fades in over `SWING_FADE` 0.033 s (2 frames) from whatever was playing.

**Other players' screens.** A `SpecialStarted` on another client only calls `PlaySwing(character, "KitT",
cfg.Startup)`. There is no `QRunEnded` there, so a run cut short does not jump the clip on other screens. They see it
play on until FREE_AFTER fades it, because their `updateFighter` reads the replicated speed too. I read this from the
code; I have not watched it in a two-player test.

**The QClip spec pattern** (`tests/QClip.spec.luau`, the InfT test):
- strike within 1 frame of the startup;
- `free` between `travelEnd - 1` and `travelEnd + 8`, where travelEnd = (strike + shape seconds + 0.05) × 60;
- the clip at least `free + 12` frames long.

For the Wingbeat, travelEnd = (0.1 + 0.7 + 0.05) × 60 = **frame 51**. A copied test would therefore demand `free` at
50-59, later than the floor landing at 46-47. A "landed" at 46 would then jump the clip 4 or more frames forward.

**The spec also forbids duplicates.** Any name in `BlenderMoves` may not be in another KitMoves module, so the new
`DrgT` cannot stay in `DragonMoves.luau`.

---

## 4. How the clip is played (read: `src/client/Controllers/AnimController.luau`, `SpecialController.luau`)

**Which clip plays.**
- `play.Wingbeat` → `runT(..., "Wingbeat", cfg, token, "KitT")` → `anim:PlaySwing(character, "KitT", cfg.Startup)`.
- `KIT_SWINGS.Dragon.KitT = "DrgT"`.
- `CLIP_ARMS.DrgT = "Right Arm"`: the arm whose tip effects follow as the strike arm.

**Where `DrgT` comes from.**
- A clip from `Config/KitMoves/*` replaces the hand-keyed one of the same name in `AnimClipsKitStyles`.
- So **the game plays `KitMoves/DragonMoves.luau` `DrgT`**, generated by `gold/anim/to_game.py` from
  `gold/anim/dragon_moves.py` line 69 (`move("DrgT", [...], home=29, end=46)`): 46 frames, strike 6, `whole = true`,
  priority Action2, no `free`.
- The live place plays the uploaded id `AnimAssetIds.DrgT = 77455946810296` (line 75, commit 973fb95, 2026-12-03).
- `uploaded.json` also lists a `DrgTRun` (111385469231888), but AnimAssetIds has no `DrgTRun`. A `whole` clip gets no
  legless Run twin from ClipBuild, so none is played.

**The speed rule** (PlaySwing lines 1157-1161):
- a non-M1 clip plays at speed `min(strike / windup, 1)`, with windup = Startup 0.1;
- with **strike exactly on frame 6** it plays at 1;
- strike on frame 5 would slow the whole clip to 0.83;
- strike on frame 7 plays at 1, but the set-off pose lands a frame after the body leaves.

**Do not give the clip a `hold` marker.** PlaySwing sets `TimePosition = hold` at once for a clip with both `free` and
`hold`, so the set-off would be skipped (lines 1162-1164).

**Priority and legs.**
- The Blender exporter writes priority Action2 and `whole = true`, so the clip owns all six joints, legs included.
- `DrgT` is not in `STEPPING`, so `LiveLegs` does not step it, and the walker that drives legs fades out over
  0.15 s.
- A `plant` marker exists in the code (commit a215a5b) but nothing uses it.

**What is underneath the clip.**
- On the floor, standing (speed < 1.5): the kit stance `DrgStance` (Idle, the whole body) at weight 1.
- Moving or in the air: `Guard` (Idle, **arms only**, a 2.4 s loop) at weight 1.
- The Sprint (Movement priority) is blended by speed from 6 to 22, **only while grounded**. Its stride is
  ramp (1.05 → 1.5 over 3 s) × pace (clamp(speed/50, 0.45, 1.2)).
- In the air, the body under the Guard arms is the stock R6 `Animate` script's Fall at Core priority (DummyService's
  comment says players run it). So when a Wingbeat clip fades out in the air, the viewer sees the boxing Guard arms on
  top of the stock fall legs. That is "the game's own fall" the plan hands over to. I have not seen that pose in the
  place.

**Land** plays when the body was airborne, is now grounded, and its last vertical speed was 34 studs/s down or
faster:
- priority Action;
- weight max(1 - speed/24, 0.25), so at 25 studs/s it plays at its floor weight of 0.25.

**Effects at the press.** `fx:KitSpecial` → `KitFx.wingbeat` (`src/client/Fx/Kits/KitFx.luau` lines 1196-1258). At
Startup (frame 6) it emits:
- a mirrored pair of `VsCrescents` "wing" particles, 2.2 studs either side of the root and 1 stud up (size 6, life
  0.25 s);
- `VsFeathers` (5 feathers, 0.7-0.9 s).

**BUG: the rest of that effect never runs.** Line 1238 reads `cfg.Depth + 3`, and the entry has no `Depth`, so the
callback errors there. The floor downdraft ring, the roll dust and the `dragon_wing` sound never play.
- Effects stay cosmetic, so gameplay is unharmed.
- It is outside the animation and outside this task (`src/` is not to be touched here). It is listed so the plan's
  "the gust lines up with the downstroke" check does not wait on a downdraft that cannot appear.
- The effects remake is paused until the moves settle (memory "Movesets serve ring-outs").

---

## 5. What the new clip needs from the pipeline (read)

1. **A keying script** `animations/hand/wingbeat_blender.py` (or a name of the plan's choosing), on the pattern of
   `animations/hand/jet_dash_blender.py`:
   - `END, STRIKE, FREE` constants;
   - the first and last keys are the kit stance exactly;
   - action properties `ht_loop`, `ht_priority`, `ht_start`, `ht_end`, `ht_strike_frame`, `ht_free_frame`;
   - it writes `animations/hand/out/<move>.json` holding one clip with **`"id": "new"`**. The exporter picks the clip
     by that id. The J5 review's finding 4 says `knees.py` and `leg_timing.py` pick clips by NAME, so the bake's name
     must be the name passed to them, or they check nothing and print a false pass.
   - Warning: the J5 review's finding 7 says that script itself is **the wrong method**: poses typed as numbers, legs
     aimed by Python instead of Blender IK, handles set by code, a formula "life" layer. Copy its export plumbing,
     never its way of making poses.
2. **An entry in `animations/hand/blender_moves.py` `MOVES`**, for example
   `"DrgT": dict(bake=..., strike=6, free=...)`. The exporter:
   - always writes `priority = "Action2"` and `whole = true`;
   - writes `seconds` from the last key;
   - writes every frame;
   - knows only `strike` and `free`. A `fall` marker needs a change to the exporter, and the plan's section 6 lists
     that.
3. **Removing `DrgT` from `gold/anim/dragon_moves.py`.** Otherwise `to_game.py` writes it again into
   `KitMoves/DragonMoves.luau` and `tests/QClip.spec.luau` fails on the duplicate.
   - **`gold/anim/to_game.py` has another session's uncommitted edits** (5 insertions, 3 deletions in `git status`).
     Leave that file to its owner, and coordinate before regenerating.
4. **A new upload**, with its id put in `AnimAssetIds.DrgT` (line 75). The old `DrgTRun` upload is unused.
5. **Any code changes** the plan chooses, for the falling ending and the FREE_AFTER behaviour (sections 3 and 8). They
   go in QClip with a spec, in AnimController, and in SpecialController for other players' screens.

---

## 6. The measured poses

All values are at 60 fps, read from the clip modules the game requires.

### R6 geometry worth knowing for "the arms are the wings" (computed)
- The arm turns about a pivot 0.5 below its top, at the inner face of the arm. From that pivot to the bottom of the
  arm (the fist) is 1.5 studs along the arm.
- With the shoulder in its rest place, a hanging arm puts the fist at side 1.5, height 2.0.
- A straight arm raised level out to the side puts the fist at **side 2.5, height 4.0**. A full T is therefore
  **5.0 studs from fist to fist**. The plan's "two-thirds as wide as a full T" is about 3.3 studs apart, if
  "wide" means the span. The plan does not say whether it means the span or the angle.
- The Dragon's stance slides its arms (non-zero translations in the arm Transforms, for example the right arm 0.70,
  -0.26, -0.27). Its shoulder pivots sit at R (1.39 side, 3.24 up, 0.41 forward) and L (-0.89, 3.21, 1.30 forward),
  not at the rest spots. The clip's first and last frames must use the stance's exact Transforms, translations
  included.

### `DrgStance`: the Dragon's kit stance (AnimClipsKitStyles, a 132-frame loop, Idle; frame 0, breathing changes it by under 0.05)
- **Body:**
  - lean +1.0, roll +0.3;
  - the chest turned 16 degrees to its right (an orthodox stance, left side forward);
  - chest centre at height 2.98;
  - hips 1.98 (sunk 0.02);
  - neck 3.98, head 4.48.
- **Hands:** a high Muay Thai guard. Both forearms point up and forward.
  - Right (rear) hand: side +1.44, up 4.35, forward 1.43; arm 47 degrees above level, pointing forward.
  - Left (lead) hand: side -0.34, up 4.23, forward 2.25; arm 43 degrees up, way +30.
  - Span 1.78.
- **Feet:**
  - right at side +0.60, forward -0.54 (behind), sole centre 0.10 up;
  - left at side -0.55, forward +0.55;
  - legs swung 12 and 13 degrees.
- **Stance fault, not the new clip's.** The left foot sits 0.44 studs in front of the top of its own leg (the leg top
  is at forward +0.11). That is against the "foot never in front of the top of the leg" memory, and frames 0 and END
  carry it. It is the same kind of fault the J5 review listed for InfStance (finding 10).

### `Sprint`: the run (AnimClips, 32 frames, a 0.533 s loop, Movement, two steps)
- **Torso:**
  - lean **36 to 40**;
  - chest yaw swinging ±17, roll ±4.4;
  - chest height 2.78-3.14, hips 1.99-2.35 (a 0.35 bob each step).
- **Arms:** both fists FORWARD, 1.24-2.33 in front, at heights 2.5-3.8.
  - The arms point 29-35 degrees above level and nearly straight ahead (way -12 to +15).
  - The fists are close together: span 0.95-1.29.
  - The arms are slid down and forward (the right arm's pivot at height 1.9-2.7).
- **Legs:** cycling.
  - The feet swing from about 0.46 in front to 2.67 behind and kick up to about 2.1 high.
  - Peak foot speed is about 30 studs/s.
- **In play:** at RunSpeed the stride speed is 1.05-1.5 (a cycle of 0.51-0.36 s); a Shift dash pushes it to 1.8
  (0.30 s).

### The Shift dash (read: CombatConfig `Dash`, AnimController)
It **has no clip of its own**.
- **Travel:**
  - a ground flight with a burst of 70 + 0.9 × speed, up to 190, over 0.22 s, front-loaded (Taper 1.5);
  - a standing dash covers about 50 studs in about 0.2 s;
  - exit speed share 0.3, boost exit 1.5 × RunSpeed; Cooldown 1.8.
- **Look:** the body shows **the Sprint at weight 1, at a top stride of up to 1.8** (a cycle of 0.30 s), so its
  silhouette IS the Sprint's (lean 36-40, fists forward, legs cycling).
- **Brake:** the Brake clip plays only once the speed is back under 52.5.
- **With M1 held:** the dash punch `DrgDash` plays instead: lean -20 rocking to +28, a hold at 0.25 s, `free` at
  0.567 s.

### `DrgT` now in the game (KitMoves/DragonMoves, 46 frames, strike 6, whole)
- **Lean:** upright throughout, -5.5 to +5.8.
- **Frames 1-6:**
  - the arms spread out and DOWN from the guard (the hands never rise above 4.35);
  - by frames 6-8 the fists are at height 2.2-2.4, out to the sides (side ±2.07-2.10), the arms 55-65 degrees below
    level, pointing straight out (way ±78-94), span about 4.2;
  - the right knee drives up: the right foot at height 2.39, forward 2.06;
  - hand peak speeds 40-59 studs/s at frames 3-5, right foot 58 at frame 4.
- **Frames 7-22: a near-static hold.**
  - The hands move about 1-3 studs/s.
  - The span widens slowly to 4.88 at frame 23.
- **Frames 23-46:** back to the stance.
- **Verdict on it as reference:** a hop-and-hold of the old upward Wingbeat. It has no forward drive, no lean and no
  glide shape.

### The old keyed `DrgT` (AnimClipsKitStyles; replaced in the game by the KitMoves one)
- 36 frames, keys 0, 3, 6, 20, 36, strike 6, whole.
- At frame 3 the arms are UP: 50 degrees above level, span 5.65. The torso drops 0.6.
- Frame 6 is a downstroke, with the hands at about 134 studs/s, and the knee comes up.
- It is the one hand-made Dragon clip that ever opened the arms high before the beat.

### `InfT`: the Jet Dash J5 (KitMoves/BlenderMoves, 54 frames, strike 5, free 38; failed review, "restart")
- **Lean:**
  - peak **67 at frame 9**;
  - the fastest lean change is 670 degrees/s at frame 6;
  - the flight lean is 54-64.
- **Arms in the flight:** swept BACK (way ±145), near level (-3 to -27 degrees below), span about 4.5.
- **Legs:** the right foot trails 0.8-1.3 up.
- **Hands:** 77 studs/s at frame 3.
- **At `free` (38):** a stride matching the Sprint (lean 40).

### `Land` (AnimClips, 18 frames, 0.3 s, Action, whole body)
- Lean 24 easing to 7 over 18 frames.
- On frame 0 the arms are thrown back and down: way ±130-152, 32-45 degrees below level, span 4.2.

---

## 7. Against the Sprint, the Shift dash and the Jet Dash: facts the plan's "where the oomph comes from" needs

These are measured facts, put side by side. The conclusions are the plan's to draw.

**What the Wingbeat has that nothing else has:**
- **The only one that leaves the floor on purpose.**
  - Neither the Sprint nor the Shift dash ever leaves the floor.
  - The Jet Dash flies flat.
  - The Wingbeat climbs 4 studs at 14 degrees, hangs within half a stud of the top for 14 frames (20-34), then drops
    at up to 42 degrees.
- **The longest decay of any travel.**
  - The Shift dash is spent in about 0.2 s, and its silhouette never changes.
  - The Wingbeat runs 90 → 25 over 0.7 s.
  - Its fastest change of speed is in frames 6-9, the same place the vault's dash timing puts the strongest pose (see
    section 10).
- **No other move opens the arms out and up before it goes.**
  - Sprint, Shift dash, DrgDash, InfT and Land all keep the hands forward or swing them back.
  - Only the old keyed DrgT (frame 3, span 5.65) ever did.
  - The live DrgT spreads them out and DOWN.

**The risk to measure against.** The plan's rise and float pose (section 4: "chest settles to about 35 degrees, arms
trailing behind and slightly out, legs together and trailing") sits:
- **inside the Sprint's lean range (36-40)**;
- **next to the Jet Dash's swept-back flight arms** (way ±145, near level).

The J5 review's first finding was a held, tipped torso with the arms along the body "sliding" for 22 frames (10-31).
The Wingbeat's float sits on frames 20-34 and its whole glide on 12-46 (34 frames, 0.57 s), so it has more time to
read as a held slide than the Jet Dash had. The vault's dead-hold line (section 10): every joint under about 4
degrees/s for more than 0.3 s.

| | Sprint | Shift dash | Jet Dash J5 (failed) | Live DrgT | Plan's Wingbeat (a) |
|---|---|---|---|---|---|
| Lean | 36-40 | 36-40 (it is the Sprint) | 67 peak at f9, 54-64 in flight | -5 to +6 | arch back ~10 (f0-6), 30 at f12, 35 in the rise, 35→25 in the float |
| Arms | fists forward and together, 30 up | same | swept back ±145, near level | out and 55-65 down, held | out and ~30 up (f6), behind the hips (f12), trailing back and out |
| Legs | cycling | cycling, faster | rear foot trailing up | right knee up, held | together and trailing, then under |
| Strongest pose | none (cyclic) | none (speed only, front-loaded) | f9 (+3 after the set-off), then held | f6-8, then held 16 frames | f12 by the plan's words |
| Leaves the floor | no | no | no (flat) | no (the old clip went up) | yes, 4 studs, f6-46 |
| Length | loop 0.30-0.51 s | ~0.2 s | 54 frames | 46 frames | to f64 on the floor by the plan |

---

## 8. Where plan section 4 (`design/kits/ringout_mobility_anims_v1.md` lines 453-571) disagrees with the code, or assumes something not there

1. **"Arrival on the floor, `free` at the landing" and "Recovery, about frames 52 to 64" cannot both show.**
   - When a floor Wingbeat lands (frame 46-47) its flat speed is 25. That is at least 18, so FREE_AFTER fades the clip
     out over 12 frames from the moment it reaches `free`.
   - The two-step landing would show only while fading, and the recovery to the stance at 52-64 would never be seen.
   - It does not matter whether the player holds W: the speed at touchdown is always 25, so the fade starts at once.
2. **"From frame 46, the falling ending" also only shows during that fade**, if `free` sits at or before 46. At the
   end of an air flight the flat speed is again 25.
3. **The falling ending has no marker and no code.**
   - The plan says "the code already knows whether the flight ended 'landed' or not, so it picks the ending (section
     6)".
   - The reason is known, but only on the mover's own client, and nothing picks an ending.
   - Section 6's `fall` marker, the `"KitT"` WAITS entry and the helper are all unbuilt.
   - A falling ending reached by a jump inside the same clip meets the J5 review's finding 3: a jump to `free` moved
     limbs 2.2-2.96 studs in one frame. The same note's lesson: "a different ending is its own clip, crossfaded in by
     code, never a time jump inside the same clip". The owner's answer is "one clip", so the plan must say how one
     clip carries two endings without that pop. For example, the ending that needs no jump could be the air's (the
     main use), with the floor ending entered from a pose that matches the flight's pose at the landing frame. That
     suggestion is mine.
4. **"The flight ends at frame 48" (in the air).**
   - The computed end is frame 46.8 by distance, or 51 by the time cap if steering lengthened the path.
   - Frame 48 is where the arc returns to the set-off height, which is not an end condition.
5. **"About 32 studs".** The config comment says "about 33", `QShape.distance` gives 32.67, and the plan's in-play
   measurement was about 31. These are small differences, but the builder should use 32.67 and the frames in
   section 2.
6. **"The gust ... frames 6 to 18".** The server's deadline is 0.22 s after the startup, which is frame 19 (section 2).
   - The client's own crescents and feathers fire at frame 6.
   - The downdraft ring and the `dragon_wing` sound are broken (the `Depth` bug, section 4), so in a film today the
     downstroke has no ring under it.
7. **"Needs from the project: ... Nothing else for (a)".** Not so. The clip also needs:
   - its `MOVES` entry;
   - its removal from `gold/anim/dragon_moves.py`, which is blocked behind another session's uncommitted
     `to_game.py`;
   - a new upload id;
   - the ending code (items 1-3);
   - possibly a QClip spec. A copy of the InfT test would demand `free` at 50-59, after the floor landing (section 3).
8. **The pitch of the glide.**
   - The plan keys the chest at 30-35 through a path that climbs at 14 degrees and dives at 27-42.
   - The code adds no pitch and no bank (yaw only), so all the "flying" angle has to be keyed.
   - The descent (34-46) has the body falling steeply while the clip's chest is still tipped. Nothing in the game
     will tilt the body to match the path.
9. **The reference.**
   - The plan cites `uD8VGwMVEv8` at "library line 124". It is on line 130 of `63 VFX Creation/VFX Reference
     Library.md`, filed only for a "needle-thin four-point glint on the raised blade before hit 3" at 24-29 s. Its
     wings have not been studied.
   - **No wing-flap, wing-dash or glide reference is on file** anywhere in the library.
   - Two lines are related but are not about wings:
     - line 43, the owner's jump and FALL stills, which say how a body in the air should hang;
     - line 340, Thor's charged hang `izr3EWAsShg` 0:51-0:54, "a charged hang in the air that does not look like
       levitating".
10. **"Arms rise ... to about 30 degrees above level".** This does not conflict with anything, but here is the
    evidence on file:
    - Guide 4 §3 records the owner on our jump: the arms "go up a little too much", settled at a little under a T.
      That was one piece, so it is taste evidence, not a rule.
    - Library line 43 says of jump and fall alike: "arms out to the sides near shoulder height, forearms and hands
      turned up".
11. **"The legs land one after the other, a heavy two-step landing".** The game's Land clip will not help on the floor
    (the touchdown is about 22 studs/s down against its 34). Any weight on landing has to be in DrgT itself, and, by
    item 1, inside a 12-frame fade.
12. **From the air there is no floor to push off.** The set-off's "both legs push off the floor together" happens in
    mid-air in the move's main use. The shape is identical in both cases (the glide replaces the vertical speed, so
    the fall resets).
13. **The class "tall and heavy".** In the code that is the Dragon class `Windup 1.15` for basic punches. It does not
    change the Wingbeat's timing.
14. **The plan's own figures that match the code:**
    - leaves at 90 forward and about 23 up (22.76);
    - 73 at frame 12 (72.8) and 58 at frame 18 (58.2);
    - 41 at the top (41.2);
    - within half a stud of the top from 20 to 34 (3.55 and 3.57);
    - the top at frame 27 (27.1);
    - the floor landing at about frame 46 (6 + 40.2).

---

## 9. Numbers the builder needs (60 fps; clip frame 0 = the press)

**Fade-in.**
- 0-2: the clip fades in over 2 frames from whatever was playing: the stance, the Sprint, Guard on stock Fall in the
  air, or another swing.

**Markers.**
- **6: `strike`** (it must be 6: Startup 0.1 × 60, and the QClip pattern allows ±1). This is the set-off.
  - The client starts the flight here, or a frame later.
  - The crescent and feather effects fire here.

**The flight's beats.**
- 6-12: fastest travel, 90 → 72.8, height 0 → 1.95. The steepest drop in pace is 6-9.
- 7-8 to 19: the server's gust (behind and beside the take-off point, radius 9).
- 22: pace back to RunSpeed (49.9); the FOV push is gone.
- 20-34: the float, within 0.5 of the top. The top is 27, at 4.00 studs and 41.2 studs/s.
- 34-46: the descent, height 3.57 → 0.78, travel angle -13 → -39.
- 46-47: the floor end (landed or arrived), at 25 studs/s forward and about 22 down.
- 46.8 / 51: the air end by distance / by the time cap.
- After an air end: falls of 5, 10, 20 and 40 studs after 12, 18, 26 and 37 more frames. The Land clip plays if the
  fall lasted more than about 9 frames.

**Fades and the lock.**
- `free` + 12: the clip is gone (FREE_FADE 0.2 s at speed ≥ 18, which always holds at the end).
- 60: the lock ends (1.0 s).
- Clip end - 5.4: SwingEndFade, if the clip reaches its end at all.

**Distances and poses.**
- 32.67 studs; 14.6 by frame 18; 22.0 at the top (27).
- Start and end on `DrgStance` frame 0 exactly, translations included.
- The full-T span is 5.0 fist to fist; hanging fists are at side ±1.5, height 2.0.

**Rules the build is held to** (from the owner's rules, the memories and the vault):
- keyed in Blender with its full tools: IK and foot locking, f-curves and handles, NLA layers, motion paths, onion
  skin, curve cleanup;
- no typed poses;
- no limb pushed into the torso: the J5 finding was a leg top slid 1.0-1.42 into the torso;
- every limb pair checked for overlap every frame;
- `knees.py`, `leg_timing.py` and `smooth.py` run on a bake named for the id they are given, with "0 clips" treated as
  a failure;
- the frames right after `free` continue the hand-off motion (J5 finding 2).

---

## 10. Vault notes used (by path inside the vault)

- **`56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`**, the last two sections:
  - the J3 cause: the most extreme pose at the END of the build, measured against a Sprint already at 36-40;
  - the J5 review's lessons:
    - "a punchy start bolted onto the old flight is still the old flight": each beat must change shape;
    - the clip keeps playing during the fade after `free`;
    - the checks pick clips by name;
    - no leg tops slid into the torso.
  - Its "how to avoid it": measure the Sprint and dash clips first, write how the new one differs in silhouette and in
    where its most extreme pose sits, and put the strongest pose at the push.
- **`08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash".**
  - A 0.30 s lean, with a key at 0.045 s pushed 45% further than the travel pose, settling at 0.255 s with 18% past
    upright, reads as momentum, not a slide.
  - The same note's Holds line: a dead hold is every joint under about 4 degrees/s for more than 0.3 s.
  - My arithmetic, not the note's: mapped onto the Wingbeat's set-off at frame 6, that puts the push-past at about
    frame 9 and the settle at about frame 21.
- **`08 Animation/03 Authoring/Animating Creatures and Monsters.md`**, line 91, the flap cycle:
  - "a powerful downstroke (wings forward and down, body lifts) and a recovery upstroke (wings fold, body dips)";
  - the body's bob is out of phase with the wings.
  - The Wingbeat has only the downstroke, and the body lifts on it: the arc starts on frame 6.
- **`08 Animation/03 Authoring/Roblox Animation Guide 4 - Second Study, Reactions, Air and the Real Camera.md`** §3:
  - jump: arms in a V; fall: arms trade places, legs split;
  - the owner on our jump: the arms "go up a little too much", settled a little under a T. One piece; taste evidence.
- **`63 VFX Creation/VFX Reference Library.md`**:
  - line 43: the jump and FALL stills (feet trailing behind the torso, the hip slightly in front, arms out near
    shoulder height);
  - line 45: the push-dash feel;
  - line 50: the dash pose (torso about 50 degrees forward and low, front leg in front);
  - line 130: `uD8VGwMVEv8`, glint only;
  - line 340: Thor's hang.
  - Not on file: any wing, flap or glide reference. The plan's "to find" list stands.
- **`56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test Artifacts.md`**, line 608:
  - setting `HT_Kit` from the server makes the CLIENT play that kit's Q, but the SERVER uses the saved profile's kit;
  - a play test of the Wingbeat must equip the Dragon in the profile, or the server's gust results are not the
    Wingbeat's.
- **Session Reviews:** none in `56 Field Notes` cover the Q moves or a glide.

---

## 11. What I could not check

- **Nothing was seen in Studio** (the task forbids opening it). Specifically:
  - the stock `Animate` Fall pose under the Guard arms in the air;
  - whether the floor landing ends "landed" or "arrived" (the plan measured 0.67 s; both land within a frame of
    46-47);
  - whether the uploaded `77455946810296` matches `DragonMoves.luau` frame for frame;
  - how the Roblox fade blends the frames after `free`.
- **Other players' screens:** the code shows no `QRunEnded` there. Not tested with two clients.
- **The exact extra rise and distance** when the move is pressed from a jump. The 5 studs and 36 studs in the plan
  were not re-measured.
- **The Sprint phase at the moment of hand-off** (the Sprint loops underneath).
- **The camera's push-in and lag** during the 90 studs/s set-off.
- **Taste:** whether option (a) reads as comic, and how wide the stroke may be before it does. That stays the plan's
  open question for the owner, judged at full speed.
