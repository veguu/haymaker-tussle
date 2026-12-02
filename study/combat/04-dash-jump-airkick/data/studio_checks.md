# Piece 4 Studio checks (my client in Studio, 15-60 fps, 2026-11-26)

Driven with the Studio MCP keyboard tool. Dash and jump on the flat run track (x 760); kicks against the sparring bot
standing at its post (0, 3, -6), me 6 studs in front. F was added to the punch binding (player attribute) so the kick
could sit in the same timed key list as Space.

## Builds
- move-1: Q and Space did nothing. "Moves:89: attempt to call a table value": the drive's `dash`/`jump` STATE fields hid
  the `Drive.dash`/`Drive.jump` methods. Renamed to `tapDash`/`tapJump` (move-2).
- move-2: landing sank the body 0.85 studs under standing height and lost 69 -> 49 studs/s for a frame. Touchdown now
  cancels the fall with one impulse (move-3): sink 0.21, 69 -> 55 within ~0.1 s.
- move-4: first kick missed by 0.34 (with and without lead): the lunge drops a low hop to the floor in ~0.1 s, and a
  5-tall box tilted 40 deg down passed under a standing target 6 ahead. Box 7 tall (move-5).
- move-5: the kick hit, but the server judged the kicker at height 0, vy 0 (its samples arrive ~0.3 s late at 15 fps),
  so no bonus could ever apply. move-6 predicts height and fall speed from the jump and lunge the server accepted
  (`Air.predict`).

## 1. Dash at rest vs at top speed (move-2, client samples at 60 Hz)
- Rest: peak 44.5 studs/s (burst +45), back under 1 within ~0.45 s; ~6 studs.
- Top speed: 55 -> 133-144 for ~0.15 s, smooth fade to 55 by ~0.3 s (burst +89). Server: `{"ok":true,"speed":55.7,"what":"dash"}`.

## 2. Dash on cooldown
- Q 0.9 s after a dash: no movement; `[STUDY-C] dash refused locally: cooldown, 2.98 s left` (bar shakes red, "Q NOT READY").
- Forced past the client (two DashRequests 0.5 s apart): `{"ok":false,"why":"cooldown: 3.48 s early (slack 0.15)"}`.

## 3. Jump at rest vs at top speed
- Rest (move-2): up 36.7, forward 6.0, apex 3.75 studs over standing, 0.33 s in the air.
- Top speed (move-3): forward 69.2 (55 + 14.2), up 50.5, apex 6.9 studs, ~0.45 s in the air; landing sink 0.21 studs,
  running at 55 again within ~0.1 s (no dead stop). Server saw both landings (`landed (server) 0.62-0.79 s after`).
- A kick sent while grounded: `[STUDY-KICK] refused: not airborne`, client rolled back.

## 4. Air kick near touchdown (bonus) vs early (move-6)
| Kick | height at contact | vy | to ground | bonus | launch |
|---|---|---|---|---|---|
| late, 150 ms after Space, lunge 45 | 1.80 | -76.0 | 0.023 s | +25 (cap; 38 uncapped) | 45.0 |
| early, at once, lunge 45 | 3.85 | -33.1 | 0.082 s | +16.5 | 36.6 |
| early, at once, NO lunge (Air kick page 4) | 4.01 | -4.1 | 0.141 s | +2.1 | 25.3 |
| after touchdown (move-6, kick 4) | 0 | 0 | 0 | 0 | 24.6 |
Finding: with the lunge, even a kick pressed at take-off reaches the floor inside the 0.15 s window, so nearly every
lunging kick gets some bonus.

## 5. Air kick that should miss
- Turned away with S (look 0,0,1), bot 7.4 studs behind: `miss`, 7.99 studs outside (no lead: 5.24), bot at box
  (0, -7.8, +8.99) = behind the kick.

## After the first try (move-7: sharp dash with turn friction, stronger jump)
- Dash at top speed, straight: 55 -> 184 studs/s for ~0.1 s, back to 55 by ~0.25 s (first try: 133-144 over ~0.3 s).
- Dash at top speed holding D: turned 22 deg during the 0.25 s burst (the burst fades 184 -> 57); after it, the free
  turn carried on to ~60 deg. Turning is hard during the dash but never locked.
