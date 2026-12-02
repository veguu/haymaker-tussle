# Samurai M1 string, blueprint v3 (for the director's review; nothing built)

Written 2026-11-30, replacing the parts of v2 that the director rejected. v2's hit 1 was built as seven key poses
and judged: "looks too exaggerated. dont try to imitate real examples ... for an actual basis you must rely on r6
animation examples and our studied knowledge ... m1 animations should NOT be dramatic, they are the basic, weakest
attacks." And on its front view: "this does not read as a slash. in fact it seems physically quite difficult.
maybe its a move from kendo but well kendo is a sport not an actual fighting technique."

What v3 keeps from v2 and from earlier decisions: four hits (leftward, rightward, leftward, then a finisher to the
right that rises a little); plain hits are shallow diagonals ("/" then "\" seen from behind, about 25 degrees below
level, reading as sideways slashes), aimed at the chest; the ready stance on the right;
the game's timing (0.2 s startup and 0.28 s endlag on a plain hit, 0.36 s and 0.52 s on the finisher); startup and
endlag are animated, not skipped; the actor is focused and pressing forward. What v3 drops: the kendo basis (the
loops over the shoulder, the stamping slides, the body travelling after the cut) and section 3b's exaggeration as it
was applied (a 35 to 68 degree wind-up twist, hands up by the ear, a two-thirds-stud stamp, a 45 degree overshoot,
a braced trembling pose).

**Grip, decided 2026-11-30: one hand.** The director, on the question in section 9: "i think one handed is better,
probably flows better in regards to smooth and free animation." So every plain hit and the finisher are swung with
the right hand alone, like all five R6 references. The left hand's job (my call, from the references: the free arm
tucked at the chest or thrown out as a counterweight): a loose fist held in front of the stomach to chest, which
swings a little the opposite way to the sword as a counterweight and is pulled in toward the chest at each strike.
It never crosses the sword arm. The block keeps both hands (already agreed: the left hand braces the blade). The
ready stance becomes one-handed to match, the blade low at the right side, the left fist loose at the front; that
stance had been rejected anyway and is remade with this string.

---

## 1. What kind of move this is, and its size

A plain hit is the weakest, most-used attack in the kit. On the size ladder in our animation guide (vault,
`08 Animation/03 Authoring/Roblox Animation Guide 2`, section 2) it sits on rung 1: the torso turns, the arms swing,
the legs make a small split with the feet planted, and the body stays upright. The finisher is rung 2: the torso
turns and leans a little, the arms reach further, the feet take one short step. Nothing on rung 3 or 4 (hard leans,
the body dropping or travelling, re-posed legs, hands above the head) belongs in this string. That rung was written
down before v2 was drafted, and v2 broke it: every acting choice in v2 was a rung 3 or 4 body on a rung 1 move.

The director's "exaggerate, like an anime" still applies, but only to how clearly each plain hit shows its small
acting: the head locked on the target, the blade trailing the arms by a frame, a short live hold at the end, a small
difference between one hit and the next. It does not make the move bigger. Where the two instructions pull apart,
I read the latest one ("m1 animations should NOT be dramatic") as the rule.

## 2. What it rests on

**Game examples (the basis).** Five R6 sword sources, studied as numbered frame sheets in the game repo's
`study/refs/r6_fight_anim/gallery/`:

- The Strongest Battlegrounds' katana fighter (Atomic Samurai), from the game camera behind him, in a live game
  (`V4QaLSZm2SQ`, the first 3.6 seconds; sheets 104 and 106). This is the closest thing to our case: a plain
  four-hit sword string as a player sees it.
- A colour-coded R6 katana M1 chain (ZaSlayn `DE7oA15Oc2o`, sheets 100 and 105), seen from behind and in front.
- Uby Studio's R6 sword pack (`glOKPgwdX6U`, sheets 40 to 42, 94 and 95).
- RBLXAnimations' Katana Combat Pack (`Jc5sC_7FFMY`, sheet 12) and Ikworsu's katana M1 (`ZmoXKKx9JHw`, sheet 101).

Patterns that several of them share (the count of sources in brackets):

- **Almost no wind-up on a plain hit (3).** The end pose of one hit is the wind-up of the next; the weapon is
  drawn back for a frame or two at most. Only the first hit out of the idle shows a short lift.
- **The blade sweeps flat or on a shallow diagonal around the body, at waist to chest height (5).** The arm or
  arms swing out so the blade is in line with the forearm, which makes the sweep's radius long and the arc wide.
