# The guard break, every kit: blueprint v1 (2026-12-02)

Asked for by the owner ("Write the blueprint"), after the 2026-12-02 handoff named it as a likely next job: a
guard-break reaction clip, because a DefenceResult "break" shows only a note today. This is the plan for review. It
is not built. Nothing in it is decided until the owner agrees it.

## 1. What is wrong now, and how to tell

A guard break happens in two places in the game today, and I checked both in the code rather than taking the
handoff's word for it:

- **The Greataxe's R, the chop** (`SpecialService` `run.Chop`, `breaksGuard = true`; `CombatConfig` Chop: launch 30,
  hitstun 0.6, stagger 55). It is the committed overhead stroke, the heaviest single swing any kit has.
- **The centre of a heavy slam** (`MoveService`, `impact.tier == "heavy" and centre == true`; Slam.Heavy: stun 0.9,
  stagger 55, centre radius 4 studs). The outer splash of a heavy slam stays blockable.

When either one meets a held block, `Moves.defend` returns `"break"`: the hit lands in full, the defender takes
`BreakStagger` 20 on top of the hit's own stagger, and is stunned for at least `BreakHitstun` 0.45 s (in practice
the longer of that and the hit's own: 0.6 s for the chop, 0.9 s scaled by the class profile for the slam). The
server drops the block and locks it for `MissLock` 0.25 s.

What the defender's body shows today: the looping block stops (the guard just disappears), then the ordinary hit
flinch plays, either `HitFlinchHeavy` (0.46 s) or `HitFlinchBack`. On the chop the knockback slide adds `HitSkid`. The
only thing that says "your guard was broken" is the text note ("GUARD BROKEN" / "GUARD BREAK!"). So a broken guard
looks the same as being hit with no guard up, except that the guard vanished a frame earlier. To see it: hold F as
the Boxer against a Greataxe bot and let it land R. The guard blinks off and you get the same flinch as any heavy hit.

That breaks the rule the block rock was built on (vault Guide 5): a block keeps the shape, a hit changes the shape,
and a guard break is the third message, the guard itself failing. The player who broke the guard earned a moment of
"they're wide open". Today they don't get it, and the player whose guard broke can't tell from the body what
happened or for how long they're stuck.

## 2. What it rests on (research, and what is my invention)

**The owner's words.** Only the handoff line, "a guard-break reaction clip (DefenceResult "break" still shows only a
note)". The owner has given no description of the motion. So everything below comes from the sources that follow and
is open to correction.

**R6 game examples, already studied in the vault.** These are research, from frames I or earlier sessions read:

- `08 Animation/03 Authoring/Roblox Animation Guide 5 - Blocked Hits and Landings.md`, from Ryvion Studios' R6 combat
  pack `GmlnjC0pBqU` (animation 16, "Guard Break", on a colour-coded rig) and Arczi `Vcmoez6BXbk`. From the stacked
  guard the arms come apart and are thrown wide, one up and out. The torso twists away. The body staggers back and
  the feet move. It does NOT settle back into the guard: it goes into a stunned state. I re-read that sheet (image
  "R6 Guide 21 - Guard break") for this blueprint. Its third row shows one arm flung up above the head while the
  body turns away.
- `Roblox Animation Guide 3 - Why the Patterns Exist.md`, sheet "R6 Guide 13 - Guard and block break from behind"
  (a battlegrounds game seen over the shoulder, as our game camera sees it). The guard from behind is almost
  invisible, two fists over the shoulders. The break is the opposite: both arms flung out in a wide T, held there for
  roughly ten frames of the sheet, then dropping. Guide 3's lesson: **from behind, control is drawn narrow and loss
  of control is drawn wide.** That is the single most important line for this clip, because our camera sits behind
  the player.
- The same guide: **arms mirror each other on purpose in only two situations, a block break and a barrage.** Symmetry
  here means "helpless". Guide 7 confirms that symmetry is a signal, not a fault, in a guard break.
- `Roblox Animation Guide 6 - Rhythm, Stillness and How Hard a Hit Was.md`: how hard a hit was is shown by how much
  control is lost. A stun keeps the feet and loses the head (it lolls and sways). A guard break loses the arms (flung
  wide) and the feet (a stagger). Guide 6's "Stunned" sheet (Ryvion animation 17): the arms hang, the head lolls to
  one side, and the body sways slowly with it.

**Fighting games (general knowledge, not re-checked this session).** Fighting games usually show a "guard crush" as
the defender reeling back with the guard knocked open, held for longer than a normal hit-stun. The Street Fighter
games do this, for example, and Roblox battlegrounds games broadly do the same. I am citing that from memory, as
understanding only. It agrees with the R6 sheets above and adds nothing they don't.

