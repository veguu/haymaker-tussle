# Turning the 2D wind punch (V13) into 3D: what the library's 3D punches share (2026-11-24)

Owner, on v26: "its impossible to truly copy it since the ref is 2d wheras roblox is 3d ... remake this vfx just using
the general idea of the reference ... rather than relying on a single cone vfx, it would probably be better to have a
thinner, wind-like cone of wind that is sopported by other steak-like partices that run accross the outside sides of
the cone ... review our library for any 3d vfx that look sorta similar".

Board: `Z10_3d_library_wind_punches.jpg`. Rows, top to bottom: V14 windup (0.2-1.2 s), V14 release (1.9-2.4 s),
V23 Roblox fire punch (5.4-6.4 s), V20 UE fighter release (7.45-8.05 s), V21 Roblox white/pale-blue shockwave punch
(6.95-7.55 s).

## What they share

| Trait | Where | What it means for us |
|---|---|---|
| The WINDUP is a thin curved ribbon that follows the fist's path, nothing else | V14 row 1 (a bright blue arc trail on the swing, gone in ~0.2 s) | Windup = a Trail on the fist (+ 2-3 thin beams streaming back), not a mesh |
| The RELEASE body is a thin core along the punch line, never one big shape | V14 (streak bundle), V20 (white streak core), V23 (puffs) | Our cone becomes THIN (about the arm-to-shoulder size), the core only |
| Many long thin streak particles shoot forward ALONG the outside of the core | V23 (orange streaks run past the puffs), V14 (lightning streaks), V20 (needle sparks) | VelocityParallel stretched streak particles emitted on a ring round the cone, flying forward with drag |
| Something wraps round the line to give it 3D volume | V20 (a coil of thin hoops), V21 (thin white arcs snapping round) | Later layer: a few thin arcs round the cone (one at a time, after approval) |
| A soft haze or smoke lingers after the sharp parts are gone | V14, V20, V21 (curling pale wisps) | Later layer: thin wisps that curl and fade |
| Sharp parts are FAST (0.1-0.3 s); soft parts linger (0.5-1 s) | all | Streaks and arcs short; cone and wisps longer |

## The owner's 3D tutorials (sent after this board; vault library, seventh batch; board `Z11_3d_wind_tutorials.jpg`)

B1 (Yuberuti, anime shockwave in Blender) is "extremely similar to what we want but in 3d". Its method:
- A cone of revolution round the character with the point at the fist; UVs run along the length.
- WAVES layer: one noise texture whose mapping is turned 90 deg so it streaks ALONG the length, thresholded by a colour
  ramp, multiplied by a gradient that fades BOTH ends ("gradient fade"); the mapping is animated so the streaks FLOW
  back along the cone. (B4 does the same on a sphere: noise stretched hard along one axis = wind bands.)
- INK BAND layer: a thin ring-shaped band (gradient + ramp) whose position travels along the cone, edge broken by noise.
- Two copies overlaid at different turns. A viewer adds: "just needs bloom" (our emissive glow does that).
B2 (Faebe): wind lines are thin tapered planes shot by a particle emitter; swirls are the same plane bent on a curve.

What changes from v26: the texture becomes STREAKS that flow along the length with soft fades at both ends (not round
holes cut in a sheet), the cone is thinner, and a band ring travels along it.

## Build order (one layer at a time, each approved in play)

1. Release: a thinner wind cone (the v24 mesh, narrower, the gap flipbook) + streak particles running forward along
   its outside.
2. Windup: a fist trail (+ a few thin beams streaming back from the fist).
3. Then, only if wanted: arcs wrapping the cone; lingering wisps.
