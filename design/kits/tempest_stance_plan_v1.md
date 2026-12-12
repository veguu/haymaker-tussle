# The Tempest stance, redesigned: plan v1 (2026-12-07)

This plan is for the owner to review. Nothing in it is built yet. It covers the Tempest kit's standing fight stance
(`TmpStance`, a looping idle) and the one clip that has to change with it: the end of hit 4. The owner asked for it in
two messages: "Fix the stance too" and then "Write the plan", after I asked whether to redesign the stance or only fix
its legs. Each step below is marked **no Studio** or **Studio**. All the Studio steps are done in one short visit at
the end.

## 1. What is there now, and what is wrong with it

The current stance came from `design/kits/pose_kit_styles.luau` on 2026-12-02. A script typed it from a handful of
numbers: lean 2, turn -50, drop 0.02, and two foot offsets. It plays as asset 72593206047388. Since then it has only
breathed: the triage of 2026-12-06 lists it among the "typed breathing loops", where the parts move 0.001 to 0.002
studs. It is older than 2026-12-04, so it falls under the owner's "redo everything made before the 4th". The kit's own
label in that file is "TAEKWONDO: the legs do the work". The blueprint line for the stance (`elemental_kits_blueprint_v1.md`,
section 7) reads "light on the toes, rocking side to side (0.5 s loop), hands loose and low, the head moving". I wrote
that line under the delegated directing of 2026-12-02. It was never the owner's own words, and the clip never did any of it.

I measured the old stance's frame 0. The front leg is the left; its foot is the one nearer the camera's forward. It
breaks two of the owner's rules at once. Its sole stands 0.32 studs in front of the top of the leg, which is the knee in
R6. That is the "knee in front, foot behind" rule broken, and the clip seems to stand on its heel. The same leg also
leans 6.5 degrees backwards and 7.8 degrees out to the side. The settled rules say legs never lean out sideways. The rear
leg is better: its foot is 0.14 behind its top, though it still leans 9.5 degrees sideways. Both legs' toes point about
25 degrees off the root's forward. Settled rule 5 asks for "toes straight ahead for walking, stances and M1s". The two
legs also pass into each other near the crotch, by 0.106 studs, measured from the bottom of the torso down. The body
does not sink at all: the root is only 0.02 studs below standing height, so there is no bend in the knees. A taekwondo
fighter's springiness comes from that bend.

How to see each fault without numbers: from the side, the front block's bottom sits ahead of its top. From behind, the
front block tilts outward like a kickstand. In a close-up from below, the two leg blocks share a sliver at the top. In
the loop, nothing visibly moves.

There are two attempts at fixing it before this plan, and both were thrown away. S1 slid the front leg's hip point
along the chest's front, which drove the front leg 0.16 into the rear leg. S2 slid it along the leg's own toes, and the
independent reviewer failed it for these reasons:

- The hip points were placed by a formula, not posed.
- The crotch overlap of 0.10 was still there; my check had only measured the lower 1.6 studs of the legs.
- Its reference numbers were averaged over moving clips.
- There was no crouch, and the rear leg was untouched.
- The front leg still read as straight.

Both failed for the same reason as a whole. They patched one leg of a typed pose, when the stance needs to be designed
as one body. This plan starts from the reference and the whole body instead.

## 2. What the design is based on (research, and what is my invention)

**The project's own bank first.** I wrote `study/masterclass/tools/held_stances.py` to search all 168 pro clips in the study bank (`study/masterclass/out/clips.json`)
for held poses. A held pose is eight or more frames where nothing moves, with the torso upright, both feet on the
floor and the feet apart front to back. Every pose is measured on its own, not averaged over a moving clip, which was
the mistake S2's numbers made. It found 39 held poses. None of them is an unarmed fighting stance. They are weapon-game
idles (Sword, Naginata, Dagger), block-break recoveries, and a few mid-swing freezes. The nearest one whose legs pass
the knee rule is the sword pack's BlockBreak recovery. It is a full-height standing pose with the feet 1.34 apart and
the rear leg leaning 21 degrees forward, and it is not a fight stance. So the bank gives no stance to learn from. It
does confirm one thing: pros lean the legs forward from the floor, 4 to 33 degrees in the passing poses, and never back.

