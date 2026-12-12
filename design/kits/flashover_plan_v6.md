# Flashover v6: both bodies with big moves (plan, for the owner's review)

**Clips:** InfUlt (the attacker) and InfUltHit (the target).
**Kit:** Inferno ultimate.
**Replaces:** attacker plan v4 and target plan v1.
**Written:** 2026-12-11, after the owner's verdict on v5: "the problem is mainly the animations which are basically non
existent". Then: "the anims should be simple as in nothing EXTRA but it needs to have visible movement and feelable
impact and all that".

**References:** `design/kits/flashover_r6_refs/refs_v6.md` and its five sheets. All are R6 bodies, by the rule "only
use r6 examples as references for r6 anims". I looked at the sheets for v6-1, v6-2 and v6-3 myself.

**Vault:** `08 Animation/03 Authoring/Roblox Animation Guide 6 - Rhythm, Stillness and How Hard a Hit Was.md` (the hit
ladder, used in section 3) and `56 Field Notes/Session Review - Flashover ultimate bodies from R6 refs (2026-12-11).md`
(its checklist: pair check, trace every code path that moves a body).

## 1. What was wrong with v4 and v5

v4 was nearly motionless. The fault was my reading of "simple", not a missing feature. I took "simple, not lively" to
mean "move as little as possible", and every beat came out as one pose easing into another:

- He reappears already reaching, so there is no wind-up and nothing to arrive from.
- The hand creeps onto the chest over 6 frames, with the torso hardly changing.
- The 0.9-second hold is a statue.
- When the blue goes off, his body does nothing.
- The arm sinks down slowly over a second and a half.

You could tell from the film: pause any two frames a second apart and the attacker looks almost the same. In the R6
references the same pause shows two very different shapes.

The target was worse. In v1 it stood like a mannequin through a hand driven into its chest. Its only reaction was a
10-degree head snap and a 15-degree arm jolt. In the vault's hit ladder (Guide 6), that is the "light hit" rung: only
the head is lost. A hand driven into the chest is a heavy hit, where the body is moved, and the blast is a launch,
where everything is lost. So the target played the wrong rung for both beats.

What the owner's two notes mean together, and what this plan follows:

- **Nothing extra:** no breathing, no pulse in a hold, no sway, no head wobble, no per-part fidget. Holds are held.
- **Big moves:** every beat is a strong, readable shape, and every change between shapes is a fast snap. In the
  references a hit lands in 2 to 6 frames at 60 fps, then holds 10 to 60 frames while the effect or the other body
  carries the motion.

The plan is built on that rhythm: snap, hold, snap, hold. Each pose is far from the last one, and nothing moves while
it holds.

## 2. The attacker (InfUlt), beat by beat

**The open palm stays.** The move's idea is a hand set on the chest that then explodes. The references are fists, so
I take their body mechanics (the torso drive, the lunge, the holds) and keep the hand open and flat, as in v4. See
question 1.

**Beat A, the light (frames 0 to 18).** He is in the Inferno stance. In the current clip, frames 0 to 18 are only the
stance easing towards the dash. In v6 they become a short, clear tell before the vanish:

1. Over frames 4 to 10, he sinks about 0.4 studs and turns his chest 30 degrees away from the target. The right arm
   draws back until the elbow is behind the torso, with the open hand level with the hip.
2. He holds that loaded shape until he vanishes at 18.

This is the v6-2 wind-up, made smaller because it is a tell and not the strike: v6-2 turns 60 to 90 degrees with the
arm high behind the head. It tells the player something is coming before the flash step. The existing "light"
effect cue at 0 sits over it, but effects are off for now.

**Beat B, the reappear (frames 36 to 44, needs a timeline change).** He reappears in the anticipation pose, not the
strike pose. This is the biggest single change: the strike needs a pose to come from, and v4 had none.

At reappear:

- The body is 1.5 studs further back than the contact position.
- The torso leans 15 degrees forward and is turned 45 degrees away from the target, so the right shoulder is back.
- The right arm is cocked: the elbow is behind the back, and the palm faces forward at the hip, like a held-back push.
- The left arm reaches forward, bent, at chest height, as the guide hand. This is the opposite arm reaching forward,
  as in v6-2 at 7.30 to 7.40.
- The legs are in a long stagger, 3.5 studs from front foot to back foot. The front knee is bent over the toes and
  the back leg is nearly straight.

He holds this still for 6 frames, the beat in v6-2 where he coils before the snap. To fit those 6 frames, APPEAR moves
from 41 to 38. GO and the vanish start at DASH 18 stay where they are, so the vanish becomes 3 frames shorter. Question 2
asks about this.

**Beat C, the strike (frames 44 to 47, 3 frames).** He snaps into contact:

