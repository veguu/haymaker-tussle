# Flashover attacker (InfUlt), plan v4: rebuilt from R6 references (2026-12-11)

## Why v4

v3 was keyed from an anime body: Benimaru's finisher, Fire Force, `Ux5899n3pek` 2:13.5-2:18.5. It was simplified after the
owner's "not lively" note and filmed in the game (d642cce). The owner judged the motion "not good". The rule since then,
in the owner's words (2026-12-11, for every R6 animation): "from now on only use r6 examples as references for r6 anims,
translation isnt workking". So Benimaru now gives only the idea of the move: the hand goes into the chest, there is a
still hold, then the fire goes off. The body comes from R6 footage only. The study is in `design/kits/flashover_r6_refs/refs.md`,
with five frame sheets beside it. Its findings were read from the frames, and I looked at sheets 1 and 3 myself.

What stays from v3 is the game's clock in `Core/UltimateFlashover.luau`:
- he vanishes at GO (frame 18) and reappears at 41;
- the hand lands at 47 and the blue goes off at 101;
- the target leaves at 119, the wide shot starts at 143, the cutscene ends at 176 and he is free at 254.

Every R6 reference fits those beats (see below), so the timeline code, the cameras and the vanish (743e649) do not change.
Only the clip is rebuilt. The Blender rig, the foot lock, the bake and the export route (blender_moves.py, then
BlenderMoves.luau, then upload) are reused as they are. The v3 study scripts' poses are thrown away.

## The references and what each one gives

The **base** is reference 3, "Dramatic Gentle Punch", `EEGjuu6oX1E` 13.0-17.2 s. It is the only clear side view of an R6
body pushing one straight, level arm into a standing R6 chest. In it:
- the torso leans forward only a little, and the legs are staggered front and back;
- the arm is a rigid stick at shoulder height and eases forward into the chest;
- after the release the arm stays out, then lowers slowly while he watches the target go.

It is a joke animation with a long comic wind-up. We take none of that wind-up.

The **beat structure** comes from reference 1, the Sorcerer Battlegrounds blue punch, `YSf3yNcJFyA` 19.9-22.5 s. It is the
only R6 move where contact is held still through the whole build:
- he arrives already in the strike pose, with no wind-up near the target;
- he snaps into the hold in about 4 frames;
- for about 18 frames nothing moves at all, then the effect builds while the body stays frozen;
- the target is launched while he stays planted, and he comes up a little and watches.

Its body is a fist in the stomach with a deep forward bend. The owner turned that aim down on 2026-12-07, after builds
1-4: they "came out aiming down at the stomach". So we take its timing and stillness, not its bend.

Reference 2, the Strongest Battlegrounds Genos grab-and-blast, `6uGGuoH9T8A` 7:04.8-7:08.8, shows the **point-blank
blast** from behind. During the hold the arm is level at chest height and the feet are planted shoulder-width. In the blast
his torso tips 20-30 degrees and both arms are flung out. That is the only R6 example of the attacker reacting to his own
blast; see question 2.

Reference 5, the Heroes Battlegrounds "Epicenter", `lNjwGVMzevg` 36.9-38.5 s, only shows that an R6 open hand reads as a
flat hand held straight at the target. On an R6 rig the hand is the end of the arm block, so "open palm" and "fist" are the
same shape. What makes it read as a palm push and not a punch is how it arrives and stays: it presses and holds, it does
not snap back.

## The motion, beat by beat (frames at 60 a second)

**0-18, standing lit.** He stands in the Inferno stance, held still, while the camera looks past the victim's shoulder.
Nothing new is needed here.

**19-40, hidden.** The game hides him (the timeline's vanish). The keys still carry him from the stance into the strike
pose so that frame 41 is clean. Nobody sees these frames, so the path between does not matter. Only frame 41 must already
be the pose.

**41-47, the reappear and the push (6 frames).** He appears already reaching. The torso is leaned forward about 12 degrees
(reference 3's slight lean, read from its side view), with no twist beyond what puts the right shoulder forward.
- Right arm: straight and level at shoulder height. At 41 the hand is about half a stud short of the chest; it eases in and
  lands flat on the middle of the chest at 47, at the same point as v3 (2.485 ahead of his root, 0.30 up). The game's GAP
  (3.015) stays.
- Left arm: hangs low by the hip (reference 1), held still, not swung.
- Legs: staggered front and back about one and a half leg-widths, left foot forward, planted from 41 to the end. No step.
- Head: level, looking at the chest.

The ease into contact is the whole beat: fast at 41, slowing onto the chest at 47. That makes it a push, not a punch.

**47-101, the hold (54 frames, 0.9 s).** Everything is still: no breathing, no drift, no small life. This is reference 1's
frozen hold, and the owner's own "holds held still". The game's 0.12 settle of the target (47-52) happens in the target,
not in him.

**101-119, the blast (18 frames).** This beat has two choices (question 2):
- **A, frozen (references 1 and 3).** The arm stays exactly where it was. Only the torso comes up a few degrees as the
  target leaves at 119.
- **B, blown open (reference 2).** At 101 his torso tips back about 15 degrees in 4 frames and both arms open out to the
  sides, then they settle.

I recommend A. It is the simplest, two references show it, and it keeps the picture clean while the white and blue do the
work. B is more dramatic but comes from one reference shot from behind, so its angles are read from a back view.

**119-176, the target flies.** He straightens to upright over about 20 frames. The arm stays out, level, pointing where
the target went (reference 3). The feet do not move. v3's step-through is dropped: no reference steps, and every reference
plants the feet from strike to recovery (question 3).

**176-254, the watch.** The arm lowers slowly to his side over about 40 frames (reference 3's calm ending). After that he
holds still until the end, head level and facing the flight. A still pose is fine here because the game's dip at the end
hides the last frame.

## Checks before the owner sees it

The quick checks only, the same tools as v3:
- the fist and hand point measured on the target chest at 47-101 (within 0.02);
- feet planted (0 slide) and no foot under the floor;
- knees within the rule, no limb through the torso;
- smooth.py and flowcheck.

Then one real-speed film in the game, using the cameras from 743e649.

## The target (InfUltHit), next

It is planned after this clip is agreed. The same references give its shape:
- it stands upright and frozen through the hold (references 1 and 3);
- it gives the 0.12 settle at contact;
- it is thrown back from 119.

Its chest must stay upright so the hand meets it at z -2.515.

## Questions for the owner

1. Torso: a slight forward lean with the hand on the chest (reference 3, recommended), or reference 1's deep bend with the
   hand lower?
2. At the blast: the arm stays frozen (A, recommended), or the body is blown open (B)?
3. Drop v3's step-through, since no R6 reference steps (recommended), or keep it as you said for v3?
