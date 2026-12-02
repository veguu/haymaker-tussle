# Combat Mastery study piece 4: Q dash, arc jump and air kick, with their art (brief)

Written 2026-11-26 by the session planning the Haymaker Tussle combat rebuild. You are the session that builds this test piece. Your report becomes Part 4 of the "Combat Mastery" tutorial for Claude.

## How to work (User rules, read first)
- **Check function, not balance:** "right now i only wanna see if it functions as intended". Use Lune specs (each proved on a mutant), one scripted Studio check per feature, and the owner's try. No balance tables, preset sweeps or lag rounds (the owner's PC runs Studio at 12-15 fps). Keep every number on the feel-switch pages.
- **The art is built in this piece** (owner's pick), and art follows the owner's art rules. Before ANY art, read the vault's `Skill - Designing Game Art From References.md` and this project's memory notes on VFX, SFX and animation (they load with the project). In short:
  - looks come from pictures or the owner's references, never words;
  - VFX layers are added and approved one at a time;
  - animations and models are made in Blender;
  - VFX textures come from the library, otherwise give the owner a detailed texture request (never script-made images);
  - one complete designed sound per event, dry impacts, no gore.
- Ask one question at a time with the question dialog. Build, then stop for the owner to try it in Studio. Write their verdicts down word for word. Record any decision they change from this brief.

## Decisions already made (don't reopen)
- **Pieces 1-3's rules stand.** Read `study/combat/03-speed-and-hitbox/report.md` and the vault's `09 Gameplay Systems\Combat Mastery 1/2/3` notes, and build on piece 3's code. That covers:
  - the punch timeline (startup 0.22, grace 0.10, lockout 0.2, trades);
  - the bumper-car slide with fading steering;
  - run top speed 55 (acceleration 120, curve friction, short stop);
  - the slight speed camera;
  - the hitbox with live lead, rewind and a full-window sweep;
  - the alternating jabs, Idle and Sprint, and the punch VFX.
- **No boost** (the owner removed it).
- **Movement is driven by physics** (User rule). No per-frame CFrame or velocity writes for players, and no LinearVelocity, tweens or bezier curves for player movement. A dash or a jump is an impulse, or a short physics force, on the ControllerManager-driven body.
- **Q dash (User rule: tap only).** A tap fires a sudden, fast forward burst in the **facing** direction, its strength scaled by the current running speed, like an anime speed blitz: fast and sudden, but its direction and timing readable. **4 s cooldown**, with a clear cue when Q is pressed but not ready. No hold-to-charge. Its job is to catch up after a hit and extend a combo. The server validates the cooldown.
- **Space = the arc jump only.** A low, forward arc, like a car briefly leaving the ground, not a straight-up platformer jump. Its distance and height scale with speed. During the fall it builds extra downward velocity. **The dive kick is dropped from the rebuild** (User rule: "i dont want the dive kick, though").
- **Left click in the air = the air kick** (User rule: "Kick, like the old game"), not a punch. **The landing bonus goes on the air kick.** A kick that lands just before touching down gets a noticeable, **capped** knockback bonus based on the landing momentum. On the ground, left click stays the jab.
- **The air kick aims down, with no auto aim** (User rule: "you can still kick downwards towards the direction you are facing/landing, but there wont be auto aim or anything"). The kick goes down and forward along the direction you face or are landing in. There's no target lock, homing, snapping or turning toward the nearest player (the old game's dive kick sought targets; that's gone). Ask the owner one question before building it: does the kick also **drive your body** down along that line (a short downward lunge), or does only the kick's box point down while your jump arc carries on?
- The old game's kick meter and finisher grades aren't part of this piece. They're ported later if wanted.

## Where you work (safety)
- Scratch place: the published "Untitled Experience5" (placeId 112723697126941). New Rojo project `study/combat/04-dash-jump-airkick/default.project.json` on port **34880**; check that nothing else holds the port first. Copy piece 3's `src`/`specs`/config in, and leave the older folders as they are. After a publish, check that Game Settings > Avatar is still R6.
- **Never** connect to, edit or save the live place 136102156542862. With Studio MCP, act only on the study instance, by id.
- Check the build stamp in Edit, **then** start Play, as separate steps.
- The game repo's checkout is on branch `combat-study`. Commit nothing and push nothing; the owner decides. Don't touch `src/`, `tests/` or `design/`.
- Run `C:\Users\spicy\.rokit\bin\lune.exe` directly, and run Selene and StyLua from the repo root.

## What to build (mechanics first, then art)
1. **The Q dash:** the burst, the speed scaling, the cooldown and the not-ready cue, and the server check of the cooldown with a rate limit. Hand control back to running cleanly (piece 2's rule: no seam, no dead stop). Decide and report how the dash meets a wall (the scripted bumper bounce?), a slide (can't dash while knocked?), and a punch (dash-cancel a recovery? your proposal, the owner decides).
2. **The arc jump:** the low forward arc scaled with speed, extra downward velocity during the fall, and landing hand-back into running. Decide whether a knock in the air works (it should: the slide starts on landing, or the body is launched in the air; propose, the owner decides). Cooldown: the old game had 3 s in a round and none in the lobby; put it on a page.
3. **The air kick:** left click while airborne. Use Part 1's timeline (startup, active, recovery, cancels and trades apply) with its own numbers page and a hitbox that uses piece 3's lead, rewind and sweep (the kick's box points forward and down). The landing bonus is capped knockback from the downward speed when the kick lands just before touchdown, as a window plus a cap on a page.
4. **The art, one approved step at a time:**
   - **Animations (Blender):** the air kick, the jump (take-off, air pose, landing), and the dash pose.
   - **VFX:** the prompt asks for the dash as "a quick, linear burst of air with a visible wind trail and particles streaming behind the player". Add jump take-off and landing dust (the approved `FxKit.Tex.SwirlPuff` is the existing dust; see Blender Mastery 3) and an air-kick swing and hit.
   - **SFX:** the dash is "a sharp, sudden air-burst or shockwave sound"; the kick hit is blunt and heavy.
   - The vault's `VFX Reference Library.md` has **no dash, jump or landing motion reference** (it says "dash or landing dust" are missing). Ask the owner for references before building those looks, and add each one they send to the library.
   - Piece 3's lesson: VFX on a fast body is welded to the root, and trails are drawn in root space with an age drift.

## What to check (function only)
- **Specs, each proved on a mutant:**
  - the dash scales with speed, refuses during cooldown, and the server rejects early dashes;
  - the jump scales with speed, the fall gains extra downward velocity, and landing hands back to running;
  - the air kick only works airborne, the landing bonus only applies inside the window, and it's capped;
  - the air kick's direction comes from facing or landing only: a mutant that turns it toward the nearest player must fail a spec;
  - the kick's box sweep finds a fast crossing.
- **One Studio check each:**
  - a dash at rest against a dash at top speed;
  - a dash on cooldown (refused, cue shown);
  - a jump at rest against a jump at top speed;
  - an air kick that lands near touchdown (bonus) against one early in the jump (no bonus);
  - an air kick that should miss.
- **The owner's try:** does each one work as intended and read clearly? Record their words.

## Report (the deliverable)
Write `study/combat/04-dash-jump-airkick/report.md`, short like piece 3's:
- **Pipeline:** modules, frame order, final config.
- **Taste:** the owner's words.
- **What was checked and how:** specs with their mutants, and Studio outputs.
- **The art:** what was made, from which references, and what was rejected.
- **Traps hit.**
- **Don'ts.**
- **Open gaps.**

State plainly any decision the owner changed. Then tell the owner it's ready to paste back to the planning session.
