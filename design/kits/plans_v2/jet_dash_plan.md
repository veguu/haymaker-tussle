# Jet Dash (`InfT`): the full rebuild plan, for the owner's review (2026-12-11, revised three times the same day)

**What this is.** The plan for the sixth attempt at the Inferno's Q mobility move, the Jet Dash (clip `InfT`, played by
`SpecialController` `play.Combust`, configured as `CombatConfig.Specials.Combust`). It replaces section 2 of
`design/kits/ringout_mobility_anims_v1.md` for this move. Nothing in it is built until you agree it, and it is not even
ready for your agreement until the planning steps of section 14.0 are done (a geometry pass on the rig, posed on the
Inferno's re-posed wide-A stance, the silhouette masks, and a blocking film at real speed made from a quick splined pass of
the key poses): those are planning, not building, and they decide the numbers this text gives as planning estimates. It expands the agreed move and does not invent a different one. Where I go beyond what you
agreed, I say so and it is a proposal.

**Whose words are whose.** Your own words in this plan: "animation lacks oomph, reads like a leaning slide" (J3); all four
Q moves "feel the exact same as the shift dash"; "dash looks super weird, looks so wobbly and shivery. think you went way
too much on the whoe lively thing that it just looks weird. too much salt ruins a dish" (J5, 2026-12-11, recorded in
Field Notes); "go with your suggestions, start the jet dash" (your answer to the old plan, 2026-12-07); your dash note
"leans ~50 deg forward and LOW"; and your rules quoted from CLAUDE.md and the project memory. The move's sentence "Fire
bursts from the hands behind the body and drives it the way the keys point" is from the rework plan (my wording, agreed
with that plan). The acting sentence and "being pushed from behind by its own hands, harder and harder" are mine, from
the old plan's section 2, which you agreed as a whole with "go with your suggestions"; they are marked as mine wherever
they appear.

