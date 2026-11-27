# T07 - xulvil - Purple Explosion timelapse (1YbRn20yVxo)

6:42, 1920x1080 30 fps, no narration, no captions. Studied 2026-11-24 (analyst B).
Passes: 4 contact sheets (1 frame / 5 s); Properties title bar tiled every 2 s (whole video, gives the build order);
12 Properties-panel tiles (8 crops each, ~every 4 s through every layer window); 2 curve-plugin tiles; emit-panel tile;
Texture Library dialog crops; final Explorer crop; 15 fps sheet of the final emits.
Labels: **O** = observed on screen, **I** = inferred.

## Workspace and tools (O)
- Effect = Part `impact` (Transparency 1, Plastic) > Attachment `mid` (Visible off, CFrame 0) > 10 ParticleEmitters, all `Enabled = false`.
- Plugins on screen:
  - **Texture Library** plugin (dialog: categories Artists, Beams/Trails, Flipbooks, Statics > StaticEffects / StaticCircles / StaticImpact / StaticGround / StaticSwirl / StaticSpecs / StaticText; thumbnails named Impact19, Impact189..202, Spec2..Spec29; buttons Insert / Replace; shows Texture ID and "Artist @"). Every new layer starts by opening it (0:05, 1:35, 2:45, 4:35, 5:40). Textures are **white/grey shapes on transparency**, colour comes from the emitter.
  - **Emit panel** (top left): `Emit: N`, `Delay: 0`, `Duration: 0`, Emit button. It writes attributes on the emitter (smoke5 shows Attribute `EmitCount = 9`). Bottom-right settings: "(0) EmitCount (1) EmitRate", Emit Repeat Timer 1, Trail Prev. Speed 3, Trail Spin Radius 5, Emit Sounds.
  - **Curve / Sequence plugin** (top middle): Bezier curve with 2 handles, `Points: 12`, `Min`, `Max`, `Env`, plus a **Sequence Copier** (Copy / Paste of Color, Size, Transparency, Squash between emitters) and an "apply / enter size" box. Size NumberSequences are generated with it (12 keypoints), not typed.
- Preview loop: select Attachment `mid`, press Emit, look, select a layer, tweak, repeat (the title bar flips to `Attachment "mid"` ~40 times).

## Build order (O, from the title bar every 2 s)
| Time | Layer | Note |
|---|---|---|
| 0:00-0:08 | Part `impact`, Attachment `mid` | setup |
| 0:10-0:45 | circle1 | first layer: ring; colour set to #7C40FF at 0:20 |
| 0:46-1:05 | Circular Smack | 2nd ring texture (flipbook); multi-select edits with circle1 |
| 1:06-1:30 | Impact19 | starburst flash; edited together with the rings (3 items) |
| 1:38-2:38 | Spec2 | sparkle specks; speed/spread iterated |
| 2:40-2:50 | Spec23 | duplicate of Spec2 with new texture (I: renamed to `spec2` later; Spec23 is not in the final list) |
| 2:52-3:30 | spec2 | second speck layer, Rotation 0 |
| 3:32-4:10 | smoke5 | dark smoke, flipbook |
| 4:12-4:26 | smoke4 | smoke pushed sideways (EmissionDirection Right) |
| 4:38-4:58 | smoke1 | longer, darker smoke behind |
| 4:52-5:42 | circle1, Impact19, Circular Smack, spec2, Spec2 | **second pass: tweak earlier layers after seeing smoke** |
| 5:44-6:14 | lightning1 | lightning arcs |
| 6:18 | lightning3 | 8x8 flipbook lightning |
| 6:25-6:40 | final emits, last Spec2/smoke1 check | |

Final Explorer (O): mid > Spec2, Impact19, lightning3, lightning1, smoke4, smoke1, spec2, circle1, Circular Smack, smoke5 (10 emitters).

## Layers (final values, O unless marked)
Common to all: EmissionDirection Top (smoke4 Right), Enabled off, Rate 15 (unused, emit-driven), RotSpeed 0, Shape Box / Outward / Volume, LightInfluence 0, Squash 0, TimeScale 1, LockedToPart off, VelocityInheritance 0, Delay 0, Duration 0.

| Layer | Job | Texture id | Orientation | Bright. | LightEm. | Lifetime | Speed | Spread | Rotation | Accel / Drag | ZOffset | Flipbook | Emit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| circle1 | expanding ring shell | 14000237845 | VelocityPerpendicular | 5 then 6 | **-1** | 0.4 then 0.3 | 0.01 | 360,-360 | -360,360 | 0 / ? | 0 | ? | 3 |
| Circular Smack | 2nd ring shell | 18140248952 | VelocityPerpendicular | 6 | 0 then 0.4 | 0.3 then 0.4 | 0.01 | 360,-360 | -360,360 | 0,0,0 / 0 | 0 then **0.2** | Grid4x4 OneShot | 3 |
| Impact19 | white starburst flash | 16892242416 | VelocityPerpendicular | 6 | 0.6 | 0.4 | 0.01 | 360,-360 | -360,360 | 0,0,0 / 0 | 0 | None | 3 |
| Spec2 | sparkle specks | 16878183760 | FacingCamera | 3 then 5 | 1 | 0.4,0.8 then 0.5,0.8 | 50,85 then 100,150 then 75,125 | 90,90 then 360,-360 | -360,360 | 0,-25,0 / 7 | 0 | None | 9 |
| spec2 | 2nd specks | 14960943986 | FacingCamera | 5 | 1 | 0.5,0.8 | 75,125 then 65,100 | 360,-360 | **0** | 0,-25,0 / 7 | 0 | None | 9 |
| smoke5 | dark smoke | 70915577071628 | FacingCamera | 5 then 1.5, 3, **0.2** | 1 then 0 | 0.5,0.8 | 65,100 | 360,-360 | -360,360 | 0,0,0 / 10 | -1 | Grid4x4 OneShot | 9 |
| smoke4 | sideways smoke | 109618451107946 | FacingCamera | 0.2 | 0 | 0.5,0.8 | 65,100 then 75,135 | 25,180 (dir Right) | -360,360 | 0 / ? | -1 | Grid4x4 OneShot | 9 |
| smoke1 | back smoke | 14291927024 | FacingCamera | 0.2 | 0 | 0.9 | 65,100 | 360,-360 | -360,360 | ? | -1 then **-1.4** | ? | 9 |
| lightning1 | lightning arcs | 17005474307 | FacingCamera | 5 | 1 then 0 then 0.4 | 0.5,0.8 | 75,125 | 360,-360 | -360,360 | ? | -0.6 | ? | 9 |
| lightning3 | lightning flipbook | 15742179465 | FacingCamera | ? | ? | 0.3,0.5 | 75,125 | 180,180 (partly read) | -360,360 | 0,0,0 | -0.6 | **Grid8x8** OneShot | 4 |

