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
- **What is not copied (out of date).** The second version leaned the front leg the other way (knee ahead of the
  foot) to pass the knee rule. Withdrawn for this clip by the owner: see "Front leg from the references" below.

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
step. The beats below are the second version's; where they differ, this section and the next win.

## Front leg from the references (third fix, 2026-12-11)

The owner on the kneeling-back front leg: "nono dont follow my rules they are highly specific. always follow the ref",
and "its still possible: u just position the leg in front of the torso. im sure thats how the refs do it". The knee
rule no longer applies to this clip (`gold/anim/knees.py` is information only for it). The three references were
measured again frame by frame (each leg's tilt in the side view, its foot and top against the root, and the top of the
leg in the TORSO's own space, where a leg hung from its hip sits at y -1.0):

- **How the references do the front leg: they slide the whole leg, not hinge it.** Its top is moved up into the torso
  along the torso's own up axis and forward: toolbox `6:107428963708793` holds it at torso-space (-0.51, +0.10, -0.46),
  redcube `iamfishyhehe|120` at (-0.89, +0.29, -0.50), `OUSMANEJUMP` at (-0.57, -0.31, -0.10); that is 0.7-1.3 studs up
  from the hip, and since the torso is pitched 30-45 degrees forward, "up the torso" is also forward. The leg is then
  tilted BACK at its top, the foot leading: -16 to -19 degrees in the toolbox hold, -23 in redcube, -13 in OUSMANEJUMP,
  with the foot 0.5-0.8 ahead of the leg's top and 1.1-1.5 ahead of the root, a little out to the side (side tilt 4-8,
  the top inward). So both: the leg slides forward with the torso AND its foot reaches ahead of its top.
- **The back leg** stays hung from its hip (torso-space y -1.0, x 0.5, z 0.0): tilted 50 in the toolbox hold (redcube
  50 rising to 71, OUSMANEJUMP 39 to 71 at their deepest), tilted out 15 (the top outward, the foot tucked under the body,
  x 0.2), foot 1.5-1.75 behind.
- **Order of motion.** Toolbox: torso down from 10, its back leg tilts from 13 (2-3 frames behind), its front leg slides
  up into the torso from 12 to 15 as the torso pitches. Redcube plants its back foot as the torso arrives.
- **Depth.** The references' soles go 0.2-0.4 under the floor; ours may not, so the same body shape sits that much
  higher. Torso taken as the toolbox hold: 0.98 down (toolbox 0.95), pitched 43 (toolbox 44), carried 0.44 forward.

What the clip now does. Front (left) leg on a heel pivot: it lands just off the floor under the hip (tilt -6), reaches
forward (tilt -12 at 3) and plants its heel at 6 as the torso finishes its fast drop, tilt -18 in the hold, side -9, its
foot centre 1.29 ahead, its top at torso-space (-0.36, +0.27, -0.19), slid up into the pitched torso as in the
references (hidden by it). Its toe is lifted a little off the floor (R6 cannot bend the ankle). Back (right) leg on its
toe edge: swings back from under the hip and plants at 7, tilt 54 in the hold (toolbox 50; ours a little steeper to
bring its top down to the hip without sinking the foot), side 12, foot centre 1.52 behind, its top at torso-space
(0.65, -0.57, 0.13), 0.4 above the hip and inside the torso. The torso leads and the legs follow a frame or two behind,
as before. Arms: the reaching right arm is unchanged; the balance arm is held further out to the side (root-space
direction -0.86, -0.44, 0.26), closer to the references' (fist 2.0-2.1 out, 1.5-1.6 up) and clear of the front leg's
slid-up top. Timing landmarks kept: 0, 12, 40, 70; the hold is dead still. The rise is two steps now, since the front
foot is no longer under its hip: the back foot steps in first (lifts 41, plants under the hip at 55), then the front
foot steps back (lifts 58, plants 66), never both off the floor.

## Back leg (fourth fix) and a forward rise (2026-12-11)

The owner on film 7: "for the landing, the biggest problem was the back leg". This time it was judged by looking: the
three references' hold frames (toolbox `107428963708793` f22, redcube `iamfishyhehe|120` f0, `OUSMANEJUMP` f22) were
posed on our boxes and rendered from our right, left and game cameras beside our hold
(`hard_land_film.py ... compare`, `work/push-dash-films/8-back-leg-references-vs-old-hold.jpg`).

