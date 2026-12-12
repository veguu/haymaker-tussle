# Bruiser uppercut (BrzUp): status, 2026-12-07

## Plan v3 written, waiting for the owner (no attempt 21 until it is agreed)
- `design/kits/kit_moves_redo_plan.md` section 4.1 was rewritten before any more keys (the planning-first rule, 2026-12-07). New tools:
  - `study/masterclass/tools/leg_room.py`: what R6 legs allow;
  - `uppercut_study.py`: the pros' uppercuts frame by frame;
  - `legs_in_game.py`: the game's live leg code applied, now with a yaw column.
- Facts checked in code:
  - The hit is on frame 11 (0.14 windup times 1.3; `applyOverrides`).
  - A hit freezes the contact pose for 5 to 7 frames.
  - The player can act again from about frame 27 after a miss, or about 21 after a hit.
  - The game's `Legs.bend` erases foot pivots and slides feet that sit in front of the hips.
- Three questions are open: the uppercut keeping its own legs, the contact height, and how much the feet may move.

## Attempt 20: thrown away
Why it failed as a whole: the plan asked for bent knees with planted feet. Attempt 20's load moved the hips back 0.35 and sank them 0.65, so its legs left their sockets by 0.5 to 0.87, the right arm hit the rear leg, and in play the game's leg code slid the front foot 0.6 and erased the rear foot's 41-degree pivot. Rebuild from plan v3, not from this file.

### What attempt 20 was (kept for the record)
- Set up with `study/masterclass/tools/bruiser_up20_setup.py` (rig, foot/knee leg controls, stance on 0 and 44, GameCam and SideCam). Keys are set on the bones and controls in Blender and judged in GameCam/SideCam renders. Saved as `animations/hand/bruiser_BrzUp.blend` (git-ignored); every key is recorded in `study/masterclass/out/bruiser/BrzUp_keys20.json`.
- Done and checked: the hit blocked from the game camera first (fist beside and above the head on the right, tall column, rear foot turned 45 on its ball and slid 0.4, front leg nearly straight); parts key on their own frames (chest 6/11/18/24/32, head 7/12/18/26/34, right arm 8/10/11/19/24/32/40, left arm 6/12/20/30, legs 7/11/18/24/29/34); the hold is one small rise (0.33) and settle; fist fastest on the hit; roughness 2.6-2.8; feet on the floor (lean lift was double-counted once, fixed); knee rule holds.
- Open problem, the load: with the chest turned away and sunk, a right arm hanging close by the hip lands on the rear leg's top (0.25 deep), because the game-bent stance keeps the leg tops forward of the hips. Clearing it so far needed a wide fist (2.8 out, the flaw named in attempt 19) or a visible shoulder slide. Next: tuck the leg tops back toward the hip sockets in the load (also the bodystats leg-gap flag), then drop the fist close by the hip.

## Attempt 19: reviewer verdict RESTART
Why it failed as a whole: the hit was placed from the side, so from the game camera the fist sits behind the head at the strike and through the hold; and full-body keys on 7-12 made a dog-leg fist path, a 49-degree arm roll and a forward-and-back poke after the hit. Also: a wide load swing behind the hip, right arm into the right leg 5-7, the left hand leaving its guard, the load turning around on one frame (7), roughness 4.44 (above 9 in 10 pro clips). Passed: knee rule, no sideways legs, front foot planted, rear foot pivots, strike frame fastest. Reviewer's files: scratchpad `rev/`.
Next (attempt 20): block the hit from the back camera first, fist beside or above the head on the right; the arc rises from the hip close to the body; few keys with each part turning around on its own frame; the hold is one small rise.

