# Landing crouch (the Saitama landing): plan

Agreed by the owner as plan item 5 of `design/push-dash-plan.md`: a hard landing (a fall of 75 studs/s or more) drops
the body into a deep crouch, holds it still for a moment and rises back to stance, in place of the old `Land` clip.
The look of the dust is a separate piece (another helper, in the Fx files).

## Restart (second version, 2026-12-11)

The first version (commit ad500ea) failed as a whole: both leg blocks stood nearly upright (12-15 degrees) and were slid
up into the torso, so from the side there was no bend and the body only shrank; both arms were thrown out wide and it
read as a shrug. The owner said "Yes, restart it". The pose below is rebuilt from R6 references, not from a real body
(the owner's rule: "our human to r6 rig translation is not great"). Timing, game wiring, the export path and the skid
are kept as they were.

## References and what each gives

- **Saitama, ErXfj3sbIfU 3:12.7-3:13.5 (owner's reference).** Still the source of the timing: deepest on the first
  frame on the floor, a small ease up, a hold, and of the head up looking ahead. Its pose is a real body, so its legs are
  not copied.
- **R6 deep crouches and kneels mined from the studied pro clips** (`study/toolbox_anims/anims.json.gz` and
  `study/masterclass/out/clips.json`, every frame with the torso 0.7+ studs down and a sole on the floor, read with
  `study/masterclass/tools/flowprint` / `r6_clips`). The four that read as a superhero landing or a kneel:
  - `6:107428963708793` (toolbox, held frames 18-30): torso 0.92-0.97 down, pitched 44-45, carried 0.4 forward; back leg
    tilted 50 (top forward of its foot), foot 1.55 behind, top 1.3 high, rolled 15 (knee out); front leg -15 to -18, foot
    1.1 ahead; one fist low and forward (1.5 up, 1.7-2.6 ahead), the other out and down at the side (x -2.0, 1.5 up).
  - `redcube|KeyframeSequence|iamfishyhehe|120` (frame 0): torso 1.35 down, pitched 30; back leg 50, foot 1.75 behind,
    top 1.43 high; front leg -23, foot 1.5 ahead; right fist low and forward (1.2 up, 2.1 ahead), left out and back.
  - `VFX Water|sky thing|OUSMANEJUMP` (frames 18-24, a jump's crouch): torso 0.72-0.88 down, pitched 30-34, carried
    0.9-1.3 forward; back leg 40-66, front leg -12; head up 45-55 against the torso.
  - `janken_Jankenpo` (frames 108-135, a deep kneel): torso 1.0-1.44 down, pitched 21; back leg 56-75 with its foot
    3.3 behind; front leg near horizontal (-50 to -70). Too deep and too long for a landing: used only to see the limit.
  - The working range taken from them: torso 0.9-1.4 down, pitched 30-45 and carried forward; the KNEELING leg on a long
    diagonal, 50-70 degrees, its top (the knee) 1.3-1.4 above the floor and its foot 1.5-1.8 behind; the FRONT leg near
    upright with its foot ahead; one hand low and forward, the other down and out at the side; the head up.
- **What is not copied.** Every pro front leg has its foot 0.4-0.5 ahead of its top (the knee rule's "foot in front").
  Here the front leg leans the other way, its knee 0.75 ahead of its foot, so `gold/anim/knees.py` passes. Pro front
  legs still end with their tops inside the torso (top 1.8-1.9 high); so does this one, hidden by the pitched torso.

## Fix of the start and the easing (2026-12-11)

The owner on the second version's film: "leg movement looks weird especially the start and easing". On frame 0 the
back leg already leaned 34 degrees while the torso was nearly upright (the leg arrived before the body), the legs
reached their pose almost at once, and the torso overshot (deepest at 5, eased back up). The references read frame by
frame: toolbox `6:107428963708793` starts its torso down at frame 10 and its back leg tilts from 13 to 15 (2-3 frames
behind), the torso then slows over 6 frames to a stop with no bounce; `OUSMANEJUMP` starts with both legs under the hips
and the back leg tilts in step with the torso's drop; redcube `iamfishyhehe|120` swings its back foot back off the floor
and plants it as the torso arrives. Fixed in place: frame 0 is torso 0.10 down, pitch 8, front leg 4 degrees, the back
leg 12 degrees under its hip and 0.10 off the floor; the torso leaves at speed and is two thirds down by frame 5
(0.79, pitch 28), then slows heavily into the hold pose by 12 (no overshoot); the back foot swings back and plants on its
toe edge at 7, the front knee reaches 16 at 6. The rise step lifts first (0.16 at 45, 0.28 at 52) and plants at 62.
Front foot at x -0.56 through the clip (it no longer slides sideways in the rise), back foot planted at x 0.63 after the
step. The beats below are the second version's; where they differ, this section wins.

## Beat by beat (60 fps, clip starts on the landing frame, 72 frames = 1.2 s)

1. **Contact, frame 0.** The body is already a third of the way down (torso 0.40 low, pitched 14): the fall leads
   straight into the sink. The back leg already leans back 34 degrees, the front leg 8. The arms are still out a little
   from the air (not flung).
2. **Sink, frames 0-5.** The torso drops to its deepest, **1.24 studs** below standing, pitched **41 degrees**, carried
   **0.44 forward** over the front knee, turned 7 degrees (right shoulder forward toward the reaching hand) and dipped 5
   to the right. Fast at first, slowing to a stop (ease-out), no bounce. The right leg, the kneeling leg, tips back onto
   its toe edge to **63 degrees**: its top (the knee) comes down to 1.35 above the floor, its foot 1.6 behind. The left
   leg, the front leg, leans its knee forward to **24 degrees**.
3. **Arms arrive, frames 0-8.** The right arm reaches down and a little forward toward the floor (fist about 0.8-1.0
   above it, beside the front foot). The left arm trails down, a little out and back for balance (fist 1.4 up, 0.5 out
   from the hip) — not thrown wide. The head comes up 30 degrees against the torso to look ahead.
4. **Settle, frames 5-12.** One small ease up to the hold: torso 1.14 low, pitch 38, back leg 61, front leg 22.
5. **Hold, frames 12-40 (0.47 s).** Dead still: the same pose on both ends with flat handles.
6. **Rise, frames 40-70 (0.5 s).** An S-curve back to standing near the default Stance (torso pitch 7). The back foot
   leaves the floor at about 44, steps in under the body (0.2 up at its highest, frame 55) and plants under the right
   hip at 62; the front leg straightens where it stands. The arms come back to the sides, the head levels. Frames 70-72
   hold the standing pose; in game the clip fades out over its last 0.25 s.

**Feet.** Each leg stands on the front edge of its sole (a planted Toe control). Right (kneeling) toe edge at x 0.50,
z +1.60 through the landing and the hold, then it steps to x 0.56, z -0.40. Left (front) toe edge at x -0.47, z -0.58,
which hardly moves (z -0.60 at the end). Toes turned out 6 degrees. A leg tilted out is lifted by the corner it would
push into the floor, so no corner goes under it.

**Depth.** Torso centre 1.24 down at the deepest, 1.14 in the hold (pros: 0.9-1.4). The crown falls from 5.0 to 3.6
studs. From the side the depth reads from the angles, not from a shrunk body: the long diagonal of the back leg, the
forward knee of the front leg, the torso pitched over it and the hand reaching to the floor.

**Readout of the bake (hard_land_blender.py prints it every frame).** Lowest corner of any limb +0.005 above the floor;
toes still to 0.001 through the landing and the hold; knee ahead of the foot on both legs every frame (front leg +0.75,
back leg +1.73 in the hold); no arm through a leg or the head, legs never through each other.

## How it is made

Keyed in Blender headless by `animations/hand/hard_land_blender.py` on the project's R6 rig (`r6_rig.build_rig`):
torso, head and arms as bone keys at the beat frames above (Bezier, Auto Clamped handles, flat at the hold), the legs by
a leg rig (a Toe control per foot, planted through the landing and the hold = foot locking, the back one keyed for its
step in the rise; a Knee control keyed at the same beats; a Damped
Track aiming the leg at it, the leg bone copying the result). Few key poses, curves between them, no per-frame solver.
The evaluated rig is baked to `animations/hand/out/hard_land.json`, then `animations/hand/blender_moves.py` writes it into
`KitMoves/BlenderMoves.luau` as `HardLand`, and `lune run export_hand_rbxm HardLand` writes `animations/export/HardLand.rbxm`.
The film and sheet are rendered from Blender by `animations/hand/hard_land_film.py` (game camera, both sides), body in
place (the skid is not shown).

Checks: `gold/anim/knees.py` (by name), `gold/anim/smooth.py` (the hold declared as the one stop), `flowcheck.py`
(built for strikes; run for information), plus the bake's own floor and box-overlap readout.

## Trigger in code

- `AnimController.updateFighter`, at the hard-landing branch (fall 75+ studs/s, not in a move, not a teleport): play
  `HardLand` at `KICK_FADE`, full weight, and skip the soft `Land` clip; the soft landing (34-75) still plays `Land`.
  If the clip is missing (not uploaded in a live game), the old `Land` plays as today.
- It is cut by any swing, a dash, leaving the floor, a block, a hit or a stun (`FAST_FADE`), and by running off
  (speed rising past the sprint blend, as `BrakeSettle` does). Otherwise it fades out over its last 0.25 s.
- While it plays the live legs keep their hands off (no walker, no `Legs.bend`), and `Brake` stays off.
- `ClipBuild` takes a Blender clip that has no keyed twin (`own = true`) as is; the rbxm exporter does the same.

## Not decided here (owner calls, from the research)

- Hold or skid: today the body keeps half its run speed (about 25 studs/s) through the landing, so the planted feet
  skid with it, as Saitama's do. Holding the body still for the beat is a movement change left for the owner.
- Knees out: done by sliding the legs outward, not by splaying them.
- Bots get the clip through the same AnimController path (they also count as hard landings by their fall).