**My invention** (flagged so the owner can judge it): the per-kit weapon behaviour (section 4), the exact beats and
numbers, the "sag" during the open hold, the speed-fit to the real stun length, and the legless twin used in the air
or in a fast slide.

## 3. The actor, and the rung

Who is moving: a fighter who chose to turtle up and was wrong. They braced for an ordinary hit and got the heaviest
blow in the game. The feeling is shock first, then a beat of helplessness, then scrambling back to their feet and
hands. The guard failing is the story. The body didn't decide anything here: the force decided for it.

The rung (vault Guide 2's size ladder; memory "animate-a-person-not-a-path"): a guard break is a **big reaction**,
the reaction to a special or to a heavy slam's centre. It is well above a flinch and below a launch or knockdown. So
the owner's "exaggerate it, anime and dramatic" instruction applies here in full, unlike the M1s. Arms really wide,
head really snapped back, a real stagger step. But it stays an upright fighter on their feet: no fall, no ragdoll,
no hop (memory "knockback-bumper-car-slide": an upright slide).

## 4. The motion

All four kits share one set of beats. Each kit's own guard is the thing that fails, so each kit gets its own clip:
`GuardBreak` (Boxer), `SamGuardBreak`, `AxeGuardBreak`, `BowGuardBreak`, each with a legless `...Run` twin, the same
pattern as the block rocks. I give the timings at 60 fps, the rate the clips are authored at, on a nominal 36-frame
(0.6 s) clip. Section 5 explains how the game stretches it to the real stun.

### The shared beats (the Boxer's clip; the other kits change only the arms and weapon)

**Frame 1: the kit's block pose exactly.** The clip starts from the held block (`BlockHold` for the Boxer: the two
forearms stacked level across the face, fists out to the sides), so it cuts in without a pop. The block loop is
being stopped under it at the same moment.

