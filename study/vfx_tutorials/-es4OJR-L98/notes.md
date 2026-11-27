# T19 Jam Pro, Roblox VFX Beam Sphere Tutorial (-es4OJR-L98, 6:28)

Sent by the owner 2026-11-24 with the v12 verdict: "the streaks are too thin and plain. in the reference, they sort of
form like an arrow-like shape, like pressurized water shooting out a hose. i think that would require some complex
beam work." Studied from 1/6 s contact sheets and full-resolution Properties crops; captions were rate-limited (the
video has music, no voice). **O** = observed.

## What it builds
A dome of wispy curved beams (four colour variants: blue, red/green, green): bundles of streak beams that arch from
points on a sphere's surface over to a top point, like fountain or palm fronds, copied round the vertical axis (O).

## Method (O)
1. A Part as a guide sphere (Size 12,12,12, Material ForceField, Transparency 0.75) to place attachments on its
   surface (3:15-5:40).
2. Attachments `top` (0,6,6 in the part) and one on the sphere's surface; a Beam between them (0:45).
3. Texture `rbxassetid://12781821406`: a wispy multi-strand streak (from a texture pack shown at 1:18-1:24).
4. Beam settings, final: Color white (tinted later), LightEmission 1, LightInfluence 1, TextureLength 1, TextureMode
   Stretch, **TextureSpeed 3** (1 at first), Transparency 0 (0.5 at first), ZOffset 0, Attachment0 = surface point,
   Attachment1 = top, **CurveSize0 -3, CurveSize1 -5** (the bow), FaceCamera on, Segments 10, **Width0 1, Width1 0.5**.
5. Several beams per attachment pair, then the bundle duplicated and rotated round the axis to fill the dome (4:41).
6. Recolour per variant (4:24-4:36).

## What it gives us
- The "pressurized water" jet: beams from the fist to the far end, each bowed outward by CurveSize, several copies
  turned round the punch axis, make a spindle (narrow at the fist, swelling, narrowing to the tip). Width tapering
  (1 to 0.5) and a flowing TextureSpeed give the water-jet motion.
- Thick 3D rings: the same bowed beams round a circle read as a bundle with depth, not a flat ring.

Frames: `frames/`.