- **The blade ends far past the body's outline on the other side (5).** From behind, this end pose is what makes
  the hit read: the blade sticking out well to the left or right of the body, near level, the tip a little low.
- **The torso turns about 30 to 40 degrees each way; the body stays upright (3 of the game-like ones).** The two
  showcases (ZaSlayn, Uby) sink into deep crouches and lunges, which our guide already marks as big-move habits.
- **The legs change only a little (3).** A foot slides or the stance splays and closes; nothing kneels or lunges.
- **Hold and snap (2, measured on the Uby pack).** The poses are held for several frames and the moves between them
  take one or two; about a quarter of the time is near-still.
- **A slash trail effect does much of the work (4).** The body cannot show the whole sweep; the trail does. That is
  VFX and out of scope here, but it means the animation's job is clean start and end poses with a fast sweep
  between, not a long visible arc.
- **Mostly one-handed (5).** The free hand is tucked at the chest or holds the sheath. Two-handed grips in R6 are
  drawn as forearms stacked in front of the chest (Uby idles). See question 1.
- **Pace (1, the live game):** a plain hit about every 5 to 6 frames at 15 frames a second, 0.35 to 0.4 s, with the
  fourth hit a little longer and bigger and knocking the target away. Ours is 0.55 s from strike to strike, which
  is slower; I keep the game's numbers.

**Our studied knowledge (vault guides 1 to 9).** The five beats of a plain hit (ready, wind-up, strike, a brief
moving hold, recovery); something moves on the frame the button is pressed; the tip is what the eye follows and
arrives last; the blade clear of the outline at the wind-up and at the end; the torso moves first and the limbs
drag; every arrival settles with a small overshoot; plain hits keep one stance through the string; two limbs never
pass through each other; judge from the game camera, then the side and the front.

**Real life (understanding only).** A katana weighs about a kilogram with its weight out along the blade, so it
trails the hands slightly when it starts and carries a little past when it stops. That is the only thing taken from
real swordsmanship: a frame of lag and a few degrees of carry, not any shape or footwork.

## 3. The actor, at plain-hit size

The same lean, trained swordsman, focused and pressing forward. At rung 1 that shows as: the head staying on the
opponent's chest the whole time and turning less than the torso; the chest kept a little toward the target; the
blade starting a frame after the arms and carrying a few degrees past where the arms stop; a short live hold at the
end of each cut where the blade drifts on slightly and settles; and small, caused differences between the cuts
(the second a touch quicker because the blade is already moving, the third a touch low because he is pressing).
No hunched shoulders, no tucked head, no stamping, no braced trembling.

## 4. Hit 1, leftward "/", pose by pose

Timing on the game's clock at 60 frames a second: startup 12 frames, then the strike, then 17 frames of endlag. The
hit must land on frame 13.

**Ready (frame 1).** Upright, side-on, the left foot forward, the right hand low by the right hip holding the blade
trailing back and down to the right where the camera sees it, the left fist loose in front of the stomach.

**Lift (frames 1 to 10), the only wind-up in the string.** The torso turns right about 20 degrees (not 68). The
right hand rises from the hip to the front of the right shoulder, at about lower-chest to shoulder height (roughly
3.4 to 3.7 studs up), never above the shoulder, the elbow bent so the forearm lies across in front of the right
side of the chest. The left fist drifts a little forward and left, the counterweight. The blade rises with the
hand and points back and out to the right, its tip up at about head
height, angled up about 20 degrees: from behind, the camera sees the blade sticking out to the right of the
shoulder, clear of the body's outline. The head stays square to the target. The legs do not change. The lift is
eased: quick at first (something moves on the press), then slowing into a short held moment on frames 8 to 10.

**Strike (frames 11 to 13).** In two or three frames the torso turns from 20 degrees right to about 25 degrees
left, and the right arm swings across in front of the chest and out to the left, extending as it goes, while the
left fist is pulled in toward the chest. The blade, in line with the forearm, sweeps from upper right down across the chest line to lower left, dropping about 25 degrees over
the sweep. It crosses the centre at chest height in front of the body. The blade starts one frame after the hands,
so on frame 11 it still points right while the hand has begun to move. The front foot slides forward about a
fifth of a stud and the hips turn a little with the torso.

**Contact and live hold (frames 13 to 22).** The end pose: the right arm out across the front to the left at about
stomach to chest height, nearly straight; the blade extending on from it out to the left, past the body's outline by
about two studs, nearly level with the tip a little low; the left fist tucked at the chest, above and inside the
sword arm. From behind, the camera sees a clear diagonal line from the right shoulder down through the hand to the
tip far out on the left. During the hold the blade drifts on about 10
degrees further and dips a little, then settles back a few degrees: the weight carrying past and being caught.
The torso goes about 5 degrees further and comes back. The head stays on the target.