**Read for it.** The independent review of J5 (`design/kits/plans_v2/research/jet_dash_J5_review.md`), the reference study
(`research/jet_dash_references.md`), the project facts (`research/jet_dash_facts.md`, second pass at commit 86710e7; I
checked again for this third revision at today's HEAD 2763d0f: since 3b311f6, `AnimController.luau` gained
`STANCE_OWN_LEGS` (commit 44c9471) and its lines after 71 moved by 5 to 9, `SpecialController.luau` gained 5 lines at 667
(after everything cited here), and `LiveLegs.luau`, `QClip.luau`, `MovementController.luau`, `DashFx.luau` and
`ClipBuild.luau` did not change; every line number below is today's. I re-read `QClip.luau`, the `free` hand-off in
`AnimController.luau` lines 842-858, `QRunEnded` lines 1391-1407, PlaySwing's run-twin choice lines 1078-1081,
`STANCE_OWN_LEGS`, `WALK_FROM` and the standing block (lines 74-81 and 975-987), the `PreSimulation` call of `LiveLegs` lines
1846-1867, `LiveLegs.luau` lines 256-266, `afterStartup` and `runT` in `SpecialController.luau` lines 211-218 and 486-538, the
"blocked" test in `MovementController.luau` lines 1510-1524, `DashFx.puff` lines 303-315, `ClipBuild.luau` lines 98-110), the
stance legs plan (`design/kits/stance_legs_plan_v1.md`: its steps A and C, the Inferno's leg design in its section 6, and
your answers "Yes, legs first" and "Yes, wide A", 2026-12-11) and the first stance posed by it, the Tempest's K16 (commit
f800161, `animations/hand/tempest_stance_k16.py`),
the Blender method (`design/kits/plans_v2/method_blender_r6.md`), the rig files that now exist
(`animations/hand/q_rig.py`, `q_edit.py`, `q_rig_proofs.py`, section 9.0), the check tools themselves (`smooth.py`,
`knees.py`, `bodycheck.py`), sections 2 and 8 of the old plan, your rules in CLAUDE.md and the project memory (whole body
moves as one, the chest throws the arm, knee in front and foot behind, R6 poses must be possible, movement realistic and
curved, animate a person not a path, learn R6 principles not copy clips, animations must flow, typed poses are not
animation, movesets serve ring-outs, do not jump to extremes). Vault notes used: `56 Field Notes/Ability Kits That Feel the
Same - One Machine, Different Numbers.md` (its last two sections, the lessons from this piece, including your wobble verdict
on J5), `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash", "Jump and landing", "Locomotion cycles"),
`56 Field Notes/Repeat Mistakes Checklist.md` ("Every piece", "Animation"). I searched `56 Field Notes` for Session Reviews
of the same kind of piece: there is none on a dash or a travel clip; the one on Blender-keyed bodies (Cross Burn and
Moonburst, 2026-12-06: a body that "snapped mid-flight" from old keys left after re-keying) is followed through the
method's rule 6.1 (delete the old keys of a re-keyed range, sample every frame).

**Two older lines I read as superseded, and why.** The Repeat Mistakes Checklist still says "keyed in Eclipse" and "the
body started from one real clip, re-timed"; your 2026-12-06 words dropped Eclipse and replaced copying clips with "learn
r6 principles so that we can make our own just from looking at a video". The checklist also says references found by
Claude are not approved, while your later universal word (2026-12-06) is "never ask the owner for a reference; find them
myself". So the references below that I found are used as study material to learn principles from, none is copied, each
is marked "found by me", and (new in this revision) you judge them from pictures, not from my prose: section 14.0 puts
their key stills beside the planned poses.

**Frames.** Everything is at 60 frames a second, counted from the press: clip frame 0 is the frame `PlaySwing` starts
`InfT`. "Root space" means measured on the body itself with the run taken out (the HumanoidRootPart is the origin, the
floor at y = -3, the space `blendclip` and the bakes use). "Behind" means the game camera's view. "Lean" is the torso's
pitch forward from upright in the world; "roll" is positive with the right shoulder up; "tilt" of a leg is its angle from
vertical in the world, positive with the sole behind the leg's top (over 90 the leg points back and up). Heights are
above the floor. Numbers inside sentences are starting values; the geometry pass (14.0) confirms them on the rig and the
posing decides the last digit.

---

## 1. What is wrong now, and how to tell

**What plays in the game today is J5** (commit 432d6c9, `AnimAssetIds.InfT` 91887384269691). Before it, J3 (commit
7944fb3) got your verdict: "animation lacks oomph, reads like a leaning slide". Before that, about all four Q moves: they
"feel the exact same as the shift dash". J5 was built to answer that, the independent reviewer restarted it, and your
own verdict on it (2026-12-11) was that it looks "so wobbly and shivery ... too much salt ruins a dish".

**J3's fault was the shape of the whole move.** My own plan told the body to set off gently and tip further as it sped up,
so the most extreme pose came at the end of the build. The game's Sprint is already a 36 to 40 degree lean with the fists
forward; J3 grew from 30 to 62 degrees, so it was the Sprint leaned further, sliding. Nothing in it visibly drove the body:
the hands sat behind, the legs trailed, the chest tipped a little more each frame. You can tell from the side by covering
the floor: without the floor streaming past, frames 10 and 30 look like the same drawing at two slightly different
angles. From behind it is worse, because a change of pitch from 50 to 60 degrees is foreshortened to almost nothing when
you look along the body (reference study, A1 and A3: what reads from behind is roll, width and how high the feet are,
not pitch).

**J5's fault was that it kept J3 and put the energy in the first eighth of a second.** It added a 3-frame coil, a blast
on the set-off frame and a throw to 67 degrees by frame 9, and that part did have punch. Then from frame 10 to 31 it went
back to J3's outline: the review measured the top of the torso and the head moving under 0.33 studs (in root space) for
22 frames while the body sped from 68 to 140 studs a second, and only 0.09 studs between its two "pushes". Those pushes
were two small hand lifts on an additive layer (0.46 and 0.82 studs) and an 8 degree chest surge, which from the game
camera read as the arms flapping up level with the shoulders. On top, a hand judder every 3 frames on the "life" layer
made it shake: your "wobbly and shivery". How to tell in the game: from behind, between about 0.17 s and 0.5 s after the
press the silhouette does not change at all, it only gets smaller as the view widens, while the hands tremble. In the
data: any window of more than 6 frames in the flight where every part's end stays within half a stud in root space is
the same fault, and any small reversal of a hand's direction every few frames is the shiver.

**J5 also broke both endings.** It held a wall stop in frames 38 to 54, after its `free` marker. The game fades the clip
out over 0.2 s at `free` (`AnimController` `FREE_FADE`) and a Roblox track keeps playing while it fades, so the stop's
frames showed in every normal run: the chest bobbed from 40 to 15.6 and back to 36.8 degrees, the head rose and fell 0.27
studs, and from frame 39 the feet sat under the hips on the floor and skated at body speed. The review saw it at three
different Sprint phases. And a run cut short (`QClip.onRunEnd` returning `"jump"`) set the clip's time straight to frame
38, so hands, feet and legs jumped 2.2 to 2.96 studs in one frame. How to tell: watch any full Jet Dash from the side at
the moment it hands over to the run, and watch one into a wall.

**The smaller faults** (review findings 4 to 10), each of which this plan answers by design and by a named check: feet
landing in front of their knees (51 % of standing frames on the heel; the first stride landing on its heel); feet sliding
while planted in the stop and never planting in the run-off; the left arm inside the left leg by 0.10 to 0.23 studs; the
left leg's top pushed 1.0 to 1.42 studs up the front of the torso for frames 6 to 33; the legs through each other by 0.11
to 0.14; the hands still 0.7 to 0.9 studs in front of the hips at frame 5 when the body sets off; 4 near-stops between
poses (smooth.py, frames 9, 15, 19, 27); and frames 0-4 and 46-54 carrying the stance's own faults.

**And the method was wrong** (finding 7). `animations/hand/jet_dash_blender.py` built the clip from an empty scene out of
typed poses (`pitch=67`), a Python leg solver, handles set by a rule, an overlap table and a formula "life" loop, with no
IK or foot locking, no motion paths, no onion skin and no curve cleanup, and J5 was made by editing J3's script. Your rule
is that the `.blend` is the only source of the motion, keyed with Blender's own tools. Section 9 is that method applied to
this clip.

**The lesson that decides this plan's shape** (Field Notes, this piece): "a punchy start bolted onto the old flight is still
the old flight". So this is a whole new design, beat by beat, built in a fresh file from this plan and the references,
not from J3 or J5. The old files are archived and only ever opened to measure.

**A second lesson this revision adds** (found while checking the first version of this plan against the rig): **on an R6
body the legs' outline is decided by how high the hips are, not by the knee.** The leg is one rigid 2-stud block; its top
(the "knee") can only slide along the torso's own forward axis, and on a torso leaned 68 degrees that axis points 0.93
studs down for every stud of slide. So a body flying low over the floor cannot fold its legs under it with the knee in
front and the foot behind: every slide drives the leg's top toward the floor, and the only legs that fit are legs that
trail. That is exactly how J3 and J5 ended up with trailing legs. The first version of this plan asked for knee drives and
a tuck at hip heights where they cannot exist (section 4.0 shows the arithmetic). The answer is in the hips: where the plan
wants folded legs, the body is lifted (question 1).

---

## 2. What the move is, and who is doing it

**The move, as agreed and built in code.** Press Q. For 0.08 s (frames 0-4) the body stays where it is. On frame 5 (one
frame either side, by Roblox's frame order) the jet sets off at 50 studs a second along the held keys (or the facing),
speeds up by 3.57 studs a second every frame, reaches 135.7 at frame 29 (140 is never reached), drops to the 80 exit speed
on frame 30 and ends on frame 31 having covered 40.0 studs. A and D bend the path by at most 1.5 degrees a frame (39 degrees
in all). Every fighter within 4 studs of the path is shoved aside, at 0.7 times the base until about frame 10, 1.0 at frame
18 and the full 1.3 from frame 26. After the end, momentum carries the body on at 80, easing toward 50 (77 at frame 38, 72
at frame 50 with W held). At frame 38 (`free`) the clip fades into the Sprint over 12 frames. The view widens all through
the build, from 70 to about 89 degrees at frame 29 (standing start), and narrows back to about 80 by frame 50. None of
these numbers change for the animation.

**What the body has to sell** (my sentence from the old plan, agreed with it): being pushed from behind by its own hands,
harder and harder. It is not a run, because the legs are not what drives it. That is what must separate it from the Shift
dash, which has no clip of its own and shows the Sprint at stride up to 1.8.

**The actor (my acting sentence from the old plan, expanded).** "A kickboxer who throws both hands back like he is shoving
off a wall behind him, and is shot forward low with his guard tucked, the push still growing under him. He is pressure: he
goes straight at you, not around." What he feels: hot, eager and in control. He is not surprised by the speed; he is riding
it and asking for more. Each push is a deliberate re-fire: he has to bring a hand back in before he can fire it again, the
way you re-cock a fist, and each fire is harder than the last because he can feel the speed holding him up, so the push
lifts him off the floor a little more each time. Between the second and third push he draws both fists in close along his
back to his temples, into a high guard (the "guard tucked" of the sentence) and hangs for one breath in a ball, legs under him, like a diver
before the entry, then drives everything down and back into the last push and is shot forward flat and low. When the fire
stops he is going far too fast to stop, so he does what a person does when a treadmill is suddenly faster than him: arms
fly out for balance, a foot reaches for the floor, and he runs it off. His head leads the whole way: it is the front-most
part of the body, it moves least of any part in root space while the body works behind it (B2's "fixed point"), and its
face looks down the path ahead of him. On a near-flat R6 body the face is pitched about 26 to 44 degrees down in the
world, because a head tipped back on its torso sinks into it, and even with the neck slid up the tilt is capped at about
30 degrees (section 5, "The head's shape"; 4.3). **The face is the head's target, not its
top:** on an R6 head the top and the face are 90 degrees apart, so with the face 26-44 degrees down the top points 46-64
degrees above the path, never along it (the first revision said "the top of the head points along the path" beside these
face pitches, which no R6 head can do; it is gone everywhere, and the check in section 10 measures the face).

**How big the acting is.** Your rule is that liveliness is exaggerated like an anime, scaled to the move's rung. This is a
kit special, not an M1, so the body may go nearly flat, roll, tuck and stretch. But "do not jump to extremes" holds for
numbers: no pose here is pushed further than the references show (the flattest frame is 74 degrees, A1's flight is about
70; the roll peaks at 22 degrees where A1 rolls visibly but well short of A4's side-lying; the highest the hips rise is
1.3 studs above the stance's, where B2's X-Catapult and A3's coast both carry the body clear of the ground). And your
verdict on J5 sets the other limit: the power comes from the main poses and their timing, never from shaking. There is no
"life" layer in this plan (4.12).

**How it serves the ring-out game.** The Jet Dash is the Inferno's way to close distance or get out of trouble, with a shove
that grows with speed. The body should show that growth honestly: the biggest change of shape (push 3) lands on frames
25-28, exactly where the shove reaches its full 1.3 and the view is at its widest. A fighter watching it come at them should
see the body slam down out of its gathered ball into the flat dart at the moment it is most dangerous.

---

## 3. Where the oomph comes from (and how it differs from everything before)

The references agree on eight sources. Each is placed in the beats below; this is the list to judge the film against.

1. **Dead still, then thrown** (A1, Heroes Battlegrounds' Explosion Hero dash: a guard held still, then nearly flat four
   frames later). Frames 0-4 have no forward wind-up of the hands at all; the hands go straight down and back. The body
   goes from the 10 degree stance to 68 degrees by frame 8.
2. **Each push is a different shape, not the same shape bigger** (A1, A2, B2; the review's core demand). Push 1 is wide
   and low with both hands. Push 2 is one hand, a big overhead sweep, with the body rolling onto its side and lifting. Then
   a high ball, then push 3, which slams the ball down into a flat dart. Four outlines, none of them J3's, and the
   difference between J3, J5, the Sprint and each of them is measured, not asserted (section 10, the outline overlaps).
3. **Reload, then fire** (A2, Blast Catapult: the hand comes in before every blast; B1, Bakugo: the arm sweeps from above
   the shoulder to behind the hip). Before every push after the first, the firing hand visibly comes forward and round
   first, by a different way from the one the push then takes back (out wide for push 2, in close along the body for push 3;
   never up and down one line, which from the game camera is the J5 review's "arms flapping", 4.4-4.7), so the push is a
   hand travelling backwards, never a hand that was already back.
4. **Compact before the push, long at the push** (B2, X-Catapult: "the body straightens like a released spring"). Push 3
   is the clearest: ball, then dart, in two frames. From the side that reads as short-to-long; from behind (where the
   player sits) it reads as tall-to-flat: the ball hangs with its legs under it and its fists closed on its head, the dart is
   a low flat streak with the floor showing under it.
5. **The chest throws the arm, then the jet throws the body** (your settled rule "the chest throws the arm"; C1, the
   jet-suit take-off: the shoulders move first, the hips follow, the legs follow last and swing like pendulums). Every push
   starts in the chest and the firing shoulder one frame before the arm (the shoulder drives back and the arm whips through
   it), the arm is fastest on the fire frame, and then the body is the reaction: its lean surges, its hips drop or rise,
   its legs swing, its feet arrive last.
6. **A quiet beat before the big one** (A3, TSB's jet dive: a long quiet coast, then a one-frame ignition). Frames 20-23
   are the gather: the body slows its changes (never stops; the trough is set in smooth.py's own terms, 4.6) so push 3
   stands out.
7. **The rhythm quickens** (A2: blasts 26, 24, 20, 20 frames apart). The fires are on frames 5, 16 and 25: 11 frames, then
   9. This is the one structural choice I cannot settle on paper: the gaps are under the 10-12 frame spacing at which the
   references' blasts start to blur together, so the blocking film of section 14.0 (a quick splined pass of the key poses,
   at real speed; never stepped keys, which cannot show rhythm or rocking) decides between 5/16/25, 5/15/25 and two pushes
   before this plan is final.
8. **Arriving with speed means stepping out of it** (C2, the Royal Marines' jet-suit landing on a moving deck: the pilot
   runs two or three steps out of the speed, arms out). The jets cut on frame 30, the arms fly out, and the first real
   stride lands on frame 35.

**Silhouette and timing against the Sprint, the Shift dash, J3 and J5:**
- **The Sprint** (and so the Shift dash, which is the Sprint at stride up to 1.8 with the view narrowing): a 36-40 degree
  lean held all the time, fists forward 1.2 to 2.3 studs, legs cycling on the floor every 9 to 13 frames, a yaw of about 17
  degrees each way, leg tops at 1.95-2.45 studs. Its outline from behind is a narrow, upright, rocking shape on its feet.
  The Jet Dash is never in 36-40 degrees during the flight (it passes through that range only on its way to 68 in frames
  4-6, and it returns to it only in the run-off). **No hand is in front of the torso's front face (measured along the
  torso's own forward axis) from frame 4 to frame 29**: the hands are back in pushes 1 to 3 and raised beside the head in
  the reload and the gather, never forward of the chest like the Sprint's; they go forward only when they fly out at the
  cut (30-33) and in the run-off. The first version of this plan said this and then put the left hand 0.8-1.0 studs ahead
  of the face for frames 9-19 and both fists 0.6 forward of the chest in the gather; that contradiction is gone (4.4-4.6).
  The legs never cycle until frame 31, and from frame 6 to 34 neither foot is on the floor while the hips ride 0.3 to 1.3
  studs above the Sprint's.
- **J3**: one lean growing from 30 to 62 degrees, hands held back, legs trailing; one outline for 25 frames.
- **J5**: a throw in frames 3-10, then J3's outline frames 10-31 with two hand lifts and a shiver.
- **This plan**: the most extreme pose of the set-off arrives at frame 8 (push 1, wide and low), a different extreme at 18
  (push 2, tilted, lifted, one foot high), the gathered ball at 22 (the tallest outline, fists closed on the head, legs hanging),
  the slam into the dart at 27 (the flattest and lowest outline, about half the ball's height on screen, rolled the other
  way). The widest frame of the clip is frame 32 (the arms flying out as the jets cut, about 6 studs across). **The dart is
  not narrow**: from behind an R6 body is at least 4 studs wide whenever its arms are beside it (torso 2, each arm 1), and
  with the arms turned out to clear the legs it is about 4.8. So push 3's change is height, roll and where the arms are,
  not width (4.7). Timing: a beat every 9-11 frames, where the Sprint's legs give a beat every 9-13 frames that never
  changes the outline.

**What carries how much (my estimate, to be tested by the masks and the blocking film in 14.0):** most of the read from
behind comes from height and width changes (2, 3, 4, 8), the roll of push 2 and the counter-roll of push 3, and the body
rising and dropping in the frame (the hips go from 1.80 to 3.20 and back to 2.55 studs, which from the game camera moves
the whole body about a tenth of the screen's height); the side view also gets the pitch. The body moving forward of the
root (0.3-0.5 studs at the pushes) is secondary: 0.4 studs away from a camera 12.6 studs off changes the body's size on
screen by about 3 %.

**The widening view works against the late pushes.** At frame 29 the field of view is about 89 degrees against 70 at the
press, so the body is about 29 % smaller on screen (tan 35° / tan 44.5°). That is a reason, not taste, for push 3 being the
biggest change of the three: it has to be about a third bigger just to read the same. The masks of 14.0 are measured twice
for this reason: with a fixed 70-degree lens (the pose change alone) and with the game's widening lens (what the player
sees).

---

## 4. The beats, frame by frame

**The frame map** (supporting the prose; speeds are the game's, standing start; fires provisional until the blocking
film):

| Frames | Speed (studs/s) | Beat | Silhouette from behind |
|---|---|---|---|
| 0 | 0 | the stance (the re-posed InfStance, its own legs, 4.1) | guard, turned 24 degrees, legs in a wide A |
| 1-4 | 0 | the ignition: chest dips and squares, hands down and back | hands spreading low and wide; the legs' A closing from the left |
| 5-8 | 50-61 | push 1, both hands: the throw, extreme at 8 | wide low V, body near flat, legs trailing |
| 9-14 | 64-82 | the settle, the lift begins, the right hand's reload | right arm swinging out wide and round to the head, left arm low back |
| 15-19 | 86-100 | push 2, right hand: the overhead sweep, the roll and the lift, extreme at 18 | tilted diagonal, right foot high above the back |
| 20-23 | 104-114 | the gather: fists closed on the head, legs hanging under, the highest point | narrow tall Y, legs below, the tallest outline |
| 24-28 | 118-132 | push 3, both hands: the slam into the dart, extreme at 27, legs full at 28 | low flat streak, rolled the other way |
| 29-30 | 136, then 80 | the jets cut | arms flying out |
| 31-37 | 80-77 | stepping out of the speed; left foot touches 35, toe-off 36 | widest at 32, then a runner |
| 38 | 77 | `free`: the fade into the Sprint begins | a runner in mid-stride |
| 38-56 | 77-70 | the run-off at the Sprint's cadence for stride 1.36; right foot touches about 47 | a runner |

### 4.0 Where the body is: one absolute table (planning estimates, never keys)

**Why this table exists.** The first version of this plan gave the hips only as changes that added up beat to beat ("rises
0.15", "takes back the rest of its surge", "drops 0.35"), so nobody could say where the hips were, and its leg lines could
not be built (the arithmetic below). Every key pose is now given in absolute numbers: lean, roll, the hip line's height
above the floor and how far it sits forward of the root, and for each leg the Knee slide, the leg's tilt and where its sole
is. These are the values I computed by hand from R6's part sizes (torso 2 x 2 x 1, legs 1 x 2 x 1, the Knee sliding only
along the torso's forward axis, the leg tops held 0.2 up the torso, the re-posed stance's planned sink, 4.1; the script is in my scratch folder,
`plans_v2/jet_geom.py`, planning arithmetic only, never keys). Section 14.0's geometry pass poses each of these once on the
real rig as a probe, reads back the true numbers (hip line, both leg tops, both soles, each sole's lowest corner, each
planted socket error, every limb pair's overlap), and replaces this table with what it reads before you see the plan.
Where a number moves by more than 0.1 studs or 3 degrees, the beat's prose is rewritten to match.

**What the table is, and what it is not (new in the third revision).** It is a planning estimate: arithmetic that says where a
pose will land if the rig and the stance behave as R6's sizes say, so the plan can be checked before anything is posed and the
posed result has something to be compared against. It is never a set of values to type. Your Blender rule is "never compute a
body from formulas or type it as a stream of numbers"; the method's section 2 forbids a script to "hold a pose table; compute a
limb or a body from ... a formula"; and J5 failed on exactly that (the review's finding 7, "poses typed as numbers"). So every
pose, the geometry pass's probes included, is set in Blender by eye, control by control (9.4's order), each change judged on a
render from the game camera, the side and the front and on the readout; on a planted frame `Body` (and the Knee's forward
slide) is moved by eye until the readout's toe error and reach error are under 0.02 and the socket error under 0.05 (method
3.6), wherever that leaves the hips. The readout's numbers are read, never typed back in. When a posed hip height differs from
the table's, the posed one is right: it is written into the journal beside the estimate and the table is corrected from it
(14.0 step 2); a difference is not a failure. A blocking passes on the readouts, the silhouettes against the references and the
beat checks (9.4), never on matching this table.

**The arithmetic that forced it.** On the first version's push 1 (lean 68, hips dropped to about 1.4 studs, the left Knee
slid 0.9-1.1) the leg's top sits 0.4-0.6 studs above the floor; a 2-stud rigid leg hanging from there cannot have its sole
0.9 up and 0.4 behind its top as that version asked: the sole is 2 studs away from the top by definition, so the leg lies
on the floor. In its gather (lean 45, slides 1.0-1.2, "feet together 0.6 to 0.8 above the floor") the legs have to lie
almost flat about 2 studs behind the body: no ball. At its touchdown (lean 46, Knee 0.9, hips dropped 0.25) the leg's top is
about 1.1 up, so a planted sole cannot be 0.3 behind its knee and 0.6 ahead of the socket at once; the leg's reach pulls the
socket about 0.9 off, against the plan's own "socket error under 0.10". The fix is in the hips and the slides:
- **At lean 68 or flatter, a Knee slide costs 0.93 studs of height per stud**, so the flight's slides are 0 to 0.5 and
  only where the hips are high.
- **Folded legs need lifted hips.** A leg hanging near vertical under the body (tilt 15-35 degrees, foot behind its top)
  needs its top about 2.3 studs or more above the floor to keep its sole's lowest corner 0.3 clear; at the gather's lean of
  56 with a 0.5 slide that is a hip line at 3.2, 1.3 studs above the stance's 1.9. At the stance's own hip height a flying
  body can only trail its legs (tilt 60 or more).
- **So the design lifts the body where it wants folded legs and keeps it low where it wants trailing legs.** Push 1 stays
  low (your dash note: "LOW"), both legs trailing at different heights; the reload and push 2 lift it; the gather is the
  highest point; push 3 slams it down again. That rise and fall is also the strongest thing the behind view can see
  (section 3). **This lift is your decision (question 1)**: the other way, the body stays at the stance's height all
  flight, and then every flight frame has trailing legs and the outline drifts back toward J3's.

**How a foot stands on the floor on R6 (new in the second revision, and it decides every planted frame below).** On R6 the
sole is the bottom face of the rigid leg block; there is no ankle. So a leg tilted by any angle and pinned at its sole's
**centre** sinks one edge of the sole under the floor by half a stud times the sine of the tilt (0.14 studs at 16 degrees,
0.07 at 8, 0.27-0.33 at 33-41). The first revision pinned sole centres on tilted legs in five places (the left foot at frame
2, the run-off's touch at 35, the stop's brace at its frames 3-20 and the run twin's drive step) while section 5 promised
no corner below -0.01: both cannot hold. The rule now, with no exception:
- **A planted leg tilted more than 1 degree stands on its toe pivot** (`toe` = 1 on the rig, section 9.0): the sole's front
  edge is pinned on the floor and is the only corner touching it; the heel is up by exactly the leg's tilt. A tilted leg
  with its sole behind its top is a foot on the ball of its foot with the heel raised, which is what every one of these
  moments is in life (pushing off, landing at speed, bracing against a wall).
- **A planted leg within 1 degree of vertical stands flat** on the method's sole-centre pin (`toe` = 0; its lowest corner is
  then at most 0.009 under, inside the floor check's -0.01). In this clip that is no leg at all: the re-posed stance's legs
  lean 10 and 14 degrees out to the sides and 6 and 14 forward (4.1), so both stand on a corner from frame 0.
- **A planted leg that also leans out to the side stands on its front inner corner** (new in the third revision). A leg spread
  out by A degrees lowers the inner edge of its sole by half a stud times the sine of A (0.09 at 10 degrees, 0.12 at 14) and
  raises the outer edge as much; tipped forward as well, its lowest point is the front inner corner. The stance legs plan
  measures its legs this way ("a rigid 1x2x1 leg standing on its lowest edge"), and the Tempest's K16 is posed so that each
  sole's lowest corner touches the floor. So `PIN-Toe` (9.0) sits on the front edge where it is lowest: its centre for a leg
  with no side lean, its inner corner for a leg leaning out (a property `toe_side` on the Foot, 0 the centre, 1 the inner
  corner). The front inner corner is about 2.12 studs from the leg's top (the square root of 2 squared plus a half squared
  twice), where the toe edge's centre is 2.06.
- **No `toe` switch on frame 1:** both stance legs are on their corner pivots from frame 0, so the switch the earlier
  revisions had on frame 1 is gone, and frame 1 has no feet keys.
- **`q_edit.py ground` is never used for this clip.** It raises a sole-centre pin until the lowest corner touches the floor,
  which is right for one frame but moves the contact point sideways along the floor as soon as the tilt changes on the next
  frame (a slide of up to 0.5 x the change in the cosine of the tilt), and its own help says to `seat` the Knee after it,
  which slides the Knee up into the torso (the review's finding 6; the InfT rig cannot do it, section 9.0). The toe pivot
  holds the same contact point while the heel rolls.
- **The hip height on every planted frame is the one that makes the reach exact, and it is found by posing, not by the
  sum.** A leg standing on its toe edge is 2.06 studs from its top to that edge (2.12 to a front inner corner), so once the
  contact and the top's place are known the top's height is fixed by geometry. The rig already holds that geometry (the pin,
  the 2-stud reach, the readout), so on a planted frame `Body` is moved by eye, in the viewport or by single `q_edit` nudges
  each judged on its render, until the readout's toe error and reach error are under 0.02 and the socket error under 0.05
  (method 3.6): the hips end where the leg lets them, and nobody types a height. The square-root sum (height = the square
  root of 4.25, or 4.5 for a corner, minus the top's distance from its contact squared) is only how this plan estimated the
  table, so that the plan could be checked on paper. Where two legs are planted, their Knee slides are chosen by eye so the
  readout shows both reaches met at one hip height (the table's pairs are the estimate of that). A leg that would need the
  hips higher than they are must lift that frame; a leg that would need them lower cannot reach and is not planted.

**The arithmetic's assumptions, to be replaced at the geometry pass.** Side view plus the sideways offsets, R6 sizes, the
stance's guard turn included (each leg's top is half a stud times the sine of the turn ahead of or behind the hip centre).
**The stance is the re-posed `InfStance` of the stance legs plan (4.1), not today's**, and it is not keyed yet, so its contacts
are estimated from its written design (front leg 10 out and 6 forward, rear 14 out and 14 forward with the heel up, both tops
riding 0.2 into the torso, the guard turn kept at today's 24): the right (rear) foot's contact, its front inner corner, about
0.25 studs behind the root and 0.48 right of the centre line (its sole's centre about 0.75 behind and 0.98 right); the left
(front) foot's front inner corner about 0.42 ahead of the root and 0.35 left (its sole's centre about 0.08 behind and 0.85
left). With them the stance's own hip line comes out at 1.90-1.92 by both legs, about where the earlier revisions had it,
because the corner's longer reach (2.12 against the edge's 2.06) and the deeper sink (0.2 against today's 0.13) nearly
cancel; by the same sums the planted rows 2-5 move by 0.01-0.02 studs, so the table keeps them as they were, all estimates.
If the stance as keyed puts the left contact further forward than assumed, the left lifts a frame earlier (on 2); never later
than 3.

**The table** (keys, plus the two in-betweens 3 and 5 that the geometry pass reads back, marked "read"; `P` = planted flat,
`T` = on its toe pivot, `-` = carried; for a carried leg the numbers are Knee slide, tilt, sole centre height (lowest corner);
for a toe-held leg Knee slide, heel lift (= tilt), and the toe edge's place; hip "fwd" is forward of the root along the path;
Knee values are the forward slide in studs on top of the stance's own fixed offset):

| Frame | Lean | Roll | Turn | Hip line height / fwd | Left | Right | Feet |
|---|---|---|---|---|---|---|---|
| 0 | 10 | 0 | +24 | about 1.91 / -0.07 (read from the re-posed stance) | the stance's: 10 out, 6 forward, on its front inner corner | the stance's: 14 out, 14 forward, heel up, on its front inner corner | T T |
| 1 (read, no keys) | about 12 | 0 | about +20 | about 1.91 / about +0.05 | on its corner, still 10 out | on its corner, still 14 out | T T |
| 2 | 18 | 0 | +14 | **1.91** / +0.15 (both reaches exact: 1.91 and 1.92) | Knee 0, heel up about 11, still 10 out, on its stance contact; its **last planted frame** | Knee 0, heel up about 24, still 14 out, on its contact | T T |
| 3 (read) | about 22 | 0 | about +9 | about 1.86 / about +0.30 | carried: Knee 0, tilt 34, about 5 out, lowest corner 0.05 (lifting, swinging back and in) | Knee 0, heel up about 30, 14 out | - T |
| 4 | 26 | 0 | +4 | 1.80 / +0.45 (the right's reach: 1.80) | Knee 0, tilt 42, 0 out, lowest 0.10 | Knee 0, heel up about 36, 14 out, toe error under 0.02 by the readout | - T |
| 5 (read) | about 45 | 0 | about +2 | about 1.79 / about +0.48 | Knee 0, tilt 49, lowest 0.20 | Knee 0, heel up about 38, 14 out; its **last toe frame** (the root has not moved yet) | - T |
| 6 | 58 | 0 | 0 | 1.78 / +0.45 | Knee 0, tilt 56, lowest 0.32 | Knee 0, tilt 54, about 7 out, lowest 0.27 (just lifted, kicking back and swinging in) | - - |
| 8 | 68 | 0 | 0 | 1.80 / +0.35 | 0, 62, 0.91 (0.47) | 0, 78, 1.43 (0.94) | - - |
| 12 | 56 | 2 | 0 | 2.15 / +0.20 | 0, 50, 0.94 (0.56) | 0, 84, 2.02 (1.52) | - - |
| 14 | 56 | 6 | 0 | 2.35 / +0.15 | 0.2, 40, 0.72 (0.40) | 0, 92, 2.49 (1.92) | - - |
| 16 | 57 | 10 | -3 | 2.45 / +0.20 | 0.3, 36 | 0, 98 | - - |
| 18 | 62 | 22 | -8 | 2.70 / +0.30 | 0.4, 33, 0.73 (0.46) | 0, 105, 3.28 (2.28) | - - |
| 22 | 56 | 0 | 0 | 3.20 / +0.05 | 0.5, 15, 0.93 (0.80) | 0.5, 18, 0.96 (0.80) | - - |
| 25 | 62 | -6 | 0 | 3.05 / +0.15 | 0.4, 30, 1.03 (0.78) | 0.4, 34, 1.10 (0.82) | - - |
| 27 | 74 | -14 | 0 | 2.55 / +0.50 | 0, 86, 2.45 (1.95) | 0, 100, 2.93 (2.09) | - - |
| 28 | 74 | -12 | 0 | 2.50 / +0.45 | 0, 92, 2.61 (2.04) | 0, 104, 3.02 (2.05) | - - |
| 30 | 70 | -6 | 0 | 2.45 / +0.30 | 0, 64, 1.62 (1.17) | 0, 96, 2.70 (2.00) | - - |
| 32 | 62 | 0 | 0 | 2.35 / +0.20 | 0.3, 28, 0.38 (0.15) | 0, 80, 2.06 (1.57) | - - |
| 35 | 46 | 0 | **+9** | **2.15** / 0.00 (the left's reach) | Knee 0.3, **on its toe pivot, heel up about 3**: the toe edge lands 0.40 ahead of the leg's top, the sole's centre about 0.1 behind it; touch frame | 0.2, 40, 0.56 (0.24) | T - |
| 36 | 44 | 0 | **+4** | **2.00** / -0.05 (the left's reach after the root's 1.33) | Knee 0.3, the same toe spot in the world, heel up about 38, toe error under 0.01; its last toe frame | 0 (back from 0.2), 34, 0.44 (0.16), swinging forward | T - |
| 38 | 40 | 0 | **-5** | about 2.05 / 0.00 | 0.3, carried, 46-50, lowest 0.2-0.29 (last toe frame 36, carried from 37, trailing) | 0, about 29, 0.40 (0.16), swinging forward; passes under the hips about 43 | - - |

(Turn: positive is the right side back, as the stance's +24; negative is the right shoulder coming forward. From 35 on the
turn follows the Sprint's own phase, which is not a human runner's: in the game's Sprint the shoulder on the side of the
landing foot is forward at each touch (its turn is +8.7 when its left foot lands at its frame 16, -8.8 when its right lands
at frame 0, peaking at +17.5 and -17.1 five frames before each touch), and the fist on that side is the one furthest
forward. The run-off's turns are therefore **+9 at 35 (left touch), +4 at 36, -5 at 38, -15 at 41, -8 at 47 (right
touch), +10 at 51 and +16 at 56**, read from the Sprint at stride 1.36 with clip 35 on Sprint frame 16 (4.10). The first
revision's prose said the opposite, "with the left leg reaching forward the right shoulder comes forward", which is how a
person runs but not how the game's Sprint runs, and the clip blends into the Sprint from 38: an opposite phase there would
swap the arms through each other inside the fade. The table's +10 at 35 was the Sprint's sign; its +6 at 38 was not
(the Sprint is at -5 there). The Sprint's own phase is a question for its own piece (question 8).)

**What the table guarantees, and what it does not.** By the arithmetic: every carried sole's lowest corner is at least
0.05 studs clear on the frame its leg lifts (the left at 3), 0.10 the frame after, 0.20 on 5, 0.25 or more from 6 and 0.3
or more from 7 to 31, except the left foot reaching for the floor at 32 (0.15); no corner of any sole is ever below the
floor, because every tilted planted leg is on its toe pivot; every leg whose sole is lower than its top has the sole's
centre behind the top (knee in front, foot behind); every planted or toe-held frame has a reach error under 0.02. The
first revision's left leg at frames 4-6 had no tilt at frames 4 and 5 and "about 40" at 6, where by the same sums its
lowest corner was 0.005 under the floor while the root moved at 54 studs a second; it now sweeps back from 5 degrees on
its toe at 2 to 34, 42, 49 and 56 on 3, 4, 5 and 6, a flick back as it leaves the floor, then 62 at 8. The table does not
yet know the re-posed stance's leg offsets and contacts as keyed (4.1), the arms, the head, or any overlap between parts: the
geometry pass on the rig measures those and rewrites these rows. Every leg leans out to the side by 2 degrees or less from
frame 8 to the end of `InfT` (4.1).

### 4.1 Frame 0: the stance

**Which stance (rewritten in the third revision).** Frame 0 is the Inferno's stance, **the re-posed `InfStance` of the stance
legs plan** (`design/kits/stance_legs_plan_v1.md`, step C), played with its own legs through `STANCE_OWN_LEGS`: not today's
`InfStance`, and never today's legs as `Legs.bend` corrects them. The earlier revisions built frame 0, every toe spot, the hip
sums, the Knee box and the stop's last pose on "the stance's legs as the game shows them", that is `Legs.bend` of today's
stance. The stance legs plan has since measured what that correction does: it moves the Inferno's front leg's top 1.24 studs
off its hip and turns the leg 37 degrees (its section 1, from `study/masterclass/tools/legs_in_game.py`), the worst of the
eight kits. So the "corrected stance" those revisions copied has its front leg cut off its socket: the Knee box would have
fixed the left leg's top 1.24 studs off the body for the whole clip, and the 0.03-stud hip check, the toe spots and change
5a's no-pop condition were all reckoned on that broken pose. All of that is withdrawn. **The rule now: no frame of these
clips keys, copies or is measured against `Legs.bend`'s legs.** Your answers on the stance legs plan ("Yes, legs first" and
"Yes, wide A", 2026-12-11) settle what the stance becomes, so the old question 3 ("the stance first?") is answered (section
15).

**What the re-posed stance is (its written design; step C is not keyed for the Inferno yet).** Kickboxing, "pressure, close to
the boxer but further forward": the feet about 3 studs apart outside to outside; the front (left) leg 10 degrees out and 6
forward; the rear (right) leg 14 out and 14 forward with its heel up; a stagger of about 0.9; the body sunk 0.2 by riding
both leg tops up into the torso ("never by pushing them out of it"); the chest leaning forward as now; and a loop of about
0.9 s that sways the weight sideways with the feet planted and lifts the front heel lightly as the weight leaves it. Torso,
head and arms as today's `InfStance` frame 0 (a guard leaning 10 degrees, turned 24 degrees right side back, right fist 1.09
studs forward at 3.98 high, left fist 1.90 forward at 3.85 high) unless step C changes them, in which case frame 0 follows
step C. The Tempest's K16 (commit f800161), the first stance posed this way, shows what to expect: each leg aimed a touch
outside its socket, the tops 0.19-0.28 into the torso, each sole's lowest corner on the floor.

**Which version this clip is built on, and when.** The stance legs plan does the Tempest first as your example, then the
other kits one at a time, and each kit joins `STANCE_OWN_LEGS` when its stance is done (its section 6, "How it plays").
This clip's frame 0 and the stop clips' last frames are posed from the Inferno's stance as uploaded and listed: the journal
(9.3) records the commit that put `InfStance` on `STANCE_OWN_LEGS`, its asset id in `AnimAssetIds` and the SHA-256 of the
stance's bake. **Nothing of this clip that touches the floor (frames 0-6 and 32-56, `InfTRun` 0-5, both stop clips) is posed
before then**; the geometry pass's floor rows wait for it too (14.0), while the flight rows (frames 6-31, no foot near the
floor) do not. If the stance changes again after this clip is built, frames 0-6 and the stops' 11-28 are re-posed on it and
re-checked, and the report says so.

**What `STANCE_OWN_LEGS` and `OWN_LEGS` give together at the press (read in the code at 2763d0f).** While the fighter stands
in a listed stance (grounded, under 1.5 studs a second, not dashing: `AnimController` lines 975-987), `stanceLegs` is true and
the `PreSimulation` call passes "own legs" to `LiveLegs` (lines 1846-1867), so each leg's `own` share rises at 12 a second to 1
and stays there (`LiveLegs` lines 256-266): the game shows the stance's keyed legs. At the press `InfT` starts and, being on
`OWN_LEGS` (change 5), keeps "own legs" passed, so `own` simply stays at 1: **from a settled stance the game shows `InfT`'s
keyed legs from its first frame, with no `Legs.bend` in them at all.** That removes the reason the second revision gave for
an instant `own` for `InfT` (the 20-80 % mix of straightened legs on frames 0-3, found on today's stance), so change 5a no
longer touches `InfT` (section 7). Two edge cases remain, both shown by the press preview (section 10, hand-off (d)): a press
within about 5 frames of stopping, when `own` is still rising from the walk and the stance itself is still fading in (the
clip shows the rest of that rise, as the stance would have); and a press at any phase of the stance's 0.9 s loop, where the
2-frame fade blends from the loop's pose of that moment, not from its frame 0 (the feet do not move in the loop; the sway is
about 0.1-0.2 studs and the front heel's lift a few degrees, so the blend should move no contact more than about 0.03 studs,
measured at four loop phases).

**The stance's leg offsets on the rig.** The rig's Knee is the leg's top centre. The re-posed stance's leg tops are read in
the torso's own axes at the geometry pass, from the stance as keyed (never from a Motor6D translation, which sits at the joint
on the leg's outer edge, not at the top's centre: my scratch probe `plans_v2/legtop_stance.py` shows the difference for
today's stance). Per side, the Knee's sideways place and its **vertical place are fixed at the re-posed stance's own values
for the whole clip**. The vertical one is the stance's sink, about 0.2 up into the torso by its design, whatever the keyed
stance really has. The clip never adds to it and never takes from it: it starts and ends on the stance exactly, and no leg
top is ever further into the torso than the stance itself has it (the review's finding 6 was a top pushed 1.0-1.42 studs up
the front of the torso; this is the stance's own sink, your stance design, held constant). The forward slide runs from the
stance's own value to 1.3. A proof checks that frame 0 then matches the keyed stance to 0.01 studs and 0.5 degrees for every
part (9.0).

**The contacts.** The stance's feet, as keyed, are where `InfTStop` and `InfTStopLow` bring the feet back (section 8). Each is
read at the geometry pass as three places: the sole's centre, its toe edge, and its **contact**, the front inner corner on
which a leg leaning out and forward stands (4.0). Until then the estimates of 4.0 hold: the right contact about 0.25 behind the
root and 0.48 right, the left about 0.42 ahead and 0.35 left.

**The legs leave the wide A on the way into the flight (frames 1-8), and come back into it only in the stops.** Your "legs
never lean out to the sides" (2026-12-03) still holds for moves: your "Yes, wide A" lifted it for kit stances only, and walks,
punches and other moves keep it. So the A is the stance's, and the clip's legs travel out of it once, each leg straightening
its side lean as it leaves the floor, never while it stands. The left (front) leg stays 10 out while it is planted (0-2) and
swings in under its socket as it lifts and sweeps back: about 5 out on 3, 0 from 4. The right (rear) leg keeps its 14 out while
its toe drives (0-5), because a planted foot cannot move and the hips do not shift sideways over it, and it swings in as it
kicks back off the floor: about 7 out on 6, 0 from 8. (A sideways shift of the hips onto the drive leg on 3-4, which would
have stood the right leg up before it pushed, was considered and rejected: it is a 0.2-stud out-and-back of the whole body
inside push 1, the kind of give-and-return 4.12 bans.) From frame 8 to the end of `InfT` no leg leans out to the side by more
than 2 degrees. The way back into the A is in the stop clips only (section 8): the feet step out to their stance contacts in
the recoil, so the A opens as the guard closes. Question 3 asks whether this is your reading.

**The stance's other faults.** Today's stance has the right fist 0.16 studs into the head; whether step C keeps it is the
stance's business. Whatever the re-posed stance has shows on frame 0 and in the stops' last frames, the report says so, and no
frame of this clip carries a stance fault into the flight.

A press while walking or running does not start here at all: it fades from the walk or the Sprint. That is `InfTRun`, sections
6.2 and 6.2b.

### 4.2 Frames 1-4: the ignition (the root does not move)

**What it is for.** The tell, and the review's finding 8: the hands must be behind the hips before the body moves on
frame 5. A1 shows an explosion-propelled body needs no wind-up, provided the first blast frame is a big change of shape. So
there is no forward load of the hands (J5's coil loaded them forward and low, which is why they were still in front at
frame 5). The only anticipation is in the body: it dips and squares, like a runner dropping into the blocks for a fraction
of a second.

**The chest leads (frame 1).** The chest starts first, as your rule has it: on frame 1 the chest begins to dip and to square
(the right shoulder coming forward out of the 24-degree guard turn), and the arms are thrown by it, starting one frame later.
Keys: frame 2, lean 18, turn 14, hips at **1.91** and 0.15 forward; frame 4, lean 26, turn 4, hips at 1.80 and 0.45 forward
(the heights are estimates: on these planted frames the hips end where the reach readout puts them, 4.0).
The lean is about the hip line (the `Body` control pivots there), so the chest goes forward and down; the hips move forward
over the feet, they do not swing back. **The hips do not dip while both feet are down** (the first revision had them at 1.86
on frame 2): with both feet planted on their contacts, the reach estimates of 4.0 put the hip line at 1.91 for the right leg and
1.92 for the left on frame 2, so it stays at the stance's height there; on frame 3 the left leg would need 1.93 and the
right 1.86, they cannot both stay down, and the left lifts. The dip (1.91 to 1.80) is therefore on frames 3-4, after the
left foot leaves, carried by the right leg alone rolling onto its toe: the body drops onto the pushing leg, which is the
load before the push. Spacing intent (read back from the spacing chart, not keyed): the chest's dip is even across 1-4, a
little faster on 3-4; the hips' drop is all on 3-4.

**The arms (from frame 2).** Both arms travel from the guard down, out and back in an arc that passes outside the hips, never
down past the legs (J5's left arm went inside the left leg; an arm swung straight down past a leg top crosses it). Key at
frame 4: both hands 0.5 studs behind the hip line, about 2.0 studs above the floor, each 0.5 studs outside the line of its
shoulder, each arm in one line from the shoulder (R6 has no elbow), the arms' ends facing back where the fire will come out.
The breakdown at 3 (the Breakdowner, then nudged) has the hands passing the hips with the arms turned out about 25 degrees,
so the arc stays outside the legs. Spacing intent: slow out of the guard (about 15 % of the hands' travel by frame 2),
fastest on 3-4 (the strike rule: arriving at full speed on the fire frame, never easing in), still moving after 4: the hands
carry on back and up to their furthest at frame 6-7.

**The head.** It follows the chest one frame later and turns with the squaring by about half the chest's turn, one way,
with no overshoot and no return. Relative to the chest it tips up by most of the chest's dip (about 14 of 16 degrees), so
the face stays on the path (its world pitch goes from level to about 2 degrees down): the head is the part that dips least.

**The legs and feet (toe rolls, done by a control, not by per-frame keys).** Both feet start on the floor (the root does not
move until frame 5). In R6 the sole is the bottom of the leg block, so a leg tilted over a planted foot raises its heel and
digs its toe edge in, and a leg leaning out to the side digs its inner edge in (4.0). The re-posed stance's legs do both, so
**both feet are on the toe-pivot control from frame 0, each pinned on its stance contact, the front inner corner** (section
9.0: a pin the foot turns about; with no switch needed, frame 1 has no feet keys). The first version answered the tilted foot
with four hand-set pin keys, one a frame, and the first revision left the left foot on a sole-centre pin with its edge 0.14
under the floor; both are gone. The control is proved before any key: with the heel lifted 0 to 40 degrees and the leg leaning
out 0 to 15, the pinned corner stays on its spot (drift under 0.005 studs) and at floor height (within 0.005), and no corner of
the sole goes below -0.01.
- **The left (front) leg** unloads. By frame 2 the hips have come about 0.22 forward over it, its top has passed its contact
  and its heel is up about 11 degrees (the stance's 6 and about 5 more), still 10 out. Its Knee stays at the stance's own value
  (a forward slide would ask for the hips about 0.1 higher than the right leg allows, 4.0). Frame 2 is its last planted frame
  (`lift` on 2). On 3 it is carried, flicking back as the body drops onto the right leg and **swinging in under its socket as
  it goes**: tilt 34 and about 5 out with its lowest corner 0.05 clear, then 42 and 0 out (0.10 clear) on 4, 49 (0.20) on 5
  and 56 (0.32) on 6, the toe sweeping back under and behind the body, never skimming the floor while it moves (the skate
  check's 0.03). The root is still while it lifts, so there is no socket error and no pop.
- **The right (rear) leg** is the push-off. Its corner holds from frame 0 to its last toe frame 5 (`lift` on 5), the hips
  moving about 0.6 forward over it: the heel at the stance's own angle on 0 (about 14), about 24 at 2, 30 at 3, 36 at 4 and 38
  at 5, the leg **keeping its 14 degrees out the whole time it drives** (the foot cannot move and the hips do not shift
  sideways, 4.1). The hips are posed by eye on 2 and 4 until the readout shows its toe and reach error under 0.02 (4.0); the
  estimates of those heights are 1.91, about 1.86 (3, read), 1.80 and about 1.79 (5, read). The heel's lift is the Foot
  control's own pitch about the pinned corner (9.0), keyed only on the key frames 2 and 4 and read back on 3 and 5; never a
  per-frame foot key. On 6 it is carried at tilt 54 (lowest corner 0.27), kicking back and swinging in, about 7 out; 0 out from
  8.
The tilts and side leans on carried frames (3, 5) are read back after the splining against these values, not keyed.

**Every part acts:** chest dips and squares first, hands sweep, hips go forward over the feet and then drop onto the right
leg, head holds the aim against the dip, left leg rolls onto its toe, unloads and flicks back, right leg loads and rolls onto
its toe.

**From behind:** the guard opens; the shoulders broaden as the body squares; the hands appear low and out at both sides
coming toward the camera. The silhouette goes from a narrow guard to a wide low "A". Below it the legs' own wide A loses its
left side first: the left foot leaves the floor and tucks in under its hip, while the right still slants out to its planted
toe.

### 4.3 Frames 5-8: push 1, both hands, the throw (50 to 61 studs a second)

**What it is for.** The ignition: the first, symmetric blast that throws the whole body into the flight, past the pose it
will settle to, so the start reads as momentum and not a slide (vault, "Dash": the upper body pushed past its travel pose
early, then settled). **How far past:** 68 degrees at frame 8 against the settle's 54-56, about 24 % past. The vault's dash
note says about 45 %, which would be about 80 degrees; I do not use it, because A1's flight is about 70 and your rule is not
to jump to extremes. The dust puff fires on frame 5 (`afterStartup`, 0.08 s); it comes from the attachment `HT_DashFeet`,
which sits on the root's centre line 0.6 studs behind it at floor height (`DashFx.puff`), not at the right foot. The pushing
right toe is about 0.7 studs to the right of it and 0.35 in front: close enough to read as the push-off's dust at real speed,
and moving the puff to the pushing toe is an effects change for later, not part of this body clip (noted for the effects
plan).

**The order (the chest throws the arm, then the jet throws the body).** Frame 4: the chest's lean starts to accelerate and
both shoulders drive back (the arms are thrown by them). Frames 4-5: the arms are at their fastest (the fire is frame 5).
Frames 6-8: the reaction, the body's lean surging to its extreme on 8, the hips dropping and surging forward, the legs
left behind and swinging up last.

**The arms.** Both reach their furthest back on frames 6-7: in one line from the shoulders, pointing back and down, about 35
degrees out from the body's line on each side, the hands about 2.2 studs to each side of the body's centre and 2.4 to 2.6
above the floor (they rise because the chest goes down around them). From frame 7 to 9 the arms **hold their line in the
world** while the chest keeps pitching (they turn relative to the torso to keep pointing back): C1's nozzle principle, "the
pushing limbs stay firm and aimed; the push is shown by the body moving round them". They are not frozen: the chest moving
round them is their motion.

**The chest.** Keys: 4 (26), 6 (58, `BREAKDOWN`), **8 (68, `EXTREME`)**. Spacing intent: about two thirds of the 26-to-68
change has happened by frame 6, the last third in 6-8, arriving at 68 still moving and carrying a little past into the settle
(the pros are still at 26-71 % of their top speed two frames after a peak). The turn is 0 from frame 6. The hips: 1.78 high
and 0.45 forward at 6, 1.80 and 0.35 forward at 8: the body is low over the floor, the hip line under the stance's 1.9 (your
dash note: "leans ~50 deg forward and LOW").

**The head.** It is carried down by the throw one way, with no nod: its tilt up relative to the torso is keyed on the same
keys as the chest (4, 6, 8), a frame behind the chest by the overlap slide (4.11), and grows from about 14 degrees at 4 to
**about 30 at 8**, the cap the head's shape allows with the head slid up its neck (section 5, "The head's shape": a head tipped
back sinks its back edge into the torso, so it rides up its neck 0 to 0.20 studs as it tips, on the same keys; without the
slide the cap would be about 9 degrees). So the face's world pitch goes once from about 2 degrees down at frame 4 to **about
38 degrees down at 8** and stays near there; it never dips further and comes back (the first revision had an 8-degree nod on frame 7 recovered by 9, a
give-and-return of the kind the J5 verdict was about, now removed). The face cannot be level: on a 66-68 degree torso R6
cannot hold it level without the head's back edge entering the torso. **The head's target is its face and its place, not its
top**: with the face 38 degrees down, the top points 52 degrees above the path (the two are 90 degrees apart on an R6 head),
and what makes the head lead is that it is the front-most part and moves least in root space. The GameCam check (10) measures
the face's pitch and asks whether the head reads as aimed from behind.

**The legs: both trail, at different heights.** At this hip height and lean no leg can fold under the body (4.0), so push 1
leaves both legs behind, which is also what a body thrown off its feet does (C1: the legs follow last, like pendulums). The
right leg pushes off: its toe holds through frame 5 (the root has not moved yet on 5) and is released with the `lift` edit;
from 6 it trails and rises, the last link of the chain: tilt 54 at 6 (lowest corner 0.27), 78 at 8 (sole 1.43 up), still
rising to 84 by 12. The left leg, lifted on 3 (4.2), is left behind by the throw and swings back under the body: tilt 56 at 6
(0.32 clear), 62 at 8 (sole 0.91 up, lowest corner 0.47 clear). The difference between them (the right foot half a stud higher, kicked up) keeps the legs from
reading as one trailing block, and each leg is still travelling on frame 8.

**Every part acts:** chest throws the arms, arms fire and aim, chest throws to near flat, hips drop and surge, head is carried
down to its flight aim, right leg pushes off and kicks up, left leg is swept back.

**From behind:** a wide, low V of arms pointing at the camera with the back between them, the body dropping and flattening,
both legs low. The widest flight shape before the cut (about 5.4 studs across by part sizes; the mask measures it). The view
has only begun to widen (72 degrees at frame 8).

### 4.4 Frames 9-14: the settle, the lift begins, and the right hand's reload (64 to 82)

**What it is for.** Three jobs at once. The settle back from the throw (the dash's overshoot returns past its travel pose);
the start of the lift (the fire under him holds him up, the way B2's body is carried clear of the ground between blasts); and
the reload that makes push 2 a new push: the right hand must come up before it can fire again.

**The chest.** Keys: 12 (56, `BREAKDOWN`), 14 (56). The settle comes down from 68 to 56 once and stops there; the first
revision settled 2 degrees past to 54 and came back, a sub-visible give-and-return that only added a reversal to the
lean's rhythm (4.12). The roll starts from
frame 11 (2 degrees at 12, 6 at 14, right shoulder up), because the right shoulder is lifting to throw the right arm up: the
chest leads the reload by a frame. Long, aligned handles: this is a settle, not a hit.

**The hips (the lift begins).** From 1.80 at frame 8 to 2.15 at 12 and 2.35 at 14, coming back from 0.35 to 0.15 forward:
the body rises off the floor about half a stud over six frames while it settles. Spacing intent: the rise starts slow on 9-10
and is even through 11-14, so it reads as being carried up, not jumping.

**The right arm (the reload): out wide and round, never straight up.** Thrown by the rising right shoulder from frame 10:
from back along the side it swings out through the side, away from the body, so that around frame 12 the hand is about 2
studs out to the right of the shoulder at shoulder height (from behind: the arm opening sideways, a change of width), and
then round and in to the cocked place by frame 14: the arm in one line along the torso's up axis, the hand beside and a
little above the right ear, about 0.2 studs outside the head (the head cube of section 5), never across it. On R6 there is no
elbow, so "cocked" is the whole arm raised alongside the head. This is B1's "hand above the shoulder" and B2's "rear gauntlet
up and back above the shoulder" before the blast. Push 2 then brings it back by the other way, down the line of the back
(4.5), so the hand draws an open loop, out wide on the way up and down the middle on the way back, never up and down one line.
Why (new in the third revision): the J5 review read its pushes from the game camera as "the arms flapping up level with the
shoulders", and the second revision raised the arms higher and more often (the right up by the ear at 10-14, down at 15-18,
both up by the head at 19-22, down at 24-27: four vertical swings in about 0.3 s from behind), which is that flapping made
bigger. Frames 13-14 are the reload's slowest (the cock arrives), never a stop: the hips' lift and the right leg's rise carry
the body's speed through (4.6 sets the trough in smooth.py's own terms, and the same rule holds here).

**The left arm (the second nozzle).** It does not come forward. It stays back, low and out behind the left hip, the way it
fired, and drifts out a further 10 degrees, sideways only: it does not rise on the torso, and in the world the roll even
carries it down a little. So the left hand keeps burning low while the right reloads, and only one hand moves up in the
reload (the second revision's 0.3-stud rise of the left hand is removed: two hands rising together is half of J5's flap). (The first version brought it forward as a lead hand 0.8 studs ahead of the face,
which put a hand in front for most of the flight against the move's own sentence, and against section 3.) It starts its drift
one frame after the right arm starts.

**The head.** It follows the chest's settle one frame later, one way: as the lean comes back from 68 to 56 its tilt on the
torso stays at the cap, about 30, so the face comes up with the chest once, from about 38 degrees down to about 26, and holds
there (it does not lift on its own and does not catch). The first revision's "3-degree nod that catches" is removed: 3 degrees on a head
12.6 studs from the camera is about a pixel, and a catch is a give-and-return (4.12).

**The legs (both act).** The right leg, trailing, keeps rising behind as the body lifts: tilt 84 at 12, 92 at 14, its sole
2.0 then 2.5 studs up, at the height of the hip line from the side: a foot coming up behind (A1: "the far knee bends and the
foot comes up behind"; C1: the free legs lag and swing). The left leg starts to come under the body: from tilt 62 at 8 to 50
at 12 and 40 at 14 with its top sliding 0.2 forward (possible now because the hips are higher: sole 0.72 up, 0.4 clear): the
start of the scissor, its foot swinging forward under the hips as the right foot goes up behind.

**From behind:** the right arm swings out wide and round to beside the head, the body tilts a little to its left and rises in
the frame, the left arm stays low and out, the right foot comes up into view behind.

**If the blocking film still reads as flapping** (14.0 step 4; the flap measure, section 10), the remedies in this order, each
tried alone and filmed again: (1) the reload cocks lower, the right arm out to the side at shoulder height instead of by the
ear, so push 2 becomes a sideways sweep from out wide to behind the hip with about half the height on screen; (2) the
gather's fists close at the shoulders, not the temples, and the ball is made by the legs and the body's rise; (3) the
two-push rhythm (section 3, point 7), which removes the reload altogether. The cheapest remedy, the left hand kept low and
still in height through the reload, is already built in (above). The V of push 1 has broken into a one-arm-up, one-arm-down shape.

### 4.5 Frames 15-19: push 2, the right hand, the overhead sweep, the roll and the lift (86 to 100)

**What it is for.** A different push: one hand, a big sweeping arc, and the body rolling away from the hand that fires and
lifting with it (C3's physics: a single off-centre push turns the body; my reading, marked as invention in section 12).

**The order.** Frame 15: the right shoulder drives down and back and the chest's roll accelerates (the chest throws the arm).
Frame 16: the fire, the right arm at its fastest (16-17). Frames 17-19: the reaction, the roll and lean peaking on 18, the
hips lifting, the legs scissoring, the right foot highest on 19.

**The right arm.** From cocked by the ear, the arm whips straight back over the right shoulder blade and down, in the plane
of the back, not out through the side the way it came up, to straight back and a little out behind the right hip by frame 18
(the extreme): B1's "the arm sweeps from above the shoulder to behind the hip as it fires". So the reload went out wide and
the fire comes down the body's own line, and the hand's path seen from behind is an open loop about 1.5 studs across (the
flap measure, section 10). The arm is turned out about 10 degrees all the way down so it passes outside the right leg, which
is up and behind at this moment (tilt 98-105), with at least 0.1 studs clear (checked every frame).

**The chest and hips.** Keys: 16 (lean 57, roll 10, turn -3, hips 2.45 high and 0.20 forward), **18 (lean 62, roll 22, turn
-8, hips 2.70 high and 0.30 forward, `EXTREME`)**. The roll grows to **22 degrees at frame 18** (right shoulder up, the body
rolling onto its left side), the turn brings the right shoulder 8 degrees forward with the arm's throw, the lean goes from 56
to 62, the body surges 0.15 studs forward and rises 0.35. The roll's peak is on 18-19, one frame after the arm's fastest.

**The left arm (reacts).** Still the low nozzle behind the left hip, pushed lower and further out by the roll (from behind it
reaches down toward the floor on the low side). It never comes forward.

**The legs (the scissor, 2-3 frames after the arm).** The right leg kicks back and up: tilt 98 at 16, 105 at 18, its sole
about 3.3 studs up at 18-19, above the hip line from behind. The left leg drives under: Knee slide 0.3 at 16 and 0.4 at 18,
tilt 36 then 33, so its top leads and its sole trails 1.1 studs behind it at 0.73 up (0.46 clear). That is B2's flying
stride, "knee in front, foot behind, while flying", and it is possible here only because the hips are at 2.7 (4.0).

**The head.** It holds its aim against the roll: on the rolled torso it counter-rolls about 15 degrees, keyed on the torso's
own roll keys (16, 18, 22) with the one-frame overlap slide, so in the world it rolls only about 7 degrees with the body and
comes back with it, one way out and one way back, never a separate lag and catch (the first revision's "lags 2 frames, and
catches on frame 19" made the head's world roll go out, snap back and settle: a small wobble on top of the big roll, removed).
Its face stays 26-30 degrees down. The steadiness of the head against the rolling body is the "in control" of the acting.

**From behind:** a tilted shape, lifted in the frame: the back slanting to the left, the right shoulder high, a long diagonal
line of the right arm from the high shoulder down to a hand low behind the right hip, the right foot high above the line of
the back, the left side and the left hand low. Nothing in push 1 looked like this.

### 4.6 Frames 20-23: the gather, the guard tucked (104 to 114)

**What it is for.** The quiet before the biggest push, and the reload of both hands at once. A3: a push reads by contrast
with the frames before it. B2: compact before the push. This is the "ball" before the "dart", and it is the move's "guard
tucked".

**Why it is built this way.** The first version gathered at lean 45 with both fists 0.6 studs forward of the chest and (by
the geometry) the legs trailing: within a few degrees of a Sprint frame (lean 36-40, fists 1.2-2.3 forward), held for 4-5
frames in the middle of the flight. That is the "feel the exact same as the shift dash" risk at the worst moment. So the
gather now keeps the lean at 55 or more, closes the fists on the head (drawn in over the back, 4.6) instead of forward, and lifts the body to its
highest point with the legs hanging under it, which is nothing the Sprint ever shows.

**The chest and hips.** Key 22: **lean 56, roll 0, turn 0, hips 3.20 high and 0.05 forward**: the highest the body goes, 1.3
studs above the stance's hip line. The roll comes back from push 2's 22 to level and carries on, without stopping, into push
3's roll the other way (-6 at 25, -14 at 27): one continuous corkscrew from 18 to 27 with a single turning point at 27, not a
roll that overshoots at 22 and turns twice (the first revision's -4 at 22, "a small overshoot past level", added a sub-visible
reversal inside the biggest alternation of the clip; removed). Spacing intent: the roll's return and the rise are fastest on
19-20, the roll slowest (but moving) on 22-23, the rise arriving at 22. The body draws itself in: the lean comes back from 62 to 56 (never below 55),
the hips come up and back under the chest. The speed keeps building under it and the view keeps widening, so it reads as
gathering, not slowing.

**Both arms (reload; from frame 19, the chest's rise throwing them): forward and in, not up and out.** Each hand comes from
behind its hip **forward along its own side of the body, close in**: the arm turns at the shoulder in the plane of the back
(over the back, the way push 2's arm went down, never out through the side), so from behind the fists travel away from the
camera along the body and close on the head, rather than lifting up and out beside it. By frame 22 both arms lie along the
torso's up axis, slanted in about 10 degrees, each fist beside its temple about 0.2 studs outside the head (the head cube of
section 5) and level with the eyes: a high guard, fists by the temples, the way a kickboxer covers up. In the torso's own axes
no hand is in front of the torso's front face. The arms are the slowest parts on 22-23. Why this route (new in the third
revision): with the reload going out wide (4.4) and the gather coming in close, the two rises differ from each other, and push
3 returns by the other way, out through the sides (4.7), so each hand's gather-and-push is an open loop and never the same line
up and down (the J5 review's "arms flapping"; the flap measure of section 10 checks it).

**The legs (they finish last, on 23-24).** Both legs come under the body and hang: both Knees slide 0.5, the left leg's tilt
goes to 15 and the right's (coming down from its kick) to 18, so both tops lead and both soles hang 0.5-0.6 studs behind them,
about 0.95 studs above the floor (lowest corners 0.8 clear). Relative to the torso's line the legs are folded about 40 degrees
forward: a ball as far as an R6 body can make one with the knee rule kept (a deeper fold would put the soles in front of the
leg tops). This is A3's coasting ball and C1's tuck, and the first version could not have it at its hip height.

**Never a stop, in smooth.py's own terms.** smooth.py counts a stop at any frame that is a local low of the whole body's speed
and under half of the lower of the two highest speeds within 12 frames before and after it (`smooth.py` lines 82-89; the
speeds are in root space, the run taken out). A fixed "some part always moves 0.12 studs a frame" does not satisfy that rule.
So the targets are: **the body's total speed on frames 21-23 at least 0.6 times the lower of push 2's peak (frames 16-18) and
push 3's peak (frames 25-27)**, and the same 0.6 for the reload trough on 13-14 against push 1's and push 2's peaks. What
carries the speed through each trough, by design: at 13-14 the hips' lift (about 0.05 studs a frame), the right foot rising
behind (about 0.12 studs a frame, peaking at 13) and the left leg swinging under (about 0.15 at the sole, peaking at 13-14);
at 21-23 the legs swinging down under the body (the right sole travels about 2.3 studs from 18 to 23, fastest on 20-21, still
about 0.2 a frame on 22-23), the roll's return (fastest 19-20) and the hips' rise (to 22). These are read from the spacing
chart and smooth.py's bars after the splining; if a trough comes out under 0.6 the fix is to move the legs' arrival a frame
later (overlap), not to flatten the arms' slow-in. If the blocking film shows that the gather only reads as a breath with a
deeper quiet, that is question 6 (accepting one named near-stop at frame 22).

**The head.** It stays on the path, the face about 26 degrees down in the world, carried up with the body's rise; it does not
nod (the first revision's 5-degree nod on 22, back by 24, is removed: a breath shown by a head bob is exactly the "lively"
seasoning your J5 verdict rejected, and at this size it is a flicker, not a breath; the gather's breath is the whole body
rising and drawing in). The fists either side of it frame it from behind.

**From behind:** the tallest, most closed outline of the flight: a narrow Y of two arms closed on the head, the body risen in
the frame, the legs hanging below it with the floor visible under the feet. About 4 studs wide by part sizes, the shoulders'
width with the arms raised in (the mask measures it; the first version's "3.6 studs" is below what an R6 body can be with its
arms raised).

### 4.7 Frames 24-28: push 3, both hands, the slam into the dart (118 to 132)

**What it is for.** The biggest push, from the tallest, most gathered shape into the flattest and lowest: B2's "released
spring". It sits on the frames where the shove reaches 1.3 and the view is nearly at its widest, so it is also the most
dangerous moment.

**What R6 can show from behind, and what it cannot.** The first version called the dart "narrow" (3.6 to 2.4 studs). From
behind, an R6 body with its arms beside it is at least 4 studs wide, and with the arms turned out to clear the legs about 4.8,
a little wider than the ball's 4 (4.6). Push 3 cannot narrow. And a dart with arms along the body, legs trailing in line and the body flat is the
J3 outline the review measured, at the climax. So push 3 changes what R6 can change from behind: **height** (from the tallest
outline, arms up and legs hanging, to the lowest and flattest, about half the height on screen: to be measured), **where the
arms are** (from up by the head to down by the hips: the largest arm travel of the clip, about 150 degrees), **roll** (a
corkscrew of 14 degrees the other way from push 2), and **where the legs are** (from hanging below to swung up behind, split
apart vertically). None of these is J3's; the mask overlaps against J3 and J5 (section 10) prove it or fail it.

**The order.** Frame 24: both shoulders drive down and back and the chest's lean starts to fall forward (the chest throws the
arms). Frame 25: the fire, both arms at their fastest (25-26). Frames 26-28: the reaction: the lean and the drop at their
extreme on 27, the legs at full stretch on 28.

**Both arms.** From beside the head they drive down and back in two big arcs **out through the sides** (the other way from the
gather's route over the back, 4.6), past the shoulders, past the hips, and finish pointing back and slightly down from the
shoulders by frame 27 (the extreme), the ends facing back. From behind, the fists open outward from the head and come down
at the sides: each hand's gather and push draw one open loop. Each arm is turned out
about 12 degrees so its hand stays at least 0.3 studs outside the outer face of its leg (an R6 arm laid along a body whose legs
swing back beside it touches them unless it is turned out). Key 25 has the arms passing the shoulders' line; key 27 the
extreme.

**The chest and hips.** Keys: 25 (lean 62, roll -6, hips 3.05 high and 0.15 forward), **27 (lean 74, the flattest frame of the
clip, roll -14, hips 2.55 high and 0.50 forward, `EXTREME`)**, 28 (lean 74, roll -12, hips 2.50, 0.45). The body is shot down
and forward out of the ball: the hips drop 0.65 studs and surge 0.45 forward in three frames, the roll goes 14 degrees the
other way from push 2 (the left shoulder up: A1's roll in the burn). Spacing intent: the shortest outgoing handle out of 22-23
(the spring), most of the drop on 25-26, a slow carry after 27.

**The legs (2-3 frames after the arms).** From hanging under the body they swing back and up at the hips, past the line of
the body: tilt 86 (left) and 100 (right) at 27, 92 and 104 at 28 (full stretch), both soles about 2.5 to 3.0 studs up, the
right half a stud higher than the left: a vertical scissor, not J3's parallel trailing legs. The Knees slide back to 0 on the
way (at this lean a slide would drive the tops down). The feet are the last thing to arrive (C1's order).

**The head.** No nod: its tilt up relative to the torso grows on the same keys as the lean (25, 27) to the cap the head's
shape allows (about 30 degrees with the neck slid 0.20, section 5), a frame behind the chest, so the face goes once from about
26 to **about 44 degrees down in the world** across 25-27 and holds there through 28 (the first revision's "one frame of nod with the spring" on 26 is
removed; a one-frame give-and-return is the kind of key 4.12 bans). With the face 44 down, the head's top points 46 degrees
above the path, not along it. B2's principle, "the head stays fixed, so the eye reads the body extending from the head
backwards", is kept as the head's place: it moves least of any part's end in root space during 25-28 (a measured row of
section 10), while the body slams down and stretches back behind it.

**From behind:** the tall Y collapses into a low, flat, tilted streak: the fists come down from beside the head to low beside
the hips, the body drops in the frame with the floor showing under all of it, the legs come up toward the camera, and the
whole shape corkscrews the other way. The biggest change of outline in the flight, because it has to beat a view that has
shrunk the body by about a quarter. Its widths and heights at 22 and 27 are written here from the masks at the geometry pass.

### 4.8 Frames 29-30: the carry, and the jets cut (136, then 80 on frame 30)

**The carry (28-29).** The dart is not held. The hands give: they drift 0.3 studs apart and 0.2 up as the burst fades (part
of the body's own keys, not a separate layer), the body drifts back 0.15 of its surge, the roll starts to come back, and the
left leg starts to swing down out of the stretch on frame 29. Every part is still travelling.

**The cut (30).** On frame 30 the game drops the speed from 135.7 to 80 in one frame and ends the flight on 31. The body
reacts like a person on a treadmill that has suddenly slowed under them while they lean into it: the chest starts up first
(key 30: lean 70, roll -6, hips 2.45 high and 0.30 forward) and throws the arms out to the sides for balance (C2: "cutting the
thrust throws the arms out to the sides"), from back along the body to out wide and a little forward, hands at shoulder
height, by frame 32 (key: lean 62, roll 0, hips 2.35 and 0.20 forward), the **widest frame of the clip** (about 6 studs across
by part sizes). The legs: the left swings down and forward to reach for the floor (tilt 64 at 30, 28 at 32 with its top slid
0.3, its sole 0.38 up), the right still trailing high (96, then 80). The head keeps its aim and settles one frame after the
chest.

### 4.9 Frames 31-37: stepping out of the speed (80 to 77)

**What it is for.** The arrival with speed is a run, not a stop (C2). The first real stride lands under the hips with the knee
in front of the foot, and the body comes down to the Sprint's own height.

**The chest.** Keys 35 (lean 46, turn **+9**) and 38 (lean 40, turn **-5**): into the Sprint's own range and its own phase.
**The turn follows the game's Sprint, not a human runner** (4.0's note under the table): in the Sprint the shoulder on the
landing foot's side is forward at each touch, so at the left touch (35, which is the Sprint's frame 16) the left shoulder is
forward (+9), and three frames later the turn has swung through square to -5 (the Sprint's frame 20), on its way to -15 at
41. The first revision's prose ("with the left leg reaching forward the right shoulder comes forward") and its table (+10 at
35, +6 at 38) disagreed with each other, and the prose disagreed with the Sprint; the run-off blends into the Sprint from 38,
so its phase is the Sprint's. Spacing intent: the lean comes up fastest on 31-33, as the arms fly out; the turn swings from
0 at 32 to +9 at 35 as the arms come in from wide.

**The left leg (the first stride), worked out from the Sprint's real heights.** The Sprint's leg tops ride 1.95 to 2.45 studs
high. At 80 studs a second the root moves 1.33 studs a frame, and with the knee rule kept (no sole ahead of its top) a 2-stud
rigid leg can only stand on the floor for about one frame before its top has passed 1.3 studs beyond the sole. So the stride is
a touch and a toe-off, not a two-frame plant, and **both frames are on the toe pivot** (4.0: a planted R6 leg tilted more than
1 degree cannot stand on its sole's centre without sinking an edge; the first revision's "lands flat ... tilted 8 degrees" on
a sole-centre pin put its toe edge 0.07 under the floor). **Frame 35**: the left foot lands with the `land` edit on its toe
pivot, nearly flat: the toe edge touches 0.40 studs ahead of the leg's top, the heel 0.10 up (heel lift about 3 degrees), the
sole's centre about 0.1 behind the top, so the knee is in front of the foot. Knee slide 0.3; the hip line at **2.15** and level
with the root, which is the height the reach needs (the leg's top at 2.02, inside the Sprint's 1.95-2.45). **Frame 36**: the
root has moved 1.33 on; the toe pivot holds the toe edge on the same spot in the world while the heel lifts to about 38
degrees, and the hips drop to **2.00** and lag 0.05 behind the root: the reach after the root's 1.33 puts the leg's top at 1.89
(the landing compression the vault asks for, "2-4 frames down", here 0.15 studs in one frame because the foot can stay no
longer); toe error under 0.01 by the sums. Frame 36 is its last toe frame (`lift` on 36). **Frame 37**: carried, trailing at
about 44 degrees with its lowest corner 0.11 clear, 46-50 at 38 (0.2-0.29 clear). Why the toe lands 0.4 ahead of the top and
not under it: landing with the toe under the top (heel up 14) would ask the hips to fall 0.42 studs in the one frame to 36;
landing nearly flat spreads the roll across the two frames and keeps the drop to 0.15. The first version asked for a two-frame
plant with the sole 0.6 ahead of the socket and the Knee slid 0.9; that cannot be built (4.0).

**The right leg.** From trailing high it swings down and forward under the body, its lowest corner kept clear by its tilt, not
by luck: tilt about 40 at 35 (sole's centre 0.56 up, lowest corner 0.24), 34 at 36 with its Knee back at 0 (0.16 clear: at
the hips' landing drop a slid Knee would put this leg 0.2 under the floor), about 29 at 38 (0.16 clear). It passes under the
hips at about 43, where the Sprint's right foot passes (its frames 27-28) and where the hips ride highest between touches
(4.10), so a leg near vertical clears the floor there; knee in front and foot behind throughout, reaching for the touch at 47.
The first revision had it at tilt 25 on 36 and "passing under the hips at 39-40"; by the reach sums a tilt of 25 at 36's hip
height puts its toe edge about 0.2 under the floor.

**The arms.** From out wide at 32 into the Sprint's own arm swing, which keeps both fists forward and swings the fist of the
landing side furthest: by 36 the left fist about 2.2 studs ahead and the right about 1.4 (the Sprint's frame 17: left 2.19,
right 1.38), both at chest height, the arms angled forward and up from the shoulders. The chest's turn throws them (it leads by
a frame).

**The head.** On the path, carried with the chest and the hips' drop as one piece with the torso, its face settling from about
30 degrees down at 32 to the Sprint's own head angle by 38. No separate bob (the first revision's "small bob one frame after the
hips' drop on 36" is removed; the drop itself is the landing's weight).

### 4.10 Frames 38-56: the run-off into the Sprint (the fade is 38-50)

**What it is for.** At `free` (38) the game fades the clip out over 12 frames while the clip keeps playing, and the Sprint
rises underneath. So these frames must **keep running**: no settle, no stop, nothing that belongs to any other ending (the
review's finding 2). They show blended with the Sprint, so they must also agree with the Sprint's phase (section 7, change 6,
pins it).

**The cadence, for the stride the game will really have.** From a standing start the Sprint's stride at frame 38 is 1.36
(`ramp` 1.13 after 0.55 s times 1.2; facts 2.8); after a long run before the press it is up to 1.8. The first version keyed
1.5, a value the game never has there. This version keys the run-off at **1.36**: one Sprint loop (32 authored frames, two
strides) then lasts 23.5 frames, a step every 11.8 frames. The touches: left 35 (above), right **about 47** (key 47 the touch,
toe-off 48), and the next left would come at about 59, after the clip's end. In the Sprint the right foot lands at its frame 0
and the left at its frame 16, so clip frame 35 matches Sprint frame 16 and clip frame 38 matches Sprint frame 16 + 3 x 1.36 =
20.1: **`sprintAt` starts at 20.1/60 = 0.335 s** of the Sprint's track time, and the hand-off preview (section 10) picks the
exact value by comparing the keyed run-off with the Sprint frame by frame (reading, not keying). The pin and its release are
change 6 (section 7): the Sprint is held at 1.36 for the fade and then eased to the game's own stride over 15 frames, so a
press from a long run gets a gradual change of cadence after the fade, not a step change; the films preview that release at
1.8.

**The body.** Keys 41, 47, 51, 56, each set against the Sprint's matching frame (clip frame c is Sprint frame 16 + (c - 35) x
1.36): lean 36-40, the hips lowest one frame after each touch and highest midway between touches (the Sprint's own rise and
fall of about 0.12 studs, its weight, not an added bob), **the turn in the Sprint's own phase: -15 at 41 (the Sprint's frame
24), -8 at 47 (the right touch, the Sprint's frame 0: the right shoulder forward with the right foot landing), +10 at 51 (its
frame 5.7) and +16 at 56 (its frame 12.5)**, the fists both forward 1.2 to 2.3 studs (the Sprint's range) with the landing
side's fist furthest forward a few frames before its foot lands, as the Sprint does it, and the head carried with the torso as
the Sprint carries it (no bob of its own). Every part is posed to sit within about 0.4 studs of the Sprint's matching frame,
part end by part end, so the fade is a blend of two nearly equal poses. **Except the feet:** the Sprint lands its foot 1.05
studs in front of its leg's top (a heel landing, against your knee rule). Ours land behind their tops, on the toe pivot as at
35: the right touch at 47 lands nearly flat with its toe edge 0.4 ahead of its top and the hip line at about 2.10 (the reach
sum at the root's 1.22 studs a frame), rolls to its toe on 48 with the hips at about 1.97, and lifts on 49.

**What really plays from 38 to 50, and what is the clip's own.** At `free` the code sets `swingName` to nil at once
(`AnimController` line 851), so the `PreSimulation` call to `LiveLegs` (lines 1837-1857) passes "own legs" false from that
frame, and `LiveLegs` fades its own correction back in at 7 a second: within about 8.6 frames it is rewriting the blended
clip-plus-Sprint legs wherever the torso is under about 53 degrees, which is the whole run-off (facts, line 375). So frames
38-50 show three things mixed: this clip's legs (weight falling from 1 to 0), the Sprint's legs (rising), and `LiveLegs`'
correction of the mix (rising). The first version's sentence "during the fade the blend sits between the two; after the fade
LiveLegs corrects the Sprint's legs" was wrong. The hand-off preview now models all three (section 10, hand-off (a)). **Only
the left touch at 35-36 is the clip's own.** The right touch at 47 plays at about a quarter weight under the Sprint's feet,
which skate at 24.6 x stride studs a second against a body at 72-77, so the second stride you see in the game is mostly the
Sprint's, faults included, until the Sprint's own heel landing is fixed as its own piece (question 8). Section 16 says so.

**Why the clip ends at 56, not 50.** The fade ends at 50 in a normal run. Six spare frames of running cover a frame or two of
timing slack, and they keep `QClip.spec`'s rule (`seconds x 60 >= free + 12`). These frames only show if the body is under 18
studs a second at `free`, which after a full jet means a stun or a knock (and those cancel the clip anyway). If `free` never
fires (speed under 18), the end rule (`TimePosition >= Length - SwingEndFade`, 0.09 s) fades the clip out from frame 50.6,
into whatever is underneath.

**From behind:** a runner, getting gradually more upright and narrower as it becomes the Sprint. The jet is over.

### 4.11 Overlap: which part leads, by how many frames

Every push starts in the chest (your rule: the chest throws the arm), the arm whips through it and is fastest on the fire
frame, and then the jet's push throws the body as the reaction (C1), from the centre outward: lean and hips, then the legs,
then the feet. Starting offsets (each slide judged on the motion paths and the ghost sheets, never a table in a script):

| Beat (fire frame F) | Leads (F-1) | Fire (F) | +1 | +2 | Last |
|---|---|---|---|---|---|
| Ignition (1-4) | chest dips and squares (1) | arms start (2) | head follows, one way (2-3) | hips forward (2), then drop onto the right leg (3-4) | left foot lifts (last planted 2, carried 3) |
| Push 1 (F = 5) | both shoulders drive back, lean accelerates (4) | both arms fastest (4-5) | lean surges | hips drop; head carried down with the chest, no nod (6-8) | right foot's kick-up highest at 12 |
| Reload (9-14) | right shoulder rises, roll starts (11) | right arm out wide and round to the head (10-14) | left arm drifts out, sideways only | head settles | right foot highest behind at 14 |
| Push 2 (F = 16) | right shoulder drives down, roll accelerates (15) | right arm fastest (16-17) | roll and lean peak (18) | legs scissor | right foot highest at 19 |
| Gather (19-23) | chest rises and draws in (19) | both arms forward and in over the back (19-22) | roll returns | legs come under | soles hang by 23-24 |
| Push 3 (F = 25) | both shoulders drive down, lean falls (24) | both arms fastest (25-26) | hips drop and surge | legs swing back | legs full at 28 |
| Cut (30) | chest starts up (30) | arms fly out (30-32) | head settles | left leg reaches | left foot down at 35 |

### 4.12 No life layer

The first version had a `LIFE` track: one-frame gives of 3-4 degrees, a hand shiver, a 0.1-stud foot drift. Two things kill
it. Your verdict on J5: "so wobbly and shivery ... too much salt ruins a dish", recorded in Field Notes as "secondary motion is
seasoning, only where a beat needs it; power comes from the main poses and their timing, never from shaking". And the sizes:
at 12.6 studs from a camera with a 75-89 degree view, 0.1 studs and 3 degrees on a hand are about a pixel, so they cannot be
seen, while one-frame give-and-return keys make kinks for smooth.py and `flowcopy.jerk`. So every motion in this clip is on the
one body action, part of a beat, and big enough to see: the hands' drift in the carry (0.3 studs over two frames) and the
trailing legs' rise after each push (a stud or more over 4-6 frames) are already in the beats. The "mute test" of the first
version becomes simpler: there is nothing to mute, and the wobble check (section 10) guards against any reversal that looks like
a shiver.

**The same rule inside the beats (second revision).** Removing the life track was not enough: the first revision still wrote
the same kind of keys into the beats themselves, each small and each a give-and-return: an 8-degree head nod on frame 7
recovered by 9 (4.3), a 3-degree catching nod in the settle (4.4), a head roll that lagged 2 frames and caught on 19 (4.5), a
5-degree nod on 22 and a roll overshoot to -4 past level (4.6), a one-frame nod on 26 (4.7), a head bob on 36 (4.9), and a
2-degree settle past 56 to 54 on frame 12 (4.4). Each is gone; where the head had a nod it now moves one way on the chest's own
keys a frame behind the chest (overlap, never a return), and the settle and the gather arrive without overshooting. **The rule
for every key in this clip: a motion that goes out and comes back within 4 frames is either a named beat (a push's surge and
its carry) or it is not keyed; and nothing under 5 degrees or 0.2 studs is keyed on its own at all.**

**The bigger risk: the whole body rocking.** Wobble is not only small shivers. The beats alternate on purpose (each push surges
the lean and draws it back; push 2 rolls one way and push 3 the other), and alternation at this rate can read as a body
rocking back and forth, the same "wobbly" at a larger size. Counted on the keys after the fixes above: the lean turns round 5
times between frames 5 and 31 (peaks at 8, 18 and 27-28, low points at 12-14 and 22), with swings of 12, 6, 6, 18 and 12
degrees: about 11.5 turnings a second, each one a push or the draw-back before it. The roll turns round twice (+22 at 18,
-14 at 27), one continuous corkscrew between them. The hips rise once (1.80 to 3.20 over frames 8-22) and fall once (to 2.50
by 28). The Sprint, for comparison, turns its lean round about 10 times a second but by only 4 degrees, and its turn about 5
times a second by 17 each way (at stride 1.36). Whether 5 big turnings in 0.43 s read as power or as rocking cannot be settled on paper, so it is
measured and judged twice before the build (section 10, "rocking"; section 14.0, step 4: the blocking film, made from a quick
splined pass of the key poses, is judged at real speed against your J5 words, "wobbly and shivery ... too much salt ruins a
dish", by me and by the reviewer blind). The turnings counted above are the keys' intent only; the rocking table is computed
on the splined pass, where the in-betweens exist. On stepped keys it would read nothing: every part holds between keys and
pops at them, so no velocity ever changes sign, and a stepped film always looks jerky whatever the poses. **If it
reads as rocking, the remedies in this order, each one tried alone on the splined pass and filmed again:** (1) push 3 keeps the body level instead
of rolling it -14 the other way (its change stays height, arms and legs, 4.7), which removes the biggest side-to-side swing;
(2) the gather's draw-back of the lean is halved (62 to 59 at 22 instead of 56), which removes one forward-back turning;
(3) the fire rhythm goes to two pushes (the third option of section 3's point 7). Not by damping every curve, which would
bring back J3's held outline.

---

## 5. Feet, knees and limbs: where everything is, every beat

**The feet, beat by beat.** (Every planted frame names how the foot stands: flat on its sole-centre pin only for a leg within
1 degree of vertical, otherwise on its toe pivot, 4.0. `q_edit.py ground` is not used.)
- Frame 0: both on the re-posed stance's contacts (4.1), as it stands them: each on its front inner corner, the left 10 out
  and 6 forward, the right 14 out and 14 forward with its heel up.
- Frame 1: no feet keys; both stay on their corner pivots from frame 0 (4.0), still in the A.
- Frame 2: both on their corners; the left heel up about 11 degrees, still 10 out (its last planted frame, `lift` on 2), the
  right about 24, still 14 out; the hips where the readout shows both reaches met (about 1.91 by the estimate).
- Frame 3: the left carried, lowest corner 0.05 clear, sweeping back and in (tilt 34, about 5 out); the right on its corner,
  heel about 30, 14 out.
- Frame 4: the left 0.10 clear (tilt 42). The right on its toe, heel up about 36, toe error 0.00 by the sums; hips 1.80.
- Frame 5: the right toe still on its spot (the root has not moved yet), heel up about 38, toe error under 0.02. Its last toe
  frame: the `lift` edit. The left 0.20 clear (tilt 49).
- Frame 6: both carried: the right 0.27 clear (tilt 54, just off its toe, kicking back and swinging in from its 14 out), the
  left 0.32 (tilt 56, under its socket).
- Frames 7-34: no foot touches anything. Every carried sole's lowest corner is at least 0.3 studs above the floor on every
  flight frame from 7 to 31 (the table in 4.0; the skate check flags any unplanted sole within 0.03 of the floor while it
  moves), and at least 0.1 on 32-34 where the left foot reaches down.
- Frame 35: the left lands with the `land` edit **on its toe pivot**, nearly flat: toe edge 0.40 ahead of its top, heel 0.10
  up, sole's centre 0.1 behind the top; hips 2.15, the height its reach needs; reach error under 0.02.
- Frame 36: the left on the same toe spot, heel up about 38, toe error under 0.01, hips 2.00. Its last toe frame (`lift`).
- Frame 47: the right touches the same way (toe pivot, nearly flat, hips about 2.10), rolls to its toe on 48 (hips about
  1.97), lifts on 49. It plays at about a quarter weight.
Each lift is done with the method's `lift` edit (snap the foot to where the pin holds it, then release) and each landing with
`land` (snap the foot control onto the sole, put the pin there, then plant; with `toe` = 1 the pin goes on the toe edge), so
no switch frame moves a sole or a leg top further than the run's own step plus 0.05 studs. `InfTStop`'s, `InfTStopLow`'s and
`InfTRun`'s planted frames are listed the same way in sections 8 and 6.2.

**No foot slides while planted, none goes under the floor.** Planted soles and pinned toes are held in the world, measured to
0.0000 studs on planted frames by the rig proofs. The floor is checked on every frame from every corner of every sole (never
below -0.01), which holds only because no tilted planted leg is ever pinned at its sole's centre (4.0).

**Knee in front, foot behind, every frame.** The knee is the top of the leg. At the touch (35) the sole's centre is 0.1 studs behind its
top (the toe edge ahead of it, the heel 0.10 up); on the toe frames (2-5, 36) the sole's centre is well behind its top (the heel is up). In the flight every leg whose sole is
lower than its top has the sole behind the top (table 4.0); legs above horizontal (tilt over 90, the kicked-up right leg and the
dart) point back and up, which is the rule's own direction. `knees.py` checks only frames with the torso tipped 41.4 degrees or
less, the leg tipped under about 69.5 degrees and the sole within 0.4 studs of the floor (its `ahead()` function), which here
is only frames 0-4 and 37-56; so a new world check in `q_checks.py` (section 10) measures every frame, flight included.

**No leg top pushed into the torso beyond the stance's own.** On the InfT rig (section 9.0) each Knee's sideways and vertical
places are fixed at the re-posed stance's own values for the whole clip, and it slides only forward, from the stance's own
value to 1.3. The vertical value is the stance's sink, about 0.2 up into the torso by its design (read at the geometry pass):
the R6 way the stance shows a bent knee, your stance design, held constant, so the clip never pushes a leg top further in than
the stance has it and never pulls it out (which would pop at frame 0). The earlier revisions' "the clip never adds a millimetre
up into the torso" is replaced by that, because it clashed with the stance's own sink. The rig `q_rig.py` builds by default
would allow 0.8 studs up into the torso (`knee_up=0.8`), and `q_edit.py` has a `seat` command that slides a Knee up "until
the planted leg meets its foot": both are exactly the review's finding 6, and neither is used for this clip (the InfT build
fixes the vertical channel at the stance's value, and a proof fails if any Knee can move from it). What can still put a leg
further into the torso is the leg turning at the hip: a leg folded 40 degrees forward of the torso's line (the gather) tips
the back edge of its top face up by up to 0.3 studs. That is measured every frame as a leg-torso pair (section 10), with the
limit at the deeper of the re-posed stance's own leg-into-torso depth and the Sprint's own, both measured by the same code,
never deeper.

**No limb through another.** The places where it could happen, and what the design does about each:
- frames 2-4, the arms swinging down past the hips: they arc outward (25-35 degrees out), not down past the leg tops;
- frames 10-14, the right arm's reload: out through the side and round, never across the head; frames 19-22, both arms
  coming forward over the back and closing on the head: the fists end about 0.2 studs outside the head cube (below), never
  touching it;
- frames 16-18, the right arm sweeping past the right hip: it passes outside, while the right leg is up and behind;
- frames 20-24, the legs hanging under the body: both tops slid 0.5 and the legs nearly parallel, never turned into each other;
- frames 25-28, the arms along the body while the legs swing back beside them: arms turned out 12 degrees, hands at least 0.3
  studs outside the legs;
- frames 7-30, the head on a steeply pitched torso: its tilt back on the torso is capped by the head's shape, with the neck
  slid up as it tips (below);
- frames 31-56, the arms pumping past the legs and the legs passing each other: toes straight ahead, no leg turned into the
  other.
Every pair is measured every frame by `q_checks.py`, including the pairs the older tools leave out (section 10: `bodycheck.py`
and the `q_edit.py` readout measure arm-arm, arm-head, arm-leg and leg-leg only, and stay silent under 0.12-0.15 studs). Pass:
arm into leg, leg into leg and arm into head 0.05 studs or less; head into torso no deeper than the re-posed stance's own plus
0.10 (below); arms into the torso no deeper than the Sprint's own 0.50; legs into the torso no deeper than the deeper of the
stance's own and the Sprint's own (measured).

**The head's shape, and how far it can tip back (new in the third revision).** The earlier revisions tilted the head back about
40 degrees on the torso at frame 8 and 38 at 27, called that "the largest head-on-torso angle the overlap check allows", and set
the pass at "head into torso 0", without saying what shape the check gives the head. Those cannot all hold. The head turns at
the neck, in the middle of the torso's top face, and a back tilt swings its back-bottom edge down into the torso: with the
2 x 1 x 1 Head part as a box, by half a stud times the sine of the tilt (0.32 at 40 degrees), so the only tilt "0" allows is 0;
with the project's own model of the visible head, `study/masterclass/tools/act.py`'s 1.2-stud cube on the head's centre (its
`SIZE`, the shape its arm-head pairs already use), the head sits 0.10 into the torso when upright and 0.42 at a 40-degree tilt.
Either way 40 degrees fails, and the only tilt the old "0" allows would have the face looking at the floor, 66-74 degrees down.
So, decided here:
- **The shape:** `act.py`'s 1.2-stud cube for every head pair (head-torso and arm-head), never the 2 x 1 x 1 Head part, whose
  2-stud width is not what anyone sees.
- **The limit:** head into torso no deeper than the re-posed stance's own depth, measured with the cube at frame 0 (about 0.10
  for an upright head), plus 0.10: a tenth of a stud more than the stance already shows, about a pixel at 12.6 studs.
- **The neck slide:** on that limit alone the cap is about 9 degrees (my scratch sums, `plans_v2/jet_rev3/head_sat.py`, the
  separating-axis depth of the cube against the torso), which would leave the face 59 degrees down at push 1. So the head may
  also slide up its neck along the torso's up axis, 0 to 0.20 studs, keyed on the head's own keys and growing with its tilt
  (no slide without tilt; the InfT wrapper unlocks that one channel in a box, 9.0): a head that rises as it tips back, the way a
  neck extends, and your "R6: aesthetics over anatomy" (slide parts where it looks more real, never at random). By the same sums
  the cap is then **about 30 degrees** (31 at a 0.20 slide, 22 at 0.10; sliding forward or back does not help). The slide never
  shows from behind, where the head covers it; from the side it opens a wedge under the chin of up to about 0.4 studs at the
  cap, judged in the side renders (if it reads as a head coming off its body, the slide drops to 0.10 and the cap to about 22).
- **What that gives the face:** its world pitch is about the lean less the tilt, so with the 30-degree cap the face is about 38
  degrees down at push 1 (lean 68), 26-32 in the settle, push 2 and the gather (56-62), 44 at push 3 (74) and 40 at the cut
  (70): **20 to 45 degrees down on every flight frame from 8 to 30**, the range the head check now uses (section 10). The
  geometry pass measures the stance's own head depth and tilt, and the cap on the rig, and resets the cap and this range from
  them before you see the plan.

**R6 poses must be possible.** Every pose is one body: the hips and chest face nearly the same way (the largest twist between
them is push 2's 8-degree turn with a 22-degree roll, which is the whole body rolling, not two halves), the feet are under their
own hips when they touch, the hands never pass the middle of the chest.

---

## 6. Every case the code allows

**6.1 Floor, forward, from standing** (under 1.5 studs a second, in the stance). Sections 4.1-4.10, unchanged.

**6.2 Pressed while running (the usual case for a mobility move): the run twin `InfTRun`.**

*What happens today.* The clip fades in over 2 frames from the Sprint (lean 36-40, fists forward, a foot up to 1.56 studs off
the floor) to frame 0's stance: a pop of up to about 2 studs, and then the stance's planted feet are carried along at the run's
speed by the moving root, so they skate for 5 frames. The code already picks `<clip>Run` by itself when the body is moving at 18
studs a second or more and such a track exists (`AnimController` lines 1078-1081), so a run twin is the answer, and the usual
case gets the same care as the standing one.

*How it is made.* In Blender it is not a copy: an override strip on the NLA (its own short action, influence 1 until frame 5,
falling to 0 by frame 9) over the `InfT` action, baked as its own clip, so any later change to `InfT`'s flight carries into
`InfTRun`. Proposed fade-in for it: 4 frames instead of 2 (change 8; the previews choose 2, 3 or 4).

*Its frame 0.* A Sprint passing pose: lean 38, the legs near passing under the hips (one foot just leaving the floor behind,
the other swinging under), fists forward at the Sprint's middle of range, turn 0. It is the pose every Sprint phase is closest
to on average, so the fade-in moves the parts least.

*Beat by beat, for each group of Sprint phases at the press.* The Sprint lands its right foot at its frame 0 and its left at 16.
The four groups: (a) right foot just landed (Sprint 0-7), (b) right foot pushing off, left swinging through (8-15), (c) left
foot just landed (16-23), (d) left pushing off, right swinging through (24-31). The fade-in (4 frames) carries each group into
the same frames 1-4, so frames 1-4 are designed once, and what differs by group is only where the legs come from:
- **Frames 1-3, the pull-up (the anticipation from a run).** From a run the body is already leaning 38, so a throw to the same
  68 would be only 30 degrees, half the standing throw, and push 1 would lose its punch where most presses happen. So the
  running start gets its own anticipation: **the chest pulls up out of the run's lean to 28 degrees by frame 3** (the runner
  rearing up for a fraction of a second, the way a long jumper rises on the board) while the hips stay at about the Sprint's
  height (about 1.96 on 3) and then drop 0.2 onto the drive leg's strike on frame 4 (to 1.75): the load arrives with the
  strike, because a leg reaching down for the floor from hips already at 1.75 would have to be a stud behind the body to clear
  it (the legs bullet below). Then push 1 throws from 28 to 68: a 40-degree throw, two thirds of the
  standing one, plus the arms' bigger arc below. The chest leads, frame 1.
- **The hands (frames 1-4): the biggest arm arc of the set-off.** From the Sprint's fists 1.2 to 2.3 studs forward to 0.5
  behind the hip line by frame 4: each hand travels about 3 to 3.5 studs along an arc that goes down and out (turned out 25-30
  degrees at the bottom, frame 2-3, where it passes the hip), about 0.8 studs a frame at its fastest on 3-4. From behind, the
  fists drop out of the runner's chest and appear low at both sides: the same tell as from standing, bigger. The arm path is
  checked against the legs every frame of every group's fade (the running legs are where the standing legs are not).
- **The legs (frames 1-5), the drive step: a one-frame toe strike on frame 4, the same in every group and at every speed.**
  *Why not the first revision's two-frame toe (3-5).* It cannot be built. In a clip baked in root space a planted foot moves
  back under the body at the root's own speed, so its leg's top passes over it by the root's step every frame: 0.30 studs a
  frame at 18 studs a second, 0.50 at 30, 0.83 at 50. A leg on its toe edge is always 2.06 studs from its top to that edge, so
  the top's height is fixed by how far it has passed the toe: with the toe landing under the top (the top's height then
  2.06), one frame later the top must be at 2.04, 2.00 or 1.89 high (at 18, 30, 50), two frames later at 1.97, 1.80 or 1.21,
  three frames later at 1.85, 1.41 or nothing (the leg cannot reach). With the hips held near 1.75 as the first revision had
  them, the leg's top is at about 1.77, and a leg standing on its toe at that height has exactly one place for its toe, 1.06
  studs behind the top: it can touch there for one frame and no longer. At 50 the first revision's "toe holds two frames (3-5)"
  needed the top 1.86 studs past the toe by frame 5, where no 2-stud leg reaches the floor. And there is a second limit that
  no hip height removes: one baked clip plays at every running speed from 18 up, but a foot can only stay planted without
  sliding at the one speed it was keyed for; held two frames, it skids 0.33 studs forward at 50 if keyed at 30, or 0.2 back at
  18. **A contact one frame long cannot slide at any speed**, so that is the design.
  *The strike, beat by beat (2D sums; the geometry pass confirms them on the rig at 18, 30 and 50, 14.0).*
  **Frame 3:** the chest at the top of its pull-up (lean 28-29), the hips still at about the Sprint's height (1.96, 0.25
  forward of the root), the right foot reaching down and back to meet the floor: Knee 0.2, tilt about 40, toe edge about 0.40
  behind the root and 0.12 above the floor (lowest corner 0.12: it is moving fast, and the skate check needs more than 0.03).
  **Frame 4, the strike (`land` and `lift` on the same frame: one planted frame, on the toe pivot):** the hips drop onto it, to
  **1.75** and 0.30 forward (the Sprint's hips are 1.85-2.30, so this is the load the pull-up promised, arriving on the strike,
  not before it), lean about 32, Knee 0.2; the toe edge on the floor about 1.08 studs behind the leg's top (at about 0.54
  behind the root), the heel up about 46 degrees, the sole's centre well behind the top (knee in front, foot behind): a
  sprinter's drive position, the leg slanted back under a body falling forward over it. Its reach error 0.00 by the sums.
  **Frame 5:** the toe kicked back off the floor as push 1 fires: tilt about 65, the toe edge about 1.0 behind the root and
  0.42 up, the hips beginning to rise and surge with the throw (1.76, 0.35 forward, lean about 42). **From 6** it is `InfT`'s
  trailing right leg.
  In root space the toe moves only backwards across 3-4-5 (from 0.40 to 0.54 to 1.0 behind the root). In the world it still
  meets the floor moving forward, by the root's step less 0.14 over the frame before the strike (about 0.16 studs at 18, 0.36
  at 30, 0.7 at 50), and leaves it by the root's step less 0.48 (0.18 backward at 18, nearly still at 30, 0.35 forward at
  50). One frame on the floor shows no slide; the previews report these world speeds of the toe on 3 and 5 at each speed so
  you judge them from the film, and if the approach reads as a skid at 50, the frame-3 reach moves further back (the hips on 3
  a little higher, about 2.0) so the toe's root-space travel into the strike grows.
  **The left leg** never folds forward here: at the strike's hip height (1.75) a left leg with its knee driven forward (the
  first revision's "Knee slide 0.3, tilt 30") would stand 0.02 studs inside the floor. It is swept back off whatever the
  Sprint had it doing and trails, Knee 0: tilt about 42 on 3 (lowest corner 0.25), 53 on 4 (0.25), 55 on 5 (0.30), joining
  `InfT`'s trailing left leg at 6. So both legs end the strike swept back, one kicking off the floor and one trailing, which is
  the same pair of legs the standing start has at 6.
  **By group,** what differs is only where the legs come from during the fade (1-3): in (a) the right foot has just landed
  ahead and slides back under the hips at fading weight on 1-2 (the Sprint's own skate) before it lifts to reach for the strike;
  in (b) it has just pushed off behind and swings down to strike; in (c) it is swinging forward and comes down early; in (d) it
  is passing under and reaches back. The left leg in each group is the Sprint's other leg, swept back by 3.
  **The game's legs on these frames.** With change 5a the run twin's `own` share rises with its 4-frame fade-in (15 a second),
  so it reaches 1 by frame 3 or 4 and the strike shows as keyed; on frames 1-3 `Legs.bend` still acts on the blend at 75, 50
  and 25 %, as it acts on the Sprint today, so the drive leg's reach on 1-3 is what the preview of section 10, hand-off (d),
  shows, not what Blender shows. If the preview shows the strike itself moved, the strike moves to frame 5 with the hips
  keyed for it there.
- **The head:** on the path, following the chest's pull-up and its throw a frame later, one way each, no nod or catch (4.12).
- **From frame 5 it is `InfT`** (the override's influence falls to 0 by 9), so push 1's extreme at 8 is the same pose.

*Travel and the variants previewed.* The run twin's travel is the run's speed during the startup (the press can come at any
speed from 18 up), then the same jet. Previewed at **18, 30 and 50 studs a second** during frames 0-4, each at strides **1.36
and 1.8**, each from the four groups (24 previews), fading in over 2, 3 and 4 frames: no sole under the floor, no limb through
another, no part's end moving further in one frame than its own speed in the frames before plus 0.1 studs, the strike's toe
error under 0.02 on frame 4 and its lowest corner 0.1 or more clear on 3 and 5, the toe's world speed on 3 and 5 reported at
each speed, the hands behind the hips by frame 4 in every case. Each preview is run twice through the game's leg maths
(section 10, hand-off (d)): with today's `own` rise and with change 5a's. Where the Sprint's planted foot skates during the
fade, that is the Sprint's fault, reported and not hidden.

*Acceptance for the running start.* From behind at real speed from a run: the fists visibly drop out of the run and go back
before the body moves; the body rears up for an instant and is then thrown flatter than the run; nothing pops at the press; one
foot strikes the floor behind the body and kicks it away; push 1 reads as hard as from standing (judged side by side with the standing film, section 11).

**6.2b Pressed while walking (1.5 to 18 studs a second): `InfTRun` too (new in the third revision).**

*What happens today, and what the earlier revisions missed.* Between 1.5 and 18 studs a second the fighter walks: `LiveLegs`
steps its feet in place of a clip's legs (`WALK_FROM` and `WALK_TO`, `AnimController` line 81), the stance is off (it needs
under 1.5, `StanceMaxSpeed`), and the upper body is the guard with the Sprint rising under it from 6 studs a second
(`SprintBlendLow` 6, `SprintBlendHigh` 22: a quarter weight at 10, three quarters at 18). PlaySwing picks the run twin only at
`RunVariantSpeed` 18 or more, or while `fighter.dashing` (lines 1078-1081), and during the startup the body keeps doing what it
was doing (the facts: the root keeps its walk until frame 5). So a press at walking pace plays `InfT` while the root moves at up
to 0.3 studs a frame: `InfT` fades in over 2 frames from the walker's legs, not from the stance, and its corner-pinned feet,
keyed still in root space, skate up to about 1.5 studs over frames 0-5 (0.3 a frame for 5 frames at 18). The second revision's
change 5a (`own` at 1 at once for `InfT`) would also have snapped the walker's legs away in one frame, and its no-pop
condition ("frame 0 equals the stance as `LiveLegs` showed it") fails for every walking press. A player who shuffles into
position and then presses Q does this all the time, so it is not an edge case.

*The design: the run twin covers walking too.* Change 8b (section 7) chooses a whole clip's authored run twin from 1.5 studs a
second instead of 18, so `InfTRun` plays for every press that is not standing, and `InfT` only for a press from the stance
(under 1.5, where `STANCE_OWN_LEGS` has the legs, 4.1). `InfTRun` suits a walk because its set-off never holds a foot on the
floor for more than one frame: the one-frame toe strike on frame 4 cannot slide at any speed (6.2), and a slow root makes it
easier, not harder. By the sums of 6.2 (the root's step less 0.14 coming in, less 0.48 going out), at 6 studs a second the toe
meets the floor moving 0.04 studs back in the world and leaves it 0.38 back; at 12 it meets it 0.06 forward and leaves it 0.28
back: a toe that strikes and kicks back, with no skid.

*A walking press, beat by beat.*
- **Frames 0-4, the fade from the walk.** The 4-frame fade-in (change 8) carries the walk into `InfTRun`'s frames 1-4. The
  walker's upper body is near upright (the guard, its lean about 10-20 depending on how much Sprint is under it), so there is
  no rear-up from a walk: the shown lean rises through the fade, about 20 on 1, 23 on 2 and 25 on 3, into the strike's 32 on 4
  (estimates of the blend, previewed), and push 1 then throws it from 32 to 68, a 36-degree throw, close to the standing
  start's 42 (26 to 68). The fists come down out of the guard and go back as from a run; the guard's fists are nearer the chest
  than the Sprint's, so their arc is shorter and they are behind the hips by frame 4 with room to spare.
- **The legs.** The walker's feet are planted in the world by `LiveLegs` (that is its job), so nothing skates while they still
  have the weight. With change 5a `InfTRun`'s `own` share rises with its fade (15 a second), so the walker's legs give way to the
  keyed strike as the fade completes: 25, 50 and 75 % keyed on frames 1-3, in full on 4. The strike on frame 4 is the run
  twin's own (6.2), whichever foot the walker had forward; the other leg is swept back to trail by 3.
- **From 5** it is `InfT` (the override's influence falls to 0 by 9), as from a run.

*How it is judged.* The walk's phases are not the Sprint's, so the walking previews use the walk's own four groups (left foot
planted, passing, right planted, passing) at 3, 6 and 12 studs a second (section 10, hand-offs (c) and (d)), with 6.2's limits:
no sole under the floor, no limb through another, no part's end moving further in one frame than its own speed before plus 0.1
studs, the strike's toe error under 0.02, the hands behind the hips by frame 4. A press just after stopping (`own` still
rising, 4.1) and a press at 1.4 (`InfT`, just under the line) are previewed too, so the boundary between the two clips is seen
from both sides. If a run's strike reads wrong from a slow walk (3 studs a second: a near-standing body striking like a
sprinter), I show you the pair and propose a walking twin of its own, `InfTWalk`, made the same way as `InfTRun` (an override
strip over `InfT`) with its strike timed for a walk; never `InfT`'s planted feet skating under a walk.

*Acceptance for the walking start.* From behind at real speed from a walk at about 6 and about 12: nothing pops at the press,
no foot skates, the fists drop and go back before the body moves, one foot strikes the floor behind the body and kicks it
away, and push 1 reads as hard as from standing.

**6.3 In the air.** The same clip (your answer 3: one clip each for the floor and the air). The jet holds its height within
about 0.7 studs. The flight frames need no floor and read the same; the lift (4.0) only helps. Two things look different:
frames 0-5 show the push-off toe "planted" in the clip's own space, which in the air is a leg braced against nothing (5-6
frames, small at real speed), and the run-off strides land on nothing and read as the legs running in the air before the fall
clips take over after the fade (the Sprint has no weight in the air). Filmed in Blender (section 11) and in the Studio visit; if
it looks wrong, that is the case your answer 3 kept open for an air clip.

**6.4 A or D held (steering).** The code turns the path by at most 1.5 degrees a frame, 39 degrees in all, and turns the whole
body to face it; it adds no bank during the burn. The clip knows nothing of the keys, so push 2's 22-degree roll to the left
looks like a bank into a left turn and against a right turn, and push 3's 14-degree counter-roll the other way. I keep them
because A1 and A2 show a turning, rolling body is normal for an explosion-propelled flight and because the turn is small, and I
film both A and D to judge it. If a roll fights a turn, the fix is the bank you already have as a suggestion (a code lean from
the turn rate, old plan section 9), not a smaller roll (question 7).

**6.5 S held at the set-off (backwards).** The jet goes towards the camera and the body turns to face its new path through the
AlignOrientation within the first frames (responsiveness 60; how fast exactly was not measured). The clip plays forward on a body
that is spinning round during push 1. From the player's camera you see the front of the Inferno shooting at you, hands behind
him. Nothing in the clip can help or hinder that; it is filmed.

**6.6 S held during the jet.** Not a brake: the path bends by up to 39 degrees to whichever side the camera's angle tips it. The
same as 6.4.

**6.7 A wall seen at the cast (a short run).** Today the run is clipped to the wall minus 2.5 studs and ends as "arrived", so the
clip plays its flight on while the body stands at the wall, then runs on the spot. Proposed (section 7): a short run is reported
as `"short"` and swaps to a stop clip. The swap can come from any flight frame from 6 to 30 (a wall 6 studs ahead ends the run
about frame 8). **Which stop clip depends on the swap frame** (section 8): up to frame 12 the held body is low (hips 1.78-2.15)
and the swap goes to `InfTStopLow`, which starts low with its feet near the floor; from frame 13 on the body is higher (hips
2.25-3.20) and the swap goes to `InfTStop`, which starts at hips 2.30 and comes down onto its feet. The first revision had one
stop clip for every swap; from a low swap its 5-frame fade would have lifted the body about half a stud at the moment of
impact and dropped it again: a hop that a dead stop cannot make.

**6.8 No flight at all (a wall closer than 3.5 studs).** Today the whole flight plays in place. Proposed: the swap to
`InfTStopLow` on frame 5, as the first revision had it for its one stop clip (Roblox's frame order can move it by one, so the
previews take frames 4 and 5), from the ignition pose: hands back, the body dipped onto the right leg, **the right toe still on
the floor** on its stance contact (still 14 degrees out, 4.1) and the left foot just off it. `InfTStopLow` keeps the right toe on that same spot from its
frame 0 (section 8), so the planted foot does not move through the swap, and the hips rise no more than 0.08 studs (1.79 held,
1.87 at its frame 0): **it reads as the jet firing straight into the wall: the hands that were thrown back fly forward to meet
it, the chest is thrown on over the planted foot, the left foot comes down beside it, and he recoils into the guard.** It is
designed in section 8 and previewed from frames 4 and 5 (section 10, hand-off (b)).

**6.9 Blocked mid-run** (an unexpected solid thing: a moving part, a slope edge, a body). "Blocked" needs more than 3 steps, more
than 0.1 s and the measured speed under 20 % of the last pace (`MovementController` lines 1510-1524): possible from frame 12 (11
by rounding) to about 28. Proposed: the same swap, with the flight pose held while it fades (no time jump): to `InfTStopLow`
for a stop on frame 11 or 12, to `InfTStop` from 13.

**6.10 Fighters in the path.** They are shoved aside; "contact" never fires for this move; the clip plays on. Nothing to do.

**6.11 Running off a ledge.** The jet stays in floor mode and falls while it burns ("landed" never fires). The clip plays on; the
run-off strides happen in the air. As 6.3.

**6.12 Stunned or knocked mid-jet.** `CancelSwing` fades the clip out over 3 frames (it advances 3 frames while it does: too
little to matter), and the stun or knock clip takes over.

**6.13 Stunned during the startup** (frames 0-4). Today, if the server never reports it as a cast end, the flight plays in place.
Proposed: `CancelSwing` when this Jet Dash's startup ends with the cast still this one but the body unable to act, done only for
the KitT runs (change 2), so no other special changes.

**6.14 On other players' screens.** They play the clip from `SpecialStarted` but never get `QRunEnded`, so today they see a wall
stop as the flight playing on. Proposed: the same swap, triggered on their screens when that fighter's replicated flat speed
falls under 18 studs a second before `free` and after frame 12, which is what a stop looks like from outside. **The gap this
leaves, stated:** before frame 12 the replicated speed cannot be trusted (the body is legitimately still during frames 0-4 and
the replication lags by several frames), so for a wall closer than about 7 studs other players see the flight pose playing in
place until frame 12 (about 0.1 s) and then the swap. I accept that rather than risk a false stop on every normal jet; a swap
from frame 6 would need the server to send the stop, which is a network change I do not propose.

**6.15 A punch after the endlag** (frame 42 on). PlaySwing stops every playing clip that has a strike with a 2-frame fade. `InfT`
is already fading from 38; `InfTStop` and `InfTStopLow` get `strike = 0` so they are cut the same way.

**6.16 The wall stop clips, `InfTStop` and `InfTStopLow`.** Their own clips, because a stop is a different action: arriving with
speed is a run, a stop is a crash and a catch. Two of them because the body arrives at the stop at two very different heights.
Designed in section 8.

---

## 7. The code changes (proposed; no design in them; each checked against the code at 2763d0f)

None of these is made by this plan. All are no-Studio work, each with its spec and the four project checks.

1. **`src/shared/Core/QClip.luau`.** The `Clip` type gains `stop: string?`, `stopLow: string?`, `lowUntil: number?` (seconds),
   `sprintAt: number?` and `sprintStride: number?`. A new pure helper picks the stop clip by the swap time, so the low body never
   fades into a high start (section 8):
   ```lua
   function QClip.stopFor(clip: Clip, at: number): string?
       if clip.stopLow and clip.lowUntil and at < clip.lowUntil then return clip.stopLow end
       return clip.stop
   end
   ```
   `onRunEnd` gains two outcomes, and other Q clips (with no `stop`) keep today's behaviour exactly:
   ```lua
   if reason == "stunned" or reason == "knocked" then return "stop", nil end
   local free = clip.free
   if reason == "short" then -- a run cut short at the cast, or no run at all (SpecialController)
       if clip.stop and free and at < free then return "swap", QClip.stopFor(clip, at) end
       return "keep", nil
   end
   if reason == "arrived" or free == nil then return "keep", nil end
   if at < free then
       if clip.stop then return "swap", QClip.stopFor(clip, at) end
       return "jump", free
   end
   return "keep", nil
   ```
   For `InfT` and `InfTRun`: `stop = "InfTStop"`, `stopLow = "InfTStopLow"`, `lowUntil = 13/60` (a swap on clip frame 12 or
   earlier goes to the low stop; the held hip line is 2.15 at 12 and 2.35 at 14, and `InfTStop` starts at 2.30).
   New pure helpers: `QClip.remoteStop(clip, at, flatSpeed)` (true when the clip has a `stop`, `at` is at least 12/60 and under
   `free`, and the speed is under 18: the rule for other players' screens) and `QClip.flightEndFrame(cfg, strikeFrame, distance,
   exitSpeed)`, which steps the flight the way `MovementController` does (QShape.pace, the 0.5-stud tolerance, the exit-speed
   floor, the clock starting the step after the first) and returns 31 for Combust. **`travelEnd`'s only user today is
   `tests/QClip.spec.luau` line 47**, the test change 11 rewrites around `flightEndFrame`; after the change nothing in the game
   uses it. It is kept (a pure helper, harmless) with its existing assertion moved into its own small test, so no test is removed,
   and marked unused in its header for a later clean-up with your word.
2. **`src/client/Controllers/SpecialController.luau`, `runT` (lines 486-538) and `afterStartup` (lines 211-218).** `runT` has no
   `short` today: lines 498-505 compute `distance` with `clip(...)` and return when `distance < 1`. New code: after the `clip()`
   call, add `local short = distance < QShape.distance(cfg) - 1`. In `spec.onEnd` for `"KitT"`, pass `"short"` when the reason is
   "arrived" and `short` is true. Where `distance < 1` returns, first call `anim:QRunEnded(character, "short")` when the side is
   `"KitT"`. For case 6.13: `afterStartup` is shared by seven specials (its calls at lines 250, 289, 324, 362, 448, 498 and 590),
   so it is not changed for all of them. It gains an optional fourth argument, `onRefused: (() -> ())?`, called only when
   `castToken == token` and `casting` but the body cannot act (never when the token has changed: another cast owns the clip
   then); only `runT` passes it, and only when `side == "KitT"`: `function() anim:CancelSwing(character) end`. The other six
   calls pass nothing and behave exactly as today; a spec-free change, so the check is the four project checks and a read of the
   seven call sites.
3. **`src/client/Controllers/AnimController.luau` `QRunEnded` (lines 1391-1407).** A `"swap"` branch with no time jump:
   ```lua
   elseif what == "swap" and to and fighter.tracks[to] then
       track:AdjustSpeed(0) -- the flight pose holds while it fades: none of its later frames show
       track:Stop(STOP_FADE)
       fighter.swingName = to -- CancelSwing, PlaySwing and LiveLegs now see the stop clip
       fighter.tracks[to]:Play(STOP_FADE, 1, 1)
   ```
   `STOP_FADE = 0.083` (5 frames) beside `FREE_FADE` at line 227; the start value, chosen from the previews at 4, 5 and 6 frames.
   The same few lines become a local `swapToStop(fighter, name, to)` used by change 4.
4. **Other players' screens: the same file, the per-frame block (lines 842-858).** Before the `free` branch: if the playing swing's
   clip has a `stop` and `QClip.remoteStop(Clips[name], swing.TimePosition, speed)` is true, `swapToStop` with
   `QClip.stopFor(Clips[name], swing.TimePosition)` (from frame 12, where `remoteStop` starts, that is `InfTStopLow` on frame 12
   only and `InfTStop` after). **For the local player
   the order is not guaranteed**: "blocked" needs the speed under 0.2 times the last pace, and for a pace under 90 (clip frames
   12-15) that is below 18, so `remoteStop` can fire first on the local screen. Whichever comes first swaps; the second is a
   no-op, because the playing swing is then `InfTStop` or `InfTStopLow`, neither of which has a `stop` or a `free`. (Restricting `remoteStop` to other
   fighters is possible and changes nothing visible; I leave it open as a code-review choice, not a design one.)
5. **`OWN_LEGS` (line 73)** gains `InfT`, `InfTRun`, `InfTStop` and `InfTStopLow`, so `LiveLegs` stops rewriting the keyed legs
   while these play (it would otherwise rewrite them whenever the torso is under about 53 degrees: the ignition, the gather and
   the run-off). **What it gives, read again at 2763d0f** (`LiveLegs.luau` lines 256-266, the `PreSimulation` call at lines
   1846-1867): each leg's `own` share rises by 12 a second while "own legs" is passed and falls by 7 a second when it is not,
   and the game shows `Legs.bend`'s leg lerped toward the keyed leg by `own`. **From a settled stance on `STANCE_OWN_LEGS`
   (4.1) `own` is already 1 at the press and stays 1**, because "own legs" is passed for the stance and then for `InfT` without
   a break: the ignition shows exactly as keyed. (The second revision, written before `STANCE_OWN_LEGS` existed, found the
   keyed legs reaching the screen at only 20-80 % on frames 0-3 and proposed an instant `own` for `InfT`; that finding was about
   today's stance under `Legs.bend`, which this clip no longer starts from.) Across the swap to a stop clip the flag stays true
   and `own` stays 1. At `free` it falls off at once (`swingName` nil), and `LiveLegs` takes about 8.6 frames to come back in,
   during the fade (4.10).
   **5a, proposed (smaller than the second revision's; the press preview of section 10, hand-off (d), shows it before you
   agree):** the `OWN_LEGS` values become the rate at which `own` rises, `{ BrzUp = 12, InfT = 12, InfTRun = 15, InfTStop = 12,
   InfTStopLow = 12 }`, passed to `LiveLegs.update` in place of the boolean, and line 259 reads `leg.own = if kicks then
   math.min(leg.own + dt * (ownRate or 12), 1) else math.max(leg.own - dt * 7, 0)` (no rate means today's 12, so `BrzUp`, every
   kick and the stances behave exactly as today). **The only clip it changes is `InfTRun`**, whose `own` rises with its 4-frame
   fade-in (15 a second), so the correction `LiveLegs` applies under it (the walker's legs from a walk, 6.2b; `Legs.bend` of the
   Sprint's legs from a run, up to about 1.05 studs, since the Sprint lands its foot that far ahead of its knee) leaves exactly
   as the walk or the Sprint leaves, never in one frame. **No clip gets an instant `own` any more, and the rise is kept for
   every press that is not from a settled stance**: the second revision's `InfT = math.huge` would have snapped a walker's legs
   away in one frame for every press made while walking (6.2b), and with the stance on `STANCE_OWN_LEGS` it has nothing left to
   do for a standing press. If the preview shows 12 and 15 indistinguishable for `InfTRun`, 5a is dropped altogether. This is
   code with no design in it, a spec-free change to a client file; the check is the four project checks and the preview.
   **5b, only if the hand-off preview shows harm:** if preview (a) shows `LiveLegs` moving the run-off's legs by more than 0.1
   studs or sliding a planted foot during 38-50, keep "own legs" true until the fade ends (a `fighter.fadingSwing` name kept for
   `FREE_FADE` after `free`, read by the `PreSimulation` call). Not proposed unless the preview asks for it.
   **5c, a dependency, not this plan's change:** `STANCE_OWN_LEGS` (line 78) lists `InfStance`. The stance legs plan's step C
   adds it when the Inferno's stance is re-posed; this clip is not posed before that (4.1).
6. **The Sprint in step at `free`: the same block, the `free` branch (line 856).** Before `swing:Stop(FREE_FADE)`: if
   `Clips[name].sprintAt` exists, set `fighter.tracks.Sprint.TimePosition = Clips[name].sprintAt` (the Sprint is fully hidden
   under the Action2 clip at that instant, so the jump cannot show), and set `fighter.pinStride = Clips[name].sprintStride` (1.36)
   with `fighter.pinUntil = now + FREE_FADE`; the Sprint block (lines 934-978) uses `pinStride` instead of `ramp x pace` while
   `now < pinUntil`, and for 0.25 s after it eases linearly from `pinStride` to `ramp x pace`, so a press from a long run (stride
   1.8) gets a gradual change of cadence over about two steps instead of a step change at frame 50. Without the pin, the Sprint's
   phase at the hand-off is arbitrary (it has been running since the character spawned) and it advances 15 to 22 of its frames
   during the fade, so no keyed run-off can match it: the review saw the bob at all three phases it tried.
7. **`FREE_AFTER` for the run twin (lines 183-191).** Also register `prefix .. "TRun"` when that clip exists and has a `free` (the
   swing's name is the chosen twin's, `InfTRun`, and `FREE_AFTER` is looked up by that name).
8. **The run twin's fade-in (PlaySwing, around line 1078).** When the chosen clip is a `Run` twin of a whole KitT clip, fade in
   over `RUN_START_FADE = 0.067` (4 frames) instead of `SWING_FADE` (2).
8b. **The run twin from a walk (new in the third revision; PlaySwing lines 1078-1081; 6.2b).** A new tunable in
   `design/game.json`, `WholeRunTwinSpeed` = 1.5 beside `RunVariantSpeed`, written into `GameConfig` by `tools/gen_config.py`
   (never by hand). In PlaySwing, when the clip is `whole` and an authored `<clip>Run` track exists, the twin is chosen from
   `WholeRunTwinSpeed` instead of `RunVariantSpeed`, through a new pure helper `QClip.twinFrom(clip, cfg)` with its spec. Change
   9 makes sure no legless twin of a whole clip is ever built, so today this touches `InfT` alone, and every other swing keeps
   18. The held-swing path's own choice (line 1203) is left alone: no whole clip is held.
9. **Getting the new clips into the game.** `src/shared/ClipBuild.luau` (lines 98-110) and `lune/export_hand_rbxm.luau` (lines
   138-147) put a KitMoves clip into `Clips` only if `AnimClipsKitStyles` has a stub of the same name, and **make a legless
   `<name>Run` twin for every stubbed clip that is neither `loop` nor `whole`**. `InfTStop`, `InfTStopLow` and `InfTRun` have no
   stub. Proposed:
   both also take `remade` clips that have no stub (cleaner for every future Blender clip), with a spec that every `BlenderMoves`
   clip lands in `Clips`. The other way, a stub each in `design/kits/pose_kit_styles.luau`, touches nothing shared. Either way,
   **`InfT`, `InfTStop`, `InfTStopLow` and `InfTRun` all carry `whole = true`** (`blender_moves.py` already writes it into `BlenderMoves`, and
   `ClipBuild` checks the remade entry it substitutes, so the flag must be on that entry), and a spec line asserts that no
   `InfTStopRun`, `InfTStopLowRun` or `InfTRunRun` is built and that `Clips.InfTRun` is the authored run twin, not a legless copy
   of `InfT`.
10. **`animations/hand/blender_moves.py`.** Pick each clip by its name, not by the hard-coded id "new"; take `strike`, `free` and
    the push markers from the bake's markers file; write the new fields: `InfT` (bake `animations/hand/out/InfT.json`, `stop =
    "InfTStop"`, `stopLow = "InfTStopLow"`, `lowUntil = 13/60`, `sprintAt`, `sprintStride`), `InfTStop` and `InfTStopLow` (`strike =
    0`, no `free`), `InfTRun` (the same fields as `InfT`); `whole = true` on all four.
11. **`tests/QClip.spec.luau`.** Keep the JET fixture and the "BlenderMoves names are in no other KitMoves module" test. Add: swap
    with a `stop` and jump without; `"short"` with and without a `stop`; `remoteStop` below and above 18, before frame 12, after
    `free`; **a replay of a recorded speed trace** (the local client's per-frame flat speed through a wall stop, saved from the Studio
    visit as a small table in the spec; until then a simulated trace from `QShape.pace` with a dead stop at frame 14) through
    `remoteStop`, asserting the swap frame; `stopFor` gives `InfTStopLow` at frames 5 and 12 and `InfTStop` at 13 and 30, and
    `stop` for a clip with no `stopLow`; `flightEndFrame` for Combust is 31; `Clips.InfT.stop`, `Clips.InfT.stopLow`,
    `Clips.InfTRun.stop` and `Clips.InfTRun.stopLow` name clips that exist; `QClip.twinFrom` gives 1.5 for `InfT` and 18 for a
    clip with no authored twin (change 8b); `InfT.free - flightEndFrame` between 5 and 9; `seconds x 60 >= free + 12`; the no-`InfTStopRun` line of change
    9. Rewrite the "travel ends where its run does" window around 31 instead of the clock-based 33.2 (it becomes 30 to 39; 38
    passes). The test count only goes up.
12. **`AnimAssetIds`** after the upload: `InfT` replaced, `InfTStop`, `InfTStopLow` and `InfTRun` added. Without an entry a live server never loads
    a clip.
13. **Not proposed, a question (question 5):** after a stop the code still sends the body on at 80 studs a second into the wall that
    stopped it.

**The project's checks after the code:** `rojo build default.project.json -o build-check.rbxl` builds; `lune run test` passes with no
fewer tests than before the change (record the count first); `selene src` 0 errors 0 warnings; `stylua --check --num-threads 1 src
tests` passes; `tools\gen_config.py` run once for change 8b's `design/game.json` line, then `"C:\Program Files\Blender
Foundation\Blender 5.3\5.3\python\bin\python.exe" tools\gen_config.py --check` passes.
"Passes the checks, not play-tested" until the Studio visit.