Colour: purple ColorSequence on every layer; circle1 set to HSV 259/191/255 = RGB 124,64,255 = **#7C40FF** at 0:20 (O). Other layers' sequences not opened (I: same purple pasted with the Sequence Copier).

Size sequences (curve plugin, 12 points; O for the numbers, I for which layer):
- 0:10-1:00 (circle1, Circular Smack): ease-out curve, Min 1 -> Max 10, then 15, then **19** (fast growth, slow finish).
- 1:10-3:10 (Impact19 then specks): Min 16 -> 22 -> **25**, Max 0, near-linear curve (I: starburst starts 25 studs and shrinks to 0). Spec2 Size was typed as 1 at 1:43 (O).
- 3:45-4:30 (smoke5/smoke4): ease-out Min 1 -> Max 7.4. 4:45-5:00: Max 15 (smoke1, I). 5:15: Max 17, 5:30-5:45: Max 25 (re-tweaks of rings, I). 6:00-6:15 (lightning): Min 1 -> Max 6.
- Transparency sequences exist on smoke5/smoke4/smoke1 (`<NumberSequence>`) but were never opened on screen.

## Textures (O from the Texture Library thumbnails and the final frames)
- All from one plugin library, not drawn in the video. White shapes on alpha; colour, glow and darkness come from Color, Brightness, LightEmission.
- Impact19: solid white spiky starburst, hard sharp points, no gradient noise.
- StaticCircles / Impact189-202: thin rings, ringed bursts, radial streak bursts; Circular Smack is a 4x4 flipbook ring.
- Spec2..Spec29: tiny dots, 4-point stars, short dashes, soft blobs.
- Smoke: 4x4 flipbook puffs (smoke5, smoke4). Lightning: single image (lightning1) and an 8x8 flipbook (lightning3).

## Motion and timing (O for the 15 fps sheet; the video is sped up so real seconds are not readable)
Each emit reads as 3 beats in ~3 timelapse frames:
1. Flash: white-blue starburst + tiny bright ring at centre + first sparkles.
2. Shell: a sphere of thin purple rings (circle1 + Circular Smack: VelocityPerpendicular with SpreadAngle 360 and Speed 0.01 = rings at random orientations around one point, growing with an ease-out size curve), lightning arcs inside.
3. Linger: dark purple smoke puffs (Brightness 0.2, ZOffset -1 to -1.4 so they sit behind) with sparkles falling (Accel 0,-25,0, Drag 7) and lightning scraps.
- No scripts, no tweens, no meshes, no beams: motion = speed + drag + gravity, ease-out size curves, flipbooks OneShot, Rotation -360..360 random start.
- Bright layers: Brightness 5-6 with LightEmission 0.4-1. Smoke: Brightness 0.2, LightEmission 0 = dark, opaque contrast behind the glow (value contrast without any black texture).
- circle1 uses **LightEmission -1** (O; I: keeps the ring saturated instead of washing to white when stacked).

## Iteration (O)
- circle1 Brightness 1 -> 5 -> 6; Lifetime 0.4 -> 0.3; Orientation FacingCamera -> VelocityPerpendicular as soon as the ring was placed.
- Circular Smack LightEmission 0 -> 0.4, Lifetime 0.3 -> 0.4, ZOffset 0 -> 0.2 (pulled forward in the late pass).
- Spec2 Speed 50,85 -> 100,150 -> 75,125; Spread 90,90 -> 360,-360; Brightness 3 -> 5; gravity + drag added.
- smoke5 Brightness 5 -> 1.5 -> 3 -> 0.2 and LightEmission 1 -> 0: the smoke started as a glowing layer and was turned into dark smoke.
- lightning1 LightEmission 1 -> 0 -> 0.4.
- After the smoke went in (4:52-5:42) he went back and raised the ring/flash brightness, ring ZOffset and size max (17, 25): the bright layers were re-balanced against the dark smoke.

## Scripting
None in this video (O). Emits come from the Emit plugin; the emit counts are stored as emitter attributes (EmitCount), which is the usual contract for a runtime emit module (I).

## Not read / uncertain
- Exact Size and Transparency keypoints (only the curve plugin's min/max and shape); Color sequences except circle1.
- Drag/Acceleration for circle1, smoke1, lightning1; lightning3 Brightness/LightEmission; Squash anywhere (0 where seen).
- Which emitter each curve-plugin value was applied to (inferred from the selection at the time).
- Real-time duration of the effect (timelapse speed unknown; lifetimes say ~0.3-0.9 s).