- Jump at rest: apex 7.2 studs over standing (was 3.75), 0.53 s in the air, forward 15.
- Jump at top speed: leaves at 89 studs/s, apex 13.6 (was 6.9), 0.67 s in the air, ~60 studs far; landing eases
  89 -> 79 -> 68 -> 58 -> 55 (no dead stop).

## After the second try (move-8: bounce jump, air control)
- Bounce at rest: apex 4.8 studs over standing, ~0.5 s in the air, forward 5.
- Bounce at top speed: leaves at 61 studs/s (was 89), apex 8.3 (was 13.6), ~0.6 s in the air, ~37 studs far.
- Bounce at top speed with D held in the air: the travel direction turned -90 -> 166 deg (~104 deg in ~0.45 s, the
  240 deg/s limit) at a steady 61-63 studs/s (steering keeps the speed, adds none).

## Jump animations in game (anim-1, 2026-11-27)
- At rest: JumpUp fades in at take-off (0.45 s), JumpAir takes over near the top (0.70 s), touchdown (0.92 s) fades
  JumpAir out and plays JumpLand at full weight (done by 1.57 s).
- At top speed: same order; JumpLand plays at weight 0.35 (the running dip) so the Sprint legs carry on.
- No errors in the output.

## Jump v5 in game (anim-2, 2026-11-27): crouch 0.5 s -> scrubbed arc -> landing
- Space at 0.44 s: JumpSquat from 0.45 s, take-off ~0.95 s (0.5 s after the press; the server heard the jump at
  take-off), JumpArc scrubbed by vertical speed through the air, touchdown 1.43 s -> JumpLand, done 2.10 s. No errors.

## anim-4 (2026-11-27)
Edit: build anim-4, JumpLand 27 frames, JumpAnims has LAND_RUN_EASE. Play: running jump -> crouch -> take-off at 55
studs/s -> landed 0.80 s later; no errors (only the old rbxassetid 203785492 type warning). Specs 221/0, StyLua clean.

## anim-5 (2026-11-27)
Edit: build anim-5, JumpLand 44 frames, LAND_OUT in JumpAnims. Play, standing jump: landing track 0.72 s, weight 1.00
to t 0.45, then 0.80 / 0.47 / 0.13 fading into the Idle by its end. No errors. Specs 221/0, StyLua and Selene clean.

## anim-6 (2026-11-27)
Edit: build anim-6, LAND_RUN_HOLD in JumpAnims. Play, running jump at 55 studs/s: landing weight 0.83 -> 1.00 (t 0.12),
then 0.91 / 0.81 / 0.70 / 0.59 / 0.48 / 0.37 / 0.26 / 0.15 / 0.03 every 0.06 s to the clip's end. No errors (the ring-out
line is the test running off the map). Specs 221/0, StyLua and Selene clean.

## kick-1 (2026-11-27)
Edit: build kick-1, Study.KickAir (24 f) and KickLand (44 f), JumpAnims wired. Play: jump, kick pressed at the top via
a StudyPlan press (keyboard MouseLeftButton does not reach the game; a separate mouse call arrives too late): KickAir
(0.38 s, Action2) from the press, touchdown at kick t 0.24, kick runs to its strike (t 0.28) then crossfades into
KickLand (0.72 s), which fades out from t 0.47 to its end; JumpLand did not play. No errors. Specs 221/0, StyLua and
Selene clean.

## dash-1 (2026-11-27)
Edit: build dash-1; Study.Idle (new, blue leg parallel to orange), DashLunge (48 f), JumpSquat/Arc/Land and
KickAir/KickLand re-exported on the new Idle's first frame; JumpAnims plays DashLunge (Action) from Moves' dashed hook,
floor only. Play: Q from a standstill: the 0.78 s clip at weight 1 from the press, fading from t 0.53 to 0 at its end.
No errors. Specs 221/0, StyLua clean, Selene 0 errors (2 old PunchWind warnings).

## dash-2 (2026-11-27)
Edit: build dash-2, Study.DashLunge 62 f (1.02 s), JumpAnims dash ease. Play: standing Q: weight 1 to t 0.62, then
fades to 0.08 at t 1.0. Running (S held) Q: weight 1 through the skid, eases from t 0.52 (0.93 at t 0.57), down to 0.11
at t 0.98 with the Sprint playing. No errors. Specs 221/0, StyLua clean, Selene 0 errors.

