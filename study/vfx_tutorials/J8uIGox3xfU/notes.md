# T16 - Twist VFX - Stylized Explosion VFX Tutorial (J8uIGox3xfU, 16:34)

Studied 2026-11-24 from captions plus frames: 7 keyframe sheets (1 / 8 s), 25 full-resolution Properties-panel crops, 10 curve-editor crops, a texture-browser strip (10 crops), a 3 fps intro sheet and a 15 fps burst of one finished explosion. Kept frames in `frames/`.
Labels: **S** spoken, **O** observed, **I** inferred. Same author and tool set as T15 (ZonitoVisuals texture library, VFX Forge emit/curve panels).

## What it builds
A stylised orange-red fire explosion made only of ParticleEmitters on one Attachment (16 emitters), emitted once. Made for someone's game; not given away (S).
Result (O, 15 fps burst): frame 1 = a compact white-orange core with thin glowing rings orbiting it; by +0.07-0.13 s fire flipbooks fill a sphere; +0.2-0.27 s full-size ball of cellular orange fire with dark smoke between the cells and grey wind wisps round the outside; +0.33-0.47 s fire burns out leaving dark smoke and ember sparks; +0.5-0.9 s only small embers drifting; gone ~0.95 s. The 0.03 s flash is too short to catch at 15 fps.

## Workflow order (O, S)
1. Flash (0.03 s) + a slightly longer star under it for a "one-two" (0:30-1:20).
2. Fire specks shot out in a ring with high speed + drag (1:20-2:40). He says he did this backwards: start with the explosion shape, then the outer specks (S).
3. Fireball centre (one particle, low speed, FacingCamera) -> smoke copy (black, under) (2:40-4:08).
4. Refine textures: swap fire with a flat bottom; outside ring texture (4:08-5:10).
5. Movement details: off-centre ember specs, flashing specs, realistic smoke, vertical streaks (5:10-9:40).
6. Glow, shockwave ring (9:39-12:13).
7. Wind (small many + big few), wind shockwave, rainbow flare, embers; scale the whole effect up at the end (12:13-15:40).

## Layers
| # | Layer (name on screen) | Texture rbxassetid | Orientation / shape | Key properties | Lifetime |
|---|---|---|---|---|---|
| 1 | Flash "Impact432" | 11037770108 (spiky starburst, solid centre) | FacingCamera | white; LightEmission 0, LightInfluence 0; ZOffset 2; size grows | 0.03 (S 0.03-0.05) |
| 2 | Star "Star102" | 17391818367 (thin 4-point star) | FacingCamera | Color 255,173,126; ZOffset 1.8; size curve flipped (shrinks) | 0.1 |
| 3 | Fire specks "Flame Burst" | 11852978685 (4x4 fire flipbook) | VelocityParallel, SpreadAngle 180,180 (ring/sphere) | Speed 40 then random 30-50; Drag 10; Flipbook Grid4x4, OneShot, BlendFrames on | 0.4-0.7 |
| 4 | Fireball centre "Fire25" | 16849232483 (after a swap) | FacingCamera | Speed 15; Rotation -360..360; Size ease-out 0 to 7.5; Brightness 10; Color 255,97,69; LightEmission 0; ZOffset -0.1 | 0.4-0.7 |
| 5 | Outer fire ring "Fire125" | 122954463046434 | FacingCamera | LightEmission 0.2; Speed ~15.75; ZOffset -0.1; smaller, shoots further; transparency dragged up at the end | 0.4-0.7 |
| 6 | Smoke "Grey Smoke 11" | 108277848397127 | FacingCamera | copy of fire; Brightness 0 (renders dark/black); Color 255,97,69; ZOffset -0.25 (under all); transparency raised "not pitch black"; size ease-out; lasts a bit longer than fire | 0.4-0.7+ |
| 7 | Ember specs "OffCentered Spec 79" | 15394196527 (dot off the centre) | FacingCamera | Brightness 25; Color 255,97,69; size shrinks; low speed, low drag; random rotation removed "so they all rise"; transparency fade-in | 0.6-1 |
| 8 | Flashing specs "Blurred Spec 17" | 14582794847 | FacingCamera | Brightness 10; size curve with random bumps; Speed 30-50 (S 35-50); Drag 7; EmitCount 10; lifetime and size widely randomised | 0.6-1.2 |
| 9 | Realistic smoke "fine-smoke4" | library | FacingCamera | a little, for texture variety | - |
| 10 | Vertical streaks "Bright Stylized Vertical Smoke" | 135595638778407 | VelocityParallel | Rotation -90 (points outward); Squash -0.25; Speed 36-60; Size 3.6; Brightness 0; transparency raised (was "really opaque") | 0.6-1.2 |
| 11 | Glow "Blurred Spec 8" | 187823474 (soft radial blob) | FacingCamera | Speed 0; Size constant; Brightness 10; ZOffset 2 "pretty high"; transparency V-shape (in then slow out, low point moved left); subtle | 0.8 (S 0.8-1) |
| 12 | Shockwave ring "Glowing Thin Fading Gif" | 119057920510209 (flipbook of thin rings) | FacingCamera | Brightness 20; ZOffset 4; Size ease-out 0 to 15 ("grow more at the start"); transparency raised; random rotation | 0.8 |
| 13 | Small wind "Wind Details" | 15556415618 | VelocityPerpendicular, SpreadAngle 180,180 | emit 5; size randomised a lot; Rotation -360..360; RotSpeed -20..20; Speed 0.002; ZOffset 4 | 0.8 |
| 14 | Big wind "Wind44" | library | VelocityPerpendicular | emit 1-2; RotSpeed -40..40 | 0.8 |
| 15 | Wind shockwave "LE Wind Shockwave" | 15502009312 | FacingCamera (perpendicular looked wrong at its size) | white; LightEmission 1; Brightness 20; size more linear, sped up; ZOffset 4 | ~0.5 |
| 16 | Flare "Rainbow6" | 96288653875185 (chromatic ring) | FacingCamera | LightEmission 1; Brightness 10; Color 255,97,69; Size ~21; very transparent | 0.8 |
| 17 | Embers "small ember specs" | 88848729824097 | FacingCamera | Brightness 10; ZOffset 0.1; sped up; fade with the rest | 0.7-1 |

