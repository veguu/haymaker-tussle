# Trickster: Roll forward (`TrkT`, `TrkTStop`) and backward (`TrkTBack`, `TrkTBackRun`), the full animation plan (v5, 2026-12-11, for the owner's review)

**What this is.** The full plan for the body clips of the Trickster's Q, the Roll (`CombatConfig.Specials.FlipTrap`,
shown in game as "Roll"). It replaces section 5 of `design/kits/ringout_mobility_anims_v1.md`. Nothing here is built,
uploaded or changed in the game. It is a proposal: you plan the moves, and this expands the move you agreed ("short,
sharp and evasive", a real dodge roll, with no key held a **backward** roll that keeps facing the enemy, as a **second
clip**, one clip per direction) into something a builder can key without guessing. Version 3 was a rewrite of v2 after a
review found 41 gaps; version 4 answers a second review's twelve gaps (both lists are in the "Revision notes" at the
end). The biggest in v4: the stance is now waiting on your stance-legs plan (wide A, legs kept as keyed), not on a fix
of my own; one channel carries every chest pitch; the body never rises with nothing on the floor; the run-out is real
running strides that hand over to the Sprint in step; the stop's step lifts the way you asked on 2026-12-03; the A/D
turn pivots on the planted foot; the crouch uses the modest leg ride-up the pros use. Version 5 answers a third
review's nine gaps: the `Roll` curve now stays inside its own 25-a-frame ceiling everywhere (one table, 5.10); frames
0-3 are re-derived from the R6 leg with the hip line's tilt included (a new R6 fact, 2.4); the rise check measures what
the eye reads; the "kneel" is renamed to what an R6 leg can show (a deep two-foot crouch on the toe edges); the backpedal
is redesigned so no foot ever ends up in front of its leg's top; the run-out now carries the Sprint's chest swing and
fists-forward arms into the hand-off; the steps use your own 2026-12-03 method (the leg's top moved forward, the leg
bent back); the sideways leg leans the move depends on are put to you as a question; and the forward get-up (frames
15-17), which my geometry check shows v4 could not key, is now an open choice between three routes with a blocking test
before any key (section 4.5, question 12).

