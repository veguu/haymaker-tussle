# T13 - YorusDevs - Best AI method for VISUAL EFFECTS (DKJsMwCeQRM)

- 9:09, 1920x1080 30 fps. Captions rate-limited (HTTP 429) on three tries 2026-11-24, so no transcript. The video carries almost all of its content as on-screen cards ("TELL YOUR AI" prompts, labelled code cards, "MY NOTE TO IT" notes), which were read instead. Studied 2026-11-24.
- How: keyframe-only contact sheets (5 sheets, ~150 keyframes), 3 full-resolution crops of the code cards, a 6-frame verification tile.
- Labels: **Observed** (on-screen card or picture), **Inferred** (mine). No **Spoken** lines (no captions).

## What it shows (Observed)
The author's FPS game effects (explosions, auras, fire, ice, gun flashes, a beam "wave", a sword swing) made by an AI agent (cards name "Fable 5.2" and "Opus 5.5") inside Unreal Engine's Niagara, rendered frame by frame to transparent flipbook sheets, and played on ParticleEmitters in Roblox. Big beams ("the waves") are real 3D in Roblox, not flipbooks.

## Pipeline (Observed diagram at 1:02-1:11)
1. A real video as reference (YouTube VFX tutorials; he names softtofuvfx, cghow, xander22 in the description).
2. Built in Unreal Niagara (one script builds every emitter from a spec table).
3. Correct it, again and again (his notes to the AI, e.g. make the noise edges thicker and more emissive and erase the long spikes).
4. Every frame filmed.
5. Flipbook sheets.
6. Roblox Studio.

## Settings and code cards (Observed, read at full resolution)
- **settings.json (1:28):** width 512, height 512, fps 30, frames 50, sub 3, camera pos [-2600, 0, 445] target [0, 0, 330] fov 24, offset [0, 0, 195], bake materials M_BakeBlack and M_BakeWhite, seed 11.
- **Build script (1:39):** 8 layers, each with wide / tall / lift: Smoke 0.6/0.45/1.2; Outer 0.45/0.4/0.75; Inner 0.25/0.22/0.7; Dome 0.05/0.05/0.7; Tongues 0.15/0.15/0.65; Ink 0.5/0.3/0.75; Specks 0.4/0.4/0.7; Flash 0.01/0.01/0.6. Card: "8 LAYERS + 1 EXPLOSION". Layers added in order on screen: +Flash, +Dome, +Tongues, +Specks, +Smoke (outer fire, inner fire listed beside). "About 30 s a run"; "EVERY TAKE KEPT" (keep every take so you can go back).
- **One shader for every particle (2:45-2:56):** tone = 3 flat steps from a light direction ("3 FLAT TONES, LIT FROM ONE SIDE"); edge = shape + lobes + small fbm noise; a 5-colour ramp over life ("IT COOLS DOWN: 5 COLOURS": white and yellow in the middle, then reds); holes from fbm noise that eat the shape away over time ("HOLES EAT IT AWAY": lumpy outline with holes).

## Taste rules on cards (Observed)
| Card | Rule |
|---|---|
| The anime look (3:05) | WEAK = light fades in and out. HITS HARD = full at once, then cut. Prompt: make the light full from the very first frame, then cut it; never fade it |
| Real 3D in Unreal (3:10) | build it in real 3D: lobes, domes and petals, then film one flat picture |
| Flat colours (3:24) | flat anime colours, light that cuts off instead of fading, keep everything moving |
| Black and white trick (3:37-3:57) | film every frame twice, on black and on white; cut it out where the two differ; dark streaks no longer vanish; "clean, on any background" |
| Sheets (4:02) | 16 frames = 1 sheet (4x4); the explosion = 3 sheets; Roblox flips through them (half speed vs real speed compared) |
| The waves (4:25) | the biggest powers are NOT Niagara: 3D in Roblox; note: things need to flash, change, adapt so it looks natural and alive |
| Sub-effects (4:46) | shock rings, dust, wind lines, sparks around the beam; note: sub-effects give the blast a 3D feeling |
| The head (4:54) | 6 glass shields built in 3D (script + Blender) in front of the beam head like an arrowhead; from behind a spiky star (10x slower) |
| Source at the hands (5:05) | no flat end: the beam starts with a burst at the hands |
| Painted textures (5:18) | shields' picture and the ice painted with real brush strokes in his own editor |
| Energy wave (5:24) | shown 4x slower in game |
| Ice wave (5:29) | a crystal in its head, a frozen floor + mist |
| Sword swing (5:34) | trace the blade's tip (red) and guard (blue) and lay the slash between them; shown 10x slower |
| Timing (6:05-6:18) | a loop can't jump: blend its last frames into its first ("NO JUMP. EVER."); the first frame was a warm-up leftover: start every one-shot on its second frame; a new edge every frame so the aura crackles (frames 1, 5, 9, 13 shown) |
| What AI got wrong (6:22-7:30) | aura takes 1-3 were spiky; his note: it should be like noise static, sound waves, not spikes; "you are taking image too literal"; the size bug: Size 12.06 drew 24 studs wide, card says a particle's size is half its width in Roblox, check what it really draws; the aura's feet were under the floor; note: the slash must touch the blade the whole way, there was a gap; Unreal crash-reporter windows had to be closed every single time |
| Cost and verdict (8:13-8:33) | about 30 s a run; most effects 1 or 2 tries; the explosion 8 |

## What this means for us (Inferred)
- The output format is the lesson, not the AI: drawn-looking flipbooks rendered from a real 3D effect, 512 px frames, 16 per 4x4 sheet, 30 fps, alpha from a black/white pair. Our owner's rule is that all art is made in Blender, so the same pipeline would be: build the effect in Blender (Eevee, toon/flat 3-tone shader, colour ramp over life, noise holes), render each frame on black and on white, derive alpha, pack 4x4 sheets, play with ParticleEmitter FlipbookLayout Grid4x4.
- Hit light: full on the first frame, then cut (no fade-in) - matches T05's flash rule.
- Mix flipbook particles with real 3D pieces (meshes for beams, shields) and small sub-effects (rings, dust, wind lines, sparks).
- Loops must be seamless; one-shots skip a dirty first frame; check true drawn size in Studio.

## Not read / uncertain
- No voice; reasoning between cards is not known. The size rule (Size = half the drawn width) is his claim; verify in Studio before relying on it.
- Exact Roblox emitter settings for the flipbooks (Lifetime, FlipbookMode, Rate) were not shown.

## Frames kept (frames/)
t_01-11_pipeline_diagram, t_01-28_settings_buildscript_shader, t_01-45_8_layers_1_explosion, t_03-05_weak_vs_hits_hard, t_03-37_black_white_trick, t_04-03_16_frames_per_sheet, t_04-50_wave_sub_effects, t_05-36_sword_swing_tip_guard, t_06-06_loop_no_jump, t_06-18_new_edge_every_frame, t_06-57_particle_size_half_width, t_07-42_unreal_vs_ingame.
