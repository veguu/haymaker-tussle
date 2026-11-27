# T09 - Hazaze - How to SYNC VFX with your Animations in Moon Animator (RKX4zPPAsAA)

- 6:50, 1920x1080 60 fps. No YouTube captions, but the video has burned-in subtitles of everything he says; those were read from the frames. Studied 2026-11-24.
- How: keyframe-only contact sheets (4 sheets, ~120 keyframes, subtitles readable), full-resolution crop of the Properties panel, two crops of the tip-1 subtitle.
- Labels: **Spoken** (burned-in subtitles, paraphrased), **Observed** (picture), **Inferred** (mine). Examples come from his game's moves (Molten Slashes, Frigid Rush).

## Method (Spoken, in order)
1. In Moon Animator 2, open the file menu (three dots) and enable "Animation Events". Events sit on the timeline; when the scrubber passes one, it runs the code inside, so VFX play back in real time while you animate (0:22-0:44).
2. Double-click an event, go to "Code Begin": this code runs when the event fires (0:55-1:03).
3. The code (also in the description): loop `pairs(path:GetDescendants())`, and for every ParticleEmitter call `Emit(particle:GetAttribute("EmitCount"))` (1:06-1:39). Example path `workspace.ScorpionMoltenSlashesVFX.Dash1`.
4. VFX Suite (paid, ~$5) adds the EmitCount (and EmitDelay) attributes to emitters the first time you emit them; a free emit plugin is the alternative (1:41-1:55).
5. To make it work, only the first line's path changes: point it to the folder/attachment holding the emitters (1:56-2:12). If nothing happens, check the Output window; fix errors yourself first (2:17-2:28).
6. Animation events can do more (tween light sources, impact frames) but emitting particles is the most useful (2:31-2:39).

## His VFX setup for an animation (Spoken + Observed, 2:41-3:47)
- Rig centred at (0, 3, 0) with orientation (0, 0, 0) to keep things organised.
- Duplicate the HumanoidRootPart as the "VFX root"; all attachments (which hold the particles) go under it. It can be transparent; it lines up with the character's HumanoidRootPart in game.
- Particles are organised into attachments so their positions are easy to adjust inside Moon Animator; attachments made visible while editing.
- Move events along the timeline to re-time when particles emit (or add `task.wait(n)` inside an event).
- Because attachments are relative to the VFX part, in game it is easy to clone and weld that part to the player.
- If particles should not play from a fixed attachment: clone them and parent them to the weapon (e.g. a kunai: the star emits on the kunai) inside the event code (3:38-3:51).
- In game, either type it all out (emit, wait, emit) or use Roblox animation events; Moon Animator exports the events (not the code inside); then use `AnimationTrack:GetMarkerReachedSignal()` to sync particles to the animation (3:56-4:46, with the Roblox docs article).

## Real property values (Observed, 1:46, emitter "Dots" under Slash1 of Molten Slashes)
Brightness 15; Color orange ColorSequence; LightEmission 1; LightInfluence 0; Orientation FacingCamera; Size NumberSequence; Squash 0; Texture rbxassetid://12942158384; ZOffset 0; EmissionDirection Front; Shape Box, ShapeInOut Outward, ShapeStyle Volume; FlipbookLayout None; Acceleration 0,0,0; Drag 5; LockedToPart off; TimeScale 1; VelocityInheritance 0; WindAffectsDrag off; attributes EmitCount 10, EmitDelay 0. (Size and Transparency are sequences; their keys were not shown.)

## Tips for the game side (Spoken, 4:57-6:00)
1. Always play VFX on the client (more performant and smoother).
2. Put all particle-emitting functions in one module so you do not repeat yourself; `require()` it when playing VFX.
3. Do not send more information than necessary to the client (network performance); do not send a message every time a particle needs to be emitted. Frigid Rush plays a sequence of particles on the character and the victim once it lands: do NOT fire one remote per hit; send all the info ONCE when the hit lands and let the client play it out (emit a particle, wait, emit a particle).
4. (Most important) Always search before asking questions; self-sufficiency over temporary advice.

## What it means for timing (Inferred)
- VFX timing is authored in the animator, on the same timeline as the poses, with one event per burst; the same marker names are then used in game.
- The VFX root mirrors the HumanoidRootPart, so positions authored in the animation match in game.
- One remote per hit, client expands it into the full timed sequence.

## Not read / uncertain
- Size/Transparency keys of the emitters; the second half of the attribute list beyond EmitCount/EmitDelay.
- Frame numbers of events on the Moon Animator timeline were not legible.

## Frames kept (frames/)
t_00-44_scrubber_fires_event, t_01-29_event_code_emitcount, t_01-46_dots_emitter_properties_and_tip1, t_02-06_path_to_slash1, t_03-06_rig_root_attachments, t_03-43_clone_to_kunai_code, t_05-49_send_hit_info_once.
