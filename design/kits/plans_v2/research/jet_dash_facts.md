# Jet Dash (InfT) rebuild: project facts, checked in the repository (2026-12-07)

This is the set of facts for the rebuild of the Inferno's Q mobility move, the Jet Dash: the clip `InfT`, played by
`SpecialController` `play.Combust`, configured as `CombatConfig.Specials.Combust`. Every number below was read from the
code or measured from the clip data in the working tree of branch `combat-study`. None of it comes from memory or from
the old plan. Frames are counted at 60 a second from the moment of the press: clip frame 0 is the frame `PlaySwing`
starts `InfT`.

**Second pass (2026-12-07, 14:20, HEAD 86710e7, `src/` and `tests/` clean).** Every code claim below was read again
against the current files, the line numbers updated, and both measuring scripts re-run: their output is byte-identical
to the first pass (`recheck/` in the scratch folder). New in this pass, marked **[2nd pass]**: LiveLegs' own-legs fade
rates (2.10), the Sprint's stride at the hand-off (2.8), what S held mid-jet really does (1.4), the earliest "blocked"
frame (1.3), the startup guard (1.6), the camera's render order and the Shift dash's view (3, 5.2), how each tool fails
on a wrong id or name (6), and a clash between a separate stop clip and the owner's "one clip each" answer (7.16).

**How the numbers were made.**
- Flight speeds, distances and the field of view are the game's own rules run step by step at 60 Hz, in scratch scripts
  (`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\facts_fov.py` and `facts_measure.py`).
  They were not filmed in Studio.
- Clip measurements use `gold/tools/r6_clips.py` with Blender 5.2's python, on the Sprint and InfStance exported from
  the Luau config, and on the J5 bake `animations/hand/out/jet_dash.json` (its id is "new", its name "J5").
- The edits to `FxController.luau`, `CombatController.luau` and `ClashController.luau` that were uncommitted in the first
  pass are now in commit 86710e7 (swing sounds). `MoveFov` and `SetViewOffset` are unchanged by it.

Section 7 lists where the old plan (`design/kits/ringout_mobility_anims_v1.md` section 2, and the parts of 0 and 6 it
relies on) disagrees with the code. Section 8 lists what could not be checked.

---

## 0. The timeline the clip is keyed to (60 fps)

