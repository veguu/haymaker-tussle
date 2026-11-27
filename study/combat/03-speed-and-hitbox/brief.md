# Combat Mastery study piece 3: speed running, boost, speed camera, and a hitbox that lands at speed (brief)

Written 2026-11-23 by the session planning the Haymaker Tussle combat rebuild. You are the session that builds this test piece. Your report becomes Part 3 of the "Combat Mastery" tutorial for Claude.

## How to test in this piece (User rule, read first)
> "the stuff i want to test isnt really how balanced the game is, because its impossible to tell without the full system being made, right now i only wanna see if it functions as intended"
> "focus less on testing fine details ... lets just focus on building the system for now"

So **check function, not balance.** Does each rule do what it says? Check that with Lune specs (each proved on a mutant), one scripted Studio check per feature, and the owner's own try. No preset sweeps, balance tables, combo-rate runs or lag test rounds (the owner's PC runs Studio clients at 12-15 fps). Keep every number on the feel-switch pages so tuning later is a key press.

## Why this piece exists
1. **The owner's movement reference** is the 3D Sonic "boost" games (a YouTube short ranking Unleashed, Generations, Colors, Frontiers and Shadow Generations: chase camera, very fast running, boost aura). Take the **feel** only. No characters, names, art or sounds from those games. The owner picked all four of these (User rule):
   - **much higher speed:** well above today's 50 studs/s, reached quickly;
   - **a boost button:** held, pushes past top speed, shows an aura/trail;
   - **tight steering at speed:** carves responsively while fast, instead of piece 2's car-like wide turns and long coast;
   - **a speed camera:** a low chase camera that pulls back and widens its FOV as speed rises, with speed lines.
2. **The hitbox fails** (User verdict after piece 2): "the hitbox was kinda bad, it was hard to hit people and often would just miss and go right past". At the new speeds it must land reliably.

