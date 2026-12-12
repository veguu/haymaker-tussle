# Dragon: forward Wingbeat (`DrgT`), the full animation plan (v6, 2026-12-11, for the owner's review)

**What changed since v5 (later the same day).** v5 was critiqued again, and four faults were found, each of which would
have shown in the first film, the first play test or the first check run. They were faults of the plan's own logic, not
of taste, and v6 rewrites the passages they lived in:
- **On other players' screens every floor landing would have planted the lead toe in the air.** v5 let the flight's
  ordinary slowing (its pace falls under 30 from frame 36.5) count as "the flight has ended", so on other screens the
  touchdown formula switched to full gravity about 8 frames before the flip and started the landing about 3 frames
  early (worked out in section 5.1). v6 separates three things v5 had folded into one: the wall test (counted only
  inside its window, frames 8-30), the flight being seen to end (the body seen on the floor after it was seen in the air,
  or the downward speed seen to drop by the flight's own end cut), and "running" for the formula. Each is defined in
  words and has spec cases.
- **The rule "no small reversal" was never defined, and the plan's own design failed it.** v6 defines a reversal two
  ways, each with its unit (a tracked end's velocity turning by more than 120 degrees; a joint channel's slope changing
  sign once it has moved 0.3 degrees back), names every designed turn of every clip (the T at 6-7 and the cup at 8 are
  now on the list; `DrgTWall` and every landing piece have their own lists), and runs the planned curves through both
  definitions on a scratch model before handing the plan over: they pass (section 3.1).
- **The landing was designed from one source, but most landings come from others.** `DrgTLand` started from the
  flare's peak (`DrgT` frame 46), yet the commonest landing, after an air Wingbeat, comes from the fall loop, and the
  fade would have thrown the arms up as much as 67 degrees and slammed them down 95: an undesigned second flap. v6 adds
  `DrgTLandFall`, the landing from open wings (frame 0 is `DrgT` 56, the fall pose), gives `DrgTStop` the same arms,
  chooses the reach by the source, and states for every source (the flare, the top V, the fold, the settle, the loop,
  the wall's rebound and its loop) what the arms and the lead leg do on frames 0-4, with the numbers worked out and
  checked on the hand-off previews (section 5.7).
- **Nothing stopped a landing piece when the body left the floor.** The move's lock ends 1.0 s after the press (game
  frame 60), while the settle plays to about frame 96, so a jump in that time, a walk off an edge, a key pressed to run
  on, or a block would have played braking steps on a body in the air or hidden the guard. v6 adds the rule that ends a
  landing piece in each of those cases (section 6.2, rule 1b and rule 3c) and the spec cases for it.

Everything v6 changed is listed in section 19. The v5 summary that follows is kept as it was written.

**What changed since v4 (later the same day), in one paragraph.** v4 was critiqued again against the code and the
owner's newest verdict, and six faults were found, each of which would have shown in the first film or the first play
test. The rule that ends the flight had no memory, so a standing press (flat speed 0, already "on the floor") would have
thrown the clip into its landing on frame 0. The landing was aimed at a moment the code never has: the Humanoid finds
the floor with the body still 0.78 studs up, and the feet meet it about 4 frames later, so v4's planted toe would have
floated. The landing was keyed on a root moving at a steady 25 studs a second, which only happens if the player's keys
do nothing; with a key held the body speeds up and with none it slows down, by numbers the code already fixes. The
startup does not hold the body still, so a press with a key held (how the move is aimed) slides and turns the planted
toes. v4 planned a fast tremble and a feet drift in its `LIFE` layer, the same kind of shiver you threw out on the Jet
Dash ("too much salt ruins a dish"). And the clip's first and last leg poses were the raw stance, not the stance the
game actually shows, so the lead leg would have swung about 24 degrees at both hand-overs. v5 rebuilds those passages:
- the flight's end is now remembered per fighter (a latch), with margins for other players' network lag;
- the touchdown is modelled in two steps, the Humanoid finding the floor and the feet meeting it, with the root's height
  given frame by frame and the measurement of it made a Studio visit BEFORE the landing is keyed;
- the landing splits at frame 8 (no foot on the floor there) into running on, a coasting settle, or handing back to the
  game's own legs, each keyed on its own real speed curve, and the game holds every planted sole where it touched;
- a question on holding the body still for the 0.1 s startup (the mechanism the Fireball already uses), with a designed
  fallback;
- no tremble, no drift, no reversal faster than about one every 8 frames anywhere, and the chest's settle made one ease;
- the clips start and end on the stance as the game shows it, and hand the legs back to the game before they end.

v5's changes are listed in section 18; v4's own changes from v3 are kept in section 17, and what each earlier version
got wrong is kept in sections 1.2 to 1.6.

**What this is.** The complete plan for the Dragon's new Wingbeat body, written so that the person keying it has nothing
left to guess. Nothing in it is built. It expands the design you agreed on 2026-12-07 ("go with your suggestions"):

- **option (a), the arms are the wings**: one big beat with the arms, then a glide, body only, posed so feathers can be
  added to the arms later;
- **one clip** for the floor and the air (no separate air version of the move; the endings are short pieces crossfaded
  in, question 1);
- **the Wingbeat keeps its falling ending.**

It replaces section 4 of `design/kits/ringout_mobility_anims_v1.md`. It does not change the move itself: the travel,
the arc, the gust, the cooldown and every combat number stay exactly as `CombatConfig.Specials.Wingbeat` has them. Where
this plan needs a decision that is yours (the move, a feel number, a taste call), it says so and asks in section 15.

**Your newest rule, which this plan is written to.** "focus 90% of our power on planning and the rest can do execution
once we have planned to perfection. our plans must be ambitious to the highest degree, no cut corners." So every beat
below names every part of the body, its frames, its curve, which part leads and which lags, what the camera sees, which
reference it comes from, and how the result is checked.

**What went wrong on the sister move, and what this plan does about it.** The Inferno's Jet Dash, attempt J3: "animation
lacks oomph, reads like a leaning slide"; and earlier, about every Q move, they "feel the exact same as the shift dash".
The cause (vault `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, last two
sections): one lean that grew over the whole move with nothing visibly driving the body, so the clip read as the game's
Sprint (a 36-40 degree lean, both fists forward) leaned further. J5 then failed review for keeping J3's held flight
outline behind a punchy start (`design/kits/plans_v2/research/jet_dash_J5_review.md`). And your verdict on J5 itself,
recorded in that review on 2026-12-11: "dash looks super weird, looks so wobbly and shivery. think you went way too
much on the whoe lively thing that it just looks weird. too much salt ruins a dish". The review traced it to J5's
`LIFE` layer (the hands juddering 1 to 2.5 degrees every 3 frames through the whole flight, the feet drifting) and two
small thrust pulses, which read as shiver, not power. That verdict was about J5, so here it is taste evidence, not a
rule; but this move is J5's sister and the same mistake would read the same way, so this plan takes it fully. This plan
answers all three in section 3: the Wingbeat's strongest pose sits on the set-off, every beat changes the silhouette by
a clear change of shape, no shape is held longer than about 8 frames during the travel, the arms (the part the Sprint
keeps together in front of the chest) spend the whole move outside the body's outline, and **nothing shakes**: the
oomph comes from the main poses and their timing, there is no tremble or drift anywhere, and no part reverses its
direction more often than about once every 8 frames (section 3.1, "Seasoning, not shaking").

**What this plan is built from** (all read in full for it):
- the reference study `design/kits/plans_v2/research/wingbeat_references.md` (written the same day; every reference
  below is studied there, with its frame sheets);
- the project facts `design/kits/plans_v2/research/wingbeat_facts.md` (every code fact and measured pose below comes
  from it, and I re-read the parts this plan leans on: `Core/QClip.luau` in full, `AnimController.luau` lines 168-191,
  830-852, 1037-1060, 1382-1400, `SpecialController.runT` lines 486-539, `MovementController.luau` lines 1490-1540);
- the Blender method `design/kits/plans_v2/method_blender_r6.md` (this plan uses its rig, its edit tool, its layers, its
  checks and its films, and does not repeat them; it only says what is particular to the Wingbeat);
- the move plan `design/kits/ringout_mobility_anims_v1.md` sections 0, 1, 4, 6, 7, 8 and 9;
- the J5 review, all ten findings and your verdict on J5 recorded below them;
- for v5, re-read in the code: `MovementController.luau` (the rest snap of the heading and the facing at lines 1013-1020
  and 2068-2079, `rootedUntil` at 368 and 553, the flight's end at 1504-1540), `Core/Momentum.luau` (the step, lines
  126-230: coasting, braking, accelerating and the rest snap), `CombatConfig.Movement` (lines 40-60),
  `SpecialController.luau` (`planted` at 394-406, `aimed` at 168-179, `runT` at 486-539), `AnimController.luau` (lines
  66-78, 828-857, 931-975, 1856-1866) and `LiveLegs.luau` (lines 1-40 and 144-205, the planting kick's held foot);
- the stance-legs plan another session wrote on 2026-12-11 (`design/kits/stance_legs_plan_v1.md`, its step C and the
  `STANCE_OWN_LEGS` list it added to `AnimController` line 78), because it may change the stance this clip starts and
  ends on;
- the Jet Dash plan `design/kits/plans_v2/jet_dash_plan.md` section 7 (its proposed code changes, which this plan shares
  and extends: `stop`, `sprintAt`, `sprintStride`, `swapToStop`, the `short` reason, the stubless export);
- the bird-landing study done for v4 (three slow-motion landings read with your YouTube helper; section 4.6);
- the vault (LihFolk Vault V2), only the folders that fit:
  - `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash", line 123; "Jump and landing", line 126);
  - `08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md` (the TL;DR, the
    table rows on arms still moving and torso turn time, "Parts take turns", and "Using it" item 4);
  - `08 Animation/04 Procedural/Flight Flocks and Path Animation.md` ("Wings: flap bursts and glides", lines 162-190);
  - `08 Animation/03 Authoring/Animating Creatures and Monsters.md` ("Flyers", lines 89-93);
  - `08 Animation/03 Authoring/Roblox Animation Guide 4 - Second Study, Reactions, Air and the Real Camera.md` (section
    3, "In the air", lines 71-89);
  - `63 VFX Creation/VFX Reference Library.md` (rows "Jump CROUCH", "Jump and FALL in the air", "Dash pose", and
    `uD8VGwMVEv8` on the Winged Assassin row; "ANIME EXAGGERATED FEEL" for the load-and-release principle);
  - `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (last two sections);
  - `56 Field Notes/Repeat Mistakes Checklist.md` ("Every piece", "Animation", "Movement and cutscenes").
- **Session Reviews read** (the rule: read the ones about the same kind of thing before planning):
  `56 Field Notes/Session Review - Cube Spike re-timed, its ending and catch (2026-12-06).md`, because it holds the only
  past lessons on a jump in this project ("the jump doesnt seem smooth he just randomly does it, making it unreadable";
  the clean pass was "a seven-frame sink and five-frame push, one height arc in the air ... a deep landing ... a
  steadying step"). None of the six reviews covers a glide or a Q move.
- the project memories this plan follows (each is named where it applies): whole body moves as one, the chest throws
  the arm, knee in front and foot behind, R6 poses must be possible, movement realistic and curved, animate a person not
  a path, learn R6 principles not copy clips, animations must flow, movesets serve ring-outs, don't jump to extremes,
  films at real speed, R6 aesthetics over anatomy, references are examples to learn from.

**How to read the evidence marks.** **(research)** = a reference in the study shows it; **(owner)** = your own words or
your own references; **(measured)** = read from code or clip data; **(vault)** = a vault note; **(mine)** = my own
choice or invention, open to your veto. Every number is a **starting value** for the keying, to be judged by eye at real
speed; the method's edit tool sets each one while looking, never as a table typed into a script.

**Frames.** Everything is at 60 frames a second. Clip frame 0 is the press. The strike (the set-off) is frame 6.

---

## 0. The plan on one page

**The move as the player will see it.** The Dragon gathers himself for a breath: his body drops and falls forward over
the balls of his feet, his head and shoulders go down with it, and at the same time both arms fly up and out of his high
Muay Thai guard into a tall V over his head. The body compresses while the arms open; from behind it reads as the
Dragon opening up (plan v1's words), with the body sinking under the arms. Then he throws everything into one stroke:
the chest drives down and forward, both arms whip down through a full T (the widest the body ever gets, about 5 studs
fist to fist) into a low wide A beside his hips, and both legs kick off behind him. That stroke lands exactly on the
set-off frame, when the body leaves at 90 studs a second and the gust behind shoves anyone there. For about a tenth of a
second he is long and low and fast, arms still finishing the stroke. As the speed bleeds away the arms rise slowly out
to the sides, past level and on up into a clear V at the top of the arc, as if loading a second beat that never comes
(plan v1's wording, agreed). Then, as the arc tips over, he folds his arms down and back and tips into the dive like a
stooping bird; then, like a bird about to land, he flares: the chest pitches up hard, both arms swing forward and up
into a tall U over his face, cupped, and the lead knee comes up. Only then do the arms open out and down into your
shoulder-height fall pose, hands turned up. On the floor he touches down out of the flare, the arms slam down into an A
as he sinks, and he runs on; in the air he keeps the open fall, the arms trading heights, until he finds the floor,
and then lands the same way. If a wall stops him, he brakes against it and falls; if he lands with no speed left, he
lands on both feet and comes back to his guard.

**Where the oomph comes from** (section 3 in full). The first half's oomph is five things that all happen on frames 4
to 10, the frames on which the path's pace changes fastest (90 to 81 studs a second over frames 6 to 9):
1. a load that no other move has (the arms up and out in a V while the body drops and falls forward over its toes) in
   the last 4 frames before the set-off;
2. the fastest motion in the whole clip, the arms' downstroke, peaking ON the set-off frame;
3. the chest thrown past its travel pose (to 52 degrees at frame 9), then settling back to it in one long ease;
4. the legs kicking back off the balls of both feet and flying up behind in 3 frames;
5. the contrast after it: a slow 15-frame rise of the arms, so the snap reads as a snap.
The second half has its own event, so it never becomes a held cross: the top V (frames 31-34), the fold into the dive
(34-41), the flare (41-47) and the settle into the fall (47-56) each change the outline from behind by more than 1.2
studs at the fists, measured in the game camera's space (section 3.5).

**What it never looks like.** Never the Sprint: during `DrgT` the fists are never together in front of the chest (the
Sprint's span is 0.95-1.29 studs; the Wingbeat's never drops under about 2.6 while in the air), the legs never cycle,
and the body leaves the floor by 4 studs. Never the Shift dash, which IS the Sprint at a faster stride. Never the Jet Dash
J5: no outline is held longer than about 8 frames, anywhere in the clip including the fall loop, the arms are below and
outside the hips rather than swept back along the body, and the lean peaks at 52, not 67. (The floor landing's run-off
does hand over to the Sprint's forward fists in its last frames; that is the run taking over, and question 9 asks you
whether you want that or a Muay Thai guard on the run.)

**The endings.** The clip's own timeline is the move as it plays in the air (the main use: getting back to the arena):
the beat, the glide, the top, the fold, the flare and the falling pose, which loops for as long as the fall lasts. Every
other ending is its own short clip, crossfaded in by code, keyed in the same Blender file on the same rig: `DrgTLand`
(a touchdown with speed straight out of the flare, the floor Wingbeat's landing: the arms still up in the U as the
feet reach, the heavy catch, and then, with a key held, running on), `DrgTLandFall` (new in v6: the same touchdown from
open wings, which is every landing after an air Wingbeat's fall and every landing on raised ground met before the flare:
the cross braced a little as the feet reach, then the same slam, catch and run-on, identical to `DrgTLand` from frame 8),
`DrgTLandCoast` (either touchdown with no key held: from frame 8 braking steps to a stop and back to the guard),
`DrgTStop` (a touchdown with little speed: both feet, back to the guard, with `DrgTLandFall`'s arms), `DrgTWall`
(stopped by a wall: brake, rock, fall) and `DrgTRun` (the move pressed while moving fast: the same clip with an
unplanted, tucking load). Which landing plays is chosen by the speed and by where the body is coming from, and every
source is worked out in section 5.7. A landing piece ends at once if the body leaves the floor (a jump, an edge), if
you block, or if your key takes the body back up to speed during the settle (section 6.2). The touchdown
pieces begin on the frame the Humanoid finds the floor, which on a floor Wingbeat is frame 46 with the body still 0.78
studs up, and their contact frame is keyed where the feet really meet the floor, about 4 frames later (section 5.1 gives
the root's height frame by frame). So the crossfade is over, in the air, before a foot is planted. After contact the
body's speed depends on your keys (the code already fixes the numbers: up at 45 studs a second per second with a key
held, down at 40 with none, down at 110 holding against the travel), so the landing splits at its frame 8, where no foot
is on the floor, into the ending that fits the real speed, and the game holds every planted sole where it touched
(section 5). This keeps the J5 lesson (a different ending is never a time jump inside one clip) and your "one clip":
one clip plays the whole move; the others are its endings, the way the Jet Dash's wall stop is planned. Question 1 asks
you to confirm that reading.

**What it needs before a key is set** (section 9): the method's Blender tooling (three of its files exist, committed by
another session; five do not exist yet); a rule in `Core/QClip` with its spec (the flight's end remembered per fighter,
the fall loop, the touchdown in two steps, the split at the landing's frame 8, the wall and the endings); two small
fixes in `AnimController` (a stun or knock must stop a clip with no `free` marker; the ending clips must be stoppable by
a new swing); a plant hold in `LiveLegs` (the existing planting-kick hold, extended); an exporter change for the new
markers and the seven clips; the clips listed in `OWN_LEGS`, handing the legs back before they end (your word needed:
question 7); a Dragon version of the leg-room tool; an outward allowance in the rig's shoulder box; the old `DrgT` taken
out of `gold/anim/dragon_moves.py` (blocked behind another session's uncommitted `gold/anim/to_game.py`); and **one short
Studio visit for measurements before the landing is keyed** (where the root really is when the Humanoid finds the floor
and when the feet arrive, how the body turns in a standing press with a key held), which can be made on today's game
because the flight's physics does not depend on the clip.

**What I need from you before the build** (section 15): thirteen questions. Question 13, new in v6, asks whether the
landing from the air may keep the wings open (a small brace, then the slam) instead of raising them again, which would
repeat the flare as a second flap. Five are decisions earlier revisions found:
whether the R6 crouch convention from your own "Jump CROUCH" row may be used for the load and the landing (question 8),
whether the floor landing may run on with the guard up rather than settle (question 9), whether you approve the
references I found myself (question 10), whether the V-up tell may stand in for your "compressed before the leap" on
this move (question 11), and, new in v5, whether the body may be held still for the 0.1 s startup of a slow press, as
the Fireball's is (question 12). Questions 5 and 6 (the startup's length and the press from a run) are asked with their
evidence, not left to the film.

---

## 1. What is wrong now, and how to tell

### 1.1 The clip in the game today

The game plays `KitMoves/DragonMoves.luau` `DrgT`, generated from `gold/anim/dragon_moves.py` line 69 and uploaded as
`77455946810296` on 2026-12-03 **(measured)**. It is 46 frames long, strike 6, `whole`, no `free`. It was made for the
Wingbeat before the ring-out rework, when the move launched the Dragon straight up. Measured pose by pose:
- the body stays upright the whole time (lean -5.5 to +5.8);
- on frames 1 to 6 the arms spread out and DOWN from the guard (the hands never rise above 4.35) and the right knee
  drives up;
- frames 7 to 22 are a near-static hold: the hands move 1-3 studs a second while the span creeps from 4.2 to 4.88;
- frames 23 to 46 go back to the stance, while the body is still flying.

**How to tell, in the game.** Press the Wingbeat from the floor and watch from behind at real speed. The Dragon hops
upright with his arms out and down and one knee up, then holds that statue while the game carries him 32 studs along a
4-stud arc, and stands back up into his guard in mid-air before he has landed. Nothing drives the body forward, the hold
on frames 7 to 22 sits exactly where the speed is highest, and from the air the stance comes back while he is still
falling. It is also on the redo list by date (made before 12-04; memory "Redo everything made before 12-04").

### 1.2 What plan v1 (section 4) would have got wrong

The reference study (section 11) and the facts file (section 8) found these faults in the first plan; this plan fixes
each:
1. **The breath before the stroke arched the chest back about 10 degrees.** Every take-off reference compresses forward
   (the eagle about 45, Meteor Crash Start 53, the redcube rocket jump 80-96, the Winged Assassin's dip) and you said of
   a dash "the body should be compressed before the leap, like a runner bracing for a sprint or a swimmer" **(owner)**.
   Here: a forward coil.
2. **The arms rose only to 30 degrees above level and the stroke began ON frame 6.** The guard already holds the arms
   about 45 degrees up, so 30 was a step down, and a stroke that starts at the set-off arrives after the burst of pace.
   Here: a tall V by frame 4, and the stroke starts before the feet leave, as the eagle's does.
3. **The arms finished "behind the hips, straight, palms back".** From the game's camera that is invisible (the toolbox
   FlameFlight clip is exactly that and reads as a plain column). Here: the stroke finishes low and OUTSIDE the hips.
4. **The rise held "chest 35, arms trailing back" for frames 12 to 20**, inside the Sprint's lean band and next to the
   Jet Dash's swept-back flight. Here: the low shape lasts about 8 frames and keeps moving.
5. **The float drifted the arms only 15 degrees.** Too small to read as a second shape. Here: the arms re-open fully.
6. **The falling ending pulled the arms in to the guard and tucked the legs.** Your own jump-and-fall stills show the
   opposite (arms out near shoulder height, feet behind, knee in front). Here: the glide spread flows into that pose.
7. **The landing and recovery would never have been seen.** At the end of every Wingbeat flight the flat speed is 25,
   so `FREE_AFTER` fades any `free`-marked clip out in 12 frames (measured: `AnimController.luau` lines 843-851). Here:
   the landing is its own piece, crossfaded in just before the touchdown (v5: started on the frame the Humanoid finds
   the floor, its frame 4 on the feet meeting it, section 5.1).
8. **"Nothing else for (a)" was not so.** Section 9 lists what is really needed.

### 1.3 What plan v2 got wrong, found on the 2026-12-11 re-check, and how to tell

1. **It planned legs the game would not show.** `AnimController` calls `LiveLegs.update` for every fighter every frame
   (line 1850, inside the `RunService.PreSimulation` loop that starts at line 1837; the `OWN_LEGS` argument is line
   1856), and `LiveLegs` passes each leg through `Core/Legs.bend` (lines 441-459) unless the playing clip is in
   `OWN_LEGS` (line 73, which lists only `BrzUp`). `bend` keeps the sole where it was keyed and rebuilds the leg as
   "pointed straight ahead, the knee in front of the foot": it erases any sideways splay and any turn of the foot,
   forces the leg's top at least about 0.35 in front of the foot, and pulls a foot back when its knee would sit too far
   in front of the body. How hard it acts is the product of four smooth ramps (lines 444-447): the chest's tilt (full to
   about 32 degrees, none past about 53), the leg's own tilt in root space (full to about 53, none past 72.5), the height
   of the leg's lowest corner above the root's floor line (full to 0.5, none at 1.2) and the leg facing forward. It
   treats a hanging leg in the air exactly like a standing one. Computed for this plan's own poses (section 6.8, scratch
   `plans_v2\wb_rev\bendgate.py`): it is nearly off only on frames 9-12, where the chest is at 49-52; on frame 7 it acts
   at about 0.6, on frames 14-18 at 0.4-0.6 (the chest at 42-45 is still inside the ramp: at 42 the chest's ramp alone is
   0.61), from frame 20 onward at 0.8-1.0, and on every frame of every ending clip at full strength. On straight legs
   trailing behind their knees it changes little (under about 1 degree), but it erases every splay, roll and turn-out,
   which is exactly what your landing note asks for. How to tell: run `legs_in_game.py` on any bake (it runs the game's
   own `bend` through Lune) and read the per-leg turn; on the old `DrgT` it reports 52 degrees at frame 28. The fix is
   section 6.8.
2. **The load's legs could not be built.** v2 sank the hips 0.35 studs with both feet planted, moved them 0.1 BACK, and
   slid the knees only 0.3-0.45 forward. A rigid R6 leg is one 2-stud block: with its sole on the floor, its top can only
   move on a circle about the edge that touches the floor. Fixed in section 4.1 with the edge-contact model below.
3. **The landing's lead foot could not stay planted as long as v2 said** (at 25 studs a second the body passes 0.42
   studs a frame over a planted foot). Fixed in section 5.2.
4. **The fall loop could lose a race with the game's end-of-swing fade.** The game stops any swing whose time passes
   `Length - SwingEndFade` (line 840; 5.4 frames before the end). Fixed in section 6.2: the rule runs before that check in
   the same update, the wrap keeps the overshoot, the padding is now 20 frames (section 4.8), and a track that ran out
   is restarted.
5. **Two build steps restarted on their own.** Both now say: a tiny one-change fix may be made and listed; any other
   flaw is shown to you as it is, with what went wrong, and you decide fix or restart.
6. **Small things:** the self-checks named `python`, which this PC does not have (Blender 5.2 is gone too; the bundled
   Python is now `C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe`); `legs_in_game.py` was
   missing from the checks; `AnimController`'s line numbers had moved by about 5.

### 1.4 What v3 still got wrong, found by the critique of 2026-12-11, and how to tell

v3 was reviewed against this plan's own rules the same day and failed in the places listed in section 17. The four
that would have shown first in the film:
1. **The second half held one cross.** From frame 26 to 56 and on through the fall loop the arms stayed within about
   15 degrees of level, and the only big changes were the chest's pitch and a knee, both of which the game camera hides.
   That is the Jet Dash's held outline again, moved to the second half. Now: a top V, a fold, a flare and a settle, each
   a change of more than 1.2 studs at the fists in the camera's space (sections 3.5, 4.5, 4.6).
2. **The legs' arithmetic left out the sole's edge.** A tilted rigid leg stands on its front-bottom edge, so its top is
   `2 cos(tilt) + 0.5 sin(tilt)` above the floor, not `2 cos(tilt)`: 2.01 at 27 degrees and 1.98 at 30, the stance's own
   height. v3's "sink 0.18 at 27-30 degrees" was no sink at all unless the toes went 0.22-0.25 under the floor, and its
   "heavy 0.45 drop" on landing put the toe 0.31 under. Redone in sections 4.1 and 5.2, with a real choice of how the
   compression is made (question 8).
3. **The landing happened inside its crossfade** (a world-pinned sole averaged with a carried one slides at about half
   the root's speed). Now the landing pieces begin before contact (section 5.1).
4. **The upper arms went into the head at the V.** Only the fist was checked. Now each shoulder slides out about 0.4 at
   the V and the shrug is at most 0.1 (section 4.1), and the bodycheck measures the whole arm.

### 1.5 What v4 still got wrong, found by the second critique of 2026-12-11, and how to tell

1. **The flight's end had no memory.** v4's rule said "a touchdown is coming, and the flight has ended (on any screen,
   the flat speed has fallen to 30 or less)". At a standing press the flat speed is 0 and the Humanoid is on the floor,
   so read literally that rule fires on frame 0 and crossfades the clip into its landing on every screen: the load and
   the stroke would never play. The same for a press at 18-30, and for other players' screens, where the clip starts
   from the press event but the speed arrives with the physics' network lag, so at clip frames 8-12 the speed seen can
   still be 0 and v4's wall test would have swapped in the wall reaction. How to tell: in the spec, a standing press
   with `grounded` true at frame 0. Now: the flight counts as running only once its speed has been seen over 60, and
   "ended by speed" means it was running and has since stayed at 30 or less for two updates (section 6.2).
2. **The landing was aimed at the wrong moment.** v4 predicted "the root back at standing height" (frame 48 on the
   arc) but keyed the contact on frame 46, where the Humanoid finds the floor with the root still 0.78 up; and after that
   frame the code cuts the downward speed to a fifth, so the feet really meet the floor at about frame 50. The toe keyed
   on the floor at 46 would have floated about 0.7 studs, or been pinned against a root height the game never has. How
   to tell: lay the arc and the code's cut frame by frame. Now: two steps (the Humanoid finding the floor at 46, the
   feet arriving at about 50.3), the root's height given for every frame from 42 to 52, and the Studio measurement of
   both made before the landing is keyed (sections 5.1, 11 step 0b).
3. **The landing was keyed on a speed the game never has.** v4 keyed the landing on a steady 25 studs a second. The
   code coasts the body down at 40 a second per second with no key held (25 becomes 18.3 ten frames after v4's contact,
   right on the 18 that decides whether the run takes over) and speeds it up at 45 with a key held (about 32), so v4's
   planted feet would have skated 0.04-0.08 studs a frame in both real cases, and the hand-off to the run would have
   fired or not by chance. How to tell: integrate `Core/Momentum`'s step over the landing's frames. Now: three speed
   curves, a split at frame 8, and a plant hold in the game (section 5).
4. **The startup does not hold the body still.** v4 said "the root does not move from the press". It does: `runT` does
   not root the body, so a key held at a standing press (how the move is aimed) speeds the root up (about 0.2 studs by
   frame 6) and turns the body toward the key (the heading snaps to it at once while the body is at rest, and the
   facing follows within a few frames), all under two planted toes. How to tell: `SpecialController.runT` has no
   `HeavyKickStarted` call, unlike `planted` (line 402). Now: question 12, and a designed fallback (sections 4.1, 6.4).
5. **It planned the shiver you rejected on the Jet Dash.** A tremble on both arms alternating every 2 frames at the top
   V, the trailing feet drifting, a head settle reversing every 3 frames, and a chest that settled down, up and down
   again inside 3 frames. How to tell: count the reversals per part on the `LIFE` layer and on the chest's curve. Now:
   none of them; one clear change of shape per beat (sections 3.1, 4.3, 4.5, 11 step 8, 12).
6. **The clip started and ended on a stance the game does not show.** With the Wingbeat's clips listed in `OWN_LEGS`
   the game shows their keyed legs, but the stance it shows the rest of the time is the `bend`-ed one (the lead leg
   turned 24.5 degrees, its middle 0.40 forward, facts section 12). So the lead knee would have gone back and forward
   again on frames 0-5, and swung about 24.5 degrees over about 9 frames after each ending, standing still. How to tell:
   compare `DrgStance` frame 0 with the `out` clip of `legs_in_game.py`. Now: the first and last leg poses are the
   stance as the game shows it, and the endings hand the legs back before they end (sections 4.1, 5, 6.8).

### 1.6 What v5 still got wrong, found by the third critique of 2026-12-11, and how to tell

1. **"The flight has ended" was true about 8 frames too early on other players' screens, so their floor landings
   would have planted the lead toe in the air.** v5 defined it, for every screen, as the latch set and two slow updates
   (flat speed 30 or less) in a row. But the flight's own pace falls under 30 from frame 36.5, so on every normal flight
   that test is met by about frame 38, and the touchdown formula, which on other screens chose its numbers by "the
   flight is still running", switched to full gravity and no cut while the flight was in fact still running. Worked
   from v5's own heights (section 5.1): at frame 43 (root 1.72 up, falling 17.2 a second) the wrong formula gives 4.27
   frames, under the 4.5 that starts a piece, so the piece started on 43 aiming its contact at 47.3, while the real
   contact is 50.26. The re-sync on the flip (frame 46) found the piece at about its frame 2.8 with 1.2 piece frames
   left and 4.25 real frames to go, wanted a playback speed of 0.28, was held at the 0.7 floor, and brought frame 4
   (the planted lead toe) on screen at about 47.7, with the root still about 0.6 studs up; the contact nudge only acts
   within a frame of the contact, so it could not pull it back. That is a toe planted 0.3 to 0.6 studs in the air on
   every floor Wingbeat anyone else watches. "Not seen to end" was also never defined. How to tell: run the formula on
   v5's table with v5's own definition of "ended". Now: the wall test, the end of the flight and "running" are three
   separate, defined things, and a spec case pins the remote floor landing to frame 46 at 0.94 (sections 5.1, 6.2, 6.6,
   9 item 4).
2. **"No small reversal" had no unit, and the plan's own strongest beat failed it.** v5 counted "a direction change" on
   "every joint's curve and every tracked end in the root's space" without saying what a direction change is. Read per
   axis, the fist's sideways position peaks at the T on frames 6-7 (a stroke through a T is always widest there), the
   arms' way loop turns at frame 8 (±100 at 4, ±84 at 8, ±100 at 10), the head on `DrgTWall` jolts back at 2 and comes
   forward by 5, and the chest turns across the hand-over from `DrgT` (falling toward 6) into `DrgTLand` (rising from 10
   to 24); none of those were named turns, and `DrgTWall` had none at all. A builder would have bent the stroke to pass
   or ignored the check. How to tell: read the check as written against section 4.9's chart. Now: a reversal is defined
   for tracked ends and for joint channels separately, every designed turn is named per clip, and the planned curves were
   run through both definitions on a scratch model and pass (sections 3.1, 11 step 6, 12).
3. **Every landing was designed as if it came out of the flare.** `DrgTLand`'s frame 0 is `DrgT` frame 46, and the
   other sources were left to "the hand-off previews". But a touchdown at 18 studs a second or more after an air
   Wingbeat with less than about 42 frames of fall, which is this move's main use, comes from the fall loop (arms at
   -6, lead leg 20 back): the 4-frame fade would have lifted the arms about 65 degrees toward the U and the lead leg back
   toward 60, then slammed the arms 95 degrees down by frame 8. That is a second flap and a backward kick on the
   commonest landing, found by nobody until a film. The same happened to `DrgTStop` after `DrgTWall` (the wall body
   lands about Wall frame 8, mid-rebound, against Stop's fall-cross frame 0 and its raise into a U) and to raised-ground
   touchdowns during the fold (arms at -25 lifted into the U). How to tell: blend each source into its landing over the
   4-frame fade and read the arms' rise before the slam (scratch `wb_rev6\blends.py`: 67 degrees from the loop's low arm,
   49 from the fold, 29 from the wall). Now: a second reach, `DrgTLandFall`, the source decides which reach plays, and
   every source's frames 0-4 are written down with their numbers (sections 5.2b, 5.4, 5.7).
4. **No case covered the body leaving the floor during a landing piece.** The move's lock (`Startup` 0.1 + 0.7 +
   `Recovery` 0.2 = 1.0 s after the press) ends at game frame 60, which on a floor Wingbeat is `DrgTLand` frame 14;
   `DrgTLandCoast` plays on to about game frame 96 and `DrgTStop` to its frame 36. A jump is allowed as soon as the lock
   ends (`MovementController` gates it only on `EndlagController:IsBusy()`, line 1279), and nothing in v5's rules
   stopped an ending piece when `grounded` turned false: the braking step and the rock would have played on a body 4
   studs up, with the plant hold off, which is exactly the "landing step in mid-air" acceptance item 7 fails. A key
   pressed during the settle under 18 studs a second showed braking steps under an accelerating body until `free`, and
   a block (F) stayed hidden under the settle (the block layer shows "over everything but a swing", `AnimController`
   line 989) for up to 0.6 s. How to tell: compare the lock's end with the pieces' lengths, and read the jump gate. Now:
   rule 1b ends a landing piece on leaving the floor or on a block, and rule 3c hands a settle to the game's legs when a
   key brings the speed back (sections 6.2, 6.7, 9 item 4, 13).

---

## 2. The actor, and the move the clip must fit

### 2.1 The acting sentence (mine; memory "Animate a person, not a path")

A tall, heavy Muay Thai fighter who has to get somewhere fast and has no ground to run on. He gathers himself in one
breath, dropping onto the balls of his feet with his head and shoulders going down while both arms fling open over his
head like a big bird about to leave a rock, and then throws everything into one stroke: chest down, arms whipping down
to his sides, legs kicking off behind him. The stroke costs him; it is the one hard effort of the move. For a moment he
is long and low and fast. As the speed bleeds away he opens his arms again, all the way up, ready for a second beat he
never needs; at the top he lets it go, folds his arms and tips into the dive. Then, like a bird coming in to land, he
flares: chest up, arms swept forward and up, lead knee up, braking. He comes out of it into a steady, watchful fall:
arms out wide at his shoulders, hands up, legs under him, ready to hit the floor and run on, or, over the void, still
holding his spread as he falls, looking for ground.

**His state, beat by beat.** Determined and gathering (the load); all-out effort (the stroke); riding it, almost
relieved (the dart and the rise); ready, then deciding not to (the top V); committing (the fold into the dive); braking
hard, eyes on the ground (the flare); steady but searching (the fall); heavy, absorbing, then moving again (the
landing); jolted and caught (the wall).

**How big the acting is.** A Q mobility skill sits in the middle of the size ladder: bigger than an M1 (which stays
plain), smaller than an ultimate. So the whole body performs the one stroke fully, pushed past real life as an anime
would (memory "Animate a person, not a path": exaggerate the acting, scaled to the rung), but nothing is added that the
move does not have: no spin, no second flap, no flourish. The fold and the flare are not a second flap: the fold is a
third of the stroke's speed and ends low and back, not low and out; the flare is a forward reach, not a downstroke.

**Small imperfections (memory "Animate a person, not a path").** The left arm starts the move about 1.1 studs further
forward than the right (the stance's lead guard, measured: its shoulder pivot sits 1.08 forward), so it reaches the V
one frame later and about 3 degrees lower; the right leg is the rear, stronger driver, so it kicks a little harder and
trails a little higher for the whole flight; the lead (left) knee is the one that comes up in the flare; the two halves
of the fall loop are not mirror copies.

### 2.2 The move in the game (measured; `wingbeat_facts.md` section 2, from `Core/QShape`)

The press starts the clip. After the 0.1 s startup the body sets off at **frame 6**, at 90 studs a second forward and
22.8 up. The forward pace eases as `25 + 65 * (1 - t/0.7)^2` and the arc is drawn under a third of gravity, so:

| Clip frame | Forward pace | Height above set-off | Path angle | What happens |
|---|---|---|---|---|
| 0-2 | (root still) | 0 | | the clip fades in over 2 frames |
| 6 | 90.0 | 0.00 | +14.2 | strike, set-off; the FOV widens 2 degrees; crescents and feathers fire |
| 7-8 to 19 | 81 → 56 | 0.4 → 3.4 | | the server's gust lands somewhere in here |
| 9 | 81.0 | 1.06 | | the steepest drop in pace ends (frames 6-9) |
| 12 | 72.8 | 1.95 | +12.6 | |
| 18 | 58.2 | 3.26 | +9.6 | |
| 20-34 | 54 → 32 | within 0.5 of the top | | the hang |
| 22 | 49.9 | 3.77 | | pace back to RunSpeed; the FOV push is gone |
| 27 | 41.2 | 4.00 | 0 | top of the arc |
| 36 | 30.3 | 3.29 | -17.6 | |
| 40 | 27.4 | 2.50 | -27 | |
| 46 | 25 | 0.78 | -39 | a floor take-off: the Humanoid finds the floor here, the flight ends "landed" and its downward speed (20.4) is cut to a fifth (4.1); the landing piece starts |
| 50.3 | 25 then by your keys | 0 (the root at standing height) | | a floor take-off: the feet meet the floor, falling from the 0.78 under full gravity after the cut (section 5.1) |
| 47 (51) | 25 | | | an air take-off's flight ends by distance (by the time cap if steering lengthened the path) |
| after 47 | 25 forward | | | the air case falls under full gravity from -4.3 studs/s: 5 studs by +12 frames, 10 by +18, 20 by +26, 40 by +37 |

Four facts from the code decide the shape of this plan:
- **The code never pitches the body** (measured: the flight sets `align.CFrame` to the flat travel only). Every tilt
  the viewer sees comes from the clip, and the root carries the 4-stud rise, so the clip's torso only bobs.
- **The flight ends at a flat speed of 25, always.** So a `free` marker would fade the clip out within 12 frames, floor
  and air alike. This plan gives `DrgT` **no `free` marker** (section 6).
- **A floor take-off's touchdown is about 22 studs a second down**, under the game's `Land` trigger of 34, so the game's
  own landing does not play after a floor Wingbeat. Any weight on landing has to be ours. And it happens in two steps:
  the Humanoid finds the floor while the body is still 0.78 up, then the feet arrive about 4 frames later (section 5.1).
- **After the touchdown the speed is the player's.** The flight hands the body back at 25 studs a second, and from the
  next frame `Core/Momentum` runs it from the keys: with none held it coasts down at `CoastDeceleration` 40 a second per
  second (to rest in 37.5 frames, 7.8 studs on), with a key along the travel it builds at `Acceleration` 45 toward
  `RunSpeed` 50, and with a key held against it (120 degrees or more off) it brakes at `BrakeDeceleration` 110 (to rest
  in 13.6 frames) (`CombatConfig.Movement`, lines 43-56; `Momentum` lines 185-230). The landing is designed for all
  three (section 5).
- **The shape is identical from the floor and from the air** (the glide replaces the vertical speed), so the travel
  frames above are the same in both cases until the floor or the fall takes over.

---

## 3. Where the oomph comes from, and how this differs from the Sprint, the Shift dash and the Jet Dash

### 3.1 The oomph, exactly

The vault's dash note says what reads as momentum rather than a slide: "an extra key at 0.045 s (upper body pushed 45%
further) and a settle at 0.255 s that goes 18% past upright before returning" (`Timing Spacing and Frame Charts.md`,
"Dash") **(vault)**. Mapped onto the Wingbeat's set-off at frame 6, the push-past lands at about frame 9 and the settle at
about frame 21. The Jet Dash lesson says the strongest pose belongs at the push, not at the end of the speed build
**(vault, field note)**. Every good take-off reference agrees: the redcube rocket jump unrolls 92 degrees of torso in 6
frames straight after its coil; Marco's arm-wings snap down in 4 frames; GPO's Tori goes from wings-up to a dart in
about 6 frames, pitch, sweep and speed all changing together **(research)**.

So the Wingbeat's first-half oomph is five things stacked on frames 4 to 10:

1. **The load (frames 1-4).** The body drops and falls forward over the balls of both feet: the hips go about 0.15
   studs down and about 0.7 forward, both heels come up so each leg stands on its toe edge tilted about 37 degrees with
   the knee in front (all that rigid legs allow from this stance, computed in section 4.1), the chest tips forward to 20
   degrees, the shoulders set down a little, and the head goes down with them (the top of the head drops about 0.32
   studs). At the same time both arms swing up and out of the guard into a tall V about 57 degrees above the chest's
   level (55 in the world), each shoulder sliding about 0.4 outward so the arms clear the head, the fists about level
   with the top of the head. No other move in the game opens both arms up and out before it goes (measured: the Sprint,
   the Shift dash, `DrgDash`, `InfT` and `Land` all keep the hands forward or swing them back), so these 4 frames alone
   say "Wingbeat". From behind it reads as the body sinking under arms that open (section 4.1, "What the camera sees",
   and question 11). It is short because the startup is 0.1 s; question 5 asks about that now, with a side-by-side of an
   8-frame load planned in the same file (section 4.11).
2. **The snap (frames 4-10), the fastest thing in the clip.** The arms cover about 100 degrees, from the V through level
   to about 42 below the chest's level, with their peak speed on frames 6 to 7, the set-off itself. At about 25 degrees a
   frame and 1.5 studs from the pivot to the fist, the fists move at about 35-40 studs a second in the body's own space,
   which is where the pros' fastest moves sit (bodystats: the redcube 42.9, sky thing 40.6) **(measured)**.
3. **The throw of the chest (frames 4-9), and its settle back (frames 9-20).** From the coil's 20 degrees to 52 at
   frame 9, past the glide's travel lean of about 42, then one long ease back to about 41 at frame 17, where it rides
   almost still (within half a degree) to frame 20 before the rise toward the hang takes over. The vault's rule would
   push the upper body 45% further than the travel lean, about 61 degrees, with an 18% overshoot on the way back. **52
   is a deliberate reduction** (about 24% further, not 45%), for three reasons: memory "Do not jump to extremes" (move a
   third to half of the way); the Jet Dash's 67 is the sister move that failed for reading as a Superman slide, and 61
   sits most of the way to it; and the pros' take-offs peak at 55-57 (the redcube, Meteor Crash Start). **The vault's
   second overshoot is left out on purpose.** v4 kept it (about 40 at 17, back to 42.5 at 20); but straight after it the
   chest rises toward 25, the same way it was settling, so on the chest's curve it made a dip and a bump inside 3
   frames: down, up, down. That is the kind of small reversal your J5 verdict called shiver, and on this move the return
   from 52 to the travel lean already IS the settle the vault describes ("pushed further", then back). The momentum
   reads from the 52 and the long ease out of it; the ride at 41 is a slowing, not a reversal.
4. **The legs' kick (frames 4-9).** The legs do not "extend" on the floor: a rigid R6 leg pivoting on its toe edge can
   only carry its top forward and down, so the push on the floor is the body falling forward over its toes (frames 4-6,
   section 4.2). The kick is what follows: on frame 7, with the root already 1.5 studs on its way, both legs swing back
   and up behind the hips and by frame 9 trail in line with the chest. From behind, the soles fly up toward the camera
   below the hips as the body goes.
5. **The contrast (frames 10-31).** After the snap the arms do not stop: the last fifth of the stroke spreads over a
   tail to frame 16 (the pros' "last 20% of the distance spread over a 10-frame tail") and then the arms rise slowly, for
   15 frames, all the way up into the top V. Marco's beat is snap 4, hold 8, rise 16: the slow rise is what makes the
   snap read as force **(research; question 10 asks you to approve this reference)**.

**The second half's own event (frames 31-56).** v3 had none, and the critique was right that from behind it would have
read as one cross for half a second. Now: the arms ride past level into a clear V at the top of the arc (+30 to +34
above the chest's level, about +31 in the world) as if loading a second beat (plan v1, agreed); as the arc tips over they
fold down and back while the chest tips into the dive (the stoop, frames 34-41); then the flare, the move's second
strongest pose: the chest pitches up from 38 to 6 degrees in 6 frames, the arms swing forward and up into a tall U over
the face (+66 above the chest's level, way about 40, their front faces turned forward: cupped), and the lead knee comes
up (frames 41-47); and only then do the arms open out and down into your shoulder-height fall pose (47-56). Every one of
those four outlines differs from the last by more than 1.2 studs at the fists in the game camera's space (computed,
scratch `plans_v2\wb_rev\cam4.py`; checked on the bake, section 12). The order is the order every bird in the landing
study follows: glide, raise, pitch up and reach forward and up, feet forward, contact with the wings high (section 4.6
and the study it rests on) **(research, 2026-12-11)**.

The beat sits on the same frames as everything else the game does at the set-off: the 2-degree FOV push (frame 6), the
crescent "wing" effects (frame 6, 2.2 studs either side of the root and 1 up, which is almost exactly where the fists
pass through the T: side 2.5, height 4.0) and the gust (frames 7-19). One moment, all at once.

**Seasoning, not shaking (your J5 verdict, taken as taste evidence for this sister move).** Everything above is a change
of the main pose, timed. Nothing in this plan adds life by shaking: there is no tremble, no jitter, no drift of the feet,
no "breathing" keyed onto a flying body. The rule this plan keeps for itself, on every part and every layer: **no small
reversal**. A part may turn back only at a named turn (the lists below); anywhere else a part turns back at most once
every 8 frames, and any secondary motion is one slow change of shape over at least 4 frames (a rise, a lag, a single
overshoot that settles), never a back-and-forth.

**What counts as a reversal (v6; v5 never said, and read per axis its own stroke failed it).** Two kinds of thing are
measured, each in its own unit, and nothing else is counted:
- **A tracked end** (each fist, each sole's centre and the head's top, in the torso's space, the same space
  `wobble.py` uses so that the chest's throw is not counted as the arm's; and the chest's top, in the root's space)
  **turns** on the frame where its velocity, taken over two frames (from the frame before to the frame after), points
  more than **120 degrees** away from its velocity on the last frame on which it was moving. "Moving" means faster than
  0.005 studs a frame; slower frames are skipped (a near-stop is the smooth check's business, not this one's), so a
  part that slows almost to a stop and goes back the way it came is still counted, because its direction before and
  after the stop is compared. A turn counts only after the end has travelled at least 0.02 studs since its last turn,
  so the bake's rounding cannot make one. The position's separate axes are **not** counted: an arc's widest point
  (the fist's sideways position peaking at the T on frames 6-7, where it reaches 2.68 studs from the centre line in the
  root's space) is a curve through a corner, not a turn back, and its velocity turns there by well under 120 degrees.
  (For comparison, the vault's measure of a robotic corner on a weapon's grip path is a turn over 50 degrees at more
  than 12 studs a second, `08 Animation/06 Pipelines and Tooling/Arm QA Metrics Reference.md`, item 12; a corner is the
  smooth check's job here, and this check is for turning back.)
- **A joint channel** (each rotation channel of the rig's controls in its `ZYX` Euler after Blender's Euler filter, and
  each slide channel: per arm its up, way, roll and the shoulder's three slides; the chest's lean, turn and roll; the
  head's three angles on the neck; the hips' height and forward offset against the root; per leg its tilt, its sideways
  turn and its knee slide), sampled on every frame of the bake, **reverses** on the frame of its extreme when its slope
  changes sign and the channel then moves at least **0.3 degrees** (0.005 studs for a slide) back from that extreme.
  The 0.3 is far under the J5 tremble (1 to 2.5 degrees every 3 frames), so that tremble would be counted on every
  turn, and far over the bake's rounding.
A reversal or turn passes if it falls within 2 frames of a named turn of that part, or at least 8 frames after the
same channel's (or end's) previous one. Anything else is a fail, however small, and is reported with its frame.

**The named turns, clip by clip.** A turn of a channel not listed for its part, closer than 8 frames to the one before,
fails.
- **`DrgT` and `DrgTRun`.** The arms: the V (4; the left arm's at 5), the T (6-7, the fists' widest), the cup (8, the
  way channel's turn at the bottom of the forward loop), the bottom of the stroke's tail (16, where the way also turns),
  the top V's overshoot (33), the fold (41), the flare's U with its sail-past (47-48); in the fall loop, each arm's
  trade at 66, 76, 88 and 96 (= 56). The chest: the set-off (6-7, where the body's forward fall over the toes hands over
  to the root and the chest's top turns in the root's space), the throw (9, with its one overshoot), the hang (29-32),
  the fold (41), the flare (47), and its roll in the loop at 66, 76, 88 and 96. The head: the throw's tip back held on
  the neck (7 to 14: it turns on 7 and turns again when it leaves the hold on 14), the fold (41), the flare (47), and
  its roll lag in the loop (59, 69, 79, 91: 3 frames after the chest's). The hips: the set-off (6), the lift on the downstroke (9-10), the dip
  on the upstroke (23), the flare (47). The legs: the load (4), the set-off (6-7), the kick (9), the sink's bottom (16),
  the hang (31), the fold (41), the flare (47), the settle into the fall (54-56), and their answer in the loop at 66, 76,
  86 and 96. `DrgTRun`'s load (0-6) adds the knees' tuck (4) and its legs' kick (7-9).
- **`DrgTWall`.** The head's jolt (back at 2, forward again by 5), the hit (4: chest, arms, legs, all turning from the
  flight into the wall), the rebound's end (12: the chest and the shoulders' slide), the fall pose (24 = `DrgT` 56),
  and the loop's turns 32 frames earlier than `DrgT`'s (34, 44, 56, 64).
- **`DrgTLand`.** Frames 0-2, the flare's turn carried over from `DrgT` (the arms' U peaks on 1, or on 2 from an
  earlier source, section 5.7; the chest, which was falling toward 6 in `DrgT`, turns and rises from 10 to 24: this is
  the same turn as `DrgT`'s 47, met on the floor a frame earlier); the contact (4: the hips, the lead leg); the catch
  (7-8: the chest's deepest, the arms' A, the hips' lowest, the lead leg's last planted frame and lift); the head's nod
  (9) and the end of its return (12); the right leg's step (plant 10, lift 14); from `free` on, the run-off's steps and
  the guard's shoulder counter-swing, one turn per half stride (9 to 15 frames apart in step with the Sprint, so never
  closer than 8).
- **`DrgTLandFall`.** Frames 0-3, the reach meeting its source (the arms bottom out where the source's motion meets the
  brace, section 5.7; the chest's small dip from a top-V source); the contact (4: the brace's top, the hips, the lead
  leg); and from 7 on exactly `DrgTLand`'s list.
- **`DrgTLandCoast`.** Frames 0-8 as `DrgTLand` (or as `DrgTLandFall`, if it came from that one: the swap is on frame
  8); the right leg's step (10, 14); the braking step (the left plants 18, lifts 23); the gather (28: the right plants,
  and the chest, which was coming up, starts its rock forward); the rock's peak (36); the arrival on the stance (44-50).
- **`DrgTStop`.** Frames 0-3, the reach meeting its source (as `DrgTLandFall`, whose arms it shares); the contacts (4
  left, 5 right); the lead foot's short step (lift 7, replant 9); the catch (8: the arms' A, the chest's deepest, the
  hips' lowest); the head's nod (9); the rock (the hips forward over the lead leg, 20); the arrival on the stance
  (27-36).

**Checked before handing the plan over (v6).** The planned curves of section 4.9's chart (a monotone cubic between the
chart's keys, which is what `AUTO_CLAMPED` Bezier handles give: no overshoot between keys) and the endings' chart
(section 5.6) were run through both definitions on a scratch model of the R6 body (scratch
`plans_v2\wb_rev6\turns.py` and `pieces.py`). Result: every turn and reversal of `DrgT` falls on a named turn; none is
unnamed and closer than 8 frames to the one before. The fist's velocity does not turn at the T (the stroke's sideways
peak is a curve) nor at the cup (the forward loop turns the way channel, which is named, while the fist's velocity is
still mostly the stroke's downward sweep); the head's neck channel turns on 7 and its top on 14, both named; the chest
turns on 9, 31, 41 and 47; the legs turn on 9, 16, 41 and 47 (once the legs are keyed as section 4.4 says: sinking to
about 10 degrees under the chest's line at 16, then hanging 40-45 behind vertical by 31; an earlier draft of the model
with the legs held further back at 16 made each sole turn twice on 18-21, which is the warning that goes with that beat:
the legs' tilt against the chest must move one way from 9 to 16 and one way from 16 to 31). The landing pieces turn
only at the frames listed above, and the chest across the `DrgT`-to-`DrgTLand` fade turns at `DrgTLand` 1 and 7, both
named. The same count is run again on the bakes (section 12), which decide.

The check for held shapes in section 12 is run on the main poses alone, with the `LIFE` layer muted, so nothing has
to shiver to pass it.

### 3.2 Against the Sprint (measured; `AnimClips.luau` `Sprint`)

| | Sprint | Wingbeat (`DrgT`) |
|---|---|---|
| Lean | 36-40, held, bobbing 0.35 | 20 (coil) → 52 (f9) → 41 (f17-20, riding) → 25 (f29) → 38 (f41, the fold) → 6 (f47, the flare) → 15 (fall) |
| Arms (world elevation) | fists forward and together, 30 up, span 0.95-1.29 | out of the outline always: V +55 (span ~3.6), T -3 (5.0), A -25 (~3.5), top V +31 (~4.8), fold -7 (~4.4), flare U +62 (~3.0, the fists above the face), fall -9 (~4.9) |
| Legs | cycling, feet swinging 0.46 in front to 2.67 behind | on the balls of the feet, then kicking back together and trailing together with the right foot higher; the lead knee up in the flare; never cycling |
| Strongest pose | none: a loop | the set-off, frames 6-10; second, the flare at 47 |
| Floor | never leaves it | climbs 4 studs, hangs, dives, flares |
| Rhythm | 0.30-0.51 s cycle, even | one burst, one slow rise, a top, a fold, a flare, one fall |

The lean crosses the Sprint's 36-40 band three times (around frames 14-21, 37-42 and 41-43) but never rests in it, and
on every crossing the arms are wide and the legs are trailing, so the outline is nothing like the Sprint's. The lean is
not what makes the Wingbeat different; the arms and the legs are. The one place the Sprint's fists appear is the end of
`DrgTLand` (frames 11-26), where the run takes over from the landing (question 9).

### 3.3 Against the Shift dash

The Shift dash has no clip: its body IS the Sprint at a stride of up to 1.8 (a cycle of 0.30 s), front-loaded over
about 0.2 s, never leaving the floor, never changing shape **(measured)**. So everything in 3.2 holds, and two more
things: the Shift dash is spent in 0.2 s while the Wingbeat's travel lasts 0.7 s with seven distinct outlines (section 3.5), and the
Shift dash has no load at all while the Wingbeat's 4-frame load is its tell.

### 3.4 Against the Jet Dash J5 (the sister move that failed)

J5 held a tipped body (54-64) with the arms swept back near level along the body (way ±145, span 4.5) for 22 frames
while the speed rose, and its only changes were two small hand lifts **(measured)**. The Wingbeat's nearest outline, the
low A after the snap (frames 10-18), differs in four ways: the arms are well below level (-42 to -57 in the chest's
space, -19 to -25 in the world) and out beside the hips rather than along the body (way about ±115, not ±145); it lasts
about 8 frames, not 22; it keeps moving (the stroke's tail, then the rise); and the lean peaks at 52 and is already
settling. And where the Jet Dash's speed built, the Wingbeat's falls, so its strongest pose is at the start by the
physics of the move as well as by design. J5's second fault, the held outline in the second half, is answered by the
second half's own event (section 3.1, last part): no 10-frame window anywhere in `DrgT`, the fall loop included, in
which every tracked end moves less than 0.30 studs on the main poses alone (section 12). J5's third fault, the shiver,
is answered by having none (section 3.1, "Seasoning, not shaking").

### 3.5 The silhouette from behind, beat by beat (what the player sees)

Each line is one outline; each differs from the one before by at least 1.2 studs at a fist in the game camera's space
(the rule in section 12; my estimates from scratch `cam.py` and `cam4.py` are given in brackets and are checked on the
bake, not trusted).

- frames 0-4: the guard opening into a **tall Y**, the head and shoulders dropping under it as the body falls forward
  over its toes (from the guard to the V, about 0.5 on screen at the fist, but the arms change side and height of the
  body: from hidden in front of the head to out beside it);
- frames 6-7: a **full T**, the widest the body gets (about 5 studs);
- frames 9-18: a **low wide A**, the body shortened (tipped away from the camera) and the soles showing below it (V to A
  about 2.1);
- frames 20-31: the A **re-opening** out to the sides and on **up into a V** (A to top V about 1.9);
- frames 31-34: the **top V**, still rising a little, held only as long as the top of the arc;
- frames 34-41: the V **folding down and back** as the body tips into the dive (top V to fold about 1.3);
- frames 41-47: the **flare**: the arms swing forward and up into a tall U framing the head, the torso rises in the frame
  as the chest pitches up, and the lead leg's sole comes up beside the hips (fold to flare about 1.9);
- frames 47-56: the U **opening out and down into the wide cross** of the fall, hands turned up (flare to fall about 1.7);
- the fall: the **cross falling and rocking** slowly, one arm up while the other goes down, the opposite leg answering,
  each arm turning back about every 20 frames, so it is never held and never shakes;
- the landing out of the flare (a floor Wingbeat): the arms **still up from the flare** as the feet reach for the
  floor, then **slam down into an A** as the body sinks, then swing forward into the run (a key held), or come in to
  the guard over braking steps (no key);
- the landing out of the fall (an air Wingbeat, the main use): the **open cross braced** a hand's breadth higher as the
  feet reach (no second raise: the flare has already happened), then the same **slam into the A** and the same run-on
  or settle (section 5.2b).

---

## 4. `DrgT`, beat by beat

How to read each beat: the frames and what the path is doing; then each part of the body, from the centre outward
(feet and hips, chest, head, arms, legs), because that is the order in which they are posed (method section 6.2); then
the curve between this beat and the next; then the overlap (which part leads, which lags, by how many frames); then
what the camera sees.

**The frame every arm angle is given in: the chest's own space.** The arms are keyed in forward kinematics on the
chest (memory "The chest throws the arm"), so every arm angle in this plan is measured against the chest: "up" is
degrees above (+) or below (-) the chest's own level plane (the plane through both shoulders at right angles to the
chest's up axis), and "way" is where the arm points within that plane (0 the chest's front, 90 straight out to its own
side, 180 straight back), written once for both arms (the left is the mirror). While the chest leans 15-52 degrees the
same arm points very differently in the world, so for the key poses the world elevation is given beside it, computed
(scratch `plans_v2\wb_rev\cam.py`, `cam4.py`): the V (frame 4: +57 on the chest, +55 in the world), the T (frame 7: 0 on
the chest, -3 in the world), the A (frame 16: -57 on the chest, -25 in the world: a big difference, because the chest
is tipped 45 degrees and the arm points back), the top V (frame 31: +30 on the chest, +31 in the world), the fold (frame
41: -25 on the chest, -7 in the world), the flare (frame 47: +66 on the chest, +62 in the world) and the fall (frame 56:
-6 on the chest, -9 in the world). The person posing reads the chest's numbers; the reviewer judging the film reads the
world's.

"Lean" is the chest tipped forward (+) in the world. Heights are above the floor with the body standing (the
HumanoidRootPart at 3); in flight they are relative to the root, whose path carries the arc. A leg's "tilt" is its
angle from vertical in the root's space (which is the world's, because the code never pitches the root), positive with
the foot behind its top.

A supporting chart of the main channels at the key frames is in section 4.9. It is a set of starting values for the
person posing, not something to type in.

### 4.1 Beat A, the load (frames 0-4; standing on the floor, or in the air with little flat speed)

**Which presses this beat serves.** `DrgT`'s load is the one for a press at a flat speed under 18 studs a second: a
standing press on the floor (the case it is posed for) and a press in the air while drifting slowly (the top of a jump,
after a launch that has spent its speed). A press at 18 or more, on the floor or in the air, plays `DrgTRun`, whose
load is unplanted (section 4.10): the game already chooses a clip's `Run` twin by flat speed at the press
(`AnimController:PlaySwing`, lines 1068-1072). From frame 7 the two clips are identical.

**The path, and what holds the body still.** v4 said the root does not move from the press. On today's code that is
only true with no key held. `runT` does not root the body (unlike `planted`, which roots the Fireball and the other
planted specials for their startup through `HeavyKickStarted`, `SpecialController` line 402), so `MovementController`
goes on running `Core/Momentum` from the held keys for all six startup frames, and the move is aimed with those keys.
What a key held at a standing press does (code read; the turn speed is measured in the Studio visit, step 0b):
- **it speeds the root up** along the key at `Acceleration` 45 studs a second per second: 0.006 studs on the first
  frame, 0.03 by frame 2, 0.10 by frame 4, 0.225 by frame 6, moving 0.07-0.08 studs a frame by frames 5-6;
- **it turns the body toward the key**: while the body is at rest (speed under `RestSnapSpeed` 1) and on the floor, the
  heading snaps to the key on the first step (`Momentum` lines 139-141), and the facing follows through the
  `AlignOrientation` (Responsiveness 60, unlimited torque and turn speed), "in a few frames": with W nothing, with A or
  D 90 degrees, with S 180, most of it before the set-off.
Both happen under two planted toes. The plan's answer is question 12: hold the body still for the startup of a slow
press (under 18 studs a second, exactly the presses that play `DrgT`) with the same `HeavyKickStarted` call the planted
specials use. The keys still aim the move, because `aimed` reads the raw keys (`movement:KeysAim()`, line 169), not the
heading; the flight then swings the body to its travel from frame 6, as section 6.5 already plans for an aim behind.
**If you say yes,** the root is exactly still on frames 0-6 and the load below is exact. **If you say no,** the fallback
is designed in section 6.4: the planted toes are held in the world by the game's plant hold, pivoting on their balls
under a turning body, and a press whose key is more than about 100 degrees off the facing plays the unplanted load of
`DrgTRun` on the local screen. In the air nothing is pinned, so the root keeps whatever slow velocity it had. Frames 0-2
are also the clip's 2-frame fade-in from whatever was playing.

**Frame 0 is the stance as the game shows it.** The arms, chest and head are `DrgStance` frame 0 exactly, translations
included **(measured, scratch `plans_v2\wb_rev\stance.py`)**. The legs are NOT the raw stance's keyed legs, because the
game never shows those: today every stance's legs go through `Legs.bend`, which turns the Dragon's lead leg 24.5 degrees
(its middle 0.40 forward, the knee brought over the foot) and the rear 9.3 degrees (middle 0.04) on every idle frame
(facts section 12). With `DrgT` in `OWN_LEGS` the game shows the clip's keyed legs, so if frame 0 were the raw stance the
lead knee would go back at the press and forward again into the load. So frame 0's legs are the `out` legs of
`legs_in_game.py` run on `DrgStance` frame 0 (the game's own `bend` through Lune), read and keyed exactly, translations
included. **If the stance-legs plan has re-posed the Dragon's stance by the time this is keyed** (`STANCE_OWN_LEGS` in
`AnimController` line 78 lists `DrgStance`), the game then shows that stance's keyed legs raw, and frame 0's legs are
those keyed legs instead; the build checks the list first (step 3). Either way frame 0 is exactly what the player saw
the frame before the press. Expected from the facts (the `out` clip decides): the lead leg turned about its sole from 13
degrees foot-forward to about 11.5 knee-forward, so it stands on its toe edge with its top about 0.8 forward of its
socket (the rig's knee slide), and the rear leg at about 12-21 degrees knee-forward on its toe edge.

**The raw stance, for the arithmetic below** (the `out` legs change only the legs): lean +1, the chest turned 16 degrees
to its right, the hands in a high guard at 4.35 and 4.23 high. The arms are slid in
the stance: the right shoulder's pivot (the point at the arm's inner face, 0.5 below its top, about which it turns) sits
at side 0.90, height 3.21, 0.48 forward, that is about 0.1 INWARD of its rest place; the left's at side -0.44, 3.17 high,
1.08 forward (0.56 inward and 1.08 forward). (The facts file's "1.39 side" for the right is the arm's centre line at
pivot height, whose rest value is 1.5, not the pivot; v3 and the critique both read it as an outward slide, which it is
not.) The feet: the right (rear) leg is tilted 12 degrees with its knee in front, standing on its toe edge (the
front-bottom edge, at forward -0.12 to +0.01, on the floor) with its heel edge 0.2 up; the left (lead) leg is tilted 13
degrees the other way, its foot 0.44 in front of its top (the stance's own fault, facts section 6), standing on its heel
edge (the back-bottom edge, at forward 0.0 to 0.13, on the floor) with its toe edge 0.2 up. Both leg tops sit 0.07 above
the hip line (the stance's own small slide up into the torso).

**Feet and hips: how a rigid R6 leg stands, and what that allows (computed; scratch `plans_v2\wb_rev\edge.py`).** An R6
leg is one 1 x 2 x 1 block aimed from its top at its Foot control (the method's rig: `DAMPED_TRACK` after
`COPY_ROTATION`), so a leg's sole always pitches exactly with the leg: there is no ankle and no separate heel lift. A leg
tilted θ degrees with its knee in front stands on its toe edge, and its top is then `2 cos θ + 0.5 sin θ` above the floor:
2.00 upright, 2.06 at 14 degrees (the most a leg can reach), 2.01 at 27, 1.98 at 30, 1.93 at 35, 1.85 at 40, 1.77 at 45.
And the top sits `2 sin θ - 0.5 cos θ` in front of the toe edge. So any knee-forward leg tilted under 30 degrees holds the
hips at or ABOVE the stance's height; the hips go down only when the legs tilt past 30, and every degree of tilt past
that also carries the leg's top forward, which the knee's slide (0 to 1.3, the rig's limit) and the hips' own forward
roll must pay for. The lead foot is the hard one: its toe edge, once the foot stands on it, is at about forward 1.05, so
its top has to go far forward. (These numbers were computed from the raw stance's soles. The game's `bend`-ed stance,
which is frame 0 now, already stands the lead foot on its toe edge, at a spot the `out` clip gives; the Dragon leg-room
run, section 9 item 8, recomputes every number in this list from the `out` soles before the load is keyed, and its
numbers win.) Computed against both feet's real edges, with the chest squared to 4 degrees:
- hips 0.15 down (hip line 1.83), rolled 0.35 forward: legs at 37 degrees, lead knee slide 1.47, past the rig's 1.3;
- hips 0.15 down, rolled 0.7 forward: lead knee slide 1.12, rear 0.09 (the pick);
- hips 0.18 down (v3's number), rolled 0.75 forward: lead 1.13, rear 0.10, legs at 39; possible, but with no margin
  left for frame 5;
- hips 0.35 down (v2's): not reachable on toe edges at any roll without the knee slide passing 1.3 or the rear knee
  sliding backward, which the rig forbids.
v3's model put the hips `2 cos θ` above the sole's centre and so planned a 0.18 sink at 27-30 degrees, which on real
edges is no sink at all unless both toes sink 0.22-0.25 into the floor. That is corrected here.

**The load, as posed (the rig-legal design; question 8 offers a deeper one).** The body drops and falls forward over the
balls of its feet, the way a sprinter in the set position or a swimmer on the block puts the weight before a forward
launch:
- **Lead (left) foot:** it starts as the game shows it, already on its toe edge with the knee a little in front (the
  `bend`-ed stance, about 11.5 degrees), so there is no rock from heel to toe to make (v4's frames 1-2 rocked a raw heel
  down flat and up again; on the game's stance that would have been a knee going back and then forward). Its toe edge
  stays on its spot from frame 0 to its last planted frame, 5, and the leg tilts forward about it, faster and faster:
  about 18 degrees at frame 2 and about 37 at frame 4, with the knee in front, the Foot control (the sole's centre)
  rising to about 0.30 above the floor so that only the toe edge touches. The lead Knee (the top's forward slide) drives
  forward fast, from the stance's (about 0.8, the `out` value) to about 1.1 at frame 4: the lead knee punching forward is
  the most visible part of the coil from the side.
- **Rear (right) foot:** already on its toe edge (12 degrees raw, a little more as the game shows it). Its toe edge stays
  on its spot (forward -0.05) from frame 0 to frame 6 while the leg tilts about it, to about 30 degrees at frame 2, 37 at
  frame 4 and 40 at frame 6, the sole's centre rising to 0.30 and then 0.32. Its Knee slides only a little (about 0.2
  at frame 2, 0.1 at frame 4, 0.04 at 6), because the hips' forward roll carries its top.
- **Hips:** from the hip line's 1.98 to about 1.92 and 0.35 forward at frame 2, and to about **1.83 and 0.70 forward at
  frame 4**. The drop is small (0.15) but real, and it comes with a forward fall of 0.7: the body is falling over its
  toes, which is the truer coil for a forward launch anyway.
- **What carries the "compressed" (answering the critique, and question 11):** the hips' drop (0.15) plus the chest's
  tip about the hip line (20 degrees: the neck drops from 3.98 to about 3.71) bring the top of the head down by about
  0.32 studs, and the shoulder line with it; nothing on the body goes up except the arms. There is no shrug: v3's 0.3
  lift of the shoulders made the outline taller and pushed the upper arms into the head (below).
The socket error the rig shows must read 0 on every planted frame: the hips' place is set by posing `Body` until it
does, never by a solver. The numbers above are the scratch model's and are re-read on the Dragon's own rig before the
load is keyed (section 9 item 8; section 11 step 2b); where they differ, the rig's readout wins and the journal says so.

**In the air (a slow press there).** The same keys, with nothing under the feet: the legs tilt knee-forward about 37
degrees and the soles come up 0.3 under hips that drop 0.15 and go 0.7 forward, which in the air reads as a small tuck,
knees forward and up, before the kick back. Nothing is pinned in the world, so nothing can skate. The film of a press
at the top of a jump judges it (section 11 step 14).

**What `bend` would do to this, and why the plan takes the legs off it.** If `DrgT` were not in `OWN_LEGS`, `Legs.bend`
would act at full strength on frames 0-6 (the chest under 32 degrees, the feet low). Both legs are "pointed ahead, the
knee in front of the foot" by more than 0.35 from frame 0 (the `bend`-ed stance) to the set-off, so it would change
their pitch little; what it would take away is the planted toes' pivot under a turning body (section 6.4) and, later,
everything in section 6.8. With `OWN_LEGS` (section 6.8) the game's own share of the legs ramps out over the first 5
frames while the keyed legs take hold, and because the keyed frame 0 IS the `bend`-ed stance, the two agree at the
press: the only difference left is inside the 2-frame fade from the raw stance track, at most about 2.5 degrees on the
lead leg for one frame (10% of the 24.5, from the two ramps' arithmetic; the hand-off preview measures it, section 12).

**Chest.** Tips forward from +1 to 20 degrees by frame 4 (pivoting at the hip line), and turns from 16 degrees to its
right to about 4 (squaring up), because a two-armed beat is a symmetric action and a symmetric action faces square
(vault Guide 4: "a jump's arms are symmetric ... when the whole body is doing one thing at once"). The squaring is itself
visible from behind as the shoulders levelling. The chest's roll stays at 0.

**Head.** Stays nearly level in the world with the eyes on the travel, so on the neck it tips back (up) about 15 degrees
against the forward chest by frame 4 (about 5 degrees forward in the world). It leads nothing in this beat.

**Arms.** Both arms rise and open out of the guard into a tall V: about **57 degrees above the chest's level, way about
±100** (a little behind the side plane), 55 above level in the world. On the way **each shoulder slides about 0.4
outward of its rest place and does not rise**: the right pivot from 0.1 inward to 0.4 outward (a slide of 0.5), the left
from 0.56 inward and 1.08 forward to 0.4 outward and 0 forward. Why: an R6 arm turns about a pivot at its inner face, so
at 57 degrees above level the arm's inner face swings in over the shoulder, and with the pivot at its rest place the
arm's inner face sits at about 0.44 from the body's centre line at the head's middle height, against the head's
half-width of about 0.625: about 0.2 inside the head (v3, which also lifted the shoulders 0.3, put it about 0.37 inside).
With the 0.4 outward slide and no lift, the inner face is about 0.78 out at the head's middle height and 1.05 at its top,
**about 0.16 clear of the head** all the way up (computed, scratch `cam2.py`; the whole-arm pairs are measured on the bake,
section 12). The slide is R6 aesthetics over anatomy (memory: slide parts when it looks more real), and from behind it
reads as the shoulder blades spreading under the wings. **The V's fist** (each arm's end) is then at side about 1.80 from
the centre line and, with the 0.15 drop and the 20-degree tip, at about 4.75 high and 1.6 forward of the stance: about
level with the top of the head (4.80), outside it. The arm's top end still enters the torso's shoulder corner, as every
raised R6 arm does (its pivot sits inside the arm's top quarter); the bodycheck measures that pair too (section 12).
Each arm's roll is keyed flat (its front face down) at the V, ready for the stroke (for the future feathers; it changes
nothing visible on a bare R6 arm, research P12). The right arm reaches the V at frame 4; the left at frame 4.5 to 5 and
about 3 degrees lower (section 2.1, imperfection).

**The curve into frame 4.** An ease into the load (method section 7, "a coil"): the arms accelerate out of the guard
on frames 1-2 and slow into the V, but not to a stop: the V is a soft turn at the top of the stroke, not a hold. The
hips ease into their lowest point at frame 6, not 4: they keep falling forward under the stroke. The load's extreme is
typed `EXTREME` on the arms and the chest at frame 4.

**Overlap.** The lead leg and the hips start first (frame 0-1, the lead leg tilting over its toe and the forward
fall), the chest a frame after (frame 1), the arms a frame after that (frame 1-2, then fast), the head last (it counters
the chest's tip from frame 2). Centre outward, as in any action (vault Guide 8).

**What the camera sees.** From behind: the guard's fists, hidden in front of the head, burst up and out to either side
of the head into a Y, the shoulders level as the chest squares, and the head and shoulders drop about a third of a stud
under the rising arms. The outline as a whole grows taller (the fists go from 4.35 to about 4.75); what drops is the
body inside it. So the tell reads as **the Dragon opening up**, plan v1's words, with the body sinking under the
opening: not as a crouch. At real speed this is about 3 frames at full weight (the fade covers 0-2). From the side: the
body falling forward over the balls of its feet, the lead knee punching forward, both heels up, the chest forward and
the arms high: the eagle's loaded shape on a person. The toes do not move on the floor (question 12 yes) or pivot on
their spots under a turning body (no; section 6.4).

**Against your "Jump CROUCH" row (library), what is taken and what is not.** Taken: "squished first and THEN spring up"
(the body goes down before the legs kick), the legs never behind the torso during the load (both feet stay under and
just behind the hips), one leg out in front with its knee well forward (the lead). Not taken, and why: "arms hang IN
FRONT of the body, down-forward" (this move's arms are the wings and its tell is their opening; a jump's arms belong to
a jump); "legs shifted up into the hips (R6 bent knee = leg off its joint)" (the method and the J5 review, finding 6,
forbid a leg's top sliding into the torso beyond the stance's own 0.07, so this plan does not do it without your word:
question 8 asks, and shows what it would add). Whether this opening tell may stand in for "compressed before the leap"
on this move is question 11.

**Where it comes from.** The forward coil with the arms loading up: the eagle on its rock, Meteor Crash Start (the arms
to overhead while the chest pitches 53 forward and sinks 0.85: proof that an R6 can hold that loaded shape), your
"compressed before the leap", and the Winged Assassin's dip **(research, owner)**. The balls-of-the-feet set: the
sprinter's and swimmer's starts you named, worked through rigid legs **(owner, mine for the numbers)**. Squaring the
chest: vault Guide 4. The outward shoulder slide: memory "R6 aesthetics over anatomy", and the pros' shoulder slide of
1.1-1.9 studs (bodystats) **(research, mine for the amount)**. The angle and the 4-frame length: mine, forced by the
startup.

### 4.2 Beat B, the stroke and the push (frames 4-10; the set-off is frame 6)

**The path.** Frame 6 is the set-off: the root's velocity becomes 90 forward and 22.8 up, climbing at 14 degrees, so
frame 7 is the first frame on which the root has moved (1.5 studs forward and 0.38 up in one frame). The pace drops
fastest on frames 6-9 (90 → 81). The gust lands between frame 7-8 and frame 19.

**Feet and hips.** Frames 4-6 are the last of the floor, and the body keeps falling forward over its toes: the hips go
on to about 1.80 and 0.80 forward at frame 5 and **1.78 and 0.85 forward at frame 6**, the lowest and furthest forward
they get. On a rigid leg pivoting on its toe edge this forward-and-down fall IS the push: the top of the leg can only
travel forward on a circle about the toe, and the drive the viewer reads comes from the body going over the toes and
then the legs whipping back. The lead (left) foot's last planted frame is **5** (its leg about 39 degrees, its knee
slide about 1.08): it is switched with the method's three-step `lift` on frame 5 (snap to where it stands under its pin,
key, then `plant` 0 on frame 6), so its toe leaves on 6. The rear (right) foot's last planted frame is **6**, its leg
about 40 degrees from vertical with the knee in front, its sole's centre 0.32 above the floor and only its toe edge
down: the push line from the rear toe through the hips toward the thrown chest. It is switched on frame 6, so it leaves
on frame 7, the first frame the root moves: at 90 studs a second no planted sole could follow the root for even one
frame (the leg would need to reach 2.15 studs from its toe to its top, past its length), so 6 is the latest any foot can
stay down. Each switch is made with the socket error read as 0 on the last planted frame, so no sole pops.

From frame 7 the Feet are carried, swinging back and up behind the hips: by frame 9 both legs are straight-ish and
trailing nearly in line with the tipped chest, the body one long diagonal from head to feet, like a swimmer off the
block. Each Knee slides back toward about 0.2 studs forward of its socket by frame 9 (from 1.08 and 0.04), so even
trailing, the knee reads in front and the foot behind (your jump-and-fall stills). The right leg trails about 15 degrees
higher than the left (the rear leg drove harder) **(owner's stills: "one foot a little higher")**. The hips lift slightly
against the path on frames 7-12 (about +0.12 relative to the root): the body rising on the downstroke (vault "Flyers":
"a powerful downstroke ... body lifts").

**Chest.** Starts its throw at frame 4, has its fastest pitch change on frames 5-6, and arrives at 52 degrees at frame
9, typed `EXTREME`: past the travel lean, the vault's "pushed further" (scaled down on purpose: section 3.1, item 3). Its
turn goes from 4 degrees to 0 by frame 8. Its roll stays 0.

**Head.** Lags the chest by about 2 frames: it tips forward with the throw, but less, so the eyes look along the climbing
path, reaching its own extreme (head pitched furthest forward in the world) at frame 11, two frames after the chest:
the throw arriving at the head last. From there it eases back with the chest in one move, no second bob (v4 keyed a
3-degree overshoot and return at 11-14 and again at 19-22, two reversals inside 11 frames on the part the camera looks
at most; dropped as shiver). **Its tip back on the neck is held to
about 22 degrees on frames 7-14** (v3 had about 30): with the chest at 52, a head tipped 30 degrees back on its neck
sinks its back-bottom edge about 0.3 studs into the top of the torso. At 22 the eyes still look ahead along the path in
the world (the head about 30 degrees forward of upright) and the sink is under 0.15; if the bodycheck still finds the
head inside the torso, the head slides up its neck by up to 0.1 on those frames (R6 aesthetics over anatomy) rather than
tipping less.

**Arms.** The stroke. From the V at frame 4 (+57 on the chest) they come down through the chest's level at about frame 7
(-3 in the world: the T), to about -42 at frame 10 (80-85% of the stroke done), keyed `EXTREME` at frame 10. Their speed
peaks on frames 6-7 at about 25 degrees a frame. On the way down the arms sweep a little FORWARD at the bottom of the
stroke (way from ±100 at the V to about ±84 at frame 8: the fists come forward past the body's sides, the "cupped" bottom
of the swan's and GPO's strokes) and then back again (way about ±100 at frame 10, heading for ±115 in the tail). That
small loop matters twice: it makes the fist's path an ellipse rather than a line (no dead reversal at the bottom; method
smooth checks), and it gives the side view a forward-back component. Both shoulders slide back in from 0.4 outward to
about 0.1 outward by frame 8, the shoulder line narrowing as the arms come down (from frame 8 to the top V the arms are
low or level, where the rest place clears the head easily). The roll stays flat (front face down) through the stroke.
The left arm, a frame behind at the V, catches up by frame 7 and is level with the right by frame 8 (the stroke is one
action).

**The curve.** The stroke is the method's "push or snap": the V key's outgoing handle short, the frame-6/7 passing key
steep with `AUTO` handles (the speed peaks ON the set-off, never easing into it), and the frame-10 extreme's incoming
handle long enough that the arms are still moving fast into it: two frames after the peak the arms must still be at
more than half their top speed (vault "Pro Motion Measured": the pros at 54% two frames after, ours were at 3%). The
chest's frame-9 extreme is `AUTO` on its incoming side so the curve sails a little past 52 and comes back (the one
overshoot the throw has), then `ALIGNED` and long out of it into the ride at 41 from frame 17 (section 4.3).

**Overlap, in order.** The hips' forward fall leads (it started in the load and peaks at 6); the chest starts its throw
at frame 4 (it throws the arms: memory "The chest throws the arm"); the arms start down on frame 4 from the turn at the
top of the V and peak about one frame after the chest's peak pitch speed; the lead toe leaves on 6 and the rear toe on 7,
a quarter to a third of the way through the stroke (the eagle's feet leave about a quarter of the way into its
downstroke); the legs' whip back peaks on 7-8; the head trails the chest by 2 frames. The parts are scattered by 1 to 3
frames, as the pros' are ("On R6 the parts peak together on average ... scattered by 1 to 6 frames", Pro Motion
Measured).

**What the camera sees.** From behind: the Y snaps through a full T (frames 6-7, about 5 studs wide) as the body shoots
away, the head ducks down in the frame as the chest throws forward, the outline shortens, and the soles show below the
hips as the legs kick back toward the camera; the arms end low and wide beside the hips. From the side: the body falling
forward over its toes unrolls into one long diagonal, the arms sweeping down and a little forward past the hips and then
back.

**Where it comes from.** Stroke before the feet leave: the eagle (feet off at about 23% of the downstroke). Fast down:
Marco (4-frame snap), GPO Tori (about 11 frames down), the vault's flap model (downstroke 42% of a beat, "fast,
powerful"). The forward cup at the bottom: the swan and GPO. Pitch, sweep and speed changing together: GPO's fly-off
(about 6 frames). The chest pushed past and settling: the vault's dash note; the redcube's coil-then-unroll timing (not
its arm path, which leads upward like a human jump). The legs' push off both feet: the birds, the Winged Assassin and
Deepwoken all launch off both legs **(research)**. The push as a fall over the toes: the rigid-leg arithmetic above
**(mine)**. The legs trailing with the knee in front and one foot higher: your stills **(owner)**. The angles: mine.

### 4.3 Beat C, the tail of the stroke and the dart (frames 10-18)

**The path.** Climbing at 13 to 10 degrees, the pace dropping from 77 to 58; the body is 1.5 to 3.3 studs up. The gust
is still landing on anyone behind (to frame 19).

**Feet and hips.** The legs stay together and trailing, the right foot higher. As the chest begins to settle, the legs
sink a little relative to the chest's line (about 10 degrees) so the body stops being a straight board: the start of
the slight curve the hang will have. The hips stay a touch high against the path until frame 12, then ease back.

**Chest.** Settles from 52 (frame 9) to about 44 by frame 14 and on, in one ease, to about **41 at frame 17**, where it
rides almost still (it drifts from 41 to about 40.7 by frame 20, never back up) before the rise toward the hang takes
it on toward 25 (section 4.4). The handles: `ALIGNED`, long out of 9, and a flat but still-moving slope through 17-20
(the curve's slope never changes sign there, so the smooth check sees a slow stretch, not a stop or a reversal). The
return from 52 to the travel lean is the vault's settle; its second overshoot is left out (section 3.1, item 3).

**Head.** Lifts a little on the neck (eyes still along the path) as the chest settles, lagging it by 2 frames, in one
ease with no bob of its own.

**Arms.** The stroke's tail: the last fifth of the stroke spreads over these frames (Pro Motion Measured: "the last 20%
of the distance spread over a 10-frame tail"). From -42 at frame 10 the arms drift on to their lowest, about -57 on the
chest (-25 in the world), at frame 16, and sweep back to way about ±115: a low wide A beside and a little behind the
hips, the fists about 1.7-2.1 studs out from the centre line on each side, well outside the torso (which is 1 stud
either side). At frame 16 the arms turn (not stop) from going down-and-back into going up-and-out: because the way is
still moving back while the elevation bottoms out, the fist's path rounds the corner instead of reversing. Their roll
begins to turn edge-on (toward 70 degrees by frame 24) as the upstroke begins: the wing feathering for the recovery,
for the future feathers.

**The curve.** The arms' tail is a long `ALIGNED` ease out of the frame-10 extreme into the frame-16 bottom, keyed as a
`BREAKDOWN` (the pose that decides the arc of the loop), with the bottom's handles aligned so the curve passes through
smoothly.

**Overlap.** The arms are the last part still finishing the beat (they lag the chest's settle by about 3 frames: the
chest begins settling at 9, the arms keep going down until 16). The legs drift last of all.

**What the camera sees.** From behind: the low A, the body tipped away, the soles below. This is the closest the move
comes to the Jet Dash's outline, and it lasts 8 frames and keeps changing (the arms still going down and back, then
turning). From the side: the long diagonal softening, the arms trailing low behind the hips, the "dart" GPO's Tori makes
after the fly-off and Marco's swept arrowhead in fast travel.

**What the game's legs would do here** (if `DrgT` were not in `OWN_LEGS`; section 6.8): on frames 9-12 almost nothing
(the chest at 49-52 shuts `bend`'s chest ramp), from 14 on about 0.4-0.6 of full strength, which on straight trailing
legs changes their pitch by under a degree but erases the 0.1-0.3 studs the feet drift apart and any turn of a foot.

**Where it comes from.** Marco's low "A" held about 7-8 frames after the snap, GPO's dart, and the vault's stroke tail
**(research)**. The bottom of the stroke outside the hips, not behind them: the references against plan v1's swimmer
(the butterfly's push past the hips hides from behind) **(research)**. The settle back to the travel lean: the vault's
dash note **(vault)**, which goes past and back; its second overshoot is left out by my reading of your J5 verdict. The
numbers: mine.

### 4.4 Beat D, the rise into the top V (frames 16-31; the top of the arc is frame 27)

**The path.** The climb flattens from 10 degrees to level at frame 27; the pace falls from 61 to 38. From frame 20 the
body is within half a stud of the top: the hang begins.

**Feet and hips.** As the chest rights, the legs swing under the body a little, but stay behind: by frame 31 they hang
about 40-45 degrees behind vertical, the left (lead) knee about 0.3 studs further forward than the right, the right
foot still about 0.25 studs higher. They drift a little apart (about 0.3 studs between the feet, by turning each leg out
a few degrees about the hip, which only `OWN_LEGS` keeps). The hips dip about 0.08 relative to the path on frames 20-26
(the body dips on the upstroke, out of phase with the arms; vault "Flyers") and come back level by frame 31.

**Chest.** From the ride's 40.7 at frame 20 it eases up to its least lean of the climb, about 25, at frame 29, just
after the top: the body lifts its chest as it opens up and stalls, a hang, not a slide. Turn and roll stay near 0,
drifting 1-2 degrees.

**Head.** Lifts with the chest, 2 frames behind it, then from about frame 28 starts to tip down a little: the eyes
moving from the travel to the ground ahead.

**Arms.** The slow upstroke, longer than v3's and going further. From the bottom at frame 16 they rise out to the
sides, coming forward from way ±115 to about ±100 as they rise (so from behind they open out sideways, in the frontal
plane), passing the chest's level at about frame 24 and going on up, past where v3 stopped (+12), into a **clear V at
+30 on the chest (+31 in the world) at frame 31**, keyed `EXTREME`, the fists at about 4.1 high relative to a standing
body, beside and a little above the shoulders. Their speed peaks around frame 23 at about 8 degrees a frame (a third of
the downstroke's 25). The roll turns edge-on during the rise (about 70 degrees at frame 24, the R6 arm's equivalent of
the wrist leading and the tip trailing) and back to flat by frame 31. The roll's rate stays under 10 degrees a frame
(the limit for any limb is 17; memory "Animations must flow"). Each shoulder slides out about 0.15 as the arms pass
level (the V at +30 is far lower than the load's +57 and clears the head with that; section 12 checks it).

**The curve.** Ease in and ease out (`AUTO_CLAMPED` at the bottom key, `AUTO` through the passing level, `AUTO` into the
V so the arms can sail a few degrees past +30 in beat E): a slow, smooth rise, 15 frames against the stroke's 6,
nothing like it in speed. This contrast is part of the oomph.

**Overlap.** The arms lead this beat (it is their recovery); the chest follows 2 frames behind (it rights as the arms
open); the head 2 frames behind the chest; the legs last, 3-4 frames behind the chest.

**What the camera sees.** From behind: the low A opens slowly back up to the sides and on up into a V, the chest rises
in the frame, and the soles sink out of view under the hips. This is the second big change of outline (about 1.9 studs
at each fist on the screen), and it arrives on the top of the arc. From the side: the body coming up from the diagonal,
the arms rising beside it and above it.

**Where it comes from.** The slow rise after the snap: Marco (about 16 frames), GPO (about 15), the vault's 58%
upstroke **(research)**. The rise ending in a V high enough to read as the next beat being loaded: plan v1's "getting
ready for a second beat that never comes", which you agreed on 2026-12-07, and Marco's V glide **(owner, research)**.
Arms leaving the outline: the behind-camera flight system `i-1Dhyp9yLM` and Deepwoken's Starkindred glide
**(research)**. The body bob out of phase: vault "Flyers" and the flap model's body bob.

**Why not the vault's "burst ends mid-downstroke, wings level".** The flight flock model ends a burst with the wings
level so the glide pose is reached smoothly. For one beat followed by a 0.7 s glide, that would leave the arms at level
from frame 7 onward, one outline for the whole glide: exactly the held shape that failed the Jet Dash. Marco's pattern
(snap, low, slow rise) gives two outlines and the speed contrast. Why Marco's timing rather than your own Winged
Assassin's: the Winged Assassin's first downstroke comes at the apex, to hold a hover, after a dip; its rhythm is
"rise, then beat to stay up", which is a hover move, and ours is "beat to go, then ride it". Marco is the only studied
reference with one beat that launches a long forward glide (question 10 asks you to approve him as a source).

### 4.5 Beat E, the top V and the fold (frames 31-41)

**The path.** The top was at frame 27; by frame 34 the body has left the half-stud band and the path tips over: -13
degrees at 34, -27 at 40. The pace falls from 35 to 27.

**The top V (frames 31-34).** The arms arrive at +30 and sail on to about **+34 at frame 33** (`AUTO` overshoot), way
coming forward from ±98 to ±96: the wings held up, the second beat loaded. The chest drifts from 25 to 26, the head
tips down toward the ground ahead, leading the chest by 2 frames. **No tremble.** v4 keyed a 1.5-degree tremble on each
arm here, up, down and up again every 2 frames (from the vault's glides, which "hold a slight dihedral with tiny
tremble"), which is a 15-a-second shiver on the most visible parts of the body: exactly what your J5 verdict threw out.
The life of this V is the slow rise itself: from +30 at 31 to +34 at 33, one 4-degree rise of the whole V over the top of
the arc, then the turn into the fold. This V is the move's moment of stillness and lasts about 4 frames: as long as the
top of the arc, no longer.

**The fold (frames 34-41).** The beat that never comes: instead of a second stroke, as the arc tips over the arms fold
down and back while the body tips into the dive, the way a raptor at the top of its climb tucks before it stoops. The
chest tips forward with the path from 26 to about **38 at frame 41** (P8: the body pitches with the path; the path's
tipping leads, the chest follows). The arms come down and back from the V to about **-25 on the chest, way ±112 (about
-7 in the world) at frame 41**, keyed `EXTREME`: low and behind the side plane, the fists beside the hips and a little
behind them, not out at the sides. The fold is deliberately slow (peak about 9 degrees a frame on frame 37, a third of
the stroke's speed, eased in and out) and ends back, not out: that is what keeps it from reading as a second flap. The
legs trail with the dive (the left about 45 degrees back, the right about 55, together), the shoulders slide back in to
their rest places, the head keeps tipping down, leading the chest: the eyes find the ground before the body turns to
it.

**The curve.** The V's overshoot `AUTO`, then a long `AUTO_CLAMPED` ease into the fold's extreme at 41, whose outgoing
handle is short: the flare leaves the fold fast.

**Overlap.** The head leads (looking down), the chest follows 2 frames later, the arms begin folding 1-2 frames after
the chest begins tipping, the legs drift last.

**What the camera sees.** From behind: the V at the top of the arc (wide and high, the widest the arms are after the
T), then the arms coming down and in behind the shoulders while the body tips away from the camera (the torso shortens):
a change of about 1.3 studs at each fist on the screen. From the side: the body coming up level at the top, then
tipping nose-down with the arms swept back along its sides: the stoop.

**Where it comes from.** The V held for the top: plan v1 (agreed) and Marco's V glide **(owner, research)**. The fold
before a dive: the vault's flyers pitching into dives and folding their wings to dive ("Flight Flocks and Path
Animation", "Wings: flap bursts and glides"), and the bald eagle in the landing study raising and sweeping its wings
back before it pitches up **(vault, research)**. The body pitching with the path: the vault's flyers and the eagle's
attitude following its climb. The vault's glide tremble: read and left out (your J5 verdict). The fold's slowness, so
it is not a flap: mine.

### 4.6 Beat F, the flare and the settle into the fall (frames 41-56)

This beat serves both endings. On the floor (from a floor take-off) the Humanoid finds the floor at frame 46, near the
flare's peak, and the landing piece takes over there (section 5): `DrgTLand`'s own frames 0-3 are the flare's peak held
up while the feet reach down the last 0.78 studs, and its feet meet the floor at about frame 50. In the air the flight
ends at about frame 47 (51 when steering lengthened the path)
and the body falls under full gravity; this beat carries straight on into the falling pose. So the beat is designed to
be right whichever comes: it is a braking, a preparing to meet the ground, which is what a body does whether the ground
comes in 6 frames or in 60.

**The bird-landing study this beat is written from (2026-12-11, done before this revision, not left to the build).**
Three slow-motion landings read with your YouTube helper and laid out as frame sheets (scratch `plans_v2\birds\`, 1 and
2 frames a second of 1000-frames-a-second footage): `h8GgH1plf2E` (a bald eagle landing, three-quarter side view, about
one real second over 67 s), `j4ZTYjGIsDo` (a bald eagle landing on a beach, from the front) and `rUkytRPIJNs` (a
Eurasian eagle owl landing straight at the camera). A fourth (`w3Zir2WdWfE`, a gull) was no longer available. What all
three do, in order:
1. **The pitch-up comes first.** The body goes from its gliding angle to nearly upright well before the feet arrive
   (the side-view eagle over about the first third of its sequence).
2. **The legs come down and forward early**, long before contact, and spread apart (the owl from the front: both
   talons apart, below the body, reaching).
3. **The wings go UP before they go forward**: a raise above the back, then a sweep forward with the wing cupped (its
   leading edge forward, its surface facing forward-down), braking. The side-view eagle does raise-and-sweep twice; the
   owl once.
4. **At contact the wings are high**, in a tall V over the back (both eagles and the owl), and they fold only after the
   feet hold.
5. **Time:** from the first raise to contact about a quarter to a third of a second in real time (15-20 frames at 60);
   the beach eagle's last sweep-to-contact about 0.13-0.15 s (8-9 frames).
v3's beat F lowered the arms to -6 to brake. The study shows the opposite: the wings go up and forward. This beat now
follows the study for the act and your fall pose for where it ends. (These are real birds, read for understanding, not
copied; memory "References are examples to learn from".)

**The path.** -27 degrees at frame 40, -39 at 46; in the air the flight ends near 47 with the downward speed cut to a
fifth (from about 21 to 4.3 studs a second, a sudden catch), then the full-gravity fall steepens fast: about 60 degrees
down by frame 59. On the floor the same cut happens at 46, the frame the Humanoid finds the floor.

**The flare (frames 41-47), the move's second strongest pose.**
- **Chest.** Pitches up hard from 38 (frame 41) to about **6 at frame 47**, fastest around 44 (about 7 degrees a
  frame): the stall, the bird's pitch-up, the body coming upright to meet the ground. In the air it also answers the
  flight's sudden catch at 47.
- **Arms.** Out of the fold's low-back they swing forward and up, the fastest arm motion since the stroke (about 15
  degrees a frame at 44), into a **tall U at +66 on the chest, way ±40 (about +62 in the world) at frame 47**, keyed
  `EXTREME`: the arms up and in front of the shoulders, the fists above and either side of the face (about 1.5 out from
  the centre line and 4.8 high relative to a standing body), each arm rolled so its front face turns forward (the cup:
  the bird's wing presenting its surface to the air). Each shoulder slides out about 0.25 as they pass the head (the
  bodycheck's arm-against-head pairs, section 12). It is a reach, not a stroke: the arms rise, they never beat down.
- **Legs.** They lead the beat, starting on frame 40-41 (the study's legs come early). The lead (left) knee comes up:
  the left Knee drives forward to about 1.0 and the left leg swings back and up about its top until it is tilted about
  65 degrees behind vertical, so its sole rises to about the height of the right leg's middle, behind it; the knee reads
  well in front of the hips from the side, and from behind the left sole comes up beside the right leg, which hangs about
  25 degrees back with its knee slid 0.3. The legs also part (about 0.2 studs each way). That is your "lead knee
  forward" made into a real action, and the bird's feet coming forward, done the R6 way (the knee leads, the foot never
  goes in front of the leg's top).
- **Head.** Comes up with the chest, 1-2 frames behind it, the eyes down on the ground ahead (about 20 degrees below
  level in the world at 47).
- **Hips.** Lift about 0.08 against the root as the chest pitches up (the body rising into the brake), and settle back.

**The settle (frames 47-56).** Only now do the arms come to your fall pose: they open out to the sides and down, from the
tall U to **-6 on the chest, way ±78 (about -9 in the world) at frame 56**, their roll turning from front-face-forward to
front-face-UP (about 80 degrees about each arm's length: your "forearms and hands turned up"). The chest settles from 6
to 15; the lead leg comes down from its raised 65 degrees to about 20 behind vertical, its knee slide easing from 1.0
to about 0.8 (it stays the forward one); the right leg goes to about 35 back and stays 0.3 higher; the feet stay a
little apart and each leg turns out about 8-10 degrees about its own length (toes outwards): your landing note, "in the
frame right before landing, the legs are positioned pointing outwards, and are below the torso" **(owner)**. **This
splay and turn-out exist in the game only if `DrgT` keeps its own legs** (section 6.8, question 7).

**The curve.** The flare is fast in, with a short `AUTO` approach into the 47 extreme so the arms sail a degree or two
past the U and come back (the cup catching air); the settle is a long `ALIGNED` ease out of 47 into 56, whose handles
are set to match the loop's slope at 56 (section 4.7).

**Overlap.** Legs first (frame 40-41, the lead knee driving), the chest 1 frame later, the arms 1-2 frames after the
chest, the head last. In the settle the arms lead and the legs follow 2 frames behind.

**What the camera sees.** From behind: out of the fold the torso rises in the frame as the chest pitches up, both arms
swing up into a tall U framing the head (about 1.9 studs of change at each fist on the screen), and the lead sole comes
up beside the hanging right leg; then the U opens out and down into the wide cross of the fall (about 1.7 studs). From
the side: the dive line breaking into an upright, braking shape: chest up, arms up and forward, lead knee up and
forward: the bird's flare on a person, then the open fall.

**Where it comes from.** The flare's order and its arm action: the bird-landing study above **(research,
2026-12-11)**. The fall pose it settles into: your jump-and-fall stills and your landing note (library row "Jump and FALL
in the air") **(owner)**. The lead knee up, done with the knee leading and the foot behind: your stills and memory "Knee
in front, foot behind" **(owner)**. The amounts and the frames: mine, sized against the study's 15-20 frames.

### 4.7 Beat G, the fall (frames 56-96, a loop; only seen in the air)

**What it is for.** The air case: after the flight ends, the body falls for as long as it takes to find the floor:
about 9 frames to land 2.5 studs lower, 26 frames to fall 20, forever if he has missed the arena and is falling to a
ring-out. The clip must hold the falling ending alive for any length, so frames 56-96 are a loop: the clip's time wraps
from frame 96 back to 56 (section 6.2), and the pose on 96 equals the pose on 56 exactly, with matching speeds, so the
wrap is invisible.

**The pose (frame 56, the loop's start and end).** Chest leaning about 15, square; head about 15 degrees down in the
world, looking ahead; arms out to the sides at -6 on the chest, way ±78, straight, front faces turned up; the left knee
forward (slide 0.8) with its leg about 20 degrees back, the foot behind; the right leg about 35 degrees back and 0.3 studs
higher; feet a little apart, turned out.

**The loop, over 40 frames (0.67 s), and what moves with what.** The arms trade heights, as a falling body reaches for
balance (vault Guide 4: "a loop where the arms trade places"), calmly, because the Dragon is in control, but big enough
to read from 12 studs: at frame 66 the left arm is at about +10 and the right at about -22; at 76 both are back at -6;
at 88 (two frames late) the left is at about -20 and the right at about +8 (2 degrees smaller than the first trade); at
96 back to the start. Each trade moves a fist about 0.4 studs on the screen every 10 frames (scratch `cam2.py`), over
the held-shape check's 0.30. The high arm's roll turns a little further forward (about 10 degrees) as it rises, the
palm "reaching". The chest rolls about 3 degrees toward the lower arm, 2 frames after the arms. **The legs answer the
arms diagonally, as in walking and running:** when the left arm rises, the right knee comes forward and the right foot
rises behind, and the other way round, so the body's twist about its long axis stays balanced (the arm going up on one
side is matched by the leg coming forward on the other; a falling body that raises its left arm and its left knee
together tips over to the left). The legs answer a quarter of a cycle (10 frames) after the arms: the right knee is
furthest forward (its slide up by about 0.3) and the right foot highest (about 0.35 up) at frame 76, and the left knee
furthest forward and the left foot highest at frame 96 (= 56, which is why the fall pose has the left knee forward). The
quarter-cycle lag also means that whenever the arms are turning at the top or bottom of a trade, the legs are moving
fastest, so no 10-frame window is still. The head stays nearly steady in the world, lagging the chest's roll by 3
frames. The two halves are not mirror copies: the second trade comes 2 frames later and 2 degrees smaller than the
first (section 2.1), and the loop still closes. v3's 0.03-stud breath on the chest is dropped: it could not be seen.

**The curve.** Smooth throughout: `ALIGNED` handles at the trade keys, and at frames 56 and 96 the handles set so the
curve's slope out of 96 equals its slope out of 56 (the loop closes in position and in speed). No Cycles or Noise
modifier is used on body channels (the method forbids generated motion); the loop is keyed by hand.

**What the camera sees.** From behind: a wide cross falling, rocking slowly side to side, one arm going up while the
other goes down and the opposite foot rising behind, never still. From the side: an upright-ish body, knee forward, feet
behind, arms out, hands up.

**Where it comes from.** Your fall stills (the pose, the hands turned up) **(owner)**; Guide 4's fall loop (arms trading
places, legs split) **(vault)**; the diagonal pairing: the gait of walking and running, which a falling body reaching
for balance borrows **(mine)**; the amplitudes, sized to read from the game camera: mine.

### 4.8 The clip's last frames (96-116)

The clip ends 20 frames after the loop's end, and those 20 frames copy frames 56-76 exactly. They are never seen in a
working game (the loop wraps at 96); they exist so that an update that arrives late can never let the game's end fade
win. The clip is 116 frames (1.93 s) long.

The margin, stated the way the code runs it: the game's end fade stops a swing once its time passes `Length -
SwingEndFade` (0.09 s, 5.4 frames before the end), so 20 frames of padding leave **14.6 frames at 60** between the
loop's end and that check. A near fighter is updated every frame, so a single update would have to be longer than 14.6
frames (a frame rate under about 4 a second) to jump past it. A far fighter (more than `FAR_STUDS` 90 from the camera)
is updated only every `FAR_STEPS` 3 frames with its time owed (`AnimController` lines 363 and 1811-1820), while its
Roblox track keeps running, so one of its updates can carry 3 game frames: it stays safe down to about 12 frames a
second. The rule in section 6.2 also runs before the end-fade check in the same update, and if a track has ever run out
(Roblox stops a non-looping track at its end), the rule restarts it at `loop_start` (rule 4 there). (v3 said "any frame
rate" in one place and "about 9 frames a second" in another; both were wrong for far fighters.)

### 4.9 Supporting chart: starting values at the key frames (`DrgT`)

These are the poses the beats above describe, gathered in one place for the person keying. They are starting values,
chosen by eye in the posing sessions, never typed in as a table. Arm angles are in the chest's space (section 4's
reading guide), with the world elevation in brackets at the key poses; "slide" is the shoulder pivot's sideways slide
from its rest place (+ outward). Leg tilts are from vertical in the root's space, + with the foot behind its top.

| Frame | Key type | Chest lean / turn | Hips (hip line height; forward vs stance) | Head on the neck | Arms: up, way (R; L) | Legs |
|---|---|---|---|---|---|---|
| 0 | stance (as the game shows it) | +1 / 16 R | 1.98; 0 | 0 | guard (R slide -0.1; L slide -0.56, 1.08 fwd) | the `out` legs of `legs_in_game.py` on `DrgStance` (expected: L about 11.5 knee-fwd on its toe edge, knee slide about 0.8; R about 12-21 on its toe edge) |
| 2 | breakdown | 8 / 11 | 1.92; 0.35 | -6 | +40, ±60; slides moving out | L about 18 on its toe edge (knee about 0.9); R 30 on its toe edge |
| 4 | EXTREME (load) | 20 / 4 | 1.83; 0.70 | -15 | +57, ±100 [+55]; slide +0.4, no lift (L half a frame later, 3 lower) | both about 37 on their toe edges, soles' centres 0.30 up; L knee 1.1, R 0.1 |
| 5 | | 27 / 3 | 1.80; 0.80 | -17 | +38, ±94 | L 39 (last planted frame, `lift`); R 39 |
| 6 | keyframe (set-off) | 34 / 2 | 1.78; 0.85 | -19 | +18, ±88 | L toe off; R 40 on its toe edge (last planted frame, `lift`), knee 0.04 |
| 7 | | 42 / 1 | rel. root +0.05 | -22 | 0, ±84 (the T) [-3] | R toe off; both swinging back |
| 9 | EXTREME (throw) | 52 / 0 | +0.12 (bob) | -22 (slide up 0-0.1 if needed) | -30, ±90; slide +0.1 | trailing in line, R 15 higher, knees 0.2 |
| 10 | EXTREME (stroke) | 51 | +0.12 | -22 | -42, ±100 [-19] | trailing |
| 14 | | 44 | +0.08 | -22 | -53, ±110 | sinking from the line |
| 16 | breakdown (bottom) | 42 | +0.05 | -20 | -57, ±115 [-25]; roll turning | sinking 10 from the line |
| 17 | (the ride begins) | 41 | +0.03 | -19 | -55, ±114 | |
| 20 | (the ride ends) | 40.7 | -0.04 | -16 | -45, ±110 | |
| 23 | | 35 | -0.08 (dip) | -13 | -22, ±105; roll edge-on 70 | swinging under |
| 27 | (top of the arc) | 27 | -0.03 | -9 | +10, ±100 | 40-45 back, L knee 0.3 fwd, feet 0.3 apart |
| 31 | EXTREME (top V) | 25 | 0 | -6 | +30, ±98 [+31]; roll flat; slide +0.15 | |
| 33 | (V overshoot) | 26 | 0 | -2 | +34, ±96 | |
| 37 | (the fold, fastest) | 31 | 0 | +4 | +5, ±105 | trailing with the dive |
| 41 | EXTREME (fold) | 38 | 0 | +8 | -25, ±112 [-7] | L 45 back, R 55 back |
| 44 | (flare, fastest) | 20 | +0.06 | +4 | +25, ±70 | L knee driving: slide 0.8, leg 55 back |
| 47 | EXTREME (flare) | 6 | +0.08 | 0 (eyes 20 down) | +66, ±40 [+62]; roll front-face forward; slide +0.25 | L knee 1.0, leg 65 back (sole up beside R); R 25 back, knee 0.3; parted 0.2 each |
| 52 | | 11 | +0.03 | 0 | +20, ±62; roll turning up | L easing down |
| 56 | KEYFRAME (loop start) | 15 / 0 | 0 | 0 | -6, ±78 [-9]; roll front-face up (80) | the fall pose: L 20 back knee 0.8; R 35 back, 0.3 higher; feet apart, turned out 8-10 |
| 66 | | 15, roll 3 to R | | | L +10, R -22 | R knee coming fwd |
| 76 | | 15 | | | -6, -6 | R knee furthest fwd (+0.3), R foot highest (+0.35) |
| 88 | | 15, roll 3 to L | | | L -20, R +8 (2 frames late, 2 smaller) | L knee coming fwd |
| 96 | KEYFRAME (loop end = 56) | 15 / 0 | 0 | 0 | -6, ±78 | the fall pose (L knee furthest fwd) |
| 96-116 | (padding, a copy of 56-76) | | | | | |

### 4.10 `DrgTRun`, the same move pressed at speed (frames 0-6; from frame 7 it is `DrgT`)

**Why it exists.** A press at a flat speed of 18 or more (from a run at up to `RunSpeed` 50, a Shift dash, the air
after a launch or a running jump) cannot plant its feet: the startup does not brake the body (measured: `runT` plays the
clip and waits out the startup without touching the velocity), so at 50 studs a second the root crosses 5 studs of floor
during frames 0-6 and any planted sole would skate all of it. v3 accepted that skate and left it to the film; it fails
the checklist's "feet sliding" line, so it is designed out now. The game already plays a clip's `{clip}Run` twin when the
flat speed at the press is `RunVariantSpeed` (18) or more (`AnimController:PlaySwing`, lines 1068-1072, which picks
`fighter.tracks[{clip}Run]` when it is loaded), so the answer needs no new switch: a keyed `DrgTRun`. `DrgT` keeps
`whole = true`, so the exporter makes no legless copy under that name (`lune/export_hand_rbxm.luau` lines 144-148); the
keyed one is the run twin. Its second use comes only if you answer no to question 12: a standing press with a key held
more than about 100 degrees off the facing (the body would spin round over its planted toes) plays `DrgTRun` on the
local screen too (section 6.4). The run press itself is never held still: question 12 asks only about presses under 18,
so the Wingbeat stays an escape from a run (question 6).

**The load, unplanted.** The same arms, chest, head and timing as `DrgT`'s beat A (the V at frame 4, the chest to 20,
the shoulders sliding out 0.4), so the tell is identical. The legs do what a long-jumper's last stride and a hurdler's
gather do: on frames 1-4 both knees come forward and up under the hips (each Knee slide about 0.7, both legs tilted
about 35-40 degrees with the knee in front, the soles' lowest edges at least 0.10 above the floor from frame 2: a small
gathering skip, the body tucked under the arms), and on frames 6-9 both kick back exactly as in `DrgT`. Nothing touches
the floor between frames 2 and the landing, so nothing can skate. From behind, the soles come up under the hips in the
load and then fly back toward the camera: the same read as the standing push, without a foot sliding. In the air the
same keys read as a tuck before the kick. Frames 0-2 are the fade from the Sprint (or the stock fall in the air), whose
fists are forward and close to the guard's place, so the arms' rise starts from almost the same spot as `DrgT`'s.

**Markers and everything else.** From frame 7 onward `DrgTRun` is a copy of `DrgT`, keyed in the same file by copying
the action's keys from frame 7 on (never re-keyed by hand, so the two can never drift): the same `strike` (6), `land`,
`loop_start`, `loop_end`, `stop` and `stopBefore` (section 6.2), the same length (116), and it is listed with `DrgT`
everywhere the code reads a name (`OWN_LEGS`, the rule, `AnimAssetIds`). Its own checks: the skate check (no sole within
0.03 of the floor while the root moves, frames 0-6 at 50 studs a second) and the outline and bodycheck checks of frames
0-8.

**Where it comes from.** The long jump's penultimate-stride gather and the hurdle step (real movement, for
understanding) **(research, mine for the R6 version)**; your "Jump CROUCH" row's tucked knees **(owner)**; the code's
existing `Run` switch **(measured)**.

### 4.11 The 8-frame load, keyed beside the 4-frame one for comparison

The startup is 0.1 s, a combat number that is yours, so `DrgT` is built to it. But the evidence that 4 frames may be too
short to read is already in hand, not something the film has to discover: every take-off reference loads for 1.2 to
1.35 times its stroke (the stroke here is 6 frames, 4-10, so the references would load for 7-8), the pros' coils run 15
to 24 frames, and 2 of the 4 load frames are under the fade-in, so the V is at full weight for about 2-3 frames.
Question 5 asks you now whether 0.133 s (8 frames) may be considered. So that you can answer by eye, the Blender file
holds a second action, `DrgT_load8`, built at the same time: frames 0-8 a longer load (frames 0-2 the fade, the arms
reaching the V at frame 6 and sailing about 3 degrees higher at frame 7 while the hips finish their forward fall; the
rear toe's last planted frame 8), then exactly `DrgT`'s frames 6 onward shifted 2 frames later (strike 8, `land` 29,
`loop_start` 58, `loop_end` 98, length 118). It is rendered side by side with `DrgT` at real speed from the game camera
and from the side, on `GAME_Travel_Floor` shifted 2 frames (the set-off at 8). It never goes into the game unless you
change the startup; if you do, it replaces `DrgT`'s first 6 frames and the markers move with it (the shape spec in
section 9 item 6 checks them).

---

## 5. The ending pieces: `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall`

### 5.1 What they are for, the touchdown in two steps, and the speed after it

**Which piece plays.** Every Wingbeat ends in one of these short pieces, crossfaded in by the rule in section 6.2, keyed
in the same Blender file on the same rig:
- **`DrgTLand`**, a touchdown at a flat speed of 18 or more **coming out of the flare** (`DrgT` or `DrgTRun` between
  clip frames 44 and 48, the arms above about +25 and rising into the U, or at it): the normal floor case (the Humanoid
  finds the floor at frame 46 at 25 studs a second), a touchdown on raised ground met during the flare, and an air
  flight that ends over a floor just below it. Its frames 0-8 are the reach with the arms still high, the contact and
  the heavy catch; at frame 8 (no foot on the floor) the rule reads the speed, which by then depends on your keys, and
  the piece either runs on with the guard up (a key held: frames 8-26), swaps to `DrgTLandCoast` (no key), or hands
  back to the game's own legs (held against the travel: braking hard, about to turn). Plan v1's "heavy two-step
  landing" is the held case; its settle is the coast.
- **`DrgTLandFall`** (new in v6), a touchdown at 18 or more **from open wings**: every other source, which means the
  fall loop after an air Wingbeat (the main use: a fall of less than about 42 frames still carries 18 or more), the
  settle into the fall (`DrgT` 49-55), and raised ground met at the top V or during the fold (`DrgT` 27-43). Its frames
  0-3 reach from the open cross with a small brace instead of a second raise, its frame 4 is the same contact, its
  frames 4-8 are `DrgTLand`'s legs, hips, chest and head exactly with its own slam of the arms, and from frame 8 it IS
  `DrgTLand` (the same split, the same run-on, the same swap to the coast). Section 5.2b.
- **`DrgTLandCoast`**, either touchdown with no key held: `DrgTLand`'s frames 0-8 copied exactly (from `DrgTLandFall`
  the swap on frame 8 meets the same pose, because the two are identical there), then braking steps to a stop as the
  body coasts, a rock onto the lead leg and back, and the guard.
- **`DrgTStop`**, a touchdown under 18: after `DrgTWall` (from its rebound or its fall loop), after a "blocked" end,
  after a long fall in which the speed coasted away. Both feet, heavy, then back to the guard; its arms on frames 0-8 are
  `DrgTLandFall`'s (the brace from open wings, then the slam), so the wall's rebound and the loop both meet it without
  a raise.
- **Which reach, by source, in one line:** `DrgTLand` only out of the flare (44-48); `DrgTLandFall` from everything else
  at 18 or more; `DrgTStop` from anything under 18. Every source is worked through in section 5.7.
- **`DrgTWall`**, the flight stopped by a wall or by something solid before the flare: the body brakes against it and
  falls, and its own fall lands through `DrgTStop`.

**The touchdown happens in two steps, and v4 aimed at neither.** Computed from `QShape` and the flight's end in
`MovementController` (lines 1504-1540; scratch `plans_v2\wb_rev5\touch.py`):
1. **The flip (frame 46 on a floor Wingbeat).** The Humanoid finds the floor while the root is still **0.78 studs above
   its standing height**: its floor test reaches below the feet. On that same step `FloorMaterial` stops being Air, the
   flight ends "landed", the downward speed of 20.4 studs a second is cut to a fifth (4.1), and `AnimController`'s
   `grounded` (the Humanoid not in Freefall, FallingDown or Ragdoll, lines 828-831) turns true. The feet are still in
   the air.
2. **The contact (frame 50.3).** With the flight over, the body falls the last 0.78 under full gravity (196.2) from 4.1
   studs a second down, and the root is back at standing height, the feet on the floor, 4.26 frames after the flip,
   moving 18 studs a second down at that instant. The Humanoid then holds it at its hip height.

**The root's height on a floor Wingbeat, frame by frame (`GAME_Travel_Floor`, above its standing height):** 42: 2.00
(falling 16.1 studs a second); 43: 1.72; 44: 1.43; 45: 1.12; 46: 0.78 (the flip; 20.4 cut to 4.1); 47: 0.69; 48: 0.54;
49: 0.34; 50: 0.08; 50.26: 0 (the contact, falling 18); 51 and 52: 0, **assuming the Humanoid catches it with no dip**.
Whether it dips under its standing height at the catch, by how much and for how many frames, and whether the flip
really comes at 0.78, are measured in the Studio visit of step 0b (section 11), which is **made before `DrgTLand`'s
frames 0-14 are keyed**: if the measured flip height or the catch differs, `GAME_Travel_Floor` is rebuilt from the
measurement and the numbers in this section move with it, and the journal says so. (v4 keyed its contact on frame 46
with the toe on the floor; the toe would have floated about 0.7 studs there.)

**The landing pieces start on the flip and are keyed to the contact.** A piece's frames 0-3 are in the air and its
frame 4 is the contact. On a floor Wingbeat the piece starts on frame 46, the flip, and its frame 4 lands on 50.26. A
neat fact makes the contact frame exact: a lead leg tilted 10 degrees with its knee in front, standing on its toe edge,
holds its top at 2.06 above the floor, 0.08 above the stance's hip line, and the root is exactly 0.08 above its standing
height on frame 50. So the keyed toe touches on the frame the real body comes down to meet it. The 4-frame crossfade
from `DrgT` (LAND_FADE) is over before anything is planted, so nothing skates in it.

**How the code finds the start in every case (the rule's touchdown input, section 6.2 rule 2).** Each update, for a
fighter whose swing has a `land` marker and is moving down, a ray is cast straight down from the root (at most 12
studs, characters excluded); `d` is the hit distance minus 3 (the root's height above its standing height there).
- **Before the flip:** the time to the contact `T` is the time to fall `d - s` at the present downward speed `v` with
  acceleration `a`, plus the time to fall `s` under full gravity from the speed at the flip times `k`. Here `s` is
  `FLOOR_REACH`, the root's height above standing on the flip frame (start value 0.78, measured in step 0b); `a` is the
  flight's own pull, 64.75, while the flight is still running, and 196.2 after it; `k` is 0.2 while the flight is still
  running and 1 after it (every end of a glide's flight cuts the downward speed to a fifth: `MovementController` line
  1538, because `runT` gives a glide `ground = false`, `SpecialController` line 517).
  **"The flight is still running" (`running`) is defined in section 6.2 and nowhere else**, and it is NOT the wall
  test: on the local screen, `QRunEnded` has not been called; on other screens, the flight has been seen (the latch
  `flown`) and has not been **seen to end**, which means neither of the two things every end of the flight leaves on the
  replicated body has been seen: the body on the floor after it was seen in the air (`touched`), or the downward speed
  dropping by the end's cut (`cut`). The slowing of the flight's own pace (under 30 from frame 36.5) is not an end and
  is never read here. (v5 used "flown and two slow updates", which every normal flight meets by about frame 38; on other
  screens the formula then took full gravity and no cut from 38 on, started the piece on frame 43 aiming at 47.3, and
  showed the planted toe about 0.6 studs in the air; section 1.6.) **Worked with v6's definition, on another screen:**
  from frame 38 to 45 the flat speed is 25-30 and `slowFor` may already be 2, but nothing has been seen to end, so
  `running` stays true and the formula keeps the flight's 64.75 and the cut to a fifth: at 45 (root 1.12 up, falling
  19.3) `T` is 1.03 frames to the flip plus 4.25 after it, 5.28, so nothing starts; at 46 `T` is 4.25 and the piece
  starts on the flip at playback speed 0.94, exactly as on the local screen. (Any lag between the press event and the
  physics shifts all of this together on that screen, because the ray, the speeds and `grounded` all come from the
  replicated body.)
- **After the flip** (`grounded` already true): `T` is the time to fall `d` from the present downward speed under full
  gravity.
- **Start** when `T` is 4.5 frames or less, at the playback speed `(4/60) / T`, held between 0.7 and 1.4, so the piece's
  frame 4 falls on the contact. On a floor Wingbeat `T` is 5.26 frames on 45 and 4.26 on 46, so the piece starts on the
  flip at speed 0.94. After a fall from the loop at 40 studs a second down, the flip-to-contact part is about 1.1 frames
  and the piece (`DrgTLandFall`, or `DrgTStop` under 18, not this one: section 5.2b) starts about 3.4 frames before the
  flip. The same start rule and the same playback-speed limits serve all three landing pieces, since each has its
  contact on frame 4.
- **Re-sync on the flip:** when `grounded` turns true with a piece already playing, `T` is worked out again from the
  measured speed after the cut and the ray, and the playback speed is reset so frame 4 still lands on the contact.
- **On the contact** (`d` within 0.05 of 0, or the downward speed reversed since the flip): the playback speed goes
  back to 1 and, if the clip's time is within 1 frame of frame 4, it is set to exactly 4 (a nudge that cannot be seen).
- **No ray hit** (over the void): nothing starts. **A floor that appears suddenly** under a falling body (a ledge
  swinging in): if `grounded` turns true with no piece started, the piece starts at its frame `4 - 60 T` (at least 0)
  with a 1-frame fade.

**What "grounded" means here.** `AnimController`'s own `grounded` (lines 828-831), not `not airborne` (line 832 also
counts a vertical speed over 12, so it lags the flip by a frame or two: the game's `Land` trigger uses it for that
reason) and not `MovementController`'s `FloorMaterial` test (it is on the moving player's own client only). Humanoid
state is known for every fighter on every screen. The Studio visit records the flip by all three inputs and the root's
height on every frame from 40 to 56, on one floor Wingbeat and one fall (step 0b).

**The speed after the touchdown is yours, and the endings are keyed to it.** From the flip the flight hands the body
back at 25 studs a second along its travel, and `Core/Momentum` runs it from the keys, with `grounded` true so at full
control (`CombatConfig.Movement`; `Momentum` lines 185-230). Counting `p` in frames from the flip (on a floor Wingbeat,
`p` is also the landing piece's own frame):

| Frames from the flip | 0 | 4 (contact) | 7 | 8 (the split) | 10 | 14 (`free`) | 22 | 30 | 37.5 |
|---|---|---|---|---|---|---|---|---|---|
| **Held** (a key along the travel, the move's normal use: you aimed with it): 25 + 45 a second | 25 | 28.0 | 30.3 | 31.0 | 32.5 | 35.5 | 41.5 | 47.5 | 50 (RunSpeed) |
| **Coast** (no key): 25 - 40 a second | 25 | 22.3 | 20.3 | 19.7 | 18.3 | 15.7 | 10.3 | 5.0 | 0 (7.8 studs on) |
| **Brake** (a key 120 degrees or more off the travel): 25 - 110 a second | 25 | 17.7 | 12.2 | 10.3 | 6.7 | 0 (stopped at 13.6) | 0 | 0 | 0 |

v4 keyed the landing on a steady 25, which is none of these. Three decisions follow from the table:
- **The piece is keyed on the Held curve**, the move's normal use (aiming with the keys is how the Wingbeat is pointed,
  and the key is usually still down when it lands). Frames 0-8 of `DrgTLand` are keyed on it, and `DrgTLandCoast`
  copies them.
- **Every planted sole is held in the world by the game**, whatever the speed: the plant hold (section 9 item 4b), an
  extension of the hold `LiveLegs` already gives a planting kick's standing foot. A foot the clip marks planted stays
  on the spot where its touching edge met the floor, and the leg is re-aimed from its top to it; in the Coast and Brake
  cases the root moves less than keyed, so the leg simply tilts less over its toe (still knee-forward, because the root
  is still moving forward); if keeping the spot would need the leg's top to slide past the rig's limits or the foot to
  come in front of its knee, the hold lets go over 2 frames (the foot leaves a little early, which a runner's foot
  does). The skate check runs on all three curves (section 12).
- **The split at frame 8.** On frame 8 no foot is on the floor (the lead toe leaves on 8, the rear plants on 10), so it
  is the one clean moment to choose what comes next, and by then the three curves are far apart: about 31 held, 19.7
  coast, 10.3 brake. The rule (section 6.2 rule 3b) reads the flat speed when the clip passes its `branch` marker (8):
  **25 or more** → `DrgTLand` plays on (the run-off); **14 to 25** → a 1-frame swap to `DrgTLandCoast` at the same time
  (the two are identical up to frame 8, so the swap cannot be seen); **under 14** → the release: `DrgTLand`'s playback
  speed is set to 0 on frame 8 and it fades out over 12 frames (`FREE_FADE`), handing the body to the game's own legs,
  which already show a hard brake (`AnimController`'s `braking`, lines 942-955, reads a slowdown of 52 a second per
  second held for 0.12 s) and the turn that follows when the key is still held against the travel. Margins: 6 above,
  5.3 and 5.7 either side, 3.7 below.

**What the body is doing when they start.** For `DrgTLand`: moving forward at 25 studs a second and, on a floor
Wingbeat, falling the last 0.78 studs (more speed after a fall). The game runs the Sprint underneath at 25 (grounded,
speed above 22) with the Guard arms under that, fully hidden under the Action2 clip until `free`.

### 5.2 `DrgTLand`, beat by beat (frame 4 = the contact; keyed on the Held curve)

**Frames 0-3, the reach (in the air; the root comes down from 0.78 to 0.34).** The end of a bird's flare, which the
study shows is how every bird meets the ground: at contact its wings are still high and its feet reach forward under
the body. **Frame 0 is `DrgT` frame 46 exactly** (the floor case), so the crossfade from `DrgT` starts from the same
pose and cannot be seen. This piece is played **only out of the flare** (`DrgT` or `DrgTRun` at clip frames 44 to 48):
from 44 the fade finishes the flare's rise about a frame sooner (the arms gain 34 degrees on their way to the U, the
U's peak on frame 2), from 48 the arms are already at the U and only come down. Every other source (the top V, the
fold, the settle, the fall loop) plays `DrgTLandFall` instead (section 5.2b), because from open or folded wings this
piece's U would be a second raise followed by the slam, a second flap (section 1.6). Each source's frames 0-4 are worked
in section 5.7. Over frames 0-1 the arms finish the flare's rise into the tall U (+66 on
the chest, way ±40, cupped: the flare's extreme lands here on a floor Wingbeat), and from 1 they begin to come down, to
about +45, way ±60, at frame 4: at contact the wings are still high, as in all three bird landings. The lead (left)
leg, raised behind in the flare (about 60 degrees back, knee slid 0.95), swings down and forward under the hips,
fastest on frames 1-2, until at frame 3 it is tilted about 10 degrees with its knee in front (knee slide about 0.35),
its sole reaching down; the body's own fall then brings the toe edge to the floor on frame 4. The right leg comes from
25 back to about 20 back, its knee slid 0.3. The chest tips forward from about 10 to **24 at frame 4** (one value,
keyed: the contact pose whatever `DrgT` frame the fade came from), the head comes up, the eyes on the spot.

**How a rigid leg lands, and what it allows (computed with edge contact; scratch `plans_v2\wb_rev\edge.py`).** The lead
leg lands tilted about 10 degrees with its knee in front, so it touches on its **toe edge** (the front-bottom edge), with
the sole's centre about 0.09 above the floor (0.5 sin 10) and the heel edge about 0.17 up: a forefoot landing, as a
running landing is. The leg's top is then `2 cos 10 + 0.5 sin 10` = 2.06 above the floor. From there the root carries
on at 0.47-0.50 studs a frame (the Held curve, 28 to 30.3), and a rigid leg pivoting on its planted toe can only let
its top travel forward on a circle about that toe: the first frames cost very little height, with the torso lagging
behind the root by up to 0.3 to buy what it can. So **a rigid leg on its toe cannot make a deep drop at this speed**:
v3's 0.45 drop on a leg at 39 degrees put the toe 0.31 under the floor. The heavy landing is carried by everything
except the hip drop (below), and question 8 asks whether the R6 crouch convention may add a real one. (v4 worked these
numbers at 0.42 studs a frame; at the Held curve's 0.47-0.50 the tilts come about a tenth faster, and the Dragon
leg-room run, section 9 item 8, gives the exact tilts, lags and socket errors before the catch is keyed.)

**Frames 4-8, the impact (the lead toe planted 4-7).** The lead toe is planted with the method's `land` command (pin,
`plant` 1, constant) at frame 4, and stays down for frames 4, 5, 6 and 7, the leg tilting about the toe from 10
degrees to about 22, 32 and 40 at the Held curve (the torso lagging 0.05, 0.15 and 0.3), the hips' height following the
edge arithmetic (posed in `Body` so the socket error is 0 on every planted frame). It is switched on frame 7 with the
three-step `lift` and leaves on 8. The plant window (4-7) is exported with the clip, so in the game the toe is held on
its spot at every speed (5.1). While it is down, the weight is shown by every part that is free to move:
- **the arms slam down**, the biggest motion in the piece: from about +45 at contact to about **-50 on the chest, way
  ±95, at frame 8** (out beside the hips: an A, the same outline as after the stroke), fastest on frames 5-6 (about 20
  degrees a frame), their roll turning from cupped to front-face-down;
- **the chest pitches forward** from 24 to **34 at frame 7** (absorbing), and the torso's 0.3 lag behind the root reads
  as the body sitting back into the catch;
- **the head nods** down about 10 degrees on the neck at frame 8-9, 2 frames behind the chest, and comes back by 12,
  one nod and one return;
- **the hips drop** what the rigid leg allows (about 0.15-0.2 by frame 7, the lowest point);
- the right leg swings forward under the body, knee leading.
The contact is the one sharp corner: the hips' and the chest's downward speeds are greatest at frame 4 and decelerate
into frame 7-8 (`VECTOR` or short handles into 4, ease out into the frame-8 extreme, typed `EXTREME`).

**With the R6 crouch (only if you say yes to question 8).** Each leg's top may slide up into the hips by up to 0.4
(the rig's `knee_up`, beyond the stance's 0.07), which lets the hips drop about 0.45 by frame 7 with the toe on the
floor: v2's heavy sink, done the way your "Jump CROUCH" row does it. Everything else above stays.

**Frame 8, the split.** No foot is on the floor. The clip carries a `branch` marker here, and the rule chooses (5.1):
this clip plays on only with a key held (25 or more); otherwise `DrgTLandCoast` or the release.

**Frames 8-14, the second step (the held case: 31 to 35.5 studs a second).** The body rises out of the catch (the
vault's recovery, 4-8 frames), and the torso's lag is made up over frames 8-14 (it is back on the root by `free`). The
right leg swings through and **plants at frame 10** on its toe edge, tilted about 10 degrees with its knee in front,
about 3.0 studs ahead of where the lead toe stood (the root covers about 3.0 studs from frame 4 to 10 on the Held curve):
a running stride, because the speed demands it. It is down for frames 10-13 (the same edge arithmetic, at 0.54-0.58
studs a frame) and leaves on 14. The arms swing up from the A and forward past the hips (the chest throwing them: the
chest turning back toward the stance's 16 degrees to the right starts here, about 6 degrees by frame 14), the fists
coming forward and up into a **Muay Thai high guard carried on the run** (plan v1's guard ending, kept for the run:
question 9): fists at about chin height, about 0.5 in front of the face, span about 1.0, elbows down. The lean comes up
to about 30. From frame 10 the legs are keyed the way the game's `bend` would leave them (knee leading, pitch only, the
top at least 0.4 in front of the foot), because the clip hands its legs back to the game from frame 10 (`ownUntil`,
below).

**Frame 14, `free`.** The hand-off. By here the body is a running shape: lean about 30, the guard up, the right leg
leaving the floor behind, the left swinging forward. With the key still held the flat speed is about 35.5, far over 18,
so the game fades this clip out over 12 frames from here while it keeps playing (`FREE_AFTER`), into the Sprint with
the Guard arms on top (the game's own layers; whether the Guard covers the Sprint's arms while running is measured in
step 0b). If the player lets the key go after frame 8, the speed falls back at 40 a second per second and is still
about 27 here, so the hand-off still happens.

**The Sprint in step at `free` (code, section 9 item 5), and the legs the game will show.** Today the Sprint is played
once and never restarted (`AnimController` lines 469-484), so its phase at the hand-off is whatever it happens to be,
and its stride is `ramp x pace` (lines 937-969: `ramp` 1.05 after a flight, `pace` the flat speed over 50): about 0.75
at 35.5 studs a second, rising to about 0.93 at 44.5 by the end of the fade. A keyed run-off cannot match an arbitrary
phase. So, as the Jet Dash plan proposes for its own run-off (its section 7, change 6), `DrgTLand` carries `sprintAt`
and `sprintStride`: at `free` the code sets the Sprint's `TimePosition` to `sprintAt` (the Sprint frame whose legs match
`DrgTLand` frame 14: the right foot at the end of its stance under the hips, the left swinging forward; about Sprint
frame 2-3 by the facts file, read off `GAME_Sprint` in the file when frame 14 is posed) and pins the stride at
`sprintStride` **0.84** (the stride at the fade's middle, 40 studs a second) for the 12 frames of the fade. And because
the game shows the Sprint's legs through `bend` (it turns the Sprint's passing leg by up to 31 degrees, facts section
12), the run-off is keyed in step with `GAME_Sprint_Game`: the `out` clip of `legs_in_game.py` on the Sprint, played
from `sprintAt` at 0.84, not the raw Sprint. So the fade averages two legs doing the same thing as the game shows them.

**Frames 14-26, the run-off.** The frames the fade shows. The left leg swings through and reaches forward under the
body and plants at about 18-19 (in step with the Sprint), the right pushes back, the guard rides the run with a small
counter-swing of the shoulders, the lean stays about 30. Nothing settles and nothing stops (the J5 lesson: whatever
comes after `free` is seen while fading, so it must be the motion being handed over). The clip ends at 26.

**The legs handed back (`ownUntil` 10).** With `DrgTLand` in `OWN_LEGS` the game shows the clip's keyed legs only while
the clip is the swing. v4 let that run to `free`, so the game's share of the legs came back over 8.6 frames while the
clip faded over 12 into a Sprint the game reshapes: the passing leg would have turned by up to about 5-6 degrees and
back during the hand-off (from the two ramps' arithmetic). Now the clip carries `ownUntil` at frame 10 (section 9 item
7): from there the game's share comes back over about 8.6 frames while the clip's legs are already the way `bend` would
leave them, so nothing changes, and by `free` the game's legs are fully in charge. The plant holds (frames 4-7 and
10-13) are a separate pass and apply whoever owns the legs.

**Overlap.** Feet first (the contact), hips 0-1 frame later, chest 1 frame after the hips, arms 1-2 after the chest, head
2 after the chest.

**What the camera sees.** From behind: in the last frames of the flight the arms are up in a U (the flare), then at the
contact they slam down into an A as the head and shoulders drop and the body seems to sit back, then the arms swing up
into the guard in front of the face as he runs on. From the side: a forefoot landing on the lead leg with the arms
still high, a hard pitch forward over it, the rear leg striding through, and the run with the guard up.

**Where it comes from.** The reach with the wings high and the feet forward: the bird-landing study (section 4.6)
**(research, 2026-12-11)**; your landing note, "the falling should lead into the sink" and the legs below the torso just
before landing **(owner)**; the vault's landing compression (2-4 frames down, 4-8 recovery) **(vault)**; Cube Spike's
clean pass ("a deep landing ... a steadying step") **(session review)**; the game's own `Land` clip throwing the arms
down and back on its first frame (way ±130-152, 32-45 below) **(measured)**; the forefoot contact and what it allows:
the edge arithmetic **(mine)**; the two-step touchdown, the speed curves and the split: the code **(measured)**; the
guard carried on the run: plan v1's guard ending, agreed **(owner)**, kept on the run by my reading (question 9).

### 5.2b `DrgTLandFall`, the landing from open wings (frame 4 = the contact; keyed on the Held curve; new in v6)

**When, and why it exists.** A touchdown at a flat speed of 18 or more from any source except the flare: the fall loop
after an air Wingbeat (the main use: the air coast is a quarter of the floor's, 10 a second per second, so a fall of
under about 42 frames still lands at 18 or more), the settle into the fall (`DrgT` 49-55, a floor a little below the
flight's end), and raised ground met at the top V or during the fold (`DrgT` 27-43). v5 sent all of these into
`DrgTLand`, whose frame 0 is the flare's peak: from the fall cross the fade lifted the arms about 65 degrees toward the
U and pushed the lead leg back toward 60 degrees, and `DrgTLand` then slammed the arms 95 degrees down by frame 8. On
the commonest landing of the move that is a second flap (a fast stroke up and a fast stroke down in 8 frames) and a
backward kick of the lead leg, which nobody designed (section 1.6). The flare has already happened by the time the body
is falling; doing it again on every landing from the air would turn the move's second strongest pose into a habit. So
this piece meets the ground from open wings: the arms stay out where the fall has them and brace a little, and the slam
comes from there.

**Frame 0 is `DrgT` frame 56 exactly** (the fall pose, the loop's start and end): chest 15, square; head about 15
degrees down in the world; arms at -6 on the chest, way ±78, front faces turned up (roll 80); the left knee forward
(slide 0.8) with its leg about 20 degrees back; the right leg about 35 back and 0.3 higher; the feet a little apart and
turned out 8-10 degrees. The piece is started by the touchdown rule exactly like `DrgTLand` (section 5.1): its frame 4
falls on the contact, at a playback speed between 0.7 and 1.4. After a fall it usually starts 3 to 4 frames before the
flip, because there is no cut to wait for.

**Frames 0-3, the reach (in the air).** The wings are already open, so they do not rise into a U: they **brace**. The
arms lift slowly from -6 to about **+6 on the chest at frame 4**, way coming forward from ±78 to about ±70, about 3
degrees a frame, the slowest arm motion in the piece (a ninth of the stroke's speed), and the visible event of the
reach is the hands **turning over**: each arm rolls from front-face-up (80) to cupped, front face forward and down
(about 20 at frame 4), the way a bird's wings turn their surface to the air before its feet touch. The shoulders slide
out about 0.1. The chest tips forward from 15 to **24 at frame 4** (the same contact value as `DrgTLand`: "the falling
should lead into the sink"), and the head comes up a little on the neck so the eyes go to the spot where the foot will
land. The lead (left) leg swings forward under the hips from 20 back (knee slide 0.8) to about **10 degrees with its
knee in front (knee slide 0.35) at frame 3**, fastest on frames 1-2 (about 10 degrees a frame), its sole reaching; its
turn-out of the fall eases out by frame 3, so the foot lands pointing along the travel. The right leg comes from 35
back to about 20 back (knee slide 0.3) by frame 3, its turn-out easing out too. From whatever phase of the loop the fade
comes (section 5.7 works out each), the lead leg's swing is 22 to 30 degrees, a third of `DrgTLand`'s 50-degree drive
from the flare's raised knee, because the fall pose already has the knee forward and the leg under the body.

**Frame 4, the contact.** The legs, the hips (root 0.08 above standing, the lead leg's top 2.06 above the floor on its
toe edge), the chest (24) and the head are **exactly `DrgTLand` frame 4**; only the arms differ: +6, way ±70, cupped
(`DrgTLand` has them at +45, way ±60).

**Frames 4-8, the impact.** Everything below the shoulders is `DrgTLand` frames 4-8, copied (the lead toe planted 4-7
with the method's `land`, the leg tilting over its toe to about 40 degrees on the Held curve, `lift` on 7, toe off on 8;
the chest pitching from 24 to 34 at 7; the torso lagging the root by up to 0.3; the hips dropping what the rigid leg
allows, about 0.15-0.2, lowest on 7; the head's nod at 8-9 and its return by 12; the right leg swinging forward under
the body, knee leading). The arms hold the brace through the contact frame and a frame after it (+6 at 4, about -1 at
5), while the feet, the hips and the chest take the weight, and then **slam down into the A**: about -16 at 6, -36 at
7, and **-50 on the chest, way ±95, at frame 8** (`DrgTLand`'s frame 8 exactly), 56 degrees in 3 frames, fastest on
frames 6-7 at about 20 degrees a frame, their roll turning from cupped to front-face-down. So the arms land last
(feet, hips, chest, then arms, then head), which is the order this plan's overlap rule wants, and the slam is still the
fastest thing in the piece. It is 56 degrees, not `DrgTLand`'s 95: the weight is read from its speed and from
everything else that is moving at once (the chest's 10-degree pitch, the nod, the torso's lag, the hips), not from its
size; question 13 asks you whether this landing from open wings is what you want, with the floor case's U landing
beside it in the same film.

**Frame 8 onward is `DrgTLand`.** From frame 8 every key is `DrgTLand`'s (frames 8-26: the split, the second step, the
guard carried on the run, `free` at 14 and the run-off in step with the Sprint), written from `DrgTLand`'s action by the
exporter, which asserts that every channel equals `DrgTLand`'s from 8 on, and every channel but the arms' from 4 on. The
markers are `DrgTLand`'s: `strike` 0, `contact` 4, `branch` 8, `ownUntil` 10, `free` 14, `sprintAt`, `sprintStride`
0.84, the plant windows (left 4-7, right 10-13) and `coast` = `DrgTLandCoast`. At the split the rule treats it exactly
as `DrgTLand`: 25 or more plays on, 14 to 25 swaps to `DrgTLandCoast` on frame 8 with a 1-frame fade (the two pieces
are identical on frame 8, so the swap cannot be seen), under 14 releases to the game's legs.

**The speed it is keyed on.** The Held curve, like `DrgTLand` (its frames 4-8 ARE `DrgTLand`'s). After a fall the
touchdown speed is anywhere from 18 to 25 with no key held in the air, and up to 25 or a little over with one; the plant
hold keeps the lead toe on its spot whatever the speed (section 5.1), and the skate check runs this piece on
`GAME_Travel_Air` touching down after 18 and after 40 frames of fall, with and without a key (section 12).

**What the camera sees.** From behind: the wide cross falling, the hands turning over and the cross lifting a hand's
breadth as the lead leg swings in under the body; the contact; for a frame the arms stay out while the head and
shoulders drop; then the arms slam down into the A beside the hips; then the run on with the guard up, or the settle.
From the side: the fall pose's knee coming through into a forefoot landing, the chest pitching over it, the arms coming
down from shoulder height to beside the hips.

**Where it comes from.** The arms out to the sides in the air and coming down on landing: the vault's study of jumps,
falls and landings, "In the air the arms are out to the sides; on landing the body drops and both arms come down in
front" (`08 Animation/03 Authoring/Roblox Animation Guide 5 - Blocked Hits and Landings.md`, "What the references
show") **(vault)**; your fall stills, the hands turned up **(owner)**; the bird study's order (the flare comes once,
before contact) **(research)**; the legs, hips, chest and head: `DrgTLand` (section 5.2); the brace, the hands turning
over and the arms landing last: mine.

### 5.3 `DrgTLandCoast`, the landing with no key held (frames 0-8 = `DrgTLand`; keyed on the Coast curve)

**When.** The split at `DrgTLand` frame 8 found the flat speed between 14 and 25: the player let the keys go before
landing (or never held one), and the body is coasting down from about 19.7 at 40 studs a second per second, to rest
37.5 frames after the flip, about 7.8 studs on. This is the "settle" v4 drew as a rarely seen tail; it is the common
no-key landing, so it gets its own designed piece. It is plan v1's agreed ending: heavy, the weight dropping onto the
lead leg and back once, into the Muay Thai guard.

**Frames 0-8** are `DrgTLand`'s, copied from that action (never re-keyed, so the two can never drift); in the game the
lead toe's plant hold covers the lower speed (the leg tilts less over its toe than keyed). When the landing came from
open wings (`DrgTLandFall`), the swap is made on frame 8 too, where `DrgTLandFall`, `DrgTLand` and this piece are the
same pose, so this piece's own frames 0-7 are never seen in that case.

**Frames 8-14, a shorter second step (19.7 to 15.7 studs a second, 0.33 to 0.26 studs a frame).** The body rises out of
the catch, less than in the run-on. The right leg swings through and plants at frame 10 on its toe edge, tilted about 8
degrees with its knee in front, about 2.0 studs ahead of the lead toe's spot (the coast covers 2.0 studs from frame 4 to
10), down for 10-13, leaving on 14. The arms rise out of the A and forward, slower than in the run-on; the chest from
33 to about 26; the lean on its way up.

**Frame 14, `free`.** The flat speed is about 15.7, under 18, so the game does not hand over and the clip plays on.
From here a key pressed during the settle hands the body back to the game at once, without waiting for 18: the speed
can only rise under a key (the coast and the brake only take it away, and a shove is a hit, which rule 1 stops), so
three updates of rising speed above 6 studs a second (`SprintBlendLow`, where the game's own Sprint starts to show) end
the piece with `FREE_FADE` (rule 3c, section 6.2). v5 waited for 18 (`FREE_AFTER`), which from the braking step at 13
studs a second is about 7 frames of braking steps under a body that is speeding up. A key pressed between frames 8 and
14 is left to `free` itself: the step that is playing is a running step, and with a key held the speed is over 18 by
frame 14 (the plant holds keep any planted foot still during the fade).

**Frames 14-23, the braking step (13 to 9 studs a second).** The lead (left) leg swings forward under the body and
plants a short braking step at frame 18, on its toe edge with the knee in front (about 12 degrees), about 1.2 studs
ahead of where the body is, down for 18-23 while the body passes over it at 0.22 to 0.15 studs a frame: the brake. The
weight is carried back over it: the chest comes up from about 22 to 14, the hips sit back, the arms come up toward the
guard, the right fist first (the rear hand, as the stance holds it higher and further back).

**Frames 23-30, the gathering step (9 to 5 studs a second).** The right foot comes up beside and a little behind the
lead and plants at frame 28 on its toe edge, on the stance's rear spot relative to the lead (0.08 studs a frame of
body travel left), down from 28 to the end. From 28 both feet are down, and the root slides to rest at frame 37.5 over
them; the plant holds keep both soles still while the leg tops travel the last 0.3 studs forward over them.

**Frames 30-44, the settle.** The weight rocks forward onto the lead leg and back once (plan v1's "the weight drops onto
the lead leg and back once", frames 30-42: the chest from 14 forward to about 18 and back to the stance's +1 by 44), the
chest turns back to 16 degrees to its right, the arms arrive in the high guard by about 42, the rear heel comes down
onto its toe edge at the stance's angle.

**Frames 40-50, the hand-back of the legs.** From frame 40 the legs are on the stance as the game shows it (the same
`out` legs as `DrgT` frame 0, or the re-posed stance's own legs if `DrgStance` is in `STANCE_OWN_LEGS`) and stay there
while the arms and chest finish arriving. The clip carries `ownUntil` at 40: the game's share of the legs comes back
over about 8.6 frames while the keyed legs already equal what the game would show, so nothing moves. **Frame 50 is the
stance as the game shows it**, arms and chest and head exactly `DrgStance` frame 0. The clip has no `free` hand-off
here; it plays to its end and the game's end fade (5.4 frames) hands it to the stance, which it equals.

**What the camera sees.** From behind: the same landing (the U, the slam into the A), then two shorter steps as he
slows, the arms coming up into the guard, a rock forward and back, standing. From the side: a forefoot landing, a
second step, a braking step with the body sitting back over it, the feet gathering, the rock, the stance.

**Where it comes from.** Plan v1's guard settle **(owner)**; the vault's landing recovery and Cube Spike's "steadying
step" **(vault, session review)**; the coast curve **(measured)**; the step lengths: mine, from the curve.

### 5.4 `DrgTStop`, the two-footed landing (frame 4 = the contact; keyed on `GAME_Travel_Stop`)

**When.** A touchdown whose flat speed is under 18 when the piece starts: after `DrgTWall` (about 0, the body pressed
against the wall), after a "blocked" end, after a long fall in which the speed coasted away in the air (the air coast
is a quarter of the floor's, 10 a second per second, so 25 falls under 18 only after about 42 frames of fall). So its
sources are two, and v5 designed it from one: the fall loop (`DrgT` 56-96, or `DrgTWall`'s own loop, 24-64), and the
wall's rebound (`DrgTWall` 6-23: a wall closer than about 13 studs stops the flight at frame 11-12 and the body is on the
floor about 8 frames later, so it lands at about Wall frame 8, mid-rebound, the arms at about +15, way ±37, still
coming off the wall). From both, the arms meet it without a raise (below, and section 5.7).

**The speed it is keyed on, computed instead of guessed.** `GAME_Travel_Stop` is a root touching down at 12 studs a
second (the middle of the cases it serves) and coasting at `CoastDeceleration` 40 a second per second: 12 at contact
(frame 4), 9.3 at 8, 6.7 at 12, 4 at 16, 0 at frame 22, 1.8 studs travelled from the contact. (v4 guessed 12 to 0 over
12 frames and left the real value to Studio; the code gives it.) Real touchdowns from 0 to 18 are covered by the plant
hold: below 12 the root moves less than keyed and the legs tilt less over their toes; above it (up to 18, 0.3 studs a
frame at contact) the hold keeps the soles and lets them go early if the legs run out of reach. The skate check runs on
previews at 0, 6, 12 and 18 (section 12). With a key held the speed rises instead (45 a second per second), and the
piece hands over to the run at `free` (below).

**Frames 0-3, the reach (in the air).** **Frame 0 is `DrgT` frame 56 exactly** (the fall pose), so the fade from the
loop starts from the same pose. Both legs reach: both knees forward (slides about 0.4), both legs tilted about 8
degrees, the feet about 0.6 apart sideways and turned out a little (your landing note), the chest from 15 to **20 at
frame 4**. **The arms are `DrgTLandFall`'s, frames 0-8, copied** (the exporter asserts it): the brace from open wings,
-6 to about +6 at frame 4, way ±78 to ±70, the hands turning over from up to cupped. v5 raised them from the cross into
a U (+55, way ±45), which from the loop is a 61-degree raise straight before a 95-degree slam (the second flap of
section 1.6), and from the wall's rebound pulled the arms off the wall and up about 30 degrees before slamming them:
the wall's own fling (+20, palms forward) is already the brace, and from there the arms only have to come down.

**Frames 4-12, the catch.** The lead toe touches at frame 4 and the right at 5 (a frame apart, so it does not read as a
jump-stop); both are planted with `land`. The legs tilt about their toes as far as the rig allows, so the hips drop about
0.10 by frame 8 (about 0.4 with the R6 crouch, question 8); the arms hold the brace through 4-5 and slam down to the A
(-50, way ±95) by frame 8, fastest on 6-7 (`DrgTLandFall`'s slam); the chest pitches to 30 by frame 7; the head nods
once. The lead foot takes one short braking step: lifted on 7 with `lift`,
replanted at 9 about 0.4 further forward, down from 9 to the end.

**Frame 12, `free`.** With no key held the speed is about 6.7 here and falling, so the clip plays on. With a key held it
is about 18 (12 rising at 45 a second per second for 8 frames) and the game fades the clip into the run, the plant holds
keeping the soles still through the fade.

**Frames 12-36, back to the guard.** The weight rocks forward onto the lead leg and back once (frames 14-26, the Muay
Thai rhythm, plan v1), the arms rise from the A into the high guard (the right fist first), the chest turns back to 16
to its right and straightens to +1, the rear heel comes down onto its toe edge at the stance's angle. From frame 27 the
legs are on the stance as the game shows it, and the clip carries `ownUntil` 27, so the game's share of the legs comes
back by about 35.6 with nothing to change. **Frame 36 is the stance as the game shows it.** The clip runs to its end and
the game's end fade (5.4 frames) hands it to the stance, which it equals.

**What the camera sees.** From behind: the open cross (or the arms coming off the wall) braced as both feet reach, the
two feet a frame apart, the arms slamming down into the A, a rock, the guard. From the side: both knees reaching under
the body, a two-footed forefoot landing, then a boxer settling.

**Where it comes from.** The two-footed bird landing (the owl and the beach eagle: both feet reaching) **(research)**;
the arms out in the air and coming down on landing: the vault's Guide 5 **(vault)**; plan v1's guard settle
**(owner)**; the deceleration **(measured)**; the brace shared with `DrgTLandFall` and the amounts: mine. (The birds'
"wings high at contact" belongs to a landing straight out of a glide; here the flare, or the wall, has already done
that.)

### 5.5 `DrgTWall`, stopped by a wall (frame 0 = the stop)

**When.** The flight ends against something solid before the flare has begun (the clip before frame 40): "short" (the
flight's distance was cut by the wall check before the run started; the Jet Dash plan's proposed `short` reason, its
section 7 change 2) or "blocked" (something solid mid-path), on the local screen; on other screens, once the flight
has been seen running (its flat speed seen over 60: the latch, section 6.2), the flat speed staying at 30 or less for two
updates in a row between clip frames 8 and 30. The flight's own pace never drops under 30 before frame 36.5, so only a
wall can cause it, and the window ends at 30 to leave 6 frames for the case where the replicated physics runs ahead of
the clip (section 6.6). A flight that is never seen running at all (a press against a wall closer than 1 stud, where
`runT` does not fly) swaps here too: locally when `runT` returns without a flight (it reports `"short"`, section 9 item
11), on other screens when the clip reaches frame 24 with the latch still unset and the fighter on the floor (24 leaves
18 frames, 300 ms, for network lag). After frame 40 a wall end needs nothing: the flare is already a body braking with
its arms forward, and the clip plays on into the fall.

**Why it is its own piece.** A wall closer than about 13 studs ends the flight at frame 11-12 at 50-60 studs a second;
the body falls about 1.9 studs and is on the floor by about frame 20. v3 let `DrgT` play on into its calm rise and then
stood him on the floor in the dart pose until `land` at 27. A wall at that speed deserves a reaction, and the landing
after it has no speed to run on with.

**Beat by beat.** Crossfaded in over 3 frames from wherever `DrgT` was (the stroke's tail, the dart or the rise):
- **frames 0-4, the hit:** the chest snaps up from its lean (40-50) to about 5 (the body's front meeting the wall),
  the head jolts back about 12 degrees on the neck at frame 2 and forward again by 5, the arms fling forward and up to
  about +20 on the chest, way ±25, front faces forward (the hands meeting the wall, braking), the legs swing forward under
  the hips (both knees slid about 0.5, the legs about 15 degrees back): the bird's flare, compressed into 4 frames by the
  wall;
- **frames 4-12, the rebound:** the hands push off (the arms bend back to about way ±50 at +10, the shoulders sliding
  back 0.2), the chest rocks back to about 10 and returns to 15, the body hanging off the wall;
- **frames 12-24, into the fall:** the arms open out and down into your fall pose (-6, way ±78, hands turned up), the
  lead knee forward, the feet apart and turned out; frame 24 equals `DrgT` frame 56 exactly;
- **frames 24-64, the fall loop:** a copy of `DrgT` frames 56-96 (copied from that action, never re-keyed), with
  `loop_start` 24 and `loop_end` 64, 20 frames of padding (length 84), and `land` at frame 6 (so a touchdown from frame
  6 on, the usual case for a wall near the floor, starts the landing).
Its touchdown plays `DrgTStop` (the speed is near 0 against the wall), usually during the rebound (about Wall frame 8,
from a wall 10 studs away), sometimes in its loop; what the arms and the lead leg do from each is in section 5.7. Its
named turns (the head's jolt at 2 and 5, the hit at 4, the rebound's end at 12, the loop's) are listed in section
3.1. The Jet Dash's note on the wall applies here too:
after a stop the code still pushes the body along the travel at the flight's exit speed (25, with a fifth of the vertical
speed), so the body slides down the wall face; that is the move's physics, not the clip's, and is listed in section 14.

**What the camera sees.** From behind: the low A or the rising arms flung forward and up against the wall, the head
snapping back, then the cross falling down the wall face, rocking. From the side: a body slapping into a wall with its
arms and knees forward and sliding down it.

**Where it comes from.** A bird braking short (its flare, compressed) **(research)**; the Jet Dash's planned wall stop as
the pattern for a crossfaded wall ending **(project plan)**; the amounts and timing: mine.

### 5.6 The endings' supporting chart (starting values)

| Piece, frame | Key type | Chest lean / turn | Hips | Arms (chest space) | Legs |
|---|---|---|---|---|---|
| Land 0 | keyframe (= `DrgT` 46; the flip) | 10 / 0 | root 0.78 above standing | U rising, +60, ±45 | L 60 back, knee 0.95 (the flare); R 25 back |
| Land 1 | (the flare's peak) | 14 / 0 | root 0.69 | U +66, ±40, cupped | L swinging down and forward fast |
| Land 3 | (reaching) | 20 / 0 | root 0.34 | +50, ±55 | L 10 knee-fwd (slide 0.35), sole reaching; R 20 back |
| Land 4 | KEYFRAME (contact, `DrgT` 50.3) | 24 / 0 | 2.06 at the L leg's top; root 0.08 | +45, ±60 | L on its toe edge, planted (window 4-7); R swinging |
| Land 7 | (last L plant) | 34 / 2 | about 1.85; torso 0.3 behind root | -30, ±90 | L about 40 (Held curve), `lift` |
| Land 8 | EXTREME (catch); `branch` | 33 / 3 | lowest | -50, ±95 (the A) | L toe off; R knee fwd; no foot down |
| Land 10 | keyframe (step); `ownUntil` | 31 / 5 | | rising, fists past the hips | R plants on its toe edge, about 3.0 ahead (window 10-13) |
| Land 14 | `free` | 30 / 6 | torso back on the root | the guard on the run | R leaving; L swinging fwd |
| Land 26 | (end) | 30 / 8 | | guard | in step with `GAME_Sprint_Game` at 0.84 |
| LandFall 0 | keyframe (= `DrgT` 56) | 15 / 0 | root 0.78 or more above standing | -6, ±78, hands up (roll 80) | the fall pose: L 20 back, knee 0.8; R 35 back, 0.3 higher; turned out |
| LandFall 2 | (the brace rising, hands turning over) | 19 / 0 | | about 0, ±74, roll about 50 | L swinging fwd fast; turn-out easing |
| LandFall 3 | (reaching) | 21 / 0 | root 0.34 (floor) | about +3, ±72 | L 10 knee-fwd (slide 0.35), sole reaching; R 20 back |
| LandFall 4 | KEYFRAME (contact) | 24 / 0 (= Land 4) | = Land 4 | +6, ±70, cupped (roll 20) | = Land 4 |
| LandFall 5 | (the brace held) | = Land 5 | = Land 5 | about -1, ±72 | = Land 5 |
| LandFall 6-7 | (the slam, fastest) | = Land | = Land | -16 at 6, -36 at 7 | = Land |
| LandFall 8-26 | (= Land 8-26) | | | -50, ±95 at 8, then = Land | = Land |
| Coast 0-8 | (copy of Land 0-8) | | | | |
| Coast 10 | keyframe (step) | 28 / 5 | | rising out of the A | R plants about 2.0 ahead (window 10-13) |
| Coast 14 | `free` (rarely used) | 24 / 7 | | coming up | R leaving; L swinging fwd |
| Coast 18 | keyframe (brake) | 18 / 9 | sitting back | right fist leading up | L plants short on its toe edge (window 18-23) |
| Coast 28 | keyframe (gather) | 14 / 12 | | near the guard | R plants on the stance's rear spot (window 28-end) |
| Coast 36 | (rock forward) | 18 / 14 | | guard | weight over L |
| Coast 40 | `ownUntil` | 8 / 15 | | guard | the stance as the game shows it |
| Coast 50 | stance (as the game shows it) | +1 / 16 R | stance | guard | stance (`out` legs) |
| Stop 0 | keyframe (= `DrgT` 56) | 15 / 0 | | the fall's cross (arms 0-8 = LandFall's) | the fall pose |
| Stop 4 | KEYFRAME (contact) | 20 / 0 | | +6, ±70, cupped (the brace) | L toe down (R at 5) |
| Stop 8 | EXTREME | 30 / 2 | -0.10 (-0.4 with the crouch) | -50, ±95 (after -1 at 5, -16 at 6, -36 at 7) | L short step 7-9 |
| Stop 12 | `free` | 24 / 5 | | rising | both down |
| Stop 20 | | 12 / 10 | | rising to guard | weight forward on L |
| Stop 27 | `ownUntil` | 4 / 14 | | guard | the stance as the game shows it |
| Stop 36 | stance (as the game shows it) | +1 / 16 R | stance | guard | stance (`out` legs) |
| Wall 0 | (fade from `DrgT`) | as `DrgT` | | as `DrgT` | as `DrgT` |
| Wall 4 | EXTREME (hit) | 5 / 0 | | +20, ±25, palms forward | knees fwd 0.5, legs 15 back |
| Wall 12 | | 15 | | +10, ±50 | |
| Wall 24 | KEYFRAME (= `DrgT` 56) | 15 / 0 | 0 | -6, ±78, hands up | the fall pose |

### 5.7 Every source into every landing, frames 0-4 (new in v6)

v5 designed each landing piece from one source and left the rest to "the hand-off previews"; on the commonest landing
that hid a second flap. Here every source the code allows is worked through: which piece the rule plays, what the
arms and the lead leg do on the piece's frames 0-4 through the 4-frame fade (`LAND_FADE`), and what the hand-off check
must find. The numbers come from blending the source clip's chart (section 4.9, the wall's from 5.5) into the piece's
(section 5.6) over a linear 4-frame fade at playback speed 1 (scratch `plans_v2\wb_rev6\blends3.py` and `extra.py`):
the right arm's elevation in the chest's space on piece frames 0, 1, 2, 3, 4, its largest rise before the slam ("the
lift"), and the lead (left) leg's tilt (+ behind, "knee-fwd" with the knee in front). The left arm is the mirror of the
right half a loop later, so the loop's worst case is quoted once for whichever arm is low. These are what the design
gives; the bake and the NLA previews (section 11 step 10) measure the real ones, and the hand-off check (section 12)
passes when they agree within 3 degrees and no arm or leg turns outside the piece's named reach window (frames 0-3) and
its named contact and catch (4, 7-8).

**Out of the flare (`DrgT` or `DrgTRun` at 44 to 48) → `DrgTLand`.** The arms are rising into the U or at it, and the
piece's frames 0-1 finish the U, so the arms keep the direction they had. From 44: +25, +48, +59 (the U's peak, a frame
later than the floor case), +54, +45 at contact: the fade completes the last 34 degrees of the flare a frame sooner
than `DrgT` would have. From 46 (the floor Wingbeat, the designed case): +59, +66, +61, +51, +45 (a lift of 7, the
flare's own last degrees). From 48: +62, +57, +51, +45, +45: no lift, the arms only come down. The lead leg comes from
the flare's raised knee (55 back at 44, 63 at 46 and 48) and drives down and forward to 10 knee-fwd at frame 3; from 44
it first goes back about 1 more degree on frame 1 (the flare's knee still rising), inside the reach window. Expected:
one arm turn, at the U's peak on piece frame 1-2; the slam at 4-8; the lead leg's one turn at its last planted frame 7.

**From the top V (`DrgT` 27 to 36) → `DrgTLandFall` (raised ground met at the top of the arc).** The V comes down into
the brace with no lift at all: from 31, +30, +24, +17, +11, +6; from 33 (the overshoot), +34, +22, +12, +6, +6; from
35, a lift of about 4 at frame 4. Read from behind as the V lowering into the brace as the feet reach, then the slam.
The lead leg comes from the hang's 42 back and swings down and forward to 10 knee-fwd at frame 3 (35, 21, 3 on frames
1-3): a 52-degree swing, the fastest leg motion in the reach, the same as the floor case's. The chest dips about 3
degrees (from 25 toward the piece's 15-19) and then rises to 24 at contact: one turn, inside the reach window.

**From the fold (`DrgT` 37 to 43) → `DrgTLandFall` (raised ground met during the stoop).** The arms are going down and
back (37-40) or have just started the flare (41-43). From 37: +5, -4, -7, -3, +6 (they bottom out at -7 on frame 2
and lift 13 into the brace). From 39: -14, -17, -12, -1, +6 (a lift of 23, at most 11 degrees a frame). From 41 to 43
the flare's first frames are in the source, so the fade carries a flare begun and cut short by the ground: from 41
-25, -12, +3, +9, +6 (a lift of 34, the arms peaking at +9 on frame 3, at most 15 degrees a frame); from 42 a lift of
29 (at most 19 a frame); from 43 +5, +18, +21, +17, +6 (a lift of 16, the peak at +21 on frame 2). That is the only
source on which the arms rise quickly before the slam, and it is honest: the body was flaring when the ground came.
It stays well short of a flap: the rise is at most 34 degrees and the slam that follows is 56 to 71; v5's `DrgTLand`
would have raised the arms 70 degrees from 41 and 49 from 38 before slamming them 95 (scratch, "old v5" lines). The lead leg comes from
43-51 back to 10 knee-fwd by frame 3. Expected: the arms' one turn at their low point or the cut-short flare's peak
(frames 1-3), then the brace's top at 4 and the A at 8.

**From the settle (`DrgT` 49 to 55) → `DrgTLandFall` (a floor a little below the flight's end).** The arms are
opening down out of the U, and the brace meets them on the way: from 49, +53, +30, +15, +8, +6 (no lift); from 52, +20,
+8, +2, +2, +6 (a lift of 4); from 54, +5, -2, -3, +1, +6 (a lift of 9). The lead leg is coming down from the flare's
raised knee and keeps going: from 49, 59, 44, 24, 3, knee-fwd at 4; from 52, 42, 30, 15, -2 (knee-fwd at 3).

**From the fall loop (`DrgT` 56 to 96, the main use) → `DrgTLandFall` at 18 or more, `DrgTStop` under 18.** The
cross braces: from 56, -6, -7, -6, -1, +6 (a lift of 13); from 76, a lift of 12; from 82 and 88 (the right arm high),
lifts of 3 to 4; from 60 to 70, with the right arm at the bottom of its trade (-16 to -22), the lifts are the largest,
22 to 28 degrees: from 66, -22, -17, -10, -2, +6, at most 8 degrees a frame (a third of the stroke's speed, slower than
the fold), while the other arm, high in the trade (+10), comes down about 4 to meet it, so the two arms arrive level at
the brace. The lead leg comes from the loop's 12-20 back (knee 0.8) to 10 knee-fwd at frame 3, a 22-30 degree swing:
from 66, 14, 14, 7, -4 (knee-fwd), -10. The same numbers hold for `DrgTStop` from the loop, whose arms are the same;
its legs both reach to about 8 knee-fwd. Expected: the arms' one turn at their low point (frames 0-2, or none when they
are high), the brace's top at 4, the A at 8; no lead leg going backward anywhere in frames 0-4 (v5's fade pushed it
from 20 back toward 60).

**From `DrgTWall` → `DrgTStop`.** From the rebound (Wall 6 to 23; a wall 10 studs away lands the body at about Wall
frame 8): the wall's fling is already a brace (+20 on the chest, palms forward, way ±25 at 4, opening to +10, ±50 by
12), so the arms only come down to the brace and slam: from Wall 6, +19, +13, +8, +6, +6 (no lift); from Wall 8, +16,
+10, +7, +6, +6 (no lift); from Wall 12, +10, +6, +4, +4, +6 (a lift of 2); the way opening on from the wall's ±37-50
to the brace's ±70 and the A's ±95, one way, as it was already going. v5's U would have pulled the arms off the wall
and about 30 degrees up first (scratch, "old v5: Wall 8 into v5 Stop": +16, +16, +28, +44, +45). Both legs are already
forward from the hit (knees slid 0.5, legs 15 back) and only straighten to 8 knee-fwd: 15, 14, 10, -2, -8. From the
wall's own loop (24-64) the numbers are the fall loop's (a lift of up to 24 on the low arm).

**What the hand-off previews must contain (section 11 step 10), each with its expected numbers above:** `DrgTLand` from
`DrgT` 44, 46 and 48; `DrgTLandFall` from 31, 33, 37, 39, 41, 43, 49, 52, 54, and from the loop at 56, 66, 76 and 88;
`DrgTStop` from the loop at 56 and 88, from `DrgTWall` 6, 8 and 12 and from its loop at 30. Each is rendered at real
speed from the game camera and the side, and its numbers are read off the bake.

---

## 6. Every case the code allows, and what shows in each

### 6.1 The fade-in (frames 0-2), from whatever was playing

- **From the stance** (standing, under 18): `DrgT`; frame 0 is the stance, so the fade is invisible.
- **From the Sprint or a Shift dash** (18 or more): `DrgTRun` (section 4.10); two frames of blend from a running pose
  into the unplanted load; the arms rise from wherever the Sprint's fists were, in front of the chest, close to the
  guard's place; no foot is planted, so nothing skates.
- **From the air** (the main use): a slow drift (under 18) plays `DrgT`, whose load in the air reads as a small tuck
  (section 4.1, "In the air"); a press while still carrying speed (after a launch or a running jump) plays `DrgTRun`,
  whose load is a tuck by design. What was showing before is the Guard arms on the stock R6 Fall legs (measured; seen in
  the place in step 14).
- **From another swing** (a Wingbeat pressed during the end of a punch's fade): the same two-frame blend.

### 6.2 The rule that ends the flight's clip (a small code change, section 9 item 4)

`DrgT` (and `DrgTRun`) has **no `free` marker**, so `FREE_AFTER` never fades it. It has these markers instead, read by a
pure rule in `Core/QClip`: `land` (27), `loop_start` (56), `loop_end` (96), and `stop` = `"DrgTWall"` with `stopBefore`
(40). `DrgTWall` has `land` (6), `loop_start` (24), `loop_end` (64). `DrgTLand` and `DrgTLandFall` have `branch` (8),
`ownUntil` (10) and `free` (14); `DrgTLandCoast` `free` (14) and `ownUntil` (40); `DrgTStop` `free` (12) and
`ownUntil` (27). Every frame, for every fighter whose swing is one of these clips (in `AnimController`'s per-fighter
update, so other players' screens follow it too), the rule decides.

**What the rule remembers about the flight (the latch, new in v5; split into separate, defined values in v6).** v4's
rule read "the flight has ended" from the flat speed alone (30 or less), with nothing remembered, so a standing press
(flat speed 0, already on the floor) read as a flight that had ended and landed on frame 0. v5 added a memory but then
used one test, "the latch set and two slow updates", for three different questions (did a wall stop it, has it ended,
is it still running for the touchdown formula), and the flight's own slowing meets that test by frame 38 on every
normal flight (section 1.6). v6 keeps one value per question. Each fighter carries, from the press (all reset by
`PlaySwing` when `DrgT` or `DrgTRun` starts, and carried over into `DrgTWall`):
- **`flown`** (the latch): false at the press; set true the first time the flat speed is seen over **60** at or after
  clip frame 6. The flight leaves at 90 and stays over 60 until about frame 15, so every real flight sets it within a
  frame of the set-off locally and within the physics lag on other screens; no run (50), no press speed and no Shift
  dash's exit sets it before frame 6, because the clock starts at the set-off.
- **`slowFor`** (the wall test's counter): the number of updates in a row, **counted only on updates whose clip time is
  between frames 8 and 30** and only once `flown` is set, in which the flat speed has been 30 or less; reset to 0 by
  any update over 30 and held at 0 outside that window. The flight's own pace never falls under 30 before frame 36.5,
  so inside the window only a wall can make it count; outside it, it can never count at all.
- **`airSeen`**: set the first time `grounded` is seen false on an update after `flown` is set (the body seen in the
  air, flying).
- **`touched`**: set the first time `grounded` is seen true on an update after `airSeen` is set (the body seen back on
  the floor: on a floor Wingbeat, the flip).
- **`cut`**: set on the first update, after `flown`, on which the body was descending (more than 8 studs a second
  downward on the update before) and its downward speed has dropped by more than **3 studs a second** since the update
  before. While a glide's flight runs, its downward speed only ever grows (the flight's own pull, 64.75 a second per
  second, about 1.1 a frame); every end of the flight cuts it to a fifth (about 20 to 4 at the floor flip, 21.5 to 4.3
  at the air end near 47). A near fighter sees a drop of about 16 in one update; a far fighter, updated every third
  frame, still sees at least about 8.7 (19.3 before the cut to 10.6 two frames of full gravity after it). A hit is
  rule 1's, and a wall stop on the way up has no downward speed to cut and is the wall test's.
From these, three things are defined, and nothing else in this plan uses other words for them:
- **The wall test (rule 3):** locally, the run ended `"short"` or `"blocked"`; on other screens, `slowFor` 2 or more
  (so only inside frames 8-30), or the clip at frame 24 with `flown` still unset and the fighter on the floor (a flight
  that never started).
- **The flight seen to end (`over`):** locally, `QRunEnded` has been called; on other screens, `touched` or `cut` is
  set, or, as a backstop if both were missed, the clip has reached frame 66 (the flight lasts at most to frame 51, and
  this leaves 15 frames, 250 ms, for the physics to run behind the clip).
- **`running`, for the touchdown formula of section 5.1:** `flown` is set and the flight is not `over`. (Before `flown`
  there is no flight to run, and the formula takes full gravity and no cut, which is right for a body that is not
  flying.)
Before the latch is set, nothing about the speed can end anything (a standing press, a press at 25, a remote clip
whose speed has not arrived yet all play on). The slowing of the flight's own pace ends nothing anywhere.

The rule, in this order:
1. **Stunned or knocked** → stop the clip with the swing's usual cancel. "Knocked" here is the update's own `knocked`
   value (lines 862-866: `HT_Air`, or `HT_Stunned`, or recently hit while airborne), so it reads both attributes the slam
   watcher reads (lines 673-674). v3 read `HT_Stunned` alone, and a launch can set `HT_Air` without it (`endJump` and the
   launch paths, `MovementController` lines 418-424), which would have left `DrgT` playing at Action2 over the air-tumble
   reaction.
1b. **A landing piece whose body leaves the floor, or whose fighter blocks** (new in v6; `DrgTLand`, `DrgTLandFall`,
   `DrgTLandCoast` and `DrgTStop`, and only once `grounded` has been seen true since that piece started, its value
   `stood`, so the reach's own frames in the air are never cut). The move's lock ends 1.0 s after the press
   (`Startup` 0.1 + the shape's 0.7 + `Recovery` 0.2, facts section 1), which on a floor Wingbeat is game frame 60,
   `DrgTLand` frame 14; from then on a jump is allowed (`MovementController` line 1279 gates it only on
   `EndlagController:IsBusy()`), and `DrgTLandCoast` plays on to about game frame 96, `DrgTStop` to its frame 36. So:
   - **a jump** (the vertical speed over 12 upward: `Jump.launch` gives at least `UpBase` 50 on its first step, and
     nothing else on the floor lifts a body that fast; a launch by a hit is rule 1's), or **leaving the floor** (`grounded`
     false on 2 updates in a row: walked or slid off an edge; a single update of Freefall on a bump is ignored) → stop
     with `LEAVE_FADE` (3 frames), `swingName` cleared, so the game's own jump or fall shows at once. Not `FREE_FADE`:
     12 frames of a braking step on a body that is going up at 50 studs a second or more would show the step for a fifth
     of a second, at half weight 4 studs up and still there 6 studs up, which is acceptance item 7's "landing step in
     mid-air". At 3 frames the step is at half weight about 1.2 studs up and gone by about 2.3, and the plant hold is
     already off (it is never applied in the air, section 9 item 4b);
   - **a block** (the value `AnimController` already reads for the block layer, lines 991-994: the local
     `MoveController.State.blocking`, or `HT_Blocking` for others; read before the rule in the same update) → stop with
     `BLOCK_FADE` 0.08 s, the block layer's own fade (line 1003), so the high guard comes up as fast as it does out of
     anything else. Today the block layer shows "over everything but a swing" (line 989), so a block pressed in the
     settle would stay hidden under it for up to 0.6 s.
2. **A touchdown is coming** (the time to the contact `T`, section 5.1, is 4.5 frames or less, or `grounded` is already
   true) **and** (the clip is at or past `land`, **or** the flight is `over` as defined above) → crossfade into the
   landing that fits the speed and the source (4 frames, `LAND_FADE`, at the synced playback speed of 5.1; 1 frame if
   `grounded` came first with no piece started):
   - flat speed 18 or more, and the swing is `DrgT` or `DrgTRun` with its time from frame 44 to before 49 (out of the
     flare) → **`DrgTLand`**;
   - flat speed 18 or more from any other source (`DrgT` or `DrgTRun` before 44 or from 49 on; `DrgTWall`) →
     **`DrgTLandFall`**;
   - flat speed under 18 → **`DrgTStop`**.
   Section 5.7 gives what each source looks like. A standing press is on the floor from frame 0, but it is before
   `land` and the flight is not `over`, so it plays on: this is exactly the case v4 got wrong.
3. **The flight was stopped by a wall before `stopBefore`** → swap into `DrgTWall` (3 frames, `WALL_FADE`, no time jump:
   the old clip's speed set to 0 while it fades, the Jet Dash's `swapToStop` pattern), when the wall test defined above
   is met and the clip is before frame 40 (section 5.5 for why the remote window ends at 30).
3b. **The landing's split** (`DrgTLand` and `DrgTLandFall`, when the time passes `branch`, frame 8): flat speed 25 or
   more → play on; 14 to 25 → swap to `DrgTLandCoast` at the same clip time with a 1-frame fade (all three are the same
   pose on frame 8); under 14 → release: playback speed 0, stop with `FREE_FADE` (12 frames), `swingName` cleared, so
   the game's own legs and locomotion take the body (section 5.1).
3c. **A settle overtaken by a key** (new in v6; `DrgTLandCoast` at or after its `free`, 14, and `DrgTStop` at or after
   its `free`, 12): the flat speed over 6 (`SprintBlendLow`, where the game's own Sprint begins to show) **and** rising
   on 3 updates in a row by at least 2 studs a second in total → stop with `FREE_FADE` (12 frames), `swingName` cleared,
   so the game's legs (the stance blending into the Sprint as the speed builds) take the body while it speeds up. On the
   floor after the flight the speed only rises under a key held along the travel (45 a second per second, 0.75 a frame:
   3 updates give 2.25); the coast takes 40 a second per second away, the brake 110, and a shove is a hit (rule 1). Before
   `free` nothing changes: the catch and the second step must play, and `FREE_AFTER` already hands over at `free` when
   a key has the speed at 18 or more. Under 6 the settle plays on over a creeping body, the plant holds keeping its
   soles (the root covers at most about 0.4 studs before it reaches 6 from rest).
4. **Airborne and the clip at or past `loop_end`** → set the clip's time back to `loop_start + (time - loop_end)`,
   keeping whatever the update overshot, so the loop runs at an even pace; **and if the track has stopped** (Roblox stops
   a non-looping track at its end, which can only happen if an update was later than the padding allows) and the fighter
   is still airborne, play it again from `loop_start` with a 2-frame fade.
5. Otherwise → play on. (The landing pieces' playback-speed sync and the contact nudge of section 5.1 are applied here
   too, while a landing piece is before its frame 5.)

**Where the rule runs, exactly.** In `AnimController`'s per-fighter update, immediately before the block that begins "A
swing that has run its course fades into whatever is underneath" (line 844 today), so on any frame where the clip has
passed `loop_end` the wrap happens first and the end-fade check (`TimePosition >= Length - SwingEndFade`, line 846) then
sees a time near `loop_start`. The margin this leaves, near and far fighters, is stated once in section 4.8: 14.6 frames
at 60, safe for a near fighter down to about 4 updates a second and for a far fighter (`FAR_STEPS` 3) down to about 12
frames a second; below that, rule 4's restart catches it. `flown`, `slowFor`, `airSeen`, `touched`, `cut` (with the
last update's downward speed it is measured against), `stood` and the rising count of rule 3c live on the fighter's
record beside `swingName`: the flight's five are reset by `PlaySwing` when `DrgT` or `DrgTRun` starts (`DrgTWall` is
only ever swapped in by the rule in the middle of the same flight, so it carries them over), `stood` and the rising
count whenever a landing piece becomes the swing. Rule 1b reads the block value, which today is computed later in the same update (line 991);
the call moves it above the rule, unchanged.

**The flight's own end reasons then need nothing more:**
- **"landed" (a floor take-off, frame 46):** the flip; `T` is 4.26 frames, so rule 2 starts `DrgTLand` on that frame,
  its contact on 50.3 (section 5.1).
- **"arrived" in the air (about 47, or 51 with steering):** rule 5 plays on through the flare into the fall loop; rule 4
  keeps the loop going; rule 2 lands it when the floor comes, through `DrgTLand` if the clip is still in the flare
  (before 49), otherwise through `DrgTLandFall` (or `DrgTStop` under 18). On other screens the end is seen as `cut` (the
  downward speed dropping from about 21.5 to 4.3), so the formula switches to full gravity on the right update.
- **"arrived" early at a wall, "blocked", or no flight at all:** rule 3 swaps to `DrgTWall` if the clip is before frame
  40; after 40 the flare plays on (it already brakes). Its touchdown lands through `DrgTStop`.
- **"stunned" or "knocked" from the flight:** v3 said the existing `QRunEnded` path stops the clip. **It does not**:
  `QRunEnded` (lines 1382-1393) returns early when `Clips[name].free == nil`, before `QClip.onRunEnd` ever sees the
  reason, and `DrgT` has no `free`. Two fixes, both made (section 9 item 4): the early return loses its `or
  Clips[name].free == nil` (onRunEnd already answers "keep" for a clip with no `free`, after its stunned and knocked
  check, so nothing else changes for any clip), with a spec case "a knocked run on a clip with no `free` stops"; and rule
  1 above catches every later stun or knock on every screen.

### 6.3 The landings

- **A floor take-off:** the Humanoid finds the floor at frame 46 (the flip), `DrgTLand` takes over on that frame from
  the flare's peak, its frames 0-3 the last 0.78 studs of the fall with the feet reaching, its contact at 50.3; at its
  frame 8 the split picks the run-on, the coast or the release by the speed your keys have made (section 5.1).
- **A take-off toward higher ground** can touch down anywhere from frame 27. Met at the top V or during the fold (27-43)
  it lands through `DrgTLandFall` (the V lowers into the brace, or the folding arms bottom out and brace); met during the
  flare (44-48) through `DrgTLand` (section 5.7 gives each). The flight is still running there, so the downward speed is
  small and cut to a fifth at the flip: the flip-to-contact part of `T` is about 5.2 frames (touching down at frame 30),
  so the piece starts one frame after the flip at a playback speed near 1. The previews test touchdowns at 30 and 38
  (section 11), and section 5.7's list adds 33, 37, 39, 41, 43, 44 and 48.
- **A touchdown before frame 27 with the flight still running** (the floor rising to meet the body while it climbs, a
  steep ramp): the flight does not end (it only ends "landed" on the way down), the body is carried along the ground by
  the flight and the clip plays on. Rare; noted in section 14.
- **A short flight** (a wall closer than about 13 studs, the flight ending at frame 11-12): rule 3 swaps to `DrgTWall`
  at once; its `land` is frame 6, so its touchdown about 8 frames later lands through `DrgTStop`. Previewed as
  `GAME_Travel_Wall10`.
- **After a fall from the air** (the main use): rule 2 starts `DrgTLandFall` (18 or more) or `DrgTStop` (under 18) so
  its frame 4 meets the contact; with no cut at the flip, the flip-to-contact part is about 1 frame and the piece starts
  about 3-4 frames before the flip. From any phase of the loop the cross braces and slams; it never rises into a second
  U (section 5.7: the largest lift is 28 degrees on the low arm of the trade, at most 8 degrees a frame). After a fall
  long enough to reach 34 studs a second downward (about 9 frames of fall), the game's own `Land` clip would also start,
  at Action priority and a weight of only 0.25 at 25 studs a second; the landing pieces are Action2 and own every joint,
  so they cover it. Whether a long fall needs a deeper landing is in section 14.
- **After the landing, the body leaves the floor or blocks** (new in v6): a jump once the lock is over, a walk off an
  edge, or a block ends the landing piece at once (rule 1b): the jump and the fall are the game's own from that frame,
  the block's high guard comes up in 0.08 s. A key pressed during the settle hands the body to the game's legs as soon
  as the speed rises past 6 (rule 3c).

### 6.4 Pressed from a run, and pressed standing with a key held

**From a run** (18 or more): answered by `DrgTRun` (section 4.10): the game plays the run twin, whose load never plants
a foot, so the 5 studs of skate v3 accepted cannot happen. Question 6 still asks whether you would rather the startup
brake the body (a gameplay change, yours); the plan does not depend on the answer, and question 12 below leaves the run
press untouched either way.

**Standing, with a key held** (how the move is aimed; section 4.1, "The path"). The root speeds up along the key (0.225
studs by frame 6) and the body turns toward it (A or D 90 degrees, S 180, in a few frames) under two planted toes.
- **With question 12 answered yes** (my suggestion): `runT` calls `movement:HeavyKickStarted(cfg.Startup)` when the flat
  speed at the press is under `RunVariantSpeed` 18, the same call `planted` makes for the Fireball (`SpecialController`
  line 402). For 0.1 s the keys are read as nothing by the movement (`MovementController` lines 1013-1016) and
  `Momentum.rootSlow` takes any slow drift off at 140 studs a second per second, so the root is still and does not turn;
  the keys still aim the move (`aimed` reads `KeysAim`, not the heading), and the flight turns the body to its travel
  from frame 6, during the stroke, as section 6.5 plans. The load's toes then never move. Gameplay cost: a press made
  while drifting under 18 loses that drift during the 0.1 s; the flight's 90 replaces it on frame 6.
- **With question 12 answered no** (the fallback, designed now): the plant hold keeps both toes on their spots while the
  root speeds up and turns. The toes are kept where they are, and each foot is allowed to turn with its leg about the
  centre of its touching edge (a pivot on the ball of the foot, which is how a person turns in a set position). W: the
  leg tops travel 0.225 further forward over the toes by frame 6, well inside the rig's knee slide (the lead is at
  about 1.12 of 1.3 at frame 4, so the lead's hold lets go on frame 5 if it would pass 1.3; it leaves on 6 anyway).
  A or D: the body turns 90 degrees over its toes; each leg's top swings about 0.5-0.7 studs sideways around the root
  while the toes pivot, the legs tilting sideways up to about 20 degrees for a frame or two, which reads as a turn on
  the balls of the feet. S, or any key more than about 100 degrees off the facing: the leg tops would cross over the
  toes, which no body can do, so on the local screen `PlaySwing` plays `DrgTRun` instead (its load never plants; the
  run switch gains "or a key held more than 100 degrees off the facing" for the local fighter). Other screens do not
  know the keys and play `DrgT`; there the hold lets go when the legs cross, and the feet are carried round with the
  body in 2-3 frames, a visible scuffle on someone else's screen. The previews `GAME_Travel_KeyHeld_W`, `_A` and `_S`
  show all of it, the skate check runs on them, and the result is shown to you with the films rather than hidden.

### 6.5 Steering, aiming and turning

A and D steer the glide up to 45 degrees a second (at most about 31 degrees over the glide), and the keys aim the move at
the set-off, backwards included (memory "Movesets serve ring-outs": "Keys may aim them"). The code turns the whole body
to face its travel with an `AlignOrientation` whose torque and angular speed are unlimited and whose Responsiveness is
`FacingResponsiveness` 60 (`MovementController` lines 297-303), so the turn is fast: a backward aim swings the body round
in a few frames, **during the stroke**, right on the T. Three consequences, all designed for now rather than measured
later:
- **Steering** is a slow yaw of the whole body under the clip; nothing in the clip fights it. A bank into the turn would
  be a code addition (like the Jet Dash's proposed bank), not part of this clip, and is not proposed.
- **Aiming sideways or back.** The player's camera does not swing with the body, so with a backward aim the player sees
  the stroke **from the front**, and with a sideways aim from the side. Both views are planned: from the front the V is
  the arms rising out to either side of the face, the stroke is the arms coming down outside the body toward the camera
  and out (the cup at the bottom brings the fists toward the viewer past the hips), and the A is wide and low; the
  chest's throw reads fully (the head and shoulders come at the camera). The NLA previews include `GAME_Travel_Back` (the
  root yawing 180 degrees over the first frames after the set-off at the code's turn rate, filmed from a camera fixed
  where the player's was) and `GAME_Travel_Side` (90 degrees), and the outline check is run on them from that camera.
- **A new key at the landing.** Holding a key along the travel only speeds the body up (the Held curve). A key held
  sideways to the travel at the touchdown also turns the heading toward it at `TurnRateLowSpeed` 720 degrees a second
  (12 a frame: at 25-30 studs a second the body is under `TurnBlendLowSpeed` 50), so the root can turn about 36 degrees
  over the lead toe's 3 planted frames. The plant hold keeps the toe and lets the foot pivot with its leg, as in the
  load; the preview `GAME_Travel_Floor_Turn` (a 90-degree key from the flip) checks the skate and the legs.

### 6.6 Other players' screens

Others only get `PlaySwing(character, "KitT", ...)` at the press and never `QRunEnded` (measured). Every part of the rule
in 6.2 reads only what every screen knows: the clip's time, the fighter's Humanoid state, its velocity, its `knocked`
value, its `HT_Blocking` attribute, a downward ray, and the values the rule keeps per fighter (`flown`, `slowFor`,
`airSeen`, `touched`, `cut`, `stood` and rule 3c's rising count). So others see the same endings: the fall loop in the
air, the wall reaction, the landing at the touchdown with the reach that fits its source, the split at the landing's
frame 8, and a landing cut short by a jump, an edge or a block.

**Network lag, and why the latch is there.** On another screen the clip starts when the press event arrives, but the
body's speed arrives with the physics' replication, which usually runs behind it, often by 100 ms (6 frames) or more.
So at clip frames 6-12 another screen can still see the speed as 0, or the run's 50, though the flight has left. The
latch makes that harmless: until the speed has been seen over 60, nothing reads the speed as an ending. Once it has, the
wall test needs the speed at 30 or less for two updates in a row (one noisy update cannot end anything), and only
counts them inside clip frames 8 to 30; the window ends 6.5 frames before the flight's own pace falls under 30, for the
rarer case where the physics runs ahead of the clip, and outside it the flight's own slowing cannot count. A flight
never seen at all is given until frame 24 (300 ms).

**The flight's end on other screens is seen on the body, not guessed from the speed (v6).** v5 let the wall test's two
slow updates stand for "the flight has ended" everywhere, and every normal flight meets that by frame 38, eight frames
before the floor flip, which on other screens sent the touchdown formula to full gravity early and planted the lead
toe about 0.6 studs in the air (section 1.6). Now another screen calls the flight over only when the replicated body
shows one of the two marks every end of a glide's flight leaves: back on the floor after being seen in the air
(`touched`), or its downward speed cut by more than 3 studs a second in one update while descending (`cut`; the real
cut is 8.7 or more even for a far fighter), with frame 66 as the backstop. The flight's ordinary slowing leaves neither
mark, so on a floor Wingbeat the remote formula keeps the flight's pull and the cut to a fifth until the flip and
starts `DrgTLand` on 46 at 0.94, as the local screen does (section 5.1 works it).

**The landing on other screens follows the replicated body, not the clip.** The touchdown input (ray, `grounded`,
downward speed), the source's clip time that picks the reach, and the split's speed are all read on that screen, the
body's values on the same timeline as each other, so the landing piece starts and splits where the body really lands
on that screen, whatever the lag between the press event and the physics. One consequence of the lag: the reach is
picked by the clip's time, which on another screen runs ahead of the body by the lag, so a floor Wingbeat watched with
6 frames of lag lands with the clip at about frame 52, not 46, and plays `DrgTLandFall` (the brace from the opening U,
section 5.7's settle rows) rather than `DrgTLand`. Both are designed landings; which one another player sees depends on
their lag, and the films of step 14 include one from a second client to show it. Not yet tested with two clients
(section 14). Far fighters are updated every 3 frames (section 4.8), which can delay a landing's start by up to 2 frames
on a far screen; the playback-speed sync (0.7-1.4) absorbs it.

### 6.7 A hit or another action during the move

- **A stun or knock** at any time (the flight, the fall, an ending piece) stops the clip by rule 1 on every screen, and
  by `QRunEnded` on the local screen once its early return is fixed (6.2). v3 called the flight case "existing"; it was
  not.
- **Another move pressed during the fall or an ending piece** (an M1, another special): `PlaySwing` stops the other
  playing swings only if their clip has a `strike` (line 1101), then makes the new clip the swing (line 1122). So
  `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall` each carry **`strike = 0`** (the Jet Dash's
  choice for `InfTStop`): `PlaySwing` then stops them like any swing, `swingName` moves to the new clip, and the end
  fade, `CancelSwing` and `OWN_LEGS` follow it. `strike = 0` also means "no speed-up" (line 1166 plays a clip with no
  positive strike at speed 1). The spec gains "a swing pressed during `DrgTLand` stops it", and the same for each
  landing piece.
- **A jump during a landing piece** (new in v6). The move's lock lasts 1.0 s from the press (game frame 60); on a floor
  Wingbeat that is `DrgTLand` frame 14, and `DrgTLandCoast` plays on to about game frame 96, `DrgTStop` to its frame 36,
  so the player can jump in the middle of the settle. Rule 1b sees the upward speed on the jump's first update and
  stops the piece over 3 frames: the game's own jump (the Guard arms over the stock R6 jump and fall) is what shows, and
  no braking step or rock plays in the air. The landing after that jump is the game's own `Land`, not a Wingbeat piece
  (the Wingbeat is over). A jump during the flight or the fall is not possible (the jump needs the floor or coyote time,
  `MovementController` line 1273).
- **Walking or sliding off an edge during a landing piece** (new in v6): two updates of `grounded` false end it the same
  way (rule 1b), and the game's own fall shows; the plant hold is already off in the air.
- **Blocking during a landing piece** (new in v6): F held (or `HT_Blocking` on another player) ends it with the block
  layer's own 0.08 s fade (rule 1b), so the high guard comes up at once instead of staying hidden under the settle.
  Blocking during the flight or the fall loop stays hidden under `DrgT`, as it is today under every special's clip; that
  is the move's own window and not changed here (section 14).
- **A key pressed during the settle** (new in v6): once `DrgTLandCoast` or `DrgTStop` is past its `free`, a speed rising
  past 6 under the key hands the body to the game's legs at once (rule 3c), instead of showing braking steps under a
  body that is speeding up until it reaches 18.

### 6.8 The game's live legs (`LiveLegs` → `Core/Legs.bend`), and the decision this plan makes

**What the game does today (read in code).** In its `RunService.PreSimulation` loop, `AnimController` calls
`LiveLegs.update` for every fighter (line 1858 today), passing whether the playing swing is in `OWN_LEGS` (line 1865), or,
standing still and playing nothing, whether its kit stance is in `STANCE_OWN_LEGS` (line 78, empty today; the stance-legs
plan adds kits to it once their stances are re-posed).
Every leg goes through `Legs.bend` unless it is a kick's kicking leg or the swing is listed (line 73: only `BrzUp`, by
your word "Keep own legs", given for the Bruiser uppercut only). `bend` keeps the sole where it was keyed and rebuilds
the leg pointed dead ahead with its top in front of the foot (at least about 0.35), erasing any splay or foot turn, and
pulls a foot back when its knee would leave the body. How hard it acts (lines 441-459) is the product of four smooth
ramps: the chest's tilt (`share(UpVector.Y, 0.6, 0.85)`: full under about 32 degrees, none past about 53), the leg's
own tilt (`share(axis.Y, 0.3, 0.6)`: full under about 53, none past 72.5), the lowest corner's height above the root's
floor line (full under 0.5, none past 1.2) and the leg facing forward. It does not know the body is in the air.

**Where it would act on the Wingbeat, frame by frame (computed from those lines with this plan's chart; scratch
`plans_v2\wb_rev\bendgate.py`; left / right).** Frame 7: 0.61 / 0.58. Frames 9-12: about 0.0-0.11 (the chest at 49-52
shuts the chest ramp). Frame 14: 0.47 / 0.39. Frame 16: 0.39 / 0.36. Frame 18: 0.61 / 0.60. Frame 20: 0.79 / 0.79. Frames
23-35: about 1.0. Frame 40: 0.89. From the flare on, through the whole fall loop, and on every frame of every ending
piece: 1.0. v3 said "not at all" on frames 7-29; that was wrong (at a 42-degree chest the chest ramp alone is still 0.61).
On straight legs trailing behind their knees, `bend` changes the pitch little (under about 1 degree), so the dart and the
rise would look nearly the same; but on every one of those frames it erases any roll, yaw or turn-out of a leg and any
sideways gap between the feet made by turning a leg about its hip, and from the flare on it would erase the lead leg's
raised swing and the fall's turned-out legs, and on the landing pieces its "pull the foot back" can move a planted foot
(the uppercut's lesson: "the front foot slid 0.6 studs in the load").

**The decision: (i), list the Wingbeat's clips in `OWN_LEGS`.** `OWN_LEGS = { BrzUp = true, DrgT = true, DrgTRun = true,
DrgTLand = true, DrgTLandFall = true, DrgTLandCoast = true, DrgTStop = true, DrgTWall = true }`, with the endings' `ownUntil` markers read
beside it (below). The reason, stated correctly this time: the plan's legs carry
splay, turn-out, a raised lead leg and world-pinned plants on most frames from 7 onward, all of which `bend` erases or
moves, and the legs are posed with the method's leg rig and pass the knee checks on their own (the grounds `BrzUp` was
listed on); with (i) the Blender films and checks show exactly what the game shows. It is one line of code, but it
extends a rule you gave for one piece, so it is **your call: question 7**. Every name is needed because ownership is read
from the playing swing's name, and each ending becomes the swing when it crossfades in.

**How the hand-overs look with (i), worked out (code facts: `LiveLegs` line 259; facts section 12).** The principle:
**at every moment the legs pass between the clip and the game, the clip's keyed legs already equal what the game would
show**, so the share can move either way without anything moving. v4 missed this: it started on the raw stance and let
the endings hand back while ending on the raw stance, and the game never shows the raw stance (its `bend` turns the lead
leg 24.5 degrees, its middle 0.40 forward). That would have put a knee-back-then-forward into frames 0-5 and a 24.5-degree
swing of the lead leg over about 8.6 frames after each ending, standing still. Now:
- **At the press.** The game's own share ramps out at 12 a second (the keyed legs take full hold by about frame 5).
  `DrgT` frame 0's legs are the stance as the game shows it (the `out` legs of `legs_in_game.py` on `DrgStance`, or the
  re-posed stance's own legs if `DrgStance` is in `STANCE_OWN_LEGS`, section 4.1), and the load from there is
  knee-forward on both legs, which `bend` barely changes; so the only difference is inside the 2-frame fade from the
  raw stance track: about 2.5 degrees on the lead leg for one frame (the two ramps' product, 10% of 24.5). The
  hand-off preview simulates both ramps and measures it.
- **Across the swaps.** Ownership is read in `PreSimulation`, while the swing's name is changed in the per-fighter update
  (`RenderStepped`), so on a crossfade frame the new name reaches the legs one frame later; every name is listed, so the
  flag stays true across every swap and never dips.
- **At the end of each ending: `ownUntil`.** v4 handed the legs back only when the clip stopped being the swing (at
  `free`, or at the end fade), at the same moment the clip began fading into something else, so the two blends crossed.
  Now each ending carries an `ownUntil` marker (section 9 item 7): from that clip time the game's share comes back over
  about 8.6 frames (7 a second) **while the clip is still playing legs that already equal the game's**: `DrgTLand` and `DrgTLandFall` from
  frame 10 (its second step and run-off keyed the way `bend` leaves a running leg, in step with the Sprint as the game
  shows it), `DrgTLandCoast` from 40 and `DrgTStop` from 27 (their legs on the stance as the game shows it from those
  frames). By the time the clip fades into the Sprint or the stance, the game has had the legs for a while and the
  keyed and shown legs agreed all along. If the Dragon's stance is in `STANCE_OWN_LEGS` by then, the stance keeps its own
  legs after the clip and the endings' `ownUntil` is simply left off (the shown stance is the keyed one).
- **A stun or a hit.** If the clip is cut, the same 8.6-frame hand-back happens under the hit reaction, which covers it.
- **The plant hold** (section 9 item 4b) is a separate pass, run after ownership and `bend`, so a planted sole stays put
  whoever owns the leg.

**If you say no (the fallback, (ii)).** The legs are then designed so `bend` changes them by under about 2 degrees on
**every frame it acts on, frames 0-116 of `DrgT` and `DrgTRun` and every frame of the endings**: no roll, yaw or
turn-out of any leg anywhere (the feet kept apart only by the hips' own width), pitch-only legs in the dart and the rise,
the flare's lead knee kept under 53 degrees of leg tilt, no splay or turn-out in the fall (your "pointing outwards" is
dropped and that is said in the report), every low leg with its top at least 0.4 in front of its foot, and the landing
pieces' planted feet checked frame by frame with `legs_in_game.py` for any foot pulled back (the plant hold still applies
on top). The first and last frames are still keyed on the stance as the game shows it, which under (ii) is simply what
`bend` makes of every frame. Every film and sheet is then made from the `legs_in_game.py ... out` clip (the game's
legs), never from the raw bake.

---

## 7. How it reads from the game camera, and from other players' cameras

**The player's own view.** The game camera sits behind and above the root (Blender Mastery 1's measurement: 12.1 studs
behind, 4.7 up, looking about 15 degrees down, a 70-degree vertical view) **(vault)**, widening 2 degrees at the
set-off. From there:
- **what reads:** the arms rising into the Y, the T at the set-off, the collapse to the A, the re-opening up into the
  top V, the fold down and back, the flare's tall U over the head, the opening into the fall's cross and its rocking
  trade, the head and shoulders dropping in the load, the soles appearing below the hips when the legs kick back and the
  lead sole coming up in the flare, the arms slamming into the A on landing;
- **what hides:** the chest's forward throw (it only shortens the torso and drops the head in the frame), any arm motion
  straight toward or away from the camera, the head's nod, the arms' roll, a knee coming forward (it is behind the
  torso);
- **so the design puts every beat's change in the frontal plane** (up and out, down and out, the fold down and in, the
  flare's rise) with only as much forward-back motion as the side view needs (the cup at the bottom, the sweep back in
  the tail, the flare's reach forward). Every beat's outline from behind is listed in section 3.5, each at least 1.2
  studs from the last at a fist **measured in the game camera's own space** (projected onto the camera's picture plane,
  not in the root's space, where a motion toward the camera would count but not show). The film checks each one
  (section 12).

**When the move is aimed back or sideways** the player sees it from the front or the side (section 6.5): from the front
the V and the stroke read as the arms coming up beside the face and down outside the body toward the camera, and the
throw reads fully as the head and shoulders come at the camera; the outline check is run from that camera too.

**Other players' views.** From the side the pitch reads fully: the coil over the toes, the long diagonal after the
throw, the body coming up at the top, the stoop, the flare's upright brake with the knee up, the landing. From the front
(someone the Dragon is flying at) the stroke reads as the arms going up and then down outside the shoulders, and the
body coming at them low, then the flare's U and knee as he arrives. The gust's victims are behind or beside the take-off
point and see his back and side as he leaves: the snap and the legs kicking toward them.

**The camera numbers not yet measured.** The camera's follow lag at 90 studs a second and any push-in beyond the
2-degree FOV are not measured; the Blender films use the fixed Mastery 1 camera and say so on screen (method section 4).

---

## 8. What must be preserved

- **The Dragon's stance as the game shows it** as the first frame of `DrgT` and `DrgTRun` and the last frame of
  `DrgTLandCoast` and `DrgTStop`, exactly, translations included (within 0.5 degrees and 0.01 studs): the arms, chest and
  head equal to `DrgStance` frame 0, the legs equal to the `out` legs of `legs_in_game.py` on `DrgStance` (what `bend`
  makes of it on screen), or to the re-posed stance's own legs if the stance-legs plan
  (`design/kits/stance_legs_plan_v1.md`) has put `DrgStance` into `STANCE_OWN_LEGS` by the time this is built. v4 said
  "the stance, exactly" and meant the raw keyed stance, which the game never shows. The raw stance's own fault (the left
  foot 0.44 in front of its knee) is the stance's, and its fix is the stance-legs plan's step C, not this piece's.
  (`DrgTLand` ends in the run-off, so it has no stance frame.)
- **The strike on frame 6.** `PlaySwing` plays a swing at `min(strike / startup, 1)` for a non-M1 move (lines
  1165-1168), so a strike earlier than frame 6 would slow the whole clip by strike/0.1 (frame 5: 0.83), and a strike
  later than 6 would play at full speed but put the stroke after the set-off, where it no longer drives anything. Keep 6.
- **No `hold` marker** (a clip with `free` and `hold` starts at `hold`, skipping the load; measured), no `free` on `DrgT`,
  `DrgTRun` or `DrgTWall`; `free` on `DrgTLand` (14), `DrgTLandFall` (14), `DrgTLandCoast` (14) and `DrgTStop` (12),
  each placed where the body is a running shape so a hand-over to the Sprint (when a key brings the speed over 18, or
  rule 3c sees it rising past 6 in the settle) shows the motion being handed over.
- **`whole = true` on all seven Wingbeat clips** (`DrgT`, `DrgTRun`, `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop`, `DrgTWall`),
  so the exporter makes no legless `Run` copy of any of them (`DrgTRun` is the authored twin; a `DrgTLandRun` or
  `DrgTLandCoastRun` must never exist).
- **The move's numbers.** Nothing in this plan changes `CombatConfig.Specials.Wingbeat` (cooldown, startup, the shape,
  the rise, the gust). The clip fits the shape, frame for frame. The 8-frame load (4.11) stays in Blender unless you
  change the startup.
- **The stroke and the gust together.** The stroke (frames 4-16) covers the gust's window (frames 7-19), and the T at
  frames 6-7 sits where the crescent "wing" effects appear.
- **The arc.** The top V on 31-34 and the top on 27 come from the shape's `Rise` 4 and `GravityShare` 0.33; if those are
  ever tuned in play, the beats move with them (the spec in section 9 says which).
- **The pose for future feathers.** The arms beat from high and wide, so feathers along each arm (or wings at the
  shoulder blades) would beat in step; the roll is keyed for them now (flat on the stroke, edge-on on the rise, cupped in
  the flare, up in the fall).
- **The Sprint, the Shift dash and every other clip are untouched.** `OWN_LEGS` keeps `BrzUp` exactly as it is; the
  Wingbeat's names are added beside it, never in place of it. The Sprint pin at `free` acts only for a clip carrying
  `sprintAt`; `ownUntil` acts only for a clip carrying it; the plant hold acts only for a clip with exported plant
  windows (`BrzUp` has none today, so nothing it does changes).

---

## 9. What it needs from the project (re-checked against the repository at head `a19bf93` on 2026-12-11)

Each item says whether it exists, what changes, and whether it needs Studio. None of it is made by this plan.

1. **The Blender method's tooling** (`method_blender_r6.md` section 15). **What exists:** `animations/hand/q_rig.py`,
   `q_rig_proofs.py` and `q_edit.py`, written on 2026-12-11 by the session building the Moonburst fifth version and
   committed with it (`f432795`; `q_rig.py`'s header: built "first for the Moonburst fifth version"). v3 said none
   existed; they appeared minutes before it was saved. They are that session's files: the Wingbeat uses them as they
   are and asks that session for any change. **What is still missing:** `lune/q_track.luau`, `q_import.py`,
   `q_bake.py`, `q_checks.py`, `q_film.py`. Whichever session needs them first (the Jet Dash rebuild is planned to)
   writes them; the Wingbeat reuses them and waits for them rather than writing its own copies. No Studio.
   - **The rig for the Dragon (exact arguments).** `q_rig.build(name, collection=None, knee_up=0.8, knee_forward=1.3,
     arm_slide=(-1.0, 1.0), arm_side=0.95, arm_in=0.9)` today. Its shoulder box lets an arm's pivot slide forward and
     back by `arm_side`, up and down by `arm_slide`, and sideways only from `-arm_in` (inward) to +0.05 (its docstring:
     "never outward"). The Dragon needs: `arm_side=1.4` (the stance's left arm sits 1.08 forward of its rest place and
     the guard's keys reach about 1.3; the default 0.95 cannot hold the stance), `arm_in=0.9` (the stance's left arm sits
     0.56 inward), `arm_slide=(-1.0, 1.0)` (the V has no lift; the flare's and the top V's small lifts, at most 0.1, map
     onto this vertical axis), `knee_forward=1.3`, and `knee_up=0.8` left at the default but used only if you answer yes
     to question 8 (otherwise `q_checks` holds every leg top at the stance's own 0.07). **And one change to the rig:** an
     outward allowance, a new argument `arm_out` (default 0.05, so every other user is unchanged), set to **0.5** for the
     Dragon, because the V and the flare slide each shoulder up to 0.4 outward (section 4.1). Since `q_rig.py` is the
     Moonburst session's file, this argument is asked of that session, with its
     proof added to `q_rig_proofs.py` (an arm at +57 with the pivot 0.4 out clears the head).
   - **Wingbeat-specific in `q_track.luau`**: the arc's height every frame (`QShape.rise`), and these travel variants,
     each imported as its own locked action: `GAME_Travel_Floor` (from a standstill: the flip at 46 with the root 0.78
     above standing, the cut to a fifth, the full-gravity fall to the contact at 50.26, the root heights of section 5.1;
     then along the travel at 25 with no key), its speed variants after the flip `GAME_Travel_Floor_Held` (+45 a second
     to 50), `GAME_Travel_Floor_Coast` (-40 a second to rest at 37.5 frames after the flip), `GAME_Travel_Floor_Brake`
     (-110 a second, rest at 13.6) and `GAME_Travel_Floor_Turn` (Held, with the heading turning toward a key 90 degrees
     off at 12 degrees a frame from the flip), and **every one of them rebuilt from the measured flip height, contact
     frame and catch after the Studio visit of step 0b**; `GAME_Travel_KeyHeld_W`, `_A` and `_S` (a standing press with
     the key held: the root speeding up at 45 a second from rest and the heading snapping to the key, the facing
     following at Responsiveness 60, frames 0-6, then the flight; built only if question 12 is answered no, and if yes,
     `GAME_Travel_KeyHeld_Rooted`, the root held still until frame 6); `GAME_Travel_Air` (the flight ending at 47, then the full-gravity fall from
     -4.3 for at least 80 frames), `GAME_Travel_Air51` (the time-cap end), `GAME_Travel_High30` and `GAME_Travel_High38`
     (touchdowns on raised ground), `GAME_Travel_Wall10` (the distance cut to 10 studs: the stop at about frame 11, the
     fall at the wall, the floor about 8 frames later) and `GAME_Travel_Wall15` (cut to 15, the stop at about 13),
     `GAME_Travel_Run` (the root already moving at 50 studs a second through frames 0-6, the `RunSpeed`, then the same
     shape), `GAME_Travel_Air_Land18` and `GAME_Travel_Air_Land40` (the air end at 47, the fall, and a floor met at 18
     and at 40 frames of fall, with and without a key held: the cases `DrgTLandFall` is keyed and skate-checked on),
     `GAME_Travel_Settle_Jump` (a floor Wingbeat with no key, then a jump at game frame 70, `DrgTLandCoast` frame 20:
     the root rising at 50 studs a second under the jump's gravity) and `GAME_Travel_Settle_Key` (the same, then W
     pressed at game frame 70: the speed rising at 45 a second per second from about 12), `GAME_Travel_Back` and `GAME_Travel_Side` (the root yawing 180 and 90 degrees after the set-off at the
     turn rate of an `AlignOrientation` with Responsiveness 60 and no limits, `MovementController` lines 297-303),
     `GAME_Travel_Stop` (a touchdown at 12 coasting at 40 a second per second: 0 at 18 frames after the contact, frame
     22 of `DrgTStop`) with its checks `GAME_Travel_Stop_0`, `_6` and `_18` (the plant hold's range), and a steering
     yaw action (45 degrees a second).
   - **Markers in the file**: timeline markers `go` (6), `top` (27), `hang_end` (34), `flip` (46: where the rule's
     touchdown formula fires on a floor Wingbeat, `T` = 4.26 frames, and the frame the landing piece starts; v4 put a
     `predict` marker on 42, where nothing fires), `contact` (50.3, between frames, kept as 50 with the fraction in its
     name), `air_end` (47); the clips' pose markers: on `DrgT` and `DrgTRun` `strike` (6), `land` (27), `loop_start`
     (56), `loop_end` (96), `stopBefore` (40); on `DrgTWall` `strike` (0), `land` (6), `loop_start` (24), `loop_end`
     (64); on `DrgTLand` `strike` (0), `contact` (4), `branch` (8), `ownUntil` (10), `free` (14), `sprintAt`, and its
     plant windows (L 4-7, R 10-13); on `DrgTLandFall` the same as `DrgTLand` (written by the exporter from
     `DrgTLand`'s, since its frames from 4 on are `DrgTLand`'s); on `DrgTLandCoast` `strike` (0), `contact` (4), `free` (14), `ownUntil` (40) and
     plant windows (L 4-7, R 10-13, L 18-23, R 28-end); on `DrgTStop` `strike` (0), `contact` (4), `free` (12),
     `ownUntil` (27) and plant windows (L 4-7 and 9-end, R 5-end).
2. **The exporter `animations/hand/blender_moves.py`** (exists; its exact edits): (a) line 40,
   `clip = next(c for c in clip if c["id"] == "new")`, becomes a lookup by the clip's name (`c["id"] == name`), because a
   bake whose id is `DrgT` would make today's `next(...)` raise `StopIteration`; (b) the `MOVES` dict (lines 17-20, only
   `InfT` today) gains `DrgT`, `DrgTRun`, `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall`, each naming its bake,
   with every marker above read from the bake's markers file rather than typed into the dict; (c) the writer gains the
   new fields (`land`, `loop_start`, `loop_end`, `stop = "DrgTWall"`, `stopBefore`, `branch`, `coast =
   "DrgTLandCoast"`, `ownUntil`, `sprintAt`, `sprintStride`, and `plants`, a list of `{leg, from, to}` windows read from
   the method's `land`/`lift` keys), `strike = 0` written as `0 / 60`; (d) `whole = true` (line 47, always written)
   **stays on all seven**, because a clip that is not `whole` gets a
   legless `<name>Run` copy from `lune/export_hand_rbxm.luau` (lines 144-148) and `PlaySwing`'s `{clip}Run` switch
   (lines 1068-1072) would then pick that copy at speed instead of the keyed `DrgTRun`, and a `DrgTLandRun` must never
   exist. (e) `DrgTLandCoast`'s frames 0-8 are written from `DrgTLand`'s action (the file keeps one action for those
   frames and the coast action continues it), so the two can never drift; the exporter asserts the 0-8 keys match.
   (f) In the same way `DrgTLandFall`'s legs, hips, chest and head from frame 4 and every channel from frame 8 are
   written from `DrgTLand`'s action, and `DrgTStop`'s arms on frames 0-8 from `DrgTLandFall`'s; the exporter asserts
   all three (keys within 0.01 degrees and 0.001 studs), so the three landings can never drift apart where they are
   meant to be one pose. No Studio.
3. **`lune/export_hand_rbxm.luau` and `src/shared/ClipBuild.luau`** (exist): they put a KitMoves clip into `Clips` only if
   `AnimClipsKitStyles` has a stub of the same name (export lines 144-148, ClipBuild lines 98-110), so the four new
   clips would be skipped. The Jet Dash plan proposes (its section 7, change 9) that both also take Blender clips that
   have no stub, with a spec that every `BlenderMoves` clip lands in `Clips`; the Wingbeat uses that, now for six new
   clips (`DrgTRun`, `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop`, `DrgTWall`). (The other way, a
   stub each in `design/kits/pose_kit_styles.luau`, touches nothing shared.) No Studio.
4. **The rule in `Core/QClip`, and `AnimController`** (new; no design in it). Shared with the Jet Dash's proposals
   (`stop`, `sprintAt`, `sprintStride`, `swapToStop`, `STOP_FADE`), extended as follows:
   - **`QClip`:** the `Clip` type gains `land`, `loopStart`, `loopEnd`, `stopBefore`, `branch`, `coast`, `ownUntil`
     and `plants` (beside the Jet Dash's `stop`, `sprintAt`, `sprintStride`); a pure `QClip.wing(clip, at, s)` taking
     the clip's time and a state table and returning one of `"stop"`, `"leave"` (rule 1b, with `"jump"`, `"edge"` or
     `"block"` and its fade), `"land"` (with the landing clip's name by flat speed and source, and the synced playback
     speed), `"wall"`, `"branch"` (with `"on"`, `"coast"` or `"release"`), `"settle_free"` (rule 3c), `"wrap"` (with
     the new time), `"restart"`, `"play"`, in the order of section 6.2; and a pure
     `QClip.latch(s, at, flatSpeed, downSpeed, grounded)` that updates the per-fighter memory each update (`flown`,
     `slowFor` inside 8-30 only, `airSeen`, `touched`, `cut` against the last update's downward speed, and, for a
     landing piece, `stood`, `airFor` and `risingFor`), plus `QClip.over(s, at)` and `QClip.running(s, at)`, the two
     definitions of section 6.2, so the touchdown formula and rule 2 read the same answer. The state table, every
     field named:

     | Field | What it is | Who fills it |
     |---|---|---|
     | `knocked` | the update's own `knocked` (lines 862-866) | `AnimController` |
     | `grounded` | Humanoid state not Freefall, FallingDown or Ragdoll (lines 828-831) | `AnimController` |
     | `toContact` | `T` of section 5.1 in frames, or nil (no ray hit, or moving up) | `AnimController`, from the ray and `QClip.toContact` (pure: `d`, `v`, `s`, running) |
     | `flatSpeed`, `downSpeed`, `upSpeed` | from the root's velocity | `AnimController` |
     | `blocking` | the block layer's value (local `MoveController.State.blocking`, else `HT_Blocking`), moved above the call | `AnimController` |
     | `source`, `sourceAt` | the swing the touchdown comes from and its clip time (picks `DrgTLand` or `DrgTLandFall`) | `AnimController` |
     | `flown` | the latch: flat speed seen over 60 at or after clip frame 6 since the press | `QClip.latch` |
     | `slowFor` | updates in a row at 30 or less, counted only at clip frames 8-30 and only once `flown` is set | `QClip.latch` |
     | `airSeen` | `grounded` seen false after `flown` | `QClip.latch` |
     | `touched` | `grounded` seen true after `airSeen` | `QClip.latch` |
     | `cut`, `lastDown` | the downward speed dropped by more than 3 in one update while over 8 down; the last update's downward speed | `QClip.latch` |
     | `stood` | `grounded` seen true since the current landing piece started | `QClip.latch` |
     | `airFor` | updates in a row with `grounded` false during a landing piece (rule 1b needs 2) | `QClip.latch` |
     | `risingFor`, `riseSum` | updates in a row of rising flat speed during a settle past `free`, and the rise over them (rule 3c needs 3 and 2) | `QClip.latch` |
     | `ended`, `endReason` | `QRunEnded` seen locally (`"short"`, `"blocked"`, `"landed"`, ...) | `QRunEnded` |
     | `local` | the fighter is this client's player | `AnimController` |
     | `playing` | the track is still playing | `AnimController` |

     The flight's values sit on the fighter record beside `swingName`, cleared by `PlaySwing` when `DrgT` or `DrgTRun`
     starts and carried into `DrgTWall`; `stood`, `airFor`, `risingFor` and `riseSum` are cleared whenever a landing
     piece becomes the swing. `FLOOR_REACH` (0.78 until measured), the latch's 60 and 30, the wall window 8-30, the cut's
     3 and 8, the backstop frame 66, the flare window 44-49, rule 1b's 12 and 2, rule 3c's 6, 3 and 2, `LEAVE_FADE =
     3/60` and `BLOCK_FADE = 0.08` are named numbers in `QClip`, beside `FlightExtra`. `onRunEnd` is unchanged for every
     other clip.
   - **`AnimController`:** the call, placed immediately before the block that begins "A swing that has run its course"
     (line 844 today); the downward ray (at most 12 studs from the root, characters excluded, only while the vertical
     speed is downward and only for a fighter whose swing has a `land` marker or is a landing piece before its frame 5:
     one ray a frame per such fighter, every third frame for far fighters); the crossfade helper beside `swapToStop`
     (stop the old clip over the fade with its speed at 0, play the new one at the synced speed, set
     `fighter.swingName` to it), with `LAND_FADE = 4/60`, `WALL_FADE = 3/60` and `BRANCH_FADE = 1/60` as named numbers
     beside `FREE_FADE` (line 227); the playback-speed sync and the contact nudge (section 5.1); `fighter.qEnded` set by
     `QRunEnded`; **`QRunEnded`'s early return** (line 1398 today, `if not track or not track.IsPlaying or
     Clips[name].free == nil then`) loses `or Clips[name].free == nil`, so a "stunned" or "knocked" end reaches
     `QClip.onRunEnd`'s stop branch for a clip with no `free` (it already answers "keep" for such a clip otherwise);
     **`FREE_AFTER`** (lines 173-196, filled today for `prefix.."T"` and the hits) also filled for `DrgTLand`,
     `DrgTLandFall`, `DrgTLandCoast` and `DrgTStop` from their `free`; **`CLIP_ARMS`** (line 83) gains every new name like
     `prefix.."T"`.
   - **The ending clips carry `strike = 0`**, so `PlaySwing` stops them when another swing is pressed and `swingName`
     moves on (section 6.7).
   - **The spec, in `tests/QClip.spec.luau`**, each case a named function:
     - a clip with no `land` is untouched by `wing` (every other swing keeps today's behaviour);
     - knocked stops, at any time, with and without `free`; "a knocked run on a clip with no `free` stops" through
       `onRunEnd`;
     - **the latch:** "a standing press plays on": `grounded` true, flat speed 0, frames 0 to 6, `flown` false, no
       `ended`: `"play"` on every frame (the case v4 would have landed on frame 0); "a press at 25 plays on": flat speed
       25, `grounded` true, frames 0-6: `"play"`; "a remote clip at frame 8 with speed 0 does not swap": not local,
       frame 8, flat speed 0, `flown` false: `"play"`, not `"wall"`; "the latch sets over 60 only from frame 6": 70 at
       frame 5 leaves `flown` false, 70 at frame 6 sets it; "one slow update does not end it": `flown`, `slowFor` 1 at
       frame 12: `"play"`; "two do": `slowFor` 2 at frame 12, not local: `"wall"`; "a remote wall after 30 plays on":
       `slowFor` 2 at frame 31: `"play"`; "a flight never seen": not local, frame 24, `flown` false, `grounded`: `"wall"`;
       at frame 23: `"play"`; locally `ended` `"short"` at frame 7: `"wall"`;
     - **the wall window (new in v6):** "the flight's own slowing never counts": `flown`, flat speeds 29, 28, 27 at
       frames 38, 39, 40: `slowFor` stays 0 and the result is `"play"`; "slow updates at 30 do not count, at 29.9 they
       do" (frame 30 is the window's last); "slowFor resets outside the window": `slowFor` 1 at frame 30, then frame 31
       slow: 0;
     - **the remote floor landing (new in v6):** "a remote floor Wingbeat keeps the flight's pull until the flip": not
       local, `flown`, `airSeen`, frames 38 to 46 one update a frame, flat speed falling from about 29.5 to about 25, the
       downward speed rising about 1.1 a frame (11.8 at 38 to 19.3 at 45, never cut), the heights and speeds from the
       table of section 5.1: on every frame
       up to 45 `QClip.running` is true and `toContact` uses 64.75 and k 0.2 (at 45: 5.28, `"play"`); on 46, `grounded`
       true (so `touched`): `toContact` 4.25, `"land"`, `DrgTLand`, playback speed 0.94 (within 0.01); the same with a
       far fighter's updates every third frame (38, 41, 44, 47): lands on 47, `grounded` already true, with the 1-frame
       fade; "a cut seen in the air ends it": not local, frames 47 and 48, `grounded` false, downward speed 21.5 then
       4.3: `cut` set on 48, `QClip.over` true, `toContact` with 196.2 and k 1; "a far fighter's cut reads": 19.3 then
       10.6 three frames later: `cut`; "a growing fall does not": 18, 19.1, 20.2: no `cut`; "the backstop": no `touched`,
       no `cut`, frame 66: `over`;
     - **the touchdown:** `toContact` 4.26 at frame 46 with `ended` `"landed"`: `"land"`, `DrgTLand`, speed 0.94;
       `toContact` 5.3 at 45: `"play"`; a touchdown before `land` with the flight running plays on; a touchdown before
       `land` after the flight has ended (the short flight) lands; `grounded` with no piece started lands with the
       1-frame fade at frame `4 - 60 T`; `QClip.toContact` against the table of section 5.1 (0.78 up, falling 20.4 with
       the flight running: 4.26 frames; after a fall at 40 down from 3 up: about 4.5);
     - **the reach by source (new in v6):** flat speed 25 from `DrgT` at 44, 46 and 48.9: `DrgTLand`; at 43.9, 49, 31,
       70 and from `DrgTWall` 30: `DrgTLandFall`; the same from `DrgTRun`; flat speed 17.9 from any of them: `DrgTStop`;
     - **leaving the floor and blocking (rule 1b, new in v6):** "a jump during `DrgTLandCoast` stops it": `stood`,
       frame 20, `upSpeed` 50: `"leave"` `"jump"` with `LEAVE_FADE`; "walking off an edge stops it": `stood`, `grounded`
       false on 2 updates: `"leave"` `"edge"`; "one airborne update does not": 1 update: `"play"`; "the reach is not cut":
       `DrgTLand` frame 2, `grounded` false, `stood` false: `"play"`; "blocking during `DrgTStop` stops it": `stood`,
       frame 18, `blocking` true: `"leave"` `"block"` with `BLOCK_FADE`; the same for `DrgTLand` and `DrgTLandFall`;
     - **a settle overtaken by a key (rule 3c, new in v6):** `DrgTLandCoast` frame 20, flat speed 13.0, 13.75, 14.5,
       15.25 on four updates: `"settle_free"` on the fourth; the same rise at frame 12 (before `free`): `"play"`; a rise
       from 4 to 5.5 (under 6): `"play"`; a falling speed: `"play"`; `DrgTStop` frame 13, 6.2 rising by 0.75 three
       times: `"settle_free"`;
     - "short" or "blocked" before `stopBefore` swaps to the wall clip, after it plays on;
     - **the split:** at `DrgTLand` frame 8, flat speed 31: `"on"`; 25: `"on"`; 24.9: `"coast"`; 14: `"coast"`; 13.9:
       `"release"`; never before frame 8 and only once; the same five for `DrgTLandFall`;
     - airborne past `loop_end` wraps to exactly `loop_start` plus the overshoot; a stopped track while airborne restarts
       at `loop_start`;
     - "a swing pressed during `DrgTLand` stops it" (a `PlaySwing` fact, asserted from `Clips.DrgTLand.strike ~= nil`),
       the same for `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall`.
     The four project checks pass, with the test count recorded first and not going down. No Studio.
4b. **The plant hold, in `src/client/LiveLegs.luau`** (new in v5; extends a hold that exists). Today `LiveLegs` keeps a
   planting kick's standing foot in the world (lines 144-205, `PLANT_LIFT` 0.15) and its walker keeps planted feet in
   the world. The change: for a swing whose clip carries `plants` windows, each listed foot is held, while the window is
   open **and `grounded` is true**, on the world spot where its touching edge first met the floor in that window; the
   leg is re-aimed from its top to that spot, the foot keeping its keyed pitch and allowed to turn with its leg about
   the centre of its touching edge (a pivot on the ball of the foot). The hold lets go over 2 frames if keeping the spot
   would slide the leg's top past the rig's limits (knee slide 1.3, hip slide 0.4) or put the foot in front of its knee,
   and it is never applied in the air. It runs after ownership and `bend`, so it applies to owned and game-shown legs
   alike. A spec in `tests/` (pure part in `Core/Legs`): a held foot does not move for a root moving at 0.5 studs a
   frame for 4 frames; it lets go when the slide would pass 1.3; nothing is held when `grounded` is false; a clip
   without `plants` is untouched. Shared value: the Jet Dash's run-off and any future planted piece can list windows
   the same way. No Studio for the code; its look is checked in the Studio visit of step 14.
5. **The Sprint in step at `free`** (the Jet Dash's change 6): `DrgTLand` carries `sprintAt` (read from the file when
   frame 14 is posed; about Sprint frame 2-3) and `sprintStride` 0.84 (the Sprint's own `ramp x pace` at 40 studs a
   second, the middle of the Held curve's fade; v4's 0.525 was for a steady 25), so the code sets the Sprint's time and
   pins its stride for the 12-frame fade. If the Jet Dash's change is not in when the Wingbeat is built, it is part of
   this item. No Studio.
6. **A shape spec for the clips** (new, in `tests/`): it computes from `QShape` the frames this plan names (set-off 6,
   top 27, the flip 46 with the root 0.78 up, the contact at 50.26, the formula firing on 46, air end 47-51, the pace
   under 30 only after frame 36.5, so the remote wall window's end at 30 keeps its margin) and
   checks the markers: `DrgT` strike within 1 of 6, `land` within 1 of the top, `stopBefore` between the hang's end and
   the flip (46), `loop_start` after the air end, the loop at least 24 frames, the clip at least `loop_end` +
   20 frames; `DrgTRun`'s markers equal to `DrgT`'s; `DrgTWall`'s loop at least 24 and its length at least `loop_end` +
   20; `DrgTLand`'s `contact` 4, `branch` 8 with no plant window open on it, `ownUntil` before `free`, `free` before 15;
   `DrgTLandCoast`'s keys 0-8 equal to `DrgTLand`'s; `DrgTLandFall`'s markers equal to `DrgTLand`'s and its keys equal
   to `DrgTLand`'s from 8 (all) and from 4 (all but the arms); `DrgTStop`'s arm keys 0-8 equal to `DrgTLandFall`'s;
   `DrgTLandCoast` and `DrgTStop` ending on the stance as the game shows it, and `ownUntil` at least 9 frames before
   their ends; and from `QShape`, that the flight's pace stays over 30 through frame 30 (the wall window's end) and that
   the flight's downward speed only grows before its end (the `cut` test's premise). If the shape is ever
   tuned, this spec says which beats are now off. The existing InfT pattern (`free` between travelEnd - 1 and + 8) must
   not be applied to `DrgT`. No Studio.
7. **`OWN_LEGS` and `ownUntil`** (section 6.8; needs your word, question 7): `DrgT`, `DrgTRun`, `DrgTLand`,
   `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall` added to line 73 of `AnimController.luau`, with the comment naming this
   plan and your answer; and at the `LiveLegs.update` call (lines 1859-1866) the owned flag becomes `playing and
   OWN_LEGS[name] == true and (Clips[name].ownUntil == nil or swing.TimePosition < Clips[name].ownUntil)`, so a clip
   can hand its legs back before it ends (`BrzUp` carries no `ownUntil`, so it is unchanged). Two lines; the four
   project checks after them. No Studio.
8. **A Dragon version of the leg-room tool.** `study/masterclass/tools/leg_room.py` exists but imports the Bruiser's
   stance (`bruiser_up`), and it measures from the sole's centre, raised by a `heel` value. The Wingbeat needs the same
   search on `DrgStance` frame 0 (its soles, its leg tops, its 16-degree turn): a small sibling, `leg_room_drg.py`, or a
   `--stance` argument, run with each leg on its touching edge (the sole's centre raised by `0.5 sin(tilt)`, the
   touching edge held on its spot). Run on the load (frames 2, 4, 5, 6), the landing pieces' contact and last planted
   frames (`DrgTLand` and `DrgTLandFall` 4-7 with the root's 0.42 studs a frame, `DrgTStop` 4-8), it prints the knee slides and socket
   errors sections 4.1 and 5.2 computed, now at the Held curve's 0.47-0.58 studs a frame for `DrgTLand`, the Coast
   curve's 0.37-0.15 for `DrgTLandCoast`, and 0.2 for `DrgTStop`; and it starts from the `out` legs (the stance as the
   game shows it), not the raw stance's soles. No Studio.
9. **`DrgT` out of `gold/anim/dragon_moves.py`** (line 69), or `to_game.py` writes it back into
   `KitMoves/DragonMoves.luau` and the duplicate check in `tests/QClip.spec.luau` fails. **Blocked:** `gold/anim/to_game.py`
   has another session's uncommitted edits (`git status` today: ` M gold/anim/to_game.py`); regenerating must wait for
   that session or be coordinated with it. No Studio.
10. **Uploads**: `DrgT`, `DrgTRun`, `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop` and `DrgTWall` uploaded (your standing permission covers
    finished animations in Haymaker), their ids in `AnimAssetIds` (`DrgT` at line 75 replaced, the other six new;
    without an entry a live server never loads a clip). They load and unload with the Dragon kit like its other clips
    (the 256-per-character limit is handled by the kit unloading, commit 982923b). No Studio for the upload itself.
11. **Shared with the Jet Dash, and needed here too:** its `SpecialController.runT` change that reports a run cut short
    at the cast as `"short"` (its section 7, change 2), which is how the local screen knows a wall shortened the flight.
    Without it, the local screen uses the same latched flat-speed test as other screens (section 6.2 rule 3), which
    works but starts the wall piece a frame or two later; a flight that never starts (`runT`'s `distance < 1` return,
    line 502) also reports `"short"` there, so the local screen does not wait until frame 24. **And, only if you answer
    yes to question 12:** in `runT`, right after `anim:PlaySwing` (line 496), when the root's flat speed is under
    `RunVariantSpeed` (18), `movement:HeavyKickStarted(cfg.Startup)`, the call `planted` makes (line 402). One line.
    No Studio.
12. **Not needed, and not done here:** no `CombatConfig` change; no other `SpecialController` change (beyond item 11);
    no `Core/Momentum` change (the speeds after the touchdown are the game's and the clips are keyed to them); no
    effects. The
    effects bug that stops the Wingbeat's downdraft ring and `dragon_wing` sound (`KitFx.luau` line 1238 reads
    `cfg.Depth`, which the Wingbeat no longer has) is outside this plan; the films will show the crescents and feathers
    at frame 6 but no ring, and it is listed for the effects plan.
13. **Studio, two short visits.** The first (section 11 step 0b), **before any landing frame is keyed**, on today's
    game with the old `DrgT`: the flip height (`FLOOR_REACH`), the contact frame and any dip in the Humanoid's catch, the
    speed curves after the touchdown with no key, W held and S held, the facing with A and S held at a standing press,
    and whether the Guard arms cover the Sprint's arms while running. About 15 minutes; its numbers rebuild the
    `GAME_Travel_Floor` family and are written into the journal and section 5.1. The second (step 14): the real-speed
    films and the checks only the running game can give.

---

## 10. Which parts come from which reference, and which are invention

| Part | From | Kind |
|---|---|---|
| A forward coil, not a back arch | the eagle; Meteor Crash Start; redcube; the Winged Assassin's dip; your "compressed before the leap" | research, owner |
| The coil as a fall forward over the balls of the feet | the sprinter's and swimmer's starts you named; the edge arithmetic of a rigid leg | owner, mine |
| Arms loading up into a V while the body drops under them | the eagle; Meteor Crash Start (proof on an R6) | research |
| The chest squaring for a symmetric beat | vault Guide 4 (a jump's arms are symmetric) | vault |
| The shoulders sliding out at the V, no lift | the arm-against-head geometry; memory "R6 aesthetics over anatomy"; the pros' shoulder slide (bodystats 1.1-1.9) | mine, research |
| The stroke starting before the feet leave | the eagle (about 23% into the downstroke) | research |
| Fast down, slow up | Marco (snap 4 : hold 8 : rise 16), GPO Tori (11 : 15), the vault's 42% downstroke | research (Marco and GPO await your approval, question 10), vault |
| The cupped bottom, then swept back | the swan; GPO | research |
| Pitch, sweep and speed changing together | GPO's fly-off (about 6 frames) | research |
| The chest pushed past, then settling past and back | the vault's dash note, scaled down on purpose (section 3.1); redcube's coil-then-release timing | vault, research, mine for the scale |
| The stroke's 10-frame tail; arms still moving after the peak | Pro Motion Measured | vault |
| Arms always outside the outline | the behind-camera flight system; Deepwoken's T; Marco's A and V; FlameFlight as the anti-reference | research |
| The top V, a second beat loaded and never given | plan v1 (agreed 2026-12-07); Marco's V glide | owner, research |
| The fold before the dive | the vault's flyers folding to dive; the bald eagle's raise-and-sweep before it pitches up | vault, research |
| The flare: pitch up, arms up and forward cupped, legs forward, contact with the wings high | the bird-landing study of 2026-12-11 (`h8GgH1plf2E`, `j4ZTYjGIsDo`, `rUkytRPIJNs`) | research |
| The body bobbing against the arms | vault "Flyers"; the flap model's body bob | vault |
| The body pitching with the path | vault flyers; the eagle | vault, research |
| Two-footed push, then one foot higher | the birds, the Winged Assassin, Deepwoken; your fall stills | research, owner |
| Knee in front, foot behind, in the air too | your jump-and-fall stills; memory | owner |
| The fall pose, hands turned up | your jump-and-fall stills | owner |
| The fall loop: arms trading, the opposite leg answering | vault Guide 4; the gait's diagonal pairing | vault, mine |
| Legs below the torso before the touchdown; the fall leading into the sink | your landing note | owner |
| The landing pieces starting before contact | the J5 lesson on fades; the skate arithmetic of a fade over a pinned foot | mine |
| The forefoot contact and the shallow drop it allows | the edge arithmetic | mine |
| The landing's compression and recovery lengths | vault "Jump and landing"; Cube Spike's clean pass | vault, session review |
| The arms slamming into an A on landing | the game's `Land` arms thrown down and back; echoing the stroke | measured, mine |
| The guard carried on the run-off | plan v1's guard ending (agreed), kept on the run (question 9) | owner, mine |
| The two-footed stop | the owl and the beach eagle landings; plan v1's guard settle | research, owner |
| The wall reaction | a bird braking short (the flare compressed); the Jet Dash's planned wall stop as the pattern | research, project plan |
| The unplanted run load | the long jump's last-stride gather and the hurdle step; your "Jump CROUCH" tucked knees | research, owner |
| The acting sentence, every angle and frame count | mine, from all the above | mine |

**What I did not take, and why.** The redcube's arm path (it leads upward like a human jump, the opposite of a wing);
"sky thing"'s asymmetric windmill (a flourish for a skill, not a wing); the Winged Assassin's order (its first
downstroke comes at the apex to hold a hover after a dip: a hover move's rhythm, where ours is a beat that launches a long
glide; so its timing is set aside while its dip informs the coil); the real swan's timing (a long press and a quick flick:
the game and anime timing reads better at real speed); the swimmer's push past the hips (it hides from behind);
FlameFlight's straight-back arms (they read as nothing); v3's arms-down brace (the bird study shows the wings go up).
Nothing from Blox Fruits. No clip was copied: the bank clips were measured for principles only (memory "Learn R6
principles, not copy clips"); the birds were read for understanding, not traced (memory "References are examples to
learn from").

**Who found which reference.** Yours: the Winged Assassin (`uD8VGwMVEv8`) and your library rows ("Jump CROUCH", "Jump
and FALL in the air", "Dash pose"). Found by me, never approved by you: Marco (`G2lcjX-r0zM`, the timing backbone: snap,
low A, slow rise, V), GPO's Tori (`P9ktNEsr7b8`, the fly-off's pitch-sweep-speed and a reference-camera background;
memory files GPO under combat flow, so it is used for flow and camera only, not for the look), the bald eagle take-off
(`FA7tylomWQg`, the stroke before the feet leave), the mute swan (`7mjTcRQUfqg`, the cupped bottom), the behind-camera
flight system (`i-1Dhyp9yLM`, arms outside the outline), Deepwoken's Starkindred (`wlt0pNtJ8IA`, the T and the
two-footed launch), and the three bird landings (the flare). Memory "Find references myself" says to find them myself
and still ask about approvals; the Repeat Mistakes Checklist's "Every piece" line fails anything "found by Claude and
never approved". So question 10 asks you to approve them, and until you do, the reviewer is told in words that they are
pending (section 12).

---

## 11. The build, step by step (Studio and no Studio marked)

Order inside the four Q moves stays as agreed: the Jet Dash is the example; this move is keyed after you have seen it,
without stopping between pieces, with one report at the end. Each step names the vault notes to pull at that step (your
rule: the vault at every build step). Nothing in this list waits on a film to discover something already known: the
open questions (section 15) are answered before step 5.

1. **No Studio. Before anything:** re-read this plan, the reference sheets for each beat (the study's section 14 lists
   them; `plans_v2\wingbeat\` holds them) and the bird-landing sheets (`plans_v2\birds\`), the J5 review, and the Repeat
   Mistakes Checklist's "Every piece" and "Animation" lines (vault). Grep `56 Field Notes` for any new Session Review
   about a jump, a glide or a Q move.
0b. **Studio, a short measuring visit, made before any landing frame is keyed (blocking for steps 9-10).** On today's
   game with today's `DrgT` (the motion does not matter, only the body's path), opened through `studio.ps1 open` (`wait`
   if full), the build stamp compared with Git first, the Dragon equipped through `AbilityEquip`. A capture script
   prepared beforehand records, every frame from the press to 40 frames after the touchdown, the root's height above its
   standing height, its velocity, the Humanoid state, `FloorMaterial`, and the root's yaw. Takes: one floor Wingbeat with
   no key after the press, one with W held throughout, one with S pressed at the touchdown, one fall off a ledge, one
   standing press with A held and one with S held. It gives: the flip frame and height (`FLOOR_REACH`, 0.78 computed),
   the contact frame (50.26 computed) and any dip under standing height at the catch, the three speed curves after the
   touchdown (coast 40, held 45, brake 110 computed), the facing turn at a standing press with a key, and whether the
   Guard arms cover the Sprint's arms on a run. Save and close at once (`studio.ps1 close`). Its numbers are written
   into section 5.1 and the journal, `GAME_Travel_Floor` and its family are rebuilt from them, and **if the flip height
   or the contact frame differs from the computation by more than 0.1 studs or 1 frame, the landing's frames 0-4 are
   re-planned on paper before they are keyed** (the planted lead leg's tilt at contact is the number that moves). This
   is a second Studio visit on purpose, against the usual "one visit" order: the alternative is keying the landing on a
   computed guess, which is what v4 did. It can be made at any point before step 9 (the flight, steps 3-8, needs none
   of it), so it is taken whenever a window slot is free, and never waited on while there is flight work to do. Vault:
   `56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test Artifacts.md`.
2. **No Studio. The code and the exporter** (section 9, items 2-6, 4b and 8, item 7 once you have answered question 7,
   item 11's rooting line once you have answered question 12): the rule and its spec (the latch and its separate
   values, the wall window, the remote floor landing, the touchdown, the reach by source, the split, rule 1b's jump,
   edge and block, rule 3c's key in the settle), the `QRunEnded` fix, the crossfade helper and the touchdown sync, the plant hold and its spec, `ownUntil`, the
   registrations, the Sprint pin, the exporter's edits, the export fix; the four project checks. Commit on
   `combat-study`.
2b. **No Studio. The legs' room** (section 9 item 8): the Dragon leg-room run with edge contact on the load (frames 2, 4,
   5, 6) from the `out` legs, and the landing pieces' planted frames on each of their curves (Held, Coast, the stop), its
   printout saved beside the file. Where it disagrees with sections 4.1
   and 5.2, its numbers win and the journal says which changed. Vault: `56 Field Notes/R6 Leg Poses - Rotate on the Hip
   and Plant Every Frame.md`.
3. **No Studio. The file.** Wait for (or reuse) the method's tools (section 9 item 1); never key on an unproved rig. Make
   `animations/hand/q/DrgT_v001.blend` with `q_rig.build("DrgT", knee_forward=1.3, knee_up=0.8, arm_slide=(-1.0, 1.0),
   arm_side=1.4, arm_in=0.9, arm_out=0.5)` (the `arm_out` argument from the Moonburst session, section 9 item 1); prove
   the outward slide with `q_rig_proofs.py`; import the Dragon stance onto the controls as the game shows it (arms,
   chest and head from `DrgStance`, legs from the `out` clip of `legs_in_game.py`, or the re-posed stance if it is in
   `STANCE_OWN_LEGS`) as `GAME_Stance_Shown`, beside the raw `GAME_Stance`, and prove `DrgT` frame 0 and the endings'
   last frames match `GAME_Stance_Shown`; import every travel variant (section 9 item 1), the markers, `GAME_Stance`
   (`DrgStance`) and `GAME_Sprint`. Load the reference frames: the GPO fly-off and the behind-camera flight system as
   reference-camera backgrounds (they have a Roblox camera to match), the eagle, Marco, the swan and the bird landings as
   side-by-side sheets. Vault: `08 Animation/06 Pipelines and Tooling/Blender Mastery 1`, `14 3D Modeling/Blender
   Mastery 0` sections 2-3.
4. **No Studio. The journal's first page:** the acting sentence (section 2.1) and, for every beat of every clip, one line
   per part saying what it does (feet, hips, chest, head, each arm, each leg), in my own words from sections 4 and 5.
   If any line says "holds", that beat is not designed yet (memory "Whole body moves as one").
5. **No Studio. Blocking `DrgT`** in constant interpolation, one control at a time, in the order of method 6.2, each edit
   rendered from the game camera, the side and the front next to that beat's reference frame. The key poses of section
   4.9, typed `EXTREME`, `BREAKDOWN` or `KEYFRAME`. Breakdowns with Blender's Breakdowner. Then the blocking sheet: every
   key pose from three views with the reference above each, and the blocking checks: the beats sit on the shape's
   markers; every beat's outline from behind differs from the last by 1.2 studs at a fist in the camera's space (section
   12); the first frame is the stance as the game shows it; the plants and switches are where section 4 puts them (lead toe off on 6, rear on
   7); the arms are up and out by frame 4 and past level by frame 7; the arm-against-head readout clear at the V and the
   flare. Vault: `How a Pro R6 Body Moves`, `R6 Leg Poses - Rotate on the Hip and Plant Every Frame`, `Posing R6 From
   Reference Stills`.
5b. **No Studio. `DrgTRun` and `DrgT_load8`:** the run twin's frames 0-6 blocked on `GAME_Travel_Run` (frames 7 on copied
   from `DrgT`), and the 8-frame load action (section 4.11), each with its blocking sheet.
6. **No Studio. Splining:** keys to Bezier, the curves shaped per beat as section 4 says (the snap on the set-off, the
   throw's one overshoot at 9 and its single ease to the ride at 41 through 17-20, the slow rise, the top V's one slow
   rise to +34, the slow fold, the fast flare, the long settle, the closed loop); the spacing chart of each hand, each
   sole and the head read after each change; the reversal count read on every curve after each change, by the
   definition of section 3.1 ("Seasoning, not shaking": a tracked end's 2-frame velocity turning more than 120 degrees
   after 0.02 studs of travel, a channel's slope changing sign confirmed by 0.3 degrees or 0.005 studs), each turn
   passing only within 2 frames of a named turn of that clip or at least 8 frames after the previous one; the
   beats-against-the-shape plot (the stroke's peak speed within 1 frame of the set-off; the top V within 4 frames after
   the top; the flare's extreme within 1 frame of the flip, 45-47). Vault: `Pro Motion
   Measured`, `Timing Spacing and Frame Charts`.
7. **No Studio. Overlap** (method section 8): the offsets of section 4's "Overlap" lines, slid one part at a time in the
   Dope Sheet and judged on the motion paths (root space and camera space) and the Grease Pencil onion skin.
8. **No Studio. The `LIFE` layer**, small and slow, keyed by hand on these parts only: the fall loop's head, lagging the
   chest's roll by 3 frames (at most 2 degrees, one turn each way per loop, about every 20 frames); the fingers' slow
   spread in the flare and the fall (cosmetic, no reversal faster than 8 frames). **Nothing else.** v4's layer held a
   1.5-degree head nod at 11 and 14, a 1.5-degree tremble on each arm at 32/34/36 and a 0.1-stud drift of the trailing
   feet over 10-30; all three are dropped. Each is a reversal every 2-3 frames on a part the camera sees, which is the
   shiver of the Jet Dash's J5 take, which you called "wobbly and shivery ... too much salt ruins a dish" (taste
   evidence from that piece, applied here by my reading because this move is its sister). The landing's one nod and
   return is part of the main poses (section 5.2), not life. Then the mute test (section 12).
9. **No Studio, after step 0b. The ending pieces**, blocked, splined and overlapped the same way in the same file, each
   as its own action: `DrgTLand` on `GAME_Travel_Floor_Held` from the flip (its frame 0 on 46, its frame 4 on the
   measured contact), the lead toe planted 4-7, the split at 8, the second step and run-off keyed in step with
   `GAME_Sprint_Game` (the Sprint as `bend` shows it) played from `sprintAt` at 0.84, its legs bend-neutral from
   `ownUntil` 10; `DrgTLandCoast` continuing `DrgTLand`'s frames 0-8 on `GAME_Travel_Floor_Coast`, ending on
   `GAME_Stance_Shown`; `DrgTStop` on `GAME_Travel_Stop` (12 to 0 over 18 frames from the contact), ending on
   `GAME_Stance_Shown`; `DrgTWall` on `GAME_Travel_Wall10` and `Wall15` from the stop (its frames 24 on copied from `DrgT`
   56-96); `DrgTLandFall` (section 5.2b) on `GAME_Travel_Air_Land18` from `DrgT` 56, only its arms keyed on frames 0-8
   and its legs, chest and head on 0-3 (frames 4 on of everything else, and frames 8 on of the arms, are `DrgTLand`'s,
   linked, not copied by hand), and `DrgTStop`'s arms 0-8 linked to it. Every plant window is marked with the method's
   `land`/`lift` keys so the exporter reads it. The named turns of section 3.1 for `DrgTWall` and each landing piece
   are written into the journal before the first key, and the reversal count is read against them.
10. **No Studio. The NLA previews** (method 9.4), each rendered and run through the hand-off and world skate checks,
    **with the plant hold simulated** (a small script in the file that applies section 9 item 4b's rule to the baked
    legs on each preview's root path, so the skate check measures what the game will show): floor with each speed after
    the touchdown (`DrgT` into `DrgTLand` on the flip at 46, fade lengths 3, 4 and 6; on `_Held` through `free` into
    `GAME_Sprint_Game` pinned at `sprintAt`; on `_Coast`, swapped to `DrgTLandCoast` at 8, to the stance and the stance
    track after it, the two ownership ramps simulated; on `_Brake`, released at 8 into `GAME_Sprint_Game` braking; on
    `_Turn`); the standing press (`GAME_Travel_KeyHeld_W`, `_A`, `_S`, or `_Rooted`, by question 12; the ownership ramp
    from the raw stance track simulated); raised ground (touchdowns at 30 and 38); air (`DrgT` to 47, the fall, two full
    loops, a touchdown into `DrgTLandFall` after 18 frames of fall and one after 40, with and without a key); a fall
    landing slow (into `DrgTStop` on `_Stop_0`, `_6`, `GAME_Travel_Stop` and `_18`); wall at 10 and at
    15 (`DrgT` into `DrgTWall`, the fall at the wall, the touchdown into `DrgTStop`); from a run (`DrgTRun` on
    `GAME_Travel_Run` at 50); aimed back and sideways (`GAME_Travel_Back`, `GAME_Travel_Side`, filmed from a camera fixed
    where the player's camera was); steering; the 8-frame load beside the 4-frame one. **And every source into every
    landing piece listed at the end of section 5.7** (`DrgTLand` from 44, 46, 48; `DrgTLandFall` from 31, 33, 37, 39,
    41, 43, 49, 52, 54 and the loop at 56, 66, 76, 88; `DrgTStop` from the loop at 56 and 88, from `DrgTWall` 6, 8, 12
    and its loop at 30), each read against its expected numbers there. **And the three cuts of a settle** (section
    6.7): a jump at `DrgTLandCoast` frame 20 on `GAME_Travel_Settle_Jump` (the piece faded out over 3 frames into the
    game's jump: the check is that no braking step shows above about 2.3 studs), a block at `DrgTStop` frame 18 (faded
    over 0.08 s into the high guard) and W pressed at `DrgTLandCoast` frame 20 on `GAME_Travel_Settle_Key` (released
    on the third rising update into `GAME_Sprint_Game` at about 15 studs a second).
11. **No Studio. Curve cleanup** (method section 11), then the bake (`q_bake.py`: one json per clip, the id and name of
    each equal to the clip's name), then **every check in section 12**. A failure is either one tiny change (one value,
    one key, made and listed in the report) or it is left as it is and reported to you: each flaw, how it was found, what
    I think caused it, and whether I would fix it or restart and why. You decide (your rule of 2026-12-07: never restart
    on my own). Meanwhile I carry on with the other agreed pieces.
12. **No Studio. The Blender films at real speed** (`q_film.py`): from the game camera and the side, every preview of
    step 10, the `LIFE` mute pair, and the side-by-sides with the GPO fly-off, Marco's beat and the bird landings; the
    frame sheets around the stroke, the flare and each hand-off. I watch every one at real speed myself and run the quick
    checks (limbs through each other, feet under the floor or sliding, knees, smoothness and roughness, dead tails) before
    you see anything. If question 7 was answered no, every film is made from the `legs_in_game.py ... out` clip, so it
    shows the game's legs, and says so on screen.
13. **No Studio. Export and upload**, if item 9 of section 9 is unblocked: `blender_moves.py`, `export_hand_rbxm`,
    `upload_clips.py`; the ids into `AnimAssetIds`; the four project checks; commit and push `combat-study`.
14. **Studio, the second visit** (the move plan's step 6, shared with the Claw Drag and the Roll), opened only through
    `studio.ps1 open` (`wait` if full), the place's build stamp compared with Git first (memory "Place can be ahead of
    Git"), the Dragon equipped in the saved profile through `AbilityEquip`, not the `HT_Kit` attribute (vault
    `56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test Artifacts.md`, line 608), a passive bot standing
    behind the take-off point. In that one visit:
    - **measure** (only what the code cannot give, and what step 0b could not, because the new clips and code were not
      in yet): the frame the rule fired the landing and the frame the keyed contact met the floor, on one floor
      Wingbeat each with no key, W held and S held, and one fall; the frame the split chose and what it chose; the
      camera's field of view and offset on every frame of a floor and an air Wingbeat; what the Guard arms on the stock
      Fall look like (the fade-in's source); on the landing films, frame by frame, that the legs stay as keyed through
      every crossfade (no dip of `OWN_LEGS`), that each planted sole stays within 0.02 studs a frame while its window is
      open on all three speed curves, that the legs do not move when `ownUntil` hands them back, and that `DrgT` frames
      0-5 show no knee going back; on another client, a remote Wingbeat from a standstill does not swap to the wall
      piece; if question 1's one-upload way was chosen, that its two tracks blend like the NLA preview;
    - **film at real speed from the game camera** (and one side view from a second client or a fixed camera): from a
      standstill with no key and with W, A and S held, from a run, landing with W held, with no key and with S, from the top of a jump, after being launched by a bot, steered with A, aimed backwards with
      S, into a wall 10 studs away and one 15 away, off the arena's edge (the fall loop for more than a second), landing
      slow after a steered fall, and cut short by a bot's punch during the flight, during the fall and during the
      landing; an M1 pressed during the landing; the bot behind for the gust;
    - **save, close the window** (`studio.ps1 close`) as soon as the films are taken.
15. **No Studio. The review:** the in-game films, the Blender films, the sheets, this plan and the references go to the
    `piece-reviewer` agent in the background, one move per run, without my opinion of it, with the "checklist lines this
    plan overrides" paragraph of section 12 given to it in words. I send you the films straight away. When the verdict
    lands I tell you in a few lines what it found and its verdict as a recommendation; a "restart" verdict is not acted
    on by me. If the reviewer fails a piece you have already seen, I say so at once. Only when you say "restart" is the
    piece rebuilt, from this plan and the references (never from the failed file), with one line first on why it failed
    as a whole; when you say "fix", it is fixed in place.

---

## 12. The self-checks, run before anyone sees it

All on the bakes, no Studio, in the order of method section 13. A tool that reports 0 clips is a failure, never a pass.
Each bake's id and name are the clip's name (`DrgT`, `DrgTRun`, `DrgTLand`, `DrgTLandFall`, `DrgTLandCoast`, `DrgTStop`, `DrgTWall`), so every tool finds
it (J5 review, finding 4). This PC has no system Python: every `.py` below runs with Blender's bundled one,
`"C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe"`, written `<py>` here, from the repo root.
Every check runs on all seven clips unless it says otherwise.

**The project's tools.**
- **Knee in front, foot behind:** `<py> gold/anim/knees.py animations/hand/out/DrgT.json DrgT` and the same for each
  clip. Pass: 0 standing frames with the foot more than 0.12 studs ahead of its leg's top, at least 1 clip found.
  `knees.py` only counts legs whose foot is near the floor under an upright body (read in its code), so for `DrgT` it
  checks frames 0-7, for the landing pieces their planted frames and their last frames; **the air frames are checked by
  the readout instead** (below). **The first and last frames are now the stance as the game shows it** (section 8),
  whose lead leg `bend` already sets knee-forward, so they are expected to pass where v4's raw-stance frames would have
  failed (the raw stance's left foot is 0.44 in front of its knee). If the `out` legs themselves still fail `knees.py`
  (possible: `bend` only partly acts on a leg its gates shut, section 6.8), those frames are not re-keyed away from the
  shown stance, because a first or last frame that differs from what the game shows is the pop this revision removes;
  they are listed by number as the stance's own fault (`DrgT` and `DrgTRun` 0 to about 2, inside the press's fade;
  `DrgTLandCoast` from 40 and `DrgTStop` from 27 to their ends, where `ownUntil` has handed the legs back and the game
  shows its own), under the overrides paragraph below, and the stance-legs plan's step C is where they are fixed.
- **What the game's live legs do to it:** `<py> study/masterclass/tools/legs_in_game.py <bake> DrgT` (and each clip),
  which runs the game's own `Legs.bend` through Lune on every frame. With `OWN_LEGS` (question 7 yes) the game does not
  apply it while the clip owns the legs, and the check is run anyway as a record of what the listing protects
  (expected: it acts on frame 7 and from 14 on, section 6.8); **and on the frames where the legs pass between clip and
  game** (`DrgT` 0-5; `DrgTLand` from `ownUntil` 10 to the end; `DrgTLandCoast` from 40; `DrgTStop` from 27) it must
  change no leg by more than 1 degree, because there the keyed legs must already equal what `bend` makes of them. Without it (no): pass = no leg turned more than about 2 degrees on any frame, no planted sole
  moved, and every film made from its `out` clip.
- **Legs keep time with the torso:** `<py> gold/anim/leg_timing.py <bake> DrgT`. Pass: inside the bank's values it
  prints, or each value outside explained by the move (the legs in flight move with the torso, not in steps).
- **No stops, no kinks:** `<py> gold/anim/smooth.py <bake> DrgT`. Pass: 0 near-stops between beats (J5 had 4), no kink.
  The places most at risk: the arms' bottom at frame 16, the chest's slow ride at 17-20 (designed still moving, never
  reversing), the top V's slow rise to 33, and the fold's end at 41 (it must turn into the flare, not stop); each is
  designed as a rounded turn or a slow stretch, and this check proves it.
- **Flow like the pros:** `<py> study/masterclass/tools/flowcheck.py <bake>:DrgT`. Pass: fewer than 3 misses.
- **Body numbers:** `<py> study/masterclass/tools/bodystats.py <bake>`, beside the pros and the study's three good
  take-offs. Expected: the most lean about 52 (the pros' 75% is 51.9, the take-offs 55-57); the torso's sink about 0.15
  in `DrgT` and about 0.18 in `DrgTLand` (0.4-0.45 if question 8 is yes), **below the take-offs' 0.76-0.83 on purpose**
  (rigid legs on their toe edges allow no more from this stance, section 4.1, and the compression is carried by the head
  and shoulders, the arms and the torso's lag); the legs' angle difference under 50; the shoulder slide 1.1-1.9; lead
  hand travel 6-11 studs a second; the still share under 0.37; the fastest move about 35-43. Every value inside the pros'
  range, or explained in the report with this paragraph's reason.
- **Wobble, and no shiver (the J5 verdict):** `<py> study/masterclass/tools/wobble.py DrgT_bodies.json DrgT`, on every
  clip, with a reversal counted by the definition of section 3.1 (one definition for the splining step, this check and
  the hand-offs: the tool's own threshold is set to it, and its named-turn list is the clip's list in section 3.1). Pass: no part's small reversals a second above the pros' **median** (v4 allowed up to the pros' worst tenth;
  tightened because your verdict on the sister move was that its liveliness read as shivering). And this plan's own
  count (section 3.1, "Seasoning, not shaking"), on every joint's curve and every tracked end in the root's space: a
  direction change is allowed only at a named main pose (the list in section 3.1) or at least 8 frames after the last
  direction change of the same channel; any other reversal is a fail, however small. Run with `LIFE` on and with it
  muted; both pass.
- **Limbs through each other, floor, jumps, frozen:** `<py> study/masterclass/tools/bodycheck.py DrgT_bodies.json DrgT`.
  Pass: no pair deeper than its limit, no sole below the floor (any edge), no jump, no frozen stretch. The pairs most at
  risk, each measured on every frame of its window, **along the whole limb, not at the fist**:
  - each arm against the head, frames 1-8 (the V; designed clearance about 0.16 with the 0.4 outward slide), 29-35 (the
    top V) and 43-50 (the flare's U);
  - each arm against the torso, frames 1-8 and 43-50 (the raised arm's top end enters the shoulder corner, as every
    raised R6 arm does; the limit is the stance's own depth for that pair);
  - the head against the torso, frames 7-14 (the head tipped back on its neck over a 52-degree chest; designed under
    0.15);
  - the arms against the legs when they slam down in the landing pieces (the fists pass outside the thighs) and in
    `DrgTWall`'s fling;
  - the leg tops against the torso (the rig forbids more than the stance's 0.07, or 0.4 with question 8).
- **Roughness:** `flowcopy.jerk` on the bodies file. Pass: 0.03 to 0.06 for the clip as a whole; the set-off and the
  landing contacts may spike.

**The method's new checks (`q_checks.py`), with the Wingbeat's own numbers.**
- **Sockets:** no leg top above its socket beyond the stance's own value (0.4 if question 8 is yes), no sideways slide,
  forward slide 0 to 1.3, planted socket error under 0.10.
- **Feet skating, in the world, on the bakes and on every blended NLA preview, on every speed curve:** no sole within
  0.03 of the floor while unplanted and moving faster than 0.1 studs a frame in the world (travel included), and no
  planted sole moving more than 0.02 a frame in the world, **measured on the blended result of each preview with the
  plant hold simulated** (the landing fades, the split's swap, the release, the `free` fade into the pinned Sprint, the
  wall swap, the standing press with a key) and **on every travel variant that clip can meet**: `DrgTLand` on
  `GAME_Travel_Floor_Held`, `_Coast` (frames 0-8), `_Brake` (0-8) and `_Turn`; `DrgTLandCoast` on `_Coast`; `DrgTStop`
  on `_Stop_0`, `_6`, `GAME_Travel_Stop` and `_18`; `DrgT` on `GAME_Travel_KeyHeld_W`, `_A`, `_S` (or `_Rooted`). v4
  measured on one steady 25 that no landing ever has. Two numbers are reported separately: the raw keyed sole's slip
  (how far the hold has to correct; designed 0 on the curve the clip is keyed to; on the others it is the gap between the curves, about 0.13 a
  frame for Coast and up to 0.3 for Brake by frame 7, which is why the hold, not the keys, keeps the sole)
  and the shown sole's slip after the hold (the pass number). A hold that lets go early is listed with its frame.
- **Held flight shape (the J5 fault), the whole clip, on the main poses alone:** with the `LIFE` track muted, from
  frame 6 to the end of `DrgT` (116, the fall loop and its padding included), and over all of `DrgTWall`'s loop, no
  window of 10 frames in which every tracked end (each hand, each sole, the head's top, the chest's top) moves less
  than 0.30 studs in the root's space; and nowhere in any clip every joint under 4 degrees a second for more than 0.3 s
  (the vault's dead hold). Run on the main poses alone, because the J5 take passed its life checks with tremble and that
  tremble was what you threw out: the motion that keeps this clip alive must be the beats themselves. **(design numbers,
  mine)**
- **The outline changes at each beat, in the game camera's space, with no exemptions:** between consecutive extremes
  (the V at 4, the A at 16, the top V at 31-33, the fold at 41, the flare at 47, the fall at 56) at least one fist moves
  at least 1.2 studs on the game camera's picture plane (the camera 12.1 behind, 4.7 up, 15 degrees down, following the
  root). My estimates: about 2.1, 1.9, 1.3, 1.9 and 1.7 (scratch `cam4.py`, which ignores the arm's half-stud offset from
  its pivot, so the bake decides). v3 measured in the root's space and exempted the spread-to-brace pair; both are gone.
  The same check from the front camera on `GAME_Travel_Back`. **(design numbers, mine)**
- **The fall loop reads:** each arm trade moves a fist at least 0.35 studs on the camera's picture plane per 10 frames,
  and the legs' answer moves a sole at least 0.3 in the root's space.
- **Hand-offs:** on every NLA preview of section 11 step 10, no part's end moves further in one frame across a fade than
  in the frames before it (J5's jump: 2.2-2.96 studs in one frame). On each source-into-landing pair of section 5.7, the
  expected result written there is the pass: across the fade and the piece's frames 0-8 the right and left arms'
  elevation within 3 degrees of section 5.7's numbers on frames 0-4, their largest rise before the slam ("the lift")
  within 3 degrees of its figure (at most 34, from the fold at 41; at most 28 from the loop), the slam after the brace
  with no second rise, the lead leg never moving backward in frames 0-4 except the 1 degree from 44, and no turn of
  any arm, leg, chest or head outside the piece's named turns (section 3.1). v5's numbers for the same pairs (a
  67-degree raise from the loop at 66, 49 from the fold at 38, 29 from the wall at 8) are what a fail looks like.
- **The loop closes:** frame 96 equals frame 56 within 0.5 degrees and 0.01 studs on every joint, and each joint's speed
  on 96 is within 10% of its speed on 56; frames 96-116 equal 56-76; the same for `DrgTWall` (64 = 24).
- **`DrgTRun` equals `DrgT`** on every joint from frame 7 to the end, within 0.01.
- **Limb roll:** under 17 degrees a frame for every limb (the rise's feathering roll and the settle's turn to "hands up"
  are designed under 10).
- **Beats against the shape:** the arms' peak speed within 1 frame of the set-off (6-7); the chest's throw extreme on
  frames 8-10; the top V within 4 frames after the top (27-31); the flare's extreme on 46-48.
- **Ends:** `DrgT` and `DrgTRun` frame 0 and the last frames of `DrgTLandCoast` and `DrgTStop` within 0.5 degrees and
  0.01 studs of `GAME_Stance_Shown` (the stance as the game shows it, section 8); and the simulated hand-over (the
  ownership ramps of section 6.8 played over the preview) moves no leg more than 1 degree on any frame. `DrgTLand`'s
  last frame is checked against `GAME_Sprint_Game` at `sprintAt` + 12 frames at 0.84 instead.
- **Visible from the game camera:** `motion_checks.py` (adapted to the travelling root): at the V (4), the T (6-7), the A
  (16), the top V (31), the fold (41), the flare (47) and the fall pose (56), each arm at least half outside the torso's
  outline from the game camera.
- **Knee in front in the air (the readout):** on every frame of `DrgT` from 7 to 116, and of `DrgTWall`, each foot no
  more than 0.12 studs ahead of its knee along the leg's facing (the flare's lead leg included: its knee leads by design).

**The mute test.** With the `LIFE` track muted, every beat still reads from the game camera (the load, the snap, the
dart, the rise, the top V, the fold, the flare, the fall's trade, the landings, the wall). The pair is rendered and given
to the reviewer. The `LIFE` layer never moves a part's end more than a third of what the body layer moves it in the same
beat, and the two films must look nearly the same: if the life layer is visible as its own motion, it is too much.

**Checklist lines this plan overrides, and why (given to the reviewer in these words).** The vault's Repeat Mistakes
Checklist says a failed line is a flaw "unless the agreed plan says otherwise in words". These lines are overridden by
later rules of yours, or by this plan, and the reviewer must not fail the piece on them:
- "keyed in Eclipse": Eclipse was dropped on 2026-12-06 ("Create everything in Blender"); this piece is keyed in Blender.
- "The body started from one real clip, re-timed": replaced on 2026-12-06 by "learn R6 principles, not copy clips"
  (animate our own from a video reference using written principles); this piece starts from no clip.
- "a fail means the piece is thrown away and rebuilt": replaced on 2026-12-07 ("dont automatically restart work anymore
  before i can see it"); a flaw is reported and you choose fix or restart.
- "Body numbers sit inside the pro clips' range": the torso's sink is below the take-offs' on purpose, for the reason in
  "Body numbers" above; every other body number must sit inside the range.
- "Nothing ... found by Claude and never approved": the references found by me are listed in section 10 and put to you
  in question 10; until you answer, the reviewer treats them as pending, not as a fail, and says so.
- "Knee in front, foot behind" on the frames that show the stance as the game shows it (`DrgT` and `DrgTRun` 0 to about
  2, `DrgTLandCoast` 40 to the end, `DrgTStop` 27 to the end), **only if** `knees.py` fails them and only on those
  frames: they equal what the game shows of the Dragon's stance standing still, and changing them would put a pop into
  every press and every landing; the stance's own fix belongs to the stance-legs plan (step C). Every other frame must
  pass.

**The quick checks before the films** (your self-review rule): limbs through each other, feet under the floor or
sliding, knees, smoothness and roughness, dead tails, and this plan's own beat checks. Then I watch every film at real
speed, one piece at a time.

---

## 13. The acceptance check: exactly what to watch

Watch these at real speed, from behind at the game camera and once from the side: a Wingbeat from a standstill with no
key, one with W held and one with S held at the press, one from a run, one landing with W still held, one landing with
no key and one pulling back with S at the landing, one pressed at the top of a jump, one after being launched by a bot, one off the arena's edge, one into a wall,
one steered with A, one aimed back with S; and three that cut the settle short: a jump, F held and W pressed, each
about a third of a second after the landing. A bot stands behind the take-off point. One floor Wingbeat is also filmed
from a second client, to see what another player sees.

1. **The first frames.** Before he moves, both arms fly up and out of the guard into a tall Y beside his head, and his
   head and shoulders drop under them as he falls forward over his toes. Nothing else in the game does that. (Frames 1-5
   of the behind film.) Pressed from a run, the same arms, with the knees tucking up instead of the feet planting.
2. **The stroke is the strongest moment of the move, and it is on the set-off.** The arms whip down through a full T
   into a low A at the same instant the body shoots away, the chest throws forward and the legs kick back, and the bot
   behind is shoved in the same moment. The arms' downstroke is the fastest thing in the clip.
3. **It is not the Sprint or the Shift dash.** From the press until the landing begins, the fists are never together in
   front of the chest and the legs never cycle. With the effects hidden, cover the bottom half of the picture: the arms
   alone tell you it is the Wingbeat. (After the landing, the run-off is the run taking over: the guard on the run, with
   the legs running; that is the ending, not the flight.)
4. **It is not the Jet Dash, and nothing shivers.** No outline is held anywhere, the fall included: after the low A
   comes the slow opening up into the top V, the fold, the flare and the opening into the fall's rocking cross. Nothing
   "slides" for more than about a tenth of a second. And nothing trembles, bobs or jitters: every part moves in long
   strokes that turn only at the beats, the head included. If any part looks "wobbly and shivery" (your words on the
   Jet Dash's J5 take), that is a fail of this piece, whatever the checks said.
5. **The top and the flare read from behind.** At the top of the arc the arms are up in a clear V, as if about to beat
   again; then they fold and he tips into the dive; then the arms swing up in front of his head and the lead foot comes
   up beside the hips: braking, like a bird coming in.
6. **From the floor it lands with weight, and the feet meet the floor.** The arms are still up as the lead foot meets
   the floor (no foot hangs above it or sinks into it on the contact frame), then they slam down into an A, the head and
   shoulders pitch forward and the body sits back over the lead leg. Then it follows your keys: with a key still held
   the rear leg strides through and he runs on with his guard up; with no key he takes a shorter step, a braking step,
   gathers his feet, rocks once and stands in his guard; pulling back, the game takes him into its own brake and turn
   after the catch. No foot slides on the floor in any of the three, no foot lands in front of its knee, and none of the
   hand-offs (into the run, into the stance, into the game's brake) has a pop.
7. **From the air it never lands on nothing, and it beats its wings only once.** After the glide he flares and keeps
   the open cross as he falls, the arms trading and the opposite knee answering, for as long as the fall lasts; there is
   no landing step in mid-air and no freeze. When he finds the floor the open arms brace a little and turn their hands
   over as the lead knee swings in under him, the foot lands, and only then do the arms slam down into the A: **the arms
   never rise into a second U before the slam** (the flare happened once, in the air; a raise and a slam in 8 frames is
   a second flap, and a fail). With no speed he lands on both feet the same way. In the flare and the fall the legs sit
   below the torso, the lead knee forward, the feet a little apart and turned slightly out, as in your landing note (if
   question 7 was answered no, judged without the turn-out); at the landing the lead leg only ever swings forward, never
   kicks back. Landing on raised ground at the top of the arc or in the fold, the same: the V or the folded arms come to
   the brace and slam; only a landing during the flare itself finishes the flare's U first.
8. **The load is a forward coil on the balls of the feet, starting from the stance you see.** In the side film, frames
   0-6: the first frame is exactly the stance as the game shows it standing (no leg moves on the press: no knee going
   back, then forward); the hips go forward over the feet as they drop a little, the lead leg tilts further over its toe
   and its knee punches forward, the rear heel rises as its leg tilts over its toe, and each toe stays on its spot until
   it leaves: the lead toe at frame 6, the rear toe at frame 7, the first frame the body moves. With W held at the press
   the same (question 12 yes: the body does not creep; no: it creeps under 0.25 studs and the toes do not slide); with A
   or S held, the toes stay put (yes) or he turns on the balls of his feet (no).
9. **It reads as one beat of wings and a glide** with the effects hidden, not as a swimmer and not as a flail, and not
   comic: the arms move as part of a whole body that the chest drives.
10. **The edge cases look right:** steered, he simply turns; aimed back, the stroke reads from the front; into a wall,
    he slaps into it with his arms and knees forward and falls down its face, then lands on both feet with the arms
    coming down off the wall (not up first); hit or launched in the air, the clip stops at once; an M1 pressed during the
    landing replaces it at once.
11. **The settle gives way to the player at once** (new in v6). A jump pressed during the settle (once the move's lock
    is over, about a third of a second after a floor landing) is the game's own jump from its first frame: no braking
    step, rock or gathering of the feet shows in the air. Walking off an edge during it, the same with the game's fall.
    F held during it brings the block's high guard up as fast as it comes up anywhere else, not after the settle.
    W pressed during the coast or the two-footed settle breaks into the game's run within a few frames as the speed
    builds, not after a string of braking steps. Watched in the three settle films, from behind.

---

## 14. What is still unsure

- **The load's length.** 4 frames is forced by the 0.1 s startup, and the evidence already says it is probably short
  (section 4.11). Question 5 asks now; the 8-frame action is built beside it so you can judge by eye.
- **How high the V and how wide the stroke may go before it looks comic.** Your verdict on our plain jump (the arms
  "go up a little too much", settled a little under a T) was about one piece, so it is taste evidence, not a rule; the
  references load much higher. 57 degrees is my starting value (question 2).
- **Whether the compression reads without the R6 crouch.** On rigid legs from this stance the hips drop about 0.15 in
  the load and about 0.18 on landing; the coil is carried by the head and shoulders dropping about a third of a stud,
  the forward fall and the arms. Whether that is enough is your call (questions 8 and 11), judged on the side-by-side
  with and without the crouch if you want one.
- **The touchdown's two steps in play.** The flip height (0.78), the contact (4.26 frames after the flip) and the
  Humanoid's catch are computed from the flight's code and the Humanoid's usual floor reach, not measured; step 1b
  measures them before the landing is keyed, and if the catch dips under standing height (a Humanoid often does for a
  frame or two after a fall), the planted lead leg's tilt over frames 4-6 has to absorb it. On uneven floors (a step, a
  slope) the formula may fire a frame or two off; the re-sync on the flip, the contact nudge and the 1-frame fallback
  cover small errors; the Studio films show the rest.
- **The plant hold.** It is new code. How it looks when it lets go early (the Brake case at frame 6-7, the S-held
  standing press with question 12 no) is designed but only the in-game film shows it. Whether a foot pivoting on its
  ball under a fast-turning body reads as a turn on the balls of the feet or as a foot spinning is judged there.
- **The facing at a standing press with a key.** The turn is driven by an `AlignOrientation` with unlimited torque at
  Responsiveness 60; I worked out "a few frames" from the code, not a measured curve; step 1b measures it. It matters
  only if question 12 is answered no.
- **The split's thresholds** (25 and 14 at frame 8) sit between the three speed curves with 5-6 studs a second of margin;
  a player who lets the key go at frame 5 lands near 25 and could land either side; both pieces start the same, so
  either is correct, but the boundary is worth watching in the films.
- **The wall's physics.** After a wall stop the code still pushes the body along the travel at the exit speed (the Jet
  Dash plan's question about its own wall stop); the Dragon slides down the wall face rather than falling straight. The
  clip is designed for that; whether the push itself is right is a gameplay question for the Jet Dash's answer.
- **One landing for every fall.** `DrgTLandFall` is the same after a 2-stud fall and after a 30-stud one. A long fall
  may want a deeper landing (the game's own `Land` exists for that); I would judge it in the film before adding anything.
- **The landing from open wings.** `DrgTLandFall`'s brace (+6 at contact, a lift of 13 from the fall pose and up to 28
  from the loop's low arm, 34 from a cut-short flare) and its 56-degree slam are starting values worked out on paper and
  on the scratch model of section 3.1, not seen. If the slam reads too small beside the flare's 95, the brace may go up
  to about +12 (the lift from the loop's low arm then about 34, still a third of a flap); above that it starts to read as
  a raise again. Question 13 asks for your pick with the two landings side by side.
- **What another player sees at the landing.** The reach is picked by the clip's time, which on another screen runs
  ahead of the body by the lag, so a floor Wingbeat seen with 3 frames (50 ms) of lag or more plays `DrgTLandFall`
  instead of `DrgTLand` there. Both are designed; the second-client film shows whether the difference is noticeable.
- **A block during the flight or the fall loop** stays hidden under `DrgT`, as a block does under every special's clip
  today; rule 1b only uncovers it once the body has landed. Whether a fighter may block in the air at all is the
  game's question, not this move's.
- **The thresholds of rule 1b and 3c** (12 studs a second up, 2 airborne updates, a rise of 2 over 3 updates past 6) are
  reasoned from the code's speeds (a jump starts at 50 or more; a key adds 0.75 a frame; the coast and the brake only
  take speed away), not measured. A shove that is not a hit (none exists today) would read as a key in rule 3c and
  release the settle, which is harmless.
- **The legs' arithmetic** in sections 4.1 and 5.2 now uses edge contact and matches the stance's measured edges; the
  exact knee slides and lags are still read off the Dragon leg-room run and the rig's readout before keying (section 11
  step 2b), and where they differ the readout wins.
- **The camera-space outline estimates** (section 3.5) come from a model that ignores the arm's half-stud offset from its
  pivot; the bake's check decides.
- **`OWN_LEGS` across the swaps.** Every name is listed, so ownership should never dip; it reaches the legs one frame
  after each swap (PreSimulation). Not seen in play yet; the in-game landing film is where it shows.
- **Roblox's blending of two Action2 tracks** against the NLA preview: confirmed only on the in-game film.
- **A touchdown before frame 27 with the flight still running** (a steep ramp) lets the flight carry the body along the
  ground in the dart or rise pose; rare, not designed for.
- **Other players' screens** follow the same rule by design (the latch, the wall test's two updates inside 8-30, the
  flight's end seen as `touched` or `cut`, the landing from the replicated body) but are not tested with two clients;
  the latch's 60, the window's end at 30, the cut's 3 studs a second, the backstop at 66 and the 24-frame limit for a
  flight never seen are reasoned from typical lag (100 ms) and the code's speeds, not measured on this game. If the
  replicated vertical speed turns out to be smoothed so the cut spreads over several updates, the cut's test would be
  read over two updates instead of one (the drop is still 16 studs a second in total).
- **Not measured yet:** the camera's lag and push-in during the set-off; the stock Fall under the Guard arms; whether the
  Guard covers the Sprint's arms on the run-off.
- **The stance as the game shows it.** The `out` legs are computed with `legs_in_game.py` (the game's `bend` run in
  Lune); the press's 2-frame fade from the raw stance track and the hand-back ramps are simulated, not seen. If the
  stance-legs plan re-poses `DrgStance` and lists it in `STANCE_OWN_LEGS` before this is built, frame 0 and the ends
  follow the re-posed legs instead and the `ownUntil` markers on the coast and stop pieces are dropped; if it happens
  after, the two frames are re-keyed then (a tiny fix: one pose, the same on three clips).
- **The shared tooling and code**: the rig's `arm_out` argument belongs to the Moonburst session's file; the Sprint pin,
  the `stop` swap, the `short` reason and the stubless export are the Jet Dash plan's proposals. If either changes them,
  this plan follows the changed version.

---

## 15. Questions for you

1. **The endings as separate pieces.** The move plays as one clip (`DrgT`, the beat, the glide and the falling ending,
   looping for long falls), and its endings are short pieces crossfaded in by code (`DrgTLand`, `DrgTLandFall`,
   `DrgTLandCoast`, `DrgTStop`, `DrgTWall`, and the run twin `DrgTRun` chosen at the press). Putting the endings inside `DrgT` and jumping the clip's time to them
   would pop (the J5 review measured 2-3 studs in one frame), because a touchdown can come on any frame from 27 to the end
   of a fall. My suggestion: separate pieces. Is that what "one clip" allows? If you read "one clip" strictly (one
   upload), there is a way that keeps one upload and still never jumps time: key the endings in the same action after
   the fall loop's padding, upload one clip, and have the game load it again under each ending's name, started at that
   ending's section and crossfaded in (Roblox gives a separate track each time an animation is loaded, so they blend like
   separate clips). It costs alias entries in `AnimAssetIds`, ending markers with names the flight code does not read,
   and one Studio check that two tracks of one upload blend cleanly. It looks identical; only the bookkeeping changes.
2. **How high the arms load.** A tall V at about 57 degrees above the chest's level (the fists about level with the top
   of the head, outside it), or lower, about 40 (a little above the guard)? My suggestion: 57, judged at full speed.
3. **(My picks, unless you say otherwise.)** The chest thrown to 52 at the push (a deliberate cut from the vault's 61,
   section 3.1; 70-80 would come close to the Jet Dash and read as a Superman pose); the top V at about +30-34 (your v1
   "second beat that never comes"), then the fold and the flare; no second flap.
4. **(Information, no answer needed.)** Effects and sound wait for their own plan, as agreed; the films will show the
   existing crescents and feathers at the set-off and no downdraft ring (an effects bug, listed).
5. **The startup, asked now with the evidence.** The load is 4 frames because the Wingbeat's startup is 0.1 s, a combat
   number that is yours. Two of the 4 are under the fade-in, so the V shows at full weight for about 2-3 frames; every
   take-off reference loads for 1.2-1.35 times its stroke (7-8 frames here) and the pros' coils run 15-24. May the
   startup go to 0.133 s (8 frames)? Both loads are built in the same Blender file (section 4.11) and shown to you side
   by side at real speed before anything goes into the game, so you can decide by eye; my suggestion is 0.133 if the side
   by side shows the 4-frame V as a blink.
6. **Pressed from a run, asked now.** `DrgTRun` (section 4.10) already removes the 5 studs of foot skate a planted load
   would have at 50 studs a second, by tucking the knees instead of planting. The other way would be for the startup to
   brake the body to a stop (a gameplay change, yours), which would let the standing load be used for every press but
   would make the Wingbeat worse as an escape from a run. My suggestion: keep the speed and use the tucked load.
7. **May the Wingbeat keep its own legs?** The game re-shapes every clip's legs live (`Legs.bend`), which would erase the
   raised lead leg in the flare and the turned-out legs you asked for before a landing, and can slide a planted foot
   (section 6.8). You said "Keep own legs" for the Bruiser uppercut only. Listing the seven Wingbeat clips in `OWN_LEGS`
   (one line), with each ending handing its legs back early through an `ownUntil` marker so the hand-back never shows,
   lets the game show the legs exactly as keyed and checked. Separately, and needed either way: the game would hold each
   planted foot on its spot (the plant hold, section 9 item 4b, an extension of what it already does for a planting
   kick), because after the touchdown the speed is set by your keys and no keyed foot can match all three. My
   suggestion: yes to both. If no, the legs are designed
   around the game's code on every frame (pitch-only legs, no turn-out) and every film is made with the game's legs.
8. **New: may the load and the landing use the R6 crouch?** Your own "Jump CROUCH" row says "legs shifted up into the
   hips (R6 'bent knee' = leg off its joint)". The method and the J5 review (finding 6) forbid a leg's top sliding into
   the torso beyond the stance's own 0.07, and with that limit rigid legs from this stance give the load only about 0.15
   of hip drop and the landing about 0.18 (sections 4.1 and 5.2). With the crouch (the rig's `knee_up`, up to 0.4 here),
   the load could drop about 0.35 and the landing about 0.45: a heavier, more "squished" read. My suggestion: yes for the
   landing pieces (the weight is their whole point), no for the load (its tell is the arms opening, and the forward fall
   reads as the coil); but I would show you both on the same side-by-side before keying the rest.
9. **New: the floor landing running on.** Plan v1, agreed on 2026-12-07, ended the floor case with the arms coming in to
   the Muay Thai guard and the weight dropping onto the lead leg and back once. At touchdown the Dragon always still
   moves at 25 studs a second, so a settle on the spot would be a body acting a stop it is not doing; v3 ran him on into
   the Sprint's forward fists without asking you. This plan keeps your guard and carries it on the run (the guard up in
   front of the face while the legs run, section 5.2) **when you are still holding a key**, and plays your settle
   (two shorter steps, a braking step, the rock onto the lead leg and back, the guard) **when you have let the keys go**
   (`DrgTLandCoast`, section 5.3): v5 found that the game's own coast brings him to rest about 7.8 studs on, so with no
   key the settle is what the body really does. Is the guard on the run what you want with a key held, or the Sprint's
   own fists? And is the settle with no key right?
10. **New: the references I found myself.** Your checklist fails anything "found by Claude and never approved", and my
    memory says to find references myself but still ask about approvals. These drive parts of the move (section 10):
    Marco, One Piece episode 1022 (`G2lcjX-r0zM`): the timing backbone (snap 4, low A, slow rise 16, the V); GPO's Tori
    (`P9ktNEsr7b8`): the fly-off's pitch, sweep and speed changing together, and a reference-camera background (GPO is
    filed under combat flow, so only that); the bald eagle take-off (`FA7tylomWQg`): the stroke before the feet leave;
    the mute swan (`7mjTcRQUfqg`): the cupped bottom; the behind-camera flight system (`i-1Dhyp9yLM`): arms outside the
    outline; Deepwoken's Starkindred (`wlt0pNtJ8IA`): the T and the two-footed launch; and three bird landings
    (`h8GgH1plf2E`, `j4ZTYjGIsDo`, `rUkytRPIJNs`): the flare. Marco is an anime, not on your usual ladder (your library,
    Roblox games, real footage); I use his timing over your own Winged Assassin's because the Winged Assassin's
    downstroke comes at the top of its rise to hold a hover, while the Wingbeat is one beat that launches a long glide,
    which only Marco shows among the references. Do you approve these, or any of them?
11. **New: does the opening tell stand in for "compressed"?** You said of a dash that "the body should be compressed
    before the leap". In this load the outline grows taller (the arms open up beside the head) while the head and
    shoulders drop about a third of a stud and the body falls forward over its toes: from behind it reads as the Dragon
    opening up, plan v1's words, with the body sinking under the arms. May the opening tell stand in for "compressed" on
    this move (the arms are the wings and opening them is the move), or do you want the compression to dominate (a lower
    V, the crouch of question 8)?
12. **New in v5: may a standing Wingbeat root the body for its 0.1 s startup, as the Fireball does?** At a standing
    press with a key held (how you aim it), the game starts moving and turning the body at once: W creeps it 0.225 studs
    forward over the six frames of the load, and A, D or S swing the whole body round toward the key in a few frames,
    while the load's toes are planted, so the feet would twist or slide under a turning body (section 4.1, "The path").
    The Fireball already roots its caster for its startup (`movement:HeavyKickStarted`, in `planted`); the Wingbeat's
    `runT` does not. The change: one line, only when the press is made under 18 studs a second (so the Wingbeat stays an
    escape from a run); your keys still aim the move (the aim reads the keys, not the facing), and the flight turns the
    body to its travel during the stroke. My suggestion: yes. If no, the toes are held and pivot on their spots, and a
    press with a key more than about 100 degrees off the facing plays the run-load on your screen (section 6.4); other
    players' screens then show a short scuffle of the feet on those presses.
13. **New in v6: the landing from the air keeps the wings open.** v5 landed every fall through the floor landing,
    whose arms rise into the flare's U and then slam down; from the fall's open cross that is a second beat of the
    wings in 8 frames (a raise of up to 67 degrees, then 95 down), and the lead leg kicked backward through the fade.
    v6 gives the landings from open wings their own piece, `DrgTLandFall` (section 5.2b): the cross braces a little
    (to +6 on the chest at contact, the hands turning over), the foot lands, and the arms slam from there (56 degrees
    in 3 frames); the floor Wingbeat, which lands straight out of its flare, keeps the U. The same brace is used by the
    two-footed landing after a wall or a long fall. Based on the vault's study of falls and landings ("in the air the
    arms are out to the sides; on landing ... both arms come down"), the birds' flare happening once, and my reading
    that a flap on every landing would wear out the flare. My suggestion: yes, with the brace at +6 as the starting
    value; if the slam reads too small beside the floor landing, the brace can go up to about +12 before it reads as a
    raise. The two landings are filmed side by side for this answer.

---

## 16. Sources

**Repository files read (none edited):** `design/kits/plans_v2/research/wingbeat_references.md`,
`design/kits/plans_v2/research/wingbeat_facts.md`, `design/kits/plans_v2/method_blender_r6.md`,
`design/kits/plans_v2/research/jet_dash_J5_review.md`, `design/kits/plans_v2/jet_dash_plan.md` (section 7, the shared
code proposals), `design/kits/ringout_mobility_anims_v1.md` (sections 0, 1, 4, 6, 7, 8, 9),
`design/kits/plans_v2/trickster_bombs_plan_v1.md` (for the format), `src/shared/Core/QClip.luau`,
`src/client/Controllers/AnimController.luau` (at head `a19bf93`: lines 60-80, 140-195, 222-228, 363, 415-490, 820-870,
905-970, 1037-1175, 1358, 1382-1400, 1805-1860), `src/shared/Core/Legs.luau` (lines 411-459), `src/client/LiveLegs`
(line 259), `src/client/Controllers/SpecialController.luau` (lines 166-183, 486-539),
`src/client/Controllers/MovementController.luau` (lines 70, 297-303, 418-424, 504, 988, 1270-1295, 1490-1540),
`src/shared/Config/GameConfig.luau` (`RunVariantSpeed`, `SwingEndFade`, `LandMinFallSpeed`), `src/shared/Config/
AnimAssetIds.luau` (line 75), `animations/hand/blender_moves.py` (lines 15-50), `animations/hand/q_rig.py`
(`build` and the shoulder box), `lune/export_hand_rbxm.luau` (lines 128-150), `study/masterclass/tools/leg_room.py`,
`legs_in_game.py`, `gold/anim/knees.py`, `gold/anim/leg_timing.py`, `gold/anim/smooth.py` (their arguments).
**Re-read for v5** (head of `combat-study`, 2026-12-11): `src/client/Controllers/MovementController.luau` (the flight's
end, lines 1504-1540; `rootedUntil`, 368 and 553; the keys zeroed while rooted, 1013-1016; the facing align, 297-303 and
2075), `src/shared/Core/Momentum.luau` (the step, coast, brake, rest snap and turn, lines 185-230; `rootSlow`),
`src/shared/Config/CombatConfig.luau` (`Movement`: Acceleration 45, CoastDeceleration 40, BrakeDeceleration 110,
TurnRateLowSpeed 720, TurnBlendLowSpeed 50, RunSpeed 50), `src/shared/Config/GameConfig.luau` (`RestSnapSpeed` 1,
`FacingResponsiveness` 60, `PropelChargeBrake` 140), `src/client/Controllers/SpecialController.luau` (`planted`,
394-406; `runT`, 486-539), `src/client/Controllers/AnimController.luau` (`OWN_LEGS` 73, `STANCE_OWN_LEGS` 78,
`FREE_AFTER` 173-196, `FREE_FADE` 227, `grounded` 828-832, the end fade 844-847, `FREE_AFTER` use 852-856, the Sprint's
stride and braking 931-975, `QRunEnded` 1398, the `LiveLegs.update` call 1859-1866), `src/client/LiveLegs.luau` (the
planting kick's hold, 144-205; the ownership ramps), and `design/kits/stance_legs_plan_v1.md` (`STANCE_OWN_LEGS`, the
stances' step C re-pose).

**Scratch computations for this revision** (in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wb_rev\`): `stance.py` (the stance's
pivots, edges and leg tops), `edge.py` (the load and landing with edge contact), `cam.py` and `cam2.py`-`cam4.py` (world
elevations, arm-against-head clearance, camera-space fist moves), `bendgate.py` (`Legs.bend`'s strength per frame).
For v5, in `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wb_rev5\`:
`touch.py` (the arc's heights 40-46, the flip and cut, the free fall to the contact at 50.26, the prediction `T` per
frame, the three speed curves after the flip, the coast's rest at 37.5 frames and 7.8 studs, the key-held creep at a
standing press) and `stride.py` (a Sprint stride-matching playback tried as an alternative to the plant hold and
rejected: with the brake curve the stride clamp cannot follow a planted foot).
For v6, in `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wb_rev6\`: `turns.py` and
`turns2.py` (`DrgT`'s chart of section 4.9 splined with monotone cubic curves and run through the reversal definition
of section 3.1: every turn falls on a named turn; it also gave the warning that the legs' tilt against the chest must
move one way through 9-16 and one way through 16-31), `pieces.py` (the same for `DrgTWall` and each landing piece,
including the chest across the `DrgT`-into-`DrgTLand` fade turning at `DrgTLand` 1 and 7), `blends.py`, `blends2.py`,
`blends3.py` and `extra.py` (every source of section 5.7 faded into its piece over 4 frames: the arms' elevation on
piece frames 0-4, the lift before the slam and the lead leg's tilt; v5's pairs beside them for comparison). Re-read for
v6 at the same head: `MovementController.luau` (the cut to a fifth at every glide end, line 1538; the jump's gate,
1268-1279), `SpecialController.luau` (`runT` setting `ground = onFloor(root) and not glides`, line 517, so a glide's end
is always cut), `AnimController.luau` (the block layer, 985-1003: shown "over everything but a swing", fading at 0.08;
`FREE_AFTER` and `FREE_FADE`), `Core/Endlag` (the lock from the press, `startAt + lead + recovery`), and
`CombatConfig.Specials.Wingbeat` (`Startup` 0.1, `Seconds` 0.7, `Recovery` 0.2: the lock ends at 1.0 s).

**Vault notes used** (paths inside LihFolk Vault V2): `56 Field Notes/R6 Leg Poses - Rotate on the Hip and Plant Every
Frame.md`; `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`; `08 Animation/03 Authoring/Pro Motion
Measured - The Stroke, Follow-Through and Real Easing.md`; `08 Animation/04 Procedural/Flight Flocks and Path
Animation.md`; `08 Animation/03 Authoring/Animating Creatures and Monsters.md`; `08 Animation/03 Authoring/Roblox
Animation Guide 4 - Second Study, Reactions, Air and the Real Camera.md`; `63 VFX Creation/VFX Reference Library.md`
(rows "Jump CROUCH", "Jump and FALL in the air", "Dash pose", the Winged Assassin); `56 Field Notes/Ability Kits That
Feel the Same - One Machine, Different Numbers.md`; `56 Field Notes/Repeat Mistakes Checklist.md` (lines 13, 20, 24, 30,
36 for the overrides paragraph); `56 Field Notes/Session Review - Cube Spike re-timed, its ending and catch
(2026-12-06).md`; and, through the method, `08 Animation/06 Pipelines and Tooling/Blender Mastery 1`, `How a Pro R6 Body
Moves`, `Posing R6 From Reference Stills`, `56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test
Artifacts.md` (line 608). For v6: `08 Animation/03 Authoring/Roblox Animation Guide 5 - Blocked Hits and Landings.md`
("What the references show": the arms out to the sides in the air and coming down on landing; the basis of
`DrgTLandFall`) and `08 Animation/06 Pipelines and Tooling/Arm QA Metrics Reference.md` (item 12, a corner counted as a turn over 50 degrees at more than 12
studs a second; section 3.1's definition is stricter, 120 degrees with no speed floor but a travel floor, because the
slow arcs here are where a shiver shows).

**References** (studied in `wingbeat_references.md`, with their sheets in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wingbeat\`): Heroes Battlegrounds Winged
Assassin `uD8VGwMVEv8` (yours); GPO Tori `P9ktNEsr7b8` (flow only); Deepwoken Starkindred `wlt0pNtJ8IA`; the
behind-camera flight system `i-1Dhyp9yLM`; One Piece 1022 Marco `G2lcjX-r0zM`; bald eagle take-off `FA7tylomWQg`; mute
swan take-off `7mjTcRQUfqg`; butterfly stroke `o1cwH4EDlsY` (rejected for the stroke); the bank's redcube rocket jump,
Meteor Crash Start, sky thing and FlameFlight (measured); your library rows "Jump CROUCH", "Jump and FALL in the air" and
"Dash pose". **New for this revision, the bird-landing study** (read with your YouTube helper on 2026-12-11, frame sheets
in `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\birds\`, `sheet_*.jpg`,
`h8_flare_2fps.jpg`, `owl_flare_2fps.jpg`): a bald eagle landing in slow motion `h8GgH1plf2E` (side view, 1000 frames a
second), a bald eagle landing on a beach `j4ZTYjGIsDo` (front view), a Eurasian eagle owl landing `rUkytRPIJNs` (front
approach); a gull landing `w3Zir2WdWfE` was no longer available.

---

## 17. Revision notes (v4, 2026-12-11, from the critique of v3)

1. **The second half has its own event** (the critique's first finding, the J5 fault in the second half): the top V
   (+30-34), the fold into the dive, the flare (tall U, chest 38 to 6, lead knee up) and the settle into the fall replace
   v3's near-level cross from 26 to 56; the outline check is now in the camera's space with no exemption, and the
   held-shape check covers the whole loop (sections 0, 3.1, 3.5, 4.4-4.6, 4.9, 12).
2. **The leg arithmetic uses the sole's edge** (`2 cos + 0.5 sin`): the load is redone as a fall forward over the balls
   of the feet (sink 0.15, hips 0.7 forward, both legs about 37 degrees, lead knee 1.1), the landing on a forefoot with an
   honest drop of about 0.18 and the weight carried by the arms, chest, head and torso lag; the R6 crouch is put to you
   (question 8) (sections 4.1, 4.2, 5.2).
3. **The V clears the head:** each shoulder slides about 0.4 outward and does not lift (v3's 0.3 shrug and "back to the
   sockets" put the upper arms into the head); the fist position is restated; whole-arm pairs are on the bodycheck
   (sections 4.1, 12). The stance's arms were found to be slid inward, not outward as v3 and the critique read.
4. **The bird-landing study was done now, not in the build:** three slow-motion landings read; beat F rewritten from
   them (wings up and forward, contact with the wings high), ending in your shoulder-height fall pose (sections 4.6, 10,
   16).
5. **The landing no longer happens inside its fade:** the touchdown is predicted 4 frames early, the landing pieces'
   frames 0-3 are in the air and contact is frame 4, one chest value (24) is keyed at contact, and the skate check runs
   in the world on the blended previews (sections 5.1, 5.2, 12).
6. **Missing cases designed:** `DrgTStop` (a slow touchdown), `DrgTWall` (a wall reaction with its own fall loop), the
   short flight landing through rule 2's "or the flight has ended", Wall10 and Wall15 previews (sections 5.3, 5.4, 6.2,
   6.3, 11).
7. **The run press is designed, not left to the film:** `DrgTRun`, an unplanted tucking load, chosen by the game's
   existing run switch; the 8-frame load built beside the 4-frame one; questions 5 and 6 asked now with the evidence
   (sections 4.10, 4.11, 6.4, 15).
8. **"Compressed" stated honestly:** the tell reads as opening up, the head and shoulders carry the drop, no shrug; what
   is taken from and left out of your "Jump CROUCH" row is said; question 11 asks (sections 0, 4.1, 15).
9. **The changed v1 ending is a question:** the floor landing carries your guard on the run instead of the Sprint fists;
   acceptance item 3 is limited to the flight (sections 5.2, 13, question 9).
10. **References I found are listed for your approval**, with why Marco's timing over the Winged Assassin's (sections
    4.4, 10, question 10).
11. **Code faults fixed in the plan:** a knocked run on a clip with no `free` did nothing (`QRunEnded`'s early return;
    rule 1 now reads `knocked`, both attributes); the ending pieces carry `strike = 0` so a new swing stops them; the
    `grounded` input is named and why; the wall margin is restated for far fighters with 20 frames of padding and a
    restart; `bend`'s strength is recomputed per frame and fallback (ii) widened; line 1850 (PreSimulation) cited; the
    strike sentence corrected; the exporter's exact edits named, `whole = true` kept with its reason (sections 4.8, 6, 8,
    9).
12. **Smaller fixes:** arm angles defined in the chest's space with the world's beside them; the fall loop's legs
    contralateral, amplitudes that read, hands turned up; the Sprint phase pinned at `free` (`sprintAt`, stride 0.525);
    the fast turn from the code and the front view planned (`GAME_Travel_Back`, `Side`), `GAME_Travel_Run` at 50; 52
    called a deliberate cut with a real overshoot and return; the head held to 22 on the neck; the checklist overrides
    named for the reviewer; the `LIFE` frames and parts named; soles described by their touching edge; the q_ tools'
    real state and the Dragon's exact rig arguments (sections 3.1, 4, 4.2, 4.7, 5.2, 6.5, 9, 11, 12, 13).

## 18. Revision notes (v5, 2026-12-11, from the critique of v4)

1. **The latch (a standing press would have landed on frame 0).** v4's end rule read "the flight has ended" from the
   flat speed alone (30 or less), so a standing press, already on the floor at speed 0, met rule 2 on frame 0, and on
   other screens a clip whose speed had not yet arrived could swap to the wall piece at frame 8. Each fighter now
   carries `flown` (the flat speed seen over 60 at or after clip frame 6) and `slowFor` (updates in a row at 30 or
   less); the speed can end the flight only once `flown` is set and `slowFor` is 2 or more, and the remote wall window
   ends at frame 30. A flight that never starts reports `"short"` locally and is caught at frame 24 on other screens.
   Spec cases named: a standing press with `grounded` true at frames 0-6 plays on; a press at 25 plays on; a remote clip
   at frame 8 with speed 0 does not swap; and the latch's and the two-update rule's edges (sections 6.2, 6.6, 9 item 4).
2. **One touchdown model, in two steps, measured before keying.** v4 started the landing on a predicted touchdown at 42
   and keyed the contact at 46 with the toe on the floor, but on 46 the root is still 0.78 above standing: the Humanoid
   finds the floor (the flip, `grounded` true, the flight's "landed" end, the cut to a fifth) and the body then falls
   the last 0.78 under full gravity, meeting the floor at 50.26. The landing pieces now start on the flip and are keyed
   so their frame 4 is the contact; the formula (fall to the flip, then settle) is written out, fires at `T` 4.5 frames
   or less (frame 46 on a floor Wingbeat, at playback speed 0.94) and re-syncs on the flip; `GAME_Travel_Floor` carries
   the root heights 42-52; the `predict` marker became `flip` (46) and `contact` (50); and a short Studio visit (step 1b)
   measures the flip, the contact and the catch **before any landing frame is keyed** (sections 2.2, 4.6, 5.1, 9 item 1,
   11 step 1b).
3. **The speed after the touchdown is the keys', and the landing follows it.** v4 keyed the landing on a steady 25; the
   game runs 25 up at 45 a second with a key held, down at 40 with none, down at 110 when pulling back. `DrgTLand` is
   keyed on the Held curve; a `branch` at frame 8 (no foot down) splits into the run-on (25 or more), the new
   `DrgTLandCoast` (14-25: plan v1's settle, keyed on the Coast curve, to rest 7.8 studs on) or a release to the game's
   own brake (under 14); `DrgTStop` is keyed on the computed coast from 12 (0 after 18 frames), not a guess; every
   planted sole is held in the world by a plant hold in `LiveLegs` (an extension of the planting kick's hold), with the
   skate check run on every curve and preview; the `free` margins are restated per curve (35.5 held, 15.7 coast) and
   `sprintStride` became 0.84 (sections 2.2, 5.1-5.4, 6.3, 9 items 4b and 5, 12).
4. **The standing startup.** With a key held at a standing press the root creeps (0.225 studs by frame 6 with W) and the
   body turns toward A, D or S over planted toes. Question 12 proposes rooting the startup under 18 as the Fireball's
   `planted` does (`HeavyKickStarted`, one line in `runT`); the fallback is designed: the toes held and pivoting on their
   balls, a key more than about 100 degrees off playing the run-load locally, with `GAME_Travel_KeyHeld_W/A/S` previews
   and the skate check on them (sections 4.1, 4.10, 6.4, 15).
5. **No shiver.** Your J5 verdict on the sister move is quoted where the design of the life is set (sections 0, 3, 4,
   11 step 8, 13) and applied by my reading: the top V's tremble, the trailing feet's drift, the head's nod at 11/14 and
   its 19/22 settle, and the chest's second overshoot at 17-20 are dropped; no channel may reverse faster than about once
   every 8 frames except at a named main pose; the wobble check is tightened to the pros' median; and the held-shape
   check runs with `LIFE` muted, so it passes on the main poses alone (sections 3.1, 3.4, 3.5, 4.2-4.5, 12).
6. **Start and end on the stance as the game shows it.** v4 started `DrgT` and ended the endings on the raw `DrgStance`,
   which the game never shows (its `bend` turns the lead leg 24.5 degrees), so the press and every hand-back would have
   swung the lead leg. Frame 0 and the endings' last frames are now the `out` legs of `legs_in_game.py` (or the re-posed
   stance's legs if it joins `STANCE_OWN_LEGS`); each ending carries `ownUntil` so the game takes the legs back while
   the keyed legs already equal its own (`DrgTLand` 10, `DrgTLandCoast` 40, `DrgTStop` 27); `knees.py` runs on those
   frames and, if the shown stance itself fails it, those frames are named in the overrides paragraph as the stance's
   own fault (sections 4.1, 6.8, 8, 9 item 7, 12).
7. **Housekeeping that followed.** Six clips instead of five everywhere (`whole`, `OWN_LEGS`, uploads, `MOVES`, the
   checks); line numbers re-read at the current head; the new previews, markers and spec cases listed; two Studio
   visits instead of one, the first one short and blocking only the landing's keys (sections 9, 11, 14, 16).

## 19. Revision notes (v6, 2026-12-11, from the critique of v5)

1. **The flight's end on other screens is seen, not guessed (gap 1).** v5's single test "latch set and two slow
   updates" stood for the wall, the end of the flight and "running" at once, and the flight's own slowing meets it by
   frame 38, so on other screens the touchdown formula went to full gravity 8 frames early and the lead toe planted
   about 0.6 studs up. Now `slowFor` counts only inside clip frames 8-30 and serves the wall test alone; the flight is
   `over` on other screens only when the body is seen back on the floor after the air (`touched`) or its downward speed
   is seen cut (`cut`, a drop of more than 3 in one update while over 8 down; every glide end cuts to a fifth, lines
   1538 and 517), with frame 66 as a backstop; `running` is `flown` and not `over`. Worked remote case: lands on 46 at
   0.94, the same as locally. Spec cases added (sections 1.6, 5.1, 6.2, 6.6, 9 item 4, 14).
2. **A reversal is defined (gap 2).** Two kinds, each with its unit and threshold, one definition used by the
   splining step, the wobble check and the hand-off check; named turns added for the T (6-7) and the cup (8), and lists
   written for `DrgTWall` (the hit at 4, the rebound's end at 12, its loop) and every landing piece (contact, slam,
   steps). The planned curves were run through it on a scratch model (wb_rev6 `turns.py`, `pieces.py`): all pass, with
   one warning written into section 4.4 (sections 3.1, 11 step 6, 12).
3. **Every landing source designed (gap 3).** New `DrgTLandFall` (section 5.2b) for every touchdown at 18 or more that
   is not out of the flare: frame 0 the fall pose, the open arms brace to +6 and turn over, the lead leg only swings
   forward, the slam after contact; from frame 4 (all but the arms) and frame 8 (all) it is `DrgTLand`, written by the
   exporter. `DrgTLand` now serves only the flare (44-48); `DrgTStop` takes `DrgTLandFall`'s arms 0-8 (its U raise
   dropped). Section 5.7 works every source (flare, top V, fold, settle, loop, the wall's rebound and loop): arms and
   lead leg on frames 0-4, the lift before the slam, and the expected hand-off result. Largest lift now 34 (a flare cut
   short by the ground) against v5's 67 (sections 0, 1.6, 3.5, 5.1-5.7, 6.2 rule 2, 9, 11, 12, 13 item 7).
4. **The settle gives way when the body leaves the floor, blocks or speeds up (gap 4).** Rule 1b, before rule 2: once
   a landing piece has stood, a jump (more than 12 up) or 2 airborne updates end it, and so does blocking. Rule 3c:
   past `free`, a speed rising past 6 on 3 updates ends the coast or the stop into the game's legs (sections 6.2, 6.3,
   6.7, 9, 13 item 11, 14).
5. **Departed from the suggested `FREE_FADE` for leaving the floor.** Rule 1b uses `LEAVE_FADE` = 3 frames, not 12:
   a 12-frame fade under a jump at 50 up or more shows a braking step at half weight about 4 studs in the air, the
   mid-air landing step acceptance item 7 forbids. The block uses the block layer's own 0.08 s. Rule 3c keeps
   `FREE_FADE`, since there the body is still on the floor.
6. **The brace height (+6 at contact) is my pick.** +20 and +12 were tried on paper: +20 made a 42-degree raise from
   the loop's low arm, which reads as a flap again; +6 keeps every lift at or under 28 from the loop at no more than 8
   degrees a frame. Asked as question 13 with the floor landing beside it.
7. **What another screen sees was followed through.** Because the reach is picked by clip time, a floor Wingbeat seen
   with 3 frames of lag or more lands through `DrgTLandFall` there; written in sections 6.6 and 14, and a second-client
   film added to the acceptance check.
8. **Housekeeping.** Seven clips instead of six everywhere (`whole`, `OWN_LEGS`, `FREE_AFTER`, `MOVES`, uploads, the
   checks); new travel variants (`GAME_Travel_Air_Land18`/`40`, `GAME_Travel_Settle_Jump`, `GAME_Travel_Settle_Key`);
   the `QClip` state table, `latch` signature and named numbers extended; new previews (every source pair, the three
   cuts of a settle); sources and vault notes for v6 listed (section 16).