**Why there are now four clips, not two.** Each direction has a **main clip** and a **companion** that shares its first
16 frames exactly and takes over at frame 16 when the case is the other one (section 4.6 and 5.6). Forward, the main
clip `TrkT` runs out of the roll into running steps (the common case: W, A or D picked the forward roll and is usually
still held), and `TrkTStop` lands, crouches and steps into the stance (no key). Backward, the main clip `TrkTBack` lands
in a deep low crouch facing the enemy and rises into the stance (no key, the common case), and `TrkTBackRun` comes up backpedalling
(S or another key still held). v2 put the no-key landing on the only clip, so with a key held the planted feet skated
through the run-off and the 0.2 s fade (the Jet Dash's finding 2).

**What it is based on, all read in full for this plan:**
- the reference study `design/kits/plans_v2/research/roll_references.md` (Deepwoken from the front and from its own
  behind camera, the Vanilla Loop mocap from behind, the R6 Studio rolls, the toolbox rolls measured against the 48 pro
  clips, real dive, forward and back rolls, judo breakfall, the New Frame Plus dodge essay);
- the project facts `design/kits/plans_v2/research/roll_facts.md`, rechecked for v3 against `a19bf93` and for this
  version against HEAD `2763d0f` (2026-12-11). Since the facts' last check (86710e7) the bombs code was committed
  (`c7f41f4`: `FlipTrap.PopSeconds` 0.15, the `FlipTrap.Bombs` block, `Core/BombDrop.luau`, `run.FlipTrap` rewritten on
  it, `KitFx.flipTrap` drawing the bombs). Since `a19bf93` these commits bear on this plan: `f2beda5` (the stance-legs
  plan `design/kits/stance_legs_plan_v1.md`), `44c9471` (AnimController's `STANCE_OWN_LEGS`, still empty at HEAD),
  `7c567a0` (your answers to that plan: "Yes, legs first" and "Yes, wide A", for kit stances only), `4677e0a` (that
  plan's step B findings and its step C leg design for every kit, the Trickster's included, for your review) and
  `f800161` (the Tempest's K16 stance keyed as the first example, not yet uploaded or reviewed). `43d1122` (the first hit
  to land cancels a special without `ArmoredWindup`) leaves the Roll as it was: `FlipTrap` has no armour, so a hit before
  the dodge window still cancels it (section 6.7). `TrkStance` itself is unchanged in `AnimClipsKitStyles` at HEAD.
  Every other number the facts give for the Roll (the shape, the dodge, `runT`, the flight, AnimController) still holds.
  The bombs numbers below are read from the committed code, not the facts file;
- the method `design/kits/plans_v2/method_blender_r6.md` (all of it), and the Jet Dash J5 review
  `design/kits/plans_v2/research/jet_dash_J5_review.md` (all ten findings, each answered for the Roll in section 1.3);
- the v1 plan: sections 0, 1, 5 (the Roll), 6, 7 and 8 with its "Answered 2026-12-07" block;
- the bombs plan `design/kits/plans_v2/trickster_bombs_plan_v1.md` section 0 (your answers of 2026-12-11) and the code
  it produced;
- the code read for this version: `AnimController.luau` (`OWN_LEGS` 69-73, `STANCE_OWN_LEGS` 74-78 and its use at
  975-990, `FREE_AFTER` and `FREE_FADE` 172-227, the run pace 931-939, the Sprint's weight and speed 958-973, the end
  fade and run-off hand-off 845-857, `QRunEnded` 1382-1398); `AnimClips.Sprint` (all of it: `seconds` 0.533, the legs
  swinging +72 to -46 and +46 to -72); `GameConfig` (`SprintBlendLow` 6, `SprintBlendHigh` 22, `RunVariantSpeed` 18,
  `RunRampStart` 1.05, `RunPaceMin` 0.45, `MaxSpeed` 50); `SpecialController.luau` (`runT` 482-542, the `onEnd`
  gate at 522-526, `play.FlipTrap` 551); `SpecialService.luau` (`run.FlipTrap` 1165-1200); `Core/QClip.luau` and
  `tests/QClip.spec.luau` (lines 38-51); `Core/Legs.luau` (`Legs.bend` 441-459); `Core/BombDrop.luau`;
  `Fx/Kits/KitFx.luau` (`flipTrap`, lines 880-900 and 1033-1043); `animations/hand/q_rig.py` (all; the rotation orders
  at lines 116-122, the Knee box at 134-140, the arm box), `q_rig_proofs.py` (its index and sign table),
  `q_edit.py` (its vocabulary, readout and `PAIRS`, lines 1-50 and 420-497); `study/masterclass/tools/bodycheck.py`
  (header and pairs), `bodystats.py` (line 17), `animations/hand/motion_checks.py` (its `run`);
- a geometry check I wrote for this version with the R6 part sizes and the rig's own joint layout (rigid 2-stud legs
  from the leg top's centre, arms with a 1.58-stud reach from the shoulder pivot, a 1.2-stud head on the neck), which
  produced every height, reach and clearance number in sections 4 and 5. It lives only in the session scratch
  (`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\roll_rev\geo.py`), which a reboot can
  clear. It is a check on paper, not a pose source: the rig's readout decides every number when it is keyed;
- the vault (LihFolk Vault V2), searched only in the folders that fit:
  `08 Animation/03 Authoring/Spin and Whole-Body Rotation Moves.md` (turns accelerate; extended, separated limbs; a
  tucked blob does not read; rotation sampled every frame; the game must not rotate the root during a spin clip);
  `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash" (the 45 % push past the travel pose and the 18 %
  settle past upright) and "Jump and landing" (2-4 frames down, 4-8 recovery);
  `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the last section, the Jet Dash's
  "leaning slide", its line on sliding a leg's top into the torso, and "the frames right after a hand-off marker must
  continue the motion that is handed over");
  `56 Field Notes/Session Review - Cross Burn remake and Moonburst (2026-12-06).md` (the only Session Review about a
  Blender-keyed body); `56 Field Notes/Repeat Mistakes Checklist.md` (the "Every piece" and "Animation" lines);
  `56 Field Notes/R6 Leg Poses - Rotate on the Hip and Plant Every Frame.md` (read in full for v4: the first rule and
  the "step goes UP, then forward, then down" line; the attempt-20 lesson on `Legs.bend` and `leg_room.py`; the
  attempt-21 lesson that a planted R6 leg stands on its lowest corner, its top at 2 cos(tilt) + 0.5 sin(tilt), and that
  the pros' leg tops ride up 0.33 to 1.26, median 0.6, while the legs lean 33 to 64: "a modest ride-up plus a real
  lean is the R6 way"; the Cross Burn crouch lesson, hips about 1.45 to 1.55 with the sink put into the lean). No
  Session Review covers a roll, a dodge or a Q move.
- your rules and the project memory, each named where it applies: whole body moves as one, the chest throws the arm,
  knee in front and foot behind, R6 poses must be possible, movement realistic and curved, animate a person not a path,
  learn R6 principles not copy clips, animations must flow, movesets serve ring-outs, don't jump to extremes, films at
  real speed, references are examples to learn from, saved notes are examples not rules, find references myself.

**Evidence marks.** **(measured)** = read from the code or the clip data; **(computed)** = my geometry check with the
R6 part sizes, to be re-read on the rig; **(research)** = a reference in the study shows it; **(vault)** = a vault note;
**(owner)** = your words; **(mine)** = my own choice or invention, open to your veto. Every number is a **starting
value**, to be set while looking at the render beside the reference, one edit at a time, through the method's edit
tool. None of them is a table to type into a script.

**Frames and words.** 60 a second. Frame 0 is the press, which is also each clip's frame 0. The root first moves on frame
3 (the strike). **Roll** is the somersault, counted continuously (a forward roll passes 90, 180 and 270 and ends at 360),
forward positive for the forward clips and backward positive for the backward ones. **Turn** is the chest's turn to the
right (the stance's 54). **Bank** is the body's sideways tilt in its own frame, positive with the left shoulder going
down while upright (section 4.0 explains why a constant bank becomes the diagonal path across the back). **Hips** means
the hip line's centre, the `Body` pivot at the torso's bottom face; **hip place** is that point's side, height and
forward distance from the root's spot on the floor. **Torso** height is the torso centre's height above the floor (the
stance's is 2.92). **Flex** is a leg's bend toward the chest from the torso's own line (0 = hanging along the torso,
negative = past the line behind). Space is the root's: forward is the way the root faces.

**Where I went against a default, in one line each (your judgment rule):**
- `q_rig.py` builds with `knee_up=0.8` and `knee_forward=1.3` by default (a leg's top may slide 0.8 up into the torso
  and 1.3 forward of its socket). Here the rig is built with `knee_up=0.45` and `knee_forward=0.65` (section 9.2). The
  up-slide (the "ride-up") is a keyed channel with a planned value on every frame: the stance's own (about 0.13 today)
  everywhere except the named frames: the front knee's give on the take-off (forward frames 1-3, up to 0.30, 4.1), the
  passing leg's tuck (0.25 for two frames, 4.8), and the landings, where it deepens to 0.40 at the bottom of each crouch
  (sections 4.8 and 5.7). That is the modest ride-up the vault's leg note measured on 48 pro clips (0.33 to 1.26, median
  0.6), not the Jet Dash's 1.4-stud slide that read as a limb through the body; question 4 offers the crouch without it.
  The forward slide is no longer banned (v4 banned it): it is your own 2026-12-03 step method ("MOVE the entire leg
  forward ... and BEND the leg backwards"), so it is keyed with a planned value on the stepping leg of every step and
  stride only, at most 0.6, and on the stop's long step the chest squares up toward 30 degrees while the leg steps so
  the slide goes mostly forward instead of sideways (section 2.4). Every other frame holds the stance's own (about 0).
  `q_edit.py`'s `seat` verb is used only on the frames named above.
- The vault's Spin note says "key the rotation every frame". The method forbids writing a value per frame from a script,
  so the roll is keyed at most 2 frames apart on a single-channel `Roll` control that cannot take the short way round
  (section 4.0), and the bake samples every frame, which is what the Spin note's rule protects.
- The method (section 16) says to switch `Body` to quaternions if its channels flip. Instead this plan adds a `Roll`
  control with one rotation channel for the somersault, because `Body` is Euler `ZXY` on the rig as built (not `ZYX` as
  the method's line 209 says), which would put gimbal lock on the somersault itself at 90 and 270 (section 4.0).
- The method (line 940) orders "the arm pins (3.5), built and proved, before the Claw Drag and the Roll", and line 969
  calls the hand plant "a pin of under one frame". Every hand contact here is a one-frame touch on a body moving 1.1-2.2
  studs a frame (section 2.4), and the one backward push is a slap and shove that leaves the floor the next frame
  (section 5.3), so no hand ever needs to hold a world spot. I skip the arm pins for the Roll and say so here.
- The Repeat Mistakes Checklist says "nothing found by Claude and never approved" and "the body started from one real
  clip, re-timed". Both are overridden by your later words: "find references myself" (2026-12-06: search my library,
  banks, YouTube and public sources and go on) and "learn R6 principles, not copy clips" (2026-12-06: animate our own from
  a video reference using written R6 principles). The latest rule wins. Every reference here was found by me, so
  question 9 asks you to approve the set, and filing them in the VFX Reference Library is a build step (section 11).

---

## 0. The plan on one page

**Forward, `TrkT` (W, A or D held).** On the very first frame the Trickster pitches forward over his lead (left) leg:
his chest tips, his head drops and moves ahead, his rear (right) leg kicks up behind him, his lead hand swings out to
the left and down, and his rear hand is flung out wide to the right and opens: the three bombs leave it at frame 1.8,
the release the bombs code already uses, and the outline from behind gets wider on every one of frames 1, 2 and 3.
With A or D, his body pivots on the planted front foot to face the roll's direction inside these same 3 frames, so
nothing yaws after the set-off and no planted foot skids. On frame 3 the root leaves at 135 studs a second and he dives low and flat,
the kicked right leg spiking up behind his back (frame 5), the lead hand reaching for the floor. The hand touches
(frame 6), then the roll goes over the left shoulder, down the shoulder blade and across the back to the right hip,
with the body on the floor on every frame from 6 to 15 and the head tilted and turned clear of it. Banked hard onto the
shoulder, he throws both legs up into a sideways V with both arms flung wide: an X from behind, held for 4 frames
(9-12). As the run slows the turn speeds up, the V topples over the left shoulder (13), and he arrives on his back and
right hip as the run ends (14). He comes down onto his seat (15) as his left hand slaps the floor by his hip, and gets
from there onto his right foot by the route you pick in question 12 (section 4.5: v4's "the hand lifts the hips to 1.35"
cannot be keyed, because a hand under a shoulder that high can only hold the hips at about 0.8 to 1.25). The frame the
right foot is planted under the hips is called P below (17 in v4's timing, about 19 in the recommended route); from P on
something is on the floor every frame. With the key still held he drives off that foot into two and a half real running
strides, each with both feet off the floor for a moment, their timing lengthening toward the Sprint's, his chest picking
up the Sprint's swing and his fists coming forward into the Sprint's guard, and the game's Sprint takes over in step
with his legs.

**Forward, no key: `TrkTStop` from frame 16.** Once the right foot is under him (P) the chest comes upright over hips
the planted leg holds up, which is the highest the body gets; then the right leg rolls on over its toe edge (P+2, the
rear leg's drop), the left foot slaps down (P+3), and the legs sink into his hips (the modest R6 ride-up) to the bottom
on P+4 with the chest 22 degrees forward and the body dropped a little onto its rear side: a deep, low crouch on the toe
edges of both feet, the rear leg slanted far back. He holds it for 5 frames, still but not dead, while the coast dies
under him. Then he rises with one long step (the left leg's top moves forward and up, the leg bent back, the foot lifts,
comes through and lands in front, the chest squaring toward the step) and a short second step of the right foot into
his stance (question 3 offers the JKD slide instead), settling a hair past upright. The first bomb goes off at frame 30
(fixed by the bombs code), during the hold or the lift.

**Backward, `TrkTBack` (no key, or S).** He keeps his eyes on the enemy and falls backward on purpose. On frame 1 his
front foot kicks up toward the enemy and his hips drop; on frame 2 his rear hand flings the bombs out wide by his right
hip and both legs swing up toward the enemy while both arms throw forward. He sits hard on frame 4 as the root yanks him
back at 125 studs a second, rolls onto his back (6), and his legs swing up toward the camera into a V held for 4 frames
(7-10). At the top he slaps both hands beside his head (9) and shoves (10): the hips pop up and over his right
shoulder at 25 degrees a frame, the fastest turn of the clip. He comes over his right shoulder and upper arm and his
right foot lands far behind him on its toe edge, the leg slanted low and long (14), and the body's backward speed rocks
him up over that planted foot, his head snapping up to the enemy before his chest. With no key his left foot plants and
his legs sink into his hips into a deep two-foot crouch (down, and a hair back with the momentum, never toward the
enemy), he holds it, and rises into the stance facing the way he started. With S (or any key) still held,
`TrkTBackRun` brings him up backpedalling instead, each foot reaching back, landing behind its leg's top and lifting
before the body passes over it.

**Where the oomph comes from, in one line.** The outline widens on each of the first three frames (pitch, kick, arms
flung out); the strongest pose (the kicked-up leg and wide arms) comes while the root is fastest; the legs whip from
stretched to up in 3 frames; the turn speeds up while the travel slows; a hand slap and push lift him off the floor;
and the body either drives out of it in real running strides or rides over a planted foot into a hard, held low crouch
and steps out (section 3).

**What is new against plan v1 section 5:** a full roll, not a half roll; a 4-frame sideways V in the middle, not
"smallest for frames 5-14"; the landing keyed from the real arrival at frame 14; `free` at 20, not 13; the bombs flung
by the rear hand at the release the code uses; four clips (a run-out and a stop per direction); a recovery in real
steps; a held crouch; the legs protected from the game's live leg bend (`OWN_LEGS`); no time jump on a blocked run; the
facing turned inside the startup, pivoting on the planted foot.

**What it costs.** Keying four clips (two of them only from frame 16) in Blender on the method's rig with one new
control and one new switch, both proved before any key (section 9.2). Five method tools still to write and additions to
two that exist (section 9.3). About fourteen code changes, each needing your agreement (section 9.1). Two things block
keying: the Trickster's new stance from your stance-legs plan (section 2.3, question 2), and your pick of the forward
get-up route from a blocking sheet made on the rig without Studio (section 4.5, question 12). Two rulings shape frames
you will see most: the sideways leg leans of the candle and the passing legs (question 2c). One Studio visit at the end
(section 11).

---

## 1. What is wrong now, and how to tell

### 1.1 The clip the move plays today

The Roll plays the old `TrkT` (`AnimClipsKitStyles.luau` 1028-1041, uploaded 128217165397783). It is 36 frames long,
with strike 4 (one frame later than the move's startup) and keys every 5-6 frames (measured). It is a full forward
somersault about the waist at standing height:
- the torso centre stays at 3.00 studs from frame 10 to frame 21;
- nothing touches the floor from frame 8 to frame 20;
- the feet reach 5.33 studs up at frame 17;
- the torso pitches 120 degrees by key 10 and on through 177, 235 and 340.

The game turns every run to face its path, so with no key held today the Trickster spins round at the set-off and
front-flips away from where he was looking, and he still faces away afterwards (measured, facts 3.3, 4.2).

How to tell, in the game today:
- **From the side:** the body turns over in the air at full height while the root slides 16 studs under it. It is a
  flip hung on a moving pole, not a roll.
- **From behind with no key:** the character turns its back to the enemy and somersaults away.
- **From behind with W:** the outline shrinks, the feet pop up above the head, and the outline comes back. That is
  symmetric and never touches the floor, so it reads as "jumped and kicked", not "rolled" (research 2.6).
- **Timing:** its strike is frame 4 while the body leaves on frame 3, so the first frame of travel shows the body still
  winding up.

### 1.2 What plan v1 section 5 would have got wrong (checked against the facts and the references)

1. **"A half roll, about 180 degrees."** Every reference that reads as a roll turns a full turn: Deepwoken about 360 in
   about 20 frames; the toolbox rolls 315-385; the mocap and the real rolls 360. A half roll leaves him upside down as
   the run arrives, with 11 frames to stand up, which reads as a fall (research 7.2). Spread over frames 1-16 the turn
   averages about 19 a frame and peaks at 23, inside the toolbox Backroll's 25 (research 2.8).
2. **"As small and low as it gets for frames 5-14."** The clearest frame in every reference is the legs-up candle in
   the middle (research 7.3). A blob for 9 frames is the "tucked blob does not read" fault (vault, Spin note).
3. **The arrival at frame 16.** The stepped run arrives at about frame 14, not 16 (measured, facts 2.2).
4. **`free` at 13.** That is before the run ends and before any foot is down, and it fails the spec window the Jet
   Dash's spec uses (`travelEnd` 19.2, `free` between 18.2 and 27.2; facts 6.3).
5. **"Recovery frames 16-25" ending in the stance.** With no key the body still coasts at about 2.7 studs/s at frame
   25. If the clip ends there, its last 5.4 frames fade into the boxer's Guard and LiveLegs' walking legs, not the
   Trickster's stance (measured, facts 3.5).
6. **"The hands leave the take-off point visibly."** The plan never said which hand. The bombs are now agreed and coded:
   they leave a hand at 0.03 s and the client draws them from 0.9 studs right of the root (section 2.2). This plan keys
   the rear hand there (sections 4.1 and 5.1).
7. **The keyed legs were assumed to show.** LiveLegs' `Legs.bend` re-poses any leg near the floor under an upright
   body (facts 3.5; its exact terms are in section 2.3). The take-off and the landing would be rewritten unless the
   clips are in `OWN_LEGS`, and today the stance itself is rewritten too (section 2.3).
8. **"The early-end jump for a clipped run."** A wall-shortened roll ends "arrived", not "blocked", so no jump happens.
   A jump is also the Jet Dash's finding 3 fault (section 6.6).
9. **"`runT` would stop turning the body ... a small code change."** It is about twelve changes, in four files and on
   the other players' screens (section 9.1).

### 1.3 The sister move's failure, and how this plan answers each finding of the J5 review

The owner on the Jet Dash J3: "animation lacks oomph, reads like a leaning slide". Earlier, about all the Q mobility
moves: they "feel the exact same as the shift dash". The J5 review restarted the rebuild with ten findings. Each one,
and what this plan does about it:

1. **"A held leaning pose that slides."** The Roll has no held travel pose. The body passes 90 degrees of roll by frame
   6 and 180 by frame 11; no 4-frame window from frame 1 to frame 16 keeps every hand, foot and the head within 0.3
   studs in the root's space (section 12, "held shape"); every key pose changes the outline by at least a stud
   somewhere. The one deliberate hold is the stop's crouch (frames 21-26), and it is a crouch on planted feet with the
   root coasting under it, not a travel pose.
2. **The run-off and the wall stop played during each other.** The key-held case now has its own clip (`TrkT` runs out
   in real running strides planted on the root's key-held path, through the whole 0.2 s fade, and the Sprint is put in
   step with its legs at the hand-off), and the stop is its own clip that code switches to at frame 16 when the body is
   slowing (section 4.6); a key pressed after that switch is handed to the run early (section 6.5). The frames after
   `free` continue the motion that is handed over in both: running strides into the run, the crouch and rise into the
   stance.
3. **The time jump on a run cut short.** This plan asks for no jump for these clips (section 9.1, change 8).
4. **Feet in front of the knees.** Every planted frame has a leg-geometry line (hip height, each leg's tilt, each sole's
   place against its leg's top) that keeps the foot behind the top; the stance itself breaks the rule today, and the
   Roll waits for the new stance your stance-legs plan is making (section 2.3, question 2). `knees.py` runs on the bakes
   named `TrkT`, `TrkTStop`, `TrkTBack` and `TrkTBackRun`.
5. **Feet sliding in the stop, never planting in the run-off.** Every plant is a pin placed in the world on the path
   `q_track` gives for that case (key held, no key, a key pressed late, the A/D turn); the run-out's strides are sized to
   the root's speed with real flight between contacts (section 4.7); the stop's steps lift and land on `END_Foot` spots.
   The skate check runs in the world, including the A/D set-off's first 3 frames and a key pressed after the branch.
6. **Limbs through each other, and a leg top up the torso.** The Knee box allows no forward slide past the stance's own
   and an up-slide only as planned frame by frame (at most 0.40, on the crouch frames); the leg-torso depth is read
   every edit and capped (section 12); the overlap check covers every pair on every frame.
7. **The wrong method.** Everything is keyed on the method's rig (section 11), one edit at a time, with IK and foot
   locking, motion paths, onion skin and curve cleanup. Nothing is typed as a pose table.
8. **"The hands are not back before the body moves."** For the Roll, the outline from behind is wider than the
   stance's on frame 1 (by at least 0.2), frame 2 (0.45) and frame 3 (0.55), and on frame 3 the head is already at least
   0.9 below and 1.3 ahead of the stance's, the left hand at least 1.0 ahead of its shoulder and 1.0 below it, and the
   right hand past its release. This is a blocking check on all three frames (section 4.1).
9. **Near-stops between beats.** The roll never turns slower than 10 degrees a frame from frame 1 to frame 16. The
   designed slowdowns after 16 are listed by frame in section 12, and `smooth.py` is told which they are.
10. **The stance's own faults.** `TrkStance` breaks the knee rule and is re-posed in play by `Legs.bend`; your
    stance-legs plan is replacing it, and the Roll's ends are taken from the replacement (section 2.3).

---

## 2. The actor, and the move the clips must fit

### 2.1 The acting sentence (mine; memory "Animate a person, not a path")

A Jeet Kune Do fighter who treats the floor as a tool. He does not jump away; he drops under the attack and rolls out of
it the way a parkour runner rolls off a wall, low and economical. He comes up already moving in his own footwork, hands
low, eyes on the man he left behind. Forward, he rolls **through** the gap the way JKD "hits on the way in", and with his
key held he simply keeps running out of it. Backward, he falls back on purpose, keeps the threat in view the whole
time, and lands in a deep low crouch, facing it.

It is evasion, not a show: there is no flourish after the landing; the hands never pose; the head is always doing a job
(dropping, turning aside from the floor, finding the enemy). The Trickster's side of it is in two places: the rear hand
drops the bombs on the way down, and the rise from the stop is his style's footwork, not a generic stand-up.

### 2.2 The move in numbers (measured; facts sections 1-3 and 7, and the bombs code)

| Clip frame | Root distance from take-off, studs | Root speed, studs/s | What the code does |
|---|---|---|---|
| 0 | 0 | 0 (or the run speed it was pressed at) | press; the clip fades in over 2 frames (`SWING_FADE` 0.033 s); `KitFx.flipTrap` reads the take-off point and the facing |
| 1.8 | 0 | 0 | the bombs leave the hand (`Bombs.Release` 0.03 s), drawn from 0.9 right of the root (`BOMB_HAND_SIDE`) and 1.8 below it (`HandBelowRoot`, about 1.2 off the floor) |
| 3 | 0 | 135 | set-off (`strike` 3); the dust puff; the direction is read here today |
| 4 | 2.25 | 125.5 | |
| 5 | 4.34 | 116 | the server's dodge window opens at 5.1 |
| 6 | 6.28 | 107 | |
| 7 | 8.05 | 97 | half the distance gone |
| 8 | 9.67 | 88 | |
| 9 | 11.13 | 78 | |
| 10 | 12.44 | 69 | |
| 11 | 13.58 | 59 | |
| 12 | 14.57 | 50 | |
| 13 | 15.40 | 33 (clamped) | |
| 14 | 15.95 | 10 | the run ends "arrived"; the dodge window closes at 14.1 |
| 16 / 19 / 22 / 25 / 29 | no key: 16.27 / 16.67 / 16.97 / 17.17 / 17.28 | falling about 0.67 a frame, 0 at 29 | coasting; busy ends at 25.2; under 1.5 studs/s (stance takes weight) from about 27 |
| 16 / 20 / 25 / 30 / 38 | key held: about 16.32 / 17.21 / 18.60 / 20.29 / 23.62 | rising 0.75 a frame: 11.5 / 14.5 / 18.25 / 22 / 28 | accelerating toward RunSpeed 50 (45 studs/s each second); the run-off hand-off fires past `free` once at or above 18 (frame about 25), or at 20 with a per-clip 12 (question 5) |
| 30 / 39 / 48 | | | the three bombs go off (`BombDrop.bangAt`: 0.50, 0.65, 0.80 s); the last one throws |

The key-held distances after frame 14 are my sums of the stated acceleration; `q_track` prints the exact stepped values
and those are what the run-out is keyed to.

On the roller's own screen the dodge window sits later by the one-way latency (about frames 8-17 at 50 ms). On an
attacker's screen it is later still. So the frames that must **look** evasive run from about frame 5 to about 17.

In the air (no floor within 4 studs below the root) the run is flat. The body holds its height, sinking about 0.3 studs
over the run, then falls after frame 14.

**The bombs, as agreed and coded.** Your answers (2026-12-11): "round bombs", "three the same", "0.15 is fine", and my
suggestion taken: the hand drop is shown by the Roll clip. The server centres every blast on the take-off point's X and Z
(`run.FlipTrap`), so where the hand is does not move a single hit. The client draws the bombs falling from a fixed spot
(0.9 right, about 1.2 up, level with the root) into a row across the roll. Section 4.1 keys the rear hand at the release,
and section 9.1 change 12 asks the bombs session to draw the drop from the animated hand instead of the fixed spot,
because the release this plan designs is an outward fling, not a drop at the hip: on frame 2 the hand is about 2.0
right of the root, 2.2 up and 0.5 ahead (section 4.1), well outside the code's fixed spot. (The R6 arm could not have
reached the fixed spot anyway: with the hips still near 1.95 on frame 2, a hand by the hip is no lower than about 1.75.)

### 2.3 The stance both clips start and end on: waiting for your stance-legs plan (measured, facts 4.1; `Legs.bend` read line by line for v4)

**`TrkStance` frame 0 as it is today** (measured; these are the numbers every "today" value in this plan is read from):
- **Chest:** turned 54 degrees to the right, so the **left side leads**. Tipped back about a degree. Torso centre 2.92,
  hips 1.92, head centre 4.42, top of the head about 5.06.
- **Feet:** left foot 0.85 studs forward and 0.35 to the left; right foot 0.80 back and 0.50 to the right. A stance 1.65
  long. The feet's lowest corners sit 0.06 below the floor line. From behind the outline is about 3.4 wide.
- **Hands:** the lead (left) hand low and far forward, about hip height (2.11 up, 2.42 forward, on the centre line). The
  rear (right) hand out to the right at chest height (1.79 right, 3.61 up, 0.75 forward). Both arms already sit off
  their shoulders in the stance's own Transforms: by my check the left hand is about 0.6 and the right about 0.45 further
  from its shoulder pivot than the rigid 1.58-stud arm reaches. So an arm slide up to about 0.6 is the stance's own look;
  anything beyond that is named in the beats.
- **Head:** turned back about 47 degrees on the neck, to look along the way the body faces.
- **Leg tops:** working the R6 hip joints (C0 and C1 of `animations/build_clips.py`) through the stance's leg values,
  rotations included, each leg's top sits about **0.13 up** into the torso and about **0.03 inward**, with almost no
  forward or back slide (computed).

**Its two faults (computed for v3, unchanged).** The front foot is in front of its leg's top (the left sole 0.46 ahead
of the left leg's top along the travel; `knees.py` allows 0.12), and the game does not show this pose: LiveLegs runs
`Core/Legs.bend` on it every frame and moves the front leg's top about 0.78 studs. With the front leg leaning 13
degrees back, a forward move of the hips over the planted front foot on frame 1 would also raise them (by my check 0.17
for a 0.6 move) instead of dropping them.

**What has changed since v3 (the repository at `2763d0f`).** Your stance-legs plan (`design/kits/stance_legs_plan_v1.md`,
commits `f2beda5`, `7c567a0`, `4677e0a`) found the same fault in seven of the eight kit stances and replaces them all:
- **Step A, the code:** a kit stance listed in AnimController's `STANCE_OWN_LEGS` keeps both keyed legs while the fighter
  stands in it (`44c9471`; the list is still empty at HEAD, so nothing has changed in play yet). It applies only while
  he stands still in the stance (grounded, under `StanceMaxSpeed` 1.5, no swing playing). A kit joins the list once its
  stance is re-posed.
- **Step B, research (done, `4677e0a`):** the pros' idles are calm and plain (feet side by side, legs 0-6 degrees out);
  the stances that read as fighting share one shape: feet 3 to 3.5 studs apart outside to outside, each leg 10 to 20
  degrees out, a stagger of 1 to 1.5, the torso sunk 0.3 to 0.6 onto the leg tops ("with no knee joint, the sink is the
  bent knee"), the two legs posed differently, and the loop swaying the weight about 0.2 with the feet planted. A wide
  A alone barely lowers the hips (2.06 at 15 degrees out), so the sink must come from the leg tops riding up.
- **Step C, the leg design per kit (written, for your review):** shared by all eight: a wide A of 3 to 4 studs outside
  to outside, a sink of 0.2 to 0.55 by the ride-up, both knees leading their feet (the front leg at least 2 degrees
  forward), toes straight ahead, the rear leg further out than the front. **The Trickster's (Jeet Kune Do) design:** feet
  about 3 studs apart outside to outside, stagger about 1.0; the front leg about 9 degrees out and 5 forward; the rear
  leg about 13 out and 14 forward with its **heel up** (the bai-jong's raised rear heel); sink **0.2**; a small, quick,
  uneven rocking of the weight forward onto the lead leg and back, about 0.8 s a cycle, "ready to slip in, never
  hopping". The Tempest goes first as the example (K16 is keyed, `f800161`: its leg tops ride 0.19-0.28 into the torso,
  each leg aiming a touch outside its own socket; not yet uploaded or reviewed), then the rest one at a time.
- **Your answers (`7c567a0`):** "Yes, legs first", and "Yes, wide A", which overrides "legs never lean out to the sides"
  for **kit stances only**; walks, punches and other moves keep the old rule.

So v3's two options are both out of date. Option 2 (key the Roll's ends to the bent stance, a `lune/bent_stance.luau`
and a sideways Knee allowance `knee_side` of 0.65) would key the Roll to a pose the game is about to stop showing; it is
dropped, with both of its tools. Option 1 (my own fix of `TrkStance`) is overtaken by your plan, which already does it
better and for every kit.

**What this plan does now.** The Roll **waits** for three things, in this order, and no key is set before all three:
1. the stance-legs plan's Trickster leg design (its step C), signed off by you;
2. its step A for the Trickster: `TrkStance` added to `STANCE_OWN_LEGS`, so the stance in play is the stance as keyed;
3. the new `TrkStance` keyed, checked (`knees.py`, `legs_in_game.py` reading 0 movement) and uploaded.
Then the Roll's first and last frames are that new stance exactly. Because the stance keeps its own legs while he stands
and the four Roll clips keep theirs (`OWN_LEGS`), nothing re-poses the legs on either side of the press or of the end
fade, so there is no slide at either seam. (Pressed from a walk, the legs come from LiveLegs' walking legs into the
clip's own over `OWN_LEGS`' 1/12 s ramp, as for any kick; that case is in the NLA previews.)

**What is re-derived from the new stance once it is signed off, and who does it.** The Roll's session (the one that
builds it), in build step 2, before any blocking, with `leg_room.py` on the new stance's leg tops and soles and the
geometry check, writes the results into this plan as a dated "stance numbers" block and sends you the changed numbers
in one message before keying. Every number below that depends on the stance is marked **(stance-dependent)** where it
is used. They are:
- frames 0-3 forward: the front leg's starting lean (v3's "10 degrees forward" came from my old fix and is withdrawn;
  the Trickster design's front leg is about 5 forward and 9 out), its toe edge's spot (1.35 ahead of the root today:
  the sole's centre 0.85 plus half the foot), the hip places (0.5, 1.1, 1.55), the front leg's tilts (2, 19, 31) and its
  ride-up (0.19, 0.27, 0.30), and the heights that follow from them (4.1). What step 2 must keep whatever the stance is,
  is the **shape**: the planted leg's top and the torso centre fall or hold on every one of frames 0-3, the head falls on
  every one, the hips travel forward on every one, and the front knee gives (the ride-up) as the leg tilts on;
  the outline widths of frames 1-3 (today's 3.4 becomes whatever the wide A measures, so the check is on the margins,
  not the widths);
- frames 0-2 backward: the rear leg's tilt (13 to 22 today; the design's rear leg starts at 14 forward on a raised heel,
  so it is already on its toe edge at frame 0) and the hips' 0.25 check toward the enemy;
- the stop's `END_Foot` spots (the frame-29 root plus the **new** stance's foot offsets, which in a wide A are wider to
  the sides than today's 0.35 and 0.50: about 1.0 to 1.25 each side of the root at 3 studs outside to outside);
- the stop's step lengths (forward about 2.2 and 1.5, backward about 1.0 and 0.3 with today's stance; with a stagger of
  1.0 instead of today's 1.65 both second steps shorten) and which foot moves first;
- the ride-up the clips start and end on (0.13 today; the design's sink of 0.2), and so the crouch's extra ride-up
  (section 4.8: the crouch's 0.40 is then 0.20 more than the stance, not 0.27);
- the chest pitch `Body` X holds on every frame (1 back today);
- the stance loop's phase: the Roll's frame 0 is the stance's frame 0, while the press can come at any point of the
  0.8 s rock; the 2-frame fade-in covers that as it does today, and the NLA preview renders presses at three phases;
- the "Ends" check values (section 12).
One more thing the new stance raises, for you (question 2): your "wide A" is for kit stances only, and your answer
(`stance_legs_plan_v1.md`, section 4) says "walks, punches and other moves keep the old rule until he says otherwise".
The Roll's first and last frames **are** the stance, so they are in the A; the front leg comes in from the A to straight
on frames 1-3 while still planted, and the last steps land out into the A. v4 went further and read the old rule as
covering only planted legs, which let the move's clearest frame (the sideways V of the candle, 4.3) lean both airborne
legs about 45 degrees out to the sides. That was my reading, not yours, and the candle depends on it. v5 does not
assume it: question 2(c) puts every sideways leg lean in the move to you in plain words, with a pair of renders, before
any key. The one v4 lean that the geometry did not need (the left leg passing out to the side under the hips after the
roll) is replaced by a short tuck of the leg's top (4.8), so it no longer depends on your answer.

**If the stance-legs plan is rejected for the Trickster, or the Trickster stays out of `STANCE_OWN_LEGS`.** Then the
stance in play is whatever `Legs.bend` makes of `TrkStance`, and the Roll can only meet it without a slide if the stance
is re-posed so that `Legs.bend` leaves it alone. In `Legs.bend`'s real terms (`src/shared/Core/Legs.luau`, 441-459), that
means every one of these, on each leg:
- **Measured in the root's space, not the chest's.** `bend` reads `axis.Z`, the leg's up axis in the root's space, so
  "behind" is along the way the root faces (v3 wrongly said along the chest's facing, which on a 54-degree turn is a
  different line).
- **A margin past the soft corner.** The target is `softMax(-axis.Z * 2, 0.35)` with a soft corner of 0.15, so a leg
  whose top is exactly 0.35 ahead of its sole is still moved (to 0.425, 0.075 further). The leg's top must sit at least
  **0.6** ahead of its sole along the root's forward for `bend` to move it under 0.02 studs (about 0.6 degrees of leg);
  0.9 or more for under 0.01.
- **Toes straight ahead, no sideways lean, no twist.** `bend` rebuilds every leg as `straight()`, a leg in the root's
  fore-aft plane with no yaw and no roll, so any toe turn, sideways lean or twist on the keyed leg is removed. The
  stance's legs must already have none (the rear leg's 5.7-degree sideways tilt today must go).
- **Inside the knee limit.** `bend` also pulls a foot back when its leg's top would sit further ahead of the torso's
  bottom than `kneeLimit` (0.55 plus the torso's turn terms, about 1.65 at a 54-degree turn); the front leg's top must
  stay inside that.
- The soles' lowest corners on the floor (0, not today's -0.06), since `bend` keeps the lowest corner where the clip
  put it.
And because the stance would then change under every Trickster clip, the clips whose first or last frame is the stance
must be refitted to it in the same piece, or the 2-frame fade-ins and the end fades pop (the Repeat Mistakes Checklist's
"first and last poses match the clips before and after"): `TrkHit1` (its start), `TrkHit2`-`TrkHit4` (the `FOLLOWS`
chain: each starts where the one before is cut, and `TrkHit4` ends in the stance), `TrkUp`, `TrkCtr`, `TrkDash`,
`TrkSlam`, `TrkR` and `TrkRTell`, `TrkBlockRun`, and the `Run` twins that carry legs. Step 2 measures which end of each
sits on the stance before that piece is planned. This fallback is a piece of its own, with its own plan to you; it is
not done inside the Roll.

### 2.4 The R6 facts that decide this roll's shape (computed from the R6 part sizes and the rig; each re-read on the rig)

**Floor heights.** On the floor the code keeps the root at 3 studs up; any lowering is the clip's own offset (facts
3.4). The torso is 2 tall and 1 deep. A body rolled over at any angle has some corner lowest; on a contact frame the
builder poses the body so the readout's lowest point is that frame's contact part, on the floor (0 to 0.03).

**The head is the problem part.** The R6 head is a 1.2-stud block on top of a 2-stud torso. With the torso's corner on
the floor, my check found the head below the floor at every roll angle from about 110 to 190 degrees **unless the body
is banked about 55-60 degrees onto the rolling shoulder with the chest turn reduced to 10-20 degrees**, and the head is
tilted sideways about 40 on the neck; from 190 on, a bank of 40, then 25, then 15 is enough. Tucking the chin, which a
real roller does, points the R6 head further down between about 100 and 150 degrees and only helps past about 150. So
the R6 roll is a **side-shoulder roll**: steeply banked through the shoulder, easing to flat on the back. A constant
bank in the body's own frame is also what makes the contact run diagonally (left shoulder, shoulder blade, mid-back,
right hip) as the body turns over, which is the parkour roll's path (research 5.2, 7.4).

**The rigid leg and the knee rule.** An R6 leg is one 2-stud block, so the hips can only go down by tilting a leg or by
letting its top ride up into the torso. Your rule says the foot is never in front of the leg's top. `knees.py` applies
it whenever the torso is within 41 degrees of upright, the leg within 70 of vertical and the sole within 0.4 of the
floor. A leg tilted with its foot behind its top puts the hips ahead of the foot. A planted R6 leg stands on its lowest
corner, not its sole's centre, so its top sits at **2 cos(tilt) + 0.5 sin(tilt)** above the floor (vault, "R6 Leg
Poses", attempt 21): 2.06 at 15 degrees, 1.71 at 48, 1.56 at 55. And an R6 foot tilted with its leg stands on its toe
edge: at a 50-degree tilt the sole's centre sits about 0.4 off the floor or the toe corner goes under it (q_edit's
`ground` verb). So every R6 crouch that keeps the knee rule has both feet behind the hips and both feet on their toe
edges: a forward-leaning crouch, not a sit.

**Words.** In this plan "knee" means only the leg's top (your rule's word). The R6 leg has no shin that can lie on the
floor: at the 47-68 degree tilts of the landings its lowest part is the **toe edge** (the foot's front-bottom edge), and
its front face rises from there at 22-43 degrees to the floor, its upper end 0.75-1.4 up. A shin flat on the floor
needs a leg at about 90 degrees, which would put the hips near 0.7 and the leg through the torso. So no frame in this
plan is a kneel, and none is called one: the landings are a **deep two-foot crouch on the toe edges, the rear leg
slanted far back**. Every planted foot is placed with `land` and then `ground` (the toe edge on the floor, lowest
corner 0 to 0.03), never `land` alone with the pin flat, which would put the toe corner 0.37-0.46 under the floor.

**The hip line tips on a turned, pitched body (computed for v5; it moves every planted height).** The hips' centre is
the middle of the hip line, and the two leg tops sit 0.5 to either side of it. With the chest turned (54 in the stance,
the left side leading), a pitch tilts that line: pitched **forward**, the leading left socket goes **down** and the
trailing right socket **up**, each by about 0.5 x sin(turn) x sin(pitch); pitched **back**, the other way; a bank adds
0.5 x sin(bank) (positive bank lowers the left). At the take-off (turn 40, chest 44 forward, bank 12) the planted left
socket sits about **0.29 below** the hips' centre; at the crouch bottom (turn 60, chest 22 forward) the trailing right
socket sits about 0.16 above it and the left 0.16 below. So a planted leg does not set the hips' centre on its own: the
centre is the planted socket plus this offset. Two consequences, both used below: on a one-leg frame the hips' centre
can rise while the planted leg's top falls (the line tipping, not the body rising; 4.1), and on a two-leg frame the two
legs' tilts and the bank must agree, or one socket floats (4.8, 5.7). v4's planted heights were worked with the leg
formula alone. v5 re-works frames 0-3, the stop's bottom, the backward rock-up and sink and the backpedal with the
offset included; the remaining planted frames carry it as a stated correction, and step 6's `leg_room.py` pass (which
solves the whole pose) decides all of them.

**A hand on the floor holds the hips only as high as its shoulder allows (computed for v5).** The left shoulder's pivot
can be at most the arm's reach above the floor: 1.58 plus the 0.6 slide the Reach check allows, so 2.18. The hips sit
below that pivot by an amount set by the chest's pitch, turn and bank: about 0.93 at the seat of the forward roll
(chest 83 back, turn 42), 1.38 at v4's frame 16 (61 back, turn 47) and 1.62 at v4's frame 17 (38 back). So a hand
planted under the left shoulder can hold the hips at most at about **1.25, 0.80 and 0.56** on those frames. v4's frame
16 (hips 1.35 on the hand) is therefore impossible, and so is any get-up that lifts the hips with the hand while the
chest comes upright. This is why the forward get-up is an open choice in v5 (4.5).

**How deep the crouch can honestly go, and why it now uses a modest ride-up (vault, "R6 Leg Poses", attempt 21 and the
Cross Burn crouch lesson).** v3 locked the up-slide at the stance's 0.13 on the strength of the Jet Dash's failure alone,
and so its crouch could only reach a torso of 2.45 (0.47 below the stance) with the legs tilted 55 and 48. The vault's
newer measurement is that the pros do neither a full lunge nor a pure slide: across 48 pro clips their leg tops ride up
**0.33 to 1.26 (median 0.6)** while the legs lean 33 to 64 degrees, "a modest ride-up plus a real lean is the R6 way".
The Jet Dash's fault was a 1.4-stud slide, past the pros' whole range. So the crouch is re-derived with a ride-up of
**0.40** at its bottom (inside the pros' band, under their median) on legs tilted about 51 (rear) and 49 (front) with
the body banked about 20 degrees onto its rear (right) side so the hip line stays level (the tip above), which puts the
hips at about **1.29** and, with the chest 22 forward, the torso at about **2.26**:
0.66 below the stance, close to `TrkDash`'s 2.14, and still inside the Cross Burn lesson's warning (hips not pushed far
below about 1.45 by dropping alone; the rest of the "sink" is in the lean). The ride-up runs along the torso, and the
leg-torso overlap it makes is capped (section 12: the planned ride-up plus 0.05) and judged from the side camera on the
crouch frames, where it must read as a folded hip, not a thigh through the body. Question 4 gives you both depths.
Every one of these numbers is re-derived from the new stance (section 2.3) and checked with `leg_room.py` before keying.

**How a step reads on this side-on body: the leg's top moves forward (v5; v4 banned it).** Your 2026-12-03 words in the
vault's leg note are the method: "dont put the foot forward, MOVE the entire leg forward using the position editor and
BEND the leg backwards to imitate a bent knee". The bank's walks slide the stepping leg's top up to 1.3 in front of the
body, and the note says "a step is read from that slide, not from the leg's angle". v4 banned the slide because the
rig's Knee box slides the leg's top along the **chest's** forward axis (`q_rig.py`, the `Socket` limit in the Knee
bone's local space), which on a chest turned 57 is 0.54 forward and 0.84 sideways in the world, and it then quoted a
1.3 lead it could not reach (with no slide, the stepping left leg's top sits only about 0.1-0.2 ahead of the chest's
centre at a 57 turn and 14-19 forward pitch). v5 keeps the slide and makes it go forward:
- **Where it is used:** only on the stepping or swinging leg, only during its step: the run-out's swings (turn 20, so
  0.94 of the slide goes forward), the stop's long step and second step, and the backward stop's step.
- **How much:** at most **0.6** at mid-step, inside the toolbox idles' "about half a stud" and well inside the pros'
  1.3; a second step 0.3; zero (the stance's own) on every other frame. The rig is built with `knee_forward=0.65`
  (section 9.2) so the box allows the plan plus 0.05 and nothing more.
- **Making it go forward:** on the stop's long step the chest squares up from about 58 to about 32 degrees while the
  leg steps (the hips turning toward the step, as a real step does) and turns back into the stance's 54 as the rear
  foot lands; at a 32 turn the slide is 0.85 forward and 0.53 inward. The backward step does the same, from about 57
  to about 35.
- **What reads, in world terms (computed):** at mid-step the stepping leg's top about **0.8-0.9 ahead of the chest's
  centre** (the socket's own 0.25-0.3 at the squared turn, plus 0.5 of slide, less the chest's lean), the leg bent back
  about 45 with its foot behind its top, the foot 0.4-0.6 up. That is the most this body can give, and it is stated as
  the target; the vault's 1.3 is a square-on walk's figure and is not quoted any more.
- **Sockets check:** the forward slide is held to the frame's planned value plus 0.05 (section 12).

**A rigid leg cannot pass under low hips (computed; it decides the get-up).** For a 2-stud leg to swing from in front of
the body to behind it in the body's own fore-aft plane, it must pass straight down at some point, which needs the leg's
top at least 2.0 above the floor, or a ride-up that makes up the difference (and a ride-up only lifts the leg's top
when the chest is near upright: along a chest 61 back, 1.0 of ride-up lifts it about 0.5). After a forward roll the
hips sit on the seat at about 0.85; with the chest still leaning back 40 to 80 degrees the legs can only point forward
(a leg pointed behind a reclined chest folds more than 70 degrees past the torso's line into its bottom); and the hand
can hold the hips at most at about 0.8-1.25 (above). So the R6 roll-out cannot put a foot under the hips straight from
the seat the way a human's bent knee does, the hand cannot lift the body high enough for the leg to pass under, and v4's
answer (the hand lifting the hips to 1.35 and 1.84) is withdrawn. Section 4.5 sets out the three routes that remain,
what each costs, and the blocking test that decides between them. The left (front) leg, which passes under after the
right foot is planted and the hips are back near 1.75, does so with a short tuck (ride-up 0.25 for two frames) instead
of v4's sideways swing (4.8). The backward roll does not have this problem: it comes up pitched forward over its
legs, so its right foot lands on its toe edge directly behind it (section 5.5).

**Why the stop ends in steps.** From that crouch, with both feet behind the hips, the stance (one foot 0.85 ahead of the
root, one 0.8 behind, today) can only be reached by moving the feet, and moving the hips back to them would be a
rock-back against the momentum. So the crouch is a forward-falling load caught by a step, which is also what every real
roll does (research 5.1, 5.2, 4.1: "crouch, rising"). The step goes up, forward and down, the way you corrected it on
2026-12-03 (section 4.8; question 3 offers the JKD slide for the second foot).

**Where the coast puts the feet.** With no key the root coasts about 1.33 studs after the run ends (frames 14-29). The
stop's last frame must be the stance relative to the root, so its final foot spots in the world are the root's frame-29
position plus the stance's foot offsets (the new stance's, section 2.3). `q_track` writes them as two floor markers,
`END_Foot.L` and `END_Foot.R`, and the stop's final plants are pinned on them (section 9.3).

**At these speeds nothing holds the floor for long, but something always touches it.** The body moves 1.1-2.25 studs a
frame from frames 3 to 11 (facts 2.2). So every contact during the run (the hand, the shoulder, the back, the seat, the
backward slap) is a **one-frame touch** that skids along with the body in the world, as a real roll does at sprinting
speed, while the **body as a whole stays on the floor every frame** (the contact moves along it). After frame 14 the
body moves under 0.3 studs a frame, and the contacts become holds: the forward roll's left hand is keyed to one world
spot on every frame it is down (15 on, for as many frames as the route of 4.5 keeps it there; placed by eye on each, no
pin rig needed for two or three frames), and every foot from the first plant on is a true plant with a pin. The rule
for every clip: **some part is on the floor on every frame from the first contact (6 forward, 4 backward) until the
first plant, and the plants then hold.**

---

## 3. Where the oomph comes from, and how it differs from everything else in the game

### 3.1 The oomph, exactly (each tied to its frames, its source and its reference value)

1. **The press frame changes the outline, and widens it** (frames 1-3; research 3.1, 3.6, 6). Deepwoken shows "the
   roll started" with an instant arm fling, seen from both its front and its own behind camera; there the outline widens
   about 1.45 times on the first frame. New Frame Plus marks down any lean before the safe frames. So nothing leans
   slowly, and nothing narrows. From behind, the lead hand starts on the centre line in front of the body (hidden) and
   the rear hand 1.79 right of the root; a drop of either toward the hip would make frames 1-2 **narrower and lower**,
   the Jet Dash's "leaning" read (research 3.6 notes the lead hand going down ahead is hidden behind the torso from
   this camera). So both arms go **out** as they go down: on frame 1 (half weight under the fade-in) the chest is
   already tipping, the head dropping, the rear leg leaving the floor, the lead hand swinging out to the left of the
   torso (about 1.3 left of the root, past the turned torso's edge, where the behind camera sees it) and the rear hand flung outward (about 1.95
   right). On frame 2 the rear hand reaches its widest at the release (about 2.05 right) and the lead hand about 1.6
   left. On frame 3 the rear hand follows through to about 2.2 right and the lead hand turns in toward the floor ahead.
   With today's stance the outline from behind is then at least **3.6, 3.85 and 3.95** wide on frames 1, 2 and 3
   against the stance's 3.4 (1.06, 1.13, 1.16 times or more; stance-dependent: the margins over the new stance's width, at least 0.2,
   0.45 and 0.55, are what is checked). Research 3.6 and 7.10 asked for the rear arm thrown out **and up** on frame 1;
   it goes out and down here, because the bombs must leave it low, and the "up" in the outline comes from the kicked
   right leg rising behind the right hip (its sole level with the root by frame 3). Deepwoken's 1.45 is for a body
   flinging both arms high, which this one does not do on the way down: I stay inside it.
2. **The strongest pose comes at the push, where the camera sees it** (frames 4-5, 135-116 studs/s; vault "Dash";
   research 5.1). From behind, the dive's length runs along the camera's view and is invisible, so the pose is sized for
   what the camera does see: the **kicked right leg spiking up behind the back**, its sole 1.75 studs above the torso
   centre on frame 5 (45 degrees past the torso's line), and the **two arms split** (the left reaching ahead and low, the
   right swung out wide), about 4.0 studs across. The vault's dash pushes the upper body 45 % past the travel pose; the
   kicked leg's 45 degrees past the line is that push, placed where the speed is highest. That fixes the Jet Dash's
   mistake of putting the strongest pose at the end of the speed build.
3. **The snap from stretch to up** (frames 5-9). The kicked leg goes from 45 degrees past the line to the candle's
   sideways V in 4 frames while the trailing leg comes up to meet it. Stretch then open shape is how a rigid R6 body
   shows the change (vault Spin note: extended, separated limbs; a tucked blob does not read).
4. **The turn speeds up while the travel slows** (frames 3-15; research 2.7, vault Spin note "turns accelerate"). The
   roll goes 17, 17, 18 a frame through the dive (3-6), then 18, 18, 20, 20, 20, 22, 23, 23 degrees a frame (7-15)
   while the root goes 88, 78, 69, 59, 50, 33, 10 studs/s. The eye sees the speed turn into spin; a leaning slide can
   never do this. The peak of 23 is kept a little inside the toolbox Backroll's measured 25 (research 2.8, the ceiling on
   file), and nothing in the forward clips goes past 23 (every value and rate is in the table of 5.10).
5. **The get-up off the floor** (frames 15 to P, both clips forward). The left hand slaps the floor by the hip as the
   seat lands (15). From there the body gets onto its right foot by the route you pick (4.5, question 12); in every
   route each bit of rise has a named part on the floor that explains it (the hand only up to its shoulder's ceiling,
   then the planted foot, the leg rolling up over it and the knee's give letting go), so he is never lifted by a string.
   It is what a real roll-out does (research 5.2: "crouched on one foot and one knee, a hand on the floor, rising"), in
   the form an R6 body can do.
6. **Forward with the key held: no stop at all.** The body drives off the planted right foot and runs out of it in two
   and a half real running strides, each with both feet off the floor between contacts, sized to the root's speed
   (frames 17-38), and the Sprint takes over in step with the clip's legs (section 4.7). The oomph is that the roll
   converts into running without a pause, the parkour roll's whole point (research 5.2).
7. **Forward and backward with no key: the hard arrival** (stop frames P to P+9; research 3.1, Deepwoken's crouch "held
   low", 0.35-0.4 s; vault "Jump and landing", 2-4 frames down, 4-8 recovery). There is no hop above the crouch: the
   highest the hips get is what the planted right leg holds once it is under them (forward about 1.84-1.87 at P;
   backward about 1.47 on frame 17, held by the right foot's toe edge), and the torso's highest (about 2.72-2.8 forward
   one frame after P, 2.42 on 17 backward) is the chest coming upright over those hips. From there the weight goes
   **down into the plants** with a cause on every frame: forward, the right leg rolls on over its planted toe edge
   (P+2, the rear leg's drop: no new contact, the pin has held since P), the left foot slaps down (P+3, the impact of
   the landing), and the legs sink 0.27 into the hips (the ride-up deepening from 0.13 to 0.40) to the bottom (P+4),
   the body dropping a little onto its rear side; backward, the right hand slaps the floor beside the right foot (18),
   the left foot plants (19), and the legs sink into the hips to the bottom (20), the hips going down and a hair back
   with the momentum, never toward the enemy. The chest overshoots to 22 degrees forward at the bottom, and the body
   **holds** low for 5 frames before the rise. What shows is a deep two-foot crouch on the toe edges with the rear leg
   slanted far back, not a kneel (2.4, "Words"). The recommended crouch is a torso of about 2.26, 0.66 below the
   stance, near `TrkDash`'s 2.14 (question 4 gives the shallower 2.45 without the extra ride-up). Deepwoken holds its
   crouch about 21-24 frames; ours holds 5 because busy ends at 25 and an M1 may cut it there, and the drop-and-hold
   reads in that time.
8. **The settle past upright** (forward stop frame 43, backward 39; vault "Dash": the settle "goes 18 % past upright
   before returning"). From 22 degrees forward the chest overshoots to about 3.5 degrees back as the last foot lands,
   then returns to the stance's 1 back.
9. **Backward only:** the drop of the hips by 0.9 in 3 frames with the feet thrown up toward the enemy (frames 1-3),
   the seat slap on frame 4, the **slap and shove off the hands** at the top that pops the hips up and over the shoulder
   (frames 9-10, the shove the one frame at 25 a frame), the right foot landing far behind on its toe edge and the
   body's backward speed rocking it up over that foot (14-17), and the head snapping up to the enemy before the chest
   (frames 16-17).

### 3.2 Against the Sprint (measured, `AnimClips.Sprint`)

The Sprint (and so the Shift dash, which is the Sprint at full weight with no clip of its own) holds a 36-40 degree
lean for its whole cycle, stands 4.8-5.2 studs tall, keeps both fists forward and cycles its legs in a loop of **32
frames** (`seconds` 0.533: two steps of 16 frames, each leg swinging from +72 to about -46 degrees and back). Read
key by key for v5 (`AnimClips.Sprint`, the `Torso`, `Head` and arm rows): the chest **swings its yaw** with the legs,
the Torso Transform's third angle running +6.7 at frame 0, -13.9 at frame 11, 0 near frame 18, +13.9 at frame 27 (the
facts measure the chest turning about +/-17 in the world, facts 4.3), its extremes about 3-5 frames ahead of the legs'
(the right leg's +72 at frame 0 and 32, its -46 near 14; the left's -72 at 16, its +46 near 30), with a small roll of
+/-3.5; the head counter-turns about +/-10.5 against it and holds a constant 28-degree tilt up against the lean; the
**arms never rotate** (every key has the right arm at -7.56, 2.76, 160.10 and the left at -7.56, -2.76, -160.10) and
pump only by sliding, about 0.85 studs along one axis and 0.4 along another, counter to each other, so the fists stay
forward and bob (right fist 0.3-0.9 right, 2.6-3.7 up, 1.2-2.0 ahead; left 0.05-0.85 left, 2.5-3.8 up, 1.6-2.3
ahead; facts 4.3). The game
plays it at `RunRampStart`-to-`RunRampEnd` times the pace (the speed over `MaxSpeed` 50, never under 0.45), so at the
run-off speeds of 18 to 28 studs/s it runs at about 0.47 to 0.59 of that rate: a step of about 27 to 34 frames. The
forward roll differs on every one of those:
- **Tip.** It passes 43 by frame 3, 96 by frame 6, and goes all the way round. No forward-travel clip in the game except
  the old `TrkT` flip passes 67 (InfT's peak); other kinds of clip (flips, slams) were not measured.
- **Height.** The outline is about 3.3 tall in the dive (the kicked leg is its top), about 4.4 in the candle (the
  soles), and about 3.7 in the stop's crouch.
- **Legs.** No cycle during the roll: they push once, go up once and come down once. The run-out (`TrkT` from P to
  its end) is two and a half strides that start from a planted foot under a body still rising out of a roll, at a
  cadence that lengthens from a 6-frame drive step to 10 and then about 12, with a flight in each, and they hand over to
  the Sprint at a matched leg phase and chest swing, not imitate it.
- **Arms.** They reach for the floor, swing out wide, and never hold a guard during the roll; only in the run-out's
  last stride do they come into the Sprint's fists-forward pose, so the hand-off continues them (4.7).
- **Rhythm.** The Sprint is a loop and the Shift dash one held pose. The roll's outline changes every 2-3 frames.

### 3.3 Against the Shift dash, `TrkDash`, the Brake and the old `TrkT`

- **The Shift dash** leaves at 75 studs/s in the Sprint's lean, held for 12-13 frames. The roll has no held pose in
  travel at all. Its first 3 frames pitch the head down and ahead instead of leaning the whole body.
- **`TrkDash`**, the kit's own dash punch: side-on, a 31-37 degree lean held from frame 10 to frame 36, 4.1-4.4 tall,
  the left fist 4 studs out. The roll's dive also reaches the left hand forward, but on frame 5 it is rolled 78 degrees,
  about 3.3 tall with the kicked leg as its top, and the hand is going **down** to the floor, not out at chest height.
  The acceptance check puts them side by side (section 13).
- **The Brake** leans back 24 degrees with the hips high and skids. The back roll drops the hips at once with the legs
  and arms thrown **forward**, and goes over. The toolbox "aerial backdash" (a 43-degree lean back and glide) is the
  measured picture of what the back roll must not become (research 2.5, 2.8).
- **The old `TrkT`:** a flip at full height (torso 3.0) that never touches the floor. The new rolls keep the body on
  the floor from frame 6 to 15 (forward) and 4 to 14 (backward), torso 1.0-1.5.

### 3.4 The silhouette from the game camera, beat by beat (what the player sees)

The camera is behind and above, as measured in Blender Mastery 1: 12.1 studs behind the root, 4.7 up, about 15 degrees
down, 70-degree vertical view. It widens about 7 degrees with the roll's speed, worked out on paper (facts 3.7).

**Forward, rolling away from the camera:**
- **Frames 1-3:** the head and shoulders drop and go away, the right leg comes up behind, the rear hand swings down and
  out to the right and opens. The outline goes lower at the top and wider at the sides.
- **Frames 4-6:** the back of a low, flat body with the right leg spiking up behind it and the arms split: a short wide
  shape with one spike.
- **Frames 7-8:** the body tips hard onto its left side (the bank), so from behind it reads as a diagonal.
- **Frames 9-12:** the legs appear above where the head was, as a sideways V facing the camera, with the arms out to
  both sides: an X, held 4 frames.
- **Frame 13:** the X topples to one side, the frame that says "turned" (research 4.1, 4.3).
- **Frames 14 to P:** a low lump coming up out of the floor, the left arm posted out to the left of it from 15, and
  the right leg coming down by the route of 4.5 (in front, round the right side, or under).
- **Key held, P to the end:** he is up and running away from the camera with no pause, both feet visibly off the
  floor between strides, his chest starting to swing and his fists coming forward in the last stride.
- **No key, P to P+9:** the chest comes up over the planted right foot, then the body sinks into a low wide crouch on
  the toe edges of both feet, the rear (right) leg slanted far back, the body dropped a little to the right, the back
  to the camera, the head coming up last, and holds it. **Then:** he rises with one long lifted step, his chest turning
  toward it, and a short second step.

**Backward, rolling toward the camera:**
- **Frames 1-3:** the body drops toward the camera, the legs swing up away from it toward the enemy, both arms throw
  forward and show on both sides of the torso.
- **Frames 4-10:** the legs swing up and over toward the camera, soles nearest, and fill more of the frame (research
  4.2); at the top the hands slap by the head.
- **Frames 11-14:** the body passes under the legs toward the camera, tipped over the right shoulder, and the right
  leg comes down nearest the camera, slanted low and long, its toe edge on the floor (14).
- **Frames 15-20:** the Trickster rocks up over that foot and reappears in a deep two-foot crouch with his back to the
  camera, still facing the enemy.
- **After that:** he rises into the stance (no key) or backpedals toward the camera (key held).

---

## 4. `TrkT` and `TrkTStop`, the forward roll, beat by beat

### 4.0 Before the beats: the rig as built, the new `Roll` control, the feet switch, and the keying density

**The rig as built (measured, `q_rig.py` lines 116-122).** q_rig first sets every bone to Euler `ZYX`, then sets
`Travel`, `Body`, `Foot.L/R` and `PIN-Foot.L/R` to **`ZXY`**, with the comment that the heading is outermost "so a lean
or a tilt keyed after a turn tips about the body's own right, not the world's". In Blender, `ZXY` on a bone whose local
axes are Roblox's (x right, y up, z back) means the matrix is Y(turn) times X(tip) times Z(bank): the turn is applied
last. So on `Body` as built, a tip happens about the **turned chest's own sideways axis**. With the chest turned 35-54
degrees, a somersault keyed on `Body`'s X would send the head down 35-54 degrees off the travel line, not along it, and
X is the middle axis, so gimbal lock would fall on the somersault itself at 90 and 270, which every roll passes through.
v2 read the order from the method's line 209 ("all rotation channels use the rig's `ZYX`"), which the rig no longer
matches. Every tip, turn and bank number in v2 meant something other than what it said.

**The fix: a `Roll` control between `Travel` and `Body`** (mine; a rig addition, built and proved before any key).
- `Roll` is a new bone, child of `Travel`, at the hip line (the same rest as `Body`), with **one rotation channel**
  free: X, about its own sideways axis, which at rest is `Travel`'s sideways axis. Y and Z rotation are locked, so it
  has no gimbal at all and a 360 is one continuous curve. Its rotation mode is set to `XYZ` with only X open, which is
  the same thing for one channel.
- `Roll` also carries the **hip place**: its location channels, in `Travel`'s axes (side, up, forward), are the hips'
  place relative to the root that every key below gives. `Body`'s location is locked at 0, so there is one place to read
  and key it.
- `Body` becomes a child of `Roll` at the same pivot and keeps the **turn** (Y) and the **bank** (Z), in its `ZXY`
  order. Its X is **not keyed for motion at all**: it holds the stance's own constant chest pitch (1 degree back today;
  stance-dependent) on every frame of every clip, so its middle axis never moves and never locks.
- **One channel carries every pitch: `Roll`.** The pitch of the somersault, the forward lean of the crouch, the
  run-out's running lean, the overshoot of the settle past upright: all of it is `Roll`. The chest's pitch that the
  readout prints, and that every "chest N forward" or "N back" in this plan means, is **`Roll`'s angle past the nearest
  upright plus `Body`'s constant 1 back**. So in the forward clips (where the plan counts `Roll` forward-positive), the
  chest is (`Roll` - 360 - 1) forward past 360, or (360 - `Roll` + 1) back short of it; in the backward clips (counted
  backward-positive) the chest is (360 - `Roll` - 1) forward short of 360, or (`Roll` - 360 + 1) back past it. From frame
  14 on, where the landing's leans are designed to the degree, every `Roll` value in the charts already includes that 1
  degree (so the stop's bottom, chest 22 forward, is `Roll` 383 forward, and the backward stop's, chest 22 forward, is
  `Roll` 337). On frames 0-13 the chest pitch is not designed to the degree and the `Roll` value rules. The last frame of
  every stop clip is therefore `Roll` exactly 360 (keyed -360 forward, +360 backward) with `Body` X at the stance's 1
  back: the stance, with no other joint changed.
- The torso's orientation is then Roll(X) times Body(Y turn, X lean, Z bank): the turned, banked body tumbles about the
  travel's sideways line. That is a parkour roll: the travel stays straight and the path across the back is diagonal
  because the body is turned and banked inside the tumble. A constant bank in the body's frame puts the left shoulder
  down while upright and, after the body turns over, the right hip down: exactly the left-shoulder-to-right-hip path.
- **Sign.** q_rig's own note says `Body` tips the chest forward with negative X. `Roll` is built the same way, so
  **negative `Roll` X is a forward somersault** (frames 0 to 16 run from 0 to about -300, the run-out goes on past -360
  into its running lean, about -393, the stop ends at exactly -360). The backward clips run positive to +360. The plan's
  charts and prose give `Roll` as a positive number counted in the clip's own direction; for the forward clips the key
  is its negative. This is my reading; the sign table proves it before any key.
- **What the proofs must show (added to `q_rig_proofs.py`, run with the method's command before any key):**
  1. `Roll` X at -90 with `Body` Y at 35 and Z at 0: the chest's top points forward along the travel and down, and the
     chest's front faces 35 degrees right of straight down, not the travel tipped about the turned chest's axis. Read as
     the torso's up axis within 1 degree of the travel's forward.
  2. `Roll` X keyed 0 at frame 0 and -360 at frame 12, `BEZIER`, `AUTO_CLAMPED`: the torso's up axis turns the same way
     on every frame (no frame with a reversed step) and ends within 0.5 degrees of the start, with no unwind.
  3. The diagonal path: `Body` Y 35, Z 40, `Roll` X from -90 to -270 in 10-degree steps, the lowest torso corner read on
     each: it must move from the left shoulder's corner to the right hip's corner, in order.
  4. The sign table gains a `Roll` row in plain words ("negative X: the chest goes forward and down along the travel").
  5. The existing proofs still pass with `Roll` at 0 (the rig unchanged for every other piece: `Roll` is added only when
     `build(..., roll=True)` is asked for, so the Moonburst, Cross Burn and Bruiser masters are untouched).
- **If a proof fails.** If 1 or 3 fails, the axis or the parenting is wrong: fix the bone (its rest matrix or its parent),
  rebuild, rerun; nothing is keyed meanwhile. If 2 fails (a reversed step or an unwind), the curve interpolation is at
  fault: check that `Roll` X is the only open channel and the keys are on one F-curve, then rerun. If the sign is the
  other way, the sign table is corrected and every value below is negated in the keys; the design is unchanged. If
  `Roll` cannot be made to pass in one sitting, the fallback is `Body` alone switched to quaternions as the method's
  section 16 says, with the 360 carried as keys no more than 60 degrees apart (so the shortest-way blend between two
  keys is always the intended way), the chest turn and bank then keyed into the same quaternion; that fallback is
  reported to you before keying because it makes the Graph Editor curves unreadable.

**The feet switch: "feet follow the body" (mine; a rig addition, proved before any key).** While the body tumbles 360,
an airborne foot keyed in `Travel` space would have to be converted by hand every key, and a straight blend between two
keys 40 degrees apart lets the leg's aim lag its arc by about 0.3-0.4 studs. So each `Foot` gains a `follow` property
(0 to 1) and an `ARMATURE` constraint blending `Travel` (follow 0) and `Roll` (follow 1), driven by `follow`. Airborne
frames (forward 3-16, backward 2-14) are keyed with follow 1, so a foot keyed once stays where it is relative to the
hips while the body turns; standing frames use follow 0. Switches are made like `lift` and `land` (a visual-transform
snap on the switch frame, then the property keyed `CONSTANT`), so nothing pops. Proofs: a foot with follow 1 keeps its
place relative to the hips within 0.01 over a full `Roll` 360; a switch frame moves no sole more than 0.01. This was "a
possible later improvement" in v2; it is built first here. As a second guard, the airborne sole positions in the root's
space are given at every key below, so the builder can check the readout against them.

**Key density.**
- **`Roll`:** keys never more than 2 frames apart from frame 0 to frame P+4 (stop) or P+2 (run-out). No two neighbouring
  keys more than 46 degrees apart, and no frame of the bake more than 25 degrees from the one before (forward clips 23;
  backward 25 on the shove frame only). Every planned value and its rate are in one table (5.10).
- **`Body`, feet, head, arms:** keyed at the beats (every 2-3 frames through the roll). The feet ride the `Roll` while
  airborne, so their paths in the root's space are smooth arcs round the hips by construction; they are judged on their
  motion paths.
- **Head and arms:** forward kinematics on their own bones, children of the torso, so they turn with it.

**Planted frames (forward).** Both feet are planted on frame 0. The right lifts on frame 1 (last planted frame 0; it is
the kicking leg and leaves at once), the left on frame 3 (last planted 3), each with `lift` and the socket error under
0.05 on its last planted frame. Every touch during the roll (the hand on 6, the shoulder 7, the blade 8, the back 9-13,
the right hip 14, the seat 15) is a pose with the lowest point on the floor for that frame, never a pin. From frame 15
the contacts become holds: the left hand from 15 (keyed to one world spot on every frame it is down), then the right
foot's plant, by the route of 4.5, held to P, the same in both clips; after that the plants differ by clip (4.7 and
4.8). The left foot's planted frames 0-3 carry `ground` (toe edge) from frame 1 on.

### 4.1 Beat A, the pitch, the kick and the fling of the bombs (frames 0-3): the tell, and the load

**What it must do.** Show the press at once, change the outline's width and its top, load the body so the root's
set-off on frame 3 finds it already going, and let the bombs go from the rear hand at the release frame. Three frames
is the shortest startup of the four Q moves. Every part acts on frame 1, the whole body as one, and the outline from
behind gets **wider on each of frames 1, 2 and 3**, never narrower. The numbers below are worked from today's
`TrkStance` (front sole's centre 0.85 ahead of the root, its toe edge 1.35, the leg leaning 13 back) with the hip
line's tilt included (2.4), and every one is **stance-dependent**: step 2 re-derives them from your new stance. v4's
numbers for these frames were impossible on a rigid leg (a front leg on its toe edge at 49-53 degrees holds its top at
1.60-1.69, so the hips could not be at 1.95, and with the hip places it gave the sole could only be 0.7-0.9 behind its
top, not 1.5-1.6; its hips also rose from frame 1 to 2). Of the two ways the review offered, v5 keeps the front leg
moderate and lets the knee give: the alternative (the leg at 49-53 with the hips about 1.5) puts the hips 2.4-2.6
ahead of a root that has not moved by frame 3, breaks the frame-4 safety below, and reads as a lunge and then a dive,
two beats in three frames.

**The shape step 2 must keep, whatever the stance:** the front foot stays planted (its toe edge on one world spot); the
front leg tilts on over it (from leaning back to about 30 forward); the front knee gives as it does (the left leg's
ride-up deepening from the stance's to about 0.30, the R6 bent knee, which your stance-legs plan uses for every
stance's sink); the planted leg's **top** and the **torso centre** fall or hold on every one of frames 0-3; the **head**
falls on every one; the hips travel forward in the world on every one; the rear leg kicks; both arms go out. The hips'
centre itself rises about 0.16 on frames 2-3, because the hip line tips as the side-on chest pitches over the front
leg (the leading left socket goes down, the trailing right socket up with the kicking leg): that is the pelvis tipping
over the front hip, not the body rising, and the rise check measures the planted socket and the torso centre here, not
the hips' centre (section 12).

- **Hips and chest (`Roll`, `Body`), and the front leg (computed with the tip; the readout decides).**
  - Frame 0 is the stance exactly: hips 1.93, left socket 1.93, torso 2.93, head centre 4.43, front leg 13 back, ride-up
    0.13.
  - Frame 1: hip place 0.5 forward; `Roll` 12; turn 52; bank 2. The front leg rolls from its heel edge through flat onto
    its toe edge and stands about 2 forward (sole centre 0.07 behind its top, so the knee rule holds), its ride-up 0.19.
    Left socket **1.83** (0.10 down), hips' centre 1.92, torso **2.90**, head centre **4.35** (0.08 down, about 0.9
    ahead).
  - Frame 2: hip place 1.1 forward; `Roll` 28; turn 46; bank 6. Front leg about **19** forward on its toe edge (sole
    centre 0.66 behind its top and 0.16 off the floor, the pin raised with `ground`), ride-up 0.27. Left socket
    **1.82**, hips' centre 2.03 (the tip), torso **2.88**, head centre **4.10**.
  - Frame 3 (`EXTREME`, the load): hip place 1.55 forward; `Roll` 44; turn 40; bank 12. Front leg about **31** forward
    (sole centre 1.02 behind its top, 0.25 off the floor on the toe edge), ride-up **0.30**. Left socket **1.79**, hips'
    centre 2.09, torso **2.70**, head centre about **3.50** (0.93 below the stance's, about 3.4 ahead), top of the
    outline about 4.2.
  - So the planted leg's top falls 0.10, 0.01, 0.03 and the torso centre 0.03, 0.02, 0.18 on frames 1-3, the head 0.08,
    0.25, 0.60: the body goes forward and down, fastest at the top, with the front knee giving under it.
  - **The push (frames 3-4).** The left foot leaves on frame 4 (last planted 3). On the way off, its ride-up lets go
    from 0.30 to the stance's 0.13 over frames 3-5 (the R6 version of the front leg straightening as it pushes), so the
    take-off has a visible driver.
  - If the new stance is a wide A, its front leg also leans out to the left at frame 0. That sideways lean goes to 0 over
    frames 1-3 with the sole pinned (the leg's top moves in over the foot as the hips go forward), so from frame 3 on the
    planted leg is in its fore-aft plane like every other moving frame (your "wide A" scope, section 2.3).
  - The hips' world travel is 0.5, 0.6, 0.45 studs on frames 1-3: the body starts forward before the root, so the root's
    2.25 on frame 4 continues a motion instead of yanking a standing body.
  - **Frame-4 set-off safety (section 6.9).** The hip place on frame 4 is 1.6 forward, not less than frame 3's 1.55, so
    if the root sets off a frame late the hips hold their world place for one frame instead of moving backward.
  - **Curve:** no ease out of the stance. The frame-0 key's outgoing handle is short (about a third of a frame,
    `ALIGNED`), so the pitch starts at full rate: `Roll` 12, 16, 16 degrees a frame, then 17 into frame 4. The frame-3 key
    is `AUTO`, so the curve runs **through** it into the dive, never stopping.
- **Head.** It follows the chest one frame late: on frame 1 still looking along the facing (neck turn 47, chin 8). Frame
  2: chin 15, neck turn 40. Frame 3: chin 22, neck turn 30, the eyes going to the floor ahead where the hand will land.
- **Left (lead) arm: out, then in to the floor.** The chest's turn throws it (the memory "the chest throws the arm"),
  but it does not go straight down in front of the body, where the behind camera cannot see it. On frame 1 it swings
  down and **out to the left**: the hand about 1.3 left of the root, about 1.7 up, 1.8 ahead, clear of the torso's left
  edge from behind (the turned torso's outline reaches about 1.0 left). Frame 2: about 1.6 left, 1.5 up, 2.6 ahead (its
  widest; its slide about 0.3). Frame 3: it turns in
  toward the floor ahead along the dive, the hand about 1.0 ahead of its shoulder and 1.5 below it (about 4.4 ahead of
  the root, 1.0 up), so the hand is where beat B needs it. Its slide off the shoulder stays at the stance's own 0.3-0.4.
  It lags the chest by one frame, so it is still moving fastest on frame 3.
- **Right (rear) arm: the fling.** From the stance (out right, chest height, 1.79 right) it is flung **outward and
  down**, never in toward the hip, the arm rolling so the flat of the hand turns to the floor (the R6 hand has no
  fingers, so "open" means that roll). The roll is spread over frames 1-3 at about 13 degrees a frame to 40, inside the
  17-a-frame limb-roll limit.
  - Frame 1: the hand about 1.95 right of the root, 2.9 up, 0.7 ahead: going out and down together.
  - **Frame 2 (`EXTREME`), the release.** The bombs leave at frame 1.8. The hand is at the end of an outward fling, low
    and wide: about **2.05 right of the root, 2.2 up and 0.5 ahead**, the arm about 60 degrees out from the body, with a
    slide of about 0.25 (inside the stance's own). The code's drawn spot is 0.9 right, about 1.2 up, level with the
    root, which this hand does not touch. So change 12 asks the bombs session to draw the drop from the animated hand
    (exact on every screen) or, failing that, to set `BOMB_HAND_SIDE` to about 2.05, a forward offset of about 0.5 and
    `HandBelowRoot` to about 0.8, all read from the bake's frame-2 hand, not from this plan.
  - Frame 3: after the release the open hand carries on out and back (follow-through), about 2.2 right of the root and
    0.3 ahead: the widest point of the outline from behind.
  - It lags the chest's turn by one frame.
- **Legs.** The left foot is planted on frames 0-3, its pin raised with `ground` as the leg tilts so the toe edge stays
  on the floor (lowest corner 0 to 0.03), the socket error kept under 0.05 by posing `Roll`'s place and the ride-up
  channel, never by a solver. The leg leans forward from frame 1, its top ahead of its sole, so the knee rule holds on
  every standing frame (frame 0's 0.46 lead of the sole is today's stance fault, gone with the new stance). The
  right foot lifts on frame 1 and kicks back and up (follow 1 from frame 3), straight back along the travel in the
  world (no sideways lean): flex -22 on frame 1 (sole about 0.6 up, 0.8 behind the root), -45 on frame 2 (sole about
  1.7 up), -62 on frame 3 (sole about 2.9 up, level with the root). This is the kick that throws the hips over
  (research 5.2: "the rear leg's kick is what throws the hips over"), and from behind it is the rise in the outline's
  right side.
- **Blocking check for this beat** (J5 finding 8), on **each of frames 1, 2 and 3**: the outline from `GameCam` wider
  than the stance's by at least 0.2 (frame 1), 0.45 (frame 2) and 0.55 (frame 3), and never narrower than the frame
  before; the left hand visible left of the torso's outline on frames 1 and 2; the right hand at least 1.95 right of the
  root on frames 1-3. On frame 3: the head centre at least 0.9 below and 1.3 ahead of the stance's; the left hand at
  least 1.0 ahead of its shoulder and 1.0 below it; the right hand past its release, open. The left socket and the torso
  centre lower than or level with the frame before on each of frames 1-3, the head lower on each, and the hips' world
  travel forward on each (the values are stance-dependent; the shape is not). q_edit's readout prints each arm's **reach shortfall** (how far the hand target is
  beyond the rigid arm, the slide it needs) and the check fails if either arm's slide exceeds 0.6 on any frame.

### 4.2 Beat B, the dive (frames 3-6): the push and the stretch

**What it must do.** Be the strongest, most open outline of the move exactly while the root is fastest (135-107
studs/s), and get the hand to the floor.

- **Hips and chest.** Every value here is (computed):
  - Frame 4: hip place 1.6 forward, 1.15 up; `Roll` 61; turn 33; bank 24. Torso 1.43. Head's lowest point 0.89.
  - Frame 5 (`EXTREME`, the stretch): hip place 1.3 forward, 1.15 up; `Roll` 78; turn 24; bank 36. Torso 1.10; the
    torso's lowest corner 0.15 up: the body is flying, not lying. Head's lowest point 0.21; head centre about 2.1 ahead of
    the hips (it sits beyond the neck, as it must).
  - Frame 6 (`KEYFRAME`, hand contact): hip place 1.0 forward, about 1.36 up; `Roll` 96; turn 18; bank 48. Torso 1.07.
  - The bank climbs fast here (24, 36, 48) because the shoulder must be steeply banked by frame 7 for the head to clear
    (section 2.4), and the turn unwinds toward 10 for the same reason.
  - **Curve:** `Roll` 17, 17, 18 a frame into frames 4, 5 and 6 (44, 61, 78, 96; `AUTO` through 4 and 5), still
    building. The height falls fastest on frames 3-5 and slows into frame 6 (an `ALIGNED` handle at 6).
- **Head.** Frame 4: chin 25, neck turn 25 right. Frame 5: chin back to -10 (raised), neck turn 25, tilt 20 toward the
  left shoulder. Frame 6: chin -15, neck turn 15, tilt 30. The head **does not tuck** here: on R6 a tucked chin points the
  head into the floor at these angles (section 2.4). The look is "head turned and tipped aside from the floor", which is
  also what a real roller does with the head before the shoulder lands (research 5.3). Target lowest point: at least
  0.1 on frames 4-5, at least 0.05 on 6.
- **Left arm.** Frame 4: reaching forward and down along the dive, the hand about 0.5 up and 4.4 ahead of the root.
  Frame 5 (`EXTREME`): its furthest reach, the hand about 2.4 ahead of the hips and 0.6 up, the arm's lowest corner at
  least 0.05 clear. Frame 6 (`KEYFRAME`, the contact): the arm's lowest corner on the floor (0 to 0.03), the hand about
  1.8 ahead of the hips, the arm angled down and back under the left shoulder. In the world the hand skids along with the
  body that frame (1.9 studs), hidden from behind by the torso.
- **Right arm.** After the release it swings out and forward, like a crawl stroke that helps throw the body round.
  Frame 4: out to the right at shoulder height. Frame 5: out wide and a little forward, the hand about 2.0 right of the
  root, the widest point. Frame 6: starting over the top. It lags the left arm by about one frame, so the two arms are
  never a matched pair.
- **Legs: the push and the overshoot (follow 1).**
  - **Right leg, the kick:** frame 4 flex -70 (the sole about 2.8 up, above the root); frame 5 (`EXTREME`) flex -45, 45
    degrees **past** the torso's line, the sole about 2.85 up and 1.75 above the torso centre: the spike the behind
    camera sees above the flat back; frame 6 flex -20, coming back toward the line.
  - **Left leg:** trailing nearly along the torso's line, flex -12 on frame 4 and -8 on frame 5 (sole about 1.2 up),
    starting to come up on frame 6 (flex 5).
  - Front to back the dive is about 5.2 studs long on frame 5, but that length lies along the behind camera's view; what
    the camera sees is the 1.75-stud spike and the arms' 4.0-stud spread (section 3.1).
  - **Curve:** the right leg's swing into its frame-5 extreme is steep and its outgoing handle long (`ALIGNED`), so it
    carries straight on into the whip of beat C without stopping (vault, Pro Motion Measured: after a stroke the pros are
    still at 26-71 % of top speed two frames later).
- **Overlap.** The right leg's extreme on frame 5 is one frame before the hand lands on frame 6. The left hand peaks with
  the legs on frame 5 and lands on frame 6. The head arrives at its aside-tip on frame 6.

### 4.3 Beat C, over the shoulder into the candle (frames 6-12): the whip and the X

**What it must do.** Turn the dive into a roll that goes over the left shoulder with the body on the floor every frame,
whip the legs up, and hold the clearest frame of the move (the sideways V with the arms wide) for 4 frames inside the
dodge window.

- **Hips and chest, and the contact on each frame (computed: the torso's lowest corner on the floor, 0 to 0.03):**
  - Frame 7 (`KEYFRAME`, left shoulder): `Roll` 114, turn 12, bank 58, hip place 0.85 forward. Torso 1.05.
  - Frame 8 (left shoulder blade): `Roll` 132, turn 10, bank 60, hip place 0.7. Torso 1.32.
  - Frame 9 (upper back; candle 1): `Roll` 150, turn 12, bank 58, hip place 0.55. Torso 1.47.
  - Frame 10 (mid-back; candle 2): `Roll` 170, turn 20, bank 50, hip place 0.45. Torso 1.48.
  - Frame 11 (mid-back toward the right; candle 3, `EXTREME`, upside down): `Roll` 190, turn 28, bank 42, hip place
    0.35. Torso 1.47.
  - Frame 12 (lower back; candle 4): `Roll` 210, turn 32, bank 30, hip place 0.25. Torso 1.49.
  - So the contact moves left shoulder, shoulder blade, upper back, mid-back, lower back on consecutive frames, the
    torso centre staying 1.05-1.5 because the banked box rests on its corner. Nothing hovers: on every frame the
    readout's lowest point is the torso, on the floor. v2's 1.45-1.65 with "at least 0.05 clear" was a body floating with
    nothing touching.
  - **Curve:** `Roll` 18, 18, 18, 20, 20, 20 a frame (`AUTO` handles; no clamped flats).
- **Head: clear of the floor by sideways tilt and turn (computed starting values; targets are the readout's lowest point
  of the head):**
  - Frame 7: neck turn 15 right, chin -20 (raised), tilt 40 toward the left shoulder. Lowest point at least 0.05
    (computed 0.04: the builder adds bank or tilt until it reads 0.05).
  - Frame 8: turn 30, chin -20, tilt 40 to the right shoulder's side. Target 0.1 (computed 0.13).
  - Frame 9: turn 0, chin 45 (tucked: past 150 degrees the tuck lifts the R6 head), tilt 40 left. Target 0.1 (0.17).
  - Frame 10: turn 0, chin 20, tilt 40 left. Target 0.05 (0.09).
  - Frame 11: turn 10, chin 0, tilt 40 left. Target 0.1 (0.13).
  - Frame 12: turn 30, chin 0, tilt 40 left. Target 0.2 (0.26).
  - "Left" and "right" here are the head's own tilt on the neck; which shoulder is the upper one changes as the body turns
    over (section 2.4), so the builder reads the clearance, not the word.
  - The head **holds** each pose while the body turns under it; there is no added drift on `LIFE`. The body is turning
    18-20 degrees a frame, which is all the motion the head needs (the J5 "too much salt" lesson).
- **Left arm: its path, side by side with the body.** The roll goes along it. Frame 6 it is under the left shoulder on
  the floor; frame 7 it is swept out along the floor to the left of the head, away from the travel line; from frame 8 it
  is flung out to the left, about 70 degrees from the torso by frame 9 and 85 by frame 11. It stays on the **left** of the
  head and the torso the whole time, never crossing in front of the chest or the face; its clearance from the head box is
  at least 0.1 on every frame (the readout's Left Arm-Head depth at or below -0.1). v2's "toward the right hip" path
  crossed the body and is gone.
- **Right arm.** It opens from over the top on frame 7 to out wide on frame 9, about 80 degrees from the torso and level
  with the shoulders by frame 11. With the left arm out, the two widen the upside-down outline to about 5.5 studs from
  behind (computed width 5.35-5.6 on frames 9-12; Spin note: "extended and separated").
- **Legs: the whip and the sideways V (follow 1).**
  - Frames 6-8: the right leg (the kicker) comes up and over first, the left two frames behind it.
  - **Candle, frames 9-12:** a sideways straddle, so the V faces the behind camera. Starting values (computed): left leg
    flex -40, out 45 (frames 9-11), flex -30, out 45 on 12; right leg flex -20, in 10 on 9; -15, in 10 on 10; 15, in 10
    on 11; 30, in 15 on 12. The soles stay 3.2-4.3 studs up, 1.7-2.5 apart sideways as seen from behind, which is a V of
    about 50-80 degrees. The legs keep near vertical in the world while the torso turns under them, so they "hang" for the
    4 frames without the turn stopping (Spin note: "a slowed beat ... so one clear pose is held").
  - Measured check: the V's apparent spread from `GameCam` at least 30 degrees on each of frames 9-12, and both soles at
    least 3.0 up.
  - **This frame leans the legs out to the sides** (the left about 45 out, airborne, in the body's own frame), which
    your old rule ("legs never lean out to the sides", kept for moves by your 2026-12-11 answer) may forbid. Question
    2(c) asks you, with a pair from `GameCam` rendered on the blocking rig before any key: (A) this sideways V and
    X, or (B) a fore-and-aft split, the left leg about 40 toward the head and the right about 25 back along the travel,
    no sideways lean at all. (B) keeps every rule but reads from behind as one vertical bar with the arms across it, a
    cross, not an X; its widest point is the arms' 5.4 alone, and the V's 30-degree check is replaced by "the two soles
    at least 1.5 apart along the travel from the side camera". Until you answer, (A) is blocked and (B) is keyed second,
    so the pair exists.
  - The leg-torso depth stays at or under 0.2 (the stance's 0.05 plus 0.15) on every frame. By my check that is a flex of
    about 65 degrees toward the chest; past that the back of the leg's top swings up into the torso's bottom.
- **Overlap.** The head and the left shoulder lead (the bank by frame 7). The torso passes inverted around frame 11. The
  legs reach the V on frame 9, one to two frames before the torso is inverted, so they lag and then hang. The arms reach
  their widest one frame after the legs reach their V. Nothing arrives on the same frame as anything else.

### 4.4 Beat D, the topple (frames 12-15): the roll comes over as the run arrives

**What it must do.** Show the turn from behind (the V topples sideways), fold the legs as the body comes down onto the
back and the right hip, and arrive on the hip exactly as the run ends at frame 14, with the turn at its fastest.

- **Hips and chest (computed):**
  - Frame 13 (the topple): `Roll` 232, turn 35, bank 20, hip place 0.15 forward. Torso 1.39; contact the lower back
    toward the right hip.
  - Frame 14 (`KEYFRAME`, the right hip, the run arrives): `Roll` 255, turn 38, bank 12, hip place 0.05. Torso 1.14.
  - Frame 15 (the seat): `Roll` 278, turn 42, bank 6, hip place 0. Torso about 1.0.
  - **Curve:** 22, 23, 23 degrees a frame, the fastest of the clip (`AUTO`), kept a little inside the reference ceiling
    of 25. The torso's height falls into frame 15 with an `AUTO_CLAMPED` key so it never dips below the floor between
    keys (checked every frame).
- **Legs (follow 1).** The V falls over the left shoulder and folds. Frame 13: left flex 55 out 10, right flex 65 out 8,
  both tipping to the left of the travel line from behind. Frame 14: left 65, right 65 (the soles about 2.4-3.1 up,
  pointing up and forward), the leg-torso depth at or under 0.2. Frame 15: the right leg starting to swing down and
  under (flex 40). Which way the V leans on screen from behind (left of the screen, my reading of a left-shoulder roll)
  is confirmed on the first blocking render from the game camera. If it reads the other way, the **bank's sign** is
  wrong, not the design.
- **Head.** Frame 13: neck turn 50, chin 10, tilt 30. Frame 14: turn 40, chin 40, tilt 20 (lowest point about 0.3). It
  untucks from frame 15, still low.
- **Arms.** Both come in from wide: frame 13 the left 50 out and the right 60; frame 14 the left arm swinging down by
  the left side toward the floor, the right swinging forward over the chest; frame 15 the left hand **slaps the floor**
  beside and a little behind the left hip, the arm angled out and back about 55 degrees from vertical (the slap of a real
  roll-out, research 5.2). It is the start of the get-up in 4.5; how long it stays down depends on the route, and it
  can hold the hips only as high as its shoulder allows (2.4). The arms lag the legs by one frame.
- **What the camera sees.** The X topples to one side and collapses into a low lump as the run's last 0.55 studs go by,
  the left arm posted out to its left.

### 4.5 Beat E, the get-up off the floor (frames 15 to P): the shared frames, the first plant, and the choice it needs

**What it must do.** Get the body from the seat onto the right foot with something on the floor on every frame and a
visible cause for every bit of the rise, then hand a planted right foot under the hips to both clips. The frame on which
the right foot is planted under the right hip, with its leg's top ahead of its sole and the hips at standing-crouch
height (about 1.84), is called **P**. Sections 4.7 and 4.8 are written for P = 17 (v4's timing); for a route with a
later P, every frame number there from 17 on is increased by (P - 17), and so are the clip lengths and the markers after
P, except the bombs (`bang1` 30, `bang2` 39, `bang3` 48 are fixed by the bombs code) and `busy_end` 25.2 (fixed by
`QShape`). Step 6a's message to you gives the shifted chart.

**What v4 had, and why it cannot be keyed (computed for v5; section 2.4).** v4 had the left hand swinging up over its
planted spot on frame 16 and lifting the hips off the seat to 1.35, then the right foot landing on 17 with the hips at
1.84. Two things rule that out. First, a hand planted under the left shoulder can hold the hips only as high as the
shoulder's pivot allows (the arm's 1.58 plus a 0.6 slide, 2.18 up): at v4's frame-16 pose (chest 61 back, turn 47) the
hips can be at most about **0.80**, and at frame 17's (38 back) about **0.56**; the hand loses its reach as the chest
comes up. Second, a foot that lands cannot lift the hips it lands under, so the 0.49 rise on 17 had no cause. And the
right leg's swing in one frame from 60 out to the side to a fore-and-aft plant at 32 was about 60 degrees of leg turn,
over the 50-a-frame kink limit. The review's suggested fix (keep the hand down through 17 and plant on 17 or 18) runs
into the first point: with the chest coming up, the hand cannot stay on the floor under a rising body. So v5 sets out
the three routes that remain, what each costs, and the test that decides. Nothing in frames 16 to P+2 is keyed for the
clip until you pick (question 12).

**Frame 15, the same in every route (`KEYFRAME`, the seat and the slap):** `Roll` 278 (chest 83 back), turn 42, bank
6, hip place 0, hips about 0.85, torso about 1.0. Contacts: the seat (the torso's lowest corner, 0 to 0.03) and the
left hand (its lowest corner on the floor beside and a little behind the left hip, the arm angled out and back about
55 degrees from vertical; its world spot written down). The hand can hold the hips up to about 1.25 here. Legs: the
right leg (the first over) coming down from the topple, flex about 40; the left still folded (flex 60). `Roll` rate 23
into this frame.

**Route R1, roll up over the heel (my pick to test first; P about 19).** The legs come down in front of the seat as a
real roll's do, the right heel lands ahead, and the body's own rotation carries the hips up and over that foot.
- **16 (shared, the branch):** the right heel lands about 1.9 ahead of its leg's top (`land`, then `ground` on the
  heel edge), the leg about 76 from vertical, foot ahead, its ride-up 0.45 (the folded knee). `Roll` 297 (chest 62
  back), turn 44, bank 2. Hips about 1.05, held by the heel; the left hand stays on its spot if the readout's reach
  shortfall is under 0.6 (its ceiling here is about 0.9-1.0), otherwise it leaves (last floor frame 15) and the heel
  alone holds. The seat's corner is about 0.13 up.
- **17:** the body rolls forward over the heel: the leg about 58 ahead, ride-up 0.42, `Roll` 309 (chest 50 back), turn
  46. Hips about 1.40 (rise 0.35, carried by the planted heel as the leg rotates up over it).
- **18:** leg about 32 ahead, the foot rolling from its heel onto its flat sole, ride-up 0.36, `Roll` 317 (chest 42
  back, so `knees.py`'s 41-degree gate is still open). Hips about 1.70 (rise 0.30).
- **19 (P):** the leg passes vertical and stands about 4 forward on its toe edge (sole 0.14 behind its top), ride-up
  0.30, `Roll` 339 (chest 20 back), turn 50. Hips about 1.86 (rise 0.16). The foot rolled heel to toe without
  sliding: the heel's spot on 16-17, the toe edge's (1.0 further on) from 18.
- **Right foot's turn per frame:** with the leg it turns about 45, 49, 18, 26 and 36 degrees on frames 15-19, all under
  the 50-a-frame kink limit (49 is the tightest; the in-between key at 15.5 is added if the bake reads over 50).
- **`Roll` rates:** 19, 12, 8, 22: the spin slows while the body rocks over the foot (the chest must stay more than 41
  back while the foot is ahead of its top), then runs on as the leg passes under. Inside 25.
- **What it costs.** (a) The right foot is **ahead of its leg's top** on 16-18 while he is still lying back. `knees.py`
  passes it (its gate is a torso within 41 degrees of upright, and these frames are 42-62 back), but your words were
  "never", so it is yours to rule (question 12). (b) The hips travel about 2.5 studs over the foot in 4 frames (0.5-0.9
  a frame), while the root coasts only 0.6. Either the body rolls about 1.5-2 studs **behind** the root by frame 15 (the
  hip places of frames 9-15 lowered steadily to about -1.8, the hips' world travel still forward on every frame; from
  behind he is a little further from the camera than the root for those frames, and other players see the body about
  that far behind the spot the server measures, just after the dodge window), or the no-key coast is lengthened by
  about 2 studs (a `QShape` change, yours to approve). The blocking sheet shows both.

**Route R2, round the right side (v4's idea made honest; P about 20).** The hand holds the hips low while the right leg
swings round the outside and plants out to the side, then the body rolls over toward it.
- **16 (shared):** `Roll` 287 (chest 74 back: the spin nearly stops as the hand catches it), turn 38, bank 14 (the left
  shoulder down toward the hand). Hips about 1.0, which the hand can hold at this pitch (ceiling about 1.0); seat corner
  0.1 up. The right leg swings out round the right side, about 55 out, sole about 0.3 up.
- **17:** `Roll` 293. The right foot plants **out to the right** on its inner edge, the leg about 65 from vertical
  sideways. Hips about 1.05 (leg and hand together). Hand still on its spot (last floor frame 17).
- **18-20:** the leg pivots on the ball of its foot from out-to-the-side toward behind, about 30 degrees of turn a frame
  (65 out, 45 out-and-back, 30 back), the chest coming up (`Roll` 312, 330, 345), the hips rising about 0.25 a frame to
  about 1.8 on 20 (P), carried by the leg coming toward vertical.
- **Right foot's turn per frame:** about 30, under the limit.
- **What it costs.** (a) A planted leg leaning **out to the side** up to 65 degrees for 3 frames (question 2c). (b) The
  hips end about 1.5-1.8 studs **to the right** of the root, because they roll over a foot planted out there; the stop's
  steps must bring them back (the long step forward and to the left), and the run-out starts off-line. (c) The spin
  stalls for three frames (23 down to 6-9 a frame).

**Route R3, the R6 toolbox's way (P = 17, v4's timing kept).** Your 2026-12-11 rule says to base animations on R6
references rather than real poses. The R6 reference for this exact beat, the toolbox frontroll (research 2.1), solves it
by letting the leg pass straight down through the floor: its parts go up to 0.96 under.
- **16 (shared):** `Roll` 300, turn 47, bank 2, hips about 0.9 (the seat and the hand). The right leg swings straight
  down under the right hip in the body's fore-aft plane with a ride-up of 0.45: its sole about 0.6-0.9 **under** the
  floor for frames 16 and 16.5.
- **17 (P):** the right foot plants under and behind the hip on its toe edge, leg about 32, hips about 1.84, torso
  about 2.64, `Roll` 323 (chest 38 back).
- **What it costs.** (a) A leg through the floor on 1-2 frames, against the floor check and the acceptance line "no
  limb through the floor". (b) The hips rise 0.94 from 16 to 17 with nothing on the floor that explains it, against
  the rise check: the lift-by-a-string the plan exists to avoid. It keeps v4's timing and the 23-a-frame spin.

**The blocking test that decides (build step 6a, no Studio).** After frames 0-14 are blocked and before any key past
14 is kept: each route's frames 14 to P+2 keyed in `CONSTANT` on the rig, each in its own action; for each, a real-speed
film and a sheet from `GameCam`, the side and the front, with the readout table per frame: hips' height and the part
holding them, the hand's reach shortfall, the right foot's turn, the lowest point of every part, the hip place against
the root, the socket error. R1 is filmed twice (with the body lagging the root, and on a lengthened coast). You get the
three films side by side with one line each on what it breaks (question 12). The route you pick is then blocked
properly, and P is written into this plan as a dated line, with the shifted chart of 4.7-4.9.

**What every route must pass, whatever you pick** (the review's demands, kept): the hand is never lifted off the floor
while the hips depend on it; the hips' rise on each frame is printed with the part under the rising side, and no frame
rises without one (except in R3, by your ruling); an in-between key is added wherever a foot or hand would turn more than
50 degrees in a frame; the right foot's turn per frame is printed.

- Frames 0-16 are identical in `TrkT` and `TrkTStop` (`q_bake` builds `TrkTStop` from `TrkT`'s frames 0-16 plus the
  stop action's frames 16 on, so they cannot drift apart). On frames 14-16 the two root paths differ by at most 0.05
  (16.27 no key, 16.32 key held): the shared frames are keyed on their mean, and the hand's (and in R1 the heel's)
  world spot is within 0.03 of either. Frames 17 to P are the same pose in both clips, pinned on each clip's own path.

### 4.6 The branch at frame 16 (code; change 7)

At frame 16 the code looks at the root's speed **along the roll's direction**: 10 studs/s or more means a key is driving
the body on (key held: 11.5 at frame 16 and rising), less means it is coasting to a stop (no key: about 8.7 and falling).
At or above 10, `TrkT` plays on. Below 10, `TrkTStop` starts at its frame 16 and `TrkT` stops, both with the 2-frame
`SWING_FADE`. Because the two clips are identical up to frame 16 and only begin to differ after it, the cross-fade is
invisible. The rule is pure (`Core/QClip.branch(clip, at, speedAlong)`) with a spec; it runs per fighter in
AnimController, so it works the same on other players' screens, which see the root's speed. A wall that stops the body
(speed 0) gives the stop. A key released after frame 16 leaves `TrkT` running out while the root coasts, which skates;
that case is filmed in step 13 and is the price of deciding once. A key **pressed** after 16 (the common "roll, then
move") is not the ordinary run-off: from the coast the root needs about 13 frames to reach the game's 18, and the stop's
pins would skate 1.5-2.5 studs meanwhile. It gets its own hand-off (section 6.5, change 14).

### 4.7 `TrkT`, the run-out (frames 17-38, key held): real running strides into the run

**Frame numbers.** As 4.5 says, this section counts P as 17 (v4's and route R3's timing). For a route with a later P,
every frame from 17 on moves by (P - 17); the root's speeds quoted are re-read from `q_track` at the shifted frames and
the contact lengths re-sized to them by the same rule (a contact lasts as many frames as the root needs to move about
1.3 studs). The pose **at** P is the route's own (4.5): in R3 the chest is 38 back and the hips 1.84; in R1 the chest
is 20 back and the hips 1.86, because the rock over the foot already brought it up.

**What it must do.** Turn the roll straight into running: drive off the right foot planted at P, run two and a half
real strides, each foot contact pinned on the key-held root path so nothing skates and each followed by a flight with
both feet off the floor, and hand the body to the Sprint at a matching leg phase, chest swing and arm pose through the
whole 0.2 s fade, at either hand-off (frame 20 with a per-clip 12, or about frame 25 with the game's 18; question 5).

**Why strides with flight, and why these timings (computed from the key-held root path and the rigid leg).** v3 had
quick planted shuffles with no flight: a planted foot every frame from 17 to 38, steps of 4-5 frames, which reads as a
scurry, not a run. In a run each foot is down only while its leg sweeps from under the hip to its furthest back, and the
body is in the air between contacts. A rigid R6 leg that lands about 5 degrees from vertical and leaves at about 40-45
degrees behind covers about 1.3 studs while it is down, so its contact lasts as many frames as the root needs to move
1.3 studs: 3 frames at frame 17's 0.2 studs a frame, 5 at 0.27, 3 at 0.4 (the root goes 11.5 studs/s at 16, 14.5 at
20, 18.25 at 25, 22 at 30). The rest of each step is flight. The Sprint's own cadence at these speeds is far slower: the
clip is **32 frames** long (two steps of 16 at speed 1, each leg swinging from +72 to about -46 degrees), and the game
plays it at about 0.47-0.59 of that rate at 18-28 studs/s, a step of 27-34 frames, which an R6 leg could only match by
a 28-frame flight. So the clip runs at a real running cadence that lengthens step by step (a drive step of 6 frames
off the roll, then 10, then about 12 handed over), and change 13 (section 9.1) makes the Sprint meet it: at the
hand-off the Sprint starts at the time where its legs **and its chest's yaw** are in the same phase as the clip's,
plays the fade at the clip's own cadence, and only then eases to the game's rate.

**Why the upper body matters at the hand-off (v5; v4 missed it).** Read key by key (3.2), the Sprint is not a still
upper body on running legs: its chest swings its yaw about +/-14 degrees each step (+/-17 in the world), its extremes
3-5 frames ahead of the legs', the head counter-turning about +/-10.5, and its arms hold one fixed fists-forward pose in
every key, pumping only by sliding about 0.85 studs counter to each other. v4 squared the chest to a still 20-degree
turn, pumped the arms elbows-high by rotation, and said "the Sprint has none to blend into" of the chest swing, which
was wrong: across a 12-frame fade, a still chest turned 20 and rotation-pumped arms would visibly swing into a chest
swinging +/-14 about 0 and fists that snap to one pose. So from the last stride on, the run-out's chest, head and arms
carry the Sprint's own motion in phase, and change 13 matches the chest's yaw as well as the legs.

- **The contacts and flights (pins on `q_track`'s key-held root path; `land`, `lift` and the socket error under 0.05 on
  every first and last planted frame):**
  - **Right, the drive (17-19).** It planted at P (section 4.5) on its toe edge; the body rides over it for 3 frames
    (leg to about 45 degrees behind) and drives off on 19 (last planted 19), the ride-up letting go from 0.13 to 0.05
    (the R6 version of extending the leg).
  - **The left leg passes under (17-18).** Its top is just under 2.0 there, so a rigid leg pointed straight down would
    touch the floor. v4 swung it a little out to the left to clear; v5 tucks it instead: the left ride-up goes to **0.25**
    on 17 and 18 (the leg's top drawn up into the hip, the leg bent back about 20 so its foot trails), lowest corner at
    least 0.05 up, then lets go to 0.13 over 19-20 as the leg swings forward. No sideways lean.
  - **Flight (20-22).** Both feet off the floor, lowest corners at least 0.05 up. The left leg comes through with its
    top leading: the Knee box slides its top **forward 0.45** at mid-swing (frame 21; at the run-out's 20-degree turn
    0.94 of the slide goes forward), the leg bent back about 45 degrees with the foot behind its top and the sole about
    0.5 up, then the slide returns to 0 by the landing.
  - **Left (23-27).** Lands on 23 under its top (leg about 5 degrees, sole 0.1-0.2 behind its top, never ahead), planted
    for 5 frames while the root goes about 1.2, leaves on 27 at about 42 degrees on its toe edge.
  - **Flight (28-32).** Five frames; the right comes through the same way, its top slid forward **0.4** at mid-swing (30),
    sole about 0.55 up.
  - **Right (33-35).** Lands on 33, planted 3 frames while the root goes about 1.15, leaves on 35.
  - **Flight (36-38).** The left swinging through, its slide 0.3; the clip ends mid-flight, half a stride, and the
    Sprint carries it.
  - The swinging foot is always behind its leg's top and passes the planted leg on its own side of the body, the legs
    pointing straight along the travel in the world (no toe turn, no sideways lean) from 23 on.
- **Hips and chest: the pitch.** `Roll` at P is the route's (323 in R3, 339 in R1), then 342 on 18 (19 a frame from R3's
  323), 358 on 19 (16; chest 1 back with `Body`'s 1), 370 on 20 (12; 9 forward), 380 on 21 (10), 386 on 22 (6; 25
  forward), and from there the lean **keeps building**, about 1.5 a frame and easing, to 391 on 26, 395 on 30 and
  **397 on 36** (chest **37 forward**, inside the Sprint's 36-40 lean), held to 38. v4 stopped at 32 forward, so the
  fade had to tip the chest 4-8 degrees; now the fade starts inside the Sprint's lean. Every rate is in 5.10.
- **Hips and torso height.** Hips about 1.84-1.86 at P, sinking to about 1.70 by 19 as the leg tilts, then in flight
  about 1.80, 1.88, 1.91 (the top of the arc, 22) and 1.90 as the left lands on 23. Torso about 2.64 at P (2.80 in R1),
  2.73 on 18, 2.70 on 19, 2.8 through the first flight, then 2.65-2.8 in each step after, rising toward the Sprint's
  **2.78-3.13** (facts 4.3) by the last flight: the stepping hips at 2.0-2.1 and a torso about 2.85 at 36-38. **The bob
  is the flight and nothing else:** the hips are lowest at the end of each contact and highest in the middle of each
  flight, and in each flight their vertical speed falls every frame (a ballistic arc, about 0.02-0.05 studs a frame
  less each frame).
- **Hips and chest: the turn and the swing.** The turn goes from the route's 46-50 at P to **20 by 23** (a running body
  squares up), on to about **10 by 28**, and to **0 (square to the travel) by about 34**. From **28** the chest also
  carries the Sprint's yaw swing on top of that mean: change 13's phase table (below) gives, for each frame, the Sprint
  time whose legs match; the chest's yaw is the Sprint's Torso yaw at that time (about +/-14, read from
  `AnimClips.Sprint`), faded in from 0 % on 28 to 100 % on 34. So on 33 (right lands) the chest is turned toward the
  left, as the Sprint's is when its right leg lands, and from 34 to 38 the chest's yaw is the Sprint's to within 2
  degrees. The small roll (+/-3.5) is carried the same way. v3's 5-degree counter-rotation is not brought back: the swing
  here is the Sprint's own, in its phase, not an invented one. On a body still turned 10-20 degrees, a 14-degree swing
  is the largest motion of the chest, which is why it waits until 28.
- **Arms.** From 19 the lead (left) hand returns from its post on the floor and the right from its swing, both pumping
  opposite the legs by rotation, elbows bent, about a quarter of a stride behind the legs, so on frame 23 (left lands)
  the right hand is forward. From 26 the arms ease into the **Sprint's fixed pose** (right arm -7.56, 2.76, 160.10; left
  -7.56, -2.76, -160.10, the fists forward at about 2.6-3.8 up and 1.2-2.3 ahead), reaching it **by 30**, and from 30
  they pump the Sprint's way: they keep that rotation and slide, about 0.85 along the same axis the Sprint's arms slide
  on, counter to each other, at the Sprint time the phase table gives. So through the fade the arms are already the
  Sprint's. The Reach check (section 12) holds the fists inside the Sprint's ranges (facts 4.3) on 30-38.
- **Head.** Up and level on the travel by frame 20, last of all; from 28 it carries the Sprint's own head yaw against
  the chest (about +/-10.5, faded in with the chest's swing) and the Sprint's 28-degree tilt up against the lean, by 34.
- **After `free` (20).** Frames 20-38 keep running at the root's speed, so the 12-frame fade blends a running clip into
  the running Sprint at the same leg phase, chest swing, arm pose and cadence (change 13). The NLA preview checks the
  blend at both hand-off frames (20 and 25), with change 13's phase and, as a control, without it at three arbitrary
  Sprint phases, so the difference is seen (section 11, step 9). At the 20 hand-off the chest's swing has not started
  (it begins at 28): there the fade's own 12 frames bring it in, and the preview shows whether that reads as a wiggle;
  if it does, the swing's fade-in moves earlier, to 22-28.
- **Markers for change 13.** `q_bake` writes, for every frame from 18 to 38, the Sprint time whose legs best match the
  clip's (the two legs' angles in the root's space, matched over the Sprint's 32 frames), the clip's current step length
  in frames, and the chest yaw error at that time (clip against Sprint); the table goes into the clip's entry in
  `AnimClipsKitStyles` beside `free`. The same table drives the chest swing and arm pump above, so the clip and the
  hand-off read the same phase.

### 4.8 `TrkTStop`, the arrival, hold and rise (frames 16-54, no key)

**Frame numbers** as in 4.7: P counted as 17; every frame from 17 on moves by (P - 17) except the bombs and `busy_end`.

**What it must do.** Make the stop land with weight: come up onto the planted right foot (no higher than that leg holds
the hips), go down into a deep two-foot crouch on the toe edges with a cause on every frame, hold it, then rise with a
real lifted step into the stance, never rocking back. Every planted key has its leg geometry, with the hip line's tilt
(2.4) included. Every number is stance-dependent at the ends (section 2.3).

- **Frames 17-18, up over the planted right foot.** Frame 17 is the plant at P (section 4.5): hips 1.84-1.86, torso 2.64
  (R3) or 2.80 (R1). Frame 18 (`EXTREME`, the highest the torso gets in this clip): the body rides forward over the right
  foot (the root goes 0.14; the hip place moves about 0.08 ahead of it), the leg tilting to about 38 degrees on its toe
  edge, so the hips come **down** to about 1.75 while the chest comes up over them (`Roll` **346**, chest 15 back;
  23 a frame from R3's 323, 7 from R1's 339): torso about **2.72**. The left leg passes under on 17-18 with the same
  tuck as 4.7 (ride-up 0.25, the leg bent back about 20, lowest corner at least 0.05 up; no sideways lean) and comes
  forward of the right, its sole behind its own top, about 0.3 up. **Nothing rises with nothing under it:** the hips'
  highest is P, held up by the planted right leg; frame 18's torso height is the chest coming up, not the hips going up.
  In R1 the torso is already 2.80 at P, so 18 holds rather than rises; the "highest" is then P, which is fine.
- **Frames 19-21, the drop into the plants (the hips about 0.46 lower in 3 frames).** At the bottom the two legs are
  almost equally tilted and the body drops a little onto its rear (right) side: with the chest turned 60 and 22 forward,
  the hip line's tilt raises the trailing right socket about 0.16 and lowers the left 0.16 (2.4), and a bank of about
  -20 (right side down) is what brings the two sockets level over two legs of near-equal tilt. The bank ramps in with
  the drop, so it reads as the weight settling onto the back leg, not a lean.
  - Frame 19 (`KEYFRAME`, the rear leg's drop): the right leg rolls on over its planted toe edge to about 47 degrees.
    **No new contact**: the toe edge has been pinned since P, and the pin is raised with `ground` as the leg tilts so
    the toe corner stays on the floor (lowest corner 0 to 0.03; v4's `land` with the pin flat would have put it about
    0.4 under). Sole about 1.46 behind its top. Ride-up 0.13. Bank **-8**. Hips about 1.60. Chest 5 forward (`Roll`
    366, 20 a frame). Torso about 2.60. What the eye gets is the rear leg dropping long and low behind him, the first
    beat of the weight going down.
  - Frame 20 (`KEYFRAME`, the foot slap, the impact): the left foot plants: `land`, then `ground` so the toe edge is on
    the floor, the left leg about 46 degrees with its top ahead of its sole. The ride-up deepens to 0.27; the right leg
    to about 50. Bank **-15**. Hips about 1.43. Chest 15 forward (`Roll` 376, 10). Torso about 2.40.
  - Frame 21 (`EXTREME`, the bottom): ride-up **0.40**; the right leg about **51** degrees, the left about **49**, both on
    their toe edges. Bank **-20**. Hips about **1.29**. `Roll` 383 (7; chest **22 forward**), turn 60 (6 past the
    stance). Torso about **2.26**. Hip place about 0 (level with the root).
  - **What it is called.** A deep two-foot crouch on the toe edges, the rear leg slanted far back. Nothing lies on the
    floor but the two toe edges; there is no kneel and no shin on the floor (2.4, "Words").
  - **Where the hips go in the world on 19-21 (computed; the readout decides).** The pins do not move. Two things act on
    the hips: the right leg tilting on over its pinned edge carries its top forward (47 to 51 degrees moves it about
    0.12), and the ride-up sliding the leg tops up into a chest tipped 5 to 22 forward draws the hips back along that
    tipped torso (from 0.13 to 0.40 at 22 degrees, about 0.14). With v5's more even legs these nearly cancel, so the
    hips go almost straight down; the readout must show **0 to +0.05 a frame forward** on 20 and 21, never back. If it
    reads back, the right leg goes on to 53 and the left to 47, and the bank is eased toward -16 to keep the sockets
    level. Frame 19, where the right leg goes from 38 to 47 with the ride-up still at 0.13, carries them about 0.29
    forward. The hip place relative to the root (the root coasting about 0.13 a frame) is then about +0.08 on 18, +0.24
    on 19, +0.14 on 20 and 0 on 21.
  - **Curve:** the drop's keys are `AUTO_CLAMPED` with a steep incoming handle at 19 (the drop arrives with speed) and a
    long flat outgoing handle at 21 (the weight settling). The ride-up and bank channels are keyed on 19, 20 and 21 and
    hold through the hold.
  - **(Question 4's shallower option.)** The ride-up stays at 0.13, the legs tilt about 55 (right) and 52 (left) with the
    bank -18: hips about 1.50, torso about 2.45, everything else the same.
- **Frames 21-26, the hold (still, not dead).** Hip place creeps 0.05 forward in the world over the 5 frames while the
  root coasts about 0.3 under it (the hip place relative to the root goes from about 0 to about -0.3). Torso 2.26,
  2.25, 2.25, 2.26. The chest eases from 22 to 19 forward (a release of the overshoot), the turn from 60 to 58, the bank
  from -20 to -18. The head comes up last, 6 degrees over the 5 frames, onto the travel. The lead hand settles from its
  swing to about 1.0 up, 1.8 ahead of the hips; the rear hand from its overshoot (2.1 out, 3.0 up) toward the stance's.
  Nothing else moves; no `LIFE` drift is added (your 2026-12-11 word: holds are held still).
- **Frames 26-36, the long step, with a real lift (your 2026-12-03 corrections: "to take a step you need to go UP and
  forward", and "MOVE the entire leg forward ... and BEND the leg backwards").** The right foot's toe edge stays planted
  and pushes, its leg slanted far back. The left foot lifts (last planted frame 26) and goes **up first**; at the same
  time the **chest squares toward the step**: turn 58 on 26, 40 on 30, **32** on 33, back to 38 on 36, 48 on 40 and the
  stance's 54 on 43 (a real step turns the hips toward it; on a chest turned 32 the Knee box's slide is 0.85 forward).
  The left leg's top slides **forward** in the box, 0 on 26, 0.35 on 28, **0.6** on 30-31, 0.4 on 34, 0 on 36. By frame
  30 its sole is about 0.6 up and the leg is bent back about 45 degrees, its top leading about **0.8-0.9 ahead of the
  chest's centre** in the world (the most this body can give, 2.4; v4 promised 1.3, which a side-on chest without the
  slide cannot reach); it comes through in front and lands on `END_Foot.L` on frame 36 (`land`, flat), about 2.2 studs
  from where it left, with a slight bend (about 14 degrees, its top still ahead of its sole). The foot's path is one arc
  in the world, speeding up once and slowing once, over 10 frames; the lift lasts 7 of them (frames 27-33 above 0.2), so
  it is seen. The ride-up lets go from 0.40 to the stance's own and the bank from -18 to 0 over 26-36, and the torso
  rises 2.26 to about 2.8, the chest from 19 forward to 6. A 2.2-stud step from this crouch is near the R6 leg's reach
  (50 degrees behind to about 25 ahead, plus the slide); the readout's reach gap must stay under 0.05 on the landing
  frame.
- **Frames 36-43, the short second step.** The right leg rolls up toward vertical over its toe edge (35-36) and, as the
  left lands, lifts (last planted 36): its top slides forward 0.3 at mid-step (39) and leads, the sole about 0.4 up at
  frame 39, the foot behind its top all the way, and it lands on `END_Foot.R` on frame 43, about 1.5 studs on, as the
  chest turns back to 54. Torso 2.93 on 42 (0.01 over the stance, the height overshoot). Chest 3.5 back on 43
  (`EXTREME`, the settle past upright, about 18 % of the 22-forward overshoot, vault "Dash").
  - **(Question 3's option: the JKD slide.)** Instead of a lifted step, the right foot skims to `END_Foot.R` with its sole
    0.05-0.1 off the floor over the same frames, no slide in the box. Only if you pick this does the floor check's skim
    window apply (frames 36-43 forward); otherwise there is none and the right foot must lift.
- **Hips' world travel.** Forward or zero on every frame from 17 to 43, never backward; the readout prints it.
- **Frames 43-54, the settle into the fade.** The chest returns from 3.5 back to the stance's 1 over frames 43-48, the
  rear hand reaches the stance's place by 47, the head settles its last 2 degrees by 49, and from 48 to 54 the body
  carries the stance's own breath curve (its first frames' torso rise, so the clip ends moving the way the stance loop
  begins). The clip is **54 frames**; the end fade (`SwingEndFade` 0.09 s, 5.4 frames) starts at about frame 48.6, after
  the root has stopped (29) and both feet are on their stance spots (43), so it blends into `TrkStance`. Nothing in
  frames 36-54 is still for 6 frames, so the dead-tail check runs on it like any other clip: no exemption.
- **Markers.** `strike` 3, `free` 20 (a key pressed during the hold or the rise is handed to the run by change 14,
  section 6.5).
- **M1 out of it.** At frame 25 (busy ends) the body is in the hold, torso 2.26, hands near the guard. An M1 pressed
  then fades in (2 frames) from a low guard. That is the "punch straight out of it"; it is checked in a preview
  (section 11, step 9) and in Studio.
- **The bombs.** The first goes off at frame 30, at the top of the left foot's lift.

### 4.9 Supporting chart: forward starting values at the key frames

The prose above is the plan. This only gathers its numbers (computed; the readout decides; every stop and frame-0-3 row
is stance-dependent). `Roll` is counted forward-positive (the key is its negative); chest pitch is `Roll` past the
nearest upright plus `Body`'s constant 1 back (section 4.0). Hips are the hip line's centre; on frames 0-3 the planted
left socket is given beside it, since that is what the rise check reads (2.4). Rows from 16 to P are per route (4.5);
rows after P are counted with P = 17 and move by (P - 17). Every `Roll` value and rate is in 5.10.

| Frame | Clip | `Roll` | Hip place fwd / up | Turn | Bank | Torso | Contact or plants | What reads |
|---|---|---|---|---|---|---|---|---|
| 0 | both | 0 | 0 / 1.93 (socket 1.93) | 54 | 0 | 2.93 | both planted | stance |
| 1 | both | 12 | 0.5 / 1.92 (socket 1.83) | 52 | 2 | 2.90 | right lifts (last planted 0); left on its toe edge | pitch, kick, arms out |
| 2 | both | 28 | 1.1 / 2.03 (socket 1.82) | 46 | 6 | 2.88 | left toe edge, leg 19 fwd, ride-up 0.27 | bombs leave the flung hand (1.8) |
| 3 | both | 44 | 1.55 / 2.09 (socket 1.79) | 40 | 12 | 2.70 | left toe edge, leg 31 fwd, ride-up 0.30; lifts after 3 | the load; root sets off |
| 4 | both | 61 | 1.6 / 1.15 | 33 | 24 | 1.43 | none | the push; front knee lets go |
| 5 | both | 78 | 1.3 / 1.15 | 24 | 36 | 1.10 | none | the spike and the split arms |
| 6 | both | 96 | 1.0 / 1.36 | 18 | 48 | 1.07 | left hand | hand touches |
| 7 | both | 114 | 0.85 / 1.42 | 12 | 58 | 1.05 | left shoulder | onto the shoulder |
| 9 | both | 150 | 0.55 / 2.01 | 12 | 58 | 1.47 | upper back | candle 1 (V up, or the split: question 2c) |
| 11 | both | 190 | 0.35 / 2.15 | 28 | 42 | 1.47 | mid-back | candle 3, upside down |
| 12 | both | 210 | 0.25 / 2.12 | 32 | 30 | 1.49 | lower back | candle 4 |
| 13 | both | 232 | 0.15 / 1.83 | 35 | 20 | 1.39 | lower back, right side | the topple |
| 14 | both | 255 | 0.05 / 1.27 | 38 | 12 | 1.14 | right hip | run arrives |
| 15 | both | 278 | 0 / 0.85 | 42 | 6 | 1.0 | seat, left hand slaps | seat |
| 16 | R1 | 297 | lag / 1.05 | 44 | 2 | 1.4 | right heel lands ahead; hand if in reach | branch; heel down |
| 17 | R1 | 309 | lag / 1.40 | 46 | 0 | 1.95 | right heel | rolling up over the foot |
| 18 | R1 | 317 | lag / 1.70 | 48 | 0 | 2.4 | right foot flat | over the foot |
| 19 = P | R1 | 339 | 0 / 1.86 | 50 | 0 | 2.80 | right toe edge, leg 4 fwd | up onto the foot |
| 16 | R3 | 300 | 0 / 0.9 | 47 | 2 | 1.4 | seat, hand; right leg through the floor | branch |
| 17 = P | R3 | 323 | 0 / 1.84 | 47 | 0 | 2.64 | right foot plants | up onto the foot |
| P+2 (19) | run | 358 | / 1.70 | 40 | 0 | 2.70 | right drives off (last planted) | drive |
| P+5 (22) | run | 386 | / 1.91 | 25 | 0 | 2.82 | none (flight) | top of the first flight |
| P+6 (23) | run | 388 | / 1.90 | 20 | 0 | 2.78 | left lands | running |
| P+10 (27) | run | 392 | | 14 | 0 | 2.66 | left leaves | running; arms easing into the Sprint pose |
| P+13 (30) | run | 395 | | 7 + swing | 0 | 2.75 | none (flight) | Sprint arm pose reached |
| P+16 (33) | run | 396 | | 1 + swing | 0 | 2.8 | right lands | chest swing in |
| P+19 (36) | run | 397 | | swing | 0 | 2.85 | none (flight) | lean 37; the Sprint carries it |
| P+21 (38) | run | 397 | | swing | 0 | 2.85 | none (flight) | end |
| P+1 (18) | stop | 346 | +0.08 / 1.75 | 50 | 0 | 2.72 | right planted | chest up over the foot |
| P+2 (19) | stop | 366 | +0.24 / 1.60 | 54 | -8 | 2.60 | right toe edge (pinned since P) | the rear leg drops |
| P+3 (20) | stop | 376 | +0.14 / 1.43 | 58 | -15 | 2.40 | left lands on its toe edge | foot slap |
| P+4 (21) | stop | 383 | 0 / 1.29 | 60 | -20 | 2.26 | both toe edges | bottom of the drop |
| P+9 (26) | stop | 380 | -0.3 / 1.30 | 58 | -18 | 2.26 | both (left's last) | end of the hold |
| P+13 (30) | stop | 375 | about -0.2 / about 1.53 | 40 | -10 | 2.5 | right toe edge; left 0.6 up, slide 0.6 | top of the lift; first bomb |
| P+16 (33) | stop | 371 | about -0.1 / about 1.7 | 32 | -5 | 2.7 | right toe edge | chest squared to the step |
| P+19 (36) | stop | 367 | about -0.05 / about 1.81 | 38 | 0 | 2.8 | left lands on END | long step lands |
| P+26 (43) | stop | 357.5 | 0 / about 1.93 | 54 | 0 | 2.93 | right lands on END | second step; settle past upright |
| P+37 (54) | stop | 360 | 0 / 1.93 | 54 | 0 | 2.93 | planted | stance (`Roll` -360, `Body` X 1 back) |

"Lag" in R1 is the body's place behind the root (up to about -1.8) or, on a lengthened coast, about 0; the blocking test
films both (4.5). The bombs stay at 30, 39 and 48 whatever P is.
Markers: `strike` 3, `free` 20 on both. Timeline markers from `q_track`: `go` 3, `arrive` 14, `dodge_open` 5.1,
`dodge_close` 14.1, `branch` 16, `busy_end` 25.2, `stopped` 29, `bang1` 30, `bang2` 39, `bang3` 48, plus the `END_Foot`
floor markers (no key), the key-held contact spots, and the late-key and A/D-turn paths (sections 6.3 and 6.5).

---

## 5. `TrkTBack` and `TrkTBackRun`, the backward roll, beat by beat

**How it differs from the forward clip in its very first frame** (research 4.3, 7.7). The hips go first, not the head.
The outline gets shorter and rounder, not longer and flatter. The legs and arms are thrown **against** the travel
(forward, toward the enemy, as a counterweight). The legs-up moment comes sooner. The fastest turn comes over the top.
It lands in a deep two-foot crouch, still facing the way it started. The rig is as in 4.0, with `Roll` X now running positive to +360
(the sign to be confirmed by the proofs) and counted backward-positive in every number below, `Body` X held at the
stance's 1 back, the feet riding `Roll` (follow 1) from frame 2 to 13 (the right foot's toe edge plants on 14).

**Which shoulder.** Over the **right** (rear) shoulder. The right side is already behind in the stance, and the left side
stays leading, so he lands straight back into the stance (research 7.4, mine for the Trickster; confirmed on the first
render). In the back roll the bank is therefore the other way (right shoulder down while the body lies on its back), and
section 2.4's head clearance applies to the right shoulder.

### 5.1 Beat A, the drop, the kick and the bombs (frames 0-3)

- **Hips and chest (computed).**
  - Frame 1: the front (left) foot leaves the floor at once (last planted frame 0) and kicks up toward the enemy; the
    rear (right) foot stays planted. The hips drop 0.12 by tilting over the rear leg: the hip place moves 0.25 **toward
    the enemy** over the rear foot (the rear leg's tilt from 13 to about 22 degrees, its top staying ahead of its sole, so
    the knee rule holds) while the chest goes back 8 (`Roll` 8), turn 51, bank -2. Torso about 2.75. From the front this
    is a check: the hips come a hair toward the enemy as the front foot kicks, the instant before the yank. v2's "hips
    straight down 0.35 over planted feet" was not possible on rigid legs (it put the front hip behind its foot).
  - Frame 2: the rear foot lifts (last planted frame 1). Hip place 0.25 behind the root, 1.45 up; `Roll` 22; turn 48;
    bank -4. Torso about 2.4. Both legs are now thrown up toward the enemy (below).
  - Frame 3 (`EXTREME`, the sit): hip place 0.35 behind, 0.9 up; `Roll` 36; turn 45; bank -6. Torso about 1.6.
  - The hips fall about 1.0 in 3 frames, faster than gravity alone: the legs thrown up pull them down, and the root yanks
    from frame 4. This is the drop of the back roll; it is not compared against other clips.
  - **Curve:** no ease out of the stance; the drop's speed peaks on frames 2-3 and is still falling at frame 3 (`AUTO`).
- **Legs (follow 1 from frame 2).** Frame 1: the left leg flexed 60 toward the chest, so with the chest back 8 it points
  68 degrees from vertical toward the enemy and its sole is about 1.1 up: not a standing foot. Frame 2: left flex 62, out
  15; right flex 62, out 10 (each about 85 degrees from vertical with the chest back 22, the soles 1.2-1.4 up): the V
  toward the enemy, the left higher. Frame 3: both at flex 65 (the cap), the soles about 1.0-1.5 up. With every sole off
  the floor or the rear foot behind its top, no frame here fails the knee rule.
- **Arms.** Both are thrown forward and **apart**, the chest's sit-back throwing them, and as in the forward clip the
  outline from behind widens on each of frames 1, 2 and 3 while it drops (the hips fall about a stud, so the width is
  what keeps the press readable from behind; research 3.6).
  - **Right (rear) hand: the fling and the bombs.** From the stance's 1.79 right it is flung **outward and down** by the
    right hip and opens (the roll spread over frames 1-3 at about 13 a frame): frame 1 about 1.95 right, 2.6 up; frame 2,
    the release at 1.8, about 2.05 right of the root and 1.7 up (the hips are already dropping), at the root's place fore
    and aft. Never in toward the hip. Then on frame 3 it swings forward and up as the counterweight, still wide: about
    1.9 right, 3.0 up, 1.8 ahead.
  - **Left (lead) hand:** goes forward toward the enemy and **out to the left** from frame 1 (about 1.2 left, 2.0 up,
    1.5 ahead on frame 1; about 1.5 left, 1.6 up, 1.9 ahead on frame 2), the arm leading the right by one frame, so from
    behind it shows past the torso's left edge.
  - **Blocking check (as 4.1):** the outline from `GameCam` wider than the stance's by at least 0.2, 0.45 and 0.55 on
    frames 1, 2 and 3 and never narrower than the frame before; both hands visible either side of the torso on frames
    1-3; the right hand at least 1.95 right of the root on frames 1-2. Change 12's hand-drawn bombs read the release
    from this clip's own bake too (the two clips' release hands differ in height).
- **Head.** It stays on the enemy on frame 1 (the eyes never leave it). Chin 10 on frame 2, 25 on frame 3, the neck
  turning 15 to the left on frame 3 to prepare the roll over the right shoulder.

### 5.2 Beat B, seat and back (frames 3-6)

- **Hips and chest, contact every frame (computed).**
  - Frame 4 (`KEYFRAME`, the seat): `Roll` 55, turn 42, bank -6, hip place 0.4 behind. The torso's bottom-back corner on
    the floor (0 to 0.03). Torso about 1.4: with the chest turned 42 the box rests on its corner higher than a square-on
    chest would (0.98, which v2's correction assumed); the readout decides.
  - Frame 5 (lower back): `Roll` 78, turn 40, bank -8. Torso about 1.2.
  - Frame 6 (`KEYFRAME`, the back): `Roll` 100, turn 38, bank -10, hip place 0.5 behind. Torso 1.24.
  - **Curve:** 19, 23, 22 degrees a frame. The root is yanking the body backward at 125-107 studs a second, so the seat
    and back skid along the floor; from behind they are hidden under the body.
- **Head.** Chin tucked 45-50 from frame 4: in a back roll up to about 120 degrees the tuck is what lifts the R6 head off
  the floor (computed lowest point 1.3 on frame 4, 0.3 on frame 6). Neck turn about 10-20 left.
- **Legs.** Folded at the cap (flex about 60-65) over the hips, the soles going up and over toward the camera, the left
  leading.
- **Arms.** They sweep from the forward V up past the ears: about 80 degrees raised on frame 4, 150 on frame 5, 170 on
  frame 6, the hands passing beside the head toward the floor, the right a little ahead of the left.

### 5.3 Beat C, the candle toward the camera, the slap and the shove (frames 6-11)

- **Hips and chest, contact every frame (computed).**
  - Frame 7 (candle 1, upper back): `Roll` 122, turn 35, bank -20. Torso 1.32.
  - Frame 8 (candle 2, upper back toward the right shoulder blade): `Roll` 145, turn 30, bank -40. Torso 1.52.
  - Frame 9 (candle 3, `KEYFRAME`, **the slap**): `Roll` 169, turn 28, bank -48. Torso 1.52. Both hands' lowest corners
    on the floor beside the head (0 to 0.03) for this one frame, palms down; the body's weight is on the shoulders and
    the hands.
  - Frame 10 (candle 4, `EXTREME`, **the shove**): `Roll` 194, turn 30, bank -40. The arms extend: the hands are already
    0.1-0.15 off the floor and pushing away, and the hips pop 0.2 higher than the roll alone would put them, the right
    shoulder now the contact. Torso about 1.5.
  - Frame 11: the hands are off and swinging forward; `Roll` 218, bank -20, the right shoulder blade on the floor.
  - **Curve:** 22 (into 7), 23, 24, **25** (the shove, into 10), 24 a frame: the push is the one frame that reaches the
    reference's 25, and only for that frame (v4's values, 170 and 196, made it 25 and 26 on two frames: over the
    ceiling, fixed). Every value and rate is in 5.10.
- **Why a slap and a shove, not posted hands.** v2 posted the hands for 4 frames while the body slid 5-6 studs over them,
  which breaks the one-frame-touch rule and reads as no push at all, and the enemy's front view (which sells the back
  roll) would have seen the hands skate. Here the hands are on the floor for one frame (9) and leave on the next, so in
  the world they never skate; the push is read from the arms extending and the hips' path rising over the shoulder.
  From the side, the hands slap down by the ears, the arms straighten and the hips go up and over. From the front (the
  enemy), the soles come toward them in a V, the hands slap beside the head, and the body is thrown over the right
  shoulder.
- **Legs: the V toward the camera, 4 readable frames (7-10).** Soles about 3.4-4.4 up, nearest the camera and widest
  apart on frames 8-9, the left straighter, the right bent; they hang while the torso turns under them, then fold to come
  over on frame 11. Measured check: soles at least 3.0 up and the V's apparent spread from `GameCam` at least 30 degrees
  on frames 7-10; leg-torso depth at or under 0.2.
- **Head: clear of the floor (computed starting values, readout targets).** Frame 7: neck turn 20 left, chin 50, tilt 30
  (lowest point at least 0.05). Frame 8: turn 30, chin 50, tilt 20 away from the floor (0.05). Frame 9: turn 60, chin 50,
  tilt 30 (0.05; the bank of -48 is what makes room). Frame 10: turn 20, chin 10, tilt 40 (0.15). The head **holds** its
  tuck while the body turns; it changes only at these keys, no added drift.

### 5.4 Beat D, over the right shoulder (frames 11-14)

- **Hips and chest.** `Roll` 218 on 11, 242 on 12, 265 on 13, 287 on 14 (the run arrives; the chest is tipped 72 forward
  over the legs, coming up). Torso about 1.4, 1.28, 1.25, then about 1.1 on 14 (lower than v4's 1.39: with the chest
  turned 45 and pitched 72 forward, the planted right socket sits about 0.29 above the hips' centre, 2.4). The bank
  eases from -20 to -6. Contact: right shoulder blade (11), right shoulder (12), right upper arm (13), then the right
  foot's toe edge (14).
- **Curve:** 24, 24, 23, 22 a frame (research 7.7, the toolbox Backroll's 25 a frame at frames 18-22, kept inside it).
- **Legs.** They come over behind the head toward the travel and down: the right leg swinging down toward the floor
  behind first, the left one frame later. On frame 14 (`KEYFRAME`) the **right foot lands on its toe edge**: the right
  leg slanted about 68 degrees, its top toward the enemy and its foot far behind the hips (away from the enemy), `land`
  then `ground`, so the toe edge is on the floor and the lowest corner 0 to 0.03 (v4's `land` with the pin flat would
  have put the toe corner about 0.46 under the floor, and it called the contact a shin, which an R6 leg cannot lay on
  the floor at 68: its front face rises from the toe edge at 22 degrees, 2.4 "Words"). From here it is a plant: the
  root moves about 0.16 a frame, slow enough to hold. The left leg
  is forward under the chest, folded, its foot behind its own top and 0.3-0.5 off the floor.
- **Arms.** They swing from overhead down to the front of the body, the right leading (it will slap the floor by the
  right foot on 18).
- **Head.** It untucks on frame 13 and starts to turn back toward the enemy on 14.

### 5.5 Beat E, rocking up over the planted foot, and the shared last frames (frames 14-16)

**What it must do.** Get the body up off the floor with the planted right foot under it on every frame, using the
backward speed the body still has, so the rise has a visible cause and no part is in the air with nothing under it.

- **The rock-up (computed, with the hip line's tilt).** The body keeps travelling back (away from the enemy) over the
  planted right foot, so the leg's top moves back over its toe edge and the leg comes up from 68 degrees toward upright,
  which by the R6 leg's height (2 cos t + 0.5 sin t, less the 0.13 ride-up) lifts the right socket: 1.08, 1.30, 1.47,
  1.61 on 14-17. The hips' centre sits below that socket by the tilt (0.5 x sin(turn) x sin(pitch), less the bank's
  share: about 0.29, 0.29, 0.24, 0.13), which falls as the chest comes up, so the centre rises a little faster than
  the socket:
  - Frame 14: leg 68, right socket 1.08, hips' centre about **0.79**, chest 72 forward (`Roll` 287), torso about **1.10**.
    Hip place about -0.05 (behind the root).
  - Frame 15: leg 60, socket 1.30, hips about **1.01**, chest 55 forward (`Roll` 304), torso about **1.58**. The right
    foot's toe edge is the only contact; the right hand reaches for the floor beside it. Hip place about -0.01.
  - Frame 16 (`KEYFRAME`, the branch frame): leg 53, socket 1.47, hips about **1.23**, chest 38 forward (`Roll` 321),
    turn 52, torso about **2.02**. The left leg swings under with a short tuck (ride-up 0.25, as 4.7), its foot behind
    its top and 0.1-0.3 off the floor. The head **leads** from here: neck turned back to the enemy, the eyes up. Hip
    place about +0.03.
  - The hips' centre rises 0.22, 0.22 a frame (and 0.25 on 17), carried by the planted leg coming up, the way a body
    rocks over a pivot; the rise check reads the planted right socket (0.22, 0.17, 0.14), which slows as the leg comes up. In the world they move **back** about 0.12-0.13 a frame (the leg's top passing back over its
    sole) while the root goes back about 0.16, so the hip place creeps toward the enemy relative to the root but the hips
    never move toward the enemy in the world.
- Frames 0-16 are identical in `TrkTBack` and `TrkTBackRun` (`q_bake` builds the companion from the main's 0-16). The
  shared frames are keyed on the mean of the two root paths, and the right toe edge's world spot is within 0.05 of either.

### 5.6 The branch at frame 16, backward

The same rule as 4.6, with the speed measured along the backward travel. Below 10 (no key: coasting) `TrkTBack` plays
on. At 10 or more (S, or any key whose push keeps the body going back fast) `TrkTBackRun` takes over at frame 16. A W
pressed after the roll slows the backward speed at once, so it gives the stop, which is right; a key pressed later is
handed to the run by change 14 (section 6.5) once the stop's legs allow it.

### 5.7 `TrkTBack`, the low arrival, hold and rise (frames 16-50, no key)

**What it must do.** Finish the rock-up over the right foot, catch it with the right hand, plant the left foot, sink
**down** into a deep two-foot crouch on the toe edges (never toward the enemy), hold it facing the enemy, and rise into
the stance. v3 sank
by tilting both legs further over planted feet, which moves the hips toward the enemy, against the body's backward
momentum and against v3's own check; v4 sinks by the ride-up alone, with the legs' tilt held, so the hips go down over
the plants and, if anything, a little further back with the momentum (the ride-up runs along a chest tipped toward the
enemy, so it draws the hips away from him), never toward the enemy.

- **Frame 17 (`EXTREME`, the highest).** The rock-up's last frame: the right leg about 47.5 degrees on its toe edge,
  right socket 1.61, hips' centre about **1.47**, chest 18 forward (`Roll` 341, 20 a frame), torso about **2.42**. Hip place about +0.06.
  The head is up and level on the enemy while the chest is still 18 forward: the neck extended about 18 degrees, inside
  the stance's head range plus 25. He looks for the threat before he is up. This is the highest the hips get in the
  clip: the rock has used up the backward speed.
- **Frames 18-20, the sink, down and a hair back (the hips about 0.15 lower in 3 frames, the torso 0.15).** As in the
  forward stop (4.8), the two legs end almost equally tilted and the body drops a little onto its rear (right) side, a
  bank ramping to about -18, so the two sockets sit level over the two toe edges.
  - Frame 18 (`KEYFRAME`, the hand slap): the right hand slaps the floor beside the right foot (its lowest corner on the
    floor for this one frame) and catches the rock: the right leg's tilt stops at 47.5 and holds from here. The ride-up
    starts to deepen (0.20). Bank -6. Hips about 1.42. Chest 20 forward (`Roll` 339). Torso about 2.36. The hand lifts
    0.05 on 19 and swings out toward the stance's rear-hand place.
  - Frame 19 (`KEYFRAME`, the foot plant, the impact): the left foot plants (`land`, then `ground`, toe edge on the
    floor), behind its own top, the leg about 47 degrees. Ride-up 0.30. Bank -12. Hips about 1.37. Chest 21 forward.
    Torso about 2.31.
  - Frame 20 (`EXTREME`, the bottom): ride-up **0.40**, the legs' tilts unchanged (both about 47). Bank **-18**. Hips about
    **1.32**. Chest **22 forward** (`Roll` 337), turn 58. Torso about **2.27**. A deep two-foot crouch on the toe edges,
    the rear leg slanted far back; nothing else on the floor.
  - **Where the hips go in the world on 18-20 (computed).** The soles are pinned and the legs' tilts held, so the leg
    tops do not move; the ride-up slides them up into a torso tipped 18 to 22 degrees toward the enemy, which lowers the
    hips about 0.25 and draws them about 0.11 **back** (away from the enemy, with the momentum) over the three frames:
    about 0.03-0.04 a frame. The readout prints it; the pass is 0 to 0.06 a frame backward, never toward the enemy. The
    root coasts back about 0.13 a frame under them, so the hip place relative to the root goes +0.06, +0.15, +0.25,
    +0.34 on 17-20.
  - **(Question 4's shallower option.)** The ride-up stays at 0.13: the sink is then only the chest's pitch and the bank,
    hips about 1.47, torso about 2.40.
- **Frames 20-25, the hold.** The hips hold their world place (zero travel) while the root coasts back about 0.37 under
  them (hip place +0.34 to about +0.71). The chest eases from 22 to 19 forward, the head is already up (it led), the
  lead hand settles into the low guard (about 1.1 up, 1.9 ahead of the hips), the rear hand toward its stance place.
- **Frames 25-39, the rise.** The stance's last frame has the hips over the root, the left foot about 0.85 toward the
  enemy and the right about 0.8 away (today's stance). From the crouch the hips are about 0.7 ahead of the root and both
  feet behind them, so the rise moves the hips **back** over the planted right foot (backward in the world, with the
  momentum) while the left foot steps toward the enemy past them:
  - **The left foot's step (25-33), with a real lift and the leg's top moved forward (your 2026-12-03 method, 2.4).** It
    lifts (last planted 25), goes up first (sole about 0.45 up by frame 28, the leg bent back about 45 degrees, its top
    slid forward 0.5 in the Knee box and leading, while the chest squares from 57 toward about 35 on 29 and back to 54
    by 36, so the slide goes mostly toward the enemy), comes through and lands on `END_Foot.L` on 33,
    about 1.0 studs toward the enemy, with a slight bend. The lift is above 0.2 for 5 frames (27-31). Shorter than the
    forward step because the step is shorter; the readout's reach gap under 0.05 on 33.
  - **The right foot (33-39).** It rolls up toward vertical over its toe edge (31-33) and, as the left lands, lifts (last
    planted 33), the sole about 0.25 up, and lands on `END_Foot.R` on 39, about 0.3 from where it was (its direction is
    whatever the new stance's rear-foot spot needs; with today's stance it is a small reset back).
  - The ride-up lets go from 0.40 to the stance's own and the bank from -18 to 0 over 25-33. Torso 2.27, 2.8 on 33, 2.94
    on 38 (the overshoot, 0.01 over the stance's 2.93).
    The chest goes from 19 forward to 3.5 back on 39 (`Roll` 362.5, `EXTREME`, the settle past upright), then returns.
    The arms settle into the stance's hands by 39 (the lead hand first, the rear one frame later). The head holds on the
    enemy throughout, settling its last 2 degrees by 41.
  - The hips travel back about 0.8 in the world over 25-39 while the root goes back about 0.1, so the hip place comes
    from about +0.72 to 0.
  - **(Question 3's option: the slide.)** The right foot's 0.3 skims instead of lifting (sole 0.05-0.1 up, frames
    33-39); the skim window applies only if you pick it.
- **The check.** The readout's hips' world travel must be backward or zero on every frame from 14 to 39.
- **Frames 39-50, the settle into the fade.** As 4.8: the chest returns from 3.5 back to 1 over 39-44, the body carries
  the stance's breath curve from 44 to 50. **50 frames**, ending on the stance with `Roll` at +360 and `Body` X at the
  stance's 1 back; the end fade starts at about 44.6. No dead-tail exemption.
- **Markers.** `strike` 3, `free` 20.

### 5.8 `TrkTBackRun`, backpedalling out (frames 16-38, S or another key held)

**What it must do.** Bring him up off the rock onto his feet backpedalling, facing the enemy with his guard up, in real
strides with short flights, every contact pinned on the key-held backward root path, and **no foot ever in front of its
leg's top** (toward the enemy). v4 said every foot "lands behind its leg's top along the facing (which is the travel
side, so the knee rule is natural here)". That was wrong: a backpedalling body moves back over its planted foot, so the
leg's top passes back over the foot and the foot ends up **in front** of it (toward the enemy) for the second half of
every contact, which is exactly what your rule forbids. v5 fixes it the way a real backpedal does on the balls of the
feet: each foot reaches back and lands well behind its leg's top, on its toe edge, the leg about 35-40 degrees, and
**lifts by the time the leg is vertical**, so the body is carried back over it and then off it before it can pass. The
contact is the first half of a running contact, not the whole of one.

**How long each contact lasts (computed).** A leg that lands at about 37 degrees and leaves at vertical has its top move
back over the foot by 2 sin 37, about **1.2 studs** (1.15 with the toe edge's roll). So each contact lasts as many frames
as the key-held root needs to move about 1.15 studs back: about 0.19 a frame at 16 rising to about 0.24 by 20, 0.29 by
28 and 0.35 by 34 (re-read from `q_track`'s key-held backward path in step 4; if the backward run-off speed differs
from the forward, the contacts are re-sized by this rule). So: about **5 frames**, then **4**, then **3**. Between
contacts both feet are off the floor for **2-3 frames**, the hips' bob being that flight and nothing else.

- **The contacts and flights (pins on the key-held backward path; `land`, `ground`, `lift` and the socket error under
  0.05 on every first and last planted frame):**
  - **Right (14-18).** Planted on its toe edge since 14 (5.4) and shared to 16; with the key held the body keeps going
    back over it: the leg 53 on 16, about 45 on 17, about 37 on 18, and it pushes off on 18 (last planted 18), its
    ride-up letting go from 0.13 to 0.05 as the push. It never reaches vertical, so it is never in front of its top.
  - **The left leg passes under (16-19).** It swings from folded under the chest back past the hips with the same short
    tuck as 4.7 (ride-up 0.25 on 16-18, the leg bent so the foot trails, lowest corner at least 0.05 up), its top not
    sliding, then reaches back.
  - **Flight (19-20).** Both feet off the floor, lowest corners at least 0.05 up; the left leg reaching back to about 38
    degrees behind its top (away from the enemy), the right swinging forward under the hips, its foot behind its own top.
  - **Left (21-25).** Lands on 21 on its toe edge (`land`, then `ground`), the leg about **38** degrees, the toe edge about
    1.2 behind its top; planted 5 frames while the root goes about 1.15; the leg passes 30, 22, 13 and is about **3**
    degrees on 25, its last planted frame, and it lifts (the foot about 0.1 behind its top, never ahead).
  - **Flight (26-27).** The right reaching back.
  - **Right (28-31).** Lands on 28 at about 37, planted 4 frames while the root goes about 1.15, about 4 on 31 (last
    planted), lifts.
  - **Flight (32-33).** The left reaching back.
  - **Left (34-36).** Lands on 34 at about 36, planted 3 frames while the root goes about 1.05, about 6 on 36 (last
    planted), lifts.
  - **Flight (37-38).** The right reaching back; the clip ends in flight.
  - The legs point straight along the travel (no toe turn, no sideways lean) from 21 on, and each landing is on the
    toe edge, the heel never down: a backpedal on the balls of the feet.
- **Hips and torso height.** The hips' centre rises from 1.23 on 16 to about 1.48 on 17 and about 1.70 on 18 while the
  right foot is down (the rock carried on by the key's push), rises to about 1.80 at the middle of the first flight
  (19-20), and then bobs about 0.15 a stride: lowest at each landing (about 1.75 on 21, 1.72 on 28, 1.74 on 34, the leg
  slanted and the leading or trailing socket's tilt added, 2.4), highest at the end of each contact and the start of
  the flight (about 1.90 on 25-26, 31-32, 36-37). In each flight the vertical speed falls every frame. Torso about 2.02
  on 16, 2.42 on 17, 2.66 on 18, then 2.70-2.88 in the strides, never above the stance's 2.93.
- **Hips and chest: pitch, turn and bank.** `Roll` 321 on 16 (chest 38 forward), **333** on 17 (12 a frame), **342** on
  18 (9), **347** on 19 (5; chest 12 forward), then held at 347 with a one-degree dip forward on each landing (348 on 21,
  28 and 34, back to 347 two frames later): the chest 11-13 forward, the guard over it. The turn eases from 52 on 16 to
  **45 by 21** and holds (a backpedal keeps the side-on fighting turn a little squarer, so both legs reach straight back).
  Bank 0 from 18. The hip place relative to the root is about +0.03 on 16 and stays within +/-0.15 of the root after
  that (the readout prints it).
- **Arms: the guard.** From 17 the lead (left) hand comes up from its swing into a high guard (about 1.4 up from the
  hips' centre, 1.6 ahead of them, toward the enemy) by 20, and the right hand from its catch-swing to the rear guard
  (about 1.6 up, 0.9 ahead) by 21. In the strides they move only a little, about 8 degrees at the shoulder against the
  legs (the lead hand back a touch when the left foot lands), so they read as a guard held while moving, not a pump.
- **Head.** On the enemy throughout (it led from 16), level by 18, holding while the body bobs: the neck absorbs the
  chest's one-degree landing dips.
- **The hand-off.** At `free` (20) and the run-off speed, the clip fades out over 12 frames while it keeps backpedalling.
  Whether the facing is released then (so he turns into the Sprint as the clip fades) or kept is question 6; the clip is
  the same either way.
  - **If the facing is released:** the turn happens under the fade, not inside the roll, so no yaw adds to the roll.
    Change 13 then matches the Sprint's legs and chest yaw to the clip's by the same phase table as `TrkT`, with the
    legs matched as mirror pairs (a backward reach read as the Sprint's forward swing seen from the turned body), and the
    arms blend from the guard to the Sprint's fists-forward pose across the fade.
  - **If it is kept:** the Sprint would run forward-facing legs under a backward-facing body, which no phase can match;
    change 13 is **not used** for this clip, and question 6 offers instead that the clip's own backpedal loops (frames
    21-34, one full stride pair) until the key is released or the root slows. That needs change 13's loop variant (9.1).
- **Markers.** `strike` 3, `free` 20, 38 frames; the contact frames (`land`/`lift` per foot, for the floor check and the
  footstep sounds); the phase table for change 13 when the facing is released; the loop span 21-34 for the other case.

### 5.9 Supporting chart: backward starting values at the key frames

`Roll` is counted backward-positive (the key is positive). The chest's pitch is `Roll` past the nearest upright plus
`Body`'s constant 1 back (section 4.0): in these clips a `Roll` short of 360 is a chest **forward** by (360 - `Roll` - 1),
and a `Roll` past 360 is a chest **back** by (`Roll` - 360 + 1). So the bottom of the crouch, chest 22 forward, is
`Roll` 337, and the settle, chest 3.5 back, is `Roll` 362.5. Hip place is relative to the root, positive toward the
enemy; "up" is the hips' centre (2.4); the world travel column is what the check reads. Every `Roll` value and rate is
in 5.10.

| Frame | Clip | `Roll` (back +) | Chest | Hip place / up | Hips' world travel | Turn | Bank | Torso | Contact or plants | What reads |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | both | 0 | 1 back | 0 / 1.93 | | 54 | 0 | 2.93 | both planted | stance |
| 1 | both | 8 | | +0.25 / 1.80 | +0.25 (the check) | 51 | -2 | 2.75 | left lifts (last planted 0) | front foot kicks, hips check |
| 2 | both | 22 | | -0.25 / 1.45 | back | 48 | -4 | 2.4 | right lifts (last planted 1) | bombs flung, V toward the enemy |
| 3 | both | 36 | | -0.35 / 0.9 | back | 45 | -6 | 1.6 | none | the sit; root sets off |
| 4 | both | 55 | | -0.4 / about 0.6 | back | 42 | -6 | 1.4 | seat | seat slap |
| 6 | both | 100 | | -0.5 / about 0.6 | back | 38 | -10 | 1.24 | back | on the back |
| 8 | both | 145 | | -0.45 / about 0.9 | back | 30 | -40 | 1.52 | upper back | candle 2 |
| 9 | both | 169 | | -0.35 / about 1.0 | back | 28 | -48 | 1.52 | shoulders and both hands | the slap |
| 10 | both | 194 | | -0.25 / about 1.2 | back | 30 | -40 | 1.5 | right shoulder | the shove (25 a frame), hips pop |
| 12 | both | 242 | | -0.15 / about 1.0 | back | 40 | -15 | 1.28 | right shoulder and arm | over the shoulder |
| 14 | both | 287 | 72 fwd | -0.05 / 0.79 | back | 45 | -6 | 1.10 | right toe edge lands | run arrives |
| 15 | both | 304 | 55 fwd | -0.01 / 1.01 | back 0.12 | 50 | -2 | 1.58 | right toe edge | rocking up |
| 16 | both | 321 | 38 fwd | +0.03 / 1.23 | back 0.12 | 52 | 0 | 2.02 | right toe edge | branch |
| 17 | stop | 341 | 18 fwd | +0.06 / 1.47 | back 0.12 | 54 | 0 | 2.42 | right toe edge | top of the rock; eyes on the enemy |
| 18 | stop | 339 | 20 fwd | +0.15 / 1.42 | back 0.04 | 56 | -6 | 2.36 | right toe edge, right hand | hand slap |
| 19 | stop | 338 | 21 fwd | +0.25 / 1.37 | back 0.04 | 57 | -12 | 2.31 | left lands on its toe edge | foot plant |
| 20 | stop | 337 | 22 fwd | +0.34 / 1.32 | back 0.03 | 58 | -18 | 2.27 | both toe edges | bottom of the sink |
| 25 | stop | 340 | 19 fwd | +0.71 / 1.33 | 0 (hold) | 57 | -18 | 2.28 | both (left's last) | end of the hold |
| 29 | stop | 347 | 12 fwd | +0.5 / | back | 35 | -8 | 2.55 | right toe edge; left up, slide 0.5 | top of the step |
| 33 | stop | 354 | 5 fwd | +0.3 / | back | 50 | 0 | 2.8 | left lands on END | step toward the enemy |
| 39 | stop | 362.5 | 3.5 back | 0 / | back | 54 | 0 | 2.93 | right lands on END | second step; settle past upright |
| 50 | stop | 360 | 1 back | 0 / 1.93 | 0 | 54 | 0 | 2.93 | planted | stance (`Roll` +360) |
| 17 | backrun | 333 | 26 fwd | +0.05 / 1.48 | back | 50 | 0 | 2.42 | right toe edge (leg 45) | rising |
| 18 | backrun | 342 | 17 fwd | 0 / 1.70 | back | 48 | 0 | 2.66 | right pushes off (last planted) | up onto the feet |
| 20 | backrun | 347 | 12 fwd | / 1.80 | back | 46 | 0 | 2.78 | none (flight) | guard up |
| 21 | backrun | 348 | 13 fwd | / 1.75 | back | 45 | 0 | 2.72 | left lands, leg 38 | backpedal |
| 25 | backrun | 347 | 12 fwd | / 1.90 | back | 45 | 0 | 2.88 | left last planted, leg 3 | lifts before vertical |
| 28 | backrun | 348 | 13 fwd | / 1.72 | back | 45 | 0 | 2.70 | right lands, leg 37 | backpedal |
| 31 | backrun | 347 | 12 fwd | / 1.90 | back | 45 | 0 | 2.88 | right last planted, leg 4 | |
| 34 | backrun | 348 | 13 fwd | / 1.74 | back | 45 | 0 | 2.71 | left lands, leg 36 | |
| 36 | backrun | 347 | 12 fwd | / 1.90 | back | 45 | 0 | 2.88 | left last planted, leg 6 | |
| 38 | backrun | 347 | 12 fwd | / 1.85 | back | 45 | 0 | 2.83 | none (flight) | end |

(Frames 4-12's hip heights are the hips' centre over a body lying on the floor, rough; the readout decides. Frame 1's
+0.25 toward the enemy is the deliberate check before the yank, in the startup; the "never toward the enemy" check runs
from frame 14.)
### 5.10 The `Roll` curve, every planned value and its rate, all four clips

v4 had its `Roll` ceiling (no frame more than 25 degrees from the one before) in the prose, and values in the beat
sections that broke it: forward 300 to 324 to 352 on 16-18 (24 and 28), backward 145 to 170 to 196 (25 and 26), and
prose rates that did not match the values (forward 4.1 said 12, 16, 17 and 4.2 "a steady 18" where the values gave 12,
16, 17, 15, 18; backward 5.3 said 22, 23, 25, 23, 24 where the values gave 23, 25, 26, 24, 24). This table is now the one place the values live; every beat
section quotes it, and the readout prints the baked rate on every frame against it (section 12). Values are
forward-positive for the forward clips and backward-positive for the backward clips; the rate is the change from the
frame before. Frames with no row are interpolated by the curve (`AUTO_CLAMPED` unless the beat says otherwise), and
the bake's rate between any two neighbouring frames must not exceed the larger of the two rates either side by more than
2.

**Forward, shared (`TrkT` and `TrkTStop`), frames 0-15.**

| Frame | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Roll` | 0 | 12 | 28 | 44 | 61 | 78 | 96 | 114 | 132 | 150 | 170 | 190 | 210 | 232 | 255 | 278 |
| Rate | | 12 | 16 | 16 | 17 | 17 | 18 | 18 | 18 | 18 | 20 | 20 | 20 | 22 | 23 | 23 |

**Forward, the get-up (frames 16 to P), per route (4.5).**

| Route | 16 | 17 | 18 | 19 |
|---|---|---|---|---|
| R1 (P = 19) | 297 (19) | 309 (12) | 317 (8) | 339 (22) = P |
| R2 (P = 20) | 287 (9) | 293 (6) | 312 (19) | 330 (18); 20: 345 (15) = P |
| R3 (P = 17) | 300 (22) | 323 (23) = P | | |

**Forward, after P (counted with P = 17; every frame moves by P - 17).** The first rate after P depends on the route's P
value (given for R3's 323; for R1's 339 it is 3 into the run-out and 7 into the stop).

| Frame | 18 | 19 | 20 | 21 | 22 | 23 | 26 | 30 | 33 | 36 | 38 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `TrkT` `Roll` | 342 | 358 | 370 | 380 | 386 | 388 | 391 | 395 | 396 | 397 | 397 |
| Rate | 19 | 16 | 12 | 10 | 6 | 2 | 1 | 1 | under 1 | under 1 | 0 |

| Frame | 18 | 19 | 20 | 21 | 26 | 30 | 33 | 36 | 43 | 54 |
|---|---|---|---|---|---|---|---|---|---|---|
| `TrkTStop` `Roll` | 346 | 366 | 376 | 383 | 380 | 375 | 371 | 367 | 357.5 | 360 |
| Rate | 23 | 20 | 10 | 7 | -0.6 | -1.25 | -1.3 | -1.3 | -1.4 | +0.2 |

**Backward, shared (`TrkTBack` and `TrkTBackRun`), frames 0-16.**

| Frame | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `Roll` | 0 | 8 | 22 | 36 | 55 | 78 | 100 | 122 | 145 | 169 | 194 | 218 | 242 | 265 | 287 | 304 | 321 |
| Rate | | 8 | 14 | 14 | 19 | 23 | 22 | 22 | 23 | 24 | **25** | 24 | 24 | 23 | 22 | 17 | 17 |

**Backward, after the branch.**

| Frame | 17 | 18 | 19 | 20 | 25 | 29 | 33 | 39 | 50 |
|---|---|---|---|---|---|---|---|---|---|
| `TrkTBack` `Roll` | 341 | 339 | 338 | 337 | 340 | 347 | 354 | 362.5 | 360 |
| Rate | 20 | -2 | -1 | -1 | +0.6 | +1.75 | +1.75 | +1.4 | -0.2 |

| Frame | 17 | 18 | 19 | 21 | 23 | 28 | 30 | 34 | 36 | 38 |
|---|---|---|---|---|---|---|---|---|---|---|
| `TrkTBackRun` `Roll` | 333 | 342 | 347 | 348 | 347 | 348 | 347 | 348 | 347 | 347 |
| Rate | 12 | 9 | 5 | under 1 | under 1 | under 1 | under 1 | under 1 | under 1 | 0 |

The highest rate anywhere is 25, on backward frame 10 only (the shove); every forward rate, in every route, is 23 or
under.

---

## 6. Every case the code allows, and what shows in each

### 6.1 The fade-in from whatever was playing (frames 0-2)

- **From standing:** `TrkStance` (as the game shows it, section 2.3) blends into frame 0, which is that stance, so nothing
  pops.
- **From a run:** the Sprint pose (lean 36-40, both fists forward) blends over 2 frames into frames 0-2 (measured, facts
  3.5). For the forward roll that reads as the run pitching straight into the dive. For the backward roll a run is a key
  held, so the backward clip would only be chosen for S (6.2); the blend then goes from a forward lean to a sit-back in 2
  frames, which reads as a sharp check-and-drop.
- The Blender preview renders both blends at three Sprint phases (section 11, step 9).

### 6.2 The direction, and which clip (needs code; section 9.1)

Today the direction is read at frame 3 while the clip starts at frame 0 (facts 2.4), so a key pressed during frames 0-2
could start one clip and run the other way. **The direction must be read once at the press and kept for the run**, and
the clip chosen there. My proposal (question 1) uses the angle between the roll's direction and the way the body faces
at the press: more than 120 degrees (no key, which is straight back; S with the camera behind; S with A or D) gives the
backward clip, the body kept facing exactly opposite the run; otherwise (W, A, D, the W diagonals) the forward clip.

### 6.3 Steering and turning: the facing turns inside the startup, pivoting on the planted foot (needs code; change 1)

The Roll has no `SteerDegrees`, so it cannot be steered once it sets off. With A or D held the forward roll goes 90
degrees from the facing. Today AlignOrientation yaws the root toward the run after the set-off, during the dive, under a
360 roll. The vault Spin note is plain: "The game must not rotate the HumanoidRootPart during the clip ... the two
rotations add and the character over-spins." v2 accepted that as "a turning dive"; this plan designs it out.

- **The turn (change 1).** Because the direction is now read at the press, the client turns the root's facing to the
  roll's direction **during frames 0-3**, before the set-off, by stepping the AlignOrientation target over the 3 frames
  (about 45 %, 80 % and 100 % of the turn on frames 1, 2 and 3) with the alignment made rigid for those frames
  (`RigidityEnabled`), then restored. From frame 3 the root's yaw rate is 0 for the whole run.
- **The pivot: why a plain turn would skate, and what is done instead (computed).** On frames 0-3 the clip keeps the
  left sole fixed in the root's space (the root does not move before frame 3 with W, so fixed in the root's space is
  fixed in the world). If the root turns 90 degrees about its own centre, that sole, about 0.92 from the centre today
  (0.85 forward, 0.35 left; stance-dependent), swings round with it: about 0.55, 0.45 and 0.3 studs in the world on
  frames 1, 2 and 3, 1.3 in all. The right foot is off the floor from frame 1, so the left is the one foot that skates.
  So change 1 turns the root **about the planted left sole**, not about its own centre: each of frames 1-3, the client
  sets the root's position so the sole's world spot is unchanged (root = sole spot minus the turned sole offset), which
  moves the root up to about 1.3 studs along an arc before the set-off (stance-dependent: a wide-A front foot further to
  the left makes the arc longer). The foot pivots on its ball: its world spot holds, its toes turn with the body into the
  new direction, which is a real pivot (your 2026-12-07 widening: "the feet dont always need to be planted", feet may
  pivot when the move calls for it, provided the foot stays behind its knee). The run then sets off on frame 3 from the
  pivoted root. Whether the server's run takes its start from the root at frame 3 (then nothing more is needed) or from
  the press (then change 1 must give the server the pivoted start, measured and clamped to the 1.3-stud arc, never
  trusted beyond it) is read in the code when change 1 is written; it is in change 1's spec either way.
- **What it looks like.** For W nothing changes. For A or D the whole body pivots 90 degrees on the planted front foot
  over the pitch and kick of beat A (30 degrees a frame), which reads as turning into the dive: a person turns toward
  where he dives, on his front foot. For the diagonals, 45 degrees over the same frames (an arc of about 0.7).
- **How it is checked.** In Blender, `q_track` writes an A/D variant whose `Travel` turns 90 degrees over frames 0-3 with
  that ease **about the left sole's spot**, and the preview renders it from `GameCam` and the side. The **world skate
  check** (section 12) runs on that variant's frames 0-3: the left sole's lowest corner moves under 0.05 in the world
  on each of frames 1-3 and the right sole's under 0.05 on its last planted frame (0). The same check run on a variant
  that turns about the root's centre is expected to fail by about 0.5 on frame 1; it is run once as the control, so the
  pivot's effect is shown, not assumed. In Studio the root's yaw is logged every frame (section 11, step 13): the pass
  is a yaw rate under 1 degree a frame from frame 3 to the end of the run, and the left foot's world spot logged on
  frames 0-3 moving under 0.1 (the game's frame timing is looser than Blender's).
- With S under today's rule the body would turn 180 degrees and roll forward toward the camera. Under question 1's rule
  S gives the backward clip with no turn, so the backward clips need no pivot.

### 6.4 Pressed in the air

The run is flat in the air, and the body then falls after frame 14 (facts 3.4). Your answer to the v1 question 3 was one
clip for the floor and the air, with an air clip only if the film shows it wrong. So the same clips play: the roll reads
as a somersault in the air; the contacts touch nothing, which is acceptable; the branch at 16 sees the horizontal speed
(with no key it coasts in the air too, so usually the stop); the stop's rear-leg drop and crouch then show in mid-air while
falling, and the stop's lifted steps are the risk (foot moves in mid-air can read as walking on air). The air film (section
11) is the judge. Within 2.5 s of being hit, AirTumble (Action4) replaces either roll in the air; that is the game's rule
and is kept (facts 3.5).

### 6.5 A key held after the roll, and a key pressed after the branch

**Held through the roll.** The run-off hand-off fires only past `free` (frame 20) **and** at 18 studs/s or more, which a
held key reaches at about frame 25 (facts 3.5). v2 left the planted landing playing through those frames and through the
fade, so the feet skated. Now the key-held case plays `TrkT`'s run-out (4.7) or `TrkTBackRun` (5.8), whose contacts are
placed on the key-held path through frame 38, with flights between them, so there is no skate at either hand-off frame,
and change 13 puts the Sprint's legs in the clip's phase and cadence for the fade. Question 5 is only which hand-off
reads better: at frame 20 with a per-clip 12 (the clip's strides show for 3 frames then fade over 12) or at about 25 with
the game's 18 (8 frames of the clip's own running, then the fade). Both are previewed in the NLA, with and without
change 13.

**Pressed after the branch (the common "roll, then move").** The branch at 16 has chosen the stop, whose plants are
pinned on the no-key path. A key pressed on frame 17 or later starts to drive the root: from the coast's 8 or so it
passes 10 studs/s within about 2-4 frames and reaches the game's 18 about 13 frames after the press (computed from the
key-held path's acceleration). Under today's rule nothing hands off until 18 and `free`, so the stop's crouch would
play while the root moves 1.5-2.5 studs under it: the planted feet skate, the exact fault of v2. Two ways out:
- **Change 14 (recommended): an early hand-off for the stop clips.** While `TrkTStop` or `TrkTBack` plays, from frame
  17 to its end, if the root's horizontal speed is 10 studs/s or more **and rising** on two frames in a row (so the
  coast and a wall bounce never trigger it), AnimController fades the stop clip out over 6 frames (0.1 s) into the
  locomotion the game would show at that speed (LiveLegs' walking legs and the Sprint by its usual weight blend), with
  the facing released as the run-off does. Pure rule `Core/QClip.lateKey(clip, frame, speeds)` with a spec (pressed on
  17, 21, 26, 40; released again; a wall). By the time the speed reaches 10 the root has moved about 0.3-0.5 studs past
  the pins, and the 6-frame fade carries another 0.6-0.8 at falling weight: the skate that remains is under about 0.5
  studs seen, against 1.5-2.5 without it. From the crouch the body springs up into the run (torso 2.26 to the run's 2.78
  in 6 frames), which reads as pushing off into a run.
- **Accept it (question 10).** If you would rather keep the code smaller, the stop plays on and the skate is filmed and
  shown to you.
- **How it is checked.** `q_track` writes late-key paths (a key pressed on 18, 21 and 26, forward and backward). The NLA
  previews the stop clip on each path with change 14's fade into `GAME_Sprint` and `GAME_Walk`, and the world skate check
  reports the stop's planted parts' world travel up to the fade's end, for both ways out. In Studio (section 11, step 13)
  the same three presses are played and filmed from `GameCam` and the side.

### 6.6 A run cut short

- **A wall within reach** (`clip()` before the run): the run arrives early and the clip plays on (facts 2.5). The body
  then rolls the rest of the way in place, and the branch at 16 sees speed 0 and gives the stop. At a wall 6 studs behind
  a backward roll, the run is about 3.5 studs and arrives about frame 5, so beats B-D play with the body still. My
  proposal is to keep that: it reads as "rolled into the wall and came up". It is filmed at three wall distances.
- **"blocked"** (the body suddenly stopped mid-run): today the clip jumps to `free`. From mid-roll that is a whole-body
  jump of 2-3 studs in one frame, the Jet Dash's finding 3. I ask for "keep" for these clips (change 8).
- **No room** (under 1 stud): `runT` returns before flying (its `distance < 1` check), so the clip plays in place, a full
  roll on the spot. Either the move should be refused with no cooldown spent, or the in-place roll accepted. That is a
  design call, question 7.

### 6.7 Stunned, knocked, refused

- **Stunned or knocked:** the clip is cancelled with a 0.05 s fade, but only if the run's end reaches AnimController,
  which today it does only for side `"KitT"` (change 6 fixes that for the backward clips). The dodge opens 0.085 s after
  the **server** receives the press (server frames 5.1-14.1; facts 3.6). A hit landing between the server's receipt and
  the window's opening is not dodged, and a stun after the detach still ends the flight "stunned" and cancels the clip.
  So with latency a cancel can come **in the dive**, around client frames 3-8, from a pose rolled 45-114 degrees with the
  torso at 1.05-2.6: not "low but upright" as v2 said. That fade (dive pose into a hit reaction over 3 frames) is judged
  in the NLA preview (section 11, step 9) and in the Studio bot test.
- **After frame 14** a cancel fades from the seat, the rise or the crouch, which are upright enough.
- **Refused by the server:** the clip is cancelled but the run is not stopped, so the body slides with no clip (facts
  3.9). That is a pre-existing fault, not this plan's. It is noted in section 14 with the obvious fix (stop the run too),
  for you to decide.

### 6.8 HitSkid and other players' screens (needs code)

- **HitSkid:** a backward roll that keeps its facing slides backward faster than 16 studs/s. Within 1 s of being hit
  that triggers HitSkid (Action3, above the roll) for frames 3-13 (facts 3.5). It must be kept off while a Q clip plays
  (change 4).
- **Other players' screens:** today they play `TrkT` from `SpecialStarted` and know nothing of the direction. Without the
  client sending the direction or a flag, they would see a **forward** roll moving backward, which is exactly today's
  "flip while sliding" fault. **`TrkTBack` must not ship before that change** (change 5). The branch at 16 runs on their
  screens from the root's replicated speed.

### 6.9 Latency, and the one-frame set-off jitter

On the roller's screen the dodge window sits about 3 frames later (about frames 8-17). Forward, those frames cover the
shoulder, the candle, the topple, the hip and the seat: all on the floor. Backward, the candle, the slap, the shove, the
roll over the shoulder and the rise toward the knee: the same.

The root may set off on frame 4 instead of 3 (facts 2.2: the startup is waited on a timer). Which beats still work then:
- **The tell (frames 0-3)** is unchanged; frame 3's load simply shows for 2 frames.
- **The hips' world travel** holds for one frame (the hip place does not decrease from 3 to 4, section 4.1), so it
  stalls instead of going backward.
- **The dive extreme on 5** arrives with the root one frame behind its shape: the body is 2 studs behind where q_track
  expected, which shows only as the clip's hip place being 2 studs ahead of the root for frames 4-14 and catching up at
  the arrival. The candle and the topple still sit inside the (server-timed) dodge window.
- **The arrival on 14 and the branch on 16** move one frame later in the root's terms; the branch still decides
  correctly (the speeds are still 1.5 apart either side of 10).
- **Preview:** q_track writes a copy of each path shifted one frame later, and both clips are rendered on it (section 11,
  step 9). The check is that no frame shows the hips' world travel going backward and no foot under the floor.

---

## 7. How it reads from the game camera, and from other players' cameras

**From the roller's camera (behind and above).** Covered beat by beat in 3.4. The frames that must read at real speed:
frame 3 (head down and ahead, rear hand out wide), frame 5 (the kicked leg's spike and the split arms), frames 9-12 (the
X, forward) or 7-10 (the legs coming at the camera, backward), and frame 21 or 20 (the crouch, no key) or frame 20 (on
his feet running, key held). Each must change the outline by at least a quarter of its height or width against the frame
3 frames before it. The visibility check (section 12) makes sure the part each beat is about is at least half visible
from this camera: the right hand on frame 2; the right leg on frame 5; the legs on frames 9-12 (forward) and 7-10
(backward); the front foot on 20 (forward stop) and 19 (backward stop).

**From the side (other players).** The diagonal roll over the shoulder is obvious from the side; the steep bank shows as
the body rolling onto its side, which is what a shoulder roll looks like side-on. The risks are limbs through the body
and a leg's top in the torso. The Knee box makes the second impossible; the overlap check tests every pair of parts and
the leg-torso depth on every frame (section 12; the Jet Dash lesson was about exactly this camera). The stop's crouch
shows both feet behind the hips and the chest forward: a sprinter's crouch, which is what R6 can hold under your knee
rule (section 2.4).

**From in front (the enemy facing a backward roll).** The front foot kicks at them on frame 1 and both legs swing up
toward them on frames 2-3 (a defensive shape, which suits a dodge); the arms throw forward; the bombs drop by the right
hip. The hands slap beside the head on frame 9 and the body is thrown over the right shoulder; he comes up in a low crouch with
his eyes already on them. This is the view that sells "kept his eyes on the threat".

---

## 8. What must be preserved

- The Trickster's stance as the game will show it (the new `TrkStance` from your stance-legs plan, kept as keyed by
  `STANCE_OWN_LEGS`; section 2.3) as the first and last frame of every stop clip and the first of every clip, within 0.5
  degrees and 0.01 studs on every joint, with `Roll` at -360 or +360 and `Body` X at the stance's own pitch on the last
  frame. The run-out clips end running, not in the stance, and hand over to the Sprint.
- The left side leading, the low lead hand and the rear hand out to the right: the JKD stance the kit was built on.
- `strike` 3, the startup's exact frame. Any other value either sets off late or slows the lead-in.
- Clip names `TrkT`, `TrkTStop`, `TrkTBack`, `TrkTBackRun`, `whole`, Action2 (like every `BlenderMoves` clip).
- The server's dodge (0.085 s for 0.15 s) and the move's numbers (135 to 10 over 0.22 s, recovery 0.15 s). The clips
  fit them; they do not change them.
- The bombs as agreed and coded: three the same, going off at frames 30, 39 and 48, centred on the take-off point.
  Nothing in the clips depends on the bang times; the clips only show the drop.
- AirTumble's priority over the roll in the air after a hit.
- The other Trickster clips: none is touched by the Roll. If your stance-legs plan is rejected for the Trickster, the
  stance fix and the refit of every clip that starts or ends on it (section 2.3's list) is its own piece with its own
  plan, before the Roll.
- The Sprint's own clip and the game's run feel: change 13 only sets where the Sprint starts and its rate during the
  0.2 s fade after a Q run-out; after that the game's own ramp and pace rule it, unchanged.
- The method's rule that the `.blend` is the only source of the motion. No script can make any of these clips again from
  an empty scene.

---

## 9. What it needs from the project (checked against `roll_facts.md` and the code at HEAD `2763d0f`, 2026-12-11)

### 9.1 Game code (none of it designed or built by this plan; each needs your word, and each gets a spec and the four checks)

1. **Read the direction at the press, choose the clip there, and turn the facing inside the startup, pivoting on the
   planted foot** (`SpecialController.runT` / `play.FlipTrap`). The aim is read once on frame 0 and kept for the run
   (facts 5.1). The 120-degree rule decides the clip (question 1). The forward clip turns the facing to the roll over
   frames 0-3 with the alignment rigid, **about the planted left sole's world spot** rather than the root's centre, so
   the root moves along a short arc (up to about 1.3 studs) and the foot does not skate (6.3); the arc's offset comes
   from a per-clip constant (the left sole's root-space spot on frames 0-3, written by `q_bake`). If the server takes the
   run's start from the press, the pivoted start is sent and the server clamps it to that arc. The rule is pure, so it
   goes in `Core/` with a spec (W: no turn and no move; D: 90 degrees with the sole's spot unchanged to 0.01 on each of
   frames 1-3; a start beyond the arc is clamped).
2. **The flight faces away from its path for the backward clips** (`MovementController` flight): an option to face
   `-along`. The air punch's `lunge.face` is the precedent (facts 5.2).
3. **The facing after the run** (facts 5.3): a face override that keeps the backward roll facing the enemy after the
   run ends. How long it lasts is question 6.
4. **HitSkid off while a Q clip plays** (facts 5.4).
5. **The direction reaches other screens** (facts 5.5). The client sends a flag as the special's aim, the server already
   passes it on, and other clients pick `TrkTBack`. This must land before `TrkTBack` is uploaded.
6. **The run's end reaches the backward clips** (`SpecialController.runT`, lines 522-526). Today `runT` attaches
   `spec.onEnd -> anim:QRunEnded` only when `side == "KitT"`. If the backward clip were played through a new side
   `"KitTBack"`, its run end would never reach `QClip`/`QRunEnded`, so "stunned" and "knocked" would not cancel it and the
   "keep" rule would never run for it. Two ways: attach `onEnd` for every Q clip side (`KitT` and `KitTBack`), or keep side
   `"KitT"` for both directions and let AnimController swap the clip name (`TrkT` or `TrkTBack`) from the direction flag.
   My suggestion is the second (fewer sides, one path). `AnimController:QRunEnded` (1382-1398) also returns early for any
   clip without `free`; all four clips have one. Spec: the backward clip is cancelled on "stunned" and "knocked".
7. **The branch at frame 16** (`Core/QClip.branch` and AnimController's per-frame update; sections 4.6 and 5.6): each main
   clip names its companion and its branch time; at the branch the speed along the clip's travel (the facing for the
   forward clips, its opposite for the backward ones) decides; the companion is played at the same time position with
   `SWING_FADE` and the main stopped with it. Spec: 11.5 keeps, 8.7 switches, 0 switches, and the companion starts at
   the branch time.
8. **No time jump on "blocked" for these clips** (`Core/QClip.onRunEnd`). They return "keep" for every end reason
   except stunned and knocked. Spec in `tests/QClip.spec.luau`.
9. **AnimController wiring** (facts 5.6, 5.8): the four clips in `KIT_SWINGS`, `SWING_ARMS` / `CLIP_ARMS` and the
   `SWING_CLIPS` fallback as the chosen sides need; `FREE_AFTER` for all four (today it is registered only for
   `prefix .. "T"`); **all four added to `OWN_LEGS`**, safe only because each must pass `knees.py` on its own (section
   12); (question 5) a per-clip run-off speed of 12 for the two run-out clips. It depends on the stance-legs plan's
   step A having put `TrkStance` in `STANCE_OWN_LEGS` (section 2.3): without it the stance in play is `Legs.bend`'s, and
   the clips' first and last frames would not meet it.
10. **The clips' entries** (facts 5.6, method 15): placeholders for `TrkTStop`, `TrkTBack` and `TrkTBackRun` in
    `AnimClipsKitStyles` through its generator `design/kits/pose_kit_styles.luau` (`ClipBuild.build` and
    `lune/export_hand_rbxm.luau` only take names that exist there); `MOVES` entries for all four in
    `animations/hand/blender_moves.py`; the uploaded ids in `AnimAssetIds`. `tests/QClip.spec.luau` already checks that
    no `BlenderMoves` name is also in another KitMoves module; `TrkT` is not in `TricksterMoves`, so that is clear.
11. **The beats-against-the-shape spec** (v1 section 6). `tests/QClip.spec.luau` lines 38-51 test only
    `BlenderMoves.InfT`; they need new cases for `TrkT`, `TrkTStop`, `TrkTBack` and `TrkTBackRun`: strike within a frame
    of the startup; `free` within `QClip.travelEnd - 1` to `travelEnd + 8`, which for the Roll is 18.2 to 27.2 (whole
    frames 19-27; `free` 20 passes); the clip at least `free + 12` frames long. The Roll's own frames are computed from
    `QShape` in the same spec (the arrival at 14, the dodge window 5.1-14.1, the root stopping at 29, the branch at 16),
    so if the Roll's numbers are tuned the spec says which beats are now off.
12. **The bombs drawn from the hand** (the bombs session's code, `KitFx.flipTrap`; the server is untouched). The client
    draws the drop from a fixed spot (`BOMB_HAND_SIDE` 0.9 right, `HandBelowRoot` 1.8 below the root, level fore and aft)
    at `Release` 0.03 s. The forward clip's hand will be about 2.05 right, 2.2 up and 0.5 ahead, the backward clip's about
    2.05 right, 1.7 up and level (sections 4.1 and 5.1: the rear hand is flung outward, so the outline widens from
    behind, and it never passes the code's spot). Best: the client
    reads the animated `Right Arm`'s hand end (its bottom centre) at the release time on each screen and drops from there,
    so it is exact for both directions and any clip change. Fallback: the constants set from the bake's frame-2 hand. This
    is for the bombs session to own; I only ask. (`HandBelowRoot` also sets the fall time the server's blast height
    uses, so if it changes, `BombDrop.spec` and the server's blasts follow it; that is why the "draw from the hand" route,
    which leaves `HandBelowRoot` as the server's number, is the cleaner one.)
13. **The Sprint taken over in step** (AnimController's run-off hand-off, 845-857, and the run's rate, 931-939). Today
    the run-off starts the Sprint wherever its loop happens to be and at the game's rate (`RunRampStart` times the pace,
    about 0.47-0.59 at 18-28 studs/s, a step of 27-34 frames), so a clip running a 10-12-frame step hands its legs to
    a Sprint whose legs are in any phase and turning over at a third of the speed: a visible hitch in the legs under the
    fade. The change: when the run-off takes over from a clip that carries a phase table (`TrkT`, and `TrkTBackRun` if
    question 6 releases the facing), AnimController sets the Sprint's `TimePosition` to the table's Sprint time for the
    clip's current frame (the time whose legs match the clip's, written by `q_bake`, section 4.7), plays the 0.2 s fade
    at the clip's own cadence (the rate that makes one Sprint step last the clip's current step: 16 frames over 12 is
    about 1.33), and then eases the rate to the game's ramp times pace over 0.25 s. v5: the table is built so the
    Sprint's **chest yaw** (its Torso Transform's swing, about +/-14, and the head's counter-turn) matches the clip's at
    that time as well as the legs, because from frame 28 the run-out carries the Sprint's own chest swing and arm pump
    in the table's phase (4.7); `q_bake` writes the yaw error per frame, and the table fails the bake if the error at
    either hand-off frame is over 4 degrees. For `TrkTBackRun`, the table is used only if question 6 releases the
    facing (legs matched as mirror pairs, 5.8); if the facing is kept, the change is not used for that clip and its
    **loop variant** plays the clip's own backpedal span (21-34) while the key is held and the speed stays at 10 or
    more, then fades to the stance. Pure rule `Core/QClip.sprintHandoff(table, frame)` returning (time, rate) with a
    spec (frame 20 and 25 give the table's times; a clip without a table returns nothing, so every other run-off is
    unchanged; the loop variant `Core/QClip.loopSpan(clip, frame, speed)` with its own spec). Question 11.
14. **The early hand-off for a key pressed after the branch** (AnimController's per-frame update, beside change 7;
    section 6.5). While `TrkTStop` or `TrkTBack` plays, from its frame 17 to its end, a horizontal speed of 10 or more
    and rising on two frames in a row fades the stop clip out over 0.1 s into the game's locomotion, facing released.
    Pure rule `Core/QClip.lateKey` with a spec (presses on 17, 21, 26, 40; a release; the coast; a wall bounce). If you
    would rather accept the skate (question 10), this change is not made.

### 9.2 The rig (method section 3; `q_rig.py` exists, and other sessions use it)

- **Build** with `q_rig.build(..., roll=True, knee_up=0.45, knee_forward=0.65)`. v3 passed `knee_forward=1.3`
  (`q_rig.py`'s default), which would have let the solver slide a thigh 1.3 out of the hip; v4 cut it to 0.05 and
  banned the forward slide, which threw away your own step method (2.4). v5 keeps the box to what is planned: a forward
  slide up to **0.65** (the plan's largest, 0.6 on the stop's long step, plus 0.05) and an up-slide to 0.45 (the
  crouch's 0.40 plus 0.05). **Both** slides are **keyed channels** with a planned value on every frame: the up-slide at
  the stance's own (about 0.13 today and whatever the new stance has) except on the frames named in 4.1, 4.7, 4.8, 5.5,
  5.7 and 5.8; the forward slide at the stance's own (about 0) except on the stepping or swinging leg of the steps and
  strides named in 4.7, 4.8 and 5.7. Neither is left to the solver; the readout prints both, and the Sockets check
  holds them to the plan (section 12). The box slides along the chest's own forward axis (`q_rig.py`, the Knee bone's
  local space), so the readout also prints each frame's slide in world terms (forward and sideways), and the stop's
  steps square the chest so the sideways part stays under about 0.35. `roll=True` is a new, optional argument, so every
  other piece's rig is unchanged. v3's `knee_side` argument and its 0.65 sideways allowance are dropped with stance
  option 2 (section 2.3).
- **The new parts, proved before any key:** the `Roll` control (section 4.0, proofs 1-5) and the feet's `follow` switch
  (proof: a 360 with no drift over 0.01, a switch with no pop over 0.01). Then `q_rig_proofs.py` and `build_rig.py` pass
  as they do today.
- **Ownership.** `q_rig.py` and `q_rig_proofs.py` are untracked work other sessions are using (Moonburst, Cross Burn,
  Bruiser). The additions are made as optional arguments with their own proofs, agreed with whichever session is
  editing the file at the time, never by rewriting what is there.
- **No hand pins** (section 2.4 and the deviations list). The forward roll-out's left hand is keyed to one world spot
  on every frame it is down (15, and 16-17 in the routes that keep it down) by eye and checked by the readout's hand
  world travel and reach shortfall, which is cheaper than a pin rig for two or three frames.
- All four clips are actions in one master, `animations/hand/q/TrkT_v###.blend`, with `TrkT_journal.md` beside it
  (method 5.1): `TrkT` (0-38), `TrkTStop` (keyed from 16, to 54), `TrkTBack` (0-50), `TrkTBackRun` (keyed from 16, to 38).

### 9.3 Tooling: what exists, what the Roll adds to it, and what is still missing

**Exists: `animations/hand/q_edit.py`** (untracked; it grew from 515 to 622 lines on 2026-12-11 while this plan was being
checked, so another session is writing it). It has the edit vocabulary (move, turn, aim, place, value, key, copy, seat,
ground, lift, land, delete, slide, interp, handle, breakdown, lens), a journal, versions and a readout with leg socket
error, sole low, knee lead, arm slide, the deepest limb overlap and hip, sole and hand places. The Roll does **not**
rewrite it. It needs these **additions to the readout**, agreed with the session that owns the file:
- the lowest point of the whole body and **which part** it is (for the contact frames);
- the head's own lowest point (the head clearance targets);
- the hips' **world** travel since the last frame (forward or back of the travel), and their **vertical** change since
  the last frame with the name of the part on the floor under the rising side (or "none"), for the rise check;
- each leg socket's height and the **torso centre's** height, with their change since the last frame (v5: the rise
  check reads these, not only the hips' centre, because the hip line tips on a turned, pitched body, 2.4);
- the **hand ceiling**: for a hand on the floor, the highest the hips could be with that shoulder over it (2.18 less
  the shoulder's height above the hips), beside the hips' actual height;
- each planted part's **world** travel since the last frame (sole, toe edge, hand), for the world skate check;
- the ride-up and the forward slide per leg (both Knee channels) against the plan's values for that frame, and the
  forward slide in world terms (forward and sideways);
- each planted foot's **turn** since the last frame (for the 50-a-frame kink limit; 4.5);
- for the run-out's last stride, the chest's yaw and the fists' places against the Sprint's at the phase table's time;
- `Roll`'s angle and its rate per frame;
- the outline's width and height from `GameCam`, and the apparent spread of the legs' V from `GameCam`;
- each arm's **reach shortfall** (the slide the hand target needs beyond the rigid 1.58-stud arm);
- the **leg-torso** depth per leg, which its `PAIRS` leaves out today ("arm and torso touch at the shoulder by design");
  the Roll's cap is 0.2;
- `move`, `turn` and `place` accepting `Roll` as a control.
The `seat` verb (Knee up 0 to 0.8) is used only on the frames named in 4.1, 4.7, 4.8, 5.5, 5.7 and 5.8, to the
planned ride-up (at most 0.40); everywhere else the ride-up is keyed at the stance's own value.

**Exists: `study/masterclass/tools/leg_room.py`** (vault, "R6 Leg Poses": run the key poses through it before keying).
It searches, for a body pose, the pelvis shift that keeps both rigid legs whole with their soles planted and prints per
leg how far the leg would sink into the torso or leave its socket, and how far the hip sits ahead of the foot. It was
written for the Bruiser's uppercut and reads the Bruiser's stance through `bruiser_up`. The Roll's session gives it a
stance argument (or a Trickster copy) that reads the new `TrkStance`, and runs the planted key poses through it in
build step 6 (section 11).

**Exists: `study/masterclass/tools/bodycheck.py`.** It can read a Blender bake's `.json` (it imports `blendclip`, line
22), but its pairs leave out arm-torso and leg-torso ("are not paired", its header), and its floor test covers only a
sole's bottom centre. So it cannot give the Roll's "no part below the floor" or "legs against the torso". Change needed
(or the same rows in `q_checks.py`): a leg-torso pair with a limit of 0.2 beyond the clip's own first frame, and a floor
test on every part's corners.

**Exists: `animations/hand/motion_checks.py`.** It is a punch checker: it reads `ht_strike_frame`, `ht_hold_end` and
`ht_windup_end`, measures visibility only for the `Right Arm` fist at those labels, and compares the ends with the
Boxer's guard clip. On these clips it would check the wrong part on the wrong frames and the wrong stance. Change needed
(or a `q_checks.py` row): visibility of any named part on any listed frame from `GameCam`, and the ends compared with
the stance the clip names.

**Still missing (five, not six):**
1. **`lune/q_track.luau`.** Per frame from `QShape` and `CombatConfig.Specials.FlipTrap`: the root's distance and speed
   as stepped by the flight (the facts' table: arrival at 14); the coast with no key (to frame 29) and with a key held
   (to frame 38); the backward versions; the air version (held height, about 0.03 sag a step, then falling after 14 with
   the game's gravity read from its config); the wall variants (runs of 3.5, 1.5 and 0 studs); the A/D variant with
   `Travel` turning 90 over frames 0-3; every path also shifted one frame later (the set-off jitter); the timeline
   markers of 4.9; the `END_Foot` spots (the frame-29 root plus the new stance's foot offsets); the key-held contact
   spots; the A/D variant's root turning **about the left sole's spot** (6.3) and, as the control, about its own centre;
   the late-key paths (a key pressed on 18, 21 and 26, forward and backward; 6.5).
2. **`animations/hand/q_import.py`:** the travels (locked), the stance onto the controls on the first and last frame (the
   last with `Roll` at -360 or +360), `GAME_Sprint` and `GAME_Stance` previews (the stance as the game shows it), the
   Trickster's first M1 clip as `GAME_M1` for the frame-25 preview, a hit reaction as `GAME_Hit` for the stun-in-the-dive
   preview, and the markers.
3. **`animations/hand/q_bake.py`:** bakes the four clips with `id` = `name`, the two companions built from their main
   clip's frames 0-16 plus their own from 16, and a markers file that also records the right hand's root-space spot on
   frame 2 (for change 12), the left sole's root-space spot on frames 0-3 (for change 1's pivot), and the run-out clips'
   Sprint phase table (for change 13: per frame 18-38, the Sprint time whose two leg angles in the root's space best
   match the clip's, and the clip's current step length).
4. **`animations/hand/q_checks.py`:** section 13 of the method, plus the Roll's rows in section 12 here (including the
   rows bodycheck and motion_checks cannot do, if those files are not changed).
5. **`animations/hand/q_film.py`:** the films and sheets.

Also from the method: `blender_moves.py` must pick clips by name and take markers from the bake, and
`export_hand_rbxm.luau` must accept the three new names (it will, once change 10 adds their placeholders). v3's
`lune/bent_stance.luau` is dropped with stance option 2 (section 2.3).

---

## 10. Which parts come from which reference, and which are invention

**The references are all ones I found** (your "find references myself", 2026-12-06), so they are proposals until you
approve the set (question 9). They are studied for principles, not copied ("learn R6 principles"). Filing them in the VFX
Reference Library under a "Roll / dodge" need is build step 5.

**From the references (principles learned, nothing copied):**
- **A full roll, about 360 degrees in about 20 frames; the legs-up moment as the clearest frame.** Deepwoken
  (gdigqQcXOyg 24.467 s) and every other roll on file.
- **The press frame changing the outline.** Deepwoken from the front (3.1, 3.2) and from its own behind camera
  (vvR4aMMdNnY 38.65 s and 45.33 s), plus New Frame Plus (no wind-up on a dodge).
- **The diagonal over the lead shoulder, and the topple as the "it turned" frame from behind.** Vanilla Loop forward
  (q8tI3zUAJTM 13.42 s), the real forward roll (4_j3lt4Jg0c), the back shoulder roll (cxG9CGLhoPY).
- **The legs apart while upside down.** The real forward roll, and the vault Spin note (extended and separated limbs).
- **The rear leg's push as the strongest shape; the hand, shoulder, back, hip and seat as the contact path.** The real
  dive roll (WedVLbpG2ak).
- **The turn speeding up into the second half; up to 21-25 degrees a frame.** The toolbox frontroll and Backroll,
  measured, and the pros' median turn (research 2.8).
- **The low held crouch as the weight stopping.** Deepwoken's crouch, held 21-24 frames; ours 5 (busy ends at 25).
- **Rolling straight into running; the hand on the floor and the push as the body comes off the seat.** The parkour
  roll (research 5.2: "crouched on one foot and one knee, a hand on the floor, rising").
- **The back roll: the hips first, the arms forward as a counterweight, legs up sooner, hands placed by the ears and
  pushed as the hips pass over, kneeling facing forward.** Vanilla Loop back (28.383 s), ushiro ukemi (_g7rvsxTkz8), the
  back shoulder roll, the toolbox Backroll.
- **The head turning 45-70 on the neck.** The bodystats comparison (research 2.8).
- **The push past the travel pose and the settle past upright.** Vault "Dash".

**R6 findings of my own geometry check (not from a reference):** the side-shoulder bank and the head's sideways tilt
needed for the head to clear the floor; the crouch's feet behind the hips; the rise's step toward the enemy in the back
roll; a rigid leg cannot pass under hips lower than about 2.0, and a hand on the floor holds the hips only as high as
its shoulder allows (v5), which together leave the three get-up routes of 4.5; the hip line tipping on a turned,
pitched body (v5), which sets every planted height; the toe edge as the only floor contact of a slanted R6 leg (v5);
a backpedalling foot passing under its leg's top unless it lifts by vertical (v5); the A/D turn skating the planted foot unless it pivots on it; the run-out's contact length from
the leg's 1.3-stud sweep. **From the vault** ("R6 Leg Poses - Rotate on the Hip and Plant Every Frame", attempts 20
and 21 and the Cross Burn crouch lesson): the leg-top height 2 cos t + 0.5 sin t on the lowest corner, the pros' ride-up
of 0.33-1.26 (median 0.6) with a real lean, and `leg_room.py` before keying; the crouch depth comes from these.

**My invention (each open to your veto):** the bombs flung from the rear hand on frame 2 in both directions (out
wide, which is the outline widening from behind); the lifted long step and short second step of the stop, with the JKD
slide as your option; the run-out's strides and their lengthening cadence; the Sprint met in phase (change 13); the
late-key hand-off (change 14); the rock-up over the right foot in the back roll and its straight-down sink; the get-up
routes R1 and R2 (R3 is the R6 toolbox's own); the run-out's last stride carrying the Sprint's chest swing and arms;
the bank onto the back leg at the crouch bottoms; the chest squaring toward the stop's long step; the branch
at frame 16; the backward clip's front-foot
kick toward the enemy and the hips' check toward the enemy on frame 1; the head leading the rise in the back roll; the
sideways V; every specific number; the 120-degree rule; the per-clip run-off speed; "keep" on "blocked"; the facing
turned inside the startup, pivoting on the planted foot.

---

## 11. The build, step by step (Studio or no Studio marked)

1. **No Studio.** Your review of this plan, and your answers to section 15. Nothing below starts before that.
2. **No Studio. The stance (blocking; owned by your stance-legs plan).** The Roll waits until that plan's Trickster leg
   design is signed off, `TrkStance` is in `STANCE_OWN_LEGS` and the new `TrkStance` is keyed, checked (`knees.py`,
   `legs_in_game.py` reading no change) and uploaded (section 2.3). Then the Roll's session measures the new stance on
   the rig (leg tops, soles, ride-up, chest pitch, outline width from `GameCam`) and re-derives every number marked
   stance-dependent (section 2.3's list), writing them into this plan as a dated "stance numbers" block and sending you
   the changed numbers in one message before any key. If your answer to question 2 is the fallback instead, the stance
   fix and its refit list (section 2.3) is its own piece with its own plan first. No key on the Roll before this step is
   closed.
3. **No Studio. Rig and tooling.** `Roll` and `follow` added to `q_rig.py` as optional parts and proved (section 4.0);
   the rig built with `knee_up=0.45, knee_forward=0.65` (9.2); the q_edit readout additions (9.3), agreed with the
   session that owns the file; the bodycheck and motion_checks changes or their `q_checks.py` rows; the five missing
   tools; `leg_room.py` given a stance argument for the Trickster (9.3); `q_track` checked against the facts' table frame
   by frame and the key-held path against the stated acceleration; the `END_Foot` spots, the key-held contact spots, the
   A/D pivot variant (and its control) and the late-key paths drawn.
4. **No Studio. Game code** (9.1, as agreed), each with its spec. The four checks: `rojo build`, `lune run test` (the count
   never goes down), `selene src` (0 warnings), `stylua --check --num-threads 1 src tests`. Plus `gen_config.py --check`.
   Committed on `combat-study`. Change 12 goes to the bombs session as a request.
5. **No Studio. The references, made durable.** The study's sheets (dw_roll1.jpg, dw2_roll.jpg and the rest) live only in
   the session scratch, which a reboot can clear. Copy them, and the sheet script, into `study/refs/roll/`, and cut any
   new sheets with the repo's own `study/masterclass/tools/sheet.sh`. The videos are cached in `%TEMP%\claude-yt` (all
   ten ids; `cdu5yLO9lkc` is transcript only, no video; `vvR4aMMdNnY` has no `info.txt`); the toolbox ids are in
   `study/toolbox_anims/anims.json.gz`. File each reference in the VFX Reference Library (id, what it is good for, the
   moments). Put the Vanilla Loop forward and back as image sequences on the reference camera behind `GameCam`, **mapped
   beat to beat, not by the first frame**: the Vanilla Loop forward roll takes about 36 frames to the crouch against our
   21, so its dip, hand touch, candle, topple and crouch frames are each mapped onto our markers (3, 6, 10, 13, 21) with
   a time-remap, and the side-by-side sheets compare beat to beat.
6. **No Studio. Block `TrkT` frames 0-15.** First, **`leg_room.py` on every planted key pose** (frames 0-3 with the left
   foot planted, P forward, and the stop's P+1 to P+4, P+9, P+19 and P+26; the backward 14-20, 25, 29, 33 and 39 and the
   backpedal's landings and lifts; vault, "R6 Leg Poses": "run the key poses through it before keying"): it must show
   each leg whole (sink or gap under 0.05 beyond the planned ride-up), each planted foot behind its leg's top, and the
   hip line's tilt as 2.4 computes it, and its pelvis shift is the starting hip place for that key. Then key poses in
   `CONSTANT` at 0, 1, 2, 3, 5, 6, 7, 9, 11, 12, 13, 14, 15, each set control by control (feet, `Roll`, `Body` turn and
   bank, both Knee channels, head, arms) beside the reference frame for its beat. Each edit gets a journal line and a
   render. The blocking sheet (game camera, side, front, the reference above each) is checked against: the beats on the
   markers; each extreme changing the outline; the frames 1-3 widening check and their falling socket, torso and head
   (4.1); the contact and head-clearance targets (4.2-4.4); the candle; the knee rule on every standing frame; the
   `Roll` table (5.10). **Two pairs go to you from this sheet, in one message, before step 6a ends:**
   - **The candle pair (question 2c):** frames 9-12 from `GameCam` and the side, keyed both ways in two actions: (A) the
     sideways V and X of 4.3, and (B) the fore-and-aft split with no sideways lean. One line each on what it costs.
   - The get-up routes, below.
6a. **No Studio. The get-up test (blocking; section 4.5).** Frames 14 to P+2 keyed three times in `CONSTANT`, one action
   per route (R1 twice: the body lagging the root, and on a lengthened coast), each with the readout per frame (hips'
   height and the part under them, the hand ceiling and shortfall, the foot's turn, every part's lowest point, the hip
   place, the socket error). For each, a real-speed film and a sheet from `GameCam`, the side and the front. You get the
   films side by side with one line each on what it breaks (question 12). Nothing past 15 is kept until you pick; then
   P is written into this plan as a dated line with the shifted chart of 4.9 and 5.10.
7. **No Studio. Spline, overlap, cleanup for frames 0 to P.** Handles per beat as written; the overlaps slid in the Dope
   Sheet one at a time; the cleanup list (method 11). Then **block, spline and clean the run-out (4.7) and the stop
   (4.8)** from P, each on its own action, the run-out's contacts and flights checked against the key-held path before
   its splines, its last stride checked against the Sprint's chest swing and arm pose at the phase table's times.
8. **No Studio. The same for the backward clips** (section 5), as two more actions in the same master, with
   `leg_room.py` on their planted poses first.
9. **No Studio. Previews in Blender's NLA.**
   - `TrkTStop` and `TrkTBack` into `GAME_Stance` (the new stance) with no key.
   - `TrkT` and `TrkTBackRun` into `GAME_Sprint` at both hand-off frames (20 and 25): once with change 13's phase and
     rate, and once without it at three arbitrary Sprint phases (the control).
   - The branch: `TrkT` frames 14-20 cross-fading into `TrkTStop` at 16, and the reverse, to see the fade is invisible.
   - The late key (change 14): the stop clips on the late-key paths (pressed on 18, 21, 26), fading into `GAME_Sprint`
     and `GAME_Walk`, and the same without change 14, with the world skate numbers for both.
   - The fade-in from `GAME_Sprint` at three phases.
   - `GAME_M1` pressed at frame 25 (stop and back).
   - `GAME_Hit` cut in at frames 4, 6 and 8 (the stun in the dive, 6.7).
   - The A/D variant pivoting on the left sole (and the control turning about the root's centre), with the world skate
     check on frames 0-3.
   - Every clip on the one-frame-late set-off path.
   - The wall variants (runs of 3.5, 1.5 and 0 studs) playing on, and the air variant.
10. **No Studio. Checks** (section 12) on the four bakes. Any failure: one tiny change, or the piece goes to you with what
    went wrong and my fix-or-restart view. I do not restart it myself.
11. **No Studio. Films at real speed.** From `GameCam` and the side: all four clips, the previews of step 9, the
    side-by-side with the Vanilla Loop (beat-mapped). Onion and path sheets. The four Q set-offs side by side (whichever
    of `InfT`, `BstT`, `DrgT` exist), to check no two look alike. You get them at once, after my quick checks for big,
    obvious flaws; no `piece-reviewer` run (your 2026-12-11 word, heavy checking dropped).
12. **No Studio. Bake to the game:** `blender_moves.py`, `lune run export_hand_rbxm` for each clip, then `upload_clips.py`
    (your standing permission for Haymaker uploads). The ids go in `AnimAssetIds`, the phase tables and the pivot spots
    in the clips' entries. `TrkTBack` and `TrkTBackRun` are uploaded only once change 5 (other screens) is in.
13. **Studio, one visit**, through `studio.ps1 open -Session <name> -Place <game place>` (or the queue). Everything for it
    is prepared before: the build, the list below, the capture script (which also logs the root's yaw and speed, and the
    left foot's world spot on frames 0-3, every frame). In Play, with the Trickster equipped through `AbilityEquip`, film
    at real speed: W, A and D rolls (the pivot); no key; S; a key held through the roll; a key released at frame 18; a
    key **pressed** after the roll on frames 18, 21 and 26, forward and backward (change 14); from a run; from a jump
    (air); against walls at about 6, 4 and 3 studs; an M1 pressed at the end of busy; a bot's punch thrown into each roll
    at several frames (it must miss from about frame 5 to 14) and one landing before the window (the stun in the dive);
    two players in a local server, to see `TrkTBack`, the branch and the Sprint hand-off on the other screen. Measure the
    A/D turn (yaw rate from frame 3 and the left foot's spot on 0-3) and the camera's widening. Save, stop Play, close the
    window.
14. **No Studio.** My report: what was made, what my quick checks found, what I could not check. Commit and push the
    working branch.

---

## 12. The self-checks, run before anyone sees it

On each bake (`TrkT`, `TrkTStop`, `TrkTBack`, `TrkTBackRun`), before any film is shown. A tool that finds 0 clips is a
failure. The method's section 13 table applies in full. These are the Roll's own pass values and additions. Values that
depend on the stance are read from the "stance numbers" block step 2 writes.

**The method's tools, with the Roll's pass values:**
- **`knees.py <bake> <clip>`.** 0 standing frames with a foot more than 0.12 ahead of its leg's top, on **every** frame,
  frames 0 and the end included (the new stance passes by its own plan's check). `knees.py` only looks at frames with
  the torso within 41 degrees of upright, so it is run a second way (a `q_checks.py` row) over **every** frame with a
  planted foot, whatever the torso does: there, a foot ahead of its leg's top fails, except on the frames your answer
  to question 12 allows by name (route R1's 16-18). In `TrkTBackRun` this row is what catches a backpedalling foot
  staying down past vertical (5.8).
- **`leg_room.py`** (step 6, on the planted key poses before keying, and again on the bake's planted frames): each leg
  whole to 0.05 beyond its planned ride-up, each hip ahead of its foot.
- **`leg_timing.py`.** Inside the bank's punches and walks (run-out clips only).
- **`smooth.py`.** 0 near-stops from frame 1 to frame 17 (the roll and the get-up). After 17 the designed slowdowns,
  where whole-body speed may dip under half its neighbours, are allowed by name and frame: the stop's bottom (21
  forward, 20 backward), its hold (21-26, 20-25), and the settle past upright (43, 39); the run-out clips have none.
  Overlap keeps each from reading as a stop: at every one of them at least one part (the head coming up, a hand
  settling, the chest releasing its overshoot) is still moving at more than a third of its recent peak. No kinks: no
  hand, foot or head turning more than 50 degrees in one frame while moving.
- **`bodycheck.py`** (after its change, 9.3) **or the `q_checks.py` rows:** **every** pair of parts on **every** frame
  (arm-arm, arm-head, arm-leg, leg-leg, and leg-torso), each under its limit (the existing limits; for leg-torso, the
  frame's planned ride-up plus 0.05, at most 0.45 on the crouch frames and the stance's own plus 0.05 elsewhere); the
  report names the deepest pair per frame. No corner of **any** part below -0.01 on any frame. No jump, no frozen
  stretch.
- **The floor contacts.** On each listed contact frame the readout's lowest point is that part, at 0 to 0.03:
  - forward: left hand 6, left shoulder 7, shoulder blade 8, upper back 9, mid-back 10-11, lower back 12-13, right hip 14,
    seat and left hand 15, then the route's own (4.5: R1 the right heel from 16 rolling to the toe edge by P; R2 the
    hand to 17 and the right foot from 17; R3 the hand 16 and the right foot from 17), the hand's world spot the same
    on every frame it is down (travel under 0.05);
  - backward: seat 4, lower back 5, back 6, upper back 7-8, shoulders and both hands 9, right shoulder 10-12, right upper
    arm 13, right toe edge from 14;
  - stop clips: forward the right toe edge held from P (P+2 is the leg rolling on over it, no new contact), the left toe
    edge from P+3, and the pins after; backward the right hand 18, the left toe edge from 19, and the pins after. Every
    planted foot tilted more than 25 degrees has its toe edge as its lowest part (0 to 0.03) and no corner under -0.01:
    `land` then `ground`, never `land` alone;
  - `TrkTBackRun`: the right toe edge to 18, then the contacts of 5.8, each within one frame.
- **Something on the floor, every frame (extended for v4).** From the first contact (6 forward, 4 backward) until the
  clip's first designed flight or its end, the body's lowest point is on the floor (0 to 0.03) on every frame: no frame
  with nothing touching. The run-out clips' flights (forward 20-22, 28-32, 36-38; the backward run-out's) are the only
  frames allowed off the floor, each starting on the frame after a push-off. The head's lowest point meets its per-frame
  target (4.2-4.4, 5.3) and is never below 0.05.
- **The rise check (v4, re-aimed in v5).** v4 measured the hips' centre on every frame, which fails frames 1-3 (the
  centre rises 0.11 and 0.06 there only because the hip line tips over the planted front leg, 2.4) and says nothing on
  the lying frames, where the "hips" are a body on the floor. v5 measures what the eye reads:
  - **What it reads:** the **torso centre** and the **planted leg's socket** (on two-leg frames, the higher of the two
    planted sockets), from the readout (9.3).
  - **Where it runs:** on every frame where something stands (a foot planted) and the torso is within 41 degrees of
    upright, and on the get-up frames 15 to P whatever the torso does. On those frames the torso centre and the planted
    socket may rise only on a frame that starts and ends with a part on the floor under the rising side (a hand within
    its ceiling, a foot or a toe edge), never by more than 0.6 a frame; in a designed flight their vertical speed must
    fall every frame (a ballistic arc).
  - **Where it does not run:** the lying spans (forward 4-14, backward 3-13), where the contact checks above already
    hold something on the floor on every frame, and the body's height is the roll, not a rise.
  - **Listed by name:** forward 0-3 must **fall or hold** (socket and torso; the hips' centre is printed and its 0.11
    and 0.06 rises on 2-3 are reported as the tip, not failed); forward 15 to P per route (4.5: in R1 the heel, then the
    foot; in R2 the hand within its ceiling, then the foot; R3's 16-17 rise has nothing under it and fails unless you
    rule it in); backward 14-17 (the right toe edge); the backpedal's contacts; the stops' rises (forward P+9 to P+26,
    backward 25-39, over planted feet). Any other rise fails.
  - **The hand ceiling:** on every frame with a hand on the floor, the hips' height must be at or under the readout's
    hand ceiling (2.4); a hand above its ceiling is not holding anything and is reported as lifted.
- **`bodystats.py`, inside the pros' band or explained.** Leg gap: middle under 0.2, worst tenth under 0.55. Head turn on
  the neck: 45-70. Hand travel: above the pros', explained by the roll. **Still share** (its line 17: torso under 1
  stud/s and 15 degrees/s, in clip space): 0 over frames 1-17 for every clip; for the stop clips at most 0.3 over the
  whole clip (the hold and the end of the settle are slow by design, about 12 of 54 frames forward and 11 of 50
  backward). Fastest turn: under 1500 degrees a second (25 a frame is 1500).
- **`flowcheck.py`.** Fewer than 3 misses.
- **`wobble.py`.** No part above the pros' worst tenth.
- **Roughness** (`flowcopy.jerk`). 0.03-0.06. A whole-body roll may run high. If it does, the per-beat breakdown goes in
  the report and you judge it; it is not hidden.
- **`legs_in_game.py`.** With the four clips in `OWN_LEGS` and `TrkStance` in `STANCE_OWN_LEGS`, it must report no change
  on the clips and on the stance.

**The method's `q_checks.py` rows, with the Roll's numbers:**
- **Sockets.** No leg top above its socket beyond the frame's planned ride-up plus 0.05 (the stance's own plus 0.05 on
  every frame outside the named frames; at most 0.45 anywhere). No sideways slide beyond the stance's own plus 0.05.
  Forward slide: the frame's planned value plus 0.05 (the stance's own, about 0, everywhere except the steps and
  swings of 4.7, 4.8 and 5.7, at most 0.65 anywhere), and its world sideways part under 0.35 (9.2). Planted socket error under 0.10, and under 0.05 on every last planted frame (the stance's own 0.03 inward is
  reported, not failed).
- **Reach.** No arm slide beyond 0.6 on any frame (the stance's own is about 0.45-0.6); the bombs' release frame reported
  with its hand spot. In `TrkT`'s last stride (30-38) the arms' rotation within 3 degrees of the Sprint's fixed pose and
  both fists inside the Sprint's ranges (facts 4.3: right 0.3-0.9 out, 2.6-3.7 up, 1.2-2.0 ahead; left 0.05-0.85 out,
  2.5-3.8 up, 1.6-2.3 ahead), each slide within 0.15 of the Sprint's at the phase table's time.
- **Skate, in the world.** No sole within 0.03 of the floor while unplanted and moving faster than 0.1 studs a frame in
  the world. Every planted part (sole, knee edge, hand) moves under 0.02 a frame in the world while planted, on its own
  clip's path. Run on: every clip on its own path; the **A/D pivot variant's frames 0-3** (the left sole under 0.05 a
  frame, the right under 0.05 on frame 0), with the centre-turn control expected to fail; the **late-key paths** up to
  change 14's fade end (reported, the pass being under 0.5 studs seen, and without change 14 the number shown to you).
  The JKD skim window (forward 36-43, backward 33-39, sole 0.05-0.1 up) applies **only if you pick the slide in question
  3**; otherwise there is none and every moving foot must lift.
- **Lift.** Every step after the roll lifts its foot: the forward long step above 0.2 for at least 7 frames (peak about
  0.6), the backward one for at least 5 (peak about 0.45), the second steps above 0.2 for at least 3 (peaks 0.4 and
  0.25), each with its leg's top leading and its foot behind it at mid-step. **Step lead:** at mid-step the stepping
  leg's top at least 0.7 ahead of the chest's centre in the world on the forward long step (target 0.8-0.9), at least
  0.5 on the backward step and the run-out's swings, and the chest's turn on the forward long step at or under 35 for at
  least 3 frames (4.8).
- **Flight.** In the run-out clips, on each flight frame both soles' lowest corners at least 0.05 up; contacts and flights
  on the frames of 4.7 within one frame.
- **Held shape.** From frame 1 to frame P, no window of 4 or more frames in which every hand, foot and the head stay
  within 0.3 studs in the root's space (J5 had 22 frames within 0.33). The stops' holds (21-26 forward, 20-25 backward)
  are the designed holds.
- **Turn.** `Roll` changes by at most 25 degrees a frame (forward peak 23; backward 25 on the shove frame only), and
  every keyed value within 1 degree of 5.10's table, the baked rate printed beside the table's. No
  neighbouring `Roll` keys more than 46 degrees apart. **`Body` X holds the stance's constant pitch on every frame** (no
  key changes it; every pitch is `Roll`, section 4.0). No Euler channel changing more than 180 degrees between frames.
- **Limb roll.** Under 17 degrees a frame for every limb (the rear hand's open roll is spread over frames 1-3 at about 13).
- **Plant switches.** At every lift, land and `follow` switch, no sole or leg top moves further on the switch frame than
  the run's own step plus 0.05.
- **Hips' world travel after the plants.** `TrkTStop`: 0 to +0.3 a frame forward from P to P+26, never backward (the
  largest is P+2's about 0.29, the right leg tilting on from 38 to 47; the drop on P+3 and P+4 is 0 to +0.05, 4.8). `TrkTBack`: 0 to 0.2 a frame backward (along the
  travel) from 14 to 39, never toward the enemy; 0 to 0.06 a frame backward on the sink (18-20, the ride-up's pull along
  the tipped torso), and 0 to 0.02 on the hold (20-25). Run-out clips: forward (or backward) at the root's speed within
  0.1 a frame, the flights included.
- **Beats against the shape.** The dive extreme (frame 5) within a frame of the speed's peak window (3-6); the
  upside-down frames (roll 90-270) all inside 5-15; the arrival key on the run's end (14) within 1; the branch frame on
  16 exactly.
- **Yaw.** From frame 3, the root's yaw rate in the A/D preview is 0 (and under 1 degree a frame in Studio).
- **Outline from behind, frames 1-3** (4.1 and 5.1). Wider than the stance's by at least 0.2, 0.45 and 0.55 on frames 1,
  2 and 3, never narrower than the frame before, in all four clips.
- **Ends.** The first frame within 0.5 degrees and 0.01 studs of the new stance, and the last frame of each stop clip the
  same with `Roll` offset by 360 and `Body` X at the stance's pitch. The run-out clips' last frame is not compared with
  the stance.
- **Visibility** (after the motion_checks change or as a `q_checks` row). Each beat's part at least half visible from
  `GameCam`: the right hand on frame 2 and the left hand on frames 1-2; the right leg on 5; the legs on 9-12 (forward)
  and 7-10 (backward); the left arm posted on 15 (forward); the front foot on P+3 (`TrkTStop`) and 19 (`TrkTBack`).
- **The candle V.** Apparent spread from `GameCam` at least 30 degrees and both soles at least 3.0 up, on each of the 4
  candle frames; or, if you pick the fore-and-aft split (question 2c), the soles at least 1.5 apart along the travel
  from the side camera and no leg leaning out to the side more than 10 degrees in the body's frame.

**My own quick checks, by eye, before you see it (no reviewer run):**
- **Real speed.** Watch each film at real speed 5 times. Can the roll, the direction and the landing each be told in one
  viewing?
- **Reference beside it.** The beat-mapped side-by-side with the Vanilla Loop.
- **The set-off sheet.** The Trickster's pitch-and-kick must not look like the other kits' first frames.
- **The branch.** The cross-fade at 16 invisible at real speed in both directions.
- **The get-up.** At real speed, does the route you picked read as a body getting up over its own foot, or does he
  still look lifted by a string between 15 and P?
- **The Sprint hand-off.** With and without change 13, at real speed: is the difference visible, and does the chest
  swing come in without a wiggle?
- **The crouch.** From `GameCam` and the side: does the low arrival read as a deep crouch on two feet, not as a kneel
  with the leg through the floor or a foot standing on its corner?

---

## 13. The acceptance check: exactly what to watch

Watch the in-game films at real speed, from your normal camera.

**Forward roll, W held:**
- On the frame you press, his head and chest go down and ahead, his rear leg kicks up and his rear hand swings out and
  drops the bombs. There is no lean before it.
- By the time he is moving he is already diving low, his kicked leg spiking up behind his back.
- He goes onto his shoulder, his legs go up in an open V with his arms wide, and the V tips over to one side. His head
  never goes into the floor and his body never floats.
- He comes up onto his foot (by the route you picked) and runs straight out of it, with no pause and no feet sliding:
  you can see both feet off the floor between his first strides, his fists come forward and his chest starts to swing
  in his last stride, and his legs, chest and arms carry on into the run without a hitch as it takes over.
- It never looks like the Shift dash or the Sprint (a lean held with the fists forward). Put the films side by side. It
  never looks like `TrkDash` either.

**Forward roll, no key:**
- As above to the roll-out. He comes up onto his right foot (never rising with nothing under him), then drops hard
  into a deep crouch on both feet, the back leg slanted far behind him and his weight sinking onto it, holds it for an
  instant, and steps into his stance: one long step in which you see his thigh go forward and his foot go up, forward
  and down while his chest turns toward it, then a short second step (or, if you picked it in question 3, a short
  slide). No foot slides while it is planted, no foot stands on its corner or sinks into the floor, and nothing slides
  after the last step lands.
- If you press a key while he is in the crouch or rising, he springs up into the run without his planted feet sliding
  along the floor (change 14), or, if you chose to accept it in question 10, you see the slide you accepted.

**Backward roll, no key:**
- He keeps facing the enemy the whole time. He never turns his back.
- He drops hard with his legs and arms thrown forward, sits, and his legs swing up toward you.
- His hands slap by his head and he is thrown over a shoulder, then lands in a deep low crouch with his head already up and looking at
  the enemy, holds, and rises into his stance with a lifted step toward the enemy. His hips never come toward the enemy
  between the foot landing (14) and the rise.

**Backward roll, S held:**
- He comes up off the roll onto the balls of his feet and backpedals with his guard up, facing the enemy; each foot
  reaches back and is off the floor again before his body passes over it, so no foot is ever in front of him under a
  body moving away, and you see both feet off the floor for an instant between steps.
- On a second player's screen it is the same backward roll, not a forward flip.

**Each roll, every case:**
- A bot's punch thrown into him from about the moment he leaves until he lands misses, and he looks low and turning on
  those frames.
- From the side, no limb goes through another or through the floor, and no leg top sits inside his torso.
- He never turns the wrong way round between two frames.
- With A or D, his body turns into the dive on his front foot before he leaves (the foot pivots, it does not skid) and
  does not swing round during the roll.
- His first and last frames are the new stance as the game shows it: no pop as the roll starts or ends.
- With no key he ends in his stance, not the boxer's guard.
- An M1 pressed as soon as he can act comes out cleanly.
- In the air and against a wall: judge whether they look acceptable. These two are the known risks.

The owner's words are the standard. My report quotes your verdict, never my own re-wording of this check.

---

## 14. What is still unsure

- **The `Roll` control's sign and axis** are my reading of q_rig and Blender's conventions. The proofs in 4.0 decide
  before any key, and the plan says what happens if they fail.
- **Every height, clearance and reach** is my geometry check on paper with the R6 part sizes. The rig's readout decides
  them. The head-clearance targets are the tightest: on frames 7 and 10 (forward) and 7-9 (backward) the computed margin
  is under 0.1, so the bank may have to go 5 degrees steeper there.
- **Whether the steep bank reads as a roll from behind**, or as "fell over sideways". It is what R6 needs for the head;
  the first blocking render from `GameCam` decides, and if it reads wrong the fallback is to let the head brush the floor
  on frames 7-8 (lowest point 0 to -0.1) with a smaller bank, shown to you as a pair.
- **Which way the toppling V leans on screen from behind.** Decided on the first blocking render.
- **The new stance (question 2).** Every stance-dependent number (section 2.3's list) is a placeholder worked from
  today's `TrkStance` until your stance-legs plan's Trickster design is keyed. Two things in particular may move: the
  frame-1 drop (re-checked on a front leg that already leans 5 forward and 9 out), and the stops' second steps (a stagger
  of 1.0 instead of 1.65 shortens them). When the Trickster's turn comes in that plan is not mine to say; the Roll waits
  for it.
- **Whether the wide-A ends read well against frames that keep the old rule.** The front leg comes in from about 9 out to
  straight over frames 1-3 while planted, and the last steps land out into the A. My reading of your "kit stances only";
  the first blocking render from behind shows whether it reads as a natural gather or a twitch.
- **The crouch's ride-up from the side camera.** 0.40 is inside the pros' band (0.33-1.26), but whether it reads as a
  folded hip or a thigh in the torso on this chest is judged on the side render of the bottom and the hold (question 4
  offers the shallower crouch with no extra ride-up). The -20 bank that levels the hip line over two near-equal legs is
  my geometry; whether it reads as the weight on the back leg or as a list to one side is judged on the same render.
- **The forward get-up (4.5).** Three routes, each with a cost; the numbers for each are my geometry on paper, and R1's
  lag of the body behind the root (up to about 1.8) or its lengthened coast is the largest unknown. Step 6a's films
  decide; until you pick, nothing past frame 15 is kept, and every forward frame number after P is provisional.
- **The hip line's tilt (2.4)** is my own computation from the rig's joint layout (rotation order pitch, then turn, then
  bank), not yet read from the rig. The first readout of frames 0-3 confirms it; if it disagrees, the readout wins and
  frames 0-3, the crouch bottoms and the backward rock-up are re-worked from it.
- **The step lead.** 0.8-0.9 of world lead at mid-step is the most this side-on body gives with a 0.6 slide and a chest
  squared to 32. Whether that reads as "the leg moved forward" from `GameCam` behind him is judged on the step's render.
- **The run-out's chest swing.** Bringing in a +/-14 swing over frames 28-34 on a chest still turning from 10 to 0 may
  read as a wiggle; the preview at both hand-off frames decides, and the fade-in moves earlier if it does.
- **The backpedal's bob** (about 0.15 a stride) and its short contacts are computed from a backward run-off speed I have
  assumed equal to the forward one; `q_track` gives the real path in step 3.
- **The 2.2-stud step from the stop's crouch** is near the R6 leg's reach. If the readout cannot land it without a reach
  gap, the crouch rises to a torso of about 2.45 (the question-4 depth, the left leg less tilted, its foot nearer) and the
  step shortens to about 1.9.
- **The run-out's strides against the Sprint.** Whether change 13's phase match hides the cadence change under the
  0.2 s fade, or a hitch still shows, is only seen in the NLA preview and then in Studio.
- **Change 14's leftover skate** (under about 0.5 studs as the stop fades into the run) is computed, not seen.
- **The step toward the enemy in the back roll's rise** (5.7) is what the geometry forces; it may read oddly. The film
  decides; the alternatives (the slide, or the right foot left on its knee spot) are in question 3.
- **The bombs' release spot** until change 12 is answered.
- **The branch rule's edge:** a key released after frame 16 skates the run-out; filmed.
- **The air case, and the wall case** (a roll in place for up to 9 frames).
- **How fast the rigid facing turn looks for A and D**, the camera's real widening and follow, and the one-frame set-off
  jitter. All need the Studio visit.
- **Whether Roblox's 2-frame fade-in, the branch's 2-frame fade and the 0.2 s run-off fade match the NLA previews.**
- **The refused-press fault** (the body rolls with no clip, facts 3.9) is pre-existing and not fixed by this plan. The
  obvious fix is to stop the run when the server refuses.
- **The roughness of a whole-body roll** may sit above 0.06 for reasons of kind.

---

## 15. Questions for you

1. **Which clip for S and the diagonals?** My suggestion: the backward clip whenever the roll goes more than 120 degrees
   from where he faces at the press. That covers no key, S, and S with A or D, and the body then faces exactly away from
   the run. W, A, D and the W diagonals give the forward clip, the facing turning to the run inside the startup. The
   alternative is the backward clip only with no key, and S rolls forward toward the camera.
2. **The stance (this blocks keying).** Today's `TrkStance` has its front foot 0.46 studs in front of its leg's top,
   which breaks your knee rule, and the game bends it in play, so the stance players see is not the keyed one (section
   2.3). Your stance-legs plan already replaces it: its Trickster design (feet about 3 studs apart outside to outside,
   front leg 9 out and 5 forward, rear leg 13 out and 14 forward on a raised heel, sink 0.2, a quick uneven rock) is
   written and waiting for your review, the Tempest's K16 is keyed as the first example, and `STANCE_OWN_LEGS` is in
   the code but still empty. My suggestion: **the Roll waits** for that plan's Trickster stance to be signed off, put in
   `STANCE_OWN_LEGS` and uploaded, and its first and last frames are that stance exactly; the Roll's session then
   re-derives the stance-dependent numbers (section 2.3's list) and sends you the changes in one message before keying.
   Two smaller calls inside it: (a) your "wide A" was for kit stances only, so I read it as covering the Roll's first
   and last frames (which are the stance) but not the frames between, where the front leg gathers in from the A to
   straight over frames 1-3 and the last steps land out into it; is that your reading too? (b) If you would rather not
   wait, the alternative is the fallback of section 2.3: re-pose today's stance so `Legs.bend` leaves it alone (in
   `bend`'s real terms: root space, a 0.6 margin past its soft corner, toes straight, no sideways lean) and refit every
   Trickster clip that starts or ends on it, as its own piece before the Roll. I do not recommend it: it is a second
   stance fix your stance-legs plan would undo. (c) **Legs leaning out to the side during the move.** Your answer in
   the stance-legs plan was "Yes, wide A" for kit stances, and it says "walks, punches and other moves keep the old
   rule" (legs never lean out to the sides). v4 read that old rule as covering only planted legs and leaned airborne
   legs out freely; that was my reading, never yours. Where the move leans a leg out: the candle (frames 9-12 forward,
   about 45 out on the left leg and the V of both, the move's most-seen frames) and, only in route R2 of question 12, a
   planted leg about 65 out while it pivots. The forward stance's own A at frames 0 and the end is already yours.
   **Pick for the candle**, from a pair rendered from `GameCam` and the side before any key (build step 6): (A) the
   sideways V and X (reads from behind as an X, the widest outline of the move, 5.4 arms plus the legs' spread); or (B)
   a fore-and-aft split, one leg toward the head and one along the travel, no sideways lean (reads from behind as a
   cross, a vertical bar with the arms across it, narrower, the legs' spread seen only from the side). My suggestion:
   (A), as a named exception for airborne legs in rolls and flips, because from behind it is the frame that says
   "roll" and an airborne leg leaning out is not the planted-leg fault the rule came from; but it is your rule, so it
   waits for your word. The passing legs after the roll no longer lean out (they tuck, 4.7 and 4.8), so they need no
   ruling.
3. **The ending of the stops: two lifted steps, or a step and a slide?** Your words on 2026-12-03 were "to take a step
   you need to go UP and forward", with the lift 0.4 to 0.85 and the leg bent back about 45 degrees ("a lift that lasts
   4 frames is never seen"), and, on the sliding feet, "it looks as if the player is just sliding since none of the legs
   actually take a step". On 2026-12-07 you widened it: "ok the feet dont always need to be planted, i think that advice
   was cuz claude kept putting the foot in front of the knee", so a foot may pivot or slide when the move calls for it,
   as long as it is never in front of its knee. v3 offered the slide as if the geometry forced it; it does not. The
   plan now keys **two lifted steps**: forward, one long step of about 2.2 (lift about 0.6, above 0.2 for 7 frames) and a
   short second step of about 1.5 (lift about 0.4); backward, a step of about 1.0 toward the enemy (lift about 0.45)
   and a short reset of the right foot of about 0.3 (lift about 0.25). The alternative is the JKD slide for the second
   foot (a push-shuffle is real Jeet Kune Do footwork, so it can read as style, not as a fault), with the sole skimming
   0.05-0.1 off the floor, and only then does the skate check's skim window apply. One more piece of evidence for the
   backward one: on 2026-12-06 you said of a string's end "the legs going back and forward at the end is a little weird,
   choose one", about a string, not the Roll; the backward stop's second foot goes the other way from its first (a reset
   away from the enemy), so if that reads the same way to you, the right foot can instead stay on its knee spot and the
   stance's rear foot place be reached by the turn alone (shown to you as a pair). My suggestion: two lifted steps both
   ways; the slide only if the films show the second step as fussy.
4. **The crouch depth.** v3 offered only a torso of 2.45 (0.47 below the stance) and told you a lower crouch needed the
   leg up-slide "which the Jet Dash lesson rejected". That left out newer evidence: the vault's "R6 Leg Poses" note
   measured 48 pro clips whose leg tops ride up **0.33 to 1.26 (median 0.6)** while the legs lean 33 to 64 degrees ("a
   modest ride-up plus a real lean is the R6 way. Neither a full lunge nor a pure slide"); the Jet Dash's fault was a
   1.4-stud slide, past that whole range. Your stance-legs plan uses the same ride-up for every stance's sink. So: (a)
   **my suggestion**, a ride-up of 0.40 at the crouch's bottom (inside the pros' band, under their median) with the legs
   leaning about 51 and 49 on their toe edges and the body dropped about 20 degrees onto the back leg: torso about
   **2.26**, 0.66 below the stance, close to `TrkDash`'s 2.14, the overlap capped at the planned ride-up plus 0.05 and
   judged on the side camera; or (b) the shallower crouch with no extra ride-up (the stance's own), the legs leaning
   about 55 and 52: torso about **2.45**, 0.47 below. Either way it is a crouch on two toe edges, not a kneel: an R6 leg
   cannot lay a shin on the floor without the hips dropping to about 0.7 (2.4, "Words"). With the new stance's own sink of 0.2,
   (a) is 0.2 more ride-up than the stance and (b) none. Both are rendered side by side from the side camera before
   you pick, and `leg_room.py` checks each first.
5. **A key held after the roll:** hand off to the run at frame 20 (a per-clip run-off speed of 12) or at about 25 (the
   game's 18)? Both are now keyed with running steps, so neither skates.
6. **The facing after the backward roll.** (a) Kept until the body stops or a movement key is pressed (v2's rule: with S
   held he would spin 180 degrees mid-retreat); (b) kept until the clip hands off or ends (my suggestion: the turn, if
   any, happens under the run-off fade, so with S he backpedals then turns and runs); (c) kept until a key other than S
   is pressed, with the backpedal's own stride pair (frames 21-34 of `TrkTBackRun`) looping while S is held, through
   change 13's loop variant (9.1; v4's (c) had the Sprint's forward-running legs under a backward body, which no phase
   can match). What shows: (a) a spin inside the clip; (b) a backpedal then a turn into the run; (c) a long backpedal
   facing the enemy, at full run speed, which may look too fast for a backpedal (filmed for you).
7. **No room behind** (under 1 stud): refuse the move with no cooldown spent, or let him roll on the spot?
8. **A wall mid-roll:** keep playing the roll in place (my suggestion, filmed at three distances), or ask for a short
   stop ending as its own clip later?
9. **The references.** All were found by me (Deepwoken gdigqQcXOyg and vvR4aMMdNnY, Vanilla Loop q8tI3zUAJTM, the R6 Studio
   rolls YI1WSolYi_4 and tMHlGgYLtqI, the real dive roll WedVLbpG2ak, forward roll 4_j3lt4Jg0c, back shoulder roll
   cxG9CGLhoPY, ushiro ukemi _g7rvsxTkz8, the New Frame Plus essay cdu5yLO9lkc, and the toolbox clips). Do you approve the
   set for this piece?
10. **A key pressed after the roll has chosen the stop** (the common "roll, then move"; section 6.5). From the coast the
    root needs about 13 frames to reach the game's run-off speed, so the stop's planted knee and foot would skate 1.5 to
    2.5 studs under the crouch, the Jet Dash's skating feet again. (a) **My suggestion: change 14**, an early hand-off:
    once the speed is 10 or more and rising on two frames in a row, the stop clip fades out over 0.1 s into the game's
    walk or run, so he springs up out of the crouch into the run and the skate left is under about 0.5 studs, mostly
    hidden by the fade; or (b) no code, and the skate is accepted (filmed for you first). The two are previewed side by
    side with the late presses on frames 18, 21 and 26.
11. **The Sprint taken over in step** (change 13; section 4.7). The run-out's strides turn over far faster than the
    Sprint does at 18-28 studs a second (a step of 6, 10 and 12 frames against the Sprint's 27-34), and the Sprint's
    loop is at a random point when it takes over. Change 13 starts the Sprint at the point where its legs match the
    clip's and plays the 0.2 s fade at the clip's cadence before easing to the game's rate; it changes nothing for any
    other move. Without it the run-out's legs cross-fade into legs in a random phase at a third of the speed, which may
    show as a stumble. v5 adds the chest: the Sprint swings its chest about +/-14 each step and holds its fists forward,
    so the run-out's last stride carries both, and change 13 matches the chest's swing as well as the legs. My
    suggestion: make it, and judge the NLA preview with and without it.
12. **The forward get-up: how he gets from the seat onto his right foot (this blocks keying past frame 15; section
    4.5).** v4's get-up cannot be keyed: a hand under a shoulder can hold the hips only at about 0.8-1.25 there (2.4),
    not the 1.35 it planned, and the foot landing on 17 lifted the hips 0.49 with nothing under them. Three routes are
    left, each with a cost, and you will get them as three real-speed films side by side from step 6a before any key
    past 15:
    - **R1, roll up over the heel (my suggestion).** The right heel lands ahead of him on 16 and his own spin carries the
      hips up over it to the foot on 19. It reads like a real roll-out and nothing rises without a cause. Costs: (a) the
      foot is **in front of** its leg's top on 16-18 while he is still lying back 42-62 degrees; `knees.py` passes it
      (the torso is outside its 41-degree gate), but your words were "never", so it needs your yes as a named exception
      for rolls; (b) the body has to be about 1.5-2 studs behind the root by frame 15, or the no-key coast lengthened
      by about 2 studs (a `QShape` change); (c) P moves from 17 to 19, so the stop and the run-out start 2 frames later
      (the bombs and busy stay where they are).
    - **R2, round the right side.** The hand holds him low while the right leg swings round the outside and plants out
      to the side, then he rolls over toward it to his foot on 20. Costs: a planted leg leaning out up to 65 degrees for
      3 frames (question 2c), the body ending 1.5-1.8 studs to the right of its line, and the spin stalling for three
      frames.
    - **R3, the R6 toolbox's way.** Your 2026-12-11 rule is to base animations on R6 references, and the R6 frontroll
      does this by letting the leg pass through the floor (up to 0.96 under). It keeps v4's timing (P 17) and the
      23-a-frame spin. Costs: a leg through the floor for 1-2 frames, and the hips rising 0.94 in a frame with nothing
      under them: the "lifted by a string" look this plan was written to avoid.
    My suggestion is R1, with your yes on the foot ahead for those three lying-back frames; if you say no to that, R3
    is the one that keeps the move's speed, and R2 the one that keeps every rule.

---

## 16. Sources

- **Project files read:** `design/kits/plans_v2/research/roll_references.md`, `roll_facts.md`, `jet_dash_J5_review.md`;
  `design/kits/plans_v2/method_blender_r6.md` (lines 209, 279, 429, 940, 967-969, 991 for this version);
  `design/kits/plans_v2/trickster_bombs_plan_v1.md` (sections 0 and 2); `design/kits/ringout_mobility_anims_v1.md`
  (sections 0, 1, 5-8); `src/client/Controllers/AnimController.luau` (69-73, 163-222, 838-851, 1382-1398);
  `src/client/Controllers/SpecialController.luau` (482-552); `src/server/Services/SpecialService.luau` (1165-1200);
  `src/shared/Config/CombatConfig.luau` (`FlipTrap`, 692-725); `src/shared/Config/GameConfig.luau` (`RunVariantSpeed`,
  `SwingEndFade`); `src/shared/Core/QClip.luau`, `Legs.luau` (386-459), `BombDrop.luau`; `src/client/Fx/Kits/KitFx.luau`
  (880-900, 1033-1043); `tests/QClip.spec.luau` (30-60); `animations/build_clips.py` (the R6 joints);
  `animations/hand/q_rig.py`, `q_rig_proofs.py`, `q_edit.py`, `motion_checks.py`; `study/masterclass/tools/bodycheck.py`,
  `bodystats.py`, `sheet.sh`, `leg_room.py` (its header and stance source); `gold/anim/knees.py` (its standing test);
  `design/kits/stance_legs_plan_v1.md` (all of it, sections 5 and 6 at `4677e0a`); `AnimController.luau`
  `STANCE_OWN_LEGS` (74-78, 975-990), `AnimClips.Sprint` (all); the commit message of `f800161` (the Tempest's K16 legs);
  `CombatConfig.luau` `ArmoredWindup` (383-390); git log to `2763d0f` (the bombs commit `c7f41f4`).
- **Owner's words quoted, from the project memory:** "knee in front, foot behind" (2026-12-03: the step goes "UP and
  forward", the sliding-feet correction, the lift that lasts 4 frames is never seen; 2026-12-06, the string's end;
  2026-12-07, "the feet dont always need to be planted").
- **Vault notes used** (paths inside LihFolk Vault V2):
  `08 Animation/03 Authoring/Spin and Whole-Body Rotation Moves.md`;
  `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash", "Jump and landing");
  `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the Jet Dash section);
  `56 Field Notes/Session Review - Cross Burn remake and Moonburst (2026-12-06).md` (its checklist);
  `56 Field Notes/Repeat Mistakes Checklist.md` (lines 20 and 30);
  `56 Field Notes/R6 Leg Poses - Rotate on the Hip and Plant Every Frame.md` (read in full for v4: the step rule, the
  attempt-20 `Legs.bend` and `leg_room.py` lesson, the attempt-21 lowest-corner height and the pros' ride-up of
  0.33-1.26, the Cross Burn crouch lesson).
- **References** (all in the study's section 10, with their moments): gdigqQcXOyg, vvR4aMMdNnY, q8tI3zUAJTM,
  YI1WSolYi_4, tMHlGgYLtqI, WedVLbpG2ak, 4_j3lt4Jg0c, cxG9CGLhoPY, _g7rvsxTkz8, cdu5yLO9lkc; the toolbox clips
  9924289462, 9924280977, 9885943271, 80112977402910.
- **The geometry check:** `geo.py` and its run scripts in the session scratch (`...\scratchpad\plans_v2\roll_rev\`), not
  durable; the v2 text of this plan is kept there too (`roll_plan_before_revision.md`), and a copy of the partly revised
  v4 taken before this version's last pass (`roll_plan_v4_partial_backup.md`).
- **Read again for v5:** `src/shared/Config/AnimClips.luau` (`Sprint`, every key: the Torso yaw and roll, the head, the
  arms' fixed rotation and slide pump; `Brake`); `research/roll_facts.md` 4.3 and 4.7; `research/roll_references.md`
  (the R6 toolbox frontroll and side roll rows); `design/kits/stance_legs_plan_v1.md` 70-80 (the "wide A" scope);
  `animations/hand/q_rig.py` 110-145 (the Knee box's local-space limit and the socket layout); the vault's
  `56 Field Notes/R6 Leg Poses - Rotate on the Hip and Plant Every Frame.md` 1-20 (your 2026-12-03 step method and the
  bank's 1.3 slide).
- **The v5 geometry** (the hip line's tilt, the hand ceiling, frames 0-3, the crouch bottoms, the get-up routes, the
  backpedal contacts) was worked in scripts in the session scratch (`...\scratchpad\plans_v2
oll_rev5\`), not durable.
- **Not done by this step:** no file other than this one was written in the project, no Studio window was opened,
  nothing was committed. The references are not yet filed in the VFX Reference Library (build step 5).

---

## Revision notes (v2 to v3, 2026-12-11)

1. **Rotation order (4.0, deviations, 14).** v2 said `Body` was Euler `ZYX` with the somersault outermost. `q_rig.py`
   sets `Travel`, `Body` and the feet to `ZXY`, so a tip keyed on `Body` turns about the turned chest's axis and locks at
   90 and 270. Added a one-channel `Roll` control (with the hip place) between `Travel` and `Body`, five proofs, the
   sign, and what to do if a proof fails. Every roll, turn and bank value is restated in those terms.
2. **Key held after the roll (header, 4.6-4.8, 5.6-5.8, 6.5, 9.1 change 7, 11, 15).** v2 placed the whole no-key landing
   on the only clip, so with W/A/D still held the pins skated through the run-off and the fade. Now `TrkT` runs out in
   planted steps on the key-held path through frame 38, `TrkTStop` is the no-key stop, chosen at frame 16 by the speed
   along the travel; the backward pair is `TrkTBack` (stop) and `TrkTBackRun` (S or a key held, backpedalling).
3. **Leg geometry (2.4, 4.1, 4.8, 5.1, 5.7).** v2's crouch (torso 1.92 on a 20-degree leg) and frame-3 legs were
   impossible on rigid 2-stud legs. Every planted key now has its hip height, leg tilts and sole places against the leg
   tops, computed; the crouch is an honest 2.45 with both feet behind the hips; the forward Knee slide is rejected with
   its reason (it moves the leg top sideways on a side-on chest); the "lowest crouch in the game" claim is gone (TrkDash's
   2.14 is lower).
4. **Hip place and reach (4.1-4.4, 4.9, 5.9, 12).** Every `Roll` key gives the hip place relative to the root; frames 1-3
   are redesigned as a pitch-and-kick lunge that the rigid front leg allows; the arm reaches were checked (the stance
   itself slides its arms 0.45-0.6) and a reach-shortfall readout and a 0.6 slide limit were added.
5. **The float and the head (2.4, 4.3-4.4, 5.2-5.3, 12).** v2's body hovered upside down for 5 frames with nothing on
   the floor, because the R6 head would have gone through it. The body now has a contact every frame (shoulder, blade,
   back, hip, seat), with the steep bank and the head's sideways tilt that my check found necessary, and per-frame
   head-clearance targets.
6. **The hard arrival (3.1, 4.8, 5.7).** The stop now comes up past the crouch, drops 0.33 into two plants over 3 frames
   and holds 5 frames before rising; the clips are 44 frames.
7. **The stance and `Legs.bend` (2.3, 8, 11 step 2, 12, question 2).** Measured that the stance's front foot breaks the
   knee rule and that the game bends it about 0.78 studs; made the stance a blocking decision with two options and the
   pass values for each.
8. **A/D yaw (6.3, change 1, 12).** The facing now turns to the roll inside frames 0-3 with a rigid alignment, previewed
   in Blender and checked as a zero yaw rate from frame 3.
9. **Frame 5 and the camera (3.1, 4.2, 4.3).** One consistent frame-5 set, sized for what the behind camera sees (the
   kicked leg's spike, the arms' spread); the candle is a sideways straddle with a measured 30-degree spread check.
10. **The backward push (5.3).** Four frames of posted, skating hands became a one-frame slap (9) and a shove (10).
11. **Feet switch (4.0, 9.2).** The "feet follow the body" switch is built and proved before keying; airborne soles are
    also given in the root's space.
12. **Dead tail (4.8, 5.7).** The exemption is gone; the stops end moving, carrying the stance's breath curve.
13. **Limb roll (4.1, 12).** The rear hand's open roll is spread over frames 1-3 at about 13 a frame.
14. **Back roll frame 1 and the seat (5.1, 5.2).** The front foot lifts on frame 1 and the hips drop over the rear leg;
    the seat contact height is recomputed (about 1.4 with the chest turned 42, not v2's 1.15 or the review's 0.98).
15. **Back roll detail (5.5-5.9).** The rise, hold, step, arms and head are written to the forward clip's level; the
    turn-rate numbers match the chart; the head holds its tuck.
16. **The bombs (0, 2.2, 4.1, 5.1, 8, 9.1 change 12, 15).** The firecracker flick and its question are gone: the bombs
    are agreed and coded (bangs at frames 30, 39, 48); the rear hand drops them at the code's release frame in both
    directions; change 12 asks the bombs session to draw the drop from the animated hand, since the arm cannot reach the
    code's fixed spot.
17. **Candle length (4.3, 5.3).** Four readable candle frames each way (9-12, 7-10).
18. **Overlap pairs and the left arm (4.3, 12).** Every pair on every frame, leg-torso included; the left arm's path is
    stated side by side with the head and torso and no longer crosses the body.
19. **References (deviations, 10, 11 step 5, question 9).** The conflict with the checklist's two lines is named with the
    rule that wins; you are asked to approve the set; filing them in the library is a build step.
20. **Tooling (9.3).** `q_edit.py` exists and is being edited by another session: the Roll lists only its readout
    additions and leaves `seat` unused; bodycheck's and motion_checks' real limits are stated with the changes needed;
    five tools are missing, not six.
21. **Superlatives (3.1-3.3).** Each extreme is argued against its reference (the turn peak 23 inside the Backroll's 25),
    not as a game record; "nothing passes 67" now excludes the old `TrkT` flip it was wrong about.
22. **Head drift (4.3, 5.3).** The head holds while the body turns; no `LIFE` drift.
23. **Set-off jitter (4.1, 6.9, 11).** Which beats survive a frame-4 set-off, a hip place that never decreases from 3 to 4,
    and a shifted preview.
24. **Reference timing (11 step 5).** The Vanilla Loop is mapped beat to beat, not by its first frame.
25. **`smooth.py` (12).** The designed slowdowns are named by frame, with the overlap that keeps them from reading as stops.
26. **Facing rule (9.1 change 3, question 6).** Moved from a code change into a question with its options.
27. **Run-end gate (9.1 change 6).** `runT` attaches `onEnd` only for side `"KitT"`; the backward clips need it or must
    keep that side; spec for the cancel.
28. **Stun in the dive (6.7, 11).** A cancel can come in the dive with latency; that fade is previewed and tested.
29. **Leg-top offsets (2.3, 9.2).** `knee_up` is the measured 0.13 (with 0.03 inward the box cannot hold), not 0.21-0.24.
30. **Baseline (header).** Rechecked against HEAD `a19bf93`, with the bombs commit's numbers.
31. **Spec window (1.2, 9.1 change 11).** `free` between 18.2 and 27.2, and new spec cases for the four clips.
32. **Still share (12).** 0 over the roll's frames; at most 0.3 over the stop clips, which hold by design.
33. **Arm pins (deviations).** The departure from the method's ordering is listed with its reason.
34. **Durable references (11 step 5).** The scratch-only sheets are copied into `study/refs/roll/` with the repo's
    `sheet.sh`; the transcript-only and info-less videos are named.
35. **Other cuts of v2's text:** "the longest thing in the game", "the lowest crouch ever", "the fastest turn on file", the
    "6-stud stretch" claim, the four-frame posted hands and the firecracker question are removed, because each was
    either false on the rig or superseded by your bombs answers.

## Revision notes (v3 to v4, 2026-12-11)

1. **The stance (header, 1.3, 2.3, 4.1, 5.1, 8, 9.1 change 9, 11 step 2, 12, 14, question 2).** v3 was out of date
   with the repository: your stance-legs plan (`f2beda5`, `7c567a0`, `4677e0a`) replaces every kit stance with a wide A,
   keeps it as keyed through `STANCE_OWN_LEGS`, and already has the Trickster's design written (feet about 3 apart, front
   leg 9 out and 5 forward, rear 13 out and 14 forward on a raised heel, sink 0.2). The Roll now waits for that stance;
   v3's option 2 (`lune/bent_stance.luau`, `knee_side` 0.65) is dropped because it keyed the Roll to a pose the game will
   stop showing. Every stance-dependent number is marked and listed, with who re-derives it (the Roll's session, build
   step 2, sent to you in one message before keying). The fallback, if the plan is rejected for the Trickster, is
   restated in `Legs.bend`'s real terms (root space, a 0.6 margin past its 0.15 soft corner, toes straight, no sideways
   lean, inside `kneeLimit`), with the other Trickster clips whose ends must be refitted named.
2. **One channel for every pitch (4.0, 4.7-4.9, 5.7-5.9, 8, 12).** v3 put the lean on `Body` X in 4.0 and on `Roll` in the
   charts, and its frame-44 row said both. Now `Roll` carries all of it and `Body` X holds the stance's constant 1 back
   on every frame; chest pitch = `Roll` past upright plus that 1. Each stop ends at `Roll` exactly 360. The forward
   chart's frame-43 value is corrected to 357.5 (3.5 back), which the last pass had left at 356.5 (4.5 back).
3. **The backward `Roll` column (5.4, 5.7, 5.9).** Recomputed in the backward-positive convention: 341, 339, 338, 337 for
   the chest 18 to 22 forward, 340 at the end of the hold, 362.5 for the 3.5-back settle, 360 at the end. v3's
   "382 - 360 = 22 fwd" (which would have keyed the chest 22 degrees back) and its note are deleted.
4. **The backward sink never toward the enemy (5.7, 5.9, 12).** v3 tilted both legs further over pinned soles, which
   moves the hips toward the enemy against its own check. Now the legs' tilts hold from frame 18 and the sink is the
   ride-up alone; because that ride-up runs along a chest tipped toward the enemy, the hips go down and about 0.11
   back (0 to 0.06 a frame backward is the pass). The blank hip places from frame 18 are filled in, and v3's "settle back
   about 0.6 with the coast" is gone (the coast after 25 is only about 0.1).
5. **Nothing rises with nothing under it (3.1, 4.5, 4.8, 5.5, 5.7, 5.8, 12).** The contact chain now runs unbroken to the
   plants: forward, the seat and the left hand (15), the hand alone pushing (16), the right foot (17); backward, the
   right shin from 14 with the body rocking up over it. The stop's 1.8-stud hop above the crouch is gone: the hips'
   highest is what the planted leg holds. Section 12 gains "some part on the floor every frame until the first plant or
   designed flight" and a rise check on the hips' vertical change, with ballistic flights only.
6. **The run-out as real strides (3.2, 4.7, 5.8, 9.1 change 13, question 11).** v3's back-to-back 4-5-frame contacts with
   a per-step counter-rotation were the "never seen" quick shuffle and the J5 "too much salt" wiggle. Now two and a half
   strides with flights, contacts sized to the root's speed on a 1.3-stud sweep, steps lengthening 6, 10, 12 frames, no
   per-step counter-rotation; the Sprint is 32 frames (not 25), and change 13 starts it in the clip's leg phase at the
   hand-off and plays the fade at the clip's cadence. The phase table comes from `q_bake`.
7. **The stop's steps lift (4.8, 5.7, 12, 13, question 3).** The long step now goes up about 0.6 with the leg bent back
   about 45 degrees and the knee leading (above 0.2 for 7 frames), the second step lifts too. Your 2026-12-03 corrections
   and 2026-12-07 widening are quoted in question 3, and the JKD slide is an option you choose, with the skim exemption
   only if you pick it.
8. **The A/D set-off pivots on the planted foot (0, 6.3, 9.1 change 1, 11, 12).** A plain 90-degree turn of the root
   would have swept the planted left sole about 1.3 studs across the floor. Change 1 now turns the root about that
   sole's world spot (the foot pivots on its ball), and a world skate check runs on the A/D preview's frames 0-3, with a
   centre-turn control expected to fail.
9. **A key pressed after the branch (4.6, 6.5, 9.1 change 14, 11, 12, 13, question 10).** v3 called it the ordinary
   run-off, which would have left the stop's pins skating 1.5-2.5 studs for about 13 frames. Change 14 fades the stop
   clip into the game's locomotion once the speed is 10 or more and rising; accepting the skate is question 10 (the
   references to "question 7" are corrected). Late-key paths are added to `q_track`, the previews and the Studio list.
10. **The outline widens from frame 1 (1.3, 3.1, 3.4, 4.1, 5.1, 12, 9.1 change 12).** v3's bomb drop at the hip made frames
    1-2 narrower from behind. Both arms now go out as they go down (the lead hand swings out past the torso's left edge,
    the rear hand is flung outward to about 2.05 right at the release), the margins over the stance's width are checked
    on each of frames 1, 2 and 3, and change 12 asks the bombs session to draw the drop from the animated hand.
11. **No forward Knee slide (deviations, 2.4, 9.2, 12).** The rig is built with `knee_forward` 0.05, not q_rig's 1.3, and
    the Sockets check passes a forward slide only up to the stance's own plus 0.05.
12. **The crouch from the vault's measured ride-up (deviations, 2.4, 3.1, 4.8, 5.7, 11 step 6, 12, 16, question 4).** The
    "R6 Leg Poses" note is now read and cited: the pros ride the leg tops up 0.33-1.26 (median 0.6) with a real lean. The
    crouch uses a modest 0.40 at its bottom (torso about 2.26), the overlap capped at the planned ride-up plus 0.05 and
    judged from the side; question 4 gives both depths with that evidence; `leg_room.py` runs on every planted key pose
    in step 6 and on the bakes.
13. **Forward stop hip travel (4.8, 4.9, 12).** Re-checked after the ride-up was added: the ride-up along a forward-tipped
    chest pulls the hips back about 0.14 over 19-21, so the right leg now tilts on to about 53 (not 50) to keep the hips'
    world travel forward or zero; the hip places in the chart are recomputed (+0.08, +0.24, +0.14, 0, then about -0.3 at
    the end of the hold), and the travel check's ceiling is 0.3 a frame (frame 19 carries about 0.29).
14. **Baseline (header, 9, 16).** Rechecked against HEAD `2763d0f`: the stance-legs plan's step B findings and step C
   designs (`4677e0a`), the Tempest's K16 legs (`f800161`), `STANCE_OWN_LEGS` still empty, and the hit-cancel rule
   (`43d1122`) leaving the unarmoured Roll cancellable as before. Sections 13 (acceptance) and 14 (unsure) are rewritten to
   match: lifted steps, the push-up, the in-step Sprint hand-off, the late key, the new stance's seams.

## Revision notes (v4 to v5, 2026-12-11)

1. **The `Roll` curve obeys its own ceiling, in one table (new 5.10; 3.1, 4.1, 4.2, 4.7, 4.8, 5.3, 5.4, 4.0, 12).** v4
   broke its 25-a-frame ceiling (forward 300-324-352 on 16-18; backward 170 and 196) and its prose rates disagreed with
   its values. Forward 0-6 is now 0, 12, 28, 44, 61, 78, 96; backward 9-13 is 169, 194, 218, 242, 265; the forward
   frames after 15 depend on the get-up route. Every value and rate is in 5.10, and the Turn check compares the bake to it.
2. **Frames 0-3 re-derived with the hip line's tilt (2.3, 2.4, 4.1, 4.9, 12).** v4's front leg at 49-53 degrees could
   not hold the hips at 1.95, and its hips rose from frame 1 to 2. Now the leg tilts 2, 19, 31 while its knee gives
   (ride-up 0.19 to 0.30) and lets go as the push on 4. The socket, torso and head fall on every frame. The hips'
   centre rises 0.16 only because the hip line tips, which is a new R6 fact in 2.4. Frame 4's hip place is 1.6 so the
   set-off safety holds. The lunge alternative is set out and why it was turned down.
3. **The rise check measures what the eye reads (12, 9.3).** It now reads the torso centre and the planted socket, on
   standing frames and on the get-up. It no longer runs on the lying spans, which the contact checks cover. A new hand
   ceiling row fails a hand "holding" hips above its reach.
4. **No more "kneel" (2.4 "Words", 0, 3.1, 3.4, 4.8, 5.4, 5.5, 5.7, 12, 13, 15).** An R6 leg at 47-68 degrees touches
   the floor only with its toe edge, and v4's `land` with the pin flat put the toe 0.4 under. The landings are now a
   deep two-foot crouch on the toe edges (`land` then `ground`), with legs near equal (forward 51/49, backward 47/47)
   and a -18 to -20 bank onto the back leg so both sockets sit level. "Knee" now means only the leg's top.
5. **`TrkTBackRun` redesigned (5.8, 5.9, 9.1 change 13, 12, 13, question 6).** v4 claimed the knee rule was natural in
   a backpedal, but the body passes back over each foot. Now each foot lands about 37 degrees behind its leg's top on
   its toe edge and lifts by vertical, in contacts of 5, 4 and 3 frames with 2-frame flights. Every frame is charted.
   Change 13 matches the phase when the facing is released, and otherwise loops the backpedal.
6. **The run-out hands the Sprint its upper body (3.2, 4.7, 9.1 change 13, 12, 13, question 11).** Read key by key, the
   Sprint swings its chest about +/-14 and holds one fists-forward arm pose that pumps by sliding. "The Sprint has none
   to blend into" is deleted. The run-out now squares toward 0 by 34, carries the Sprint's chest and head swing from
   28, has the arms in the Sprint's pose by 30, and leans to 37 by 36. Change 13 matches the chest yaw too.
7. **Steps read the way you said on 2026-12-03 (deviations, 2.4, 4.7, 4.8, 5.7, 9.2, 12).** The forward Knee slide is
   back, at most 0.6 and on stepping legs only (`knee_forward` 0.65). On the stop's long step the chest squares to
   about 32 so the slide goes forward. The step lead is stated honestly as 0.8-0.9 in the world, not v4's
   unreachable 1.3, and a Step lead check is added.
8. **Sideways leg leans put to you (2.3, 4.3, 15 question 2c, 11 step 6, 12).** The candle's sideways V depended on my
   reading of your "old rule". It is now question 2(c), with a GameCam pair (sideways V against a fore-and-aft split)
   rendered before any key. The legs passing under after the roll tuck instead of leaning out.
9. **The forward get-up is an open choice (0, 2.4, 3.1, 3.4, 4.4, 4.5 rewritten, 4.7-4.9, 11 step 6a, 12, 14, question
   12).** A hand on the floor can hold the hips only at about 0.8-1.25 there, so v4's 15-17 could not be keyed. Section
   4.5 sets out three routes: R1 rolls up over the heel (recommended, needs your yes on a foot ahead while lying back),
   R2 swings round the side (keeps every rule but drifts sideways), and R3 is the R6 toolbox's leg through the floor.
   A blocking test films all three before any key past 15. Frames after the plant are counted from P.
10. **Smaller.** Build steps 11 and 14 drop the `piece-reviewer` run. I went against the v4 text there for your
    2026-12-11 word that heavy checking is dropped. The sources list the v5 reads.