---

## 8. The wall stop: `InfTStop` and `InfTStopLow`, their own clips

**Why a second clip, and your "one clip each" answer.** Your answer 3 was about floor and air versions, not endings; the review and
the lesson recorded for this piece say a different ending must be its own clip, crossfaded in by code, because anything after
`free` shows during the fade and a time jump moves limbs 2-3 studs in one frame. So the Jet Dash becomes several clips: `InfT`,
its run twin `InfTRun`, and two stop clips, `InfTStop` for a stop from a body in the air and `InfTStopLow` for a stop from a body
still near the floor (the second is new in this revision; why, below). Question 2 asks for your word in case you read it as a
conflict.

**What the stop is, physically (the first version had it backwards).** The swap happens when the root has already stopped.
"Blocked" fires only when the measured speed has fallen under 20 % of a pace of 75-132 studs a second, that is, when the body has
hit something and dead-stopped; "short" stops the body at its clipped distance, 2.5 studs short of a wall it saw, in one frame from
full speed. Either way the root goes from fast to nearly still in a frame or two, and inertia then throws everything that is not
the root **forward**: the upper body carries on over the feet, the arms go out ahead to meet what stopped it. The first version
lifted the chest from 68 to 35 inside the 5-frame blend at the moment of impact and then rocked it back past upright, with the feet
reaching calmly for the floor after the root had stopped: a calm, planned landing (Jinwoo's arrival), not a jet slamming into an
obstacle. I had invented that reading without saying so. This version designs the stop from the dead stop, and asks you which
character you want (question 4): **a slam** (my suggestion: it is what the code does in both cases) or a planned brake.

**The reference this still needs.** Nothing on file shows a body at speed brought to a dead stop by an obstacle (the study's A6 is a
planned landing). Before `InfTStop` is keyed, and as part of the planning (14.0, no Studio), I find and study one with your YouTube
helper: real footage of a runner or a skater running into a crash mat or a padded wall, or a battlegrounds game's dash cut short by
a wall, read as sheets the way the study read the others, its principle written into this section. Until then the beats below are
from physics, marked invention in section 12.

**The start-pose problem.** The swap can come from any flight frame from 5 to 30: the ignition, the wide push 1, the rolled push 2,
the high ball, the dart, the cut. The flight is held still (speed 0) while the stop clip fades in over 5 frames, and the stop clip
plays its first 5 frames during that fade. Roblox blends the two in joint space by weight (assumed slerp per joint, linear in
weight), so the middle of the fade is an average of two poses that may belong to neither. Two dangers:
- **The arms:** an arm that is straight back blended toward an arm that is forward swings through the shortest turn between them,
  which can pass down past the legs.
- **The height (new in this revision):** the held body's hip line is anywhere from 1.78 (frames 5-8, push 1, low) to 3.20 (frame
  22, the ball). The first revision had one stop clip, starting at hips 2.30 with both soles about 0.24 studs in the air. Swapped
  from frames 5-12 (held hips 1.78-2.15), or with no flight at all (6.8: the body still in its ignition, the right toe on the
  floor), its fade would have **lifted the body about half a stud into the air at the moment of impact** and then dropped it onto
  its feet at frames 3-4: a hop, which a body that has just been dead-stopped cannot make. So there are two starts. **The rule
  that splits them:** a swap at clip frame 12 or earlier (`lowUntil` = 13/60, change 1) goes to `InfTStopLow`, from 13 on to
  `InfTStop`; the held hip line crosses `InfTStop`'s 2.30 between frames 12 (2.15) and 14 (2.35).