- The torso turns 45 degrees back square to the target and pitches from 15 to 32 degrees forward.
- The whole body travels the 1.5 studs forward. The back foot stays planted and the front foot slides about 0.5 studs.
- The right arm fires straight and level, with the palm flat on the middle of the chest at frame 47.
- The left arm whips back, bent, to the ribs.
- The head stays level and looks at the target's chest.

This is v6-2's 2-frame snap, the lean and stride of its lunge (30 to 35 degrees forward, a 4-stud stride), and
v6-3's torso turn into the punch, around 45 degrees.

Three frames, not two, because we play at 60 fps in game and a 2-frame move can fall between rendered frames on a
slower PC. Three is still inside the references' 2 to 6. The ease is fast out of the coil and hard into the contact.
There is no slow-in at the chest: the hand stops dead.

**Beat D, the drive (frames 47 to 53).** From contact he keeps driving for 6 frames:

- The torso goes on to 38 degrees forward.
- The hips push about 0.4 studs further in.
- The right arm stays locked straight.

This shoves the target back (section 3) and is the "feelable impact" moment. In v6-1 and v6-4 the body travels about
one torso width on the drive, and here it is smaller because the hand stays on the chest. The camera shake already
keyed at HIT lands on frame 47.

**Beat E, the hold (frames 53 to 101).** He holds the driven pose completely still for about 0.8 s, while the blue
builds in his palm once effects return. This matches v6-1's 60-frame hold and v6-5's 1-second frozen lunge. A hold
after a big move reads as weight. A hold after no move, as in v4, reads as a statue. The pose holding is strong:

- He leans 38 degrees forward.
- His stance is long and low.
- The arm is a straight line into the target.
- The back arm is tucked.

There is no pulse and no breathing.

**Beat F, the blast (frames 101 to 107).** When the blue goes off, his own blast kicks him back. In 4 frames:

- The torso snaps from 38 degrees forward to about 10.
- The right arm is thrown up and out by about 40 degrees, still straight, with the palm open.
- The left arm flings out wide behind him.
- The front foot slides back about 0.5 studs.

He holds that shape to 119. This is the beat v4 skipped entirely. No R6 reference shows the attacker knocked back by
his own blast, so its size is my invention, built from the "arms flung wide" end pose in v6-3 and the Genos blast in
`refs.md` #2. Question 3 offers the alternative of keeping the drive pose and only pushing through.

**Beat G, the launch and watch (frames 119 to 254).** As the target is launched at THROW 119, he pops upright in 5
frames into a planted, square watch pose:

- The torso is upright, with the chest turned to follow the target's path.
- The right arm comes down to his side, bent, with the hand open.
- The feet stay where they are.

v6-2 ends this way: it pops from the lunge to a plain stand in about 2 frames at 7.80. He then holds still to the end
of the clip at 254, watching the flight. There is no slow 1.5-second arm sink and no settling.

## 3. The target (InfUltHit), beat by beat

Until the hit, the target stands upright in its own stance, as in v1, which is the right state for a cutscene target.

**The hit (frames 47 to 53): the heavy-hit rung.** As the palm lands, the target folds around it in 6 frames:

- The chest caves back from the hand, so the torso pitches 30 degrees forward over the contact. The head and
  shoulders come towards the attacker while the hips are shoved back.
- Both arms fling forward and up towards the attacker, to about 60 degrees, as if grabbing at the blow.
- The head drops 15 degrees.
- The knees give: the legs bend so the hips drop about 0.3 studs and go back.

This is v6-3 at 14.83 to 14.97 (a 30 to 45 degree fold in about 6 frames) and the fold over the fist in v6-1 at 15.9
to 16.5.

The root push in the timeline grows from 0.12 to 0.6 studs over the same frames, so the feet are visibly shoved back
with him. A 0.12-stud push cannot be seen. The heavy-hit rung is defined as "the body is moved", so the root push and
the attacker's drive (beat D) together carry the impact.

**The hold (frames 53 to 101).** It holds the folded shape completely still, hung on the hand, like the target bent over
the fist through v6-1's hold and v6-5's freeze. No shiver. With the attacker leaning in and the target folded over the
hand, the two bodies make one locked shape. That is the picture this ultimate is about.

**The blast (frames 101 to 106): from folded to blown back in 5 frames.** The blast hits the chest at point blank, so
the target unfolds the other way:

- The torso snaps from 30 degrees forward to about 35 degrees back.
- The head is thrown back.
- The arms trail forward towards the attacker, almost straight.
- The hips fold so the legs swing forward.

This is the "<" shape from v6-2's launch at 7.43 to 7.50. It is lifted slightly, about 0.3 studs, while still in front
of the hand. That lift comes from v6-1, where the target rises before he flies.

**The launch and flight (frames 119 to 254).** It holds the blown-back "<" through the throw and the whole flight, upright
and with no rolling (`flightTurn = 0` stays). That rung is "launch: everything lost, limbs trailing", fitted to the
owner's no-tumble knockback rule.