### Attempt 19 as built
- Every key (0 4 7 8 9 10 11 12 18 22 28 33 39 44) is a pose written in `study/masterclass/tools/bruiser_up.py` and judged in renders from behind and the side (`bruiser_pose_preview.py`) beside the two references. Nothing is solved.
- Legs: each leg leans straight ahead of its foot, never sideways. The rear foot turns on its ball (heel out, up to 60 degrees) and slides 0.4 forward at the drive; the turn is keyed on the Foot control's rotation in Blender, so the block itself turns. It steps home with a small lift at 28.
- Load: hips 0.45 down at 7, chest turned 35 away and leaning 39, right fist hanging back by the hip. The legs start up on 8 while the arm is still dropping.
- Right arm roll set by hand at 9 and 10 so it does not spin in a frame (it did, 30 degrees, before).
- Checks: no foot in front of its knee; no arm into a leg or the body; the fist is fastest on the hit (1.65 a frame, then 0.20); it rises 0.37 over the hold; roughness 0.095 per peak.
- bodystats: lean 34, twist 81, head turn 49 (pros 35 / 91 / 47 at the 25th). Under the pros: twist range, legs differ 22 (26), off hand travel. Leg gap 0.55 is high: the game's own bent stance floats the front leg's top forward.
- Film and sheet: `study/masterclass/out/bruiser/BrzUp_film.mp4`, `BrzUp_sheet.png`.

## Attempt 17: reviewer verdict RESTART
Why it failed as a whole: the hips' height was typed as a number and the legs were aimed to fit under it, so **State (evening, 2026-12-07):** attempt 18 failed review (RESTART) and is thrown away. Attempt 19 waits on the owner's answer about the method.

## Attempt 18: reviewer verdict RESTART
Why it failed as a whole: the body was worked out by a solver again, this time the hips from the legs. Because of that:
- The legs never turn under a 66-degree chest turn.
- The rear foot slides straight forward instead of pivoting on its ball (the owner's pick).
- The load is shallow: a sink of 0.12, and the legs lean 24 degrees against the pros' 33 to 64.
- Everything turns around on frame 7.
- The tail is dead from 37 to 44.

Fixed compared with 17:
- The hips rise 0.19 above the stance at the hit.
- No arm goes into a leg.
- The fist rises 0.37 over the hit.
- No arm flip.

The reviewer's scripts are in scratchpad `rev18/`.

Next: no solver. Pose every part, legs included, by eye against the references and a render of each pose, and key it in Blender. The rear foot pivots on its ball as the hips turn; a foot turn is not the sideways lean the owner dislikes. The load needs to be deeper and heavier, with the parts turning around on different frames.

the hips never rose (0.10 below the stance at the hit) and the load's "bend" was the leg tops sliding 0.5 up into the torso.
- Also found:
  - Left arm into left leg (3-10), right fist into the thigh (6-8).
  - A dead hold (13-20) and a dead tail (38-44).
  - The fist rose 0.9 over the hit (the plan says about 0.3).
  - The strike arm stalls at 5-6 and flips 67 degrees at 9-10.
  - Typed poses.
- Passed:
  - Feet planted, and no foot in front of its knee on any frame.
  - The rear heel lifts at the drive.
  - The first and last frames match the stance.
  - The fist shows from behind at the hit.
  - The arm comes down last.
- The reviewer's measuring scripts: scratchpad `rev17/`.

## Attempt 18: legs first, and the limit it found
`bruiser_up.py` now solves the body FROM the legs. Keyed: the chest's turn, lean and bank, and how far the front knee leads its foot (the depth of the bend). Solved: where the hips are (height included) and the rear leg, with both leg tops exactly in their hip sockets, so no leg slides in a hip.

**What it measured.** The Bruiser stance's feet are 1.3 studs apart front to back. The game's stance already lets the front leg's top float a stud forward of the hips (Core/Legs.bend), because R6's own hips can't reach both feet.
- At the hit the hips turn about 30 degrees through, which carries the rear hip socket about 1.3 ahead of the rear foot. A rigid 2-stud rear leg then has to lean about 45 degrees to reach it, and that holds the hips at or a little under the stance height (-0.02 to -0.10), even with both legs reaching out of the hips toward R6's rest.
- With the feet planted, an R6 body can rise from a deep load back up to its stance height, but not above it.
- Ways past this, for the owner: let the rear foot pivot or slide forward at the drive (not planted), let the rear leg's top float forward of the hip at the hit (the way the stance's front leg already does), or accept the stance height as the top of the rise.

