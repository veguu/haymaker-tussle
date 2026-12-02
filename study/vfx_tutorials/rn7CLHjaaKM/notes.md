# T14 - Develuper - The RIGHT Way to Use VFX in Roblox (rn7CLHjaaKM)

- 9:37, 1920x1080 60 fps. Captions: rate-limited (HTTP 429) on three tries on 2026-11-24, so no transcript; everything below is from the picture and on-screen code. Studied 2026-11-24.
- How: keyframe-only contact sheets (5 sheets, ~150 keyframes, every ~4 s), then 13 full-resolution code frames read at 1280 px. The pastebin scripts in the description were NOT fetched; this describes only code visible on screen.
- Labels: **Observed** (picture/code on screen), **Inferred** (mine). Nothing is **Spoken** (no captions).

## Main problem (0:30-1:19), Observed diagrams
- A viewer comment: if I create my VFX on the client and only I can see them, how do I make everyone else see them?
- Server = validation, cooldowns, damage. Client = "(Playing VFX)". Final diagram: one server, several clients each "(Playing VFX)" (an orchestra metaphor at 1:02-1:12: every player has the same sheet music and plays locally, Inferred).

## Laser Blast (1:24-5:16)
**Assets (Observed):** ReplicatedStorage has RemoteEvent `VFXEvent` and a `LaserBlastTemplate` folder with `ArmVFX` (emitters + sounds for the right arm) and `ImpactPart` (a part holding the impact emitters + sounds). Effect: green/cyan glow on the arm, a straight blast, a burst at the hit point (2:15).
**LocalScript "LaserBlast" (StarterCharacterScripts), Observed:**
- Settings: `BLAST_KEY = F`; `IMPACT_DELAY = 0.4` ("seconds between the blast and the impact"); `IMPACT_LIFETIME = 1` (how long the impact part lives so particles and sound can finish); `isFiring` flag prevents spam; a RenderStepped connection turns the torso.
- `EmitAll(container)`: for every ParticleEmitter descendant, `effect:Emit(effect.Rate)`. The emitter's Rate field stores its burst count (emitters stay disabled).
- `PlaySounds(container)`: plays every Sound descendant.
- `GetArmVFX(character)`: comment "Every client creates the ArmVFX locally, only once per character": find `ArmVFX` under the Right Arm, else clone the template there.
- `PlayBlast(character)` = EmitAll + PlaySounds on the arm VFX. `PlayImpact(position)`: clone ImpactPart, CFrame at the position, Anchored true, CanCollide/CanQuery/CanTouch false, parent workspace, EmitAll, PlaySounds, `Debris:AddItem(part, IMPACT_LIFETIME)`.
- `PlayShotEffects(character, position)`: PlayBlast, then `task.delay(IMPACT_DELAY, PlayImpact, position)`. Comment: the SAME functions are used for our shot and other players' shots.
- `GetMouseHit()`: mouse.UnitRay, direction * 750, workspace:Raycast with the character excluded; returns the hit position or the ray end.
- Torso facing: AutoRotate off, RenderStepped sets root CFrame lookAt a flat target (height ignored, ignore moves under 0.1 stud), restored on stop.
- Input: F pressed and not firing -> isFiring, start facing mouse, `track:Play()`. `track:GetMarkerReachedSignal("Fire")`: get mouse hit; 1) play it instantly on our own screen ("prediction"); 2) `Remote:FireServer(position)`. `track.Stopped`: stop facing, isFiring false.
- Other players' shots: `Remote.OnClientEvent(sourcePlayer, position)`: ignore if it is us; else `PlayShotEffects(sourcePlayer.Character, position)`.
**Server Script "LaserBlastServer", Observed:** `RADIUS = 100`. `OnServerEvent(player, position)`: return if `typeof(position) ~= "Vector3"` ("basic protection, client could send junk info"); comment placeholders for damage and validation; then `FireClientInRadius(player, position)`: loop players, skip the source, `FireClient(other, sourcePlayer, position)` only if their root is within 100 studs of the source root.

