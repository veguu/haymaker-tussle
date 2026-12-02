# T06 - Narasuna - VFX timelapse: Beams (OKxTVpJh7H8)

38:50, 1920x1080 30 fps, silent. Studied 2026-11-24 (analyst B), cheap pass only: 2 contact sheets (1 frame / 40 s, keyframe decode),
6 Properties-panel crops (5:00, 7:00, 10:00, 16:40, 26:40, 32:00), 2 viewport crops (6:40, 33:20). **O** = observed, **I** = inferred.

## Workspace (O)
Properties docked left, Explorer right; same Sequence Copier / emit / trail-preview plugins as Zonito and xulvil (Copy/Paste of Color, Size, Transparency, Squash, LightEmission, LightInfluence, Brightness; Emit Repeat Timer, Trail Prev. Speed, Trail Spin Radius). Textures chosen in **Studio's own texture picker**, which lists the game's uploaded images by name: "water puff", "Wind Beam 1", "Wind Beam 2", "water beam", "Complex beam 4", "beam1" (I: his own uploads; thumbnails are white/grey smoky or jagged strips, one red/orange fire strip).
0:00-0:40: Discord and an editing app on screen (not studied).

## What it builds (O, sheets)
1. ~1:20-15:20: a blue beam "orb" wrapped round a rig: several Beams bent with CurveSize into loops and an X around the body, then shrunk into a small spinning orb (14:00-24:00).
2. ~16:40-30:00: slash beams (curved strips that sweep along the floor), a magenta vertical beam (26:40).
3. ~30:40-37:20: pink/purple and cyan spark bursts and long thin magenta slash streaks (particles + beams).

## Property values (O)
| Object | Bright. | Colour | LE | LI | Texture | Len / Mode / Speed | Shape | Width0 / Width1 | Other |
|---|---|---|---|---|---|---|---|---|---|
| Beam 2 (4 items, 5:00) | **100** | [0,17,255] | 0 | 0 | 13885661402 (water puff) | ? | CurveSize1 ?, FaceCamera off, Segments 100 | 0.5 / 2 | |
| Beam 2 (4 items, 7:00) | **100** | [0,17,255] | 1 | 0.55 | 16605128909 (water beam) | ? | FaceCamera off, Segments 100 | 2 / 2 | |
| Beam 4 (3 items, 10:00) | 50 | [34,130,255] | 0 | 0.8 | 13885661402 | 3 / Stretch / ? | FaceCamera on, Segments 100 | 0.5 / 0.5 | ZOffset 0.1, Transparency seq |
| Beam "Beam" slash (16:40) | ? | deep blue | ? | ? | ? | 3 / Stretch / **4** | Att0 "1 start", Att1 "1 end", **CurveSize0 -4, CurveSize1 4**, FaceCamera on, Segments 100 | **0.25 / 1** | Enabled off, Attribute **EmitDuration 0.25** |
| ParticleEmitter (26:40, fresh) | - | white | 0 | 1 | default sparkles | - | - | - | Lifetime 5,10, Rate 20, Speed 5 (defaults, before edit) |
| Sparks (2 items, 32:00) | 10 | light blue | 1 | 0 | 15028926161 | - | - | - | FacingCamera, Lifetime 0.15,0.3, Rate 20, Speed 4.219,8.438, Spread 25,180, Drag 2, Enabled off |

## Techniques (O unless marked)
- **Very high Brightness (50-100) on a dark, saturated colour** ([0,17,255]) with LightEmission 0-1 and LightInfluence 0.55-0.8: the beam glows hot without washing to white (I: Brightness multiplies the colour, so a deep blue at 100 reads as a saturated neon).
- Curved beams: two attachments + opposite CurveSize (-4 / +4) give an S/arc; Segments 100 for smooth curves; Width tapering 0.25 -> 1 for a slash shape.
- Motion: TextureSpeed 4 with TextureLength 3 Stretch scrolls the texture along the slash; beams switched on for a set time by an `EmitDuration` attribute (0.25 s) read by the emit plugin (I: and by a runtime module).
- Multi-select editing of 3-4 beams at once (titles show "4 items", "3 items").
- Sparks: 0.15-0.3 s lifetime, drag 2, wide spread (25,180).

## What this adds for our v11 problems
- Beam settings that actually curve and taper (CurveSize, Width0/1, Segments 100), instead of straight beams.
- Brightness far above 1 on saturated colours for neon glow.
- Beam on/off timing as data (`EmitDuration` attribute), not code.

## Not read / uncertain
Most of the 38 minutes (only 6 panels read); textures' exact look beyond the picker thumbnails; Transparency/Width sequences; how the orb spin is made (I: rotating the parent or TextureSpeed); 0:40 editing app.