## Attempt 17
- Why 16 failed as a whole (the owner: "whats with the legs?"): its legs were worked out from the chest on every frame, so they never acted. They had no bend, no drive and no heel, and the front foot was in front of its knee half the time.
- Feet planted (the owner, 2026-12-07: "Keep feet planted"), where the GAME shows the stance's feet. The game bends every leg live (Core/Legs.bend), measured by `study/masterclass/tools/bruiser_stance_bent.py`.
- Poses: `study/masterclass/tools/bruiser_up.py`. The legs are designed per beat: knees keyed where the feet are, a leaning leg standing on its toe, and the hips' height set by the legs.
- Keying: `blender -b --factory-startup --python-exit-code 1 --python study/masterclass/tools/bruiser_up_blender.py -- BrzUp` (repo root). Each leg has a Foot and a Knee control; the leg stands on the foot (Copy Transforms) and aims at the knee (Damped Track).
- Checks:
  - `knees.py`: no foot in front of its knee on any frame.
  - The soles are on the floor within 0.013 on every frame.
  - The legs move with the torso: 0.97, the same as the bank's punches.
  - The fist's speed peaks on the hit: 0.75, 0.80, 1.03, then 0.54, 0.20, 0.12.
  - Roughness is 0.057 per peak.
  - No arm goes through the body.
  - Lean 30 and head turn 41: both nearer the pros' 35+ and 47+, but still under them.
