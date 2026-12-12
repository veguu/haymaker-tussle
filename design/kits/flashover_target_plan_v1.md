# Flashover target (InfUltHit), plan v1: from R6 references (2026-12-11)

## What is wrong now and how to tell

InfUltHit is the old target clip. It is hand-posed in `gold/anim/inferno_moves.py` (`move.scene("InfUltHit", ...)`),
111 frames long, uploaded as 87819957878651, and timed to the old hit at frame 31.8. It has the wrong timing and the wrong
shape:
- it leans the target forward onto the attacker;
- it then folds the target over by frame 65-84, with the feet lifting.

The v4 game film (`animations/flashover/out/game_film/Flashover v4 in game (real speed).mp4`, commit 0c5b937) shows the
fault. The target's body sits on his forearm in the press shot (0.76-1.46 s) and on his shoulder in the side shot
(1.66-1.9 s). Two more problems, both checked in the code:
- The clip ends at 111, but the game plays it to the cutscene's end at 176. Unchecked: what the body does after the clip's
  last frame.
- The flight added its own 360° somersault (`FLIGHT_EXTRA_TURN` in `Ultimates.flight`). That was the "rolling" the owner
  saw. It is fixed separately in 197b8cf: Flashover now flies with `flightTurn = 0`, so the body keeps whatever pose the
  clip gives it.

## What the clip must agree with (the contract)

The game moves the target's root; the clip only poses the body around it. From `Core/UltimateFlashover.luau`, in the
anchor's space, with +Z behind the target toward the attacker:
- the root stands at the origin until the hit (47);
- it is pushed back 0.12 by frame 52 and held there to 119;
- it is carried out to (0, 0.4, -2.6) by about 122 and (0, 0.7, -3.6) by 137, then up and away to (0, 4.2, -13) at 176;
- from 176 the flight carries it for 1.3 s, upright now.

The attacker's hand lands at z -2.485 in his space. The target's chest face sits 0.03 beyond, at z -2.515. That holds only
while the target's torso is upright and centred on its root, its front face half a stud ahead of the root. So from 41 to
119 the target's torso must not lean, turn or move. The game's GAP of 3.015 is built on that. This is the one fixed
number in the clip.

## The references (R6 only)

The target bodies come from the same three R6 references as InfUlt v4 (`design/kits/flashover_r6_refs/refs.md`, with the
frame sheets beside it):
- **Ref 3,** the side-view "Dramatic Gentle Punch" (`EEGjuu6oX1E` 13.0-17.2 s). The target stands upright, facing, arms
  hanging at its sides, and does not move while the level arm creeps into its chest. At the contact burst (14.73 s) it is
  thrown straight back. In the throw its body tips back and its legs trail toward the puncher, and it leaves the frame in
  about 24 frames.
- **Ref 1,** the Sorcerer Battlegrounds blue punch (`YSf3yNcJFyA` 19.9-22.5 s). The target is frozen upright for the whole
  1.4 s hold, through every effect, then launched up and back.
- **Ref 2,** the Genos grab (`6uGGuoH9T8A` 7:05-7:08). The target hangs on the hand, upright, with its arms limp, and is
  gone at once in the blast.

What all three share: the target stays still and upright through the hold. Only the release moves it, and then it is
thrown back as one piece, tipped back, legs leading toward the attacker. It never tumbles head over heels in these clips.

## The motion, beat by beat (frames at 60 a second; the clip runs 0-254 like InfUlt)

**0-46, standing, stunned.** One still pose:
- upright, facing the attacker;
- feet hip-width under the hips, flat;
- arms hanging straight at the sides, a few degrees out so they clear the legs;
- head level.

The ultimate opens on a target already caught, so it does not fight or guard. In this stretch it is seen first past its
own shoulder, then at the reappear, so the pose must read as standing there helpless. Ref 3's target is the model:
straight, arms down.

**47-55, the hand lands.** The chest does not move: the contract above. The root's 0.12 push gives the whole body its give.
Only the loose parts react:
- **Head:** snaps back about 10° over 3 frames.
- **Arms:** swing forward from the shoulders about 15° (limp, as if jolted) over 5 frames, then settle back to about 8° by 55.

These are small, and they happen once. Nothing returns to life afterward.

**55-119, the hold.** Completely still, like refs 1 and 2: the head stays back, the arms forward a little. Through the
blue's build and the boom at 101 the target does not shake or twitch. The effects do that work when they come back.

**119-125, thrown.** The game's root takes it back and up. The body snaps over 6 frames into one blown-back shape, like
ref 3:
- the torso tips back about 25°;
- both legs swing forward about 30° from the hips, toward the attacker, knees straight (R6 legs are blocks);
- both arms trail forward about 40°, toward where the hand was;
- the head tips back with the torso.

That makes a shallow "<" laid on its side: the classic blasted-away shape. The chest contract no longer applies after 119,
because the hand has left.

**125-254, flying.** That one shape is held, still, through the rest of the cutscene and the flight. The flight now carries
it upright (`flightTurn = 0`), so it reads as a body blasted back through the air, not one rolling. The clip runs to 254
so it never runs out under the flight (the "after the clip ends" question above).

## How it is made

The same Blender route as InfUlt v4:
1. A short study with fk keys at 0, 46, 47, 50, 52, 55, 119, 125 and 254, the held poses identical.
2. Keyed in Blender with Auto Clamped handles. Feet locked to the floor with the same foot rig from 0 to 119; after 119
   the legs are free.
3. Baked, then measured.
4. Added to `animations/hand/blender_moves.py` as `InfUltHit`, so it is written into `KitMoves/BlenderMoves.luau`, and
   removed from `InfernoMoves.luau` and `gold/anim/inferno_moves.py` (`UltHit=None` in `to_game.py`).
5. Added to `OWN_LEGS` in AnimController.
6. Uploaded, and filmed in game once with InfUlt v4.

No game code changes beyond those.

## Checks before the owner sees it

- **Torso:** the front face stays at the root's z +0.5, upright, within 0.01 from 41 to 119. The attacker's hand is 0.03
  in front of it from 47 to 119, never inside it.
- **No overlaps:** none of the target's limbs passes through the attacker's arm, torso or legs in any frame. This is
  measured with both clips together, at the game's real positions (GAP and the push).
- **Feet:** they don't slide or sink before 119.
- **Film:** the press and side shots, real speed, in game.

## Questions for the owner

1. At the hand's landing, a small snap back of the head and a jolt of the arms, then still (recommended)? Or frozen from the
   first frame, like ref 1?
2. The flying shape: the blown-back "<" from ref 3 (recommended)? Or a straight, upright body that just flies?
