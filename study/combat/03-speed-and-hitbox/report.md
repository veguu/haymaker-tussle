# Combat Mastery, Part 3: speed running, speed camera, a hitbox that lands at speed, punch art and locomotion (study report)

Written 2026-11-26 for the planning session. Brief: `brief.md` (2026-11-23). Builds on parts 1-2
(`../01-punch-timeline/report.md`, `../02-knockback-momentum/report.md`); their rules stand unless said below.
Place: the scratch study place "Untitled Experience5" (placeId 112723697126941), Rojo project
`default.project.json` on port 34880. The live game was never touched. Nothing is committed yet.

The piece grew a lot past its brief: the owner removed the boost and added the punch's art (swing, trail, hit), run
screen effects, alternating jab animations and an idle and run. The art is roughly 80 builds of work (vfx-1 to vfx-79,
then loco-1 to loco-5); this report keeps to what the rebuild needs.

## 1. Pipeline

### Module layout (`src/`)
| Where | Module | Job |
|---|---|---|
| shared | `Config.luau` | Every number, on feel-switch pages (E/R page, 1-4 option). `Config.Vfx` holds the uploaded texture ids. |
| shared | `Timeline`, `Hitbox`, `Knockback`, `KnockBody`, `WallBounce`, `RateLimit` | Parts 1-2's rules; `Hitbox` gained lead, rewind, swept window and speed reach. |
| shared | `Momentum.luau` | Running: top speed, ramp, turn rate blended by speed, curve friction (`TurnDrag`), short stop. Pure, frame-rate independent. |
| shared | `Drive.luau` | How the run reaches physics (ControllerManager, as part 2). |
| shared | `BoostMeter.luau` | Server-owned boost meter. **Dormant**: the owner removed the boost. |
| shared | `SpeedCam.luau` | The speed camera's maths (FOV and pull back from speed, dt-clamped spring, NaN guards). |
| shared | `JabRight.luau`, `JabLeft.luau` | The punch clips (made in Blender, see section 5). |
| shared | `Idle.luau`, `Sprint.luau` | Locomotion clips, written by `animations/hand/export_locomotion.py`. |
| server | `init.server.luau` | Punch requests, the hit sweep with lead and rewind, knockback, position reports for the live lead, the `[STUDY-*]` logs, build stamp. |
| server | `Fixtures.luau` | Arena (radius 160), sparring bot, hazard, the scripted Studio checks. |
| client | `init.client.luau` | Input, predicted windup, everyone's punches, HUD, feel switch. |
| client | `Speed.luau` | Speed camera layered on the default camera, speed lines, V draws the server's tested box, auto-run for checks. |
| client | `ClipPlayer.luau` | Plays the jabs so the strike frame meets the server's throw; alternates hands; the running jab and its per-frame arm steadying. |
| client | `ClipSequence.luau` | Clip frames -> KeyframeSequence (joints left out get Weight 0). |
| client | `Locomotion.luau` | Idle and Sprint on every R6 character, Sprint rate from speed. |
| client | `PunchSwing.luau` | The swing VFX (library "slash blue" look C, mono) and the fist trail (body-space beams). |
| client | `PunchHit.luau` | The hit VFX: 6 layers, sized from the victim's torso. |
| client | `PunchWind.luau` | Older swing builds (wind cone v1-v46). **Switched off** (`USE_LIBRARY_SWING = true`), kept for reference. |
| client | `PaleTints.luau`, `GroundStreak.luau`, `Bindings.luau` | Pale tint palette, ground streaks (dropped), M1 bindings. |

### The order things happen in (client, one frame)
1. Input -> predicted windup (`ClipPlayer.playAt`) -> `PunchRequest` to the server.
2. Animator writes every Motor6D `Transform` (Idle at priority Idle, Sprint at Movement, jab at Action2).
3. **PreSimulation:** running punches only. `ClipPlayer` turns both shoulders against the Sprint's torso twist
   (section 5). It must run here, after the Animator, or the Animator overwrites it.
4. Physics (ControllerManager drive).
5. **RenderStepped:** the speed camera (after the default camera; it replaces its own share, never adds), the
   trail ribbons, the VFX camera-facing tweaks.
6. Heartbeat: `Locomotion` picks Idle/Sprint and sets the Sprint's rate.

The server judges a punch in its Heartbeat. It sweeps the whole active window with the attacker led by that
player's live measured delay and the target rewound (section 3).