**Recovery (frames 23 to 39).** In the string, this end pose IS the next hit's wind-up: the sword arm comes in toward
the chest a little and the blade lifts to about level on the left, ready to come back the other way. If no next hit
comes, the clip eases back to the ready stance, the larger joints first and the small last, with a small settle.

**Seen from the side.** The body upright with a lean of about 5 degrees at most; the sword arm in front of the chest
at the lift, reaching forward at the end; the blade a near-level line toward the target as it passes, then angled
away to the left. **Seen from the front.** The sword hand stays below the shoulders the whole time, so nothing
crosses the face; the left fist stays clear of the sword arm, never through it; the blade sweeps across the chest
and ends out to the character's left.

## 5. The rest of the string

**Hit 2, rightward "\".** It starts from hit 1's end pose, so it needs almost no lift: the sword hand rises a little
in front of the left shoulder (no higher), the blade comes up toward level on the left and points out past the
outline, and then the torso turns right and the arm sweeps back across (a backhand: the left fist swings out a little
to the left as the counterweight), down and out to the right, ending like hit 1 mirrored but
not identical: a touch quicker (the blade was already moving), finishing a little higher, the carry a little
shorter. The back foot adjusts a fifth of a stud.

**Hit 3, leftward "/".** Like hit 1 but pressed: the lift on the right is flatter and quicker; the cut lands a little
low, around the stomach, and carries about 10 degrees further than hit 1; the back foot takes a small corrective
shuffle during the hold. The head stays on the target. The imperfection is small and caused, not a stumble.

**Finisher, rightward and rising a little.** One notch above the plain hits (rung 2). The gathering before it is
short: the sword hand settles on the left at chest height with a small re-grip (the blade turns a few degrees in the
hand), the knees soften slightly. Then the torso turns right with a lean of about 10 degrees into the target, the
front foot takes one short step (about half a stud), and the arm sweeps across and out to the right, rising: the blade ends out to the right at about shoulder height, a
little higher than any plain hit, past the outline. A held finish of about 10 to 12 frames with the blade out on the
right, then he eases back to the ready.

## 6. What must not happen

- Hands above the shoulders on hits 1 to 3; any part of the body moving like a heavy hit (stamps, deep twists,
  big leans, crouches, the body dropping).
- The blade pointing straight at the camera or the target in a held pose, where it vanishes from behind.
- The sword arm crossing the face from the front, or the left fist passing through it.
- Loops over the head or shoulder between cuts.
- Two cuts identical; a dead stop with no carry and settle.

## 7. How to judge it

- From the game camera: does each hit read as a slash, a quick diagonal sweep ending with the blade out past the
  body? Do the four hits look like the same fighter's plain string, with the last one a little more?
- From the front: hands below the shoulders, nothing across the face, nothing awkward.
- From the side: upright, arms forward, the blade passing at chest height.
- Beside the TSB sheet (104/106): is ours on the same scale of body movement, not bigger?
- The director's question: does it look like the weakest, most basic attack of a skilled fighter?

## 8. Research and invention

From the game examples: the near-absent wind-up, the flat or shallow sweep in line with the forearms, the end pose
past the outline, the upright body and small legs, hold and snap. From our guides: the five beats, the size ladder,
the tip leading the eye, drag and settle, the front and side checks. From real life, for understanding only: a frame
of blade lag and a few degrees of carry. My invention: the exact angles and heights above, the small differences
between the four hits, and the shape of the finisher's short gathering.

## 9. Questions for the director

1. **One hand or two?** Answered: one hand (see the top). The director also asked whether heavy hits use both
   hands. In the references they mostly do not: the TSB katana fighter keeps one hand on the sword through his
   specials too, the other holding the sheath (gallery sheet 107), and the packs show two hands only now and then on
   big committed moves. My plan for the rest of the kit: the M1 string, the charged M1 (it is the same hit, bigger,
   so it cannot change grip midway) and the light moves stay one-handed; the block keeps both hands; each heavy or
   special move decides in its own blueprint, with two hands kept for the few moves whose whole point is commitment
   (the T rising cut is the likely one).
2. **The slash trail.** The references lean on a trail effect for the sweep. That is VFX from the library and comes
   later; I am not adding one now, but it is worth knowing the animation alone will look plainer than the
   references.