- Known:
  - The hit is about at stance height, not above it. An R6 leg is 2 studs long and the stance legs are nearly straight, so the rise is from the deep load back up.
  - Leg gap 0.49 is the game's own bent stance (its front leg's top sits a stud forward).
  - Smooth stops at 6 (the load's turnaround) and 17 (the top of the hold).
  - Right arm roll: 24 degrees at 8.

## Attempt 16 (thrown away: the legs)
- Why 15 failed as a whole: it was built as an arm moving over a body that stays crouched. 16 plans the body (turn, lean, bank, height) first, plants the legs on the floor from it on every frame, and only then places the fist in the world.
- Poses: `study/masterclass/tools/bruiser_up.py`. Body terms and fist targets per key. The legs are rigid sticks with the soles fixed on the stance's spots; the leg top slides in the hip, which is how R6 shows a knee bend. It refuses any key where a leg leaves its hip or an arm leaves its shoulder.
- Keying: `blender -b --factory-startup --python-exit-code 1 --python study/masterclass/tools/bruiser_up_blender.py -- BrzUp` from the repo root. Chest, head and arms are keyed at the key poses, with Auto handles through 9 to 12. The legs are solved on every frame from the evaluated chest.
- My checks:
  - The fist's speed peaks on the hit: 0.80, 0.93, 0.98, then 0.56, 0.24, 0.16 after it.
  - Roughness is 0.054 per peak.
  - No arm goes through the body.
  - The feet stay on the floor on every frame.
  - The left foot is up to 0.76 in front of its knee. The stance itself is at 0.72.
  - The head turns 33.5 degrees.
- Known and kept on purpose:
  - The off-hand travels 1.8 studs. The plan keeps it in guard by the chin.
  - The lean is 27 degrees (pros 35+) and the rise is about 0.03, because a rigid R6 body that rises and turns further pulls the rear leg out of the hip.
  - `smooth.py` flags stops at 6 and 17, and a 22 degree roll at 9 (its guide is about 17).

## Attempt 15 (thrown away)
### Files
- Poses, built from principles (not copied): `study/masterclass/tools/bruiser_pose.py BrzUp`. Its docstring lists the six principles and the references they were learned from. It refuses any key where a leg leaves its hip, an arm slides too far off the shoulder (over 1.15, or 1.5 on breakdown frames 10 and 12), or an arm sits inside the body.
- Blender keying: `blender -b --factory-startup --python study/masterclass/tools/bruiser_blender.py -- BrzUp`, run from the repo root.
  - Uses the project's R6 rig (`animations/hand/r6_rig.py`).
  - One bezier f-curve per channel, with Auto handles on the through-keys 10, 11 and 12.
  - The feet are solved from the stance spots on every frame: the knee slides forward, as the old foot lock did.
  - Writes `animations/hand/bruiser_BrzUp.blend` and `study/masterclass/out/bruiser/BrzUp_bake.json`.
- Film and sheet: `study/masterclass/out/bruiser/BrzUp_film.mp4` and `BrzUp_sheet.jpg`.

## Checks on attempt 15
- Roughness is 0.051 per unit of top speed. The approved punches are 0.040 to 0.054, the pros' uppercuts 0.073 to 0.088.
- No foot ever sits in front of its knee.
- No arm goes through the body.
- The parts peak within 1 frame of each other.
- The off-hand travels 5.9 studs, inside the pros' middle half.
- The fist's speed into the hit is 0.94, 1.35, 1.19 (the hit is at 88% of the top speed), then 0.94, 0.54, 0.24 after it. The approved uppercut is 1.37, 1.36, then 1.06, 0.54, 0.30.
- Open: the right arm rolls 23 degrees in one frame at frame 8, where `smooth.py` puts the edge for good clips at about 17. Pro uppercuts roll 43 to 55.

## Next
1. The reviewer's verdict. If it says restart, rebuild from the plan and the principles, not from this file.
2. Get it into the game: write the clip through `animations/hand/export_study_clip.py` (or the KitMoves path `to_game.py` uses), then upload. Commit and push without asking; never publish.
3. Then the uppercut's effect and sound, then Slam, Ctr, Dash, R, T the same way, then the other kits.

## Thrown away this session (attempts 10 to 14, before the owner dropped Eclipse)
- 10: the arm went through the body (the fist was posed across the face).
- 11: a dead stop after the hit and another in the hold.
- 12: the body's turn all ended on the hit.
- 13: the follow-through was too short for the hit's speed.
- 14: an L-shaped fist path (a rigid arm swung from hanging to standing points straight forward halfway).

Also fixed in Eclipse's helper: a "carry" leave speed, and the bake collector, which was cutting quotes at piece joins. Neither matters now that Eclipse is dropped.

## REVIEWER VERDICT on attempt 15: RESTART (came in after the wrap-up)
Why it failed as a whole: it was built as an arm moving over a body that stays crouched. Rebuild with the vertical motion planned first, then check the legs against the floor, then pose the arm.
- The hips sink from the coil through the hit and the hold (-0.66 coil, -0.56 hit, -0.60 hold) instead of the legs driving up to a tall line on frame 11. Plan the rise first: down in the load, up through the drive to the tall line on 11, settle in the recovery.
- The rigid legs aimed at pinned foot spots push the feet up to 0.68 below the floor (y -3) while the hips sink.
- Frames 0 and 44 don't match `BrzStance`'s legs (left leg turned 23.6 degrees, feet 0.3 low), so the clip pops at both handoffs. Use the stance's own legs on the first and last frame.
- The fist is fastest on frame 10, not on the hit (frame 11).
- At the hit the fist sits right behind the head from the game camera; it must show from behind.
- The left hand is held out at the side. The plan says it stays in guard by the chin.
- The follow-through goes 1.7 studs over the head; the plan's hold is about 0.3 above the hit.
- In the recovery the arm comes down first, where the plan says last.
- The reviewer also failed "typed numbers by a script" and "patched between attempts". Under the owner's Blender rule, key the poses in Blender by hand from the references rather than generating them in bruiser_pose.py.
- Smaller: the coil turn is 21 degrees (the plan says about 30), the head turns 32 degrees (pros 47+), the lean peaks at 25 degrees (pros 35+), and the fist goes behind the hip on frame 7.
- Not checked: feel at the game camera, and the handoff in the game.

## Attempt 21 (2026-12-11): built from plan v3, sent to the owner for a fix-or-restart call
Rig: `study/masterclass/tools/bruiser_up21_rig.py` in Blender 5.3 (open it with `--online-mode`, or the MCP add-on will not
start its server). Saved scene: `study/masterclass/out/bruiser/BrzUp_a21_wip.blend`. Film:
`study/masterclass/out/bruiser/BrzUp_a21_film.mp4` (game camera left, side camera right, real speed, three loops).
- Legs: rigid R6 legs standing on a corner peak at the stance height, so any dip forces a ~1-stud lunge or a ride-up into
  the torso. The pros ride up 0.33 to 1.26 (median 0.6) with the legs leaning 33 to 64 degrees. The load now dips 0.12,
  the hips go 0.75 forward, and the leg tops ride up 0.1 to 0.26 with the legs leaning about 33 (rear) and 43 (front).
- Arm: joint-angle keys on snapped poses swung the fist over the top between keys, so the punching arm is now rigged like
  the legs: a fist control and a shoulder control, both riding with the chest, the arm standing on the fist and aiming at
  the shoulder (Track To, up = the chest's side axis, so its roll never flips). Every key holds a true arm's length.
- The load and drive follow the pros' arm (`study/masterclass/tools/uppercut_arm.py`, clip 133421301201396): the fist out
  to the side at waist height with the arm's top slid about 1.6 back, then the arm turning end over end through the
  drive while the fist sweeps forward and up. Shoulder slide 1.48 (pros 1.14 to 1.89).
- Checks: knees 0 clips on their heels; smooth.py: arm never through the body, most spin 18 deg/frame, roughness 2.01;
  bodystats inside the pros' range except leg gap (0.49, from the stance's own front leg) and legs differ in angle (25,
  pros 26 to 50). One tiny fix made before showing: frame 4's shoulder key moved 0.35 out (the arm's top cut the chest).
