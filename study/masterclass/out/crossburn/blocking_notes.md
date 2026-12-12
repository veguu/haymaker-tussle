# Cross Burn rebuild: blocking notes (working notes, 2026-12-11)

What the first poses taught, so they are not relearned after a break. These are notes on this rig and this piece, not rules.

## How to pose on q_rig (animations/hand/q_edit.py, the Moonburst session's tool)

- Use the intent edits, not raw turns: `place Body X Y Z world` (the hip line's spot), `orient Body H P R` (heading right of -z,
  pitch forward, roll), `aim 'Right Arm' X Y Z body` (the hand points at a spot, body space from the hip centre: x right,
  y up, z back), `aim Head X Y Z world` (eyes on a spot), then `seat L; seat R; ground L; ground R; seat L; seat R; key all`.
- Raw `turn ... body` on arms after a body turn gave poses that were hard to predict (the right arm went up into the head
  three times). `value X rot 0` then turns works, but the aims are faster.
- In a dry run (`--dry`) the readout re-evaluates the keys, so an edit without `key` is not seen.
- `delete` in q_edit now works (fixed by that session); `tools/unkey.py` is the fallback.

## The R6 crouch on this rig

- The legs are rigid 2-stud blocks. A crouch is the legs sliding up into the torso (`seat`, up to 0.8), so the hips
  cannot go much under about 1.45 studs (standing is 2.0). At 1.3 seat needed 0.9 to 1.0 and failed.
- So the plan's extra sinks in the hold (0.05, 0.15, 0.1, 0.05) cannot all be hip drops. They are made by leaning and
  winding further (the chest top lowers), with the hips at most 0.05 to 0.1 lower.
- A rear step of 0.8 tilted the rear leg 12 degrees and dipped the toe corner 0.17 under the floor; the step is now 0.4
  (lift 22, land 34). `ground` raises a planted pin so a slanted leg stands on its sole's edge (a coiled foot on its toe).

## The pose at 56 (the crouch), as keyed

- Hips at (-0.05, 1.45, 0.55) world, heading 35 right, pitch 35 forward.
- Right arm slid in 0.6 and forward 0.5, hand aimed at (-0.5, 0.45, -1.2) body (over the left hip, in front).
- Left hand aimed at (-1.0, 0.2, -0.75) body (at the left hip, behind the right in depth).
- Head aimed at the target's head (0, 4, -9.5) world.
- Checks at 56: no flags (sockets, soles, overlaps).

## The held draw, as keyed (v014, no flags)

- 80 copy of 56; rear foot lift 82, up 0.08 and back 0.1 at 85, back another 0.1 and landed 88.
- 100 surge 1 (EXTREME): hips (-0.05, 1.55, 0.62), heading 37, pitch 40; hands re-aimed a touch deeper.
- 125 copy of 100. 145 surge 2 (EXTREME): hips (-0.05, 1.54, 0.65), heading 39, pitch 42. 160 copy of 145.
- 170 last coil: hips (-0.05, 1.53, 0.66), heading 40, pitch 43, hands deepest (right -0.6 0.33 -1.1, left -1.1 0.08 -0.65).
- Chest top heights 3.09, 3.08, 3.03, 2.99: the sink is the lean.

## The fighter's blocking, finished (commit 3230517, every key passes q_edit's flags)

- 170 lift R, 171 lift L (both carried through the dash). 172 rising, heading 20.8 pitch 30, right hand sweeping across
  (0.4 0.4 -1.7 body). 174 the pass (EXTREME): hips (3.62, 1.8, -9.54), pitch 60, right hand (5.24, 3.53, -9.03) world,
  left lagging low (2.08, 1.6, -10.4). 176: pitch 55, left trailing back (3.17, 2.3, -13.6).
