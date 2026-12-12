# Beast: Claw Drag (`BstT` and its endings `BstTStop`, `BstTDrag`, `BstTHeave`), the full animation plan (v2, revised 2026-12-11, for the owner's review)

**What this is.** The complete plan for the Beast's Claw Drag body, written so the person keying it has nothing left to
guess. Nothing in it is built. It expands what you agreed on 2026-12-07 (`ringout_mobility_anims_v1.md`, section 8,
"Answered 2026-12-07", lines 716-725). Your words there, for this move, were exactly two answers:
- **Q5:** "Both Claw Drag bodies are keyed quickly (all fours, and the low lunge with a claw raking a groove) and shown as
  a pair in one film. The one picked is built." The "pair" is the two candidate bodies side by side in one film;
  `method_blender_r6.md` reads it the same way (line 960, "filmed as a pair").
- **Q6:** "The carry gets the dragging loop. The carry change only if the drag feels too even with someone in it."

And one answer that covers all four moves, **Q3:** "One clip each for the floor and the air. An air clip only for a move
that looks wrong in the film."

Nothing in those answers agrees to key the caught fighter, and nothing says "one clip per move". An earlier draft of
this plan (and of both research files) said both; that was my misreading, now corrected in all three files. Keying the
caught fighter together with the Beast is therefore a **proposal** in this plan (section 8.6 and question 9), with its
gains and its costs set out, and the default until you answer is the Beast's carry alone over the caught fighter's stock
reactions, which is what v1 (approved) described: "the catch is carried by the server, so the arms do not need to hold
anyone". The extra clips this plan proposes for the endings (`BstTStop`, `BstTDrag`, `BstTHeave`) are also a proposal,
asked in question 8.

It replaces section 3 of `design/kits/ringout_mobility_anims_v1.md`. It does not change the move: the three bites, the
skid, the catch, the carry, the throw and every combat number stay as `CombatConfig.Specials.BeastLeap` has them. Where
the plan needs a decision that is yours (a gameplay rule, a taste call), it asks in section 18 and says what it does
until you answer.

**Your newest rule, which this plan is written to.** "focus 90% of our power on planning and the rest can do execution
once we have planned to perfection. our plans must be ambitious to the highest degree, no cut corners." So every beat
names every part of the body, its frames, its curve, which part leads and which lags, what the camera sees, where it
comes from, and how it is checked; and every number that a rigid R6 body must obey (leg length, arm reach, the floor) has
been solved before it is written down, so the builder never has to choose which number to give up.