## dash-3 (2026-11-27)
Edit: build dash-3, Study.DashLunge 50 f (0.82 s). Play: standing Q: weight 1 to t 0.53, 0 at t 0.82. Running Q: weight
1 to t 0.45, 0.53 at t 0.62, 0 at t 0.82 while running at ~45-55 studs/s. No errors. Specs 221/0, StyLua clean, Selene 0
errors.

## dashfx-1, dashfx-2 (2026-11-27)
Edit: stamp checked each time. Play: D held, Q: five Trails (torso, arms, legs) draw behind the dash. dashfx-1: thick
solid white bands (texture washed out). dashfx-2: bands 0.12-0.22 studs, Brightness 2: thin white lines trailing ~2-3
body lengths (art/out/dashfx2_streaks.jpg). The blue bubble in that capture is the spawn ForceField. No errors.

## dashfx-3 (2026-11-27)
Edit: stamp dashfx-3, DashFx SHOW = streaks off, puff on. Play: D held, Q: two SwirlPuff puffs, at the press (behind
the root) and 0.40 s later at the lead foot (skid plant), both at floor + 2.08 (the puff's foot on the floor); the puff
draws (capture). No errors.

## dashfx-4 (2026-11-27)
Edit: stamp dashfx-4, DashFx puff = Yona Smoke2 (13568844574, 4x4). Play: S held, Q: puff bursts at the press and 0.40 s
later at the skid, no errors. Screen captures showed only the HUD (Studio's 3D view not rendering for the capture), so
the look was not seen by me; the owner judges it.

## dashfx-5 (2026-11-27)
Edit: stamp dashfx-5. Play: W held, Q: push-off smoke at the press, DashDustRing 0.40 s later; ring colour
(0.588, 0.588, 0.588) = Workspace.StudyArena.Floor's colour under the feet. No errors. 3D view still not rendering in
captures, so the look was not seen by me.

## dashfx-6 (2026-11-27)
Edit: stamp dashfx-6. Play: W held, Q: 26 ring puffs emitted at the skid. No errors.

## dashfx-7 (2026-11-27)
Edit: stamp dashfx-7. Play: W held, Q: 30 ring puffs at the skid, colour 0.73 grey (floor 0.59 lightened). No errors.

## dashfx-8 (2026-11-27)
Edit: stamp dashfx-8. Play: W held, Q: 38 ring puffs at the skid, colour 0.41 grey (floor 0.59 darkened). No errors.

## dashfx-9 (2026-11-27)
Edit: stamp dashfx-9. Play: W held, Q: ring puffs on the HumanoidRootPart, LockedToPart true, 1.15-1.3 studs from the root, colour 0.53 (floor 0.59 darkened 10%); 0 emitters left on the root 1.5 s later. No errors.

## dashfx-10 (2026-11-27)
Edit: stamp dashfx-10. Play: W held, Q: ring puffs 1.2-1.4 studs from the root centre, colour 0.63 (floor 0.59 lightened 10%). No errors.

## dashfx-11 (2026-11-27)
Edit: stamp dashfx-11. Play: 36 ring puffs, 1.49-1.70 studs from the root centre. No errors.

## dashfx-12 (2026-11-27)
Edit: stamp dashfx-12, SHOW streaks + puff. Play: W held, Q: 5 streak trails on, 1 push-off smoke, 36 ring puffs. No errors.

## dashfx-13 (2026-11-27)
Edit: stamp dashfx-13, SHOW ghosts only. Play: W held, Q: 5 after-images (8 parts each) stamped through the burst, shown at 0.55, all faded within ~0.5 s; 6 sets (48 parts) kept in Workspace.StudyDashGhosts for reuse. No errors.

## dashfx-14, dashfx-15 (2026-11-27)
Edit: stamp checked. Play: W held, Q: 6 ghost models in Workspace.StudyDashGhosts, each with Shirt, Pants, BodyColors, 2 accessories and a Humanoid (no ControllerManager from dashfx-15); 5 stamped per dash. No errors.

## dashfx-16 (2026-11-27)
Edit: stamp dashfx-16. Play: Q from a standstill: 0 after-images; W held then Q: up to 4 visible at once. No errors.

## dashfx-17 (2026-11-27)
Edit: stamp dashfx-17, all three dash layers on. Play: W held, Q: 5 streak trails, 1 push-off smoke, 36 ring puffs, up to 4 after-images at once. No errors.

## jumpfx-1 (2026-11-27)
Edit: stamp jumpfx-1. Play: Space: one DashDustRing on Terrain at floor y 0 (root already at y 4.3); a second Space ~2 s later did not jump (jump cooldown), no ring. No errors.

## jumpfx-2 (2026-11-27)
Edit: stamp jumpfx-2. Play: Space: 36 take-off puffs 2.08-2.31 studs from the ring centre. No errors.

## jumpfx-3 (2026-11-27)
Edit: stamp jumpfx-3. Play: Space: 36 puffs 2.49-2.71 studs out, start Size 0.35-0.60 (dash ring 0.22-0.38). No errors.

## jumpfx-4 (2026-11-27)
Edit: stamp jumpfx-4. Play: Space: on touchdown 36 puffs on the root (LockedToPart), ~2.8 studs out; no take-off ring (switched off). No errors.

## jumpfx-5 (2026-11-27)
Edit: stamp jumpfx-5. Play: standing Space: 0 rings. W held then Space: take-off ring ~2.5 studs and landing ring ~2.9 studs (full size), both on Terrain, none on the root. No errors.

## kickfx-1 (2026-11-28)
Studio was reopened (new studio_id 65b726ae..., same study place 112723697126941); Rojo restarted on 34880 (terminal c3), owner connected. Edit: stamp kickfx-1. Play: Space, then a StudyPlan press in the air: KickAir played, KickArc enabled for 0.29 s. No errors.

## kickfx-2 (2026-11-28)
Edit: stamp kickfx-2. Play: Space + StudyPlan press in the air: KickArc on (9 samples); new effects during the kick = KickArc + 36 landing-ring puffs (jump dust at the lunge speed) only, no punch swing or hit pieces. Specs 221/0, StyLua clean, Selene 0 errors.

## kickfx-3 (2026-11-28)
Edit: stamp kickfx-3. Play: Space + StudyPlan press in the air: LimbRibbon drawn (14 samples), head-to-tail at most 2.72 studs, holder cleaned up. No errors. Selene 0 errors (the 2 old warnings).

## kickfx-4 (2026-11-28)
Edit: stamp kickfx-4. Play: air kick: LimbRibbon drawn (20 samples), ends up to 2.6 studs apart with curve handles up to 5.25 studs (a long curve round the body). No errors.

## kickfx-5 (2026-11-28)
Edit: stamp kickfx-5. Play: air kick: foot path in body space 7.7 studs (kickfx-4 probe); arc point 1.2 studs past the foot: 11.6 studs; ribbon drawn 35 samples. No errors.

## kickfx-6 (2026-11-28)
Edit: stamp kickfx-6. Play: air kick: ribbon on from ~0.1 s after the press to ~1.0 s (draws to 0.4 s, then its 0.6 s life fades out). No errors.

## kickfx-7 (2026-11-28)
Edit: stamp kickfx-7. Play: air kick: KickArc (Trail, life 0.14, Brightness 3) on for 8 samples. No errors.

## kickfx-8 (2026-11-28)
Edit: stamp kickfx-8. Play: KickFx.hit called directly 4 studs in front of the body: KickHit with 2 emitters (star, needles), cleaned after its life. No errors. A real kick hit on the bot was NOT run (the automated kick misses the bot); the owner tries it.

## kickfx-8 owner try, kickfx-9 (2026-11-28)
Owner try on kickfx-8: 6 kick hits on SparringBot in the server log. Forced kick hit (PunchEvent start "kick" + land from the server): KickHit made. kickfx-9: stamp checked; forced hit: KickHit 1.20 studs from the bot torso toward the kicker. No errors.

## kickfx-10 (2026-11-28)
Edit: stamp kickfx-10. Play: forced kick hit: KickHit with 3 emitters (star, needles, second star), cleaned after its life. No errors.

## kickfx-11 (2026-11-28)
Edit: stamp kickfx-11. Play: forced kick hit: needles made with Squash -3. No errors.

## kickfx-12 (2026-11-28)
Edit: stamp kickfx-12. Play: forced kick hit: needles size 1.6, LightEmission 0.3. No errors.

## kickfx-13 (2026-11-28)
Edit: stamp kickfx-13. Play: forced kick hit: sparks made with L9 Dash. No errors.

## kickfx-14 (2026-11-28)
Edit: stamp kickfx-14. Play: forced kick hit: sparks speed 60-100, drag 10, size 0.9, LightEmission 1, Brightness 6. No errors.

## kickfx-15, kickfx-16 (2026-11-28)
Edit: stamp kickfx-16. Play: forced kick hit: KickHit with 4 emitters (star, sparks L9, second star, glow core S4). No errors.

## kickfx-17 (2026-11-28)
Edit: stamp kickfx-17. Play: forced kick hit: 6 emitters, all studied-library textures (187823474, 13802469635, 13832097149, 16009567511, 6763809313, 13568844574), cleaned after 1.3 s. No errors.

## dashfx-18 (2026-11-28)
Edit: stamp dashfx-18. Play: W held, Q: DashStreak trails use rbxassetid://14050906710, on for 30 samples. No errors. Selene 2 warnings (old PunchWind ones).

## kickfx-18 (2026-11-28)
Edit: stamp kickfx-18. Play: forced kick hit made KickHit (7 emitters), no script errors; the new textures do not load yet: "Asset content representation is being generated" (Roblox still processing the uploads), so the look and the flipbook check wait for that.

## kickfx-18 recheck (2026-11-28)
The 5 kick-hit textures (90131665059585, 110378744826949, 127810472135500, 133347955337048, 127346842015788) now load (Success); 5 others sampled still Failure (processing). ParticleEmitter.FlipbookIncompatible reads "must be 1024 by 1024" even for a known-working Yona flipbook (15442057794), so that property is not a usable check; the flipbooks are judged by eye in Play. Forced hit made all 7 emitters.

## kickfx-19 (2026-11-28)
Edit: stamp kickfx-19. Play: forced kick hit: 6 emitters (core, glint, rays, 2 hoops, sparks 6763809313), no smoke, cleaned at 0.5 s. No errors.

## kickfx-20 (2026-11-28)
Edit: stamp kickfx-20. Play: forced kick hit: start sizes 1.95 (flare), 2.10 (glint), 0.75 (rays), 1.95 x2 (hoops), 0.45 (sparks) = 1.5x kickfx-19. No errors.

## kickfx-21 (2026-11-28)
Edit: stamp kickfx-21. Play: forced kick hit: core (spin 180), glint, rays, 2 hoops (spin +450 / -250 ranges), sparks 8985611391; cleaned. No errors.

## kickfx-22 (2026-11-28)
Edit: stamp kickfx-22. Play: forced kick hit: rays size 0.45 speed 38-60 Brightness 2; sparks size 0.33 speed 24-39 Brightness 2 (after the 1.5x scale). No errors.

## kickfx-23 (2026-11-28)
Edit: stamp kickfx-23. Play: all 6 textures load (ImageLabel IsLoaded true; ContentProvider string preload reports Failure falsely). Slow-motion photo run (KickFx.slow 60, camera bound): the hit fired but every screen capture came back black (game view not captured), so no side-by-side yet.

## kickfx-24..26 photo rounds (2026-11-28)
KickFx.slow 20 + TimeScale 0 freeze at t = 0.005, 0.035, 0.055, 0.085 s, fixed camera 7.5 studs from SparringBot, HUD off. v23/v24/v25 frames in art/out/kick_compare/. kickfx-26 Edit stamp checked; its photos came back black (Studio window not in front).

## kickfx-27 (2026-11-28)
Edit: stamp kickfx-27. Photo round started but cut short (owner going to sleep); not compared yet. Next: photograph t = 0.005 / 0.035 / 0.055 / 0.085 s with _G.shot (see kickfx-24..26 notes) and compare with data/kick_refs/c9ez_light_hd_keyframes_f7_f9_f10_f12.jpg.
