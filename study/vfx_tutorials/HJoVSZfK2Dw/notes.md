# T18 - TerKungTH - VFX/ParticleEmitter guide: energy beam (HJoVSZfK2Dw, 25:42)

Studied 2026-11-24. The auto captions are music only ("Heat", "[music]"); the video teaches through BURNED-IN English subtitles with explicit values. Read those from 5 subtitle-strip sheets (bottom 40% of the frame every 7 s, 220 samples), 1 keyframe sheet (1 / 10 s) and 3 full/half-resolution stills. Kept frames in `frames/`.
Labels: **O** observed on screen (subtitle text counts as O, quoted values are his), **I** inferred. Nothing is spoken.

## What it builds
A pink/magenta energy beam between two parts: 3 Beam layers (bright, dark, thin stretched) plus two particle "ends": at the source a flare + impact + circle-impact + wind-impact + specs + sparks stack, at the far end the same recipe a little bigger with SpreadAngle 360. (O)
Result (O, 24:13): a thin white-hot core line with streaks moving along it, a large pink flare/burst at the source with sparks shooting forward, a smaller flare at the far end.

## Tools (O)
- "Ros Particle Editor" and "VFX Studio" plugins. VFX Studio = texture library (All/User/Static/Flipbook; Form, Water, Swirl, Grid, Flare, Ground, Star) with a size-curve generator (Start/End/Envelope, "insert number the range").

## Workflow order (O)
1. Two parts, each with ONE attachment (recommended over two attachments in one part, so the second part can be dragged); move the second part forward. 0:30-1:38
2. Beam: Attachment0/Attachment1, FaceCamera, TextureSpeed, TextureLength, widths, transparency. 1:38-2:50
3. Dark beam layer, then a thin stretched layer. 2:55-4:30
4. A separate attachment for particles "so we can be categorized". 4:33
5. Flare x2 -> impact (+ dark copy) -> circle-impact flipbook (+ second, + dark) -> wind impact (+ dark) -> specs (+ black) -> sparks. 4:46-15:38
6. Second (far-end) attachment: same recipe, bigger, SpreadAngle 360, extra floor-debris flipbook sparks. 15:38-23:07
7. Result 24:08.

## Layers
| # | Layer | Instance | Texture | Key properties (O, values as on screen) | Timing |
|---|---|---|---|---|---|
| 1 | Bright beam | Beam | energy streak strip (id 12402891998 visible at 1:40) | LightInfluence 0; LightEmission 1; Brightness 10; Color = theme; FaceCamera on; TextureSpeed 3-5 ("look like it move fast"); TextureLength sets stretch; Width0/Width1 scale each end; Transparency curve optional "for the details" | continuous |
| 2 | Dark beam | Beam | different texture | LightEmission 0, Brightness 10 (dark layer); TextureLength 0.4-0.75; TextureSpeed 2-3 -> "a little light balance" | continuous |
| 3 | Stretched beam | Beam | changed texture | TextureLength 0.15-0.4; TextureSpeed 2-3 (or same); Width0 = Width1 = 5-7 "perfect straight line" | continuous |
| 4 | Flare 1 | ParticleEmitter | flare (4-point glow) | ZOffset 1; Color theme; FacingCamera; SpreadAngle 0,0; Size start 0, end 0, middle "a bit bigger than beam width" | short |
| 5 | Flare 2 | ParticleEmitter | another flare | FacingCamera; Size middle 3-5 (smaller than flare 1); Squash start 3 -> end -3 | short |
| 6 | Impact | ParticleEmitter | impact streak texture, small flipbook (Grid2x2 seen) | VelocityParallel; Speed 150-400 (later 100-400); SpreadAngle 20,40; Squash start 3 -> end -3 with the middle point close to the start and a bit lower; Size start/end 0, middle 7-10 (a bit bigger than the beam width); Lifetime "very low" 0.05-0.175 | 0.05-0.175 |
| 7 | Impact dark copy | ParticleEmitter | same | LightEmission 0; Color black 0,0,0 | same |
| 8 | Circle impact | ParticleEmitter | circle impact flipbook | VelocityPerpendicular (recommended; FacingCamera also ok); Speed 0.001; SpreadAngle 0,0; Rotation -360..360; FlipbookMode OneShot; Size range 5-6 (bigger than the beam) | short |
| 9 | Circle impact 2 | ParticleEmitter | same | VelocityPerpendicular; SpreadAngle 360,360; Speed 0.001; Size 0 -> 15-20, envelope 7-10 ("gives more energy"); dark copy: LightInfluence 0, Brightness 10, Color black | short |
| 10 | Wind impact | ParticleEmitter | wind-type impact ring | Color white; Transparency start 0.8-0.9 -> end 1 ("so it doesn't get too bright"); Speed 0.001; SpreadAngle 360,360; Size 0 -> 14-16, envelope 7-10; dark copy LightEmission 0, Color black, lower transparency | short |
| 11 | Specs | ParticleEmitter | spec | Color theme; SpreadAngle 35,35 (spread to the front); Speed 65-275 / 75-350; Drag 5; duplicate in black | short |
| 12 | Sparks | ParticleEmitter, VelocityParallel | spark streak | Size start 0, end 0, middle point near the start, value 4-10; Speed 100-600 / 300-? ("very fast ... very powerful energy beam"); SpreadAngle 10,10 to 30,30; "very close setting to spec but spread straight to front" | short |
| 13 | Far-end set | second attachment | same textures | flare ZOffset 4-5, bigger scale, Squash 3 -> -3, more flares; specs VelocityParallel Speed 100-250, SpreadAngle 360,360, Drag 5, black copy; sparks Squash 0..0.5 -> -3, Speed 90-250 / 50-200, SpreadAngle 360; spec/spark flipbook 4x4-8x8 (Grid8x8) "piece of the floor or object broken and sparking out"; transparency 0-0.5 start; rings Size 0 -> 25-30 and 0 -> 20-25, envelope 5-10, VelocityPerpendicular, Speed 0.001 | short |