One more change in the shape: as the flight starts, the legs trail a little further forward and the arms further, about
10 degrees more over 8 frames, and then it holds. This is not a wobble. It is the body being carried by the throw, as in
v6-2, where the body is more stretched at 7.50 than at 7.43.

**Not checked:** what plays on the target after the cinematic ends at 176. Section 5 covers it.

## 4. Timeline changes these beats need (`Core/UltimateFlashover.luau`)

- **APPEAR** moves from 41 to 38. The two cameras keyed on it move with it.
- **The attacker's root** stays at GAP. The 1.5-stud lunge is done inside the clip, by keying the torso and feet from
  1.5 studs back to the contact point. The pair check (`animations/flashover/pair_check.py`) then confirms that the
  hand lands on the chest face at 47.
- **PUSH** goes from 0.12 to 0.6, keyed 47 to 53 with a hard ease out. The hand must follow, so the attacker's drive
  in beat D is keyed to match the push exactly: the hips push 0.4 and the arm reach takes the rest. pair_check confirms
  the hand stays on the chest through the hold.
- **The target's lift** at the blast is done in the clip (its torso rises 0.3), not in the root path, so the throw path
  stays as it is.
- **The camera shakes** already sit at HIT, BOOM and THROW, which are the right frames for the new snaps. No change.

## 5. How it will be built (method, no Studio until filming)

**Steps:**

1. Pose both bodies in the existing fk study files, with few keys: the key poses above and nothing between them.
   Snaps are keyed as two poses 3 to 6 frames apart, with fast eases and no extra in-betweens. This uses `study_v4.py`,
   becoming `study_v6.py`, and `study_target.py`.
2. Run the body checks: knees, feet on the floor, no limbs through each other (`measure.py`).
3. Run the pair check with both bodies at their real game positions. This is the step the session review asks for:
   last time an angled arm sank 0.3 studs into the chest.
4. Key in Blender, with arms and legs in quaternion and the curves eased (fast out of a coil, hard stop at contact),
   then bake.
5. Render one Blender side film of both bodies together at real speed, and look at it against the v6-2 and v6-3
   sheets before anything goes to the game.
6. Upload, then film once in game at real speed from the cutscene cameras. A helper films; you click into the window
   once.

**Quick checks before you see it:**

- No limbs through each other, or through the other body.
- Feet on the floor and not sliding, except the deliberate slides.
- The palm on the chest from 47 to 119.
- The holds are truly still (zero motion between their keys).
- Every snap lands within its stated frames.
- **New test for the owner's complaint:** for each beat, compare the pose at its start and end, and say how far the
  chest and hand moved. A beat that changes less than about 15 degrees or 0.5 studs is flagged as "nothing happens".

**Studio:** no Studio until the final filming step.

**Not checked yet:** after THROWN at 176 the game stops playing `targetClips`. Whether the target keeps the "<" shape
for the rest of the flight, or drops back to its stance, is unchecked. The v5 film was too far away and seen from behind
to tell. I'll read the code path that runs after the cinematic before keying. If the shape is dropped, I'll fix it in
the code contract so the shape lasts the whole flight.

## 6. Acceptance check: what to look at in the film

- **In the wind-up**, before the flash step, he turns and cocks the arm, and you can see something coming.
- **He reappears coiled and back**, then snaps forward. The strike lands in about a twentieth of a second, and the hand
  stops dead on the chest.
- **The target visibly folds around the hand** and is shoved back. The two bodies make one locked shape that holds
  still.
- **On the blast, both bodies change shape at once:** he is kicked back with his arms flung, and the target unfolds into
  the blown-back "<".
- **The target flies upright in that shape** and never rolls.
- **He pops upright and watches**, then holds still. No slow sink.
- **Pause any two frames a second apart** (except inside a hold): the shapes are clearly different.
- **Nothing shivers, breathes or wobbles anywhere.**

## 7. Questions for the owner, with my suggestions

1. **Open palm or fist?** The references are fists. The move's idea, a hand set on the chest that then explodes, is an
   open palm. I suggest keeping the palm, with the fist references' body mechanics.
2. **Reappear 3 frames earlier (38 instead of 41)**, to give him a coiled pose to strike from. I suggest yes. It is the
   biggest single fix for "nothing happens".
3. **His reaction to his own blast:** kicked back with his arms flung (my suggestion), or he holds his lean and pushes
   through? The first is my invention, because no R6 reference shows it. The second is v6-1's half-torso push.
4. **Push distance:** 0.6 studs (my suggestion) so the shove is visible, or more? v6-4 moves the target about one torso
   width, 2 studs.
5. **The wind-up before the flash step** (beat A): keep it (my suggestion), or start the flash step straight from the
   stance as now?
