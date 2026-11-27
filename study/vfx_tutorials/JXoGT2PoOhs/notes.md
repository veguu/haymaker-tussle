# T12 - Ampro (channel name "Arro" in the captions) - Roblox VFX Tutorial Part 2: slash and hit (JXoGT2PoOhs, 18:29)

Studied 2026-11-24 from captions plus frames: 6 keyframe sheets (1 / 10 s), 36 full-resolution Properties-panel crops, 4 inserted-graph crops, a 12-crop viewport grid of the per-layer showcase (mostly missed: particles are too short-lived for spot samples), a 10 fps burst of the finished effect. Kept frames in `frames/`.
Labels: **S** spoken, **O** observed, **I** inferred. Video is 1724x1080; part of the recording lost its popups (property popups and graphs were edited back in as screenshots) (S).

## What it builds
A pale-cyan/white sword slash around a dummy plus its hit: "really just eight textures" (S). About 10 ParticleEmitters on two attachments: `MainSlash` (slash, slash winds, winds) and `Hit` (dots, shards, light). Explosion was planned but cut for time (S).
Result (O, 10 fps): a white-hot crescent (flipbook) sweeps round the dummy in ~0.3 s with thin pale-blue wind rings spinning around it; the hit at the slash tip is one long bright streak along the slash direction that breaks into thin line shards flying both ways along that line plus a few floating dots; all gone by ~0.8 s.

## Workflow order (O, S)
1. Part, raised a little so the bottom of the VFX is visible; attachment `MainSlash`.
2. Main slash emitter (flipbook, one-shot) 2:16-4:35.
3. Slash wind, then a duplicate in blue for layering 4:38-6:55.
4. Winds 1-3 (crescents spun like the slash wind, slightly lower spread) 7:05-9:10. Compare with his reference slash: "pretty darn similar".
5. Hit attachment: dots 9:41-12:24, shards 12:24-14:50, shards1 + white backing copy, then the light flash 14:55-16:40.
6. Move the hit attachment forward, set LightEmission 0 on hit layers, compare with the original 16:40-17:30.

## Textures (ids from the video description; look from the result frames and captions)
| Name | rbxassetid | What it looks like / does | Label |
|---|---|---|---|
| Slash | 13805841956 | 4x4 flipbook (Grid4x4, OneShot) of a white crescent sweep with a bright leading edge; reads as the white-hot crescent | O (layout), I (shape from result) |
| SlashWind | 16009567511 | thin wispy wind ring / crescent of fine lines; the pale rings spinning round the dummy | O, I |
| Wind1 | 13832097149 | "a basic crescent texture"; Wind3 is the same texture in white | S |
| Wind2 | 14858385745 | another crescent, "slightly different texture than wind one" | S |
| Dots1 | 14111878332 | a bunch of small dots, slightly off the texture centre, so rotation makes them swing round a pivot | S, O |
| Light | 16010390262 | used as "a really big shard" squashed into a long line: the bright streak of the hit | S, O |
| Shards | 16010204912 | thin line shards (slivers); with VelocityParallel they read as streaks breaking off the flash | S, O |
| Shards1 | 13802469635 | "a typical shard texture" with a slight angle | S |
Source: toolbox/library ids he spent "many hours" finding (S); none drawn in the video.

## Layers
| # | Layer | Attachment | Texture | Key properties (O unless marked) | Lifetime |
|---|---|---|---|---|---|
| 1 | Slash | MainSlash | 13805841956 | VelocityPerpendicular; FlipbookLayout Grid4x4, FlipbookMode OneShot ("make sure", it reverted to Loop); Size 7; Rotation -90; RotSpeed -400; Speed 0.01-0.001 (S: "should be like 0.1", "0.001", he left 5 by mistake for a while); Brightness 6; LightEmission 1; LightInfluence 0; white | 0.4 |
| 2 | SlashWind (white) | MainSlash | 16009567511 | VelocityPerpendicular; Brightness 6; LightEmission 1; LightInfluence 0; Size curve ease-out 0 to ~9.5 (12 points, envelope 1); Rotation -360..360; RotSpeed -500..-300 ("variation in spin speed"); Speed 0.1/0.001; SpreadAngle 10,10; Transparency 0 -> ~0.6 at 0.2 -> ~0.88 at 0.45 -> 1; Emit 4 | 0.4-1.2 |
| 3 | SlashWind (blue copy) | MainSlash | 16009567511 | same, Color 184,224,255 | 0.4-1.2 |
| 4 | Wind1 / Wind3 (white) / Wind2 | MainSlash | 13832097149 / 14858385745 | same spin as slash wind; SpreadAngle 8,8; Speed 0.001; Brightness 6; LightEmission 1; Color 207,228,255 on one; Transparency starts at 1 (invisible), dips to ~0.75 near 0.27 of life, back to ~0.88 at 0.45, 1 at end (so it "appears at the radius of the slash" instead of expanding); Emit 2 | 0.4-1.2 |
| 5 | Dots | Hit | 14111878332 | FacingCamera; Squash a little (ovals, not perfect circles); EmissionDirection Left; Shape Box, ShapeInOut InAndOut (both directions); Speed -50..50; SpreadAngle 15,15; Drag 3; Rotation -360..360; RotSpeed -50..50; Size curve shrinks back at the end | 1-1.2 |
| 6 | Shards | Hit | 16010204912 | VelocityParallel; Rotation 90 (to point along travel); RotSpeed 0; Speed -50..50; SpreadAngle 0 (S: gives the "dissolving" of the flash into specks); Size and Squash NumberSequences; InAndOut | 1-1.2 |
| 7 | Shards1 + white copy | Hit | 13802469635 | as Shards with SpreadAngle 12,12; copy set to white and more transparent "like a background colour, backing up the main shard"; LightEmission 1 then 0 | 1-1.2 |
| 8 | Light (flash) "Shards2" | Hit | 16010390262 | VelocityParallel; Speed ~0.01; Size up; Squash NumberSequence "more squashed", making the line longer; Color 181,219,255; Brightness 6; LightEmission 0 (so the colour is not "overwhelmed by white"); very short lifetime "so it acts more like a flash" | very low (not read) |

