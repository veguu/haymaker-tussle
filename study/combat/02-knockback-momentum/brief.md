# Combat Mastery study piece 2: running, knockback and momentum (brief)

Written 2026-11-23 by the session planning the Haymaker Tussle combat rebuild. You are the session that builds this test piece. Your report becomes Part 2 of the "Combat Mastery" tutorial for Claude. After that, the real combat is rebuilt from scratch on what we learn.

## Why this piece exists
The game is a fast, bouncy "bumper-car brawler": players run around an arena and punch each other off the map. Movement and hits should feel springy, weighty and easy to read, and still leave room to chase and chain hits. Knockback comes from how fast the puncher is running, so this piece studies the running and the knockback together.

## Read first
- `study/combat/01-punch-timeline/report.md`: piece 1's full report. Build on its code. Don't redo it.
- Vault `09 Gameplay Systems\Combat Mastery 1 - Haymaker Punch Timeline, Trades and Cancels.md`: Part 1 of the tutorial, with the rules, numbers, traps and don'ts. Vault root: `C:\Users\spicy\Downloads\LIH.FOLK.VAULT.V2.FULL\LihFolk Vault V2\LihFolk Vault V2`.
- In the vault, only these: `47 Game Feel and Juice` (grep it for knockback, momentum and hit feel; read one or two matching notes), `25 Physics and Vehicles` (grep for network ownership and character physics), and `56 Field Notes\Writing Tutorials for Claude - Target Its Gaps, Not Basics.md`.
- The old game, for its lessons only (don't copy its structure): `Movement`, `Knockback` and `Stagger` in `src/shared/Config/GameConfig.luau`, `src/shared/Core/Momentum.luau`, and `src/server/Services/StaggerService.luau`.

## Decisions already made (don't reopen)
- From piece 1 (User rules): any hit during the windup cancels it; a punch being thrown can't be cancelled; simultaneous punches **trade**, with a near-tie grace. Startup **0.16 s** and grace **0.10 s** for now. The server starts the windup at arrival, never back-dated, and the windup seen at high ping is accepted.
- **New (User rule): a cancelled windup leaves a short punch lockout** of about the miss recovery (0.2 s), so the faster hit wins the exchange. Slide steering still works during it. Build it into the timeline with specs.
- Knockback is an **upright bumper-car slide**: no ragdoll, no hop, no sinking. Distance comes mostly from the puncher's speed. The hit player can't walk but can steer a little with A/D, screen-relative and latched per slide. Steering 60 is the starting value.
- **Trade:** each player is launched by the *other* player's speed at **0.5x** the speed scaling.
- **Movement is driven by physics.** The owner finds physics far more reliable for movement. Don't write the root's CFrame or velocity every frame to move players, and don't use LinearVelocity, tweens or bezier curves for player movement. Those get their own study later as general combat tools.
- The Q dash and the arc jump are pieces 4 and 5. Not here.

## Where you work (safety)
- Same scratch place `study/combat/CombatStudy.rbxl`. Use a new Rojo project `study/combat/02-knockback-momentum/default.project.json` on **port 34880**. Copy piece 1's `src`, `specs` and config into the new folder, and leave `01-punch-timeline` as it is.
- **Never** connect to, edit or save the live place 136102156542862. With Studio MCP, act only on the instance whose name is the scratch file. Check the build stamp, then start Play, as separate steps.
- Don't edit `src/`, `tests/` or `design/` in the repo. Commit nothing and push nothing.
- Run Lune as `C:\Users\spicy\.rokit\bin\lune.exe`, and run Selene and StyLua from the repo root.

## What to build
1. **Car-like running (User rule: a new build, driven by physics).** Ramp-up acceleration, a top speed, coasting when you let go, braking or reversing, and a turn rate that drops at speed. Try at least two physics approaches and report the trade-offs: the Humanoid driven by `Move` with a ramped `WalkSpeed`, and a force-based approach (for example `VectorForce` or `ControllerManager`). Check network ownership, how it feels at ping, and that knockback and steering can take over cleanly and hand control back. Put presets on number keys covering acceleration, top speed and turn rate. The old game's values are a starting point only: acceleration 42, top speed 50, turn 720°/s slow and 540°/s fast.
2. **Knockback from the puncher's speed** (piece 1's placeholder becomes real): launch = base + server-measured speed x scale, with a cap. Presets for base, scale, cap, slide friction and steering. The aim is the prompt's "moderate": a fast punch must not send the target too far to keep the combo going.
3. **The puncher's recoil and momentum.** A small push backward on a hit, then the puncher's momentum is damped and recovers smoothly over about **1 s**. Presets for the recoil size, the damping amount and the recovery curve.
4. **Combo keep-up.** Can a player who just landed a hit run the target down and land the next punch? Measure the time and distance from hit to next possible contact, and the chain length against a bot that steers away. Running only, no dash.
5. **Stagger (User rule: studied here).** A meter that rises with hits taken and multiplies knockback, recovering over time. Presets: **off**, **gentle**, and **old** (7.2 per hit, max 100, up to 6x, recovers 10/s after 3 s). Show the meter on the HUD.
6. **Bumper-car collisions.** A sliding player hitting another player (both slide and bounce, by how much?) and a sliding player hitting a wall (bounce or stop?). Presets for each. Piece 1 built a pad with elasticity 0.5 but never tested it.
7. **The arena edge and ring-outs.** A raised arena with open edges and a kill floor that respawns. Record how many hits from which speeds ring someone out from the middle, and from near the edge, for each stagger preset.
8. **The sparring bot runs** with the same running model and steering, so it can be chased and can chase you.
9. **Keep piece 1's debug visuals** (slide trail on T, HUD) and add a speed readout and a ghost of the puncher's speed at the moment of the hit.

## What to measure
- Running: time to top speed, stopping distance from top speed, and turn radius at three speeds, for each preset. Also how running looks from the other client at 0, 100 and 200 ms, so watch for rubber-banding.
- Knockback: a table of puncher speed against slide distance and time to control, per preset, including trades.
- Recoil: the puncher's speed curve from hit to recovery.
- Combos: the share of hits where the next punch can land, and the average chain length against a fleeing bot, per preset.
- Stagger: hits to ring-out from the middle and from the edge, per preset.
- Collisions: post-bounce speeds for slider vs player and slider vs wall.
- Re-judge startup 0.16 and grace 0.10 with **two clients** at 100 and 200 ms (User rule: "re-check later"). Ask the owner whether trades still feel right.
- Server cost per frame, and remote bytes per hit, as in piece 1.

## The owner's way of working (follow it)
- Ask the owner one question at a time, using the question dialog. After building, stop for them to try it in Studio, because Studio decides the feel. Give them presets on number keys to compare rather than word options.
- For any look, show pictures or Studio captures, never word options.
- Write the owner's verdicts down **word for word**.
- Prove every Lune spec on broken code (a mutant) before trusting it.

## Report (the deliverable)
Write `study/combat/02-knockback-momentum/report.md` with the same sections as piece 1: Pipeline (module layout, the order across client and server, final config), Taste (the owner's picks in their words), Measured (tables, raw data in `data/`), Self-checks (specs and Studio check scripts as they ran, with output), Traps hit, Don'ts for the rebuild, Open gaps. State plainly any decision the owner changed from this brief.

When the report is done, tell the owner it's ready to paste back to the planning session.