- **What differed.** In all three the back leg hangs FROM THE HIP: its top at the torso's bottom (torso space
  0.50, -1.00, 0.00), 1.3 above the floor, and its far end pressed 0.4 INTO the floor, so it reads as a shin on the
  ground. Ours had its top slid 0.43 up into the torso (torso space 0.65, -0.57) and its sole centre 0.51 above the floor,
  balanced on one corner: the whole 2-stud block showed, hovering, and it read as a leg kicked out backwards. It also
  leaned out 27 degrees in the game view against their 15 (foot less tucked under the body). Tilt (54 against 50) and how
  far behind the foot sits (1.52 against 1.55) were already close: the fault was height, not angle.
- **The fix.** The leg is now placed by its top: at the hip (torso space 0.50, -0.88, 0.02; 0.1 above the references, as
  the R6 slide allows), tilted 55 (references 50-55), out 9 (measured 15-20 with the toe-out), foot tucked to x 0.07 and
  1.70 behind, on its toe edge. Since our foot may not sink, the whole body is raised instead of the leg flattened: the
  hold drop is 0.72 (was 0.98; OUSMANEJUMP 0.72-0.88), DEEP 0.52 to keep the same ease. The front leg is unchanged
  (its top comes down to torso-space y +0.08, inside the references' -0.31 to +0.29). Order kept: the torso leads, the
  back leg plants on 7, a frame behind the front heel; landmarks 0/12/40/70; the hold dead still.
- **The rise now goes forward only** (owner: "it should swing forwards on the ease back, not backwards"; "it needs to
  swing not just shift, like it would go under the torso, rotated flat, and then out with the foot swinging forward";
  "it must also shift forwards during the swing"). The front foot stays planted (its heel at x -0.72, z -0.82 from 6 to
  the end; it only rolls flat). The torso rolls forward onto it from 40 (back -0.44 to -0.60 at 46, -1.02 at 54) and
  stands at 70 a step further forward (back -1.45). The back leg is ONE eased step that rotates and travels at once,
  keyed by where its top sits in the torso: it peels off its toe at 41-43 (tilt 55 to 60), its top slides up into the
  hip and forward as it goes; at 48 it is under the torso rotated flat (tilt 80, the top as the knee forward, the foot
  tucked up behind, 0.7 off the floor); it swings down through vertical at 55 and out in front to tilt -13 at 57, the
  foot leading last; it plants heel first at 62 (toe edge z -2.20, sole 1.70 ahead of the root, beside the front foot)
  and rolls flat by 66 while the body comes over it. The foot only moves forward (at most 0.03 back while it lands).
  Rise strip: `work/push-dash-films/strip-8-rise-frames-40-72.jpg`.
- **Known effect in game, fixed (root motion).** The clip ended with the body 1.45 studs ahead of the root, so its
  fade-out slid the body back (the owner objects to backward motion here). Now the rise's travel is baked out of the
  root joint into a `carry` curve (`hard_land_blender.py`, read off the keyed torso: 0 through the hold, then the torso's
  own forward travel from 40, scaled to 1.45 at 70, never backward), and AnimController carries your own root forward
  along its facing by that curve each physics step (`Core/RootCarry`), so root plus clip shows what was keyed and the
  clip ends over the root. The carry runs on through the crouch's own fade-out and stops at once on any cut (a swing, a
  dash, a jump or fall, a block, a hit, knocked about, a cutscene, running off) or at a wall within 1 stud ahead; a
  ledge is walked off. Bots (server-owned roots) are not carried: theirs rise in place over the root.

Readout of the fourth-fix bake: lowest corner +0.002 to +0.009 through the landing and hold, -0.02 for three frames as
the heel lands (62-64); planted edges still to 0.000 in the hold; legs never through each other; Left Arm/Head 0.04 (the
generous head box, as before), Left Arm/Left Leg 0.02 in the standing end pose. `smooth.py`: 0 stops, roughness 0.18,
no kinks, the arm never through the body.

The third fix's readout, for the record: lowest corner +0.006 above the floor; both planted edges still to 0.000 through the hold; legs
never through each other; the balance arm's root and the front leg's top share 0.11 studs inside the torso box in the
hold (not visible: both are inside the torso, as in the references); the arm and the head box 0.04 (the head box is
the generous 1.25 mesh box). `smooth.py`: 0 stops, roughness 0.16, no kinks, arm never through the body.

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