- Not done yet: legs_in_game on this bake, the left glove and head re-checked against the new arm, the rear foot 0.04
  under the floor at frames 25 to 27, Studio play test.
- Legs fixed (the owner, 2026-12-11, on the film: "fix the legs, looks weird"). They splayed sideways in a V from behind
  (front leg 29 degrees in the load, rear 12 to 14 through the drive) and the load lunged the front leg 47 degrees forward.
  Cause: the hips shifted right while the turning chest swung the front leg's top sideways over planted feet. New hip keys
  from `study/masterclass/tools/leg_planes.py` (a planted leg stands on its corner; each leg kept in its own fore-aft
  plane), on the same frames as the chest's turn (4, 8, 11, 15, 22, 30, 37); the load turn 15 -> 12. Now every frame:
  sideways at most 6 degrees, front leg at most 30 forward in the load, rear 23 to 29 on its toe, feet on the floor, leg
  tops ride up at most 0.25. The contact, overhead and recovery fists re-keyed to their root-space places. smooth.py
  roughness 1.73, arm never through the body, knees 0, legs differ in angle 26.5 (pros 26 to 50).

## Attempt 21: RESTART (the owner, 2026-12-11)
The owner, on the leg-fixed film and the reviewer's restart verdict: "yeah maybe restart, other are looks so sstiff in
place [the owner's correction right after: "arm*", so: the OTHER ARM looks so stiff in place], and the legs are stepping too forward for no reason. remember i dont want m1s to step you forward anymore, should
just be stationary". Reading taken (latest word wins over the 12-07 pick "rear foot pivots and slides forward a little"):
the uppercut is thrown out of an M1's startup, so it stays STATIONARY too. Both feet stay on their stance spots (no
slide; a heel may lift and a foot may turn on its ball), and the hips do not travel forward.
Why it failed as a whole: the hips and fist were keyed as numbers from the plan and one pro frame, not posed as a whole
body around its own head from the game camera, so the legs lunged while the chest, head and off arm barely acted.

### What plan v4 must change before the rebuild (no build before it is written)
1. Feet planted on the stance spots all clip. The dip and the drive come from the torso and the leg tops riding up
   (pros 0.33 to 1.26), not from the hips travelling. Hips stay within about 0.15 of the stance in x and z.