## Read first
- `study/combat/02-knockback-momentum/report.md` and `study/combat/01-punch-timeline/report.md`. Build on piece 2's code and don't redo it.
- Vault (root `C:\Users\spicy\Downloads\LIH.FOLK.VAULT.V2.FULL\LihFolk Vault V2\LihFolk Vault V2`): `09 Gameplay Systems\Combat Mastery 1 - ...` and `Combat Mastery 2 - ...` (rules, traps, don'ts), `09 Gameplay Systems\Hitboxes and Hit Detection.md`, and from `56 Field Notes`: "Server Melee Checks Run on Stale Positions", "Client Hit Prediction for Melee Feedback", "Layering Camera Feedback on the Default Camera", "Springs That Survive Long Frames - dt Clamps and NaN Guards".

## Decisions already made (don't reopen)
- Pieces 1-2's rules stand:
  - any hit cancels a windup; a thrown punch can't be cancelled; trades at 0.5x the other player's speed;
  - startup 0.16, grace 0.10, cancel lockout 0.2;
  - the server starts the windup at arrival;
  - the upright bumper-car slide, with steering fading in from zero;
  - moderate knockback min(20 + 0.8v, 70) for now, light recoil, gentle stagger, bump "bounce", scripted wall bounce 1.3x;
  - the ControllerManager driver (`GroundOffset` 2).
  - Knockback's numbers will need re-scaling for the new speeds. Make that one config change, not a redesign.
- **Movement is driven by physics** (User rule). No per-frame CFrame or velocity writes for players, and no LinearVelocity, tweens or bezier curves for player movement. A knock is one impulse.
- **Boost and dash (User rule): both.** The **held boost goes on Left Shift.** That's the key the old game reserved for "nitro"; Left Ctrl is shift lock there. Gamepad: pick an unused button and say which. Boost pushes past top speed while a meter lasts. The **Q dash** (a sudden blitz on a cooldown) and the **arc jump** are piece 4. Not here.
- Space is the jump in the real game. Leave it unbound here.
- Looks (aura, speed lines) are placeholders until the FX piece. If the owner is asked about a look, show a Studio capture, never words.

## Where you work (safety)
Same as piece 2:
- Scratch place `study/combat/CombatStudy.rbxl`. New Rojo project `study/combat/03-speed-and-hitbox/default.project.json` on port **34880**; stop piece 2's serve first with the owner's OK. Copy piece 2's `src`/`specs`/config in, and leave the older folders as they are.
- **Never** connect to, edit or save the live place 136102156542862. With Studio MCP, act only on the scratch instance by its id, and check the id again after any reopen.
- Check the build stamp in Edit, **then** start Play, as separate steps.
- Don't touch `src/`, `tests/` or `design/`. Commit nothing and push nothing.
- Run `C:\Users\spicy\.rokit\bin\lune.exe` directly, and run Selene and StyLua from the repo root.

## What to build
1. **Speed running.** Rework piece 2's `Momentum` (keep its structure and the frame-rate-independent specs): a much higher top speed, a quick ramp-up, tight carving at speed with little speed lost in turns, and a short stop when you let go (no long coast). Put options on a page. The arena is a radius-70 disc, which will feel small, so give it a bigger arena option and check that running stays readable.
2. **Held boost on Left Shift.** It pushes past top speed while a meter lasts and the meter refills. It shows a placeholder aura or trail visible to every client, and the meter goes on the HUD. The server owns the meter: it validates boost start and stop and rejects boosting on an empty meter, so a client can't boost for free.
3. **Speed camera.** A low chase camera that pulls back and widens its FOV with speed (more while boosting), with speed lines. Layer it on the default camera the way the vault's Field Note says (after the camera step, replace rather than add, dt clamps). Shift lock and lock-on aren't in the study, so don't build them.
4. **A hitbox that lands at speed.** First **find out why punches "miss and go right past"**. Log what the server's sweep saw on misses the owner thought should hit, then fix it. Likely causes to confirm or rule out:
   - the server sees a client-moved attacker about one-way lag behind (no attacker lead);
   - the target isn't rewound to what the attacker saw;
   - the 0.05 s active window covers only a few studs at speed;
   - the box is too small or too far forward for the closing speeds.

   Fix it with the vault's approach: lead the attacker and rewind the target within a cap, sweep the whole active window, and maybe size the box with speed. Keep the server authoritative.

   Show the box: the V key draws the real volume the server tested, at the moment it tested it, including misses.
5. **Make knockback and the slide work at the new speeds.** Re-scale the speed share so a top-speed punch still knocks "moderately", and check that the slide hand-back still joins the faster run without a seam.

## What to check (function only)
- Specs prove each rule on a mutant: running (top speed, ramp, carving, stop), the boost meter (drain, refill, empty refusal), the camera (FOV and distance follow speed, no NaN on a long frame), and the hitbox (lead and rewind caps, the sweep finds a fast crossing, no hits from outside the capped rewind).
- One scripted Studio check per feature: a bot running at top speed past a target, a boosting bot, a punch thrown at full speed into a crossing bot (it must land), and a punch that should miss (it must miss).
- **The owner's try:** can they hit people at speed, and does running feel like the reference? Write their words down word for word.

## The owner's way of working (follow it)
Ask one question at a time with the question dialog. Build, then stop for the owner to try it in Studio. Give them options on number keys, not words. Write verdicts word for word. Record any decision the owner changes from this brief.

## Report (the deliverable)
Write `study/combat/03-speed-and-hitbox/report.md`, shorter than piece 2's:
- **Pipeline:** module layout, frame order, final config.
- **Taste:** the owner's words.
- **What was checked and how:** the specs as they ran with their mutants, and the Studio check outputs.
- **Why the hitbox missed:** the evidence and the fix.
- **Traps hit.**
- **Don'ts.**
- **Open gaps.**

Then tell the owner it's ready to paste back to the planning session.