**Frames 1 to 4 (0.05 s), the burst.** This is the fastest movement in the clip, out of frame 1 with no ease-in,
because the force arrives all at once. The stacked forearms are blown apart. They don't separate politely: the
lead arm (left) is thrown up and out until the fist is above head height, about 0.8 studs outside the shoulder line,
with the elbow nearly straight. The rear arm (right) is thrown out and slightly down, to about 70 degrees from the
body's side. So this is not a perfect T. It is the Ryvion "one up and out" shape, which from behind reads as a wide,
lopsided X. The chest opens: the torso leans back about 12 degrees and twists about 20 degrees away from the side the
hit came from (for a hit from straight ahead, toward the lead arm's side, so the lead shoulder goes back). The head
snaps back about 15 degrees: the chin comes up, the face exposed. That is the "wide open" read. The hips drop back
about 0.1 stud. The feet have not moved yet: the force is still travelling down the body.

**Frames 4 to 8, the carry.** Everything carries past where the burst put it, and slower. The arms are travelling
under their own weight, so each overshoots by another 10 to 15 degrees. The lean reaches about 16 degrees. Here the
weight is still going backward, so the body has to catch it.

**Frames 8 to 13, the stagger step.** The base gives (Guide 5: a big enough push moves the base). The rear foot (right)
lifts off and steps straight back about 0.6 stud and lands at frame 13, flat-to-heel, knee bent to take the weight.
The front foot drags back about 0.2 stud along the floor without lifting. The hips sink about 0.15 as the body
catches itself. That is the moment the backward fall is stopped. It must look like a catch, not a planned step,
so the landing foot comes down a little wide (about 0.15 stud outside its stance line), as someone off balance does.

**Frames 13 to 26 (about 0.22 s), the open hold, alive.** The fighter is helpless here, and the pose must say so for
as long as the stun lasts. This is the stretch that the speed-fit lengthens. The arms stay wide but sag: no one holds
their arms up after a blow like that, so both arms fall about 20 degrees under their weight across the hold, elbows
softening. The head lolls (Guide 6's stun: the head loses control first). It drops forward from its snapped-back
angle and tips about 8 degrees to one side. The torso sways with it, a slow, small drift of about 3 degrees one way
and back. It is never a frozen pose (vault "alive 8-12 frame hold"; memory "animation-taste-jab-review").

**Frames 26 to 36, the scramble back.** The block was knocked down and the server keeps it down for `MissLock`, so
the clip does NOT return to the guard. It returns to the kit's **stance**. If the player is still holding F, the block
comes back up by itself once the lock lets it, exactly as it does after a missed counter today. The arms are hauled
back in heavily, the lead arm first. The rear arm comes a few frames later (imperfection: never both at once on the
way back). The torso comes upright, the head comes up and re-finds the opponent at frame 30, and the front foot makes
a small re-balancing shuffle (0.1 stud) as the weight settles. Frame 36 is the kit stance exactly, and the stance loop
carries on under it.

### Per kit: what fails and how the weapon goes

The weapon is welded or jointed to the hand, so it follows the arm. Where the weapon is an animated Motor6D (the
Samurai's katana, the Greataxe's axe), the clip also keys how it turns in the hand. The weapon never leaves the hand,
never passes through the head or torso, and limbs never pass through each other (memory "r6-limbs-may-disconnect"):
that is the same rule as every kit clip.

- **Boxer (`GuardBreak`).** As above. The gloves are the fists. The chin is the target, so the head snap is the
  biggest of the four kits (15 degrees).
- **Samurai (`SamGuardBreak`).** The guard is the sword held almost sideways in front, with the left hand bracing the
  blade. The blow drives into the blade: the sword hand (right) is knocked up and back, and the blade tips back over
  the right shoulder, the point going up and behind. It stays at least 0.5 stud clear of the head, which the check
  will print. The left hand is torn off the blade and flung out low to the left, open-handed. That is the lopsided
  shape again, sword arm high, bracing arm low. In the hold, the blade's weight lowers it behind the shoulder. In the
  scramble back, the sword is brought back down and forward into the guard stance first, and the left hand returns
  to its stance place after it. The step back is the same 0.6 stud.
- **Greataxe (`AxeGuardBreak`).** The guard is the haft diagonal across the torso, both hands on it 1.2 studs apart,
  the butt at the left hip and the head past the right shoulder. This is the heaviest weapon, and the blow and the
  axe head's weight act together. The haft is driven up toward vertical, and the head swings back over the right
  shoulder (it must clear the head: the check prints the distance). The left hand loses the haft and is flung out to
  the left. The right hand keeps it, but the right arm is dragged up and back by the head. Because the axe weighs the
  most, the stagger is the biggest of the four (the step back is 0.8 stud and the hips sink 0.2). The scramble back is
  the slowest: in the last 10 frames the axe has to be hauled down off the shoulder before the left hand finds the
  haft again.
- **Archer (`BowGuardBreak`).** The guard is the bow turned crosswise as a bar in front of the chest, with the drawing
  elbow tucked and the fist under the chin. The bow arm (left) is knocked up and out, and the bow turns back toward
  upright as it goes (the stave turns about 60 degrees in the hand). The tucked drawing fist is flung back and out to
  the right, low. This is the lightest kit, so its burst is the quickest and its torso twist the biggest (about 25
  degrees), but its step back is the same 0.6 stud. Things I have not checked yet, and will check in Blender before
  posing: whether a nocked arrow shows in the block pose (the arrow has its own weld, `arrowWeld`), and if it does,
  that it goes with the string hand and doesn't hang in the air. The bow is not flipped: the owner picked the current
  hold on 2026-11-30.

## 5. How the game plays it

Starting values only. They are to be tuned in play, not argued here.

- **New entry point** `AnimController:GuardBreak(defender, seconds)`, called from MoveController's DefenceResult
  handler on `"break"` on every client, so everyone sees it (the same place `BlockRock` is called for `"block"`). It
  stops any playing block rock, plays the kit's break clip (`KIT_BREAKS`, the Boxer's `GuardBreak` otherwise) at
  `Action4`, and marks the fighter `breakUntil = now + seconds`. Nothing plays during a cutscene.
- **The hit's own flinch is skipped while the break plays.** The break event arrives before the hit itself (the
  server's Defend runs first, then CombatService applies the hit), so without this the next frame's `HitFlinchHeavy`
  would stomp the break. `HitLanded` keeps its shake and tilt spring, which still add the blow's jolt on top of the
  clip, and skips only the flinch clip while `breakUntil` is in the future.
- **Fitted to the real stun.** The DefenceResult remote gains a fourth value, the defender's stun seconds
  (`defence.hitstun`, which the server already computes). The client plays the clip at speed `0.6 / seconds`,
  clamped to 0.6 to 1.4. That way the open hold lasts as long as the fighter really can't act: about 0.6 s for the
  chop and up to about 0.9 s for a heavy slam's centre, and the scramble back ends when control returns. The speed is
  a small pure function in shared code so it can be unit-tested. That follows the block rock's rule: the pose
  never shows a state the player is not in.
- **In the air or a fast slide, the legless twin.** The chop launches (launch 30). If the defender is airborne at
  the break, or sliding faster than the skid threshold, the `...Run` twin (no legs) plays instead, so the air tumble
  and the heels-dug skid keep the legs and the stagger step doesn't happen in mid-air. On the ground and slow, the
  full clip with the step plays.
- **What is not touched.** The rules and numbers of guard breaking (BreakStagger, BreakHitstun, MissLock) stay. Which
  moves break guard stays. The text notes stay. The attacker gets no new clip.

## 6. Out of scope here (asked about below)

- **Guard-break VFX and sound.** A break deserves its own burst and its own sound (memory "sfx-one-complete-sound-per-
  event"), but VFX may only come from the vault library (memory "blender-for-all-art"), and sounds are self-made and
  measured first. That is its own design job after the clip.
- **A guard break from behind.** `Moves.defend` doesn't check direction, so a chop from behind a blocking fighter
  also breaks the guard. v1 plays the same front clip in that case. Guide 3 says a wide-armed break reads from any
  angle. A dedicated from-behind version would come later if it looks wrong in play.

## 7. Build pipeline (once agreed)

The art is made in Blender, by **Blender 5.2 headless running a new `animations\hand\guard_break.py` on the
world-space poser `animations\hand\kit_clip.py`** (the tool every kit clip used). It starts each clip from that kit's
own block and stance poses. `check` prints contact, clearance (weapon to head and torso) and reach. Each clip is
reviewed alone, one at a time, on game-camera, side and front sheets as a looping side-by-side with the block rock,
and judged as motion, before the next clip is started. Then `animations\export_hand_clips.py`, then
`lune run export_hand_rbxm`, then upload through Open Cloud (group 2970443), then record the ids in `AnimAssetIds`.
The game code goes in AnimController, MoveController and MoveService (the extra remote value), with a unit test for
the speed fit. The gate is tests, selene, stylua and rojo build, then a new build stamp (rework-56), then a Studio
play test from the uploaded ids (field note: new clips can fail run-time registration silently).

## 8. Acceptance check

- From the game camera behind a Boxer holding F, when a Greataxe bot lands R: the stacked guard is visibly blown
  apart on the first frames into a wide, lopsided shape (one arm high, one out). You can read "their guard broke"
  without the text note. The body steps back once, hangs open with the head lolling for the whole stun, and
  scrambles back to the stance (not the guard) as control returns. Holding F then brings the block back.
- The same with the Samurai, Greataxe and Archer: the weapon goes with its hand, never through the head or body, and
  the bow and katana are never flipped. The axe is visibly the heaviest to recover.
- The hit's ordinary flinch doesn't fight the break clip. The shake still lands on the frame of the hit.
- A heavy slam's centre (0.9 s stun) gives a visibly longer open hold than the chop (0.6 s). In both, the end of the
  scramble lines up with the moment the defender can act again: the first M1 after the stun swings at once.
- When the chop lifts the defender, no stepping legs show in the air.
- The checks I can run myself: Blender sheets and the clearance printout, Studio numbers (clip playing, its speed
  and its end time against the `HT_Stunned` attribute clearing). What I can't fully judge myself: the feel of the
  timing at full speed, which is the owner's play test.

## 9. Decisions taken, and what was built (2026-12-02, rework-56)

The owner answered the questions above with "just go full auto dont worry about my opinioon until its done", so my
own recommendations stand: the feet step back; the clip ends in the kit's stance, not the guard; guard-break VFX and
sound are a separate job (library-only VFX); a break from behind plays the same clip.

Built in `animations/hand/guard_break.py` on `kit_clip.py` (which gained `weapon=None` for the empty-handed Boxer and
a CLEAR check: the weapon's nearest approach to the fighter's own head). Each clip was reviewed alone on game-camera,
side and front key sheets and every-frame sheets before the next was started. Changes from the plan made during that
review: the Boxer's lean back and chin snap were pushed further (lean -15, head -36 at the carry) because the first
pass read too upright from the side, and his step was lengthened to 0.8 so it shows from behind; every kit's chin snap
was raised to about -24/-30; the Greataxe's free hand is flung low rather than level so the four left arms differ; arms
were pulled in wherever an in-between passed the 1.9 reach. Final checks: reach inside 0.85-1.9 on every frame of all
four, the weapon never nearer than 1.21 studs to its own head, the bow never facing behind the body.

The kit clips live in the kits' smaller modules (AnimClipsHandSamuraiMoves, AnimClipsHandGreataxeMoves,
AnimClipsHandArcherGuard): AnimClipsHandGreataxe would have passed Studio's script limit. All eight (four clips and their
legless Run twins) are uploaded and in AnimAssetIds.

Measured in a Studio play test from the uploaded ids (the DefenceResult and HitConfirmed remotes fired from the
server): each kit picks its own clip; the speed fits the stun (1.0 at 0.6 s, 0.67 at 0.9 s, 1.33 at 0.45 s); a heavy
hit's HitFlinch shows without a break and is kept off when it follows a break; launched mid-break, the clip moves to
its Run twin at the same time position. Not run: a real Greataxe R landing on a real held block (the server's break
path itself is unchanged and covered by the Moves tests).