### Final config (owner's picks; the spec "defaults: the owner's picks" checks every one)
| Setting (feel-switch page, or module for the last two) | Value |
|---|---|
| Punch | startup **0.22** (option 4, since 2026-11-26; was 0.16), grace 0.10, cancel lockout 0.2 |
| Run | top **55**, accel 120; turn "in between": 300 deg/s at speed, curve friction `TurnDrag` 0.10; short stop (`CoastFallSeconds` 0.35) |
| Boost | **off** (`BoostSpeed` 0; page hidden; meter code dormant) |
| Camera | "slight": FOV and pull back (`PullBack` 2) grow with speed; auto-follow behind the run |
| Hitbox | "fixed" mode, box **6 x 6 x 7**; lead = live delay - travel (cap `LeadCap` 0.6); rewind `DisplayDelay` 0.175 + travel (cap 0.3); speed reach grows the front only |
| Knockback | min(20 + 0.73 v, 70) (part 2's 0.8 re-scaled for top 55); recoil push 8; stagger 10 per hit |
| Wall | bumper, restitution 1.0 |
| Arena | radius 160 |
| Anim | Idle; Sprint at speed / 25.4 (about 2.2x at 55); jabs alternate right, left |
| Trail | life 0.35 s, drifts back with age up to `TRAIL_DRIFT_MAX` 5 studs while running |

## 2. Taste: the owner's words
Earlier words are in `data/owner_verdicts.md`. The ones that set the direction:

- Speed (first try): "the max speed is way to high ... the hitbox is too small and also isnt locked to the front of
  the player as it should be; it gets left behind when i run ... the zoom out is too much, should only be slight ...
  we should remove the boost actually ... give more curve friction to the run".
- Second try (picks): "run speed 55 (2), turn inbetween (3), hitbox size bigger (2), wall bumper 1 (2), camera slight
  (1)". Then asked for art in this piece: better running screen effects, a speed-driven run animation, punch VFX,
  hit VFX.
- Punch VFX direction: "blunt rather than a lance"; "sent forwards rather than down"; "you dont need to copy the
  reference, its just a general idea"; "a shockwave/impact" not "a gust of wind"; "i want the hit vfx to be separate
  from the swing vfx"; layers built one at a time, each approved ("Good, next layer"); "the vfx is good for now".
- Swing details: "the vfx itself needs to be welded to the fist"; "it shouldnt be welded when the fist is pulling
  back"; "the vfx shouldnt be visible from a behind view"; trail: "normally games use trails for this", "the trail
  should be more vibrant".
- Hit: "the impact effect should be relative to the victim's torso"; "i want it to look more like an explosion".
- Punch animation: after two days of heavy-cross attempts, "maybe could we just go back to the original jab that we
  made from the blender tutorial practice", then "ok now could you mirror that".
- Idle and run (shown the old script-made clips): "adjust them to fit the punching animations if its needed ...
  otherwise its fine".
- Running punches: "running while punching makes the arms go off course"; "the legs which sorta just go randomly";
  "when we run the vfx and trail gets left behind the punch"; "cant see the trail while running"; then "ok its good".

Decisions changed from the brief: boost removed; top speed 55, not "well above 50"; curved turns with curve friction
instead of "tight carving"; art made in this piece instead of placeholders.

## 3. Why the hitbox missed, and the fix
**Evidence** (`data/studio_checks_speed1.txt`, the server's `[STUDY-SWEEP]` lines, which log every miss with where
the target was relative to the box):
- Under part 2's check, a punch at full speed into a crossing target missed by **13-17 studs** (checks 5a, 5f;
  `piece2Outside` 12.98-16.82). Check 5h put the box about **14 studs behind** the runner: the target was 19 studs in
  front of where the server judged the box.
- Cause: the server judged a **stale attacker** (where it was one player-delay ago) against the target's **present**.
  At 55-90 studs/s, that delay alone is 10+ studs. A small box and a short 0.05 s window made it worse.

**Fix** (`Hitbox.luau`, server init):
1. **Lead the attacker** by that player's **live** measured delay (position reports matched against the server's
   record, median of 15, cap 0.6 s) minus the press's travel time. A fixed lead failed on the owner's 12-15 fps PC
   ("it gets left behind when i run").
2. **Rewind the target** by `DisplayDelay` 0.175 + travel (cap 0.3). The measured 0.21 put targets 2-3.5 studs off
   the client's own screen (check 5d), so the vault's 0.175 was kept.
3. **Sweep the whole active window**, not one check per frame.
4. **Speed reach:** the box's front grows with speed (front only, capped).
5. Bigger box, 6 x 6 x 7.

**Result:** crossing punches 8 of 8 landed (check 5f), then 3 of 3 (5h), within about 1.5 studs of the attacker's own
screen. Part 2's check missed the same punches by 10-17 studs. Punches that should miss still missed (beside: outside
5.0-5.75; early: 2.3-7.5). V draws your box (orange) and the box the server tested (red hit / grey miss).