2. "Other arm looks so stiff in place": the LEFT arm was glued by the face (the old plan held it within 0.3 of its place
   by the head). It must act in every beat as the off arm of a real uppercut: tuck and pull back against the drive as the
   right fist rises, ride the chest's turn, then come back to cover. The chest and head must also act more. Lean, twist and head turn were under the
   pros' 25th percentile (lean 20 against 35 to 52, twist 45 against 91+, head 28 against 47+). Aim inside the pros'
   middle half, then keep the legs in their fore-aft planes with leg_planes.py (it must get a "hips stay put" option).
3. Contact blocked from the GAME camera first: fist at least 0.3 clear of the head's right edge on frame 11, measured
   after that frame's real body pose. The arm never into the head.
4. Load arm hangs down and back by the right hip in WORLD space (about 30 degrees back past hanging, about 20 out),
   clearing the right leg by 0.15; never the pro's chest-space arm copied onto a smaller lean and turn.
5. Drive close to the body, the last two frames into contact mostly upward; no stop at the turnaround (fist never under
   0.15 per frame between 2 and 11); the chest throws the arm (hips, then chest, then fist).
6. The left glove stays near the face to guard but MOVES (the old 0.3 limit made it stiff; drop it); the hold alive (small settle, not a freeze), recovery
   weight first and arm last; head tips back about 10 after contact.
7. Supply the onion sheet and side-by-sides (SSB, the pro twin) with the film. Rig to reuse:
   study/masterclass/tools/bruiser_up21_rig.py (the arm controls rig is sound; the keys are not reused).

## Restart from plan v4 (2026-12-11), built straight through on the owner's word
Keys cleared and rebuilt in `study/masterclass/out/bruiser/BrzUp_v4.blend` (rig: bruiser_up21_rig.py; film
`BrzUp_v4_film.mp4`, onion sheet `BrzUp_v4_onion_side.png`, bake `BrzUp_bake.json`).
- Stationary: both soles on the stance spots every frame; hips within 0.15 of the stance (leg_planes.py `put=0.15`);
  rear foot turns 25 on its ball through the drive and hold. Legs sideways at most 8 (front leg in the hold; the plan
  asked 6: a bigger chest turn would splay it more, so the turn was capped at 22-24 toward the target, 16 away).
- Right arm: guard drops in front (out 23), hangs back by the hip (about 20 out, 13 to 18 back), turns through a round
  bottom (slowest 0.18 a frame), drives up close to the body 0.8, 1.17, 1.45 (fastest on contact), contact arm clears
  the head's right edge by 0.32 from the game camera (0.29 to 0.30 on 12 to 14), overhead by 14, small rise and settle
  in the hold, recovery 26 to 38. Arm-top slide at most 1.43 (pros 1.14 to 1.89).
- Left arm: rides the turn and rises in the load, tucks to the chin through the drive (0.45 from its place at 12),
  floats out after, back to cover by 33.
- Head: stays on the target, tips back to -5 at 14 (stance 6, so 11 back).
- Checks: knees 0; arm never through the body; arm in leg 0.04 at most (frame 10); smooth.py roughness 1.72,
  "stops" at 6 (the load reversing into the drive) and 16, 22 (the hit hold); bodystats lean 18, twist 40, head turn
  23 (flagged, under the pros: the planted feet cap the turn), shoulder slide 1.43.