- **The acceptance limit on height, for both:** from the swap to the stop clip's frame 7, the hip line never rises more than
  0.10 studs above the held pose's (a rise that small over 5 frames, 0.02 a frame, reads as the legs taking the weight, not a
  hop), and it never comes down faster than a fall from rest under the game's gravity (196.2 studs a second squared: 0.25
  studs in 3 frames, 0.68 in 5, 1.74 in 8). Measured on every previewed swap (section 10, hand-off (b)). By the sums: from frame
  12 into `InfTStopLow` the hips fall 0.28 over the fade; from 13-14 into `InfTStop` they rise 0.05 or fall 0.05; from the ball
  (22, 3.20) they fall 1.27 over 8 frames to the landing, inside the 1.74 a fall from rest allows.

**`InfTStop`, frame 0: the impact (swaps from frame 13 on).** The arms out to the sides and about 30 degrees forward of the sides,
at shoulder height, as if thrown out to meet the wall: every flight arm (back and out, up by the head, down by the hips) blends into
"out to the side" through an arc that goes outward, away from the legs, and the 30 degrees forward is the start of the reach. The
chest at **lean 60, square, roll 0**; **hips 2.30 high and 0.25 forward of the root**; the legs reaching down for the floor (both
Knees 0.3, the left tilted 20 degrees and the right 22, soles 0.23-0.25 above the floor, lowest corners 0.05 clear: about to land;
by the estimates of 4.0), **both straight under their sockets with no side lean** (the stop is a move, so your "legs never lean
out to the sides" holds in it until the steps back into the stance, below); the head on its path, tilted back on the torso to
the cap of section 5 (about 30 degrees, the neck slid up 0.20), so its face is about 30 degrees down. That it is safe from every cut frame of its range
must be proved by the stop previews (section 10, hand-off (b), cut frames 13, 16, 20, 22, 24, 28 and 30); if any passes a limb
through another, frame 0's arms go out further to the sides (the fallback: straight out, the reach starting on frame 2) and all
are measured again.

**The contacts of the stop (rewritten in the third revision).** Every planted stop frame stands on a pivot of 4.0 (the toe
edge for a leg with no side lean, the front inner corner for a leg leaning out), and on every planted frame the hips are posed
by eye until the readout shows each planted leg's toe and reach error under 0.02 and its socket error under 0.05 (4.0); every
height below is the planning estimate that posing is compared against, never a value to type. **The landings are straight
legs on catch spots**, not on the stance's contacts: the right toe edge lands about 0.29 studs behind the root under its
socket, the left about 0.18 behind the root under its socket. Knee slides: right 0.05, left 0 (by the estimates the pair that
asks one hip height: about 1.94 and 1.93 on frame 3, 1.93 on 4, 1.92 on 7). The earlier revisions landed the right toe "on the
stance's own right toe edge" so that it would never have to move again; that edge was today's stance under `Legs.bend`
(withdrawn, 4.1), and the re-posed stance's right contact belongs to a leg leaning 14 degrees out, which a straight landing leg
cannot stand on (its contact is about 0.48 further right, 4.0). **The wide A comes back in two steps in the recoil and the
guard** (frames 11-19, below): the left forward and out, then the right out. That is the reverse of the ignition, where the A
closes as each foot leaves the floor (4.1).

**The beats (frames of `InfTStop`).**
- **Frames 0-4 (inside the crossfade): the impact.** The upper body carries on forward over the stopped root: lean from 60 to 70 by
  frame 3 (the chest is thrown on, the head goes forward and down with it), the hips forward to 0.30 and down. The hands drive
  forward and out to absorb: by frame 3-4 both hands are about 0.5 studs ahead of the head and 1.2 outside it, arms in one line
  from the shoulders, angled forward and out (a short run stops 2.5 studs from the wall, so the hands arrive about at the wall's
  face; a "blocked" body is closer, and the hands meet it sooner). The left foot lands on frame 3, the right on frame 4, each
  with the `land` edit **on its toe pivot** at its catch spot, both legs still straight under their sockets: the left with its
  heel up about 30 degrees and its sole's centre about 1.0 behind its top, the right with its heel up about 34 and its sole's
  centre about 1.1 behind its top. The hips come down from 2.30 to about **1.93** by frame 3 and hold there on 4 (where the
  readout shows both reaches met; 0.37 in 3 frames by the estimate, faster than a fall from rest's 0.25 because the impact
  throws the body down and forward as well, and inside the 5-frame limit of 0.68).
- **Frames 4-8: the catch.** The weight arrives on the feet and the hands. **How R6 compresses on its toes:** with both toes
  pinned and the legs rigid, the hips cannot simply drop; they can only sink by sliding forward over the toes while the heels
  rise. So the compression is the hips sinking about 0.06 and sliding about 0.16 further forward (to about 1.87 and 0.46 by
  frame 5-6, the heels up about 4 degrees more: a body sinking onto the balls of its feet as it leans into the wall), then
  coming back to about **1.92 high and 0.30 forward at frame 7**. The chest stops at about 70 on frame 4-5 and starts back to
  **64 at frame 7**; the hands give 0.3 studs toward the body (absorbing). By the estimates at frame 7 (root still; the readout
  decides): **left Knee 0, toe 0.18 behind the root, heel up about 31, sole's centre about 0.60 behind the root; right Knee 0.05,
  toe on its catch spot 0.29 behind, heel up about 35, sole's centre about 0.70 behind the root**: knee in front, foot behind,
  the brace of a body leaning into what stopped it, both on the balls of the feet. The first revision's frame 7 (hips 1.78,
  sole centres pinned on legs tilted 33-41) had both toe edges 0.27-0.33 under the floor.