- Arm slides from the crouch are zeroed from 172 on (they left the right arm's top beside the head).
- Skid: 184 hips (5.64, 1.5, -14.87) lean back 20; 196 lean back 14; 212 lean back 10, both feet landed at
  R (7.20, 0, -17.42), L (6.28, 0, -18.10). The knees slide 0.65 to 1.0 ahead so the feet stay behind the knees (the owner's
  knee rule) while the hips stay behind the feet (braking).
- Rise: 240 hips 1.72, 280 standing (6.74, 1.95, -17.76), arms hanging from rest, head straight with 15 degrees toward the lens
  (aiming the head at a spot past the lens rolled it: use `value Head rot 0` plus `turn Head y 15 body`).
- 322 hold, 326 right fist (arm turned in 10, shoulders up 0.03), 328 left fist, 338 settle (head tilt 3), 470 hold,
  478 right arm up 45 in front, 480 chest turns 3 right, 482 arm snapped out 32 and back 10 (EXTREME), 490 back, 570 end
  (head lifts 2).
- Known weak spot: at 174 the spread right arm points toward the opening camera and reads as a block (2 frames before
  the card). Judge it at speed; if it reads badly, swing it further back.
- Stale keys bit three times (head roll, left arm, arm slides): when re-keying a span, `delete` that control's keys there first.

## Next (in order)

1. The target: guard 0-170 (fists up, forearms 0.4 apart, weight back), 100-130 its small retreat step (lift 118, land 130),
   the flinch 178-196, the head turn 196-210, the two turning steps (lift 205 land 222, lift 228 land 248) ending
   facing the fighter's back, head down 255-285, right hand up 280-318, breath 326-332, jolt 336-342, hang drift to 376,
   then hidden at 384 when the six Loose-* parts take over (head 384, arms 388, torso 392, legs; land 398-420, settle 450).
2. The props: wound stage/scale at 176+, floor X crack 186-205, flood 350-420, ember 380-470.
3. The look channels on CrossCam (saturation, vignette), CONSTANT pose sheet beside the references, then spline,
   life layer, cleanup, bake, checks (section 10 of the plan).

## Where it stopped before (2026-12-11, usage at 62 percent of the 5-hour window)

Next: the release and dash, 170 to 176 (plan beat 5): lift both feet at 170, the stand-in Travel path is already keyed;
pitch about 60 forward by 174; the right arm sweeps to full spread at 174 (25 above level, back); the left lags 172 to
176 and trails at least 60 back with reach under 2.4 to the target side; the reference is clip frames 42 to 48 of
`%TEMP%\claude-yt\8YagvNMND9I\hq_295.9.mp4` (arms cross low as the body rises, then open level wide). Then the skid
184 to 212 (feet ahead, hips 0.7 low, lean back 20 to 10), the rise 212 to 280, fists 322 to 328, the burst settle
338, the chiburi 470 to 490. Then the target, then CONSTANT pose sheet, spline, life layer.

## Camera (blocked, v004, stills sent)

- Opening from the fighter's right (+x 16, then 15 at 160, lens 30 to 28); aim follows the dash to (2, 3, -8.5) by 174.
- Jump on 180 (the card's black-to-white flip): camera (4.587, 2.6, -27.014) Roblox, aim (4.225, 2.7, -15.02), lens 45;
  creep 0.4 by 322, back by 342, push 1 stud and lens 42 by 570.
- Stand-in dash: Travel heading -20.8 (path direction (0.355, -0.935)); 2.6 studs by 172, 10.2 by 174 (the pass, 3.6 to
  the side of the target), 14.0 by 176, 15.3 by 180, 15.9 by 184, 17.6 by 196, 18.4 by 212.

## Promised to the Moonburst session (2026-12-11)

Write `study/masterclass/tools/qbake.py <master.blend> --rigs Fighter,Target --out bodies.json`: every frame, the six deform parts read
through `q_rig.part_world(rig, part)`, converted to Roblox axes with `r6_rig.M` inverse, relative to each body root as
`moon_blender.py` line 305 writes them (the format twobody.py and moon_clips.py read). Check with a round trip through
`moon_clips.py` (the v4 round trip gave 0.000024). Moonburst will use it, not write a second. Do this first, before the target.

## Bake (2026-12-12)

`tools/qbake.py` written and checked: worst rebuild 0.000006, moon_clips round trip 0.000013. Both right-foot plants (34, 88)
grounded (they sat 0.2 under). Left for splining: in-between dips up to 0.12 (L 47-55, L 171, R 236-239).
twobody: the fighter's left arm cuts 0.27 into the target's left arm at 173 (the pass): fix it when the target's guard is blocked.

## The target, blocked (2026-12-12)

- Guard rebuilt as an R6 boxing guard: arms slid in 0.25 and forward 0.35, blocks near level with the fists at chin height,
  angled in (the first try, 45 degrees up, read as a reach). Tightens at 56, retreat step 118-130 (rear foot 0.35 back),
  creeps up to 160, held to 176. Flinch 184 (twist 10 away from the pass, head down 0.1, guard tighter), eased by 196.
- Head over the left shoulder 70 by 210. Two pivoting steps: left foot 205-222 (pivot on the right, body heading 115),
  right foot 228-248 (pivot on the left, heading 40 = facing the fighter's back and the camera). Hips 1.86-1.95.
- Look down 25 at 285, arms hanging at the sides (pointing forward they foreshortened over the chest and hid the X);
  right hand up a little in front at 318, under the X; breath 332; jolt 342 (chest back 8, head back 10); hang to 376; held to 384.
- R6 lessons from it: (1) the two legs touch side by side, so a planted foot whose block is turned off the body's facing
  pushes its corner into the other leg: `pivot L; pivot R` at every step pose. (2) A rigid leg cannot lift its foot: slide
  the Knee up (`value Knee.L loc y 0.45`). (3) Rear foot 0.35 behind, not 0.5. (4) `delete all F0 F1` also deletes the plant
  switch a `lift` keyed on F0+1: re-run the lift.
- Fighter: near arm keyed at 173 trailing back and up (it swung through the target's guard). twobody passes on every frame
  (closest 0.31). Left for splining: at 173 his left arm is 0.14 into his own left leg (one in-between frame mid-dash).

Next: the props (wound 176+, floor X 186-205, flood 350-420, ember 380-470, the six Loose-* parts 384-450 with the target
hidden from 384), the look channels, then splining.

## The break, blocked (2026-12-12)

`tools/cross_break.py 384` snaps the six Loose-* boxes onto the rig's parts on 384 (matrix difference 0), hides the rig's
body from 384, sizes the loose head to the visible 1.2 cube, and hands the two wound strokes to Loose-Torso (a second
Child Of, influences switched on 384). Falls keyed by hand with q_edit `obj` edits: head forward 384-404 (face down, one
bounce rolling onto its back by 418, slide to 430); near (left) arm out 388-405, far arm 390-407; torso topples back off
the legs 392-414; legs tip outward 398-418; bounces a quarter of the drop or less; all still by 442. Floor: rests at
0.00-0.01; in-between dips of 0.04-0.06 left at 402-407 for the landing handles in splining.

## Props, look and markers (2026-12-12)

`tools/cross_props.py` keys them from the plan's cue list (one typed key per entry): wound strokes born on 184 (hairline),
opened to 0.6 wide 336-340, stage 1/2/3 at 184/336/380; floor X crack 186-205, flood 350-420, ember 420-570; camera look
saturation 0 -> -0.3 by 160, -0.1 from 336; vignette 0 -> 0.35 (160) -> 0.4 (212) -> 0.45 (330); one blur still on 336.
Markers: pass 174, cut 176, cracks 186, drip1 268, fists 322, frames 332, burst 336, flood 350, burn 380, break 384, flick 480.
Fixed: the wound strokes were turned about the chest's vertical axis (they poked in and out of the chest and read as one
flat line, then a slab); now turned about its normal (cross_setup.py fixed too). Checked on renders at 300, 341, 420.
Bake: blender -b out/crossburn/crossburn.blend --python tools/qbake.py -- --cam CrossCam --objects
"Target_Body,Wound1,Wound2,FloorX1,FloorX2,Loose-Head,Loose-Torso,Loose-Left Arm,Loose-Right Arm,Loose-Left Leg,Loose-Right Leg"
(qbake now also bakes each object's and the camera's numeric custom properties: "p" and "Look").

Next: the CONSTANT pose sheet beside the reference keys, then spline (handles: VECTOR on landings, plants and impacts;
holds held still, no life layer, per the owner's 2026-12-11 "simple, not lively"), cleanup, bake, the section-10 checks.

## Splined (2026-12-12)

Every rig key BEZIER (auto-clamped, holds still, no life layer); VECTOR keys on the fist snaps 326/328, the flick 482, the
flinch 184, the jolt 342 and every loose piece's landing. Breakdowns rest planted soles at 49, 51, 171, 238 (fighter) and
211, 221, 225, 234 (target). Checks (moon_clips --run, twobody, floor): fighter knees PASS, smooth 0 stops, no arm through
the body; twobody PASS every frame; loose pieces on the floor. Left: target knees fail on one frame (247, right foot 0.21
ahead of the knee as it lands: breakdowns at 234/245 made it worse and were removed); soles dip 0.03-0.06 on a few
in-between frames (fighter 47-55, target 220-246); fighter's left arm 0.14 into his leg on 173.
Next: real-speed preview film, then the effects script, scene player, Studio visits.

## Plan 2b: bodies re-keyed from R6 clips (2026-12-12)

The owner on the splined typed-pose version: "yeah the anim looks super weird, the original was way better", then
"Rebuild from R6 refs". Both bodies now come from real R6 clips through `tools/cross_src.py` (recipe
`out/crossburn/r6_recipe.json`), blocked on Constant: fighter = game Stance, Juni (fancyslash download: crouch 45/96/123,
release 136, rise 150, calm stand 204), toolbox Dash (10, 16), game HitSkid (2, 8), UnEquip's arm (30/38/46) for the
flick; target = toolbox Blocking (20), Parryed (7, 40, 36) for flinch and jolt, Sword Walk (15, 45) for the turn,
Juni 204 for the stand. Film: out/crossburn/r6_blocking.mp4. Weak spots: the crouch reads poorly from the front-side
camera, the 174 pass is a jumble at the lens, the flick arm crosses the body.

## Target frozen, shot 2 reversed (2026-12-12)

Owner: "why does the victim turn" -> "Yes, keep it frozen" -> "Reverse shot 2". The turn was my invention for the camera.
Target now: Blocking guard to 176, toolbox blockbreak (9922537347) at 6 on 184 (the guard knocked open), frozen on its
frame 30 (arms hanging, chest open) to 383, the burst's jolt on 342 (blockbreak 12). Shot 2 (`tools/cross_cam2.py`): from
180 the camera stands at (9, 3.4, 2.5) at the target's right front, aim (2.6, 3, -13), lens 38 -> 36; the target big on the
left with the X toward the lens, the fighter small on the right with his back turned. Creep/kick/push frames kept.

## Shot 1 widened, flick from Juni (2026-12-12)

`tools/cross_cam1.py`: opening side view from (15, 3, -4.6) to (14.4, 2.9, -4.6) by 160, aim (0, 2.4, -4.6), lens 30 -> 28;
from 175 aim (3, 2.8, -9.5). The crouch now sits whole in frame. Flick: Juni 245 (arm up and out) on 478, Juni 237 (snapped
down and out) on 482, Juni 204 (rest) on 490; reads from behind. Pass (172-176) still the Dash clip's forward arms.

## Splined (2026-12-12, plan 2b)

`r6_recipe.json` with interp BEZIER and sharp (VECTOR) keys on 172/174/176/184/482 (fighter) and 184/342 (target), then
`r6_post_edits.txt` through q_edit (crouch grounded and seated at 56/160/169, the 0-20 hold an exact copy of 0, the frozen
target grounded with its left arm swung clear). Re-run order: cross_src -> q_edit post-edits -> cross_break 384 -> qbake.
Plants: fighter [0,20] [56,169] [250,570]; target [0,176] [200,570]. Checks: twobody PASS every frame; no sole more than
0.1 under the floor; knees fail where the clips themselves lead with a foot (fighter's skid 201, target's jolt 342, the
crouch's front foot) - kept, the reference wins. Film: out/crossburn/r6_spline.mp4.

## Start without the turn; the pass as a cut (2026-12-12)

Owner: "id rather them just lean and ease into the anim ratther than some extra rotation stuff" -> fighter at heading 20.8
from frame 0, the Juni-45 step key removed; stance eases straight into the crouch. Owner: "the mid dash anim does not read
like an attack, looks like they are just leaping forward" -> arms keyed on Rashomon 42-48 (post-edits): hands crossed at
172, sweeping open at 174, spread wide at 176, trailing open into the skid at 184. Legs still the Dash clip's stride.

## Retimed to 5 s, empty-hand fighter (2026-12-12)

Owner: no flick ("theres no sword"), "wayyy too slow", "reads like a sword slash not a hand slash", "looks like theyre just
jumping forward". tools/cross_retime.py maps every timed thing old->new (0-56->0-24, hold 56-169->24-60, the dash/pass/skid
unchanged, the stillness 212-336->103-151, burst onwards shifted, tail 442-570->257-297); markers now pass 65, cut 67,
burst 151, break 199, end 297; the flick keys and marker are gone. Fighter re-sourced from empty-hand clips found by the
reference search (refs/handchop/, no R6 footage of a hand pass-through exists that we could find): crouch and launch
DashM1 115849418704295 (0, 0.08, 0.17 s, hips drop, feet stay down), run-through body Front dash 1 109085600225982
(0.17, 0.36 s), hands crossed then snapping open forward from Attack 2 9955217406 (0, 0.28, 0.33 s; new "p" key option
tips the upright clip's arms forward with the lean), settle Attack 2 0.45/0.62 s. Re-run: cross_src -> post-edits ->
cross_break 199 -> qbake (checks --to 198). Backups of the 9.5 s version in out/crossburn/pre_retime/.

## Fighter as Carolina Smash (2026-12-12)

Owner: "we need more fitting references, looks nothing like my vision ... look at like aba's all might moveset that has a
dash arm slash thing". The move is ABA All Might (Prime) "Carolina Smash" (hotbar slot 4): reference H0-TvCiYbK0 about
1:30.25-1:30.9 (with the short dash) and 4:31.5-4:32.3 (best body read); sheets in refs/allmight/. Beats taken from it:
arms raised up and out (9 frames), forearms crossed in an X in front of the face, an upright glide with no hop or run
cycle, both arms ripping outward together at contact, a wide stance with the arms swept down and out, held. ABA stops in
front of the target; we keep the owner's run-through (ends behind, back turned). Bodies: stance 0, block 20 (the crossed
guard, held 26-60, glides through 60-65), brake 6/18 (the sliding stop 69-75). Arms keyed from the footage with
tools/cross_aims.py (aim points from the measured torso, printed as a q_edit command, then appended to r6_post_edits.txt).
The hand-clip version is kept as r6_recipe_v3_handclips.json / r6_post_edits_v3.txt.
