# T10 - Hazaze - I animated a move for my fighting game (timelapse) (xpf45JPdR1Y)

- 21:17, 1920x1080 60 fps, music only (the caption file holds only noise words and [Music]). Studied 2026-11-24 (lighter pass as briefed).
- How: 16 s seek sheets of the whole video (2 sheets, 80 frames), an 8.5 s sheet of the VFX section 18:21-21:06, one full-resolution crop of the Moon Animator timeline.
- Labels: **Observed** (picture or on-screen note), **Inferred** (mine).

## What it shows (Observed)
- 0:00-0:10 the finished move in game (Frigid Rush style UI, from his fighting game).
- 0:18-18:10 the whole move animated in **Blender** on an R6 rig whose block limbs carry a colour-coded labelled texture (FRONT / BACK / R / L / F faces) on a magenta ground plane; Blender's graph/dope sheet editors visible at the bottom; much of the work is seen from a fixed 3/4 camera. On-screen note at ~8:34: he deleted and reanimated the end because it "looked weird". "finished" card at 18:10.
- 18:26-21:06 back in Roblox Studio with **Moon Animator 2**: note "did some mesh vfx for fun (didn't end up ingame)". Curved white crescent slash meshes, yellow/blue arc meshes and rings around the fists and body, keyed on the same timeline as the rig.
- Description: about 1 hour in total (animating, VFX, implementing in game).

## Mesh VFX keyed in Moon Animator (Observed, 18:29 crop)
- Moon Animator at **60 fps**, 841 keyframes in the file; playhead at frame 13 = 0.217 s.
- Each VFX mesh is its own item (e.g. "Smear2") with tracks **CFrame, Size, Transparency**.
- Keys are sparse and grouped: around frames 10, 12, 13, then 29-35, 43-50. Smear2's Transparency has keys at about frames 10 and 13, so a smear mesh is visible for only ~3 frames (0.05 s) (Inferred from key spacing).
- The rig ("Aurezyn") sits below the VFX items in the same timeline.

## Pipeline (Inferred from the picture)
1. Body animation in Blender with a face-labelled R6 rig (orientation always readable), polished by redoing weak parts.
2. Import to Studio / Moon Animator; add VFX on the same timeline: mesh smears and arcs animated by CFrame/Size/Transparency keys at 60 fps; particles via animation events (T09).
3. Export markers for the game.

## What it means for us (Inferred)
- Smear meshes that live 2-3 frames at 60 fps, keyed in the animator, are how a fast swing gets a visible shape; motion comes from keyed CFrame/Size/Transparency, not runtime code.
- A labelled-face rig makes poses readable while animating.

## Not read / uncertain
- Frame counts of the move itself (not read frame by frame; lighter pass). Exact key values of the smear tracks. Whether Blender keyframes were baked before import.

## Frames kept (frames/)
t_00-02_to_10-26_blender_timelapse_16s_sheet, t_10-42_to_21-06_blender_and_studio_16s_sheet, t_18-21_mesh_vfx_in_moon_animator_sheet, t_18-29_smear_mesh_tracks_timeline.
