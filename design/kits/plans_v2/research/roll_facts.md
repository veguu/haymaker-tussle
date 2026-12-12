# Trickster Roll (`TrkT` and its backward clip): project facts, checked against the repository

Written 2026-12-07 for the rewrite of `design/kits/ringout_mobility_anims_v1.md` section 5. Everything here was read from
the code on `combat-study` (HEAD bba2337) or measured from the clip tables. Nothing in `src/` was changed. The
measuring scripts are in the session scratchpad (`plans_v2/roll/`: `dump_clips.luau` dumps the clip tables through
Lune, `measure.py` places the six R6 parts per frame with the rig maths of `gold/tools/r6_clips.py` and the easing of
`Shared/KitClipBake`, `simulate.py` steps the run the way `MovementController` steps it, `toolbox_rolls.py` measures
the toolbox rolls). The owner's agreed starting point for this piece: the backward roll is a SECOND clip, one clip per
direction, and the move stays "short, sharp and evasive".

Conventions used below. Frames are at 60 a second and counted from the press (frame 0 = the frame Q is pressed, which
is also frame 0 of the clip). Space is Roblox's: the body faces -Z, so "forward" numbers below are studs in front of
the body. "Height" is studs above the floor (an R6 root sits 3 studs up). "Lean" is the torso's tip from upright;
"pitch" is that tip forwards (+) or backwards (-); "yaw" is how far the chest is turned to the body's right (+).

---

## 1. Which entry drives the move