- **Frames 8-15: the recoil, and the left foot steps forward and out.** The body springs back off the hands: the chest comes up
  from 64 to 4 degrees at frame 13 (past the stance's 10, the recoil's overshoot), the hips rise back to about 1.9 and come back
  over the root, the arms pull back from the absorb toward the guard (left first, the right a frame later: the chest throws
  them). The right foot stays on its catch spot, its heel coming down as the body rises over it: about 35 at 7, 23 at 13. **The
  left foot steps forward and out to its stance contact**: `lift` on 11 (its last toe frame), carried on 12-14 with its lowest
  corner at least 0.1 clear, and **as it travels the leg tips out from 0 to the stance's 10 degrees and forward to its 6** (in
  the air, never while the foot stands), `land` on 15 on its stance contact, its front inner corner, at the stance's own heel
  angle (4.0, 4.1). It caught the body 0.6 behind the root and the stance stands it ahead and out, so it is a real step about
  0.8 studs forward and 0.35 out: the left side of the A is open.
- **Frames 13-22: into the guard, and the right foot steps out.** The chest settles from 4 to the stance's 10 by 18 (one way,
  from the recoil's 4: the only overshoot in the stop, and it is the recoil's beat, 6 degrees over 5 frames, not a
  give-and-return); the body turns back from square to the stance's 24 degrees by 20; the hands arrive in the guard by 16 (left)
  and 18 (right); the head follows the chest a frame later and comes down off its cap to the stance's own head (its tilt and its
  neck slide back to the stance's, 0 slide). **The right foot steps out into the A** once the left has the weight: its heel down
  to about 20 by 16 (its last toe frame, `lift` on 16), carried on 17-18 with its lowest corner at least 0.1 clear, a small step
  about 0.5 studs out to the right and a few hundredths back, the leg tipping out from 0 to the stance's 14 degrees and forward to
  its 14 with the heel lifting to the stance's angle on the way, `land` on 19 on its stance contact. While a foot is planted the
  turn back to 24 degrees turns it on its pin: the right about its toe edge until 16, the left about its front inner corner from
  15 (the corner-pivot turn the InfT proofs add, 9.0). Frames 19-21: the hips settle over the middle of the A at the height the
  readout gives for both contacts (the stance's own, about 1.91 by the estimate); the leg tops are at the stance's sink the whole
  clip (the Knee box, 4.1), so nothing rides further into the torso to make the settle. **Frame 22 is the stance**: the re-posed
  `InfStance`'s frame 0 as keyed (4.1), within 0.5 degrees and 0.01 studs on every part. From behind: the left foot steps
  forward and out, then the right steps out; the A opens in two beats as the guard closes, the ignition's closing played back
  the other way.
- **Frames 22-28: the stance, under the end fade.** The per-frame block stops a swing when `TimePosition >= Length -
  SwingEndFade` (0.09 s, about 5.4 frames: `AnimController` lines 846-848, `GameConfig` line 1246), so the end fade starts at
  frame 22.6 of a 28-frame clip and blends these frames into the live stance underneath. The clip reaches the stance at 22, before
  that fade starts, and its last frames equal the stance's frame 0, so the fade blends two near-equal poses: the live stance is on
  its own legs (`STANCE_OWN_LEGS`, 4.1) and playing its 0.9 s loop at whatever phase it has reached, which moves no foot and sways
  the body about 0.1-0.2 studs, so the blend moves no contact more than about 0.03 (measured at four loop phases, hand-off (b)).
  There is no creep at the end (the first version's frames 18-32 eased 4 degrees over 14 frames: the checklist's "dead tail").
  The dead-tail check treats 22-28 as the end fade, not as motion.
Length 28 frames (0.47 s; two frames longer than the second revision's 26, for the right foot's step): a stop at frame 13 of the
run ends at 41, before the endlag ends (42).

**`InfTStopLow`: the stop from a body still near the floor (swaps at frame 12 or earlier, and case 6.8).** What it starts from:
the ignition at frames 4-5 (the hips 1.79-1.80 on the dipped right leg, the right toe on the floor on its stance contact, still
14 degrees out, the left foot just lifted and sweeping back under its socket, the hands already behind the hips), push 1 at 6-8
(the hips 1.78-1.80, both legs trailing, the arms back and out) or the settle at 9-12 (the hips rising to 2.15, the right arm
starting up). What it must not do: lift the body, or move a foot that is on the floor. What it must do: the same slam as
`InfTStop`, from the floor's height.
- **Frame 0 (the impact pose, inside the fade).** The arms as `InfTStop`'s frame 0 (out to the sides, about 30 degrees forward,
  at shoulder height: from push 1's arms back and out, the blend arc goes outward). The chest at lean 55, square, roll 0. **The
  hips at about 1.87 and 0.30 forward**, the height the right leg's reach asks with its corner on its stance contact, 14 degrees
  out and its heel up about 34 (the estimate; posed to the readout): **the right toe is planted on the same spot as in the
  ignition**, so a swap from frames 4-5 (6.8) keeps that foot exactly where it is through the whole fade and the whole clip. From
  6-12 the trailing right leg comes down onto the contact it pushed off from a few frames before, tipping back out to 14 degrees
  as it lands inside the fade: the one landing in these clips on a leg leaning out, and it is that foot's own stance place and
  angle (question 3). The rise from the held pose is 0.07-0.09 (from 1.78-1.80), under the 0.10 limit; from frame 12 (2.15) the
  hips come down 0.28. The left leg carried under its socket, Knee 0, tilt about 37, 0 out, its lowest corner 0.05 clear, about
  to land. The head on its path at the cap, its face about 25 degrees down.
- **Frames 0-3: the impact.** The upper body carries on forward over the planted right foot: lean 55 to 66 by frame 3, the hands
  driving forward and out to meet the wall (about 0.5 studs ahead of the head and 1.2 outside it by 3, as in `InfTStop`). **The
  left foot lands on frame 2** with the `land` edit on its toe pivot under its socket, its toe about 0.35 behind the root (by the
  estimates the reach at hips 1.87 is left 1.85, right 1.88; Knee 0 on both; the readout decides), heel up about 36. The hips
  hold about 1.87, sliding forward over the toes to about 0.40 by 3 (the heels up a few degrees more).
- **Frames 3-7: the catch.** As `InfTStop`'s: the chest at about 68 on 4, back to 64 at 7; the hands give 0.3 toward the body;
  the hips sink to about 1.84 and slide forward to about 0.45 on 5 (heels rising), then come back to about 1.87 and 0.30 at 7.
  Both on the balls of their feet.
- **From frame 8: `InfTStop`'s recoil and guard, the same keys, except the right leg.** It is made of **two override strips on
  two NLA tracks over `InfTStop`'s action**, baked as its own clip, so every later change to the recoil carries into both: the
  **body strip** (every control but the right leg's: its own short action, influence 1 to frame 11, falling to 0 by 13) and the
  **right-leg strip** (the right Knee, the right Foot, its pin and its `toe` and `toe_side` properties: influence 1 for the whole
  clip). The right foot of `InfTStopLow` is on its stance contact from frame 0, so it never steps: its heel comes down to the
  stance's angle by 18 while `InfTStop`'s right foot makes its step out on 16-19. The fall of the body strip's influence is
  placed where it cannot slide a planted foot: the right foot is its own strip's the whole clip, and the left lifts on 11 in both
  actions and is in the air until 15, so the only difference blended away on 11-13 is where an airborne left foot, the hips and
  the upper body are. If on any frame from 11 on the readout shows the right leg's reach error over 0.02 under `InfTStop`'s hips,
  the `Body` control joins the right-leg strip (its own hips to the end) and the two recoils are compared side by side in the
  renders. The left steps from about 0.35 behind the root (0.18 in `InfTStop`) forward and out to its stance contact, landing on
  15. Frame 22 is the stance, as in `InfTStop`; its length is 28.
- **What it reads as.** From the ignition (6.8): the hands that were just thrown back fly forward to meet the wall, the chest is
  thrown on over the planted foot, the other foot slaps down beside it under its hip, and he springs back and steps into his
  wide guard. From push 1 or the settle: the same slam with the legs coming down out of their trail. Never a hop, never the body
  lifted at the moment it is stopped.
- **Its previews:** swaps from frames 4, 5, 6, 8, 10 and 12, fading in over 4, 5 and 6 frames, with the limits of hand-off (b)
  (section 10), and the hip-rise limit above; from 4 and 5 the right toe's world place moving under 0.02 over the whole clip.

**"Blocked" and "short".** One clip serves both, because both are dead stops of the root. If you choose a planned brake for "short"
(question 4), "short" gets its own first beat (the chest rearing up before the wall, the feet reaching ahead under the knees) as a
second stop clip, `InfTBrake`, and change 1 swaps to it for `"short"`; that is a design I would write only after your answer.

**Tied to question 5.** The code still sends the body on at 80 studs a second for a moment after a stop. If that stays, the root
pushes against the wall during the catch and nothing in the clip changes; if the root were to slide on (along a wall at an angle),
the planted feet would skate, and the stop would need its own travel variant. The stop's travel previews (9.2) cover both: still
from the swap frame, and on 2.5 studs over 2-3 frames.

**Knee rule in the stop.** A brace usually throws a foot forward; your rule says the foot is never in front of the knee except when
"super stretched". The dead-stop design does not need it: the body leans into what stopped it, so the feet are naturally behind the
leg tops.

**In the air.** The feet reach down to nothing and the stop's catch plays as a mid-air flinch; filmed, judged by the same rule as 6.3.

---

## 9. The Blender method for this clip (from `method_blender_r6.md`)

**The tool that makes it** (your rule: name it before any art): the `q_rig.py` control rig, built through a Jet Dash wrapper
(`animations/hand/q_rig_inft.py`, new) into a saved master `animations/hand/q/InfT_v###.blend`, keyed one edit at a time with
`q_edit.py` headless in **Blender 5.3** (Blender 5.2 is no longer on this PC: commit 79151d8 moved `AGENTS.md` to 5.3; only
`Blender 4.2` and `Blender 5.3` are installed), or through the Blender connection in your own window only with your word (question
10). Studio: none for any of these steps.

### 9.0 The tooling: what exists, whose it is, and what is new

**What exists.** `animations/hand/q_rig.py` (the control rig), `q_edit.py` (single edits and the readout) and `q_rig_proofs.py` (the
proofs), written today for the Moonburst fifth version (`q_rig.py`'s header says so) by another session. When the first revision
was written they were untracked; **since then that session has committed them** (commit f432795, "Moonburst fifth version: the
wind-up and throw blocked in Blender ... on a new constraint rig"; checked again at HEAD 6d9b84f for this revision). They are still
that session's files: this plan never edits them.

**The source this clip uses.** The committed versions at f432795 or later, read from Git by commit, not from the working folder:
at step 2 the three files are copied unchanged from the commit then current into `animations/hand/q/inft/`, the commit and their
SHA-256 written in `InfT_journal.md`, and only the copies are imported, so another session's later edits cannot change this rig
under it. `r6_rig.py` (committed) is the base.

**What `q_rig.build()` does by default, and why InfT does not take the defaults.** `build(name, collection=None, knee_up=0.8,
knee_forward=1.3, arm_slide=(-1.0, 1.0), arm_side=0.95, arm_in=0.9)` gives each Knee a `LIMIT_LOCATION` named "Socket" with x fixed
at 0, **y from 0 to `knee_up`** (up into the torso: the default allows 0.8) and z from -1.3 to 0. With `knee_up=0` the y channel is
also locked (`lock_location`), but its limit is then 0 exactly, so the rig cannot hold the stance's own offsets (4.1: the
re-posed stance's sink, about 0.2 up by its design; today's stance had 0.14 and 0.07). So:

**New: `animations/hand/q_rig_inft.py`** (a wrapper, no copy of the rig's code). It calls
`q_rig.build("InfT", knee_up=0.0, knee_forward=1.3, arm_slide=(-0.65, 0.7), arm_side=0.85, arm_in=0.5)` and then, on the built rig
only:
- sets each Knee's "Socket" limit to the **re-posed stance's** own leg-top offset, read from its bake (4.1; never from today's
  stance or `Legs.bend`'s legs): x fixed at the stance's sideways value, **y fixed at the stance's vertical value, its sink
  (min = max)**, z from -1.3 to the stance's own back value (or 0 if that is in front); the y channel stays locked;
- the arm box: `arm_slide` from -0.65 to 0.7 (the stance's arms sit 0.58-0.61 down their length; 0.7 up is the method's box for a
  raised arm), `arm_side` 0.85 (the stance's left arm is slid 0.82), `arm_in` 0.5 (the stance's arms are in 0.47-0.48; no arm may
  slide deeper into the chest than the guard does);
- adds the **toe-pivot control** per foot: `PIN-Toe.L/.R` (no parent, a world spot) on the sole's front edge, and two custom
  properties on each Foot: `toe` (with `toe` at 1 the Foot's place is driven so that its contact sits on `PIN-Toe` and it turns
  about it, its heel lift being the Foot's own pitch, keyed; with `toe` at 0 the method's sole-centre pin works as before) and
  `toe_side` (where on the front edge the contact is: 0 its centre, for a leg with no side lean; 1 its inner corner, for a leg
  leaning out, as the re-posed stance's are, 4.0). Switching uses the same snap as `lift` and `land`;
- unlocks one channel of the Head (new in the third revision): its slide along the torso's up axis, in a box from 0 to 0.20
  studs (section 5, "The head's shape"); its other slides stay locked.

**New: `animations/hand/q_rig_inft_proofs.py`** (exit 1 on any failure), run before any key, after `q_rig_proofs.py` passes on 5.3:
the Knee cannot move up or down from the re-posed stance's sink (a 0.5-stud move on y changes the leg top by less than 0.001:
**fails if the build had `knee_up` other than 0**), cannot move sideways, cannot go behind the stance's value, slides forward to
1.3; frame 0 posed from the re-posed stance's bake (its commit and SHA-256 in the journal) matches it to 0.01 studs and 0.5
degrees on every part (the Knee box, the arm box and the head box do not clip it); the toe pivot, at the edge's centre and at
its inner corner, holds its contact within 0.005 studs in the world and at floor height while the heel lifts 0 to 40 degrees,
the leg leans out 0 to 15 and the root moves 0.83 studs a frame, with no sole corner below -0.01; switching `toe` or `toe_side`
moves no sole or leg top more than 0.005; **a turn of the foot's heading on its toe or corner pivot** (the stop's turn back into
the guard, 8) keeps the contact within 0.005 of its spot while the heading turns 0 to 30 degrees (the method's `pivot` turns
about the sole's centre, which on a raised heel would slide the toe; the wrapper adds the pivot turn); the Head slides only up
its torso's axis and only from 0 to 0.20; **`ground` is not imported into the InfT edits** (4.0), and a proof fails if any
InfT planted frame has a leg tilted more than 1 degree on the sole-centre pin.

**Other tooling, in order** (all no Studio): re-run the method's probes on 5.3 (step 0 below); `lune/q_track.luau`, `q_import.py`,
`q_bake.py`, `q_checks.py`, `q_film.py` (named by the method, not on disk yet: new); the `blender_moves.py` change (7.10); a small
change to `gold/anim/knees.py`: print the clips it matched by name and exit 1 when none match (today it prints only the faulty clips
and "0 clips stand on their heels" even when it read nothing, the false pass of the review's finding 4); the archive of the old
takes: `jet_dash_J*.blend`, `jet_dash_blender.py` and `jet_dash_film.py` moved to `animations/hand/q/rejected/` (the old exporter
`export_hand_clips.py` globs only the top of `animations/hand/`, so this also stops it from ever copying an old take into
`AnimClipsHand`), with one journal line on why J5 failed as a whole (the outline of J3 held through the flight; a stop after `free`;
typed numbers; a shiver).

**Step 0 on 5.3, before any key.** Every Blender name in the method was verified on 5.2.3 only. On 5.3: run `q_rig_proofs.py` and
the method's probes again and record the results in the journal: actions and action slots (layered actions), NLA tracks with
strip influence, blend `COMBINE` and `REPLACE`, the action's `pose_markers`; `pose.breakdown` headless with its neighbouring frames
given; the key types `KEYFRAME`, `EXTREME`, `BREAKDOWN`; the handle types `ALIGNED`, `AUTO`, `AUTO_CLAMPED`; `graph.clean` on
channels; `pose.paths_calculate` (world and camera space) and reading `motion_path.points`; the Grease Pencil Line Art modifier,
`object.lineart_bake_strokes` and Grease Pencil onion skinning over the baked keyframes. Anything that changed name or behaviour is
fixed in this plan's section 9 before step 4.

### 9.1 Before any key (no Studio)

The tooling of 9.0, proved; the old takes archived. Then the planning steps of 14.0 use the same rig (as probes in a scratch file,
never the master).

### 9.2 The file

A fresh `InfT_v001.blend` from `q_rig_inft.py`; the proofs re-run on it. Imported, locked:
- **Travel** from `q_track.luau`, which requires `Core/QShape.luau`, `Core/Momentum.luau` and `CombatConfig`: 0 for frames 0-4, then
  the table of facts section 1.2 (50 rising 3.57 a frame, 40.02 studs at 31), then the exit eased by `Momentum` with W held (77.1 at
  38, 72.1 at 50). Travels for `InfTRun`: the run's speed during 0-4 at 18, 30 and 50 studs a second and the walk's at 3, 6 and 12
  (6.2b), then the jet. Travel variants
  for the stop: still from the swap frame (blocked, and short with the exit question answered "near 0"); on 2.5 studs over 2-3 frames
  (the exit kept at 80). A steering travel (1.5 degrees a frame, 39 in all) and an air travel (the same, sinking 0.7 studs, no
  floor). On its own NLA track (`GAME_Travel`), so muting it gives root space.
- **Markers:** scene markers `go` 5, `push1` 5, `push2` 16, `push3` 25, `cut` 30, `flight end` 31, touches 35 and 47; pose markers on
  the action `strike` 5 and `free` 38 (they travel into the bake).
- **The stance** on the controls (the method's snap from a plain posed rig): every part, the legs included, from the re-posed
  `InfStance` frame 0 as uploaded and listed on `STANCE_OWN_LEGS` (its bake read by commit, its hash in the journal, 4.1); never
  today's stance and never `Legs.bend`'s legs.
- **Preview actions:** `GAME_Sprint` (the Sprint, keyed onto the deform bones, on an NLA strip scaled to stride 1.36, and to 1.8 for
  the release and unpinned comparisons); `GAME_Stance` (the re-posed stance with its 0.9 s loop); and `GAME_Walk` (new in the third
  revision, 6.2b): the walker's legs made by the game's own walker in `Core/Legs`, run in Lune line for line from `LiveLegs` the
  way `gold/anim/live_run.luau` runs it, at 3, 6 and 12 studs a second, under the guard with the Sprint at the weight
  `SprintBlendLow` 6 and `SprintBlendHigh` 22 give at each speed, recorded onto the deform bones: a recording of the game's
  maths, not a pose.
- **The camera:** `GameCam` at the measured offset (12.1 studs behind the root, 4.7 up, about 15 degrees down), vertical field of view
  keyed per frame on `data.lens` from the facts' table (70 to 88.8 at frame 29 to 80.2 at frame 50, standing start; the running start
  column for `InfTRun`); `FixedCam`, the same place with the lens fixed at 70 (for the pose-change masks); `SideCam` beside the root
  at its height; a floor of 4-stud tiles so the speed reads.
- **References in the file:** A1's frames (Explosion Hero dash, 33.33-34.16 s) as the background of a reference camera solved to its
  behind-and-right view (the Posing From Reference Stills method: 70-degree vertical lens, pitch from the horizon, distance from part
  sizes); A3's behind shots (the jet dive) the same way; B2's side views (X-Catapult) and C1's side views (the jet-suit take-off) as
  side-by-side sheets against `SideCam`.

### 9.3 Writing before keying

The acting sentence (section 2) and, for every beat, one line per part (head, chest and hips, each arm, each leg, each foot) on what
it DOES, legs included, go into `animations/hand/q/InfT_journal.md` before the first key, copied from section 4 as agreed. A beat
where any part's line is "holds" is not designed.

### 9.4 Blocking (constant interpolation for the poses; a splined read for the timing)

**The keys, and only these** (typed by what they are; the same list as section 4, frame for frame; the table 4.0 is the planning
estimate beside them, never their values): 0 (stance, `KEYFRAME`), 2, 4 (`KEYFRAME`, the arms arriving at the fire), 6
(`BREAKDOWN`), 8 (push 1, `EXTREME`), 12 (settle, `BREAKDOWN`), 14 (cocked), 16 (fire 2), 18 (push 2, `EXTREME`), 22 (gather), 25
(fire 3), 27 (push 3, `EXTREME`), 28 (legs full), 30 (cut), 32 (arms widest), 35 (touch), 36 (toe-off), 38 (`free`), 41, 47
(touch), 51, 56; plus the feet's plant and lift switches on their own frames (2, 5, 35, 36, 47, 48: constant keys on the pins and
the `toe` and `toe_side` properties, not poses; frame 1 has none any more, 4.0). Not every control is keyed on every one of them:
about 6 keys a second per control, never one a frame. Everything section 4 gives at frames between these keys is a **spacing
intent**: a target read back from the spacing chart and the readout after the splining, never a key value.

**How each pose is set: by eye, never typed.** Control by control from the centre out (the method's order: feet and their plant
and lift switches, Body, Knees, head, arms), each change made in the viewport or as one `q_edit.py` nudge, rendered from the game
camera, the side and the front beside the reference frame, and judged there before the next change, with the readout beside it
(knee lead, socket, toe and reach error, floor, every pair's overlap, the side lean). On a planted frame `Body` (and the Knee's
forward slide) is moved by eye until the readout's toe error and reach error are under 0.02 and the socket error under 0.05
(method 3.6), wherever that leaves the hips. No value is typed from table 4.0 or from any number in this plan: the plan's numbers
say what to aim at and what to compare against; the renders and the readout say when the pose is there. The journal logs, per
planted key, the posed hip height beside the table's estimate.

**The blocking checks (the pose sheet).** Judged as one pose sheet of every key, from behind and the side with the reference above
each: every push is its own extreme with a visibly different silhouette from behind; the hands are behind the hips by frame 4; no
hand in front of the torso's front face from 4 to 29; frame 0 is the re-posed stance (the proof's 0.01 studs and 0.5 degrees);
the feet are where section 5 says; and the readouts pass: no sole corner under -0.01, no sole more than 0.12 ahead of its leg's top
where it is below it, toe and reach error under 0.02 and socket error under 0.05 on every planted frame, every planted frame
standing as 4.0 says (toe edge, corner or flat, never a tilted sole-centre pin), every limb pair inside section 5's limits, no leg
leaning out more than 2 degrees from frame 8 on; no key is a give-and-return of the kind 4.12 bans. **Not a check: matching table
4.0.** Where a posed hip, tilt or contact differs from the table by more than 0.1 studs or 3 degrees, it is written into the
journal, the beat's prose here is updated to match, and the pose is judged on its renders like any other.

**The stepped keys are for reading poses only.** On constant interpolation every part holds and then pops, about 6 times a second:
it always looks jerky and can never show rhythm, wobble, rocking or blur, which live in the in-betweens, and on it no velocity ever
changes sign, so the rocking table would read nothing. So the stepped blocking is judged only as the pose sheet above.

**The splined read (new in the third revision).** A copy of the blocking's action (`InfT_blockspline`, a throwaway action in the
same file; the master's action stays stepped until 9.6) is turned to Bezier with `AUTO_CLAMPED` handles on every key: no overlap,
no breakdowns, no hand-shaped handle. It is filmed at real speed from `GameCam` with the per-frame field of view, beside the J5
film through the same camera, and judged for 14.0 step 4's three questions: all the pushes count; it does not read as wobbly or
rocking (4.12); the arms do not read as flapping (4.4, 9.8). The rocking table and the flap measure (section 10, 9.8) are computed
on this copy, and both must agree with 14.0's planning film (the same rhythm chosen, the rocking and flap numbers no worse);
where they disagree, that is reported before the splining of 9.6 begins. Auto Clamped handles slow in and out of every key, so the
pushes read softer here than after 9.6: a push that counts here will count more; one that does not count here is not left for the
splines to rescue.

### 9.5 Breakdowns

With Blender's Breakdowner (`pose.breakdown`, always given the neighbouring key frames: without them it gives the wrong answer
headless), then nudged by eye: at 3 (the hands passing the hips), 10, 15, 20, 24, 33, 43.

### 9.6 Splining, beat by beat

Keys to Bezier, then each beat's curves shaped on purpose: the ignition's arms slow-out then steep into the fire (short outgoing
handle at 2, steep incoming at 4-5); every push extreme arriving at speed (`ALIGNED` handles, steep in) and carrying past (no
`AUTO_CLAMPED` stop at an extreme); the settle at 12 `ALIGNED` and long; the cocked right arm at 14 slow but not flat; the gather's
hips and legs still moving through 22-23 (the trough target of 4.6); push 3's spring with the shortest outgoing handle at 22-23 and
a slow carry after 27; the run-off with `AUTO` handles through `free` and no settle anywhere after 30. Checked after each change on the
curve and on the spacing chart of each part's end, against the spacing intents of section 4.

### 9.7 Overlap

The offsets of section 4.11, one slide per edit in the Dope Sheet, each judged on the motion paths and the ghost sheets, then
measured with `smooth.py` and the turns measure.

### 9.8 Motion paths

On the trackers (hands, soles, toes, head top, chest top), with `pose.paths_calculate` (`display_type` `RANGE`, `range` `SCENE`,
`bake_location` `HEADS`) and read back from `motion_path.points`:
- **World paths** (everything on): each planted sole and pinned toe is one point (2-5 for the right toe, 35 and 36 for the left);
  no carried sole skims the floor.
- **Root-space paths:** the same command with the `GAME_Travel` NLA track muted (a mute, not a script moving anything), so the paths
  are the body's own arcs without the run. Each hand draws a loop per push (out and back for push 1, a big overhead arc for push 2,
  up-and-over then down-and-back for push 3), never a straight line or a zig-zag; the head's path is the smallest of all; the hips'
  path shows the rise from 8 to 22 and the drop to 27.
- **Camera paths:** `use_camera_space_bake` on with `GameCam` active: each push changes the width or the height of the hands' and
  feet's paths as seen from behind; a push whose camera-space path is a short vertical flick is J5's "arms flapping" and is redone.
- **The flap measure (new in the third revision).** The J5 review read J5's pushes from the game camera as "the arms flapping up
  level with the shoulders", and the second revision raised the arms higher and more often (four vertical swings in about 0.3 s
  from behind, 4.4), so the hands' camera paths over frames 9-27 are measured, not only looked at. Each hand's path is read in
  `GameCam`'s space as three numbers a frame: across the screen, up the screen, and depth from the camera (studs, at the root's
  distance). Each rise-and-fall is cut at its highest frame into a rising half and a falling half: the right hand's reload and push
  2 (10-14 up, 15-18 down) and both hands' gather and push 3 (19-22 up, 24-27 down). At five heights spread evenly over the lower
  of the two halves' height ranges, the two halves are matched and their separation measured across the screen and in depth.
  **Pass:** at the middle three heights the halves are at least 0.6 studs apart across the screen or in depth (the loop is open,
  not one line travelled twice); each loop's width on screen is at least 0.4 of its height (a tall thin loop is still a flap);
  the reload's loop is open mostly across the screen (it goes out wide, 4.4) and the gather's mostly in depth (it comes in over
  the back, 4.6), so the two rises differ from each other as well as from the pushes; the left hand's height on screen rises by
  no more than 0.2 studs over 9-18 (only one hand moves up in the reload); and both hands rise together on screen only in 19-22.
  **Printed beside J5's same paths** (its bake at 432d6c9, frames 9-27 through the same camera, the loops cut at its own highest
  frames): the review called those flapping, so any loop as closed as J5's fails, whatever the numbers above say. Drawn as a dot
  sheet of the four loops from `GameCam`, rising half and falling half in two colours, J5's beside them.
