# Combat Mastery study piece 1: the punch timeline (brief)

Written 2026-11-23 by the session planning the Haymaker Tussle combat rebuild. You are the session that builds this test piece. Your report becomes Part 1 of a "Combat Mastery" tutorial for Claude. After that, the real combat is rebuilt from scratch on what we learn.

## Why this piece exists
The owner wants a fast, bouncy "bumper-car brawler": players run around an arena and punch each other off the map. Hits should feel springy, weighty and easy to read, with room for combos. Every later mechanic hangs off the punch's phases: trades, cancels, combos, block and guard break. So this piece pins those phases down in isolation, under real network conditions, before any real code is written.

## Decisions already made (don't reopen)
- The combat is being rebuilt from scratch, and every system is ported later. This piece is a **separate study**. It does not touch the game.
- **Two punches that meet trade.** Both land, and each player is knocked back by the *other* player's horizontal travel speed at **half** the normal speed scaling. The old Clash tap-battle is gone. Don't build or copy it.
- **A punch is cancelled only by a non-punch hit during its startup.** A punch never cancels another punch. That case is a trade, or one simply lands first.
- Space stays the jump (out of scope here).
- Player movement (running, the dash and the jump) is driven by physics. LinearVelocity, bezier curves and tweening are studied later as general combat tools, not as the way to move players. Don't use them to move players in this piece.

## Where you work (safety)
- Build in a **new blank scratch place** saved as a local file `study/combat/CombatStudy.rbxl`, with its own Rojo project `study/combat/01-punch-timeline/default.project.json` served on **port 34880**. Never port 34872.
- **Never** connect to, edit or save the live game place 136102156542862 (a teammate's Rojo also syncs it). With Studio MCP, call `list_roblox_studios` and act only on the instance whose name is the scratch file.
- Don't edit anything under `src/`, `tests/`, `design/` or the root project. Read them only as reference.
- Commit nothing and push nothing. The owner decides.
- Toolchain: Rojo 7.4.1, Lune 0.8.9, Selene and StyLua from `rokit.toml`/`aftman.toml`. This PC has no system Python or Node.

## Read first (only these)
Vault root: `C:\Users\spicy\Downloads\LIH.FOLK.VAULT.V2.FULL\LihFolk Vault V2\LihFolk Vault V2`
- `09 Gameplay Systems\Combat Systems Architecture.md`, `09 Gameplay Systems\Hitboxes and Hit Detection.md`
- In `56 Field Notes`: "Server Melee Checks Run on Stale Positions", "Client Hit Prediction for Melee Feedback", "Client Prediction and Reconciliation for Combat", "Hold-to-Attack Input That Never Sticks", "Playtesting Through Studio MCP - Sync, Input and Test Artifacts", "Writing Tutorials for Claude - Target Its Gaps, Not Basics" (this one shows how your report will be used).
- The old game, for its lessons only. Don't copy its structure: `src/shared/Core/Combat.luau`, `src/server/Services/CombatService.luau`, `src/shared/Core/Endlag.luau`, and `Punch`/`Endlag`/`Clash` in `src/shared/Config/GameConfig.luau`. The old numbers are a starting point: Windup 0.16 s, Active 0.05 s, endlag 0.1 s on a hit and 0.2 s on a miss, input buffer 0.1 s, old clash window 0.05 s.

## What to build
1. **A pure timeline module** (no Instances) with Lune specs. Phases are `idle -> startup -> active -> recovery(hit|miss) -> idle`. It covers the input buffer, cancel-on-non-punch-hit during startup only, punch-vs-punch never cancelling, and trade detection. Every number comes from one config table: startup, active, hit and miss recovery, buffer, trade window, hitbox size and offset, and the trade knockback share (0.5).
2. **A server-authoritative punch** in the scratch place. The client presses the button, plays the windup at once (prediction) and sends the request. The server checks the cooldown and phase with server timestamps, runs the hitbox in the active window, and decides hit, trade or miss. Then it replicates the result so both clients see the same thing. Rate-limit requests.
3. **The readable startup.** The fist pulls back before the strike. Copy the `JabRight` clip from `src/shared/Config/AnimClipsHand.luau` into the study, or block out a pull-back. Then measure how its keyframes line up with the server phases.
4. **A configurable binding.** Left click by default (R2 on gamepad), rebindable at runtime from a config or settings module.
5. **Test fixtures.** A sparring bot that punches on a fixed rhythm with a settable offset, so trades can be timed. A **non-punch hazard**, such as a shove pad or a thrown block, for the cancel test. Placeholder knockback: base + travel speed x scale. Piece 2 tunes knockback, so keep this simple and label it as a placeholder.
6. **A side-by-side feel switch.** Number keys swap between three startup presets (about 0.12, 0.16 and 0.22 s) and two trade windows, so the owner can choose by feel in Studio.

## What to measure and test (two clients, Studio "Clients and Servers")
- At 0, 100 and 200 ms simulated ping (use the `rbx-network-simulator` Roblox skill): how often near-simultaneous punches **trade** against one landing first, for each trade window. Also whether the defender ever sees a trade it couldn't have reacted to.
- The cancel: a hazard hit during startup cancels; a hazard hit during active or recovery doesn't; a punch hit during startup doesn't cancel (it trades or lands).
- Trade knockback really uses the *other* player's speed at half scaling. Log both speeds and both resulting velocities.
- The buffer: a press during recovery comes out on time and never doubles.
- The delay between the client seeing its own windup and the server's phase start, at each ping.
- Server cost per punch (microprofiler or `os.clock` timings) and remote bytes per punch.

## The owner's way of working (follow it)
- Ask the owner one question at a time. Stop after building for them to try it in Studio. Studio decides the feel.
- For any *look*, show pictures or Studio captures, never word options.
- Write the owner's verdicts down **word for word**.

## Report (the deliverable)
Write `study/combat/01-punch-timeline/report.md` with these sections:
1. **Pipeline:** the module layout, the order things happen in across client and server (a timeline diagram in text), and the config table with the final numbers.
2. **Taste:** the startup and trade window the owner picked, and their words.
3. **Measured:** the tables from the tests above, with ping, window, trade rate and delays.
4. **Self-checks:** the Lune specs and any Studio check scripts you ran, pasted as they ran, with their output.
5. **Traps hit:** every wrong assumption or engine surprise, with symptom, cause and fix.
6. **Don'ts** for the rebuild.
7. **Open gaps:** what this piece didn't settle.

When the report is done, tell the owner it's ready to paste back to the planning session.
