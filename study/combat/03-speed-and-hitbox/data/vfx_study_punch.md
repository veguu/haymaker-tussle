# Punch wind burst: reference study (2026-11-23)

Sources (1080p where offered, 24 fps sheets of each moment; sheets in the session scratchpad, picks in `vfx_refs/`):
1. FBGAHC4k6l4 "Fighter Punch Combat VFX - Unity | 2XKO Style"  2. 305XnYtzY08 "Stylized Lightning Punch VFX"
3. QmUYT6DPFsQ "Breaking down an impact VFX" (hit VFX, later)  4. _AER_To-6oQ "Fire Punch VFX" (not yet read)
5. zicdjq3g4gk "Stylised fighting FXs in Blender" (tutorial: streak and shockwave materials, later)
6. V-zNBHnx1kY "Roblox VFX: Chromatic Opus"  7. ycmi3iSMSaY "The BEST Roblox VFX"  8. QTtSiu-RsNM "Excalibur Morgan"
9. Wl1Y5pcfHiQ "Gura/Quake Fruit VFX Showcase" -> **"Gura Ranged" (35.1-36.3 s) is the closest forward cone.**

## Gura Ranged, frame by frame (24 fps; onset = frame 8 of the sheet, 0.29 s)
| t after onset | What is there |
|---|---|
| 0 (1 frame) | A dense CONE of many sharp spikes bursting forward from the origin, white core, cyan rim. Long thin streaks along its surface overshoot the front. |
| +0.04 | The cone is at full length and widest; a sharp white ring stands round the forward axis near its base; arcing crackle lines leave its sides. |
| +0.08 | A second ring further forward and wider; the cone thins (spikes stay, middle fades). |
| +0.12-0.21 | Thin white SPIRAL trails wrap round the forward axis from base to front; the cone is nearly gone; sparkle bits spray out. |
| +0.25-0.5 | Spirals fade from the back; cyan sparkle bits drift up and out; a low grey smoke puff where it started. |
| +0.5-0.9 | Only faint spiral traces and a few sparkles. |

## Layers across the references (what makes them read as "beautiful")
| Layer | Seen in | Art type |
|---|---|---|
| Spiky cone (jagged front rim, true points) | Gura Ranged, Excalibur (pink spike burst), Lightning | Mesh, opening fast then thinning |
| Streaks along the cone's surface, overshooting the front | Gura, Lightning, 2XKO (white wind arcs) | Trails / beams with a scrolling streak texture |
| Rings standing round the forward axis (1-2, expanding) | Gura Ranged, Gura Punch, Chromatic Opus | Thin ring mesh |
| Spiral wind trails wrapping the axis | Gura Ranged, Gura Punch, Chromatic Opus | Trails on attachments moving in a helix |
| Sparkle bits drifting after | Gura, Opus, Excalibur | Particles, tiny, bright core |
| Low smoke puff at the origin | Gura Ranged, 2XKO, Opus | Particles (soft) |
| Flash / star at the fist, screen flash, chromatic fringe | Opus, Excalibur, Lightning | NOT used: the owner's rule "basic punch, no sun" |

## What was wrong with build vfx-2 (the owner: "not really a cone at all", "the circle thing doesnt work since its just one decal")
- Nine particles from one point read as a small spray, not a cone; there was no cone surface.
- The haze was one flat camera-facing decal.
- Missing entirely: the spiky cone mesh, surface streaks (trails), rings round the axis, spirals, sparkles, smoke.

## The owner's liked moment: Chromatic Opus, 6.95-7.45 s (24 fps; full frame at 7.08 s in vfx_refs/D_*)
Seen from behind the character.
| Frame | What is there |
|---|---|
| +0.00 | Grey smoke gathering round the body. |
| +0.04 | One frame of a dark sphere (anticipation). |
| +0.08 | THE BURST: soft white glowing puffs clustered at the centre; 6-8 WIDE soft light shafts (broad, tapered, soft-edged, not thin lines) shooting outward and forward at set angles; grey motion-blurred wind sheets radiating out behind them; tiny glitter dust sprayed up; thin rainbow fringes on white edges; bright streaks along the floor radiating back past the character. |
| +0.12 (liked) | Shafts at full length; a dark-grey vortex of smoke strands at the middle; glitter widest. |
| +0.17-0.25 | Shafts gone; a faint shell of thin arcs round everything; the vortex and a sphere of swirl remain. |
| +0.3-0.45 | Flickering white/rainbow shards round the body, fading. |
The owner on shape: the punch is BLUNT ("the cone shouldnt have a sharp point ... the punch is blunt rather than a lance").

## The owner's MAIN liked moment: Chromatic Opus end, 14.65-16.4 s (24 fps then 12 fps; vfx_refs/E_*)
Seen from behind the character, the burst in front of them.
| Time | What is there |
|---|---|
| +0.00 | White-out burst with rainbow edges. |
| +0.04-0.12 | A white burst cloud with a DARK SMOKE CORE; thin sharp CURVED WHITE SHARDS (slashes) flying outward; rainbow fringes; the floor washed white. |
| +0.15-0.30 | A thin bright SHOCK RING expanding flat along the floor; tall thin white spikes rising behind; thin curved arcs over the top; a GREY SMOKE WAVE rolling out along the floor; rock chips. |
| +0.30-0.75 | The ring passes the camera; spikes and jagged rainbow lines persist; grey smoke banks. |
| +0.75-1.5 | Smoke clears; a few grey HOOK-SHAPED WIND WISPS curling upward linger; a few soft points of light. |

## Look A, rebuilt as the punch (the owner: "Rebuild as A"). 2XKO-style clip 2.08-2.83 s, 24 fps (vfx_refs/F_*)
| Time | What is there |
|---|---|
| 0-0.08 | A DRAWN CLOUD PUFF (flat white, grey shading) bursts behind the back foot as the body lunges. |
| 0.12-0.25 | Thin white STREAK LINES fly forward from high behind. (Yellow impact star: that is the hit VFX, later.) |
| 0.29-0.46 | THE WIND SHEET: a big curved sheet sweeping from far behind-above, forward over the arm, curling down in front of the fist. Top flat white; underside a wavy grey band (cel shading); a bright thin edge line along the arm. A thinner second arc above it. |
| 0.46-0.75 | The sheet's tail breaks into chunks and thins; the puff breaks up. |
Reuse: the game's approved dash dust FxKit.Tex.SwirlPuff (rbxassetid://72521547682766, 4x4 one-shot flipbook) for the puffs.