Headless they are drawn as dot sheets by the method of `animations/hand/paths.py` (reading the points, placing dots: a drawing of
measured points, not a pose).

### 9.9 Onion skin

Blender has no onion skin for armatures (method 10.2). Two routes:
- **Live, Grease Pencil:** a Grease Pencil object with a Line Art modifier on the body; **its strokes are live for the current frame
  only, so Grease Pencil's onion skinning shows nothing from other frames until they are baked to keyframes** with
  `object.lineart_bake_strokes` (and cleared and baked again after each edit, `object.lineart_clear`). Then the onion settings
  (`onion_mode`, `ghost_before_range`, `ghost_after_range`, `onion_factor`, `use_onion_fade`) and the overlay `show_onion_skins`
  show the neighbouring frames while posing. This is a live-window tool: it needs your word to work in a visible Blender window
  (question 10). Step 0 checks it on 5.3.
- **Ghost sheets, always:** `onion.py` (see-through copies of the evaluated body every few frames, tinted by time, the key poses
  solid underneath): one sheet per push, frames F-4 to F+3, behind and side. If you do not want the live window, these are the only
  onion skin, and I say so in the report.
What to look for: spread ghosts at each push, bunched ones at the gather (but never piled), the order in which parts arrive,
nothing passing through anything.

### 9.10 Curve cleanup