## The Bruiser stance remade (2026-12-11)
The owner, on the v4 film: "ok i dont want the leg to be planted so much in front, looks like a step forward. legs should
be more close. centered under the torso like a typical stance. can be a little front or a little back but nothing too
much". Asked whether that meant the stance itself or only the uppercut, they picked "Change the stance".
- New BrzStance legs from `study/masterclass/tools/bruiser_stance_v2.py` (the design is the legs as the game shows them,
  after Core/Legs.bend; the clip values are searched so the game's bend lands on it, within 0.015). Feet: front sole
  0.22 ahead of the hips, rear 0.51 behind, 1.04 apart across (old: 0.84 ahead, 0.46 behind, 1.46 across); sockets
  under the torso; foot 0.37 behind the knee; lowest corners on the floor (old ones were 0.08 to 0.13 under).
  Written to gold/anim/stance_bruiser.json, out/bruiser/stance_bent.json and BrzStance in AnimClipsKitStyles.luau
  (frames 0, 66, 144; 66 keeps its old breathing difference). Torso, head and arms unchanged. NOT uploaded yet.
- The uppercut re-keyed on it: the narrow stance lets the chest turn 20 away and 28 to 30 toward the target with the
  legs within 5 degrees of their fore-aft planes; legs ride up at most 0.15; feet planted every frame. Contact clears
  the head by 0.38, the left hand tucks to the chin without touching. Checks: knees 0, arms never through the body,
  arm in leg 0.05 at most (frame 10), roughness 1.85, bodystats: leg gap 0.00 (was 0.49), twist 50, head 28, legs
  differ 20 (flagged: both legs now stand alike), shoulder slide 1.38. lune run test: 957 passed, 0 failed.
- Still to do for the stance: upload BrzStance; the other Bruiser clips (BrzHit1 and the rest) still start and end on
  the OLD stance legs, so they will blend from the new stance at their start until they are redone.
- The owner approved the stance ("Looks right"), then: "actually i think the orangeleg is a bit too misaligned with the
  blue leg; should be more forward to be in line i think? they dont have to be parallel but it stil lreads as a step".
  Rear (right) foot brought forward: now 0.30 behind the hips (was 0.51), front 0.23 ahead, 0.53 apart fore-aft (was
  0.73). Sockets widened to 0.66 across, because with the feet in line the legs brushed each other (0.06 to 0.11) when the
  chest turned; now they never touch. BrzStance legs: R { -9.61, 12.15, 6.2, 0, 0.38, 0.07 }, L { -6.2, 11.83, -2.93,
  -0.11, 0.39, -0.03 }. The uppercut kept its keys; legs within 4 degrees of their planes, feet planted, contact 0.38
  clear of the head; arm on leg 0.07 at frame 1 and 0.05 at 38 to 39 (left), both in passing.

## Reviewer on v4 (2026-12-11): "restart"; the owner chose "Fix this take". Fix plan, not yet built
Built on e76c0a2 (BrzUp_v4.blend, stance approved). Paused at 84% of the 5-hour usage window. The fixes, in order:
1. COIL (the main finding: lean 18 against the pros' 35-52, twist 50 against 91+). leg_planes.py with put=0.15,
   ride=0.45, dips -0.05..0.25 on the current stance: toward the target the chest can turn 45 to 50 with every leg
   within 5 degrees sideways (contact -45 lean -4: hips dx 0.12 dip 0.05 dz -0.12; overhead -50 lean -8 bank -4:
   dx 0.15 dip 0.10 dz -0.12). AWAY in the load the front leg splays: turn 30 lean 18 -> 9 degrees sideways, 38 -> 14.
   So load about 25 away with lean 20 (check), contact -40 to -45, overhead -48. Re-key hips at 4, 6, 9, 11, 14, 22, 30,
   38 and snap feet; then re-key the head (head_to keeps it on target) and both arms (their keys convert from root space
   at each frame, so re-run the CHEST and ROOTG dicts from the session against the new torso).
2. Dip in the load (0.08 at 6), rise into contact (dip 0 at 11), not sinking through the drive.
3. Rear foot pivots on its BALL, not its centre: in foot(), shift the location so the toe corners stay put as yaw goes
   to 25 (the skid was 0.31); keep the heel lift near 0.15.
4. Left arm: no key at 6 (zig-zag in 2-9; keep 4 and 9 on one smooth line); pull to the chin by drawing it BACK
   toward the chest (head-space offset about (0.1, -0.2, 0.4)), not across; after 11 give it its own beats of 0.3-0.6
   (float out at 16, breathe at 22, back to cover at 30).
5. Load arm 30 back past hanging: the fist further behind, about z +0.9 at 6-7, rounding the bottom (no V at 7).
6. Right arm clear of the right leg by 0.15 at 5-10 (reviewer's finer grid found 0.01-0.03 into it at 8-10).
7. No dead tail: settle keys later (body 38 -> 40, arm 34 -> 36 and 38 -> 41).
Then: report(), knees, smooth, bodystats, the leg-pair depth, film at real speed, send, commit, push; one new
piece-reviewer run with a side-by-side against SSB jURuDnqkyaM and the pro twin. Rig helpers: exec
study/masterclass/tools/bruiser_up21_rig.py in Blender 5.3 (MCP needs --online-mode, see memory), helpers in
bpy.app.driver_namespace["A21"].
- FIXED (2026-12-11, same day; the owner relaxed the usage pause: wrap up only around 95%). On the approved stance:
  chest 21 away (lean 19, dip 0.08) in the load, 36 toward the target at contact (rising, dip 0.025), 40 overhead,
  30 in the hold; front leg kept upright (a bigger turn put its foot ahead of the knee). Rear foot pivots 15 on its BALL
  (offset found by search so the toe corner stays within 0.08; at 25 the heel swing leaned the leg 10 sideways).
  Load fist 30 back behind the hip (z +0.8), rounder bottom; left arm keys 4, 9 (no 6), pulled back to the chin at
  11-13, its own beats at 16, 22, 28, cover by 33; head on target through the load; settle later (body 40, arm 41).
  Checks: knees 0, arms never through the body, contact clear of the head 0.38, fist 0.88, 1.24, 1.43 into contact;
  bodystats lean 22.8 (was 18.4), twist 61 (was 50), head 39 (was 28), legs differ 29; roughness 1.90; smooth.py stops
  at 6, 16, 22 (load reversal, hold); clearance by an 11-point grid: right arm on right leg -0.02 at 39 (the stance
  itself is 0), left arm on head -0.02 at 11 (the chin tuck), legs -0.01 at 6.
- IN THE GAME (2026-12-11, owner: "Ready for upload"). BrzUp written into KitMoves/BruiserMoves.luau by
  study/masterclass/tools/brzup_to_game.py (every frame, 45 keys, strike 11; to_game.py would put the OLD uppercut
  back, so run this after it). Uploaded through Open Cloud: BrzUp 71235828767869, BrzStance 131123405399959 (the
  remade stance legs). Ids in AnimAssetIds.luau and animations/uploaded.json. NOT play-tested in the game place:
  a Rojo-built place has no map and spawns R15; the game place was open in Play (the owner's window).
  Note: animations/record_upload.py rewrites the whole AnimAssetIds file from uploaded.json (it would add ~100
  retired Axe/Bow/Sam ids and drop comments); edit the two lines instead.
- Reviewer on the fixed take: RESTART recommended (frame-10 arm off the shoulder, arm near leg/head, rear toe corner
  slide, heel lifts, left-hand zig-zag, kinked load bottom, smooth.py, coil under the pros' middle). Owner: "Fix in place".
- FIX 2 (same day): the punching arm keyed on EVERY frame 2-12 so its shoulder pivot (arm point (-0.5,0.5,0) in chest
  space) follows a smoothed path; frame 10's fist put on the arc halfway between 9 and 11 (the arm turns 49 then 50
  degrees, was 75 then 30; pivot steps at most 0.45, was 0.92). Fist pushed out at 4-9: arm clears the right leg by
  0.10 at 8-9 (was 0.03), the head (1.2 box) by 0.05 at 5 (was -0.04). roughness 1.70 (was 1.90), shoulder slide 1.36.
  Left as they were: the rear toe corner slide, heel lifts, the left-hand wind-up path, the load's bottom corner,
  stops at 6/16/22, coil size.
  Uploaded again as 116740697241195.
- HOLD STILL (2026-12-11, the owner's new rule for every animation: "simple, not lively"; holds stay still): frames
  14-22 hold every channel at frame 14's pose (the left arm's beats at 16, 22, 28 and the chest drift removed; its 13
  key removed so it eases in from 11). smooth.py now reports the hold as a stop at 21 (meant); roughness 1.79.
  Uploaded as 109497321498033.