**What went wrong on the sister move, and what this plan does about it.** The Jet Dash J3: "animation lacks oomph,
reads like a leaning slide"; earlier, all the Q moves "feel the exact same as the shift dash". Cause (vault
`56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, last section): one lean that grew
over the whole move with nothing visibly driving the body, so it read as the game's Sprint (a 36-40 degree lean, both
fists forward in front of the chest) leaned further. J5 then failed review (`research/jet_dash_J5_review.md`) on ten
findings. Section 3 answers the oomph; section 4.7 maps each of the ten J5 findings to the place in this plan that
answers it and the check that proves it.

**The R6 truth about the claws, which shapes the design (section 4.2, mine, re-derived on 2026-12-11).** On R6 the arm
and the claws are one rigid part with no elbow and no wrist: the claws' middle tip is about 3.45 studs from the shoulder
pivot. But the rig is not a fixed strut. Every clip pose carries a translation per limb as well as a rotation (the
game's own `BstStance` slides each arm 0.63-0.9 forward and 0.63-0.77 down into its guard; `BeastMoves.luau`'s old
`BstT` slides the right arm 0.75 forward and 0.5 down), and the rig that already exists for this method,
`animations/hand/q_rig.py`, gives each arm a box it may slide in (along its length 1.0 either way, 0.95 forward or back,
0.9 inward; its header: "arms may slide inside a box"). The method narrows that to 0.7 on purpose (`method_blender_r6.md`
3.5, after the vault's "the pros slide an arm 0.5 to 0.7 studs only on purpose"). So a claw's reach is a band, not a
circle, and a claw CAN hold one spot on the floor while the body passes it, for as long as the shoulder's height and a
small slide out of the shoulder (this plan: 0 to 0.4) can absorb the change of distance. Worked out with real vectors in
4.2: a claw planted out to the side, about 60 to 70 degrees round from straight ahead, holds its spot through the load and
through the whole first frame of each surge (2.0 to 2.9 studs of the root's travel), about 3 frames, and through about 6
frames in the slower carry. An earlier draft of this plan claimed an "arc rake" that swept round under the shoulder while
staying still in the world; that geometry was wrong (its tip moved 0.8 to 1.7 studs a frame), and it is replaced by the
plant described here. Question 2 asks you about the bite with the real numbers.

**What this plan is built from** (read in full for it):
- the reference study `design/kits/plans_v2/research/claw_drag_references.md` (sixteen references; every principle and
  check below that is marked research comes from it);
- the project facts `design/kits/plans_v2/research/claw_drag_facts.md` (every code number below), re-checked against
  the code on 2026-12-11: no commit since 86710e7 changes the code this plan cites. The commits since then that touch
  `src/` (c779eb4, 13dee3a, 999ab66, 4e784fd, c7f41f4; HEAD is 70831c3) change `MapEnvironments`, `InterimHud`, the
  sounds and the Trickster's bombs; c7f41f4 touches `SpecialController`, `SpecialService`, `CombatConfig` and `Net` but
  not one line of the BeastLeap paths. Two line numbers moved: the remote mapping in `SpecialController` that was line
  757 is **line 762** today (`play.BeastLeap` is still line 560, both still `"DashPunch"`). `Core/QClip.luau` still
  returns `"jump"` to `free`; `CombatConfig` BeastLeap is still Startup 0.1, Count 3, Every 0.13, Peak 148, Low 30,
  SkidSeconds 0.27, Contact 5, CarryEvery 0.03, CarryGap 3.5, CarryCatchUp 8, Recovery 0.22. The working tree also holds
  another session's uncommitted edits to `KitFx.luau` and `CombatConfig.luau` (none in BeastLeap);
- the Blender method `design/kits/plans_v2/method_blender_r6.md` and the tooling that now exists for it (section 12
  item 1): `animations/hand/q_rig.py`, `q_rig_proofs.py` and `q_edit.py`, written by another session on 2026-12-11 between
  13:50 and 14:15 for the Moonburst fifth version and still uncommitted. This plan uses them as they are and lists what it
  needs added (claw pins, the claws, a horizontal knee for body B, a second rig only if question 9 is yes), to be added in
  coordination with the session that owns them;
- the move plan `ringout_mobility_anims_v1.md` sections 0, 1, 3, 6, 7, 8, 9; the game design in
  `ringout_rework_plan_v1.md` (Beast T) and `ringout_q_feel_plan_v1.md` lines 98-119;
- the J5 review, all ten findings; the sister plans `jet_dash_plan.md` (its endings: a separate stop clip swapped in by
  `QRunEnded`, section 6.16 and the code list after it) and `wingbeat_plan.md` (its per-frame wrap and landing rule,
  section 9 item 4). This plan uses the Jet Dash's swap for its stop, its carry and its heave, and the Wingbeat's wrap for
  its carry loop; it does not invent a third mechanism (section 12);
- the vault, only the folders that fit: `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash";
  "Jump and landing"); `08 Animation/03 Authoring/Animating Creatures and Monsters.md` ("Quadrupeds", the knuckle gait
  line); `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (last section and the J5
  subsection); `56 Field Notes/Session Review - Beast claws, stance and claw string (2026-12-06).md` (the only session
  review about this kind of piece: the knuckle edge on the arm's -Z face, on top in raised poses; claws hook toward the
  palm; "raise the torso rather than move the feet"; no counterweight arm; no stalls before the recovery; the 14-degree
  stance over the rejected 26); `56 Field Notes/Repeat Mistakes Checklist.md` (section 14.1 says which of its lines this
  plan overrides and why); `63 VFX Creation/VFX Reference Library.md` (the rows the study names);
- the project memories, each named where it applies: whole body moves as one, the chest throws the arm, knee in front
  and foot behind, R6 poses must be possible, R6 aesthetics over anatomy, movement realistic and curved, animate a person
  not a path, learn R6 principles not copy clips, animations must flow, movesets serve ring-outs, the Beast is claws,
  don't jump to extremes, films at real speed, references are examples to learn from, find references myself, compare my
  render to the reference.

**Evidence marks.** **(research)** = a reference in the study shows it; **(owner)** = your words or references;
**(measured)** = read from code or clip data; **(vault)** = a vault note; **(mine)** = my own choice or invention, open
to your veto. Every number is a **starting value** for the keying, set by eye with the method's edit tool one control at
a time and judged at real speed; none is a table typed into a script. Numbers that are geometry (a leg's tilt from its
hip height, a claw's slide from its pin) are solved values: if a pose is changed by eye, they are solved again from the
new pose with the readout, never kept from this page.

**Frames and space.** 60 frames a second; frame 0 is the press; the strike (the set-off) is frame 6. Forward is along the
travel from the root (the HumanoidRootPart, 3 studs up); "height" is studs above the floor; "out" is away from the body's
middle; "tip" is the chest's lean forward from upright (90 is lying flat, over 90 is nose down). A leg is 2.0 studs from
the centre of its top to the centre of its sole (q_rig's `LEG_LENGTH`), 2.06 to the front edge of its sole (a leg
standing on its toe). So a leg whose top is h high and whose sole is flat on the floor is tilted from the vertical by the
angle whose cosine is h / 2.0, and its sole is 2.0 x the sine of that angle behind its top; on its toe, use 2.06. Every
leg pose in this plan is written as the hip height, the tilt, and where the foot is, solved that way. A leg's lean **out to
the side** (seen from behind) is written separately, as the sole's distance out from the leg's top; the moves keep it at 8
degrees or less (section 4.9).

**Two stances: today's, and the wide A that is coming (section 4.9 in full).** Today's stance (`BstStance`, measured):
tip 14, chest turned 14.5 to its right, torso centre 2.94 high, hips 1.98 high and about 0.2 behind the root; head top
about 4.8; right hand end at 2.35 out, 2.80 high, 1.51 forward; left at 2.15 out, 3.05 high, 2.28 forward (its claw tip
3.84 forward); claws forward and a little down, knuckle faces out and up; right foot 0.75 out and 0.40 back, **left foot
leading** 0.75 out and 0.45 forward. Measured on 2026-12-11 from the clip data with Roblox's R6 joints: the right foot is
0.07 ahead of its leg's top along the leg's facing, the **left foot 0.48 ahead** of its leg's top (0.54 along the travel),
so today's stance breaks the knee rule by 0.36 on the left. **That stance is about to change.** You agreed on 2026-12-11
("legs first"; "Yes, wide A", for kit stances only) to re-pose every kit stance's legs (`design/kits/stance_legs_plan_v1.md`
sections 4 and 6; commits 7c567a0 and 4677e0a), and the Beast's design there is the widest of the eight: feet about 4
studs apart outside to outside, the legs 20 degrees out (front) and 24 out (rear), 6 and 10 degrees forward at the top
(so both knees lead their feet), the stagger only about 0.6, the body sunk 0.55 by riding the leg tops up into the torso,
and a slow sideways sway of about 0.2 stud every 1.6 s; once re-posed it joins `STANCE_OWN_LEGS` (commit 44c9471,
`AnimController` line 78, empty today) so the game plays its legs as keyed. Nothing of it is keyed yet (`KitMoves/Beast.luau`
was last changed in 9211a7b; the Tempest's K16 in f800161 is the only re-posed stance). So every frame of this plan that
starts on, ends on or passes through the stance is a **stance-bound section**, keyed last and solved from whichever
stance the game has when it is keyed; section 4.9 lists them, gives both versions, and sets the order.

---

## 0. The plan on one page

**The move as the player will see it (whichever body you pick).** The Beast drops. Its arms whip down first, its chest
follows, its lead foot steps back into a sprinter's block, and in five frames it goes from its upright Wolverine guard to a
body pressed low over the floor; on frame 4 its left claws slam into the floor out to the side. On the set-off frame its
rear leg drives off long behind and the whole body is flung forward past the claw, which stays where it bit while the body
shoots two studs past it, then tears free and is flung back as the rear leg kicks up behind: the longest, lowest shape
the game has ever shown. For a few frames it sails, gathering itself, the other claw already reaching ahead and the next
foot coming down under the hips; then the right claws bite out on the other side, that foot drives, and it is flung
again; then the left once more. Three bites, three claws holding the floor for an instant while the body is thrown past
them, three times the body goes from coiled to stretched. After the third it throws both claws forward and wide and digs
in, fighting the floor: the claws catch twice and tear free, jerking its shoulders up and over them, while its back feet
scrabble. When it stops dead, its hindquarters buck up over the anchored claws and land it in a crouch with its weight
forward, ready to run; if the player lets go, it stays in that crouch breathing, re-grips the floor, then heaves itself
slowly back up into its guard. If it meets someone, it rams into them head and shoulders first, the claws slamming down on
both sides, and drives them along, raking the floor wide of their feet, its hindquarters pumping, harder as the carry goes
on, until it heaves them up and off and surges on.

**Where the oomph comes from (section 3 in full).** From seven things, all keyed on the body layer and all placed on the
frames where the run's speed changes fastest (frames 4 to 9, 12 to 17, 20 to 25) or where it stops:
1. a muscled drop into a load no other move has, with the lead claw slammed into the floor on frame 4;
2. on every bite, a claw that **holds its spot on the floor through the surge's first frame** (pinned in the world for
   3 or 4 frames while the root moves 2.2 to 3.3 studs past it; solved for every bite of both bodies in 4.2), then tears
   free: a claw that visibly grips, and in the game too, because the clip is played by the distance the Beast has run,
   not by the clock (2.2), and the Studio visit measures the slip (0.3 studs or less);
3. on every bite, a **foot that really strikes the floor and drives**: it lands under the hips on the frame before the
   bite and leaves it on the push frame, the hips sinking into the push and firing up;
4. on every bite, the whole body going from coiled to stretched in about 3 frames, side length growing at least 0.8
   studs, a rear leg kicked up behind at the same moment;
5. between bites, a real coil (hips over the next driving foot, the chest pitching up, the next claw reaching);
6. a skid that fights the floor: claws thrown forward and wide, catching and tearing free twice, the body jerked and
   hauled back, the feet scrabbling;
7. a stop that bucks the hindquarters up over the anchored claws and throws the weight forward into a run-ready crouch.

**What it never looks like.** Never the Sprint (an upright wedge 4.8 to 5.2 tall, tip 36-40, hands forward in front of
the chest at 2.5-3.8 high with the claw tips up in front of the face, an even cycle): the Claw Drag's top is 2.5 to 3.3
(all fours) or 3.5 to 4.0 (low lunge) during the travel, its claws are below 1 stud of height for most of it, its rhythm is
three hard beats with floats, then a fight. Never the Shift dash (which shows the Sprint at a faster stride, one smooth
taper at 250 studs/s). Never the Maul (`BstR`: claws slashing at chest height, torso twisting every 0.13 s): the Claw
Drag's claws work at the floor and its torso pitches, it does not twist. Never J5: no outline held more than 8 frames
during the travel or 6 in the skid.

**The clips (question 8).** `BstT` (the run, frames 0-78, with its own stop at 40 and the aftermath after it);
`BstTStop` (the stop for a run cut short, swapped in from any frame before 40, and the stop behind a body that was never
caught; nothing in it ever reaches more than 2.4 studs ahead of the root, so it fits against a wall or a body, 4.8);
`BstTClose` (an 8-frame load for a press made with a fighter already within 4.5 studs ahead: the Beast sits back and ducks
its head instead of throwing it forward, 4.8 and 8.2); `BstTDrag` (the carry: a 6-frame ram, a 6-frame strain that waits
on still ground until the carry really moves the Beast, a 32-frame drive, then a 16-frame loop, the drive and the loop
played by the distance the Beast has been carried, not by the clock, so its gripping claws and feet stay put whenever the
carry starts; cut in the frame before the Beast's head would reach the fighter, 4.8 and 8.2); `BstTHeave` (the throw, about 12
frames, swapped in on the throw, then back into `BstT`). Swaps are the Jet Dash's mechanism (`QRunEnded` and a
`swapSwing` helper; section 12); no clip ever jumps its own time, and no clip needs a second track. `BstTCaught` and
`BstTTossed` (the caught fighter's half) exist only if you say yes to question 9. All of them are keyed in one Blender file.

**The order.** Stage 1 (no Studio): both bodies blocked for the empty run plus one blocked carry pose each, filmed side by
side with the Sprint and today's `BstDash`, sent to you to pick; it does not wait for the stance (frames 4-56 do not touch
it). Stage 2 (no Studio): the picked body finished, the endings and the carry keyed, every check run; its stance-bound
sections (the drop's first frames, every rise into the guard) are keyed only after the Beast's wide-A stance is re-posed
and on `STANCE_OWN_LEGS` (4.9, question 15). Stage 3 (Studio, one visit): wired, uploaded, filmed in the game at real
speed, empty and catching a bot that takes knockback, the claw slip and the carry's start measured, reviewed.

---

## 1. What is wrong now, and how to tell

### 1.1 The clip in the game today

The Claw Drag passes the side `"DashPunch"`, so it plays the Beast's dash punch `BstDash` (measured, facts 5.5).
`PlaySwing` jumps it to its `hold` frame 15 and plays it at speed 1. On the press timeline that means: frames 0 to 19, a
turned punch (chest turned about 100 degrees to its left, tip 31-37, the right claws thrust out at chest height); at
frame 19 the clip passes its `free` marker while the body is still over 18 studs/s, so it fades out over 12 frames into
**the stock Sprint**, which then plays through bites 2 and 3, the skid and any carry: hands pumping in front of the chest
with the claws up in front of the face, an even run cycle on a body that is surging and floating. The clip starts and ends
on the OLD stance (sink 0.28, turned 20), so it also pops against the new `BstStance` by 0.23 studs of height, 6 degrees
of turn and half a stud at each foot.

How to tell, in any Claw Drag today: from behind, the Beast punches, then runs like everyone runs. Nothing touches the
floor. The three speed jumps happen to a body whose shape does not change with them. With a catch, the bot slides along
in front of a Beast that is jogging with its claws by its face.

The existing `BstT` asset (109816013555116) is the old Pounce leap, made by `gold/anim/to_game.py` line 67; nothing plays
it and nothing in it is usable (an arch backwards, then a turned rake). The new clip takes its name.

### 1.2 What plan v1 (section 3) would have got wrong (facts section 8, and my own findings)

- **The lead side.** v1 made bite 1 the right claws with "the left arm draws back by the hip". The stance leads with the
  left foot and the left hand (claw tip 3.84 forward against the right's 2.97). Swapping hands in a 6-frame startup costs
  frames and reads as a wind-up the wrong way. **Here bite 1 is the left claw**, the hand already forward.
- **"The right claws rake back along the floor under the chest" (frames 6-9).** Raking straight back under the chest
  needs the claw tip to come closer to the point under the shoulder, which with the shoulder near 2 studs high means
  sliding the arm 1.5 to 2 studs out of the shoulder: far past the method's 0.7. And at bite speed the method already
  warned (its 3.7) that a claw dragged with the body reads as a drag, not a bite. **Here each bite is a claw planted out
  to the side that holds its spot while the body passes it (4.2).**
- **The chest at 45 to 55.** Only 9 to 19 degrees past the Sprint's own lean, head top about 4.3: the "Sprint leaned
  further" that sank J3 (facts 7, references 6.1). **Here the low lunge travels at about 62-68 with its hips near 1.5, all
  fours at about 85-95.**
- **`free` at frame 29.** The skid is still at 30 studs/s; FREE_AFTER would fade the whole skid and recovery out into the
  Sprint within 12 frames. **Here `free` is 38** (section 4.5 explains the 2-frame margin past the 35.9 in the facts).
- **"Skid to frame 45, recovery 45 to 58."** An uncut run stops dead at 40.3, not 45.6. **Here the stop is keyed at 40,
  and the frames after it are built for the run-off first (section 4.5).**
- **The carry loop "when the wait ends goes back to the bite it was in", "after the carry the skid and the throw
  follow".** In code the throw comes first (server time, about frame 53-59 on the Beast's screen), then the remaining
  bites resume from where the shape clock stopped, then the skid, usually cut by the 1.41 s flight cap. **Section 8 keys
  it in that order.**
- **"The release rake lines up with the throw within 0.1 s"** cannot be a fixed frame of `BstT`; the throw is decided by
  the server's clock. **Here the throw is its own clip, `BstTHeave`, started by the throw's signal.**
- **The carry loop triggered by "the run waits behind its catch".** The Beast also waits behind anyone in its lane who
  was never caught (a blocked catch, a still dummy), for up to 1.3 s. A loop keyed for dragging someone would then paw
  the floor behind nobody. **Here the ram plays on any hold (it reads as slamming into a body either way), the drive only
  with a real carry signal (section 12), and the stop takes over if no carry comes (section 8.2).**
- **"Claws about 1.5 studs in front of the lead foot" at set-off** is at or past the claws' floor reach at chest 45 with
  a 0.3 sink (facts 6.2). Both bodies here sit lower, where the reach is longer.
- **"A still body", "a frozen end pose", "the carry pulses".** None of these exist in the code (facts 8.4, 8.11).

---

## 2. The actor, and the move the clip must fit

### 2.1 The acting sentence (mine; memory "Animate a person, not a path")

The Beast is a Lethwei fighter who has grown claws, and the Claw Drag is the moment he stops being a boxer and becomes an
animal: he throws himself at the floor and pulls the ring towards him with his claws, three great hauls, then digs in to
stop. He is not running and he is not dashing; he is **climbing along the floor**. If someone is in the way, he does not
hit them, he goes through them: he rams them with his head and shoulders and keeps clawing, driving them like a rugby
forward, and when he has carried them far enough he heaves them off and pounces on. Lethwei's "crowd them" is the whole
idea: he runs through you, not at you. The movesets-serve-ring-outs memory is served by the carry: the move exists to
drag someone towards the edge, so the carry is the part of the move that must read best, and the catch (the moment he
meets them) is the frame it must read hardest.

### 2.2 The run, measured (facts section 2; ideal 60 fps, a standing press, nothing in the way)

| Frame | What the run does |
|---|---|
| 0-6 | the startup: the root does not move (from a standstill) |
| 6.0 | bite 1 starts at 148 studs/s (2.23 studs between frames 6 and 7, 1.79 between 7 and 8, 1.41 between 8 and 9), eases (squared) to 30 |
| 8.6 | the end of bite 1's hard third: 4.9 of its 9 studs are done |
| 13.8 | bite 2 starts (measured in play: 129 peak) |
| 16.4 | the end of bite 2's hard third |
| 21.6 | bite 3 starts (measured in play: 136 peak) |
| 24.2 | the end of bite 3's hard third |
| 29.4 | the skid starts at 30 studs/s, falling in a straight line |
| 35.9 | under 18 studs/s (the run-off threshold) |
| 40.3 | "arrived": the Beast stops dead from about 10 studs/s; 30.66 studs travelled |
| 45.6 | the shape's own end (never played) and the end of the lead |
| 58.8 | the end of the endlag (it blocks new moves, not running) |

Between bites the body floats at 0.5 to 0.85 studs a frame; on each bite's first frame it moves 2.0 to 2.2: a 4-to-1
change every 8 frames (facts 7). There is no steering, no lean from the code (every degree of lean is in the clip), the
body faces its travel every frame, and the camera widens by up to 3.92 degrees for the first 4.6 frames of each bite.

**The lag between the clip and the run, and why the clip is played by distance, not by a clock.** These frames are the
shape's ideal clock. In the game the flight starts about one frame after clip frame 6, and its clock starts on the step
after the first that moves it (`MovementController` lines 1471-1479; facts 2.2, "give or take one frame"), so a clip on
wall time runs one to two frames ahead of the speed it is drawing: at clip frame 36 the root is still at about 19.6-20.6
studs/s, and the real arrival falls at clip frame 41-42. That matters most exactly where this plan puts its oomph: at bite
speed one frame of offset between the clip and the root is 1.8 to 2.2 studs (the surge's first frame), so a claw keyed to
hold its spot would slide that far in one frame and read as the rake or the leaning slide this plan rejects. Slaving the
clip to the shape's clock (`shapeT`) is not enough either: `shapeT` counts from the step that writes the velocity, while
the root's displacement comes a physics step later, so a 1-frame residual is likely, and "within a frame" is 2 studs.

So `BstT` is **played by the distance the root has really moved** (12 item 3): from the first step the flight moves the
root, its time is `6 + 60 x QShape.timeAt(shape, runDist)`, where `runDist` is the root's measured flat movement along the
run since the flight began, summed step by step only over the steps on which the shape's clock runs (not while held behind
a fighter or carried; each step's displacement is credited to the state of the step that asked for it), and `timeAt` is the
exact inverse of the shape's own distance curve (the table printed above: 2.23 studs at frame 7, 4.01 at 8, 8.61 at 13,
9.50 at 14, 11.63 at 15, 17.72 at 21, 18.97 at 22, 21.02 at 23, 30.61 at 40). A claw keyed in Blender to hold its spot
against `GAME_Travel` (the same curve) then holds its spot in the game whatever the frame rate, the first step's timing or
a hitch, because the pose is chosen by where the root is, not by when. Before the first moving step the clip runs on wall
time (the load, 0-6) and waits on frame 6 if the root has not moved yet (the push pose held until the body really goes,
which is true to the body); after the flight ends it runs on wall time from wherever it is (the stop, the aftermath). Two
guards: the time never goes backward, and it never advances more than 3 frames in one rendered frame (a hitch shows as a
skipped pose, never as a claw sliding). The markers in 4.5 keep their two-frame margin in case the sync is not built.

**What the player must see in the game, measured (the acceptance number).** On the Beast's own screen, each bite's
pinned claw tip moves **0.3 studs or less in the world** over its pinned frames (bite 1: 4-7; body A's bites 2 and 3: 13-15
and 21-23; body B: 5-7, 13-15, 21-23), measured in the Studio visit from a per-frame log (14 step 10): on every rendered
frame, after the animation and the physics of that frame (`RunService.PostSimulation`), the root's CFrame, each arm part's
CFrame (which already carries its `Motor6D` transform), the swing's `TimePosition`, `runDist` and `shapeT`; the claw tip is
the arm part's CFrame times the tracker's arm-space point (0, -2.9, -0.28, with the mounting of 4.3). The pinned frames are
picked by `TimePosition`, and the slip is the largest flat distance between any two of the tip's world positions on them.
Two runs from a standstill, at the frame rate the Studio window gives and once with the window's frame rate capped at 30
(the hitch case), each bite measured. **If a bite slips more than 0.3:** first read the log for the cause. A constant
offset (the tip sliding the same way on every pinned frame, the clip leading or trailing the root) is a sync fault: the
distance map is shifted by the measured offset (a per-clip `syncStuds` field added to `runDist`, set from the log), never
re-keyed. A slip that comes and goes with the frame (uneven physics steps) is answered in the keys: the claw's first frame
after its pin is keyed as a short drag on the floor (the tip still on the floor, sliding back up to 0.5 stud) before it
lifts, so a frame of error reads as the claw being torn along the floor, not as a planted claw sliding. If neither brings it
under 0.3, the report says so with the numbers, the film is shown at real speed, and you judge it.

**What other screens show.** Other players' clients (the victim's included) have no `shapeT` and no flight; they draw the
Beast from the replicated root, smoothed and a little late. They use the same rule on what they draw: `runDist` is the
drawn root's flat movement along the Beast's facing since it first moved more than 0.05 from where it pressed, and the
clip's time follows it exactly as above (12 item 3(g)). Because the pose then follows the root as drawn on that screen, a
pinned claw holds on that screen as long as the drawn root moves along a straight line, whatever the smoothing does to its
speed; what remains is the replication's sideways and up-and-down wobble and the frame or so its start is detected late
(the load is on wall time, so a late start delays the first bite's pose, it does not slide it). I expect under 0.3 there
too but cannot promise it: it is measured from a second client only if two Studio slots are free (14 step 10), otherwise it
is reported as not measured. If the other-screen sync is not built, other screens play `BstT` on wall time from
`SpecialStarted` and **will** show the slip (1.8 to 2.2 studs a frame of offset, on the three bites' pinned frames). I
judge that acceptable only as a fallback: from the victim's view the slip is along the line of sight and foreshortened,
and a bystander sees the move small and from afar; the Beast's own player, who sees it biggest, always gets the sync.

### 2.3 What plays when (the clip map)

- **`BstT`** plays from the press on the Beast's screen and on every other screen (after the mapping change in section
  12; today `"DashPunch"`). Markers: `strike` 6, `free` 38, `arrive` 40 (the frame of its own stop), no `hold`. It is
  `whole`, Action2, not a loop, 79 frames (0-78), `limb = "Left Arm"` (bite 1's claw; section 12 item 7). Its clip entry
  names its stop clip (`stop = "BstTStop"`, the Jet Dash's field).
- **`BstTStop`** replaces `BstT` (a swap, never a time jump) when the run ends before `BstT`'s `arrive` for any reason but
  a stun or a knock: a wall ("blocked"), a run cut "short" at the cast, the 1.41 s flight cap during a carry's skid
  ("arrived" early), or a hold with no carry (8.2); and at **any** frame when the run was going to end near a wall (4.8).
  About 40 frames: a slam onto both claws planted out at the sides, a buck that goes up rather than forward, the crouch, the
  aftermath; no part of it more than 2.4 ahead of the root on any frame (4.8). Action2, `strike = 0` so a punch can cut it
  like any swing (the Jet Dash's rule for `InfTStop`), `free` 6. When the hold it was entered from lets go with no carry on,
  it swaps back to `BstT` at the shape's time (12 item 4).
- **`BstTClose`** replaces `BstT` at the press (a swap at frame 0, where both are the stance) when the press-time lane test
  finds a fighter in the run's lane within 4.5 studs ahead (4.8). Frames 0-8: the drop done sitting back, head ducked, both
  claws slammed wide on 5; frame 6 equals `BstTDrag` frame 2 (the contact, claws down) on every control, and 6-8 drift by
  under 0.03. `strike` 6, `limb` `"Left Arm"`, Action2. At the flight's first step it is cut to `BstTDrag` at 2 (held at
  once) or swapped to `BstT` at the shape's time with a 3-frame fade (the fighter moved out of the lane).
- **`BstTDrag`** replaces `BstT` on the Beast's own screen by a **cut** (no fade) on the step before the Beast's pose would
  reach the fighter in front (4.8; usually the step before `heldBehind` turns true, sometimes two), or when the carry
  signal arrives, on other screens. Frames 0-6 the ram on wall time (frame 0 the duck, 1 the contact, 2 the claws slam),
  6-12 the strain (`wait_start` 6, `wait_end` 12, frame 12 equal to 6 on every control), wrapped on wall time while the
  carry has not yet moved the Beast; from the carry's first moving step the clip is played by the distance carried (12 +
  2 frames a stud, the drive 12-44 and the loop 44-60, `loop_start` 44, `loop_end` 60, wrapped while the carry signal is
  on; 8.2 and 12 item 4). Action2, `strike = 0`, no `free`.
- **`BstTHeave`** replaces `BstTDrag` (a swap) on the throw's signal; about 12 frames; at its end `BstT` is swapped back
  in at the shape's time (the run resumes where its clock stopped). Action2, `strike = 0`.
- **After `BstT` or `BstTStop`**: the stance (`BstStance`, Idle) under the last 5.4 frames' fade (SwingEndFade), or the
  Sprint if the player runs off after `free` (FREE_AFTER fade, 12 frames).
- **The caught fighter**: today and by default, its own stock reactions (the catch's flinch, the hit-stop shake, the
  knockback the server gives it, AirTumble after the throw). Only if question 9 is yes: `BstTCaught` and `BstTTossed`
  through `SetCutscene` + `SyncClip` (section 8.6).

---

## 3. Where the oomph comes from, and how this differs from the Sprint, the Shift dash, the Maul and the Jet Dash

### 3.1 The oomph, exactly

Every item below is a key pose on the body layer (`BODY`), so the method's mute test (muting `LIFE`) cannot remove it.

1. **The drop and the slam (frames 0-5).** The body goes from the stance (head top 4.8) to its lowest compact shape by
   frame 5. This drop is faster than a fall (the torso centre comes down 1.05 studs in 5 frames, about 1.4 times the pace
   of a free fall from rest), so it is keyed as what it is: **a muscled level change**, a wrestler shooting in or a
   sprinter dropping into the blocks. Most of it is the torso pitching forward about the hip line (the hips themselves
   drop only 0.13), driven by the arms: they whip down first (frame 1), the shoulders lead the chest, the chest leads the
   hips, and the head arrives last. The lead (left) claw **slams into the floor on frame 4**, out to the side, and the
   body settles onto it on frame 5: the claw is on the floor two frames before the surge, so the surge reads as caused by
   it. Research: Marani 4.4 (the claw already on the floor during a still load, the travel then near-instant), JJS 4.1 (a
   low loaded hold, hand down), Shadow1-1 4.10 (a 1.2-stud drop in 6 frames into a hand-planted pose, then a hold), the
   vault's dash principle ("a still readable load, a near-instant release"). **The stance changes how big this drop is
   (4.9).** From today's upright stance (head top 4.8, torso centre 2.94) the drop is a fall of the whole body plus a pitch;
   from the wide-A stance (sunk 0.55, head top about 4.3, torso centre about 2.4) it is mostly the pitch, because the body
   already starts low: the torso centre then comes down only about 0.4, and the change the eye reads is the shape (an
   upright wide A becoming a long low wedge, the chest going from 14 to 88 degrees in 5 frames) rather than the height. The
   checks follow the stance: the head top at frame 5 is at most 3.0 (all fours) or 3.65 (lunge) whichever stance it starts
   from, so the head top drops at least 1.8 or 1.15 from today's stance and about 1.3 or 0.65 from the wide A; the left claw
   tip within 0.03 of the floor on frames 4 to 7; the arms' first frame of motion is frame 1 and the head's last frame of
   drop is 5 or 6 (the overlap readout).
2. **The grip (each bite's contact to its first surge frame).** The striking claw lands out to the side, about 58 to 67
   degrees round from straight ahead, on frames 4, 13 and 21 (body A; body B lands on 5, 13, 21), and is **pinned in the
   world** until the first full frame of the surge has passed: frames 4-7, 13-15, 21-23 (B: 5-7, 13-15, 21-23). While
   pinned, the shoulder's height and the arm's slide out of the shoulder (0 to 0.4) take up the change of distance, which
   is what lets one spot hold: the slide is smallest on the frame the shoulder passes beside the claw and largest at the
   landing and on the last pinned frame. Every pinned frame of every bite, both bodies, is solved and printed in 4.2 with
   the shoulder's height, its distance ahead of the root, the claw's distance and the slide. On the next frame the claw
   tears free and is flung back and up with the body. The player sees a claw that stays where it bit while the root shoots
   2.2 to 3.3 studs past it, then a claw flung free. Research: the cheetah 4.12 ("front legs catch and pull the body over
   them"), MVC2 4.7 (each beat readable when it makes a fresh mark in a new place); the geometry is mine (4.2). Check in
   Blender: the striking claw tip's world speed is 0.03 studs a frame or less on every pinned frame, and its slide out of
   the shoulder is 0 to 0.4 (0.40 allowed on a landing frame only; 0.35 on every other pinned frame), against `GAME_Travel`.
   **Check in the game** (2.2): the same tip's world slip over its pinned frames is 0.3 studs or less on the Beast's own
   screen, from the visit's per-frame log, with the clip played by distance.
3. **The foot strike (each bite).** The driving foot really meets the floor: for bite 1 both feet are planted through
   frame 6 and leave it together; for bites 2 and 3 the driving foot lands on its toe under the hips on the coil frame
   (12, 20) and leaves the floor on the push frame (13, 21), the hips sinking into the push and then driven on by it (body
   A: 1.95 at the coil, 1.84 on the push, fired back up to 1.94 on 14 and 22, the solve of 4.2 needs that rise; body B:
   1.95, 1.70 on the push, held at 1.70 on 14 while the lunge drives forward, 1.58 on 15 as it stretches). A foot on the floor at the moment the speed jumps is the second visible cause of the surge, beside the claw.
   Body A alternates the driving foot (right for bite 1, left for bite 2, right for bite 3, diagonal to the claw); body B
   drives with the right foot every time. Check: the driving foot's sole or toe is 0 to 0.03 high on its planted frames,
   its world speed 0.03 or less, and its socket error 0.05 or less on its last planted frame.
4. **The stretch (each bite's extreme at frames 9, 16, 24).** The body's side length (rear sole to the furthest claw tip)
   peaks 2 to 3 frames after each surge start, at least 0.8 studs longer than in the coil before it; the chest is pitched
   about 8 degrees nose-down past its travel pose (section 6 and 7 name each body's travel pose); a rear leg is kicked up
   behind with its sole 1.0 to 1.6 high (Ito 4.13: "one leg kicked up behind to about hip height ... the strongest
   silhouette beat of the stride"). The vault's Dash chart (`Timing Spacing and Frame Charts.md` line 123: a 0.30 s dash
   lean with an extra key 0.045 s in, the upper body pushed 45% further) is the principle, a strongest pose just after
   the push; its 45% does not translate to a body that already travels near level, so the size of the stretch here is
   measured in side length and the kicked leg, not in a percentage of lean. Check: each stretch extreme 2 to 3 frames
   after its surge start (the vault's +2.7); side length 0.8 longer than the coil before it.
5. **The coil (frames 11-13, 19-21).** The hips come up over the next driving foot, the chest pitches up 10 to 15
   degrees, the shoulders and hips come closer, the next claw reaches far forward: a short, tall, rounded shape (cheetah's
   gathered flight, Ito's gathered phase), never a foot swung forward under the belly ahead of its leg's top (the knee
   rule). Check: side length at its shortest in the last third of each float; no foot ahead of its leg's top by more than
   0.12.
6. **The fight with the floor (frames 27-40).** Both claws thrown forward and wide (35 to 40 degrees out each side, so
   from behind they show beside the body) and dragged; on frames 32 and 36 each claw catches (pinned for a frame), the
   shoulders are jerked up and forward over it as the arm vaults, the chest pitches nose-down 6 to 8 degrees and the head
   snaps down a frame later; the claw tears free and is thrown forward again, and the body hauls itself back over 3
   frames. The trailing foot scrabbles (toe down, up, down). Driving against braking at a glance: the bites throw the
   body past claws at its sides; the skid throws claws ahead and the body fights them (Ant King 4.5, "the claw goes
   forward to brake: the opposite of a bite"). Check: claw tips ahead of the shoulders the whole skid; on the floor (0 to
   0.03) except during the two tear-frees; the `held` check in the skid window (section 15).
7. **The buck (frames 40-46).** The root stops dead from 10 studs/s at 40.3. The claws are pinned; the feet leave the
   floor; the hindquarters buck up 0.5 and forward 0.4 over the anchored claws (the shoulders riding up their reach as the
   arms vault), and then, instead of settling back, **the whole body keeps travelling forward into the crouch**: the
   claws, which the vaulting shoulders have now passed, re-grip 0.6 further ahead one at a time (left 43 to 45, right 44
   to 46, the front paws of a dog stepping as its hindquarters land), the feet land at 44 and 45 under the hips, and the
   chest comes up by lifting the shoulders, not by pulling the body back. This is the stop the player sees whether they let
   go (it settles into a living hold and a slow rise) or hold the keys (the Sprint fades in over it from about frame 41 and
   the buck reads as the start of the run; 4.5). Check: hips rise at least 0.4 between 40 and 42; from 40 to 56 the torso
   centre, the hips, the neck and the head's front never move backward relative to the root by more than 0.1 (each is
   charted in 6.8 and 7.7 and rises or holds frame by frame); both feet in the air on 41-43.

### 3.2 Against the Sprint (measured; `AnimClips.Sprint`; facts 5.3)

The Sprint is an upright wedge: top 4.78-5.18, tip 36-40, back width 2.69-2.93, side length 4.40-5.57, legs swinging
about 72 degrees each way, a footfall every 16 clip frames, an even cycle with no holds. Its hands are forward, in front of
the chest at 2.5 to 3.8 high and 1.2 to 2.3 forward; on the Beast that puts the claw tips up in front of the face at 3.8
to 5.0 high. The Claw Drag differs on every axis that reads from behind:
- **height:** top 2.5-3.3 (all fours) or 3.5-4.0 (lunge) during frames 4-28, against 4.8-5.2;
- **hands:** claw tips below 1 stud of height for most of frames 4-40 (above it only while swinging forward to the next
  plant), against 3.8-5.0;
- **width from behind:** about 6.5 (6 to 7) at each bite's widest for body A, 5.5 to 6.5 for body B (a claw planted out
  at the side on the floor), against under 3;
- **rhythm:** three beats 7.8 frames apart with a 4-to-1 change of motion, then an 11-frame fight with two catches,
  against an even cycle;
- **what drives it:** a claw and a foot on the floor at every surge, against legs alone.

### 3.3 Against the Shift dash

The Shift dash has no clip: it IS the Sprint at a stride of up to 1.8, at 250 studs/s on average, faster than every part
of the Claw Drag (peak 148, average 47). The Claw Drag cannot look stronger through speed; it differs by shape and
rhythm, as above.

### 3.4 Against the Maul (`BstR`, the Beast's own R move)

The Maul already owns "claws swinging every 0.13 s while dragging someone": top 4.39-4.84, arms slashing wide at chest
height (back width up to 6.12), the torso twisting. Both moves share the beat, so they must split by shape (research
4.7, 6.4): **the Claw Drag's claws work at the floor and its torso pitches (coil and stretch); its yaw stays inside plus
or minus 8 degrees.** Check: during frames 6-29 the chest's turn changes by under 16 degrees in total per bite, its
tip by at least 10.

### 3.5 Against the Jet Dash J5 (the sister move that failed)

J5's flight held one outline for 22 frames (the top of the torso and the head within 0.33 studs). Here: the method's
`held` check with the radius 0.33 and a limit of **8 frames** anywhere in frames 4-29, and a radius of 0.25 with a limit
of **6 frames** in the skid, 29-40 (the skid was J5's blind spot: a held brace there is a leaning slide backwards). J5's
pushes were small pulses on an additive layer; here every bite is a body-layer extreme with a claw and a foot on the
floor. J5's stop played during every run-off; here the frames that show during a run-off (from about 41 to 54) are the
buck and the crouch, keyed forward-weighted so that they read as a run start under the fade, and the stop for a cut run
is a separate clip swapped in, never a time jump. Section 4.7 maps all ten J5 findings.

### 3.6 The silhouette from behind, beat by beat (what the player sees from 12.1 studs behind and 4.7 up)

- frames 0-5: the tall guard collapses to a low wide shape, head and shoulders dropping out of the top of the screen
  area the Sprint fills; on frame 4 a claw slams down out at the left side at floor level;
- 6-9: the body shoots away from that claw, which stays out at the left on the floor for a frame, then flicks back and up;
  a leg flicks up above the back on the right; the whole shape rushes away;
- 9-13: the shape gathers (shoulders rise against the hips), the other claw reaches round the right side and slams down;
- 13-24: the same, mirrored, then again;
- 24-29: both claws swing forward and out to the sides, the shape sits back;
- 29-40: a low mass with a claw at each side of it, jerking up twice as the claws catch, one foot scrabbling toward the
  camera;
- 40-46: the hindquarters buck up and the body lands crouched with its weight forward;
- 46-78 (only if the player lets go): a living crouch, then the slow rise into the tall guard.

What does not read from behind and so gets no keying effort (research 5.8): the claws' exact angle under the body, a lean
change of a few degrees, the hands' detail.

---

## 4. Decisions that shape both bodies

### 4.1 The lead side and the order of claws

Bite 1 is the **left** claw (the stance's forward hand), bite 2 the right, bite 3 the left. Each claw therefore has a
15.6-frame cycle (about 3.85 strokes a second per claw), close to a cheetah's top fore-limb rate of 3.2 (research 4.12):
believable as a gallop, where three bites from one claw (7.7 a second) would be a scramble. Exception: the low lunge's
agreed design has one claw dragging the groove and the other striking on every bite (section 7), so there the left claw
strikes all three; which claw grooves is set in 7.1. The `strike` marker at 6 is therefore always the left claw, and the
clip's `limb` is `"Left Arm"` (section 12 item 7).

### 4.2 What a claw can do on the floor (mine, worked with real vectors on 2026-12-11)

**The parts.** The claws' middle tip is about 3.45 studs from the shoulder pivot (facts 6.1; the real tip, with the
blades' 0.28 knuckle-side offset and their 0.15 hook, is measured by the rig's tracker, 4.3). The arm has no elbow and no
wrist, but it may slide along its own length out of the shoulder. This plan allows a slide of 0 to 0.4 studs out, and only
on purpose (the claws pinned on the floor, where the pull on the arm makes a lengthening read as reach: memory "R6:
aesthetics over anatomy", slide or detach parts "when it looks more real, never at random"); inside the method's 0.7 and
the vault's "0.5 to 0.7 only on purpose" (`method_blender_r6.md` 3.5). Never into the shoulder (the arm would sink into the
torso), never sideways out of it.

**The reach.** With the shoulder pivot h studs high and a slide s, the tip touches the floor only when its horizontal
distance from the point under the shoulder is the square root of ((3.45 + s) squared minus h squared): at h 1.9 that is
2.88 with no slide and 3.35 with 0.4; at h 2.3, 2.57 and 3.10; at h 2.8, 2.02 and 2.62. So the reach is a band, and the
three things a claw can do on the floor follow from it:

- **Drag (the groove, the skid).** The shoulder at a steady height, the arm at the angle for that height, the tip sliding
  along the floor with the body.
- **Hold a spot (every bite, the carry, the stop).** A claw pinned at one place on the floor stays there only while the
  shoulder's distance to it stays inside the band (3.45 to 3.85 with the slide). That distance is shortest when the
  shoulder is beside the pin. So the pin goes **out to the side**, not ahead, about 2.4 to 3.0 studs out from the shoulder.
  Two things stretch the window, and the solves below use both: the slide is largest (0.3 to 0.4) at the two ends of the
  hold and smallest on the frame the shoulder passes beside the claw; and the shoulder is **high on the frame it passes
  the claw and low at the ends** (a low shoulder reaches further across the floor), which is what the bites' bodies do
  anyway: the chest holds the coil's pitch through the contact and then dives nose-down into the stretch. The window is
  about 3.2 to 3.7 studs of the shoulder's travel past the pin.
- **Vault (the stop and the skid's catches).** A claw pinned ahead while the shoulder comes toward it shortens the
  distance, so the shoulder must rise: the body is thrown up and over the claw. The stop's buck and the skid's catches use
  this on purpose.

**The method of every solve below (one convention for all, re-derived 2026-12-11 for this revision).** The shoulder pivot
is 1.5 studs up the torso from the hip line and 1.0 out from the middle; with the torso tipped t degrees and the hips h
high and a ahead of the root, it is h + 1.5 cos t high and a + 1.5 sin t ahead. A bank of b degrees toward the claw's side
lowers that shoulder by about sin b x sin t and brings it in by 1 - cos b. The root's travel is the shape's own distance
curve (`GAME_Travel`; 2.2): 0 through frame 6, 2.23 on 7, 4.01 on 8; 8.61 on 13, 9.50 on 14, 11.63 on 15; 17.72 on 21,
18.97 on 22, 21.02 on 23 (bite 2 and 3 surge from 13.8 and 21.6, so their first pinned frame after the contact already
carries 0.89 and 1.25 studs, and the whole hold 3.02 and 3.30). For each pinned frame the table gives the pose (hips
height and distance ahead of the root, chest tip, bank), the shoulder pivot's height and its distance ahead of the root,
where the claw is from the shoulder (ahead, out, and the angle round from straight ahead), the shoulder-to-tip distance and
the slide (that distance less 3.45). The claw's spot was solved (scratch `plans_v2/claw_rev3/solve2.py`, `solve3.py`) for
the widest margin inside the band: slide at least 0.03 on every pinned frame (never into the shoulder), at most 0.40 on a
landing frame and 0.35 on every other. These poses replace the earlier draft's for 13-15 and 21-23, which held the
shoulder at "about 2.4" while the chart's own frame 13 put it at 2.05 and left out the shoulder's own forward motion: they
needed a slide of -0.13, -0.29 and +0.46, the arm pushed into the shoulder at landing and pulled past the cap at the end.

**Bite 1, body A.** The left claw lands on frame 4 at a world spot **3.18 ahead of the root and 4.04 out from the body's
middle** (1.28 ahead of and 3.04 out from the shoulder pivot at landing). Root at 0 on 4-6, 2.23 on 7.

| Frame | Hips h / ahead, tip, bank | Shoulder high / ahead of root (in the world) | Claw from the shoulder: ahead, out, round | Distance | Slide |
|---|---|---|---|---|---|
| 4 (the slam) | 1.88 / 0.40, 84, 3 | 1.98 / 1.90 | +1.28, 3.04, 67 | 3.85 | 0.40 |
| 5 (the set) | 1.85 / 0.50, 88, 5 | 1.82 / 2.00 | +1.18, 3.04, 69 | 3.73 | 0.28 |
| 6 (strike, root still) | 1.60 / 0.90, 92, 3 | 1.50 / 2.40 | +0.78, 3.04, 76 | 3.48 | 0.03 |
| 7 (root 2.23; last pinned) | 1.75 / 1.00, 94, 0 | 1.65 / 2.50 (4.73) | -1.54, 3.04, 117 | 3.78 | 0.33 |

Frame 8: the shoulder is 6.5 ahead in the world; holding would need about 1.4 of slide, so the claw tears free on 7 to 8 and is
flung forward with the body, back and up, its tip 0.3 off the floor by 9. (The earlier draft's 3.4 ahead and 3.9 out gave
0.40, 0.29, -0.01 and 0.14 with the banks left out; with the 3 and 5 degrees of bank the poses carry, the spot moves 0.22
back and 0.14 out.)

**Bite 2, body A** (right claw, mirrored). It lands on 13 at **3.52 ahead of the root and 3.70 out from the middle** (1.54
ahead of and 2.70 out from the shoulder at landing). The chest **holds the coil's pitch of 78 through the contact and the
frame after it**, and dives to 92 on 15: the push sinks the hips to 1.84 on 13, the push fires them up to 1.94 on 14 (the
foot has left the floor; this is the body thrown up off it), and the surge throws the chest nose-down on 15.

| Frame | Hips h / ahead, tip, bank | Shoulder high / ahead of root (in the world) | Claw from the shoulder: ahead, out, round | Distance | Slide |
|---|---|---|---|---|---|
| 13 (lands; root 0) | 1.84 / 0.50, 78, 3 | 2.10 / 1.98 | +1.54, 2.70, 60 | 3.75 | 0.30 |
| 14 (root 0.89) | 1.94 / 0.50, 78, 0 | 2.25 / 1.97 (2.86) | +0.66, 2.70, 76 | 3.58 | 0.13 |
| 15 (root 3.02; last pinned) | 1.96 / 0.65, 92, 0 | 1.91 / 2.15 (5.17) | -1.65, 2.70, 121 | 3.70 | 0.25 |

Tear-free on 16, the stretch's extreme (tip 94, hips 2.0 / 1.0). The smallest margin in the bite is 0.10 (frame 14's slide
0.13 against the 0.03 floor).

**Bite 3, body A** (left claw again; the biggest surge of the ideal curve's three in travel, 3.30 over the hold). It lands
on 21 at **3.66 ahead of the root and 3.68 out from the middle** (1.68 ahead of and 2.68 out from the shoulder), the same
poses as bite 2 on 21, 22 and 23.

| Frame | Hips h / ahead, tip, bank | Shoulder high / ahead of root (in the world) | Claw from the shoulder: ahead, out, round | Distance | Slide |
|---|---|---|---|---|---|
| 21 (lands; root 0) | 1.84 / 0.50, 78, 3 | 2.10 / 1.98 | +1.68, 2.68, 58 | 3.80 | 0.35 |
| 22 (root 1.25) | 1.94 / 0.50, 78, 0 | 2.25 / 1.97 (3.22) | +0.44, 2.68, 81 | 3.53 | 0.08 |
| 23 (root 3.30; last pinned) | 1.96 / 0.65, 92, 0 | 1.91 / 2.15 (5.45) | -1.78, 2.68, 124 | 3.74 | 0.29 |

Tear-free on 24, the extreme (tip 97, hips 2.05 / 1.0). Margin 0.05: the tightest bite. If the keyed pose drifts and the
readout shows a slide outside 0.03-0.40 on any of these frames, the order of remedies is fixed: first the shoulder's height
on the offending frame (the chest's pitch by 2 to 3 degrees, never the hips' height on 21, which the driving foot's leg
needs), then the claw's spot by up to 0.15, and only last the pin cut to 21-22 (which loses the hold through the surge and is
reported as a failure of item 2 of 3.1, not taken quietly).

**Body B's three bites** use the same method; the poses are body B's (7.2-7.5) and are charted in 7.7.

Bite 1 (left claw), lands on 5 at **3.10 ahead of the root and 3.82 out from the middle** (1.21 ahead of and 2.82 out from
the shoulder). The earlier draft's shoulder "2.15 high and 1.55 ahead" at frame 6 did not match B's own chart (1.96 and
2.01), which would have needed a slide of -0.07; this spot works with the chart as it is.

| Frame | Hips h / ahead, tip, bank | Shoulder high / ahead of root (in the world) | Claw from the shoulder: ahead, out, round | Distance | Slide |
|---|---|---|---|---|---|
| 5 (lands; root 0) | 1.53 / 0.50, 65, 4 | 2.10 / 1.89 | +1.21, 2.82, 67 | 3.72 | 0.27 |
| 6 (strike; root 0) | 1.45 / 0.60, 68, 3 | 1.96 / 2.01 | +1.09, 2.82, 69 | 3.61 | 0.16 |
| 7 (root 2.23; last pinned) | 1.50 / 0.65, 70, 0 | 2.01 / 2.06 (4.29) | -1.18, 2.82, 113 | 3.66 | 0.21 |

Bite 2 (left claw), lands on 13 at **3.14 ahead and 3.46 out** (1.38 ahead of and 2.46 out from the shoulder). As on body
A, the chest holds the coil's 56 through 13 and 14 and dives to 70 on 15; the hips sink to 1.70 on the push and hold there
on 14 (the lunge drives forward, not up), then drop to 1.58 into the stretch.

| Frame | Hips h / ahead, tip, bank | Shoulder high / ahead of root (in the world) | Claw from the shoulder: ahead, out, round | Distance | Slide |
|---|---|---|---|---|---|
| 13 (lands; root 0) | 1.70 / 0.48, 56, 4 | 2.48 / 1.76 | +1.38, 2.46, 61 | 3.76 | 0.31 |
| 14 (root 0.89) | 1.70 / 0.48, 56, 0 | 2.54 / 1.72 (2.61) | +0.53, 2.46, 78 | 3.57 | 0.12 |
| 15 (root 3.02; last pinned) | 1.58 / 0.52, 70, 0 | 2.09 / 1.93 (4.95) | -1.81, 2.46, 126 | 3.70 | 0.25 |

Bite 3 (left claw), lands on 21 at **3.28 ahead and 3.44 out** (1.52 ahead of and 2.44 out from the shoulder), the same
poses as bite 2: slides 0.35 (21), 0.08 (22; shoulder 2.97 ahead in the world, claw 83 round), 0.31 (23; shoulder 5.23
in the world, claw 129 round). Margin 0.05, the same remedies in the same order.

**The carry** moves the root about 0.5 studs a frame (and, played by distance, exactly 0.5 a clip frame; 8.2), so a claw
pinned out at the side holds about 6 frames there: a real, long grip, solved in 8.4 and 8.5 the same way.

**What this means for the design.** Every bite is a plant and a tear: the claw slams down out at the side, holds while the
body is thrown past it, and is ripped free. From behind it shows as a claw out at the side of the body on the floor, a
spike in the outline on every bite, and the body leaving it; it leaves a gouge at a new place each time (the effects plan
will draw it). Question 2 asks whether this is the bite you want.

### 4.3 The claw pins (the method's 3.5, specified for the claws)

`q_rig.py` today has foot pins (`PIN-Foot.*`) and hand trackers (`TRK-Hand.*`, at the arm's end), but no hand pins: the
arms are forward kinematics inside the slide box. The Claw Drag pins the claw TIP, so the rig gains (section 12 item 1):
- the claws on both arm bones from `design/kits/out/export/beast_claws.glb`, mounted as the game mounts them: `ArmEnd`
  1.9 (`src/shared/Config/KitWeapons.luau` line 25) and the `gloveC0` offset that `src/client/Controllers/WeaponController.luau`
  defines at lines 24-26 (`CFrame.new(0, -1 + h/2 - armEnd, 0) * Angles(0, pi, 0)`), parented to the deform arms; a tracker
  `TRK-ClawTip.L/.R` on each middle blade's point, arm-space (0, -2.9, -0.28);
- `PIN-Claw.L/.R` (no parent): one world spot per plant, keyed in constant interpolation, and a custom property `plant`
  on each arm (0 carried, 1 pinned), switched only by the method's `lift` and `land` (the same commands q_edit already has
  for feet, extended to `L-claw` and `R-claw`);
- with `plant` at 1: an aim bone `MCH-ArmAim.*` on the shoulder pivot points the pivot-to-tip line at the pin (keeping the
  roll the arm had, see below), the deform arm copies its rotation, and the arm's slide along its length takes up the
  difference between the pivot-to-pin distance and the measured pivot-to-tip length (read once at setup from the tracker),
  clamped to 0 to 0.4 out. Anything the clamp cannot take is the **claw's socket error**, shown and measured, and removed
  by posing `Body` and the shoulder height (never by a solver), exactly as the method treats a foot's socket error. With
  `plant` at 0 the arm is pure forward kinematics, turned at the shoulder ("the chest throws the arm"), and its slide is
  whatever was keyed (0 in the travel unless this plan says otherwise);
- **arm roll:** the aim carries the roll keyed on the arm, because the knuckle edge must stay where the claws session
  put it: the arm's -Z face, on top in raised poses, the blades' hook toward the palm. On the floor the knuckle edge faces
  forward-out and the blades' hook faces back toward the body (the claws bite with the hook, like a cat's);
- **the readout gains** each claw tip's height (never below -0.01; a dragging tip 0 to 0.03), its world speed, its angle
  round the shoulder from straight ahead, the arm's slide, and the claw's socket error while pinned (under 0.05 on every
  pinned frame);
- **proofs** (added to `q_rig_proofs.py`): a pinned claw tip stays within 0.01 of its pin while `Travel` moves 0.3, 1.2 and
  2.2 studs with the shoulder posed to keep the distance inside the band; the slide reads the right value at both ends of
  the band; the socket error is reported (and is the only thing that moves) when the band is exceeded; the claws' roll
  follows the arm at 0, 20 and 45 degrees.

### 4.4 When claws and feet are pinned, carried or dragged (body A; body B in 7.1-7.6)

| Moment | Claws | Feet |
|---|---|---|
| Drop, 0-5 (stance-bound 0-3, 4.9) | left lands at 4 (pin); right carried low, never planted | left lifts at 1 and lands flat at -0.25, 0.55 out, at 3 (the sprinter's block, under its socket). Right: from today's stance it stays planted on its toe at its stance spot (-0.40, 0.75 out, 7 degrees out) with the heel peeling from 1; from the wide-A stance it steps in, lifting at 2 and landing on its toe at -0.40, 0.55 out, on 4 (frame 2 is the drop's one airborne frame, a small hop into the block) |
| Bite 1, 6-8 | left pinned 4-7, tears free 7-8 | both last planted on 6 (the push), lift on 6 |
| Bite 2 | right lands 13, pinned 13-15, free 16 | left lands on its toe at 12, last planted 13 (the push), lifts on 13; right carried |
| Bite 3 | left lands 21, pinned 21-23, free 24 | right lands on its toe at 20, last planted 21, lifts on 21; left carried |
| Floats | carried, the next one reaching | carried, the trailing sole skimming 0.1-0.4 high; the next driving foot coming down to land on the coil frame |
| The brace and skid, 27-40 | both dragged ahead, wide; each pinned for one frame on its catch (left 32, right 36) | left dragged on the outer edge of its sole; right on its toe, scrabbling (lifts 33, lands 34; lifts 37, lands 38) |
| The buck, 40-46 | both pinned 40-42 (the vault); left lifts 43 and lands 45, right lifts 44 and lands 46, each 0.6 further ahead (the re-grip that carries the body forward) | last contact 40 (lift); both in the air 41-43; left lands on its toe 44, right on its toe 45 |
| The crouch and rise, 46-78 (stance-bound 56-78, 4.9) | pinned; re-gripped one at a time (left lifts 49, lands 51; right lifts 53, lands 55); lift at 57 and 58 for the rise | planted; in the rise both feet **step** to their stance spots (right lifts 62, lands 66; left lifts 67, lands 70), never slide: with the wide A the left's spot is about 0.6 further out, which a slide would skate |
| `BstTDrag` ram, 0-6 (wall time) | both cocked wide 0-1; both slam on 2 at 1.85 ahead, 3.75 out (a drag window 2-6 only if the root moves during the ram) | in the air 0-5 (soles 0.2 to 0.05); both land on their toes on 6 under the hips |
| `BstTDrag` strain, 6-12 (wall time, still, wraps until the root moves) | pinned where they slammed | planted on their toes |
| `BstTDrag` drive and loop, 12-60 (played by the distance carried, 0.5 a frame) | left pinned 12-17, right 12-14 (lifts 15); then one claw lands every 8 frames (right 20, left 28, ...), each pinned 6 frames (8.4) | right planted 12-14 (lifts 15), left last planted 12 (lifts 13); then each foot lands 2 frames after the opposite claw and is planted 3 frames (8.4) |
| `BstTStop`, 0-40 (wall time) | slam on 3 at 2.28 ahead, about 3.0 out; pinned 3-20 with in-place re-grips; lift 21 and 22 | in the air 0-6; land on their toes on 7 and 8; step to the stance spots in the rise (6.11, 7.9) |

Every switch uses the method's `lift` and `land` commands (the snap rules of its 3.6) and is measured by `q_checks`
(switches). The skid's dragged contacts are a **deliberate slide**: `q_checks` (skate) is told the skid window 27-40
and the groove window (body B), and instead of "no skating" checks that every dragged contact is ON the floor (0 to 0.03),
never hovering and never below. The feet's spots across the body (seen from behind) are fixed for the whole run: every
foot that touches the floor from frame 3 to the rise's first step stands 0.55 to 0.75 out from the middle, under its
socket (0.5 out), so no leg leans out to the side more than 8 degrees (the moves' rule; 4.9).

### 4.5 The markers and the hand-offs

- **`strike` = 6 exactly** (a later strike lands late; an earlier one slows the clip). **No `hold` marker** (it would make
  `PlaySwing` skip the load).
- **`free` = 38.** FREE_AFTER stops the swing with a 12-frame fade when its time is past `free` and the root's flat speed
  is 18 or more (`AnimController` lines 843-851). In the run the speed falls under 18 at 35.9 on the shape's clock; with
  the clip running one to two frames ahead of the shape (2.2), the root is still at 19.6-20.6 at clip 36, so 36 would
  fade the clip during the skid. 38 keeps a two-frame margin with or without the clock sync of section 12 item 3. Two more
  rules make it safe in every case (section 12 item 3): FREE_AFTER does not fire while the Beast's flight is still running
  (so a `BstT` resumed after a carry at a skid frame past 38, while the Beast is still being carried at 28-30 or moving at
  its shape's speed, is never cut), and during a carry `BstT` is not the swing at all (`BstTDrag` is, and it has no
  `free`).
- **`arrive` = 40: the run's own stop.** Every uncut run stops dead at 40.3. **Holding the keys through the end of a Claw
  Drag is the normal case** (a player who just dragged someone wants to chase them), and then the speed is back over 18
  within a frame or two of 40.3, so FREE_AFTER fades `BstT` out from about frame 41-42 over 12 frames, and what shows under
  the fade is frames 41 to about 54. So those frames are keyed first for the run-off: the buck (40-46) throws the weight
  **forward and up** into a crouch with the feet under the hips and the weight over the claws, the pose of a run start,
  and the crouch (46-56) keeps the weight forward; nothing in 40-56 moves backward or sits back (the re-key of 6.7 and 7.6
  makes the torso centre, the hips, the neck and the head's front rise or hold frame by frame from 40 to 56; the earlier
  draft pulled the torso centre back 0.3 and the hips 0.17 between 42 and 46, J5's backward bob). The hand-off previews
  (section 15) show the run-off from frames 41, 42, 43 and 45 against three Sprint phases, plus the Jet Dash's `sprintAt`
  rule (its code item 6: the Sprint's phase is set at the moment of `free` so the fade always meets the same stride),
  which `BstT` uses with its own `sprintAt` chosen from those previews.
- **The aftermath (only when the player lets go).** A living crouch 46-56 and a slow heavy rise 56-72, the settle by 74,
  the stance 74-78 (section 6.7). The references give the aftermath this time: JJS 4.2 holds its low crouch about 22
  frames after a release, Marani holds its arrival 30 frames. The endlag ends at 58.8 whatever the clip does, so a longer
  clip changes nothing in play; it only shows to a player who stands still. An M1 pressed after 58.8 cuts it: `PlaySwing`
  stops every other swing that has a strike with a 2-frame fade (`SWING_FADE` 0.033, lines 1100-1104), which from a
  half-risen crouch would pop up to a stud of height in 2 frames; section 12 item 10 asks for a 5-frame fade when a punch
  cuts a KitT clip past its `free`. Question 11 asks whether you want the long aftermath or a short one.
- **`BstTStop`.** Any run end before `arrive` except a stun or a knock swaps to it (12 item 2): the flight pose holds while
  it fades out over 5 frames and `BstTStop` fades in, never a jump; near a wall the swap comes earlier and is a 1-frame
  fade (4.8). Its frame 0 is a low pose blended into from any frame of 6-39 (all poses of the travel are low, so a 5-frame
  blend stays low). It is **not** a copy of `BstT`'s 40-78: it is the stop against something solid, so no part of it
  passes 2.4 ahead of the root (4.8) until its arms go home to the guard in the rise. In short: the feet stay off the floor
  from frame 0 to 6 whatever the clip was entered from (the front paws land first, like a cat's), both claws slam down
  **out at the sides** on frame 3, the hindquarters buck **up**, not forward (hips to 2.25 on 5 for body A), the feet land
  on their toes on 7 and 8 under the hips, a living crouch on the side claws 9-20, and a heavy rise into the stance 20-40.
  From behind it reads as a spread-eagle brace that recoils upward off whatever stopped it, which is what a wall or a body
  in front calls for; `BstT`'s own stop, on open floor, throws the weight forward. **Every key of both bodies, with its
  solved legs, claws, slides and reach, is in 6.11 (body A) and 7.9 (body B).**
- **The end.** `BstT` ends at 78: the last 5.4 frames fade (SwingEndFade) into `BstStance`. Frames 74-78 equal the stance
  within the method's 0.5 degrees and 0.01 studs, **at the middle of the stance's sway** (the wide-A stance sways about 0.2
  sideways every 1.6 s and keeps playing under the swing, so the fade meets it at an unknown phase; ending on the sway's
  middle keeps the largest difference at about 0.1 of the torso, spread over the 5.4 frames, with both feet identical in
  every phase because the sway keeps them planted). `BstTStop` ends the same way. Which stance, and what the game's leg
  code does across the fade, is 4.9.
- **The start.** The clip fades in from whatever plays (the stance, or the Sprint on a running press). Frame 0 is the
  stance exactly, at its sway's middle (the same reasoning: a press made at any phase blends at most 0.1 of torso, and the
  drop is already moving on frame 1).

### 4.6 The legs, the knee rule and the game's live legs

- **Knee in front, foot behind** (memory; vault R6 Leg Poses note): on every standing frame, every foot is no more than
  0.12 studs ahead of its leg's top along the leg's facing. On all fours this is the hardest rule: a real gallop gathers
  its hind feet forward under the belly; R6 cannot (it reads as a straight leg on its heel), so the gather is made by
  bringing the hips up and forward over the next driving foot (research 3, principle mine).
- **Every leg is solved, not guessed.** For every planted or dragged foot the plan gives the hip height, the leg's tilt
  and where the foot is, with the tilt from the hip height (cosine = hip height / 2.0, or / 2.06 on the toe). The charts
  in 6.8 and 7.7 print them. When the builder changes a hip height by eye, the foot's place follows from it (or the foot
  lifts); the readout's socket error is the judge.
- **The knee control on a tipped body.** In `q_rig.py` the `Knee` control is parented to the torso and slides along the
  torso's own forward axis (and up into it, `knee_up`). On a torso tipped past about 45 degrees that axis points mostly
  DOWN, so a "forward" slide drops the leg's top out of the belly instead of moving it ahead (at tip 88 a slide of 0.85
  moves the leg's top 0.85 down and 0 forward). **So body A uses no knee slide at all** (every leg top sits in its socket,
  slide 0, `knee_up` 0) and makes its leg shapes from the hips and the feet. **Body B's front leg** ("front leg IN FRONT of
  the torso", your dash note) needs its leg's top moved ahead horizontally, which needs a different knee: a `Knee` that
  slides along the travel's horizontal forward, parented to the body's heading and not its tip (section 12 item 1, a rig
  change). At body B's tip of 60-68 a 1.2 horizontal slide puts the leg's top just under the belly (0.03 outside its front
  face, about a third of the way up it), so the thigh reads as tucked under the body, not floating; it is judged under the
  R6 aesthetics rule ("slide or detach when it looks more real") in the pick film, and if it reads as a detached leg, body B
  falls back to a front leg trailing like body A's.
- **How the knee rule is measured, and why `knees.py` cannot measure it here.** `gold/anim/knees.py` only counts a leg
  when the torso's up axis is at least 0.75 upright (line 27: `torso[1, 1] < 0.75` returns None), that is a chest tipped
  less than about 41 degrees; both bodies sit at tip 52 to 97 from frame 3 to about frame 60, so on every low frame it
  counts nothing and passes by finding nothing (the "check that finds nothing" lesson of J5). It also takes only clip names
  (no frame list), reports only the single worst foot per clip, and so cannot exempt the stance's frames "by name" as the
  earlier draft said. So the rule is measured by a new check in `q_checks.py`, `knee` (section 12 item 1, with its
  proofs), which does not depend on the tip: on every frame where a leg's sole is within 0.35 of the floor (planted,
  dragged, landing or skimming), the foot's lead is the sole centre minus the leg's top centre, measured along the
  **body's heading** (the root's flat forward), not along the leg's own facing (which on a tipped body points down); the
  pass is 0.12 or less. Which frames it may skip depends on the stance the clips are keyed to (4.9), and is given to it in
  writing either way, with every exempt frame printed with its measured lead, so a stance fault is shown in the report,
  never hidden: **on the wide-A stance, none** (its plan has both knees leading their feet, the front leg 6 degrees and
  the rear 10 forward at the top, so no stance frame should fail; if the re-posed stance's own frames do fail, they are
  listed as that stance's fault, not this move's); **on today's stance**, `--exempt BstT:0-1,70-78 BstTStop:34-40
  BstTClose:0-1`, the frames on which the left foot stands on its stance spot 0.48 ahead of its top. `knees.py` is still
  run, for the record only: on these clips it sees only the upright frames (BstT 0-1 and about 62-78 on body A, 0-1 and
  about 60-78 on body B; BstTStop's last 14), so its expected output is 0 failures and exit 0 on the wide-A stance, and on
  today's stance one line per clip, "foot up to 0.48 in front", at the stance's frames, and exit 1. Any other worst value,
  or that value at any other time, is a real failure.
- **Leg tops never in the torso, except the stance's own sink** (J5 finding 6): the rig is built with `knee_up` allowed
  up to 0.6 (q_rig's default range is 0.8, which lets a leg's top slide up into the torso, the R6 crouch) but keyed at 0 on
  every frame of the travel, the skid, the buck, the crouch and the carry. The wide-A stance sinks by riding the leg tops
  0.4 to 0.55 up into the torso, so the stance-bound sections key `knee_up` from the stance's value to 0 over the drop's
  frames 1-3 (the leg tops come out of the torso as the hips rise out of the sink) and from 0 back to it over the rise's
  last steps (4.9). `bodycheck.py` does not pair a leg with the torso (its header: the hip and shoulder joints "are
  skipped"; its PAIRS are arm-arm, arm-head, arm-leg and leg-leg), so the measure is a new `q_checks.py` check, `legtorso`
  (12 item 1): the leg's grid points below its top 0.25 (the hip joint's own band) inside the torso's box, limit 0.05
  (0.1 only for body B's tucked left leg, whose top is slid under the belly on purpose), and on the stance-bound frames
  the limit is the keyed `knee_up` plus 0.05, printed frame by frame, so a leg top deeper than the stance asks still fails.
- **LiveLegs** (facts 3.7) bends any keyed leg whose foot is less than 0.35 behind its leg's top when the chest is under
  about 53 degrees, partly between 32 and 53. This plan asks for `BstT`, `BstTStop`, `BstTDrag` and `BstTHeave` to be
  added to `OWN_LEGS` (`AnimController` line 73, the Jet Dash's code item 5 does the same for its clips), so the game shows
  the legs as keyed. Until that is in, every frame with the chest under 53 (the drop's first 3 frames, the rise 60-74)
  keeps every foot at least 0.35 behind its leg's top, and `legs_in_game.py` must report that LiveLegs changes no planted
  foot.
- **Today's stance's own faults** (measured 2026-12-11), which matter only if these clips are keyed to today's stance
  (4.9): the left foot sits 0.48 ahead of its leg's top (0.36 past the knee rule's 0.12, and in front of LiveLegs' 0.35
  behind) and the right 0.07 ahead; the lowest leg corners sit 0.11 and 0.19 below the floor line. In the idle, LiveLegs
  already bends these legs (the stance's chest is at 14, where it acts fully). Frames 0-1 and 74-78 must equal the stance,
  and the left foot reaches its stance spot at 70, so on today's stance frames 0-1 and 70-78 carry these faults (and
  `BstTStop`'s 34-40, `BstTClose`'s 0-1), exempted in writing as above. The re-pose of the stance (your "legs first") is
  what removes them; this plan does not re-pose the stance itself.

### 4.7 The ten J5 findings, and where this plan answers each

| J5 finding | Where this plan answers it | The check that proves it |
|---|---|---|
| 1. The flight a held leaning pose that slides | 3.1 items 2-5: every bite a body-layer extreme with a claw and a foot on the floor; 6.2-6.5 | `held` (radius 0.33, limit 8, frames 4-29); side length 0.8 longer at each stretch than the coil before |
| 2. The stop played during every run-off | 4.5: the run's own stop (40-56) keyed forward-weighted as a run start; the wall stop a separate clip | run-off previews at 41, 42, 43, 45 against three Sprint phases; "no backward motion in 40-56" |
| 3. A cut run jumps the pose | `BstTStop` swapped in (12 item 2), never a time jump | hand-off previews at cut frames 9, 12, 16, 20, 24, 28, 32, 36 |
| 4. Feet in front of the knees | 4.6: every leg solved from hip height and foot spot, printed in 6.8 and 7.7 | the tip-independent `knee` check in `q_checks.py` (lead along the heading on every near-floor frame, exempt frames listed in writing and printed), 0 failures; `knees.py` run for the record (it sees only the upright frames; its expected output is the stance's 0.48) |
| 5. Feet slide in the stop, never plant in the run-off | 4.4: feet leave the floor in the buck and land at 44 and 45; planted feet pinned | `q_checks` skate outside the drag windows; the run-off previews |
| 6. Limbs through each other, leg tops in the torso | 4.6: no knee slide on body A, `knee_up` 0; body B's horizontal knee judged on purpose | `bodycheck.py` for its own pairs; the new `q_checks` checks it lacks (`legtorso`, `headtorso`, `claws` against every part, `pair` against the stand-in; 12 item 1); `q_checks` sockets |
| 7. The wrong method | the method's rig and single edits (`q_edit.py`), keyed by eye; no pose tables typed into a script; section 14 | the journal of edits; the piece-reviewer told the method |
| 8. The hands not back before the body moves | here the claws lead: the left claw is on the floor from 4, before the set-off | the claw-on-floor check on 4-7 |
| 9. Near-stops between beats | the floats keep moving (6.3); the skid fights (6.6); the crouch breathes (6.7) | `smooth.py`: 0 near-stops |
| 10. The stance's own faults | 4.9: the clips' stance-bound sections are keyed after the Beast's wide-A re-pose (its knees lead its feet), so its faults are gone, not exempted; on today's stance (only if question 15 says ship first) they are exempted in writing and reported (4.6) | the `knee` check with no exemptions on the wide-A stance; the `splay` and `legtorso` checks with the stance frames listed and printed |

### 4.8 Clearance: the fighter in front, a point-blank press and a wall (solved 2026-12-11)

**Why it is needed (measured).** `MovementController` (the lane loop, about lines 1578-1594) holds the root exactly
`behind` = 3.0 (`CARRY_BEHIND`, `SpecialController` line 245) behind anyone in the run's lane (ahead of it, under 3
across, under 6 above or below): `held = max(ahead - 3, 0) / dt`, so the root stops at 3.0 in one step, and the near face
of a standing fighter (the front of its torso, its shins and its hanging hands, half a stud in front of its root) is then
**2.5 ahead of the Beast's root**. The run's poses reach much further than that. From the charts (a side model with the
head as the visible 1.25-stud head mesh; solved in the scratch file `plans_v2/claw_rev2/reach.py`):
- the load, body A: the head's front 3.5 ahead at frame 5 and 3.9 at 6, the cocked right claw 4.7 ahead, 2.3 out, 0.15 high;
- every bite's stretch and the frames a bite-time hold falls on (8, 9, 16, 24): the head's front about 4.0 (1.5 past
  the face), the reaching claw 5.3 to 5.5 ahead, 2.4 to 2.6 out, 0.7 to 0.8 high; body B's head 3.6 (1.1 past);
- the coils (12, 20): the head 3.4 (0.9 past), body B 3.2;
- the skid (29-40): the head 2.5 to 2.9 (up to 0.4 past at the catch on 32; body B 2.4, clear), both claws on the floor
  3.2 to 3.7 ahead and 2.4 to 2.6 out.

Against a centred fighter, the claws planted out at the sides (3.4 to 4.0 out) and the skid's floor claws (2.4 to 2.6 out)
pass beside its shins (which reach 1.0 out) and under its hands (2.0 out, 2 to 4 high), the skid's arm shafts with only 0.1
to 0.3 to spare. The bites' **reaching** arm (forward at 25 to 30 degrees round, the tip 0.7 to 0.8 high) is the one that
goes through: its shaft crosses the fighter's depth about 1.0 to 1.5 out and 1.5 to 1.9 high, through the shin and the
hanging hand. So on the frame `heldBehind` turns true the head is 1.2 to 1.5 inside the fighter after any bite (0.9 in a
coil, up to 0.4 in the skid), the reaching arm through its leg and hand, and the earlier draft's 3-frame fade into the ram
kept them there for three more frames, on the frame this plan says must read hardest. It starts even before the hold: on
the frame before, the root is only one step further back, so the face is at 2.5 plus that step; at the floats and in the
skid the step is 0.36 to 0.6 studs (the shape's pace: 0.52 at frame 13, 0.51 at 21, 0.48 at 30, 0.36 at 34), so the coil's
head (3.4) is still up to 0.4 inside the frame before. And a **point-blank press** (a fighter 3.0 to 4.5 ahead at the press)
gives `held` = 0 (or one short step) from the set-off, so the load itself (head 3.5 to 3.9 at frames 5-6, the cocked claw at
4.7) is in the fighter before any hold or ram exists.

**The three answers, and the one taken.**
1. **Taken: a ram that cuts in from a pulled-back frame 0, at the moment the pose would touch.** `BstTDrag`'s frame 0 is
   **the duck**: the carry's own body place (8.4, 8.5) with the head tucked crown-first and its front at **2.40** ahead
   of the root (0.05 short of the line, which a fighter can never be nearer than while held), the shoulders hunched up and
   forward, the hips 0.2 further back than in the drive (still arriving), both claws swung out wide and cocked 0.2 to 0.4
   above the floor at 70 to 80 degrees round (3.0 to 3.4 out, clear of a centred fighter's shins and below its hands), both
   feet just off the floor (0.1 to 0.2: the hindquarters still flying in). Frame 1 is the contact (the head's front at
   2.45, the hips coming 0.2 forward into it: the compression); frame 2 the claws slam and the left foot lands flat, frame 3
   the right lands on its toe (8.2). **The cut is decided by reach, not by `heldBehind`:** the bake writes, for every frame
   of `BstT` (and `BstTClose`), `reachBody`, the furthest any part (claws included) reaches ahead of the root **inside a
   centred fighter's footprint** (2.0 either side of the middle, under 5.3 high), and `reachWall`, the furthest any part
   reaches ahead at all. Each flight step, `MovementController` passes the client its state (12 item 3: the nearest lane
   combatant's face distance after this step, the next step's length from `QShape.pace` at the shape's next time plus that
   fighter's closing speed, and the gap to a known wall), and the client cuts `BstT` to `BstTDrag` at 0, **with no fade**,
   on the first step after which the next step would bring the pose within 0.05 of that face: `face - nextStep <
   reachBody[next frame] + 0.05`. So no rendered frame of `BstT` ever has a part in a centred fighter, the approach frames
   included. At bite speed the duck shows on the hold frame or the one before it (the head's world motion on the cut frame
   is then the root's step of 1.2 to 2.0 less the pose's pull-back of up to 1.6: it all but stops in the world, which is the
   body's front meeting something); at float and skid speed it shows one or two frames before the hold, as a visible
   anticipation: the head tucks and the claws swing wide while the body closes its last 0.5 to 1.0 stud. If the preview
   shows the cut popping, the fallback is a 2-frame fade with the trigger raised by one more step (`+ nextStep` twice), so
   the blend's first frame is still clear. If the cut fires and the next step then does not hold (the fighter stepped
   out of the lane), the release rule of 12 item 4 swaps back to `BstT` at the shape's time with a 3-frame fade.
2. **Rejected: `BstT`'s poses limited to 2.45 ahead.** That cuts the head of every stretch from 4.0 to 2.45 and the
   reaching claw from 5.5 to under 2.5 on every run, to serve the runs that catch someone: the bites lose their longest
   shape (3.1 item 4), the cut-down version this plan must not be.
3. **Asked, not taken: a larger client `behind` for the Claw Drag** (question 14). At 4.6 (the stretch's head at 4.0, plus
   0.5 of fighter depth, plus 0.1), the run's own poses would clear a held fighter's body, but not the reaching claw (5.5),
   so the cut would still be needed for the arms; the carry would then show a 1.6-stud gap unless its body were re-set
   forward; and the server's catch-up (`(CarryGap 3.5 - gap) x 8`, clamped at the floor of 30) would read the gap as 1.1
   too large and slow the fighter to that floor of 30 (where it already runs, 28-30 measured). It is a gameplay change
   and yours; this plan does not depend on it.

**A point-blank press: `BstTClose`.** At the press, the client runs the same lane test along the aim the run will take
(`aimed(root)`: the keys and the facing at the press, the same rule the set-off uses) and, if a fighter is in the lane
within **4.5** ahead (the load's furthest reach inside the footprint, 3.94 at frame 6, plus the fighter's half-stud, plus
0.05), it swaps `BstT` for `BstTClose` at frame 0 (both are the stance there, so nothing shows). `BstTClose` body A, the
same drop as `BstT`'s 0-5 done sitting back instead of reaching: frame 1 the arms whip down and **out** (not forward),
the chest to 20, the left foot lifts; frame 2 the chest to 40, the hips going back to 0.3 behind the root (1.95 high), the
head tilting crown-forward; frame 3 the chest to 60, hips 0.6 behind (1.92), the right toe lifts, the head's front at 2.3;
frame 4 the chest to 75, hips 0.9 behind (1.88), the left foot lands flat at 1.63 behind the root (0.73 behind its top);
frame 5 both claws **slam** down wide (`land` both) at about 75 degrees round, 3.3 to 3.6 out, 0.3 to 0.9 ahead of the
root, and the right toe lands at 1.76 behind the root (0.86 behind its top); frame 6 equals `BstTDrag` frame 2 (the
contact with the claws slammed) on every control, and 6-8 drift less than 0.03 toward `BstTDrag` 3. Every frame keeps
every part inside the footprint at 2.45 ahead or less. At the flight's first step the client cuts to `BstTDrag` at 2 if
the Beast is held (it nearly always is: the first step moves it at most 1.5 studs, then holds; the slammed claws then slide
that far with the root, which the preview measures and the report states), or swaps to `BstT` at the shape's time with a
3-frame fade if the fighter has left the lane (a duck-launch into bite 1). Body B's version is the same beat ending on
body B's contact pose (8.5): hips back to 1.2 behind the root at 1.75 high, tip about 58, the left leg's top slid 0.3
forward, the right foot stepped back on its toe to about 1.1 behind its top. A fighter less than 3.0 ahead (its face
under 2.5) already overlaps the Beast's guard in both idles; that case is not keyed for and is reported.

**Across the lane.** These numbers are for a centred fighter (across 0); the lane takes anyone under 3 across. The pair
check also runs at 1.0 and 2.0 across. Beyond about 2.3 across, a claw planted out on that side lands in the fighter's
shin (the side plant at 3.4 to 4.0 out against shins reaching across plus 1.0). Question 6's pull onto the line cures it;
until then the report gives the across value at which the first contact appears.

**The wall (measured).** A wall the press's ray finds clips the run so the root stops 2.5 short of it
(`CombatConfig.Dash.WallMargin` 2.5, line 234; `SpecialController`'s `clip`, lines 145-148), and "arrived" fires once
the root is within 0.5 of that end, so the root stops **2.5 to 3.0** from the wall (2.5 when the last step lands exactly,
which a fast step does). Head and Torso are collidable: fighters pass through each other only because `KnockbackService`
puts every body part in one group that does not collide with itself (lines 72-80, 412-413), and walls are not in it, so
a pose that pushes the head into a wall shoves the whole Beast back. The maximum forward reach, per stretch of frames
(starting values from the charts; the bake's `reachWall` is the measure): `BstT`'s bites 4.0 (head) and 5.5 (claw); the
skid 29-40, head 2.5 to 2.9 and claws 3.2 to 3.7 on the floor; the re-keyed buck and crouch 42-56, head 3.3 to 3.5 and
claws 3.3 (pinned) then 3.9 to 4.0 (re-gripped); `BstTStop` **2.4 on every frame** (4.5); `BstTClose` 2.45; `BstTDrag`
and `BstTHeave` 2.45 (they sit behind the fighter, who is between the Beast and any wall). The default answer (no gameplay
change):
- at the press the wall ray is cast to the run's length plus **4.2** (the furthest head-and-torso-and-claw reach of
  `BstT`'s last 20 frames, 4.0, plus 0.2) instead of plus 2.5; if it finds a wall in that stretch the run is marked
  `nearWall`. The run's length is still clipped at 2.5 exactly as today: nothing about the movement changes;
- a `nearWall` run always ends in `BstTStop`, whatever the clip's frame (even past `arrive`), so `BstT`'s forward stop
  never plays against a wall;
- the swap fires by the reach rule with `reachWall` (every part, because a wall spans the whole width): on the step after
  which the next step would bring the pose within 0.05 of the wall, with a **1-frame fade**. At bite speed that is one or
  two frames before the end; in the skid it can be up to about 6 frames before it (the claws reach about 1.0 past the
  stopping distance, at 10 to 20 studs/s), and `BstTStop`'s claws, landing on frame 3, are then carried along by the
  still-moving root for the last part of a stud, which reads as the skid finishing (`q_checks` treats `BstTStop` 0-8 as a
  drag window while its travel still moves);
- a wall the ray missed (anything that stops the body "blocked") has already stopped the root by collision; `BstTStop`
  comes in with a 1-frame fade and draws everything back inside 2.4.

Question 13 offers the gameplay alternative (a Claw Drag WallMargin of 4.2, so the root stops where every `BstT` pose fits).
The checks: `q_checks` `wall` and `reach` (12 item 1, 15), and a film against a real wall in Studio and in Blender.

**The guard's own reach (found in this revision).** Every clip of this move ends in the stance, and the stance's left claw
tip is 3.84 ahead of the root (today's stance; the wide-A re-pose keeps the arms). So the 2.4 and 2.45 limits above can
hold only until the arms go home: `BstTStop` from about its frame 28 and `BstTClose` on frames 0-1 reach the guard's 3.84
with the left claw (the head and the torso stay inside the limit on every frame). That is the same overlap the idle
already shows when any Beast stands against a wall or a fighter, and the claws and arms do not collide. The `reach` check
therefore applies its limit to the head, the torso and the legs on every frame, and to the claws and arms only on the
frames before the arms' return (listed per clip in 6.11 and 7.9), and prints the claws' value on the rest.

### 4.9 The stance it starts and ends on (the wide-A re-pose, and what it changes)

**Why this section exists.** Every clip of this move leaves the Beast's stance and comes back to it, and the stance is
about to change (header, "Two stances"). You agreed on 2026-12-11 to "legs first" and to a "wide A" for kit stances only;
the Beast's design in `stance_legs_plan_v1.md` section 6 is the widest of the eight (feet about 4 studs apart outside to
outside, legs 20 and 24 degrees out and 6 and 10 forward, the body sunk 0.55 by riding the leg tops into the torso, a slow
0.2-stud sideways sway every 1.6 s) and it joins `STANCE_OWN_LEGS` once keyed. Keyed against today's stance, this move's
first and last frames, its leg exemptions and its feet spots would all be wrong within days.

**Which frames are stance-bound.** Only these touch the stance; everything else in this plan (`BstT` 4-56, the skid, the
buck, the crouch, `BstTStop` 0-20, `BstTDrag`, `BstTHeave`, `BstTClose` 2-8) is independent of it, because from frame 3 or
4 on every foot stands on a fixed spot under its socket and no pose refers to the stance:
- `BstT` 0-3 (body A) and 0-4 (body B): the drop out of the stance;
- `BstT` 56-78: the rise into the stance (both bodies);
- `BstTStop` 20-40: its rise;
- `BstTClose` 0-3: its sit-back out of the stance.

**The order (my proposal; question 15).** Stage 1's pick film (frames 0-56) does not wait: the bodies are compared on the
travel, and frames 0-3 are blocked against whichever stance the game has that day, marked as stance-bound in the journal.
Stage 2 keys the stance-bound sections **after** the Beast's stance is re-posed and on `STANCE_OWN_LEGS` (stance legs plan
step C, which you are reviewing; the Beast comes after the Tempest), importing the re-posed `BstStance` with `q_import.py`
and reading its numbers from the readout, never from this page. If Stage 2 reaches them first, it keys them to today's
stance and does not upload until you say so (question 15), because they would have to be re-keyed.

**What the wide-A stance changes, section by section** (the stance plan's starting values; the real ones come from the
re-posed clip):
- **The drop (`BstT` 0-3, 6.1; body B 7.2).** Frame 0 is the stance at its sway's middle. The stance's hips sit about 0.5
  lower than today's (torso centre about 2.4, head top about 4.3) with the leg tops 0.4 to 0.55 inside the torso; by frame 3
  the travel's pose needs the hips at 1.9 (body A) with the leg tops in their sockets. So over frames 1-3 `knee_up` is
  keyed from the stance's value to 0 while the chest pitches forward: the hips **rise out of the sink** as the chest goes
  down, and the torso centre comes down only about 0.4 in all (against 1.05 from today's stance). The drop then reads as a
  pitch from a low wide A into a long low wedge, not as a fall (3.1 item 1 says what that does to its checks). The feet
  leave the wide A by stepping: the left lifts at 1 and lands under its socket at 3 (as from today's stance, now also moving
  about 0.6 inward), the right lifts at 2 and lands on its toe under its socket at 4, at the same spot (-0.40 along the
  travel, 0.55 out) the travel's set needs; frame 2 is the only frame with both feet off the floor, a small hop into the
  block that the drop's speed (faster than a fall) already implies. Body B's version: its right foot lifts at 1 and lands at
  -0.86 on 3 (as before, now also moving in), its left lifts at 2 and lands at 0.44, 0.55 out, on 4 (its set frame).
- **The rise (`BstT` 56-78, 6.7; body B 7.6; `BstTStop` 20-40, 6.11 and 7.9).** The feet step out to their wide stance spots
  (right lift 62, land 66 on its spot about 1.35 out; left lift 67, land 70 about 1.2 out), never slide; the body sinks into
  the stance over the last steps by keying `knee_up` from 0 to the stance's value over 68-74 (the leg tops riding up into
  the torso as the weight settles): the heavy settle of a brawler sitting into his base, which adds to the rise's weight
  rather than costing anything. 74-78 equal the stance at its sway's middle.
- **The knee exemptions (4.6, 15)** are gone on the wide-A stance (its knees lead).

**How the moves' "legs never lean out to the sides" rule is met.** Your 2026-12-11 answer lifts the 2026-12-03 rule for
kit stances only; moves keep it. So a leg may lean out to the side only while its foot stands on its stance spot (the
stance itself): from the lift that leaves the stance spot to the landing that returns to it, every foot that is on or near
the floor stands 0.55 to 0.75 out from the middle, under its socket, its leg leaning out 8 degrees or less (today's stance's
own feet, 0.75 out, lean about 7). It is measured by a new `q_checks.py` check, `splay` (12 item 1): on every frame where a
sole is within 0.35 of the floor, the leg's lean in the plane across the heading (the sole centre's distance out from the
leg's top, as an angle on the 2.0 leg), pass 8 degrees; the frames on which a foot stands on its stance spot are given to it
in writing and printed (on the wide-A stance: `BstT` left 0-1 and 70-78, right 0-2 and 66-78; `BstTStop` right 30-40, left
34-40; `BstTClose` left 0-1, right 0-3). A wide-A foot is therefore never carried into the travel: it steps in before the
travel's first plant, and steps out only after the run's last.

**What the game's leg code does across the hand-offs (read from `AnimController` lines 73-78, 981-986, 1855-1866 and
`LiveLegs` lines 205-260).** `LiveLegs` keeps a clip's keyed legs while its `own` weight is up; that weight rises at 12 a
second (about 5 frames to full) and falls at 7 a second (about 9 frames). It is up while a swing plays whose name is in
`OWN_LEGS` (this plan adds the five clips, 12 item 9) and, since 44c9471, while the fighter stands still in a kit stance on
`STANCE_OWN_LEGS`. So:
- **Both lists in (the intended order):** the weight stays full from the stance through the press, the clip, its end fade
  and back into the stance. Frame 0's fade-in and the SwingEndFade are then pure blends of keyed legs, exactly what Blender
  shows; nothing to add.
- **The clips in `OWN_LEGS` but the Beast's stance not yet on `STANCE_OWN_LEGS`** (today's stance): before the press the
  game draws the stance's legs through `Legs.bend` (which moves the front leg's top 0.7 to 1.24 off its hip in seven of the
  eight stances, the reason for the stance work). At the press the weight rises over about 5 frames, so frames 0-4 show the
  drop's keyed legs blended with the bent stance legs; after the clip's end fade the weight falls over about 9 frames, so
  the legs visibly shift from the keyed stance into the bent one after the guard has been reached. That is a known flaw
  that the re-pose removes; if the clips ship before it (question 15), the report says so and the film shows it.
- **Neither list in:** the whole clip's legs go through `Legs.bend` whenever the chest is under about 53 degrees (4.6), the
  case 12 item 9 exists to prevent.

---

## 5. Stage 1: the pick film (both bodies, the empty run and one carry pose each, no Studio)

**What is made.** Both bodies (sections 6 and 7) keyed for `BstT` frames 0-56 (the run, the skid and the buck into the
crouch; the long aftermath is keyed only for the picked body), as two actions in one master file
(`animations/hand/q/BstT_v###.blend`): `BstT_A` (all fours) and `BstT_B` (low lunge). Each is keyed through the method
up to a **clean blocking with a first spline**: every key pose of its section set on the controls by eye from the
references, the pins and switches right, the curves taken to Bezier with `AUTO_CLAMPED` and the bites' contacts and
extremes given their handle types (section 6.10), but no overlap pass, no `LIFE` layer and no cleanup. "Quickly" (your
word) means no polish, not no care: both must pass the quick checks (floor, limbs through each other, knees, the claws
never in the floor, the claw and foot socket errors) before you see them, because a pick between two broken bodies is no
pick.