The method's eight faults, in order: Euler flips (no channel jumps more than 180 degrees between frames), kinks (none), unwanted
overshoot (none after a settle key), limb roll (under 17 degrees a frame, review finding 3), stale keys (none: `bodycheck.py` jumps),
redundant keys (`graph.clean`, Clean Channels), dead tails (none: the clip never creeps; `InfTStop`'s 22-28 is the end fade), switch
pops (none). Baked before and after; the cleanup changes nothing by more than 0.03 studs or 0.75 degrees unless that change was the
point.

### 9.11 `InfTStop`, `InfTStopLow` and `InfTRun`

`InfTStop` is its own action on the same rig, keyed the same way from its own first pose (section 8), previewed with the flight held
and the stop fading in at the cut frames of its range (13 on) and three fade lengths over `GAME_Stance`. `InfTStopLow` is the
two override strips over `InfTStop` of section 8 (the body strip to frame 13, the right-leg strip to the end), previewed the same
way from cut frames 4-12. `InfTRun` is the override strip of 6.2, previewed fading in from `GAME_Sprint` in the four phase groups
at three speeds and two strides, and from `GAME_Walk` in the walk's four groups at 3, 6 and 12 studs a second (6.2b). All three previews
are also run through the game's leg maths (section 10, hand-off (d)).

### 9.12 The bake

`q_bake.py` mutes every preview track and writes, for each clip, `animations/hand/out/<Clip>.json` with **`id` and `name` both the
clip's name** (`InfT`, `InfTStop`, `InfTStopLow`, `InfTRun`), `<Clip>_bodies.json` (the layout `bodycheck.py` and `wobble.py` read, keyed by the
clip's name) and `<Clip>_markers.json`. **The bakes are in root space**: the HumanoidRootPart at the origin and the floor at y = -3,
as `blendclip`, `bodycheck.py` (`FLOOR = -3.0`) and `eclipse.clip` expect; the travel is never baked into them. World-space measures
(skate, planted drift, knee lead along the path) are made by `q_checks.py` inside Blender with the travel on. Every check below prints
the clip's name; a check that finds 0 clips is a failure.

---

## 10. The self-checks, with the exact commands

Run from the repo root (`C:\Users\spicy\OneDrive\Documents\Haymaker Tussle`) unless a folder is given, with
`PY="C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe"` and `B="C:\Program Files\Blender
Foundation\Blender 5.3\blender.exe"`. Shown for `InfT`; the same for `InfTStop`, `InfTStopLow` and `InfTRun` with their names. Each tool picks clips
its own way, so every bake has `id` = `name` = the clip's name, and every run must print that name. **The name check comes first:**
`smooth.py` raises an error on a missing name, so it runs before `knees.py`, which (until its small change of 9.0) exits 0 on a name
it never found.

| Check | Command | Pass |
|---|---|---|
| No stops, no kinks, no spin (and the name check) | `"$PY" gold/anim/smooth.py animations/hand/out/InfT.json InfT` | prints `InfT`; 0 stops between poses (J5: 4), the troughs at 13-14 and 21-23 at least 0.6 of the lower neighbouring push peak (4.6); no kink; no limb spinning more than 17 degrees a frame |
| Knee in front, foot behind (only frames with the torso tipped 41.4 degrees or less, the leg under about 69.5 and the sole within 0.4 of the floor) | `"$PY" gold/anim/knees.py animations/hand/out/InfT.json InfT` | with its change: it prints `InfT` among the clips read; 0 frames with a foot more than 0.12 studs ahead of its knee. Without the change, the smooth.py row is the name check |
| Legs keep time with the torso | `"$PY" gold/anim/leg_timing.py animations/hand/out/InfT.json InfT` | an `InfT` row is printed (not only the bank's tables); inside the bank's punch and walk values |
| Flow (a guide: written for strikes) | `"$PY" study/masterclass/tools/flowcheck.py animations/hand/out/InfT.json:InfT` | prints `InfT`; fewer than 3 misses |
| Body numbers | `cd study/masterclass` then `"$PY" tools/bodystats.py ../../animations/hand/out/InfT.json` | every value inside the pros' range, or explained (hand travel will be outside: the pros are 48 attack clips) |
| Limbs, floor, jumps, frozen (an extra screen only) | `cd study/masterclass` then `"$PY" tools/bodycheck.py "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/animations/hand/out/InfT_bodies.json" InfT` | nothing printed for limbs, floor, jumps or frozen stretches. It pairs only arm-arm, arm-head, arm-leg and leg-leg, reports only past 0.12-0.15 studs and a sole past -0.08, so its silence is not this plan's pass: `q_checks.py` holds the real limits |
| Wobble | `cd study/masterclass` then `"$PY" tools/wobble.py "C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/animations/hand/out/InfT_bodies.json" InfT` | no part's small reversals a second above the pros' worst tenth (the shiver guard; J5's hands failed this kind of measure). It counts only small reversals, so it cannot see the whole body rocking: the next row does |
| Rocking (new; the whole body; on splined curves only) | `q_checks.py` (below), its "rocking" table | computed only on splined curves (the splined read of the blocking, 9.4 and 14.0 step 4, then the finished clip), never on stepped keys, on which every part holds and pops and no velocity ever changes sign: the torso's pitch and roll in root space, frame by frame: every turning point of each (a frame where its velocity changes sign) whose swing since the last turning point is 3 degrees or more, counted per second and with its mean swing, over 5-31 and over 31-56; the same numbers printed beside it for the Sprint (one loop at stride 1.36) and for the pros' bank in `study/masterclass` (median and worst tenth, the same code). Pass: in 5-31 at most 6 pitch turnings (the design has 5, one per push or draw-back, 4.12) and at most 2 roll turnings; no out-and-back on any axis of any part above 3 degrees inside 4 frames that is not a named beat; in 31-56 within the Sprint's own numbers plus a quarter. Printed beside J5's numbers (its bake at 432d6c9) so the comparison with the clip you called "wobbly and shivery" is on the page |
| Flapping arms (new in the third revision) | `q_checks.py`, its "flap" table (9.8's measure) | over 9-27 every rise-and-fall of a hand an open loop in `GameCam` space (the halves at least 0.6 apart across or in depth at the middle three heights, width at least 0.4 of height), the reload open across and the gather open in depth, the left hand no more than 0.2 up over 9-18, both hands rising together only in 19-22; no loop as closed as J5's, printed beside them |
| Roughness (`flowcopy.jerk`), whole clip and per segment | `cd study/masterclass` then `"$PY" -c "import sys; sys.path.insert(0,'tools'); import blendclip, flowcopy; c=blendclip.clip(r'C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/animations/hand/out/InfT_bodies.json','InfT'); print(round(flowcopy.jerk(c),3))"`, and the same on the segments `q_checks.py` cuts | quiet segments (9-14, 19-23, 31-56) 0.05 or under (the Sprint is 0.043); push segments (3-8, 15-18, 24-28) 0.06-0.11 (a push is a snap by design); the whole clip 0.08 or under, which three snaps where the pros' clips have one may approach; J5 was 0.132, the ceiling never reached |
| What the game's legs do to it | `"$PY" study/masterclass/tools/legs_in_game.py animations/hand/out/InfT.json InfT` | reported (with `OWN_LEGS` the game leaves them during the clip; this shows what `LiveLegs` will do from 38) |
| All the method's new measures | `"$B" -b animations/hand/q/InfT_v###.blend --python-exit-code 1 --python animations/hand/q_checks.py -- InfT` | each row below |

**`q_checks.py`, with this plan's numbers (mine unless marked):**
- **Sockets:** each Knee's sideways and vertical place equal to the re-posed stance's own (to 0.001; the vertical one is its sink),
  forward slide from the stance's own value to 1.3; planted socket error under 0.05; toe and reach error under 0.02 on every toe
  frame; **no planted frame has a leg tilted more than 1 degree on the sole-centre pin** (every such frame must be on the toe or
  corner pivot, 4.0), printed as a list of every planted frame with how it stands (flat, toe edge or corner), its tilt and side
  lean, its lowest corner, and its toe and reach error.
- **Side lean (new in the third revision; 4.1):** no leg leaning out of its socket's upright plane by more than 2 degrees on
  `InfT` frames 8-56, `InfTRun` 5-56, `InfTStop` 0-11 (the left) and 0-16 (the right), and `InfTStopLow` 0-11 (the left); the
  right leg of `InfTStopLow` is at its stance lean from its landing. Printed per frame and per leg.
- **Every limb pair, raw depths, every frame**, including the pairs the older tools leave out: head-torso, arm-torso, leg-torso,
  arm-arm, arm-head, arm-leg, leg-leg, with the plan's limits (section 5: arm into leg, leg into leg and arm into head 0.05 or less; head into torso no deeper
  than the re-posed stance's own plus 0.10; arms into the torso no deeper than the Sprint's 0.50; legs into the torso no deeper than
  the deeper of the stance's own and the Sprint's own, both measured by the same code), with **the head as `act.py`'s 1.2-stud cube
  on the head's centre in every head pair** (section 5, "The head's shape"; never the 2 x 1 x 1 Head part), and every sole corner
  never below -0.01. Printed as a table of the deepest frame per pair.
- **Knee lead in the world, every frame** (because `knees.py` skips leaned, tipped and lifted legs): for each leg whose sole is lower
  than its top, the sole is never more than 0.12 studs ahead of the leg's top along the path.
- **Skate:** no unplanted sole within 0.03 studs of the floor while it moves faster than 0.1 studs a frame; planted soles and pinned
  toes still (drift under 0.005 a frame).
- **Held flight:** no window longer than 5 frames inside frames 5-31 in which every part's end stays within 0.5 studs of where it was at
  the window's start, in root space. (J5: 22 frames within 0.33.)
- **Each push changes the outline (the pose alone):** the evaluated body rendered as a mask from `FixedCam` (the game camera's place,
  lens fixed at 70) at each push extreme (8, 18, 27) against the pose just before its fire (4, 14, 22): overlap (intersection over
  union) 0.65 or less, and the outline box's width or height changing by at least 20 %; push 3's change the largest of the three.
  **And with the game's lens** (`GameCam`, the widening view): the same pairs, reported, with the pass that push 3's change still
  reads (overlap 0.7 or less) even after the view has shrunk the body.
- **Not J3, not J5, not the Sprint (measured, not asserted):** the masks of every flight frame 5-30 from `FixedCam`, against (a) the
  J3 bake (the `InfT` entry of `src/shared/Config/KitMoves/BlenderMoves.luau` at commit 7944fb3) and the J5 bake (the same entry at
  432d6c9) at the same clip frame plus and minus 3, and (b) every frame of the Sprint. First a calibration: J5 against J3 over frames
  10-31 (the review found the same outline there): their median overlap is the "same outline" level. **Pass:** every flight frame's
  best overlap with J3 or J5 at least 0.10 under that median and never above 0.70; push 3's frames 25-29 never above 0.65 against any
  J3 frame 10-31; every frame 5-30 never above 0.60 against any Sprint frame (the gather 19-24 included). A frame that fails is shown
  to you beside the frame it matches.
- **Hand-offs, by slerp of the baked Motor6D Transforms** (the way Roblox blends, not Blender's Euler blend):
  (a) **The run-off fade, frames 38-50**, blended with the Sprint pinned at `sprintAt` and at `sprintAt` plus and minus 3 Sprint
  frames, at stride 1.36, **with `LiveLegs` applied the way the game applies it**: `Legs.bend` (the game's own maths, through
  `gold/anim/legs_run.luau bend`) on the blended legs, weighted by the "own legs" share falling over 8.6 frames from 38 (`LiveLegs`
  line 259). Plus the unpinned comparison at strides 1.36 and 1.8 and three phases, and the pin's release at 1.8 (frames 50-65). Pass:
  no part's end moves further in one frame than its own speed in the frames before plus 0.1 studs; no foot under the floor; the
  torso's lean changes smoothly (no bob back toward upright); **the skate and knee-lead measures above, run on the blended result**,
  reported frame by frame with the clip's weight beside them (so the second stride's faults are shown as the Sprint's where they are
  the Sprint's); `sprintAt` reported as the phase that makes the 38-50 joint distance smallest. If `LiveLegs` moves the run-off's legs
  by more than 0.1 studs or slides a planted foot, change 5b is proposed to you.
  (b) **The stop swaps**: `InfTStopLow` from flight frames 4, 5 (case 6.8), 6, 8, 10 and 12, and `InfTStop` from 13, 16, 20, 22, 24,
  28 and 30 (30: a short run can swap at the cut), the flight held, the stop fading in over 4, 5 and 6 frames: no limb through another
  at any frame of any fade, no part's end moving more than 1.0 stud in one frame, no sole corner under the floor; **the hip line never
  more than 0.10 studs above the held pose's from the swap to the stop's frame 7, and never coming down faster than a fall from rest
  under the game's gravity (0.25 studs in 3 frames, 0.68 in 5, 1.74 in 8)** (section 8); from frames 4 and 5, the right toe's world
  place moving under 0.02 across the whole fade (it is planted on the same spot in both poses). Each printed with the hip line frame
  by frame beside the held pose's. And each stop's end fade (from 22.6 to 28) blended into `GAME_Stance` at four phases of its
  0.9 s loop: no contact moving more than 0.03 studs, no part's end more than its own speed before plus 0.1 (section 8).
  (d) **The press, through the game's leg maths** (rewritten in the third revision for `STANCE_OWN_LEGS` and the walking press).
  Shown as the game shows them: each frame's blended legs (the clip over the stance, the walk or the Sprint by the track's fade
  weight) put through `Legs.bend` (the game's own maths, `gold/anim/legs_run.luau bend`, as `legs_in_game.py` runs it) and lerped
  toward the keyed legs by `own`, with `own` reckoned as `LiveLegs` reckons it from the state before the press, twice: at today's
  rise of 12 a second, and at change 5a's rates (15 a second for `InfTRun`, 12 for the rest). The presses: `InfT` 0-5 from the
  re-posed stance on `STANCE_OWN_LEGS` at four phases of its 0.9 s loop (`own` already 1); `InfT` 0-5 pressed 1, 3 and 5 frames
  after stopping from a walk (`own` still rising, the stance still fading in); `InfT` at 1.4 studs a second (just under the line,
  6.2b); `InfTRun` 0-5 from the Sprint's four phase groups at 18, 30 and 50 studs a second (strides 1.36 and 1.8); `InfTRun` 0-5
  from the walk's four groups (left foot planted, passing, right planted, passing) at 3, 6 and 12, with `GAME_Walk`'s legs
  underneath. Printed per frame and per leg: the shown sole's centre and lowest corner, its contact against the keyed one, the heel
  angle and side lean shown against the keyed ones, the knee lead, and each planted foot's world drift. Rendered as a sheet, keyed
  beside shown, from behind and the side. **Pass:** from a settled stance, `InfT`'s shown legs equal the keyed legs on frames 0-5
  within 0.02 studs and 1 degree, and frame 0's shown pose equals the stance as shown before the press within 0.03 at every loop
  phase; pressed just after stopping, no foot moves more than 0.05 studs across the press; `InfTRun`'s strike on frame 4 shown
  within 0.05 studs of keyed from every group and speed; from a walk, no planted foot drifts more than 0.03 studs while it carries
  the weight, no sole goes under the floor, and no part's end moves further in one frame than its own speed before plus 0.1.
  Where 12 and 15 a second look the same for `InfTRun`, 5a is dropped (7.5a); where `InfTRun` reads wrong from 3 studs a second,
  the pair is shown to you and `InfTWalk` proposed (6.2b).
  (c) **The run start**: `InfTRun` fading in from the Sprint in the four phase groups at 18, 30 and 50 studs a second and strides 1.36
  and 1.8, and from the walk in its four groups at 3, 6 and 12, over 2, 3 and 4 frames: the limits of 6.2 and 6.2b.
- **Limb roll:** under 17 degrees a frame for every limb.
- **Plant switches:** at every lift, landing and toe switch no sole and no leg top moves further on the switch frame than the run's own
  step plus 0.05 studs.
- **Beats against the shape:** every push fire and extreme between frames 5 and 29 (the speed rises the whole time, so this checks that
  no push falls on the drop at 30); the arms-out reaction on the cut frame 30 within one frame.
- **Ends:** `InfT` frame 0 and `InfTStop`'s and `InfTStopLow`'s frame 22 within 0.5 degrees and 0.01 studs of the re-posed stance as keyed (its bake, 4.1); `InfT`'s frames 38-56
  never within 10 degrees of the stance's lean (it must still be running).
- **Seen from the game camera:** the parts each beat is about (the firing arm, the rolled shoulder, the hanging legs, the raised fists,
  the flying arms) at least half visible in `GameCam` (`motion_checks.py`, adapted to the travelling root).
- **The head's aim (rewritten in this revision; the first revision measured "the head's top within 20 degrees of the path", which
  every flight frame fails by construction, since an R6 head's top is 90 degrees from its face, 2 and 4.3):** (a) **the face**: the
  head's look vector is between 20 and 45 degrees below the path's horizontal on every flight frame from 8 to 30 (the range the
  head's shape allows, section 5; reset from the geometry pass), between 0 and 45 on 4-7 while it is carried down, never above
  level, and within 15 degrees of the path sideways; its tilt back on the torso never past the cap the cube allows, and its neck
  slide 0 when the tilt is 0, growing with it on the same keys, never over 0.20; (b) **the place**: the head's
  centre moves least of any part's end in root space over 25-28 (B2's fixed point), and less than the chest's top over every push
  window (F-1 to F+3); (c) **one way**: the head's pitch and roll relative to the world have no out-and-back above 3 degrees inside
  4 frames anywhere in the clip (the nods removed in 4.3-4.9 stay removed).

Any failure is reported to you with the piece as it is (your rule: I do not restart or patch on my own; one tiny change, such as one key
on a foot under the floor, I may make and list).

---

## 11. The filming

**In Blender (no Studio), by `q_film.py` from the master itself, at real speed, 60 frames a second.** The game camera with its field of
view keyed per frame, the side camera, the tiled floor. Each film says on screen what it cannot show (the camera's real follow, Roblox's
exact blend, the effects).
1. `InfT` from standing, full length into the Sprint, with the pin and `LiveLegs` modelled: three takes at `sprintAt` and plus and minus 3
   Sprint frames.
2. The same unpinned at strides 1.36 and 1.8, three phases each (so you can see what change 6 buys), and the pin's release at 1.8.
3. `InfTStopLow` from its six cut frames (4, 5, 6, 8, 10, 12) and `InfTStop` from its seven (13-30), at the chosen fade, with the
   hip line drawn on the frame so a rise is visible.
4. `InfTRun` from the Sprint in the four phase groups, at 50 studs a second and stride 1.8, and side by side with the standing start;
   `InfTRun` from a walk at 3, 6 and 12 studs a second (the walk's four groups, `GAME_Walk` underneath), and a press just after
   stopping, beside the standing start (6.2b).
5. Steering with A and with D (the turning travel); S at the set-off (the travel reversed, the body turning round over frames 5-11: an
   estimate, marked unmeasured); the air version.
6. Side by side with the references at their own speed: A1 against our `GameCam` from a camera solved to A1's view, B2 and C1 against
   `SideCam`, A3 against `GameCam`.
**Sheets beside the films:** every frame from 4 before to 3 after each push and each hand-off, every second frame elsewhere, from behind
and the side; the ghost sheets; the path sheets (world, root, camera space); the mask overlay of the four flight outlines on one image,
with their widths and heights written on it.

**In the game: one Studio visit, one window, after every no-Studio step is done** (through `studio.ps1 open -Session <name> -Place <the
game place>`, queued with `wait` if it is full). Export (`lune run export_hand_rbxm InfT InfTStop InfTStopLow InfTRun`), upload, sync, check the build
stamp against Git, Play (one player, in the one window) with the kit equipped through `AbilityEquip`. Film at real speed from the
player's camera: from standing, from a walk at about 6 and about 12 studs a second, a press just after stopping from a walk, from a short run and a long run (strides 1.36 and 1.8), with A, with D, S at the set-off, S mid-jet, from
the top of a jump, at a wall 10 studs ahead (a short run, `InfTStop`), at a wall 6 studs ahead (a stop near frame 8,
`InfTStopLow`), into a wall 2 studs ahead (no flight, `InfTStopLow` from the ignition), off a ledge. Measure what Blender cannot
know: the camera's field of view and offset every frame of a jet (to replace the table if they differ), how the 80 really eases, the
body's turn speed on an S jet, what the root does at a wall, whether the Sprint is in step at `free`, **and the local client's per-frame
flat speed through a wall stop** (logged to the output, saved as the trace the `remoteStop` spec replays, change 11). **No second client
and no local server test**: a two-player test opens a server window and client windows, each a Studio window counted against your
4-window cap, and `studio.ps1` only opens places, so it would go around the helper. What other players see of a wall stop is checked with
no Studio instead: the recorded trace replayed through `QClip.remoteStop` in the Lune spec, and the swap previewed in Blender at the frame
the spec gives. If you want a real two-client test later, it is its own queued visit with the window count stated first, and only with
your word. Then save, stop Play and close the window. The `piece-reviewer` gets the in-game film, the Blender films, the sheets, the
motion data, this plan and the references, never my opinion of the piece.

---

## 12. What is research and what is invention

**From the references (principles, never copied poses):** no wind-up, a still guard then a thrown body (A1); each push a different
shape, a roll in the burn (A1, A4); reload before every push and a quickening rhythm (A2); a quiet coast before an ignition, and the behind
view reading roll, width and foot height but not pitch (A3, A1); the arm travelling from above the shoulder to behind the hip as it fires,
a body briefly past its flight pose (B1); compact before the push, long at it, the flying stride with knee in front and foot behind, the
body carried clear of the ground, the head as the fixed point (B2); the free parts lagging then swinging, the pushing limbs firm, the knees
up and shins back (C1); stepping out of speed with the arms out, and a stop being a different action from a run-off (C2, A6); an
off-centre push turning the body (C3). From the vault: the dash's push past the travel pose and settle; the landing compression; the step
cadence from speed. From your rules: the chest throws the arm (now the first frame of every push), knee in front and foot behind, the
legs' outline decided by the hips on R6.

**From the code (facts, not choices):** every speed, distance, frame of the set-off, the flight's end, `free`, the fade lengths and how
they cut a clip, the field of view, the stride at the hand-off (1.36 from standing), the Sprint's poses, heights and phase behaviour, what
`LiveLegs` does and when, where the dust puff comes from, what "blocked" and "short" mean for the root.

**From R6's geometry (arithmetic, confirmed on the rig at the geometry pass):** the hip heights where folded legs fit, the one-frame touch
at 80 studs a second, the outline widths an R6 body can have; that a tilted sole pinned at its centre sinks an edge, and so every hip
height on a planted frame is the toe pivot's reach (4.0); that a planted foot in one baked clip can be unslid at one speed only (6.2);
that an R6 head's top is 90 degrees from its face (2); that a leg leaning out stands on its sole's inner corner (4.0); that a head
tipped back on its torso sinks into it, and how far (section 5). **From the game's Sprint (measured, facts 5.1):** the run-off's
turn and arm phase. **From the stance legs plan (your answers):** the wide-A stance this clip starts and its stops end on, played
on `STANCE_OWN_LEGS` (4.1).

**My invention, for you to judge:** the particular choice of four shapes and their order (two-hand wide and low, one-hand overhead with a
roll and a lift, a high ball with the fists closed on the head, a slam into a flat dart); the body lifting through the flight and dropping at push 3
(question 1); push 2 coming from the right hand and the roll going to the left; the left hand staying back as a second nozzle; the fire
frames 5, 16, 25 (until the blocking film); the arms out as the jets cut; the run twin's pull-up to 28 degrees; the dead-stop stop with
its impact, catch, recoil and a step back into the guard (until the dead-stop reference is studied), and its low start
`InfTStopLow` with the right toe kept on its stance spot; the toe-pivot control and the rule that every tilted planted foot is on
it; the run twin's one-frame toe strike; the head's target as its face and its place; the 0.15-0.5
stud surges; (new in the third revision) the legs straightening out of the A as each foot leaves the floor and stepping back into
it in the stops, left then right; the head's cube shape, its 0.10 limit and the neck slide up to 0.20; the reload's route out wide
and the gather's route over the back, so no hand travels one line up and down; the flap measure and its numbers; the run twin
chosen from 1.5 studs a second (change 8b); every number in the checks marked "mine"; the remote stop rule; the Sprint pin and its eased release.

**Two of your rules, and how this plan keeps them (no override).** The first version had the arm leading every push and the chest following
a frame later, against your settled rule "the chest throws the arm", without saying so. This version starts every push in the chest and
the firing shoulder one frame before the arm, keeps the fire on the arm, and lets the jet's push throw the body afterwards (4.11): both the
rule and the nozzle physics hold. Your Blender rule names "IK and foot locking (constraints)". On a one-bone R6 limb Blender's IK
constraint can only aim the bone's 0.4-stud stub, not the limb (method 3.1, probed), so the rig's "IK" is a constraint stack: a
`LIMIT_DISTANCE` reach of 2.0 studs from the Knee to the foot, `COPY_ROTATION` and `DAMPED_TRACK` aiming the leg at its foot, and the pins
(now including the toe pin) locking feet in the world. That is foot locking by constraints and the limb solved by them; it is not the
`IK` constraint by name. Question 9 asks you to accept it as the rig's IK.

---

## 13. What I am still unsure of

- **Whether hands behind read as "pushed by fire" before the effects exist** (carried over from J3 and J5). Without fire, push 1 may read as
  a swimmer's stroke and push 2 as a bowler's throw. The reload-and-fire shapes and the lift should read as propulsion better than J5's held
  wings, but only the film can tell. If it reads wrong, I show you the pair rather than guess.
- **The rhythm** (5/16/25 against 5/15/25 or two pushes): settled by the blocking film before the plan is final (14.0), not by the build.
- **Whether the lift reads as flying or as jumping.** A body rising 1.3 studs over 14 frames while it speeds up should read as being carried
  by the fire; if it reads as a hop, the gather's height comes down a third (your "do not jump to extremes") and the legs fold less.
- **Whether push 2's roll or push 3's counter-roll fights a turn** (6.4).
- **The dead stop's look,** until a dead-stop reference is studied (section 8).
- **The Sprint pin and its release.** It depends on code change 6; Roblox may not let a TimePosition set and an AdjustSpeed land on the same
  frame the way the preview assumes. Confirmed only in the Studio visit.
- **Roblox's blend.** The previews use slerp of the Motor6D Transforms with linear weights; whether Roblox blends an Action2 fade over a
  Movement track exactly so is not checked anywhere.
- **`LiveLegs` during the fade.** The preview models it from the game's own `Legs.bend`, but the weighting by the falling "own" share is my
  reading of `LiveLegs` line 259; the in-game film is the judge.
- **The camera's follow** in a turn or an S jet, and what the root does at a wall after a stop (sent on at 80). Not measured.
- **The air version and the ledge** may look wrong (legs bracing on nothing, strides in the air).
- **The stance is not posed yet** (rewritten in the third revision). Frame 0 and the stops' ends are the Inferno's re-posed wide-A
  stance, which the stance legs plan has designed and not keyed; its contacts, its sink and its head are estimates here until its
  bake exists, and the floor rows of the geometry pass wait for it (4.1, 14.0). If its step C changes the design (a different sink,
  a different lean, the right fist moved out of the head), the estimates move with it. Whatever faults it keeps show on frame 0 and
  the stops' last frames, and the report says so.
- **Blender 5.3.** Nothing of the method has been run on it yet (step 0).
- **The timing of the first moving frame** (5 or 6): every beat from 5 on may land a frame later in play than in Blender.
- **The planning sums for the feet** (4.0, 6.2, 8). Every hip height, tilt and contact in this plan is a 2D estimate on R6's sizes
  with the guard's turn and the stance's side lean included, made so the plan could be checked on paper; the posed values replace
  them (4.0). I expect posing to move hip heights by a few hundredths and the left foot's last planted frame by at most one (2 or
  3), but the re-posed stance is a turned, spread 3D pose not yet keyed, so its contacts may move more.
- **One baked run twin for every running speed.** The drive step is a one-frame toe strike because a foot held longer can stay
  unslid at one speed only (6.2). Whether a one-frame strike reads as a push at real speed, and whether its forward approach at 50
  studs a second reads as a skid, only the previews and the film can say.
- **The Sprint's own arm phase.** The game's Sprint swings the fist and shoulder on the landing foot's side forward, unlike a
  person; the run-off follows it because it blends into it (4.0, 4.9). If that reads wrong to you, it is the Sprint's to change
  (question 8), and the run-off would follow.
- **Rocking.** Whether five big turnings of the lean and a corkscrew roll in 0.43 s read as power or as rocking (4.12): judged at
  real speed on the splined blocking film before the plan is final (never on stepped keys), with three named remedies in order.
- **Change 5a** (now smaller). With the stance on `STANCE_OWN_LEGS` a standing press needs nothing; whether `InfTRun`'s rise of 15
  a second is visibly better than 12 from a walk or a run, only the press preview (hand-off (d)) can say.
- **The walking press** (new). Whether a run twin's toe strike reads right from a slow walk (3 studs a second) or needs a walking
  twin of its own (6.2b); and how the game's walker hands its legs over, which the preview models from `Core/Legs` and only the
  in-game film confirms.
- **The head's neck slide** (new). Whether a head rising up to 0.20 studs up its neck as it tips back reads as a neck extending or as
  a head coming off its body from the side (section 5); and whether the cube is a fair stand-in for the visible head.
- **Flapping** (new). Whether the reload's route out wide and the gather's route over the back are enough to stop the arms reading
  as flapping from behind, or whether the first remedy of 4.4 (the reload cocked at shoulder height) is needed: judged on the
  splined blocking film beside J5 (14.0 step 4).

---

## 14. Steps, with Studio and no Studio

### 14.0 Planning steps, before this plan goes to you for agreement (all no Studio)

Under your rule that planning is most of the work, these are part of the plan, not the build. They use the rig as a measuring tool in a
scratch file (`plans_v2/inft_probe.blend` in my scratch folder), never the master, and nothing from them goes into the game.
1. **Step 0 of 9.0** (the rig and the method's probes on Blender 5.3) and the tooling it needs to pose a probe: the InfT wrapper and its
   proofs. Without these the probe cannot be trusted.
1b. **The stance this clip stands on** (new in the third revision). The floor rows of step 2 and steps 2b and 4 wait for the
   Inferno's re-posed stance: the stance legs plan's step C done for the Inferno, `InfStance` uploaded and listed on
   `STANCE_OWN_LEGS` (4.1). The flight rows of step 2 (`InfT` 8-30, no foot near the floor) and step 3 do not wait. While they wait,
   the steps that need no stance go first, and the plan says which stance commit it was finished on.
2. **The geometry pass, posed by eye.** First the re-posed stance is read from its bake (4.1): its leg tops in the torso's own
   axes (so the Knee box's sideways and vertical values, the vertical one its real sink), its soles' centres, toe edges and
   contacts, each leg's forward tilt and side lean, its head's depth in the torso with `act.py`'s cube and its tilt, and its loop's
   sway at four phases; every planted frame below hangs on those. Then each pose below is posed once on the rig as a probe, **by
   eye, the way 9.4 sets a key**: control by control, each change made in the viewport or as one `q_edit.py` nudge and judged on its
   renders from `GameCam`, the side and the front, and on a planted frame `Body` moved until the readout's toe and reach error are
   under 0.02 and the socket error under 0.05 (method 3.6). Nothing is typed from table 4.0: the table is what the posed result is
   compared against. Each probe is then read back in absolute world numbers: the hip line's height and forward place, each leg's
   top, each sole's centre and its lowest corner, **how each planted foot stands (flat, toe edge or corner) with its tilt, side
   lean, toe error and reach error**, every limb pair's overlap (with the missing pairs and the head as the cube), the head's face
   pitch, its neck slide, and the tilt cap its shape really allows:
   - `InfT` 0, 1, 2, 3, 4, 5, 6 (the ignition: where the left's last planted frame really falls, 2 or 3; the right's corner on 2-5,
     still 14 out; the carried left's tilt, side lean and lowest corner on 3, 4, 5 and 6 and the right's on 6), 8, 12, 14, 16, 18, 22,
     25, 27, 28, 30, 32, 35, 36, 37, 38, 47 and 48 (the touches on their toe pivots, the hips at their reach; the swinging right leg's
     lowest corner on 35-38);
   - `InfTStop` 0, 3, 4, 6, 7 (the landings on the catch spots and the catch on the toe pivots, the forward sink of the compression),
     11, 13, 15, 16, 19, 20 and 22 (the left's step forward and out landing on its stance contact, the right's heel coming down and
     its step out landing on 19, the turn into the guard on the pivot turns), and its 28;
   - `InfTStopLow` 0, 2, 3, 5, 7, 13 and 18 (the right toe on its stance contact from frame 0, the left landing on 2, the hip line
     against the held poses of frames 4-12, the right leg's own strip against `InfTStop`'s hips);
   - `InfTRun` 0-5 at 3, 6, 12, 18, 30 and 50 studs a second (one probe per speed, the travel on): the strike's toe on frame 4 on the
     floor with its reach exact and its heel about 46, its lowest corner on 3 and 5 at least 0.1, the left's trail on 3-5, the toe's
     world speed on 3 and 5.
   The table 4.0, every leg line in sections 4, 6.2, 6.2b and 8 and every hip height are rewritten from what the posing gave (the
   posed values replace the estimates; both stay in the journal); any row that moves by more than 0.1 studs or 3 degrees has its
   beat's prose rewritten to match.
2b. **The press through the game's leg maths** (section 10, hand-off (d)): `InfT` 0-5 from the re-posed stance at four loop phases
   and just after stopping, `InfT` at 1.4 studs a second, and `InfTRun` 0-5 in the Sprint's four phase groups at 18, 30 and 50 and
   the walk's four groups at 3, 6 and 12, with today's `own` rise and change 5a's, as a keyed-beside-shown sheet. Its result is
   written into 4.1, 6.2b and change 5 (whether 5a is needed at all, and whether a walking twin `InfTWalk` is) before the plan comes
   to you.
3. **The outlines.** Mask renders of the four flight outlines (8, 18, 22, 27) and the cut (32), from `FixedCam` and `GameCam`, with their
   real widths and heights written into 4.3-4.8; the overlaps against the J3 and J5 bakes and every Sprint frame (section 10's measure), so
   "not J3" and "not the Sprint" are numbers in the plan before it is agreed. If the gather or the dart fails, the pose is redesigned here,
   on paper and in the probe, not in the build.
4. **The blocking film, from a splined read** (rewritten in the third revision). The key poses of the probe, set by eye as in step
   2, are first checked as a stepped pose sheet, for the poses only: stepped keys hold and pop about 6 times a second, always read
   as jerky, and cannot show rhythm, wobble or rocking, which live in the in-betweens. Then the same keys are turned into **a quick
   splined pass**: Bezier with `AUTO_CLAMPED` handles on every key, no overlap, no breakdowns, nothing hand-shaped. That pass is
   filmed at real speed from `GameCam` with the per-frame field of view, no effects, with the mask overlay as a second view: once
   with fires at 5/16/25, once at 5/15/25, once with two pushes (the gather and dart as the second). Beside each, the J5 film (its
   bake at 432d6c9 through the same camera). **Three questions are judged on it, at real speed, by me and by the reviewer blind**
   (given the films, the references, your J5 words and the J5 review's reading of its pushes as "the arms flapping up level with
   the shoulders", never my opinion): do all the pushes count; **does it read as wobbly or rocking**, the "wobbly and shivery ...
   too much salt ruins a dish" of your J5 verdict, at a larger size (4.12); and **does it read as flapping arms**, side by side with
   J5 (4.4-4.7). The rocking table (section 10) and the flap measure (9.8) are computed on this splined pass for each version,
   beside J5's, the Sprint's and the pros'; never on the stepped keys, on which no velocity changes sign. I pick the version where
   all the pushes count, nothing rocks and nothing flaps; if every version rocks, the remedies of 4.12, and if one flaps, the
   remedies of 4.4, are tried in their order on the splined pass and filmed again, and only then are the plan's frame numbers fixed.
   Auto Clamped handles slow in and out of every key, so the pushes read softer here than they will after the splining of 9.6: a
   push that counts here will count more; one that does not is redesigned here, not left to the splines. You get this film (and,
   if a remedy was needed, the before and after) with the plan.
5. **The dead-stop reference** (section 8), studied and written in.
6. **Pictures for your judgement.** One sheet that puts 4-6 key stills of the references I found (A1 at f4 and f15, A2's reload, B2's
   spring, C2's run-out; from the study's sheets in `plans_v2/jetref/`) beside the `GameCam` renders of the planned key poses, so you judge
   the shapes and my references from pictures, not from my prose.

### 14.1 After your agreement

1. **No Studio.** Your review of this plan, its blocking film and its picture sheet, and your answers to section 15.
2. **No Studio.** The rest of the tooling (9.0), proved; the old takes archived.
3. **No Studio.** The code changes of section 7 with their specs; the five project checks.
4. **No Studio.** `InfT`: file, imports, journal lines, blocking, pose sheet and its splined read (film, rocking and flap tables),
   breakdowns, splines, overlap, paths, onion, cleanup (9.2-9.10). Quick checks after the blocking and again after the cleanup.
5. **No Studio.** `InfTStop`, `InfTStopLow` and `InfTRun` (9.11), with their previews (the stop swaps and the press through the game's
   leg maths included).
6. **No Studio.** Bake, every check of section 10, every Blender film and sheet of section 11. Anything that fails is reported to you as it
   is, with what went wrong and whether I would fix or restart it.
7. **No Studio.** The `piece-reviewer` on the Blender films (one piece per run), in the background while I prepare the visit.
8. **Studio, one visit, one window.** Export, upload, sync, film, measure (section 11). Save, stop Play, close.
9. **No Studio.** The recorded speed trace into the `remoteStop` spec; the reviewer on the in-game film; the report to you; commit and push
   `combat-study`.

---

## 15. Questions for you (each with my suggestion)

1. **Lift the flying body?** On R6 a leg can fold under the body (knee in front, foot behind, sole clear of the floor) only if the hips are
   high enough: at the gather that is 1.3 studs above the stance's hip line. So: (a) **lift it**: push 1 stays low (your "LOW"), pushes 2
   and the gather carry the body up to 1 to 1.4 studs above the stance's hip height with the legs folding under it, and push 3 slams it down
   to about 0.6 above; or (b) **keep it low** all flight, accepting that every flight frame then has trailing legs, which brings back J3's
   outline in the legs and leaves the change of shape to the arms and the roll alone. *Mine: (a).*
2. **Several clips for one move.** The wall stop becomes its own clips, crossfaded in by code, because anything after `free` plays during
   the fade: `InfTStop` for a stop from a body in the air, and `InfTStopLow` for a stop in the first 12 frames, when the body is still
   near the floor (one stop clip would lift the body half a stud at the moment of impact from there, section 8). With the run twin that is
   four clips for the Jet Dash. Your "one clip each" was about floor and air. Are separate stop clips all right? *Mine: yes.*
3. **The legs out of the wide A and back into it** (new in the third revision; the old question 3, "the stance first?", is
   answered by your "Yes, legs first" and "Yes, wide A" of 2026-12-11, and this clip waits for the re-posed stance, 4.1). The clip
   starts, and the stops end, on the Inferno's wide-A stance, while your "legs never lean out to the sides" still holds for moves.
   My reading: each leg keeps the stance's side lean only while its foot stands on its stance place, and straightens under its
   socket as it leaves the floor (the left on 3-4, the right on 6-8; no leg leans more than 2 degrees from frame 8 to the end of
   the run-off); after a wall stop the feet land straight under the body and the A comes back in two steps as the guard closes, the
   left forward and out on 11-15, then the right out on 16-19. One exception: `InfTStopLow` swapped from frames 6-12 lands the right
   foot back on the stance spot it pushed off from a few frames before, leaning out 14 again. Is that your reading? *Mine: yes; the
   other way, closing the A in the stance before the jet, would put a step before the ignition and delay the move.*
4. **What kind of stop?** The stop happens when the root has already dead-stopped, so inertia throws the body forward into what stopped it.
   A **slam** (the body carries on over its feet, hands out to the wall, then recoils back into the guard) or a **planned brake** for the case
   where the wall was seen at the cast (rearing up, feet reaching ahead under the knees, a second clip)? *Mine: the slam for both, one clip.*
5. **After a stop, should the body still be sent on at 80 into the wall?** Today it is. *Mine: exit at the speed it had (near 0) for a stop;
   it is movement code, so only with your word.*
6. **The quiet before push 3.** The gather is designed to stay above smooth.py's stop line (0.6 of the push peaks around it). If the blocking
   film shows the ball only reads with a deeper breath, may it have **one named near-stop at frame 22**, the quiet before push 3, reported as
   that and nothing else? *Mine: only if the film needs it.*
7. **A bank into A/D turns** (your old suggestion list): leave until you have seen the rolls with steering. *Mine: wait.*
8. **The Sprint's own heel landing** (its foot lands 1.05 studs in front of its knee, and its feet skate), **and its arm phase** (the
   shoulder and fist on the landing foot's side come forward with it, where a person swings the opposite arm; the run-off follows the
   Sprint's phase because it blends into it, 4.0 and 4.9). It shows in every run and is most of what you see of this clip's second stride.
   A separate piece? *Mine: yes, after this; if the Sprint's arms change, the run-off's turns are re-read from it.*
9. **The rig's "IK".** A one-bone R6 limb has no chain for Blender's IK constraint to solve, so the rig solves the legs with a reach constraint,
   an aim and pins (feet and now toes locked in the world). Accept that as the IK your rule names? *Mine: yes.*
10. **A live Blender window for the onion skin.** Grease Pencil onion skinning (the onion skin your rule names) only shows in a visible window,
   with its Line Art baked after each edit. May I work in a Blender window you can see for the posing of the key poses, or should the ghost
   sheets be the only onion skin? *Mine: the window, for the blocking and the breakdowns only.*
11. **`InfTRun` before the example?** Most presses are from a run, where today the clip pops up to 2 studs. *Mine: yes, build it with the
   example.*
12. **References I found myself** (A1-A4, B2, B3, C1-C3, and the dead-stop one still to find): strike any you do not want learned from, from
   the picture sheet of 14.0.
13. **The head sliding up its neck** (new in the third revision). An R6 head tipped back on a nearly flat body sinks into the torso, so
   without help it can tip back only about 9 degrees and the face looks at the floor (59 degrees down at push 1). I propose the head
   rides up its neck by up to 0.20 studs as it tips, which allows about 30 degrees and keeps the face 26-44 degrees down: your "R6:
   aesthetics over anatomy" (slide parts where it looks more real). From the side it opens a small wedge under the chin. All right?
   *Mine: yes; if the side renders read it as a head coming off, the slide halves (cap about 22).*
14. **The run twin for a walking press** (new in the third revision). Today a press while walking (1.5 to 18 studs a second) plays the
   standing clip, whose planted feet would skate up to 1.5 studs. Change 8b makes `InfTRun` play for every press that is not from
   the stance, through a new number in `design/game.json` (`WholeRunTwinSpeed` = 1.5, `InfT` only). All right? *Mine: yes; if the
   strike reads wrong from a slow walk, I show you the pair and propose a walking twin.*

---

## 16. The acceptance check

**In your words** (yours, quoted): you watch it at real speed in the game, from behind, and you do not say "animation lacks oomph, reads like
a leaning slide", you do not say it "feel[s] the exact same as the shift dash", and you do not say it looks "wobbly and shivery". **In mine**
(the agreed plan's sentences, not yours): it reads as "fire bursts from the hands behind the body and drives it", the body "pushed from behind
by its own hands, harder and harder".

**What to watch, concretely** (jets on the floor forward from standing, one from a walk, one from a short run and one from a long run, one
aimed back with S, one from the top of a jump, one with D held, one into a wall):
- He starts in his wide-A stance. As each foot leaves the floor its leg tucks in under its hip, so the flying legs never splay;
  after a wall stop the feet step back out into the A, left then right, as the guard closes.
- In the first frames the hands go down and back, before the body moves; the guard opens and the body is thrown nearly flat, low, in about a
  tenth of a second. From a run, the fists drop out of the run and go back, the body rears up for an instant, and it is thrown just as hard;
  from a walk the same, with no rear-up and no foot skating; nothing pops at the press.
- From behind, the outline changes three times during the flight and never holds: wide and low; then tilted and lifted, one arm sweeping
  over and a foot high; then a tall ball, fists closed on the head and legs hanging under; then slammed down into a low flat streak rolled the
  other way. You can count the pushes.
- Before each push after the first, you see the hand come forward and round before it goes back, by a different way from the push:
  out wide to the side before the right hand's second push, in close over the back before the last. From behind the arms never
  flap: no hand goes up and down one line, only one hand rises in the reload, and both rise together only in the gather. No hand is
  in front of the chest during the flight.
- The last push is the biggest and comes as the jet is at its fastest.
- The legs are carried, never running, until the jets cut: they trail, rise, scissor, hang under the body and swing up behind, the knees
  always ahead of the feet where the feet are below.
- Nothing shakes and nothing rocks: every movement is part of a push, a reload or a reaction; no head nods, no part twitches out and
  back, and the body's surges and rolls read as pushes, not as a body swaying.
- When the fire stops, the arms fly out and the body runs it off: the first foot lands under the hips with the knee ahead of it and rolls off
  its toe without sliding (on the ball of the foot, heel raised), and the run becomes the game's Sprint with no bob, no settle and no snap. **What this cannot promise yet:** only
  that first touch is this clip's own. The second stride lands inside the fade, at about a quarter of this clip's weight, so you mostly see
  the Sprint's own foot there, with its heel landing and its skate, until the Sprint is fixed as its own piece (question 8).
- Into a wall, the body is thrown on into it, the hands go out to meet it, it catches on the balls of its feet, springs back and steps into
  the guard; no frame shows the body still flying while it is stopped, or running on the spot, or jumping from one pose to another, and a
  wall met early (or a wall right in front, with no flight) never lifts the body into a hop as it stops.
- With D held, the body turns with its path and the clip does not look like it leans the wrong way (or, if it does, you tell me whether the
  bank should come).
- At no frame does a limb pass through another or a leg's top sink into the chest, and no foot is under the floor or skating while it is the
  clip's; every foot on the floor is either flat under its leg or on the ball of the foot with the heel raised (in the stance's A,
  on the inner edge of the ball).
- The head leads: it is the front of the body, it stays steady while the body works behind it, and its face looks down the path; from
  the side it never looks as if it has come off the body.

**Measured before you see it:** every row of section 10 passes, or each failure is shown to you with the piece.

---

## Revision notes (2026-12-11, after the gap review of the first version)

- **Leg geometry (4.0, 4.3-4.9, 5, 8):** the first version's leg poses could not exist on R6 (the Knee slides along the torso's forward axis,
  0.93 down per stud at 68 degrees). Added an absolute table of every key's hips, legs and soles computed from R6's sizes, a geometry pass on
  the rig to confirm it before agreement, the lift as question 1, and the touchdown and the stop's poses re-derived from the Sprint's real
  heights (a one-frame touch plus a toe-off at 80 studs a second).
- **Push 3 (3, 4.7, 16):** an R6 dart cannot be narrow (4 studs minimum from behind) and the old dart was J3's outline. Push 3 now changes
  height, arm place, roll and leg place (tall ball to flat streak), with mask overlaps against J3, J5 and the Sprint as measured checks.
- **Hands forward (3, 4.4-4.6):** the claim "fists never forward" contradicted the beats; the left hand now stays back as a second nozzle and
  the gather raises both fists beside the head at lean 56 with the body lifted, so it cannot be a Sprint frame; a Sprint overlap check covers
  frames 5-30.
- **Near-stops (4.6, 10, 15):** the troughs are now targets in smooth.py's own terms (0.6 of the neighbouring peaks), with the parts that
  carry the speed named, and a question on one named near-stop.
- **Typed numbers (4, 9.4):** section 4 keeps only the values at 9.4's keys, the two lists agree frame for frame, everything between is a
  spacing intent read back after splining; the four per-frame toe-pin keys are replaced by a toe-pivot control proved before keying.
- **Tooling (9.0):** `q_rig.py`, `q_edit.py`, `q_rig_proofs.py` exist, untracked, another session's (Moonburst); never edited; the committed
  version or an unchanged hashed copy is used, through a new wrapper with `knee_up=0.0`, the stance's own Knee offsets fixed, a stated arm box,
  the toe pivot and a proof that fails if a Knee can move up. The stance's leg offsets were worked out at the leg tops (0.14 and 0.07 up), not
  the Motor6D values the method quoted (0.26 and 0.11).
- **Blender 5.3 (9, 10):** every path moved from 5.2 (removed from this PC) to 5.3, and a step 0 re-runs the proofs and probes on 5.3.
- **Your rules (4.11, 12, 15):** every push now starts in the chest a frame before the arm (the chest throws the arm), so no rule is overridden;
  the constraint-stack "IK" is stated and asked about.
- **The wall stop (8, 15):** redesigned from the dead stop the code really makes (the body thrown forward into the wall, a catch, a recoil, a step
  back into the guard), with a dead-stop reference to find, a question on slam or brake, and a 26-frame length that reaches the stance before the
  0.09 s end fade instead of a 14-frame creep.
- **The run twin (6.2):** written beat by beat for four groups of Sprint phases, with a pull-up to 28 degrees so the running throw keeps its size,
  previews at 18, 30 and 50 studs a second and both strides, and acceptance lines.
- **Studio windows (11):** the second-client test is gone (it would go around your 4-window cap); replaced by a recorded speed trace replayed
  through `remoteStop` in a Lune spec and the swap previewed in Blender.
- **Planning before building (14.0):** a stepped-key blocking film at real speed decides the push count and fire frames before the plan is final,
  and a picture sheet puts my references beside the planned poses for you.
- **Smaller fixes:** the head's true world pitch (25-36 degrees down) instead of "level"; every beat's legs act (no "holds"); the 24 % overshoot
  chosen over the vault's 45 % and why; the dust puff's real place (0.6 behind the root on the centre line); the life layer removed after your
  "wobbly and shivery" verdict; the second stride's weight stated and the blended hand-off measured for skate and knee lead with `LiveLegs`
  modelled; the stance's leg offsets mapped onto the Knee and the landing spots named; the stop's end timing under `SwingEndFade`; change 2's
  `short` written as new code and its `afterStartup` change limited to the KitT runs; change 4's order restated; stop previews from frame 30
  and the remote gap stated; roughness given per segment; the run-off keyed for stride 1.36 (the game's real value) with an eased pin release;
  `travelEnd` marked unused, not "for its users"; bakes stated in root space; `whole = true` on all three clips with a spec against `...RunRun`
  twins; `knees.py`'s false pass and its real skip rules; `bodycheck.py`'s missing pairs; motion paths' root space made by muting the travel
  track; the Line Art bake needed for onion skinning; HEAD updated to 3b311f6; whose words are whose marked throughout.

## Revision notes (second round, 2026-12-11, after the second gap review)

- **The head's target (2, 4.3, 4.4, 4.7, 10):** "the top of the head along the path" is gone everywhere. An R6 head's top is 90 degrees
  from its face, so that row failed every flight frame by construction. The head now has two targets: its face 20-40 degrees below the path
  (0-40 on 4-7), and its place, the part that moves least in root space over 25-28. The q_checks row is rewritten to measure both, plus a
  one-way rule (no head out-and-back above 3 degrees inside 4 frames).
- **Feet on the floor (4.0, 5, 8):** a tilted R6 leg pinned at its sole centre sinks one edge by 0.5 sin(tilt). So every planted frame now
  says how its foot stands: on the toe pivot if the leg tilts more than 1 degree, flat if it tilts less. `ground` is never used (it slides
  the contact and needs a Knee seat this rig forbids). The hip height on each planted frame is the toe reach's own. 4.0 has the left leg's
  tilts and lowest corners on 3-6 and the right's on 6. The touches at 35 and 47 are on the toe pivot, and so is the stop's whole brace.
  The first revision's frame-7 stop pins had both toe edges 0.27-0.33 under the floor.
- **The run twin's drive step (6.2):** re-derived per speed. A toe held 2-3 frames is impossible: at 50 it would need the hips 1.86 studs
  past the toe, and in one baked clip it slides at every speed but one. It is now a one-frame toe strike on frame 4: hips 1.96 on 3, 1.75 on
  4, toe 1.08 behind its top, heel about 46. The left leg trails, because a knee-forward left leg at 1.75 is under the floor. The previews
  report the toe's world speed at 18, 30 and 50.
- **Turn signs (4.0, 4.9, 4.10):** + is the right side back. The run-off turns follow the Sprint's own phase, measured: +9 (35), +4 (36),
  -5 (38), -15 (41), -8 (47), +10 (51), +16 (56). The prose had them counter-phase, and the table's +6 at 38 was wrong. The Sprint's arm on
  the landing side comes forward, unlike a person's, and that goes to question 8.
- **What `OWN_LEGS` really does (4.1, 7.5, 10 (d), 14.0 step 2b):** `own` rises over 4-5 frames, and `Legs.bend` acts at full strength on
  exactly the ignition's frames, so the first revision's "legs as keyed" was untrue there. Added: a preview of frames 0-5 through the game's
  leg maths, with and without the change, for `InfT` and every `InfTRun` group. Proposed: change 5a, `own` rates (1 at once for `InfT`,
  rising with the 4-frame fade for `InfTRun`, today's 12 for `BrzUp`), with the condition that withdraws it.
- **The low stop (6.7, 6.8, 6.9, 7.1, 8, 9.11, 10 (b), 11, 14, 15, 16):** the one stop clip would have lifted the body about half a stud at
  impact for swaps at frame 12 or earlier and in the no-flight case. New `InfTStopLow`: hips 1.87, the right toe kept on its ignition spot,
  the left landing on 2, merged into `InfTStop`'s recoil on 11-13. It is chosen by `QClip.stopFor` with `lowUntil` = 13/60. Both stop clips
  get an acceptance limit: the hips rise at most 0.10 over the held pose and never fall faster than a fall from rest.
- **Wobble (4.3-4.12, 10, 14.0, 16):** removed every one-frame or barely visible give-and-return: the head nods at 7, 22 and 26, the settle
  nod, the head's lag and catch, the -4 roll overshoot, the bob at 36 and the 56-to-54 settle. New rule: an out-and-back inside 4 frames
  is either a named beat or not keyed, and nothing under 5 degrees or 0.2 studs is keyed on its own. Added: a whole-body "rocking" measure
  (pitch and roll turnings a second, beside the Sprint, the pros and J5). The blocking film and the reviewer's brief now judge "wobbly or
  rocking" against your J5 words, with three remedies in order.
- **Facts re-checked:** the q_rig files are now committed by their session (f432795, checked at HEAD 6d9b84f). The rig is read from that
  commit, not from untracked copies. A toe-pivot heading turn was added to the wrapper's proofs.

## Revision notes (third round, 2026-12-11, after the third gap review)

- **The stance (4.0, 4.1, 5, 7.5, 8, 9.0, 9.2, 10, 13, 14.0, 15):** frame 0 and the stops' last frames are now the Inferno's
  re-posed wide-A `InfStance` played on `STANCE_OWN_LEGS` (commit 44c9471; the stance legs plan with your "Yes, legs first" and
  "Yes, wide A"), never `Legs.bend`'s legs, because the "corrected stance" the earlier revisions copied has its front leg 1.24
  studs off its socket. The contacts, the Knee box (its vertical value now the stance's sink, about 0.2, replacing "never a
  millimetre up into the torso") and the frame-0 proof are re-derived from that stance; the floor rows wait for it (14.0 step
  1b). The legs leave the A as each foot leaves the floor (frames 1-8) and come back into it by two steps in the stops (left
  11-15, right 16-19); `InfTStop` and `InfTStopLow` are now 28 frames with the stance at 22, `InfTStopLow`'s right leg on its own
  NLA strip. The old question 3 is answered; the new question 3 asks whether this is your reading of the A.
- **The walking press (6.2b, 7.5a, 7.8b, 9.2, 10 (c) and (d), 11, 13, 15):** a press at 1.5-18 studs a second was missing. It
  now plays `InfTRun` through change 8b (`WholeRunTwinSpeed` = 1.5, `InfT` only). Change 5a no longer gives `InfT` an instant
  `own`, which would have snapped a walker's legs away; only `InfTRun`'s rise follows its fade. Walking presses at 3, 6 and 12
  are previewed through the game's own walker (`GAME_Walk`) and are in both film lists. Question 14 asks for your word.
- **The blocking film (3, 4.12, 9.4, 10, 13, 14.0 step 4):** stepped keys cannot show rhythm, wobble or rocking, and no velocity
  changes sign on them. So the rhythm, the rocking and the flapping are judged on a quick splined read of the same keys (Bezier,
  Auto Clamped, no overlap) at real speed, and the rocking table and the flap measure are computed on it. Stepped keys are kept
  only for reading the poses.
- **No body typed from a formula (4.0, 4.2, 8, 9.4, 14.0 step 2):** table 4.0 is now a planning estimate, never a key. Planted
  frames are posed by eye until the readout's toe and reach error are under 0.02 (method 3.6). The blocking passes on the
  readouts, the silhouettes against the references and the beat checks, not on matching the table (J5's finding 7).
- **The head (2, 4.3, 4.4, 4.7, 5, 8, 9.0, 10, 13, 15):** the head-torso limit could not be met: any back tilt sinks a box head
  into the torso. The head is now `act.py`'s 1.2-stud cube in every pair, its limit is the stance's own depth plus 0.10, and it
  may slide up its neck 0-0.20 as it tips. That caps the tilt at about 30 degrees (9 without the slide), so the face is 26-44
  degrees down in the flight and the check's range is 20-45. Question 13 asks for your word on the slide.
- **Flapping (3, 4.4-4.7, 4.11, 9.8, 10, 13, 14.0 step 4, 16):** the second revision's arm raises were J5's flap made bigger. The
  reload now goes out wide and round, push 2 comes down the back, the gather comes forward and in over the back to close on the
  head, and push 3 opens out through the sides, so every hand draws an open loop. The left hand no longer rises in the reload. A
  flap measure in `GameCam` space uses J5's loops as the fail level, the blind reviewer is asked "does it read as flapping arms"
  beside J5, and three remedies are named in order.
- **Facts re-checked at HEAD 2763d0f:** `AnimController.luau` lines moved with `STANCE_OWN_LEGS`, and every cited line is updated.
  `LiveLegs`, `QClip`, `MovementController`, `DashFx` and `ClipBuild` are unchanged.
