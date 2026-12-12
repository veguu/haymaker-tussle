# Beast Claw Drag (`BstT`, its dragging loop and the caught fighter's clip): project facts, checked against the repository

Written 2026-12-07 for the rewrite of `design/kits/ringout_mobility_anims_v1.md` section 3 (lines 337-451). Everything
here was read from the code on `combat-study` (HEAD bba2337; `src/` is unchanged since aea06e0) or measured from the
clip tables. Nothing in `src/` was changed and no Studio window was opened. The owner's agreed starting point for this
piece (section 8 answers, 2026-12-07): the move is keyed as a PAIR (the Beast and the caught fighter keyed together),
the carry gets its own DRAGGING LOOP clip, and otherwise there is one clip per move. The owner's newest rule applies:
the plan must leave the builder nothing to guess, and must say where the oomph comes from and how the silhouette and
timing differ from the Sprint and the Shift dash (the Jet Dash J3 verdict: "animation lacks oomph, reads like a leaning
slide").

The measuring scripts are in the session scratchpad,
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\`:
- `measure_clips.py` parses the Luau clip tables and places the six R6 parts per frame with `gold/tools/r6_clips.py`'s
  joints (linear between keys, as the game's sequences play them); its output is `clips.json`;
- `report_clips.py` prints the per-frame tables quoted below;
- `claw_shape.py` steps the QShape 'surges' curve;
- `plant_window.py` works out how long a claw can stay planted on the floor.

It was checked once against a known value: InfT frame 0 measures 10 degrees of tilt, yaw -24 and a sink of 0.1, which
is what `animations/hand/jet_dash_blender.py` says the Inferno stance is.

**Conventions used below.**
- Frames are at 60 a second, counted from the press. Frame 0 is the frame T is pressed, and also frame 0 of the clip.
- Space is Roblox's. The body faces -Z, so "forward" numbers are studs in front of the body along the travel.
- "Height" is studs above the floor. An R6 root sits 3 studs up and its torso's middle is at the root.
- "Tip" is the torso's lean forwards (+) or backwards (-) from upright.
- **"Yaw" here is + when the chest is turned to the body's LEFT.** The roll facts file uses the opposite sign.
- "Sink" is how far the torso has dropped below its standing height.
- The arm "end" is the middle of the arm's bottom face. The "claw tip" is the middle blade's point
  (`design/kits/beast_claws.py`), which is arm-space (0, -2.9, -0.28).

---

## 1. Which entry drives the move

The Beast's T (mobility slot) is the special **`BeastLeap`**. It is named "Claw Drag" in `src/shared/Config/Abilities.luau`
line 209-210, with the blurb "A low lunge the way you're moving, the claws driving you on. The first fighter you meet is
dragged along and thrown." Its numbers are `CombatConfig.Specials.BeastLeap`, `src/shared/Config/CombatConfig.luau`
lines 739-768:

| Key | Value | What it does in code |
|---|---|---|
| Cooldown | 7 s | `SpecialController._use`, server `SpecialService` |
| Startup | 0.1 s (6 frames) | the wait between the press and the run; also the clip's windup in `PlaySwing` |
| Shape / Count / Every | "surges" / 3 / 0.13 s | three bites, 7.8 frames apart (`Core/QShape`) |
| Peak / Low | 148 / 30 studs/s | each bite jumps to Peak and eases (squared) to Low |
| SkidSeconds | 0.27 s (16.2 frames) | after the third bite, Low falls in a straight line to 0 |
| FovPerSpeed | 0.04 | the camera widens with speed over 50 (section 3.6) |
| Contact | 5 studs | the server's catch reach |
| CarryEvery / CarryGap / CarryCatchUp | 0.03 s / 3.5 studs / 8 | the server's carry step, the gap it keeps, and how hard it corrects |
| Recovery | 0.22 s (13.2 frames) | the endlag after the run's lead |
| Launch / Lift | 50 / 10 | the throw at the end of a carry ("about 35 studs") |
| Hitstun / Stagger / Gain | 0.35 / 20 / 14 | the throw's |

There is no `SteerDegrees`, so there is no steering in the run. There is no `Distance`/`Speed` pair, so no dash gust
plays. The lead is `CombatConfig.specialLead` = Startup + `QShape.seconds` = 0.1 + 0.66 = **0.76 s (frame 45.6)**. The
endlag ends at 0.76 + 0.22 = **0.98 s (frame 58.8)**. `SkillLaunchCeiling` is 110.

## 2. The run, frame by frame

### 2.1 The shape (`src/shared/Core/QShape.luau`)

The shape lasts `seconds` = Count x Every + SkidSeconds = 0.39 + 0.27 = **0.66 s (39.6 frames)**.

- **The surge pace** is `Low + (Peak - Low) * (1 - into)^2`, with `into = (t % Every) / Every`.
- **The skid pace** is `max(Low * (1 - (t - 0.39) / 0.27), 0)`. Past the end the pace is 0.
- **No height.** `QShape.rise` is nil for "surges", so the shape has no height, no gravity of its own and no "landed" end.

The whole run is 31.16 studs at an average of 47.21 studs/s. Each bite is 9.01 studs, and 4.89 of those come in its
first third (2.6 frames). The skid is 4.05 studs.

### 2.2 The run at 60 fps (ideal physics, a standing press, nothing in the way)

The flight starts after the Startup: frame 6, give or take one frame for `task.delay` and for the clock starting on the
flight's second step. **Bites start on frames 6.0, 13.8 and 21.6. The skid starts on frame 29.4, and the shape ends on
frame 45.6.**

| Press frame | Speed (studs/s) | Studs moved in this frame | Studs from set-off |
|---|---|---|---|
| 6 (bite 1) | 148.0 | 2.23 | 0 |
| 7 | 119.7 | 1.79 | 2.2 |
| 8 | 95.2 | 1.41 | 4.0 |
| 9 | 74.7 | 1.10 | 5.4 |
| 10 | 58.0 | 0.85 | 6.5 |
| 11 | 45.2 | 0.67 | 7.4 |
| 12 | 36.3 | 0.56 | 8.0 |
| 13 | 31.2, then 142 at 13.8 | 0.89 | 8.6 |
| 14 (bite 2) | 142 (start) / 114.5 | 2.13 | 9.5 |
| 15-21 | 90.8, 71.0, 55.1, 43.1, 35.0, 30.7 | 1.71, 1.34, 1.05, 0.81, 0.65, 0.54, 1.25 | 17.7 by 21 |
| 22 (bite 3) | 136.2 (start) / 109.4 | 2.04 | 19.0 |
| 23-29 | 86.6, 67.5, 52.4, 41.2, 33.8, 30.3 | 1.63, 1.28, 0.99, 0.77, 0.62, 0.53, 0.50 | 26.8 by 29 |
| 30 (skid) | 28.9 | 0.47 | 27.3 |
| 33 | 23.3 | 0.37 | 28.6 |
| 36 | 17.8 | 0.28 | 29.7 |
| 39 | 12.2 | 0.19 | 30.4 |
| 40.3 | 9.8 | - | 30.66: the run ends "arrived" here (section 2.3) |
| 42 / 45 / 46 | 6.7 / 1.1 / 0 | 0.10 / 0.01 / 0 | (shape only; never reached on screen) |

The shape asks 148 at each bite start, but the measured peaks in play were 148, 129 and 136. The plan's line 353 says
this too: the physics step lands a little under the asked speed on some frames.

Three thresholds in this curve matter to the clip.
- **The run-off threshold.** The speed falls under 18 studs/s (`RunVariantSpeed`, the FREE_AFTER run-off threshold) only
  in the skid, from **frame 35.9**.
- **The Brake.** The speed falls under 8 (`BrakeMinSpeed`) from frame 41.3. Each bite is under 52.5 (the Brake's upper
  bound) for only 0.057 s, so the Brake blend never shows during the bites. It can show in the skid from about frame 37.
- **The camera.** It widens 3.92 degrees at 148 and not at all under 50. That is only for about the first 4.6 frames of
  each bite.

### 2.3 How the run ends (`MovementController.luau` lines 1468-1626; `Core/QClip.onRunEnd`)

The flight ends, in this order of checks:

- **"landed"**: a `landEnds` flight, or a glide coming down. **Never** for the Claw Drag (no `landEnds`, no rise).
- **"arrived"**: `travelled >= distance - 0.5` or `t >= seconds`. On an uncut run this comes on **frame 40.3** at
  9.8 studs/s. The exit speed is `min(pace(end) = 0, 25)` = **0**, so the Beast stops dead from about 10 studs/s in one
  step. The shape's last 0.5 studs (frames 40.3-45.6) never play.
- **"contact"**: no `stopWhen` is given, so never.
- **"blocked"**: all of these must hold:
  - more than 3 steps;
  - `t` > 0.1;
  - the flat speed is under 20% of the last pace;
  - `travelled` < 90% of the distance;
  - and **not** (`follows` and `heldBehind`).

  So a wall gives "blocked". A fighter in the lane does not (section 3.3).
- **"stunned" / "knocked"** come from outside the flight (the Beast hit during its run).

The distance is first clipped by walls (`Moves.clipDash` with `Dash.WallMargin`), not by the ring edge.

`QClip.onRunEnd(clip, reason, at)` decides what the clip does:
- "stunned" or "knocked": **stop**;
- "arrived", or a clip with no `free`: **keep**;
- any other reason before `free`: **jump** to `free`, and **keep** after it.

But `AnimController:QRunEnded` is only wired up when the side is "KitT" (`SpecialController.luau` line 522). The Claw
Drag passes "DashPunch" today, so **none of this runs for it now**.

`QClip.travelEnd(strike, shapeSeconds, extra)` = (strike + shapeSeconds + extra) x 60. It was written for build-shaped
runs, and for this move it gives 48.6. It does not describe the Claw Drag's real end (40.3 uncut, much later with a
carry), so it must not be used to place markers here.

## 3. What the code does today, press to recovery

### 3.1 The press (frame 0), on the Beast's own screen

`SpecialController._use` makes these checks and calls:
- **It refuses** while another cast runs, the body can't act, the endlag is busy, the body is already flying or diving,
  or the cooldown is running.
- **It starts the endlag** for the lead (`endlag:Start(skillId, 0.76)`) and calls `play.BeastLeap`.
- **`play.BeastLeap`** (lines 555-562) is `runT(character, root, "BeastLeap", cfg, token, "DashPunch", false,
  { carries = true })`.
- **The local "casting" flag** ends 0.81 s after the press.

`runT` (lines 486-539) does this:
- **At once:** `anim:PlaySwing(character, "DashPunch", 0.1)`, which plays `BstDash` (section 3.5), and `fx:KitSpecial`.
  `KitFx` has no player for BeastLeap, so nothing shows from it.
- **After the Startup** (`afterStartup`, `task.delay(0.1)`, only if still the same cast and able to act):
  - **The aim.** `dir = aimed(root)` is the movement keys, else the facing, and always flat. The body is not held still
    during the 0.1 s startup: it keeps whatever ground motion it had.
  - **The run's length.** `distance = clip(...)` is the wall-clipped 31.16.
  - **Effects.** `fx:DashPuff` and `fx:MoveFov`.
  - **The flight.** `movement:Fly(spec)` runs with these values:
    - `speed` = the average (47.2);
    - `seconds` = 0.66 + `QClip.FlightExtra` 0.05;
    - `shape = cfg`;
    - `ground = onFloor(root)` (a ray 4 studs down);
    - `exitSpeed` 0;
    - **`carries`**, which becomes `behind = 3` (CARRY_BEHIND), `follows = true` and **`seconds += 0.7`** (CARRY_WAIT).

    **The flight's hard cap is therefore 1.41 s after set-off, frame 90.6.**

### 3.2 The flight (`MovementController`, lines 1468-1626)

- **The clocks.** The flight clock `t` starts on the first step that moves it. The shape's own clock `shapeT` advances
  only while **not** `heldBehind`.
- **On the floor:** `humanoid.WalkSpeed = pace`, `humanoid:Move(along)`, and the flat velocity is set to `along x pace`.
  The Humanoid stays in the Running state.
- **In the air:** the velocity is set to `dir x pace` with Y = 0 every step. It is a flat run that sinks only by half a
  step of gravity each step. That is about 1.1 studs over the whole run at 60 fps with the default gravity of 196.2; no
  custom gravity was found in `src/`. The flight does not come down to the floor and has no lunge downwards.
- **The facing.** `align.CFrame = lookAt(along)` every step, so the body faces the travel the whole run. A run aimed
  sideways with the keys swings the body to the new heading at set-off (frame 6). Before that, frames 0-6 face the old
  way.
- **No lean.** `rootJoint.C0 = baseC0` every step, so the code adds no lean or bank. **Every degree of lean must be in
  the clip.**

### 3.3 Holding behind a fighter (the carry wait)

On every step with `behind` set, the client looks at **every** `HT_Combatant` (not only the one the server caught).
For any whose root is ahead (`ahead > 0`), within 3 studs across and within 6 studs up or down, it computes
`held = max(ahead - 3, 0) / dt`. If `held` is slower than the shape's pace, the pace becomes `held` and `heldBehind`
is set. While held, the shape clock stops and "blocked" cannot end the run.

This has three consequences.
- **The Beast can stand still behind anyone.** It stops dead 3 studs behind any fighter standing in its lane, before
  the server has caught anyone, and it waits there.
- **A block or a still dummy holds it for over a second.** If the server never carries (the fighter blocked, a
  teammate, a dummy that ignores knockback), the Beast stands still behind them until the flight cap of 1.41 s, about
  1.3 s of standing.
- **A side catch is dragged alongside.** The server catches up to 5 studs off the line; the client holds behind only
  within 3 across. So a catch 3 to 5 studs to the side is carried alongside the Beast with no hold.

### 3.4 The server (`src/server/Services/SpecialService.luau`, `run.BeastLeap`, lines 1245-1338)

**The catch.**
- **Timing.** The server holds for the Startup, then `setsOff` waits up to 0.6 s for the body to start moving.
  `setOff` is then, and `untilAt = setOff + 0.66 + MOVE_LATENCY 0.12 = setOff + 0.78 s`.
- **The sweep.** Every Heartbeat until `untilAt` it sweeps `passed(character, start, here, Contact 5, tall 6)`. The
  first hit ahead that `CanFight` is shoved with `look x average` (about 47.2 studs/s), with hitstun 0.66 + 0.2 =
  0.86 s, stagger 10 and gain 7.
- **What is carried.** Only a "hit" or "break" result is carried. A blocked catch is not, and nothing else happens to
  it (the client side of that is section 3.3).

**The carry.** It runs while `now < untilAt + min(still, 0.7)`. `still` grows only while the Beast's forward speed, as
the server sees it, is under 5. Each 0.03 s it does this:
- `gap = (caught - beast) . look`;
- `catchUp = clamp((3.5 - gap) x 8, -30, 30)`;
- `pace = clamp(beastSpeed + catchUp, 30, 148)`;
- it launches the caught fighter by the difference (`knockback:Launch(carried, need.X, need.Z, 0, 0)`, only if that
  difference is over 2).

The caught fighter is never lifted (Y 0). On a normal carry, with the Beast moving at about 28, `still` stays near 0 and
**the throw comes at server `setOff + 0.78 s`**. Measured in play on 2026-12-07: the Beast spent the whole carry held
behind at about 28 studs/s, and "carried the whole drag, 51 studs with the throw".

**The throw.**
- **The values.** `strike(launch = max(50 - caught's forward speed, 15), up = 10, hitstun 0.35, stagger 20, gain 14)`.
  With the caught fighter at about 30, the launch is about 20, so it leaves at about 50 studs/s and 10 up.
- **The chain.** `CombatService:Strike` caps the launch at 110, then `KnockbackService:Launch` and `status:Stun` run,
  then `HitConfirmed:FireAllClients(attacker, target, floor(launch))`.
- **When it shows.** The throw is decided by the server's clock, not by the clip. On the Beast's screen it shows about
  one network trip after server `setOff + 0.78 s`. With the server's `setOff` itself one trip after the client's
  set-off, that is about press frame 6 + 47 + (round trip x 60): about **frame 53 on a perfect connection, about 59 at
  100 ms**.

### 3.5 What the animation code does today (`src/client/Controllers/AnimController.luau`)

- **The clip names.** `KIT_SWINGS[Beast].KitT = "BstT"` and `.DashPunch = "BstDash"`; `CLIP_ARMS["BstT"] = "Right Arm"`.
  The Claw Drag passes "DashPunch", so it plays **`BstDash`**.
- **The priority ladder** (from `Config/AnimClips`):
  - Core (the stock run);
  - Idle (Guard, Stance, BstStance);
  - Movement (Sprint);
  - Action (Brake, BrakeSettle, Land, BlockRun);
  - Action2 (swings: BstT, BstDash, InfT);
  - Action3 (HitSkid);
  - Action4 (HitFlinch, HitFlinchHeavy, HitFlinchBack, AirTumble, Slammed, FloorHit).
- **`PlaySwing` for a non-M1 clip** (lines 1033-1168):
  - **The playback speed** is `min(strike / windup, 1)`, where the windup is the Startup, 0.1 s. **A strike keyed on
    frame 6 plays at speed 1 and lands exactly at set-off. A strike keyed before frame 6 is slowed down to land there.
    A strike keyed after frame 6 is NOT sped up: it lands late.**
  - **Run twins.** If the flat speed is 18 or more and a `{clip}Run` twin exists, the twin plays. `whole` clips and
    `loop` clips get no twins (`ClipBuild`).
  - **The hold marker.** If the clip has both a `free` (it is in `FREE_AFTER`) and a `hold`, it **jumps to `hold`**,
    skipping everything before it. **The new BstT must have no `hold` marker**, or its set-off would be skipped.
- **`updateFighter`** (lines 833-845):
  - a swing is stopped at `Length - SwingEndFade` (0.09 s, 5.4 frames before its end) with that fade;
  - a swing with a `free` marker is stopped with a **0.2 s fade (12 frames)** once `TimePosition >= free` **and** the
    flat speed is 18 or more. During that fade the keys after `free` still show (the Jet Dash J5 lesson in the vault).
- **The blends under a swing:**
  - **Sprint** (Movement): its weight goes from 0 at 6 studs/s to 1 at 22 when grounded and not braking. Its playback
    rate ("stride") = ramp (1.05 to 1.5 over 3 s of running) x clamp(speed / 50, 0.45, 1.2).
  - **Brake**: grounded, 8 to 52.5 studs/s, decelerating at 52 or more for 0.12 s; **BrakeSettle** follows it.
  - **AirTumble**: knocked and airborne.
  - **HitSkid**: grounded, within `SkidHoldSeconds` (1 s) of the hit, sliding backwards faster than 16.
- **`HitLanded`** (on every client, from `HitConfirmed`):
  - **The attacker's freeze.** The attacker's swing freezes for `0.05 + 0.04 x launch / 140` s at creep speed 0.06. The
    catch (launch 47) freezes 0.063 s, which costs the clip about **3.6 frames**. The throw (about 20) freezes 0.056 s,
    about **3.1 frames**.
  - **The victim's shake** lasts 1.7 x that, 0.108 s for the catch.
  - **The victim's tilt spring** is 30 degrees x (0.35 + 0.65 x share), about 16.6 degrees for the catch.
  - **The victim's flinch.** HitFlinchBack plays if the push is toward its facing (it faces away from the Beast),
    HitFlinchHeavy if share is 0.45 or more, else HitFlinch. **No flinch plays if the victim is in a cutscene and has a
    clip** (the pair route, section 6.3).
- **`QRunEnded`** applies `QClip.onRunEnd` (only for "KitT", see 2.3).
- **FAR culling.** Fighters far from the camera skip their update unless they are in a cutscene.
- **The pair mechanism.** `SyncClip(model, name, seconds)` / `StopClip` drive whole-body pose clips, and `SetCutscene`
  turns off AirTumble, Slammed and HitSkid. `UltimateController` uses them for `line.clips` and `line.targetClips`.

### 3.6 The camera and the effects

`FxController:MoveFov` widens the view by `clamp((pace - RunSpeed 50) x 0.04, 0, DashFovPunch 8 x 1.5)`. That is 3.92
degrees at 148 and 0 under 50, so only the first about 4.6 frames of each bite. **It runs on wall time from the press,
not on the shape's clock.** During a carry, the camera bumps three times as if the bites were happening while the Beast
is really held at 28. `fx:DashPuff` plays once at set-off. There is no claw effect, no groove and no carry effect.

### 3.7 Legs (`src/client/LiveLegs.luau`, `src/shared/Core/Legs.luau`)

`LiveLegs.update` runs every PreSimulation. It always applies `Legs.bend(torso, keyed)` to the keyed legs. It runs the
walker only for STEPPING clips, or with no swing playing at speeds of 1.5 to 18 when not stunned.

`Legs.bend` moves a keyed leg so that its foot is at least `BEND` 0.35 studs behind its knee (the leg's top). The knee
goes no further than `KNEE` 0.55 (plus a side-on term) in front of the body, and the foot keeps its height. It acts with
a strength of:

`share(torsoUp.Y, 0.6, 0.85) x share(legAxis.Y, 0.3, 0.6) x (1 - share(footLow, 0.5, 1.2)) x forward-facing`

(`share` is a smoothstep). In words, it acts on a near-vertical, low leg pointing forwards, under a torso tipped:
- **under about 32 degrees: fully;**
- **between 32 and 53 degrees: partly;**
- **over about 53 degrees: not at all.**

**So any keyed leg under a chest of less than 53 degrees is changed in game unless it already has its foot 0.35 or more
behind its knee.** That covers the stance, the skid's rise and the recovery. A Blender bake that breaks this will not
look in game the way it looked in Blender.

### 3.8 Other players' screens

Remote clients get `SpecialStarted`. Line 757 maps `skillId == "BeastLeap"` to `"DashPunch"`, so they play BstDash on
wall time. They never get `QRunEnded`, the shape clock or any carry state. The Beast's travel reaches them only through
physics replication. **Today nothing tells another screen that a carry is happening:** only `HT_Stunned`, `HitConfirmed`
and positions. The attribute `HT_DraggedBy` is already taken by the punch locks (MovementController follows the lock's
spot), so a carry signal needs a new name.

### 3.9 The caught fighter, today

- **During the carry:**
  - **The catch reaction** is HitFlinch, or HitFlinchBack if it faced away.
  - **Over the slide,** HitSkid shows only within 1 s of the catch and only if it slides backwards at over 16, which
    means facing the Beast. If it faces away, it shows **the Sprint** by speed, at full weight above 22.
  - **Its legs** do not step (stunned).
  - **Its facing is whatever it was:** `Momentum.applyKnock` keeps the heading unless the fighter was moving against
    the knock.
- **After the throw:** AirTumble while airborne.
- **Bots** (`DummyService`) set their `align` from the Momentum heading and play the server's stock Fall clip
  (180436148) while knocked. **A stationary dummy ignores knockback**, so the plan's "catching a bot" test needs a bot
  that takes knockback. Against a still dummy, section 3.3 applies: the Beast stands behind it for about 1.3 s.
- **Where it sits:** about 3 to 3.5 studs ahead of the Beast's root (the client holds 3 behind; the server steers toward
  a gap of 3.5), and up to 3 across (5 when caught from the side).

## 4. A catch, step by step (the Beast's screen, typical case: the fighter met in bite 1)

1. **The stop.** For a fighter standing about 7 studs ahead: about frame 8, the Beast reaches 3 studs behind them and stops dead (`held` = 0). Its shape
   clock stops at about 0.03-0.05 s, mid bite 1, with the shape asking about 120.
2. **The catch arrives.** The server's catch is seen about one trip later. `HitConfirmed` (strength 47) freezes the
   Beast's clip for 0.063 s (about 3.6 frames lost). The fighter flinches and shakes for 0.108 s.
3. **The carry.** Both move at a steady 28 to 30 studs/s (the server keeps the fighter at the Beast's speed plus a
   correction toward the 3.5 gap; the Beast is held 3 behind it). This lasts until about frame 53-59, roughly 0.75 to
   0.85 s of carry. If the Beast stood still before the carry arrived, that time is added, up to 0.7 s.
4. **The throw.** It adds about 20 studs/s and 10 up (strength about 20, a 0.056 s freeze).
5. **The run resumes.** The Beast is released and its shape clock resumes **where it stopped: mid bite 1, at about 120
   studs/s**. Then come bites 2 and 3, then the skid.
6. **The cap.** The 1.41 s flight cap (frame 90.6) usually cuts the run in the skid. With a catch at shape-time 0.04,
   about 0.53 s of the shape is left after a throw at frame 59, so the cut comes at shape-time 0.57, in the skid at
   about 10 studs/s. That is an "arrived" end, so the clip keeps playing and the Beast stops dead.
7. **Read from the code, not measured:** after the throw, a resumed bite can catch up with the thrown fighter (about 50
   studs/s, 10 up, so still inside the 6-stud height lane). Then the Beast is held behind it again, in stutters, because
   the hold applies to any fighter in the lane.

Total travel measured in play for a carry: 51 studs with the throw.

## 5. The clips, measured

### 5.1 The Beast's stance, `BstStance` (`KitMoves/Beast.luau`; loop of 90 frames, Idle) - the start and end of BstT

It barely moves over its loop (frames 0, 30, 60 and 90 agree within 0.02 studs and 0.8 degrees).
- **Torso:** tip 13.9-14.7 (tilt 15.0-15.7, side tilt 5.5 to its right), **yaw -14.5 (turned to its right)**, torso
  height 2.93-2.95 (**sink 0.05**), hip height 1.98.
- **Head:** height 4.40-4.42, forward 0.24.
- **Right hand:** the arm's end is at x +2.35, height 2.80, forward 1.51, wide and low by the belly. Its claw tip is at
  height 2.40, forward 2.97.
- **Left hand:** the arm's end is at x -2.15, height 3.05, forward 2.28. Its claw tip is at height 2.78, forward 3.84.
- **The claws point forward and a little down.** The knuckle faces point outward and up: right (x +0.82, up +0.45,
  forward -0.35), left (-0.85, +0.38, -0.35). That is the "hands sideways" guard of the claws session.
- **Feet:** the right foot is back (x +0.75, forward -0.40) and **the left foot leads** (x -0.75, forward +0.45). Width
  1.5, stagger 0.85. The lowest leg corners sit 0.11 and 0.19 below the floor line in the clip's own space.

### 5.2 The old stance the old clips start and end in (BstDash frames 0 and 66)

- **Torso:** tip 15.9, yaw -20, torso height 2.72 (**sink 0.28**), hip height 1.76.
- **Feet:** the right foot at forward -0.86, the left at +1.00 (stagger 1.86).

This is the stance the claws session replaced (the owner rejected a 26-degree, 0.42-sink lean). **Anything that starts
or ends on the old stance pops against the new one:** 0.23 studs of height, 6 degrees of yaw and about 0.5 studs at
each foot.

### 5.3 The Sprint (`Config/AnimClips`; loop of 0.533 s = 32 frames, Movement): what a fast ground run shows, and what
the Beast shows today for most of a Claw Drag

- **Torso:** tip **36-40**, yaw swinging +/-17, torso height 2.79-3.13 (a bob of about 0.3), hip height 2.0-2.35.
- **Head:** height 4.07-4.41, forward 0.66-0.75.
- **Hands:** in front of the chest at height 2.5-3.8, forward 1.2-2.3, within 0.9 of the middle. On the Beast this puts
  the **claw tips up in front of the face, at height 3.8-5.0 and forward 2.7-3.7**.
- **Feet:** the front foot lands at forward +0.46. The rear foot goes back to -2.65 and lifts to 1.9-2.1 at its highest.
- **Footfalls:** one every 16 clip frames. Played at the stride rate, that is one every 10.7 frames at a full 50
  studs/s with a 1.5 ramp, and one every 19-27 frames at the carry's 28 studs/s.

### 5.4 The Shift dash (`MoveController`, `Config`)

The Shift dash is a ground Flight with taper 1.5:
- a standing dash is 50 studs in 0.2 s (250 studs/s on average);
- a running burst is 70 + 0.9 x speed (at most 190) over 0.22 s;
- it leaves with an exit boost of 1.5 x 50 = 75.

**It has no clip of its own.** The body shows the Sprint (weight 1 above 22) at a stride of up to 1.26-1.8. With M1
held it is a dash punch: `DashLean` holds BstDash at its hold frame 15. **The Shift dash is faster than every part of
the Claw Drag** (250 average against a 148 peak and a 47 average). The Claw Drag cannot read as "stronger" through
speed; its difference has to be its rhythm and its shape.

### 5.5 What the Claw Drag plays now: `BstDash` (`KitMoves/BeastMoves.luau`; 66 frames, hold 15, strike 20, free 34, whole, Action2)

`PlaySwing` plays it at speed 1 (strike 20/60 over a 0.1 s windup is more than 1, and only an M1 may be sped up) and
jumps it to its `hold` (clip frame 15) because it has both `hold` and `free`. On the press timeline:

| Press frame | What shows |
|---|---|
| 0 | clip frame 15: mid-swing, tip 43, **yaw +36**, torso height 2.56; right hand low on the right (x 2.61, height 1.68, forward 1.37), left hand at height 2.07 |
| 3-19 | clip 18-34, with the strike (clip 20) on press frame 5: a turned punch, tip 31-37, **yaw +80 to +110 (turned about 100 degrees to its left)**, torso height 2.5-2.58 (sink about 0.45), right hand forward 3.6-3.9 at height 2.9-3.1 (claw tip forward 5.0-5.8 at height 2.4-4.5), left hand back at -0.6 to -1.1 |
| 19 | `free` (clip 34). The Beast is in bite 2 at about 43 studs/s (over 18), so the clip is **stopped with a 0.2 s fade** |
| 19-31 | the fade, showing clip 34-46 (the punch still held) blending into the Sprint |
| after 31 | the Sprint, by speed, through the rest of bites 2 and 3, the skid, and any carry at 28 |

The drawn-back lean that the Shift dash punch holds (`DashLean`) is clip frames 6-12. It measures:
- tip 38-44, yaw -46 to -53 (turned to its right);
- right hand back (forward -1.7 to -2.1, height 3.0-3.5), left hand forward and low (forward 1.5-1.9, height 1.1-1.4);
- torso height 2.46-2.49.

The clip's frames 42-66 return to the **old** stance (5.2).

So the plan's "a still body" and "a frozen end pose" are, in the code today: a turned punch for the first 0.3 s, then
**the stock Sprint**, arms pumping and claws up in front of the face, through everything after bite 2, the carry
included.

### 5.6 The existing `BstT` (`KitMoves/BeastMoves.luau`, made by `gold/anim/to_game.py` line 67; 86 frames, strike 6, uploaded as 109816013555116)

This is the old Pounce leap. It is **not played by anything today.**
- **Frames 4-36:** an arch backwards (tip -4 to -16), the right arm up at height 4.5 and 2.5 back.
- **Frames 44-64:** a turned rake (yaw about +89).

**Nothing in it is usable for the new move**, and its name is the one the new clip takes.

### 5.7 The caught fighter's clips today (`Config/AnimClips`)

- **HitSkid** (Action3, loop 0.2 s): leaning back 15-18 degrees, hands up, the front foot dug in about 1.5 forward.
- **HitFlinch** (Action4, 0.28 s, no legs): back 16-20 degrees over frames 0-8, upright by frame 16.
- **HitFlinchBack**: forward 30-40 degrees.
- **AirTumble** (Action4, loop 0.9 s): back 19-32 degrees, one leg lifted forward.
- **Brake**: back 24 degrees, hands high.

### 5.8 For comparison: the sister move `InfT` (Jet Dash J5, `KitMoves/BlenderMoves.luau`)

- **Markers:** strike 5, free 38. It is `whole`, Action2, and not a loop.
- **How it was made:** keyed in Blender by `animations/hand/jet_dash_blender.py`, run with `blender.exe -b
  --factory-startup --python ... -- <tag>`. That script uses the `r6_rig` and `hand_actions` modules and builds its poses
  from a spec (pitch, yaw, hip, per-limb aim, guard, leg, plant).
- **Its layers:** an additive NLA life layer; its first and last keys are the stance.
- **Its output:** the script writes `animations/hand/out/<name>.json`. `animations/hand/blender_moves.py` turns that
  into `KitMoves/BlenderMoves.luau`.
- **Its verdict:** the reviewer restarted it (`design/kits/plans_v2/research/jet_dash_J5_review.md`): "a punchy start
  bolted onto the old flight".

## 6. The claws, the floor and the second body

### 6.1 The claws (`src/shared/Config/KitWeapons.luau`, `design/kits/beast_claws.py`, WeaponController)

- **Mounting.** The Beast wears BeastClaws on both arms with `ArmEnd` 1.9, at
  `gloveC0 = CFrame.new(0, -1 + h/2 - 1.9, 0) * Angles(0, pi, 0)`.
- **The knuckle block** is 1.08 x 1.08 x 0.68 and sits 0.18 past the arm's end.
- **The blades.** There are three, at x -0.32, 0 and +0.32. Each runs 1.72 past the block, so the tips are **1.9 studs
  past the arm's end**. They are straight for 0.8 studs, then hook 0.15 toward the palm.
- **Which face is which.** The knuckle edge is on the arm's -Z face, and the tip sits about 0.28 toward -Z.
- **Reach.** The middle tip is about **3.45 studs from the shoulder pivot** (arm-space (-0.5, 0.5, 0)). Hanging straight
  down from an upright 3.5-stud shoulder, the claw tips sit about 0.1 above the floor. **The claws reach the floor
  without the body bending at all.**
- **The model:** `design/kits/out/export/beast_claws.glb` (with `beast_claws.blend` and views) exists.
- Bots with `HT_FillBot` wear Boxer gloves, not claws.

### 6.2 Where the claw tips can touch the floor

These are the claw tips' floor reach along the travel, measured from the root, for the chest tip and sink named. The
arm is straight in line with the claws and swings freely at the shoulder.

| Chest | Sink | Shoulder pivot height | Floor reach (back..front) | Span |
|---|---|---|---|---|
| 14 (stance) | 0.05 | 3.44 | only straight down | 0 |
| 30 | 0.30 | 3.13 | -1.07..+1.57 | 2.6 |
| 45 | 0.30 | 3.05 | -1.25..+1.96 | 3.2 |
| 45 | 0.50 | 2.85 | -1.59..+2.29 | 3.9 |
| 50 | 0.30 | 3.02 | -1.28..+2.05 | 3.3 |
| 55 | 0.30 | 2.99 | -1.32..+2.14 | 3.5 |
| 55 | 0.50 | 2.79 | -1.62..+2.44 | 4.1 |
| 65 | 0.50 | 2.71 | -1.60..+2.50 | 4.1 |

What this means for the plan's numbers:
- **"Claws about 1.5 studs in front of the lead foot"** at set-off means about +1.95 from the root (the lead foot is at
  +0.45 in the stance). That is **just past reach at chest 45 with a 0.3 sink (front limit 1.96)**, and inside it with a
  0.5 sink or a chest of 55.
- **No wrist can bend the claws.** The claws are rigid on the arm and R6 has no wrist, so the only ways to reach further
  are a lower shoulder (more sink or more chest) or the claw tip's 0.28 offset toward the knuckle side.

### 6.3 How long a claw can stay planted (`plant_window.py`)

A planted claw is still in the world while the body moves over it, so it slides backwards relative to the root at the
run's speed.

- **In a bite** (2.23, 1.79, 1.41 studs per frame for its first three frames), a claw planted at the front of its reach
  as the bite starts is out of reach behind after **1.5 to 2.1 frames**, depending on the chest and sink above. **A claw
  cannot stay planted through a bite's hard part.** It can only:
  - touch before the surge (frames 5, 13 and 21, while the body is at about 30) and be overtaken within 2 frames;
  - or rake, sliding a groove along the floor, which is a real slide on the floor;
  - or lift.
- **In the float** (frames 10-13, 18-21 and 26-29, at 0.5 to 0.85 studs per frame), a planted claw can stay for 4 to 6
  frames.
- **In the skid,** a claw planted at the front of its reach on frame 29.4 stays within reach:
  - until about frame 38 with a span of 3.2;
  - until about frame 39.5 with a span of 3.45;
  - until about frame 42 with a span of 3.9;
  - through the whole skid with a span of 4.1 (the skid is 4.05 studs).

  The body passes over planted claws in the skid. Claws that "skid" with the body would instead slide forward along
  the floor with it.
- **In the carry at 28 studs/s** (0.47 studs a frame), a planted claw can stay **6.9 frames (chest 45, sink 0.3) to 8.7
  frames (chest 55, sink 0.5)**. The plan's "one rake per hand every 6 frames, about 3 studs each" fits inside that with
  no slide, if the sink is at least 0.3.

### 6.4 The second body (the pair)

- **Where the caught fighter's root is:** 3 to 3.5 studs ahead of the Beast's root, on the floor (no lift during the
  carry), and up to 3 across (5 if caught from the side).
- **The gap at chest 50.** The front of the Beast's head is about 1.85 forward at height about 4.3. The victim's back is
  at about 2.5 (root 3.0 minus half a torso). That leaves about 0.65 studs at chest 50, less at higher chests.
- **The claws against the victim's feet.** The claws' floor reach ends at +2.0 to +2.4, so on the floor they end just
  behind the caught fighter's rear heel.
- **The victim's facing is not controlled by the code** (3.9). A pair keyed with the victim facing the Beast (being
  raked from the front) or facing away needs code that turns the victim. Today a victim facing away shows the Sprint
  and one facing the Beast shows HitSkid.
- **The victim's clip needs to win over the stun blends.** A clip on the victim has to beat Action3 (HitSkid) and
  Action4 (the flinches, AirTumble) either by weight, or by those blends being turned off. The existing route turns them
  off: `SetCutscene` plus `SyncClip`, as `UltimateController` uses for `line.targetClips`. It also stops the flinch
  (`HitLanded` skips the flinch when `cutscene and clipName`) and keeps a far victim updating past FAR culling.

## 7. Silhouette and timing against the Sprint and the Shift dash (facts for the "how it differs" paragraph)

- **The chest.** The Sprint already leans 36-40 degrees. The plan's 45-55-degree chest is only 9-19 degrees more,
  which is the "Sprint leaned further" that the Jet Dash lesson warns about. **On its own, the chest lean will not make
  the Claw Drag look different.**
- **The hands are the biggest difference on offer.** The Sprint's hands are at height 2.5-3.8, with the Beast's claws
  pointing up in front of the face (3.8-5.0). Claws on the floor are 2.5 to 4 studs lower. That turns the outline from
  a runner's upright wedge into a long, low shape with the top of the head as its highest point (about 4.3 at chest
  45-50) and the arms reaching the floor in front.
- **The rhythm.** The Sprint puts a foot down every 10.7 frames at full speed, and the Shift dash is one smooth taper.
  The Claw Drag's speed jumps from about 30 to 148 in a single frame three times, 7.8 frames apart. The body moves 2.0
  to 2.2 studs on each bite's first frame against 0.5 at each float's end: a 4:1 change every 8 frames.
  - The push is at frames 6, 13.8 and 21.6. That is where the strongest pose must sit (the Jet Dash lesson: "put the
    strongest pose at the push, not at the end").
  - The vault's dash chart (`08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash") puts a key 0.045 s
    after the push with the upper body pushed 45% further, which is +2.7 frames: frames 8.7, 16.5 and 24.3. It settles
    18% past upright at 0.255 s.
- **The carry's rhythm.** The plan's loop is a rake every 6 frames at 28 studs/s. The Sprint at the same 28 studs/s puts
  a foot down only every 19-27 frames.
- **Speed.** The Shift dash averages 250 studs/s. The Claw Drag peaks at 148 and averages 47. Its weight has to come
  from the pulses and the pose, not from going faster.
- **The current look**, to compare any new film against: section 5.5 (a turned punch, then the Sprint).

## 8. Where plan section 3 (and the lines it leans on) disagrees with the code

1. **BstT is not new.** Section 0 says "InfT and BstT do not exist yet". BstT exists: the old Pounce leap, 86 frames,
   uploaded as 109816013555116, made by `gold/anim/to_game.py` (`"beast": ("Bst", dict(..., T=6))`) into
   `BeastMoves.luau`. Nothing plays it. The new clip replaces it under the same name.
2. **The stance numbers.** Section 0 gives the Beast stance as "lean 17, sunk 0.28", then about 14 degrees with feet
   "staggered 0.4". The game's `BstStance` measures:
   - tip 14-14.7, sink 0.05, yaw -14.5 (turned to its right);
   - feet at -0.40 and +0.45, so the stagger between them is 0.85 (each foot about 0.4 off the middle);
   - **the left foot leading**.

   "Lean 17, sunk 0.28" is the OLD stance, which BstDash still starts and ends on.
3. **The lead side.** The stance leads with the left foot and the left hand (claw tip at 3.84 forward against the
   right's 2.97). The plan's bite 1 is the right claws, with "the left arm draws back by the hip" from a stance where the
   left is the forward hand. Either the first bite is the left, or the set-off has to swap the hands, which costs frames.
4. **"A still body" and "a frozen end pose".** What plays today is a turned punch (BstDash from its hold frame) for 0.3
   s, then the Sprint from frame 19 on, through bites 2 and 3, the skid and any carry. The arms are not still: they
   pump in a run cycle with the claws up by the face.
5. **`free` at frame 29 would end the clip at once.** The FREE_AFTER rule stops a swing once it is past `free` **and**
   moving at 18 or more. At frame 29 the Beast moves at 30, so the skid, the release rake and the recovery would be
   faded out in 12 frames and replaced by the Sprint. The skid falls under 18 only at frame 35.9. Either `free` goes
   after about frame 36, or the code separates "where a cut-short run jumps to" (QClip) from "where the run-off may stop
   the clip" (FREE_AFTER). Today both read the same `free` marker.
6. **The uncut run ends at frame 40.3, not 45.** It ends "arrived" at travelled = distance - 0.5, at 9.8 studs/s, and
   the exit speed is 0, so the Beast stops dead there. The plan's skid "to frame 45" and recovery "45 to 58" assume the
   shape's own end (45.6). After 40.3 the body is not moving, unless the player runs off.
7. **The recovery is optional on screen.** The endlag (until frame 58.8) blocks new moves only, not running. If the
   player holds a key after the run, the Beast accelerates and the clip is stopped by FREE_AFTER once it passes 18
   studs/s. The recovery frames show in full only when the player lets go.
8. **During a carry the clip keeps running on wall time.** The shape clock stops, but nothing in AnimController pauses
   or loops the swing. A carry from frame 8 to about frame 55 would play the clip's bites, skid and recovery while the
   Beast is held at 28, then the clip's end fade. The plan's "the clip goes back to the bite it was in" needs code that
   pauses BstT (or holds its position) and plays the loop over it, then resumes.
9. **The order after a carry is wrong in the plan.** The plan says "After the carry, the skid and the throw follow".
   In code:
   - **the throw comes first**, at the server's `setOff + 0.78 s` (about frame 53-59), chosen by the server's clock and
     not by the clip;
   - **then the remaining bites** resume from where the shape clock stopped (for a bite-1 catch, almost the whole run);
   - **then the skid**, usually cut by the 1.41 s flight cap.

   "The release rake lines up with the throw within 0.1 s" cannot be keyed into BstT at a fixed frame. It needs its own
   clip, or a jump to a release section, triggered by the throw's `HitConfirmed`.
10. **The catch freeze shifts the clip.** The catch's `HitLanded` freeze (0.063 s at creep speed) delays everything
    after it by about 3.6 frames, and the throw's by about 3.1. A bite keyed to touch on frame 13 would touch on about
    16.6 after a catch, unless the carry loop takes over first.
11. **The plan's carry pulses do not happen.** `ringout_q_feel_plan_v1.md` says "the catch is pushed in pulses too".
    The server keeps it at a steady Beast speed plus a gap correction, and the Beast is held at about 28. The carry has
    no pulses.
12. **The air version is flat.** The Q-feel plan says "From the air it is one lunge forward and down that lands into
    the strides". The flight in the air keeps Y = 0 (it sinks about 1 stud over the run at 60 fps), with no downward
    lunge and no "landed" end. The plan's "a flat lunge; the bites rake air" matches the code, not the Q-feel plan.
13. **Remote screens see none of it.** They play BstDash ("DashPunch", line 757) on wall time, with no QRunEnded, no loop
    and no carry signal. Both mappings (lines 560 and 757) must become "KitT". The loop and the pair need a replicated
    signal.
14. **The pipeline is not ready for a loop or a second body.**
    - `blender_moves.py` hardcodes `loop = false` and `priority = "Action2"`, and always writes `whole = true`.
    - `ClipBuild` uses a KitMoves clip only if its name is in `AnimClipsKitStyles` (generated by
      `design/kits/pose_kit_styles.luau`). BstT is already listed; a new loop name and a victim clip name are not.
    - Live servers need an `AnimAssetIds` entry for each new name.
    - When BstT moves to `BlenderMoves.luau`, `T=6` must come out of `to_game.py` line 67.
      `tests/QClip.spec.luau` fails if one name is in two KitMoves modules. **`gold/anim/to_game.py` has uncommitted
      changes from another session right now.**
15. **The victim's placement and facing are not controlled.** Pair keying assumes a fixed relation (say, 3.2 studs
    ahead, facing the Beast). The code gives 3 to 3.5 ahead, up to 3 (or 5) across, and any facing. The pair needs code
    that aligns the victim, and a victim clip at a priority or route that beats HitSkid, the flinches and AirTumble
    (6.4).
16. **`QClip.travelEnd` does not fit this move** (2.3). The section 6 marker list must not derive `free` from it.
17. **LiveLegs changes the keyed legs at shallow chests.** With the chest under about 53 degrees (the skid's rise to
    30, the recovery, the stance), `Legs.bend` moves any leg whose foot is less than 0.35 behind its knee. The plan's
    "rear heel up", "knees well bent and in front of the feet" are fine if keyed that way, but a Blender preview is not
    what the game shows unless the keys already obey it.
18. **The claws reach the floor without the body bending** (6.1, 6.2). "Claws near the floor" needs no deep bend. The
    hard limit is reach forward: 1.5 in front of the lead foot is at or past the edge at chest 45 with a 0.3 sink.
19. **The plan's acceptance test needs the right bot.** "Catching a bot" must use a bot that takes knockback. A
    stationary dummy is not carried, and the Beast stands behind it for about 1.3 s (3.3).
20. **A blocked catch leaves the Beast standing.** Not in the plan at all: a blocked catch, or any fighter in the lane
    that is not carried, holds the Beast still behind them until the 1.41 s cap. A drag loop triggered by `heldBehind`
    would then paw the floor in place. The loop's trigger should be a real carry signal, not `heldBehind`.

## 9. Code and pipeline changes the plan needs (none made here)

- **Switch the mappings.** `play.BeastLeap` (line 560) and the remote mapping (line 757) go to "KitT". That wires
  `QRunEnded` for the Beast's own screen.
- **Separate the two meanings of `free`,** or place `free` after frame 36 (point 5 above).
- **A carry state on the Beast's client** that pauses BstT and plays the dragging loop. It should be driven by a real
  carry (the catch's `HitConfirmed` from this Beast, or a new replicated attribute), not by `heldBehind`. It also needs
  to say what plays when held behind a fighter that was not caught.
- **A release trigger** for the throw's body motion, on the throw's `HitConfirmed`.
- **The victim side:** an aligned facing and offset during the carry, and the victim's clip through `SetCutscene` +
  `SyncClip`, or a new route that wins over HitSkid, the flinches and AirTumble.
- **Remote screens:** the same carry and release signals, replicated.
- **The pipeline:** loop support (and a priority per clip) in `blender_moves.py`; new names in `AnimClipsKitStyles` and
  `AnimAssetIds`; drop `T=6` from `to_game.py` once the other session's edits are settled.
- **Optional:** `MoveFov` on the shape's clock, so the camera does not bump during a carry.

## 10. Numbers the builder needs (60 fps, frame 0 = the press)

- **The whole of BstT.** The stance at frame 0, then the set-off.
  - **The strike marker is frame 6 exactly.** A later strike plays late; an earlier one slows the whole clip.
  - **No `hold` marker.**
- **Bites:**
  - **bite 1 starts on frame 6.0, bite 2 on 13.8 and bite 3 on 21.6.** Each bite's hard third ends 2.6 frames after it
    starts: at 8.6, 16.4 and 24.2.
  - **The body moves 2.23, 2.13 and 2.04 studs on each bite's first frame**, and 0.53 to 0.56 on each bite's last.
- **The skid starts on frame 29.4.** The run is under 18 studs/s from **35.9**, under 8 from 41.3, and **stops dead on
  40.3** (uncut).
- **The shape's own end is 45.6.** The lead ends at 45.6 and the endlag at **58.8**. A clip ending at 58 has its last
  5.4 frames faded by SwingEndFade.
- **Hand-off fades:** FREE_FADE is 12 frames and SwingEndFade is 5.4 frames.
- **The catch freeze costs 3.6 frames** of clip (launch 47) and **the throw's 3.1** (launch about 20).
- **The flight's hard cap is frame 90.6.** A typical bite-1 catch:
  - the stop at about frame 8;
  - a carry at 28 to 30 until the throw seen at about frame 53 (perfect connection) to 59 (100 ms);
  - the remaining shape from mid bite 1;
  - the cut in the skid at frame 90.6.
- **The carry:**
  - **speed 28 to 30, 0.47 studs a frame;**
  - the caught root 3 to 3.5 studs ahead;
  - a planted claw can stay 6.9 to 8.7 frames;
  - a 12-frame loop moves the body 5.6 studs (2.8 per 6-frame rake).
- **Stance values to start and end on** (5.1):
  - torso tip 14, yaw -14.5, height 2.94, hips at 1.98;
  - feet at (+0.75, -0.40) and (-0.75, +0.45);
  - right hand end at (+2.35, 2.80, +1.51) and left at (-2.15, 3.05, +2.28);
  - knuckle faces outward and up.
- **Claw reach:** 3.45 from the shoulder pivot. The floor reach front limit is +1.96 (chest 45, sink 0.3), +2.14 (55,
  0.3) or +2.44 (55, 0.5) from the root.
- **The Sprint**, to stay clear of: chest 36-40, hands at height 2.5-3.8, a foot down every 10.7-27 frames depending on
  speed.
- **Legs:** with the chest under 53 degrees, keep each foot 0.35 or more behind its knee, or `Legs.bend` will move it.
  The knee may be up to 0.55 in front of the body.

## 11. What I could not check

- Nothing was played or filmed. The timings are from the code and from ideal 60 fps stepping. The 148/129/136 peaks
  and the 28 studs/s carry are the plan's play measurements, not mine.
- The exact network delays (server `setOff` after the client's set-off, and when the throw is seen) depend on the
  connection. Frames 53-59 are an estimate for 0 to 100 ms.
- The Beast following the thrown fighter in stutters (section 4, step 7) is a reading of the code, not a measurement.
- The share used in the victim's tilt (16.6 degrees) is taken as `AnimController` computes it from the launch. It was
  not re-derived here.
- How fast `AlignOrientation` turns the body at set-off when the keys aim away from the facing was not measured.
- The claws' reach assumes the arm's straight line through the middle blade. The outer blades (x +/-0.32) and the
  0.15 hook change it by a few tenths.

## 12. Sources

Code:
- `src/shared/Config/CombatConfig.luau` 739-768;
- `src/shared/Config/Abilities.luau` 209-210;
- `src/shared/Core/QShape.luau`;
- `src/shared/Core/QClip.luau`;
- `src/client/Controllers/SpecialController.luau` 146-179, 211-218, 244-245, 486-539, 555-562, 610-650, 740-770;
- `src/client/Controllers/MovementController.luau` 1468-1626;
- `src/server/Services/SpecialService.luau` 49-53, 1245-1338;
- `src/client/Controllers/AnimController.luau` 105, 215-217, 833-845, 1033-1168;
- `src/client/LiveLegs.luau`;
- `src/shared/Core/Legs.luau` 386-470;
- `src/shared/Config/KitWeapons.luau`;
- `src/shared/ClipBuild.luau`;
- `src/shared/Config/AnimAssetIds.luau`.

Clips and the pipeline:
- `src/shared/Config/KitMoves/Beast.luau`, `BeastMoves.luau` and `BlenderMoves.luau`;
- `src/shared/Config/AnimClips.luau`;
- `animations/hand/blender_moves.py` and `jet_dash_blender.py`;
- `gold/anim/to_game.py` line 67;
- `design/kits/beast_claws.py`.

Plans:
- `design/kits/ringout_mobility_anims_v1.md` sections 0, 1, 3, 6 and 8;
- `design/kits/ringout_rework_plan_v1.md` (Beast T);
- `design/kits/ringout_q_feel_plan_v1.md` lines 98-119.

Vault:
- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the Jet Dash lessons: measure
  the Sprint and dash first; the strongest pose at the push; a clip keeps playing while it fades after `free`; name the
  bake after the clip id);
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash");
- `56 Field Notes/Session Review - Beast claws, stance and claw string (2026-12-06).md` (the stance is Wolverine's guard
  at about 14 degrees with a small sink; the knuckle features are on the arm's -Z face; the claws hook toward the palm;
  the owner rejected 26 degrees with a 0.42 sink).