## Property values seen (summary)
| Property | Values |
|---|---|
| Lifetime | slash 0.4; winds 0.4-1.2; hit particles 1-1.2; flash very short |
| Speed | 0.001-0.1 for perpendicular slash/winds; -50..50 for hit particles with InAndOut |
| RotSpeed | -400 slash; -500..-300 winds; -50..50 dots; 0 shards |
| Brightness / LightEmission | 6 everywhere; LightEmission 1 on slash layers, 0 on hit layers |
| SpreadAngle | 10 / 8 winds; 15 dots; 0 shards (line); 12 shards1 |
| Drag | 3 on dots (also shown 0 vs 3 to demonstrate) |
| Colours | white; 184,224,255; 207,228,255; 181,219,255 (pale blues) |

## Motion and timing techniques
- Slash sweep = OneShot flipbook + RotSpeed on a VelocityPerpendicular particle (O, S).
- Spin variation: RotSpeed as a range (-500..-300) so not every wind ring spins the same (S).
- Wind rings fade IN (transparency starts at 1) so they appear at the slash radius instead of growing from the centre (S).
- Off-centre dot texture + rotation = particles appear to orbit a pivot; shrinking size makes them pull back: "randomized movement when in reality it doesn't" (S).
- Shard "dissolve": SpreadAngle 0 + VelocityParallel + InAndOut + Speed -50..50 makes the flash split into small streaks along one line (S).
- Squash curve stretches the flash into a long line (S).
- Duplicate a layer in a second colour (white + pale blue) for layering instead of one flat colour (S).

## Scripting
None. Uses an emit-count plugin (Emit/Delay/Duration panel; S: "any emit count thing works", mentions one in the toolbox) and a curve plugin (Points/Min/Max/Env generator, Copy/Paste of Color/Size/Transparency/Squash) (O).

## Tips spoken (paraphrased)
- Set FlipbookMode to OneShot; Studio reverted it to Loop by itself.
- With VelocityPerpendicular keep speed very low (0.1 or less) or it flies off.
- LightInfluence 0 / LightEmission / Brightness "based on how realistic you want it"; he went bright and flashy because the reference was.
- Name every emitter so you do not mix them up.
- The hit is "honestly just a bunch of dots and shards"; a little squash makes dots look natural.
- Compare against your reference at the end (he did, side by side).

## What this fixes in our v11 approach
- **Textures**: the slash body is a 4x4 one-shot flipbook of a drawn crescent sweep, not a static noise sheet; the hit is made of clean line shards and dots.
- **Settings**: Brightness 6 + LightEmission 1 for the glowing slash, LightEmission 0 on the hit so its pale-blue colour reads; RotSpeed ranges; Speed 0.001 perpendicular.
- **Layers**: 8 textures, ~10 emitters, each duplicated in a second tint for depth.
- **Motion**: flipbook + RotSpeed + curve-shaped size/transparency/squash; the hit's "break apart" comes from SpreadAngle 0 + InAndOut, not code.
- **Swing vs hit**: built as two separate attachments (MainSlash and Hit), matching our rule that swing and hit VFX are separate.

## Uncertain / not read
- The flash lifetime and exact Size/Squash sequences of the hit layers; emit counts of hit layers.
- The exact look of each texture in isolation: the per-layer showcase particles were too brief to catch with spot frames; descriptions are from captions + the combined result.
- Final slash speed value (spoken 0.1, 0.01 and 0.001 at different moments).