**Real taekwondo.** These sources agree on the sparring stance:

- The fighter stands side-on, with the hips turned.
- The feet are a little more than shoulder width apart, about one and a half shoulder widths, roughly on one line toward the opponent.
- The front toes point forward and the rear foot is turned out (45 degrees, and in some schools more).
- The knees are slightly bent, with the weight on the balls of the feet.
- The weight is even, or a little on the rear leg so the front leg is free to kick.
- The hands are up with the chin down in the ITF style, and lower and looser in Olympic (WT) sparring.

Sources: [Taekwondo stances (Wikipedia)](https://en.wikipedia.org/wiki/Taekwondo_stances),
[Stance (martial arts)](https://en.wikipedia.org/wiki/Stance_(martial_arts)),
[Black Belt Wiki: Taekwondo Fighting Stance](https://blackbeltwiki.com/?p=10410),
[taekwondopreschool: sparring techniques](https://taekwondopreschool.com/sparringtechniques.html),
[tkdtutor: open or closed stance](https://tkdtutor.blogspot.com/p/sparringtechniquesopen-or-closed-stance.html),
[flashmavi: Taekwondo Fighting Stance](https://www.flashmavi.com/learn/taekwondo-fighting-stance),
[JAXA TKD club: stances](https://www.ir.isas.jaxa.jp/~cpp/TKD/technique/stances-e.html).

**Real footage.** I read [How to Use Proper Footwork & Bouncing in Taekwondo Stance](https://www.youtube.com/watch?v=4q7VQQyyoKg)
(Your House Fitness, 1:03) with the YouTube helper, using its captions and stills. A WT-style fighter in a dobok shows
the bounce. The instructor's words, in short: stay on the ball of the foot, the heels never touch, and keep moving
forward and back instead of bouncing on the spot, because bouncing on the spot makes it hard to move. The stills show
him side-on, the knees softly bent, the hands low and loose by the belt, and the weight rocking front to back. Other
videos found on the same search give the same rhythm, which I will check frame by frame before keying:
[Why do we bounce in taekwondo?](https://www.youtube.com/watch?v=H3IJhDtk3OU) and
[Best Stance & Footwork for ITF sparring](https://www.youtube.com/watch?v=Lc-owXrpRqM). No Roblox game footage of a
taekwondo stance turned up. I take the real footage as the one held reference and learn the principle from it. I
don't copy the man's proportions.

**What is my invention.** The R6 translation is mine. An R6 leg is a block with no foot or heel, so "on the balls of
the feet, heels up" has to be shown another way. My proposal is that the leg block leans forward from the floor, so the
front edge of the sole carries the body and the back edge lifts a hair. The bounce timing, the overlap offsets and the
exact numbers in section 3 are my starting values. I will measure them against the footage and adjust them by eye; no
formula produces them.

## 3. The intended stance, part by part

**The read in one sentence.** A light, side-on kicker sunk a little into springy knees, up on the front edges of the
feet, bouncing quickly in place with the weight rocking front to back, the hands loose and low, the eyes fixed on the
target. Next to the Boxer it should look like a different sport at a glance: the Boxer is planted and hunched behind
high fists, and the Tempest is upright, springy and leg-first.

**The feet.** The feet stay on the old stance's two sole spots. The left (front) is at (-0.35, -0.70) and the right
(rear) at (0.50, 0.64) in root space. That puts them 1.59 studs apart and 1.34 front to back, which lands within the
research's "a little more than shoulder width" once you scale by leg length rather than by R6's broad torso. The spots
are kept for a practical reason: I measured all four Tempest hit clips, and every one of them ends exactly on those
spots, as does the hit 4 rebuild (B7d). If the feet moved, every clip would slide its feet across the floor during the
fade into the stance. Both soles point straight ahead along the root's forward, per settled rule 5. That fixes the
current 25 degree turn. It is also where research and rule part ways (see question 3).

**The legs.** Both legs lean forward from the floor, so each knee (the top of the block) stands ahead of its foot. The
front leg leans about 8 to 12 degrees, its foot 0.15 to 0.30 behind its top; it carries a little less weight and looks
ready to lift. The rear leg leans a little more, about 12 to 18 degrees, its foot 0.30 to 0.45 behind its top, because
it is the one that drives. Neither leg leans sideways more than about 3 degrees, seen from behind. The two legs never
touch. The gap is measured over the whole leg from the bottom of the torso down, not only the lower part, and it must
stay at or above 0.05 studs in every frame of the loop.

**Height and the hips.** The body sinks about 0.15 to 0.25 studs below standing at the bottom of the bounce: enough to
see bent knees, not a crouch. Taekwondo fights upright compared with Muay Thai or a wrestler. The torso keeps the old
-50 degree side-on turn, because hit 4 and the hit clips start and end there and the research's side-on stance agrees
with it. It leans forward only 3 to 6 degrees. The mass centre sits between the feet, very slightly toward the rear
foot, matching "even or a touch back, so the front leg is free".

**The arms.** "Hands loose and low", from the blueprint, matches the WT footage. The lead (left) hand floats in front of
the stomach to lower chest, the elbow soft, the fist half closed. The rear (right) hand sits higher, near the chest or
the jaw, closer to the body. Hits 1 to 3 are the Boxer's punches, so the guard must not sit so low that every punch
starts with a long climb from the belt. My suggestion is the lead hand at the lower chest and the rear hand at the jaw:
looser and lower than the Boxer's, but close enough that the punches start cleanly (see question 1).

**The head.** The chin is a little down, and the face is counter-turned against the chest so the eyes look along the
root's forward at the target, as the old stance does with its 44 degree head turn. The head moves with the bounce but
a frame or two late, so it settles instead of snapping.

**The motion (the loop).** The loop is a quick taekwondo bounce:

- It is a 60-frame (1 second) loop with two bounces, one every half second. The half second keeps the blueprint's
  0.5 s rhythm.
- At each bounce, the body dips about 0.08 to 0.12 studs and rises again; the knees bend and straighten slightly.
- The first bounce leans the weight a touch forward, and the second a touch back. That follows the footage's
  "forward, back, forward, back" instead of the blueprint's side to side (question 2).
- The feet stay planted on their spots. In R6 a bounce that lifts the blocks off the floor reads as a hop, and it
  would fight the game's live legs. The springiness comes from the knees and the lifted back edges of the soles.
- The arms follow the torso two to three frames late, and the hands sway a little at the bottom of each bounce.
- Nothing ever stops dead: between bounces something is always still settling, in keeping with the owner's "alive
  hold" taste from the jab review (taste evidence from that piece, not a rule).

Frame 0 is set at mid-height, so a clip that fades into the stance at any point of the loop never meets a big jump.

## 4. What must be kept, and what depends on the stance

These depend on the stance:

- **Asset and code entries.** The stance is played by `AnimController` from `AnimClipsKitStyles.TmpStance` and asset id
  `AnimAssetIds.TmpStance`. The new clip replaces both through `gold/anim/to_game.py` as a looping entry, as `BstStance`
  is.
- **The tools' copy.** The tools read one pose of it from `gold/anim/stance_tempest.json`, which is refreshed from the
  new frame 0.
- **The hit clips.** All four Tempest hit clips end on the stance's foot spots, which is why those spots are kept. The
  hits' upper bodies still have to blend into the new guard. The game fades them over 0.03 to 0.2 seconds, depending on
  the case.
- **Hit 4 (B7d).** It is the one clip rebuilt with this plan: its legs are done and pass every number check, but its
  last 11 frames (37 to 48) settle into the old stance. They will be re-keyed to settle into the new stance's frame 0:
  the knees sink into the bounce height, and the arms come down to the new guard.
- **Untouched.** The other Tempest moves (TmpDash, TmpR, TmpT, TmpSlam, TmpUp, TmpCtr, TmpBlockRun) are not touched
  here; they are under the owner's wider redo of older clips.
- **The M1 step-in.** The question of removing the M1 step-in from the game code is separate and is not part of this
  piece.

## 5. How it is made (method)

Everything is keyed in Blender, per the owner's universal rule of 2026-12-06:

- The rig is the project's R6 rig (`r6_rig.py`).
- Each foot is a control held on its spot. Each leg stands on its foot and aims at a hip point the torso carries,
  through the same constraint setup hit 4 uses (Copy Transforms plus Damped Track).
- The torso, head and arms are keyed on f-curves with handles, with the cycle modifier, and the arms are offset in time
  for overlap.
- Motion paths and ghosting are used to check the arcs of the hands and head.

Unlike S1 and S2, no position comes from a formula. Each key is set by looking at a render from behind (the game
camera) and from the side, next to the footage still, and changed until it matches the principle. Scripts only
measure: knees, overlap, balance, skid, smoothness.

1. **Measure the footage (no Studio).** Take 10 fps stills of a 3 second run of the bounce from the footage. Read how
   deep the dip is against the leg length, how fast the bounce is, how far the weight rocks, and where the hands ride.
   Write those down as the targets, replacing my starting values where they differ.
2. **Pose frame 0 (no Studio).** Key the held stance in Blender. Render it from behind and from the side, next to the
   footage still and the old stance. Run the knee check (`gold/anim/knees.py`), the whole-leg overlap check (from the
   torso's bottom edge down), the balance check and the toe heading. Fix only by re-posing.
3. **Key the bounce (no Studio).** Key the two bounces with their overlap. Run `gold/anim/smooth.py`, the roughness
   check and a foot skid check (the feet must not move). Make a film at real speed from the game camera's angle and from
   the side.
4. **Show and review (no Studio).** Send the film and the sheets to the owner straight away, and run the `piece-reviewer`
   in the background on the stance alone, with the footage stills and this plan, not my reasoning.
5. **Rebuild hit 4's ending (no Studio).** Re-key frames 37 to 48 of hit 4 so they settle into the new stance. Rerun
   the hit's checks, make a film and run a separate reviewer.
6. **One Studio visit (Studio).** Upload the stance and hit 4, write their ids, and film the stance and the full
   four-hit string in the game at real speed from the game camera. Close the window.
7. **Commit and push** the working branch.

## 6. The acceptance check

Look at the film from the game camera at real speed, and at the side film, beside the footage. The stance passes when:

- At a glance, it looks like a kicker bouncing lightly on the balls of his feet: upright, side-on, knees soft, hands
  loose and low, eyes on the target.
- Next to the Boxer stance it reads as a different style.
- In every frame, each foot sits behind the top of its leg. The front leg leans 8 to 12 degrees and the rear 12 to 18.
  Neither leans sideways more than 3 degrees, and the legs never touch anywhere from the torso down.
- The soles stay exactly on their two spots, pointing straight ahead, with no slide.
- The bounce is even and never stops dead, with the arms and head arriving a beat after the body.
- Fading into it from each of the four hits shows no foot slide and no visible pop.
- Hit 4 sets down and settles into the bounce as one motion.

## 7. What I am unsure of

- How a forward-leaning leg block with a lifted back edge reads from the game camera. It may read as tiptoe or as
  tipping over. I will judge it on the first render, and if it reads wrong I will keep the soles flat and let the lean
  alone carry it.
- Whether two bounces a second feels lively or fidgety in play next to the other kits' calm idles. Only the game can
  tell.
- How the Boxer's punches 1 to 3 look starting from a lower guard. I will check the fade on the first in-game film.

## 8. Questions for the owner

1. **The guard.** Should it be WT-style: the hands loose and low, the lead hand at the lower chest and the rear hand at
   the jaw (my pick)? Or a higher kickboxing-style guard, with both fists near the face?
2. **The bounce.** Should the weight rock front to back, as real taekwondo footwork does (my pick)? Or side to side, as
   the blueprint line says? Or should the stance be calmer, a slow sway with no bounce?
3. **The rear foot.** Real fighters turn the rear foot out 45 degrees or more. Settled rule 5 says toes straight ahead
   for stances; it was my pick that you did not object to on 2026-12-03, not your own words. Should both toes stay
   straight ahead (what I will do unless you say otherwise), or may the rear foot turn out a little to look more like
   taekwondo?

## 9. My suggestions

- Keep the foot spots, so nothing else has to be re-keyed; this plan assumes it.
- Once the stance is agreed, the same footage can serve the Tempest's block and its dash later. That is a suggestion
  only, not part of this piece.

## 10. Amendment after K13 (2026-12-11): what the plan missed

**How the build went.** K9 was the first build of this plan. The owner liked it, but said: "i think its a little too
exaggerated and bouncy. looks like some hyper kid". The reviewer said to restart it. K13 was the calmer rebuild. It also
failed review, and the owner said "Restart" on 2026-12-11. K13's motion was right: no cornered landing, a level head,
a forearm clear of the chin and even bounces. Its body layout was the old one, and that is where it failed. The weight
sat 74 to 78 % on the front foot. The front leg leaned 5 to 7 degrees. The lead arm's shoulder half sat inside the
torso, up to 0.31 studs deep. The front/back rock was 0.03 studs, too small to see. The dip, 0.09, read as breathing.

**Why it failed as a whole.** The plan asked for four things that R6 cannot give together, and nobody checked that
before keying:
- both legs leaning well forward (8 to 12 and 12 to 18 degrees);
- a chest leaning forward 3 to 6 degrees;
- a torso turned side-on;
- the weight even or slightly back.

R6 legs are rigid blocks 2 studs long. Each degree of forward lean moves that leg's top, and so the hips, ahead of its
foot: at 10 degrees that is 0.35 studs, at 15 degrees 0.52. With both legs leaning that far, the hips sit about 0.45
ahead of the midpoint between the feet. To bring the mass centre back to the middle, the upper body would then have to
sit half a stud behind the hips, which means leaning back hard. A forward-leaning chest moves it the other way. So
the weight targets and the lean targets pulled against each other. The builds kept the leans close to the plan and
gave up the weight.

**What wins.** Taekwondo's point is a front leg free to kick, so an even weight matters most. The soft-knee look comes
second, and the chest lean last. The revised targets, measured on frame 0 before any motion is keyed:

- **Weight.** The front foot carries 45 to 55 % across the loop, from the same mass check as before (`stance_check.py`).
- **Front leg.** It leans forward 2 to 5 degrees, nearly upright, and is never behind upright (the knee rule). This is
  the K9 look the owner liked: about 3 degrees there.
- **Rear leg.** It carries the bent-knee read, leaning 10 to 15 degrees.
- **Side lean.** Neither leg leans sideways more than 3 degrees from behind.
- **Hip points.** They are wherever the two legs meet the torso without leaning sideways. They are found on frame 0,
  not carried over from K9 or K13.
- **Chest.** Upright, from 2 degrees forward to 3 degrees back. Real WT fighters stand tall, and many sit back a
  little (seen in the footage).
- **Head.** Level with the eyes on the target. It is the upper body's highest mass, so carrying it over the hips or a
  touch behind is the main lever on the weight.
- **Lead (left) arm.** No part of it is inside the torso. This is checked by volume (`armtorso.py`: 0 %), not by
  `smooth.py`, which missed it. The hand is at stomach to lower chest height and forward of the body. From the game
  camera it reads as a hand and forearm reaching toward the target, not as a block coming out of the shoulder.
- **Rear (right) hand.** At the jaw and clear of it, as in K13, which passed.
- **The rock.** It must be visible. At the first low the weight goes forward, to about 55 %. At the second it goes
  back, to about 45 %. The torso is about 0.10 to 0.15 studs further forward at the first low than at the second.
- **The bounce depth.** The dip is 0.11 to 0.13 studs. That is a third of the way back from K13's 0.09 toward K9's
  0.18 (following "do not jump to extremes"): visible as a bounce, still well short of the "hyper kid" version.
- **The bounce's spring.** The body turns quicker at the low than at the top, like pushing off the balls of the feet.
  This is keyed with shorter f-curve handles at the lows and longer ones at the tops, and never with a corner: the
  worst one-frame acceleration stays far below K9's 115.
- **Timing.** The loop stays at 72 frames, a bounce every 0.6 s, as K13 had it. That is my answer to "too bouncy". It
  changes this plan's 0.5 s, and it is flagged to the owner.

**Method change.** Frame 0 is posed and measured on its own first. All the targets above are checked together, plus
the knee rule, the leg gap, the toes and the floor. No motion is keyed until frame 0 passes all of them. The two lows
are then posed and measured the same way, and only then is the loop keyed between them. Nothing is carried over from
K9 or K13's numbers, apart from the foot spots, the toes and the rear hand's position, which passed.

**Acceptance check additions.**
- The front share stays at 0.45 to 0.55 in every frame.
- Leg leans: front 2 to 5 degrees, rear 10 to 15.
- The arm-in-torso volume is 0 % in every frame.
- The two lows visibly differ: forward, then back.
- From the game camera, the head's bounce is visible at real speed, without looking hyper.

## 11. Second amendment after K14 (2026-12-11): the look leads

**What happened.** K14 met every number in section 10. The owner's verdict was "the stance looks weird", then
"Yes, restart" when I offered to rebuild from K9's posture.

**Why it failed as a whole.** Section 10 made an even weight the top target. On an R6 body, an even weight forces the
chest to sit back over a near-upright front leg. From the game camera that reads as a fighter leaning away from the
target, recoiling. Pushing the rear arm forward to clear the chest, on top of that lean, also raised the rear hand to
cheek height (0.92, against K13's 0.63), so it read as flinching. And the lead arm angled up and out like a bent wing.
The weight formula is my measure; the owner's eye is the judge. K9 carried about 70 % on the front foot (block model)
and its look was liked.

**What leads now.** K9's posture, the one the owner liked:
- the chest 3 to 5 degrees forward, with the torso over the front half of the stance;
- the front leg nearly upright (about 1 to 4 degrees) and the rear leg leaning about 9 to 12;
- the lead hand reaching forward toward the target at about stomach to lower-chest height, not angled up;
- the rear hand by the jaw at about K13's height (y about 0.6), clear of the chin and the chest.

K9's faults stay fixed:
- the head stays level, with no nod at the lows (K9's head pitch swung 6 to 15 degrees);
- no arm enters the torso (K9 had 2 %);
- the bounce has no corners.

**What K14 got right, kept:**
- the calm 0.6 s bounce;
- the dip of about 0.12;
- the quicker turn at the lows (shorter handles there);
- a visible front/back rock between the two lows;
- the arms' small settle at each low, two and three frames late.

**The weight.** It is no longer a target. It is measured and reported (both models), and is expected near K9's: about
0.6 in human proportions, 0.7 in R6 block volume.

**Acceptance.** From the game camera it reads as K9's fighter, calmer: leaning into the target, the hands loose, the
head still, a light bounce you can see. In the side view it never leans back. The numbers that must still pass:
- the knee rule;
- the floor and slide;
- the leg gap;
- the toes;
- the arms outside the torso and head (0 %, by volume);
- roughness and kinks.