## 4. What was checked and how
### Lune specs (`specs/run.luau`, run from the repo root): 181 passed, 0 failed (2026-11-26)
One fix this session: the defaults spec still expected startup 0.16. The owner's current pick is 0.22 (Punch option
4), so the spec now checks 0.22. Sections: phases, frame-rate independence, buffer, cancel rules, contact and trade,
hitbox, knockback, steering while sliding, rate limit, clip vs phases, part 2's rules, feel-switch pages, then part 3:
speed running (top, ramp, curved turns, curve friction, short stop), boost and meter (dormant), speed camera (FOV and
distance follow speed, no NaN or overshoot on a 5 s frame, follow pause), hitbox at speed (lead and rewind caps,
live lead, sweep finds a 140 studs/s crossing, reach grows the front only, drawn volume = tested volume), knockback
and slide hand-back at the new speeds.

### Specs proved on broken code (`data/mutants.txt`)
Each part 3 rule was broken on purpose and its spec failed. Examples: no lead in fixed mode; lead or rewind uncapped;
one check per frame (missed a 140 studs/s crossing the sweep found); speed reach growing the back; camera spring
without a dt clamp (FOV 28, pull back 8100 on a 5 s frame); meter never drains or drains per frame (100 vs 44 at 10
vs 144 updates a second); curve friction ignored; live lead ignored or uncapped; lag matcher sign flipped.
**Survivors (no spec caught them):** "camera without NaN guard" and "camera: no NaN guard on the speed share" (the
dt clamp already prevents the NaN the guard is for); "R2 lag matcher ignores speed" (the matcher's speed term
doesn't change any result the specs make). Three first-round survivors ("knockback not re-scaled", "hand-back stops
dead", slow ramp) got stronger specs and now fail as they should.

### Studio checks (`data/studio_checks_speed1.txt`, `data/run_tests.jsonl`)
- Running (1b): 0 -> top in 0.52-0.56 s; short stop 0.62 s, 15.9 studs; at speed a held turn settles at radius 16 and
  bleeds 64.9 -> 53.7 (curve friction).
- Boost (2, 7) worked through the server path (drain, refusal on empty, refill) before the owner removed it.
- Hitbox (3, 5a-5h): see section 3.
- Speed camera (6): FOV 70 -> 88 and pull back 13 -> 19.8 at top speed, back to exactly 70 / 13 at rest, 28 of 28
  speed lines at top speed and 0 at rest. Later set to "slight".
- Animation and trail (2026-11-26, builds loco-1 to loco-5, my client in Studio, at the study's ~15 fps):
  - Idle frame 0 = the jab's Guard within 0.5 degrees and 0.03 studs, so it was exported unchanged.
  - Sprint plays at 2.17x at 55 studs/s.
  - Running jab fist aim at full reach: yaw -9.9 vs standing -9.7 degrees, pitch 2.8 vs 2.4. The body kept its
    -14 to 13 degree stride twist meanwhile.
  - Trail within 2.2 studs of the root while running; swing burst within 3.2.
  - Trail at 55 studs/s: clears the body 2.5-3.2 studs behind while transparency is 0.1-0.16, about 40 px wide.
  - No errors in the output.

## 5. The animation errors (what went wrong, why, and the fix)
1. **The heavy punch (2 days, dropped).** A reference-fitted heavy cross (`CrossRight`, matched pose by pose to
   `X1SlPWUjW3k` with solved cameras) and two scratch-built basic punches (`PunchRight`/`PunchLeft`, the Moon Animator
   tutorial order) never looked right to the owner. What went wrong along the way:
   - R6 feet slid because the legs ride the torso. They had to be pinned and solved per FRAME, not per key.
   - The RootJoint axes were read wrong: twist is Z, and Y tips sideways.
   - Matching a reference 1:1 cost far more than it gave.

   The owner went back to the practice `JabRight` from the Blender tutorial: "maybe could we just go back to the
   original jab". All three clips and their scripts were deleted on 2026-11-26.
2. **Mirroring the jab.** Flipping R6 joint channel signs is not a true mirror, and a plain mirror snaps the stance
   at the start and end. Fix: `animations/hand/mirror_jab.py` mirrors the parts in root space and solves the joints
   back, as MOTION played on the same Guard. First and last frames = Guard; the arm-to-shoulder gap is the same for
   both hands. M1 alternates right, left; `PunchArm` tells the swing VFX which arm.
3. **Running punches, arms off course** (owner: "makes the arms go off course"). The arms-only jab rode the Sprint's
   torso, which twists +-14 degrees every stride, about 8 times a second at 55 studs/s, so the fist swept side to
   side.
4. **My wrong fix, legs "go randomly".** I keyed the torso in the running jab, held at the Sprint's average lean. The
   arms stayed on course, but the legs hang off the torso too, so they swung sideways.
   **The right fix:** the running jab is arms only, built for the Sprint's AVERAGE torso. Every frame in
   PreSimulation, both shoulders are turned by the difference between the torso the Sprint really shows and that
   average (rotation only, about the shoulder, weighted by the punch track's weight). The twist reaches the body and
   legs but not the punch.
5. **VFX left behind while running** (owner: "the vfx and trail gets left behind the punch"):
   - The swing burst was pinned in the world when the fist pulled back. Now it's welded to the root.
   - A Roblox Trail keeps its points in the world, so it stretched ~19 studs behind. Now the trail is recorded
     relative to the root and drawn as a curved beam fitted through the path, with a second beam for the core and
     the glints pinned to the body. Texture, colours, widths, life and fades are unchanged.
6. **Then the trail was invisible while running** (owner: "cant see the trail while running"). Purely in body space,
   a forward jab's trail was 0.4-0.7 studs long, 3-9 px on screen: seen end-on from the chase camera and hidden
   behind the body. A first drift (0.3 x speed) still faded before it cleared the body. **Fix:** each point drifts
   back with age, `5 x (1 - e^(-speed x age / 5))` studs: as fast as a real trail at first, capped at 5 studs. Owner:
   "ok its good".

## 6. Traps hit
- The study place was published to grant upload permissions, so the new game's avatar setting spawned **R15** until
  Game Settings > Avatar was set back to R6.
- MCP edits pasted into the place vanish if Studio reopens it unsaved. Resync from the repo with Rojo, and save
  (every save is a Roblox version).
- A previous session's `rojo serve` can still be running and connected, so files go live the moment they're saved.
  Check the port before starting one.
- Studio's assistant blocks `HttpService` to localhost from `execute_luau`. Use Rojo.
- Selene and StyLua outside the repo root find no config (hundreds of parse errors).
- Studio captures come back black or blank when Studio is behind other windows. Judge with numbers or ask the owner
  to bring Studio to the front.
- The study runs at 12-15 fps on the owner's PC. A fixed hitbox lead failed there; a single-frame VFX peak is often
  never drawn; a Trail at 15 fps gets corners (it needed a smoothed proxy).
- Fresh image uploads draw as grey sheets until processed: play once, then restart.
- A game can't write `SurfaceAppearance.ColorMap` at run time: textured meshes are Studio-made templates.
- Beams lay a texture's vertical axis along their length.
- `[STUDY-OVERSPEED]` lines (63-77 studs/s without boost) appear during auto-runs; the cause isn't pinned.

## 7. Don'ts for the rebuild
- Don't judge a hit with the attacker's stale position against the target's present. Lead by the live delay and
  rewind within caps.
- Don't check a fast punch once per frame. Sweep the window.
- Don't override the joint the rest of the body hangs off (Torso) in an upper-body layer over locomotion. Cancel
  its motion on the layered joints, per frame, after the Animator.
- Don't leave fast-moving characters' VFX in the world. Weld to the root, and draw trails in root space with some
  age drift so they still read from a chase camera.
- Don't check a trail's distance only. Measure its size on screen from the game camera.
- Don't mirror R6 clips by flipping channel signs.
- Don't match a reference pose 1:1 for gameplay animation. Agree the shot and the feel first.
- Don't stack VFX layers before each is approved alone (owner rule). Size effects from the torso, not fixed scales.
- Don't add a boost unless the owner asks again (removed).

## 8. Open gaps
- **Security:** a client can inflate its measured delay up to `LeadCap` 0.6 s to get more lead. Lower the cap or
  clamp it to ping in the real game.
- The server still puts a crossing target about 1.3 studs further along its path than the attacker's screen.
- Not re-checked on the owner's 12-15 fps PC since the live lead was added (only on mine).
- Clips are registered at run time (`KeyframeSequenceProvider`), which plays nothing in a live game. Idle, Sprint,
  JabRight and JabLeft need uploading as animations.
- Idle and Sprint are the old script-made clips (accepted as they are). The vault's sprint advice (big arm swings,
  chest counter-twist) wasn't applied; the fists stay up.
- During a running jab, the jab's own torso turn is folded into the arms; the body doesn't turn into the punch.
- The trail is now beams, not a Roblox Trail. Whether its texture runs the same way along its length wasn't checked
  by eye.
- Run screen effects: speed lines kept; blur, edge and ground streaks dropped. Foot effects (`data/run_fx_refs`)
  were not built.
- `[STUDY-OVERSPEED]` cause unknown.
- Piece 4 is next: the Q dash and the arc jump (brief).