The Trickster's Q (mobility slot, key Q since 2026-12-06, `AbilityController.luau` line 379) is the special
**`FlipTrap`** (`src/shared/Config/Abilities.luau` line 189: name "Roll", blurb "A low roll the way you're moving
(back if you aren't). Firecrackers pop where you set off."). Its numbers are `CombatConfig.Specials.FlipTrap`
(`src/shared/Config/CombatConfig.luau` lines 681-712):

| Key | Value | What it does in code |
|---|---|---|
| Cooldown | 6 s | client `SpecialController._use`, server `SpecialService` |
| Startup | 0.05 s (3 frames) | the wait between the press and the run; also the clip's windup in `PlaySwing` |
| Shape | "dive" | `QShape.pace`: From falling in a straight line to To over Seconds |
| From / To / Seconds | 135 / 10 / 0.22 s | the run's speed curve (13.2 frames) |
| DodgeFrom / DodgeSeconds | 0.085 / 0.15 s | the server's dodge window, timed from when the SERVER gets the press |
| FovPerSpeed | 0 | no move-specific camera widening (but see section 3.7) |
| Fuse / Pops / PopSeconds | 0.45 / 3 / 0.08 | the firecrackers at the take-off point |
| Radius / Tall | 8 / 5 | firecracker reach |
| Recovery | 0.15 s (9 frames) | the endlag after the run |
| Hitstun / Stagger / Gain | 0.15 / 5 / 3 | the first two pops |
| LastLaunch / LastUp / LastHitstun / LastStagger | 55 / 25 / 0.3 / 12 | the last pop |

There is no `SteerDegrees` (the roll cannot be steered once it sets off) and no `ExitRun` (so it leaves the body at the
shape's last speed, see 2.3).

`CombatConfig.specialLead("FlipTrap")` = Startup + `QShape.seconds` = 0.05 + 0.22 = **0.27 s**. Busy (endlag) runs to
lead + Recovery = **0.42 s = frame 25.2**, on the client (`EndlagController:Start`, `Core/Endlag.started`) and on the
server alike.

## 2. The run, frame by frame

### 2.1 The shape

`QShape.pace` for "dive": speed = 135 - (125 x t / 0.22), never below 0, held at 10 after 0.22 s. Its distance
(`QShape.distance`, summed in 600 steps) is **15.95 studs**. Continuous curve: half the distance by 0.07 s after
set-off, 70 % by 0.11 s, as the plan says.

### 2.2 How the flight really steps it (60 fps, ideal physics, a standing press)

`runT` (`SpecialController.luau` 486-539) calls `anim:PlaySwing(character, "KitT", 0.05)` and the firecracker effect
on the press, then `afterStartup` (a `task.delay(0.05)`) starts `movement:Fly` with `shape = cfg`,
`distance = clip(QShape.distance)`, `seconds = 0.22 + QClip.FlightExtra (0.05) = 0.27`, `exitSpeed = min(pace(0.22),
25) = 10`, `ground = onFloor(root)` (a ray 4 studs down from the root: feet within about 1 stud of a floor).

The flight (`MovementController.luau` 1468-1626) asks `QShape.pace(shapeT)` at the START of each step and moves the
body at that speed for the whole step, never further than what is left (the last step is clamped). It ends
"arrived" once it is within 0.5 stud of its distance, or when 0.27 s have passed. Stepped at 60 fps from clip frame 3:

| Clip frame | Shape speed (continuous) | Speed the body moves | Studs from take-off (start of frame) | Server dodge open? |
|---|---|---|---|---|
| 0-2 | 0 | 0 (or the run speed it was pressed at) | 0 | no |
| 3 (set-off) | 135 | 135 | 0 | no |
| 4 | 125.5 | 125.5 | 2.25 | no |
| 5 | 116.1 | 116.1 | 4.34 | no (opens at 5.1) |
| 6 | 106.6 | 106.6 | 6.28 | yes |
| 7 | 97.1 | 97.1 | 8.05 | yes |
| 8 | 87.7 | 87.7 | 9.67 | yes |
| 9 | 78.2 | 78.2 | 11.13 | yes |
| 10 | 68.7 | 68.7 | 12.44 | yes |
| 11 | 59.2 | 59.2 | 13.58 | yes |
| 12 | 49.8 | 49.8 | 14.57 | yes |
| 13 | 40.3 | 33.1 (clamped: what is left) | 15.40 | yes |
| 14 | 30.8 | **flight ends "arrived"**, body handed 10 studs/s | 15.95 | yes (closes at 14.1) |
| 15-29 | - | coasting 9.3 falling to 0 (no key held) | 16.12 ... 17.28 | no |

So the body moves about 2.25 studs on the set-off frame, 1.6-2.1 studs a frame through frames 3-9, under 1.2 a frame
from frame 10, and 0.17 a frame or less from frame 14. A foot planted on the floor in the clip's own space would slide
by those amounts (the Jet Dash script's note about planted feet applies the same way here).

**The run ends about frame 14, not frame 16 or 19.** Because each step uses the speed at its start, the stepped body
runs ahead of the continuous curve, and the 0.5-stud early finish ends it one more frame sooner. The 0.27 s time limit
(frame 19) never ends a full run at 60 fps. At lower frame rates it ends earlier still (the same effect
`CombatConfig.Dash.OnTheClock` documents for the Shift dash). If `task.delay(0.05)` resumes after frame 3's step, every
row shifts one frame later (set-off frame 4, end frame 15). That one-frame jitter is not measured.

### 2.3 After the run

At the end the flight sets `Momentum.moving(state, along, 10)`: heading = the roll's direction, speed 10 studs/s
(`MovementController.luau` 1528-1542). Then the normal movement step takes over:
- **no key held:** the speed falls at `CombatConfig.Movement.CoastDeceleration` = 40 studs/s each second on the floor
  (10 in the air, AirControl 0.25). From 10 that is 0.25 s (15 frames, frames 14-29) and about 1.3 studs more.
  Total travel about **17.3 studs**. Speed drops below 6 at about frame 21 and below 1.5 at about frame 27;
- **a key held:** it accelerates at 45 studs/s each second toward RunSpeed 50 (18 studs/s, the "run off" line, is
  reached about 0.18 s after the run ends, near frame 25).

The movement keys are never locked during the startup or the recovery: a press while running keeps running for the 3
startup frames, and the player may walk or run off during the recovery (the endlag only blocks actions).

### 2.4 Which way it goes

`SpecialController.aimed(root, true)` -> `Core/KitThrow.aim` (`KitThrow.luau` 23-44): the movement keys if any is held
(`MovementController:KeysAim`, **camera-relative**: W = where the camera looks, S = toward the camera, A/D = the
camera's sides); with no key, **straight back from the body's facing** (`movement:Facing()` = `Momentum.facing`, the
last travel heading). **The direction is read at the set-off (frame 3, inside `afterStartup`), not at the press**,
while the clip is started at the press (frame 0). No steering after that.

### 2.5 How a run can end, and what the clip does (`Core/QClip.onRunEnd`, `AnimController:QRunEnded`)

The Roll's flight can end "arrived", "blocked", "stunned" or "knocked". It never ends "landed" (the dive shape has no
rise and `landEnds` is not set) or "contact" (no `stopWhen`).
- "arrived": the clip plays on ("keep").
- "blocked" (the body suddenly under 20 % of the asked speed, before 90 % of the way, after 3 steps and 0.1 s): the
  clip jumps to its `free` time, if it has one and has not passed it.
- "stunned" / "knocked": the clip is cancelled (`CancelSwing`, 0.05 s fade).
- **A run shortened by a wall ends "arrived", not "blocked".** `runT` clips the distance before the run starts
  (`Moves.clipDash`, `Dash.WallMargin` 2.5 studs), the flight then simply arrives early at the shorter distance, and
  `QClip` keeps playing the travel while the body stands still. With less than 1 stud of room (a wall within about 3.5
  studs behind a no-key roll) there is no run at all (`if distance < 1 then return`), but the clip, started at the
  press, still plays in place.

Only the roller's own client calls `QRunEnded` (the `onEnd` callback). Other clients never jump or cancel the clip on a
run's end.

## 3. What the code does today, press to recovery

### 3.1 The press (frame 0)
- `SpecialController._use` (610-652): refuses while casting, stunned, blocking, busy (endlag), flying, diving or on
  cooldown. Starts the endlag with lead 0.27, calls `play.FlipTrap`, fires `SpecialRequest("mobility", aim)` with
  **aim = nil** (`play.FlipTrap` returns nil), so the server's `aim3` is the body's facing.
- `play.FlipTrap` (551-554) = `runT(..., "FlipTrap", cfg, token, "KitT", true)`.
- `anim:PlaySwing(character, "KitT", 0.05)`: `KIT_SWINGS.Trickster.KitT = "TrkT"` (`AnimController.luau` 122-133).
  The clip fades in over `SWING_FADE` 0.033 s (2 frames) at speed `min(strike / 0.05, 1)`. Every other swing clip is
  stopped. `TrkT` is `whole` (no legless `TrkTRun` twin), so a press while running plays the same clip.
- `fx:KitSpecial(character, "FlipTrap", facing)` -> `KitFx.flipTrap` (`KitFx.luau` 879-935): at the press, "laid
  sparks" and a "fuse" on the floor under the root (floor point + 0.6 up), sound "dash" at pitch 1.6, volume 0.7. The
  pops follow at Startup + Fuse + n x PopSeconds = **0.50, 0.58, 0.66 s (frames 30, 35, 40)**, the last one bigger.
  Nothing is attached to the hands.

### 3.2 The set-off (frame 3, or 4)
`fx:DashPuff(character)` (a dust puff at the feet), `fx:MoveFov(..., 0)` (does nothing at FovPerSpeed 0), then
`movement:Fly(spec)` with `onEnd -> anim:QRunEnded` (because the side is "KitT").

### 3.3 The body's facing during and after the run
Every flight step writes `align.CFrame = CFrame.lookAt(0, along)` (`MovementController.luau` 1619): the body is turned
to face the way it travels (AlignOrientation, `FacingResponsiveness` 60, unlimited torque and angular speed; how many
frames a 90 or 180 degree turn takes was not measured). The flight also resets the root joint's C0 to its base
(`rootJoint.C0 = baseC0`), so no movement lean is added on top of the clip. After the run, the normal step writes
`align.CFrame = lookAt(Momentum.facing(state))` every frame (line 2075), and **`Momentum.facing` IS the travel
heading** (`Momentum.luau` 433-435). The only override that exists is the air punch's `lunge.face` (line 2077).

So today, with no key held, the Trickster turns round at the set-off and rolls away facing the run, and still faces
away afterwards. With A or D held, it turns 90 degrees at the set-off; with S held, 180 degrees toward the camera.

### 3.4 On the ground and in the air
On the floor (`ground = true`) the flight writes `WalkSpeed = pace`, `Humanoid:Move(along)` and the flat velocity; the
root stays 3 studs up, so **any lowering of the body is the clip's own torso offset** (the RootJoint Transform). In the
air (no floor within 4 studs below the root) the flight is flat: it writes `velocity = dir x pace` with Y = 0 each
step, so the body holds its height (it sinks about 0.03 stud a step, about 0.3 stud over the run) and then falls, its
fall speed cut to a fifth at the end.

### 3.5 What plays under the clip (`AnimController.updateFighter`, 833-1017; priorities from `Config/AnimClips`)
Layers, lowest first: TrkStance (Idle, weight 1 only when grounded and slower than 1.5 studs/s), Guard (Idle, the
boxer's guard, weight `1 - standing` for an elemental kit, so **weight 1 whenever the body moves faster than 1.5**),
Sprint (Movement, weight 0 at 6 studs/s rising to 1 at 22, grounded and not braking), Brake/BrakeSettle/Land (Action),
the swing clips (Action2: the roll), HitSkid (Action3), AirTumble (Action4).
- While the roll clip plays at weight 1, it covers everything below it on every joint it keys. Under it, on the
  ground, Sprint is at full weight from the set-off until about frame 13.
- During the 2-frame fade-in at the press, a press from a run shows the Sprint pose (lean 36-40 degrees, both fists
  forward) blending into the clip's frame 0, not the stance.
- **The clip's end**: once `TimePosition >= Length - 0.09`, it fades out over `SwingEndFade` 0.09 s (5.4 frames) into
  whatever is below. If the body is still faster than 1.5 studs/s then, the Guard shows (not the Trickster's stance),
  and between 1.5 and 18 studs/s with no swing playing `LiveLegs` walks the legs (`PreSimulation`, 1832-1853). With no
  key, the speed is still about 2.7 at frame 25 and under 1.5 only from about frame 27.
- **`free`**: AnimController registers `FREE_AFTER.TrkT = clip.free` if the clip has `free` (178-182). From `free` on,
  if the body is faster than 18 studs/s (running off), the clip stops with a 0.2 s fade and the run takes the legs.
- **HitSkid (Action3, above the roll)** shows whenever the body, on the floor, slides BACKWARDS relative to its look
  faster than 16 studs/s within 1 s of having been hit (`SkidMinSpeed` 16, `SkidHoldSeconds` 1, lines 872-883). Today
  the roll always faces its travel, so this never fires. A backward roll that keeps the facing would trigger it for
  frames 3-13 whenever the Trickster was hit in the last second.
- **AirTumble (Action4, above the roll)** shows whenever the body is airborne within 2.5 s of a hit
  (`RecentHitSeconds`, lines 856-869): an air roll soon after a hit shows the tumble, not the roll, in either direction.
- `LiveLegs` does not step the legs while a non-STEPPING swing plays (`TrkT` is not in `STEPPING`), so the keyed legs
  show during the run. This answers the plan's section 0 question from the code. It has not been watched in Studio.

### 3.6 The server
`SpecialService` (1593-1680): checks, cooldown, `endlag:Start`, `SpecialStarted:FireAllClients(character, "FlipTrap",
aim3)` with aim3 = the facing (the client sent no aim). `run.FlipTrap` (1157-1185):
`combat:Dodge(character, 0.085, 0.15)` at once, then waits the startup, detaches the cast (from then a hit on the
Trickster no longer ends it), waits the Fuse, and pops three times at `cast.from` (the root as the server saw it when
the request arrived). `CombatService:Dodge` (about line 288) opens `dodgeUntil` 0.085 s after the SERVER received the
request, for 0.15 s; `CanFight(a, b)` refuses any hit on someone dodging (punches, skills, every path that calls it).
Hits are judged on root positions (`CombatService.reaches` -> `Combat.inHitbox`, the target rewound for what the
attacker saw), never on the visual pose. (`QShape.dodging` exists and is tested, but the server does not use it.)

So on the server's clock the window is 0.085-0.235 s = frames 5.1-14.1 (frame 5 = 0.083 s is just outside; frames 6
to 14 are inside). On the roller's own screen it falls later by the one-way latency (at 50 ms, about 3 frames: frames
8-17). On an attacker's screen the Trickster's body is shown later still.

### 3.7 The camera
`FovPerSpeed` 0 means no move-specific widening. But `MoveController`'s speed view (lines 897-913) still applies to a
shaped flight: it widens by 16 degrees x (speed - 35) / 65 toward the body's real speed, eased at 6 a second. Worked
on paper from the table in 2.2 (not measured): it widens to about 7 degrees near frame 10 and eases back over about
half a second. The plan's "nothing on the Roll" is true of the move's own number only.

### 3.8 Other players' screens
On `SpecialStarted` (`SpecialController.luau` 737-776) they call `PlaySwing(character, "KitT", 0.05)` and
`KitSpecial` (the firecracker effect). No gust (FlipTrap has no `Distance`/`Speed` keys any more). They know nothing
about the roll's direction beyond the body's motion, which replicates from the roller's physics. They never call
`QRunEnded`.

### 3.9 Refusals and cancels
If the server refuses the press (endlag or cooldown mismatch), the client undoes the cooldown and endlag and cancels the
clip (`CancelSwing`, 0.05 s fade), but **the run has already been started and is not stopped**: the body rolls with no
clip (Guard and Sprint show). A hit before the server detaches the cast (its first 0.05 s) cancels the cast
(`SpecialEnded` "cancelled" -> `CancelSwing`) and the stun ends the flight ("stunned").

## 4. The clips, measured

All values from the clip tables (`AnimClipsKitStyles`, `AnimClips`, `KitMoves/TricksterMoves`,
`KitMoves/BlenderMoves`), placed on the standard R6 rig. Hands and feet are the far ends of the arms and legs, given as
(x to the right, height, forward).

### 4.1 The Trickster's stance, `TrkStance` (the start and end of both new clips)
`AnimClipsKitStyles.luau` 226-236, written by `design/kits/pose_kit_styles.luau`; uploaded as 82756787993404; Idle
priority, 120-frame loop (2 s) with a breath at frame 55 (torso) and 67 (arms). Frame 0 joint values (the exact pose
the clips must start and end on):

```
Torso     { -1.18, 1.62, -53.98, 0, 0, -0.08 }
Head      {  5.54, 4.85,  47.37, 0, 0, 0 }
Right Arm { -6.07, 23.76, 118.3, 0.5, -0.58, -0.41 }
Left Arm  { -6.2, 15.78, -47.29, -0.49, -0.43, 0.06 }
Right Leg { -11.1, 27.73, -5.7, 0.24, 0.22, -0.1 }
Left Leg  { -10.36, 27.12, -4.09, 0.24, 0.21, -0.09 }
```

Measured: the chest is turned **54 degrees to the right** (yaw +54), so the **left side leads**: left foot 0.85 studs
forward (x -0.35), right foot 0.80 back (x +0.50), a stance 1.65 long and 0.85 wide. Torso tip 0.8-2.0 degrees over the
breath (pitch -0.5 to -1.2, i.e. a hair back; side tilt -0.7 to -1.6). Torso centre 2.88-2.92 high (sunk 0.08-0.12),
hips 1.88-1.92, head centre 4.38-4.42, top of the head 5.04-5.08. **Lead (left) hand low and far forward**: (0.02,
2.11, +2.42), about hip height. **Rear (right) hand** out to the right at chest height: (1.79, 3.61, +0.75). The feet's
lowest corners sit 0.06 below the floor line. The whole body spans 2.96 forward to 1.45 back.

So the "lead shoulder" for a forward shoulder roll is the LEFT shoulder (left shoulder to right hip). The plan never
says which hand or shoulder; the builder needs this.

### 4.2 The clip the move plays now, old `TrkT`
`AnimClipsKitStyles.luau` 1028-1041 (uploaded as 128217165397783): 36 frames, **strike 4** (one frame later than the
startup), `whole`, Action2 by default. Keys at 0 (stance), 4, 10, 16, 21, 26, 36 (stance). Measured:
- Frames 0-4: the chest squares up (yaw 54 to 0), tips 24 degrees forward, drops 0.47 (torso 2.45), both arms flung up
  and out (hands at height 4.6, 2.8 out to each side).
- **Frames 4-23: a full 360-degree FORWARD somersault in the body's own frame**: pitch 24 (f4), 120 (f10), 177 (f13),
  235 (f16), 340 (f21). The head goes forward and down first (1.50 forward at f9, 1.50 high at f13). It turns 19
  degrees a frame at its fastest (f10-16), keys 6 frames apart (96 and 115 degrees between keys).
- **The torso centre stays at 3.00 studs from f10 to f21**: it turns about the waist at standing height. Nothing
  touches the floor from f8 to f20 (the lowest point is 0.46-2.38 studs up; the feet reach 5.33 high at f17). It
  hangs in the air while the root slides along.
- Frames 21-36: lands upright (f21-23), a crouched pose at f26 (torso 2.55, yaw 30, arms back and down), then the
  stance.

The plan calls it "the old backflip". In the body's own frame it is a front flip. Because the run turns the body to
face the run, with no key held the Trickster today turns round and front-flips away from where it was facing.

### 4.3 The Sprint (what a Shift dash and any fast ground run show)
`AnimClips.Sprint`: Movement priority, loop of 32 frames (0.533 s) at speed 1. In play its speed is stride = ramp x
pace, with pace = clamp(speed / 50, 0.45, 1.2) and ramp 1.05 rising to 1.5 over 3 s of running. That is about 1.26-1.3
on a fresh dash, so a cycle of about 25 frames. Measured: **lean 36-40 degrees forward, held the whole cycle**, chest
turning ±17 degrees, torso centre 2.78-3.13 high (a 0.35 bob), hips 2.0-2.35, head 4.07-4.41, top 4.8-5.2. **Both
fists forward**: right (0.3-0.9, 2.6-3.7, +1.2-2.0), left (-0.05 to -0.85, 2.5-3.8, +1.6-2.3). Feet swing from 2.67
behind to 0.46 in front.

**The Shift dash has no clip of its own.** `MoveController.run.dash` (299-334) flies the body (standing: 50 studs in
0.2 s; running: 70 + 0.9 x speed, 115 studs/s at run speed, for 0.22 s; front-loaded, `Taper` 1.5; it leaves at
max(0.3 x speed, 1.5 x 50) = **75 studs/s**, "the boost") with the shared gust (`PropelGust`) and the view narrowed 6
degrees. On the body it is the Sprint at full weight, with the flight's root-joint lean reset. Only the dash PUNCH
(Shift then M1) has a clip, the kit's `Dash`.

### 4.4 The Trickster's dash punch, `TrkDash` (the "dash clip" of this kit)
`KitMoves/TricksterMoves.luau` 908 (gold/anim remade, uploaded as 90920231645516): 62 frames, hold 15, strike 20,
free 34, `whole`, limb Left Arm. Shown as a lean held from frame 4 (`DASH_LEAN_AT`) to the hold at 15, then the punch.
Measured: from the stance it tips to **31-37 degrees forward** by frame 10 and stays there to frame 36, turns further
side-on (yaw up to 103), sinks to torso 2.14 (hips 1.34, head 3.44, top 4.08), rear foot 1.8 back, lead foot 1.38
forward, and the **left fist goes 4.07 studs forward at height 2.6** (frames 25-36). Back to the stance by frame 62.

### 4.5 For comparison, the sister move `InfT` (Jet Dash J5, `KitMoves/BlenderMoves.luau`)
54 frames, strike 5, free 38, whole. Its blast throws the torso from 22 degrees (f3) to **67 degrees (f9)**, past its
flight pose of 54-64 degrees, with both hands shoved back (2.2 out each side, 0.5 behind), torso 2.45-2.6, lowest
point 0.2-0.5 off the floor through the flight. It is the only Q clip keyed in Blender so far.

### 4.6 What these numbers say about silhouette (facts for the "how it differs" paragraph)
- Sprint: about 4.8-5.2 studs tall, leaning a steady 36-40, fists forward, legs cycling.
- Shift dash: the Sprint pose for 12-13 frames at 115-250 studs/s, leaving at 75.
- TrkDash: about 4.1-4.4 tall, side-on, 31-37 lean, one fist 4 studs out.
- Old TrkT: a full-height front flip about the waist, never lower than 3.0 at the torso.
- None of the game's current clips puts the torso centre lower than 2.1 studs, or the whole body under about 4 studs
  tall. The roll's tuck has that space to itself.

### 4.7 Study material on file: the owner's toolbox rolls (principles only, never copied)
`study/toolbox_anims/anims.json.gz`, listed in the vault note `08 Animation/03 Authoring/Toolbox Animations Study - 254
Clips From the Owner's Inventory.md` ("Dashes, rolls, runs and flips"). Measured with `gold/tools/r6_clips.py`:
- **frontroll** (9924289462): 34 frames, Action4. A full 385-degree forward roll over 30 frames. The turn speeds up:
  5 degrees a frame (f0-8), 10 (f8-12), 14 (f12-16), 16 (f16-20), **21 (f20-24)**, 17 (f24-30). The torso drops from
  3.0 to 2.04 by f8 and to **1.35** at f20-24 (sunk 1.65). Upside down (pitch past 90) for about 11 frames (f13-23).
  The body is only **2.8-3.5 studs tall** at its smallest. It ends crouched (pitch 25, torso 1.6). Flaw: parts go up
  to 0.96 stud under the floor.
- **Backroll** (9924280977): 26 frames, Action4. It starts from frontroll's end crouch (pitch 25, torso 1.73) and
  turns 315 degrees backwards: 7.5 degrees a frame (f0-6), 12.5 (f6-14), 17.5 (f14-18), **25 (f18-22)**. Torso
  1.6-1.95, head centre down to 0.45 (f17), body 3.1-4.9 tall. Flaw: parts up to 0.7 under the floor.
- **roll?** (9885943271): 42 frames, a flip about the waist with the torso held at 3.0 (like the old TrkT); it reads
  as a flip, not a roll.

The fastest turn in any of them is 25 degrees a frame. The plan's half roll (about 180 degrees over frames 5-13, about
20 a frame) sits inside that range. A full 360 in the 9-frame tuck (40 a frame) would be 60 % faster than the fastest
toolbox roll. The two that read as rolls drop the torso 1.1-1.65 studs; the one that stays at 3.0 reads as a flip.

## 5. What a second (backward) clip touches in the code

These are facts about where the code would have to change, not a design. The plan's "Needs from the project" line
("`runT` would stop turning the body to face the run for this one move") covers only part of it.

1. **Choosing the clip at the press.** The clip starts at frame 0, but the direction is only read at frame 3. Reading
   the keys (or their absence) at the press and keeping that direction for the run is needed, or the choice and the
   run can disagree.
2. **The flight's facing.** `MovementController`'s flight writes `lookAt(along)` every step. The backward roll needs a
   flight option to face `-along` (the air punch's `lunge.face` is the only precedent).
3. **The facing after the run.** The flight's end hands the body `Momentum.moving(state, along, 10)`, and
   `Momentum.facing` is the heading, so the normal step would spin the body round the moment the run ends. Keeping
   the enemy-facing means ending with the old heading (and the 10 studs/s backward exit either dropped or carried some
   other way, e.g. as a knock-like velocity), or adding a face override that lasts into the coast.
4. **HitSkid** (3.5) fires on any fast backward slide within 1 s of a hit, above the roll's priority. It must be kept
   off while a Q clip plays.
5. **Other screens.** `SpecialStarted` carries only the facing (the client sends no aim). To show the backward clip
   on other screens, the client must send the roll direction (or a flag) as the aim. The server passes aim3 on
   already.
6. **The new clip's name and wiring**: a new `side` (for example "KitTBack" -> `prefix .. "TBack"`) in `KIT_SWINGS`,
   `SWING_ARMS`/`CLIP_ARMS`, `SWING_CLIPS` (the fallback for kits without it); `FREE_AFTER` (registered today only for
   `prefix .. "T"`); a placeholder entry in `AnimClipsKitStyles` (`ClipBuild.build` only loads names that exist in the
   kit styles module, which is generated by `design/kits/pose_kit_styles.luau`; `BlenderMoves` replaces by name); a
   `BlenderMoves` `MOVES` entry; an `AnimAssetIds` id after upload (a live game plays only uploaded clips).
7. **The Jet Dash route** for both clips: keyed by a script on `animations/hand/r6_rig.blend` (like
   `animations/hand/jet_dash_blender.py`: action properties `ht_start`, `ht_end`, `ht_strike_frame`,
   `ht_free_frame`, `ht_loop`, `ht_priority`), baked to `animations/hand/out/<name>.json` (entry id "new"), written into
   `KitMoves/BlenderMoves.luau` by `animations/hand/blender_moves.py` (its `MOVES` dict holds each clip's strike and
   free), always `whole = true`, Action2. `tests/QClip.spec.luau` checks that no `BlenderMoves` name is also in another
   KitMoves module (`TrkT` is not in `TricksterMoves`, so that is clear). The plan's section 0 names
   `animations/export_hand_clips.py` as the exporter; the Jet Dash did not use it.

## 6. Where plan section 5 (and the lines it leans on) disagrees with the code

1. **"the old `TrkT`, a backflip ... the head goes back and up"** (section 5; also section 0). Measured: a forward
   somersault in the body's frame, head forward and down first, done at standing height with the torso fixed at 3.0
   and nothing touching the floor for frames 8-20. Its strike is frame 4, not 3.
2. **"It ends nearly stopped, in the ready stance"** and **"Arrival ... to frame 16 ... the flight ends at frame 16
   (plus its 3 extra frames at 10 studs a second): the body is all but stopped."** The run ends by distance about
   frame 14 at 60 fps. The 0.27 s limit (frame 19) is not what ends it. The body then keeps 10 studs/s and coasts for
   about 15 frames and 1.3 studs with no key, under 1.5 studs/s only from about frame 27. With a key it runs off.
3. **`free` at frame 13.** It fits the stepped run (which ends about 14). It does not fit `QClip.travelEnd`, the formula
   the Jet Dash's spec uses: (0.05 + 0.22 + 0.05) x 60 = 19.2. A spec copied from the Jet Dash's (free within -1 to +8
   frames of `travelEnd`) would demand free 18-27. The Roll needs its own spec rule (for instance from a stepped run),
   or `travelEnd` is wrong for front-loaded shapes.
4. **"Recovery, 9 frames, frames 16 to 25."** The endlag does end at frame 25.2. But the clip's last 5.4 frames are a
   crossfade (`SwingEndFade` 0.09 s). With no key the body is still at about 2.7 studs/s at frame 25, so during that
   fade the Guard (the boxer's guard, not `TrkStance`) and LiveLegs' walking legs show. The stance only takes weight
   below 1.5 studs/s (about frame 27).
5. **"It dodges every hit from 0.085 s after the press ... frames 5 to 14 of the clip"** and the acceptance check "the
   body is tucked and low for the whole dodge window ... so what the player sees and what the server decides agree".
   The window is timed from the server's receipt of the press, so on the roller's screen it sits about one-way-latency
   later (3 frames at 50 ms). Strictly, frame 5 is just before it opens and frame 14 is its last frame.
6. **"This is also the beat where the firecrackers are left behind, so the hands leave the take-off point
   visibly."** The firecracker effect is laid on the floor under the root at the press (frame 0), not at the hands. The
   pops come at frames 30, 35 and 40, after the clip's recovery.
7. **"Needs from the project: the `free` marker and the early-end jump for a clipped run"** (also section 6, "A run
   cut short by a wall (`clip()`) ... ends early. The clip must jump to its arrival"). A wall-shortened roll ends
   "arrived", and `QClip` keeps playing the travel for a run that arrives early. The jump only happens for "blocked".
   A roll with under 1 stud of room never runs, but its clip still plays.
8. **"runT would stop turning the body to face the run for this one move ... a small code change"** (needs, and
   question 1). The turn is in `MovementController`'s flight and, after the run, in the normal step through
   `Momentum.facing`. HitSkid and other screens' clip choice are also involved (section 5 above).
9. **"chosen by whether a key is held"**. The keys are camera-relative and read at frame 3. S held gives a FORWARD roll
   toward the camera with a 180-degree turn at the set-off. A/D give a 90-degree turn during the dive. The forward
   clip's first flight frames therefore include the body turning (speed of the turn not measured).
10. **"In the air. A roll in mid-air is a tucked somersault."** The air run is flat (height held, about 0.3 stud of sag)
    and the body falls only after it. Within 2.5 s of being hit, AirTumble (Action4) replaces any roll clip in the air.
11. **"nothing on the Roll"** for the camera (plan intro). True of `FovPerSpeed`, but the general speed view still
    widens about 7 degrees at the roll's speed (worked on paper, not measured).
12. **Section 0, "The clips reach the game through ... `animations/export_hand_clips.py`"**. The Jet Dash went through
    `animations/hand/blender_moves.py` -> `KitMoves/BlenderMoves.luau`.
13. **"slightly leaning back (-2)"** (section 0). Measured pitch is -0.5 to -1.2 (lean 0.8-2.0 including the side
    tilt). A detail only.

Things the plan has right, checked: startup 0.05 s = strike on frame 3 (PlaySwing plays the lead-in at `min(strike /
0.05, 1)`, so a later strike sets off late and an earlier one slows the lead-in); 135 to 10 over 0.22 s, 15.95 studs;
half the distance in 4 frames after the set-off and 70 % in 6-7; the speeds 97 / 69 / 40 at frames 7 / 10 / 13; the
recovery ending at frame 25; `KIT_SWINGS` reserving `TrkT`; the body facing its run today; `TrkT` not in `STEPPING`.

## 7. Numbers the builder needs (60 fps, frame 0 = the press)

- **Clip frame 0** = `TrkStance` frame 0 exactly (values in 4.1). The fade-in covers frames 0-2.
- **strike = 3** (`Startup` 0.05). The body is first moved on frame 3 (or 4).
- **Root travel from the take-off, studs at the start of each frame**: f3 0, f4 2.25, f5 4.34, f6 6.28, f7 8.05, f8
  9.67, f9 11.13, f10 12.44, f11 13.58, f12 14.57, f13 15.40, f14 15.95; then, no key: f16 16.27, f19 16.67, f22
  16.97, f25 17.17, f29 17.28 (stopped).
- **Root speed**: f3 135, f4 125.5, f5 116, f6 107, f7 97, f8 88, f9 78, f10 69, f11 59, f12 50, f13 33 (clamped),
  f14 10, then minus 0.67 a frame to 0 at f29 (no key); in the air the coast loses 0.17 a frame instead.
- **Run ends ("arrived")**: about f14 (f15 if the set-off slips a frame). The 0.27 s limit = f19.2 (never reached at
  60 fps).
- **Server dodge**: frames 5.1-14.1 from the server's receipt (on the roller's screen about +3 frames at 50 ms).
- **Endlag**: busy to f25.2 (M1, R, another Q all wait for it; movement does not). The client's own "casting" mark
  clears at f19.2.
- **Speed thresholds under the clip**: Sprint full above 22 (until about f12), off below 6 (about f21); Guard and
  LiveLegs whenever faster than 1.5 with no clip playing (until about f27 with no key); stance below 1.5; FREE_AFTER
  hand-off to the run above 18 after `free`.
- **Clip end**: the last 0.09 s (5.4 frames) are a crossfade. A clip that should hold the stance until the body has
  stopped must run past about frame 27 + 5 (no key held).
- **Firecracker pops**: f30, f35, f40 (the last one throws). Laid sparks and the "dash" sound at f0.
- **Stance landmarks**: lead = LEFT (left foot +0.85, left hand at height 2.11, 2.42 forward); chest yaw +54; torso
  2.92, hips 1.92, head 4.42.
- **Lowest the game's other clips go**: torso centre 2.14 (TrkDash), 2.45 (InfT), 2.78 (Sprint). Toolbox rolls:
  1.35-1.95.
- **Turn rates**: old TrkT up to 19 degrees a frame with keys 96-115 degrees apart; toolbox rolls up to 21-25 a frame;
  the plan's guide limit is about 120 degrees between keys.

## 8. Open points these facts raise (for the plan, not decided here)

- Should the roll keep handing the body 10 studs/s at its end (a 15-frame, 1.3-stud coast that the clip's recovery
  must cover, and backwards for the backward roll), or end at 0 so "ends nearly stopped" is literally true? This is a
  config or code change; the plan should say which and size the recovery to match.
- Where `free` sits, and the spec rule that ties it to the run (6.3).
- Whether a wall-shortened roll should jump to `free` (6.7). That is a `QClip`/`runT` change, small and testable.
- Whether S held should give the forward clip toward the camera (today's rule) or count as "backward".
- What other screens show for a backward roll until the aim is sent (6.8, 5.5).
- Whether the dodge window should be timed on the roller's screen (latency) or left as it is.

## 9. What I could not check

- Anything in Studio: the real arrival frame with Humanoid physics, the one-frame jitter of `task.delay`, how fast the
  AlignOrientation turns the body 90 or 180 degrees, the camera's actual widening, and how the keyed legs look at 135
  studs/s. All frame numbers above come from the code and an ideal 60 fps step.
- Whether the uploaded `TrkT` animation (128217165397783) matches the keyed table exactly. The table is what Studio
  plays when not slim; a live game plays the upload.
- Any Roblox game footage of rolls (Deepwoken, Type Soul, battlegrounds). The reference library
  (`63 VFX Creation/VFX Reference Library.md`) holds no roll, as the plan says.

## 10. Vault notes used

- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, last section (the Jet Dash's
  "leaning slide": measure the Sprint and dash clips first, put the strongest pose at the push).
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash" (an early push past the travel pose, then a
  settle that overshoots upright by about 18 %, reads as momentum rather than a slide).
- `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's Inventory.md`, "Dashes, rolls, runs
  and flips" (the three roll clips measured in 4.7).
- No Session Review in `56 Field Notes` covers rolls or Q mobility clips (checked by file name).