## Textures (O)
- All from the VFX Studio library: flare/star glows, impact streak flipbooks (small grids), circle-impact flipbooks, wind-impact rings, spec and spark streaks, debris spark flipbooks (4x4-8x8). White textures tinted with the theme colour, every main layer duplicated in BLACK (LightEmission 0) for contrast.

## Property values seen (summary)
| Property | Values |
|---|---|
| Beam | LightInfluence 0; LightEmission 1 / 0 (dark); Brightness 10; TextureSpeed 3-5 bright, 2-3 dark; TextureLength 0.4-0.75 and 0.15-0.4; Width0 = Width1 = 5-7; FaceCamera on |
| Flares | FacingCamera; size 0 -> peak -> 0 (peak slightly larger than beam width); Squash 3 -> -3 |
| Impacts | VelocityParallel; Speed 100-400; SpreadAngle 20,40; Lifetime 0.05-0.175 |
| Rings | Speed 0.001; SpreadAngle 360; Size 0 -> 14-30 with envelope 5-10; wind ring Transparency 0.8-0.9 -> 1 |
| Specs / sparks | Speed 65-350 Drag 5 (specs); Speed 100-600 SpreadAngle 10-30 (sparks) |
| ZOffset | 1 near flares, 4-5 far-end flare |

## Motion and timing techniques
- Beam motion = TextureSpeed (3-5 for "energy", 2-3 for the dark layer) with different TextureLength per layer, so the layers slide at different scales (O).
- Squash curve 3 -> -3 turns a flare/impact from a horizontal stretch into a vertical stretch over its life: a flicker without code (O).
- Size curves 0 -> peak -> 0 with the peak near the start = flash pop (O).
- Very low lifetime needs very high speed (100-400) to still travel (O).
- Rings: Size 0 -> big with an envelope (random variation) (O).
- Every bright layer has a black twin for contrast (O).

## Scripting
None (showcase in Studio). Emission/timing not covered.

## Tips (on-screen text, paraphrased)
- Use two parts with one attachment each so the beam end can be dragged.
- "Make these two width setting has same number value" for a straight beam.
- Flare is "the one important detail for beam" that makes it flashy.
- Wind-impact transparency should be very high (0.8-0.9) so it is not too bright.
- Particle size scale at the attachments "must bigger than beam size".
- First and second attachment use different size scales.

## What this fixes in our v11 approach
- **Beams**: animate with TextureSpeed + TextureLength on 2-3 stacked beams (bright, black, stretched), not per-frame code.
- **Contrast**: duplicate the main particle layers in black (LightEmission 0) under the coloured ones; v11 had no dark layers.
- **Flash shape**: size 0 -> peak -> 0 and Squash 3 -> -3 on flare/impact layers.
- **Layers**: ~12 particle jobs per end (flares, impact, circle impacts, wind ring, specs, sparks, black twins).

## Uncertain / not read
- Exact lifetimes, rates and emit counts of most layers; texture ids (only one beam id glimpsed); the Rate-based vs Emit-based setup (it loops in Studio).
- Some subtitle values were cut at the sheet edge (spark speed second range "300-?").
