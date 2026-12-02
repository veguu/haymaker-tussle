# Combat Mastery, Part 2: running, knockback and momentum (study report)

Study piece 2 for the Haymaker Tussle combat rebuild, done 2026-11-23 in the scratch place `study/combat/CombatStudy.rbxl`
(Rojo project `study/combat/02-knockback-momentum/default.project.json`, port 34880; piece 1's serve was stopped with
the owner's OK). Final build stamp: **`build-1`**. Nothing was committed or pushed. The live place 136102156542862 was
never touched (it was open in another Studio window the whole time; every MCP call went to the scratch instance by id).

Raw data for every table is in `study/combat/02-knockback-momentum/data/`. The owner's words, in order, are in
`data/owner_verdicts.md`.

**Read this first: what the owner changed from the brief.**
1. **Fine testing stopped early, by the owner's choice:** "right now i think i want to focus less on testing fine
   details as we can do all that testing stuff later and tweak as we go on, lets just focus on building the system for
   now". Lag tests were also cut short: "doing ping tests probably wont mean much since my pc is just laggy in
   general". So startup 0.16 / grace 0.10 were re-judged at 100 ms only ("i think its fine right now"), not at 200 ms.
   The open gaps list what was not measured.
2. **Slide steering changed** (a piece 1 pick): it now **starts at zero and fades in as the knockback fades**, because
   "right now when you get punched you can just curve right back to the player who punched you".
3. **Running: the owner picked "heavy", then went back to "old"** (accel 42, top 50, turn 720/540): "please put the run to
   old, i think heavy is too much". Most automated bot tests ran on heavy (marked in each table).
4. **The wall bounce is scripted, not physics.** A physics bounce chattered.
5. **The driver is ControllerManager**: the owner's pick, against my recommendation (Humanoid).

---

## 1. Pipeline

### Module layout

```
study/combat/02-knockback-momentum/
  default.project.json        as piece 1 (ReplicatedStorage.Study, ServerScriptService.StudyServer,
                              StarterPlayerScripts.StudyClient, R6, FallenPartsDestroyHeight -60), servePort 34880
  src/shared/   (pure unless noted; Lune requires all pure ones)
    Config.luau       every number, and the feel-switch PAGES (Config.Pages, Config.apply)
    Momentum.luau     NEW. Car-like running: speed + heading, turn rate falling with speed, coast, brake/reverse,
                      recoil push and top-speed damping. No Instances.
    Drive.luau        NEW (Instances). Turns Momentum into physics: "controller" (ControllerManager + Ground/Air
                      controllers) or "humanoid" (Humanoid:Move + WalkSpeed). release()/regain() for knockback.
    Knockback.luau    launch strength (base + speed x scale, cap, stagger multiplier, MaxSpeed), stagger meter,
                      bump split, steering maths incl. the fade-in share (steerShare)
    WallBounce.luau   NEW. Scripted wall bounce: reflect() (pure) + ahead() raycast for tagged walls
    KnockBody.luau    (Instances) the bumper-car slide from piece 1, now: hands the body to/from Drive, applies the
                      knock as an impulse, pad friction per knock, pad in the "StudyFighters" collision group,
                      fading steering, logs a knock that didn't take
    Timeline.luau     piece 1's punch phases + the CANCEL LOCKOUT
    Hitbox.luau, RateLimit.luau, JabRight.luau     piece 1, unchanged
  src/server/
    init.server.luau  piece 1's punch server + piece 2: punchKnock (stagger, cap), recoil, knock watch (slide
                      distance / time to control per knock), bumps, ring-outs, fighters never collide physically
    Fixtures.luau     raised round arena + kill height, wall block, RunTrack; the bot and test dummies on Drive
                      (modes stand/rhythm/flee/chase/lap, edge-safe), ownership guard, server-body wall bounce,
                      combo tracker, experiments: run, knock, ringout, wall, bump, combo, recoil, stand
  src/client/
    init.client.luau  piece 1's client + own input (default controls off), Drive for my body, knockMe (server
                      knocks and wall bounces), pages UI on E/R + 1-4, speed readout, stagger HUD, hit ghost, bump
                      and wall flashes, other-player smoothness monitor, auto-lap for lag tests
  specs/run.luau      Lune specs (110); specs/runtable.luau turns run-test lines into the running table
  data/               every measured run, the owner's verdicts, the traps log
```

### The order things happen in (one frame)

```
CLIENT (owner of its body)                         SERVER
PreSimulation:                                     PreSimulation (Fixtures):
  read WASD/stick, make it camera-relative           bot + dummies: input -> Drive.step (same Momentum)
  Drive.step -> Momentum.step -> physics             ownership guard: SetNetworkOwner(nil) if gone auto
    controller: BaseMoveSpeed, MovingDirection,      wall bounce for server bodies
      FacingDirection, keep-awake nudge            [physics]
    humanoid: WalkSpeed, Move, AlignOrientation    Heartbeat (init.server):
  wall check: raycast ahead; into a tagged wall      record every body's CFrame (history)
    faster than 8 st/s -> knockMe(reflected)         stagger recovery + "StudyStagger" attribute
[physics]                                            knock watches (slide to control / rest / ring-out)
                                                     bumps: a sliding fighter within 3.5 of another, closing
                                                       > 10 st/s -> knock both (split along the line)
                                                     ring-outs below y -30
                                                     punch contacts (piece 1) -> resolve:
                                                       hit: punchKnock(target) = stagger mult from the meter
                                                         BEFORE the hit, launch = min(20 + 0.8 x speed, 70) x mult
                                                         recoil(puncher) -> Recoil remote / bot drive
                                                       trade: each by the other's speed x 0.5
                                                       cancel: the loser's lockout (Timeline)
                                                     advance timelines
Knock remote arrives -> KnockBody.apply:
  Drive.release (ActiveController nil), impulse to the launch velocity, pad on, upright lock
  each Heartbeat: steering A/D x 80 x (1 - speed / launch)   (fades in)
  speed < 12 after 0.25 s (or 2.5 s) -> pad off, Drive.regain(velocity): running carries on COASTING from there
```

### Final config (what the owner picked, plus the values it rests on)

| Setting | Value | Notes |
|---|---|---|
| Controls | camera-relative WASD | owner's pick (dialog) |
| `Run.Acceleration / MaxSpeed` | **42 / 50** studs/s | "old"; the owner went heavy -> old |
| `Run.TurnRateLowSpeed / HighSpeed / TurnBlendLowSpeed` | 720 / 540 deg/s / 8 | radius at top speed 5.3 studs |
| `Run.CoastHoldSeconds / FallSeconds / FallCurve` | **0.4 / 2 / 1.5** | "the old coast is fine"; 80 studs from top speed |
| `Run.BrakeDeceleration / BrakeTurnAngle` | 60 / 135 deg | more than 135 deg off = straight brake, then reverse |
| `Run.OverSpeedDeceleration / PushDecay` | 40 / 60 | above the (damped) top speed; recoil push fade |
| `Drive.Mode` | **"controller"** | owner's pick |
| `Drive.GroundOffset / AccelerationTime / DecelerationTime` | **2** / 0.1 / 0.1 | 2 = R6 root centre at 3 (trap 7) |
| `Drive.KeepAwake` | true | harmless guard; NOT the cause of trap 11 |
| `Punch.Startup / TradeGrace` | 0.16 / 0.10 | "fine right now" at 100 ms |
| `Punch.CancelLockout` | **0.2 s** | User rule from the brief |
| `Knockback.Base / SpeedScale / Cap / MaxSpeed` | **20 / 0.8 / 70** / 250 | "moderate" |
| `Knockback.SlideFriction / Bounce` | 0.35 / **0** | pad bounce 0 (trap 7) |
| `Knockback.SteerAccel / SteerMin / SteerPower` | **80 / 0 / 1** | fades in: 80 x (1 - speed/launch) |
| `Knockback.StopSpeed / MinSeconds / MaxSeconds` | 12 / 0.25 / 2.5 | control back below 12 st/s |
| `Recoil.Push / Damp / Seconds / Curve` | **8 / 0.3 / 1 / easeOut** | "light" |
| `Stagger.PerHit / Max / MaxMultiplier / RecoverDelay / RecoverPerSecond` | **10 / 100 / 2.5 / 2 / 15** | "gentle"; multiplier from the meter before the hit |
| `Bump.Transfer / Keep / Rebound` | **0.6 / 0 / 0.4** | "bounce"; "i might change the bump mechanic in the future" |
| `Bump.Distance / MinClosing / PairCooldown` | 3.5 / 10 / 0.5 | |
| `Wall.Scripted / Restitution / MinRebound / MinImpact` | **true / 1.3 / 35 / 8** | "bumper 1.3" |
| `Arena.Radius / KillY` | 70 / -30 | raised disc, open edges |
| Feel switch | E / R page, 1-4 option | pages: Run, Coast, Drive, Knockback, Recoil, Stagger, Bump, Wall, Slide steer, Punch |
| Other keys | B bot mode, 0 bot punches, G bump demo, T slide trail, V hitboxes, J/K/L piece 1 tests | |

---

## 2. Taste: the owner's choices, in their own words

1. **Controls:** picked "Camera-relative (Recommended)".
2. **Running (build run-3):**
   > "ok the heavy seems to be most similar to a car, and the old coast is fine."
3. **Driver:** picked "ControllerManager", after the measured trade-offs were shown (Humanoid recommended).
4. **Stage B (build knock-12):**
   > "moderate knockback, light recoil, gentle stagger, bouncy is not enough i just rapidly bounce back slightly into the wall repeatedly, for the bump i couldnt tell anything"
5. **Wall and bumps (build wall-1), after the scripted bounce and the bump demo key:**
   > "ok i like bumper 1.3 and bounce for now, i might change the bump mechanic in the future though"
6. **Lag round and direction (Player1 at 100 ms against the chasing bot):**
   > "ok i think its fine right now, also i think that doing ping tests probably wont mean much  since my pc is just laggy in general. also please put the run to old, i think heavy is too much. additionally, slide steer should only be possible after a delay, or rather the strength of the slide steer should start minimal and become more free as the knockback fades, because right now when you get punched you can just curve right back to the player who punched you. anyhow, right now i think i want to focus less on testing fine details as we can do all that testing stuff later and tweak as we go on, lets just focus on building the system for now"

What this means for the rebuild:
- **The owner judges feel by playing, and changes picks after living with them** (heavy -> old). Keep every number on a
  preset page, so a pick is one key press away from being undone.
- **The hit player must not be able to fight back out of the knock.** Piece 1 gave them steering; piece 2 found that
  full steering lets them curve straight back to the puncher. Steering is a late, fading-in correction, not an escape.
- **Bumper-car physics must be readable, so make the big moments scripted.** A physics wall bounce read as "slightly"
  bouncing and chattering. A scripted bounce that leaves faster than it arrived (1.3x, at least 35) was liked. Bumps
  the owner couldn't see didn't exist for them until there was a flash and a demo key.
- **Moderate knockback is the combo sweet spot** (table 3.3): short allows endless rim combos, far ends every chain
  at one hit.
- **The owner wants the system built and tuned in play**, not exhaustively measured: future pieces should measure
  only what a decision needs.

---

## 3. Measured

Setup: Studio local play, scratch place. Bots are server-owned (no lag) and run the same Momentum + Drive as players.
Client windows usually ran at 12-15 fps (Studio in the background, and the owner says the PC is slow). The
server ran at 60 Hz. Each table names its build and running preset.

### 3.1 Running (bot on the 600-stud RunTrack; build run-1/run-2; data/run_tests.jsonl)

| Drive | Preset | 0 -> 95% top | Coast from top | Brake from top | Turn radius @15 | @30 | @top |
|---|---|---|---|---|---|---|---|
| humanoid | **old: 42 / 50 / 720-540** | 1.20 s | 80.5 studs, 2.43 s | 21.4 studs, 0.87 s | 1.3 | 2.8 | 5.5 |
| humanoid | snappy: 70 / 40 / 900-630 | 0.60 s | 64.5, 2.43 s | 14.1, 0.72 s | 1.1 | 2.5 | 3.8 |
| humanoid | heavy: 28 / 55 / 540-300 | 1.92 s | 88.8, 2.45 s | 26.1, 0.97 s | 1.8 | 4.2 | 11.0 |
| humanoid | walky: 40 / 26 / 720-540 | 0.68 s | 41.9, 2.42 s | 5.9, 0.50 s | 1.4 | 2.8 | 2.9 |
| controller | **old** | 1.19 s | 72.0, 2.42 s | 13.2, 0.85 s | 1.2 | 2.8 | 5.3 (speed 50 -> 36) |
| controller | snappy | 0.58 s | 57.2, 2.33 s | 11.2, 0.72 s | 1.0 | 2.5 | 3.5 (40 -> 24) |
| controller | heavy | 1.92 s | 80.6, 2.43 s | 22.0, 0.95 s | 1.7 | 3.9 | 10.6 |
| controller | walky | 0.67 s | 36.0, 2.40 s | 5.0, 0.49 s | 1.2 | 2.8 | 2.8 |

The model's own numbers (Lune): old reaches top speed in 1.19 s, coasts 80.0 studs, brakes in 20.8 studs, turns at a
5.31-stud radius at top speed.

**The two physics approaches, and the trade-offs:**
- **Humanoid (`Move` + `WalkSpeed` each frame, facing by AlignOrientation):** follows the model exactly (coast 80.5 vs
  80.0, brake 21.4 vs 20.8) and holds its speed through turns. It keeps the default run animation. Hand-off to
  knockback: PlatformStand + the pad.
- **ControllerManager (GroundController, BaseMoveSpeed/MovingDirection/FacingDirection each frame):** coasts ~10%
  shorter, brakes ~35% shorter, and bleeds speed in tight turns (50 -> 36 at top speed). The speed after a slide
  flickered frame to frame at AccelerationTime 0.05, so 0.1 is used. **No run animation:** the Humanoid state
  machine is off and the default Animate script never hears "Running". Hand-off: ActiveController nil + the pad.
  It has two traps of its own (section 5, traps 7 and 11).
- **Network ownership:** players own their bodies (default) and drive locally, with no lag on their own movement.
  Server-owned bots needed an ownership guard (trap 11).
- **Both obey the User rule:** no CFrame or velocity writes each frame, no LinearVelocity, tweens or curves. The only
  direct writes are the one-off knock impulse and test fixture placement.

### 3.2 Knockback from the puncher's speed (bot, controller drive, heavy run, stagger off; build knock-8; data/knock_table.csv)

Launch = min(Base + speed x Scale, Cap). The slide hands back control below 12 st/s. "Rest" adds the running model's
coast from that hand-back speed (no key held). Studs along the knock.

| Preset | Puncher speed | Launch | Slide to control | Time to control | Total to rest |
|---|---|---|---|---|---|
| short (16 + 0.5x, cap 50, friction 0.45) | 0 / 20 / 30 / 55 | 16 / 26 / 31 / 43.5 | 1.4 / 3.7 / 5.1 / 10.1 | 0.28-0.38 s | 1.4 / 6.5 / 13.4 / 22.1 |
| **moderate (20 + 0.8x, cap 70, friction 0.35)** | 0 / 20 / 30 / 55 | 20 / 36 / 44 / 64 | 2.8 / 8.7 / 13.3 / 29.0 | 0.28 / 0.38 / 0.50 / 0.78 s | 4.7 / 20.5 / 25.2 / 41.5 |
| far (24 + 1.2x, cap 100, friction 0.3) | 0 / 20 / 30 / 55 | 24 / 48 / 60 / 90 | 4.4 / 18.5 / 29.6 / 67.8 | 0.28 / 0.63 / 0.85 / 1.35 s | 13.4 / 31.3 / 41.7 / 80.6 |
| **trades** (moderate, other's speed x 0.5) | 0 / 20 / 30 / 55 | 20 / 28 / 32 / 42 | 2.8 / 4.9 / 6.6 / 12.0 | 0.27-0.47 s | 4.7 / 16.8 / 19.1 / 24.2 |

The **coast after the hand-back adds ~12 studs to every slide over ~12 st/s**. That's the old coast carrying the 12 st/s
hand-back speed. A player who presses a key cancels it; a bot or an idle player doesn't.

### 3.3 Combo keep-up (chaser bot vs fleeing bot, running only, heavy run, recoil light, stagger off; build knock-11; data/combos.jsonl)

Chain = hits on the same target less than 2.5 s apart. Follow-up share = (hits - chains) / hits.

| Knockback | Run | Hits | Follow-up share | Chains (mean / longest) | Catch time (mean) | Chaser ran to catch | Ring-outs |
|---|---|---|---|---|---|---|---|
| short | 90 s | 102 | 88% | 8.5 / **31** | 0.43 s | 4.8 studs | 0 |
| **moderate** | 90 s | 33 | 61% | 2.5 / 8 | 0.82 s | 19.1 studs | 0 |
| far | 90 s | 13 | 8% | 1.1 / 2 | 0.76 s | 29.3 studs | 11 |
| moderate (build wall-2, light recoil) | 40 s | 11 | 36% | 1.6 / 2 | 0.76 s | 21.4 studs | 2 |

- **Short** pins the target against the rim: an endless combo.
- **Far** ends every exchange in one hit, often a ring-out.
- **Moderate** keeps chains of 2-3 with the chaser running ~20 studs. The 40 s run shows how much a run varies with the
  chase path.
- A same-speed chaser rarely closes on a fleer in open space. Most catches happen when the fleer turns at the rim.

### 3.4 The puncher's recoil (bot at top speed 55 holding W, heavy run; build wall-2; data/recoil_curves.jsonl)

Real speed along the run, sampled every 0.05 s after the hit:

| Recoil | 0.1 s | 0.15 s | 0.25 s | 0.5 s | 0.75 s | 1.0 s | Back to top |
|---|---|---|---|---|---|---|---|
| none | 54 | 56 | 55.9 | 54.4 | 55 | 54.6 | - |
| **light (push 8, 30%, easeOut)** | 44.9 | 35.6 | 43.6 | 45.8 | 54.4 | 54.2 | ~0.8 s |
| medium (push 14, 50%, smooth) | 26.2 | 22.9 | 28.7 | 36.9 | 47.5 | 50.6 | ~1.15 s |
| heavy (push 20, 70%, easeIn) | 21.1 | 19.7 | 10.8 | 25.8 | 34.1 | 43.6 | >1.5 s |

### 3.5 Stagger and ring-outs (bot hit straight toward the nearest edge, moderate knockback; build knock-8/9; data/ringout.txt)

Hits to ring-out. "Middle" = start at the centre (70 from the edge); "edge" = 12 from the edge.

| Stagger | Puncher 30, middle | 30, edge | 55, middle | 55, edge | Launches (fast pace) |
|---|---|---|---|---|---|
| off | 3 (slow pace) / 5 (fast) | 1 | 2 / 3 | 1 | 44 44 44 44 44 |
| **gentle** | 3 / 4 | 1 | 2 / 2 | 1 | 44 51 57 64 |
| old (7.2/hit, 6x, recovers after 3 s) | 3 / 3 | 1 | 2 / 2 | 1 | 44 60 76 |

- Slow pace: the next hit comes 0.5 s after the target comes to rest (~3 s apart).
- Fast pace: the next hit comes 0.3 s after control returns (a chaser).
- **Gentle recovers after 2 s, so at the slow pace it never built up.** It only matters when hits come fast. Old ramps
  ~1.36x per hit.

### 3.6 Collisions (data/collisions_knock8.jsonl)

| Slider vs | Preset | Launch 40 (meets at ~22) | Launch 70 (meets at ~62) |
|---|---|---|---|
| a standing body | pass through | slider 23.3 studs, other 0 | 47.7, 0 |
| | billiard (0.8 / 0.2) | slider 22 -> 4.4, other -> 17.7 | 62.9 -> 12.6, other -> 50.3 (travels 26 studs) |
| | split (0.5 / 0.5) | 22.4 -> 11.2 / 11.2 | 60.6 -> 30.3 / 30.3 |
| | **bounce (0.6 / back 0.4)** | 21.7 -> 8.7 back / 13.0 | 62.4 -> 24.9 back / 37.4 (travels 22 studs) |
| the wall, physics (build knock-4) | elasticity 0 / 0.5 / 0.9 | out 0 / 11.3 / 33.4 (of ~41) | out 1.1 / 35.5 / 59.5 (of ~70) |
| the wall, **scripted 1.3** (spec) | 1.3 x impact, at least 35 | head-on 50 -> 65 out; 12 -> 35 out | |

### 3.7 Lag (Clients and Servers, 2 players, client 12-15 fps; build lag-2; data/twoplayer_lag.txt)

- **Steady running seen by the other client:** at 0, 100 and 200 ms, 0 back-steps and at most 1 "jump" per 5 s of laps at
  ~51 st/s. No rubber-banding.
- **A server-decided bump reaching a client-owned body:** the server sees the victim start moving 348-417 ms after the
  bump at 0 ms, and 467-832 ms at 200 ms. Most of that is the 12-15 fps clients and the replication buffer, not the
  ping. For that long the server still has the victim standing where they were.
- **Startup 0.16 / grace 0.10 at 100 ms against the chasing bot:** the owner said "i think its fine right now". 200 ms
  was not judged.

### 3.8 Server cost and bytes (solo, build wall-2; data/cost_and_bytes.txt)

- **Heartbeat handler:**
  - idle: 25-30 us a frame
  - during the combo test (2 driven bots, bumps, knock watches, combo tracking): 50-67 us a frame, worst 0.8-1.6 ms
    (the dummy spawn frames)
  - The bots' Drive steps are in PreSimulation and not counted.
- **Remote payload:** about 40 bytes per event, about 280 bytes per landed hit with its punch events (1 listener).
  - New per hit: +24 bytes on "land" (speed, x, z), 48 for Recoil, ~37 for a bump broadcast.
  - DataSendKbps was 3-8 KB/s, dominated by character replication.

---

## 4. Self-checks

### 4.1 Lune specs, as they ran (build-1)

Command from the repo root: `C:\Users\spicy\.rokit\bin\lune.exe run study/combat/02-knockback-momentum/specs/run.luau`.
110 passed, 0 failed. Piece 1's 55 specs still run (updated where piece 2 changed a rule: a cancel now leaves
"recovery", knockback is "moderate"). The piece 2 sections, verbatim (full output in `data/specs_build1.txt`):

```
== knockback (piece 2: moderate default)
PASS  hit: Base + 30 x SpeedScale  (44)
PASS  trade: Base + other's 30 x SpeedScale x 0.5  (32)
PASS  the puncher's speed decides most of it (top speed vs standing)  (standing 20, top speed 60)
PASS  capped at Cap  (70)
PASS  stagger multiplies past Cap, never past MaxSpeed
== cancel lockout (piece 2)
PASS  a cancelled windup is locked out until hit + 0.2  (phase recovery ready 0.25)
PASS  press 0.05 after the cancel is refused
PASS  press 0.08 before the lockout ends buffers
PASS  the buffered punch starts exactly when the lockout ends  (starts 0.25)
PASS  winner ready (hit recovery) no later than the loser's lockout  (winner ready 0.26, loser ready 0.36)
PASS  lockout 0 gives the old behaviour (ready at the hit)
== running (Momentum)
PASS  time to top speed = MaxSpeed / Acceleration  (1.200 s (expected 1.190))
PASS  never above top speed with the key held
PASS  half input runs at half top speed  (25)
PASS  same accel (0.5 s) and coast (1.5 s) speeds at 10/30/60/144 fps  (accel 21.000, coast 29.605)
PASS  coast holds full speed during the hold  (50)
PASS  coast stops at hold + fall  (0)
PASS  coast distance from top speed  (80.0 studs (expected 80.0))
PASS  brake time from top speed  (0.818 s (expected 0.833))
PASS  after the stop it runs the other way  (heading -1.00, speed 8.7)
PASS  brake distance from top speed  (20.8 studs (expected 20.8))
PASS  turn rate: TurnRateLowSpeed slow, TurnRateHighSpeed at top
PASS  turn radius at top speed = v / rate  (5.31 studs (expected 5.31))
PASS  a U-turn at speed turns at most one frame's rate (no instant flip)  (0.00 deg in one frame, braking true)
PASS  a held turn square to the heading never brakes (rounding)  (lowest speed 50.00)
PASS  standing: faces the input at once
PASS  handed back at 30 with no key: still moving after 0.1 s  (29.66)
PASS  recoil cuts the run speed by the amount  (20)
PASS  recoil adds the push
PASS  push fades at PushDecay  (-6.00)
PASS  top speed is held down while damped  (0.514)
PASS  top speed fully back after the recovery time
PASS  at 30% of the recovery: easeOut > smooth > easeIn  (0.510 / 0.216 / 0.090)
PASS  curves start at 0 and end at 1
== stagger (piece 2)
PASS  first hit uses the meter before it (x1)  (1, meter 7.2)
PASS  second hit: x(1 + 5 x 7.2/100) = 1.36  (1.36)
PASS  meter stops at Max  (100)
PASS  full meter: x6
PASS  no recovery inside the delay  (100 at +2.9 s)
PASS  then 10/s: about 19 lost by +4.9 s  (81.00)
PASS  stagger off never multiplies (10 hits)
== bumps (piece 2)
PASS  billiard head-on: other gets 80%, slider keeps 20%  (slider 10, other 40)
PASS  bounce: slider comes back at 40%  (-20)
PASS  glancing: slider keeps its sideways part  (slider (30.0, -20.0), other (20.0, 20.0))
PASS  moving apart: no bump
PASS  barely closing: no bump
PASS  both moving the same way at the same speed: no bump
== wall bounce (piece 2)
PASS  head-on at 50: leaves at 1.3 x 50 = 65  (-65)
PASS  slow (12) into the wall: still leaves at the minimum 35  (-35)
PASS  glancing: keeps its speed along the wall, bounces the part into it  (-39, 40)
PASS  barely touching (5 into it): no bounce
PASS  moving away from the wall: no bounce
== slide steering fades in (piece 2)
PASS  start of the slide (speed = launch, min 0): no steering
PASS  half faded: half the steering (linear), a quarter (squared)
PASS  min 10% at the start
PASS  flat (min 1) is full all the way
PASS  fading 80 turns a 44 slide less than flat 60 (can't curve straight back)  (fade 40 deg, flat 67 deg)
== feel-switch pages
PASS  defaults: the owner's picks (startup 0.16, grace 0.10, fading steering 80, old run, gentle stagger)
PASS  Run page option 3 writes its numbers
```

### 4.2 The specs proved on broken code first

Each new rule was broken on purpose in a scratch copy (`specs` + `src` copied, one substitution, specs run):

| Mutant | Caught by |
|---|---|
| cancel lockout ignored (ready at the hit) | 4 lockout specs |
| coast hold skipped | `coast holds full speed during the hold`, `coast distance from top speed` |
| turn rate never falls with speed | `turn rate: ...` (the radius spec computes its expectation from turnRate, so it can't catch this alone) |
| recoil never damps top speed | `top speed is held down while damped` |
| recoil keeps the run speed | `recoil cuts the run speed by the amount` |
| hand-back stops dead (`s.speed = 0`) | **not caught**: the coast captured `coastFrom` from the local `speed`, so the mutant was equivalent. Re-run with `coastFrom = 0` -> `handed back at 30 ... (0.00)` |
| S swings round at full speed (the real first-draft bug) | `brake time from top speed` (0.162 s), `brake distance` (4.8 studs) |
| frame-dependent coast (`speed *= 1 - 0.5 dt`) | the frame-rate spec + 3 coast specs |
| exact 90 deg counts as braking (the real second bug) | `a held turn square to the heading never brakes` (lowest 48.77) |
| stagger from the meter AFTER the hit | `first hit ...`, `second hit ...` |
| stagger recovery ignores the delay | `no recovery inside the delay`, `then 10/s ...` |
| no knockback cap | `capped at Cap`, `stagger multiplies past Cap ...` |
| bump rebound ignored | `bounce: slider comes back at 40%` |
| bumps while separating | 3 "no bump" specs |
| wall: no minimum rebound | `slow (12) into the wall ...` (15.6) |
| wall: drops the along-wall speed | `glancing ...` (-39, 0) |
| wall: bounces on any touch | `barely touching ...` |
| steering strongest at the start | `start of the slide ...`, `min 10% at the start` |

### 4.3 Studio checks (Studio MCP `execute_luau` on the scratch instance only, results as returned)

Sync check before every play test, in the Edit view, as its own step:
```lua
return tostring(game.ServerScriptService.StudyServer.Source:match("BUILD = \"([%w%-]+)\""))
--> run-1 ... knock-1 ... knock-12, wall-1, wall-2, lag-1, lag-2, build-1
```
Once this broke: the check script had a concatenation error, Play was started in the same batch anyway, and the build
was then confirmed from the Server view (`workspace:GetAttribute("StudyBuild")` -> build-1). The rule held otherwise.

ControllerManager root-height check (found trap 7), the bot knocked at 43.5, every Heartbeat:
```
before:  0.500 x-49.3 y3.97 vx-0.0 cmGroundController | 0.519 vx43.5 padtrue cmnil | ... 0.618 y2.83 vx43.5 vy-19.6
         0.634 y3.11 vx28.9 vy9.8 | 0.751 vx20.8 vy4.9 | 0.834 vx13.9 vy4.1         (bounces, speed in steps)
after:   0.50 y2.98 vx43.5 cmnil | 0.55 vx39.5 | 0.60 vx35.1 | 0.65 vx30.0 ... 0.85 vx12.1 | 0.90 cmGroundController
```
Ownership check (found trap 11):
```
bot owner spicycaik auto true pos 0, 2.98, -6.0
...after the guard:  [STUDY] ownership of SparringBot had gone automatic (pad true); set back to the server
                     [STUDY] ownership of BumpDummy had gone automatic (pad true); set back to the server
```
Sleep A/B (ruled sleep out): `[STUDY-STAND] {"moved":20,"total":20,"keepAwake":false}` and `{"moved":30,"total":30,...}`.

The experiment runner is a check script too. Start one from the Server view with
`workspace:SetAttribute("StudyRunSpec", '{"kind":"knock"|"ringout"|"wall"|"bump"|"combo"|"recoil"|"stand"|"run", ...}')`
(options: `presets`, `shares`, `speeds`, `staggers`, `fast`, `seconds`, `reps`, `only:"turn"`). Read back the
`[STUDY-KB]`, `[STUDY-RO]`, `[STUDY-WALL]`, `[STUDY-BUMPTEST]`, `[STUDY-COMBO-SUM]`, `[STUDY-RECOIL]` and `[STUDY-RUN]`
lines with `LogService:GetLogHistory()` in the Server view. **Gather them as they arrive:** the history drops old
lines on long runs (one combo summary was lost that way).

Network simulator (two-player run): set per player window, read back by ping, and reset:
```
P1 IN 50 OUT 50 ping 104 / P2 IN 50 OUT 50 ping 102 ... P1 IN 100 OUT 100 ping 202 / P2 ... ping 204
end: P2 IN 0/0 OUT 0/0, Edit window IN 0/0 OUT 0/0. P1's window had closed before the reset (it was at 50/50);
the Edit window reads 0, so a new Player1 window should start at 0. Check its ping once.
```

---

## 5. Traps hit

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | Holding S at full speed whipped the runner round in 0.16 s, keeping all its speed | The model carries speed through turns, and "input > 90 deg off" both turned AND braked | More than `BrakeTurnAngle` (135 deg) off: brake straight, no turn; near standstill snap to the input |
| 2 | The bot's held turn lost 70-95% of its speed | Input exactly 90 deg from the heading flickered into "brake" on rounding | Brake only past 90 deg + 1e-3; the test holds 80 deg |
| 3 | Frame-rate spec failed at 144 fps | 0.7 s / 1.3 s aren't whole frames at 144 fps (the spec, not the model) | Durations that divide every rate tested (0.5, 1.5) |
| 4 | Only the outer floor ring showed; dark wedges | Bigger discs sat higher and covered smaller ones; thin discs cast shadows | Bigger rings lower; CastShadow off |
| 5 | ~30 ring-out lines per fall | The busy flag was cleared in the same deferred call that reloaded the character | Keep the flag for a replaced character |
| 6 | Piece 1's Rojo serve held port 34880 | Left running from piece 1 | Stopped with the owner's OK; the owner reconnected the Rojo plugin |
| 7 | Knocked bodies hopped and lost a third of their speed per landing (controller only) | `GroundOffset` is to the root's BOTTOM: 3 floated the R6 root at 3.97 vs 3.00; pad elasticity 0.5 | GroundOffset 2, pad elasticity 0 |
| 8 | Speed after a slide flickered 5.5 / 8.3 frame to frame | GroundController AccelerationTime 0.05 overshooting | 0.1 (still flickers ~9.6 / 11.5: an open gap) |
| 9 | A bot "came to rest" mid-coast in a test | Position frozen for ~0.1 s while velocity read 8.9 (background Studio, or the ownership flip of trap 11) | "Control" from the slide module, "rest" from the model's speed + 0.2 s |
| 10 | First knock table random | Traps 7 and 9 | Thrown away (kept as `knock_table_knock3.csv`, marked) |
| 11 | ~1 in 12 server knocks never moved the bot or dummy | Welding the knock pad onto a server-owned NPC returned its ownership to AUTOMATIC (the nearest client); the client's copy overruled the knock. Not sleep (50/50 standing knocks moved) | Re-assert `SetNetworkOwner(nil)` whenever `GetNetworkOwnershipAuto()`; better, weld all parts at spawn before setting the owner |
| 12 | Bump test dummy missed by the slider | Reset while still coasting; its hand-back dragged it away | Wait for rest before resetting |
| 13 | Flee bot ran itself off the edge 13 times in 45 s; then the chaser did, 6 times | Heavy run (top 55, 300 deg/s at speed) can't turn inside an 18-stud edge margin | `edgeSafe`: inside 35 studs of the edge, drop the outward part, pull inward, ease off to 40% speed |
| 14 | "bouncy is not enough i just rapidly bounce back slightly into the wall repeatedly" | Physics reflected a little, then the run driver pushed back in | Scripted bounce as a knock slide (WallBounce), wall elasticity 0 |
| 15 | "for the bump i couldnt tell anything" | Bumps only happen to a SLIDING body, and nothing showed them | BUMP flash + G demo. The demo first launched from the bot's post, 25 studs away, and stopped 3 short; now it starts 14 away |
| 16 | Studio MCP: "Start play hasn't finished yet", then play windows unreachable | The Assistant plugin failed to load in the play data models after a start timeout | The owner reopened CombatStudy.rbxl (new studio id); check the id after any reopen |
| 17 | Combo "caught" share undercounted | A pending catch was replaced when the next hit landed before it was judged | Use chains: (hits - chains) / hits |
| 18 | One combo summary missing | `LogService:GetLogHistory()` drops old lines on long runs | Collect lines while the run goes |

---

## 6. Don'ts for the rebuild

- **Don't move players by writing CFrame or velocity each frame, or with LinearVelocity, tweens or curves** (User
  rule). Drive a speed + heading model through the Humanoid or a ControllerManager; a knock is one impulse.
- **Don't let a near-opposite key swing the heading.** Brake straight, then reverse. Don't brake on exactly 90 deg.
- **Don't hand control back from a slide by stopping the body.** Hand the running model the current velocity and let it
  coast: the slide and the run must join without a seam. But remember the coast adds ~12 studs (open gap).
- **Don't use ControllerManager with `GroundOffset` = the root centre's height.** It's measured to the root's bottom
  (R6: 2).
- **Don't trust `SetNetworkOwner(nil)` to stick on an NPC that gets parts welded on later.** Weld first, or re-assert
  every frame.
- **Don't let a physics wall bounce fight the run driver.** Make bounces knocks (scripted).
- **Don't give the knocked player full steering from the start:** they curve straight back. Fade it in with the slide.
- **Don't add stagger that only recovers slowly if hits come fast.** "Gentle" never built up at one hit per 3 s and
  ramps 1.15x per hit when chained. Judge stagger at the real hit pace.
- **Don't pick knockback without a chase test.** Short makes endless combos on the rim; far makes every exchange one
  hit.
- **Don't judge bot tests from positions alone in a background Studio**, and don't reset a dummy that is still coasting.
- **Don't put physics fixtures (rings, bands) at heights where bigger ones cover smaller ones**, or let thin parts cast
  shadows.
- **Don't start Play in the same step as the sync check** (piece 1's rule): this piece broke it once and had to
  confirm the build from inside the session.