## Transformation (5:16-9:17)
**Effect, Observed:** a pink/red power-up: floor glow ring and floor scorch, a fiery explosion column with dark smoke on activation (6:36), then a looping aura on the body; at 9:12 three colour variants (white/purple, green, pink, yellow). Built in Studio with emitters per body part; 5:47-5:50 a texture picker grid.
**Assets (Observed):** RemoteEvent `TransformEvent`; folder `TransformVFX` in ReplicatedStorage with one sub-folder per body-part name (e.g. Torso), each holding emitters tagged with an attribute `VFXType` = "Loop" or "Explosion".
**LocalScript "Transformation", Observed:**
- Settings: `TRANSFORM_KEY = G`; `EXPLOSION_TIME = 1.4` (how long the "Explosion" effects stay on); `TOGGLE_COOLDOWN = 8`.
- `InstallVFX(character)`: if attribute `VFXInstalled` is set, return; set it (comment: this attribute only exists on THIS client); for each part folder, clone every effect into the matching body part (attributes clone too); warn if the part is missing.
- `SetTransformed(character, transforming)`: InstallVFX; for every descendant with a VFXType: "Loop" -> `Enabled = transforming`; "Explosion" and transforming -> Enabled true, then `task.delay(EXPLOSION_TIME, off)`; when transforming, play the Torso sounds. Comment: anything without the attribute is ignored (e.g. the laser's arm VFX).
- `ChangeState(t)`: set local state, `lastToggle = os.clock()`, SetTransformed locally, `Remote:FireServer(t)`.
- `track:GetMarkerReachedSignal("Explosion")` -> ChangeState(true). Input G: if transformed -> ChangeState(false) immediately; else play the animation (isBusy). Cooldown checked with os.clock.
- `Remote.OnClientEvent(sourcePlayer, transforming)`: ignore self ("we already did it ourselves"), else SetTransformed on their character.
**Server "TransformationServer", Observed:** `TOGGLE_COOLDOWN = 1` with the comment that it is slightly lower than the client's so network jitter never rejects a real toggle (Inferred: the full 8 s lives on the client; the server only blocks spam). Checks `typeof(transforming) == "boolean"`, character exists, state actually changes (attribute `Transformed`), cooldown via attribute `LastToggle`; then (not fully read) stores the attributes and relays to the other clients.

## Pattern summary (Inferred)
1. Server never creates VFX. It validates (type, state, cooldown, later damage) and relays a tiny message: who + where / who + state.
2. Every client owns the same play functions; the caster plays at once (no wait for the round trip), others play when the relay arrives.
3. Timing inside an effect is an animation marker ("Fire", "Explosion") plus task.delay offsets (0.4 s blast to impact), not per-frame code.
4. Templates in ReplicatedStorage; emitters disabled; burst count stored in Rate and fired with Emit; loops toggled by Enabled; type stored as an attribute on the emitter.
5. Cleanup: one-shot parts get Debris:AddItem(lifetime long enough for particles and sound); persistent per-character VFX installed once per client and reused.
6. Relay only to players in range (100 studs) to save bandwidth.

## Not read / uncertain
- No spoken explanation (captions blocked); reasoning is from code comments.
- The end of the transformation server script (the relay call and whether it uses FireAllClients or a radius loop) and how late joiners see an active transformation were not read.
- Emitter properties of ArmVFX, ImpactPart and TransformVFX were never shown.

## Frames kept (frames/)
t_02-15_laser_impact, t_02-37_laser_local_settings, t_02-50_laser_helpers_emitall_playimpact, t_03-40_laser_mousehit_torso_facing, t_04-22_laser_marker_fire_and_transform_install, t_04-37_laser_server_radius_and_client_receive, t_06-36_transform_explosion, t_08-14_transform_local_settransformed, t_08-36_transform_settings_and_server, t_09-12_transform_variants.