| Clip frame | What the game does (straight run, on the floor, nothing in the way) |
|---|---|
| 0 | Press. `PlaySwing(character, "KitT", 0.08)` starts `InfT` with a 2-frame fade-in (SWING_FADE 0.033 s), at speed 1. `fx:KitSpecial` fires. |
| 0-4 | Startup, 0.08 s (4.8 frames). The body keeps whatever it was doing: standing still, or running at its own speed. |
| 5 (±1) | Set-off. The direction is read now, from the keys held at this moment, else the facing. `fx:DashPuff` fires, `fx:MoveFov` starts, and the first flight step writes 50 studs/s. |
| 5-29 | The build: speed +3.57 studs/s every frame, 50 → 135.7 at frame 29. |
| 30 | Speed 80 (only 1.21 studs of the 39.9 are left, floored at the exit speed 80). |
| 31 | The flight ends, reason "arrived", flight clock 0.433 s, 40.02 studs travelled. Momentum takes over at 80 studs/s. |
| 33 | `casting` clears (lead 0.5 s + 0.05). |
| 38 | `free` (InfT's `free` = 38/60). If the body's flat speed is 18 or more, the clip fades out over 0.2 s (frames 38-50) into the Sprint. |
| 42 | Endlag over (0.5 s lead + Recovery 0.2 s). From here any swing with a `strike` cuts the clip. |
| 48.6 | Natural end fade begins (Length − SwingEndFade 0.09), but only if the clip is still the swing, i.e. the body was under 18 studs/s at 38. |
| 54 | J5's last frame. |

Why the set-off is "5 ±1": `afterStartup` is a `task.delay(0.08)`. It resumes in the Heartbeat of frame 5 (t = 0.083).
The flight's first step then runs in the next render step. The first frame the body is seen moving is therefore 5 or 6.
That is my reading of Roblox's frame order; it was not measured.

---

## 1. Specials.Combust and QShape

### 1.1 The numbers (`src/shared/Config/CombatConfig.luau`, `Specials.Combust`)

| Field | Value | Meaning |
|---|---|---|
| Cooldown | 7 s | |
| Startup | 0.08 s | Press to set-off |
| Shape | "build" | Even acceleration |
| From, To | 50 → 140 studs/s | Speed at the start and end of the build |
| Seconds | 0.42 s | Length of the build |
| SteerDegrees | 90 | Degrees per second that A/D can turn it |
| ExitRun | 1.6 | Exit speed is 1.6 × RunSpeed 50 = 80 studs/s |
| FovPerSpeed | 0.06 | Field-of-view widening per stud/s above 50 |
| ShoveRef, ShoveLeast, ShoveMost | 95, 0.7, 1.3 | Shove scaling against speed |
| Radius, Tall | 4, 5 | Shove reach around the path |
| Recovery | 0.2 s | |
| Launch, Lift | 45, 15 | |
| Hitstun | 0.25 | |
| Stagger | 12 | |
| Gain | 8 | |

Related numbers:
- **Movement:** RunSpeed 50, MaxSpeed 100, Acceleration 45, CoastDeceleration 40, OverspeedDeceleration 25,
  BrakeDeceleration 110, ReverseAngle 120, AirControl 0.25, LandingCarry 1.15.
- **Dash.WallMargin:** 2.5.
- **Gravity:** not set by the project (no Gravity in `default.project.json`), so Roblox's default 196.2. The project's
  tools assume 196.2.

### 1.2 The speed curve and the distance (`src/shared/Core/QShape.luau`)

The shape's maths:
- `QShape.pace(cfg, t)` for "build" is `From + (To − From)·t/0.42`, clamped to the shape's length.
- `QShape.distance` is the area under it: (50 + 140)/2 × 0.42 = **39.9 studs**.
- `QShape.rise` is nil for "build": the jet has no rise or fall of its own.

The flight writes `pace = min(QShape.pace(shapeT), max((distance − travelled)/dt, exitSpeed))` every step. That means
the last steps are cut by the distance left but never go below 80. The flight ends as "arrived" when
`travelled ≥ distance − 0.5` or `t ≥ seconds` (0.42 + FlightExtra 0.05 = 0.47 s).

At 60 Hz, set-off on clip frame 5:

| Clip frame | Speed written (studs/s) | Travelled before this step (studs) |
|---|---|---|
| 5 | 50.0 | 0.00 |
| 6 | 53.6 | 0.83 |
| 7 | 57.1 | 1.73 |
| 8 | 60.7 | 2.68 |
| 9 | 64.3 | 3.69 |
| 10 | 67.9 | 4.76 |
| 11 | 71.4 | 5.89 |
| 12 | 75.0 | 7.08 |
| 13 | 78.6 | 8.33 |
| 14 | 82.1 | 9.64 |
| 15 | 85.7 | 11.01 |
| 16 | 89.3 | 12.44 |
| 17 | 92.9 | 13.93 |
| 18 | 96.4 | 15.48 |
| 19 | 100.0 | 17.08 |
| 20 | 103.6 | 18.75 |
| 21 | 107.1 | 20.48 |
| 22 | 110.7 | 22.26 |
| 23 | 114.3 | 24.11 |
| 24 | 117.9 | 26.01 |
| 25 | 121.4 | 27.98 |
| 26 | 125.0 | 30.00 |
| 27 | 128.6 | 32.08 |
| 28 | 132.1 | 34.23 |
| 29 | 135.7 | 36.43 |
| 30 | 80.0 (distance limit) | 38.69 |
| 31 | END "arrived", exit 80 | 40.02 |

What this means for the clip:
- **140 is never reached.** The fastest frame is 135.7 at frame 29. Frame 30 is already the 80 exit step, a drop of
  56 studs/s in one frame, and frame 31 is the end.
- **The 0.05 s FlightExtra never matters on a clean run.** The distance check ends the flight at 0.433 s, before the
  0.47 s limit.
- **Speed figures assume the body moves exactly as written.** On the floor the Humanoid is driven through WalkSpeed,
  `Move()` and the velocity together. Expect ±1 frame.

### 1.3 The ending: every reason and when it fires (`MovementController.luau`, flight step, lines 1501-1543)

The flight step checks these in order, every render step:

1. **"landed"**: `comesDown` (a spec with `landEnds`, or a shape whose `rise` is falling) while grounded and
   t ≥ 0.05. **Never fires for Combust:** it has no `landEnds` and `rise` is nil.
2. **"arrived"**: `travelled ≥ distance − 0.5`, or t ≥ `seconds` (0.47 s). This is the normal end, at frame 31. It
   also ends every run that was shortened by a wall seen at the cast (section 1.6).
3. **"contact"**: `stopWhen()` returns true. **Never fires for Combust:** it has no `stopWhen`. Fighters on the path
   are shoved and the jet passes on.
4. **"blocked"**: all of these at once:
   - more than 3 steps;
   - t > 0.1 s. **[2nd pass]** The flight clock `f.t` only starts counting on the step after the first one that moves
     (line 1474: `if f.steps > 0 then f.t += dt`), so t is 0 on frame 5, 1/60 on frame 6, and passes 0.1 on **frame 12**
     (frame 11 gives exactly 6/60, which passes only by rounding). Plan for frame 12; allow 11;
   - not a hover;
   - the measured speed (`hud.speed`) is under 20% of the last pace written;
   - travelled < 90% of the distance.

   In practice: an unexpected solid thing (a fighter's body, a moving part, a slope edge) between frame 12 (11) and
   the point where 35.9 studs have been covered (about frame 28). At those frames the pace written is 75-132 studs/s,
   so "under 20%" means the body measured under 15-26 studs/s: a dead stop, not a graze.
5. **"stunned"** (line 1122): checked separately each step when the fighter is stunned, or has the HT_Frozen or
   HT_Ultimate attribute.
6. **"knocked"** (lines 424, 831, 854, 872): another fly, launch or dive starts, or `endJump` runs. `endJump` runs on
   a hit's knock (`_knock`), on `_bodyReset`, on being frozen, and on the stun lock.

**On every end** (lines 1528-1541):
- `keep = exitSpeed` (80). The "contact" case would use `min(exitSpeed, contactSpeed)` instead.
- `Momentum.moving(state, along, 80)`.
- The velocity is set to `along × 80`. Its Y is kept on the floor; in the air it becomes `min(Y, 0) × 0.2`.

**This includes "blocked".** After a wall stop the body is told to keep moving at 80 into the thing that stopped it.
How that plays (a bump, a push into the wall) was not seen in play.

**After the end, by key** (Momentum):

| Key held | What the speed does |
|---|---|
| W | Eases from 80 toward 50 at 25 studs/s² (OverspeedDeceleration). Frame 38: 77.1; frame 50: 72.1; frame 60: 67.9; back to 50 about 1.2 s after the end. |
| None | Coasts down at 40 studs/s². Frame 38: 75.3; frame 50: 67.3; frame 60: 60.7; passes 18 studs/s 1.55 s after the end. |
| S | Brakes at 110 studs/s². 67 at frame 38; under 52.5 at about frame 46. The Brake clip can show from about frame 53 (section 2.9). |
| (in the air) | Every rate is multiplied by AirControl 0.25 (`Core/Momentum.luau` line 182): with W held the overspeed decays 6.25 studs/s², with no key 10 studs/s² **[2nd pass]**, with S 27.5. On landing, the speed is carried up to 57.5 (LandingCarry 1.15 × 50). |

**From a running start** the body is already at 50, so the set-off shows no change of speed at frame 5. From standing
it goes 0 → 50 in one frame.

### 1.4 Steering with A and D, and the S key

**Before the set-off.** The direction is read once, at the end of the startup (frame 5): `aimed(root)` →
`KitThrow.aim`. It takes the held movement keys in world space (`MovementController._keysAim` → `worldInput`, the same
input the run uses), else the body's facing. So **S held at frame 5 sends the jet backwards**, towards the camera. The
body then turns to face its path through the AlignOrientation (Responsiveness = `FacingResponsiveness` 60,
MaxAngularVelocity infinite) within the first frames of the flight. Nothing in the clip knows about that turn.

**During the flight.** Each step, when keys are held, `QShape.steer(dir, input, rad(90)·dt)` turns the path toward the
keys by at most **1.5 degrees a frame**. Over the 26 moving steps that is at most **39 degrees** in total.
- **A or D:** bends the path toward that side at the full rate.
- **W:** along the path, so no turn.
- **S held during the flight:** there is no braking or reversing mid-jet; the path turns 1.5° a frame toward the keys.
  **[2nd pass] Which side it turns to is not fixed.** `QShape.steer` wraps the angle with
  `(to − from + π) % 2π − π`. When S points exactly opposite the path the result is −π (a left turn, facing −Z), but
  when the jet was aimed with W from the same camera, "exactly opposite" is only true to rounding: a difference of
  π − 1e-16 gives +π and a right turn, π + 1e-16 gives −π and a left one. Once the camera has turned even slightly
  (the Follow camera swings behind a moving body), S points a little to one side of straight back and the jet bends
  that way. So the clip and the plan must treat "S mid-jet" as "a 39-degree bend to either side", never as a brake.

`travelled` is summed step by step (`open.walked`) because the path bends, so a curved jet still covers 39.9 studs.

**How the body shows a turn.** The body faces its path: `align.CFrame = lookAt(along)` every step. During the flight
`rootJoint.C0` is forced to `baseC0`, so **the code adds no lean or bank while the jet burns.** Any bank into a turn
would have to be a code lean, since the clip cannot know the keys. After the end, the normal turn lean comes back
(`LeanMaxDegrees` 18 × turn × speed/MaxSpeed).

### 1.5 In the air

- **Which mode is used:** `ground = onFloor(root) and not glides`. `onFloor` is a raycast 4 studs down from the root,
  ignoring fighters, made at frame 5.
- **On the floor:** each step sets WalkSpeed = pace, calls `Move(along)` and sets the velocity with its Y kept. If the
  floor ends mid-jet (a ledge), the body keeps being driven flat while gravity pulls it down. The jet does not end:
  "landed" cannot fire.
- **In the air:** `_fly` calls `ChangeState(Freefall)`. Each step sets the velocity to `dir × pace` with **Y = 0** and
  **no half-step gravity correction**, unlike the hover and glide branches, which add `g·dt/2`. Gravity then acts for
  the whole step, so the body sinks about 0.027 studs a frame, about **0.7 studs over the jet**. It does not hold its
  height exactly.
- **The clip:** the same `InfT` plays in the air. The Sprint underneath has weight 0 when not grounded, so after the
  `free` fade the clip hands over to whatever the airborne state shows (not traced: section 8).

### 1.6 Walls known at the cast

Before flying, `runT` shortens the distance with `clip(root.Position, dir, 39.9)` =
`Moves.clipDash(distance, DashPath.wall(from, dir, distance + 2.5), 2.5)`. That is the distance to the wall minus 2.5,
at most 39.9.

- **A wall within reach:** the run is shorter but has the **same** pace curve. It ends as **"arrived"** when the
  shortened distance is used up, so QClip **keeps the flight frames playing** while the body has stopped. The body is
  then also sent on at 80, into a wall 2.5 studs ahead.
- **A wall closer than 3.5 studs:** the distance is under 1, `runT` returns and **there is no flight at all**. The clip
  has already started at the press (frame 0), so the whole flight plays in place, with no `onEnd`.
- **[2nd pass] The startup guard.** `afterStartup` (SpecialController lines 211-218) runs the set-off only if the cast
  is still this one (`castToken == token`), `casting` is still set and `canAct(character)` (not stunned, not in an
  ultimate, not frozen, not blocking). If any fails during frames 0-4 there is no flight and no `onEnd`. A server end
  (`SpecialEnded` with a reason other than "done") cancels the clip with `CancelSwing` (FAST_FADE); a stun the server
  never reports as a cast end would leave InfT playing its flight in place, like the wall case above.

### 1.7 Endlag and the hit

- **Endlag:** `specialLead(Combust)` = Startup + `QShape.seconds` = 0.5 s; with Recovery 0.2 the endlag ends at 0.7 s
  (frame 42). `casting` clears at 0.55 s (frame 33). SpecialController's `ended` with `why ~= "done"` calls
  `anim:CancelSwing` (lines 713, 731).
- **The shove:** base × clamp(speed/95, 0.7, 1.3) (`QShape.shove`). It is 0.7 × base from the set-off until 66.5
  studs/s (about frame 10), 1.0 at 95 (frame 18), and the full 1.3 from 123.5 studs/s (frames 26-29).

---

## 2. How the clip is played: QClip, SpecialController, AnimController

### 2.1 The press (`SpecialController.luau` `runT`, lines 486-538; `play.Combust` line 542)

`play.Combust` already calls `runT(character, root, "Combust", cfg, token, "KitT")`. The side `"KitT"` maps to the clip
`InfT` through AnimController's `KIT_SWINGS` (`KitT = prefix .. "T"`, line 131). In order:

1. `anim:PlaySwing(character, "KitT", 0.08)` at the press.
2. `fx:KitSpecial`.
3. `afterStartup(token, 0.08, ...)`:
   - computes `dir`, `seconds` = 0.42 and `distance` = the wall-clipped 39.9 (it returns if under 1);
   - fires `fx:DashPuff` and `fx:MoveFov(0.42, pace, 0.06)`;
   - builds the flight spec, with `seconds = 0.42 + 0.05`, `exitSpeed = 50 × 1.6 = 80`, `steer = rad(90)` and
     `ground = onFloor and not glides`;
   - because the side is `"KitT"`, sets `spec.onEnd = function(reason) anim:QRunEnded(character, reason) end`;
   - calls `movement:Fly(spec)`.

### 2.2 PlaySwing for InfT (`AnimController.luau` lines 1037-1173)

- **Run twin:** it would choose `InfTRun` when the speed is ≥ 18 (`RunVariantSpeed`) and a track of that name exists.
  None exists: `ClipBuild` only makes a legless Run twin for clips that are neither `loop` nor `whole`, and `InfT` is
  `whole`.
- **Other swings:** every other playing track whose clip has a `strike` is stopped with SWING_FADE (0.033 s).
- **Fade-in and speed:** InfT plays with fade SWING_FADE (2 frames) at speed `min(strike/windup, 1)` =
  min(0.0833/0.08, 1) = **1**. Only an M1 may be played faster than drawn.
- **Bookkeeping:** `swingName` = "InfT" and `strikeArm` = "Right Arm" (`CLIP_ARMS`/`SWING_ARMS`).

### 2.3 The fades (AnimController)

| Name | Seconds | Frames | Used for |
|---|---|---|---|
| SWING_FADE | 0.033 | 2 | PlaySwing's fade-in, and stopping the other swings |
| LATE_FADE | 0.1 | 6 | A follow-on M1 pressed late (FOLLOWS) |
| `cfg.SwingEndFade` | 0.09 | 5.4 | A swing's natural end: when `TimePosition ≥ Length − 0.09`, `Stop(0.09)` (line 840) |
| FREE_FADE | 0.2 | 12 | The `free` hand-off (line 850) |
| FAST_FADE | 0.05 | 3 | CancelSwing (stun, knock, a refused special) |
| Sprint/Stance weight fades | 0.12 (`FadeSeconds`), 0.15 for Guard | | |

### 2.4 The `free` hand-off (lines 168-187, 838-852)

`FREE_AFTER["InfT"] = Clips.InfT.free` (38/60) is registered at load for every `prefix.."T"` clip that has a `free`.
Each frame, when the swing is still playing, `TimePosition ≥ free`, and the flat speed is ≥ 18:
`swing:Stop(FREE_FADE)` and `swingName = nil`. Under 18 studs/s nothing happens at `free`, and the clip plays on to its
natural end fade.

### 2.5 A track keeps playing while it fades out

`AnimationTrack:Stop(fade)` ramps the weight to 0 over `fade` while the track **keeps advancing at its speed**. This is
Roblox behaviour, and the reason the J5 stop frames 38-50 showed during every run-off (review finding 2). To hold a
pose while it fades, `AdjustSpeed(0)` must come before `Stop()`. The project already does this elsewhere (lines 759,
1457, 1492). Setting `TimePosition` is a time jump: the pose moves in one frame.

### 2.6 QRunEnded and Core/QClip (lines 1382-1398; `src/shared/Core/QClip.luau`)

`QRunEnded(model, reason)` only acts if the current swing is playing and has a `free`. It calls
`QClip.onRunEnd(Clips[name], reason, track.TimePosition)`:

| Situation | Result | What the code then does |
|---|---|---|
| "stunned" or "knocked" | "stop" | `CancelSwing` (FAST_FADE 0.05) |
| "arrived", or no `free` | "keep" | Nothing: the clip plays on |
| Any other reason (blocked, landed, contact) before `free` | "jump", `free` | `track.TimePosition = free`, a **time jump** (review finding 3: limbs moved 2.2-2.96 studs in one frame) |
| Any other reason at or after `free` | "keep" | Nothing |

For Combust the only reasons that can reach it are "arrived", "blocked", "stunned" and "knocked".

`QClip.FlightExtra = 0.05`. `QClip.travelEnd(strike, shapeSeconds, extra)` = (strike + shapeSeconds + extra) × 60 =
(5/60 + 0.42 + 0.05) × 60 = **33.2** for InfT. That formula is the clock limit, not the distance end: the real end is
frame 31.

### 2.7 CancelSwing (lines 1358-1375)

`Stop(fade or FAST_FADE)` on the current swing, `swingName = nil`, then any callbacks waiting on its strike run with
`true` (refused).

### 2.8 The Sprint underneath (lines 925-969)

- **It never stops.** The Sprint is always playing. Unseen it sits at OFF_WEIGHT 0.001, so it runs on and keeps its
  own phase.
- **Weight:** `clamp01((speed − 6)/16)`, i.e. 0 at 6 studs/s and full at 22, when grounded and not braking; otherwise 0.
- **Stride:** `AdjustSpeed(stride)` each frame, with:
  - `stride = ramp × pace`;
  - `pace = clamp(speed / 50, 0.45, 1.2)`. AnimController's `maxSpeed` is `GameConfig.Movement.MaxSpeed` = 50, so
    pace is capped at 1.2 from 60 studs/s up;
  - `ramp` grows from 1.05 to 1.5 over 3 s of grounded running at ≥ 35 studs/s (`RunRampMinShare` 0.7 × 50) and falls
    3 times as fast.

  During the jet on the floor the stride is therefore **1.26 to 1.8**, depending on how long the player had been
  running before. One Sprint loop (32 frames authored) then lasts **25 to 18 frames**.
- **[2nd pass] Stride at the hand-off (frame 38), worked out:** speed 75-77 there, so `pace` = 1.2. `runTime` grows only
  while grounded at ≥ 35 studs/s, which on a jet from standing starts at frame 5 (50 studs/s at once): by frame 38 it is
  0.55 s, so `ramp` = 1.05 + 0.45 × 0.55/3 = 1.13 and the stride is **1.36** (one loop = 23.5 frames; over the 12-frame
  FREE_FADE the Sprint advances 16.3 authored frames, one stride). After 2.45 s or more of running before the press the
  stride is the full **1.8** (one loop = 17.8 frames; 21.6 authored frames over the fade). A press from a short run sits
  between. The film must name which of these it shows; 1.36 (from standing) and 1.8 (long run) are the two ends.
- **Phase at the hand-off:** arbitrary. The Sprint has been running at a varying speed since the character spawned, and
  nothing sets its `TimePosition`.
- **Hidden during the clip:** on the floor at speed ≥ 22 the Sprint is at full weight under InfT. InfT is Action2 and
  keys all six joints, while the Sprint is Movement priority, so it is hidden until the fade. In the air its weight is 0.
- **Scripted dashes** (`fighter.dashing`, the ultimate's rush, not the jet) force weight 1 and stride
  1.5 × 1.2 = 1.8.

### 2.9 The Brake

- **Clips:** Brake is a loop, Action priority, 0.4 s; BrakeSettle is 0.4 s (`AnimClips.luau`; Brake asset
  96524679763373).
- **When it shows:** only while braking, i.e. grounded, speed 8 to 52.5 (MaxSpeed 50 × 1.05), and slowing at ≥ 52
  studs/s² for 0.12 s.
- **Weight and fades:** WeightMin 0.55, FadeIn 0.04, FadeOut 0.07.
- **After a jet:** above 52.5 a slowdown counts as a propel fading, not a brake. So with S held after a full jet the
  Brake can only show from about frame 53. Being Action priority, it is hidden under InfT or a stop clip at Action2.

### 2.10 LiveLegs rewrites the legs in play (`src/client/LiveLegs.luau`, `src/shared/Core/Legs.luau`)

LiveLegs runs in PreSimulation, after the animator has blended every track and before physics. It rewrites the blended
Motor6D Transforms of the legs: `Legs.bend` keeps each foot behind its knee. Its strength is

`share(torso.UpVector.Y, 0.6, 0.85) × share(legAxis.Y, 0.3, 0.6) × (1 − share(footLow, 0.5, 1.2)) × share(forwardness, −0.9, 0.3)`

where `share` is a smoothstep. In words:
- **Torso:** full correction with the torso tipped under about 32 degrees, none past about 53 degrees. At the Sprint's
  40-degree lean it is still at about **74%**.
- **Leg:** full with the leg within about 53 degrees of vertical, none past about 72.5.
- **Foot:** full with the foot's low point within 0.5 studs of the floor, none above 1.2.

For InfT the `kicking` argument is `strikeArm` "Right Arm", which never matches a leg, and InfT is not in `OWN_LEGS`
(line 73, which holds only `BrzUp`). So **InfT's legs are rewritten in play** whenever its torso is under about 53
degrees: the coil, the run-off, the stop and the stance ends. During the jet's own lean past 53 degrees they are left
alone. During the 0.2 s `free` fade `swingName` is already nil, so the blended clip-plus-Sprint legs are corrected the
same way.

None of the tools in section 6 apply this correction: they measure the clip as authored. Adding `InfT` (and a stop
clip) to `OWN_LEGS` keeps the legs exactly as keyed. Between 1.5 and 18 studs/s with no swing playing, LiveLegs' walker
plants the feet in the world (`WALK_FROM`/`WALK_TO`, line 76).

**[2nd pass] The own-legs handover, traced** (`LiveLegs.luau` lines 256-268, AnimController lines 1840-1858). Every
frame each leg's corrected pose is `Legs.bend(keyed)`, then lerped back toward the keyed pose by `leg.own`. `leg.own`
rises by 12 a second while the clip is in OWN_LEGS (or the leg is the kicking one) and falls by 7 a second otherwise.
So with InfT in OWN_LEGS:
- at the press the legs go from "corrected stance" to "as keyed" over **5 frames** (0.083 s), a blend, not a pop, but
  any gap between the stance's corrected legs and InfT frame 0's keyed legs shows as 5 frames of leg drift;
- at `free`, when `swingName` goes nil, the legs go back to "corrected" over **8.6 frames** (0.14 s), inside the
  12-frame FREE_FADE: the run-off's blended legs are bent by LiveLegs growing over frames 38-46, then at about 74% at a
  40-degree lean (less on a swung-back leg or a foot over 0.5 studs up, none on a foot over 1.2 up);
- a stop clip in OWN_LEGS keeps `own` at 1 across the swap (the name changes, the flag stays true): no pop there.
FADE_IN 0.05 / FADE_OUT 0.15 / FADE_IN_AFTER_KICK 0.15 are the walker's weight, not this.

### 2.11 Other players' screens

On `SpecialStarted`, other clients play `PlaySwing(character, "KitT", cfg.Startup)`:
- They get **no `QRunEnded`**: their copy of the clip never jumps or swaps.
- Their `free` hand-off still runs, from that character's replicated flat velocity.
- They see no gust: Combust has no Distance/Speed fields.

On others' screens a wall stop therefore plays the flight frames on, and then the stop frames once the speed is under 18.

### 2.12 How InfT reaches the game

1. **Keying and bake:** `animations/hand/jet_dash_blender.py` keys the clip and bakes it to
   `animations/hand/out/jet_dash.json` (r6 clip format, every frame).
2. **Generated module:** `animations/hand/blender_moves.py` writes `src/shared/Config/KitMoves/BlenderMoves.luau`
   (generated, then StyLua). Its `MOVES = {"InfT": dict(bake=..., strike=5, free=38)}`. It takes the bake entry whose
   **`id` is "new"**. It writes `loop = false`, `priority = "Action2"`, `seconds = <last frame>/60`, `strike`, `free`
   if given, `whole = true`, and every frame. It cannot write any other field.
3. **Registration:** `src/shared/ClipBuild.luau` lines 96-107 put `remade[name] or KitClipBake.bake(keyed)` into
   `Clips` **only for names in `AnimClipsKitStyles`**. A KitMoves clip without a same-named stub there never reaches
   the game. `AnimClipsKitStyles.InfT` is the old Blastoff stub (40 frames, strike 8, whole), kept only as the name
   carrier. `lune/export_hand_rbxm.luau` lines 138-145 have the same rule.
4. **Export:** `lune run export_hand_rbxm [names]` writes `.rbxm` files to `animations/export/`.
5. **Upload:** `animations/upload_clips.py` uploads (needs `ROBLOX_API_KEY`) and writes `AnimAssetIds`. InfT is now
   91887384269691 (J5).
6. **Live use:** `ClipData.wanted(name)` requires an `AnimAssetIds` entry in a live game. In Studio every client builds
   the KeyframeSequence itself. `AnimController.KnitStart` makes a track for every name in `Clips`.

**The other exporter is not the route.** `animations/export_hand_clips.py` exports every action carrying `ht_start` in
any `.blend` under `animations/hand/` into `AnimClipsHand.luau`. The `jet_dash_J*.blend` files' InfT actions carry
`ht_start`, so **running it would copy old Jet Dash takes into AnimClipsHand.** AnimClipsHand has no InfT now.

### 2.13 What code must change: a separate wall-stop clip crossfaded in, and a run-off after `free`

These are proposed changes to `src/`, not made here.

**a. A new clip, `InfTStop` (the wall stop).**
- **Making it:** keyed in Blender as its own action and baked to its own file, e.g.
  `animations/hand/out/jet_dash_stop.json` with id "new".
- **Generator:** in `animations/hand/blender_moves.py`, add `"InfTStop": dict(bake=..., strike=0)` to MOVES. Teach the
  writer two optional fields for InfT: `stop = "InfTStop"` and, if 2.13e is taken, `sprintAt`.
- **Fields:** priority Action2, `whole = true`, no `free`. It needs a `strike`: `strike = 0` is truthy in Luau, so
  PlaySwing's "stop every other swing that has a strike" cuts it when the player punches after the endlag.
- **Registration**, one of two:
  - (i) add an `InfTStop` stub to `design/kits/pose_kit_styles.luau` and regenerate `AnimClipsKitStyles` with
    `lune run design/kits/pose_kit_styles`; or
  - (ii) change `ClipBuild.build` (lines 96-107) and `lune/export_hand_rbxm.luau` (lines 138-145) to also take
    `remade` clips that have no stub.

  (ii) is cleaner for every future Blender clip. (i) touches nothing shared.
- **Going live:** export, upload, then an `AnimAssetIds.InfTStop` entry, without which a live server never loads it.
- **Type:** `QClip.Clip` gains `stop: string?`.

**b. `Core/QClip.onRunEnd` returns "swap".**

```lua
if reason == "stunned" or reason == "knocked" then return "stop", nil end
if reason == "arrived" or clip.free == nil then return "keep", nil end
if at < clip.free then
	if clip.stop then return "swap", clip.stop end
	return "jump", clip.free -- clips with no stop clip keep today's behaviour
end
return "keep", nil
```

**c. `SpecialController.runT` tells a short run apart from a full one.**
- Keep `local short = distance < QShape.distance(cfg) - 1`. For KitT, call
  `anim:QRunEnded(character, if reason == "arrived" and short then "blocked" else reason)`.
- When `distance < 1` (no flight at all), call `anim:QRunEnded(character, "blocked")` before returning, so the stop
  plays at once instead of the whole flight in place.

**d. `AnimController.QRunEnded` handles "swap" with no time jump.**

```lua
elseif what == "swap" and to and fighter.tracks[to] then
	track:AdjustSpeed(0) -- the flight pose holds while it fades: none of its later frames show
	track:Stop(STOP_FADE)
	local stop = fighter.tracks[to]
	fighter.swingName = to -- CancelSwing, PlaySwing and LiveLegs now see the stop clip
	stop:Play(STOP_FADE, 1, 1)
```

- **STOP_FADE:** a new constant, about 0.05 to 0.1 s (3 to 6 frames).
- **Strike state:** `strikeArm` and `strikePending` stay as they are. InfT's strike (frame 5) has always passed before
  a block can happen (t > 0.1).
- **Natural end:** `FREE_AFTER` has no `InfTStop`, so the stop clip plays to its own end and fades out over 0.09 s into
  whatever is underneath. At a wall that is the stance (speed under 1.5).
- **Starting pose:** the swap can come from any flight frame: "blocked" from frame 12 (11) to about 28; **[2nd pass]** a
  short arrival treated as a stop (change c) from any frame 6-30, because a wall seen at the cast shortens the run to
  any length (a wall 6 studs ahead ends it by about frame 8); and frame 5 when there is no flight. The crossfade blends
  whatever flight pose is showing into InfTStop's first frame over STOP_FADE, in joint space. The builder must check
  the blend from at least frames 5, 8, 12, 16, 20, 24 and 28 for limbs passing through each other and for travel per
  frame. Which pose InfTStop starts from is a design decision (section 8).

**e. The frames after `free` are a run-off, and optionally the Sprint is put in step.**
- **The run-off:** frames `free` to `free + 12` show during FREE_FADE while the Sprint rises underneath. They must
  continue the run: no stop or settle there. `seconds × 60 ≥ free + 12` is already a QClip.spec rule. With the stop
  split out, InfT's frames after `free + 12` practically never show. They only show when the body is under 18 studs/s
  at `free`, which after change c means a stun, a knock or a hard S brake. So InfT can end soon after `free + 12` in a
  run pose.
- **Putting the Sprint in step (optional):** in the `free` branch (line 850), before `swing:Stop(FREE_FADE)`, set
  `fighter.tracks.Sprint.TimePosition = Clips[name].sprintAt`. At that instant the Sprint is fully hidden under the
  Action2 clip, so the jump does not show. Then hold its stride for the 0.2 s fade, e.g. a `fighter.pinStride` the
  Sprint block uses instead of `ramp × pace`. Without the pin, the Sprint advances 15 to 22 of its frames during the
  fade (stride 1.26-1.8) and the clip's 12 frames cannot match it at every stride.
- **The trade-off:** a run-off keyed to match the Sprint inherits the Sprint's faults (section 5.1: the foot lands
  1.05 studs in front of the leg, and the feet skate at every game speed).

**f. Legs.** If the feet are keyed with care (IK and foot locking), add `InfT = true, InfTStop = true` to `OWN_LEGS`
(line 73) so LiveLegs leaves them as keyed. Then check the handover pop described in 2.10.

**g. Optional run start.** A press while running fades in from the Sprint (lean 36-40 degrees, fists 1.2-2.3 forward,
a foot up to 1.56 off the floor) to frame 0 in 2 frames (section 4). Two possible fixes:
- an `InfTRun` start clip, which PlaySwing would pick by itself at speed ≥ 18 if the track exists. FREE_AFTER
  (lines 184-187), the `Clips[name].free` check in QRunEnded and the `stop` field would all need it too;
- a longer fade-in for KitT when running.

**h. `tests/QClip.spec.luau`.**
- **Keep:** the JET fixture (strike 5/60, free 38/60, seconds 54/60) and the "BlenderMoves names are in no other
  KitMoves module" test.
- **Add:**
  - the "swap" cases (blocked before `free` with a `stop` field → "swap", "InfTStop"; without → "jump");
  - a check that `Clips.InfT.stop` names a clip that exists in BlenderMoves;
  - a short-arrival case.
- **Rewrite** the "travel ends where its run does" window. It accepts `free` between `travelEnd − 1` and
  `travelEnd + 8` = 32.2 to 41.2, from a clock-based `travelEnd` of 33.2. The real end is distance-based, at frame 31
  (section 1.2). A `QClip.travelEnd` that steps the flight the way MovementController does (QShape.pace, the 0.5-stud
  tolerance, the exit-speed floor) would return 31.

---

## 3. The game camera, for a Blender film that matches it

- **Mode:** the stock Roblox camera. `default.project.json` sets `DevComputerCameraMovementMode = "Follow"` and
  `EnableMouseLockOption = false`. No project code moves the camera. The project's own ShiftLock (Ctrl) has
  CameraOffsetX 0. The LockCamera aim assist acts only while locked on.
- **Position:** measured in play and recorded in the vault (`08 Animation/06 Pipelines and Tooling/Blender Mastery 1 -
  Haymaker R6 Animation Pipeline, Taste and Self-Checks.md`):
  - 12.1 studs behind and 4.7 up from the root, about 15 degrees down, 12.6 from the head;
  - vertical FOV 70.

  In Blender (floor at z = 0, character facing −Y, root at z = 3): camera at (0, 12.07, 7.74) looking at (0, 0, 4.5),
  `sensor_fit = 'VERTICAL'`, `cam.data.angle` = the FOV below in radians, keyed per frame.
- **Following:** the camera keeps its offset from the root, so on a straight jet it travels with the body. The speed
  only shows through the ground streaming past. A film with a bare floor shows no build: the floor needs texture or
  markers every few studs.
- **The FOV widens; it does not push in.** The camera does not move closer. The FOV rises, so the body gets smaller on
  screen and the edges stream faster. Two terms add to the base 70:
  - **The jet's own widening** (`FxController:MoveFov`): `clamp((QShape.pace(min(t, 0.42)) − 50) × 0.06, 0, 12)`,
    with t from the set-off. It peaks at **5.4 degrees at t = 0.42 (frame 30)**, then fades to 0 over 0.15 s (gone by
    frame 40).
  - **The speed widening** (MoveController, `CombatConfig.Camera`): target `16 × clamp((speed − 35)/65, 0, 1)`, eased
    toward at rate 6 per second, about 10% of the gap a frame. It lags the speed, so it peaks at frame 29 at about 13.6
    rather than the target 16.
  - The Shift dash narrows by 6 degrees (DashFov). The jet does not.
- **[2nd pass] Every piece of code that touches the camera, and when it runs in a frame:**
  - MovementController's step (the jet's speed written) at render priority Input + 1, so before the camera;
  - the stock Roblox camera at Camera (200): **no positional lag** is added by the project; the Follow mode's own
    swing behind a moving body is Roblox's and was not measured;
  - `LockCameraController` at Camera + 1, **only while locked on**: a yaw pull toward the foe;
    `StaggerFeelController` also binds at Camera + 1 (a blur and a shake only while the player carries stagger,
    never in a clean jet);
  - FxController at Camera + 2: `MoveFov` (the jet's widening, slot "HT_DashZoom"), `SetViewOffset` (the speed term,
    written every frame by MoveController line 913), the camera kick (`KickFovPunch` 7, a shake) and the charge shake.
    The FOV is always `base + kick + dash + speed`; `base` is read once and kept in `self._baseFov`;
  - `ShiftLockController`: `CameraOffsetX` 0, so no side offset; Roblox's own shift lock is off;
  - Scriptable cameras only in ultimates (`UltimateController`) and the admin free camera.
  So for a film: the camera is locked to the root's offset (no lag), and only the FOV changes, per the table below.
- **The MoveFov cap.** `most` = `Effects.DashFovPunch` 8 × 1.5 = 12 degrees; the jet reaches 5.4, so the cap never
  acts. `FovPerSpeed` 0.06 is the only knob.

FOV per clip frame (straight jet; W held after the end; no-key rows are at most 1.3 degrees lower up to frame 60):

| Clip frame | Standing start | Running start (at 50) |
|---|---|---|
| 0-4 | 70.0 | 73.7 |
| 6 | 71.0 | 74.0 |
| 8 | 72.4 | 74.8 |
| 10 | 74.0 | 75.9 |
| 12 | 75.6 | 77.2 |
| 14 | 77.4 | 78.7 |
| 16 | 79.2 | 80.3 |
| 18 | 81.2 | 82.0 |
| 20 | 83.0 | 83.7 |
| 22 | 84.6 | 85.2 |
| 24 | 86.0 | 86.5 |
| 26 | 87.2 | 87.6 |
| 28 | 88.3 | 88.6 |
| 29 (peak) | 88.8 | 89.0 |
| 30 | 88.7 | 88.9 |
| 31 | 88.0 | 88.3 |
| 34 | 85.6 | 85.8 |
| 38 | 82.5 | 82.6 |
| 40 | 81.5 | 81.6 |
| 50 | 80.2 | 80.2 |
| 60 | 79.1 | 79.1 |

These assume `hud.speed` equals the speed written. The full tables are in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\facts_fov.txt`.

---

## 4. InfStance

**Where it lives.**
- `src/shared/Config/AnimClipsKitStyles.luau`, written by `design/kits/pose_kit_styles.luau`
  (`lune run design/kits/pose_kit_styles`). Uploaded as `AnimAssetIds.InfStance` 110439604719526.
- A 96-frame loop (1.6 s), Idle priority, keys at 0, 44, 53 and 96, Sine InOut.
- **Frame-0 pose** in clip values, degrees then studs (`CFrame.new(x,y,z) × CFrame.Angles(rx,ry,rz)`):
  - Torso {9.15, −4.05, −23.68, 0, 0, −0.1}
  - Head {−4.52, 2.44, 21, 0, 0, 0}
  - Right Arm {−11.94, 17.67, 157.89, 0.53, −0.61, −0.47}
  - Left Arm {−11.17, −18.75, −151.26, −0.82, −0.58, −0.48}
  - Right Leg {−14.36, 10.45, 2.74, 0.08, 0.26, −0.06}
  - Left Leg {−5.18, 14.71, −34.08, 0.17, 0.11, −0.04}

**What it does over the loop** (in studs from the root, floor 3 below; side + = right, fwd + = in front):
- Lean 10.0-11.6 degrees, yaw a constant 24, torso centre 2.86-2.90 above the floor.
- Right fist at (1.08, 1.09 forward, 3.98 high); left fist at (0.30, 1.90 forward, 3.85 high). The fists move under
  0.08 studs over the loop.
- Right sole at (0.70, −0.75); left sole at (−0.60, +0.90).

**Its own faults**, measured on frames 0 and 44:
- **Left foot in front of its knee:** the left sole is 0.85-0.89 studs in front of its leg top. The right is 0.33
  behind. `knees.py` gives 50% of frames on the heel, worst 0.89.
- **Soles under the floor:** the lowest corner is −0.062 studs (right) and −0.075 to −0.079 (left).
- **Right arm in the head:** 0.16 studs into the head box, by a grid test. The review's 0.19-0.24 used a different
  sampling.
- **Smaller overlaps:** arms into the torso 0.35 (right) and 0.23 (left), the Sprint itself reaching 0.49-0.50; legs
  into each other 0.04-0.05.
- **In play** LiveLegs corrects the stance's legs (upright torso, vertical legs, feet low: full strength). So the
  player does not see the authored 0.85. How far it pulls the foot back was not measured.

**Must the clip start and end on it exactly?**
- **Standing start:** InfT fades in over 2 frames from the stance at whatever loop phase it is in. The stance moves
  under 0.1 studs and 1.6 degrees, so frame 0 must lie within about 0.1 studs of the stance. Exactly frame 0, as J5
  does (J5 frames 0 and 54 equal stance frame 0 to 0.0000 studs), is the simple way.
- **Running start, the usual case for a mobility move:** the fade-in is from the Sprint (lean 36-40 degrees), so
  starting on the stance pops up to about 2 studs in 2 frames. Starting exactly on the stance does not help here; it
  needs code (2.13g).
- **End:** InfT's own end practically never shows (2.13e). InfTStop must end on the stance within the same about 0.1
  studs: it fades out over 0.09 s (5 frames) into the stance at any phase.
- **The faults come along:** copying the stance exactly copies its faults into frames 0-4 and into InfTStop's end.
  Fixing the stance is its own piece. It is live and used by the Inferno's idle. A jet clip must not differ from
  whatever stance is live by more than the fade hides. If InfT goes into OWN_LEGS, frame 0's legs should match the
  stance **as LiveLegs shows it**, not as authored.

---

## 5. The Sprint and the Shift dash, measured

### 5.1 The Sprint (`AnimClips.Sprint`; asset 82928981229152)

A loop at Movement priority, 0.533 s = 32 frames authored, two strides per loop. In play it runs at stride 1.26-1.8
during a jet (section 2.8), so one loop takes 25-18 frames.

| f | Lean | Torso centre h | Hip tops R/L h | R fist (side, fwd, h) | L fist (side, fwd, h) | R sole fwd / low | L sole fwd / low |
|---|---|---|---|---|---|---|---|
| 0 | 40.0 | 2.82 | 2.03 / 2.10 | (0.48, 1.92, 2.63) | (−0.70, 1.67, 3.24) | +0.46 / 0.02 | −2.65 / 1.35 |
| 4 | 38.1 | 2.79 | 2.06 / 1.98 | (0.68, 1.70, 2.97) | (−0.57, 1.88, 2.99) | −1.20 / −0.02 | −2.25 / 0.39 |
| 8 | 36.0 | 2.97 | 2.24 / 2.12 | (0.85, 1.40, 3.54) | (−0.22, 2.19, 3.05) | −2.43 / 0.85 | −1.05 / 0.00 |
| 12 | 38.1 | 3.08 | 2.35 / 2.26 | (0.89, 1.24, 3.73) | (−0.05, 2.33, 2.91) | −2.64 / 1.51 | +0.08 / 0.15 |
| 16 | 40.0 | 2.82 | 2.10 / 2.03 | (0.74, 1.33, 3.34) | (−0.36, 2.24, 2.54) | −2.65 / 1.35 | +0.46 / 0.02 |
| 20 | 38.1 | 2.82 | 2.04 / 2.04 | (0.52, 1.58, 3.15) | (−0.76, 1.99, 2.84) | −2.21 / 0.50 | −1.23 / −0.03 |
| 24 | 36.0 | 2.97 | 2.12 / 2.24 | (0.36, 1.87, 3.11) | (−0.84, 1.75, 3.46) | −1.04 / 0.00 | −2.43 / 0.85 |
| 28 | 38.1 | 3.13 | 2.26 / 2.45 | (0.36, 2.00, 3.02) | (−0.72, 1.64, 3.77) | +0.08 / 0.15 | −2.63 / 1.54 |

**Ranges over the loop:**
- Lean (the torso's tip) 36.0 (f8, f24) to 40.0 (f0, f16), all of it pitch. Yaw ±17 degrees (−17.1 at f27, +17.5
  at f11).
- Torso centre 2.78-3.14. Hip tops 1.95-2.45.
- Right fist: side 0.34-0.90, forward 1.24-2.00, height 2.63-3.74.
- Left fist: side −0.85 to −0.05, forward 1.64-2.33, height 2.54-3.78.
- Soles from 0.46 in front to 2.67 behind; lifted up to 1.56 high behind the body.

**The feet** (frame by frame in `facts_measure2.txt`):
- **Right foot:** lands at f0 at 0.46 in front and stays down to f5, sliding back to −1.59 (2.05 studs in 5 frames,
  **24.6 studs/s at stride 1**). It lifts behind to 1.56 high by f13, comes down behind at f21-22, then skims forward
  within 0.15 studs of the floor from f22 to f31 before landing again.
- **Left foot:** the same, half a loop later. Down f16-21, skims f6-15.
- **At touchdown the foot is 1.05 studs in front of its leg top.** `knees.py` gives 48% of frames on the heel, worst
  1.05. The Sprint breaks the knee-in-front, foot-behind rule.
- **The feet always skate in play.** The planted foot moves back at 24.6 × stride = 31-44 studs/s while the body moves
  at 50-80 (135 inside a jet). Feet that plant without sliding at 80 studs/s would need the Sprint at stride 3.25
  (rate = speed / authored ground speed; vault `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`,
  "Locomotion cycles"). The game caps stride at 1.8.
- **At 80 studs/s a truly planted foot moves back 1.33 studs a frame relative to the root**, so a contact patch of
  about 2.5 studs under the hip lasts about 2 frames.

**Contacts:**
- Right arm into the head 0.24 (f14); left arm 0.08 (f28).
- Arms into the torso 0.49 (f18) and 0.50 (f27).
- Legs into each other 0.13 (f21). Right arm into the right leg 0.12 (f0).

**Other measures:**
- Roughness by `flowcopy.jerk`: 0.043.
- `bodystats` flags it as outside the pros' range on legs-differ (116), head turn (15) and hand travel (3.3). The pros
  are attack clips.

### 5.2 The Shift dash (MoveController `run.dash`, `CombatConfig.Dash`)

It has **no clip of its own**. On the floor the body shows the Sprint at weight 1 and stride ramp × 1.2 (1.26-1.8).
The speed is far above what the Sprint's 24.6 studs/s authored ground speed covers.

| Case | Distance and speed | Exit speed |
|---|---|---|
| Standing | 50 studs in 0.2 s (`StandingDistance`, `StandingSeconds`), front-loaded (Taper 1.5) | max(own speed, 0.3 × dash speed, 1.5 × 50 = 75), capped at 100 |
| Running | Burst speed 70 + 0.9 × speed, at most 190, for 0.22 s. From a 50 run: 115 studs/s | Same; it eases back to 50 at 25 studs/s² |

The view **narrows** 6 degrees during the dash (DashFov), and the PropelGust effect plays.

**[2nd pass] Checked:** the Shift dash (`MoveController` `run.dash`, lines 300-336) calls `movement:Fly` with
`taper = Dash.Taper` and no clip at all: no `PlaySwing`, no `SetDash` (`SetDash` is only called by the ultimate's rush),
so the body shows the Sprint at weight 1 and the usual stride. It does **not** call `DashZoom`: the +8 widening
(`DashZoom`) belongs to the Q + Space propel (MovementController line 1741) and to kit "burst" moves (FxController line
941). During the Shift dash MoveController's eased target is −6 (it reaches about −4.3 of the gap in 12 frames at 10% a
frame). `InfDash` (the kit's dash punch, `DashLean`) is a different move, the old Jet Dash stand-in, not the Shift dash.

**Against the jet:**
- The Shift dash is front-loaded and narrows the view.
- The jet starts slower (50), builds to 135.7 over 25 frames, widens the view by up to about 19 degrees in total, and
  has its own clip.

---

## 6. The tools: how each selects clips and how to run it

Run everything from the repo root (`C:\Users\spicy\OneDrive\Documents\Haymaker Tussle`) unless a cwd is given, with
`PY="C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"`. The bake format is r6_clips:

`{id, name, loop, keys: [{t, poses: {part: {cf: [x,y,z, r00..r22], style, dir}}}]}`

**Give each bake the same `id` and `name`.** J5 had id "new" and name "J5", and the tools that select by name silently
checked nothing.

| Tool | Selects by | How to run | Notes |
|---|---|---|---|
| `gold/anim/smooth.py` | **id** | `"$PY" gold/anim/smooth.py <bake.json> <id>` | Near-stops, kinks, spin per frame. Its "roughness" is its own scale (J5 = 3.82), not the plan's 0.03-0.06. J5: 4 stops (f9, 15, 19, 27); kinks at 4, 16, 33, 38, 42, 44, 47, 48; spin L arm 22 degrees at f40, R arm 17 at f39. |
| `gold/anim/knees.py` | **name** | `"$PY" gold/anim/knees.py <bake.json> <name...>` | **A name that matches nothing prints "0 clips stand on their heels" and exits 0: a false pass.** Check that the count it read is 1. Only standing legs count (torso UpY ≥ 0.75, leg UpY ≥ 0.35, sole within 0.4 of the floor), so the jet's leaned frames are not checked at all. ALLOWED = 0.12. J5 (by name): 51% on the heel, worst 1.11 in front at 0.72 s. |
| `gold/anim/leg_timing.py` | **name** | `"$PY" gold/anim/leg_timing.py <bake.json> <name>` | Also loads `study/toolbox_anims/anims.json.gz` for the pro comparison. J5: together 0.68 (bank 0.96), like torso 0.64, lag −6, still 0.23, jerk 0.35. |
| `study/masterclass/tools/flowcheck.py` | **id** | `"$PY" study/masterclass/tools/flowcheck.py <bake.json>:<id>` | Written for strike clips (windup, strike, follow-through). Its verdicts on a dash are a guide only. J5: FLOWS, 1 miss (arms still moving 0.05). |
| `study/masterclass/tools/bodystats.py` | every clip in each file | `cd study/masterclass` then `"$PY" tools/bodystats.py <path to bake.json>` | Must run from `study/masterclass` (it reads `out/clips.json`). The pro set is 48 attack clips (lead-hand travel > 4), so hand travel on a dash will always read "outside". J5: hand travel 15.5 and 15.6. |
| `study/masterclass/tools/mine.py` | its own seven FX fighters | `cd study/masterclass` then `"$PY" tools/mine.py` | Only rewrites `out/mine.json` for those fighters. **Not for InfT.** |
| `study/masterclass/tools/flowcopy.py` `jerk(W)` | a function | Import it; read its signature first | The plan's "roughness 0.03-0.06" is this scale: mean third difference of part tips. J5 0.132, Sprint 0.043. |
| `animations/hand/blender_moves.py` | `MOVES` dict; the bake entry with **id "new"** | `"$PY" animations/hand/blender_moves.py` from the repo root (it uses `os.getcwd()`) | Writes `BlenderMoves.luau`, then runs `stylua` (must be on PATH). |
| `lune/export_hand_rbxm.luau` | names given; only names with an `AnimClipsKitStyles` stub | `lune run export_hand_rbxm InfT [InfTStop]` | Writes `animations/export/*.rbxm` for upload. |
| `tests/QClip.spec.luau` | | `lune run test` (all specs) | The JET fixture and the window rules in 2.13h. |

**[2nd pass] How each tool behaves on a wrong id or name (read from the code):**
- `smooth.py <bake> <id>`: `next(c for c in clips if c.id == clip_id)`. A wrong id **crashes** (StopIteration): loud,
  safe. No id given: it reports nothing and exits 0.
- `knees.py <bake> [names]`: **no names = every clip in the file**; a wrong name = nothing checked, "0 clips stand on
  their heels", exit 0 (the false pass). It also accepts a folder of `.rbxm` files (it dumps them with
  `lune run gold/tools/dump_anims.luau`). A leg counts as standing only when the torso's up axis is ≥ 0.75 (tipped
  41.4 degrees or less), the leg's up axis ≥ 0.35 (69.5 degrees or less) and the sole is within 0.4 studs of the floor
  (root at 3). So the Sprint's 36-40 degree frames ARE checked; a jet flight past 41.4 degrees is NOT.
- `leg_timing.py <bake> [name]`: always prints the bank's punch and walk tables first; no name = every clip; a wrong
  name = **only the bank tables, silently**.
- `flowcheck.py <bake>.json:<id>`: the text after ".json" minus its first character is the id. A wrong id = nothing
  printed for the clip, **silently**. A bare `<bake>.json` checks every clip.
- `blender_moves.py`: takes the entry whose id is exactly "new" (hard-coded); a missing one crashes.
- **So the bake for each clip should have `id` = `name` = "new"** (one clip per bake file), or `blender_moves.py` should
  be taught a per-move id. Then `smooth.py bake new`, `knees.py bake new`, `leg_timing.py bake new` and
  `flowcheck.py bake.json:new` all check the same clip, and every run must print that clip's name to count.

**What none of the tools measure:**
- LiveLegs' leg correction (2.10);
- the FREE fade's blend with the Sprint at its in-game phase and stride (2.8);
- the 2-frame fade-in from the Sprint on a running press.

`animations/hand/jet_dash_film.py` (the J5 film script) fades into the Sprint at frame 38 at a fixed stride 1.8 with
the vault camera. Its Sprint phase is chosen by the script, not by the game.

**Coordinates for Blender** (`animations/hand/r6_rig.py`, `r6_rig.blend`):
- A bone's local pose is the Motor6D Transform, Euler mode ZYX.
- Roblox (x, y, z) maps to Blender (−x, z, y). The character faces −Y. ROOT_HEIGHT 3.

---

## 7. Where the old plan disagrees with the code

1. **The exporter (plan section 0 and section 6).** The plan names `animations/export_hand_clips.py`, which writes
   `AnimClipsHand.luau`. The real route is the bake → `animations/hand/blender_moves.py` → `BlenderMoves.luau`.
   Running the plan's exporter would copy the old `jet_dash_J*.blend` takes (they carry `ht_start`) into
   AnimClipsHand. The plan's `ht_free_frame` action property is not used: `free` is a number in `blender_moves.py`'s
   MOVES.
2. **"`play.Combust` switches from `"DashPunch"` to `"KitT"`."** Already done: `runT(..., "KitT")`, line 543.
   `KIT_SWINGS` names `InfT` through `KitT = prefix .. "T"`, as the plan says.
3. **The machinery (section 6).** The plan asks for a `"KitT"` entry in `WAITS` and a helper beside `DashLean`. The
   code does neither. It uses `FREE_AFTER[prefix.."T"]`, `AnimController:QRunEnded` and `Core/QClip`, and has no
   WAITS entry for KitT.
4. **The speed table: "about 70 at frame 11, 95 at frame 17, 117 at frame 24 and 140 at frame 30".** The real values
   are 71.4, 92.9, 117.9 and **80**. 140 is never reached: the peak is 135.7 at frame 29, then frame 30 is the
   80-studs/s exit step and the flight ends at 31. Distances "6 / 14 / 27 / 40 by frames 11 / 17 / 24 / 30" are close
   (5.9-7.1, 13.9-15.5, 26.0-28.0, 38.7 then 40.0 at 31).
5. **"Frames 30 to 33: the flight lasts 0.05 s longer than its shape, at the end speed."** Wrong. The distance check
   ends it at frame 31 (t = 0.433 s). The 0.05 s FlightExtra is a clock limit that a clean run never reaches. The same
   wrong idea is built into `QClip.travelEnd` (33.2) and QClip.spec's window for `free` (32.2-41.2).
6. **"Arrival, `free` at frame 30."** The code's `free` is 38 (`blender_moves.py`, QClip.spec). The gap between the
   real end (31) and `free` is 7 frames of the clip's own arrival, at 80 studs/s.
7. **"Recovery, frames 42 to 54 ... The game's own run takes over at the end of the clip."** The run takes over at
   `free` (38), over 0.2 s, whenever the body is at 18 studs/s or more. That is almost always after a full jet. The
   clip **keeps playing** through that fade, so frames 38-50 are seen blended with the Sprint, and frames after 50
   are almost never seen.
8. **"A run cut short jumps to `free`" (section 6), as the plan's design.** That is the current code, and it is the
   flaw the review found (2.2-2.96 studs in one frame). Also:
   - "landed" and "contact" never fire for Combust;
   - a wall seen at the cast ends as **"arrived"**, so no jump happens and the flight frames play on while the body
     stands at the wall;
   - "blocked" can only fire between frame 12 (11 by rounding) and about frame 28.
9. **"The camera pushes in (`FovPerSpeed` 0.06), so the lean and the push-in should peak together at frame 30."**
   - The camera does not push in. The FOV **widens**: up to 5.4 degrees from the jet (peak frame 30) plus about 13.6
     from the speed term (peak frame 29), about 89 degrees in all at frame 29.
   - The speed term lags (eased at 6 per second), and the body gets smaller on screen, not bigger.
10. **"In the air: the same clip ... the jet ignores gravity while it burns."**
    - The same clip plays, but the jet does not fully ignore gravity: Y is zeroed each step with no half-step
      correction, so it sinks about 0.7 studs over the jet.
    - The Sprint has weight 0 in the air, so after the `free` fade the body shows the airborne state's clips, not a
      run.
    - Whether the jet runs "in the air" is decided once at frame 5 by a 4-stud raycast; a jet that runs off a ledge
      stays in floor mode and falls.
11. **"A and D turn the whole body (code), up to 90 degrees a second."** True per second, but the jet lasts 26 steps,
    so **at most 39 degrees in all**. S held during the jet curves it to one side; S held at the set-off sends it
    backwards toward the camera. The direction is read at frame 5, not at the press.
12. **"Preserve ... the Inferno's kickboxing guard as the start and end pose."**
    - The stance has its own faults (section 4).
    - A running press does not start from the stance at all: it fades from the Sprint in 2 frames.
    - LiveLegs rewrites the legs of any frame with the torso under about 53 degrees: the start, the run-off and the end.
13. **The plan's roughness target "0.03-0.06"** is `flowcopy.jerk`'s scale. `smooth.py`'s "roughness" is another scale
    (J5 3.82). The plan does not say which.
14. **"The exit, measured 79 studs a second."** The code sets exactly 80 (RunSpeed 50 × ExitRun 1.6) on the end step,
    then it decays (section 1.3).
15. **The plan's checks.** `knees.py` and `leg_timing.py` select by name and `smooth.py` and `flowcheck.py` by id. The
    plan's runs used "new", which `knees.py` read as "0 clips".
16. **[2nd pass] "One clip each" against a separate stop clip.** The owner's answer 3 (section 8: "One clip each for
    the floor and the air") and the plan's own reading of the Wingbeat ("its falling ending ... is not an extra clip,
    just a second end to the same one") both describe one clip per move with any second ending inside it. The review's
    finding 2 and the field-notes lesson say the wall stop must be its own clip, crossfaded in by code, because a
    second ending inside the clip shows during the `free` fade. The owner's answer was about floor and air versions,
    not about endings, so a stop clip does not contradict it in words, but the new plan must say plainly that the Jet
    Dash becomes two clips (`InfT` and `InfTStop`) and why, and ask for the owner's word if it is read as a conflict.
17. **[2nd pass] "Blocked" timing.** The plan treats any wall as a mid-run stop. In code a wall seen at the cast is an
    "arrived" ending (no jump, no stop), and "blocked" can only fire from frame 12 (11 by rounding) to about frame 28.

---

## 8. What I could not check, and decisions left for the plan

**Not checked** (no Studio, by the task's terms):
- **The Follow camera's turning:** how fast it swings round behind a body that turns (A/D, or S at the set-off), and
  whether it smooths the focus vertically. Its zoom limits. The position figures are the vault's single measurement.
- **The jet's turn in play:** how fast the AlignOrientation actually turns the body on an S-at-set-off jet.
- **Physics against the written speeds:** the Humanoid's real travel against the written speeds (±1 frame); `hud.speed`
  against the written speed (the FOV table assumes they are equal).
- **Roblox engine details:** that the place's gravity really is the default 196.2; the exact order of the press, the
  delay and the first flight step (the "5 ±1").
- **Other players' screens:** whether they show the clip at the same phase.
- **Blending:** Roblox's exact weight blending of an Action2 fade-out over a Movement track (linear in weight per joint
  is assumed).
- **The air:** what the body shows in the air after the `free` fade (the airborne state's clips were not traced).
- **LiveLegs:** how far it moves the stance's and the run-off's feet in play. (Whether OWN_LEGS switches the
  correction off at once is now answered from the code: it fades, 5 frames in and 8.6 out, section 2.10.)
- **After a block:** how the body behaves when "blocked" sends it on at 80 into the wall.

**Decisions for the plan, not facts:**
- InfTStop's first pose, given that it must crossfade from any flight frame 5-30.
- Whether the Jet Dash becoming two clips needs the owner's word against his "one clip each" answer (7.16).
- How each bake is named (id = name = "new", or a per-move id in `blender_moves.py`), so no check passes on nothing.
- Whether a short "arrived" run should exit at 80 into a wall at all.
- Whether the run-off matches the Sprint, inheriting its 1.05-stud heel landing and its skating, or plants properly
  while the Sprint is fixed as a separate piece.
- Whether to pin the Sprint's phase and stride at `free`.
- Whether to make a running-start variant.
- Whether the stance gets fixed before the jet is keyed from it.

---

## 9. Sources

**Code:**
- `src/shared/Config/CombatConfig.luau` (Specials.Combust, Movement, Dash, Camera)
- `src/shared/Core/QShape.luau`, `src/shared/Core/QClip.luau`, `tests/QClip.spec.luau`
- `src/client/Controllers/SpecialController.luau` (lines 140-200, 486-546)
- `src/client/Controllers/MovementController.luau` (lines 1455-1625, 2180)
- `src/client/Controllers/AnimController.luau` (lines 73-76, 160-229, 836-852, 925-969, 1037-1173, 1176-1210,
  1358-1398, 1836-1858)
- `src/client/Controllers/FxController.luau` (MoveFov lines 131-160, DashZoom 233-260, SetViewOffset 265-280, the kick
  495-530)
- **[2nd pass]** `src/client/Controllers/MoveController.luau` (the view lines 896-913, `run.dash` 300-336),
  `LockCameraController.luau`, `StaggerFeelController.luau`, `ShiftLockController.luau`,
  `src/shared/Core/Momentum.luau` (lines 178-230), `src/shared/Core/Endlag.luau`, `EndlagController.luau`,
  `src/shared/Config/GameConfig.luau` (Animation block lines 1225-1247, Movement MaxSpeed 50 at line 13)
- `src/client/LiveLegs.luau`, `src/shared/Core/Legs.luau`
- `src/shared/ClipBuild.luau` (lines 96-107), `src/shared/ClipData.luau`, `lune/export_hand_rbxm.luau` (lines 138-145)
- `src/shared/Config/KitMoves/BlenderMoves.luau`, `animations/hand/blender_moves.py`

**Clip data and pipeline:**
- `src/shared/Config/AnimClipsKitStyles.luau`, `AnimClips.luau`, `AnimAssetIds.luau`
- `animations/export_hand_clips.py`, `animations/hand/r6_rig.py`, `animations/hand/jet_dash_film.py`
- `default.project.json`

**Design and review:**
- `design/kits/ringout_mobility_anims_v1.md` sections 0, 2 and 6
- `design/kits/plans_v2/research/jet_dash_J5_review.md`

**Vault:**
- `08 Animation/06 Pipelines and Tooling/Blender Mastery 1 - Haymaker R6 Animation Pipeline, Taste and Self-Checks.md`
  (the game camera, measured)
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash"; "Locomotion cycles", T = L / v)
- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the Jet Dash lesson: a clip
  keeps playing while it fades; a different ending is its own clip, crossfaded, never a time jump)

**Scratch measurements:** `facts_measure.txt`, `facts_measure2.txt`, `facts_fov.txt` and their scripts in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\`.