- **Don't measure lag on a 12-15 fps client and call it the ping's fault.** The bump delay was ~0.35-0.42 s at 0 ms.

---

## 7. Open gaps

1. **Lag was barely judged** (owner's choice). Startup 0.16 / grace 0.10 were judged "fine right now" at 100 ms only.
   200 ms and mixed ping were not judged. The bump delay (0.35-0.83 s before the server sees the victim move) was
   measured on 12-15 fps clients only.
2. **The new defaults weren't measured together.** Most bot tables ran on heavy running, the owner's pick until the
   end. The final defaults (old run, gentle stagger, bounce bumps, scripted wall 1.3, fading steering 80) were not
   re-run through the knock, combo and ring-out tests together.
3. **Fading steering (80, from 0, linear) was built after the owner's last try.** Not yet felt in play. Options 1-4 are
   on the Slide steer page.
4. **The coast after a slide's hand-back** adds ~12 studs to every slide over 12 st/s. Undecided whether that is
   bumper-car charm or should stop sooner.
5. **The bump mechanic is provisional:** "i might change the bump mechanic in the future". Bumps are server-decided,
   so they inherit the server's late view of client-owned bodies.
6. **ControllerManager has no run animation** (the state machine is off), and its speed still flickers ~9.6 / 11.5 after
   a slide at AccelerationTime 0.1.
7. **The ownership flip was pinned to the pad weld only by its timing** (it happened once per body, when the pad
   appeared). The cleaner fix (weld at spawn, then set the owner) was not tried.
8. **The server's knock watch** (slide distance and control time for players) uses server positions, which lag the
   owning client. Player rows weren't used in any table.
9. **Stagger is not shown on other players' heads** (HUD only), and nothing reduces it when you land a hit (the old
   game's HitRelief).
10. **Bumps don't add stagger**, and wall bounces don't reach the server's knock watch for players.
11. **Ring-outs were measured with no input after hand-back.** A real player steering or pressing back would survive more
    hits.
12. **Server cost** was measured solo with two server-driven bots, not with many players.
13. **Gamepad steering and the slide fade** are coded but untested on a real pad.

---

The report is ready to paste back to the planning session.
