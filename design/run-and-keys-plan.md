# Plain running, Shift dash and new skill keys: a plan (2026-12-06, for the owner's review)

The owner, 2026-12-06: "i also want to remove the gear shift thing, i jusst want a regular speed gained from holding W,
and pressing shift will sorta boost your speed temporarily, basically just the Q dash. and then we will move the T move
to Q and the R move to E".

How I read it, in three parts:

1. **Running.** Holding W (or any movement key) builds up to one ordinary running speed and holds it there. No meter
   to fill and nothing to hold besides the movement key.
2. **Shift is the dash.** Everything Q does today moves to Shift, its combinations included. The "temporary boost" is
   the dash's burst plus the speed it leaves you with, which fades back down to running speed.
3. **The kit skills move.** The mobility skill (T today) goes to Q, and the special attack (R today) goes to E.

Nothing here is built. Every number is a starting value, checked against the code on 2026-12-06 (`Core/VelocityMeter`,
`Controllers/MovementController`, `Controllers/MoveController`, `Controllers/AbilityController`,
`Controllers/LockOnController`, `Config/CombatConfig`).

## 1. Running: one speed from holding W

### What it is today

The "gear shift" is the velocity meter (`Core/VelocityMeter`, `CombatConfig.Meter`). Holding Shift fills a 0 to 100
meter in about 1.8 s. The meter sets your top running speed, from 20 studs/s when empty to 100 when full. Letting go of
Shift drains it at 22 a second, but never below the point that sets 50 studs/s. A fresh body starts at 20 on the
meter, which is a top speed of 36. So in practice you walk at 36 until you have held Shift once. After that you keep
50 without holding anything, and only 50 to 100 needs Shift held down. The movement keys themselves accelerate you
at 45 studs/s each second toward whatever top speed the meter allows (`Movement.Acceleration`). Letting go of every
key coasts you down at 40 a second.

### What it becomes

The meter goes. Holding a movement key accelerates you at the same 45 a second up to one **running speed**. I'd start
at **50 studs/s**, which is the speed the game already keeps without Shift held once you've filled the meter, so it is
what running "normally" feels like today. From standing still you reach it in a little over a second. Letting go
coasts you down exactly as now.

Turning, the body lean and the brake stay on their current rules. They are measured against a top speed of 100
(`Movement.MaxSpeed`), and I'd keep that number as the scale they read. So at 50 you turn as freely as you do at 50
today, and only the dash's burst gets the heavier turning.

### What it touches

- The meter's settings, its fill and drain step every frame in `MovementController`, and the `gear`/`meter` values
  on the HUD state all go. Every place that asks "what top speed does the meter allow" asks for the running speed
  instead: the traction on landing, the dash's exit speed, the knock and slide caps.
- **The speed bar on the interim HUD** (bottom centre) draws the meter: a fill, a notch at the 50 floor and a tick for
  your real speed. It belongs to the interim-controls work another session rebuilt today. I'd change only what it reads:
  the bar shows your real speed against 100, with the notch at the running speed, so a dash's burst is visible as the
  tick jumping past the notch and sliding back. (Question 4.)
- **Shift-held numbers in the balance rules.** The running punch needs 60 studs/s or more (`Punch.MomentumSpeed`).
  At a running speed of 50, **you can only throw a running punch out of a dash**, while the boost lasts. I think that
  is good: the dash becomes the way into the running punch, and it costs the dash cooldown. But it changes how the
  running punch is used, so it's question 2.
- The running jump lifts 50 + 0.5 x your speed. At a steady 50 that is 75 up, and up to 105 right out of a dash.
- A running jump's slam strength is your speed over 100, so 0.5 at running speed. The standing jump counts 0.8. That
  makes a standing jump the stronger slam setup, which is odd. I'd measure the running jump against the dash's top
  instead, or give it its own floor of 0.8 as well. My pick: the takeoff strength becomes the larger of the two, so a
  running jump is never weaker than a standing one.

## 2. Shift: the dash, and the boost it leaves you with

### What it is today

Q at rest is the standing dash (50 studs in 0.2 s since this morning). Q while moving is the running burst: a
push at 70 + 0.9 x your speed (so 115 from a 50 run) for 0.22 s along your travel. After it you keep 30 % of
that push as running speed (`Dash.ExitSpeedShare`), **but never more than the meter allows**, so today the burst
ends and you are back at your normal speed at once. The cooldown is 1.8 s and the endlag 0.25 s.

Q also joins the combined moves: M1 then Q is the dash punch, Q then M1 the delayed strike, Q with Space the aimed
propulsion.

### What it becomes

**Left Shift does exactly what Q does today,** combinations included: M1 then Shift is the dash punch, Shift then M1
the delayed strike, Shift with Space the propulsion. Inside the code the key keeps its internal name, so the combo
rules, the server's hold timing and the feel recorder don't change. Only the keyboard key that feeds it changes. The
gamepad keeps X.

**The boost.** The burst no longer stops at your running speed. It leaves you running at the share of its push it
already keeps (30 % of the burst, which is about 35 from a 115 burst), or your own speed, whichever is more, **plus a
lift**: I'd start the exit at 1.5 times the running speed, **75 studs/s**. From there you ease back down to 50 at the
existing overspeed coast of 25 a second, which takes about a second. While it lasts:

- the running punch is available (75 is over the 60 line);
- a running jump goes higher (88 up) and further;
- the camera widens with the speed as it does today (from 35 studs/s up), so the boost reads on screen without a new
  effect.