**And one blocked carry per body**, because the carry is the part that must read best and all fours may not carry a
fighter convincingly: a rough 16-frame block of each body's drive (8.4 for A, 8.5 for B: the ram pose, one rake each side,
the hips pumping) against a stand-in fighter, a plain R6 facing the Beast, its root held 3.0 ahead (the gap on the Beast's
own screen), playing what the default carry will really show on it (8.3: `HitFlinch` with `HitSkid` under it, the tilt
spring and the shake, the hit arriving 6 frames after the cut); the other eight variants of 8.3 are for Stage 2. It is
entered by the cut from a bite-1 stretch, so the duck and the contact are in the film too.

**What you are sent.** One real-speed film, 60 frames a second, no slowed takes (memory "Films at real speed"), four
panels side by side from the game camera (Mastery 1's: 12.1 behind, 4.7 up, about 15 down, 70 degrees vertical) on the
4-stud floor: today's `BstDash` into the Sprint, the Sprint alone, body A, body B; the same four from the side under it;
each run played three times in a row. Then the two carry blocks, from behind and the side, looped three times. Beside it,
one pose sheet per body of its key poses (frames 0, 4, 5, 6, 7, 9, 12, 13, 16, 20, 21, 24, 29, 32, 36, 40, 42, 46) from
behind and from the side, the carry poses from behind, the side and the front, and the two silhouettes' outline numbers
(top, back width, side length per frame) on one chart under the Sprint's.

**What you are asked.** Which body, A or B (question 1). My lean, for your weighing only: A, because its outline (half
the Sprint's height, the claws planted out at the sides, a claw per bite like a gallop) is unlike anything in the game
without a single effect, and because the lunge's best read (the groove) is an effect that the body film cannot show yet. B
is closer to your words "a low lunge" and less of a creature. The film decides, not my lean.

**What it does not include:** the finished carry, the endings' clips, the air, effects, sound. They are built for the
picked body only.

---

## 6. Body A, all fours: `BstT` beat by beat

**The body, in one line (mine, from research 4.12-4.14 and the R6 numbers):** a big cat's bounding run done by a man
with claws: the torso near level, the hips at or a little above the shoulders, the head low and steady with the eyes about
25 degrees below level, the claws long and straight, planted out at the sides, one rear leg kicked up behind on every bite.

**Its travel pose** (the pose the bites leave and return to, used for "past the travel pose"): torso tip 88, hips 1.85,
the claw arms reaching forward-out at the floor angle, the legs behind the hips. The stretch pitches about 8 degrees past
it (96); the coil about 10 back from it (78).

**The head throughout the low travel (frames 3-28).** The eyes stay about 25 degrees below level: the head is pitched up
against the chest by the chest's tip less 25 (at tip 45, 20; at 88, 63; at 96, 71). Eyes level would need about 85 against
a near-level torso, which sinks the back of an R6 head into the torso; 25 below level keeps the head's back edge out of
the torso (overlap 0.15 or less, measured by the new `headtorso` check in `q_checks.py`, 12 item 1, because
`bodycheck.py` has no head-torso pair) and still reads as the body looking where it goes. Readout: the face's
forward axis 20 to 30 degrees below horizontal on frames 3-28.

### 6.1 Beat A1, the drop and the slam (frames 0-5)

**Frames 0-3 are stance-bound (4.9).** They are written here from today's stance, and after each one the wide-A
version says what changes; the builder keys whichever stance the game has (question 15), and frame 4 onward is the same
for both.

**Frame 0** is the stance exactly, at its sway's middle. **Frame 1**: the arms move first (the method's rule that
something moves, and the force of this drop): both arms start to whip down and forward at the shoulder, the chest starts
down (tip 14 to about 22), the right heel begins to peel, and the left foot's last planted frame is 1 (`lift`): it is
about to step back. *Wide A:* the same, and the leg tops start out of the torso (`knee_up` a third of the way from the
stance's value to 0); the left foot's step will also carry it about 0.6 inward.

**Frame 2 (BREAKDOWN, the drop's middle).** The chest at about 45 and going fast; the hips down 0.05 and forward 0.35
(about 1.93 high, 0.15 ahead of the root). The head pitched up 20 against the chest (eyes 25 below level). Both arms
swung down and forward together from the guard to about 35 degrees below horizontal, ahead of the chest (the shoulders
lead), the knuckle edges rolling from up-and-out to forward-out. The left foot in the air, swinging back low (sole 0.15
high, behind its leg's top); the right foot rocked onto its ball (sole tilted 25 degrees), its toe planted at -0.40.
*Wide A:* the hips rise out of the sink toward 1.93 rather than dropping (they start about 0.5 lower), `knee_up` two
thirds of the way to 0; the right foot's last planted frame is 2 (`lift`): it leaves its wide spot (about 1.35 out) and
swings in low, sole 0.1 high; this is the drop's one frame with both feet off the floor.

**Frame 3.** The chest at about 70; the hips 1.9 high and 0.25 ahead. The left foot lands (`land`) flat at -0.25, 0.55
out from the middle (under its socket), 0.7 behind where it stood, 0.5 behind its leg's top (leg tilted about 15 back):
the sprinter's block. The right toe still at -0.40, 0.65 behind its leg's top (tilted about 19). The left claw 0.3 above the
floor, the arm reaching out to the left side; the right arm swinging down and forward low. *Wide A:* `knee_up` 0 from
here on; the right foot still in the air, toe 0.05 above its landing spot (-0.40, 0.55 out), landing on 4 with the claw.

**Frame 4 (KEYFRAME, the slam).** The chest at about 84, banked 3 toward the left, the hips 1.88 high and 0.4 ahead, the
torso centre 1.98 high and 1.4 ahead. **The left claw lands** (`land L-claw`): world spot 3.18 ahead of the root, 4.04 out
from the body's middle (3.04 out and 1.28 ahead of the shoulder pivot, which is 1.98 high and 1.90 ahead; 67 degrees
round from straight ahead; the bite 1 table of 4.2), the arm stretched 0.40 out of the shoulder by the slam, the knuckle
edge forward-out, the hook back. The head 0.1 behind the chest's pitch (it arrives last). Left leg tilted about 19 back,
foot 0.65 behind its top; right toe 0.8 behind its top (tilted about 23) (*wide A:* the right toe lands here, `land`).

**Frame 5 (KEYFRAME, the set: the lowest, most compact shape; MOVING_HOLD in feel).** Starting values:
- **Body:** torso tip about 88 (near level), torso centre 1.89 high and 1.5 ahead of the root, hips 1.85 high and 0.5
  ahead; chest turned 0 (the stance's 14.5 to its right is undone on the way down; this is the only frame range with a real
  turn), banked 5 degrees toward the left (onto the claw).
- **Head:** pitched up about 63 against the torso (eyes 25 below level); its top about 3.0 high, chin over the claws.
- **Left arm:** pinned, the claw now at 69 degrees round from the shoulder, slide 0.28 (shoulder 1.82 high, 2.00 ahead).
- **Right arm:** carried, never planted in the load (the left claw and both feet carry it): forward and out at about 25
  degrees round, its claw tip 0.15 above the floor and 4.5 ahead of the root, the knuckle edge forward-out: the second hand
  of a sprinter, cocked to swing round for bite 2.
- **Legs:** the left flat at -0.25, its leg tilted 22 back (cosine 1.85 / 2.0), foot 0.75 behind its top; the right on
  its toe at -0.40, tilted 26 back (cosine 1.85 / 2.06), toe 0.9 behind its top, heel up. Both leg tops in their sockets
  (socket error under 0.05).
- **The read:** from the side a long low wedge, rear toe to the right claw about 4.9 studs, top about 3.0; from behind a
  low wide mass with the left claw planted out at its left, 4.0 out, and the right claw low in front of the right shoulder.

**Curves (0-5).** The drop eases in hard: the stance key's outgoing handles short, frame 2 `AUTO`, frame 4 `ALIGNED` with
a long flat incoming handle on the torso, so the body arrives fast and settles into the set over the last frame; never a
stop at 5 (the body still drifts 0.03 lower and 1 degree further into 6). **Overlap:** the arms lead (frame 1), the chest
follows (frame 1-2), the hips a frame after the chest, the head 2 frames after the chest and arriving at 5-6 with a 5-degree
overshoot of its counter-pitch.

### 6.2 Beat A2, bite 1 (frames 6-9): the push, the grip and the stretch

**Frame 6 (KEYFRAME, the push; `strike`).** The root is still at 0 on this frame and leaves it between 6 and 7 at 148.
The whole body is driven forward over the planted claw and the feet: the hips sink to 1.6 and go forward to 0.9 (the
torso centre 1.57 high and 1.9 ahead), the chest pitches nose-down to about 92. Both feet are still planted and this is
their last planted frame (`lift` on 6 for both): the right on its toe at -0.40, its leg at its longest push, tilted about
39 back, toe 1.3 behind its top; the left flat at -0.25, tilted about 36 back, foot 1.15 behind its top. The left claw is
pinned, now at 76 degrees, slide 0.03 (shoulder 1.50 high, 2.40 ahead: nearly beside it, the arm at its shortest). The
right arm begins its swing forward and out round the right side (tip 0.4 high).

**Frame 7 (BREAKDOWN, the body thrown past the claw).** The root has moved 2.23. The left claw is still pinned (last
pinned frame, `lift L-claw` on 7), now at 117 degrees round, beside and behind the left shoulder (1.65 high, 4.73 ahead in
the world), slide 0.33, the arm swept back along the floor at the side and pulled long: the widest this side gets (tip
4.04 out from the middle). The hips 1.75 high, 1.0
ahead of the root; the chest at about 94. Both legs leaving the floor: the right extending back and up (sole 0.6 high),
the left trailing low (sole 0.2). The right arm swinging forward round the right side, tip about 0.6 high.

**Frame 8.** The left claw tears free: it is flung forward with the body, back and up behind the left shoulder, its tip
0.15 off the floor and rising; the shoulder rises 0.1 with the release. Nothing else stops: the hips rise toward 2.0, the
right leg keeps rising.

**Frame 9 (EXTREME, the stretch).** The longest shape of bite 1:
- torso tip about 96 (8 nose-down past the travel pose), centre 1.9 high, the hips up to about 2.0 (the hindquarters lifted
  by the kick);
- the right leg kicked up behind: about 70 degrees back from vertical, sole 1.3 to 1.5 high (Ito's leg "to about hip
  height"), the clip's highest point behind;
- the left leg trailing low, sole 0.2 high, foot behind its top;
- the left arm swept back and out, tip 0.4 high and rising, the claws trailing like a cat's paw after the pull;
- the right arm reaching forward and out, tip about 0.8 high, the knuckle edge leading;
- the head counter-pitched (eyes 25 below level), lagging the chest's nose-down by 2 frames, arriving at 11;
- side length about 6.0 (the right sole behind to the right claw in front); top about 2.7.

**Curves (4-9).** The left claw: `VECTOR` into its landing at 4 (it arrives at speed, the strike rule "peak speed on the
contact frame"); while pinned its curve is the pin's (constant); its tear-free at 7-8 `VECTOR` out (it leaves fast). The
torso: short outgoing handle at 5, `AUTO` through 6 so it does not stop, the extreme at 9 with `AUTO` handles so the curve
sails a little past it. The hips: their sink into 6 eases in (`ALIGNED`, long incoming handle) and leaves fast (short
outgoing), the shape of a push. **Overlap:** the claw leads (it lands at 4), the chest and hips drive at 6, the hips and
the kicking leg peak a frame after the chest (9-10), the head 2 frames after the chest. The right arm's swing is offset by
a frame from the chest (it is thrown by the chest's surge).

### 6.3 Beat A3, the float and coil (frames 9-13)

The speed falls from 74 to 31 studs/s. The body gathers, and the next driving foot comes down:
- **Frame 11 (BREAKDOWN):** the kicked right leg swings down and in, its sole skimming 0.3 high behind the right hip; the
  left leg swings forward with its top leading (never its foot ahead of its top), the sole 0.25 high and coming down; the
  hips come up and forward over it; the chest pitches up to about 82; the left arm swings forward past the body high and
  out (tip 1.2 high) on its way round; the right arm reaches long forward and out to about 70 degrees round, 0.4 above the
  floor.
- **Frame 12 (KEYFRAME, the coil and the foot strike):** the shortest, tallest shape of the gap: torso tip about 78
  (10 nose-up from the travel pose), hips 1.95 high and 0.42 ahead, torso centre about 2.16, shoulders and hips 0.3 nearer
  than at 9, side length about 4.6, top about 3.25. **The left foot lands** on its toe 0.25 behind its leg's top (the leg
  near vertical, tilted 7): a real foot strike under the hips. The right claw 0.15 above the floor at its landing spot; the
  head level with the chest's counter-pitch.
- **Frame 13 (KEYFRAME, the push and the bite's contact):** the root has moved 0.56 since 12; the left foot's last
  planted frame (`lift` on 13): the hips have sunk to 1.84 and gone forward 0.08 over it, so its toe is about 0.9 behind
  its top (tilted 26): the push. **The chest holds the coil's pitch of 78** (it does not drive nose-down yet: that comes
  on 15, with the surge), banked 3 toward the right. **The right claw lands** (`land R-claw`) at 3.52 ahead of the root
  and 3.70 out from the middle: 1.54 ahead of and 2.70 out from the shoulder pivot (2.10 high, 1.98 ahead), 60 degrees
  round, slide 0.30 (the slam stretching the arm). Torso centre 2.05 high and 1.48 ahead.
- **Frame 14 (BREAKDOWN, the body fired up off the foot):** the root has moved 0.89 more (the surge started at 13.8). The
  foot has left the floor and the push throws the hips **up** to 1.94 (still 0.50 ahead), the chest still at 78, bank
  gone: the shoulder at its highest of the bite (2.25), passing nearly beside the claw (76 round), slide 0.13. The
  left leg, off the floor from the push, starts its kick up behind (this bite's kicking leg, 6.4); the right trails low.
- **Frame 15 (the dive; the last pinned frame, `lift R-claw` on 15):** the root has moved 2.13 more (3.02 since 13). The
  chest throws nose-down from 78 to 92 in this one frame (the fastest pitch of the bite, on the frame the speed is
  highest), the hips 1.96 high and 0.65 ahead: the shoulder drops to 1.91, which is what lets the claw, now 121 degrees
  round and 1.65 behind the shoulder, hold with a slide of 0.25. Tear-free on 16.

**Curves:** the stretch's extreme flows into the coil with `ALIGNED` long handles (the recoil of one bite runs into the
load of the next; never flat). The coil key is `AUTO_CLAMPED` on the torso (a settle) but the reaching arm keeps moving
through it (`AUTO`). The hips' sink from 12 to 13 is short and steep (the push), the rise to 14 is `VECTOR` out of 13
(thrown), and the chest's pitch is held 12-14 with flat handles and released on 15 with a `VECTOR` incoming key (the dive
arrives at speed), easing into the extreme at 16 (`AUTO`).

### 6.4 Beat A4, bite 2 (frames 13-17) and beat A5, its coil (17-21)

The same as A2 and A3, mirrored, a little smaller (the run's peak is 129 in play against 148): the right claw pinned
13-15 exactly as 6.3's frames 13-15 and 4.2's bite 2 table give it (shoulder 2.10, 2.25 and 1.91 high and 1.98, 1.97 and
2.15 ahead of the root; slide 0.30, 0.13, 0.25; last pinned frame 15), torn free on 16; the extreme is frame 16 (the
vault's +2.7 frames after 13.8 is 16.5, and
the strongest pose goes early rather than late); the **left** leg kicks up behind (sole 1.2-1.4 high); the right leg trails;
the left arm reaches forward round the left side; the bank goes 5 degrees toward the right. Coil at 20 (KEYFRAME): **the
right foot lands** on its toe 0.25 behind its top, hips 1.95; frame 21 the push (the right foot's last planted frame,
about 0.9 behind its top, hips 1.84) and **the left claw lands** for bite 3. **The chest's turn changes by under 8 degrees
through it:** a gallop pitches, the Maul twists.

To keep the three bites from reading as one copied pose (the "same machine" lesson), bite 2's stretch is 2 degrees
flatter and its kick 0.15 lower than bite 1's, and bite 3's (below) is the biggest: the three surges measured 148, 129,
136 in play, and the body answers them.

### 6.5 Beat A6, bite 3 (frames 21-25) and the throw into the brace (25-29)

Bite 3 as bite 2 in its body and as bite 1 in its side (left claw landing on 21 at 3.66 ahead and 3.68 out, pinned 21-23
with frames 21, 22 and 23 posed as 13, 14 and 15: chest held at 78 through 21-22, diving to 92 on 23, hips 1.84, 1.94,
1.96; slide 0.35, 0.08, 0.29, the tightest bite, 4.2), torn free 24, extreme at 24 with the right leg kicked to 1.5, the
biggest of the three, chest 97, hips 2.05. But the float after it is not a coil: **it is the brake's wind-up.** From frame 25 the body
sits back: the hips drop from 2.05 to 1.8 and come back 0.8 relative to the root (to 0.2 ahead), the chest pitches up from
about 97 to about 68 by frame 28, and **both arms swing forward and out**: the right (already reaching) and the left (just
torn free) come forward and down together, the claws reaching ahead of the shoulders at the floor angle for the shoulders'
new height (about 2.4, so the tips about 2.45 from the point under each shoulder), 35 to 40 degrees round from straight
ahead, each about 3 out from the body's middle. The kicked right leg comes down behind, its toe reaching for the floor; the
left leg swings forward under the left hip (top leading, foot behind it) so its sole is ready to drag. Frames 27-28
(BREAKDOWN): the claws 0.15 above the floor, the body tipping back onto them.

### 6.6 Beat A7, the skid (frames 29-40): the fight with the floor

**Frame 29 (KEYFRAME, `brace`; a timeline marker, not a game marker).** Both claws touch the floor in front at the same
frame and from now on are **dragged** (the root is still moving 30 to 10 studs/s): arms straight, tips on the floor about
1.9 ahead and 1.5 out from each shoulder pivot (38 degrees round), knuckle edges forward, the hooks back. The left foot lands
on the outer edge of its sole and drags, flat, its leg tilted about 26 back, the sole 0.87 behind its top; the right leg on
its toe, tilted about 29 back, the toe 1.0 behind its top, dragging. Hips 1.8 high and 0.2 ahead of the root, torso tip
about 65 (leaning back against the claws compared with the bites), torso centre 2.22 high, the shoulders hunched up 0.1
(the weight on straight arms). Head: eyes level, chin tucked (bracing), top about 3.7.

**Frames 29-40: the fight, keyed on the body layer.** The speed falls from 30 to 10; the body never holds a shape:
- **The first catch, frames 31-35.** On 32 the left claw catches (pinned for that frame, `land` then `lift` on 32): the
  body's momentum vaults the left shoulder up 0.15 and forward over it, the chest pitches nose-down 7 degrees (65 to 72)
  and banks 4 toward the left, the head snaps down 6 degrees on 33 (a frame late) and comes back over 2 frames. On 33 the
  claw tears free and is thrown 0.3 forward to drag again; frames 33-35 the body hauls itself back (the chest back to about
  64 by 35, `ALIGNED`, a long incoming handle: a haul, not a bounce).
- **The second catch, frames 35-39.** On 36 the right claw catches, mirrored (the right shoulder vaulting, the bank to
  the right, the head snapping on 37), a little smaller (the speed has fallen: 5 degrees of pitch, 0.1 of vault); torn free
  on 37; hauled back 37-39 to about 60.
- **The feet scrabble.** The right toe lifts on 33 (0.1 high) and lands on 34; lifts on 37 and lands on 38: each time the
  shoulders are jerked forward the rear foot loses the floor and claws back at it. The left foot drags flat throughout.
- **The hunch.** Through the whole skid the chest rises slowly from 65 to about 58 under the catches (the speed bleeding
  away), and the shoulders hunch up 0.05 at each catch and settle.
- On the `LIFE` layer only: a 1-degree shiver of the chest on 30 and 38 (the floor's grain), settling over 2 frames. The
  mute test removes it and the fight still reads.

**Why the claws drag between catches and do not pin throughout:** claws pinned ahead the whole skid would throw the body
over them (4.2, the vault) for 11 frames, which reads as somersaulting, not braking. Dragged claws are the gouges (research
4.5); the two one-frame catches are the floor fighting back. The facts file's plant windows for the skid are not used.

### 6.7 Beat A8, the buck (frames 40-46), the crouch (46-56) and the rise (56-78)

**Frame 40 (KEYFRAME).** The root stops dead at 40.3. On 40 both claws are pinned where they are (`land L-claw`,
`land R-claw`); the feet's last contact frame is 40 (`lift` on both). The pose is the skid's last.

**Frame 42 (EXTREME, the buck).** The body's momentum throws the hindquarters up and forward over the anchored claws: the
hips rise 0.5 (to 2.3) and come forward 0.4 (to 0.55 ahead of the root), the chest pitches nose-down to about 72 (torso
centre 2.61 high and 1.50 ahead, the neck 2.45 ahead), the shoulders ride up over the claws (shoulder pivots 1.98 ahead
and 2.76 high, 3.42 from each pinned claw: slide 0, the arms vaulting straight), the feet in the air (soles 0.5-0.6
high), the legs swinging under and behind the hips, never ahead of their tops. The head dips 5 degrees a frame later (43,
eyes 25 below level, its front 3.52, the furthest it gets) and does **not** come back up yet.

**Why 42-46 no longer settles back (the J5 bob, solved 2026-12-11).** The earlier draft landed the crouch at 46 with the
torso centre at 1.2 ahead, the hips at 0.38 and the chest pitched up to 55, all behind the buck's 1.5, 0.55 and 72: a
backward bob of 0.3 under the run-off's fade on every run where the keys are held. Pitching the chest up about the hips
drags the shoulders and the head back, so here the chest comes up by **lifting the shoulders while the hips keep
travelling forward**, the claws step forward to stay under the shoulders, and the head keeps looking down at the floor
ahead (a sprinter's "set" looks down, not up). Every value below is forward of or level with the frame before it, within
0.1.

**Frame 43.** Hips 2.2 high and 0.60 ahead, chest 70, torso centre 2.54 high and 1.54 ahead, neck 2.48. The shoulders
have passed over the claws (3.37 from the left one: the arm would have to sink into the shoulder), so the **left claw
lifts** (`lift L-claw`) and swings forward low, 0.2 off the floor.

**Frame 44 (the first landing).** Hips 1.98 high and 0.64 ahead, chest 66, torso centre 2.39 high and 1.55 ahead, neck
2.47. **The left foot lands on its toe** (`land`) 0.07 ahead of the root, 0.57 behind its leg's top (tilt 16). The right
claw lifts (`lift R-claw`) for the same reason. Head eyes 22 below level, front 3.47.

**Frame 45.** Hips 1.9 high and 0.70 ahead, chest 64, torso centre 2.34 high and 1.60 ahead, neck 2.50. **The left claw
lands** (`land L-claw`) 0.6 further ahead than it was pinned (at about 3.9 ahead, 2.45 out, 38 degrees round), the left
heel coming down; **the right foot lands on its toe** at 0.10 behind the root, 0.80 behind its top (tilt 23). Head front
3.47.

**Frame 46 (KEYFRAME, the crouch).** Hips 1.85 high and 0.75 ahead, chest 62, torso centre 2.32 high and 1.63 ahead,
neck 2.52, shoulder pivots 2.07 ahead and 2.55 high. **The right claw lands** (`land R-claw`) about 3.9 ahead, 2.45 out, 38
degrees round; both claws pinned, slide 0 to 0.1 (solved: 3.45 to 3.55 from the shoulder). The left foot flat at 0.07 ahead
of the root, 0.68 behind its top (tilt 20, socket 0.03); the right on its toe at 0.10 behind the root, 0.85 behind its top
(tilt 26, heel just up). Head eyes about 18 below level, front 3.46. This is a run start: the pose a sprinter holds at
"set", weight over the claws, and the pose the Sprint's fade meets when the player holds the keys (4.5).

**Frames 46-56 (MOVING_HOLD: the living crouch; seen only by a player who let go).** The body breathes: the chest rises 3
degrees over 4 frames and settles (two breaths; at the top the neck is 0.05 further back, inside the 0.1), the hips
drifting 0.02 further forward by 56; the claws re-grip one at a time (the left lifts on 49 and lands on 51 0.15 further
forward, the right lifts on 53 and lands on 55), each re-grip moving the shoulder on its side 0.05; the head turns 6
degrees to the left at 50 and back at 54 (looking for where the thrown fighter went, or simply scanning: a person, not a
pose). The JJS side view (4.2) holds its low crouch about 22 frames after a release; this holds 10 frames of crouch plus
the slow start of the rise.

**Frames 56-72 (the heavy rise).** The body pushes itself up off the claws, slowly and building: the hips lead (56, the
first frame anything moves back toward the stance), the chest a frame later, from 62 to about 10 by 70 (4 degrees past the
stance's 14, my choice: a small overshoot, settled after), the head's eyes coming up to level by 60, the torso centre from
2.32 to 2.96; the claws lift on 57 (left) and 58 (right); the arms swing up and in from the
floor to the guard by 68 (the right claw arriving first, the left a frame later), the knuckle edges rolling back to
out-and-up; the head comes up last. **From frame 56 the rise is stance-bound (4.9).** The feet step, never slide: the
right lifts on 62, the leg swinging through with its top leading (the step "UP and forward" of the knee memory, sole 0.4
high at 64), and lands on its stance spot on 66; the left lifts on 67 (the weight now on the right) and lands on its
stance spot on 70. On today's stance those spots are -0.40 and 0.45 along the travel, 0.75 out; on the wide A about 1.35
and 1.2 out with the stagger of about 0.6 (read from the re-posed clip), so each step also carries its foot about 0.6 to
0.8 outward, and from each landing that leg leans out as the stance does (exempted in writing in the `splay` check, 4.9).
The chest passes under 53 at about 60: from there, until `OWN_LEGS` is in, every foot stays at least 0.35 behind its top
(on today's stance except the left foot from its landing on 70, the stance's own fault, exempted with the stance frames).

**Frames 70-78.** The settle: the chest from 10 back to 14 by 74, the hands home. On today's stance the torso comes 0.02
down to it; on the wide A the body **sits into its base**: `knee_up` keyed from 0 to the stance's value over 68-74 (the
leg tops riding up into the torso as the weight settles onto the two wide feet) and the torso coming down about 0.5 with
it, `ALIGNED` with a long incoming handle so the last 0.1 arrives slowly, the head landing last (74-76). 74-78 equal the
stance at its sway's middle.

**Curves:** the buck is `AUTO` (unclamped) into 42 so it sails, `ALIGNED` and long down to the landings. The crouch is
`AUTO_CLAMPED` with the breaths on `BODY` (they are slow and large enough to read). The rise starts slow and builds
(`ALIGNED`, a long outgoing handle at 56): a heavy body, not a pop (about 3 degrees a frame at its fastest, against the
earlier draft's 8.7). The settle is `AUTO_CLAMPED`. **Overlap:** hips lead the rise (56), the chest a frame later, the arms
2 frames after the chest, the head 3. In the settle the head lands last.

### 6.8 Supporting chart, body A (starting values at the keys; the prose above rules; legs as tilt back from vertical and the foot's distance behind its leg's top)

| Frame | Torso tip | Torso centre height / ahead of root | Hips height / ahead | Head top | Left claw | Right claw | Left leg | Right leg |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 | 2.94 / 0 (wide A: about 2.4) | 1.98 / -0.2 (wide A: about 0.5 lower, leg tops 0.4-0.55 in the torso) | 4.8 (wide A: about 4.3) | guard | guard | stance (today's: foot 0.48 AHEAD of its top, the stance fault; wide A: about 1.2 out, knee leading) | stance (today's: 0.07 ahead; wide A: about 1.35 out) |
| 3 | 70 | 2.24 / 1.2 | 1.9 / 0.25 | 3.6 | 0.3 above | swinging down | lands flat at -0.25, 0.55 out: tilt 15, 0.5 behind | toe at -0.40: tilt 19, 0.65 behind (wide A: in the air, landing on 4) |
| 4 | 84 (bank 3) | 1.98 / 1.4 | 1.88 / 0.4 | 3.2 | LANDS at 3.18 ahead, 4.04 out; 67 round, slide 0.40 | carried low | tilt 19, 0.65 behind | toe at -0.40, 0.55 out: tilt 23, 0.8 behind |
| 5 | 88 (bank 5) | 1.89 / 1.5 | 1.85 / 0.5 | 3.0 | pinned, 69, slide 0.28 | carried 0.15, 25 round | tilt 22, 0.75 behind | toe: tilt 26, 0.9 behind |
| 6 | 92 (bank 3) | 1.57 / 1.9 | 1.6 / 0.9 | 2.5 | pinned, 76, slide 0.03 | swinging, 0.4 | tilt 36, 1.15 behind; last planted | toe: tilt 39, 1.3 behind; last planted |
| 7 | 94 | 1.68 / 2.0 | 1.75 / 1.0 | 2.6 | pinned, 117, slide 0.33; last | swinging, 0.6 | carried, 0.2 | carried, 0.6 |
| 9 | 96 | 1.9 / 2.0 | 2.0 / 1.0 | 2.7 | swept back, 0.4 | reaching, 0.8 | trails, 0.2 | kicked about 70, 1.3-1.5 |
| 12 | 78 | 2.16 / 1.4 | 1.95 / 0.42 | 3.25 | swinging round | at its spot, 0.15 | LANDS on toe: tilt 7, 0.25 behind | skimming 0.3 |
| 13 | 78 (held; bank 3) | 2.05 / 1.48 | 1.84 / 0.5 | 3.2 | carried | LANDS at 3.52 ahead, 3.70 out; 60 round, slide 0.30 | toe: tilt 26, 0.9 behind; last planted | carried |
| 14 | 78 (held) | 2.15 / 1.48 | 1.94 / 0.5 | 3.3 | swinging forward | pinned, 76, slide 0.13 | off the floor from the push, starting its kick | trails, 0.2 |
| 15 | 92 (the dive) | 1.93 / 1.65 | 1.96 / 0.65 | 2.8 | reaching | pinned, 121, slide 0.25; last | kicking | trails |
| 16 | 94 | 1.9 / 2.0 | 2.0 / 1.0 | 2.7 | reaching | swept back | kicked, 1.2-1.4 | trails |
| 20 | 78 | 2.16 / 1.4 | 1.95 / 0.42 | 3.25 | at its spot | swinging | skimming | LANDS on toe, 0.25 behind |
| 21 | 78 (held; bank 3) | 2.05 / 1.48 | 1.84 / 0.5 | 3.2 | LANDS at 3.66 ahead, 3.68 out; 58 round, slide 0.35 | carried | carried | toe 0.9 behind; last planted |
| 22 | 78 (held) | 2.15 / 1.48 | 1.94 / 0.5 | 3.3 | pinned, 81, slide 0.08 | swinging forward | trails, 0.2 | off the floor from the push, starting its kick |
| 23 | 92 (the dive) | 1.93 / 1.65 | 1.96 / 0.65 | 2.8 | pinned, 124, slide 0.29; last | reaching | trails | kicking |
| 24 | 97 | 1.93 / 2.0 | 2.05 / 1.0 | 2.7 | swept back | reaching | trails | kicked, 1.5 |
| 29 | 65 | 2.22 / 1.1 | 1.8 / 0.2 | 3.7 | dragged, 38 round | dragged, 38 round | flat, dragged: tilt 26, 0.87 behind | toe, dragged: tilt 29, 1.0 behind |
| 32 | 72 | 2.3 / 1.2 | 1.8 / 0.2 | 3.5 | catches (pinned 1 frame) | dragged | dragged | toe |
| 36 | 66 | 2.25 / 1.1 | 1.8 / 0.18 | 3.6 | dragged | catches | dragged | toe |
| 40 | 58 | 2.33 / 1.0 | 1.8 / 0.15 | 3.75 | pinned | pinned | last contact | last contact |
| 42 | 72 | 2.61 / 1.50 | 2.3 / 0.55 | 3.9 | pinned (vault, slide 0) | pinned | air, 0.6 | air, 0.5 |
| 43 | 70 | 2.54 / 1.54 | 2.2 / 0.60 | 3.9 | lifts | pinned | air | air |
| 44 | 66 | 2.39 / 1.55 | 1.98 / 0.64 | 3.8 | swinging forward, 0.2 | lifts | LANDS on toe at +0.07: tilt 16, 0.57 behind | air |
| 45 | 64 | 2.34 / 1.60 | 1.9 / 0.70 | 3.8 | LANDS 0.6 further ahead (3.9, 38 round) | swinging forward | heel coming down | LANDS on toe at -0.10: tilt 23, 0.80 behind |
| 46 | 62 | 2.32 / 1.63 | 1.85 / 0.75 | 3.8 | pinned, slide 0-0.1 | LANDS (3.9, 38 round) | flat at +0.07: tilt 20, 0.68 behind | toe at -0.10: tilt 26, 0.85 behind |
| 56 | 62 | 2.32 / 1.65 | 1.85 / 0.77 | 3.8 | re-gripped | re-gripped | planted | planted |
| 70 | 10 | 2.96 / 0 (wide A: sinking, knee_up rising 68-74) | 1.98 / -0.2 | 4.85 | guard | guard | LANDS on its stance spot (today's: 0.45 ahead, 0.75 out; wide A: about 1.2 out) | on its stance spot since 66 |
| 78 | 14 | the stance at its sway's middle | the stance | the stance | guard | guard | stance | stance |

### 6.9 Body A's weak points, said plainly

The claws planted out at the sides make the body very wide from behind (about 6.5 at each bite's widest, against the
Sprint's 3). That is the read I want, but it may look like a lizard or a crab rather than a cat; only the film tells. The
grip lasts one frame of the surge's travel (frames 6 to 7); at real speed that is a claw left behind as the body leaps,
not a long pull, and the film shows whether it reads as a grip or as a flick. The drop is faster than a fall and must read
as muscle (the arms leading), or it will look like a pop. The rise from a top of about 3.8 to 4.8 is a big change (now
over 16 frames). The carry needs the body set well behind its root (8.4). No Roblox game reference shows an R6 on all fours
in a lunge (research 5.2): the body is my invention, supported by real footage.

### 6.10 Handle and key types, summarised for both bodies

`KEYFRAME` for contacts, landings, pushes and the coil; `EXTREME` for each stretch (9, 16, 24) and the buck (42);
`BREAKDOWN` for frames 2, 7, 11, 19, 27; `MOVING_HOLD` for the crouch 46-56. Claw landings: `VECTOR` incoming on the claw
arm's channels (arriving at speed), then the pin's constant; tear-frees `VECTOR` outgoing. Extremes: `AUTO`. Coils, the
crouch and the settle: `AUTO_CLAMPED`. Pushes: a long incoming and short outgoing handle on the hips. Everything else
`ALIGNED`, shaped by eye on the Graph Editor plot and the spacing chart (the method's section 7).

### 6.11 `BstTStop`, body A, key by key (the stop against a wall, a body, a cut or a capped run)

**What it must do, and why it is built this way.** `BstTStop` is the ending seen on every wall stop, every run cut short,
every carry's capped skid and every blocked catch, so it is keyed as fully as `BstT`. It is entered by a swap from any
frame of 6-39 (a 5-frame fade, or 1 frame near a wall or on a "blocked" end; 4.5, 4.8) or from `BstTDrag` 12 with no carry
(8.2), so its first frames must accept a body coming from anywhere: a stretch with a leg kicked high, a coil with a foot
down, a skid with both claws dragging. Three rules follow, and every key below obeys them. **The feet are off the floor
from frame 0 to 6**, whatever was blended from: a foot the travel had planted is simply carried up by the fade (a foot
cannot be pinned through a blend whose other pose is moving), and since the root may still be moving near a wall, an
airborne foot is the only foot that cannot skate; the front paws land first (the claws on 3) and the hind feet after (7
and 8), like a cat landing. **No part passes 2.4 ahead of the root** (4.8) until the arms go home to the guard in the
rise (from about frame 28 the left claw reaches for the guard's 3.84; head and torso never pass 2.4). **The body goes up,
not forward**: whatever stopped it is in front.

The clip runs on wall time (it is never played by distance: the root is stopped, or slowing over its last part of a stud
near a wall). While the root is still moving (a `nearWall` swap a few frames early), frames 3-8 are a drag window for the
claws in `q_checks` (on the floor, 0 to 0.03, allowed to slide with the root), and the feet are in the air anyway.

**Frame 0 (KEYFRAME, the entry pose).** Torso tip 60, hips 1.95 high and level with the root (0.00), torso centre 2.45
high and 0.87 ahead, shoulder pivots 2.70 high and 1.30 ahead. The head upright, counter-pitched 60 against the chest
(eyes level, as a body braced against something looks at it), its front 2.36 ahead, its top 4.08. Both claws swung out
wide and cocked: tips 0.4 above the floor, about 70 degrees round, about 2.0 ahead and 3.1 out from the middle, the
knuckle edges forward-out (for body A the right claw comes from wherever the travel had it, the left likewise; neither is
on the floor at 0). The feet in the air: soles 0.25 high, the left 0.55 behind the root, the right 0.85 behind, both 0.55
out (legs tilted about 16 and 25 back, every foot behind its top). This pose is the travel's low body pulled back inside
2.4: from a stretch (head 4.0) the 5-frame blend draws the head back about 0.33 a frame, from a coil (3.4) or the skid
(2.5-2.9) less; nothing passes through a tall pose on the way.

**Frame 1.** Tip 58, hips 1.92; the claws coming down hard (tips 0.2), the arms leading; the legs swinging down under the
hips (soles 0.2). **Frame 2.** Tip 56, hips 1.88; claw tips 0.05; soles 0.2, the left at -0.45, the right at -0.6.

**Frame 3 (KEYFRAME, the slam).** Both claws land together (`land L-claw`, `land R-claw`) at **2.28 ahead of the root and
3.03 out from the middle** on each side: from the shoulder pivot (2.71 high, 1.23 ahead) that is 1.05 ahead and 2.03 out,
63 degrees round, a distance of 3.55, slide 0.10. Tip 55, hips 1.85 and 0.00, torso centre 2.42 high and 0.82 ahead, head
front 2.26, top 4.12. The furthest point of the body is the claw tips with their blades, 2.38. Feet still in the air.

**Frame 4.** The momentum the claws stopped throws the hindquarters **up**: hips 2.05, tip 58; claws pinned, slide 0.19
(shoulder 2.84 high, 1.27 ahead); feet swinging up behind (soles 0.3).

**Frame 5 (EXTREME, the buck's top).** Hips 2.25 and 0.00, tip 62, torso centre 2.72 high and 0.88 ahead, shoulders 2.95
high and 1.32 ahead, claws pinned at 3.71 from each shoulder: slide 0.26, the arms taking the weight. Head front 2.39 (the
furthest it ever goes in this clip), top 4.31. The feet 0.45-0.5 high behind the hips, the legs swung back 25-30 degrees,
never ahead of their tops.

**Frame 6.** Hips 2.12, tip 61; slide 0.18; the legs swinging down (soles 0.15).

**Frame 7 (KEYFRAME, the left foot lands).** Hips 1.96 and 0.00, tip 60; **the left toe lands** (`land`) at -0.63, 0.55
out: 0.63 behind its leg's top, tilt 18, socket error 0.00. Claws slide 0.08.

**Frame 8 (the right foot lands).** Hips 1.95 and 0.01, tip 59; **the right toe lands** at -0.65, 0.55 out: 0.66 behind its
top, tilt 19. Slide 0.09.

**Frames 9-20 (MOVING_HOLD, the crouch on the side claws).** The hips stay 1.95 high (the toes are pinned, and on a
straight leg the hips cannot sink without moving), drifting forward 0.02 to 0.04 as the body presses toward what stopped
it (the reach stays 2.38). The chest breathes: 58 at 9, 55 at 12, 58 at 14, 55 at 16, 57 at 20 (two breaths, 3 degrees
over 3 to 4 frames each; shoulders 2.74 to 2.81 high, slides 0.10 to 0.17). The heels press down 0.03 on each in-breath
(the foot rolling, not sliding). The claws re-grip in place, one at a time: the left lifts 0.1 on 11 and bites again on 12
at the same spot, its blades rolled 5 degrees further hook-down (a grind, not a step: a step forward would pass 2.4); the
right on 15 and 16. The head turns 6 degrees to the left at 13 and back by 17, looking at what stopped it, eyes level.

**Frames 20-40 (the heavy rise; stance-bound, 4.9).** The hips lead at 20 (the first thing to move back toward the
stance); the left claw lifts on 21 and the right on 22; the chest comes up from 57 to about 10 by 34 (at most 3.4 degrees
a frame, `ALIGNED` with a long outgoing handle at 20), 4 past the stance's 14, and settles back by 36; the hips go from
1.95 and 0.04 to the stance's place (today's: 1.98 and -0.2) by 34; the arms swing up and in to the guard by 32, the left
first (the forward hand), the knuckle edges rolling back to out-and-up; the head comes up last, eyes level throughout.
The head's front falls back as the body rises: 2.26 at 22, 1.87 at 26, 1.25 at 30, 0.79 at 34. The feet step, never slide:
the right lifts on 26, its top leading, sole 0.4 high at 28, and lands on its stance spot on 30; the left lifts on 31 and
lands on its stance spot on 34. On the wide A the body sits into its base over 32-38 (`knee_up` from 0 to the stance's
value, the torso about 0.5 lower), and the legs lean out from each foot's landing (`splay` exemptions: right 30-40, left
34-40). 36-40 equal the stance at its sway's middle. From about 28 the left claw passes 2.4 on its way to the guard's 3.84
(4.8, "the guard's own reach"); the `reach` check holds the claws to 2.4 on 0-27 only. The chest is under 53 from about
22: until `OWN_LEGS` is in, every foot stays at least 0.35 behind its top (0.63 to 0.69 in the crouch).

**Curves.** The slam: `VECTOR` incoming on both claw arms at 3 (they arrive at speed). The buck: `AUTO` into 5 so it sails,
then `ALIGNED` and long down to the landings (7, 8). The crouch: `AUTO_CLAMPED`, the breaths on `BODY`. The rise as
`BstT`'s (6.7). **Overlap:** the claws lead the slam by a frame over the chest's settle; the head arrives a frame after the
chest at 3 and 5; the feet land a frame apart.

**Chart, `BstTStop` body A** (starting values; the prose rules; legs as tilt back and the foot's distance behind its top):

| Frame | Torso tip | Torso centre h / ahead | Hips h / ahead | Shoulder h / ahead | Head front / top | Claws (both) | Left leg | Right leg | Furthest reach |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 60 | 2.45 / 0.87 | 1.95 / 0.00 | 2.70 / 1.30 | 2.36 / 4.08 | cocked 0.4 high, 70 round, about 2.0 ahead, 3.1 out | air, sole 0.25 at -0.55: tilt 16 | air, sole 0.25 at -0.85: tilt 25 | 2.36 |
| 2 | 56 | 2.44 / 0.83 | 1.88 / 0.00 | 2.72 / 1.24 | 2.28 / 4.12 | 0.05 high | air, 0.2 at -0.45 | air, 0.2 at -0.6 | 2.28 |
| 3 | 55 | 2.42 / 0.82 | 1.85 / 0.00 | 2.71 / 1.23 | 2.26 / 4.12 | LAND at 2.28 ahead, 3.03 out: 63 round, slide 0.10 | air | air | 2.38 |
| 4 | 58 | 2.58 / 0.85 | 2.05 / 0.00 | 2.84 / 1.27 | 2.32 / 4.23 | pinned, slide 0.19 | air, 0.3 | air, 0.3 | 2.38 |
| 5 | 62 | 2.72 / 0.88 | 2.25 / 0.00 | 2.95 / 1.32 | 2.39 / 4.31 | pinned, slide 0.26 | air, 0.5 | air, 0.45 | 2.39 |
| 6 | 61 | 2.60 / 0.87 | 2.12 / 0.00 | 2.85 / 1.31 | 2.37 / 4.21 | pinned, slide 0.18 | air, 0.15 | air, 0.15 | 2.38 |
| 7 | 60 | 2.46 / 0.87 | 1.96 / 0.00 | 2.71 / 1.30 | 2.36 / 4.08 | pinned, slide 0.08 | LANDS on toe at -0.63, 0.55 out: tilt 18, 0.63 behind | air | 2.38 |
| 8 | 59 | 2.47 / 0.87 | 1.95 / 0.01 | 2.72 / 1.30 | 2.35 / 4.11 | pinned, slide 0.09 | toe | LANDS on toe at -0.65, 0.55 out: tilt 19, 0.66 behind | 2.38 |
| 12 | 55 | 2.52 / 0.85 | 1.95 / 0.03 | 2.81 / 1.26 | 2.29 / 4.22 | left re-gripped in place; slide 0.17 | toe, 0.66 behind | toe, 0.68 behind | 2.38 |
| 16 | 55 | 2.52 / 0.86 | 1.95 / 0.04 | 2.81 / 1.27 | 2.30 / 4.22 | right re-gripped; slide 0.17 | toe | toe | 2.38 |
| 20 | 57 | 2.49 / 0.88 | 1.95 / 0.04 | 2.77 / 1.30 | 2.34 / 4.16 | pinned, slide 0.12 | toe, 0.67 behind | toe, 0.69 behind | 2.38 |
| 26 | 40 | 2.75 / 0.60 | 1.98 / -0.04 | | 1.87 / 4.64 | lifted (21, 22), swinging up | toe | lifted (26) | 1.87 (claws under 2.4) |
| 30 | 22 | 2.92 / 0.25 | 1.99 / -0.12 | | 1.25 / 4.97 | swinging to the guard | toe | LANDS on its stance spot | left claw passing 2.4 at about 28 |
| 34 | 10 | 2.96 / -0.01 | 1.98 / -0.18 | | 0.79 / 5.07 | guard | LANDS on its stance spot | stance spot | the guard's 3.84 (claw) |
| 40 | the stance at its sway's middle | | | | | guard | stance | stance | the guard |

(The rise's rows are today's stance; on the wide A the hips and torso end about 0.5 lower and the feet about 0.6 to 0.8
further out, read from the re-posed clip.)

---

## 7. Body B, the low lunge with a claw raking a groove: `BstT` beat by beat

**The body, in one line (your dash notes' "torso ~50 deg forward and LOW, front leg IN FRONT of the torso", taken lower
as the references ask; research 5.3):** a fighter thrown into a sprinter's lunge so low that one claw trails on the floor
behind him like an anchor dragged through sand, while the other claw hammers the floor out at his side and holds it as he
is thrown past, three times, with the same leg driving each time: a canter, not a gallop (vault, Animating Creatures,
"Canter / lope: three beats, asymmetric; a lead leg").

**Its travel pose:** torso tip 62-64, hips 1.55, the left leg's top slid forward under the belly (the horizontal knee of
4.6), the right leg long behind. The stretch pitches about 8-10 past it (70-73); the coil comes up to about 56.

**It needs the horizontal knee** (4.6, section 12 item 1). Without it, body B's front leg cannot be keyed as written and
falls back to a trailing front leg like body A's.

### 7.1 Which claw grooves and which strikes (a correction to v1, mine)

v1 put the groove claw "beside the lead foot". On this rig that place is out of reach: with the shoulder about 2.2 high
the claw tip touches the floor 2.6 to 3.1 studs from the point under the shoulder (4.2), and the lead foot is about 1 stud
from it. So the groove claw trails **behind and out**, about 150 degrees round from straight ahead (tip about 2.2 out from
the middle and 2.2 behind the shoulder, beside the rear leg): from the game camera, low on that side of the body, where the
groove will grow toward the camera (the JJS read, research 4.1). And the stance decides which hand: the **right** claw (the
stance's low rear hand, by the belly) grooves, because it is already low and behind; the **left** claw (the stance's
forward hand) strikes on all three bites. This keeps bite 1 on the lead hand (4.1) and costs no frames. If the right
claw's arm crowds the right leg at 150 degrees (the limbs-through-each-other readout), it goes to 140.

**The groove arm is never still** (memory "whole body moves as one", UNIVERSAL; the checklist's "no frozen off hand",
which this plan does not override). An earlier draft let the groove arm "keep its angle all through" from frame 5 to 25
and through the whole carry: a frozen off hand for 20 frames and more. Here it keeps its claw on the floor behind and out
from frame 5 to 25, but acts on every beat of the run, a frame after the chest that drives it, with these starting
values (the tip's height stays 0 to 0.03 throughout, and the readout's claw height is the judge whenever an angle is
changed by eye):
- **The dig, on each push (6, 13, 21).** The right shoulder drops 0.08 into the push with the hips, and the claw bites
  deeper: the arm's roll turns the blades 6 degrees further hook-down (the knuckle edge rolling 6 degrees outward) and
  the tip is pressed from 0.02 to 0.0. The arm's angle round from straight ahead holds at 150.
- **The yank, a frame after each surge starts (7, 14, 22).** The surge drags the claw: the arm is jerked 6 degrees round
  toward the body's line (150 to 144, the tip pulled 0.25 nearer the middle) and slides 0.12 out of the shoulder (the
  pull lengthening it, inside the plan's 0.4), the shoulder rising 0.05. Over the next 3 frames (to 10, 17, 25) the slide
  eases back to 0 and the arm swings back out past 150 to 152, settling at 150 by the coil. Curves: `VECTOR` into the yank
  (it arrives at speed), `ALIGNED` with a long handle out of it.
- **The hitch, once in each float (11, 19).** The claw catches on the floor for one frame (pinned: `land R-claw` and
  `lift R-claw` on the same frame, socket error under 0.05) and the arm is swung 5 degrees further back (to 155) as the
  body passes over the caught tip; on the next frame it tears free and snaps forward to 148, back to 150 by the coil (12,
  20). It is the groove's ragged edge: each hitch leaves a notch the effects plan can draw.
- **The bank, on each chop (5, 13, 21).** The left claw's chop banks the body 4 degrees to the left: the right shoulder
  rises 0.07 with it, and the arm's angle from the vertical opens about 2 degrees so the tip stays on the floor (solved on
  the readout, not typed); a frame later the right hand's knuckle edge rolls 4 degrees back as the bank settles.

So every bite gives the groove arm four separate actions (dig, bank, yank, hitch), never more than 3 frames apart, each
following the chest by a frame (the chest throws the arm). The `frozen` limb check (section 15) proves it: no limb's angle
to the chest changes by less than 2 degrees in any 6-frame window unless its end is pinned on those frames.

### 7.2 Beat B1, the drop into the lunge (frames 0-5)

**Frames 1-3.** The left arm moves first, rising and cocking forward-up (the claw up to about 1.5 high in front of the
left shoulder, knuckle edge on top: the claws session's "knuckle side on top in raised poses"); the right arm drops and
swings back down past the hip. The chest goes down (14 to about 45 by 2), the hips drop 0.45 and go forward 0.7. **The
right foot re-sets:** the lunge's hips are lower than the stance's, so the right leg on its toe must tilt about 41 degrees
(cosine 1.55 / 2.06): the right foot slides back from -0.40 to -0.86 (`lift` at 1, `land` at 3, a short drag back on its
ball, the "foot digging into the block"). The left foot stays planted at its stance spot; its leg's top slides forward
horizontally (the horizontal knee) as the hips come forward over it.

**Frames 0-4 are stance-bound (4.9).** The above is from today's stance. *From the wide A:* frame 0 is the stance at its
sway's middle; `knee_up` goes from the stance's value to 0 over 1-3 (the hips rise out of the sink as the chest goes
down, so the torso centre falls about 0.4 in all, not 0.95); the right foot lifts at 1 and lands on its toe at -0.86,
0.55 out, on 3 (a step in from about 1.35 out, not a drag); the left foot lifts at 2 and lands flat on 4, the set, at its
travel spot 0.44 ahead and 0.55 out (in from about 1.2). Frame 2 is the left foot's last planted frame with the right in
the air, frame 3 the right's landing with the left in the air: one foot is always down, so unlike body A's drop this one
has no airborne frame. The horizontal knee slides forward from 2.

**Frame 4 (KEYFRAME, the set).** Starting values:
- **Body:** torso tip 64, torso centre 2.0 high and 1.4 ahead of the root, hips 1.55 high and 0.5 ahead; chest turned 5
  degrees to its left (toward the striking claw) and banked 4 toward the left.
- **Head:** pitched up about 34 against the chest (eyes 30 below level), top about 3.7.
- **Left arm (the striker):** cocked forward and up, claw tip about 1.3 high and 2.2 in front of the shoulder, 10 degrees
  out: the top of the chop.
- **Right arm (the groove):** angled back and out at the floor angle (about 48 degrees from vertical), 150 degrees round,
  tip 0.05 above the floor behind the right hip.
- **Left leg (lead):** its top slid 1.2 forward of its socket horizontally (to 1.7 ahead of the root, tucked under the
  belly), the leg tilted about 39 back (cosine 1.55 / 2.0), foot 1.26 behind its top, planted at its stance spot (0.44
  ahead): the "front leg IN FRONT of the torso", with the foot still behind its top.
- **Right leg:** long behind on its toe, tilted about 41 back, toe 1.36 behind its top at -0.86, cocked.
- **The read:** from the side a deep lunge, head about 3.7, the left claw up in front ready to chop, the right trailing;
  from behind a low shape with the right claw down at its lower right and the left arm raised over its left shoulder.

**Frame 5 (KEYFRAME, the chop lands).** The left claw chops down onto the floor out at the left side (`land L-claw`) at
**3.10 ahead of the root and 3.82 out from the middle**: 1.21 ahead of and 2.82 out from the shoulder pivot (2.10 high,
1.89 ahead), 67 degrees round, slide 0.27 (the chop's own stretch; 4.2's body B bite 1 table); the right claw lands behind
and from now on drags (the groove starts at 5, and the effects plan will start it here). The body drifts 0.04 further down
(torso tip 65, hips 1.53, bank 4).

**Curves and overlap.** The chop is the fastest arm motion of the load: `VECTOR` into 5 on the left arm. The left arm
leads the drop (frame 1), the chest follows, the hips a frame later; the chop at 4-5 is thrown by the chest's last 3
degrees; the head lags 2 frames.

### 7.3 Beat B2, bite 1 (frames 6-9)

**Frame 6 (KEYFRAME, `strike`; the push).** The root is still at 0 and leaves between 6 and 7. The hips sink to 1.45 and
go forward 0.1 (to 0.6 ahead): the right toe at -0.86 is now 1.46 behind its top and the right leg at its longest push,
45 degrees back (cosine 1.45 / 2.06), its last planted frame (`lift` on 6); the left foot at 0.44, under a leg whose top is
at 1.8 ahead, tilted about 44 back, also lifts on 6. The left claw pinned, at 69 degrees, slide 0.16 (the shoulder 2.01
ahead and 1.96 high; the earlier draft's "1.55 ahead and 2.15 high" did not match this body's own pose). The chest drives
nose-down to about 68 (4 past the set), bank 3; the torso centre 1.82 high and 1.5 ahead.

**Frame 7.** The root has moved 2.23; the left claw is still pinned (last pinned frame, `lift L-claw` on 7), at 113
degrees round, slide 0.21, the shoulder 2.01 high and 4.29 ahead in the world; the body thrown past it. **Frame 8:** torn
free, flung back and up.

**Frame 9 (EXTREME, the stretch).** Torso tip about 72 (8 past the travel pose of 64), centre 1.91 high, hips 1.6; the
right leg kicked up behind (about 60 back, sole 0.9 to 1.1 high); the left leg's top driven forward to the full 1.3 slide,
the leg swinging with its sole 0.3 high and 1.52 behind its top; the left arm swept out and back at floor level then lifting
(tip 0.4 high); the right claw dragging behind; head lagging, arriving at 11. Side length about 5.6.

### 7.4 Beat B3, the float, the re-cock and the foot strike (frames 9-13)

The left arm must be back up and forward for the next chop at 13: from out-and-back at floor level (about 120 degrees
round) it swings forward round the outside and up, claw passing about 1.0 high beside the left shoulder at 10.5, cocked
forward-up (tip about 1.3 high, 2.2 ahead) at 12. That is about 120 degrees of arm travel in 3.5 frames, about 35 degrees
a frame: the fastest recurring motion in the clip and the lunge's biggest risk (it may read as frantic; the pros' strike
arms peak near 30-40 a frame). The right leg swings forward and in under the right hip, its top leading, foot behind, sole
skimming 0.3 (frame 11, BREAKDOWN), and **lands on its toe on 12** 0.45 behind its top: the coil brings the hips up to
1.95 for it (a leg on its toe under hips at 1.95 is tilted 13). The left leg's top eases back to a 0.9 slide; the chest
pitches up to about 56 (the coil, frame 12, KEYFRAME). Frame 13 (KEYFRAME): the root has moved 0.56; the hips sink to 1.70
and 0.48 ahead over the right foot (its toe 1.15 behind its top, tilted 34), its last planted frame (`lift` on 13), and
the chop lands again (`land L-claw`) at 3.14 ahead of the root and 3.46 out from the middle, 61 degrees round from the
shoulder (2.48 high, 1.76 ahead), slide 0.31. **The chest holds the coil's 56 through 13 and 14** (banked 4 on 13, level
on 14, the hips holding 1.70: the lunge drives forward, not up, so the shoulder stays high, 2.54, as it passes the claw,
78 round, slide 0.12) and **dives to 70 on 15** with the surge (hips 1.58 and 0.52 ahead, shoulder 2.09 high and 4.95
ahead in the world, claw 126 round, slide 0.25; the last pinned frame). The pitch is held with flat handles 12-14 and
released with a `VECTOR` incoming key on 15, as body A's (6.3). The groove arm acts on these frames as on every bite (7.1): the yank on 7
easing back by 10, the hitch on 11, the bank on 13 with the chop, the dig on 13 with the push.

### 7.5 Beats B4 to B6, bites 2 and 3 (frames 13-25) and the brace wind-up (25-29)

Bites 2 and 3 repeat B2 and B3 with the same claw and the same driving leg (pinned 13-15 and 21-23, torn free 16 and 24;
the right foot landing on 12 and 20, last planted 13 and 21), with frames 13-15 posed as 7.4 gives them and 21-23 posed
the same (bite 3's claw lands at 3.28 ahead and 3.44 out; slides 0.35, 0.08, 0.31; 4.2): bite 2 a little smaller (chest
extreme about 71 at 16, kick 0.9; the earlier 70 is raised a degree so the stretch passes the dive's 70 on 15), bite 3
the biggest (about 73 at 24, kick 1.1, the left leg's top at its full slide). The groove arm follows the same
scale (7.1): its yank is 5 degrees on bite 2 (14) and 8 on bite 3 (22, the slide 0.16), its dig 5 and 7 degrees, the
hitch on 19 in the one float between them. The chest's turn stays within 6 degrees either side through all three (the
striking side pulls it a little left at each chop and it returns): pitch, not twist.

From 25 the brace: the left arm, torn free of bite 3, swings forward and down to the brace (38 degrees round, at the
floor angle for the shoulder's rising height); **the right claw sweeps round on the floor** from behind (150) through the
side (90, frame 27) to the front, ending **38 degrees round, out to the right** at 29 (the same as the left: both brace
claws wide): a great curved gouge drawn from behind the Beast round to in front of it, the claw moving forward faster than
the body. The chest sits back to about 56, the hips drop 0.1, the right leg comes down behind on its toe, the left foot
swings under the left hip ready to drag.

### 7.6 Beat B7, the skid (29-40), and B8, the buck, the crouch and the rise (40-78)

**Skid.** The same fight as 6.6 (catches on 32 and 36, the shoulder vaulting, the head snapping a frame late, the body
hauling back, the right toe scrabbling on 33-34 and 37-38), from body B's own pose: both claws dragged 38 degrees round
each side; the left leg's top slid 0.9 forward horizontally, its flat foot dragged on its outer edge 1.38 behind its top
(cosine 1.45 / 2.0: tilt 44), which is 0.48 behind the hips; the right leg long behind on its toe, about 1.5 behind its top.
Hips 1.45, torso centre 2.02. The chest from 56 down to 54 over the skid, kept at **54 or more** so LiveLegs leaves the legs
alone (it starts to act just under 53, facts 3.7) even before `OWN_LEGS` is in.

**Buck (40-46), re-keyed so nothing moves back (solved 2026-12-11).** As 6.7, from a lower start, and by the same rule:
the chest comes up by lifting the shoulders while the hips keep travelling forward. Frame 40: claws pinned, feet last in
contact. Frame 42 (EXTREME): hips thrown up 0.5 to 1.95 and forward to 0.40 ahead, chest 66, torso centre 2.36 high and
1.31 ahead, neck 2.23 ahead, head eyes 25 below level (front 3.27). Body B's shoulders sit lower and further back than A's,
so they pass over the pinned claws sooner: the claws hold through 41 (3.38 from the left one, the last frame they can) and
re-grip a frame earlier than A's, the left lifting 42 and landing 44, the right lifting 43 and landing 45, each about 0.35
further ahead (at about 3.64 ahead, 2.44 out, 38 round; shoulder at 44 1.80 ahead and 2.54 high, reach 2.33). Frame 44:
hips 1.86 high and 0.46 ahead, chest 63, torso centre 2.31 high and 1.35 ahead, neck 2.24; **the left foot lands on its
toe** under a leg whose top is slid 0.4 forward (top at 0.86 ahead), the toe at 0.02 behind the root (0.89 behind its top,
tilt 25). Frame 45: **the right foot lands on its toe** at 0.47 behind the root (0.95 behind its top, tilt 27). Frame 46
(KEYFRAME, the crouch): hips 1.8 high and 0.50 ahead, chest 60 (not 52: the lower chest of the earlier draft was the
backward bob), torso centre 2.30 high and 1.37 ahead, neck 2.23, both claws pinned at the sides, the left foot on its toe
0.92 behind its top (heel just up, tilt 27), the right on its toe 0.97 behind its top; head eyes 20 below level, front 3.20
(0.07 behind 42's, inside the 0.1). Every value from 40 to 56 is forward of or level with the frame before, within 0.1.

**Crouch and rise (46-78).** As 6.7: the breaths and the one-at-a-time re-grips 46-56 (hips drifting 0.02 forward), the
heavy rise 56-72 (the chest from 60 to 10 by 70, torso centre to 2.96, the arms up into the guard by 68, left first: it
is the forward hand); **from 56 stance-bound (4.9)**: the right foot steps from its crouch spot up and forward to its
stance spot (lift 62, land 66, its top leading), the left leg's slide eases to 0 by 66 and the left foot then steps to its
stance spot (lift 67, land 70; on today's stance a short step of about 0.1, on the wide A about 0.65 outward); on the
wide A the body sits into its base over 68-74 (`knee_up` from 0 to the stance's value) as 6.7; settle to the stance by 74;
74-78 the stance at its sway's middle.

### 7.7 Supporting chart, body B (starting values; legs as tilt back and the foot's distance behind its leg's top)

| Frame | Torso tip | Torso centre height / ahead | Hips height / ahead | Head top | Left claw (striker) | Right claw (groove) | Left leg (top's horizontal slide; foot) | Right leg |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 | 2.94 / 0 (wide A: about 2.4) | 1.98 / -0.2 (wide A: about 0.5 lower, sunk) | 4.8 (wide A: about 4.3) | guard | guard | stance (today's: 0.48 ahead, the stance fault; wide A: about 1.2 out) | stance (wide A: about 1.35 out) |
| 4 | 64 (bank 4) | 2.0 / 1.4 | 1.55 / 0.5 | 3.7 | cocked, 1.3 high | trailing, 0.05 | slide 1.2; tilt 39, foot at 0.44, 0.55 out, 1.26 behind (wide A: lands here) | toe at -0.86, 0.55 out: tilt 41, 1.36 behind |
| 5 | 65 (bank 4) | 1.98 / 1.42 | 1.53 / 0.5 | 3.65 | LANDS at 3.10 ahead, 3.82 out; 67 round, slide 0.27 | dragged | planted | planted |
| 6 | 68 (bank 3) | 1.82 / 1.5 | 1.45 / 0.6 | 3.5 | pinned, 69, slide 0.16 | dragged | slide 1.2; tilt 44; last planted | toe: tilt 45, 1.46 behind; last planted |
| 7 | 70 | 1.88 / 1.55 | 1.5 / 0.65 | 3.5 | pinned, 113, slide 0.21; last | dragged | carried | carried |
| 9 | 72 | 1.91 / 1.55 | 1.6 / 0.6 | 3.5 | swept out, 0.4 | dragged | slide 1.3; sole 0.3, 1.52 behind | kicked about 60, 1.0 |
| 12 | 56 | 2.51 / 1.25 | 1.95 / 0.42 | 4.0 | cocked | dragged | slide 0.9; carried | LANDS on toe: tilt 13, 0.45 behind |
| 13 | 56 (held; bank 4) | 2.26 / 1.31 | 1.70 / 0.48 | 3.85 | LANDS at 3.14 ahead, 3.46 out; 61 round, slide 0.31 | dragged | carried | toe: tilt 34, 1.15 behind; last planted |
| 14 | 56 (held) | 2.26 / 1.31 | 1.70 / 0.48 | 3.85 | pinned, 78, slide 0.12 | dragged | carried | off the floor, starting its kick |
| 15 | 70 (the dive) | 1.92 / 1.46 | 1.58 / 0.52 | 3.5 | pinned, 126, slide 0.25; last | dragged | slide 1.2 | kicking |
| 16 | 71 | 1.94 / 1.55 | 1.6 / 0.6 | 3.5 | swept out | dragged | slide 1.2 | kicked, 0.9 |
| 21 | 56 (held; bank 4) | 2.26 / 1.31 | 1.70 / 0.48 | 3.85 | LANDS at 3.28 ahead, 3.44 out; 58 round, slide 0.35 | dragged | carried | toe; last planted |
| 22 | 56 (held) | 2.26 / 1.31 | 1.70 / 0.48 | 3.85 | pinned, 83, slide 0.08 | dragged | carried | off the floor |
| 23 | 70 (the dive) | 1.92 / 1.46 | 1.58 / 0.52 | 3.5 | pinned, 129, slide 0.31; last | dragged | slide 1.3 | kicking |
| 24 | 73 | 1.9 / 1.55 | 1.6 / 0.6 | 3.5 | swept out | dragged | slide 1.3 | kicked, 1.1 |
| 29 | 56 | 2.0 / 0.95 | 1.45 / 0.13 | 3.9 | dragged, 38 round | dragged, 38 round | slide 0.9; flat, dragged: tilt 44, 1.38 behind | toe, dragged, 1.5 behind |
| 40 | 54 | 2.03 / 0.9 | 1.45 / 0.08 | 3.95 | pinned | pinned | last contact | last contact |
| 42 | 66 | 2.36 / 1.31 | 1.95 / 0.40 | 3.75 | lifts (pinned to 41) | pinned | air | air |
| 44 | 63 | 2.31 / 1.35 | 1.86 / 0.46 | 3.75 | LANDS 0.35 further ahead (3.64, 38 round) | swinging forward | slide 0.4; LANDS on toe at -0.02: tilt 25, 0.89 behind | air |
| 45 | 61 | 2.31 / 1.36 | 1.83 / 0.48 | 3.75 | pinned | LANDS (3.64, 38 round) | toe | LANDS on toe at -0.47: tilt 27, 0.95 behind |
| 46 | 60 | 2.30 / 1.37 | 1.8 / 0.50 | 3.75 | pinned | pinned | slide 0.4; toe, 0.92 behind (tilt 27) | toe, 0.97 behind |
| 56 | 60 | 2.30 / 1.39 | 1.8 / 0.52 | 3.75 | re-gripped | re-gripped | planted | planted |
| 70 | 10 | 2.96 / 0 (wide A: sinking 68-74) | 1.98 / -0.2 | 4.85 | guard | guard | slide 0; LANDS on its stance spot | on its stance spot since 66 |
| 78 | the stance at its sway's middle | | | | guard | guard | stance | stance |

### 7.8 Body B's weak points, said plainly

Its top (about 3.5-4.0) is only a stud under the Sprint's; its strongest read, the groove, is an effect that does not exist
yet; one claw striking three times in 16 frames needs the fastest arm in the clip (7.4) and may read as frantic or as a
windmill; the same leg drives every bite, which is right for a canter but reads lopsided from behind; it needs a new knee
on the rig, and the tucked thigh may read as a detached leg. In its favour: it is your own dash note, a fighter rather than
a creature, and the trailing claw is a strong, simple picture.

### 7.9 `BstTStop`, body B, key by key

The same three rules as 6.11 (feet off the floor 0-6, nothing past 2.4 until the arms go home, the body goes up), from body
B's lower, more upright lunge. What differs is the groove claw, which is on the floor behind the Beast when the stop
comes, and the lunge's lower hips.

**Frame 0 (KEYFRAME).** Torso tip 52, hips 1.65 high and level with the root, the head upright and counter-pitched (eyes
level, front about 2.2). The left claw (the striker) cocked out at its side as 6.11's, tip 0.4 high, about 2.0 ahead and
3.2 out. **The right claw (the groove) is torn off the floor and swept forward round the outside**: from wherever the
travel had it (150 degrees round, behind the right hip) it travels round at about 0.3 high through 110 at frame 1 and 80 at
2, a flat arc that reads as the anchor wrenched up and thrown forward to catch; the groove effect stops on 0 (the effects
plan reads this frame). The feet in the air: the right sole 0.25 high about 0.9 behind the root, the left 0.2 high just
behind the hips, both 0.55 out, the left leg's horizontal slide eased to 0.6 (its top at 0.6 ahead of its socket).

**Frame 3 (KEYFRAME, the slam).** Both claws land together at **2.28 ahead of the root and 3.17 out from the middle**: the
shoulder pivot is 2.56 high and 1.15 ahead, so each claw is 1.13 ahead of and 2.17 out from it, 63 degrees round, a
distance of 3.54, slide 0.09. Tip 50, hips 1.60, torso centre 2.24 high and 0.77 ahead, head front 2.16, top 4.01. Furthest
reach 2.38 (the claw tips).

**Frames 4-6 (the buck).** Tips 53, 56, 55; hips 1.78, 1.95, 1.88 (the top on 5, 0.35 up: a smaller buck than body A's
0.4, from a lower start); slides 0.17, 0.23, 0.20; shoulders at the top 2.79 high and 1.24 ahead; head front 2.22, 2.28,
2.26, never past 2.39. Feet swung back and up 0.4, legs behind their tops.

**Frame 7 (the right foot lands).** Tip 54, hips 1.83 and 0.00; **the right toe lands** at -0.95, 0.55 out: 0.95 behind
its leg's top, tilt 27, socket error 0.00. Slide 0.18.

**Frame 8 (the left foot lands).** **The left toe lands** at -0.55, 0.55 out, under a leg whose top is slid 0.4 forward
horizontally (top at 0.40 ahead of the root): 0.95 behind its top, tilt 27. Tip 53, hips 1.83 and 0.01.

**Frames 9-20 (MOVING_HOLD, the crouch).** Hips held at 1.83 (the toes are pinned), drifting forward 0.02 to 0.04; the chest
breathes 52 to 50 to 53 to 50 to 51 (shoulders 2.75 to 2.79 high, slides 0.18 to 0.26); the re-grips one at a time in
place (left 11-12, right 15-16), the claws grinding hook-down; the head turns 6 to the left and back, eyes level; furthest
reach 2.38 on every frame.

**Frames 20-40 (the rise; stance-bound, 4.9).** As 6.11, a frame earlier in its chest because body B starts more upright:
the chest from 51 to 10 by 34 (49 at 22, 36 at 26, 20 at 30, 10 at 34), the hips from 1.83 to the stance's height (1.86 at
22, 1.92 at 26, 1.97 at 30), the left leg's slide to 0 by 28, the claws lifting 21 and 22 and the arms in the guard by 32,
the feet stepping (right lift 26, land 30; left lift 31, land 34) to their stance spots, on the wide A sitting into the
base over 32-38; 36-40 the stance at its sway's middle. Head front 2.15 at 22, 1.76 at 26, 1.19 at 30, 0.79 at 34; the left
claw passes 2.4 at about 28 on its way to the guard (the named exception of 4.8).

**Chart, `BstTStop` body B:**

| Frame | Torso tip | Torso centre h / ahead | Hips h / ahead | Shoulder h / ahead | Head front / top | Left claw | Right claw (groove) | Left leg | Right leg | Furthest reach |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 52 | 2.27 / 0.79 | 1.65 / 0.00 | 2.57 / 1.18 | 2.2 / 4.0 | cocked 0.4 high, 70 round | torn off the floor at 150, swinging forward at 0.3 | air, 0.2; slide 0.6 | air, 0.25 at -0.9 | 2.2 |
| 3 | 50 | 2.24 / 0.77 | 1.60 / 0.00 | 2.56 / 1.15 | 2.16 / 4.01 | LANDS at 2.28 ahead, 3.17 out: 63 round, slide 0.09 | LANDS likewise | air | air | 2.38 |
| 4 | 53 | 2.38 / 0.80 | 1.78 / 0.00 | 2.68 / 1.20 | 2.22 / 4.11 | pinned, slide 0.17 | pinned, 0.17 | air | air | 2.38 |
| 5 | 56 | 2.51 / 0.83 | 1.95 / 0.00 | 2.79 / 1.24 | 2.28 / 4.19 | pinned, slide 0.23 | pinned, 0.23 | air, 0.4 | air, 0.4 | 2.38 |
| 6 | 55 | 2.45 / 0.82 | 1.88 / 0.00 | 2.74 / 1.23 | 2.26 / 4.15 | pinned, slide 0.20 | pinned, 0.20 | air | air | 2.38 |
| 7 | 54 | 2.42 / 0.81 | 1.83 / 0.00 | 2.71 / 1.21 | 2.24 / 4.13 | pinned, slide 0.18 | pinned | air | LANDS on toe at -0.95, 0.55 out: tilt 27, 0.95 behind | 2.38 |
| 8 | 53 | 2.43 / 0.81 | 1.83 / 0.01 | 2.73 / 1.20 | 2.23 / 4.16 | pinned | pinned | LANDS on toe at -0.55: slide 0.4, tilt 27, 0.95 behind | toe | 2.38 |
| 12 | 50 | 2.47 / 0.80 | 1.83 / 0.03 | 2.79 / 1.18 | 2.19 / 4.24 | re-gripped, slide 0.26 | pinned | toe | toe | 2.38 |
| 20 | 51 | 2.46 / 0.82 | 1.83 / 0.04 | 2.77 / 1.21 | 2.22 / 4.21 | pinned, slide 0.23 | pinned | toe | toe | 2.38 |
| 26 | 36 | 2.73 / 0.55 | 1.92 / -0.04 | | 1.76 / 4.66 | lifted, swinging up | lifted | toe; slide 0.2 | lifted (26) | 1.76 |
| 30 | 20 | 2.91 / 0.22 | 1.97 / -0.12 | | 1.19 / 4.97 | to the guard | to the guard | toe; slide 0 | LANDS on its stance spot | the left claw passing 2.4 at about 28 |
| 34 | 10 | 2.96 / -0.01 | 1.98 / -0.18 | | 0.79 / 5.07 | guard | guard | LANDS on its stance spot | stance spot | the guard's 3.84 |
| 40 | the stance at its sway's middle | | | | | guard | guard | stance | stance | the guard |

(The rise's rows are today's stance; on the wide A the hips and torso end about 0.5 lower and the feet about 0.6 to 0.8
further out.)

---

## 8. The catch and the carry: `BstTDrag`, `BstTHeave` (and, only if question 9 is yes, the caught fighter's half)

### 8.1 What the code does during a carry (facts 3.3-3.4, 4; `SpecialService` lines 1306-1345; `MovementController` 1468-1595)

A typical catch on the Beast's screen: at about frame 8 the Beast reaches 3 studs behind a fighter in its lane (the
client's `behind`, across under 3 studs, height difference under 6) and its pace is held to the fighter's: it stops dead
from about 120 studs/s and its shape clock stops (`heldBehind`, mid bite 1). About one network trip later the catch
arrives (`HitConfirmed`, strength 47, a hit-stop of 3.6 frames on whatever is the swing); then both bodies travel together:
the server keeps the fighter at `clamp(beastSpeed + catchUp, Low 30, Peak 148)` studs/s along the Beast's line, where
`catchUp` is 8 studs/s for each stud the gap is off 3.5 (so, by code, never under 30; play measured about 28 to 30 on the
Beast's screen), until the server's `setOff + 0.78 s` plus the time the Beast stood still (up to `CARRY_WAIT`), seen at
about frame 53 on a perfect connection and 59 at 100 ms. Then, if the fighter is alive and the cast was not cancelled,
the throw adds about 20 studs/s forward and 10 up (`Launch` 50 less its current speed, `Lift` 10). Then the shape clock
resumes where it stopped and the rest of the run plays, usually cut by the 1.41 s flight cap in the skid. The carry also
ends with no throw if the Beast is stunned or knocked (the cast's `live` check fails) or the fighter is no longer alive.

### 8.2 The catch moment: the ram (`BstTDrag` frames 0-12), cut in the frame before the Beast would touch the fighter

The catch is the moment the plan says must read best, and in the code it is a dead stop from about 120 studs/s followed by
a wait of one network trip or more. The earlier draft left the Beast frozen mid-stretch there; its revision swapped on the
frame `heldBehind` turned true with a 3-frame fade, which (4.8) put the head 1.2 to 1.5 studs and the reaching arm inside
the fighter on that frame and for three more. Here the Beast's own client **cuts** (no fade) from `BstT` to `BstTDrag`
frame 0 on the first step after which its pose would come within 0.05 of the fighter's face (the reach rule of 4.8; 12
item 3), which is the hold frame or one or two before it, and frames 0-12 are a ram that reads as slamming into a body
whether or not a carry follows, and whenever the carry starts to move the Beast.

**The problem this section solves (the third critique's).** The earlier draft keyed the ram's feet and claws as planted
from frames 2 and 3 and its first drive step at 7-12, all on wall time, as if the Beast stood still until frame 12. It does
not, reliably: the carry's server-driven travel starts whenever the catch's signal and the server's `setOff` let it,
measured at 3 to 9 frames after the hold (8.1), and the Beast's root is held to the fighter's pace from the hold on (a
fighter walking away drags the held Beast at its walking speed before any carry). A foot or claw planted at 2 under a root
that starts moving at 4 skates 0.5 a frame. So the ram is built from three rules, and every contact in it obeys them:
1. **Nothing is planted under a root that might move, unless the clip is being played by that root's movement.** Until
   the root's first moving step, the clip runs on wall time and its feet stay in the air; from that step on, it is played
   by the distance the root has moved, and every pin is keyed against that distance.
2. **The ram ends in a still pose that can wait any length of time** (the strain), so a late carry costs nothing.
3. **The strain's pose is the drive's first pose**, so the switch from waiting to driving is not a jump.

**The clock (12 items 3 and 4).** "The root's first moving step" is the first step after the cut on which the Beast's root
moves more than 0.05 studs along its facing (the carry's travel, or a held Beast pulled along by a moving fighter: either
way the floor is passing under it). Before it, `BstTDrag` plays on wall time: 0 to 6 the ram, then 6 to 12 the strain,
which wraps (`wait_start` 6, `wait_end` 12) for as long as the root has not moved. From the first moving step, the clip's
time is `12 + 2 x carryDist` frames, where `carryDist` is the root's flat movement along its facing counted from that step
(each step's displacement credited as in 2.2), wrapped through the loop (`loop_start` 44, `loop_end` 60: past 60 the time
is `44 + ((12 + 2 x carryDist - 44) mod 16)`). If the first moving step comes while the clip is in the strain at any
phase, it jumps to 12; since the strain is a still pose equal to 12 on every control, the jump moves nothing. If it comes
during the ram (frames 0 to 6, a carry starting 0 to 5 frames after the hold), the ram plays on to 6 on wall time and then
enters 12 directly, with `carryDist` counted from 6 (the studs moved during the ram are not credited; 6 equals 12, so
nothing jumps). The same two guards as 2.2: the time never goes backward and never advances more than 3 frames in one
rendered frame. Keyed this way, each clip frame of the drive is exactly 0.5 studs of the root's travel, whatever speed the
server carries at (30 studs/s is one clip frame a rendered frame; the catch-up's faster moments play faster), so a claw or
foot keyed to hold its spot against 0.5 a frame holds it in the game.

**The ram, frame by frame (body A; body B in 8.5).** It is keyed in Blender with the root still (`GAME_Travel_Ram` 0 to 12
is all zero, 8.3), because on wall time the root is still unless a carry starts during it, which frames 2 to 6 answer below.
- **0, the duck (the cut lands here).** The carry's own body place (8.4), the hips 0.2 further back than in the drive
  (still arriving), the shoulders hunched up and forward, the head tucked crown-first with its front at 2.40 ahead of the
  root, both claws swung out wide and cocked 0.2 to 0.4 above the floor at 70 to 80 degrees round (3.0 to 3.4 out), both
  feet in the air (soles 0.1 to 0.2 high, carried under and behind the hips). Every part is behind the face of any fighter
  held at 3.0; the claws and forearms are outside a centred fighter's shins (1.0 out) and below its hands (2 to 4 high). If
  the cut comes one or two steps before the hold, `BstTDrag` waits on frame 0 until the hold's step and only then plays
  on, so frame 1, the contact, always lands on the first held frame; meanwhile the duck rides the root's last 0.5 to 1.0
  stud in (the feet are in the air, so nothing skates): an anticipation of one or two frames, the head tucking for the
  blow. If the hold has not come one step after the predicted one, the release rule (12 item 4) takes it back to `BstT`.
- **1, the contact.** The head's front at the line (2.45 against an idle fighter), the hips coming 0.2 forward into the
  head (the compression from behind: the front of a body stops first, its back keeps coming). Feet still in the air.
- **2, the impact and the slam.** The chest compresses (the shoulders pushed back 0.2 toward the hips, the chest pitching
  up 8 degrees as the head meets resistance), the head snaps back 10 degrees against the chest and the neck "absorbs": the
  head's front comes back toward the envelope's line (8.3: about 0.3 to 0.6 behind 2.45, measured), ready for the hit's
  reactions, which arrive from frame 3 on. **Both claws slam down** (`land L-claw`, `land R-claw`) wide of the fighter, at
  **1.85 ahead of the root and 3.75 out from the middle** on each side: with the shoulder pivots 0.6 ahead and 2.0 high in
  the carry place, that is 1.25 ahead of and 2.75 out from each shoulder, 66 degrees round, a distance of 3.62, slide 0.17
  (exactly the drive's landing spot of 8.4, so the left claw's slam *is* the drive's first grip). Feet in the air, soles
  0.1 high, swinging down.
- **3 to 5, the recoil.** The compression rebounds: the shoulders come forward 0.1 (never past the envelope's line), the
  chest pitches back down 6 of its 8 degrees; the claws stay where they slammed. The feet come down slowly under the
  hips, soles 0.1, 0.08, 0.05 high: the hindquarters settling after the front stopped. This is a moving hold (the chest
  and head still moving 0.02 to 0.05 a frame), so the catch's hit-stop (3.6 frames at creep speed, which freezes whatever
  is the swing, here `BstTDrag`, wherever in 2 to 8 it lands, on wall time) freezes a pose that reads as the impact
  holding.
- **6, both feet land: the strain's pose.** Both toes land (`land`) under the hips, the hips 2.04 high and 0.9 behind the
  root (the carry place): the right toe 0.2 behind its leg's top (tilt 6), the left 0.3 behind (tilt 8), both 0.55 out
  (no leg leans out, 4.9). Head on the envelope's line, chest at the carry's 85, claws where they slammed.
- **6 to 12, the strain (a still hold).** Frames 6 to 12 are the same pose on every control (12 equals 6, the in-betweens
  equal too): the Beast set against the fighter's weight, hunched, claws dug in, heels up, waiting for the body in front to
  give. It is still on purpose. An earlier version of this revision pumped the heels and ground the claws in a 6-frame
  cycle; a 0.1 s cycle is a shiver, and your 2026-12-11 word is that holds are held still (memory "Animation: simple, not
  lively"). The strain reads by its pose (the hunch and the dug claws), the fighter's own reaction plays over it, and it
  never lasts long: a carry moves the Beast 3 to 9 frames after the hold, about 2 to 8 frames into the strain.

**When the carry starts, by case** (each previewed in Blender through the clock rule above, 8.3 and 14 step 8; `h` is the
number of frames from the hold, clip frame 1, to the root's first moving step):
- **h = 3 to 5 (during the ram's recoil):** the root moves under clip frames 4 to 6, played on wall time. The claws slammed
  on 2 are then in a **drag window 2 to 6**: keyed root-fixed, they slide forward with the root along the floor (0 to 0.03
  high, a deliberate gouge, told to `q_checks` skate as such), 0.5 a frame for at most 3 frames, which reads as claws
  ploughing as the Beast is dragged in, not as planted claws sliding; the feet are in the air and cannot skate. On 6 the
  clip enters 12 and from there every pin holds by distance.
- **h = 6 to 11 (the usual case):** the clip is in the strain; on the first moving step it jumps to 12 (no visible jump)
  and plays by distance: every contact holds.
- **h of 12 or more (a slow connection, or a held fighter who does not move):** the strain waits, still, wrapping. If the
  carry's signal has not arrived by the 12th wall-time frame of the clip, the Beast has slammed into a body that did not
  give: the client swaps to `BstTStop` at its frame 0 with a 5-frame fade (6.11: its feet leave the floor at once, so the
  fade lifts the planted toes rather than sliding them, and the claws lift and re-slam at the sides on 3), while the code
  still holds it there. If the signal arrives later, the client swaps from `BstTStop` back to `BstTDrag` at 12 with a
  4-frame fade (previewed: the late carry from `BstTStop` frames 2, 6 and 12), and the clock rule above takes over from the
  first moving step. If the signal has arrived but the root has not yet moved, the strain keeps waiting (the carry is
  coming).

**From 12, the contacts across the start of the drive** (all keyed against 0.5 a frame; 8.4 has the whole schedule):
- the **left claw**, slammed on 2, stays pinned 12 to 17 as the drive's first grip (slides 0.17, 0.07, 0.03, 0.03, 0.07,
  0.17, its round 66 to 114 degrees; 8.4), lifts on 17, tears free on 18 and lands again on 28;
- the **right claw**, slammed on 2, stays pinned 12 to 14 (slides 0.17, 0.07, 0.03), lifts on 15 (it is about to pass
  behind the shoulder) and swings forward high round the outside to land on 20 at the drive's spot;
- the **right foot**, landed on 6, stays planted on its toe 12 to 14 while the hips sink from 2.04 to 1.67 over it (its toe
  from 0.2 to 1.2 behind its leg's top: the first push), lifts on 15, and lands again on 30 (8.4's schedule);
- the **left foot**, landed on 6, is last planted on 12 and lifts on 13 (it would pass 0.8 behind its top by 13 with the
  hips still high), carried low, lands on its toe on 22.

**The hit-stop** shows only while the clip is on wall time (the ram, the strain, `BstTStop`): from the first moving step
the time comes from the distance, and the swing's speed (which is what the hit-stop sets) is ignored. That is right: once
the Beast is driving, a freeze of the body while the floor moves under it would be a skate.

**The cut itself.** From a stretch the pose pulls back up to 1.6 studs at the head in one frame, while the root moves
1.2 to 2.0 forward: in the world the head all but stops, which is the read wanted (the front of the body meeting
something). From a coil or the skid it pulls back 0.2 to 1.0 while the root moves 0.4 to 0.6, the head tucking. The feet,
whatever the run had planted, are in the air on frame 0 (a foot cannot stay planted through a cut whose root is still
moving). The cut breaks the hand-off rule of `q_checks` ("no end moves further across a fade than in the frames before
it") by design; it is listed as the one named exception, its per-part jumps are printed, and its preview is judged at real
speed. If it pops, the fallback of 4.8 (a 2-frame fade with the trigger a step earlier) is tried, and the report shows
both.

**If the hold lets go with no carry on** (the fighter steps out of the lane, a teammate passes, a dummy is pushed aside),
`heldBehind` turns false (`MovementController`, the lane loop), the shape clock resumes and the Beast surges at up to
120-148 studs/s at once: the client swaps whatever plays of `BstTClose`, `BstTDrag` or `BstTStop` back to `BstT` at the
shape's time with a 3-frame fade (12 item 4), so the stop never plays during a run (J5 finding 2). (This is told apart
from a carry's first moving step by the carry signal: a root that moves with no carry signal and `heldBehind` false is
the run resuming, not a drive.) Question 4 still offers the gameplay change (the run ends "blocked" after 0.25 s held
without a carry); the clip side does not depend on it.

**A point-blank press** (a fighter within 4.5 ahead at the press) never shows `BstT`'s load: `BstTClose` takes its place
from frame 0 and is cut to `BstTDrag` at 2 on the first flight step (4.8).

On **other screens** the Beast has no shape clock and no `heldBehind`, but the reach rule needs neither: it is a pure
function (`QClip.reachCut`, 12 item 3) of the Beast's root and facing (the body faces its travel every frame), the
combatants' roots and the clip's frame, so other clients run it on the replicated bodies and cut their `BstT` to the duck
the same way when the two come within reach. The carry signal then lets the ram play on into the drive (if it is not
already playing, it swaps to `BstTDrag` at 0 with a 3-frame fade, which also replaces a `BstTStop` that their
`remoteStop` may have put in while the held Beast stood still). The pair on those screens is 3.0 to 3.5 apart (8.3), so
their cut comes a frame or two later than the Beast's own; the other client's film in the Studio visit measures it. The
clock rule is the same there, on the drawn root: the strain waits until the drawn root first moves more than 0.05 along
its facing after the cut, and the drive is then played by the drawn root's movement (12 item 3(g)). The replicated root
arrives smoothed and a little late, so on those screens the drive starts a frame or two later and its pins hold as well as
the drawn root keeps a straight line; it is measured from the second client if two Studio slots are free, otherwise
reported as not measured (2.2, 9 case 12).

### 8.3 The pair relation the Beast's keys assume

The caught fighter's root is **3.0 studs ahead** of the Beast's root on the Beast's own screen (the client holds exactly
3 behind) and 3.0 to 3.5 plus jitter on other screens (the server's 3.5 with its catch-up). The Beast is keyed for **3.0**,
the smallest gap, so that the 3.5 case shows a small gap (up to about 0.5 between the Beast's head and the fighter's
belly) and never a part through the body. If you want the gap identical everywhere, that is a code change (the server's
`CarryGap` set to 3.0, or other clients drawing the caught fighter at 3.0 behind the Beast's line); I do not propose it
unless the film shows the 0.5 gap reading badly. In Blender, a stand-in fighter (a plain R6 rig) is locked to the Beast's
travel plus 3.0 ahead.

**The travel the keys are made against, and the travel they are previewed against.** `BstTDrag` is keyed against one
travel, `GAME_Travel_Carry`: the root still from 0 to 12 (the ram and the strain are played on wall time with the root
still), then **exactly 0.5 studs a clip frame** from 12 on (12 + 2 frames a stud is the clock rule of 8.2, so this is not
an assumption about the carry's speed: it is what a clip frame means once the drive is playing). The fighter stand-in is
locked 3.0 ahead of the root throughout. Because the game plays the drive by the distance carried, the real speed (the
code's floor of 30 studs/s, or faster while the catch-up closes a gap) changes only how fast the drive plays, never where
a pinned claw or foot is; the Studio measurement of the carry's speed is therefore read to check the drive's pace on
screen (at 30, one clip frame a rendered frame; the rake every 8 frames, 0.13 s), not to re-key anything.

The previews test what the clock rule does with an unknown start. `GAME_Travel_Ram` is a family of root curves for the
whole clip as the game would play it, one per carry start `h` (frames from the hold, clip frame 1, to the root's first
moving step): the root still until clip frame 1 + h, then 0.5 a frame. The q_preview tool plays `BstTDrag` through the
same clock as the game (a pure function shared with the game, `QClip.dragTime`, 12 item 3(b)) against each curve, so the
composed motion is what a player would see, and the `skate` and `switches` checks run on it. Four starts are checked: **h =
3** (the earliest the code allows: the root moves during the ram's recoil, the claws' drag window 2-6 used), **h = 6** (the
ram's last frame), **h = 9** (the strain, the usual case), **h = 12** (a full strain cycle, the wrap used), plus the Studio
measurement once it exists. Pass on each: every pinned contact's world speed 0.03 or less on every frame on which it is
pinned, the drag window's claws on the floor (0 to 0.03) and moving no faster than the root, no foot on or within 0.05 of
the floor while the root moves before 12.

**The stand-in plays what the default will really show (measured from the code, 2026-12-11).** By default the carry is
the Beast over the caught fighter's stock reactions, and those move the fighter's surface by tenths of a stud exactly where
the Beast's head is buried, so a stand-in standing in its idle would let the contact numbers lie. The catch's hit
(`HitConfirmed`, strength 47) runs `AnimController:HitLanded` (lines 1636-1712) on the fighter on every screen, the Beast's
included, about 3 to 9 frames after the hold:
- **the flinch it chooses** (lines 1688-1692): `HitFlinchBack` when the push goes toward where the fighter faces (caught
  from behind: a fighter running away from the Beast; its torso keyed 30 to 40 degrees, `AnimClips` line 389, 0.34 s),
  otherwise `HitFlinch` (caught from the front or the side; its torso keyed about 16 to 19 degrees, line 343, 0.28 s).
  `HitFlinchHeavy` does **not** play for the catch: the strength's share is 47 / 140 = 0.34, under `HeavyHitShare` 0.45
  (`GameConfig`), and the catch is no string hit. (If the catch's strength is ever raised to 63 or more, it would, and the
  envelope must be measured again.) In R6 the legs hang from the torso, so a flinch's torso keys swing the legs too;
- **`HitSkid`** (lines 877-887): while the fighter slides backward along its own facing at over 16 studs/s
  (`SkidMinSpeed`) within 1 s of the hit (`SkidHoldSeconds`) and on the floor, its heels-dug-in skid plays at full weight.
  A fighter caught from the front is carried backward at about 30, so `HitSkid` holds through nearly the whole carry; one
  caught from behind slides forward and never shows it;
- **the tilt spring** (lines 1668-1681, 585-596): a kick of 30 x (0.35 + 0.65 x 0.34) = 17.0 degrees of speed about the
  root joint (3 high), tipping the head away from the Beast; with `HitTiltStiffness` 280 and `HitTiltDamping` 14 it peaks
  at about **9.8 degrees 4 frames after the hit**, swings back to about -2.3 by frame 9 and settles by about 15. At its
  peak the fighter's body below the root comes toward the Beast: 0.08 at 2.5 high, 0.17 at 2.0, 0.34 at 1.0, 0.42 at 0.5
  (the shins);
- **the shake** (line 1659): 0.28 x (0.6 + 0.4 x 0.34) = **0.21 studs** for about 6.5 frames from the hit, in the
  shake's own directions (read from `shake()`, line 630, not assumed to spare the Beast's side).

So the stand-in in Blender plays exactly that, imported from `AnimClips` with the method's importer (the stock clips are
clips like any other): **three facings** (toward the Beast: `HitFlinch` then `HitSkid` under it; away: `HitFlinchBack`;
side-on: `HitFlinch`), each with the tilt spring baked as a root-joint rotation curve from the code's own equations (its
capped 1/30 s step included) and the shake as the code's offset curve, each started at **three hit arrivals** (3, 6 and 9
frames after the cut), nine variants in all, every one locked to the Beast's travel at the gap of 3.0. `LiveLegs`, which
re-plants the fighter's legs in the game, cannot be reproduced in Blender, so the legs are taken as the clips key them (the
worst case), and the in-game film is the judge for the shins.

**The contact line is that envelope's nearest face.** At every frame of `BstTDrag` and in each height band (the head's,
1.9 to 3.3 high for body A and 2.4 to 3.6 for body B; the forearms' and claws', 0 to 2 high), the line is the nearest the
fighter's surface comes in any of the nine variants, less 0.05. My expectation from the code's numbers alone (to be
replaced by the measure): at the head's height about 0.3 to 0.45 nearer than the idle 2.45 for the 20 frames after the hit
(the shake's 0.21, the spring's 0.08 to 0.17, the flinch's lean), and up to 0.6 nearer for `HitFlinchBack`; at the shins
0.4 to 0.6 nearer. The Beast's keys follow it: the head's front is at 2.45 only on the ram's contact frame (1, before any
hit can arrive), comes back with the compression to the envelope's line by frame 3 (the earliest arrival), stays on that
line through the drive's first pair, and eases forward to 2.45 only where every variant has settled (expected about frame
30 to 36). If the measured line comes nearer than 2.0 at the head's height, the head does not tuck further (its back edge
would enter the torso, the 0.15 limit): the whole carry body is set that much further behind its root for those frames
(hips and shoulders together, the claws re-planted), and the report shows the gap this leaves in the variants that come
less close. The pair check (15) runs every frame of every variant, with the cut and the fades into and out of `BstTDrag`
(the run's last frame before the cut, and the swaps to `BstTStop` and `BstTHeave`) included, and at across 0, 1.0 and
2.0. Acceptance item 7's "never into the other fighter" is judged against this envelope in Blender and against the real
reactions in the in-game film, never against an idle stand-in.

### 8.4 `BstTDrag`, body A (all fours): the drive (frames 12-44) and the loop (44-60)

**The picture:** a rugby forward's drive on all fours: head and shoulders buried in the fighter's middle, claws gripping
the floor wide outside the fighter's feet in turn, the hindquarters pumping.

**Where the body sits (solved 2026-12-11).** With the body as far forward as in the run, an all-fours Beast held 3.0 behind
a standing fighter would put its head 3.3 to 3.5 ahead of its root, inside the fighter. So in the carry the Beast's body is
set well **behind its root**: hips 0.9 behind the root, torso tip about 85, the shoulder pivots about 0.6 ahead of the root
and 2.0 high, the torso centre about 0.1 ahead; the head pitched forward against the chest so it goes in crown-first (its
up axis about 70 degrees forward of vertical, eyes down at the floor in front of the fighter), its front at **2.45 ahead of
the root** and its top about 3.15 high, against the fighter's belly at 2.5 (an upright fighter's front face at a gap of
3.0). That is the place against a fighter standing still; against the reacting fighter the head's front follows the
envelope's line of 8.3 (about 0.3 to 0.6 nearer in the 20 frames after the hit, then back to 2.45), within 0.05 of it and
never past it.

**The claws (each a real grip, 4.2; solved 2026-12-11 with the same method as the bites).** The shoulder pivot is 2.0
high and 0.6 ahead of the root at each landing. Each claw lands **1.25 ahead of and 2.75 out from its shoulder** (1.85 ahead
of the root, 3.75 out from the body's middle, about 3.0 outside the fighter's feet, which are about 0.75 out), 66 degrees
round, and is pinned for **6 frames** while the root moves 2.5 studs past it, the shoulder rising 2.0, 2.06, 2.12, 2.12,
2.06, 2.0 as it passes (the chest's 4-degree push on each landing and its return give it). The pinned frames, from the
landing:

| Pinned frame | Claw from the shoulder (ahead) | Shoulder high | Distance | Slide | Round |
|---|---|---|---|---|---|
| landing (12, 20, ...) | +1.25 | 2.00 | 3.62 | 0.17 | 66 |
| +1 | +0.75 | 2.06 | 3.52 | 0.07 | 75 |
| +2 | +0.25 | 2.12 | 3.48 | 0.03 | 85 |
| +3 | -0.25 | 2.12 | 3.48 | 0.03 | 95 |
| +4 | -0.75 | 2.06 | 3.52 | 0.07 | 105 |
| +5 (last pinned) | -1.25 | 2.00 | 3.62 | 0.17 | 114 |

So the grip has 0.14 to spare at each end: the carry is the easiest hold in the move. Then the claw tears free and swings
forward high round the outside (tip about 1.0 high at mid-swing) to land again 10 frames later. Left lands on 12 (it is the
claw slammed on 2, already there: 8.2), right on 20, left 28, right 36, left 44, right 52: a claw down every 8 frames, each
claw's cycle 16 frames (6 pinned, 10 swinging). The right claw, also slammed on 2, is the one exception: pinned only 12 to
14 and lifted on 15 (8.2), so the first right swing is 5 frames, a quicker snatch forward.

**Pair 2 (28, 36) and the loop** land wider, as the build calls for: 1.15 ahead of and 2.9 out from the shoulder (3.9 out
from the middle), the shoulder held about 1.95 high (the chest 4 degrees lower), 68 degrees round at landing; pinned the
same 6 frames with slides 0.23, 0.10, 0.05, 0.06, 0.15 and 0.30, 115 degrees round at the last (inside the 0.35 cap with
0.05 to spare: the tightest grip of the carry). The `q_checks` readout prints every value; the order of remedies if one
drifts out is 4.2's.

**The legs (solved, the knee rule kept).** A planted foot under a moving body can stay planted only while the hips sink
(4.2's logic, for legs): each driving foot lands on its toe about 0.2 behind its leg's top with the hips about 2.04 high,
stays planted **3 frames** (2 frames of travel, 1 stud), and leaves about 1.2 behind its top with the hips sunk to about
1.67: the hips pump down 0.37 through each push and back up in the frames after. Diagonal with the claws: the right foot
pushes 2 frames after the left claw lands (its first push is from the strain: planted since 6, pushing 12 to 14, lifting on
15; then landing on 30, last planted 32), the left foot 2 frames after the right claw (lands 22, last planted 24; then 38,
40); and so on, every foot landing on its toe about 0.2 behind its top. The left foot's own first frames: planted since 6,
last planted 12, lifted on 13 (8.2). Between pushes the feet are carried, toes skimming 0.05 to 0.2. The rear of the body
pumping every 8 frames is the drive. Every one of these is a distance-mode contact: 0.5 studs a clip frame, so the toe's
move from 0.2 to 1.2 behind its top over 2 frames is exactly what the root's 1.0 stud makes it.

**The head and chest.** The head stays buried (its front within 0.05 of the envelope's contact line on every frame, 8.3,
never past it); the chest pitches
4 degrees nose-down on each claw's landing (pushing into the fighter) and back; the head rocks 3 degrees with the
shoulders a frame late. The Beast's chest moves under 0.15 studs a beat: the fighter's body (its stock reactions, or its
half under question 9) moves more.

**It builds, it does not repeat.** The drive (12-44) is two different rake pairs. Pair 1 (left 12, right 20): the claws
land at 60 degrees, the hips pump 0.37, the head pressing. Pair 2 (left 28, right 36): **deeper**: the claws land wider (70
degrees), the chest 4 degrees lower, the hips pumping 0.45 (the hips also 0.05 lower so the leg geometry still holds), and
on each claw's landing the head, held 0.1 back from the line between shoves, butts forward the 0.1 up to it and comes back
(a shove that never passes the line). The loop (44-60, `loop_start`
44, `loop_end` 60) is the deep drive's state: one rake each side at pair 2's size, closing on itself (frame 60 equals frame
44 on every control, the pins included). A typical carry (from the hold at about 8 to the throw at about 53-59, so 45 to
51 frames) plays the ram, the whole drive and a few frames of the loop: it builds toward the throw and never shows the same
rake twice; only a long carry (a slow connection) loops.

### 8.5 `BstTDrag`, body B (low lunge)

**Where the body sits.** Hips about 1.0 behind the root and 1.75 high (pumping 1.63 to 1.9), torso tip about 60, the neck
about 0.75 ahead of the root and 2.75 high, the head pitched forward 50 degrees against the chest, its front at 2.45 ahead
and its top about 3.6: head and shoulders at the fighter's belly and lower chest. The shoulder pivot sits about 0.32
ahead of the root and 2.5 high.

**The ram and the strain (0-12), body B.** The same clock and the same three rules as 8.2. Frame 0 the duck (the lunge's
carry place, hips 0.2 further back, feet in the air), 1 the contact, 2 the impact: **the left claw slams** at 1.52 ahead of
the root and 3.5 out from the middle (1.2 ahead of and 2.5 out from its shoulder, 64 degrees round, slide 0.28), and **the
groove claw slams down behind** at its floor angle, 150 degrees round, where it drags for the whole carry (a drag contact,
never pinned, so a root moving during the ram costs it nothing). 3 to 5 the recoil, the feet coming down. 6 both feet
land on their toes: the right 0.8 behind its leg's top with the hips at 1.9 (tilt 23), the left under its tucked leg (top
slid 0.7 forward horizontally) 0.5 behind its top; both 0.55 out. 6 to 12 the strain, a still hold equal to 12. A carry
starting during the ram (h = 3 to 5) drags the left claw in a window 2 to 6 as body A's.

**Claws.** The right (groove) claw keeps dragging behind at its floor angle, about 150 degrees round, the whole carry (the
groove), and acts on every rake as it does on every bite (7.1), a frame after the body: on each left-claw landing (12, 20,
28, ...) the right shoulder drops 0.06 with the hips' pump and the claw digs (blades 5 degrees further hook-down); on the
frame after each pump (13, 21, ...) the arm is jolted 4 degrees round toward the body's line (150 to 146) with a slide of
0.08 out of the shoulder, easing back over 3 frames; on each left claw's tear-free frame (17, 25, ...) the groove claw
hitches for one frame (swung back to 155, then freed and snapping to 148, home by the next landing). In pair 2 (28, 36)
and the loop the jolt is 6 degrees and the dig 7, so the groove arm builds with the rest of the body; frame 60 equals 44 on
these controls too. The left claw rakes twice every 16 frames: it lands on 12 (the claw slammed on 2), 20, 28, 36, 44,
52, **1.2 ahead of and 2.5 out from its shoulder** (1.52 ahead of the root, 3.5 out from the middle), 64 degrees round, and
is pinned **5 frames** (2 studs of travel) with the shoulder held 2.5 high: slides 0.28, 0.15, 0.09, 0.10 and 0.17, round
64, 74, 85, 97 and 108 (solved as 8.4's; the low lunge's shoulder is higher, so its window is a frame shorter than body
A's). Then it is torn free and swung back to the front in 3 frames (the same fast arm as the run, about 35 degrees a
frame). Pair 2 (28, 36) lands wider (2.65 out from the shoulder, 70 degrees round) with the chest 4 lower (the shoulder
about 2.42 high), the same 5 pinned frames, slides 0.33, 0.21, 0.14, 0.15 and 0.23.

**Legs.** The right (rear) leg drives on every rake: it lands on its toe on the rake frame minus 1 (19, 27, ...) about
0.8 behind its top with the hips at 1.9, and its last planted frame is the rake frame (20, 28, ...), about 1.3 behind
with the hips sunk to 1.63 (it pumps 0.27 per rake). The first push is from the strain: planted since 6 at 0.8 behind, it
pushes over 12 to 13 (last planted 13, lifted 14), a frame later than the rest because frame 12 is the strain's pose with
the root not yet moved. After each push the right leg swings forward under the right hip, top leading, foot behind,
sole skimming 0.2, through the 6 frames to the next landing. The left (front) leg: its top's horizontal slide pumps from
0.7 to 1.0 with each rake (the thigh driving under the belly), its foot carried 0.1 to 0.3 high, touching on its toe for
one frame on 16, 32 and 48 (and 56 in the loop), never ahead of its top; its first frames: planted since 6, last planted
on 12, lifted on 13.

**Head and chest.** The head buried at the envelope's contact line (8.3; within 0.05, never past it), rocking 3 degrees
with each rake a frame late, eyes down 30. The chest pitches 4 degrees on each rake's landing and back; in pair 2 the head,
held 0.1 back between rakes, shoves the 0.1 forward up to the line on each rake.

**The loop closes** as in 8.4 (44-60, every control, the pins and the groove claw's angle included).

### 8.6 The caught fighter's half (a proposal: only if question 9 is yes)

**Default until you answer:** the caught fighter plays what the game gives it today: the catch's flinch and hit-stop
shake, the tilt spring and (caught from the front) `HitSkid`, then the server's knockback carrying it, then the throw's hit
and AirTumble. Nothing is keyed for it. The Beast's keys (8.4, 8.5) are judged against the stand-in playing exactly those
reactions (8.3).

**What keying it would give.** The carry would read as a drag of a person, not a Beast shoving a body that slides: the
fighter folded over the Beast's head and shoulders, its feet scrabbling, jolting on every rake, then tossed. The references
put much of a carry's read on the victim (Garou 4.3, JJS 4.2, Shadow2-1 4.10: the victim reacts within 2 frames and is
the part the camera sees best).

**What it would cost** (set against the gain, for your decision):
- another player's character is taken over by a cutscene for about 0.8 s (`SetCutscene` + `SyncClip`, the route
  `UltimateController` uses for `line.targetClips`): during it the flag hides its flinches and turns off its tilt spring
  and AirTumble, and keeps it updating when far;
- a new remote and new code on every client, and the order of messages matters: the cutscene flag and clip must be set
  before the catch's `HitLanded` runs on the victim's client, or `HitFlinch` (Action4) plays over it for the first frames.
  The catch's hit would have to carry the carry (`SpecialService` passing `carry = true` in the strike's options and
  `CombatService` including it in `HitConfirmed`, so the victim's `AnimController` sets the cutscene in the same call,
  before the flinch choice), because the server only knows it is carrying after the strike result;
- `HitLanded`'s shake still runs during a cutscene (line 1659, it is not gated); only the tilt spring (line 1678) and the
  flinch (line 1702) are. So the catch's first 4 frames would be keyed to sit with the shake, not against it;
- a third fighter hitting the victim during the carry would get no flinch from it (the flag hides it), only the shake;
- `SyncClip` holds its track at speed 0, clamps at the clip's end and never loops (lines 1489-1493), and fades in over a
  fixed 3 frames (`FAST_FADE` 0.05, line 228): the caller must set its time every frame, wrapping the loop itself, and a
  section change inside one clip would be a time jump with no fade. So the toss would be its own clip (`BstTTossed`),
  switched with `SyncClip`'s 3-frame fade;
- bots: the catch test uses a bot that takes knockback; a bot's facing is set on the server by its own AlignOrientation
  (`HT_Facing`, following its heading; `DummyService` lines 410-421, 326), and a bot plays a server `Fall` track while
  knocked (line 80). A client-side turn cannot turn a bot, so any facing rule (question 3) needs a server turn for bots in
  `DummyService` too.

**If you say yes, the numbers are solved** (2026-12-11, 2D side view, the Beast as in 8.4, gap 3.0): an upright fighter
cannot fold over an all-fours Beast's back (its hips stay 1.98 high, the Beast's back is about 2.2, its head top 3.15),
and folded 60 degrees from hips shoved back 0.4 its chest would pass through the Beast's head. So the fighter **folds onto
the Beast's head and shoulders**: hips shoved 0.3 away from the Beast (in its own space), the whole body lifted 0.2
(a keyed offset of its torso from its root: its feet then hang 0.2 off the floor, toes scraping on the deeper pumps),
the chest folded 35 degrees over the Beast's head. That clears the Beast at a gap of 3.0 with contact 0 to 0.05, and leaves
a gap of about 0.3 at 3.5. For body B (head 0.45 higher): the same fold, lift 0. The `bodycheck.py` limit for the pair:
no part of either body inside the other by more than 0.05 at gap 3.0, checked on every frame of the ram, the drive and the
loop. Its clips would be `BstTCaught` (catch 0-12 against the ram, drive 12-44, loop 44-60, phase-locked to `BstTDrag`:
on every rake's landing its hips jolt 0.25 further away, its chest folds 7 degrees deeper a frame later and sways back over
4 frames, its head 2 frames after the chest, its arms flopping 2 to 3 frames after that, its feet scraping) and
`BstTTossed` (8 frames: the torso whipping from folded to arched back to about 30 back by 3, arms flung up and wide, legs
swinging toward the Beast, easing over 4-8 toward AirTumble's opening pose, leaning back 19 to 32 degrees with one leg
lifted forward, so that AirTumble takes over without a pop when the flag clears at its end). Keyed in the same Blender
file on a second rig built with `q_rig.build("Victim")`.

### 8.7 The throw: `BstTHeave`, and the way back into `BstT`

On the throw's signal (the carry signal's "off" with the reason `thrown`) the client swaps `BstTDrag` for `BstTHeave`,
fading over 3 frames from wherever the drive or the loop is. Its frame 0 is the drive's average pose, so every phase
blends into it (the Beast's carry body is steady, its rakes small against its whole shape).
- **0-3, the strain (a moving hold).** Both claws swing in and hook forward under the fighter's legs (tips 0.2 high in
  front), the hips sink 0.2, the chest compresses 4 degrees: the Beast gathering under the weight. The throw's own
  `HitConfirmed` arrives with the same signal and freezes whatever is the swing for 3.1 frames at creep speed: on the
  Beast's screen it lands on these first frames of `BstTHeave` (or, if it arrives a frame before the swap, on `BstTDrag`,
  which is then faded out anyway). Either way the strain is a moving hold, so a freeze on it reads as the effort holding
  and no freeze reads the same.
- **4-6, the heave.** The pushing foot drives (body A: the **left** foot, planted on its toe 0-5, last planted 5; the right
  lifting at 3 and kicking back; body B: the **right**, rear, foot, planted 0-5), both claws scoop up and forward (tips
  rising to about 2.5 high in front), the chest snaps up (A: 85 to 60; B: 60 to 40), the head butts up and forward (a bull
  tossing).
- **7 (EXTREME).** Fully stretched up and forward, the claws high in front, the fighter leaving.
- **8-12.** Dropping back down into the pose `BstT` resumes from. At 10 the client swaps back to `BstT` at the shape's time
  (Startup plus the shape's own time, which stopped at the hold), with a 4-frame fade.

**Where `BstT` resumes.** Today's code resumes the shape where it stopped (for a bite-1 catch, about clip frame 8: the
body stretching out of bite 1 at about 120 studs/s, easing). So `BstTHeave`'s 8-12 drop toward bite 1's stretch pose
(frame 9), the common case; the resume previews (section 15) check catches at 8, 16, 24 and 32. Question 5 proposes that
after a throw the shape resumes at the start of the next bite instead, so the Beast visibly pounces on (a fresh claw and
foot on the floor on the first frame of the surge); if you say yes, `BstTHeave`'s end is keyed to that bite's coil (12, 20
or the brace), which is the same family of pose.

### 8.8 The catch at other moments, and every way a carry can end

- **Bite 2 or 3:** the same ram, drive and heave; `BstT` was at about 16 or 24 and resumes there (or at 21 or the brace,
  question 5).
- **During the skid:** `BstT` is in the fight (29-38), its head 2.5 to 2.9 ahead and its claws 3.2 to 3.7; the cut into
  the duck comes one or two frames before the hold (the steps are only 0.2 to 0.5 there, 4.8), from a braced pose (a
  smaller pull-back than from a bite, checked in the previews); after the heave `BstT` resumes in the skid. If the 1.41 s cap then ends the run
  before `arrive` (an "arrived" end at a clip frame under 40), `BstT` is swapped for `BstTStop` (12 item 2), so the Beast
  never slides on a skid pose while it stands still.
- **From the side (3 to 5 studs across):** the client does not hold behind (its lane is 3 across), so there is no ram and
  no drive; the Beast keeps biting with the fighter carried alongside. The server sends the carry signal with an
  `alongside` flag in this case and no client plays `BstTDrag` for it (on every screen alike). Question 6 proposes the
  server pulls the caught fighter onto the Beast's line; until then this case shows the bites and the report says it is
  weak.
- **The carry ends with no throw.** The Beast stunned or knocked (the cast cancelled), or the fighter no longer alive, or
  the round ending: the server sends the carry "off" with that reason (`cancelled`, `lost`, `ended`; section 12 item 5). A
  stunned or knocked Beast: the reaction clips take the body (the swing is cancelled as any swing is; nothing to key). The
  fighter lost or the round over: the client swaps `BstTDrag` back to `BstT` at the shape's time (the run resumes, as after
  a throw, without the heave). If question 9 is yes, every "off" also clears the fighter's cutscene flag at once and hands
  it to AirTumble or its stock state, whatever the reason.
- **The carry over the ring's edge.** The move exists to drag fighters to the edge, and the run is clipped by walls, not
  edges (facts 2.3), so a carry can cross the edge. The server keeps pushing the fighter along the Beast's line while it
  falls (its push is flat), until the throw. The Beast's client stops holding behind it once it is 6 studs lower, and its
  shape resumes: the Beast surges on and may run off the edge itself (its run is flat in the air; case 4 of section 9). For
  the clips: the server sends the carry "off" with the reason `dropped` when the fighter falls 6 studs below the Beast (a
  new check in its loop; it keeps pushing as today), every client swaps `BstTDrag` back to `BstT` (other screens would
  otherwise show the Beast dragging nothing), and if question 9 is yes the fighter's flag clears and AirTumble takes the
  falling body at once. Whether the Beast should follow its victim off the edge is a gameplay question (question 12).
- **The fighter hit by a third fighter during the carry.** By default it flinches as any fighter does (nothing changes).
  If question 9 is yes, only its shake shows (the cutscene flag hides the flinch), which is one of that option's costs.

---

## 9. Every case the code allows, and what shows in each

1. **A standing press, nothing in the way (the main case).** `BstT` 0-78 at real speed: the drop, three bites, the fight,
   the buck at 40, the crouch, the rise, the stance (or the Sprint from about 41 if the keys are held).
2. **Pressed from a run.** The root keeps its ground speed (22 to 50 studs/s) through the 6-frame startup, so the load's
   planted feet and the planted claw would skate 2 to 5 studs. The clip fades in from the Sprint, which hides frames 0-2.
   Question 7 offers a small code change (the Beast digs in during the startup: its ground speed eased to 0 over the 6
   frames); until you answer, the plan keys the standing press and the running press is filmed and reported as a known
   flaw.
3. **Keys held sideways or back.** The run's direction is the keys at set-off, and the body swings to face it at frame 6.
   The facing is an AlignOrientation (`HT_Facing`, `MovementController` lines 294-304) with unlimited torque and angular
   speed and `FacingResponsiveness` 60 (`GameConfig` line 26): nothing caps the turn, so a 90-degree aim swings the whole
   body round in a few frames (about 3 to 5; the exact frames are filmed in the visit, not designed around). The load was
   done facing the old way with the left claw planted; the turn carries the planted claw round with the body. If the film
   shows the claw sweeping through the body, the fix is code (aim the body at the press, a gameplay change I would ask
   you about), never the clip.
4. **In the air (pressed from a jump or off an edge).** A flat run that sinks about 1.1 studs, no landing. The claws rake
   air at their keyed angles about 0.5 to 1.5 above the floor (a pinned claw in the air holds a spot in the air, which the
   film will show as claws clutching at nothing). You agreed one clip (Q3); it is filmed from a jump at real speed and you
   judge whether it needs an air clip. If the run carries it onto the floor, the keyed bites carry on. **The agreed feel
   plan does not match the code here:** `ringout_q_feel_plan_v1.md` line 107 says "From the air it is one lunge forward and
   down that lands into the strides"; the code runs flat with no landing. The clip follows the code; question 10 asks
   whether the code should be changed to the agreed design.
5. **Cut short by a wall ("blocked"), or "short" at the cast, or ending near a wall.** `BstTStop` swapped in from any
   frame of 6-39, and for a `nearWall` run at any frame, by the reach rule one or more frames before the end with a 1-frame
   fade (4.8): the Beast slams onto its claws out at the sides, bucks upward, crouches, rises, nothing ever more than 2.4
   ahead of its root, which stops 2.5 to 3.0 from the wall. Previewed in Blender at cut frames 9, 12, 16, 20, 24, 28, 32
   and 36 with a wall plane at 2.5 and at 3.0 beyond each cut's stopping point, before any game code exists, and filmed
   against a real wall in the Studio visit (does a head or torso ever touch it; does the Beast get shoved back).
6. **The flight cap (1.41 s) during a carry's skid.** An "arrived" end before `BstT`'s `arrive` frame: swapped to
   `BstTStop` (12 item 2), as 5.
7. **Hit during the run ("stunned", "knocked").** The swing stops; the reaction clips take the body. Nothing to key.
8. **Held behind a fighter who was not caught** (a blocked catch, a teammate, a still dummy). The cut into the duck and the
   ram play (8.2), the strain waits, and at the 12th wall-time frame with no carry signal `BstTStop` (its side brace fits
   against the body: nothing past 2.4 until its arms go home, 4.8): the Beast slammed into a block. If the hold then lets go with no carry on (the body moves out of the lane), the
   Beast surges on at once and `BstTStop` (or the ram, if it is still in 0-12) is swapped back to `BstT` at the shape's time
   with a 3-frame fade (12 item 4), never left playing during the run. Question 4 offers the gameplay change.
8b. **Pressed point-blank** (a fighter in the lane within 4.5 ahead at the press). `BstTClose` replaces `BstT` from frame 0
   (4.8): the Beast sits back and slams its claws wide instead of reaching forward, and is cut to `BstTDrag` at 2 on the
   first flight step, when it is held at once; if the fighter has left the lane by then, `BstTClose` swaps to `BstT` at the
   shape's time (3 frames). Previewed with the stand-in at 3.0, 3.5, 4.0 and 4.5 ahead at the press, and at 1.0 and 2.0
   across. A fighter under 3.0 ahead already overlaps the Beast's guard in the idle: reported, not keyed for.
9. **A catch** (section 8): the ram, the drive, the heave, the resume.
10. **After the throw, catching up with the thrown fighter.** Read from the code, not measured: a resumed bite at 120 can
    reach the fighter flying at 50 and be held behind it again, in stutters; each new hold would play a new ram (with no
    carry signal: then `BstTStop`). Question 4's second half proposes the hold apply only to the carried fighter and only
    during the carry.
11. **Running off after the stop** (the normal case: keys held). FREE_AFTER fades `BstT` into the Sprint over 12 frames
    from about frame 41-42; the buck and crouch under the fade read as a run start (4.5); previewed at 41, 42, 43 and 45
    against three Sprint phases. **Letting go:** the crouch, the rise and the settle play out to the stance. **Walking off
    slowly** (under 18 studs/s): FREE_AFTER does not fire, so the clip plays on while the root walks; the crouch's planted
    claws and feet would skate. Until the code fades a KitT clip when the root moves at all after `free` (section 12 item 3
    asks for a walk threshold of 6 studs/s for `BstT` and `BstTStop`), this case is filmed and reported.
12. **Other players' screens.** They have no shape clock and no flight, so they play `BstT` by the **drawn root's
    distance** (2.2, 12 item 3(g)): from `SpecialStarted` on wall time through the load, then, from the first frame the
    replicated root has moved more than 0.05 from where it pressed, at `6 + 60 x QShape.timeAt(shape, drawnDist)`, with
    `drawnDist` the drawn root's flat movement along its facing. Because the pose follows the root as drawn on that screen,
    the bites' pins hold there as well as the drawn root keeps a straight line; the replication's smoothing changes the
    speed, which the distance rule absorbs, and its sideways or up-and-down wobble is what remains. The expected slip is
    under 0.3, measured only if a second client can be run (14 step 10), otherwise reported as not measured. On a catch they
    cut to `BstTDrag`'s duck by the same reach rule (8.2), wait in the strain until the drawn root first moves, and play
    the drive by the drawn root's distance; the heave and the resume follow the signals. **The fallback, if the other-screen
    sync is not built:** `BstT` on wall time from `SpecialStarted`, which slips 1.8 to 2.2 studs a frame on the bites'
    pinned frames and lets the drive's pins skate at the carry's speed; acceptable only as a fallback (2.2: along the
    victim's line of sight, small for a bystander), and the report says which one shipped. A wall stop shows on their screens through the Jet Dash's remote
    rule (`QClip.remoteStop`), with `BstT`'s own threshold: a swap to `BstTStop` when that fighter's replicated flat speed
    falls under 6 studs/s before `arrive` (the Jet Dash uses 18; the Claw Drag's skid passes 18 at 35.9 on every run, so 18
    would cut every normal run short on their screens). A held Beast stands still while it waits for its carry, so on
    other screens `remoteStop` puts in `BstTStop`; the carry signal then swaps it to `BstTDrag` at 0 (3 frames), and if
    the replicated Beast moves on at over 18 studs/s with no carry (a hold that let go), their `BstTStop` swaps back to
    `BstT` at the wall-time frame the run would be at (4 frames). **On the Beast's own screen `remoteStop` never runs while
    `QFlightState().inFlight`** (12 item 4): there the run's exact ends come from `QRunEnded`, and the speed-0 wait before
    the server's carry would otherwise swap `BstT` (or the duck) to `BstTStop` ahead of the ram (the Jet Dash plan notes the
    same race for its own clip, its code item 4).
13. **Bots.** The catch test needs a bot that takes knockback (a stationary dummy is not carried, case 8). Fill bots wear
    Boxer gloves; that changes nothing here. The bot's own clips are the server's stock tracks (`Fall` while knocked,
    Core priority); with the default carry nothing else plays on it.
14. **Far away.** The Beast is culled like any far fighter. (With question 9's option, a carried fighter would keep
    updating past FAR culling because of its cutscene flag.)

---

## 10. How it reads from the game camera, and from others' cameras

From the player's own camera (behind, 12.1 back and 4.7 up, looking 15 down; the view widens up to 3.92 degrees for the
first 4.6 frames of each bite): the outline collapses to half height on frames 0-5, so the arena opens up above the Beast;
each bite plants a claw out to the side at floor level that the body leaves behind, and flings a leg up over the back, so
the outline spikes sideways and upward on frames 4-10, 13-17 and 21-25, in step with the camera's three bumps (memory: the
beats line up with the camera); the skid is a low mass with a claw at each side, jerking twice, one foot scrabbling toward
the camera; the buck is a jolt up and forward. In the carry, the Beast's hindquarters pump toward the camera and its claws
grip out wide on both sides of the fighter. What I check from this camera (the method's `motion_checks.py`, adapted): on
each bite's pinned frames the planted claw is at least half visible (it is out beside the body's outline by design); in the
skid, both claws are visible beside the body on at least 8 of the 11 frames.

From the side (an opponent's view across the ring) the long low stretch and the coil between bites are the read; from the
front (the victim's view) the Beast's head comes at them low with both claws wide. Each of these three is a view in every
film and sheet.

---

## 11. What must be preserved

- **The move:** three bites on frames 6.0, 13.8, 21.6, the skid from 29.4, the catch, the carry, the throw, every
  `CombatConfig` number. If a reference ever argues for other spacing, that is a config change you decide, never the clip
  alone.
- **The claws:** the knuckle edge on the arm's -Z face (on top in raised poses), the blades' hook toward the palm, the
  claws worn exactly as `KitWeapons` and `WeaponController` mount them; in every raised pose (the lunge's cock, the guard)
  the knuckle edge is up, on the floor it leads.
- **The stance** (`BstStance`) as the first and last frames, within 0.5 degrees and 0.01 studs.
- **The Beast's character:** a Lethwei fighter with claws (memory "One martial art per kit", "Beast is claws"); the
  off hand is never thrown back as a counterweight (session review point 7) and is never idle (whole body).
- **Pitch, not twist:** the Maul keeps the twisting claws.

---

## 12. What it needs from the project (checked against the code on 2026-12-11)

Each item: whether it exists, what changes, and Studio or not. None of the code is made by this plan; each is no-Studio
work with its spec and the four project checks (rojo build, `lune run test` with the count not going down, selene,
stylua). Items 2 to 4 reuse the Jet Dash's code list (`jet_dash_plan.md`, after 6.16) and the Wingbeat's wrap
(`wingbeat_plan.md` section 9 item 4); where the Claw Drag needs more, it says exactly what.

1. **The method's tooling.** Exists, untracked, from another session (2026-12-11, 13:50-14:15, written for the Moonburst
   fifth version): `animations/hand/q_rig.py` (`build(name, collection, knee_up=0.8, knee_forward=1.3, arm_slide=(-1, 1),
   arm_side=0.95, arm_in=0.9)`; foot pins; hand trackers at the arm's end; the arm slide box), `q_rig_proofs.py` and
   `q_edit.py` (the edit vocabulary: `move`, `turn`, `aim`, `value`, `key`, `copy`, `seat`, `lift`, `land`, `delete`).
   Missing: `lune/q_track.luau`, `q_import.py`, `q_bake.py`, `q_checks.py`, `q_film.py`. The Claw Drag build calls
   `q_rig.build("Beast", knee_up=0.6)` (the leg tops may ride up to 0.6 into the torso, used only on the stance-bound
   frames to match the wide-A stance's sink; keyed 0 on every other frame, 4.6 and 4.9) and needs added, **in coordination with the session
   that owns these files** (no edit to them without it):
   - **claw pins** (4.3): `PIN-Claw.L/.R`, the `plant` property on each arm, `MCH-ArmAim.*`, the slide that takes up the
     distance (0 to 0.4 out), the claw socket error, and `lift`/`land` for claws in `q_edit.py`; their proofs in
     `q_rig_proofs.py`, before any claw is keyed;
   - **the claws on the rig** from `beast_claws.glb` at the game's mounting, with the `TRK-ClawTip` trackers;
   - **a horizontal knee for body B** (4.6): an option `knee_axis="heading"` in which `Knee.*` follows `Body`'s place and
     heading but not its tip, sliding along the horizontal forward only (0 to 1.3); only needed if body B is in the pick
     film, so it is built before Stage 1;
   - **the stand-in fighter** (8.3): a second rig, `q_rig.build("Standin")`, locked to the Beast's travel plus 3.0 ahead
     (and at 1.0 and 2.0 across for the side runs), in three facings, playing the stock reactions the default carry shows
     (`HitFlinch`, `HitFlinchBack`, `HitSkid` imported from `AnimClips` by `q_import.py`; the tilt spring as a root-joint
     rotation curve and the shake as an offset curve, both written by a short function that runs the code's own equations
     from `AnimController` lines 585-596, 630 and 1659-1681 with `GameConfig`'s numbers, not typed by hand), each started
     at hit arrivals of 3, 6 and 9 frames after the cut: nine variants as NLA strips the films and checks switch between;
     its proof: the baked spring's peak reads 9.8 degrees at frame 4 and the shake 0.21, within 0.05 of each. Only if
     question 9 is yes, the keyed `Victim` rig in its place;
   - **the stance import (4.9):** `q_import.py` brings in the game's current `BstStance` (re-posed, once it is) as the
     source of frames 0 and 74-78 of `BstT` (and the stance-bound ends of the others), read at the middle of its sway;
     the stance's `knee_up` value and both feet's spots are read from it by the readout, never typed from this plan;
   - **in `q_track.luau`:** the Claw Drag's travel (`GAME_Travel`: 0 to frame 6, then `QShape.pace`, arriving at 40.3 and
     stopping dead), `GAME_Travel_Carry` (still 0 to 12, then exactly 0.5 studs a clip frame: what a clip frame of the
     drive means under the clock rule of 8.2, not a guess at the carry's speed), `GAME_Travel_Ram_h3`, `_h6`, `_h9`,
     `_h12` (still until clip frame 1 + h, then 0.5 a frame, played through `QClip.dragTime` so the preview shows what the
     game would show for that carry start; 8.3), and later `_hMeasured` from the Studio log,
     `GAME_Travel_Wall` (cut at 9, 12, 16, 20, 24, 28, 32, 36, stopping dead), `GAME_Travel_Run` (the startup at a
     running speed, measured in Studio), and `GAME_Travel_Air` (the flat run 1.1 studs falling);
   - **timeline markers:** `go` 6, `bite2` 13.8, `bite3` 21.6, `hard1/2/3` 8.6, 16.4, 24.2, `skid` 29.4, `under18` 35.9,
     `arrive` 40.3, `shapeEnd` 45.6, `endlag` 58.8; **pose markers:** `strike` 6, `free` 38, `arrive` 40 on `BstT`; `free`
     6 on `BstTStop`; `strike` 6 on `BstTClose`; `wait_start` 6, `wait_end` 12, `loop_start` 44, `loop_end` 60 on
     `BstTDrag`;
   - **in `q_checks.py`:** the skid and groove windows as deliberate drags (4.4), and `BstTDrag`'s drag window 2-6 used
     only in the `_h3` preview (8.2); the claw-tip floor and world-speed checks, the claw slide and socket error (printed
     per pinned frame, the numbers of 4.2, 8.4 and 8.5 being the expected values, each within 0.05); the loop closure
     check, the strain's stillness (frames 6 to 12 of `BstTDrag` identical on every control within 0.005, and 12 equal to
     6), and the two `held` windows (section 15); the **skate cases of the ram**: `skate` and `switches` run on each
     `GAME_Travel_Ram` preview (h = 3, 6, 9, 12), pass as in 8.3; and the
     checks the existing tools cannot run, each written by the Claw Drag build session in coordination with the session
     that owns the q_ tools (this item's first line), each with a proof case added to `q_rig_proofs.py` that must pass
     before it is trusted (a check that finds nothing is a failure, the J5 lesson):
     - `knee` (4.6): the foot's lead along the **body's heading** on every frame where the sole is within 0.35 of the
       floor, pass 0.12, exempt frames given in writing (`--exempt clip:frames`) and printed with their values. It
       replaces `knees.py` for this move because `knees.py` skips every leg whose torso is tipped past about 41 degrees
       (line 27), takes no frame list, and reports one worst value per clip. Proofs: the stance's left leg reads 0.48
       (plus or minus 0.02); a body tipped 88 with a foot posed 0.3 ahead of its leg's top reads 0.30 (where `knees.py`
       returns nothing); an exempt frame is printed and not counted; a clip with no near-floor frames fails. On the
       wide-A stance it runs with no exemptions (4.6);
     - `splay` (4.9, the moves' "legs never lean out to the sides"): on every frame where a sole is within 0.35 of the
       floor, the leg's lean across the heading (the sole centre's distance out from the leg's top, as an angle on the
       2.0 leg), pass 8 degrees; the stance-spot frames given in writing per foot (on the wide A: `BstT` left 0-1 and
       70-78, right 0-2 and 66-78; `BstTStop` right 30-40, left 34-40; `BstTClose` left 0-1, right 0-3) and printed with
       their values. Proofs: a foot posed 0.7 out under a leg whose top is 0.5 out reads about 6 degrees; the wide-A
       stance's rear leg reads about 24 and is reported, not counted, on an exempt frame; a clip with no near-floor frame
       fails;
     - `legtorso` (4.6, J5 finding 6): each leg's grid points below its top 0.25 inside the torso's box, pass 0.05
       (0.1 for body B's tucked left leg), and on the stance-bound frames the keyed `knee_up` plus 0.05, printed per
       frame. Proof: a leg top slid 0.3 up into the torso (the `knee_up` crouch) reads 0.3 (plus or minus 0.03) and passes
       only on a frame keyed with `knee_up` 0.3; the rig at rest reads 0;
     - `headtorso` (section 6, the eye line): the head mesh's box (1.25) against the torso, pass 0.15. Proof: the head
       pitched 85 against a level torso reads its back edge's depth (about 0.4); pitched 63 (eyes 25 below level) reads
       0.15 or less;
     - `claws` (4.3): the claw meshes' vertices (from `beast_claws.glb`, mounted as the game mounts them) against every
       part of the same body but their own arm, pass 0.1, and against the floor (never below -0.01). Proof: a claw tip
       posed 0.2 into its own thigh reads 0.2; the stance reads 0;
     - `pair` (8.3, 4.8): every part of the Beast, its claws included, against every part of the stand-in, pass 0.05, on
       every frame of every stand-in variant, every across offset, and every fade and cut into and out of `BstTDrag`
       (the run's last frames before the cut, the duck, the swaps to `BstTStop` and `BstTHeave`), and on `BstTClose` at
       the four press distances (3.0, 3.5, 4.0, 4.5). `bodycheck.py` reads one rig and cannot do this. Proof: the stand-in
       moved 0.1 into the Beast's head reads 0.1; apart, it reads below 0;
     - `reach` (4.8): writes `reachBody` and `reachWall` for every frame of `BstT` and `BstTClose` (the furthest any part,
       claws included, reaches ahead of the root inside a centred fighter's footprint, and at all), the arrays the bake
       hands to `blender_moves.py`; and fails any `BstTStop` frame past 2.4, any `BstTClose`, `BstTDrag` or `BstTHeave`
       frame past 2.45, with the one named exception of 4.8: the claws and arms on the frames after the arms leave for the
       guard (`BstTStop` from 28, `BstTClose` 0-1) are printed, not counted, while the head, torso and legs are counted on
       every frame. Proof: a pose with the head posed at 3.0 reads 3.0 plus the head's half-depth;
     - `wall` (4.8): for each `GAME_Travel_Wall` cut, a wall plane at 2.5 and at 3.0 beyond the stopping point, the reach
       rule's swap time computed as the game will compute it; pass: Head and Torso never past the plane (-0.05) on any
       frame, and no part past it from the swap on; frames before the swap with a claw past the plane are listed (they
       are visual only: the claws and arms do not collide) and fail above 0.3 for more than 2 frames;
     - `frozen` (7.1): no limb's angle to the chest changes by less than 2 degrees in any 6-frame window unless its end is
       pinned on those frames. Proof: a limb keyed still for 6 frames on a moving body is found; the groove arm as planned
       passes.
2. **The endings in `Core/QClip`, the Jet Dash's swap.** The Jet Dash plan's code item 1 adds `stop: string?` (the name of
   the stop clip) to the `Clip` type and a `"swap"` outcome to `onRunEnd`, and its item 3 adds the `"swap"` branch to
   `AnimController:QRunEnded` (lines 1382-1398: the flight pose held with `AdjustSpeed(0)` while it fades out over
   `STOP_FADE` 5 frames, `fighter.swingName` set to the stop clip so the end fade, `CancelSwing`, `freezePose` and
   `OWN_LEGS` all follow it, the stop clip played from 0). The Claw Drag uses exactly that, with `BstT.stop = "BstTStop"`,
   and needs one addition: a field `arriveAt: number?` (40/60 for `BstT`), and in `onRunEnd`, `if reason == "arrived" and
   clip.stop and clip.arriveAt and at < clip.arriveAt - 1/60 then return "swap", clip.stop end` before the Jet Dash's
   `"arrived"` keep. A clip with no `arriveAt` (the Jet Dash) keeps its behaviour exactly. **Near a wall** (4.8):
   `SpecialController`'s `runT` casts the press's wall ray to the run's length plus the clip's `wallReach` (4.2 for `BstT`;
   the margin used for the run's length stays `Dash.WallMargin`, 2.5, so the movement is unchanged) and passes
   `nearWall = true` in the flight's spec when it finds a wall in that stretch; `onRunEnd` then returns `"swap"` on every
   end but a stun or a knock, at any time, with the fade `STOP_FADE_WALL` (1 frame) in place of `STOP_FADE`; a "blocked"
   end uses the same 1-frame fade (the body has already met something). The remote rule: `remoteStop` (the Jet Dash's
   item 1) takes the clip's own `remoteStopSpeed` (6 for `BstT`; 18 when absent), and is never run for the local player's
   own character while `QFlightState().inFlight` (item 4). Spec cases: no `stop` field keeps today's behaviour; "blocked"
   before `free` swaps; "arrived" before `arriveAt` swaps; "arrived" at or after it keeps; "arrived" after `arriveAt` with
   `nearWall` swaps; "stunned" and "knocked" stop; the fade chosen (5 frames, or 1 for `nearWall` and "blocked"); the
   remote rule at 5 and 7 studs/s, and quiet for the local fighter in flight.
3. **`BstT` played by the distance moved, and FREE_AFTER made safe (2.2, 8.2).** (a) `MovementController` gains a
   getter (the flight object's `heldBehind` and `shapeT` are private fields today, lines 1477 and 1590): `QFlightState():
   { inFlight: boolean, heldBehind: boolean, shapeT: number, runDist: number, carryDist: number, moved: boolean }`.
   `runDist` is the root's flat movement along the run since the flight began, summed in the flight's own step (where it
   already computes `travelled = (here - f.from).Magnitude`, about line 1501) only over the steps on which the shape's
   clock ran, each step's displacement credited to the state of the step that asked for it (the displacement shows a
   physics step after the velocity was written). `carryDist` is the same sum over the steps since the carry's first
   moving step (or, held behind a moving fighter, since the hold's first moving step: the root moving more than 0.05
   along its facing), 0 before it; `moved` says whether that step has come. (b) **The sync**, in `AnimController`, for a
   swing whose clip has `arriveAt` (`BstT`) or `dragClock` (`BstTDrag`): every rendered frame, after the flight's step,
   the swing's `TimePosition` is set from the distance, never from `shapeT`: for `BstT`, `Startup + 60 x QShape.timeAt(shape,
   runDist + clip.syncStuds)` once the root has first moved (wall time before it, waiting on frame 6 if the load is done
   first; wall time after the flight ends); for `BstTDrag`, `QClip.dragTime(clip, wallT, carryDist, moved)` (wall time
   0 to 6, the strain 6 to 12 wrapped while `moved` is false, then `12 + 2 x carryDist`, wrapped through 44 to 60). Two
   guards in one place: the time never goes backward, and never advances more than 3 frames in one rendered frame.
   `QShape.timeAt(shape, d)` is a new **pure** function in `Core/QShape`, the exact inverse of the shape's distance curve
   (bisection on `QShape`'s own integral, to 1/1000 of a frame), with a spec: it returns the plan's frames for the table's
   distances (2.23 at 7, 4.01 at 8, 8.61 at 13, 11.63 at 15, 21.02 at 23, 30.61 at 40, each within 0.01 frame), is
   monotone, clamps at 0 and at the shape's end, and `timeAt(distAt(t)) = t` on 200 random times. `QClip.dragTime` is
   pure with a spec: the ram on wall time, the wrap of the strain, the jump to 12 on `moved` from any strain phase, entry
   at 12 from a ram reaching 6 while `moved`, 2 frames a stud, the loop's wrap at 60 to 44, the 3-frame cap and no going
   back. `syncStuds` is a per-clip field, 0 until the Studio log measures a constant offset (2.2). (c) The FREE_AFTER
   branch (lines 843-851) does not fire while `QFlightState().inFlight` is true. (d) A walk threshold for `BstT` and
   `BstTStop` (a per-clip field `walkFree`, 6): after `free`, a root flat speed of 6 studs/s or more fades the swing out
   like FREE_AFTER (case 11's slow walk-off). Spec: a 45-frame hold followed by a resume puts the clip's next claw contact
   on the frame whose distance it was keyed for, whatever the hold's length; FREE_AFTER is quiet during a flight
   and fires after it. (e) **The reach rule's inputs (4.8).** `QFlightState()` also returns, after each step,
   `faceAhead` (the nearest lane combatant's `ahead` less its half-stud of depth, from the loop that already finds it),
   `closing` (that combatant's speed toward the Beast along the run), `nextStep` (`QShape.pace(shape, shapeT + dt) * dt`,
   0 while held) and `wallGap` (for a `nearWall` run, the distance from the root to the wall the press's ray found); and
   the flight calls `spec.onStep(state)` at the end of every step, the way it calls `onEnd`, so the decision is made in the
   same frame as the step, never a frame late. `runT` passes an `onStep` that calls `anim:QStep(character, state)`. (f) A
   pure `QClip.reachCut(clip, frameNext, faceAhead, nextStep, closing, wallGap): "body" | "wall" | nil` in `Core/QClip`:
   `"body"` when `faceAhead - nextStep - closing * dt < clip.reachBody[frameNext] + 0.05`, `"wall"` when `wallGap -
   nextStep < clip.reachWall[frameNext] + 0.05`; `nil` for a clip without the arrays (every other clip keeps its
   behaviour). And a pure `QClip.closeAtPress(rootPos, dir, combatants)` (the lane test at the press, within 4.5 ahead,
   under 3 across, under 6 above or below). Spec: the arrays from a test clip give the cut on the right step at bite speed
   (148), float speed (31) and skid speed (14), with a fighter standing and one closing at 16 studs/s; no cut for a fighter
   outside the lane; the wall case; a clip without arrays never cuts; `closeAtPress` at 3.0, 4.5 and 4.6 ahead and at 2.9
   and 3.1 across. (g) **Other screens.** For another player's Beast, `AnimController` keeps a `drawnDist` per remote
   KitT swing: the replicated root's flat movement along its facing since it first moved more than 0.05 from where it
   pressed (or, for `BstTDrag`, from where it stood at the cut), summed every rendered frame, and plays `BstT` by
   `QShape.timeAt(shape, drawnDist)` and `BstTDrag` by `QClip.dragTime` on it, with the same guards. The shape comes from
   `SpecialStarted` (the press's aim and the kit's dash shape, both already sent). Spec: a replicated root that moves in
   uneven steps along a line plays the clip to the same frames as a smooth one at the same distances. (h) **The
   measurement log (Studio only, never shipped):** a `--!strict` dev module under the Studio test tools, off unless a
   test attribute is set, that writes, on every `RunService.PostSimulation`, the root's CFrame, each arm part's CFrame,
   the swing's name and `TimePosition`, `runDist`, `carryDist`, `shapeT` and `moved`, to a buffer read out by
   `execute_luau` after the run (14 step 10).
4. **The carry swaps** (`AnimController`, built on the Jet Dash's swap as a helper `swapSwing(fighter, to, at, fade)` that
   holds the old swing's pose while it fades, sets `swingName`, and plays the new one from `at`; a fade of 0 is a cut). On
   the Beast's own screen:
   - **the press:** if `QClip.closeAtPress` finds a fighter, `BstT` is swapped for `BstTClose` at 0 (fade 0: both are the
     stance there);
   - **the cut:** `QStep` asks `QClip.reachCut` each flight step; `"body"` cuts `BstT` to `BstTDrag` at 0 with no fade,
     held at speed 0 on frame 0 until the step on which `heldBehind` turns true, then speed 1 (or, while `BstTClose` plays,
     cuts it to `BstTDrag` at 2); `"wall"` swaps `BstT` to `BstTStop` at 0 with a 1-frame
     fade (4.8). A first `heldBehind` with no cut before it (a fighter who stepped into the lane inside one step) cuts the
     same way on that step. `BstTDrag`'s own time comes from `QClip.dragTime` (item 3(b)): the ram on wall time, the
     strain waiting (still) until the first moving step, then the drive by the distance carried; when the strain has
     reached the 12th wall-time frame of the clip with no carry signal on, swap to `BstTStop` at 0 (5 frames); a late
     carry signal swaps `BstTStop` back to `BstTDrag` at 12 (4-frame fade), from which `dragTime` takes over at the first
     moving step. The jump from a strain phase to 12 is not a time jump the eye can see (the strain is still and equal to
     12), and `q_checks` confirms it (the strain's stillness, item 1);
   - **the release (new, the case J5 lost):** while `QFlightState().inFlight`, when `heldBehind` turns false **with no
     carry on** (the fighter stepped out of the lane, a teammate passed; `MovementController` resets it every step and only
     the lane loop sets it), whatever plays of `BstTClose`, `BstTDrag` or `BstTStop` (one entered from a hold, not from a
     run end) is swapped to `BstT` at its distance-synced time (item 3(b)) with a 3-frame fade on that same step, because the shape clock
     resumes and the Beast surges at up to 120-148 studs/s at once. A cut to the duck whose hold has not come one step
     after the predicted one (the fighter left the lane) is released the same way. **With a carry on**, a `heldBehind` that stays false
     for 4 steps in a row (the carried fighter is out of the lane while the server still pushes it) swaps `BstTDrag` to
     `BstT` the same way, and a hold that returns while the carry is still on swaps back to `BstTDrag` at 12 (the drive's
     first pose; 4 frames), never through the ram again;
   - **`remoteStop` stays quiet** for the local player's own character while `QFlightState().inFlight`: its speed-0 wait
     behind a fighter (before the server's carry) would otherwise swap to `BstTStop` ahead of the ram; on the local screen
     the run's ends come from `QRunEnded` and the hold's from `QStep`.
   On other screens: `QClip.reachCut` runs on the replicated Beast with `faceAhead` from the replicated roots (8.2), and
   carry on swaps to `BstTDrag` at 0 (3 frames) unless it already plays; a `BstTStop` put in by `remoteStop` swaps back
   to `BstT` at the wall-time frame (4 frames) when the replicated speed is back over 18 before the flight's wall time
   ends. Everywhere: carry off with `thrown` swaps to `BstTHeave` at 0 (3 frames);
   `BstTHeave` at 10 swaps to `BstT` at its distance-synced time (4 frames; on other screens at the wall-time frame the run would
   be at); carry off with any other reason swaps `BstTDrag` straight to `BstT` the same way. The loop is inside
   `QClip.dragTime` (past 60 the drive's time wraps by 16 to 44; no time jump shows because frames 44 and 60 are equal).
   The hit-stop's `freezePose` sets the swing's speed, which only the wall-time sections use: in distance mode the time
   is set from the distance each frame, so a freeze there cannot hold a body still over a moving floor (8.2). `freezePose` freezes the swing,
   which during a carry is `BstTDrag` or `BstTHeave`, and both are keyed for it (8.2, 8.7); `BstT` therefore never creeps
   and the earlier draft's 0.08 creep is not used. The new clips get `CLIP_ARMS` entries (the left arm) and join
   `OWN_LEGS` (item 9); `BstTStop` gets a `FREE_AFTER` entry from its `free` marker (6), as the Jet Dash's ending clip
   does, while `BstTDrag` and `BstTHeave` get none (a carry and a throw never hand over to the Sprint), and `BstTClose`
   none (it always hands to `BstTDrag` or `BstT`). Spec for the pure parts (a `QClip.carrySwap(state, signal)` table of
   which swap for which state and signal): the cut on `"body"`, the wall swap, no carry signal by the strain's 12th
   wall-time frame, a carry signal with no movement yet (the strain keeps waiting), the late carry from
   `BstTStop` at its frames 2, 6 and 12, **the release with no carry from `BstTDrag` 0-12, from `BstTStop` and from
   `BstTClose`**, the 4-step release with a carry on and the return to 12, `remoteStop` quiet for the local fighter in
   flight and active for others, and the throw and resume.
5. **The carry signal.** A new remote in `Net.luau` (every remote is declared there), fired by `SpecialService`'s
   `run.BeastLeap` carry loop: **on** when it starts carrying a fighter (with `alongside` true when the fighter was over
   3 studs across, 8.8), and **off** with a reason on every end: `thrown` (just before the throw's `strike`, so the off
   reaches each client before the throw's `HitConfirmed`; Roblox delivers one server's reliable events to a client in the
   order they were fired, which the Studio visit confirms), `cancelled` (the Beast's cast not live), `lost` (the fighter no
   longer alive), `dropped` (the fighter 6 studs below the Beast, a new check in the loop, which keeps pushing as today),
   `ended` (the round over). `HT_DraggedBy` is taken, so new names. No Studio to write; Studio to see.
6. **The mappings:** `play.BeastLeap` (line 560) and the remote mapping (line 762 today; it was 757) from `"DashPunch"` to
   `"KitT"`. No Studio.
7. **The strike limb.** `AnimController` line 151 sets `CLIP_ARMS[prefix .. "T"] = "Right Arm"` for every kit, ignoring the
   clip's `limb` field that line 141 already reads for the other moves; so the strike tip (`strikeTip`, which effects read
   at the strike marker) would come from the right arm while bite 1 is the left claw. Change line 151 to read
   `Clips[prefix .. "T"] and Clips[prefix .. "T"].limb or "Right Arm"`, and give `BstT` `limb = "Left Arm"` (the other
   kits' T clips have no `limb`, so they keep the right arm). Spec: the Beast's T strike limb is the left arm, the Inferno's
   the right. No Studio.
8. **Getting the clips into the game.** A KitMoves or BlenderMoves clip enters the game's `Clips` table only if
   `Config/AnimClipsKitStyles` has an entry of the same name (`src/shared/ClipBuild.luau` lines 96-109: it loops over the
   kit styles and takes `remade[name]`; `lune/export_hand_rbxm.luau` does the same). So `BstTStop`, `BstTClose`, `BstTDrag`
   and `BstTHeave` (and `BstTCaught`, `BstTTossed` if question 9 is yes) **do not exist in game at all**, not even in Studio
   preview, without either a stub each in `design/kits/pose_kit_styles.luau` (touches nothing shared) or the Jet Dash's
   item 9 (`ClipBuild` also takes `remade` clips with no stub, with a spec that every `BlenderMoves` clip lands in
   `Clips`). This plan takes whichever the Jet Dash lands first; it is a game requirement, not only an export one.
9. **`OWN_LEGS`** (line 73) gains `BstT`, `BstTStop`, `BstTClose`, `BstTDrag`, `BstTHeave` (4.6), as the Jet Dash's item 5
   does for its clips. **`STANCE_OWN_LEGS`** (line 78, empty today) gains `BstStance` as part of the stance legs plan's
   step C, not this plan's: this plan only depends on it (4.9). With both in, `LiveLegs`' `own` weight stays at 1 from
   the stance through every clip of the move and back, so the fade at frame 0 and the SwingEndFade blend keyed legs with
   keyed legs; until `BstStance` joins, the press shows about 5 frames of the bent stance legs blending out and the end
   about 9 frames of the legs drifting back into the bend (4.9), which the report names as a known flaw of shipping early.
10. **A punch cutting the aftermath.** In `PlaySwing` (lines 1100-1104), when the swing being stopped is a KitT-family clip
    past its `free`, stop it over 5 frames instead of `SWING_FADE`'s 2, so an M1 after the endlag does not pop a half-risen
    crouch into the guard (4.5). Spec: the fade chosen by the clip and its time.
11. **The pipeline** (no Studio): `blender_moves.py` reads the markers from the bake, picks clips by name, takes several
    clips per move, writes `loop`, `stop`, `arriveAt`, `dragClock` (for `BstTDrag`: wait 6 to 12, drive from 12 at 2 frames
    a stud, loop 44 to 60), `syncStuds` (0), `limb`, `wallReach`, `remoteStopSpeed`, the `reachBody` and
    `reachWall` arrays from the `reach` check (79 numbers for `BstT`, 9 for `BstTClose`, to 2 decimals) and the priority
    per clip; `AnimAssetIds` gets `BstT` (replacing 109816013555116), `BstTStop`, `BstTClose`, `BstTDrag`, `BstTHeave`. A
    spec checks that every clip with `stop` and `arriveAt` has both arrays, of its own length. **Blocked:** `T=6` must come out of
    `gold/anim/to_game.py` line 67 when `BstT` moves to `BlenderMoves.luau` (or `tests/QClip.spec.luau` fails on the
    duplicate), and `to_game.py` has another session's uncommitted edits today (git status); that edit waits for that
    session.
12. **A shape spec for the clips** (in `tests/`): from `QShape` it computes this plan's frames (strike 6; bites 6.0, 13.8,
    21.6; under 18 at 35.9; arrival 40.3) and checks `BstT`'s markers against them (`strike` within 1 of 6; `free` after
    35.9 and before `arrive`; `arrive` within 1 of 40.3; the clip at least 74 frames); `BstTDrag`'s loop 16 frames and its
    wait 6 frames (`wait_start` 6, `wait_end` 12);
    `BstTStop`'s `free` before its own crouch; `BstTStop`'s, `BstTClose`'s, `BstTDrag`'s and `BstTHeave`'s `reachBody`
    never above 2.45 (2.4 for `BstTStop`), read from the arrays. `QClip.travelEnd` is not used for this move (facts 2.3).
    No Studio.
13. **Only if question 9 is yes:** the carry flag on the catch's hit (8.6), `SetCutscene` + `SyncClip` for the fighter with
    the per-frame time and wrap, the `BstTTossed` switch, the flag cleared on every "off", and the bot turn in
    `DummyService` if question 3 asks for a facing.
14. **Optional:** `MoveFov` on the shape's clock so the camera does not bump three times during a carry (facts 3.6).
15. **Gameplay changes that are yours** (questions 4 to 7, 10, 12, 13, 14), none made without your word.
16. **Studio** (one visit, section 14 step 10): the measurements Blender cannot know and the real films.

---

## 13. Which parts come from which reference, and which are invention

- **The load with a claw down before the surge**: Marani `oRNGQYBS8Rs` (owner's claw reference: the claw on the floor
  during a still load, then a near-instant travel), JJS Wolverine `VXHENr67QZ8` 3:21.8 (a low loaded hold, hand down, from
  behind; found by me), the pros' Shadow1-1 (a 1.2-stud drop in 6 frames into a hand-planted hold), the vault's "Dash".
- **The strongest pose just after the push**: the vault's "Dash" (its principle, not its 45%); the Jet Dash lesson.
- **Whole-body bites (claw, foot, leg kicked up behind, torso stretching), coil between**: the cheetah `B4nd9GF1dRg` with
  Hudson, Corr and Wilson 2012 (hind legs push, front catch; spine coils and stretches); Kenichi Ito `F3h0AkNNP70` (the
  leg kicked up behind at hip height, the long straight-armed reach, hips above shoulders, head low); the quadrobics
  gallop `RZlvWpeC208`; the vault's Quadrupeds paragraph; your rule "whole body moves as one". (The cheetah, Ito and the
  quadrobics footage are real-world references I found; "find references myself", 2026-12-06.)
- **Alternating claws (all fours)**: the cheetah's per-limb rate; mine to map.
- **The claw planted out at the side that holds while the body passes**: mine, from the rig's numbers (4.2); MVC2
  `j4wa8t2bj0g` supports a fresh mark in a new place per beat.
- **The groove claw trailing (lunge)**: JJS 4.1 and 4.2 (the hand dragged low by the body, a streak growing toward the
  camera); its place behind-out is mine (geometry).
- **The striking claw on every bite (lunge)**: plan v1's invention, kept as agreed; no reference shows it.
- **The skid on claws thrown forward**: the Ant King `IrHTT2IEKpE` 1:44.97 (owner's "Dash FEEL"); the two catches and
  the scrabble are mine (the fight that keeps the skid from being a held brace).
- **The held, heavy aftermath**: JJS 4.2 (crouch held about 22 frames after the throw), Marani (arrival held 30 frames).
- **The buck over anchored claws into a run-ready crouch**: mine (a vault over pinned claws; a dog's hard stop, ending in
  a sprinter's "set").
- **The pair glued, the victim stacked above from behind**: TSB Garou `55k1FFlAheI` (**found by me**: the VFX Reference
  Library files it under its eighth batch, "found by Claude for the kit redo", a combat-flow reference); **the victim
  folded over the carrier**: JJS 4.2; **reacting within 2 frames, big keyed torso offsets**: Shadow2-1; **a contact point
  scraping**: Raiden `TTxAlkD-xDI` (owner's "Heavy brawler"); **reacting to every beat**: MVC2.
- **The ram, the rugby-drive carry on all fours, the body set behind its root, the fold onto the head and shoulders, the
  heave**: mine.
- **The all-fours body**: mine (no Roblox example; real footage only). **The low lunge**: your dash notes.
- **The drive of two different rake pairs, a claw every 8 frames**: mine (v1 said 6; the references support 6 to 12; 8
  matches the bites' 7.8 and lets a grip last 6 frames at 30 studs/s).

---

## 14. The build, step by step (Studio and no Studio marked)

1. **No Studio.** Read the Session Reviews about this kind of piece before any key (the rule): the Beast claws review
   (read for this plan) and the Cross Burn and Moonburst review (its Blender lesson: delete every old key in a re-keyed
   range; check every frame). Write the acting sentence and the one-line-per-part beat list into the journal
   (`animations/hand/q/BstT_journal.md`).
2. **No Studio.** With the session that owns `q_rig.py`, `q_rig_proofs.py` and `q_edit.py`: the additions of section 12
   item 1 (claw pins and their proofs, the claws, the horizontal knee, the stand-in rig), and the missing tools
   (`q_track.luau`, `q_import.py`, `q_bake.py`, `q_checks.py`, `q_film.py`) if the Jet Dash rebuild has not written them;
   `q_rig_proofs.py` passes, exit 0.
3. **No Studio.** `q_track.luau` and `q_import.py`: the travels (`GAME_Travel`, `GAME_Travel_Carry`, the four
   `GAME_Travel_Ram` starts, the wall cuts), the markers, the stance imported from the game's current `BstStance` at the
   middle of its sway onto the controls (checked within 0.5 degrees and 0.01 studs on frames 0 and 78), the Sprint and
   stance previews; the reference frames loaded where a
   camera matches (the JJS behind and side shots, Garou behind) and side-by-side sheets for the rest.
4. **No Studio. Stage 1:** key `BstT_A` and `BstT_B` per sections 6 and 7 (frames 0-56) and one blocked carry each (8.4,
   8.5) through `q_edit.py`, one edit and one sheet at a time, blocking in constant, then a first spline; run the quick
   checks (floor, claws not in the floor, limbs through each other, knees, the claw and foot socket errors, the claws'
   slide) and fix what fails; render the pick film and sheets (section 5).
5. **No Studio. The differences, after every comparison film** (memory "compare my render to the reference", UNIVERSAL):
   for each reference the film is set beside (the JJS shots, the cheetah, Ito, the Ant King, Garou for the carry), write
   into the journal the list of differences seen (timing, shape, what leads, what is missing), each with what will change
   or why it stays; the list goes to the reviewer with the film. This step follows every comparison film in this plan,
   Stage 1's and Stage 2's.
6. **Send the pick film to you and run the `piece-reviewer` on each body in the background, one per run**, given the
   films, the sheets, the references and this plan, never my opinion. Wait for your pick (question 1). Meanwhile,
   no-Studio work only: the code items of section 12 with their specs and the four checks.
6b. **No Studio. The stance gate (4.9, question 15).** Before any stance-bound section is keyed (`BstT` 0-3 or 0-4 and
   56-78, `BstTStop` 20-40, `BstTClose` 0-3), check `git log` for the Beast's re-posed `BstStance` and `AnimController`
   line 78 for `BstStance` in `STANCE_OWN_LEGS`. If both are in, re-import the stance (step 3) and key from it, the
   `knee` check run with no exemptions and the `splay` and `legtorso` checks with the stance frames of 4.9. If not, and
   your answer to question 15 is to wait, key everything else first (the travel's 4-56 is already done in Stage 1; then
   the endings' middles and the carry) and leave these sections for last; if your answer is to ship on today's stance, key
   them to it with the exemptions of 4.6, and say in the report that they will be re-keyed when the stance changes.
7. **No Studio. Stage 2, `BstT` finished:** frames 56-78, then overlap (section by section, one slide per edit, judged on
   the paths and the onion skin), the `LIFE` layer by hand (the skid's shivers, the head's settles), the cleanup (section
   11 of the method), the hand-off previews (the run-off at 41, 42, 43, 45 against three Sprint phases; the swap into
   `BstTStop` from eight cut frames).
8. **No Studio. Stage 2, the endings and the carry:** `BstTStop`, `BstTClose`, `BstTDrag` (duck, ram, drive, loop) and
   `BstTHeave` for the picked body against the stand-in on `GAME_Travel_Carry`, the stand-in playing all nine reaction
   variants of 8.3; **the ram's carry starts** (8.2, 8.3): `BstTDrag` played through `QClip.dragTime` against
   `GAME_Travel_Ram` with the root's first moving step **3, 6, 9 and 12 frames after the hold**, each a real-speed preview
   and each through `skate` and `switches` (the h = 3 case shows the claws' drag window 2-6, the others no slide at all);
   the previews, each with the reach rule's cut computed as the game will compute it: the cut into the
   duck from bite 1, 2, 3 (holds at 8, 16, 24) and the skid (32, 36), each shown from three frames before the cut so the
   approach is in it; a point-blank press with the stand-in at 3.0, 3.5, 4.0 and 4.5 ahead (and 1.0 and 2.0 across); a
   carry of 45 frames and one of 70 (a looping one); the ram into `BstTStop` with no carry; **held, then released with no
   carry** (from ram frames 4 and 10 and from `BstTStop` frame 6, back into `BstT` at the shape's time); **the late carry
   from `BstTStop`** (at its frames 2, 6 and 12, back to `BstTDrag` 12); the wall stops at the eight cut frames with the
   wall plane at 2.5 and 3.0; the heave into `BstT`'s resume (both readings of question 5). If question 9 is yes by then:
   `BstTCaught` and `BstTTossed` on the `Victim` rig, keyed together with the Beast.
9. **No Studio.** All of section 15's checks on every clip; the Blender films (section 15's list) and the differences
   step; then the `piece-reviewer`, one clip per run.
10. **Studio, one visit** (through `studio.ps1`, after `list`; the game place): sync, Play with the Beast equipped through
    `AbilityEquip`; **measure the claw slip, the acceptance number (2.2)**: turn on the measurement log (12 item 3(h)),
    make two empty runs from a standstill at the window's own frame rate and one with the frame rate capped at 30, read
    the buffer out with `execute_luau`, compute each pinned claw tip's world position (the arm part's CFrame times the
    tracker's arm-space point) on the frames whose `TimePosition` is a pinned frame (A 4-7, 13-15, 21-23; B 5-7, 13-15,
    21-23), and its slip (the largest flat distance between any two of them): pass 0.3 or less on every bite of every
    run; the same for the carry's pins on a catch (each grip's 6 (A) or 5 (B) frames); if a bite fails, read the cause
    from the log and apply the fallback of 2.2 (a constant offset gives `syncStuds`, re-measured in the same visit; an
    uneven one is answered in the keys after the visit), and report every number. **Measure** also the root's speed
    through the startup on a running press, the carry's speed, **the frames from the hold to the root's first moving step
    of the carry** (which becomes `GAME_Travel_Ram_hMeasured` and is re-previewed after the visit), the frames from the
    hold to the carry signal,
    that the carry "off" reaches the client before the throw's `HitConfirmed`, the run-off's first frames over 18, the
    camera's field of view through a Claw Drag, and the 90-degree turn's frames; **film at real speed** from behind and
    the side: the empty run (letting go, and holding W); a catch on a bot that takes knockback (bite 1 and a later bite;
    the bot once facing the Beast and once facing away, so both flinches and `HitSkid` are seen against the buried head);
    a point-blank press on a bot 3.5 ahead; a run into a real wall from a bite and from the skid (is any head or torso
    contact seen, is the Beast shoved back); a ram into a still dummy, then the dummy pushed aside so the hold lets go (the
    release into `BstT`); the other screens' cut (8.2) and **the other screens' slip** (the same log on the second client,
    on the drawn Beast, the same 0.3 aimed for but reported, not required), from a second client only if `studio.ps1 list`
    shows the slots free (Studio's multi-client test opens extra windows, which count against the 4-window limit),
    otherwise reported as not measured; a press from a jump;
    a 90-degree aim; a carry over the ring's edge; then Stop, save, close the window. The reviewer gets the in-game films.
11. **No Studio.** Upload (your standing permission), commit and push `combat-study`, the report.

### 14.1 Lines of the Repeat Mistakes Checklist this plan overrides, and why

The checklist counts a line as failed unless the agreed plan overrides it in words. These four lines are overridden here,
each by a newer rule of yours:
- **"It was made with the right tool: animation and cutscenes keyed in Eclipse ..." (line 24).** Replaced by your
  UNIVERSAL rule of 2026-12-06: Eclipse is dropped, everything is created in Blender. This plan keys in Blender through the
  method's rig and edit tool.
- **"The body started from one real clip, re-timed, not from typed poses." (line 30).** Replaced by your word of
  2026-12-06 ("learn R6 principles, not copy clips": animate our own from a video reference using written R6 principles;
  downloaded clips are study material only). The body here is keyed by eye from the references and the principles; it is
  not typed (J5 finding 7) and not re-timed from a clip.
- **"... Nothing from Blox Fruits, nothing found by Claude and never approved." (line 20).** Replaced for this move by
  your UNIVERSAL rule of 2026-12-06, "find references myself" (search my library, banks, YouTube, public sources and go
  on). The references I found (JJS Wolverine, TSB Garou, the cheetah, Kenichi Ito, the quadrobics gallop) are marked as
  mine in section 13; the pick film shows them beside the bodies so you can strike any of them.
- **"The piece was put side by side with its reference ... and the differences were listed." (line 21).** Not
  overridden: kept, and made a build step (step 5).
- **"No frozen off hand."** Not overridden: an earlier draft froze body B's groove arm for 20 frames and more; it now acts
  on every bite and rake (7.1, 8.5), and the `frozen` check proves it.

---

## 15. The self-checks, run before anyone sees it (each with its pass value)

Run on the bakes of `BstT`, `BstTStop`, `BstTClose`, `BstTDrag` and `BstTHeave`, each baked with its id and name equal to
the clip name (the J5 lesson: a check that finds 0 clips, or 0 frames, is a failure):
- **The knee rule, `q_checks.py` `knee`** (4.6; not `knees.py`, which skips every frame tipped past about 41 degrees):
  on every frame with a sole within 0.35 of the floor, 0 feet more than 0.12 ahead of their leg's top along the body's
  heading. Keyed to the wide-A stance: **no exemptions**. Keyed to today's stance (question 15): the frames given to it in
  writing (`BstT` 0-1 and 70-78, `BstTStop` 34-40, `BstTClose` 0-1: the stance's own left foot, 0.48 ahead), which it
  prints with their values. Its proofs pass first.
- **`q_checks.py` `splay`** (4.9): every leg with its sole within 0.35 of the floor leans out across the heading 8 degrees
  or less, except on the stance-spot frames listed per foot in 4.9, which it prints with their values.
- **`gold/anim/knees.py`**, run by clip name for the record: on the wide-A stance, 0 failures and exit 0; on today's
  stance, one line per clip naming the stance's 0.48 at the stance's frames, and exit 1 (it can only see the upright
  frames, 4.6). Any other worst value or time is a failure.
- **`gold/anim/leg_timing.py`**: inside the bank's values it prints.
- **`gold/anim/smooth.py`**: 0 near-stops between beats (J5 had 4) and no kinks; the skid, the crouch and the carry's
  steady body are motion, not stops (their parts move at least 0.12 studs a frame somewhere every 6 frames).
- **`flowcheck.py`**: fewer than 3 misses. **`bodystats.py`**: inside the pros' range, or each outside value explained
  (all fours will be outside on height; say so).
- **`wobble.py`, `bodycheck.py`**: no wobble above the pros' worst tenth; `bodycheck.py`'s own pairs (arm-arm,
  arm-head, arm-leg, leg-leg) within their limits; no jump; no frozen stretch. `bodycheck.py` has no leg-torso or
  head-torso pair, does not know the claws and reads one rig, so the rest is measured by the new `q_checks.py` checks
  (12 item 1, each proved first): **`legtorso`** (0.05; body B's tucked leg top against the belly 0.1; on the
  stance-bound frames the keyed `knee_up` plus 0.05), **`headtorso`**
  (0.15, the head's back edge in the low travel), **`claws`** (the claw meshes against every part of the body but their
  own arm, 0.1; never below the floor), and **`pair`** (the Beast, claws included, against the stand-in: no part inside
  by more than 0.05, on every frame of all nine reaction variants of 8.3, at 0, 1.0 and 2.0 across, through the run's
  last three frames before the cut, the cut, the duck, every fade into and out of `BstTDrag`, and `BstTClose` at the four
  press distances).
- **`q_checks.py` `reach` and `wall`** (4.8): `BstTStop` never past 2.4 ahead of the root on any frame for the head,
  torso and legs, and for the claws and arms on frames 0-27 (from 28 the arms go home to the guard's 3.84, printed, the
  named exception of 4.8); `BstTClose`, `BstTDrag` and `BstTHeave` never past 2.45 (the same exception on `BstTClose`
  0-1); the arrays written for `BstT` and `BstTClose`; at every wall cut, Head and
  Torso never past the wall plane (at 2.5 and at 3.0), no part past it from the swap on, and no claw past it by more than
  0.3 for more than 2 frames before.
- **`q_checks.py` `frozen`** (7.1): no limb still against the chest for 6 frames unless pinned; the groove arm shows its
  dig, bank, yank and hitch on every bite and every rake.
- **Roughness** (`flowcopy.jerk`): 0.03 to 0.06 over the clip; the drop, the set-off, the bites' tear-frees and the buck
  may spike.
- **`legs_in_game.py`**: LiveLegs changes no planted foot (until `OWN_LEGS` is in).
- **`q_checks.py`**: sockets (no leg top above its socket; on body A no knee slide at all; on body B the horizontal slide 0
  to 1.3; foot socket error 0.05 or less on every last planted frame); claw tips never below -0.01, dragged tips 0 to
  0.03, **pinned claw tips moving 0.03 or less a frame in the world; slide on every pinned frame 0.03 to 0.40, 0.40 only
  on a landing frame and 0.35 on every other, and within 0.05 of the value printed for that frame in 4.2 (bites), 8.4 and
  8.5 (the carry) and 6.11 and 7.9 (`BstTStop`); claw socket error 0.05 or less**; feet: no skating outside the drag
  windows (pinned feet 0.03 or less a frame), dragged contacts on the floor inside them; **the ram's carry starts**: the
  same skate and switch checks on `BstTDrag` played through `QClip.dragTime` against `GAME_Travel_Ram` with the carry's
  first moving step 3, 6, 9 and 12 frames after the hold (8.3): every pinned claw and foot 0.03 or less a frame in the
  world on every frame it is pinned, the h = 3 drag window's claws on the floor and never faster than the root, and no
  foot within 0.05 of the floor while the root moves before clip frame 12; **the strain** (`BstTDrag` 6-12) equal on every
  control within 0.005 and frame 12 equal to 6; `held` (no 8-frame window in 4-29 with every end inside 0.33; no 6-frame window in
  29-40 with every end except the dragged claw tips inside 0.25); hand-offs (no end moves further across a fade than in the
  frames before it, at all eight cut frames, the four run-off frames against three Sprint phases, every resume, every
  release with no carry and every late carry; the one named exception is the cut into the duck, whose per-part jumps are
  printed and judged at real speed, 8.2); limb roll under 17 degrees a frame; plant switches (no sole, claw or leg top steps more on a switch frame than
  the run's step plus 0.05); **beats against the shape: each stretch extreme 2 to 3 frames after its surge start (the
  vault's +2.7), each claw contact 0 to 1 frame before it (bite 1's at 4, two frames early, named), each coil in the last
  third of its float**; ends (frames 0 and 74-78 the stance at the middle of its sway; `BstTStop` 36-40 the same); the
  loop closed (`BstTDrag` 44 and 60 equal on every control).
- **`BstTStop`'s own checks** (6.11, 7.9): both feet off the floor (soles 0.1 or more) on frames 0-6, the left landing
  on 7 and the right on 8 (body B: right 7, left 8) with socket error 0.05 or less; both claws landing together on 3 and
  pinned 3-20 except their in-place re-grips; the hips' height at frame 5 at least 0.35 (B) or 0.4 (A) above frame 3's;
  the hips never more than 0.05 ahead of the root on 0-20; the head upright (eyes within 5 degrees of level) on 0-20; the
  `reach` values of 6.11 and 7.9 within 0.03.
- **This move's own checks:** the head top at frame 5 is 3.0 or lower (A) or 3.65 or lower (B), whichever stance frame 0
  is (3.1 item 1), the arms moving first; the left claw on the floor on frames 4-7 (A) or 5-7 (B); each bite's driving foot on the floor on its
  planted frames; side length 0.8 longer at each stretch than at the coil before; the chest's turn under 16 degrees per
  bite and its tip changing at least 10 (pitch, not twist); claw tips under 1 stud high for at least 70% of frames 4-40;
  the face 20-30 degrees below level on 3-28; in the skid, the two catches present and the claws visible beside the body
  from the game camera on at least 8 frames; in the buck, the hips up at least 0.4 by 42 and the torso centre, the hips,
  the neck and the head's front never more than 0.1 behind any earlier frame in 40-56 (printed frame by frame); in the
  carry, the Beast's head within 0.05 of the envelope's contact line every frame and never past it (8.3), each claw pinned
  its full 6 (A) or 5 (B) frames, and pair 2 measurably deeper than pair 1 (chest lower, hips pumping more).
- **After the Studio visit (the in-game acceptance number, 2.2):** each bite's pinned claw tip slips 0.3 studs or less
  in the world on the Beast's own screen, on every run of the log (two at the window's rate, one capped at 30), and each
  carry grip the same; failures handled by 2.2's fallback and reported with their numbers.
- **The `LIFE` mute pair** from the game camera: every bite, the skid's fight, the buck, the ram and the heave still read
  with `LIFE` off.
- **Films** (`q_film.py`, real speed, game camera and side, 4-stud floor): the empty run (letting go; and the run-off at
  41, 42, 43, 45 with three Sprint phases); the eight wall cuts against a wall plane; the air run; the cut into the duck at
  bites 1, 2, 3 and the skid, each from three frames before it, with a 45-frame carry and a 70-frame carry against the
  stand-in in its front-facing and back-facing variants (the other seven as sheets); the point-blank press at 3.0 and
  4.5; the ram with no carry into the stop; held then released with no carry; the late carry from `BstTStop`; the heave
  into the resume;
  the `LIFE` pair; a side-by-side with the Sprint, the old `BstDash` and the references, followed by the differences step
  (14 step 5).

---

## 16. The acceptance check: exactly what to watch

Watch the in-game films at real speed, from behind first, then from the side.
1. **Empty run, from behind:** on the press the Beast drops to about half its height before it moves, arms first (count:
   it is lower than any running fighter by frame 5), and a claw slams down out to its side. You can count three bites,
   each a claw planted out at the side that the body leaves behind, and a leg flung up behind, on the camera's three bumps.
   Between them the body visibly gathers onto a foot. It never looks like the Sprint: no claws up by the face, no even
   cycle. Then a low slide on claws at both sides that catch twice and jerk the body, a buck as it stops, and either the
   Sprint taking over from a crouch with no backward bob, or (letting go) a breathing crouch and a slow heavy rise into the
   guard, no pop at the end.
2. **Empty run, from the side:** each bite the body is longer and lower than between bites; a claw and a foot are on the
   floor on the frame the speed jumps, not after; the claw stays where it bit while the body passes it. **The number
   behind it:** on the Beast's own screen each bite's claw tip moves 0.3 studs or less in the world over its pinned
   frames, measured from the per-frame log in the Studio visit (2.2, 14 step 10) and printed in the report beside the
   film; on other screens the number is reported if a second client could be run, and what was shipped there (the
   drawn-root sync or the wall-time fallback) is named.
3. **Catching a bot that takes knockback, from behind:** the Beast rams into it head first and the impact shows in its
   shoulders on the same frame it stops; its claws slam down wide of the bot; it drives the bot along with its hindquarters
   pumping and its claws gripping the floor wide on both sides in turn, harder in the second half; when the bot starts to
   move, nothing already on the floor slides (the claws slammed on the impact and the feet that landed after it stay
   where they are and are then left behind one by one), whether the carry starts at once or after a short still strain;
   no frozen stretch anywhere in the carry; on the throw it gathers, heaves the bot up and off, and pounces on with a fresh bite.
4. **Ramming a still dummy:** a slam and a stop, not a Beast pawing at nothing; when the dummy is pushed aside, the Beast
   surges on into its bites at once, never crouching while it runs.
5. **Wall stop:** the Beast slams onto its claws out at its sides and stops from any moment of the run, with no limb
   jumping, no claw or head through the wall, and no shove back off it.
6. **Run-off:** after the stop, holding W, the Beast goes from its buck into the Sprint with no bob and no foot skating.
7. **The catch, frame by frame (step through the in-game film):** on the frames before the Beast stops behind the bot its
   head tucks and its claws swing wide (or it is still stretched and clear of the bot); no frame shows its head or a claw
   inside the bot, through the bot's flinch, its skid and its shake, from the front and from behind; a point-blank press
   shows the Beast sitting back into the ram, not reaching through the bot.
8. **Always:** the claws never go into the floor or the body; no foot in front of its leg's top; the stance at the start
   and the end.

Your words are the standard; this list only says where to look.

---

## 17. What is still unsure

- **Which body reads better**, and whether all fours reads as the Beast or as a crab or a silly creature: only the pick
  film can say.
- **The grip** is worked out from the rig's numbers with the bank and the shoulder's own motion included (4.2), not yet
  posed; the real tip (the 0.28 knuckle offset, the hook, the outer blades) moves every number by a few tenths, and the
  claw pins are designed, not built. Bite 1 holds through one frame of the surge's travel, bites 2 and 3 through two;
  bite 3 has only 0.05 of margin (A and B), so it is the first place a drifting pose shows. Whether the holds read as a
  grip at real speed is for the film.
- **The distance sync** (2.2, 12 item 3) is designed from the code, not built: `runDist` credited a step late is my reading
  of the flight's order of writes, and the 0.3 acceptance number is untested until the visit; the fallback is in 2.2.
- **The wide-A stance** (4.9) exists only as a plan (`stance_legs_plan_v1.md` section 6); its feet spots, sink and sway
  here are the plan's starting values, and the stance-bound sections must be re-read from the real re-posed clip.
- **The carry's start** (3 to 9 frames after the hold) is the earlier play measurement; the ram is built to accept any
  start (8.2), but the h = 3 case shows a 3-frame claw gouge whose look is unjudged.
- **The still strain** (8.2) follows your "holds held still"; it may read as a stall if a slow connection holds it for long.
  If it does, the answer is a longer, slower strain cycle (not a faster one), which the clock rule allows without changes
  to the code.
- **The slide out of the shoulder** (0 to 0.4) is inside the method's box but has not been seen on these claws; it may
  read as a stretched arm or as a detached one.
- **Body B's horizontal knee** needs a rig change and may read as a detached thigh.
- **The lunge's striking arm** (35 degrees a frame) may read frantic; the only fix inside the agreed design is the shape's
  `Every` (yours).
- **Network timing:** when the carry signal and the throw arrive (frames 53-59 is an estimate for 0 to 100 ms); whether
  the "off" reaches the client before the throw's hit (Roblox orders one server's reliable events, to be confirmed); other
  screens are later still.
- **The carry's speed** on the Beast's screen (the code's floor is 30; play measured 28-30).
- **The air version**, the running press, the sideways aim and the carry over the edge are filmed, not designed away.
- **LiveLegs' partial bend** between 32 and 53 degrees of chest was read from the code, not measured on these poses (it
  matters only until `OWN_LEGS` is in).
- **The cut into the duck** (4.8, 8.2) pulls the head back up to 1.6 studs in one frame from a stretch; the world motion
  says it should read as the body's front meeting something, but only the real-speed preview can say whether it pops.
- **The reaction envelope** (8.3) is computed from the code's equations and the stock clips, but `LiveLegs` re-plants the
  caught fighter's legs in the game and cannot be reproduced in Blender, so the shins' line is a worst case; and the hit's
  arrival (3 to 9 frames after the hold) is an estimate until the visit measures it.
- **The reach numbers** in 4.8 come from a side model of the charts' starting values with the head as a 1.25 box; the
  bake's `reach` arrays replace them, and the cut follows the arrays, not this page.
- **The wall's shove**: whether a head or torso touching a wall for one frame visibly shoves the Beast is for the visit to
  show; the reach rule is built so it should never happen with a wall the ray found.
- **Not checked:** real speed in the game, the camera's push-in and lag during the move (measured in the visit), the
  avatar's real colours, the effects (none exist for this move yet), the sound.

---

## 18. Questions for you

1. **The pick.** After the Stage 1 film: body A (all fours) or body B (low lunge)? My lean is A, for its outline without
   any effect; the film decides.
2. **The bite.** Each bite's claw slams down out at the side and holds that spot on the floor into the surge (3 or 4
   frames in all; the body moves 2.2 to 3.3 studs past it), using a small dip of the shoulder and up to 0.4
   studs of slide out of the shoulder, then tears free. Raking straight back under the chest is not used: it would need
   the arm to slide 1.5 to 2 studs out of the shoulder. The other choices: a tap (the claw strikes and leaves at once), or
   a fast rake that sweeps round beside the body and leaves a long mark without holding (the tip moving 0.8 to 1.7 studs a
   frame). Is the plant-and-tear the bite you want?
3. **The caught fighter's facing (only matters if 9 is yes).** Turning the caught fighter to face the Beast would let it
   fold over the Beast's head and backpedal with its feet behind its knees. It has side effects: its heading is what the
   throw's reactions use (`HitLanded` picks `HitFlinchBack` from the direction of the hit, AirTumble its tumble from the
   heading), so turning it changes how it flies off; its own camera and controls turn with it during and after the carry;
   and bots need a server-side turn. Until you answer, its half is keyed for the facing the code gives today (whatever it
   had), reacting as a body shoved from its front, and the film shows both facings.
4. **The hold without a catch (gameplay).** Today the Beast stands behind anyone in its lane for up to 1.3 s, even if it
   never caught them (a block, a teammate, a dummy), and after a throw it can stutter behind the thrown fighter. The clip
   now handles it (a ram, then a stop at 12 frames without a carry). My suggestion for the gameplay: the run ends "blocked"
   after 0.25 s held without a carry, and the hold applies only to the fighter it is carrying, only during the carry.
5. **After the throw (gameplay).** Today the run resumes mid bite 1 at about 120 studs/s. My suggestion: it resumes at
   the start of the next bite, so the Beast visibly pounces on with a fresh claw and foot. It changes the distance by a few
   studs.
6. **Side catches (gameplay).** A fighter caught 3 to 5 studs to the side is carried alongside with no hold, so the drag
   cannot show. My suggestion: the server pulls the caught fighter onto the Beast's line over about 0.1 s.
7. **Pressed from a run (gameplay).** The Beast keeps its running speed through the 0.1 s startup, so its planted feet and
   claw skate. My suggestion: it digs in, its ground speed easing to 0 over the startup (the load then reads as a load).
   The other way is to accept the skate on running presses.
8. **The clips.** The endings are their own clips, swapped in the way the Jet Dash's `InfTStop` is: `BstTStop` (a run cut
   short, or stopped against a wall or a body), `BstTClose` (the load for a point-blank press), `BstTDrag` (the ram, the
   drive and the loop) and `BstTHeave` (the throw), beside `BstT`. That is five assets for one move instead of one. Is
   that all right? (The other way, sections of `BstT` on a second track, does not fit the
   game's animation code: it keeps one track per clip name, and the end fade, the run-off fade, the hit-stop and the cancel
   all follow only the swing's own track.)
9. **Keying the caught fighter (a proposal, new).** You agreed the carry's dragging loop; you did not agree to key the
   caught fighter, and I had misread your answers as saying so. Keying it would make the carry read as dragging a person
   (folded over the Beast's head and shoulders, feet scraping, jolting on every rake, tossed up at the throw). The costs
   (8.6): another player's character taken over by a cutscene for about 0.8 s, its flinches hidden from any third
   fighter's hits, new code on every client and a strict order of messages, and the facing question (3). Until you say
   yes, the carry is the Beast alone over the fighter's stock reactions, and its keys do not depend on your answer.
10. **The air (gameplay, flagged).** The agreed feel plan (`ringout_q_feel_plan_v1.md` line 107) says that from the air
    the Claw Drag is "one lunge forward and down that lands into the strides"; the code runs it flat in the air with no
    landing. The clip follows the code until you say which you want.
11. **The aftermath.** If the player lets go, the Beast now stays in its crouch for about 10 frames, breathing and
    re-gripping, and rises over 16 (the clip ends at frame 78, 1.3 s), against an 18-frame stop-and-rise squeezed before
    the endlag in the earlier draft. Players who hold the keys never see it; an M1 after the endlag cuts it (with a 5-frame
    fade, section 12 item 10). Long, as planned, or short?
12. **Over the edge (gameplay).** When the Beast carries a fighter over the ring's edge, the fighter falls and the Beast
    stops holding it once it is 6 studs lower, then surges on, possibly off the edge itself. Should the Beast stop at the
    edge (as walls stop it), or follow its victim out?
13. **The wall margin (gameplay, new).** A Claw Drag that meets a wall stops 2.5 to 3.0 short of it (the Shift dash's
    `WallMargin`), but the run's poses reach up to 4.0 ahead at the head and 5.5 at a claw. The plan handles it in the
    clip (4.8: near a wall the run always ends in `BstTStop`, which never reaches past 2.4, swapped in just before any part
    would touch the wall). The other way is a Claw Drag `WallMargin` of 4.2, so the run stops where the head and torso
    (the parts that collide) always fit and the skid's and the stop's claws too; a bite's reaching claw (5.5) would still
    need the early swap, and wall-clipped runs would end 1.7 studs earlier. My
    suggestion: keep 2.5 and the clip-side answer; the margin only if the wall film shows a problem the clip cannot fix.
14. **The hold distance (gameplay, new).** The Beast's client holds 3.0 behind whoever is in its lane, and the run's
    poses reach 1.5 further than that. The plan cuts into a pulled-back ram the frame before they would touch (4.8). A
    larger hold distance for the Claw Drag (about 4.6) would clear the head and body but not the reaching claw, would show
    a 1.6-stud gap in the carry unless the carry body were re-set forward, and would let the server's catch-up slow the
    carried fighter to its floor of 30. My suggestion: keep 3.0.
15. **The stance first, or ship on today's stance (new, 4.9).** The move starts and ends in the Beast's stance, which you
    agreed to re-pose as a wide A ("legs first"; `stance_legs_plan_v1.md` section 6, still in your review). Keyed to
    today's stance, the stance-bound sections (`BstT` 0-3 and 56-78, `BstTStop` 20-40, `BstTClose` 0-3: about 35 frames
    of the 200-odd in the move) carry today's stance's faults (a foot 0.48 in front of its knee, exempted and reported)
    and would have to be re-keyed when the stance changes, and the game's leg code would show about 5 frames of bent legs
    at the press and 9 at the end until the stance joins `STANCE_OWN_LEGS`. My suggestion: Stage 1 and everything that
    does not touch the stance go ahead now; the stance-bound sections are keyed last, after the Beast's re-pose lands, and
    if it has not landed when everything else is done, I stop and ask rather than key them twice.

---

## 19. Sources

Code (read for the facts file, re-checked 2026-12-11 against HEAD 70831c3): `src/shared/Config/CombatConfig.luau`
(BeastLeap); `src/shared/Config/GameConfig.luau` lines 26, 1229, 1247, 1252; `src/shared/Core/QShape.luau`, `QClip.luau`;
`src/client/Controllers/SpecialController.luau` 486-562, 740-770 (the remote mapping at 762);
`MovementController.luau` 290-304, 1468-1626; `src/server/Services/SpecialService.luau` 1245-1345;
`src/server/Services/DummyService.luau` 76-84, 322-330, 405-424; `AnimController.luau` 73, 130-152, 163, 168-232, 425-445,
630-650, 825-856, 1033-1168, 1380-1400, 1480-1500, 1650-1710; `src/shared/ClipBuild.luau` 90-112; `src/shared/AnimSequence.luau`
30-42; `src/client/LiveLegs.luau`; `src/shared/Core/Legs.luau`; `src/shared/Config/KitWeapons.luau` line 25;
`src/client/Controllers/WeaponController.luau` 24-26; for the second revision, `MovementController.luau` the lane loop
(about 1578-1594), `SpecialController.luau` 145-148 (`clip`, the wall margin) and 245 (`CARRY_BEHIND`), `CombatConfig.luau`
234 (`Dash.WallMargin`) and 769-774 (`CarryGap`, `CarryCatchUp`), `SpecialService.luau` 1336-1340 (the catch-up),
`KnockbackService.luau` 72-80 and 412-413 (the collision group), `AnimController.luau` 585-596 (the tilt spring), 630
(`shake`), 877-887 (`HitSkid`), 1636-1712 (`HitLanded`), `GameConfig.luau` 1253-1265 (the hit numbers), `AnimClips.luau`
343 and 389 (`HitFlinch`, `HitFlinchBack`), `gold/anim/knees.py` line 27, `study/masterclass/tools/bodycheck.py` lines
1-27 (its pairs); `AnimClips.luau`, `AnimAssetIds.luau` line 54,
`AnimClipsKitStyles.luau` line 636, `KitMoves/Beast.luau` (`BstStance`, line 2220), `BeastMoves.luau` line 1538.
Tooling: `animations/hand/q_rig.py` (lines 1-90, 95-175), `q_rig_proofs.py`, `q_edit.py`, `blender_moves.py`,
`jet_dash_blender.py`, `r6_rig.py`; `gold/anim/to_game.py` line 67, `gold/anim/knees.py`, `gold/tools/r6_clips.py`;
`design/kits/beast_claws.py`, `design/kits/out/export/beast_claws.glb`.
Plans and research: `design/kits/plans_v2/research/claw_drag_facts.md`, `claw_drag_references.md` (both corrected on
2026-12-11: the provenance of the owner's answers; Garou as found by me), `jet_dash_J5_review.md`;
`design/kits/plans_v2/method_blender_r6.md` (lines 214-224, 270-277, 955-965), `jet_dash_plan.md` (6.7-6.16 and its code
list), `wingbeat_plan.md` (section 9 item 4); `design/kits/ringout_mobility_anims_v1.md` (lines 716-725),
`ringout_rework_plan_v1.md`, `ringout_q_feel_plan_v1.md` (lines 98-119).
Vault (LihFolk Vault V2): `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash", line 123; "Jump and
landing"); `08 Animation/03 Authoring/Animating Creatures and Monsters.md` ("Quadrupeds"); `56 Field Notes/Ability Kits
That Feel the Same - One Machine, Different Numbers.md` (last section); `56 Field Notes/Session Review - Beast claws,
stance and claw string (2026-12-06).md`; `56 Field Notes/Repeat Mistakes Checklist.md` (lines 20, 21, 24, 30);
`63 VFX Creation/VFX Reference Library.md` (the eighth batch, lines 102 and 111).
References: as section 13, all read in the study; the scratch sheets are listed in its section 9. The geometry of 4.2, the
legs and the carry pair was solved with short scripts in the session scratchpad (`plans_v2/claw_rev/geo.py`, `pair.py`,
`pair2.py`, `stance_legs.py`), and the second revision's reach, approach, buck and spring numbers with
`plans_v2/claw_rev2/reach.py`, not kept in the project.

---

## Revision notes (2026-12-11, after the critique of v2)

- **The grip redone with real vectors (4.2, 3.1, 6.2-6.5, 7.3-7.5, 8.4-8.5, 15, question 2).** The "arc rake" moved its
  tip 0.8 to 1.7 studs a frame, not under 0.3; and the arm is not a fixed strut (the rig and every clip slide arms). The
  bite is now a claw planted out at the side that holds through the surge's first frame (shoulder dip, slide 0 to 0.4),
  with the solved numbers and checks it can actually meet (pinned at 0.03 a frame or less).
- **Every leg re-solved from hip height and foot spot (4.6, 6.1-6.7, 7.2-7.6, 8.4-8.5, charts).** The torso-parented knee
  slides down on a tipped body, so body A uses no knee slide and body B needs a horizontal knee (a rig change, said so);
  the impossible plants (frame 4's left foot, the 45-degree push at hips 1.9, the skid's 0.3, the carry's 0.08, the stop
  over pinned feet) are replaced by solved ones, and the charts print tilt and lead.
- **Foot strikes before bites 2 and 3** (3.1 item 3, 4.4, 6.3, 7.4): the driving foot lands on the coil frame and pushes on
  the contact frame, so every surge has a claw and a foot visibly driving it.
- **The stop rebuilt for the run-off (3.1 item 7, 4.5, 6.7, question 11).** Holding W is the normal case, so 40-56 is a
  forward buck into a run-ready crouch; the long aftermath (crouch, a 16-frame rise, end at 78) shows only when the player
  lets go; `free` moved to 38 with the shape-clock sync and FREE_AFTER kept quiet during a flight.
- **The skid is a fight, not a held brace (3.1 item 6, 6.6, 7.6):** wide claws that catch and tear free twice, the body
  jerked and hauled, the feet scrabbling; a `held` check for 29-40.
- **The catch has a keyed ram (8.2)**, played the instant the Beast is held, with a stop if no carry comes; the carry is a
  32-frame drive of two different rake pairs that builds toward the throw, then a 16-frame loop.
- **The endings use the Jet Dash's swap (`BstTStop`, `BstTDrag`, `BstTHeave`)**, not a second track of `BstT`, which the
  animation code cannot follow; the false "one mechanism for all three plans" claim is gone; the creep at 0.08 is gone.
- **The pair corrected to a proposal (header, 2.3, 8.6, question 9; both research files corrected).** Your answers never
  agreed to key the caught fighter; the default is the Beast alone. If you say yes, the pair is solved in numbers (the body
  set behind its root, the fold onto the head and shoulders, keyed at the 3.0 gap) with every cost listed.
- **Code facts written in, not left for later (12):** the track-per-name limit, `heldBehind` private (a getter), the
  facing's settings, the server's carry speed floor of 30, `ClipBuild`'s stubs, the strike limb at line 151, `SyncClip`'s
  fade and clamp, the shake that cutscenes do not stop, bots' server facing, and a carry "off" with a reason for every
  end, including a carry over the edge (8.8, 9).
- **Smaller fixes:** the vault's 45% and 18% no longer cited as numbers; the beats check matches the keys; the head's eye
  line chosen (25 below level) with an overlap limit; the stance's foot leads measured (left 0.48 ahead) and exempted by
  name; the right claw never plants in the load; the drop stated as a muscled level change; B's brace claw angle made
  consistent; outline numbers recomputed; B's carry and the heave's pushing foot written in full; the Sprint's hands
  described as forward; Garou marked as found by me; `gloveC0` cited in `WeaponController`; the `src/` provenance line
  corrected (HEAD 70831c3, the mapping at line 762); a J5 findings table (4.7); the checklist lines this plan overrides
  (14.1) and a differences step after every comparison film (14 step 5); one blocked carry per body added to the pick film.

## Revision notes (2026-12-11, second critique: contact, walls, releases, the checks)

- **The catch no longer puts the head and claws inside the fighter (new 4.8; 2.3, 8.2, 12 items 3-4, 15).** Solved
  against the held fighter's face at 2.5 for every frame a hold can start on: the head is 1.2 to 1.5 inside after a bite,
  0.9 in a coil, up to 0.4 in the skid, the reaching arm through the shin and hand, and the approach frame is inside too
  at float and skid speeds. Taken: a **cut** (no fade) into `BstTDrag`'s new frame 0, the duck (head at 2.40, claws wide),
  fired by per-frame reach arrays from the bake on the step before the pose would touch, on every screen. Rejected:
  `BstT` limited to 2.45 (it guts the stretch). Asked: a larger hold distance (question 14).
- **A point-blank press has its own load, `BstTClose`** (4.8, 8.2, 9 case 8b): the Beast sits back and slams its claws
  wide instead of reaching through a fighter within 4.5; previewed at four distances and two across offsets.
- **The stand-in reacts as the game will (8.3, 5, 12 item 1, 15, 16).** Measured from `HitLanded`: `HitFlinchBack` from
  behind, `HitFlinch` otherwise (`HitFlinchHeavy` cannot fire at 47), `HitSkid` through a front catch, the tilt spring
  (9.8 degrees at frame 4) and the shake (0.21). Nine variants; the head's contact line is their nearest face; the pair
  check runs all of them, the fades and the approach.
- **The buck no longer bobs back (3.1 item 7, 4.5, 6.7, 6.8, 7.6, 7.7).** 42-56 re-keyed on both bodies so the torso
  centre, the hips, the neck and the head's front rise or hold: the chest comes up by lifting the shoulders, the claws
  re-grip forward, the legs and slides re-solved; the head's eye line kept down (a sprinter's "set").
- **Walls (4.5, 4.8, 9 case 5, 12 item 2, 15, question 13).** `BstTStop` re-designed to reach no further than 2.4 (a side
  brace that bucks upward), `nearWall` runs always end in it by the reach rule with a 1-frame fade, a wall check and a
  real-wall film added.
- **A hold that lets go with no carry (8.2, 12 item 4, 9 cases 8 and 12, 14 step 8).** The stop, the ram or `BstTClose`
  swaps back to `BstT` at the shape's time; a carry-on release after 4 steps; `remoteStop` quiet for the local fighter in
  flight; previews for "held, then released" and "late carry from `BstTStop`" added.
- **The knee rule is measured by a tip-independent check (4.6, 4.7, 12 item 1, 15).** `knees.py` skips every frame tipped
  past about 41 degrees and cannot exempt frames; a `knee` check in `q_checks.py` measures the lead along the heading with
  written exemptions; `knees.py`'s expected output is stated.
- **The checks `bodycheck.py` cannot run are listed as tool additions (4.6, 6, 12 item 1, 15)**, each with a pass value
  and a proof case: `legtorso`, `headtorso`, `claws`, `pair` (a second rig), `reach`, `wall`, `frozen`.
- **Body B's groove arm is never frozen (7.1, 7.4, 7.5, 8.5, 14.1).** A dig, a bank, a yank and a hitch on every bite and
  rake, with numbers, a frame behind the chest.

## Revision notes (2026-12-11, third critique: the grip solves, the stance, the ram, the in-game number, the stop)

- **Bites 2 and 3 re-solved (gap 1).** The earlier text held the shoulder at "about 2.4" while body A's own chart put it
  at 2.05 on frame 13 and left out the shoulder's forward motion, so the printed slides (0.10, 0, 0.35) were wrong: the
  real ones were -0.13, -0.29 and +0.46 (the arm pushed into the shoulder, then past its cap). 4.2 now prints, for every
  pinned frame of all six bites (A and B, bites 1-3), the pose, the shoulder's height and distance ahead of the root, the
  claw's place from the shoulder, the distance and the slide, solved with one method (scratch `plans_v2/claw_rev3/`). The
  fix in the bodies: the chest holds the coil's pitch through the contact frame and the one after it and dives on the
  last pinned frame (A: 78, 78, 92; B: 56, 56, 70), the hips monotone; bite 1's spot also moved (3.18 ahead, 4.04 out)
  once the bank was counted. 6.1-6.5, 6.8, 7.2-7.5, 7.7, 3.1 item 2 and 15 carry the numbers; bite 3 is the tightest
  (0.05 of margin) and 4.2 gives the order of remedies.
- **The stance dependency (gap 2), new section 4.9.** Names the stance-bound sections (`BstT` 0-3/0-4 and 56-78,
  `BstTStop` 20-40, `BstTClose` 0-3), orders them after the Beast's wide-A re-pose (question 15, new), gives the wide-A
  version of the drop (leg tops out of the torso over 1-3, the right foot stepping in with one airborne frame) and of the
  rise (both feet stepping out, the sit into the base over 68-74), states how the moves' "no legs out to the sides" rule
  is met (a new `splay` check, 8 degrees, the stance-spot frames listed) and what `OWN_LEGS` and `STANCE_OWN_LEGS` do at
  the fade-in and the SwingEndFade. The header, 4.5, 4.6 (knee exemptions: none on the wide A; `legtorso` follows the
  keyed `knee_up`), 4.7 row 10, 6.1, 6.7, 7.2, 7.6, 12 items 1 and 9, 14 step 6b and 15 follow it.
- **The ram rebuilt around an unknown carry start (gap 3).** 8.2: feet in the air until 6, both claws slammed on 2 at the
  drive's own landing spot, a still strain 6-12 that waits on wall time, and the drive played by the distance carried
  from the root's first moving step (12 + 2 frames a stud), so every pin holds whatever the carry's start or speed; a
  start during the ram turns the claws into a 3-frame gouge. 8.3 defines `GAME_Travel_Carry` and the `GAME_Travel_Ram`
  family; the q_checks skate cases run at starts of 3, 6, 9 and 12 frames after the hold. 8.4 and 8.5 re-solve the carry
  grips and give the first frames of every claw and foot.
- **My own change inside gap 3:** the strain is a still hold, not the heel-pump cycle I first drafted, because a 6-frame
  cycle is a shiver and your 2026-12-11 word is that holds are held still; it also removes the time-jump exception.
- **The in-game acceptance number (gap 4).** 2.2: the claw tip's world slip 0.3 studs or less on the Beast's own screen,
  measured from a `PostSimulation` log; the clip played by `runDist`, not `shapeT`; a fallback (a `syncStuds` offset, or a
  short floor drag keyed after the pin); what other screens show (the drawn root's distance, or the wall-time fallback's
  1.8-2.2 slip). 3.1 item 2, 9 case 12, 12 item 3 (rewritten: `QShape.timeAt`, `QClip.dragTime`, the log), 14 step 10,
  15 and 16 item 2 carry it.
- **`BstTStop` key by key (gap 5).** New 6.11 (body A) and 7.9 (body B): feet off the floor 0-6 whatever it is entered
  from, claws slammed on 3 at 2.28 ahead, the buck up (A 2.25, B 1.95 at frame 5), the toes landing on 7 and 8 with
  solved legs, the living crouch with in-place re-grips, the rise; every key with its slide and its reach (2.38-2.39).
  Found while solving it: the clip ends in a guard whose left claw reaches 3.84, so "never past 2.4" holds for the head,
  torso and legs always and for the claws only until the arms go home (4.8, named exception; the `reach` check follows).
- **Not changed, flagged:** steps 6 and 9 of section 14 still call the `piece-reviewer`; your 2026-12-11 rule drops it
  unless you ask. I left them for you to strike rather than rewrite the review steps outside these five gaps.