## Textures (O, S)
- All from the ZonitoVisuals library: white/greyscale shapes on transparent, coloured by Color 255,97,69 (fire) or 255,173,126 (star). Fire bodies are 4x4 flipbooks (Flame Burst, Simple Glowing Flame Disperse); the library also has pre-coloured orange/blue/red fire sheets he did not use.
- Flash texture must be "full on the inside" so it covers the effect; textures with holes look wrong over particles (S).
- Fire textures need "natural contrast" inside; very white fire looks flat (S). He swapped a fire texture that was "flat on the bottom" (S).
- Prefers spec shapes that are not perfect circles (cubes etc.) (S); avoids textures with a black background for specs (S).
- Off-centre spec textures + rotation/shrink give embers an orbiting drift with no extra code (S).
- Vertical streak textures suit explosions that emit in all directions (S).
- Mixing realistic and stylised textures: be careful; he likes "a bit of a realistic texture" in his (S).

## Property values seen (summary)
| Property | Values |
|---|---|
| Lifetime | flash 0.03; star 0.1; fire 0.4-0.7; specs 0.6-1.2; glow/shockwave/wind 0.8 |
| Speed / Drag | ring specks 30-50 with Drag 10; flashing specs 30-50 Drag 7; vertical streaks 36-60; fireball 15; glow 0; wind 0.002 |
| SpreadAngle | 180,180 for every emitted-outward layer |
| Brightness | 0 smoke and streaks (dark), 10 fire/glow/flare, 20 rings, 25 embers |
| LightEmission | 0 on most; 0.2 outer fire; 1 on white wind shockwave and flare |
| ZOffset | smoke -0.25, fire -0.1, embers 0.1, star 1.8, flash and glow 2, rings/wind/flare 4 |
| Flipbook | Grid4x4, OneShot, BlendFrames on (fire) |
| Size curves | ease-out presets 0 to 7.5 (fire), 0 to 15 (rings, wind); shrink for star and embers; random bumps for flashing specs |

## Motion and timing techniques
- Explosion = fast out, fast stop: high Speed + high Drag. Spoken: a common beginner mistake is no drag and slow speed, so it "doesn't really look like an explosion".
- Randomise speed so the burst is not a perfect sphere (S).
- Centre particles that barely move use an ease-out SIZE curve (grow fast, then settle) "same principle" as drag on moving ones (S).
- VelocityParallel + 180 spread looks 3D; FacingCamera emitted as a circle "ends up looking super flat" (S).
- Smoke lives a little longer than flame; embers match smoke life; glow lives longest (0.8-1) because its tail is barely visible (S).
- Random lifetime "a lot" on flashing specs so they do not flash together (S).
- Fire bodies animate by OneShot flipbook; no scripts at all in this video (O).

## Scripting
None. Emitted with the VFX Forge EmitCount attribute (EmitCount 10 visible on the flashing specs) (O). Emission timing, clean-up and replication not covered.

## Tips spoken (paraphrased)
- Explosion = a flash, then debris shooting out; build the main shape first, specks after.
- Always add drag to outward bursts.
- Smoke should be visible but never pitch black; layer it under everything.
- Glows over everything are "a really easy way to make it look better"; keep them subtle.
- Shockwave rings: subtle, do not overpower; randomise rotation if used in a game.
- Wind: randomise size a lot ("wind is, you're going to notice it"); rotate slightly (-20..20), not obviously.
- Mix in a few larger wind textures; some effects do not want wind at all, try and remove.
- Embers: be careful in stylised effects, they can stick out.
- After adding layers the impact can get buried; scale the whole effect up.

## What this fixes in our v11 approach
- **Textures**: flipbook fire sheets, solid-centre flash, off-centre specs, soft radial glow, thin ring flipbook, chromatic flare: each a designed shape, white and tinted. No noise fields.
- **Settings**: Drag 7-10 with Speed 30-50 for bursts; lifetimes 0.03 / 0.1 / 0.4-0.7 / 0.8 by job; Brightness 0 for dark smoke, 10-25 for fire and embers; ZOffset ladder -0.25 to 4.
- **Layers**: 16-17 emitters, each with one job (flash, star, specks, core, ring, smoke, embers, flashing specs, real smoke, streaks, glow, ring, wind x2, wind ring, flare, embers).
- **Motion**: speed + drag, ease-out size curves, flipbooks, off-centre rotation, size bumps; zero per-frame code.

## Uncertain / not read
- Exact transparency NumberSequences (only described: V-shape glow, fade-ins).
- Texture of layer 4 before the swap; the realistic smoke settings; Wind44 texture id; emit counts of most layers (only EmitCount 10 on Blurred Spec 17 read).
- Flash LightEmission: read 0 at 0:59; he may have changed it later.