Holding W during the coast keeps you at the top of it for no longer: the boost always fades. Holding against your
travel brakes it off at once, as today.

The standing dash (Shift at rest) is unchanged from this morning: 50 studs in 0.2 s, leaving you at the same 75.

Shift is free today. The game's shift lock is on Left Ctrl, and Roblox's own Shift lock is switched off
(`ShiftLockController`). Right Shift would do the same as Left Shift.

### Unsure

Whether a 1.8 s cooldown is right when the dash is also your only way above running speed. If you find yourself
waiting on it all the time, the cooldown is the number to look at, not the boost.

## 3. The kit skills: T to Q, R to E

### What it is today

Each kit has a mobility skill on T (gamepad B) and a special attack on R (gamepad L2), bound in `AbilityController`.
R is held to wind up and let go to throw. The interim HUD draws their keys as "T" and "R" (`HudTheme`, the skill
slots in `InterimHudController`). Q is the dash, and E is a Studio-only key for the lock-on camera (in a real game
it's Alt, but Alt in Studio opens Studio's menu bar, so `LockOnController` also listens to E in Studio).

### What it becomes

- The mobility skill goes on **Q**. The special attack goes on **E**, still held to wind up and let go to throw.
  Gamepad buttons stay as they are (B and L2).
- T and R do nothing afterwards.
- The HUD's key labels change to Q and E.
- **E stops being the Studio lock-on key,** since it would fire your special. I'd move that Studio-only key to
  **V**, which nothing uses. That only matters when testing in Studio; in a real game the lock-on stays on Alt.

## What stays

The dash's cooldown, endlag and burst numbers; the string rest; every combo and its order; F for the block; Space for
the jump; G for the ultimate; Left Ctrl for shift lock; the no-charge rules from this morning.

## Studio time

All of it is code and specs first, with no Studio. Then one short visit in a rebuilt test place: hold W (the speed
settles at 50 and stays), press Shift while running (the burst, then 75 easing to 50 in about a second), M1 during
the boost (a running punch), Shift at rest, the three combos with Shift, Q and E for a kit's skills, and V for the
lock-on in Studio. Server traces and the movement readout are the proof. The window will be in the background, so
speeds measured there only prove the wiring, not the feel.

## How to judge it (your acceptance check)

- Hold W: you speed up to one running speed and stay there, with nothing else to hold.
- Tap Shift while running: a burst, then you're noticeably faster for about a second, then back to normal.
- Shift at rest: the standing dash.
- M1 then Shift, Shift then M1, and Shift with Space give the dash punch, the delayed strike and the propulsion.
- Q fires your kit's mobility skill. E held and let go fires its special attack.
- T and R do nothing.

## Questions for you

1. Running speed: 50 studs/s (what the game keeps today once Shift has been held once), or another number?
2. At 50, a running punch only comes out of a dash's boost (it needs 60). Keep that, or lower the running punch's line
   so plain running throws it too?
3. The boost after a dash: starts at 75 and fades to 50 in about a second. More, less, longer?
4. The interim speed bar: show real speed with a notch at the running speed (my pick), or remove it now that there's
   no meter?
5. E is the Studio-only lock-on key today. Fine to move it to V?

## The owner's answers (2026-12-06)

"Yes, build it" (every pick above taken as proposed), then, while it was being built: "plain running will have the
running punch". That answer replaces question 2's pick: the running punch's line goes down so plain running throws it.

## Built (2026-12-06)

- **Running:** `Movement.RunSpeed` 50. Holding a movement key builds up to it at the same 45 a second. The meter's step,
  its Shift and gamepad L3 reading and the HUD's `gear`/`meter` values are gone from `MovementController`. Landing
  traction, the dash punch's exit and the readout read `RunSpeed`. `CombatConfig.Meter` and `Core/VelocityMeter` stay
  in the files, unused, with their specs.
- **Running punch:** `Punch.MomentumSpeed` 60 -> 45, so plain running throws it. A landed one keeps 55 % of the
  puncher's speed, at most 41 from a boost of 75, under the line: it still can't chain into itself.
- **Shift is the dash** (Left and Right Shift; gamepad X as before). It keeps the internal key name "Q", so every combo
  is unchanged with Shift in Q's place: M1 then Shift is the dash punch, Shift then M1 the delayed strike, Shift with
  Space the propulsion.
- **The boost:** `Moves.dashExit`: a dash leaves you at the most of your own speed, 30 % of its push, and
  `Dash.BoostExit` 1.5 x running speed (75), never past 100. Momentum's overspeed coast (25 a second) takes it back to
  50 in about a second.
- **Running jump strength:** never weaker than a standing jump's 0.8 (`Moves.takeoffStrength`).
- **Skills:** mobility on Q, special attack on E (gamepad B and L2 unchanged). T and R do nothing.
- **Lock-on in Studio:** Z, not E. (V, the plan's pick, is the Feel tab's swap key.) Alt in a real game, as before.
- **Labels:** the interim HUD's skill slots read Q and E; the old guide (`HudTheme`) reads E, Q, Z and has a Shift line.
- **Speed bar:** the fill and the tick follow your real speed out of 100, the notch sits at the running speed, and the
  fill turns blue while a boost has you past it. The developer readout says `SPEED n   running 50`.
- **Feel tab:** "Running speed" (`Movement.RunSpeed`) and "Boost after a dash" (`Dash.BoostExit`) in the Running group.
- Specs: a new spec for the boost; the running-punch balance rule now says plain running throws it and a landed one
  can't chain; 903 pass. The balance sheet's time-to-speed counts a W run, not a meter.

Not play-tested.
